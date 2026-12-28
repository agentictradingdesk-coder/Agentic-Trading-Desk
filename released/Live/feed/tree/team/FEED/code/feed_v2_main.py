#!/usr/bin/env python3
"""feed_v2_main (team/FEED, LIVE4, 22 Oct 2026; ARCH_FEED_V3 79bfb3be s2, s5.2-s5.8; INTERFACE_FEED_V2 rows 1-3, 5, 7-9, 13, 16; PAPER F258).

THE RECORDER'S ENTRY POINT (B7).
  record: python3 -B code/feed_v2_main.py record --settings <settings.json>
  seal:   python3 -B code/feed_v2_main.py seal --settings <settings.json> --hour YYYYMMDDHH [--streams a,b]

record, in one process (V1 of B7: threads; LAB1 reviews the split into one process per connection group after T16 measures the GIL):
- ONE WRITER: an exclusive flock on lock_path; a second start prints exactly 'already running' and exits 0 (T11).
- websocket connections planned from the symbols (feed_v2_recv.Connection; aggTrade and forceOrder on A and B, the rest single), rotated
  every rotate_s (staggered 20 s apart) with overlap_s overlap (T5); Deribit DVOL on its own connection with a JSON-RPC subscribe.
- the REST lane thread (one weight budget): aggTrade fills, depth snapshots on a broken chain, OI every oi_period_s for the lab coins,
  top long/short every ls_period_s (one request per symbol in flight).
- the writer thread (feed_v2_recv.Writers): shed order + spool; the spool over spool_max_bytes exits cleanly (V3 s5.6).
- HEALTH every health_period_s to <health_dir>/health_<day>.jsonl (V3 s5.8); ALARMS to <health_dir>/alarms_<day>.tsv.
- GUARDS every guard_period_s: disk (DISK LOW alarm; DISK STOP: writers closed, recording stops, the process waits holding the lock and
  exits 0 once free space is back above disk_alarm_bytes: no crash loop, T14), RAM (RAM CEILING alarm, clean exit 0), a write error.
- ROSTER: with roster_dir and no symbols, the newest ROSTER_<YYYYMMDD>.csv dated today or before gives the symbols; a newer file landing
  is marked ROSTER and the process exits 0 so launchd starts it on the new list (the list files are already unions: never drop).
- THE SEALER: each hour H is sealed by a child 'seal' process at nice 10 once H end + 60 s (the late cutoff) + seal_grace_s passed.
- wall_offset_file (T18 only): an integer ns offset added to recv_wall_ns, read at start and every health period.
- SIGTERM / SIGINT / run_s: clean stop (connections closed, queues drained, segments closed and fsynced), exit 0.
seal: every stream (or --streams) of hour H through feed_v2_seal.seal_hour; an hour already in the day's MANIFEST is skipped.
NOT IN IT: no derived value, no strategy, nothing about the old recorder."""
import os, sys, json, time, fcntl, shutil, signal, argparse, hashlib, calendar, threading, subprocess, collections, glob

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import feed_v2_blocks as B, feed_v2_recv as V, feed_v2_rest as RS, feed_v2_marks as MK, feed_v2_segment as S  # noqa: E402

GB = 1 << 30
DEFAULTS = {
    'root': None, 'symbols': [], 'lab_coins': None, 'roster_dir': None, 'lock_path': None, 'health_dir': None,
    'batch_s': 0.1, 'batch_bytes': 1 << 20, 'fsync_s': 0.8, 'rotate_s': 82800, 'overlap_s': 60, 'silent_s': 10,
    'fill_max_age_s': 172800, 'dedupe_window_s': 120, 'queue_caps': {}, 'disk_alarm_bytes': 100 * GB, 'disk_stop_bytes': 20 * GB,
    'ram_ceiling_mb': 1024, 'health_period_s': 60, 'weight_hold': 2000, 'weight_ceil': 2300, 'seal_grace_s': 60, 'seal': True,
    'ws_base': None, 'rest_base': None, 'wall_offset_file': None,
    # B7 additions (INTERFACE_FEED_V2 row 17): defaults are production
    'ws_streams': ['aggTrade', 'trade', 'forceOrder', 'bookTicker', 'depth', 'markPrice', 'kline1m', 'ticker'],
    'chunks': {'aggTrade': 20, 'trade': 20, 'bookTicker': 12, 'depth': 10, 'markPrice': 50, 'kline1m': 50, 'ticker': 100},
    'oi_period_s': 10, 'ls_period_s': 300, 'snapshot_period_s': 3600, 'snapshot_first_s': 300, 'dvol': True, 'dvol_base': 'wss://www.deribit.com/ws/api/v2', 'dvol_indexes': ['btc_usd', 'eth_usd'],
    'spool_max_bytes': 5 * GB, 'guard_period_s': 5, 'run_s': None,
    'rotate_stagger_s': 20, 'seal_retry_s': 600, 'seal_tries': 3, 'silent_periods': 2,
    'silent_s_sparse': 120, 'silent_periods_sparse': 10,
    'lab_coins_file': None,                                                 # LAB1 MUST 9: the lab's coins; recorded = roster UNION this list                                                 # forceOrder: quiet for minutes is normal (smoke 2: 10 replacements in 600 s)
}
SILENT_EXEMPT = ('openInterest', 'topLongShort', 'depthSnapshot')       # polled or on demand (LAB1 MUST 10: forceOrder is NOT exempt)
SPARSE_STREAMS = ('forceOrder',)                                           # rings after silent_periods_sparse periods instead
ENV = {'FEEDV2_WS_BASE': 'ws_base', 'FEEDV2_REST_BASE': 'rest_base', 'FEEDV2_ROOT': 'root', 'FEEDV2_SYMBOLS': 'symbols'}
SUFFIX = {'aggTrade': '@aggTrade', 'trade': '@trade', 'bookTicker': '@bookTicker', 'depth': '@depth@100ms', 'markPrice': '@markPrice@1s', 'ticker': '@ticker',
          'kline1m': '@kline_1m'}
SHORT = {'aggTrade': 'AGG', 'trade': 'TRD', 'bookTicker': 'BOOK', 'depth': 'DEP', 'markPrice': 'MARK', 'kline1m': 'KL', 'ticker': 'TICK'}
PATH_KEYS = ('root', 'lock_path', 'health_dir', 'roster_dir', 'wall_offset_file', 'ws_base', 'rest_base', 'dvol_base', 'run_s')
CODE_FILES = ('feed_v2_blocks.py', 'feed_v2_segment.py', 'feed_v2_read.py', 'feed_v2_seal.py')


class SettingsError(ValueError):
    pass


def roster_symbols(roster_dir, today):
    """the newest ROSTER_<YYYYMMDD>.csv with a date <= today (YYYYMMDD) -> (file name, [binance_symbol])."""
    files = sorted(f for f in os.listdir(roster_dir) if f.startswith('ROSTER_') and f.endswith('.csv') and f[7:15].isdigit() and f[7:15] <= today)
    if not files: raise SettingsError('no ROSTER_<date>.csv on or before %s in %s' % (today, roster_dir))
    syms = []; header = None
    for line in open(os.path.join(roster_dir, files[-1])):
        if not line.strip() or line.startswith('#'): continue
        cells = line.rstrip('\n').split(',')
        if header is None: header = cells; i = header.index('binance_symbol'); continue
        syms.append(cells[i].strip().upper())
    return files[-1], syms


def read_symbol_list(path):
    """a list file: one symbol per line, or a CSV whose header has binance_symbol (or symbol); lines starting # skipped."""
    out = []; col = None
    for line in open(path):
        t = line.strip()
        if not t or t.startswith('#'): continue
        cells = [c.strip() for c in t.split(',')]
        low = [c.lower() for c in cells]
        if col is None and any(c in ('binance_symbol', 'symbol') for c in low):     # a header row, one column or many
            col = low.index('binance_symbol') if 'binance_symbol' in low else low.index('symbol'); continue
        x = (cells[col] if col is not None else cells[0]).upper()
        if x and x not in out: out.append(x)
    return out


def union_symbols(roster, lab):
    """roster order first, then the lab's coins not in it: never fewer than the lab reads (MUST 9)."""
    return list(roster) + [x for x in lab if x not in set(roster)]


def load_settings(path, env=None, today=None):
    env = os.environ if env is None else env
    with open(path) as f: user = json.load(f)
    unknown = sorted(set(user) - set(DEFAULTS))
    if unknown: raise SettingsError('unknown settings keys: %s' % ', '.join(unknown))
    s = json.loads(json.dumps(DEFAULTS)); s.update(user)
    for k, key in ENV.items():
        if env.get(k): s[key] = env[k].split(',') if key == 'symbols' else env[k]
    if not s['root']: raise SettingsError('root is required')
    s['root'] = os.path.abspath(s['root'])
    s['lock_path'] = s['lock_path'] or os.path.join(s['root'], 'feed_v2.lock')
    s['health_dir'] = s['health_dir'] or os.path.join(s['root'], 'health')
    caps = dict(V.DEFAULT_CAPS); caps.update(s['queue_caps'] or {}); s['queue_caps'] = caps
    s['roster_file'] = None
    if not s['symbols'] and s['roster_dir']:
        s['roster_file'], s['symbols'] = roster_symbols(s['roster_dir'], today or time.strftime('%Y%m%d', time.gmtime()))
    s['symbols'] = [x.strip().upper() for x in s['symbols'] if x.strip()]
    s['lab_list'] = []
    if s['lab_coins_file']:
        s['lab_list'] = read_symbol_list(s['lab_coins_file'])
        if not s['lab_list']: raise SettingsError('lab_coins_file %s holds no symbol' % s['lab_coins_file'])
        s['symbols'] = union_symbols(s['symbols'], s['lab_list'])
        if s['lab_coins'] is None: s['lab_coins'] = list(s['lab_list'])
    if not s['symbols']: raise SettingsError('no symbols (settings symbols, FEEDV2_SYMBOLS or roster_dir)')
    s['lab_coins'] = [x.upper() for x in (s['lab_coins'] if s['lab_coins'] is not None else s['symbols'])]
    if s['rotate_s']:                                                       # LAB1 12:52:09Z SHOULD: no rotation churn
        n_conn = len(plan(s)) + (1 if s['dvol'] else 0)                         # the real count (LAB1 14:08:49Z SHOULD)
        lo = float(s['rotate_s']) - float(s['rotate_stagger_s']) * (n_conn - 1)
        if lo < 3 * float(s['overlap_s']):
            raise SettingsError('rotate_s %s with rotate_stagger_s %s gives a rotation under 3 x overlap_s for some connection: lower the stagger or raise rotate_s' % (s['rotate_s'], s['rotate_stagger_s']))
    bad = [x for x in s['ws_streams'] if x not in SUFFIX and x != 'forceOrder']
    if bad: raise SettingsError('unknown ws_streams: %s' % bad)
    return s


def plan(settings):
    """-> [(conn name, url, [stream names])]: A + B for the V.AB_STREAMS (aggTrade, trade, bookTicker by chunk; forceOrder all-market), one
    connection per chunk else."""
    base = (settings['ws_base'] or V.ws_base()).rstrip('/'); syms = settings['symbols']; out = []
    for st in settings['ws_streams']:
        if st == 'forceOrder':                                              # raw /market/ws stream, wrapped into the envelope on receipt
            for ab in 'AB': out.append(('FORCE' + ab, base + '/market/ws/!forceOrder@arr', ['!forceOrder@arr'], '!forceOrder@arr'))
            continue
        path = '/market/stream' if st in V.MARKET_PATH_STREAMS else '/stream'
        n = max(1, int(settings['chunks'].get(st, 20)))
        parts = max(1, -(-len(syms) // n)); q, r = divmod(len(syms), parts)  # balanced: 84 by 20 -> 17,17,17,17,16, never a tiny last chunk
        bounds = [i * q + min(i, r) for i in range(parts + 1)]                # (22 Oct: a 4-coin chunk 5 went quiet for 10 s at night, A and B)
        for i in range(parts):
            part = syms[i::parts] if st in DEALT else syms[bounds[i]:bounds[i + 1]]
            names = [x.lower() + SUFFIX[st] for x in part]
            if not names: continue
            for ab in ('AB' if st in V.AB_STREAMS else ('',)):
                out.append(('%s%d%s' % (SHORT[st], i + 1, ab), V.stream_url(names, base, path), names, None))
    return out


# 23 Oct 11:35Z: BOOK1 (the roster's first 17 coins, BTC and ETH among them) carried 1,371 rows/s, 3.6 x BOOK2, and Binance cut it
# 12 times in 3 h ('Connection to remote host was lost'); BOOK2-5 never. A DEALT stream gives coin i to chunk i % parts (hour 10:
# max 665 rows/s at 5 chunks), and bookTicker goes to 12 coins a chunk (7 chunks).
DEALT = ('bookTicker',)
TRADE_STREAMS = ('aggTrade', 'trade')
SILENT_FEW_COINS, SILENT_FEW_S = 15, 60


def silent_for(s, name, streams):
    """the quiet bar of one connection: a trade connection with few coins can be quiet for 10 s at night with nothing wrong (22 Oct:
    AGG5A, AGG5B, TRD5 dropped together 4 times, a 1-id GAP each time); under SILENT_FEW_COINS coins it waits SILENT_FEW_S."""
    trade = any(x.endswith(SUFFIX[t]) for t in TRADE_STREAMS for x in streams)
    return max(s['silent_s'], SILENT_FEW_S) if trade and len(streams) < SILENT_FEW_COINS else s['silent_s']


def code_sha16():
    h = hashlib.sha256()
    for f in CODE_FILES: h.update(open(os.path.join(HERE, f), 'rb').read())
    return h.hexdigest()[:16]


def seal_settings_json(settings):
    return json.dumps({k: v for k, v in sorted(settings.items()) if k not in PATH_KEYS}, sort_keys=True)


def hour_start_ms(H):
    return calendar.timegm(time.strptime(H, '%Y%m%d%H')) * 1000


def seal_marker(root, H):
    """written by 'seal' when EVERY stream of hour H sealed without an error (LAB1 B7 MUST 2: the scheduler's proof the hour is done)."""
    return os.path.join(root, 'sealed', 'day=%s' % H[:8], 'SEALED_%s.ok' % H)


def sealed_hours(root, day, stream):
    p = os.path.join(root, 'sealed', 'day=%s' % day, 'MANIFEST.tsv')
    if not os.path.exists(p): return set()
    return set(l.split('\t')[1] for l in open(p).read().splitlines()[1:] if l.split('\t')[0] == stream and l.split('\t')[2] == 'main')


def cmd_seal(settings, H, streams=None):
    import feed_v2_seal as SL
    streams = streams or list(B.BLOCKS)
    sj = seal_settings_json(settings); cs = code_sha16(); spill = os.path.join(settings['root'], 'spill'); res = []
    for st in streams:
        if st not in B.BLOCKS: raise SettingsError('unknown stream %s' % st)
        if H in sealed_hours(settings['root'], H[:8], st):
            print('SEAL %s %s already sealed (MANIFEST)' % (st, H)); continue
        o = SL.seal_hour(settings['root'], st, H, sj, cs, spill)
        print('SEAL %s %s rows %d late %s parts %d' % (st, H, o['rows'], json.dumps(o['late'], sort_keys=True), len(o['parts'])))
        res.append(o)
    if streams == list(B.BLOCKS):
        m = seal_marker(settings['root'], H); os.makedirs(os.path.dirname(m), exist_ok=True)
        with open(m, 'w') as f: f.write('%s\t%s\tall %d streams\n' % (time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), cs, len(streams)))
        print('SEALED %s all streams (marker %s)' % (H, os.path.relpath(m, settings['root'])))
    return res


def rss_mb(pid=None):
    try:
        out = subprocess.run(['ps', '-o', 'rss=', '-p', str(pid or os.getpid())], capture_output=True, text=True, timeout=5).stdout.strip()
        return round(int(out) / 1024.0, 1)
    except Exception:
        return None


def open_files():
    for d in ('/dev/fd', '/proc/self/fd'):
        try: return len(os.listdir(d))
        except OSError: continue
    return None


class RpcRouter(object):
    """Deribit DVOL: a JSON-RPC subscription message -> dvol rows (feed_v2_blocks); a rotation twin (same index_name, timestamp) dropped."""
    def __init__(self, out, wall_offset=lambda: 0):
        self.out = out; self.wall_offset = wall_offset; self.seen = collections.OrderedDict(); self.stats = collections.Counter()
        self.lag = V.Samples(); self.anchor_ns = time.time_ns() - time.monotonic_ns(); self.seq = 0
        self.lock = threading.Lock(); self.frames_by = collections.Counter(); self.bytes_by = collections.Counter()

    def begin_overlap(self, old, new): pass
    def end_overlap(self, old, new): pass

    def route(self, conn, text, recv_wall_ns, recv_mono_ns, frame_seq):
        if 'deribit_volatility_index' not in text or '"subscription"' not in text:
            self.stats['other'] += 1; return
        try: rows = B.parse('dvol', text)
        except (B.ParseError, KeyError, TypeError, ValueError): self.stats['parse_error_dvol'] += 1; return
        with self.lock:
            self.frames_by['dvol'] += 1; self.bytes_by['dvol'] += len(text)
            for r in rows:
                k = (r['index_name'], r['timestamp'])
                if k in self.seen: self.stats['dup_dvol'] += 1; continue
                self.seen[k] = 1
                if len(self.seen) > 2000: self.seen.popitem(last=False)
                self.seq += 1
                r.update({'recv_wall_ns': recv_wall_ns + self.wall_offset(), 'recv_mono_ns': recv_mono_ns, 'conn': conn, 'frame_seq': frame_seq,
                          'other_recv_mono_ns': None, 'arrival_seq': self.seq, 'write_wall_ns': None, 'src': 'ws', 'raw': text.encode(),
                          'req_sent_ns': None, 'used_weight': None})
                self.lag.add('dvol', (recv_mono_ns + self.anchor_ns) / 1e6 - r['timestamp']); self.stats['rows_dvol'] += 1
                self.out('dvol', r)


class Poller(object):
    """OI and top long/short through the lane: one request per (kind, symbol) in flight; rows src='rest_poll'."""
    def __init__(self, lane, put, kind, stream, path_fmt, period_s):
        self.lane = lane; self.put = put; self.kind = kind; self.stream = stream; self.path_fmt = path_fmt; self.period_s = period_s
        self.inflight = set(); self.next_at = 0.0; self.stats = collections.Counter()

    def due(self, now, symbols):
        if now < self.next_at: return
        self.next_at = now + self.period_s
        for s in symbols:
            if s in self.inflight: self.stats['skipped_inflight'] += 1; continue
            self.inflight.add(s); self.lane.submit(self.kind, self.path_fmt % s, self._answer(s))

    def _answer(self, sym):
        def cb(status, body, meta):
            self.inflight.discard(sym)
            if status != 200: self.stats['http_%s' % status] += 1; return
            try: rows = B.parse(self.stream, body)
            except (B.ParseError, KeyError, TypeError, ValueError): self.stats['parse_error'] += 1; return
            for r in rows:
                r.update({'src': 'rest_poll', 'conn': 'REST', 'raw': body.encode() if isinstance(body, str) else body}); r.update(RS.meta_cols(meta))
                self.put(self.stream, r); self.stats['rows'] += 1
        return cb


class Recorder(object):
    def __init__(self, settings, settings_path=None):
        self.s = settings; self.settings_path = settings_path; self.root = settings['root']
        self.stop_ev = threading.Event(); self.exit_reason = None; self.lock_fd = None
        self.conns = []; self.conns_lock = threading.Lock(); self.sealing = None; self.seal_queue = []; self.alarm_last = {}
        self.disk_stopped = False; self.cpu0 = None; self.lane_t = None
        self.seal_state = {}; self.seal_failed = []; self.silent_n = collections.Counter(); self.err_seen = {}

    # ------------------------------------------------------------------ the one-writer lock
    def take_lock(self):
        os.makedirs(os.path.dirname(self.s['lock_path']) or '.', exist_ok=True)
        fd = os.open(self.s['lock_path'], os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            os.close(fd); return False
        os.ftruncate(fd, 0); os.write(fd, ('%d\n' % os.getpid()).encode()); self.lock_fd = fd
        return True

    # ------------------------------------------------------------------ alarms and health
    def alarm(self, kind, text, every_s=0):
        now = time.time()
        if every_s and now - self.alarm_last.get(kind, 0) < every_s: return
        self.alarm_last[kind] = now
        os.makedirs(self.s['health_dir'], exist_ok=True)
        p = os.path.join(self.s['health_dir'], 'alarms_%s.tsv' % time.strftime('%Y-%m-%d', time.gmtime(now)))
        new = not os.path.exists(p)
        with open(p, 'a') as f:
            if new: f.write('utc_ns\tkind\ttext\n')
            f.write('%d\t%s\t%s\n' % (time.time_ns(), kind, text))
        print('ALARM %s %s' % (kind, text), flush=True)

    def read_offset(self):
        p = self.s['wall_offset_file']
        if not p: return 0
        try: return int(open(p).read().strip() or 0)
        except (OSError, ValueError): return 0

    def health(self):
        now = time.time(); t = os.times(); cpu = None
        if self.cpu0 is not None:
            dt = now - self.cpu0[0]
            if dt > 0: cpu = round(100.0 * ((t.user + t.system) - self.cpu0[1]) / dt, 1)
        self.cpu0 = (now, t.user + t.system)
        lag = self.router.lag.take(); lag.update(self.rpc.lag.take()); wl = self.writers.wlag.take()
        period = float(self.s['health_period_s'])
        frames = collections.Counter(self.router.frames_by); frames.update(self.rpc.frames_by)
        nbytes = collections.Counter(self.router.bytes_by); nbytes.update(self.rpc.bytes_by)
        last = getattr(self, '_last_counts', ({}, {})); self._last_counts = (dict(frames), dict(nbytes))
        streams = {}
        for st in self.writers.w:
            streams[st] = {'queued': self.writers.queued[st], 'cap': self.writers.caps.get(st),
                           'frames_s': round((frames[st] - last[0].get(st, 0)) / period, 2), 'bytes_s': round((nbytes[st] - last[1].get(st, 0)) / period, 1),
                           'rows_written': self.writers.w[st].rows, 'lag_ms': lag.get(st), 'write_lag_ms': wl.get(st),
                           'shed': self.writers.stats['shed_' + st], 'spooled': self.writers.stats['spool_' + st],
                           'unspooled': self.writers.stats['unspooled_' + st]}
        with self.conns_lock:
            self.conns = [c for c in self.conns if not (c.retired and c.t is not None and not c.t.is_alive())]   # retired + ended: gone
            cs = list(self.conns)
        conns = {}
        for c in cs:
            conns[c.name] = {'frames': c.frames, 'connects': c.stats['connects'], 'drops': c.stats['drops'], 'silent': c.stats['silent_replaced'],
                             'rotations': c.stats['rotations'], 'retired': c.retired, 'errors': c.stats['errors_unknown'],
                             'drop_why': dict(c.drop_why), 'last_error': c.last_error}
        for st, v in streams.items():                                      # LAB1 B7 SHOULD (a): a stream with no frame for n periods
            if st in SILENT_EXEMPT or (st == 'dvol' and not self.s['dvol']): continue
            self.silent_n[st] = self.silent_n[st] + 1 if v['frames_s'] == 0 else 0
            lim = self.s['silent_periods_sparse'] if st in SPARSE_STREAMS else self.s['silent_periods']
            if self.silent_n[st] >= lim:
                self.alarm('SILENT_' + st, 'STREAM SILENT %s: 0 frames over %d health periods' % (st, self.silent_n[st]), every_s=600)
                if self.silent_n[st] == lim: self.marks_safe('SILENT', stream=st, count=self.silent_n[st])
        merges = {st: dict(m.stats, jitter=m.jitter()) for st, m in self.router.merge.items()}
        try: free = shutil.disk_usage(self.root).free
        except OSError: free = None
        row = {'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now)), 'pid': os.getpid(), 'rss_mb': rss_mb(), 'cpu_pct': cpu,
               'open_files': open_files(), 'disk_free_bytes': free, 'streams': streams, 'conns': conns, 'merge': merges,
               'router': dict(self.router.stats), 'unlisted': {'%s.%s' % k: v for k, v in self.router.unlisted.items()},
               'rest': dict(self.lane.stats, queued=len(self.lane.q)), 'fills_open': sum(1 for g in self.fill.gaps if g['status'] == 'OPEN'),
               'resync': {'asked': self.resync.asked, 'coalesced': self.resync.coalesced, 'scheduled': getattr(self.resync, 'scheduled_asked', 0)}, 'marks': dict(self.marks.counts),
               'spool_bytes': sum(x.bytes for x in self.writers.spools.values()), 'wall_offset_ns': self.router.wall_offset_ns,
               'ntp_offset_ms': None, 'symbols': len(self.s['symbols']), 'roster_file': self.s.get('roster_file'),
               'sealing': self.sealing[0] if self.sealing else None, 'disk_stopped': self.disk_stopped,
               'seal_queue': list(self.seal_queue), 'seal_failed': list(self.seal_failed), 'exits_today': self.exits_today(now)}
        os.makedirs(self.s['health_dir'], exist_ok=True)
        with open(os.path.join(self.s['health_dir'], 'health_%s.jsonl' % time.strftime('%Y-%m-%d', time.gmtime(now))), 'a') as f:
            f.write(json.dumps(row, sort_keys=True) + '\n')
        return row

    def exits_path(self, ns_s):
        return os.path.join(self.s['health_dir'], 'exits_%s.tsv' % time.strftime('%Y-%m-%d', time.gmtime(ns_s)))

    def exits_today(self, now):
        p = self.exits_path(now)
        try: return max(0, sum(1 for _ in open(p)) - 1)
        except OSError: return 0

    def log_exit(self, reason):
        """LAB1 B7 MUST 3: exits per day are counted (each exit loses about 10 s of liquidations): <health_dir>/exits_<day>.tsv."""
        try:
            p = self.exits_path(time.time()); new = not os.path.exists(p)
            with open(p, 'a') as f:
                if new: f.write('utc_ns\tpid\treason\n')
                f.write('%d\t%d\t%s\n' % (time.time_ns(), os.getpid(), reason.replace('\t', ' ')))
            self.marks_safe('EXIT', detail=reason.replace('\t', ' ').replace('\n', ' ')[:150])
        except OSError: pass

    # ------------------------------------------------------------------ guards
    def guard(self):
        """-> an exit reason, or None. DISK STOP stops recording but keeps the process (no crash loop)."""
        try: free = shutil.disk_usage(self.root).free
        except OSError: free = None
        if free is not None:
            if free < self.s['disk_stop_bytes'] and not self.disk_stopped:
                self.alarm('DISK', 'DISK STOP %d < %d' % (free, self.s['disk_stop_bytes'])); self.marks_safe('DISK', detail='stop free %d' % free)
                self.stop_recording(); self.disk_stopped = True
            elif free < self.s['disk_alarm_bytes']:
                self.alarm('DISK', 'DISK LOW %d < %d' % (free, self.s['disk_alarm_bytes']), every_s=600)
            if self.disk_stopped and free >= self.s['disk_alarm_bytes']:
                return 'DISK BACK %d >= %d: exit 0 for a clean restart' % (free, self.s['disk_alarm_bytes'])
        r = rss_mb()
        if r is not None and r > self.s['ram_ceiling_mb']:
            self.alarm('RAM', 'RAM CEILING %s > %s' % (r, self.s['ram_ceiling_mb'])); self.marks_safe('RAM', detail='rss %s mb' % r)
            return 'RAM CEILING'
        if self.writers.fatal and not self.disk_stopped:
            self.alarm('WRITE', self.writers.fatal); return self.writers.fatal
        if not self.disk_stopped:                                           # LAB1 B7 MUST 1: no thread dies in silence
            dead = []
            wt = getattr(self.writers, 't', None)
            if wt is not None and not wt.is_alive(): dead.append('writer')
            if self.lane_t is not None and not self.lane_t.is_alive(): dead.append('rest-lane')
            with self.conns_lock: cs = list(self.conns)
            for c in cs:
                if not c.retired and not c.stopped.is_set() and c.t is not None and not c.t.is_alive(): dead.append(c.name)
                n = c.stats.get('errors_unknown', 0)
                if n > self.err_seen.get(c.name, 0):
                    self.err_seen[c.name] = n
                    self.alarm('CONN_ERROR', 'CONN ERROR %s x%d (reconnected): %s' % (c.name, n, c.last_error), every_s=600)
                    self.marks_safe('RECONNECT', stream=c.name, count=n, detail=('error ' + str(c.last_error)).replace('\t', ' ').replace('\n', ' ')[:150])
            if dead:
                why = 'THREAD DEAD %s' % ','.join(dead); self.alarm('THREAD', why); self.marks_safe('THREAD', detail=why)
                return why
        if self.lane.banned: self.alarm('REST', 'HTTP 418 from the REST lane: all REST waits Retry-After', every_s=600)
        return None

    def marks_safe(self, *a, **kw):
        try: self.marks.add(*a, **kw)
        except OSError: pass

    def roster_check(self):
        if not self.s['roster_dir'] or not self.s.get('roster_file'): return None
        try: f, syms = roster_symbols(self.s['roster_dir'], time.strftime('%Y%m%d', time.gmtime()))
        except (OSError, SettingsError, ValueError): return None
        if f != self.s['roster_file']:
            new = union_symbols(syms, self.s.get('lab_list') or [])           # MUST 9: the lab's coins stay recorded
            add = sorted(set(new) - set(self.s['symbols'])); drop = sorted(set(self.s['symbols']) - set(new))
            kept = sorted((set(self.s['symbols']) - set(syms)) & set(new))       # out of the roster, kept for the lab
            self.marks_safe('ROSTER', detail=('%s -> %s: added %s; kept by lab %s; dropped %s' % (self.s['roster_file'], f, ' '.join(add) or '-',
                            ' '.join(kept) or '-', ' '.join(drop) or '-'))[:400])
            return 'ROSTER %s landed: exit 0 for a restart on it' % f
        return None

    # ------------------------------------------------------------------ the sealer child
    def seal_tick(self, now_ms=None):
        """LAB1 B7 MUST 2: EVERY live hour past its ready time (H end + 60 s + seal_grace_s) without its SEALED marker is queued, oldest first
        (a restart, a failed child or a stop over an hour edge leaves none behind); a child that exits non-zero, or zero without the marker,
        gives ALARM SEAL and a retry after seal_retry_s, seal_tries times; then the hour is listed in health seal_failed and alarmed hourly."""
        if not self.s['seal']: return
        now_ms = int(time.time() * 1000) if now_ms is None else now_ms
        if self.sealing is not None:
            rc = self.sealing[1].poll()
            if rc is None: return
            H = self.sealing[0]; self.sealing = None
            if rc != 0 or not os.path.exists(seal_marker(self.root, H)):
                st = self.seal_state.setdefault(H, {'tries': 0, 'next': 0}); st['tries'] += 1; st['next'] = now_ms + int(self.s['seal_retry_s'] * 1000)
                self.alarm('SEAL', 'SEAL FAILED %s rc %s try %d of %d' % (H, rc, st['tries'], self.s['seal_tries']))
                self.marks_safe('SEAL', detail='hour %s rc %s try %d' % (H, rc, st['tries']))
                if st['tries'] >= self.s['seal_tries'] and H not in self.seal_failed: self.seal_failed.append(H)
            else:
                self.seal_state.pop(H, None)
        for H in self.seal_failed: self.alarm('SEAL_GAVE_UP_' + H, 'SEAL GAVE UP %s after %d tries: seal it by hand' % (H, self.s['seal_tries']), every_s=3600)
        live = os.path.join(self.root, 'live'); grace = int(self.s['seal_grace_s'] * 1000)
        hours = sorted(d[5:] for d in (os.listdir(live) if os.path.isdir(live) else []) if d.startswith('hour=') and len(d) == 15 and d[5:].isdigit())
        for H in hours:
            if now_ms < hour_start_ms(H) + 3600000 + 60000 + grace or H in self.seal_queue or H in self.seal_failed: continue
            if os.path.exists(seal_marker(self.root, H)): continue
            if now_ms < self.seal_state.get(H, {}).get('next', 0): continue
            self.seal_queue.append(H)
        if self.sealing is None and self.seal_queue and self.settings_path:
            H = self.seal_queue.pop(0)
            log = open(os.path.join(self.s['health_dir'], 'seal_%s.log' % H), 'a')
            p = subprocess.Popen(['nice', '-n', '10', sys.executable, '-B', os.path.join(HERE, 'feed_v2_main.py'), 'seal', '--settings',
                                  self.settings_path, '--hour', H], stdout=log, stderr=subprocess.STDOUT)
            self.sealing = (H, p)

    # ------------------------------------------------------------------ lifecycle
    def build(self):
        s = self.s; os.makedirs(self.root, exist_ok=True)
        self.marks = MK.Marks(self.root)
        streams = [x for x in s['ws_streams']] + ['depthSnapshot', 'openInterest', 'topLongShort'] + (['dvol'] if s['dvol'] else [])
        self.held = V.Held()                                                # F4: receive stamps held until their rows are queued
        self.writers = V.Writers(self.root, streams, caps=s['queue_caps'], marks=self.marks, spool_max_bytes=s['spool_max_bytes'],
                                 seg_kw={'batch_s': s['batch_s'], 'batch_bytes': s['batch_bytes'], 'fsync_s': s['fsync_s'], 'may_open': self.may_open},
                                 held=self.held)
        self.lane = RS.Lane(hold=s['weight_hold'], ceil=s['weight_ceil'], base=(s['rest_base'] or RS.base_url()).rstrip('/'), held=self.held)
        put_rows = lambda st: (lambda rows: [self.writers.put(st, r) for r in rows])
        def on_fill_done(g): self.marks_safe(*RS.gap_mark(g))
        self.fill = RS.AggFill(self.lane, lambda rows: self.router.offer_rest('aggTrade', rows), on_done=on_fill_done)   # T20: through the merge
        RS.WALL_MS = int(s['fill_max_age_s'] * 1000)
        self.resync = RS.DepthResync(self.lane, put_rows('depthSnapshot'), on_mark=self.marks_safe)
        def on_gap(blk, sym, first, last, last_T):
            self.marks_safe('GAP', stream=blk, symbol=sym, from_id=first, to_id=last, count=last - first + 1)
            if blk == 'aggTrade': self.fill.gap(sym, first, last, last_T)
        self.router = V.Router(self.writers.put, on_gap=on_gap, on_resync=self.resync.broken)
        try:
            self.seeded = self.router.seed_from_state(self.root)           # MUST 6b: milliseconds; the rest in the background
            tail = self.router.seed_tail(self.root)                         # MUST 6c: never below the ids readable on disk
            if any(tail.values()): self.seeded = dict(self.seeded, tail=tail)
        except Exception as e: self.seeded = {'error': repr(e)[:200]}; self.alarm('SEED', 'ID SEED FAILED %r' % e)
        self.seed_wanted = set((b, x) for b in ('aggTrade', 'trade') if b in s['ws_streams'] for x in s['symbols'])
        self.seed_wanted -= set((b, x) for b, d in self._state_syms().items() for x in d)
        self.seed_wanted -= set(k for k in self.router.last_id)             # seeded by the state file or the newest segment's tail
        for st, m in self.router.merge.items():                            # F4; bookTicker keeps its shorter window (V.AB_WINDOW_S)
            m.window_ns = int(min(s['dedupe_window_s'], V.AB_WINDOW_S.get(st, s['dedupe_window_s'])) * 1e9); m.on_earlier = self.writers.lower
        self.writers.merges = self.router.merge
        self.rpc = RpcRouter(self.writers.put, wall_offset=lambda: self.router.wall_offset_ns)
        self.snaps = RS.SnapSchedule(s['symbols'], time.time(), s['snapshot_period_s'], s['snapshot_first_s']) if 'depth' in s['ws_streams'] else None
        self.pollers = [Poller(self.lane, self.writers.put, 'oi', 'openInterest', '/fapi/v1/openInterest?symbol=%s', s['oi_period_s']),
                        Poller(self.lane, self.writers.put, 'ls', 'topLongShort', '/futures/data/topLongShortPositionRatio?symbol=%s&period=5m&limit=1', s['ls_period_s'])]
        self.router.wall_offset_ns = self.read_offset()
        add = lambda c: self._add_conn(c)
        for i, (name, url, streams, wrap) in enumerate(plan(s)):
            rot = max(1.0, float(s['rotate_s']) - float(s['rotate_stagger_s']) * i) if s['rotate_s'] else None   # staggered: the 35-odd connections never rotate together
            sil = max(s['silent_s'], s['silent_s_sparse']) if name.startswith('FORCE') else silent_for(s, name, streams)
            self._add_conn(V.Connection(name, url, self.router, silent_s=sil, rotate_s=rot, overlap_s=s['overlap_s'], on_successor=add, wrap=wrap,
                                        held=self.held))
        if s['dvol']:
            sub = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'public/subscribe',
                              'params': {'channels': ['deribit_volatility_index.%s' % x for x in s['dvol_indexes']]}})
            self._add_conn(V.Connection('DVOL', s['dvol_base'], self.rpc, silent_s=max(30, s['silent_s']), rotate_s=s['rotate_s'],
                                        overlap_s=s['overlap_s'], on_open=lambda ws: ws.send_text(sub), on_successor=add, held=self.held))

    def _state_syms(self):
        try:
            with open(os.path.join(self.root, 'state', 'last_ids.json')) as f: return json.load(f)
        except (OSError, ValueError): return {}

    def seed_background(self):
        try:
            found = self.router.seed_search(self.root, self.seed_wanted, max_age_h=self.s['fill_max_age_s'] / 3600.0 + 1)
            self.seed_found = len(found); print('ids seeded late: %d of %d searched' % (len(found), len(self.seed_wanted)), flush=True)
        except Exception as e:
            self.alarm('SEED', 'ID SEED SEARCH FAILED %r' % e)

    def may_open(self):
        """MUST 7: a new segment opens only while the disk is above disk_stop_bytes and not stopped."""
        if self.disk_stopped: return False
        try: return shutil.disk_usage(self.root).free >= self.s['disk_stop_bytes']
        except OSError: return False

    def _add_conn(self, c):
        with self.conns_lock: self.conns.append(c)

    def lane_loop(self):
        while not self.stop_ev.is_set():
            if self.disk_stopped: self.stop_ev.wait(1.0); continue        # nothing is recorded while the disk is stopped
            try:
                now = time.time()
                for p in self.pollers: p.due(now, self.s['lab_coins'])
                if self.snaps is not None:
                    for x in self.snaps.due(now): self.resync.scheduled(x)  # 23 Oct: a book base for every coin (read_book25)
                r = self.lane.step()
            except Exception as e:                                          # an odd answer never kills the lane (MUST 1); counted, alarmed
                self.lane.stats['lane_errors'] = self.lane.stats.get('lane_errors', 0) + 1
                self.alarm('LANE_ERROR', 'REST LANE ERROR %r' % e, every_s=600); r = 'error'; self.stop_ev.wait(1.0)
            if r in ('idle', 'blocked', 'held'): self.stop_ev.wait(0.05)

    def stop_recording(self):
        self.writers.blocked = True
        with self.conns_lock: cs = list(self.conns)
        for c in cs: c.stopped.set()
        for c in cs: c.stop()
        self.writers.close()

    def run(self):
        if not self.take_lock():
            print('already running', flush=True); return 0
        self.build()
        try: self.downtime = close_downtime(self.root, self.marks, health_dir=self.s['health_dir'])   # 23 Oct: every stop named
        except Exception as e: self.downtime = 'close failed %r' % e
        if self.downtime: print('DOWNTIME %s' % self.downtime, flush=True)
        why = self.guard()                                                  # MUST 7: the disk is checked BEFORE anything opens
        if why: self.exit_reason = why
        lt = threading.Thread(target=self.lane_loop, daemon=True, name='rest-lane')
        if not self.disk_stopped and not why:
            for c in list(self.conns): c.start()
            self.writers.start(); lt.start(); self.lane_t = lt
            if self.seed_wanted: threading.Thread(target=self.seed_background, daemon=True, name='seed').start()
        for sig in (signal.SIGTERM, signal.SIGINT):
            try: signal.signal(sig, lambda *a: self.stop_ev.set())
            except ValueError: pass                                         # not the main thread (tests)
        t0 = time.monotonic(); next_h = t0 + self.s['health_period_s']; next_g = t0 + self.s['guard_period_s']; self.health()
        print('up: %d symbols, %d connections, root %s, pid %d, ids seeded %s' % (len(self.s['symbols']), len(self.conns), self.root, os.getpid(), json.dumps(self.seeded, sort_keys=True)), flush=True)
        while not self.stop_ev.is_set() and not self.exit_reason:
            now = time.monotonic()
            if self.s['run_s'] is not None and now - t0 >= self.s['run_s']: self.exit_reason = 'run_s %s reached' % self.s['run_s']; break
            if now >= next_g:
                next_g = now + self.s['guard_period_s']
                why = self.guard() or (None if self.disk_stopped else self.roster_check())
                if why: self.exit_reason = why; break
                if not self.disk_stopped: self.seal_tick()
            if now >= next_h:
                next_h = now + self.s['health_period_s']; self.router.wall_offset_ns = self.read_offset()
                try: self.health()
                except OSError as e: self.alarm('HEALTH', 'health write failed: %s' % e, every_s=600)
            self.stop_ev.wait(0.2)
        self.exit_reason = self.exit_reason or 'signal'
        self.stop_ev.set()
        if not self.disk_stopped: self.stop_recording()
        if lt.is_alive(): lt.join(timeout=5)
        try: self.health()
        except OSError: pass
        if self.sealing is not None:
            try: self.sealing[1].wait(timeout=60)
            except subprocess.TimeoutExpired: pass
        self.log_exit(self.exit_reason)
        print('down: %s' % self.exit_reason, flush=True)
        return 0


DOWNTIME_OPEN = 'downtime_open.json'


def cmd_downtime(settings, reason, clock_ns=time.time_ns):
    """the owner, 23 Oct 06:45Z: a planned stop is logged with its start, end and reason. 'downtime' writes state/downtime_open.json and a
    DOWNTIME mark 'begin'; the next start of the recorder closes it (close_downtime). Refuses a second open downtime."""
    if not reason or '\t' in reason or '\n' in reason: raise SettingsError('downtime needs a one-line --reason')
    st = os.path.join(settings['root'], 'state'); os.makedirs(st, exist_ok=True); p = os.path.join(st, DOWNTIME_OPEN)
    ns = clock_ns()
    with open(p, 'x') as f: json.dump({'begin_ns': ns, 'reason': reason}, f)
    MK.Marks(settings['root'], clock_ns=lambda: ns).add('DOWNTIME', detail='begin planned: %s' % reason)
    return p


def close_downtime(root, marks, clock_ns=time.time_ns, health_dir=None, quiet_s=120):
    """at start: an open planned downtime is closed (mark 'end planned', its seconds, the file renamed to downtime_closed_<ns>.json);
    with none open, a gap since the last health row over quiet_s is marked 'end unplanned' (a crash, a power cut, a reboot). Returns the
    mark detail or None."""
    now = clock_ns(); p = os.path.join(root, 'state', DOWNTIME_OPEN)
    if os.path.exists(p):
        with open(p) as f: d = json.load(f)
        secs = (now - int(d['begin_ns'])) // 10**9
        why = 'end planned: %s; down %d s' % (d.get('reason', '?'), secs)
        marks.add('DOWNTIME', count=secs, detail=why)
        os.rename(p, os.path.join(root, 'state', 'downtime_closed_%d.json' % now))
        return why
    hd = health_dir or os.path.join(root, 'health'); last = None
    try: names = sorted(n for n in os.listdir(hd) if n.startswith('health_') and n.endswith('.jsonl'))
    except OSError: names = []
    for n in reversed(names):
        with open(os.path.join(hd, n), 'rb') as f:
            f.seek(max(0, os.path.getsize(os.path.join(hd, n)) - 200000)); lines = f.read().split(b'\n')
        for l in reversed(lines):
            try: last = calendar.timegm(time.strptime(json.loads(l)['utc'], '%Y-%m-%dT%H:%M:%SZ')); break
            except (ValueError, KeyError): continue
        if last is not None: break
    if last is not None and now // 10**9 - last > quiet_s:
        secs = now // 10**9 - last
        why = 'end unplanned: no reason given; down about %d s (last health %s)' % (secs, time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(last)))
        marks.add('DOWNTIME', count=secs, detail=why)
        return why
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(prog='feed_v2_main.py')
    ap.add_argument('cmd', choices=['record', 'seal', 'downtime'])
    ap.add_argument('--reason')
    ap.add_argument('--settings', required=True)
    ap.add_argument('--hour')
    ap.add_argument('--streams')
    a = ap.parse_args(argv)
    try:
        s = load_settings(a.settings)
    except (SettingsError, OSError, ValueError) as e:
        print('SETTINGS ERROR %s' % e, flush=True); return 2
    if a.cmd == 'downtime':
        try: print('DOWNTIME OPEN %s' % cmd_downtime(s, a.reason), flush=True); return 0
        except (SettingsError, FileExistsError) as e: print('REFUSED %s' % e, flush=True); return 2
    if a.cmd == 'seal':
        if not a.hour or len(a.hour) != 10 or not a.hour.isdigit():
            print('SETTINGS ERROR --hour YYYYMMDDHH required', flush=True); return 2
        cmd_seal(s, a.hour, a.streams.split(',') if a.streams else None); return 0
    return Recorder(s, os.path.abspath(a.settings)).run()


if __name__ == '__main__':
    sys.exit(main())
