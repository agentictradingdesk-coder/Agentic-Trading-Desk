"""tests of feed_v2_main (B7, LIVE4): settings (defaults, unknown key refused, env wins, roster), the connection plan, the guards (DISK STOP
keeps the process and exits 0 once space is back; RAM CEILING exits 0), roster change, DVOL rows, polls; and the REAL COMMAND end to end on
a fake websocket + fake HTTP server on 127.0.0.1 (no exchange): one writer (second start 'already running', rc 0), a run with A + B
merged and health written, the 23 h rotation scaled to 1.5 s (T5 form: no row lost, none twice), the clock hook, RAM ceiling, disk stop,
the seal command (and 'already sealed'). Each command run is a few seconds."""
import os, sys, json, time, fcntl, calendar, tempfile, threading, subprocess, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); CODE = os.path.join(HERE, '..', 'code')
sys.path.insert(0, CODE); sys.path.insert(0, HERE)
import feed_v2_main as M, feed_v2_recv as V, feed_v2_seal as SL, feed_v2_read as RD, feed_v2_marks as MK, feed_v2_segment as S
from fake_ws_v1 import FakeWS
from test_feed_v2_rest import Fake as FakeHTTP

MAIN = os.path.join(CODE, 'feed_v2_main.py')


def write_settings(d, **kw):
    s = {'root': os.path.join(d, 'rec'), 'symbols': ['BTCUSDT'], 'lab_coins': [], 'dvol': False, 'seal': False,
         'ws_streams': ['aggTrade'], 'health_period_s': 1, 'guard_period_s': 0.3, 'run_s': 3}
    s.update(kw); p = os.path.join(d, 'settings.json'); open(p, 'w').write(json.dumps(s)); return p, s


def run_cmd(args, env_extra=None, timeout=60):
    env = dict(os.environ); env.update(env_extra or {})
    for k in ('FEEDV2_ROOT', 'FEEDV2_SYMBOLS'): env.pop(k, None)
    return subprocess.run([sys.executable, '-B', MAIN] + args, capture_output=True, text=True, timeout=timeout, env=env)


def ticking(stream, sym='BTCUSDT', rate=40):
    """a script for FakeWS: every connection sends the SAME id sequence by wall clock (ids rise rate a second), so two live connections
    carry the same ids at about the same time; each connection sends each id once, in order."""
    t0 = time.time()
    def script(i):
        def gen():
            last = int((time.time() - t0) * rate)
            while True:
                now = int((time.time() - t0) * rate)
                for k in range(last + 1, now + 1):
                    T = int(time.time() * 1000)
                    if stream == 'aggTrade':
                        d = {'e': 'aggTrade', 'E': T, 's': sym, 'a': k, 'p': '100.10', 'q': '0.5', 'f': 2 * k, 'l': 2 * k + 1, 'T': T, 'm': False}
                    else:
                        d = {'e': 'trade', 'E': T, 'T': T, 's': sym, 't': k, 'p': '100.10', 'q': '0.5', 'X': 'MARKET', 'm': False}
                    yield ('text', json.dumps({'stream': sym.lower() + '@' + stream, 'data': d}))
                last = now; yield ('sleep', 0.02)
        return gen()
    return script


def all_rows(root, stream, cols):
    out = {c: [] for c in cols}
    for h in sorted(os.listdir(os.path.join(root, 'live'))):
        t, _ = RD.read_live_hour(root, h.split('=')[1], stream)
        if t is not None:
            for c in cols: out[c] += t.column(c).to_pylist()
    return out


class Settings(unittest.TestCase):
    def setUp(self): self.d = tempfile.mkdtemp(prefix='b7s_')
    def test_defaults_env_and_unknown(self):
        p, _ = write_settings(self.d)
        s = M.load_settings(p, env={'FEEDV2_SYMBOLS': 'ethusdt, SOLUSDT', 'FEEDV2_WS_BASE': 'ws://x:1'})
        self.assertEqual((s['symbols'], s['ws_base'], s['fsync_s'], s['rotate_s'], s['overlap_s']), (['ETHUSDT', 'SOLUSDT'], 'ws://x:1', 0.8, 82800, 60))
        self.assertEqual(s['lock_path'], os.path.join(s['root'], 'feed_v2.lock')); self.assertEqual(s['queue_caps']['aggTrade'], 200000)
        p2, _ = write_settings(self.d, fsync=1)
        self.assertRaises(M.SettingsError, M.load_settings, p2, env={})
    def test_roster_newest_on_or_before_today(self):
        rd = os.path.join(self.d, 'roster'); os.makedirs(rd)
        for day, syms in (('20261012', ['BTCUSDT']), ('20261019', ['BTCUSDT', 'ETHUSDT']), ('20261026', ['XRPUSDT'])):
            open(os.path.join(rd, 'ROSTER_%s.csv' % day), 'w').write('# comment\nrank,coin,binance_symbol\n' + ''.join('%d,X,%s\n' % (i, x) for i, x in enumerate(syms)))
        p, _ = write_settings(self.d, symbols=[], roster_dir=rd)
        s = M.load_settings(p, env={}, today='20261022')
        self.assertEqual((s['roster_file'], s['symbols'], s['lab_coins']), ('ROSTER_20261019.csv', ['BTCUSDT', 'ETHUSDT'], []))
    def test_plan(self):
        p, _ = write_settings(self.d, symbols=['A1', 'B2', 'C3'], ws_streams=['aggTrade', 'forceOrder', 'depth'], chunks={'aggTrade': 2, 'depth': 3}, ws_base='ws://h:1')
        pl = M.plan(M.load_settings(p, env={}))
        self.assertEqual([x[0] for x in pl], ['AGG1A', 'AGG1B', 'AGG2A', 'AGG2B', 'FORCEA', 'FORCEB', 'DEP1'])
        self.assertEqual(pl[0][1], 'ws://h:1/market/stream?streams=a1@aggTrade/b2@aggTrade')          # Binance URL split: /market
        self.assertEqual(pl[4][1:], ('ws://h:1/market/ws/!forceOrder@arr', ['!forceOrder@arr'], '!forceOrder@arr'))
        self.assertEqual(pl[6][1:], ('ws://h:1/stream?streams=a1@depth@100ms/b2@depth@100ms/c3@depth@100ms', ['a1@depth@100ms', 'b2@depth@100ms', 'c3@depth@100ms'], None))
    def test_every_stream_on_its_served_path(self):
        p, _ = write_settings(self.d, symbols=['A1'], ws_base='ws://h:1', ws_streams=['aggTrade', 'trade', 'forceOrder', 'bookTicker', 'depth', 'markPrice', 'kline1m', 'ticker'])
        got = {x[0]: x[1].split('?')[0].replace('ws://h:1', '') for x in M.plan(M.load_settings(p, env={}))}
        self.assertEqual(got, {'AGG1A': '/market/stream', 'AGG1B': '/market/stream', 'TRD1A': '/stream', 'TRD1B': '/stream', 'FORCEA': '/market/ws/!forceOrder@arr',
                               'FORCEB': '/market/ws/!forceOrder@arr', 'BOOK1': '/stream', 'DEP1': '/stream', 'MARK1': '/market/stream',
                               'KL1': '/market/stream', 'TICK1': '/market/stream'})   # 23 Oct: bookTicker A + B; ticker served on /market only (live check 09:52Z)
    def test_exch_time_tied_to_the_sealer(self):
        self.assertEqual(V.EXCH_TIME, SL.EXCH_TIME)


class Stub(object):
    def __init__(self, **kw): self.__dict__.update(kw)


class Guards(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='b7g_'); p, _ = write_settings(self.d, disk_alarm_bytes=100, disk_stop_bytes=20, ram_ceiling_mb=500)
        self.r = M.Recorder(M.load_settings(p, env={})); os.makedirs(self.r.root)
        self.r.writers = Stub(fatal=None); self.r.lane = Stub(banned=False); self.r.marks = MK.Marks(self.r.root); self.stops = []
        self.r.stop_recording = lambda: self.stops.append(1)
        self.free = [1000]; self.rss = [100]
        self._du, self._rss = M.shutil.disk_usage, M.rss_mb
        M.shutil.disk_usage = lambda p: Stub(free=self.free[0]); M.rss_mb = lambda pid=None: self.rss[0]
    def tearDown(self):
        M.shutil.disk_usage, M.rss_mb = self._du, self._rss
    def alarms(self):
        return open(os.path.join(self.r.s['health_dir'], 'alarms_%s.tsv' % time.strftime('%Y-%m-%d', time.gmtime()))).read()
    def test_disk_low_stop_back(self):
        self.assertIsNone(self.r.guard())
        self.free[0] = 50; self.assertIsNone(self.r.guard()); self.assertIn('DISK LOW 50 < 100', self.alarms())
        self.free[0] = 10; self.assertIsNone(self.r.guard()); self.assertTrue(self.r.disk_stopped); self.assertEqual(self.stops, [1])
        self.assertIn('DISK STOP 10 < 20', self.alarms()); self.assertIsNone(self.r.guard()); self.assertEqual(self.stops, [1])   # once, no loop
        self.free[0] = 150; self.assertTrue(self.r.guard().startswith('DISK BACK 150 >= 100'))
    def test_ram_ceiling_and_write_error(self):
        self.rss[0] = 600; self.assertEqual(self.r.guard(), 'RAM CEILING'); self.assertIn('RAM CEILING 600 > 500', self.alarms())
        self.rss[0] = 100; self.r.writers.fatal = 'SPOOL FULL 9 > 8'; self.assertEqual(self.r.guard(), 'SPOOL FULL 9 > 8')
    def test_roster_change_exits_with_a_mark(self):
        rd = os.path.join(self.d, 'roster'); os.makedirs(rd); self.r.s['roster_dir'] = rd; self.r.s['roster_file'] = 'ROSTER_20261019.csv'
        open(os.path.join(rd, 'ROSTER_20261019.csv'), 'w').write('rank,coin,binance_symbol\n1,B,BTCUSDT\n'); self.assertIsNone(self.r.roster_check())
        open(os.path.join(rd, 'ROSTER_20261020.csv'), 'w').write('rank,coin,binance_symbol\n1,B,BTCUSDT\n2,E,ETHUSDT\n')
        self.assertIn('ROSTER ROSTER_20261020.csv landed', self.r.roster_check())
        self.assertIn('ROSTER', open(self.r.marks.path(time.time_ns())).read())


class Small(unittest.TestCase):
    def test_dvol_rows_and_twin(self):
        out = []; r = M.RpcRouter(lambda s, row: out.append(row))
        msg = '{"jsonrpc":"2.0","method":"subscription","params":{"channel":"deribit_volatility_index.btc_usd","data":{"timestamp":1619777946007,"volatility":129.36,"index_name":"btc_usd"}}}'
        r.route('DVOL', msg, 5, 6, 1); r.route('DVOL~', msg, 7, 8, 1); r.route('DVOL', '{"jsonrpc":"2.0","id":1,"result":["x"]}', 9, 9, 2)
        self.assertEqual(len(out), 1); self.assertEqual((out[0]['index_name'], out[0]['conn'], out[0]['src']), ('btc_usd', 'DVOL', 'ws'))
        self.assertEqual((r.stats['dup_dvol'], r.stats['other']), (1, 1))
    def test_poller_one_in_flight(self):
        asks = []; lane = Stub(submit=lambda kind, path, cb, episode=False: asks.append((kind, path, cb))); rows = []
        p = M.Poller(lane, lambda s, r: rows.append((s, r)), 'oi', 'openInterest', '/fapi/v1/openInterest?symbol=%s', 10)
        p.due(100, ['BTCUSDT']); p.due(105, ['BTCUSDT']); p.due(111, ['BTCUSDT'])
        self.assertEqual(len(asks), 1); self.assertEqual(p.stats['skipped_inflight'], 1)
        asks[0][2](200, '{"openInterest":"10659.509","symbol":"BTCUSDT","time":1589437530011}', {'req_sent_ns': 1, 'resp_recv_ns': 2, 'resp_recv_mono_ns': 3, 'used_weight': 7})
        self.assertEqual((rows[0][0], rows[0][1]['src'], rows[0][1]['used_weight'], rows[0][1]['time']), ('openInterest', 'rest_poll', 7, 1589437530011))
        p.due(121, ['BTCUSDT']); self.assertEqual(len(asks), 2)


class Command(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='b7c_'); self.http = FakeHTTP(); self.ws = None
    def tearDown(self):
        if self.ws: self.ws.close()
        self.http.close()
    def test_one_writer(self):
        p, s = write_settings(self.d); os.makedirs(s['root'])
        fd = os.open(os.path.join(s['root'], 'feed_v2.lock'), os.O_RDWR | os.O_CREAT); fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        r = run_cmd(['record', '--settings', p], {'FEEDV2_WS_BASE': 'ws://127.0.0.1:9', 'FEEDV2_REST_BASE': self.http.base})
        os.close(fd)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, 'already running'))
        self.assertFalse(os.path.exists(os.path.join(s['root'], 'live')))
    def test_record_ab_health_fsync_offset(self):
        self.ws = FakeWS(ticking('aggTrade'))
        off = os.path.join(self.d, 'offset.txt'); open(off, 'w').write(str(2 * 3600 * 10**9))
        p, s = write_settings(self.d, wall_offset_file=off)
        r = run_cmd(['record', '--settings', p], {'FEEDV2_WS_BASE': self.ws.base, 'FEEDV2_REST_BASE': self.http.base})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn('down: run_s 3 reached', r.stdout)
        got = all_rows(s['root'], 'aggTrade', ['a', 'conn', 'recv_wall_ns'])
        a = got['a']; self.assertGreater(len(a), 40)
        self.assertEqual(sorted(a), list(range(min(a), max(a) + 1)))                      # A + B merged: each id once, none missing
        self.assertEqual(set(got['conn']) <= {'AGG1A', 'AGG1B'}, True)
        self.assertGreater(min(got['recv_wall_ns']), time.time_ns() + 3600 * 10**9)       # the clock hook moved recv_wall_ns by 2 h
        hd = os.path.join(s['root'], 'health'); rows = [json.loads(l) for f in sorted(os.listdir(hd)) if f.startswith('health_') for l in open(os.path.join(hd, f))]
        self.assertGreaterEqual(len(rows), 3); last = rows[-1]
        self.assertEqual(sorted(last['conns']), ['AGG1A', 'AGG1B']); self.assertGreater(last['streams']['aggTrade']['rows_written'], 40)
        self.assertGreater(last['merge']['aggTrade']['twin'], 10); self.assertEqual(last['wall_offset_ns'], 2 * 3600 * 10**9)
        lags = [x['streams']['aggTrade']['lag_ms'] for x in rows if x['streams']['aggTrade']['lag_ms']]
        self.assertTrue(lags and all(abs(l['p50']) < 5000 for l in lags))                 # lag on the monotonic clock: the 2 h offset is not in it
        fs = [f for h in os.listdir(os.path.join(s['root'], 'live')) for f in os.listdir(os.path.join(s['root'], 'live', h)) if f.endswith('.fsync.tsv')]
        self.assertTrue(fs)
    def test_rotation_no_row_lost_none_twice(self):
        self.ws = FakeWS(ticking('trade'))
        p, s = write_settings(self.d, ws_streams=['trade'], rotate_s=1.5, overlap_s=0.5, rotate_stagger_s=0, run_s=4.5)
        r = run_cmd(['record', '--settings', p], {'FEEDV2_WS_BASE': self.ws.base, 'FEEDV2_REST_BASE': self.http.base})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        got = all_rows(s['root'], 'trade', ['t', 'conn']); t = got['t']
        self.assertEqual(sorted(t), list(range(min(t), max(t) + 1)))                      # T5: none lost, none twice
        self.assertTrue({'TRD1A', 'TRD1A~'} <= set(got['conn']) or {'TRD1B', 'TRD1B~'} <= set(got['conn']), set(got['conn']))   # trade on A + B (23 Oct)          # rows from both sides of at least one rotation
        hd = os.path.join(s['root'], 'health'); last = [json.loads(l) for f in sorted(os.listdir(hd)) if f.startswith('health_') for l in open(os.path.join(hd, f))][-1]
        self.assertGreater(last['merge']['trade']['twin'], 0)                              # trade on A + B: the merge keeps one (23 Oct)
        self.assertEqual(last['router'].get('gap_trade', 0), 0)
    def test_ram_ceiling_exits_zero(self):
        self.ws = FakeWS(ticking('aggTrade'))
        p, s = write_settings(self.d, ram_ceiling_mb=1, run_s=20)
        t0 = time.time(); r = run_cmd(['record', '--settings', p], {'FEEDV2_WS_BASE': self.ws.base, 'FEEDV2_REST_BASE': self.http.base})
        self.assertEqual(r.returncode, 0); self.assertIn('down: RAM CEILING', r.stdout); self.assertLess(time.time() - t0, 15)
        self.assertIn('RAM CEILING', open(os.path.join(s['root'], 'health', 'alarms_%s.tsv' % time.strftime('%Y-%m-%d', time.gmtime()))).read())
    def test_disk_stop_holds_no_crash(self):
        self.ws = FakeWS(ticking('aggTrade'))
        p, s = write_settings(self.d, disk_alarm_bytes=1 << 62, disk_stop_bytes=1 << 61, run_s=2.5)
        r = run_cmd(['record', '--settings', p], {'FEEDV2_WS_BASE': self.ws.base, 'FEEDV2_REST_BASE': self.http.base})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn('down: run_s', r.stdout)
        al = open(os.path.join(s['root'], 'health', 'alarms_%s.tsv' % time.strftime('%Y-%m-%d', time.gmtime()))).read()
        self.assertEqual(al.count('DISK STOP'), 1)
    def test_seal_command_and_already_sealed(self):
        p, s = write_settings(self.d); root = s['root']
        H = time.strftime('%Y%m%d%H', time.gmtime(time.time() - 3 * 3600)); h0 = calendar.timegm(time.strptime(H, '%Y%m%d%H'))
        w = S.SegmentWriter(root, 'aggTrade')
        for a in range(1, 6):
            T = h0 * 1000 + 1000 * a
            w.add({'symbol': 'BTCUSDT', 'a': a, 'p_m': 1001, 'p_e': -1, 'q_m': 5, 'q_e': -1, 'f': a, 'l': a, 'T': T, 'E': T, 'm': False,
                   'recv_wall_ns': T * 10**6 + 5 * 10**6, 'recv_mono_ns': 1, 'conn': 'A', 'frame_seq': a, 'other_recv_mono_ns': None,
                   'arrival_seq': a, 'write_wall_ns': None, 'src': 'ws', 'raw': b'{}', 'req_sent_ns': None, 'used_weight': None})
        w.close()
        r = run_cmd(['seal', '--settings', p, '--hour', H, '--streams', 'aggTrade'])
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn('SEAL aggTrade %s rows 5' % H, r.stdout)
        self.assertEqual(RD.read_sealed(root, H[:8], 'aggTrade').column('a').to_pylist(), [1, 2, 3, 4, 5])
        r2 = run_cmd(['seal', '--settings', p, '--hour', H, '--streams', 'aggTrade'])
        self.assertIn('already sealed', r2.stdout)
        r3 = run_cmd(['seal', '--settings', p, '--hour', 'bad'])
        self.assertEqual(r3.returncode, 2)
        self.assertFalse(os.path.exists(M.seal_marker(root, H)))                          # one stream sealed: the hour is not done
        r4 = run_cmd(['seal', '--settings', p, '--hour', H])
        self.assertEqual(r4.returncode, 0, r4.stdout + r4.stderr); self.assertIn('SEALED %s all streams' % H, r4.stdout)
        self.assertTrue(os.path.exists(M.seal_marker(root, H)))


class RotationUnit(unittest.TestCase):
    def test_old_keeps_running_while_the_successor_gets_no_frame(self):
        tick = ticking('trade')
        ws = FakeWS(lambda i: tick(i) if i == 0 else [('close',)])                  # every successor is closed at once: no frame ever
        try:
            out = []; r = V.Router(lambda s, row: out.append(row))
            c = V.Connection('TRD1', V.stream_url(['btcusdt@trade'], ws.base), r, rotate_s=0.5, overlap_s=0.2, backoff_s=0.1)
            c.start(); time.sleep(2.5); n_mid = len(out); time.sleep(0.5)
            self.assertFalse(c.retired); self.assertIsNotNone(c.successor); self.assertEqual(c.successor.frames, 0)
            self.assertGreater(len(out), n_mid)                                        # the old connection still delivers
            t = [x['t'] for x in out]; self.assertEqual(t, list(range(t[0], t[-1] + 1)))
            self.assertEqual({x['conn'] for x in out}, {'TRD1'})
        finally:
            c.stopped.set(); c.successor.stop(); c.stop(); ws.close()


class SealScheduler(unittest.TestCase):
    """LAB1 B7 MUST 2: every unsealed live hour past its ready time is queued, oldest first; a failing child is alarmed and retried."""
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='b7q_'); p, _ = write_settings(self.d, seal=True, seal_grace_s=60, seal_retry_s=600, seal_tries=2)
        self.p = p; self.r = M.Recorder(M.load_settings(p, env={}), settings_path=p); os.makedirs(self.r.s['health_dir'])
        self.r.marks = MK.Marks(self.r.root)
        self.now = int(time.time() * 1000) // 3600000 * 3600000 + 30 * 60000            # half past the current hour
        self.H = [time.strftime('%Y%m%d%H', time.gmtime(self.now // 1000 - k * 3600)) for k in (4, 3, 1, 0)]  # 2 old, last hour, this hour
        for H in self.H: os.makedirs(os.path.join(self.r.root, 'live', 'hour=%s' % H))
        self.calls = []; self.rc = [None]; calls, rc = self.calls, self.rc
        class P(object):
            def __init__(self, args, **kw): calls.append(args[-1])
            def poll(self): return rc[0]
        self.old = M.subprocess.Popen; M.subprocess.Popen = P
    def tearDown(self): M.subprocess.Popen = self.old
    def mark(self, H): os.makedirs(os.path.dirname(M.seal_marker(self.r.root, H)), exist_ok=True); open(M.seal_marker(self.r.root, H), 'w').write('ok\n')
    def test_backlog_oldest_first_nice_10_and_marker(self):
        self.r.seal_tick(self.now); self.assertEqual(self.calls, [self.H[0]]); self.assertEqual(self.r.seal_queue, self.H[1:3])   # this hour not ready
        self.r.seal_tick(self.now); self.assertEqual(len(self.calls), 1)                                    # one child at a time
        self.rc[0] = 0; self.mark(self.H[0]); self.r.seal_tick(self.now); self.assertEqual(self.calls, self.H[:2])
        self.mark(self.H[1]); self.r.seal_tick(self.now); self.assertEqual(self.calls, self.H[:3])
        self.mark(self.H[2]); self.r.seal_tick(self.now); self.assertEqual(self.calls, self.H[:3]); self.assertEqual(self.r.seal_queue, [])
    def test_failing_child_alarm_retry_give_up(self):
        self.r.seal_queue = []; [self.mark(H) for H in self.H[1:]]                       # only H0 is left unsealed
        self.rc[0] = 3; self.r.seal_tick(self.now); self.r.seal_tick(self.now)                            # starts H0, then H0 fails
        al = open(os.path.join(self.r.s['health_dir'], 'alarms_%s.tsv' % time.strftime('%Y-%m-%d', time.gmtime()))).read()
        self.assertIn('SEAL FAILED %s rc 3 try 1 of 2' % self.H[0], al); self.assertEqual(self.calls, [self.H[0]])
        self.r.seal_tick(self.now + 599000); self.assertEqual(self.calls, [self.H[0]])                      # not before seal_retry_s
        self.r.seal_tick(self.now + 600000); self.assertEqual(self.calls, [self.H[0]] * 2)
        self.r.seal_tick(self.now + 600000); self.assertEqual(self.r.seal_failed, [self.H[0]])             # 2nd failure: gave up
        self.r.seal_tick(self.now + 99 * 600000); self.assertEqual(len(self.calls), 2)
        self.assertIn('SEAL GAVE UP %s' % self.H[0], open(os.path.join(self.r.s['health_dir'], 'alarms_%s.tsv' % time.strftime('%Y-%m-%d', time.gmtime()))).read())
        self.assertIn('SEAL', open(self.r.marks.path(time.time_ns())).read())
    def test_rc0_without_marker_is_a_failure(self):
        [self.mark(H) for H in self.H[1:3]]; self.rc[0] = 0
        self.r.seal_tick(self.now); self.r.seal_tick(self.now)
        self.assertEqual(self.r.seal_state[self.H[0]]['tries'], 1)


class DeadThreads(unittest.TestCase):
    """LAB1 B7 MUST 1: an odd frame never kills a connection thread; a dead thread is found by the guard (ALARM THREAD, exit)."""
    def test_raising_route_reconnects_and_continues(self):
        tick = ticking('trade'); ws = FakeWS(tick)
        out = []; n = [0]; base = V.Router(lambda s, row: out.append(row))
        class Odd(object):
            def route(self, *a):
                n[0] += 1
                if n[0] == 5: raise KeyError('planted odd frame')
                base.route(*a)
            def begin_overlap(self, *a): pass
            def end_overlap(self, *a): pass
        c = V.Connection('TRD1', V.stream_url(['btcusdt@trade'], ws.base), Odd(), backoff_s=0.1)
        try:
            c.start(); time.sleep(1.5)
            self.assertTrue(c.t.is_alive()); self.assertEqual(c.stats['errors_unknown'], 1); self.assertGreaterEqual(c.stats['connects'], 2)
            self.assertIn('planted odd frame', c.last_error); self.assertGreater(len(out), 20)
        finally:
            c.stop(); ws.close()
    def test_guard_finds_a_dead_thread(self):
        d = tempfile.mkdtemp(prefix='b7t_'); p, _ = write_settings(d, disk_alarm_bytes=0, disk_stop_bytes=0, ram_ceiling_mb=10**6)
        r = M.Recorder(M.load_settings(p, env={})); os.makedirs(r.root); r.marks = MK.Marks(r.root)
        alive = Stub(is_alive=lambda: True); dead = Stub(is_alive=lambda: False)
        r.writers = Stub(fatal=None, t=alive); r.lane = Stub(banned=False); r.lane_t = alive
        c = Stub(name='AGG1A', retired=False, stopped=threading.Event(), t=alive, stats={}, last_error=None); r.conns = [c]
        self.assertIsNone(r.guard())
        c.t = dead; self.assertEqual(r.guard(), 'THREAD DEAD AGG1A')
        c.t = alive; r.lane_t = dead; self.assertEqual(r.guard(), 'THREAD DEAD rest-lane')
        r.lane_t = alive; r.writers.t = dead; self.assertEqual(r.guard(), 'THREAD DEAD writer')
        self.assertIn('THREAD', open(r.marks.path(time.time_ns())).read())


class SilentAndExits(unittest.TestCase):
    def test_silent_stream_alarm_and_exit_counted(self):
        ws = FakeWS(ticking('aggTrade')); http = FakeHTTP(); d = tempfile.mkdtemp(prefix='b7z_')
        try:
            p, s = write_settings(d, ws_streams=['aggTrade', 'trade'], run_s=3.5)            # the trade connection gets aggTrade frames only
            r = run_cmd(['record', '--settings', p], {'FEEDV2_WS_BASE': ws.base, 'FEEDV2_REST_BASE': http.base})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            al = open(os.path.join(s['root'], 'health', 'alarms_%s.tsv' % time.strftime('%Y-%m-%d', time.gmtime()))).read()
            self.assertIn('STREAM SILENT trade', al); self.assertNotIn('STREAM SILENT aggTrade', al)
            ex = open(os.path.join(s['root'], 'health', 'exits_%s.tsv' % time.strftime('%Y-%m-%d', time.gmtime()))).read().splitlines()
            self.assertEqual(len(ex), 2); self.assertTrue(ex[1].endswith('run_s 3.5 reached'))
        finally:
            ws.close(); http.close()


class StartChecks(unittest.TestCase):
    def test_churn_settings_refused(self):
        d = tempfile.mkdtemp(prefix='b7r_'); p, _ = write_settings(d, rotate_s=6, overlap_s=2)            # rotate_stagger_s 20 default
        self.assertRaises(M.SettingsError, M.load_settings, p, env={})
        p, _ = write_settings(d, rotate_s=6, overlap_s=0.5, rotate_stagger_s=0.1); M.load_settings(p, env={})
    def test_disk_stop_at_start_opens_nothing(self):
        ws = FakeWS(ticking('aggTrade')); http = FakeHTTP(); d = tempfile.mkdtemp(prefix='b7d_')
        try:
            p, s = write_settings(d, disk_alarm_bytes=1 << 62, disk_stop_bytes=1 << 61, run_s=2)
            r = run_cmd(['record', '--settings', p], {'FEEDV2_WS_BASE': ws.base, 'FEEDV2_REST_BASE': http.base})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertFalse(os.path.exists(os.path.join(s['root'], 'live')))                          # T14: no segment opened
            self.assertEqual(ws.conns, 0)                                                              # nothing connected
        finally:
            ws.close(); http.close()
    def test_restart_finds_the_kill_hole_from_the_state_file(self):
        ws = FakeWS(ticking('aggTrade')); http = FakeHTTP(); d = tempfile.mkdtemp(prefix='b7k_')
        try:
            p, s = write_settings(d, run_s=2)
            r1 = run_cmd(['record', '--settings', p], {'FEEDV2_WS_BASE': ws.base, 'FEEDV2_REST_BASE': http.base})
            self.assertEqual(r1.returncode, 0); last = json.load(open(os.path.join(s['root'], 'state', 'last_ids.json')))['aggTrade']['BTCUSDT'][0]
            time.sleep(1.0)                                                                             # ids go on while the recorder is down
            r2 = run_cmd(['record', '--settings', p], {'FEEDV2_WS_BASE': ws.base, 'FEEDV2_REST_BASE': http.base})
            self.assertEqual(r2.returncode, 0); self.assertIn('"aggTrade": 1', r2.stdout)
            marks = open(os.path.join(s['root'], 'marks', 'marks_%s.tsv' % time.strftime('%Y-%m-%d', time.gmtime()))).read().splitlines()
            gaps = [l.split('\t') for l in marks if l.split('\t')[1] == 'GAP']
            self.assertTrue(gaps); self.assertEqual(int(gaps[0][4]), last + 1)                          # the hole starts right after the last id on disk
        finally:
            ws.close(); http.close()

    def test_state_file_survives_kill_9(self):
        ws = FakeWS(ticking('aggTrade')); http = FakeHTTP(); d = tempfile.mkdtemp(prefix='b7x_')
        try:
            p, s = write_settings(d, run_s=60)
            env = dict(os.environ, FEEDV2_WS_BASE=ws.base, FEEDV2_REST_BASE=http.base)
            pr = subprocess.Popen([sys.executable, '-B', MAIN, 'record', '--settings', p], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
            time.sleep(3.0); pr.kill(); pr.wait(10)                                                    # kill -9: no clean close
            st = json.load(open(os.path.join(s['root'], 'state', 'last_ids.json')))
            self.assertGreater(st['aggTrade']['BTCUSDT'][0], 10)
        finally:
            ws.close(); http.close()

    def test_sparse_liquidation_connections_get_a_long_silence(self):
        d = tempfile.mkdtemp(prefix='b7s_'); p, _ = write_settings(d, ws_streams=['aggTrade', 'forceOrder'])
        r = M.Recorder(M.load_settings(p, env={})); os.makedirs(r.root); r.build()
        got = {c.name: c.silent_s for c in r.conns}
        self.assertEqual(got, {'AGG1A': 60, 'AGG1B': 60, 'FORCEA': 120, 'FORCEB': 120})   # few coins: the quiet bar is 60 s (22 Oct)

    def test_kill_9_restart_no_id_twice(self):
        ws = FakeWS(ticking('aggTrade', rate=200)); http = FakeHTTP(); d = tempfile.mkdtemp(prefix='b7y_')
        try:
            p, s = write_settings(d, run_s=60)
            env = dict(os.environ, FEEDV2_WS_BASE=ws.base, FEEDV2_REST_BASE=http.base)
            pr = subprocess.Popen([sys.executable, '-B', MAIN, 'record', '--settings', p], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
            time.sleep(2.6); pr.kill(); pr.wait(10); time.sleep(0.5)                                    # kill -9 mid-second
            sp = os.path.join(s['root'], 'state', 'last_ids.json'); st = json.load(open(sp)); top = max(all_rows(s['root'], 'aggTrade', ['a'])['a'])
            st['aggTrade']['BTCUSDT'][0] = top - 50; json.dump(st, open(sp, 'w'))                         # TEST1's case: state behind the readable rows
            p2, _ = write_settings(d, run_s=3)
            r = run_cmd(['record', '--settings', p2], {'FEEDV2_WS_BASE': ws.base, 'FEEDV2_REST_BASE': http.base})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            a = all_rows(s['root'], 'aggTrade', ['a'])['a']
            twice = sorted(x for x in set(a) if a.count(x) > 1)
            self.assertEqual(twice, []); self.assertEqual(sorted(set(a)), list(range(min(a), max(a) + 1)))   # T1: none twice, none missing
        finally:
            ws.close(); http.close()


class LabUnion(unittest.TestCase):
    """LAB1 MUST 9: recorded = roster UNION the lab's coins; OI for the lab's coins; a roster switch marks added, kept by lab, dropped."""
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='b7u_'); self.rd = os.path.join(self.d, 'roster'); os.makedirs(self.rd)
        open(os.path.join(self.rd, 'ROSTER_20261019.csv'), 'w').write('# c\nrank,coin,binance_symbol\n1,B,BTCUSDT\n2,E,ETHUSDT\n3,X,XRPUSDT\n')
        self.lab = os.path.join(self.d, 'LAB.csv'); open(self.lab, 'w').write('# lab\nsymbol\nETHUSDT\nLDOUSDT\n')
    def test_union_and_oi_list(self):
        p, _ = write_settings(self.d, symbols=[], roster_dir=self.rd, lab_coins_file=self.lab, lab_coins=None)
        s = M.load_settings(p, env={}, today='20261022')
        self.assertEqual((s['symbols'], s['lab_coins']), (['BTCUSDT', 'ETHUSDT', 'XRPUSDT', 'LDOUSDT'], ['ETHUSDT', 'LDOUSDT']))
    def test_plain_list_file(self):
        open(self.lab, 'w').write('ethusdt\nLDOUSDT\n\n'); self.assertEqual(M.read_symbol_list(self.lab), ['ETHUSDT', 'LDOUSDT'])
    def test_switch_keeps_lab_coins_and_marks(self):
        p, _ = write_settings(self.d, symbols=[], roster_dir=self.rd, lab_coins_file=self.lab, lab_coins=None)
        r = M.Recorder(M.load_settings(p, env={}, today='20261022')); os.makedirs(r.root); r.marks = MK.Marks(r.root)
        open(os.path.join(self.rd, 'ROSTER_20261020.csv'), 'w').write('rank,coin,binance_symbol\n1,B,BTCUSDT\n2,S,SOLUSDT\n')
        self.assertIn('ROSTER ROSTER_20261020.csv landed', r.roster_check())
        line = [l for l in open(r.marks.path(time.time_ns())).read().splitlines() if '\tROSTER\t' in l][0]
        self.assertIn('added SOLUSDT; kept by lab ETHUSDT LDOUSDT; dropped XRPUSDT', line)


class SilentLiquidations(unittest.TestCase):
    """LAB1 MUST 10: a connected forceOrder socket with 0 frames rings too, after silent_periods_sparse periods."""
    def test_forceorder_rings_after_its_longer_limit(self):
        tick = ticking('aggTrade'); holder = {}
        ws = FakeWS(lambda i: [] if 'forceOrder' in holder['ws'].path_of.get(i, '') else tick(i)); holder['ws'] = ws   # liquidations: silent
        http = FakeHTTP(); d = tempfile.mkdtemp(prefix='b7f_')
        try:
            p, s = write_settings(d, ws_streams=['aggTrade', 'forceOrder'], silent_periods_sparse=3, run_s=4.5)
            r = run_cmd(['record', '--settings', p], {'FEEDV2_WS_BASE': ws.base, 'FEEDV2_REST_BASE': http.base})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            al = open(os.path.join(s['root'], 'health', 'alarms_%s.tsv' % time.strftime('%Y-%m-%d', time.gmtime()))).read()
            self.assertIn('STREAM SILENT forceOrder: 0 frames over 3 health periods', al); self.assertNotIn('forceOrder: 0 frames over 2', al)
            self.assertNotIn('STREAM SILENT aggTrade', al)
        finally:
            ws.close(); http.close()


if __name__ == '__main__':
    unittest.main()
