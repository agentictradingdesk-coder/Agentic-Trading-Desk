#!/usr/bin/env python3
"""equality_scenario_v1.py (Live/feed V1.6, LIVE4 31 Oct 2026; ARCHITECTURE.md 12.4, the change gate of FEED-HL, the Hyperliquid
recorder): ONE planted scenario REPLAYED through ONE code folder, every output into OUT, so two code folders (the old edition's
release_v17_1 entry with its feed_hl_v1, and this home's code/) can be compared byte for byte (equality_gate_v1.py). Run once per code
folder, each in its own process (both import a module named feed_v17_hl_main). Shaped as tests/avail/equality_scenario_v1.py (V1.5).
THE REPLAY: the recorder's own entry, main(argv), runs in this process against a scripted websocket server (hl_fake_ws_v1, 127.0.0.1)
and a planted info endpoint (urllib.request.urlopen replaced: the meta answers, then failures). Hyperliquid frames are sent in groups,
each closed by a ping BARRIER (its pong proves every frame before it was routed) and a wait until the writers' queue is empty; the
recorder's main loop (its time.sleep, main thread only) advances only when the scenario grants a step, so each health row is written at
a known point. NO WALL CLOCK: time.time_ns, time.time, time.monotonic(_ns) and time.gmtime() are one planted clock, moved only by the
scenario between groups, never by more than 60 s while a session is live (SILENT_S) except the one planned silent period; stdlib
modules that bind clocks at import (queue, threading, subprocess) are imported before the clocks are planted, so their timeouts stay
real. The writers' batch and fsync periods are set far beyond the scenario (settings), so each stream's rows reach disk in one batch
when the run stops (no thread timing in the segments); every data frame is in one receive hour (23 of 30 Oct); the silent period
crosses midnight, so the marks and health files of 31 Oct are written too.
THE RUNS (OUT/RUN.txt: rc, stdout, stderr of each; the run's root folder named <TMP>, its websocket URL <WS>):
  record    meta answered (8 coins, one delisted); the roster BTC ETH 1000PEPE VET OLD; the default keep-list (kBONK, OP): 5 coins,
            15 subscriptions; trades, activeAssetCtx and l2Book for BTC, ETH, kPEPE, kBONK, OP; a subscriptionResponse, pong and error
            channel; malformed frames (not JSON, invalid UTF-8, a bad side, a non-object item, a missing ctx field, 3 book sides, an
            exponent price); an unknown coin XYZ (not subscribed: recorded); an unlisted ctx field; a 2-item frame (the raw text once);
            reconnects: a close frame, a frame whose JSON is a list (the session dies, see DESIGN risks), a silent period of 61 s
            (across midnight), a dropped socket whose reconnect is held in its handshake; 6 health rows; stops at --run-s 300
            while that reconnect is held (no live session at the stop: see stop_in_handshake)
  restart   the same root: meta fails -> the saved coin list; an explicit --keep file (a comment, a duplicate, a lower-case symbol);
            one session, frames in hour 00 of 31 Oct, its socket dropped; stops at --run-s 60 during the held reconnect
  refusals  --coins given; no --settings (argparse); the lock held; 334 coins = 1,002 subscriptions over 1,000; no coin (meta fails,
            nothing saved); an unknown settings key; a missing --keep file
OUTPUTS: RUN.txt; roots/A, roots/B, roots/C (the record roots whole: live parts and their fsync logs, health jsonl, marks, state, lock);
client_frames.tsv (what the recorder sent per run and connection, its 30 s real-time pings left out); meta_requests.tsv (every info
request); signed.tsv (each signed feed_v2_* module loaded, sha16: both sides must run the same library); keep_list.tsv (the default
keep-list read, sha16 and text). Not deterministic by design and checked by the gate: the process id (health 'pid', the 'up:' line),
the process memory (health rss_mb, arrow.allocated_mb, arrow.peak_mb).
ASSERTED, else exit 3 before any run: the entry is CODE's feed_v17_hl_main.py; every feed_v2_* module is from the code folder's
tree/team/FEED/code (old: CODE/../code); new: every hl_* module from CODE, no feed_hl_v1 loaded; old: feed_hl_v1 from that folder.
USE: python3 -B equality_scenario_v1.py <code folder> <OUT>   (OUT must not exist; exit 0 = every run as expected)
  code folder = this home's code/ (hl_l0_base.py there) or an old edition's tree/team/FEED/release_v17_1 (feed_v17_hl_main.py there)."""
import os
import sys

CODE, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
NEW = os.path.isfile(os.path.join(CODE, 'hl_l0_base.py'))
FEED = os.path.abspath(os.path.join(CODE, '..', 'tree', 'team', 'FEED') if NEW else os.path.join(CODE, '..'))
SIGNED = os.path.join(FEED, 'code')
TESTS = os.path.dirname(os.path.abspath(__file__))
os.environ.pop('FEED_SIGNED_CODE', None)

import calendar, contextlib, fcntl, hashlib, io, json, queue, shutil, socket, ssl, subprocess, tempfile, threading, time, traceback  # noqa: E401,E402,F401
import urllib.request                                                                             # noqa: E402
import pyarrow, pyarrow.compute, pyarrow.ipc, pyarrow.parquet                                     # noqa: E402,F401
sys.path.insert(0, TESTS)
import hl_fake_ws_v1 as FW                                                                        # noqa: E402

# ---------------------------------------------------------------- the planted clock (this process only)
REAL_SLEEP, REAL_MONO, REAL_GMTIME = time.sleep, time.monotonic, time.gmtime
W0_NS = calendar.timegm((2026, 10, 30, 23, 56, 30)) * 10**9                                       # T = 0: 30 Oct 23:56:30Z
M0_NS = 80000 * 10**9
T = [0]                                                                                           # ns since W0


def at(seconds):
    T[0] = int(seconds) * 10**9


time.time_ns = lambda: W0_NS + T[0]
time.time = lambda: (W0_NS + T[0]) / 1e9
time.monotonic_ns = lambda: M0_NS + T[0]
time.monotonic = lambda: (M0_NS + T[0]) / 1e9
time.gmtime = lambda *a: REAL_GMTIME(*a) if a and a[0] is not None else REAL_GMTIME((W0_NS + T[0]) // 10**9)


class Steps(object):
    """the recorder's main loop sleeps here (HLRecorder.run only): one granted step = one loop turn (health when 60 s passed, the run_s end)"""
    def __init__(self):
        self.cv = threading.Condition(); self.reset()

    def reset(self):
        self.waiting = False; self.grants = 0; self.loops = 0; self.done = False; self.abort = None

    def sleep(self, s):
        f = sys._getframe(1)                                                                      # only HLRecorder.run's loop sleep is a step
        if f.f_code.co_name != 'run' or type(f.f_locals.get('self')).__name__ != 'HLRecorder':
            return REAL_SLEEP(s)                                                                  # (subprocess's polls in rss_mb, the threads)
        with self.cv:
            self.waiting = True; self.cv.notify_all()
            while self.grants == 0 and self.abort is None:
                self.cv.wait(0.2)
            self.waiting = False
            if self.abort is not None:
                raise RuntimeError('scenario driver: %s' % self.abort)
            self.grants -= 1; self.loops += 1; self.cv.notify_all()

    def _until(self, cond, what):
        end = REAL_MONO() + 30
        while not cond():
            if REAL_MONO() > end: raise RuntimeError('scenario: timed out waiting for %s' % what)
            self.cv.wait(0.2)

    def step(self):
        with self.cv:
            self._until(lambda: self.waiting or self.done, 'the main loop to sleep')
            if self.done: raise RuntimeError('scenario: step asked after the run ended')
            n = self.loops; self.grants += 1; self.cv.notify_all()
            self._until(lambda: (self.loops > n and self.waiting) or self.done, 'the main loop turn')

    def finish(self):
        with self.cv:
            self.done = True; self.cv.notify_all()

    def fail(self, why):
        with self.cv:
            self.abort = why; self.cv.notify_all()


STEPS = Steps()
time.sleep = STEPS.sleep

# ---------------------------------------------------------------- the planted info endpoint
META, REQS = [], []


def fake_urlopen(req, timeout=None):
    REQS.append('\t'.join([RUN[0], req.full_url, req.get_method(), repr(req.data), repr(sorted(req.header_items())), repr(timeout)]))
    a = META.pop(0) if META else OSError('no planted answer')
    if isinstance(a, BaseException): raise a
    return io.BytesIO(json.dumps(a).encode())


urllib.request.urlopen = fake_urlopen

# ---------------------------------------------------------------- the code under test, and where it came from
sys.path.insert(0, CODE)
import feed_v17_hl_main as E                                                                      # noqa: E402


def sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def origin():
    """the files the modules came from; the reasons the run must not go on, if any"""
    bad, seen = [], []
    def where(m): return os.path.dirname(os.path.realpath(sys.modules[m].__file__))
    if where('feed_v17_hl_main') != os.path.realpath(CODE): bad.append('entry from %s' % where('feed_v17_hl_main'))
    signed = sorted(m for m in sys.modules if m.startswith('feed_v2_'))
    for m in signed:
        seen.append('%s %s' % (m, sys.modules[m].__file__))
        if where(m) != os.path.realpath(SIGNED): bad.append('%s from %s' % (m, where(m)))
    if NEW:
        hl = sorted(m for m in sys.modules if m.startswith('hl_l'))
        want = sorted(n[:-3] for n in os.listdir(CODE) if n.startswith('hl_') and n.endswith('.py'))
        if hl != want: bad.append('hl_ modules loaded %s, in CODE %s' % (hl, want))
        for m in hl:
            seen.append('%s %s' % (m, sys.modules[m].__file__))
            if where(m) != os.path.realpath(CODE): bad.append('%s from %s' % (m, where(m)))
        if 'feed_hl_v1' in sys.modules: bad.append('feed_hl_v1 loaded by the new code')
        keep_want = os.path.join(FEED, 'release_v17_1', 'settings', 'KEEP_ADD_V1.csv')
    else:
        if 'feed_hl_v1' not in sys.modules or where('feed_hl_v1') != os.path.realpath(SIGNED): bad.append('feed_hl_v1 not from %s' % SIGNED)
        else: seen.append('feed_hl_v1 %s' % sys.modules['feed_hl_v1'].__file__)
        if any(m.startswith('hl_l') for m in sys.modules): bad.append('hl_ modules loaded by the old code')
        keep_want = os.path.join(CODE, 'settings', 'KEEP_ADD_V1.csv')
    if os.path.realpath(E.KEEP_DEFAULT) != os.path.realpath(keep_want): bad.append('keep-list default %s, want %s' % (E.KEEP_DEFAULT, keep_want))
    seen.append('keep-list %s' % E.KEEP_DEFAULT)
    return signed, seen, bad


# ---------------------------------------------------------------- the frames
def j(x): return json.dumps(x, separators=(',', ':'))


def trade(coin, tid, ms, px='81360.0', sz='0.08662', side='A', **kw):
    d = {'coin': coin, 'side': side, 'px': px, 'sz': sz, 'time': ms, 'hash': '0x%x' % tid, 'tid': tid, 'users': ['0xb%d' % tid, '0xs%d' % tid]}
    d.update(kw)
    return d


def ctx(coin, mark='81811.0', **extra):
    c = {'funding': '0.0000125', 'openInterest': '43814.79056', 'prevDayPx': '82808.0', 'dayNtlVlm': '3076446133.0403013229',
         'premium': '0.000048895', 'oraclePx': '81808.0', 'markPx': mark, 'midPx': '81812.5', 'impactPxs': ['81812.0', '81813.0'],
         'dayBaseVlm': '37311.12345'}
    c.update(extra)
    return j({'channel': 'activeAssetCtx', 'data': {'coin': coin, 'ctx': c}})


def book(coin, ms, bids=(('81812.0', '3.66', 14), ('81811.0', '1', 2)), asks=(('81813.0', '0.5', 1),)):
    lv = [[{'px': p, 'sz': s, 'n': n} for p, s, n in bids], [{'px': p, 'sz': s, 'n': n} for p, s, n in asks]]
    return j({'channel': 'l2Book', 'data': {'coin': coin, 'time': ms, 'levels': lv}})


def trades(*items):
    return j({'channel': 'trades', 'data': list(items)})


def ms(seconds):
    return (W0_NS // 10**6) + int(seconds * 1000)


# ---------------------------------------------------------------- the runs
RUN = ['-']
LOG, CLIENT = [], []
OK = []


def writers_drained(timeout=30):
    end = REAL_MONO() + timeout
    while REAL_MONO() < end:
        ws = [getattr(getattr(t, '_target', None), '__self__', None) for t in threading.enumerate() if t.name == 'writers' and t.is_alive()]
        ws = [w for w in ws if w is not None and not w.stop.is_set()]
        if len(ws) == 1 and ws[0].q.empty() and not any(ws[0].queued.values()):
            return
        REAL_SLEEP(0.002)
    raise RuntimeError('scenario: the writers queue did not drain')


def marks_lines(root, n, timeout=30):
    end = REAL_MONO() + timeout
    while REAL_MONO() < end:
        d = os.path.join(root, 'marks'); got = 0
        if os.path.isdir(d):
            for f in os.listdir(d):
                with open(os.path.join(d, f)) as fh: got += sum(1 for _ in fh)
        if got >= n: return
        REAL_SLEEP(0.002)
    raise RuntimeError('scenario: %d marks lines not written' % n)


def group(ws, i, frames):
    for f in frames:
        ws.send_bytes(i, f) if isinstance(f, bytes) else ws.send(i, f)
    ws.barrier(i); writers_drained()


def stop_in_handshake(ws, i, t):
    """the session i ends (the socket closed, no close frame) at t; the reconnect is held in its handshake, so the run stops with no
    live session: the reader thread is inside connect(), not reading a socket the stop closes (a stop during a live read may or may
    not count one more drop, OSError EBADF, by thread timing: not deterministic, so never part of the replay)"""
    at(t); ws.stall_from = i + 1; ws.drop(i); ws.wait_conn(i + 1)


def drive_record(ws, root):
    ws.wait_conn(0, 15)
    STEPS.step()                                                                                  # health 1 (the first loop turn)
    group(ws, 0, ['{"channel":"subscriptionResponse","data":{"method":"subscribe","subscription":{"type":"trades","coin":"BTC"}}}',
                  trades(trade('BTC', 1001, ms(0.1)), trade('BTC', 1002, ms(0.2), side='B', px='81361.5', sz='1')),   # 2 fills: raw once
                  ctx('BTC'), book('BTC', ms(0.3)),
                  trades(trade('ETH', 2001, ms(0.4), px='3010.25', sz='2.5')), ctx('ETH', mark='3010.5'), book('ETH', ms(0.5), bids=(('3010.1', '4', 3),), asks=()),
                  trades(trade('kPEPE', 3001, ms(0.6), px='0.012345', sz='100000'))])
    at(30)
    group(ws, 0, ['not json {', b'\xff\xfe{', trades(trade('BTC', 1003, ms(30.1), side='X'), trade('BTC', 1004, ms(30.2))),   # a bad side, then a good fill
                  j({'channel': 'trades', 'data': [1, trade('ETH', 2002, ms(30.3))]}),                                      # a non-object item
                  trades(trade('XYZ', 9001, ms(30.4))),                                                                     # a coin not subscribed
                  '{"channel":"pong"}', '{"channel":"error","data":"Invalid subscription"}',
                  ctx('kPEPE', mark='0.0123', newField='1'),                                                                 # an unlisted field
                  book('kPEPE', ms(30.5), bids=(('0.01234', '500000', 7),), asks=(('0.01236', '1', 1), ('0.01237', '2', 2)))])
    STEPS.step()                                                                                  # T 30: no health
    at(60); STEPS.step()                                                                          # health 2
    group(ws, 0, [j({'channel': 'activeAssetCtx', 'data': {'coin': 'ETH', 'ctx': {'funding': '0.1'}}}),                    # a missing field
                  j({'channel': 'l2Book', 'data': {'coin': 'ETH', 'time': ms(60.1), 'levels': [[], [], []]}}),              # 3 sides
                  trades(trade('ETH', 2003, ms(60.2), px='1e5')),                                                           # exponent price
                  ctx('ETH', mark='3011.0', midPx=None), book('ETH', ms(60.3), bids=(), asks=(('3011.2', '0.25', 1),))])
    at(90); ws.close_frame(0)                                                                     # reconnect 1: a close frame
    ws.wait_conn(1, 15); marks_lines(root, 1)
    STEPS.step()                                                                                  # T 90: no health
    group(ws, 1, [trades(trade('ETH', 2004, ms(90.1)), trade('ETH', 2005, ms(90.2))), ctx('kBONK', mark='0.0215'), book('OP', ms(90.3))])
    at(120); STEPS.step()                                                                         # health 3
    ws.send(1, '[1,2]')                                                                           # reconnect 2: a JSON list kills the session
    ws.wait_conn(2, 15); marks_lines(root, 2)
    at(150)
    group(ws, 2, [trades(trade('kPEPE', 3002, ms(150.1))), book('BTC', ms(150.2)), ctx('OP', mark='1.234')])
    STEPS.step()                                                                                  # T 150: no health
    at(180); STEPS.step()                                                                         # health 4
    ws.barrier(2)
    at(241)                                                                                       # reconnect 3: silent 61 s, across midnight
    ws.wait_conn(3, 15); marks_lines(root, 3)
    STEPS.step()                                                                                  # health 5 (31 Oct)
    group(ws, 3, ['{"channel":"subscriptionResponse","data":{}}', '{"channel":"pong"}'])          # no data after midnight (one hour)
    stop_in_handshake(ws, 3, 270)
    at(300); STEPS.step()                                                                         # the run_s end; health 6 at the stop


def drive_restart(ws, root):
    ws.wait_conn(0, 15)
    STEPS.step()                                                                                  # health 1
    group(ws, 0, [trades(trade('OP', 4001, ms(400.1), px='1.2345', sz='10'), trade('OP', 4002, ms(400.2), px='1.2346', sz='11', side='B')),
                  ctx('kSHIB', mark='0.00001234'), book('BTC', ms(400.3)), trades(trade('BTC', 1005, ms(400.4), px='81400.0'))])
    stop_in_handshake(ws, 0, 430)
    at(460); STEPS.step()                                                                         # health 2 and the run_s end; health 3


def run(name, argv, drive=None, root=None):
    RUN[0] = name; STEPS.reset(); out, err = io.StringIO(), io.StringIO(); fail = []
    ws = th = None
    if drive is not None:
        ws = FW.HLFakeWS(); argv = argv + ['--ws-url', ws.url]

        def go():
            try: drive(ws, root)
            except Exception as e:
                fail.append('%s: %s' % (type(e).__name__, e)); STEPS.fail(str(e))
        th = threading.Thread(target=go, daemon=True, name='scenario-driver'); th.start()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try: rc = E.main(argv)
            except SystemExit as e: rc = 'SystemExit %s' % e.code
            except Exception as e: rc = 'EXCEPTION %s: %s' % (type(e).__name__, e)
    finally:
        STEPS.finish()
    if th is not None:
        th.join(60)
        if th.is_alive(): fail.append('the driver did not end')
    if ws is not None:
        for i, cn in sorted(ws.conns.items()):
            CLIENT.append('%s\tconn %d\tpath %s\t%d texts%s' % (name, i, cn.path, len(cn.texts), ' (held in its handshake)' if cn.stalled else ''))
            CLIENT.extend('%s\tconn %d\t%s' % (name, i, t) for t in cn.texts)
        ws.close()
    LOG.append('RUN %s rc %s%s' % (name, rc, '' if not fail else ' DRIVER FAILED %s' % fail))
    for k, buf in (('', out), ('stderr: ', err)):
        text = buf.getvalue() if ws is None else buf.getvalue().replace(ws.url, '<WS>')                # the run's port
        LOG.extend('  %s%s' % (k, line) for line in text.splitlines())
    return rc, fail


def settings(path, root, symbols, **more):
    s = {'root': root, 'symbols': symbols, 'batch_s': 100000.0, 'batch_bytes': 1 << 40, 'fsync_s': 100000.0}
    s.update(more)
    with open(path, 'w') as f: json.dump(s, f)
    return path


def main():
    if os.path.exists(OUT): print('REFUSED: OUT exists: %s' % OUT); return 2
    signed, seen, bad = origin()
    for x in seen: print('LOADED ' + x)
    if bad:
        for x in bad: print('WRONG ORIGIN ' + x)
        print('SCENARIO REFUSED: the code under test is not from %s' % CODE); return 3
    os.makedirs(OUT)
    tmp = tempfile.mkdtemp(prefix='hl_eq_', dir=os.environ.get('TMPDIR'))
    A, B, C = (os.path.join(tmp, x) for x in 'ABC')
    try:
        sa = settings(os.path.join(tmp, 'settings_A.json'), A, ['BTCUSDT', 'ETHUSDT', '1000PEPEUSDT', 'VETUSDT', 'OLDUSDT'])
        universe = [{'name': n} for n in ('BTC', 'ETH', 'kPEPE', 'kBONK', 'OP', 'kSHIB', 'SOL')] + [{'name': 'OLD', 'isDelisted': True}]
        META[:] = [{'universe': universe}]
        rc, f = run('record', ['--settings', sa, '--run-s', '300'], drive_record, A); OK.append(rc == 0 and not f)
        at(400)
        keep = os.path.join(tmp, 'keep_restart.csv')
        with open(keep, 'w') as fh: fh.write('symbol\nOPUSDT\n# a comment\n1000SHIBUSDT\nbtcusdt\n')
        META[:] = [OSError('info endpoint down')]
        rc, f = run('restart', ['--settings', sa, '--keep', keep, '--run-s', '60'], drive_restart, A); OK.append(rc == 0 and not f)
        at(500)
        OK.append(run('refuse_coins_given', ['--settings', sa, '--coins', 'BTC'])[0] == 2)
        OK.append(run('refuse_no_settings', [])[0] == 'SystemExit 2')
        lk = open(os.path.join(A, 'hl.lock'), 'a+'); fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        META[:] = [OSError('info endpoint down')]
        OK.append(run('refuse_lock_held', ['--settings', sa])[0] == 2)
        fcntl.flock(lk, fcntl.LOCK_UN); lk.close()
        many = ['C%03dUSDT' % k for k in range(1, 335)]
        sb = settings(os.path.join(tmp, 'settings_B.json'), B, many)
        META[:] = [{'universe': [{'name': x[:-4]} for x in many]}]
        OK.append(run('refuse_1002_subscriptions', ['--settings', sb])[0] == 2)
        sc = settings(os.path.join(tmp, 'settings_C.json'), C, ['BTCUSDT'])
        META[:] = [OSError('info endpoint down')]
        OK.append(run('refuse_no_coin', ['--settings', sc])[0] == 2)
        sd = settings(os.path.join(tmp, 'settings_D.json'), C, ['BTCUSDT'], nope=1)
        OK.append(str(run('refuse_unknown_key', ['--settings', sd])[0]).startswith('EXCEPTION SettingsError'))
        OK.append(str(run('refuse_keep_missing', ['--settings', sa, '--keep', os.path.join(tmp, 'missing.csv')])[0]).startswith('EXCEPTION FileNotFoundError'))
        for x, name in ((A, 'A'), (B, 'B'), (C, 'C')):
            if os.path.isdir(x): shutil.copytree(x, os.path.join(OUT, 'roots', name))

        def clean(t):
            return t.replace(tmp, '<TMP>')
        with open(os.path.join(OUT, 'RUN.txt'), 'w') as f: f.write(clean('\n'.join(LOG) + '\n'))
        with open(os.path.join(OUT, 'client_frames.tsv'), 'w') as f: f.write('\n'.join(CLIENT) + '\n')
        with open(os.path.join(OUT, 'meta_requests.tsv'), 'w') as f: f.write('\n'.join(REQS) + '\n')
        with open(os.path.join(OUT, 'signed.tsv'), 'w') as f:
            f.write(''.join('%s\t%s\n' % (m, sha16(sys.modules[m].__file__)) for m in signed))
        with open(E.KEEP_DEFAULT, 'rb') as fh: kb = fh.read()
        with open(os.path.join(OUT, 'keep_list.tsv'), 'w') as f:
            f.write('KEEP_ADD_V1.csv\t%s\n%s' % (hashlib.sha256(kb).hexdigest()[:16], kb.decode()))
    except Exception:
        traceback.print_exc(); OK.append(False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('SCENARIO %s: %d runs into %s' % ('DONE' if all(OK) else 'UNEXPECTED rc', len(OK), OUT))
    return 0 if all(OK) else 3


if __name__ == '__main__':
    sys.exit(main())
