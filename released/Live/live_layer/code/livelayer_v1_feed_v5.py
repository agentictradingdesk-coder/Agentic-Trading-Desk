"""livelayer_v1_feed_v5.py (BUILD1, 22 Oct 2026) = livelayer_v1_feed_v4.py 784043a0 with ONE change, the FINAL WATERMARK (LAB1 15:30:27Z,
LIVE4 F4 16:23:39Z): feed_v2_read.follow_declared(path, state, finished, batch_s) (read 386dbf41 or later) sets state['wm'] =
min(last_wall - batch_s, held_ns - 1), held_ns = the 4th fsync column (oldest row still held by the receiver at that fsync); the follower
takes that wm. A 3-column log gives no cap (the reader's wm = v4's rule): its parts are COUNTED per stream (wm_uncapped), never silent. The wm a
stream gives never moves back; rows behind it stay late_behind_wm. A reader without the batch_s argument is refused. v4 text follows.
livelayer_v1_feed_v4.py (BUILD1, 22 Oct 2026) = livelayer_v1_feed_v3.py ce83bad5 rebuilt on the ONE reader (LAB1 14:00:50Z and 14:18:24Z):
  - segments are read ONLY by feed_v2_read.follow_declared(path, state, finished) (LIVE4 f7321c49): only fsync-declared batches, by byte
    offset, torn tails counted by the reader (tail_bytes), rows_through mismatches counted (mismatch); the follower parses nothing itself;
  - WATERMARK (LAB1 ruling 14:37:31Z): wm = the newest part's last fsync line wall_ns (state['last_wall'], every declared batch read)
    MINUS batch_s: feed_v2_segment.tick flushes a due batch BEFORE its fsync, so at an fsync line F every row ADDED to the buffer before
    F - batch_s is on disk; a quiet stream's wm still moves with the fsync heartbeat. Rows still in the receiver queue (BUILD2 F4) can
    come out behind it: counted per stream as late_behind_wm (LAB1 15:30:27Z) until LIVE4's 4th fsync column gives oldest_queued.
  - HOLES (LAB1 ruling 14:25:07Z): ONE source of truth, the feed's GAP marks of the raw trade stream, read by feed_v2_read.read_marks
    (kinds GAP, since the last utc_ns seen, today and yesterday's file): from_id..to_id = the missing ids inclusive (LIVE4 14:27:27Z).
    The window [t0, t1] of a mark = the exchange times of the kept trades either side, taken from this follower's own id proof on the same
    rows (the hole with the same symbol, first and last id). The own id proof is the CROSS-CHECK: a mark with no own hole after
    match_wait_s, or an own hole with no mark after match_wait_s, is counted as a BUG (counts bug_mark_only / bug_hole_only, listed in
    bugs), never silent; a mark with no own hole is still handed on, its window [utc_ns - match_wait_s, utc_ns] (conservative, named).
  take_gaps() -> [(coin, t0_us, t1_us, first_id, last_id)] of the marks resolved since the last call.
v3 text follows (its reading and watermark paragraphs are replaced by the above).
livelayer_v1_feed_v3.py (BUILD1, 22 Oct 2026) = livelayer_v1_feed_v2.py 1826f022 with ONE change, LAB1 MUST 14:25:07Z (BUILD2 F3): the
WATERMARK per stream is the receive time up to which every row is on disk = the CUT time of the newest declared batch read (its
write_wall_ns: every row added to the writer's buffer before that flush is in it or an earlier batch), never the fsync time (rows still in
the 100 ms buffer at an fsync are not on disk). A quiet stream's wm therefore stops at its last batch (its steps go STALE) until LIVE4's
writer states what is pending at each fsync (BUILD2 F4 proposal). v2 text follows.
livelayer_v1_feed_v2.py (BUILD1, 22 Oct 2026) = livelayer_v1_feed_v1.py 12ecc95b + HOLES of the raw trade stream (LAB1 RULING 14:08:49Z (1)):
per symbol, a trade id above the last id + 1 is a hole (the feed's own GAP rule, feed_v2_recv Router: ids first..last missing, raw trades
never filled live); take_gaps() -> [(coin, t0_us, t1_us, first_id, last_id)] with t0, t1 = the exchange times of the kept trades either
side, for engine.gap() (engine v6). Rows before start_ns still seed the last ids (a hole across the start is seen). An id at or below the
last is counted (id_back) and fed. The feed's GAP marks are not read here (no feed_v2_read entry yet; asked of LIVE4 14:14Z): the holes
are found on the very rows the feed's id proof saw, in the same order. v1 text follows.
livelayer_v1_feed_v1.py (BUILD1, 22 Oct 2026; ARCH_LIVE_LAYER_V3 716edd7f s3.1 adapter (b), s3.2 'a step closes when its rows are
VISIBLE'; LAB1 13:46:26Z: 'the engine follows the feed's live segments through feed_v2_read (INTERFACE_FEED_V2 59eb6f66 rows), per-stream
watermarks from the segment marks, w per stream-hour from the record'). ADAPTER (b): THE FOLLOWER of the feed's live record.

WHAT IT READS (INTERFACE_FEED_V2 rows 5, 6, 10): <root>/live/hour=<H>/<stream>.r<k>.arrow (Arrow IPC stream, one batch every 100 ms) and
its fsync log <stream>.r<k>.fsync.tsv (wall_ns, batches_through, rows_through: one line per fsync, AFTER it returned). The parts of a
stream-hour come from feed_v2_read.live_parts (the one reader's file list), in run order, hours in order.
  - A batch is read only once the fsync log DECLARES it (batches_through): never a torn tail, never a byte the writer has not made durable.
  - A part is FINISHED when a later part of the stream exists (a later r<k> or a later hour): the writer closes a file (last fsync line)
    before it opens the next, so the log is whole when the next part is seen. Bytes after a finished part's declared batches (a crash
    mid-batch) are counted (tail_bytes), never read.
  - Reading is incremental: each part keeps its byte offset; a poll reads only the new declared batches (pyarrow.ipc.read_message at the
    offset). PROPOSED for LIVE4 to take into feed_v2_read as the one reader's follow entry (read_declared_batches below); until then it
    lives here and is named in the seal's sources by sha16.
WATERMARK per stream: see the v3 note at the top (the newest declared batch's cut time; v1/v2 used the fsync time). In us for the engine.
VISIBLE and w (V3 s3.2): a row is visible at the wall_ns of the first fsync line that declares its batch. w(stream, hour H) = the p99 over
  the rows of record hour H of (visible - key time), key = exchange time T for PRICE's trades, receive time for forceOrder (A1 rule 1).
  Kept as a 1 ms histogram per stream-hour (0..120 s, last bucket open), never the rows. w_for(stream, now_ns) = w of the last WHOLE hour
  before now's hour, else the default (LAB1 to confirm, BUILD1 14:05:14Z).
ROWS (exactly adapter (a)'s dicts, livelayer_v1_tardis_v2):
  trade (feed stream 'trade', S2 raw trades; the agg stream only if LIVE4/LAB1 say so) -> dict(coin, symbol, id = t, t_ex_us = T x 1000,
    t_recv_us = recv_wall_ns // 1000, px = float(text), qty = float(text), buyer_maker = m); USDT symbols of the roster only (adapter (a)
    reads the USDT trades file only)
  liq (feed stream 'forceOrder') -> dict(coin, symbol, contract USDT|USDC, t_ex_us = T x 1000, t_recv_us, side = S, p, ap, q, z (floats of
    the texts), px_str, am_str: the texts the A1 producer's dollars read; which fields Tardis's liquidation price and amount are made from is
    LIQ_FIELDS, named, asked of LIVE4/LAB1 (DATA TIE), never guessed silently)
  The texts are feed_v2_blocks.undec(m, e): the exchange's decimal text exactly (dec/undec round trip).
  A symbol outside the roster is counted (unlisted), never fed.
NOT IN IT: no value, no bin, no step: the engine computes; no write (the follower writes nothing at all)."""
import calendar, os, sys, time
from array import array
import pyarrow as pa, pyarrow.ipc as ipc

from ll_l1_paths import FEED_CODE_DEFAULT
STREAMS_DEFAULT = {'trade': 'trade', 'liq': 'forceOrder'}
LIQ_FIELDS = {'price': 'p', 'amount': 'q'}     # Tardis liquidations price / amount from forceOrder o.p / o.q: ASKED (BUILD1 14:05Z)
HIST_MS = 120_000                               # w histogram: 1 ms buckets to 120 s, the last bucket holds every larger delay
W_DEFAULT_US = 250_000


def feed_modules(feed_code=None):
    d = feed_code or os.environ.get('LIVELAYER_FEED_CODE') or FEED_CODE_DEFAULT
    if d not in sys.path:
        sys.path.insert(0, d)
    import feed_v2_read as RD, feed_v2_blocks as BL
    return RD, BL, d


def hour_of_ns(ns):
    return time.strftime('%Y%m%d%H', time.gmtime(ns // 1_000_000_000))


def next_hour(h):
    return time.strftime('%Y%m%d%H', time.gmtime(calendar.timegm(time.strptime(h, '%Y%m%d%H')) + 3600))


class Part(object):
    """one live segment of a stream: its path, record hour and the one reader's follow state (feed_v2_read.new_state())"""
    __slots__ = ('path', 'hour', 'state')

    def __init__(self, path, hour, state):
        self.path = path; self.hour = hour; self.state = state

    @property
    def done(self):
        return self.state['done']


class Follower(object):
    """follow the feed record from start_ns: poll() -> {'trade': (rows, wm_us or None), 'liq': (rows, wm_us or None)}"""

    def __init__(self, root, roster, start_ns, streams=None, feed_code=None, w_default_us=W_DEFAULT_US, liq_fields=None,
                 batch_s=0.1, match_wait_s=10.0):
        self.RD, self.BL, self.feed_code = feed_modules(feed_code)
        if not hasattr(self.RD, 'follow_declared') or not hasattr(self.RD, 'read_marks'):
            raise ImportError('feed_v2_read in %s has no follow_declared/read_marks (LIVE4 f7321c49 or later needed): refused' % self.feed_code)
        import inspect
        if 'batch_s' not in inspect.signature(self.RD.follow_declared).parameters:
            raise ImportError('feed_v2_read in %s: follow_declared has no batch_s (LIVE4 F4 386dbf41 or later needed): refused' % self.feed_code)
        self.batch_ns = int(round(batch_s * 1e9)); self.match_ns = int(round(match_wait_s * 1e9))
        self.root = root; self.streams = dict(streams or STREAMS_DEFAULT); self.start_ns = int(start_ns)
        self.w_default = int(w_default_us); self.liq_fields = dict(liq_fields or LIQ_FIELDS)
        self.sym = {}                                      # exchange symbol -> (coin, contract)
        for coin, (usdt, usdc) in roster.items():
            self.sym[usdt] = (coin, 'USDT')
            if usdc:
                self.sym[usdc] = (coin, 'USDC')
        self.hour = {s: hour_of_ns(self.start_ns) for s in self.streams}
        self.parts = {s: [] for s in self.streams}         # every part seen, in order (finished parts keep only their counters)
        self.wm_ns = {s: None for s in self.streams}
        self.cols = {}                                     # part path -> its fsync log has the 4th column (v5)
        self.hist = {}                                     # (logical stream, hour) -> array of HIST_MS + 1 counts
        self.counts = {s: dict(rows=0, batches=0, parts=0, unlisted=0, not_usdt=0, before_start=0, tail_bytes=0, x={}, holes=0, hole_ids=0,
                               id_back=0) for s in self.streams}
        self.last_tid = {}                                 # trade symbol -> (last id, its T ms): the id proof, as the feed's Router
        self.new_gaps = []
        self.own = {}                                      # (symbol, first, last) -> (coin, t0_us, t1_us, seen_ns): own holes not yet matched
        self.marks = {}                                    # (symbol, first, last) -> (utc_ns, seen_ns): GAP marks not yet matched
        self.marks_since = None; self.bugs = []
        self.mcount = dict(marks=0, matched=0, bug_mark_only=0, bug_hole_only=0, unlisted_marks=0)

    # ------------------------------------------------------------------ files
    def _discover(self, s, now_ns):
        """the parts of stream s from its current hour up to now's hour, in order; marks every part but the newest FINISHED"""
        fs = self.streams[s]; known = {p.path for p in self.parts[s]}
        h = self.hour[s]; last = hour_of_ns(now_ns)
        while True:
            for path in self.RD.live_parts(self.root, h, fs):
                if path not in known:
                    self.parts[s].append(Part(path, h, self.RD.new_state())); known.add(path); self.counts[s]['parts'] += 1
            if h >= last:
                break
            h = next_hour(h)
        open_parts = [p for p in self.parts[s] if not p.done]
        return open_parts, (open_parts[-1] if open_parts else None)

    def _read_part(self, s, p, finished):
        """the declared batches of part p through feed_v2_read.follow_declared; finished: a later part exists, so its log is whole"""
        rows = []; st = p.state; tb0 = st['tail_bytes']; mm0 = st['mismatch']
        for wall, b in self.RD.follow_declared(p.path, st, finished=finished, batch_s=self.batch_ns / 1e9):
            rows.extend(self._rows(s, b, wall, p.hour)); self.counts[s]['batches'] += 1
        self.counts[s]['tail_bytes'] += st['tail_bytes'] - tb0; self.counts[s]['mismatch'] = self.counts[s].get('mismatch', 0) + st['mismatch'] - mm0
        if st['last_wall'] is not None:
            wm = st['wm']                                              # v5: min(last_wall - batch_s, held_ns - 1), the reader's (F4)
            if p.path not in self.cols:                                # the log's header names its columns: a 3-column log (pre F4) counted
                try:
                    with open(self.RD.fsync_log_of(p.path)) as fh:
                        self.cols[p.path] = 'oldest_held_ns' in fh.readline()
                except OSError:
                    self.cols[p.path] = None
                if self.cols[p.path] is False:
                    self.counts[s]['wm_uncapped'] = self.counts[s].get('wm_uncapped', 0) + 1     # parts whose wm has no cap
            if self.wm_ns[s] is None or wm > self.wm_ns[s]:
                self.wm_ns[s] = wm
        if finished:
            self.hour[s] = max(self.hour[s], p.hour)
        return rows

    # ------------------------------------------------------------------ rows
    def _rows(self, s, b, visible_ns, hour):
        d = b.to_pydict(); n = b.num_rows; out = []; undec = self.BL.undec; c = self.counts[s]
        hist = self.hist.get((s, hour))
        if hist is None:
            hist = self.hist[(s, hour)] = array('q', [0]) * (HIST_MS + 1)
        sym = d['symbol']; recv = d['recv_wall_ns']; T = d['T']
        for i in range(n):
            key_ns = T[i] * 1_000_000 if s == 'trade' else recv[i]        # w is the stream's: every row of the record counts
            lag_ms = (visible_ns - key_ns) // 1_000_000
            hist[min(max(lag_ms, 0), HIST_MS)] += 1
            m = self.sym.get(sym[i])
            if s == 'trade' and m is not None and m[1] == 'USDT':
                tid = int(d['t'][i]); lt = self.last_tid.get(sym[i])
                if lt is not None and tid > lt[0] + 1 and recv[i] >= self.start_ns:
                    self.own[(sym[i], lt[0] + 1, tid - 1)] = (m[0], lt[1] * 1000, int(T[i]) * 1000, visible_ns)
                    c['holes'] += 1; c['hole_ids'] += tid - lt[0] - 1
                elif lt is not None and tid <= lt[0]:
                    c['id_back'] += 1
                if lt is None or tid > lt[0]:
                    self.last_tid[sym[i]] = (tid, int(T[i]))
            if recv[i] < self.start_ns:
                c['before_start'] += 1; continue
            if m is None:
                c['unlisted'] += 1; continue
            coin, contract = m
            if s == 'trade':
                if contract != 'USDT':
                    c['not_usdt'] += 1; continue
                x = d['X'][i] if 'X' in d else ''
                c['x'][x] = c['x'].get(x, 0) + 1
                px_s = undec(d['p_m'][i], d['p_e'][i]); q_s = undec(d['q_m'][i], d['q_e'][i])
                out.append(dict(coin=coin, symbol=sym[i], id=int(d['t'][i]), t_ex_us=int(T[i]) * 1000, t_recv_us=recv[i] // 1000,
                                px=float(px_s), qty=float(q_s), buyer_maker=bool(d['m'][i])))
            else:
                pf = self.liq_fields['price']; qf = self.liq_fields['amount']
                p_s = undec(d[pf + '_m'][i], d[pf + '_e'][i]); a_s = undec(d[qf + '_m'][i], d[qf + '_e'][i])
                out.append(dict(coin=coin, symbol=sym[i], contract=contract, t_ex_us=int(T[i]) * 1000, t_recv_us=recv[i] // 1000,
                                side=d['S'][i], p=float(p_s), ap=float(p_s), q=float(a_s), z=float(a_s), px_str=p_s, am_str=a_s))
            c['rows'] += 1
        return out

    # ------------------------------------------------------------------ the poll
    def poll(self, now_ns=None):
        now_ns = time.time_ns() if now_ns is None else int(now_ns)
        res = {}
        for s in self.streams:
            open_parts, newest = self._discover(s, now_ns)
            prev = self.wm_ns[s]; rows = []
            for p in open_parts:
                rows.extend(self._read_part(s, p, finished=(p is not newest)))
            if prev is not None:                                   # LAB1 15:30:27Z: rows behind a wm already given, counted (BUILD2 F4)
                self.counts[s]['late_behind_wm'] = self.counts[s].get('late_behind_wm', 0) + sum(1 for r in rows if r['t_recv_us'] * 1000 < prev)
            wm = self.wm_ns[s]
            res[s] = (rows, None if wm is None else wm // 1000)
        self._marks(now_ns)
        return res

    def _marks(self, now_ns):
        """read the new GAP marks of the raw trade stream, match them with the own holes, hand the matched (and the timed-out) ones on"""
        fs = self.streams['trade']
        for day_ns in (now_ns - 86_400 * 1_000_000_000, now_ns):
            day = time.strftime('%Y%m%d', time.gmtime(day_ns // 1_000_000_000))
            for r in self.RD.read_marks(self.root, day, kinds=['GAP'], since_ns=self.marks_since):
                if self.marks_since is None or r['utc_ns'] > self.marks_since:
                    self.marks_since = r['utc_ns']
                if r['stream'] != fs or r['utc_ns'] < self.start_ns:
                    continue
                if r['symbol'] not in self.sym or self.sym[r['symbol']][1] != 'USDT':
                    self.mcount['unlisted_marks'] += 1; continue
                self.marks[(r['symbol'], int(r['from_id']), int(r['to_id']))] = (r['utc_ns'], now_ns); self.mcount['marks'] += 1
        for key in [k for k in self.marks if k in self.own]:
            coin, t0, t1, _ = self.own.pop(key); self.marks.pop(key)
            self.new_gaps.append((coin, t0, t1, key[1], key[2])); self.mcount['matched'] += 1
        for key in [k for k, v in self.marks.items() if now_ns - v[1] >= self.match_ns]:
            utc, _ = self.marks.pop(key); coin = self.sym[key[0]][0]
            self.new_gaps.append((coin, (utc - self.match_ns) // 1000, utc // 1000, key[1], key[2]))
            self.mcount['bug_mark_only'] += 1; self.bugs.append(('MARK_ONLY',) + key)
        for key in [k for k, v in self.own.items() if now_ns - v[3] >= self.match_ns]:
            self.own.pop(key); self.mcount['bug_hole_only'] += 1; self.bugs.append(('HOLE_ONLY',) + key)

    def take_gaps(self):
        """the holes found since the last call: [(coin, t0_us, t1_us, first_id, last_id)]"""
        g = self.new_gaps; self.new_gaps = []
        return g

    def w_us(self, s, hour):
        """p99 of (visible - key) over record hour H's rows of stream s, in us (None: no row that hour)"""
        h = self.hist.get((s, hour))
        if h is None:
            return None
        n = sum(h)
        if n == 0:
            return None
        need = -(-99 * n // 100); acc = 0
        for ms, k in enumerate(h):
            acc += k
            if acc >= need:
                return (ms + 1) * 1000          # the bucket's upper edge: never under the measured delay
        return (HIST_MS + 1) * 1000

    def w_for(self, s, now_ns):
        """w for the hour of now: the last WHOLE record hour before it, else the default"""
        h = hour_of_ns(now_ns); prev = hour_of_ns(now_ns - 3600 * 1_000_000_000)
        w = self.w_us(s, prev) if prev != h else None
        return self.w_default if w is None else w

    def release_hours_before(self, hour):
        for k in [k for k in self.hist if k[1] < hour]:
            del self.hist[k]
        for s in self.parts:
            self.parts[s] = [p for p in self.parts[s] if not (p.done and p.hour < hour)]
        keep = {p.path for s in self.parts for p in self.parts[s]}         # V1.4.1 (REVIEW_V1_4_R1 A11): a freed part's column flag is freed too
        self.cols = {k: v for k, v in self.cols.items() if k in keep}
