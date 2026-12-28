"""test_hl_gaps_v1.py (Live/feed V1.6, LIVE4 31 Oct 2026): the FEED-HL recorder's rules the moved test (test_feed_hl_v1.py) does not
pin, each on planted values (no network: the info endpoint is a planted fetch, the websocket a stub or nothing):
  G0  origin: the layers come from this home's code/ and the signed library from tree/team/FEED/code (V1.5's lesson: a folder put first
      on sys.path can hide an old copy of a same-named module); the entry's signed folder, and FEED_SIGNED_CODE naming another one
  G1  the subscribe messages: one per coin and channel, coin by coin, the exact JSON text; the limit: 333 coins (999) start, 334 (1,002)
      are refused
  G2  hl_name: the plain name first, the k-name only for a 1000 symbol, a symbol without USDT as it is, nothing for an empty base
  G3  coin_set: the roster first, then the keep coins, each coin once; the missing list names roster and keep symbols in that order
  G4  listed_coins: the saved list sorted and replaced whole (no .new left); a meta without universe or a broken saved file
  G5  the router: arrival_seq counts every row of every frame; a bad item does not stop the frame (the next good item carries the raw);
      a frame with one object as data; a frame without data; a frame given as bytes keeps its bytes; ctx T = receive ms (floor);
      unlisted fields counted per stream and field; last_T per stream
  G6  the store: the marks line (ns, kind, venue hl, 4 empty fields, detail) in marks/hl_marks_<UTC day of ns>.tsv; the health line
      (sorted keys) appended to health/hl_health_<day of its utc>.jsonl
  G7  the recorder: its connection (HL1, silent 60 s, the signed writers with the settings' batch and fsync), _on_open (subscriptions,
      sessions, a RECONNECT mark from session 2 only), the pinger (its text every PING_S, a failed send counted, no socket no send),
      health() from its parts, the run loop (health every HEALTH_S, the run_s end, FATAL -> rc 3, one last health row after the loop)
  G8  recorder_main: without --coins (the meta coins of the settings' symbols, the line naming the missing), the lock refusal, no coin,
      --ws-url default and --run-s handed to the recorder
  G9  the entry: --coins refused before anything is read; the keep-list default is release_v17_1's KEEP_ADD_V1.csv (BONK, OP); the
      options it does not know go to recorder_main in order, --coins last; the line naming the keep coins added
  python3 -B test_hl_gaps_v1.py"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile, threading, time, unittest   # noqa: E401
from unittest import mock
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.abspath(os.path.join(HERE, '..', '..'))
SIGNED = os.path.join(HOME, 'tree', 'team', 'FEED', 'code')
CODE = os.path.join(HOME, 'code')
sys.path.insert(0, SIGNED)
sys.path.insert(0, CODE)
import hl_l0_base as L0, hl_l1_settings as L1, hl_l2_inputs as L2, hl_l3_coins as L3C, hl_l3_router as L3R   # noqa: E402
import hl_l4_store as L4, hl_l5_recorder as L5, feed_v17_hl_main as E                                    # noqa: E402

H10 = 1792663200 * 10**9                                                       # 2026-10-21 10:00:00Z


def trade(coin, tid, side='A'):
    return {'coin': coin, 'side': side, 'px': '1.5', 'sz': '2', 'time': 1792663201000, 'hash': '0x1', 'tid': tid, 'users': ['0xb', '0xs']}


def settings_file(d, root, symbols, **more):
    p = os.path.join(d, 'settings.json'); s = {'root': root, 'symbols': symbols, 'batch_s': 0.1, 'batch_bytes': 1 << 20, 'fsync_s': 1.0}
    s.update(more)
    with open(p, 'w') as f: json.dump(s, f)
    return p


def quiet(fn, *a, **kw):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = fn(*a, **kw)
    return rc, out.getvalue()


class G0Origin(unittest.TestCase):
    def test_layers_from_code_and_signed_from_tree(self):
        for m in (L0, L1, L2, L3C, L3R, L4, L5, E):
            self.assertEqual(os.path.dirname(os.path.realpath(m.__file__)), os.path.realpath(CODE), m.__name__)
        for m in ('feed_v2_main', 'feed_v2_recv', 'feed_v2_blocks', 'feed_v2_segment', 'feed_v2_wsreader'):
            self.assertEqual(os.path.dirname(os.path.realpath(sys.modules[m].__file__)), os.path.realpath(SIGNED), m)
        self.assertNotIn('feed_hl_v1', sys.modules)
        self.assertIs(L0.M, sys.modules['feed_v2_main']); self.assertIs(L5.M, L0.M); self.assertIs(E.M, L0.M)

    def _signed_seen(self, env_dir):
        env = {k: v for k, v in os.environ.items() if k not in ('PYTHONPATH', 'FEED_SIGNED_CODE')}
        if env_dir: env['FEED_SIGNED_CODE'] = env_dir
        p = subprocess.run([sys.executable, '-B', '-c', 'import sys; sys.path.insert(0, sys.argv[1]); import feed_v17_hl_main as E, feed_v2_main as M; '
                            'print(E.SIGNED); print(M.__file__)', CODE], capture_output=True, text=True, env=env, cwd=HERE)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout.split()

    def test_entry_signed_folder_default_and_override(self):
        signed, f = self._signed_seen(None)
        self.assertEqual(signed, SIGNED); self.assertEqual(os.path.dirname(f), SIGNED)
        d = tempfile.mkdtemp(); other = os.path.join(d, 'signed_copy'); shutil.copytree(SIGNED, other)
        try:
            signed, f = self._signed_seen(other)
            self.assertEqual(signed, other); self.assertEqual(os.path.dirname(f), other)
        finally:
            shutil.rmtree(d, ignore_errors=True)


class G1Subscriptions(unittest.TestCase):
    def test_exact_messages_coin_by_coin(self):
        got = L3R.subscriptions(['BTC', 'kPEPE'])
        want = [json.dumps({'method': 'subscribe', 'subscription': {'type': t, 'coin': c}}) for c in ('BTC', 'kPEPE') for t in ('trades', 'activeAssetCtx', 'l2Book', 'bbo')]
        self.assertEqual(got, want)
        self.assertEqual(got[0], '{"method": "subscribe", "subscription": {"type": "trades", "coin": "BTC"}}')

    def test_limit_250_coins_start_251_refused(self):
        d = tempfile.mkdtemp(); root = os.path.join(d, 'feed'); os.makedirs(root)
        started = []

        class Rec(object):
            def __init__(self, s, coins, ws_url): started.append((len(coins), ws_url))
            def run(self, run_s): return 0
        try:
            sp = settings_file(d, root, ['BTCUSDT'])
            with mock.patch.object(L5, 'HLRecorder', Rec):
                rc, out = quiet(L5.recorder_main, ['--settings', sp, '--coins', ','.join('C%d' % k for k in range(250))])
                self.assertEqual((rc, started), (0, [(250, L0.WS_URL)]))
                rc, out = quiet(L5.recorder_main, ['--settings', sp, '--coins', ','.join('C%d' % k for k in range(251))])
                self.assertEqual(rc, 2); self.assertIn('REFUSED: 1004 subscriptions over HL limit 1000', out); self.assertEqual(len(started), 1)
        finally:
            shutil.rmtree(d, ignore_errors=True)


class G2Names(unittest.TestCase):
    def test_rules(self):
        self.assertEqual(L3C.hl_name('BTCUSDT', {'BTC', 'kBTC'}), 'BTC')
        self.assertEqual(L3C.hl_name('1000BONKUSDT', {'kBONK', '1000BONK'}), '1000BONK')       # the plain name first
        self.assertEqual(L3C.hl_name('1000BONKUSDT', {'kBONK'}), 'kBONK')
        self.assertIsNone(L3C.hl_name('100BONKUSDT', {'kBONK', 'k0BONK'}))
        self.assertEqual(L3C.hl_name('SOL', {'SOL'}), 'SOL')                                    # no USDT: the name as it is
        self.assertIsNone(L3C.hl_name('USDT', {'', 'USDT'}))                                    # empty base: nothing
        self.assertIsNone(L3C.hl_name('ETHUSDC', {'ETH'}))


class G3CoinSet(unittest.TestCase):
    def test_order_once_and_missing(self):
        listed = {'BTC', 'ETH', 'kBONK', 'OP'}
        coins, missing = L3C.coin_set({'symbols': ['ETHUSDT', 'VETUSDT', 'BTCUSDT', 'BTC']}, ['OPUSDT', 'XUSDT', 'ETHUSDT', '1000BONKUSDT'], listed)
        self.assertEqual(coins, ['ETH', 'BTC', 'OP', 'kBONK'])                                 # BTC once (BTCUSDT and BTC)
        self.assertEqual(missing, ['VETUSDT', 'XUSDT'])


class G4Listed(unittest.TestCase):
    def test_saved_sorted_replaced_whole(self):
        d = tempfile.mkdtemp(); p = os.path.join(d, 'state', 'hl_coins.json')
        try:
            got = L2.listed_coins(p, fetch=lambda: {'universe': [{'name': 'ETH'}, {'name': 'BTC'}, {'name': 'X', 'isDelisted': False}]})
            self.assertEqual(got, ({'BTC', 'ETH', 'X'}, 'meta'))
            self.assertEqual(json.load(open(p)), ['BTC', 'ETH', 'X']); self.assertEqual(os.listdir(os.path.dirname(p)), ['hl_coins.json'])
            self.assertEqual(L2.listed_coins(p, fetch=lambda: {'nouniverse': []}), ({'BTC', 'ETH', 'X'}, 'saved'))
            open(p, 'w').write('{broken')
            self.assertEqual(L2.listed_coins(p, fetch=lambda: 1 / 0), (set(), 'none'))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_the_request(self):
        seen = []

        class Answer(object):
            def read(self): return b'{"universe": [{"name": "BTC"}]}'

        def urlopen(req, timeout=None):
            seen.append((req.full_url, req.get_method(), req.data, req.get_header('Content-type'), timeout)); return Answer()
        d = tempfile.mkdtemp()
        try:
            with mock.patch.object(L2.urllib.request, 'urlopen', urlopen):
                self.assertEqual(L2.listed_coins(os.path.join(d, 's', 'c.json')), ({'BTC'}, 'meta'))
            self.assertEqual(seen, [('https://api.hyperliquid.xyz/info', 'POST', b'{"type":"meta"}', 'application/json', 15)])
        finally:
            shutil.rmtree(d, ignore_errors=True)


class G5Router(unittest.TestCase):
    def setUp(self):
        self.out = []; self.r = L3R.HLRouter(lambda s, row: self.out.append((s, row)))

    def test_seq_bad_item_and_raw(self):
        txt = json.dumps({'channel': 'trades', 'data': [trade('BTC', 1, side='X'), trade('BTC', 2), trade('BTC', 3)]})
        self.r.route('HL1', txt, H10, 5, 1)
        self.r.route('HL1', json.dumps({'channel': 'trades', 'data': trade('ETH', 4)}), H10 + 1, 6, 2)   # one object as data
        self.assertEqual([r['tid'] for _, r in self.out], [2, 3, 4])
        self.assertEqual([r['arrival_seq'] for _, r in self.out], [1, 2, 3])
        self.assertEqual([r['raw'] is not None for _, r in self.out], [True, False, True])           # the bad item does not take the raw
        self.assertEqual(self.out[0][1]['raw'], txt.encode())
        self.assertEqual((self.r.stats['parse_error_hl_trade'], self.r.stats['rows_hl_trade']), (1, 3))
        self.assertEqual(self.r.last_T['hl_trade'], 1792663201000)
        r = self.out[0][1]
        self.assertEqual({k: r[k] for k in ('recv_wall_ns', 'recv_mono_ns', 'conn', 'frame_seq', 'src', 'other_recv_mono_ns', 'write_wall_ns',
                                            'req_sent_ns', 'used_weight')},
                         {'recv_wall_ns': H10, 'recv_mono_ns': 5, 'conn': 'HL1', 'frame_seq': 1, 'src': 'ws', 'other_recv_mono_ns': None,
                          'write_wall_ns': None, 'req_sent_ns': None, 'used_weight': None})

    def test_no_data_bytes_ctx_floor_unlisted(self):
        self.r.route('HL1', '{"channel":"trades"}', H10, 1, 1)
        self.assertEqual((self.out, self.r.stats['parse_error_hl_trade']), ([], 1))
        c = {'funding': '1', 'openInterest': '2', 'prevDayPx': '3', 'dayNtlVlm': '4', 'oraclePx': '5', 'markPx': '6', 'dayBaseVlm': '7', 'extra': '8'}
        b = json.dumps({'channel': 'activeAssetCtx', 'data': {'coin': 'BTC', 'ctx': c}}).encode()
        self.r.route('HL1', b, H10 + 1_999_999, 1, 2)
        s, row = self.out[0]
        self.assertEqual((s, row['T'], row['raw']), ('hl_ctx', (H10 + 1_999_999) // 1_000_000, b))
        self.assertEqual(dict(self.r.unlisted), {('hl_ctx', 'ctx.extra'): 1}); self.assertEqual(self.r.last_T['hl_ctx'], row['T'])
        self.r.route('HL1', '{"data":[]}', H10, 1, 3)
        self.assertEqual(self.r.stats['other_None'], 1)

    def test_routes_under_its_lock(self):
        self.assertTrue(hasattr(self.r.lock, 'acquire'))
        txt = json.dumps({'channel': 'trades', 'data': [trade('BTC', k) for k in range(50)]})
        ts = [threading.Thread(target=self.r.route, args=('HL1', txt, H10, 1, k)) for k in range(8)]
        for t in ts: t.start()
        for t in ts: t.join()
        self.assertEqual(sorted(r['arrival_seq'] for _, r in self.out), list(range(1, 401)))


class G6Store(unittest.TestCase):
    def test_mark_line_and_day(self):
        d = tempfile.mkdtemp()
        try:
            ns = 1793404799 * 10**9 + 5                                                      # 30 Oct 23:59:59Z
            with mock.patch.object(L4.time, 'time_ns', lambda: ns):
                L4.write_mark(d, 'RECONNECT', 'session 2'); L4.write_mark(d, 'X', 'y')
            self.assertEqual(os.listdir(os.path.join(d, 'marks')), ['hl_marks_2026-10-30.tsv'])
            self.assertEqual(open(os.path.join(d, 'marks', 'hl_marks_2026-10-30.tsv')).read(),
                             '%d\tRECONNECT\thl\t\t\t\t\tsession 2\n%d\tX\thl\t\t\t\t\ty\n' % (ns, ns))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_health_line(self):
        d = tempfile.mkdtemp()
        try:
            L4.append_health(d, {'utc': '2026-10-31T00:00:01Z', 'b': 1, 'a': {'z': 1, 'y': 2}})
            L4.append_health(d, {'utc': '2026-10-31T00:01:01Z', 'b': 2})
            self.assertEqual(open(os.path.join(d, 'health', 'hl_health_2026-10-31.jsonl')).read(),
                             '{"a": {"y": 2, "z": 1}, "b": 1, "utc": "2026-10-31T00:00:01Z"}\n{"b": 2, "utc": "2026-10-31T00:01:01Z"}\n')
        finally:
            shutil.rmtree(d, ignore_errors=True)


class StubWS(object):
    def __init__(self, fail=False): self.sent = []; self.fail = fail
    def send_text(self, t):
        if self.fail: raise OSError('gone')
        self.sent.append(t)


class G7Recorder(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.s = {'root': self.d, 'batch_s': 0.25, 'batch_bytes': 1234, 'fsync_s': 0.75}
        self.rec = L5.HLRecorder(self.s, ['BTC', 'ETH'], ws_url='ws://127.0.0.1:9')

    def tearDown(self):
        self.rec.stop_ev.set(); shutil.rmtree(self.d, ignore_errors=True)

    def test_its_parts(self):
        c, w = self.rec.conn, self.rec.writers
        self.assertEqual((c.name, c.url, c.silent_s, c.router, c.held), ('HL1', 'ws://127.0.0.1:9', 60.0, self.rec.router, self.rec.held))
        self.assertEqual(sorted(w.w), ['hl_bbo', 'hl_book', 'hl_ctx', 'hl_trade']); self.assertIs(w.held, self.rec.held)
        seg = w.w['hl_trade']; self.assertEqual((seg.batch_s, seg.batch_bytes, seg.fsync_s), (0.25, 1234, 0.75))
        self.assertEqual(w.state_path, os.path.join(self.d, 'state', 'last_ids_hl.json'))
        self.assertEqual(self.rec.router.put, w.put)

    def test_on_open_and_reconnect_marks(self):
        ws = StubWS(); self.rec._on_open(ws)
        self.assertEqual((ws.sent, self.rec.sessions), (L3R.subscriptions(['BTC', 'ETH']), 1)); self.assertFalse(os.path.exists(os.path.join(self.d, 'marks')))
        self.rec._on_open(StubWS()); self.rec._on_open(StubWS())
        lines = [l.split('\t') for f in os.listdir(os.path.join(self.d, 'marks')) for l in open(os.path.join(self.d, 'marks', f)).read().splitlines()]
        self.assertEqual([(l[1], l[2], l[-1]) for l in lines], [('RECONNECT', 'hl', 'session 2'), ('RECONNECT', 'hl', 'session 3')])

    def test_pinger(self):
        ws = StubWS(); self.rec.conn.ws = ws
        with mock.patch.object(L5, 'PING_S', 0.01):
            t = threading.Thread(target=self.rec._pinger, daemon=True); t.start()
            end = time.monotonic() + 5
            while len(ws.sent) < 3 and time.monotonic() < end: time.sleep(0.005)
            self.rec.conn.ws = StubWS(fail=True)
            end = time.monotonic() + 5
            while not self.rec.router.stats['ping_error'] and time.monotonic() < end: time.sleep(0.005)
            self.rec.conn.ws = None; n = self.rec.router.stats['ping_error']; time.sleep(0.05)
            self.rec.stop_ev.set(); t.join(2)
        self.assertGreaterEqual(len(ws.sent), 3); self.assertEqual(set(ws.sent), {'{"method":"ping"}'})
        self.assertGreaterEqual(n, 1); self.assertEqual(self.rec.router.stats['ping_error'], n)               # no socket: no send, no error
        self.assertFalse(t.is_alive())

    def test_health_from_its_parts(self):
        self.rec.sessions = 3; self.rec.conn.frames = 7; self.rec.conn.stats['connects'] = 2; self.rec.conn.stats['drops'] = 1
        self.rec.conn.stats['silent_replaced'] = 1; self.rec.conn.drop_why['WsClosed:x'] = 1; self.rec.conn.last_error = 'E'
        self.rec.router.stats['rows_hl_ctx'] = 4; self.rec.router.unlisted[('hl_ctx', 'ctx.x')] = 2; self.rec.router.last_T['hl_ctx'] = 99
        self.rec.writers.queued['hl_book'] = 5; self.rec.writers.w['hl_trade'].rows = 11; self.rec.writers.fatal = None
        h = self.rec.health()
        self.assertEqual(sorted(h), ['arrow', 'coins', 'conn', 'fatal', 'pid', 'router', 'rss_mb', 'streams', 'unlisted', 'utc'])
        self.assertEqual(h['conn'], {'frames': 7, 'connects': 2, 'drops': 1, 'silent': 1, 'drop_why': {'WsClosed:x': 1}, 'last_error': 'E', 'sessions': 3})
        self.assertEqual(h['streams'], {'hl_trade': {'rows_written': 11, 'queued': 0, 'last_T': None}, 'hl_ctx': {'rows_written': 0, 'queued': 0, 'last_T': 99},
                                        'hl_book': {'rows_written': 0, 'queued': 5, 'last_T': None}, 'hl_bbo': {'rows_written': 0, 'queued': 0, 'last_T': None}})
        self.assertEqual((h['router'], h['unlisted'], h['coins'], h['pid'], h['fatal']), ({'rows_hl_ctx': 4}, {'hl_ctx.ctx.x': 2}, 2, os.getpid(), None))
        self.assertEqual(sorted(h['arrow']), ['allocated_mb', 'backend', 'peak_mb']); self.assertRegex(h['utc'], r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$')

    def _run(self, clock, run_s, fatal=None):
        self.rec.writers.start = lambda: None; self.rec.conn.start = lambda: None; self.rec.conn.stop = lambda: None; self.rec.writers.t = None
        self.rec.writers.fatal = fatal; it = iter(clock)
        with mock.patch.object(L5.time, 'sleep', lambda s: None), mock.patch.object(L5.time, 'monotonic', lambda: next(it)):
            rc, out = quiet(self.rec.run, run_s)
        p = os.path.join(self.d, 'health'); rows = [l for f in os.listdir(p) for l in open(os.path.join(p, f))] if os.path.isdir(p) else []
        return rc, out, rows

    def test_run_loop_health_cadence_and_end(self):
        rc, out, rows = self._run([100.0, 100.0, 130.0, 160.0, 190.0, 220.0], 120.0)        # t0, then one now per loop turn
        self.assertEqual((rc, out, len(rows)), (0, '', 4))                                   # 100, 160, 220 and the last one after the loop
        self.assertTrue(self.rec.stop_ev.is_set())

    def test_run_loop_fatal(self):
        rc, out, rows = self._run([100.0, 101.0], None, fatal='WRITE ERROR x')
        self.assertEqual((rc, out, len(rows)), (3, 'FATAL WRITE ERROR x\n', 2))


class G8RecorderMain(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.root = os.path.join(self.d, 'feed'); os.makedirs(self.root); self.got = []
        got = self.got

        class Rec(object):
            def __init__(self, s, coins, ws_url): got.append((s['root'], coins, ws_url))
            def run(self, run_s): got.append(run_s); return 0
        self.patch = mock.patch.object(L5, 'HLRecorder', Rec); self.patch.start()

    def tearDown(self):
        self.patch.stop(); shutil.rmtree(self.d, ignore_errors=True)

    def test_no_coins_option_uses_meta(self):
        sp = settings_file(self.d, self.root, ['BTCUSDT', 'VETUSDT', '1000PEPEUSDT'])
        with mock.patch.object(L5, 'listed_coins', lambda p: ({'BTC', 'kPEPE'}, 'meta') if p == os.path.join(self.root, 'state', 'hl_coins.json') else 1 / 0):
            rc, out = quiet(L5.recorder_main, ['--settings', sp, '--run-s', '2.5'])
        self.assertEqual(rc, 0)
        self.assertEqual(self.got, [(self.root, ['BTC', 'kPEPE'], 'wss://api.hyperliquid.xyz/ws'), 2.5])
        self.assertEqual(out.splitlines()[0], 'coins 2 from meta; not on Hyperliquid: VETUSDT')
        self.assertTrue(out.splitlines()[1].startswith('up: 2 coins, wss://api.hyperliquid.xyz/ws, root %s, pid ' % self.root))

    def test_refusals(self):
        sp = settings_file(self.d, self.root, ['VETUSDT'])
        with mock.patch.object(L5, 'listed_coins', lambda p: (set(), 'none')):
            self.assertEqual(quiet(L5.recorder_main, ['--settings', sp]), (2, 'coins 0 from none; not on Hyperliquid: VETUSDT\nREFUSED: no Hyperliquid coin\n'))
        import fcntl
        lk = open(os.path.join(self.root, 'hl.lock'), 'a+'); fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            self.assertEqual(quiet(L5.recorder_main, ['--settings', sp, '--coins', 'BTC']),
                             (2, 'REFUSED: another feed_hl_v1 holds %s\n' % os.path.join(self.root, 'hl.lock')))
        finally:
            lk.close()
        self.assertEqual(self.got, [])
        rc, out = quiet(L5.recorder_main, ['--settings', sp, '--coins', 'BTC', '--ws-url', 'ws://x/ws'])
        self.assertEqual((rc, self.got), (0, [(self.root, ['BTC'], 'ws://x/ws'), None]))


class G9Entry(unittest.TestCase):
    def test_coins_refused_first(self):
        self.assertEqual(quiet(E.main, ['--settings', '/nonexistent/settings.json', '--coins', 'BTC']),
                         (2, 'REFUSED: --coins is set by the twin from the roster and the keep-list\n'))

    def test_keep_default(self):
        want = os.path.join(HOME, 'tree', 'team', 'FEED', 'release_v17_1', 'settings', 'KEEP_ADD_V1.csv')
        self.assertEqual((L1.KEEP_DEFAULT, E.KEEP_DEFAULT), (want, want))
        self.assertEqual(L0.M.read_symbol_list(want), ['1000BONKUSDT', 'OPUSDT'])

    def test_options_handed_on(self):
        d = tempfile.mkdtemp(); root = os.path.join(d, 'feed'); seen = []
        try:
            sp = settings_file(d, root, ['BTCUSDT', 'VETUSDT']); keep = os.path.join(d, 'keep.csv'); open(keep, 'w').write('OPUSDT\nBTCUSDT\nXUSDT\n')
            with mock.patch.object(E, 'listed_coins', lambda p: ({'BTC', 'OP'}, 'saved')), mock.patch.object(E, 'recorder_main', lambda a: seen.append(a) or 7):
                rc, out = quiet(E.main, ['--settings', sp, '--run-s', '5', '--keep', keep, '--ws-url', 'ws://x/ws'])
            self.assertEqual(rc, 7)
            self.assertEqual(seen, [['--settings', sp, '--run-s', '5', '--ws-url', 'ws://x/ws', '--coins', 'BTC,OP']])
            self.assertEqual(out, 'coins 2 from saved (keep-list added: OP); not on Hyperliquid: VETUSDT,XUSDT\n')
        finally:
            shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
