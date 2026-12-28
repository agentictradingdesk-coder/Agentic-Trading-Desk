"""feed_v2_read (team/FEED, LIVE4, 22 Oct 2026; ARCH_FEED_V3 s1 'one reader'; T4, T15; PAPER F258): THE ONE READER of the record.
B2 part: live segments. read_segment(path) -> (pyarrow.Table, info): every COMPLETE record batch, a torn tail (a crash mid-batch) never
fatal and never hiding the batches before it; info = {'batches': n, 'torn': bool}. live_parts(root, hour, stream) -> the r<k> files of a
stream-hour in run order. Sealed Parquet reading (by day, stream, coins, columns, with the late rows) comes with B3.
FOLLOW part (LAB1 14:18:24Z; BUILD1's read_declared_batches + Part.new_lines of livelayer_v1_feed_v2, taken in here so the record has ONE
reader): follow_declared(path, state, finished=False) reads, from a saved byte offset, ONLY the record batches the segment's fsync log
declares (batches_through), each with the wall_ns of the first fsync line that declared it (the row's VISIBLE time); never a torn tail,
never a byte the writer has not made durable. read_marks(root, day, kinds=None, since_ns=None) reads the marks file of one UTC day."""
import collections, os, re, time
import pyarrow as pa, pyarrow.ipc as ipc


def read_segment(path):
    batches = []; torn = False; schema = None
    with open(path, 'rb') as f:
        try:
            r = ipc.open_stream(f); schema = r.schema
        except (pa.ArrowInvalid, OSError, EOFError):
            return None, {'batches': 0, 'torn': True}
        while True:
            try:
                b = r.read_next_batch()
            except StopIteration:
                break
            except (pa.ArrowInvalid, OSError, EOFError):
                torn = True; break
            batches.append(b)
    return pa.Table.from_batches(batches, schema=schema), {'batches': len(batches), 'torn': torn}


def iter_segment_batches(path):
    """the complete record batches of one live file, one at a time (bounded memory); a torn tail ends the iteration quietly.
    The caller learns the tail state from the last value of the generator's .torn attribute via iter_segment(path)."""
    with open(path, 'rb') as f:
        try:
            r = ipc.open_stream(f)
        except (pa.ArrowInvalid, OSError, EOFError):
            return
        while True:
            try:
                b = r.read_next_batch()
            except StopIteration:
                return
            except (pa.ArrowInvalid, OSError, EOFError):
                return
            yield b


def live_parts(root, hour, stream, role='a'):
    """the live parts of one stream-hour in run order: role 'a' = <stream>.r<k>.arrow (as before the split), 'b' = process B's
    <stream>.b.r<k>.arrow (DESIGN_FEED_AB_SPLIT_V1)."""
    d = os.path.join(root, 'live', 'hour=%s' % hour)
    rx = re.compile((r'^%s\.r(\d+)\.arrow$' if role == 'a' else r'^%s\.b\.r(\d+)\.arrow$') % re.escape(stream))
    got = [(int(m.group(1)), n) for n in (os.listdir(d) if os.path.isdir(d) else []) for m in [rx.match(n)] if m]
    return [os.path.join(d, n) for _, n in sorted(got)]


AB_MERGED = ('aggTrade', 'trade', 'forceOrder', 'bookTicker')         # the streams a split recorder writes in two parts (A and B)


def merge_first(t, stream):
    """the A/B twins of a table: one row per block key, the FIRST arrival (min recv_mono_ns: one clock for the whole Mac) with its own
    conn, receive times, frame and raw; other_recv_mono_ns = the other copy's arrival when empty (as the in-process merge does).
    Returns (table sorted by key then arrival, twins dropped). A table without twins comes back with the same rows."""
    if stream not in AB_MERGED or t is None or t.num_rows < 2: return t, 0
    import numpy as np, pyarrow.compute as pc, feed_v2_blocks as B
    key = list(B.BLOCKS[stream].key)
    t = t.take(pc.sort_indices(t, sort_keys=[(k, 'ascending') for k in key] + [('recv_mono_ns', 'ascending')]))
    same = np.ones(t.num_rows - 1, dtype=bool)
    for k in key:
        c = t.column(k).combine_chunks()
        same &= pc.fill_null(pc.equal(c.slice(1), c.slice(0, t.num_rows - 1)), False).to_numpy(zero_copy_only=False).astype(bool)
    first = np.concatenate([[True], ~same])
    if first.all(): return t, 0
    mono = t.column('recv_mono_ns').to_numpy(zero_copy_only=False); other = t.column('other_recv_mono_ns').to_pylist()
    kept_at = np.maximum.accumulate(np.where(first, np.arange(t.num_rows), 0))
    for j in np.nonzero(~first)[0]:
        i = kept_at[j]
        if other[i] is None: other[i] = int(mono[j])
    t = t.set_column(t.column_names.index('other_recv_mono_ns'), 'other_recv_mono_ns', pa.array(other, t.schema.field('other_recv_mono_ns').type))
    return t.filter(pa.array(first)), int((~first).sum())


def read_declared(path):
    """one finished part read to its LAST DECLARED batch (its fsync log), never past it (a torn tail is never read): (table, info)."""
    st = new_state(); got = follow_declared(path, st, finished=True)
    t = pa.Table.from_batches([b for _, b in got]) if got else None
    return t, {'batches': st['batches'], 'torn': bool(st['tail_bytes']), 'tail_bytes': st['tail_bytes']}


def read_sealed(root, day, stream, coins=None, columns=None, with_late=True):
    """the sealed record of one UTC day 'YYYYMMDD' and stream: hours 00..23 in order, each hour's main file then (with_late) its late files
    hour=HH.late_by_<H>.parquet in name order; coins = a list of symbols (the 'symbol' column, or 'index_name' for dvol); columns = a list
    (the symbol column is added for the filter, then dropped if not asked). Returns a pyarrow.Table, or None when nothing is sealed."""
    import pyarrow.parquet as pq, pyarrow.compute as pc
    d = os.path.join(root, 'sealed', 'day=%s' % day, stream)
    if not os.path.isdir(d): return None
    names = sorted(os.listdir(d)); out = []
    for hh in range(24):
        main = 'hour=%02d.parquet' % hh
        group = ([main] if main in names else []) + (sorted(n for n in names if n.startswith('hour=%02d.late_by_' % hh) and n.endswith('.parquet')) if with_late else [])
        for n in group:
            f = os.path.join(d, n); names_f = pq.read_schema(f).names
            sc = 'symbol' if 'symbol' in names_f else 'index_name'
            # LIVE4 23 Oct (book25): only the asked columns and coins are read from disk (a whole hour of every coin was gigabytes)
            cols = None if columns is None else list(dict.fromkeys(list(columns) + ([sc] if coins is not None else [])))
            t = pq.read_table(f, columns=cols, filters=None if coins is None else [(sc, 'in', list(coins))])
            if coins is not None: t = t.filter(pc.is_in(t.column(sc), value_set=pa.array(list(coins))))
            if columns is not None: t = t.select([c for c in columns])
            out.append(t)
    return pa.concat_tables(out) if out else None


def read_live_hour(root, hour, stream):
    """every part of a stream-hour, in run order, concatenated; info per part. With process B's parts present (the A/B split) both
    roles are read to their last declared batch and MERGED by the block key, first arrival kept (merge_first)."""
    bp = live_parts(root, hour, stream, role='b')
    tabs = []; infos = []
    if not bp:
        for p in live_parts(root, hour, stream):
            t, i = read_segment(p); infos.append((os.path.basename(p), i))
            if t is not None and t.num_rows: tabs.append(t)
        return (pa.concat_tables(tabs) if tabs else None), infos
    import pyarrow.compute as pc
    for p in live_parts(root, hour, stream) + bp:
        t, i = read_declared(p); infos.append((os.path.basename(p), i))
        if t is not None and t.num_rows: tabs.append(t)
    if not tabs: return None, infos
    t, twins = merge_first(pa.concat_tables(tabs), stream)
    infos.append(('merge', {'twins': twins}))
    return t.take(pc.sort_indices(t, sort_keys=[('recv_mono_ns', 'ascending')])), infos


# ---------------------------------------------------------------------------------------------------------------- follow (live tail)
def new_state():
    """the follow state of one segment file: byte offset of the next unread message (0 = the schema first), the schema once read, batches
    and rows read, the byte offset into the fsync log, the last fsync wall_ns seen, rows_through mismatches, the tail bytes after the
    declared batches of a finished file, done, the last line's oldest held receive time (held_ns, F4) and the watermark wm. Plain values
    except 'schema' (pass None after a restart: it is read again from byte 0). A state saved before F4 (no held_ns / wm) still works."""
    return {'off': 0, 'schema': None, 'batches': 0, 'rows': 0, 'log_off': 0, 'last_wall': None, 'mismatch': 0, 'tail_bytes': 0,
            'done': False, 'held_ns': None, 'wm': None}


def fsync_log_of(path):
    return path[:-len('.arrow')] + '.fsync.tsv'


def new_fsync_lines(path, state):
    """the COMPLETE new lines of the segment's fsync log since state['log_off']: [(wall_ns, batches_through, rows_through, oldest_held_ns)];
    oldest_held_ns (F4, LAB1 MUST 14:25:07Z) = the oldest receive time of that stream still held, queued, spooled or buffered when the line
    was written, None when nothing was held ('' in the 4th column) or the log has 3 columns (written before F4). A line the writer has not
    finished (no newline yet) is left for the next call."""
    log = fsync_log_of(path)
    if not os.path.isfile(log): return []
    with open(log, 'rb') as f:
        f.seek(state['log_off']); b = f.read()
    k = b.rfind(b'\n')
    if k < 0: return []
    out = []
    for ln in b[:k + 1].decode().splitlines():
        if not ln or ln.startswith('wall_ns'): continue
        f = ln.split('\t')
        if len(f) == 3: f.append('')
        if len(f) != 4: raise ValueError('fsync line of %d fields in %s: %r' % (len(f), log, ln))
        out.append((int(f[0]), int(f[1]), int(f[2]), int(f[3]) if f[3] else None))
    state['log_off'] += k + 1
    return out


def read_declared_batches(src, off, n, schema):
    """n record batches of an Arrow IPC stream file from byte offset off; the schema message is read first from byte 0 when schema is None
    (then reading resumes at off, if off is past it). Returns (batches, schema, new offset). Called only for batches an fsync line
    declared, so every message read is whole. A dictionary message is refused (the feed's schemas have none)."""
    if schema is None:
        src.seek(0); schema = ipc.read_schema(ipc.read_message(src))
        if off == 0: off = src.tell()
    src.seek(off); out = []
    while len(out) < n:
        m = ipc.read_message(src)
        if m.type == 'record batch': out.append(ipc.read_record_batch(m, schema))
        elif m.type == 'dictionary batch': raise ValueError('dictionary batch in %r: not a feed segment' % src)
    return out, schema, src.tell()


EOS_MARKERS = (b'\xff\xff\xff\xff\x00\x00\x00\x00', b'\x00\x00\x00\x00')    # Arrow IPC end of stream (current, legacy)


def follow_declared(path, state, finished=False, batch_s=0.1):
    """the new DECLARED batches of one live segment: [(visible_wall_ns, batch)] in file order; state (new_state()) is updated in place.
    finished=True when a later part of the stream exists (a later r<k> or a later hour): the writer closes a file, with its last fsync
    line, before it opens the next, so the log is whole; then the bytes after the declared batches are measured: the clean end-of-stream
    marker counts nothing, anything else (a crash mid-batch) counts as tail_bytes, never read. A line whose rows_through differs from the
    rows read counts as a mismatch (never silent). The watermark of the file is state['last_wall']: the newest fsync line, all of whose
    batches are now read (the writer fsyncs every second even with no new row, so a quiet stream's watermark still moves).
    state['wm'] (LAB1 15:30:27Z) = last_wall - batch_s (a row added to the buffer before that is flushed before the fsync), capped strictly
    below the last line's held_ns (a row received at or after the cap may still be queued, spooled or in a slow thread, F4); a 3-column
    log or an empty 4th column gives no cap. Rows declared later with a receive time under an earlier wm are the caller's late rows."""
    if state['done']: return []
    out = []; src = None
    try:
        for wall, bt, rt, held in new_fsync_lines(path, state):
            if bt > state['batches']:
                if src is None: src = pa.OSFile(path, 'rb')
                bs, state['schema'], state['off'] = read_declared_batches(src, state['off'], bt - state['batches'], state['schema'])
                for b in bs:
                    out.append((wall, b)); state['rows'] += b.num_rows
                state['batches'] = bt
            if rt != state['rows']: state['mismatch'] += 1
            state['last_wall'] = wall; state['held_ns'] = held
            wm = wall - int(round(batch_s * 1e9))
            state['wm'] = wm if held is None else min(wm, held - 1)
        if finished:
            size = os.path.getsize(path)
            if size > state['off']:
                with open(path, 'rb') as f:
                    f.seek(state['off']); rest = f.read(16)
                if rest not in EOS_MARKERS: state['tail_bytes'] += size - state['off']
            state['done'] = True; state['schema'] = None
    finally:
        if src is not None: src.close()
    return out


# ---------------------------------------------------------------------------------------------------------------- follow both roles
AB_KEY_WINDOW_NS = 120 * 10**9                                        # LAB1 17:21:42Z MUST: B's copy arrives within seconds; a key is
                                                                      # forgotten 120 s (receive clock) after its first arrival


def new_ab_state():
    """the follow state of one stream across processes A and B: per part a new_state(), and the keys already emitted per hour (bounded:
    release_ab frees an hour at its seal, LAB1 MUST 2)."""
    return {'parts': {}, 'keys': {}, 'order': collections.deque(), 'window_ns': AB_KEY_WINDOW_NS}


def follow_ab(root, hour, stream, state):
    """the rows of one stream-hour DECLARED since the last call, from A's and B's parts, each block key ONCE at its first arrival seen,
    never waiting for the other process (a row only B has is emitted from B at once). Returns a pyarrow Table (maybe empty)."""
    import pyarrow.compute as pc, feed_v2_blocks as B, feed_v2_segment as S
    key = list(B.BLOCKS[stream].key); seen = state['keys'].setdefault(hour, set()); got = []
    order = state.setdefault('order', collections.deque()); win = state.get('window_ns', AB_KEY_WINDOW_NS)
    for role in ('a', 'b'):
        ps = live_parts(root, hour, stream, role=role)
        for i, p in enumerate(ps):
            st = state['parts'].setdefault(p, new_state())
            got += [b for _, b in follow_declared(p, st, finished=i < len(ps) - 1)]
    if not got: return pa.Table.from_batches([], schema=S.schema_of(stream))
    t = pa.Table.from_batches(got); t = t.take(pc.sort_indices(t, sort_keys=[('recv_mono_ns', 'ascending')]))
    keep = []; mono = t.column('recv_mono_ns').to_pylist()
    for j, k in enumerate(zip(*[t.column(c).to_pylist() for c in key])):
        if k not in seen: seen.add(k); keep.append(j); order.append((mono[j], hour, k))
    if mono:                                                             # bounded: keys older than the window are forgotten
        newest = max(mono)
        while order and order[0][0] < newest - win:
            _, h, k = order.popleft(); s_ = state['keys'].get(h)
            if s_ is not None: s_.discard(k)
    return t.take(pa.array(keep, pa.int64()))


def release_ab(state, hour):
    """an hour is sealed: its emitted keys and its parts' follow states are freed."""
    state['keys'].pop(hour, None)
    state['order'] = collections.deque(x for x in state.get('order', ()) if x[1] != hour)
    mark = os.sep + 'hour=%s' % hour + os.sep
    for p in [p for p in state['parts'] if mark in p]: state['parts'].pop(p, None)


# ---------------------------------------------------------------------------------------------------------------- marks
MARKS_BAD = {}                          # path -> lines skipped because their field count is wrong (never silent: read it)
MARK_FIELDS = ('utc_ns', 'kind', 'stream', 'symbol', 'from_id', 'to_id', 'count', 'detail')


def read_marks(root, day, kinds=None, since_ns=None):
    """the marks of one UTC day (<root>/marks/marks_<YYYY-MM-DD>.tsv; day 'YYYY-MM-DD' or 'YYYYMMDD') as dicts (feed_v2_marks HEADER
    fields; utc_ns an int, the others the strings written: an empty field is ''), in file order; kinds = a list to keep (None = all);
    since_ns: only marks with utc_ns > since_ns (feed_v2_marks makes utc_ns strictly increasing within a run, so polling with the last
    utc_ns seen never repeats a mark). A line the writer has not finished (no newline yet) is left out; a whole line with the wrong
field count is skipped and counted in MARKS_BAD[path]. [] when there is no file."""
    d = day.replace('-', '')
    p = os.path.join(root, 'marks', 'marks_%s-%s-%s.tsv' % (d[:4], d[4:6], d[6:8]))
    if not os.path.isfile(p): return []
    with open(p, 'rb') as f: b = f.read()
    k = b.rfind(b'\n'); out = []; keep = None if kinds is None else set(kinds); bad = 0
    for ln in b[:k + 1].decode().splitlines():
        if not ln or ln.startswith('utc_ns'): continue
        v = ln.split('\t')
        if len(v) != len(MARK_FIELDS): bad += 1; continue
        r = dict(zip(MARK_FIELDS, v)); r['utc_ns'] = int(r['utc_ns'])
        if keep is not None and r['kind'] not in keep: continue
        if since_ns is not None and r['utc_ns'] <= since_ns: continue
        out.append(r)
    MARKS_BAD[p] = bad
    return out
