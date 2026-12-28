"""feed_v2_recv (team/FEED, LIVE4, 22 Oct 2026; ARCH_FEED_V3 s5.2 PROCESS LAYOUT, s5.4 CONNECTIONS, s5.5 COMPLETENESS; T1, T2, T19, T20).
B6a: CONNECTIONS, ROUTING, THE ID PROOF, THE WRITER WIRING. (B6b adds the depth chain + snapshots, the shed order + spool, health, rotation.)

- Connection(name, url): one thread per websocket (feed_v2_wsreader: the old recorder's stdlib client, byte-identical copy 07c2b4c6);
  answers pings; a silent connection (no frame for SILENT_S = 10 s) or a closed one is replaced after a 1 s back-off; every data frame goes
  to the Router with our receive time (wall ns of the chunk, monotonic ns), the connection name and its frame number.
- Router: the combined-stream envelope names the stream (btcusdt@aggTrade -> block aggTrade, ...); rows get the common fields; A/B streams
  (aggTrade, forceOrder) pass the Merge (feed_v2_dedupe); the ID PROOF per (stream, symbol): aggTrade a and trade t must step by 1; a hole
  becomes a GAP record and, for aggTrade, a REST fill through AggFill (feed_v2_rest); fields neither kept nor listed are counted (R4).
- Writers: one SegmentWriter per stream, fed from bounded queues by ONE writer thread; ticked every 20 ms; Merge.written after a flush.
- Base URL from env FEEDV2_WS_BASE (default wss://fstream.binance.com), so TEST1's fake websocket server can stand in.
NOT IN IT: no derived value; the book is the exchange's diff messages only."""
import os, time, json, queue, random, threading, collections, itertools
import pyarrow as pa, pyarrow.compute as pc, pyarrow.ipc as ipc
import feed_v2_blocks as B, feed_v2_dedupe as D, feed_v2_segment as S, feed_v2_wsreader as W

EXCH_TIME = {'aggTrade': 'T', 'trade': 'T', 'forceOrder': 'T', 'bookTicker': 'T', 'depth': 'T', 'markPrice': 'E', 'ticker': 'E', 'kline1m': 't_open',
             'openInterest': 'time', 'topLongShort': 'timestamp', 'dvol': 'timestamp', 'depthSnapshot': 'T',
             'hl_trade': 'T', 'hl_ctx': 'T', 'hl_book': 'T', 'hl_bbo': 'T'}   # = feed_v2_seal.EXCH_TIME (a test ties them)
SAMPLE_MAX = 5000                                                           # lag samples kept per stream per health period (reservoir)
OVERLAP_GRACE_S = 10.0                                                      # the rotation dedupe outlives the old connection by this much


class Samples(object):
    """a bounded reservoir of numbers per key, taken and cleared by the health writer: (n seen, p50, p99)."""
    def __init__(self, k=SAMPLE_MAX):
        self.k = k; self.v = collections.defaultdict(list); self.n = collections.Counter(); self.lock = threading.Lock()
    def add(self, key, x):
        with self.lock:
            self.n[key] += 1; v = self.v[key]
            if len(v) < self.k: v.append(x)
            else:
                j = random.randrange(self.n[key])
                if j < self.k: v[j] = x
    def take(self):
        with self.lock:
            v, n = self.v, self.n; self.v = collections.defaultdict(list); self.n = collections.Counter()
        out = {}
        for key, xs in v.items():
            xs.sort(); out[key] = {'n': n[key], 'p50': round(xs[len(xs) // 2], 1), 'p99': round(xs[min(len(xs) - 1, int(len(xs) * 0.99))], 1)}
        return out

SILENT_S = 10.0
SUFFIX = {'aggTrade': 'aggTrade', 'trade': 'trade', 'forceOrder@arr': 'forceOrder', 'bookTicker': 'bookTicker', 'depth@100ms': 'depth',
          'markPrice@1s': 'markPrice', 'kline_1m': 'kline1m', 'ticker': 'ticker'}
AB_STREAMS = ('aggTrade', 'trade', 'forceOrder')   # 23 Oct 14:20Z: bookTicker back to ONE connection a chunk (dealt, 7 x 12): its B copy
# doubled the busiest parsing in this one process (CPU 52 -> 76 pct); at 14:16Z Binance cut TRD1A/B, TRD2A (43,778 raw trade ids) while HL
# and the Mac's network were fine. B returns with DESIGN_FEED_AB_SPLIT_V1 (B in its own process). AB_WINDOW_S stays for that.        # trade on A + B too (23 Oct: TRD1 drops made raw-trade holes Binance cannot refill without a key)
# bookTicker on A + B too (the owner 09:45Z 23 Oct, LAB1: at the next planned restart): one connection kept about 84% of Tardis' BTC
# book_ticker rows (BOOK1 drops); key (symbol, u). It is the busiest A/B stream (about 2,500 rows a second), so its merge window is 30 s,
# not 120 s (twin delay p99 under 0.4 s): about 75,000 keys held instead of 300,000.
AB_WINDOW_S = {'bookTicker': 30.0}
ID_COL = {'aggTrade': 'a', 'trade': 't'}


def ws_base():
    return os.environ.get('FEEDV2_WS_BASE', 'wss://fstream.binance.com').rstrip('/')


MARKET_PATH_STREAMS = ('aggTrade', 'markPrice', 'kline1m', 'forceOrder', 'ticker')   # Binance 'Base URL Split' (legacy off 2026-04-23): served
                                                                            # ONLY on /market; /stream ACKs them and pushes nothing (the old
                                                                            # recorder's lesson, feed_live4_e5.py lines 70-112; smoke J473026)


def stream_url(names, base=None, path='/stream'):
    """names: the Binance stream names (btcusdt@aggTrade, ...) -> the combined-stream URL on path ('/stream' or '/market/stream')."""
    return '%s%s?streams=%s' % (base or ws_base(), path, '/'.join(names))


def block_of(stream_name):
    """'btcusdt@aggTrade' -> 'aggTrade'; '!forceOrder@arr' -> 'forceOrder'; unknown -> None."""
    s = stream_name.lstrip('!')
    for suf, blk in SUFFIX.items():
        if s.endswith('@' + suf) or s == suf: return blk
    return None


class Router(object):
    """route(conn, text, recv_wall_ns, recv_mono_ns, frame_seq) -> rows queued for the writer. on_gap(stream, symbol, first, last, last_good_T)."""
    def __init__(self, out, on_gap=None, on_resync=None):
        self.out = out; self.on_gap = on_gap or (lambda *a: None); self.on_resync = on_resync or (lambda *a: None)
        self.last_u = {}                                                    # depth chain per symbol (B6b): pu must equal the last u
        self.merge = {s: D.Merge(s, AB_WINDOW_S.get(s, D.WINDOW_S)) for s in AB_STREAMS}
        self.last_id = {}; self.last_T = {}; self.seq = itertools.count(1)
        self.stats = collections.Counter(); self.unlisted = collections.Counter(); self.gaps = []
        self.lock = threading.Lock()                                        # A and B threads share the merge and the id proof
        self.wall_offset_ns = 0                                             # INTERFACE_FEED_V2 #13 (T18): added to recv_wall_ns; 0 in production
        self.anchor_ns = time.time_ns() - time.monotonic_ns()               # lag = monotonic receive time on this wall anchor - exchange time
        self.lag = Samples(); self.frames_by = collections.Counter(); self.bytes_by = collections.Counter()
        self.pairs = {}; self.ov_seen = {}; self.ov_order = collections.deque()   # rotation overlap: conn -> partner; key -> conn
        self.first_live = {}

    def route(self, conn, text, recv_wall_ns, recv_mono_ns, frame_seq):
        with self.lock:
            self._route(conn, text, recv_wall_ns, recv_mono_ns, frame_seq)

    def offer_rest(self, blk, rows):
        """REST-filled rows (src rest_fill, conn REST) pass the SAME merge as the live rows (TEST1 T20, V3 s5.3 key (symbol, a)): a fill row
        whose id a live copy already brought is dropped, and a live copy arriving after its fill row is dropped as its twin."""
        with self.lock:
            m = self.merge.get(blk)
            for r in rows:
                if m is not None and m.offer(r) is None:
                    self.stats['rest_dup_' + blk] += 1; continue
                self.stats['rest_rows_' + blk] += 1
                self.out(blk, r)

    def seed_one(self, blk, sym, i, t):
        """a last id found on disk for (blk, sym): before any live row it seeds the proof; after live rows began, a hole between it and the
        first live id becomes a GAP now (MUST 6b: a symbol missing from the state file is searched in the background)."""
        k = (blk, sym)
        with self.lock:
            first = self.first_live.get(k)
            if first is None:
                if k not in self.last_id or i > self.last_id[k]: self.last_id[k] = i; self.last_T[k] = t
                return None
            if i + 1 < first:
                g = {'stream': blk, 'symbol': sym, 'first': i + 1, 'last': first - 1, 'last_good_T': t, 'seen_ns': None}
                self.gaps.append(g); self.stats['gap_' + blk] += 1; self.stats['late_seed_gap_' + blk] += 1
        if first is not None and i + 1 < first: self.on_gap(blk, sym, i + 1, first - 1, t); return (i + 1, first - 1)
        return None

    def seed_from_state(self, root):
        """MUST 6b: the last ids from <root>/state/last_ids.json (milliseconds). Returns {stream: n symbols} ({} when no file)."""
        p = os.path.join(root, 'state', 'last_ids.json')
        try:
            with open(p) as f: d = json.load(f)
        except (OSError, ValueError):
            return {}
        out = {}
        for blk, syms in d.items():
            if blk not in ID_COL: continue
            for sym, (i, t) in syms.items(): self.seed_one(blk, sym, int(i), t)
            out[blk] = len(syms)
        return out

    def seed_tail(self, root, streams=('aggTrade', 'trade')):
        """LAB1 MUST 6c (TEST1 T1): the state file is saved with each fsync, but after kill -9 the OS may hold more readable rows; the seed
        must never sit below the ids READABLE on disk. Reads the newest part of the newest live hour per stream (vectorised max per
        symbol, one batch in memory) and raises the seed to it. Returns {stream: symbols seen}."""
        import feed_v2_read as RD
        live = os.path.join(root, 'live'); out = {}
        hours = sorted((d[5:] for d in (os.listdir(live) if os.path.isdir(live) else []) if d.startswith('hour=')), reverse=True)
        for blk in streams:
            col = ID_COL[blk]; best = {}
            for h in hours:
                parts = RD.live_parts(root, h, blk)
                if not parts: continue
                for b in RD.iter_segment_batches(parts[-1]):
                    g = pa.Table.from_batches([b]).group_by('symbol').aggregate([(col, 'max'), ('T', 'max')])
                    for s, i, t in zip(g.column('symbol').to_pylist(), g.column(col + '_max').to_pylist(), g.column('T_max').to_pylist()):
                        if i is not None and (s not in best or i > best[s][0]): best[s] = (i, t)
                break                                                       # the newest part of the newest hour only
            for s, (i, t) in best.items(): self.seed_one(blk, s, i, t)
            out[blk] = len(best)
        return out

    def seed_search(self, root, wanted, max_age_h=48, now_ns=None):
        """MUST 6b background part: for {(blk, sym)} not in the state file, the newest live hours back to max_age_h, max id per symbol
        (Arrow compute per batch); each found symbol is seeded (or its hole opened). Returns {(blk, sym): (id, T)} found."""
        import feed_v2_read as RD, pyarrow.compute as pc
        live = os.path.join(root, 'live'); found = {}; now_ns = now_ns or time.time_ns()
        oldest = time.strftime('%Y%m%d%H', time.gmtime(now_ns // 10**9 - max_age_h * 3600))
        hours = sorted((d[5:] for d in (os.listdir(live) if os.path.isdir(live) else []) if d.startswith('hour=') and d[5:] >= oldest), reverse=True)
        left = set(wanted)
        for h in hours:
            if not left: break
            for blk in sorted(set(b for b, _ in left)):
                syms = sorted(s for b, s in left if b == blk); best = {}
                for p in RD.live_parts(root, h, blk):
                    for b in RD.iter_segment_batches(p):
                        m = b.filter(pc.is_in(b.column('symbol'), value_set=pa.array(syms)))
                        if m.num_rows == 0: continue
                        for s, i, t in zip(m.column('symbol').to_pylist(), m.column(ID_COL[blk]).to_pylist(), m.column('T').to_pylist()):
                            if i is not None and (s not in best or i > best[s][0]): best[s] = (i, t)
                for s, (i, t) in best.items():
                    found[(blk, s)] = (i, t); left.discard((blk, s)); self.seed_one(blk, s, i, t)
        return found

    def seed(self, root, streams=('aggTrade', 'trade')):
        """T1, T13: after a restart the id proof starts from the last ids ON DISK (the newest live hour holding the stream), so a hole across
        the restart becomes a GAP (filled, or UNFILLABLE when older than 48 h). One batch in memory at a time. Returns {stream: symbols seeded}."""
        import feed_v2_read as RD
        live = os.path.join(root, 'live'); out = {}
        hours = sorted((d[5:] for d in (os.listdir(live) if os.path.isdir(live) else []) if d.startswith('hour=')), reverse=True)
        for blk in streams:
            col = ID_COL[blk]; best = {}
            for h in hours:
                for p in RD.live_parts(root, h, blk):
                    for b in RD.iter_segment_batches(p):
                        for s, i, t in zip(b.column('symbol').to_pylist(), b.column(col).to_pylist(), b.column('T').to_pylist()):
                            if i is not None and (s not in best or i > best[s][0]): best[s] = (i, t)
                if best: break                                              # the newest hour that holds the stream
            with self.lock:
                for s, (i, t) in best.items():
                    k = (blk, s)
                    if k not in self.last_id or i > self.last_id[k]: self.last_id[k] = i; self.last_T[k] = t
            out[blk] = len(best)
        return out

    def begin_overlap(self, old, new):
        """V3 s5.4 rotation: while old and new both run, a row of a stream outside the A/B merge is kept once (key per stream, V3 s5.3)."""
        with self.lock: self.pairs[old] = new; self.pairs[new] = old

    def end_overlap(self, old, new):
        with self.lock:
            self.pairs.pop(old, None); self.pairs.pop(new, None)
            if not self.pairs: self.ov_seen.clear(); self.ov_order.clear()

    def _overlap_dup(self, blk, r, conn):
        now = r['recv_mono_ns']
        while self.ov_order and now - self.ov_order[0][0] > 120 * 10**9:
            _, k = self.ov_order.popleft(); self.ov_seen.pop(k, None)
        k = (blk,) + tuple(r[c] for c in B.BLOCKS[blk].key); c = self.ov_seen.get(k)
        if c is None:
            self.ov_seen[k] = conn; self.ov_order.append((now, k)); return False
        if c == conn: return False
        self.stats['overlap_dup_' + blk] += 1; return True

    def _route(self, conn, text, recv_wall_ns, recv_mono_ns, frame_seq):
        recv_wall_ns += self.wall_offset_ns
        try:
            env = json.loads(text, parse_float=str, parse_int=str)
        except ValueError:
            self.stats['bad_json'] += 1; return
        if not isinstance(env, dict) or 'stream' not in env or 'data' not in env:
            self.stats['no_envelope'] += 1; return                            # e.g. a subscription answer
        blk = block_of(env['stream'])
        if blk is None:
            self.stats['unknown_stream'] += 1; return
        items = env['data'] if isinstance(env['data'], list) else [env['data']]
        raw = text.encode() if isinstance(text, str) else text
        self.frames_by[blk] += 1; self.bytes_by[blk] += len(raw); et = EXCH_TIME[blk]
        for it in items:
            for f in B.unlisted(blk, it): self.unlisted[(blk, f)] += 1
            try:
                rows = B.BLOCKS[blk].parse(it)
            except (B.ParseError, KeyError, TypeError, ValueError):
                self.stats['parse_error_' + blk] += 1; continue
            for r in rows:
                r.update({'recv_wall_ns': recv_wall_ns, 'recv_mono_ns': recv_mono_ns, 'conn': conn, 'frame_seq': frame_seq,
                          'other_recv_mono_ns': None, 'arrival_seq': next(self.seq), 'write_wall_ns': None, 'src': 'ws', 'raw': raw,
                          'req_sent_ns': None, 'used_weight': None})
                if blk in self.merge:
                    r = self.merge[blk].offer(r)
                    if r is None: continue
                elif conn in self.pairs and self._overlap_dup(blk, r, conn): continue
                if r.get(et) is not None: self.lag.add(blk, (recv_mono_ns + self.anchor_ns) / 1e6 - r[et])
                if blk in ID_COL: self._prove(blk, r)
                if blk == 'depth': self._chain(r)
                self.stats['rows_' + blk] += 1
                self.out(blk, r)

    def _chain(self, r):
        """V3 s5.5: pu must equal the previous event's u; else a RESYNC (the caller asks a REST snapshot and marks it)."""
        s = r['symbol']; last = self.last_u.get(s)
        if last is not None and r['pu'] != last:
            self.stats['resync_depth'] += 1; self.on_resync(s, last, r['pu'])
        self.last_u[s] = r['u']

    def _prove(self, blk, r):
        k = (blk, r['symbol']); i = r[ID_COL[blk]]; last = self.last_id.get(k)
        if last is not None and i > last + 1:
            g = {'stream': blk, 'symbol': r['symbol'], 'first': last + 1, 'last': i - 1, 'last_good_T': self.last_T[k], 'seen_ns': r['recv_wall_ns']}
            self.gaps.append(g); self.stats['gap_' + blk] += 1; self.on_gap(blk, r['symbol'], last + 1, i - 1, self.last_T[k])
        if last is None: self.first_live.setdefault(k, i)              # MUST 6b: a late seed below it opens the hole
        if last is None or i > last:
            self.last_id[k] = i; self.last_T[k] = r['T']
        elif i < last:
            self.stats['late_id_' + blk] += 1                               # an older id after a newer one (a REST fill or a reorder)


SHED_ORDER = ('ticker', 'depth', 'bookTicker', 'markPrice')                          # V3 s5.6: shed first to last; trades, aggTrades, liquidations never
NEVER_SHED = ('aggTrade', 'trade', 'forceOrder')
DEFAULT_CAPS = {'aggTrade': 200000, 'trade': 200000, 'forceOrder': 20000, 'depth': 50000, 'bookTicker': 50000, 'markPrice': 20000, 'ticker': 20000,
                'kline1m': 5000, 'depthSnapshot': 2000, 'openInterest': 20000, 'topLongShort': 5000, 'dvol': 1000}


class Held(object):
    """LAB1 MUST 14:25:07Z (BUILD2 F4: rows held upstream came out behind the watermark). Receive stamps still HELD by a thread before their
    rows reach the writers' queue or spool: a connection's chunk while its frames are routed, a REST answer while its rows are offered.
    stamp(who) takes the stamp AND holds it under one lock; release(who) after the rows are queued; now_and_oldest() takes the fsync line's
    wall_ns and the oldest stamp under the same lock. So any stamp taken before that wall_ns is held at that moment or its rows are already
    in the queue or spool (read right after; only the writer thread takes rows out of them). Stamps are the raw clock (the T18 wall offset
    is not added: test only)."""
    def __init__(self, clock_ns=time.time_ns):
        self.lock = threading.Lock(); self.hold = {}; self.clock_ns = clock_ns

    def stamp(self, who):
        with self.lock:
            ns = self.clock_ns(); self.hold[who] = ns
        return ns

    def release(self, who):
        with self.lock: self.hold.pop(who, None)

    def now_and_oldest(self):
        with self.lock:
            return self.clock_ns(), (min(self.hold.values()) if self.hold else None)


NOT_HELD = 1 << 62                                                          # a row without recv_wall_ns never caps a watermark


class Spool(object):
    """V3 s5.6: rows of a never-shed stream that find its queue full go to the SSD: <root>/spool/<stream>/<seq>.arrow, written whole per
    chunk; drained oldest first when the queue has room; a drained chunk is MOVED to <root>/spool_done/ (never deleted here)."""
    def __init__(self, root, stream, chunk_rows=1000):
        self.dir = os.path.join(root, 'spool', stream); self.done = os.path.join(root, 'spool_done', stream)
        os.makedirs(self.dir, exist_ok=True); os.makedirs(self.done, exist_ok=True)
        self.stream = stream; self.schema = S.schema_of(stream); self.chunk_rows = chunk_rows; self.buf = []; self.buf_min = NOT_HELD
        self.rows_spooled = 0; self.bytes = 0; self.lock = threading.Lock(); self.chunk_min = {}
        left = self.chunks()                                                # chunks a previous run left: drained first, numbered after
        self.seq = itertools.count(int(left[-1].split('.')[0]) + 1 if left else 1)
        for n in left:                                                      # their oldest receive time, read once (F4: they are held rows)
            p = os.path.join(self.dir, n); self.bytes += os.path.getsize(p)
            try:
                with open(p, 'rb') as f: c = ipc.open_stream(f).read_all().column('recv_wall_ns')
                self.chunk_min[n] = pc.min(c).as_py() or 0
            except (pa.ArrowInvalid, OSError, KeyError):
                self.chunk_min[n] = 0                                       # unreadable: the oldest possible, never a watermark ahead of it
    def add(self, row):
        with self.lock:
            self.buf.append(row); self.rows_spooled += 1
            v = row.get('recv_wall_ns')
            if v is not None and v < self.buf_min: self.buf_min = v
            if len(self.buf) >= self.chunk_rows: self._write()
    def _write(self):
        if not self.buf: return
        cols = {n: [r.get(n) for r in self.buf] for n in self.schema.names}
        t = pa.table([pa.array(cols[n], type=self.schema.field(n).type) for n in self.schema.names], schema=self.schema)
        n = '%012d.arrow' % next(self.seq); p = os.path.join(self.dir, n)
        with open(p, 'xb') as f:
            w = ipc.new_stream(f, self.schema); w.write_table(t); w.close()
        self.bytes += os.path.getsize(p); self.chunk_min[n] = self.buf_min; self.buf = []; self.buf_min = NOT_HELD
    def oldest(self):
        """the oldest recv_wall_ns still in the spool (chunks + buffer), or None."""
        with self.lock:
            m = min([self.buf_min] + list(self.chunk_min.values()))
        return None if m >= NOT_HELD else m
    def flush(self):
        with self.lock: self._write()
    def chunks(self):
        return sorted(os.listdir(self.dir))
    def drain_one(self):
        """the oldest chunk's rows (list of dicts), its file moved to spool_done; [] when empty."""
        with self.lock:
            names = self.chunks()
            if not names:
                rows = self.buf; self.buf = []; self.buf_min = NOT_HELD; return rows
            p = os.path.join(self.dir, names[0])
            with open(p, 'rb') as f: rows = ipc.open_stream(f).read_all().to_pylist()
            self.bytes -= os.path.getsize(p); os.rename(p, os.path.join(self.done, names[0])); self.chunk_min.pop(names[0], None)
            return rows


class Writers(object):
    """one SegmentWriter per stream behind one queue; per-stream caps: a sheddable stream over its cap drops the row (SHED, counted);
    a never-shed stream over its cap spills to its Spool (SPOOL); a single thread drains the queue, then the spools while there is room."""
    def __init__(self, root, streams, merges=None, caps=None, marks=None, spool_max_bytes=None, seg_kw=None, held=None):
        self.held = held                                                    # F4: a shared Held, or None (no outside stamps)
        self.q = queue.Queue(); self.root = root
        self.w = {s: S.SegmentWriter(root, s, stamp=(lambda s=s: self.oldest_held(s)), **(seg_kw or {})) for s in streams}
        self.qmin = collections.defaultdict(collections.deque); self.push_n = collections.Counter(); self.pop_n = collections.Counter()
        self.spool_max_bytes = spool_max_bytes; self.fatal = None; self.wlag = Samples()
        self.blocked = False; self.last_ids = {}; self.last_ids_dirty = False; self.last_ids_t = 0.0   # MUST 6b: written ids, saved each second
        self.state_path = os.path.join(root, 'state', 'last_ids.json')
        self.caps = dict(DEFAULT_CAPS); self.caps.update(caps or {}); self.marks = marks
        self.queued = collections.Counter(); self.spools = {}
        self.merges = merges or {}; self.stop = threading.Event(); self.t = None; self.stats = collections.Counter(); self._pending = collections.defaultdict(list)
        self.qlock = threading.Lock(); self._mark_t = {}
        self.lowered = collections.defaultdict(list)                       # F4: stream -> [(push_n then, recv_wall_ns)] of earlier twins
        for st in streams:                                                  # a previous run's spool chunks: drained from the start (F4)
            d = os.path.join(root, 'spool', st)
            if st in NEVER_SHED and os.path.isdir(d) and os.listdir(d): self.spools[st] = Spool(root, st)

    def _mark(self, kind, stream, count):
        now = time.monotonic()                                               # at most one mark a second per kind and stream
        if self.marks is not None and now - self._mark_t.get((kind, stream), 0) >= 1.0:
            self._mark_t[(kind, stream)] = now; self.marks.add(kind, stream, '', '', '', count, 'queue cap %d' % self.caps.get(stream, 0))

    def put(self, stream, row):
        if self.blocked:                                                    # disk stopped: nothing more is queued (MUST 7)
            self.stats['blocked_' + stream] += 1; return
        with self.qlock:
            full = self.queued[stream] >= self.caps.get(stream, 10**9)
            if not full:                                                    # queued and its receive time registered together (F4)
                self.queued[stream] += 1; x = row.get('recv_wall_ns'); x = NOT_HELD if x is None else x
                n = self.push_n[stream]; self.push_n[stream] = n + 1; dq = self.qmin[stream]
                while dq and dq[-1][1] >= x: dq.pop()                       # a monotone queue: dq[0] is the oldest still queued
                dq.append((n, x)); self.q.put((stream, row))
        if not full: return
        if stream in NEVER_SHED:
            sp = self.spools.get(stream) or self.spools.setdefault(stream, Spool(self.root, stream))
            sp.add(row); self.stats['spool_' + stream] += 1; self._mark('SPOOL', stream, self.stats['spool_' + stream])
            if self.spool_max_bytes is not None and sum(x.bytes for x in self.spools.values()) > self.spool_max_bytes and self.fatal is None:
                self.fatal = 'SPOOL FULL %d > %d' % (sum(x.bytes for x in self.spools.values()), self.spool_max_bytes)   # V3 s5.6: exit cleanly
        else:
            self.stats['shed_' + stream] += 1; self._mark('SHED', stream, self.stats['shed_' + stream])

    def _drain_once(self, timeout=0.02):
        try:
            item = self.q.get(timeout=timeout)
        except queue.Empty:
            item = None
        while item is not None:
            s, r = item; self.w[s].add(r); self._pending[s].append(r); self.stats['rows'] += 1
            with self.qlock:
                self.queued[s] -= 1; m = self.pop_n[s]; self.pop_n[s] = m + 1; dq = self.qmin[s]
                if dq and dq[0][0] == m: dq.popleft()
            try: item = self.q.get_nowait()
            except queue.Empty: item = None
        for s, sp in list(self.spools.items()):                             # drain the spool while the stream's queue has room
            while self.queued[s] < max(1, self.caps.get(s, 10**9) // 2):    # >= 1: a cap of 1 still drains; the queue is empty at the end
                rows = sp.drain_one()
                if not rows: break
                for r in rows: self.w[s].add(r); self._pending[s].append(r); self.stats['unspooled_' + s] += 1
        for s, w in self.w.items():
            before = w.batches; w.tick()
            if w.batches != before: self._released(s)
        self.save_last_ids()

    def lower(self, stream, x):
        """F4 (MUST 8 meets the 4th column): the A/B merge gave a kept row, still queued or spooled, an earlier twin's receive time x, so the
        time registered when it was queued is too late. x caps the stream until every row queued so far is popped AND its spool is empty
        (the kept row is one of them; a row already in the SegmentWriter's buffer is read there with its new time). Called from route(),
        while the twin's own stamp is held, so no fsync line falls between."""
        if x is None: return
        with self.qlock: self.lowered[stream].append((self.push_n[stream], x))

    def oldest_held(self, s):
        """(wall_ns, oldest recv_wall_ns of stream s held outside its SegmentWriter, or None) for the fsync line (F4). Order matters: the
        Held stamps with wall_ns under its lock first, then the queue, then the spool (a row only moves forward along that path)."""
        wall, m = self.held.now_and_oldest() if self.held is not None else (time.time_ns(), None)
        sp = self.spools.get(s); o = sp.oldest() if sp is not None else None
        with self.qlock:
            dq = self.qmin.get(s)
            q = dq[0][1] if dq else NOT_HELD
            lw = self.lowered.get(s)
            if lw:
                if o is None: lw[:] = [e for e in lw if self.pop_n[s] < e[0]]   # popped and no spool: the row is in the buffer or on disk
                if lw: q = min([q] + [e[1] for e in lw])
        v = min(x for x in (m, q, o, NOT_HELD) if x is not None)
        return wall, (None if v >= NOT_HELD else v)

    def _released(self, s):
        m = self.merges.get(s); now = time.monotonic_ns()
        for r in self._pending[s]:
            if m is not None: m.written(r)
            if r.get('recv_mono_ns') is not None: self.wlag.add(s, (now - r['recv_mono_ns']) / 1e6)   # receive -> on disk, monotonic ms
            c = ID_COL.get(s)
            if c is not None and r.get(c) is not None:
                k = (s, r['symbol']); old = self.last_ids.get(k)
                if old is None or r[c] > old[0]: self.last_ids[k] = (r[c], r.get('T')); self.last_ids_dirty = True
        self._pending[s] = []

    def save_last_ids(self, force=False):
        """LAB1 B7 MUST 6b: <root>/state/last_ids.json = {stream: {symbol: [id, T]}} of rows ON DISK, rewritten whole (temp + replace) at most
        once a second, so a restart seeds the id proof in milliseconds."""
        now = time.monotonic()
        if not self.last_ids_dirty or (not force and now - self.last_ids_t < 1.0): return False
        out = {}
        for (s, sym), (i, t) in self.last_ids.items(): out.setdefault(s, {})[sym] = [i, t]
        os.makedirs(os.path.dirname(self.state_path), exist_ok=True)
        tmp = '%s.new_%d' % (self.state_path, os.getpid())
        with open(tmp, 'w') as f: json.dump(out, f, sort_keys=True); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, self.state_path); self.last_ids_dirty = False; self.last_ids_t = now
        return True

    def run(self):
        try:
            while not self.stop.is_set(): self._drain_once()
            self._drain_once(timeout=0)
        except OSError as e:                                                # ENOSPC and friends: the caller exits cleanly (T14)
            self.fatal = self.fatal or 'WRITE ERROR %s' % e
        except Exception as e:                                              # LAB1 B7 MUST 1: told, never silent
            self.fatal = self.fatal or 'WRITER ERROR %r' % e
        for s, w in self.w.items():
            try: w.close(); self._released(s)
            except OSError as e: self.fatal = self.fatal or 'WRITE ERROR %s' % e
        try: self.save_last_ids(force=True)
        except OSError as e: self.fatal = self.fatal or 'WRITE ERROR %s' % e

    def start(self):
        self.t = threading.Thread(target=self.run, daemon=True, name='writers'); self.t.start(); return self

    def close(self):
        self.stop.set()
        if self.t: self.t.join(timeout=10)


class Connection(object):
    """one websocket in its own thread; reconnects forever until stop(); counts connects, drops, silent replacements."""
    def __init__(self, name, url, router, silent_s=SILENT_S, backoff_s=1.0, client=W.BulkWebSocket, rotate_s=None, overlap_s=60.0,
                 on_open=None, on_successor=None, wrap=None, held=None):
        self.name = name; self.url = url; self.router = router; self.silent_s = silent_s; self.backoff_s = backoff_s; self.client = client
        self.rotate_s = rotate_s; self.overlap_s = overlap_s; self.on_open = on_open; self.on_successor = on_successor or (lambda c: None)
        self.stopped = threading.Event(); self.t = None; self.ws = None; self.frames = 0
        self.stats = collections.Counter(); self.born = time.monotonic(); self.successor = None; self.handed_at = None; self.retired = False
        self.drop_why = collections.Counter(); self.drop_log = collections.deque(maxlen=20)
        self.last_error = None; self.wrap = wrap                            # a raw /ws stream: its frames get the combined envelope
        self.held = held                                                    # F4: the chunk's stamp is held until its frames are routed

    def _rotate_check(self):
        """V3 s5.4: at rotate_s a successor (the name with ~ toggled) starts beside this one; this one retires once the successor has a
        frame and overlap_s passed; the router keeps each row once meanwhile and OVERLAP_GRACE_S after."""
        now = time.monotonic()
        if self.rotate_s is None or self.retired: return
        if self.successor is None and now - self.born >= self.rotate_s:
            nm = self.name[:-1] if self.name.endswith('~') else self.name + '~'
            self.successor = Connection(nm, self.url, self.router, self.silent_s, self.backoff_s, self.client, self.rotate_s, self.overlap_s,
                                        self.on_open, self.on_successor, self.wrap, self.held)
            self.router.begin_overlap(self.name, nm); self.handed_at = now; self.stats['rotations'] += 1
            self.successor.start(); self.on_successor(self.successor)
        elif self.successor is not None and self.successor.frames > 0 and now - self.handed_at >= self.overlap_s:
            self.retired = True; self.stopped.set()
            old, new = self.name, self.successor.name
            t = threading.Timer(OVERLAP_GRACE_S, self.router.end_overlap, args=(old, new)); t.daemon = True; t.start()

    def _one_session(self):
        ws = self.client(self.url, recv_timeout=1.0).connect(); self.ws = ws; self.stats['connects'] += 1
        if self.on_open is not None: self.on_open(ws)                      # e.g. Deribit's JSON-RPC subscribe
        last = time.monotonic(); chunk = ws.take_first_chunk()
        while not self.stopped.is_set():
            self._rotate_check()
            if self.stopped.is_set(): break
            if not chunk:
                chunk = ws.recv_chunk()
            if chunk:
                wall = self.held.stamp(self.name) if self.held is not None else ws.last_recv_ns   # F4: stamped and held at once
                mono = time.monotonic_ns(); last = time.monotonic()
                try:
                    for op, payload in ws.decode(chunk):
                        if op == W.OP_PING: ws.pong(payload); continue
                        if op == W.OP_CLOSE: raise W.WsClosed('close frame %r' % bytes(payload[:120]))   # code + reason, for drop_why
                        if op in (W.OP_TEXT, W.OP_BIN):
                            self.frames += 1; text = payload.decode('utf-8', 'replace')
                            if self.wrap: text = '{"stream":"%s","data":%s}' % (self.wrap, text)
                            self.router.route(self.name, text, wall, mono, self.frames)
                finally:
                    if self.held is not None: self.held.release(self.name)
                chunk = b''
            elif time.monotonic() - last > self.silent_s:
                self.stats['silent_replaced'] += 1; raise W.WsClosed('silent %.0f s' % self.silent_s)

    def run(self):
        while not self.stopped.is_set():
            try:
                self._one_session()
            except (OSError, W.WsClosed, ValueError) as e:
                self.stats['drops'] += 1; self._why(e)
            except Exception as e:                                          # LAB1 B7 MUST 1: an odd frame never kills the thread
                self.stats['drops'] += 1; self.stats['errors_unknown'] += 1; self._why(e)
            finally:
                if self.ws is not None:
                    try: self.ws.close()
                    except Exception: pass
                    self.ws = None
            if not self.stopped.is_set(): self.stopped.wait(self.backoff_s)

    def _why(self, e):
        """every drop keeps its reason (shadow 22 Oct 16:46Z: TRD1 and BOOK1 dropped, no reason kept): last_error, a count per kind
        (the exception type and, for a close frame, its first bytes), and the last 20 (utc, reason) for the health file."""
        self.last_error = repr(e)[:200]
        k = type(e).__name__ + (':' + str(e)[:40] if isinstance(e, W.WsClosed) else '')
        self.drop_why[k] += 1
        self.drop_log.append((time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), self.last_error))

    def start(self):
        self.t = threading.Thread(target=self.run, daemon=True, name='conn-' + self.name); self.t.start(); return self

    def stop(self):
        self.stopped.set()
        if self.ws is not None:
            try: self.ws.close()
            except Exception: pass
        if self.t: self.t.join(timeout=5)
