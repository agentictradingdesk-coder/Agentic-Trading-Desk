"""feed_v2_segment (team/FEED, LIVE4, 22 Oct 2026; ARCH_FEED_V3 s1, s4 'LIVE', s5.6; R5a, R5b, R7; PAPER F258).

THE LIVE SEGMENT WRITER. One Arrow IPC STREAM file per stream and RECEIVE hour (coin is a column):
  <root>/live/hour=<YYYYMMDDHH>/<stream>.r<k>.arrow
- rows are buffered and written as ONE record batch every 100 ms or 1 MB (estimated), whichever comes first (R5a);
- the file is fsync'ed at most every 1 s (R5b; R7: a panic loses at most that second);
- a writer NEVER appends to an existing file: each start (and each hour) opens the next free r<k> (a torn tail is never extended);
- write_wall_ns of every row = the time its batch was written; LZ4 buffer compression.
- FSYNC LOG (INTERFACE_FEED_V2 #6; R5b measured, never assumed): <segment>.fsync.tsv, one line per fsync AFTER it returns:
  wall_ns, batches_through, rows_through (counts of this file), oldest_held_ns (LAB1 MUST 14:25:07Z, BUILD2 F4): the oldest recv_wall_ns
  of a row of this stream still HELD at that moment (received but not in a written batch: the connection's chunk being routed, the
  writers' queue, the spool, this writer's buffer); '' = none held. wall_ns and the outside part come from stamp() under one lock, so a row
  received before wall_ns is either declared or held. The follower caps its watermark below oldest_held_ns.
The schema is the block's columns + COMMON_COLUMNS (feed_v2_blocks). The one reader of these files is feed_v2_read.read_segment."""
import os, time, calendar
import pyarrow as pa, pyarrow.ipc as ipc
import feed_v2_blocks as B

TYPES = {'int64': pa.int64(), 'int8': pa.int8(), 'string': pa.string(), 'bool': pa.bool_(), 'binary': pa.binary(),
         'list<int64>': pa.list_(pa.int64()), 'list<int8>': pa.list_(pa.int8())}


def schema_of(stream):
    b = B.BLOCKS[stream]
    return pa.schema([pa.field(c[0], TYPES[c[1]]) for c in list(b.columns) + list(B.COMMON_COLUMNS)])


ROTATE_GRACE_S = 30


def hour_of_ns(ns):
    return time.strftime('%Y%m%d%H', time.gmtime(ns // 1_000_000_000))


class SegmentWriter(object):
    """add(row) -> buffered; tick(now_wall_ns, now_mono) writes a batch when 100 ms passed or 1 MB is held, and fsyncs every 1 s.
    The hour of a row is the hour of its recv_wall_ns; a row of a new hour closes the old segment first. close() writes the rest."""
    def __init__(self, root, stream, batch_s=0.1, batch_bytes=1 << 20, fsync_s=1.0, clock_ns=time.time_ns, mono=time.monotonic, fsync=os.fsync, may_open=None, stamp=None):
        self.stamp = stamp                                                  # () -> (wall_ns, oldest held outside, or None); None = no outside
        self.may_open = may_open                                            # LAB1 B7 MUST 7: asked before EVERY new segment (disk stop)
        self.root = root; self.stream = stream; self.schema = schema_of(stream); self.names = self.schema.names
        self.batch_s = batch_s; self.batch_bytes = batch_bytes; self.fsync_s = fsync_s
        self.clock_ns = clock_ns; self.mono = mono; self._fsync = fsync
        self.buf = []; self.buf_bytes = 0; self.hour = None; self.path = None; self.f = None; self.w = None
        self.last_batch = mono(); self.last_sync = mono(); self.batches = 0; self.rows = 0; self.syncs = 0; self.files = []

    def _open(self, hour):
        if self.may_open is not None and not self.may_open():
            raise OSError(28, 'disk stop: no new segment may open (%s %s)' % (self.stream, hour))   # ENOSPC: V3 s5.11
        d = os.path.join(self.root, 'live', 'hour=%s' % hour)
        os.makedirs(d, exist_ok=True)
        k = 1
        while True:
            p = os.path.join(d, '%s.r%d.arrow' % (self.stream, k))
            try:
                self.f = open(p, 'xb'); break                  # never append, never overwrite: the next free part
            except FileExistsError:
                k += 1
        self.w = ipc.new_stream(self.f, self.schema, options=ipc.IpcWriteOptions(compression='lz4'))
        self.hour = hour; self.path = p; self.files.append(p); self.file_batches = 0; self.file_rows = 0
        self.flog = open(p[:-len('.arrow')] + '.fsync.tsv', 'x'); self.flog.write('wall_ns\tbatches_through\trows_through\toldest_held_ns\n'); self.flog.flush()

    def _sync(self):
        self._fsync(self.f.fileno()); self.syncs += 1
        wall, held = self.stamp() if self.stamp is not None else (self.clock_ns(), None)
        for r in self.buf:                                                  # rows added, not yet in a batch: not declared by this line
            v = r.get('recv_wall_ns')
            if v is not None and (held is None or v < held): held = v
        self.flog.write('%d\t%d\t%d\t%s\n' % (wall, self.file_batches, self.file_rows, '' if held is None else held)); self.flog.flush()

    def _close_file(self):
        if self.w is not None:
            self.w.close(); self.f.flush(); self._sync(); self.f.close(); self.flog.close()
        self.w = None; self.f = None; self.path = None; self.hour = None

    def add(self, row):
        h = hour_of_ns(row['recv_wall_ns'])
        cur = self.hour or (hour_of_ns(self.buf[0]['recv_wall_ns']) if self.buf else None)   # the open file's hour, or the buffer's
        if cur is not None and h != cur:
            self.flush(); self._close_file()
        self.buf.append(row)
        self.buf_bytes += 64 + sum(len(v) for v in row.values() if isinstance(v, (bytes, str)))

    def flush(self):
        """write the buffer as one batch now (write_wall_ns stamped)."""
        if not self.buf: return 0
        if self.w is None: self._open(hour_of_ns(self.buf[0]['recv_wall_ns']))
        now = self.clock_ns()
        cols = {n: [] for n in self.names}
        for r in self.buf:
            r['write_wall_ns'] = now
            for n in self.names: cols[n].append(r.get(n))
        batch = pa.record_batch([pa.array(cols[n], type=self.schema.field(n).type) for n in self.names], schema=self.schema)
        self.w.write_batch(batch); self.f.flush()
        n = len(self.buf); self.rows += n; self.batches += 1; self.file_batches += 1; self.file_rows += n
        self.buf = []; self.buf_bytes = 0; self.last_batch = self.mono()
        return n

    def tick(self):
        m = self.mono()
        if self.buf and (m - self.last_batch >= self.batch_s or self.buf_bytes >= self.batch_bytes): self.flush()
        if self.f is not None and not self.buf and self._hour_over():      # LAB1 MUST (22 Oct 17:24Z; 23 Oct 01:37Z): a quiet stream rolls:
            self._close_file()                                             # the ended hour's file is closed (never fsynced into again) and
            self._open(hour_of_ns(self.clock_ns()))                        # the NEW hour's file opens empty, so the heartbeat fsyncs go on
            self.last_sync = m; self._sync(); return                       # there and a follower's watermark keeps moving
        if self.f is not None and m - self.last_sync >= self.fsync_s:
            self._sync(); self.last_sync = m

    def _hour_over(self):
        """the open file's hour ended ROTATE_GRACE_S ago by the wall clock (rows of that hour still queued come within ~1 s; a later one
        opens the hour's next part r<k+1>, which the sealer reads, as after a restart)."""
        end_ns = (calendar.timegm(time.strptime(self.hour, '%Y%m%d%H')) + 3600 + ROTATE_GRACE_S) * 1_000_000_000
        return self.clock_ns() >= end_ns

    def close(self):
        self.flush(); self._close_file()
