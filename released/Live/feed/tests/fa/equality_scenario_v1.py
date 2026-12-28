#!/usr/bin/env python3
"""equality_scenario_v1.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 12.4, the change gate of FEED-A, the Binance futures
recorder): ONE planted scenario REPLAYED through ONE code folder, every output into OUT, so two code folders (an old edition's
tree/team/FEED/release_v17_2, whose feed_v17_2_main.py is the V1.6 service, and this home's code/) can be compared byte for byte
(equality_gate_v1.py). Run once per code folder, each in its own process (both import a module named feed_v17_2_main). Shaped as
tests/hl/equality_scenario_v1.py (V1.6).
THE REPLAY: the recorder's own entry, main(argv), runs in this process against a scripted Binance websocket server (binance_fake_ws_v1,
127.0.0.1; 9 connections: AGG1A/B, TRD1A/B, FORCEA/B, BOOK1, MARK1, KL1) and a planted REST endpoint (urllib.request.urlopen replaced:
open interest, top long/short, aggTrades pages, klines pages, a 429 and a 500 among them). A frame group is sent to one connection and
closed by a ping BARRIER (its pong proves every frame before it was routed); an A/B pair gets the same frames on A first, then on B.
NO WALL CLOCK: time.time(_ns), time.monotonic(_ns) and time.gmtime() are one planted clock moved only by the scenario, and the
recorder's three loops advance only when the scenario grants a turn: the main loop (its stop_ev.wait(0.2): guard, seal_tick, health),
the REST lane (its waits, and its very first turn, held at its first clock read) and the pulse thread (its stop.wait(5)); every
handshake is held at start (and at the end) so a health row never races a connect. The writers' batch and fsync periods are set far
out, so a stream's rows reach disk when its hour rolls (its first row of the next hour) and at the stop. The seal child is a real
process: tests/fa/child_clock is put first on its PYTHONPATH and FA_CHILD_NOW_NS is the planted clock, so SEALED_<H>.ok holds the
planted time. The machine's measures the health row reads (os.times, shutil.disk_usage, the open fd count) are planted values.
THE RUNS (OUT/RUN.txt: rc, stdout, stderr of each; the run's root named <TMP>):
  record    30 Oct 23:57:00Z -> 31 Oct 00:03:40Z, --fill-ceil 1800: a planted last_ids.json (no background seed search); all 9
            connections; trades A/B with a B-only trade, aggTrade A/B with two gaps (5001-5002 FILLED at once; 7002-7004 first a 429,
            then FILLED), a trade gap (GAP only), bookTicker, markPrice, forceOrder A/B, kline1m with 3 missed bars (KlineFill: GAP,
            the klines answer, FILLED), an open kline (no row); bad frames (not JSON, a subscription answer, an unknown stream, a parse
            error, an unlisted field, data that is a number: the session dies, errors_unknown, CONN_ERROR alarm, RECONNECT mark);
            reconnects: a close frame (BOOK1), a dropped socket (MARK1), a silent period of 125 s for all 9; the hour roll at midnight
            (every stream's first 00 row closes its 23 part; health, alarms and marks of 31 Oct); OI every 30 s and top long/short every
            300 s through the lane; pulses; the hourly SEAL CHILD for hour 2026103023 (its MANIFEST, sealed files, SEALED marker);
            8 health rows; the stop at run_s 400 with every connection held in its handshake
  downtime  a planned stop opened (state/downtime_open.json, DOWNTIME mark)
  restart   the same root at 00:05:20Z: the downtime closed, ids seeded from last_ids.json and the newest live part; an aggTrade gap
            whose fill answers 500 (retried by the pulse 30 s later, then FILLED); stop at run_s 60
  more      seal of the sealed hour again (in-process: 'already sealed', the marker rewritten), seal --hour malformed, downtime open
            then twice (refused), record with the lock held ('already running'; --no-kline-fill), an unknown settings key, no
            --settings, --fill-ceil 2000 / x / without a value
OUTPUTS: RUN.txt; roots/A (the record root whole: live parts and fsync logs, sealed day, health (rows, alarms, exits, pulse, RECV
epochs and parts, seal log), marks, state, lock, spill); sessions.tsv (each connection's sessions as the server saw them: path, pongs,
close by the client; and the connections per path in all); rest_requests.tsv (every planted REST request, its run and clock);
signed.tsv (the signed feed_v2_* modules loaded and the pulse and RECV format files' sha16: both sides must run the same library and
write the same formats). Not deterministic by design and checked by the gate: the process id (health 'pid', the 'up:' line, exits
pid, the lock file, the pulse file's pid), the process memory (health rss_mb).
<OUT>.origin.tsv (beside OUT, not compared): every module of the home this side loaded, with its file and sha16 (LIVE4 31 Oct: the new
entry must not load feed_v17_main, feed_v17_2_refill, feed_v17_2_anchor, feed_v16_recvhook; the formats and the signed library must be
the old side's bytes).
ASSERTED, else exit 3 before any run: the entry is CODE's feed_v17_2_main.py; every feed_v2_* from the code folder's signed library;
new: every fa_* of CODE loaded from CODE, fd_pulse and fd_recvp99 from CODE, none of the 4 old twin modules nor feed_v16_pulse /
feed_v16_recvp99; old: those 6 from CODE, no fa_ module.
USE: python3 -B equality_scenario_v1.py <code folder> <OUT>   (OUT must not exist; exit 0 = every run as expected)
  code folder = this home's code/ (fa_l0_base.py there) or an old edition's tree/team/FEED/release_v17_2 (feed_v17_2_main.py there)."""
import os
import sys

CODE, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
NEW = os.path.isfile(os.path.join(CODE, 'fa_l0_base.py'))
FEED = os.path.abspath(os.path.join(CODE, '..', 'tree', 'team', 'FEED') if NEW else os.path.join(CODE, '..'))
SIGNED = os.path.join(FEED, 'code')
TESTS = os.path.dirname(os.path.abspath(__file__))
CHILD_CLOCK = os.path.join(TESTS, 'child_clock')
for k in ('FEED_SIGNED_CODE', 'FEED_RELEASE_V17', 'FEEDV2_WS_BASE', 'FEEDV2_REST_BASE', 'FEEDV2_ROOT', 'FEEDV2_SYMBOLS'):
    os.environ.pop(k, None)
OLD_TWIN = ('feed_v17_main', 'feed_v17_2_refill', 'feed_v17_2_anchor', 'feed_v16_recvhook', 'feed_v16_pulse', 'feed_v16_recvp99')

import calendar, contextlib, fcntl, hashlib, io, json, queue, select, selectors, shutil, signal, socket, ssl, subprocess, tempfile, threading, time, traceback  # noqa: E401,E402,F401
import urllib.error, urllib.request                                                               # noqa: E402,E401
import pyarrow, pyarrow.compute, pyarrow.ipc, pyarrow.parquet                                     # noqa: E402,F401
sys.path.insert(0, TESTS)
import binance_fake_ws_v1 as FW                                                                        # noqa: E402

# ---------------------------------------------------------------- the planted clock (this process; the seal child's through child_clock)
REAL_MONO, REAL_GMTIME, REAL_SLEEP = time.monotonic, time.gmtime, time.sleep
W0_NS = calendar.timegm((2026, 10, 30, 23, 57, 0)) * 10**9                                        # T = 0: 30 Oct 23:57:00Z
M0_NS = 90000 * 10**9
T = [0]
LANE_CODE = [None]; LANE_FIRST = []


def now_ns():
    return W0_NS + T[0]


def at(seconds):
    T[0] = int(seconds * 10**9); os.environ['FA_CHILD_NOW_NS'] = str(now_ns())


def ms(seconds_offset=0.0):
    """an exchange time: the planted wall clock now, minus 40 ms, plus an offset"""
    return now_ns() // 10**6 - 40 + int(seconds_offset * 1000)


def planted_time():
    f = sys._getframe(1)
    if LANE_CODE[0] is not None and f.f_code is LANE_CODE[0]:                                     # the REST lane's very first turn
        rec = f.f_locals.get('self')
        if rec is not None and not any(r is rec for r in LANE_FIRST):
            LANE_FIRST.append(rec); GATES['lane'].block(rec.stop_ev)
    return now_ns() / 1e9


time.time_ns = now_ns
time.time = planted_time
time.monotonic_ns = lambda: M0_NS + T[0]
time.monotonic = lambda: (M0_NS + T[0]) / 1e9
time.gmtime = lambda *a: REAL_GMTIME(*a) if a and a[0] is not None else REAL_GMTIME(now_ns() // 10**9)
at(0)

# ---------------------------------------------------------------- the planted machine (the health row's measures)
_TIMES = type(os.times())
os.times = lambda: _TIMES((1.0, 0.5, 0.0, 0.0, 0.0))
_DU = shutil.disk_usage(TESTS)
shutil.disk_usage = lambda p: type(_DU)(4 * 2**40, 3 * 2**40, 600 * 2**30)
REAL_LISTDIR = os.listdir
os.listdir = lambda p='.': ['0', '1', '2', '3', '4'] if p in ('/dev/fd', '/proc/self/fd') else REAL_LISTDIR(p)

# ---------------------------------------------------------------- the loop gates
REAL_WAIT = threading.Event.wait


class Gate(object):
    """one recorder loop: block() is where it waits between turns; step() grants one turn and waits until it waits again"""
    def __init__(self, name):
        self.name = name; self.cv = threading.Condition(); self.reset()

    def reset(self):
        self.waiting = False; self.grants = 0; self.turns = 0; self.abort = None

    def block(self, ev):
        with self.cv:
            self.waiting = True; self.cv.notify_all()
            while self.grants == 0 and self.abort is None and not ev.is_set():
                self.cv.wait(0.05)
            self.waiting = False
            if ev.is_set():
                self.cv.notify_all(); return True
            if self.abort is not None:
                raise RuntimeError('scenario driver: %s' % self.abort)
            self.grants -= 1; self.turns += 1; self.cv.notify_all()
            return False

    def _until(self, cond, what):
        end = REAL_MONO() + 20
        while not cond():
            if REAL_MONO() > end: raise RuntimeError('scenario: timed out waiting for %s' % what)
            self.cv.wait(0.05)

    def wait_waiting(self):
        with self.cv:
            self._until(lambda: self.waiting, 'the %s loop to wait' % self.name)

    def step(self, final=False):
        with self.cv:
            self._until(lambda: self.waiting, 'the %s loop to wait' % self.name)
            n = self.turns; self.grants += 1; self.cv.notify_all()
            self._until(lambda: self.turns > n and (final or self.waiting), 'a turn of the %s loop' % self.name)

    def fail(self, why):
        with self.cv:
            self.abort = why; self.cv.notify_all()


GATES = {n: Gate(n) for n in ('main', 'lane', 'pulse')}
GATE_BY_CODE = {}


def gated_wait(self, timeout=None):
    g = GATE_BY_CODE.get(sys._getframe(1).f_code)
    if g is None:
        return REAL_WAIT(self, timeout)
    return g.block(self)


threading.Event.wait = gated_wait

# ---------------------------------------------------------------- the planted REST endpoint
REST_BASE = 'http://rest.planted'
RUN = ['-']; REQS = []; PLANT = {}


class Resp(object):
    def __init__(self, status, headers, body):
        self.status = status; self.headers = headers; self._body = body.encode()

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def rest_answer(path):
    q = path.split('?', 1)[1] if '?' in path else ''
    arg = dict(x.split('=', 1) for x in q.split('&') if '=' in x)
    for key in sorted(PLANT):
        if path.startswith(key) and PLANT[key]:
            return PLANT[key].pop(0)
    if path.startswith('/fapi/v1/openInterest?'):
        n = sum(1 for r in REQS if '/openInterest?' in r)
        return 200, {}, json.dumps({'symbol': arg['symbol'], 'openInterest': '%d.%03d' % (80000 + n, n % 1000), 'time': ms()})
    if path.startswith('/futures/data/topLongShortPositionRatio?'):
        t = ms() - ms() % 300000
        return 200, {}, json.dumps([{'symbol': arg['symbol'], 'longShortRatio': '1.2500', 'longAccount': '0.5556', 'shortAccount': '0.4444', 'timestamp': t}])
    return 404, {}, '{"code":-1121,"msg":"not planted"}'


def fake_urlopen(req, timeout=None):
    url = req.full_url; path = url[len(REST_BASE):] if url.startswith(REST_BASE) else url
    REQS.append('\t'.join([RUN[0], '%.3f' % (T[0] / 1e9), req.get_method(), path, repr(sorted(req.header_items())), repr(timeout)]))
    status, headers, body = rest_answer(path)
    h = {'X-MBX-USED-WEIGHT-1M': str(4 + len(REQS))}; h.update(headers)
    if status != 200:
        raise urllib.error.HTTPError(url, status, 'planted', h, io.BytesIO(body.encode()))    # type: ignore[arg-type]
    return Resp(status, h, body)


urllib.request.urlopen = fake_urlopen

# ---------------------------------------------------------------- the code under test, and where it came from
sys.path.insert(0, CODE)
import feed_v17_2_main as E                                                                       # noqa: E402
M = sys.modules['feed_v2_main']
REC172 = next(getattr(sys.modules[m], 'RecorderV172') for m in sorted(sys.modules) if getattr(getattr(sys.modules[m], 'RecorderV172', None), '__module__', None) == m)
GATE_BY_CODE[M.Recorder.run.__code__] = GATES['main']                                            # the signed loop (M.Recorder is still the signed class)
GATE_BY_CODE[M.Recorder.lane_loop.__code__] = GATES['lane']
GATE_BY_CODE[REC172.pulse_loop.__code__] = GATES['pulse']
LANE_CODE[0] = M.Recorder.lane_loop.__code__


def sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def origin():
    """(the signed modules, every module of the home loaded with its file and sha16, the reasons the run must not go on)"""
    bad, seen = [], []
    def where(m): return os.path.dirname(os.path.realpath(sys.modules[m].__file__))
    if where('feed_v17_2_main') != os.path.realpath(CODE): bad.append('entry from %s' % where('feed_v17_2_main'))
    signed = sorted(m for m in sys.modules if m.startswith('feed_v2_'))
    for m in signed:
        if where(m) != os.path.realpath(SIGNED): bad.append('%s from %s' % (m, where(m)))
    mine = sorted(m for m in sys.modules if (getattr(sys.modules[m], '__file__', None) or '').startswith(os.path.dirname(FEED if not NEW else CODE)))
    for m in sorted(set(mine) | set(signed)):
        seen.append('%s\t%s\t%s' % (m, sha16(sys.modules[m].__file__), sys.modules[m].__file__))
    if NEW:
        fa = sorted(m for m in sys.modules if m.startswith('fa_'))
        want = sorted(n[:-3] for n in os.listdir(CODE) if n.startswith('fa_') and n.endswith('.py'))
        if fa != want: bad.append('fa_ modules loaded %s, in CODE %s' % (fa, want))
        for m in fa + ['fd_pulse', 'fd_recvp99']:
            if m not in sys.modules or where(m) != os.path.realpath(CODE): bad.append('%s not from %s' % (m, CODE))
        bad += ['%s loaded by the new code' % m for m in OLD_TWIN if m in sys.modules]
        formats = {'pulse': sys.modules['fd_pulse'].__file__, 'recvp99': sys.modules['fd_recvp99'].__file__}
    else:
        for m in OLD_TWIN:
            if m not in sys.modules or where(m) != os.path.realpath(CODE): bad.append('%s not from %s' % (m, CODE))
        if any(m.startswith('fa_') for m in sys.modules): bad.append('fa_ modules loaded by the old code')
        formats = {'pulse': sys.modules['feed_v16_pulse'].__file__, 'recvp99': sys.modules['feed_v16_recvp99'].__file__}
    return signed, formats, seen, bad


# ---------------------------------------------------------------- the recorder seen from the scenario
NAMES = ('AGG1A', 'AGG1B', 'TRD1A', 'TRD1B', 'FORCEA', 'FORCEB', 'BOOK1', 'MARK1', 'KL1')
SESS, HIST, RECS = {}, [], []


def conn_obj(name):
    for t in threading.enumerate():
        if t.name == 'conn-' + name and t.is_alive():
            c = getattr(getattr(t, '_target', None), '__self__', None)
            if c is not None: return c
    return None


def recorder():
    for t in threading.enumerate():
        if t.name == 'rest-lane' and t.is_alive():
            return getattr(getattr(t, '_target', None), '__self__', None)
    return None


def live(ws, name, after=None):
    """the server side of connection name's current session (a newer one than after)"""
    end = REAL_MONO() + 30
    while REAL_MONO() < end:
        c = conn_obj(name)
        try:
            port = c.ws.sock.getsockname()[1] if c is not None and c.ws is not None and c.ws.sock is not None else None
        except (OSError, AttributeError):
            port = None
        s = ws.by_port(port) if port else None
        if s is not None and s is not after:
            SESS[name] = s; HIST.append((RUN[0], name, s)); return s
        REAL_SLEEP(0.005)
    raise RuntimeError('scenario: no new session for %s' % name)


def writers_drained(timeout=30):
    end = REAL_MONO() + timeout
    while REAL_MONO() < end:
        ws = [getattr(getattr(t, '_target', None), '__self__', None) for t in threading.enumerate() if t.name == 'writers' and t.is_alive()]
        ws = [w for w in ws if w is not None and not w.stop.is_set()]
        if len(ws) == 1 and ws[0].q.empty() and not any(ws[0].queued.values()):
            return
        REAL_SLEEP(0.002)
    raise RuntimeError('scenario: the writers queue did not drain')


def send(ws, name, frames):
    s = SESS[name]
    for f in frames:
        ws.send_bytes(s, f) if isinstance(f, bytes) else ws.send(s, f)
    ws.barrier(s)


def pair(ws, base, frames):
    """an A/B stream: the same frames on A, then on B (A's copy is kept: the merge keeps the first arrival)"""
    send(ws, base + 'A', frames); send(ws, base + 'B', frames)


def refresh(ws):
    """a ping to every connection in name order: each has a chunk now, so a later clock move under its silent bar never drops it"""
    for n in NAMES: ws.barrier(SESS[n])


def start(ws):
    """the recorder is up: its first health row written, its main loop waiting; every connection held in its handshake"""
    GATES['main'].wait_waiting(); GATES['lane'].wait_waiting(); GATES['pulse'].wait_waiting()
    end = REAL_MONO() + 30
    while ws.held_count() < len(NAMES):
        if REAL_MONO() > end: raise RuntimeError('scenario: %d of %d handshakes held' % (ws.held_count(), len(NAMES)))
        REAL_SLEEP(0.005)
    ws.release()
    for n in NAMES: live(ws, n)
    RECS.append(recorder())


def stop_held(ws):
    """every session dropped and every reconnect held in its handshake: the stop finds no live read (a stop during one may count a drop
    by thread timing, V1.6 R16); the held handshakes complete once every connection is told to stop"""
    ws.hold = True
    for n in NAMES: ws.drop(SESS[n])
    end = REAL_MONO() + 30
    while ws.held_count() < len(NAMES):
        if REAL_MONO() > end: raise RuntimeError('scenario: %d of %d reconnects held' % (ws.held_count(), len(NAMES)))
        REAL_SLEEP(0.005)


def finish(ws):
    GATES['main'].step(final=True)                                                                # the run_s turn: the loop ends
    end = REAL_MONO() + 30
    while not all(conn_obj(n) is None or conn_obj(n).stopped.is_set() for n in NAMES):
        if REAL_MONO() > end: raise RuntimeError('scenario: the connections were not stopped')
        REAL_SLEEP(0.005)
    ws.release()


def seal_child_done():
    rec = recorder(); end = REAL_MONO() + 120
    while rec is not None and rec.sealing is not None and rec.sealing[1].poll() is None:
        if REAL_MONO() > end: raise RuntimeError('scenario: the seal child did not end')
        REAL_SLEEP(0.01)


# ---------------------------------------------------------------- the frames (Binance's shapes; exchange times 40 ms before the clock)
def j(x): return json.dumps(x, separators=(',', ':'))
def env(stream, data): return j({'stream': stream, 'data': data})


def agg(sym, a, px, qty, m=False):
    return env(sym.lower() + '@aggTrade', {'e': 'aggTrade', 'E': ms(), 'a': a, 's': sym, 'p': px, 'q': qty, 'f': a * 3, 'l': a * 3 + 2, 'T': ms(-0.01), 'm': m})


def trd(sym, t, px, qty, m=True, **kw):
    d = {'e': 'trade', 'E': ms(), 'T': ms(-0.01), 's': sym, 't': t, 'p': px, 'q': qty, 'X': 'MARKET', 'm': m}; d.update(kw)
    return env(sym.lower() + '@trade', d)


def book(sym, u, b, a):
    return env(sym.lower() + '@bookTicker', {'e': 'bookTicker', 'u': u, 's': sym, 'b': b, 'B': '1.250', 'a': a, 'A': '0.750', 'T': ms(-0.01), 'E': ms()})


def mark(sym, p):
    return env(sym.lower() + '@markPrice@1s', {'e': 'markPriceUpdate', 'E': ms(), 's': sym, 'p': p, 'i': p, 'P': p, 'r': '0.00010000', 'T': 1793433600000})


def kline(sym, t_open_s, closed=True, c='68000.5'):
    t = W0_NS // 10**6 + int(t_open_s * 1000)
    k = {'t': t, 'T': t + 59999, 's': sym, 'i': '1m', 'f': 100, 'L': 200, 'o': '68000.0', 'c': c, 'h': '68010.0', 'l': '67990.0', 'v': '12.500',
         'n': 101, 'x': closed, 'q': '850000.00', 'V': '6.000', 'Q': '408000.00', 'B': '0'}
    return env(sym.lower() + '@kline_1m', {'e': 'kline', 'E': ms(), 's': sym, 'k': k})


def force(sym, side, px, qty):
    return j({'e': 'forceOrder', 'E': ms(), 'o': {'s': sym, 'S': side, 'o': 'LIMIT', 'f': 'IOC', 'q': qty, 'p': px, 'ap': px, 'X': 'FILLED',
                                                 'l': qty, 'z': qty, 'T': ms(-0.01)}})


def agg_page(sym, ids, px='68000.10'):
    return [{'a': a, 'p': px, 'q': '0.010', 'f': a * 3, 'l': a * 3 + 2, 'T': ms(-120) + a % 100, 'm': True} for a in ids]


def kline_rows(starts_s):
    out = []
    for s in starts_s:
        t = W0_NS // 10**6 + int(s * 1000)
        out.append([t, '68000.0', '68010.0', '67990.0', '68001.0', '10.000', t + 59999, '680000.00', 90, '5.000', '340000.00', '0'])
    return out


# ---------------------------------------------------------------- the runs
def drive_record(ws, root):
    G = GATES
    start(ws)
    G['lane'].step(); writers_drained()                                                           # T 0: OI and top long/short, both coins
    PLANT['/fapi/v1/aggTrades?symbol=BTCUSDT&fromId=5001'] = [(200, {}, j(agg_page('BTCUSDT', [5001, 5002])))]
    pair(ws, 'AGG1', [agg('BTCUSDT', 5003, '68000.10', '0.250'), agg('ETHUSDT', 7001, '2500.55', '1.500', m=True)])   # BTC: a gap 5001-5002
    pair(ws, 'TRD1', [trd('BTCUSDT', 9001, '68000.10', '0.100'), trd('ETHUSDT', 9501, '2500.55', '0.500')])
    send(ws, 'TRD1B', [trd('ETHUSDT', 9502, '2500.60', '0.200')])                                 # B only: kept from B
    send(ws, 'BOOK1', [book('BTCUSDT', 1001, '68000.00', '68000.20'), book('ETHUSDT', 2001, '2500.50', '2500.60')])
    send(ws, 'MARK1', [mark('BTCUSDT', '68001.23456789'), mark('ETHUSDT', '2500.71000000')])
    send(ws, 'KL1', [kline('BTCUSDT', -180), kline('ETHUSDT', -60), kline('BTCUSDT', 0, closed=False)])   # bars 23:54 and 23:56; an open one
    pair(ws, 'FORCE', [force('BTCUSDT', 'SELL', '67950.0', '0.050')])
    send(ws, 'TRD1A', ['not json {', '{"result":null,"id":1}', env('btcusdt@nope', {'x': 1}),
                       trd('BTCUSDT', 9002, '1e5', '0.1'), trd('ETHUSDT', 9503, '2500.70', '0.300', zz='new field')])
    send(ws, 'TRD1B', [trd('ETHUSDT', 9503, '2500.70', '0.300', zz='new field')])
    G['lane'].step(); writers_drained()                                                           # the BTC fill: 5001-5002 FILLED
    at(5); refresh(ws); G['main'].step(); G['pulse'].step()
    at(30); refresh(ws)
    PLANT['/fapi/v1/aggTrades?symbol=ETHUSDT&fromId=7002'] = [(429, {'Retry-After': '2'}, '{"code":-1003,"msg":"Too many requests"}'),
                                                             (200, {}, j(agg_page('ETHUSDT', [7002, 7003, 7004], '2500.40')))]
    pair(ws, 'AGG1', [agg('ETHUSDT', 7005, '2500.45', '0.400'), agg('BTCUSDT', 5004, '68002.00', '0.050')])   # ETH: a gap 7002-7004
    pair(ws, 'TRD1', [trd('BTCUSDT', 9005, '68002.00', '0.050')])                                 # a raw trade gap 9002-9004: GAP only
    G['lane'].step(); writers_drained()                                                           # the ETH fill: 429, the lane blocked 2 s
    G['main'].step()
    old = SESS['TRD1A']; send(ws, 'TRD1A', [trd('ETHUSDT', 9504, '2500.80', '0.100')])
    ws.send(old, env('ethusdt@trade', 5)); live(ws, 'TRD1A', after=old)                           # data that is a number: the session dies
    at(35); refresh(ws); G['lane'].step(); writers_drained()                                      # the ETH fill again: FILLED; OI
    G['main'].step(); G['pulse'].step()                                                           # CONN_ERROR alarm, RECONNECT mark
    at(60); refresh(ws); G['main'].step()                                                         # health 2
    PLANT['/fapi/v1/klines?symbol=BTCUSDT&interval=1m&startTime='] = [(200, {}, j(kline_rows([-120, -60])))]
    send(ws, 'KL1', [kline('BTCUSDT', 0), kline('ETHUSDT', 0)])                                   # BTC 23:57 after 23:54: 2 bars missed
    pair(ws, 'TRD1', [trd('BTCUSDT', 9006, '68003.00', '0.010'), trd('ETHUSDT', 9505, '2500.90', '0.020')])
    pair(ws, 'AGG1', [agg('BTCUSDT', 5005, '68003.00', '0.010'), agg('ETHUSDT', 7006, '2500.90', '0.020')])
    send(ws, 'BOOK1', [book('BTCUSDT', 1002, '68002.90', '68003.10')])
    pair(ws, 'FORCE', [force('ETHUSDT', 'BUY', '2501.0', '3.000')])
    G['lane'].step(); writers_drained()                                                           # the klines (2 bars, FILLED); OI
    old = SESS['BOOK1']; ws.close_frame(old); live(ws, 'BOOK1', after=old)                         # reconnect: a close frame
    at(75); refresh(ws)
    old = SESS['MARK1']; ws.drop(old); live(ws, 'MARK1', after=old)                               # reconnect: a dropped socket
    send(ws, 'MARK1', [mark('BTCUSDT', '68003.00000000'), mark('ETHUSDT', '2500.95000000')])
    send(ws, 'BOOK1', [book('ETHUSDT', 2002, '2500.85', '2500.95')])
    at(90); refresh(ws); G['lane'].step(); writers_drained(); G['main'].step()
    at(120); refresh(ws); G['main'].step()                                                        # health 3
    send(ws, 'KL1', [kline('BTCUSDT', 60), kline('ETHUSDT', 60)])
    G['lane'].step(); writers_drained(); G['pulse'].step()
    at(150); refresh(ws)
    pair(ws, 'AGG1', [agg('BTCUSDT', 5006, '68004.00', '0.020'), agg('ETHUSDT', 7007, '2501.00', '0.030')])
    pair(ws, 'TRD1', [trd('BTCUSDT', 9007, '68004.00', '0.020'), trd('ETHUSDT', 9506, '2501.00', '0.030')])
    send(ws, 'BOOK1', [book('BTCUSDT', 1003, '68003.90', '68004.10')])
    send(ws, 'MARK1', [mark('BTCUSDT', '68004.00000000')])
    G['lane'].step(); writers_drained(); G['main'].step()
    at(180); refresh(ws)                                                                          # 31 Oct 00:00:00Z: every stream rolls
    pair(ws, 'AGG1', [agg('BTCUSDT', 5007, '68005.00', '0.030'), agg('ETHUSDT', 7008, '2501.10', '0.040')])
    pair(ws, 'TRD1', [trd('BTCUSDT', 9008, '68005.00', '0.030'), trd('ETHUSDT', 9507, '2501.10', '0.040')])
    pair(ws, 'FORCE', [force('BTCUSDT', 'SELL', '68004.0', '0.020')])
    send(ws, 'BOOK1', [book('BTCUSDT', 1004, '68004.90', '68005.10'), book('ETHUSDT', 2003, '2501.05', '2501.15')])
    send(ws, 'MARK1', [mark('BTCUSDT', '68005.00000000'), mark('ETHUSDT', '2501.10000000')])
    send(ws, 'KL1', [kline('BTCUSDT', 120, c='68005.0'), kline('ETHUSDT', 120)])                 # bars 23:59, received in hour 00
    G['lane'].step(); writers_drained(); G['main'].step()                                         # OI (00); health 4 (31 Oct)
    at(182); G['pulse'].step()                                                                    # RECV parts of hour 23
    at(240); refresh(ws)
    pair(ws, 'TRD1', [trd('BTCUSDT', 9009, '68006.00', '0.040')])
    send(ws, 'MARK1', [mark('BTCUSDT', '68006.00000000')])
    G['lane'].step(); writers_drained(); G['main'].step()                                         # OI; health 5
    at(365)                                                                                       # 125 s without a frame: all 9 silent
    for n in NAMES: live(ws, n, after=SESS[n])
    G['lane'].step(); writers_drained()                                                           # OI and top long/short (00)
    G['main'].step(); seal_child_done()                                                           # the seal child of hour 23; health 6
    at(370); refresh(ws); G['main'].step()                                                        # its marker found
    pair(ws, 'AGG1', [agg('BTCUSDT', 5008, '68007.00', '0.050')])
    pair(ws, 'TRD1', [trd('ETHUSDT', 9508, '2501.20', '0.050')])
    send(ws, 'BOOK1', [book('BTCUSDT', 1005, '68006.90', '68007.10')])
    G['pulse'].step()
    at(380); stop_held(ws)
    at(400); finish(ws)                                                                           # run_s 400: the stop; the last health row


def drive_restart(ws, root):
    G = GATES
    start(ws)
    G['lane'].step(); writers_drained()                                                           # OI and top long/short at 00:05:20
    PLANT['/fapi/v1/aggTrades?symbol=BTCUSDT&fromId=5009'] = [(500, {}, '{"code":-1000,"msg":"planted"}'),
                                                             (200, {}, j(agg_page('BTCUSDT', [5009, 5010])))]
    PLANT['/fapi/v1/klines?symbol=BTCUSDT&interval=1m&startTime='] = [(200, {}, j(kline_rows([180, 240]))), (200, {}, j(kline_rows([300])))]
    pair(ws, 'AGG1', [agg('BTCUSDT', 5011, '68010.00', '0.100'), agg('ETHUSDT', 7009, '2502.00', '0.200')])   # BTC: a gap across the restart
    pair(ws, 'TRD1', [trd('BTCUSDT', 9010, '68010.00', '0.100'), trd('ETHUSDT', 9509, '2502.00', '0.200')])
    send(ws, 'BOOK1', [book('BTCUSDT', 1006, '68009.90', '68010.10')])
    send(ws, 'MARK1', [mark('BTCUSDT', '68010.00000000')])
    send(ws, 'KL1', [kline('BTCUSDT', 120), kline('BTCUSDT', 360)])                               # 00:03 after 23:59: 3 bars missed
    pair(ws, 'FORCE', [force('ETHUSDT', 'SELL', '2501.5', '1.000')])
    G['lane'].step(); writers_drained()                                                           # the fill: 500 (retry in 30 s); klines: 2 of 3
    at(505); refresh(ws); G['main'].step(); G['pulse'].step()
    at(531); refresh(ws); G['pulse'].step(); G['lane'].step(); writers_drained()                  # the retries: the fill FILLED, the bar
    G['main'].step()
    at(540); stop_held(ws)
    at(560); finish(ws)


LOG, SESSIONS, OK = [], [], []


def output(name, rc, fail, out, err, ws=None):
    if ws is not None:
        seen = {}
        for rn, n, s in HIST:
            if rn == name: seen.setdefault(n, []).append(s)
        for n in NAMES:
            for k, s in enumerate(seen.get(n, [])):
                SESSIONS.append('%s\t%s\tsession %d\t%s\tpongs %d\ttexts %d\tclosed by the client %s' % (name, n, k + 1, s.path, len(s.pongs), len(s.texts), s.closed_by_client))
        paths = {}
        for s in ws.conns: paths[s.path] = paths.get(s.path, 0) + 1
        SESSIONS.extend('%s\tall\t%s\t%d connections' % (name, p, c) for p, c in sorted(paths.items()))
    LOG.append('RUN %s rc %s%s' % (name, rc, '' if not fail else ' DRIVER FAILED %s' % fail))
    for k, buf in (('', out), ('stderr: ', err)):
        text = buf.getvalue() if ws is None else buf.getvalue().replace(ws.base, '<WS>')
        LOG.extend('  %s%s' % (k, line) for line in text.splitlines())


def run(name, argv, ws=None, drive=None, root=None):
    """one call of the entry's main(argv); with a driver, against the server ws (made first: the settings name its URL)"""
    RUN[0] = name; out, err = io.StringIO(), io.StringIO(); fail = []
    for n, g in GATES.items():                                                                    # without a driver the main loop and the lane
        g.reset()                                                                                 # raise if they start (never hang); the pulse
        if drive is None and n != 'pulse': g.fail('no driver: this run must not start a recorder loop')   # thread waits for its stop
    th = None
    if drive is not None:
        def go():
            try: drive(ws, root)
            except Exception as e:
                fail.append('%s: %s' % (type(e).__name__, e)); traceback.print_exc(file=sys.__stderr__)
                for g in GATES.values(): g.fail(str(e))
        th = threading.Thread(target=go, daemon=True, name='scenario-driver'); th.start()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try: rc = E.main(argv)
            except SystemExit as e: rc = 'SystemExit %s' % e.code
            except Exception as e: rc = 'EXCEPTION %s: %s' % (type(e).__name__, e)
    finally:
        for g in GATES.values(): g.fail('the run ended')
    if th is not None:
        th.join(120)
        if th.is_alive(): fail.append('the driver did not end')
    output(name, rc, fail, out, err, ws)
    if ws is not None: ws.close()
    for rec in RECS:                                                                              # what the process's exit would do: the
        if rec is not None and rec.lock_fd is not None:                                           # signed Recorder never closes its lock fd
            os.close(rec.lock_fd); rec.lock_fd = None
    return rc, fail


def settings(path, root, ws_base='ws://127.0.0.1:1', **more):
    s = {'root': root, 'symbols': ['BTCUSDT', 'ETHUSDT'], 'ws_streams': ['aggTrade', 'trade', 'forceOrder', 'bookTicker', 'markPrice', 'kline1m'],
         'ws_base': ws_base, 'rest_base': REST_BASE, 'dvol': False, 'rotate_s': 0, 'silent_s': 100, 'batch_s': 100000.0,
         'batch_bytes': 1 << 40, 'fsync_s': 100000.0, 'oi_period_s': 30, 'ls_period_s': 300, 'ram_ceiling_mb': 1 << 20, 'seal': True}
    s.update(more)
    with open(path, 'w') as f: json.dump(s, f, sort_keys=True)
    return path


def server():
    ws = FW.FaFakeWS(); ws.hold = True
    return ws


def main():
    if os.path.exists(OUT): print('REFUSED: OUT exists: %s' % OUT); return 2
    signed, formats, seen, bad = origin()
    for x in seen: print('LOADED ' + x)
    if bad:
        for x in bad: print('WRONG ORIGIN ' + x)
        print('SCENARIO REFUSED: the code under test is not from %s' % CODE); return 3
    os.makedirs(OUT)
    with open(OUT.rstrip(os.sep) + '.origin.tsv', 'w') as f:
        f.write('# modules of the home loaded by %s (%s side): name, sha16, file\n' % (CODE, 'new' if NEW else 'old') + ''.join(x + '\n' for x in seen))
    os.environ['PYTHONPATH'] = CHILD_CLOCK + (os.pathsep + os.environ['PYTHONPATH'] if os.environ.get('PYTHONPATH') else '')
    tmp = tempfile.mkdtemp(prefix='fa_eq_', dir=os.environ.get('TMPDIR'))
    A = os.path.join(tmp, 'A')
    try:
        os.makedirs(os.path.join(A, 'state'))
        with open(os.path.join(A, 'state', 'last_ids.json'), 'w') as f:                         # a planted state: no background seed search
            json.dump({'aggTrade': {'BTCUSDT': [5000, ms(-30)], 'ETHUSDT': [7000, ms(-30)]}, 'trade': {'BTCUSDT': [9000, ms(-30)], 'ETHUSDT': [9500, ms(-30)]}}, f, sort_keys=True)
        ws = server(); sa1 = settings(os.path.join(tmp, 'settings_1.json'), A, ws.base, run_s=400)
        rc, f = run('record', ['record', '--settings', sa1, '--fill-ceil', '1800'], ws, drive_record, A); OK.append(rc == 0 and not f)
        at(450)
        sa2 = settings(os.path.join(tmp, 'settings_2.json'), A, run_s=60)
        OK.append(run('downtime', ['downtime', '--settings', sa2, '--reason', 'planned replay stop'])[0] == 0)
        at(500)
        ws = server(); sa2 = settings(os.path.join(tmp, 'settings_2.json'), A, ws.base, run_s=60)
        rc, f = run('restart', ['record', '--settings', sa2, '--fill-ceil', '1800'], ws, drive_restart, A); OK.append(rc == 0 and not f)
        at(600)
        OK.append(run('seal_again', ['seal', '--settings', sa2, '--hour', '2026103023'])[0] == 0)
        OK.append(run('seal_bad_hour', ['seal', '--settings', sa2, '--hour', '20261030'])[0] == 2)
        OK.append(run('downtime_open', ['downtime', '--settings', sa2, '--reason', 'second stop'])[0] == 0)
        OK.append(run('downtime_twice', ['downtime', '--settings', sa2, '--reason', 'third stop'])[0] == 2)
        lk = os.open(os.path.join(A, 'feed_v2.lock'), os.O_RDWR); fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        OK.append(run('already_running', ['record', '--settings', sa2, '--no-kline-fill'])[0] == 0)
        fcntl.flock(lk, fcntl.LOCK_UN); os.close(lk)
        sd = settings(os.path.join(tmp, 'settings_d.json'), A, nope=1)
        OK.append(run('refuse_unknown_key', ['record', '--settings', sd])[0] == 2)
        OK.append(run('refuse_no_settings', ['record'])[0] == 'SystemExit 2')
        OK.append(run('refuse_fill_ceil_2000', ['record', '--settings', sa2, '--fill-ceil', '2000'])[0] == 2)
        OK.append(str(run('refuse_fill_ceil_text', ['record', '--settings', sa2, '--fill-ceil', 'x'])[0]).startswith('EXCEPTION ValueError'))
        OK.append(str(run('refuse_fill_ceil_no_value', ['record', '--settings', sa2, '--fill-ceil'])[0]).startswith('EXCEPTION IndexError'))
        shutil.copytree(A, os.path.join(OUT, 'roots', 'A'))

        def clean(t):
            return t.replace(tmp, '<TMP>')
        with open(os.path.join(OUT, 'RUN.txt'), 'w') as f: f.write(clean('\n'.join(LOG) + '\n'))
        with open(os.path.join(OUT, 'sessions.tsv'), 'w') as f: f.write('\n'.join(SESSIONS) + '\n')
        with open(os.path.join(OUT, 'rest_requests.tsv'), 'w') as f: f.write('\n'.join(REQS) + '\n')
        with open(os.path.join(OUT, 'signed.tsv'), 'w') as f:
            f.write(''.join('%s\t%s\n' % (m, sha16(sys.modules[m].__file__)) for m in signed))
            f.write(''.join('format %s\t%s\n' % (k, sha16(p)) for k, p in sorted(formats.items())))
    except Exception:
        traceback.print_exc(); OK.append(False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('SCENARIO %s: %d runs into %s' % ('DONE' if all(OK) else 'UNEXPECTED rc', len(OK), OUT))
    return 0 if all(OK) else 3


if __name__ == '__main__':
    sys.exit(main())
