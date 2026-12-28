"""test_fa_gaps_v1.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026): the FEED-A twin's rules the moved suites (test_fa_moved_v1.py) do not
pin, each on planted values (no network, no recorder process):
  G0  origin (LIVE4 31 Oct): the entry, in a fresh process, loads its layers and fd_pulse / fd_recvp99 from code/, the signed library
      from tree/team/FEED/code, NONE of feed_v17_main, feed_v17_2_refill, feed_v17_2_anchor, feed_v16_recvhook, feed_v16_pulse,
      feed_v16_recvp99; the formats are the bytes of the release_v17_2 copies V1.6 ran; printed as a table (module, sha16, file);
      FEED_SIGNED_CODE names another signed folder
  G1  fa_l0_base: the process name, the signed classes kept before any swap, the refill and hook numbers, EVENT_COL = the registry's
      = V1.6's literal; fa_l1_settings: the --fill-ceil bounds
  G2  twin_main: --fill-ceil 1299 and 1801 refused (rc 2, the message, M.main not called), 1300 and 1800 taken and removed from argv;
      --no-kline-fill removed and kline_fill off; M.Recorder set to RecorderV172; the rest of argv to the signed main in order
  G3  RecorderV172.build: the signed Lane and AggFill swapped in for the build only and restored even when the build raises; the
      kline fill only with kline1m on and kline_fill true; the router's out wrapped so only live (ws) kline rows are observed
  G4  RecorderV172.health: a fresh anchor on router and rpc before the signed health line; a failing anchor alarmed (ANCHOR, every
      600 s) and the health line still written
  G5  pulse loops: before the build nothing; then the pulse file, the hook's tick, the fillers' ticks (V172), each in that order; an
      exception alarmed (PULSE, every 600 s), never raised
  G6  RecorderV17: the hook made with the health folder and FEED-A; the signed Router swapped for the hooked one during the build only;
      pulse_streams: frames of router and rpc added, rows per writer; run joins the pulse thread and closes the hook, a close failure printed
  G7  the moved fillers' parts no suite reaches: AggFillV172.open_count, a gap older than 48 h is UNFILLABLE at once; the hook's flush
      is its tick
  G8  the moved rules the moved suites pass by (found by the mutants, V1.7): a gap Binance has no more ids for closes PARTIAL on the
      short page (never asked again); a kline call weighs by its limit (1 for under 100 bars), not 20; a bar not closed at the answer
      is not written then, but after the retry
  python3 -B test_fa_gaps_v1.py"""
import contextlib, hashlib, io, json, os, shutil, subprocess, sys, tempfile, threading, types, unittest   # noqa: E401
from unittest import mock
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.abspath(os.path.join(HERE, '..', '..'))
FEED = os.path.join(HOME, 'tree', 'team', 'FEED')
SIGNED = os.path.join(FEED, 'code')
CODE = os.path.join(HOME, 'code')
sys.path.insert(0, SIGNED)
sys.path.insert(0, CODE)
import fa_l0_streams as R, fa_l0_base as L0, fa_l1_settings as L1, fa_l3_refill as L3F, fa_l3_router as L3R   # noqa: E402,E401
import fa_l4_store as L4, fa_l5_recorder as L5, feed_v17_2_main as E                                     # noqa: E402,E401
OLD_TWIN = ('feed_v17_main', 'feed_v17_2_refill', 'feed_v17_2_anchor', 'feed_v16_recvhook', 'feed_v16_pulse', 'feed_v16_recvp99')


def sha16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def quiet(fn, *a, **kw):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = fn(*a, **kw)
    return rc, out.getvalue()


def bare(cls=L5.RecorderV172, **attrs):
    """a recorder object without __init__ (the parts a method reads are set by the test)"""
    r = object.__new__(cls); r.alarms = []
    r.alarm = lambda kind, text, every_s=0: r.alarms.append((kind, text, every_s))
    for k, v in attrs.items(): setattr(r, k, v)
    return r


class G0Origin(unittest.TestCase):
    def loaded(self, env_dir=None):
        env = {k: v for k, v in os.environ.items() if k not in ('PYTHONPATH', 'FEED_SIGNED_CODE', 'FEED_RELEASE_V17')}
        if env_dir: env['FEED_SIGNED_CODE'] = env_dir
        code = ('import hashlib, sys; sys.path.insert(0, sys.argv[1]); import feed_v17_2_main as E\n'
                'for m in sorted(sys.modules):\n'
                '    f = getattr(sys.modules[m], "__file__", None) or ""\n'
                '    if m.startswith(("fa_", "fd_", "feed_v")): print("%s\\t%s\\t%s" % (m, hashlib.sha256(open(f, "rb").read()).hexdigest()[:16], f))\n'
                'print("SIGNED_LIB\\t-\\t%s" % E.SIGNED_LIB)')
        p = subprocess.run([sys.executable, '-B', '-c', code, CODE], capture_output=True, text=True, env=env, cwd=HERE)
        self.assertEqual(p.returncode, 0, p.stderr)
        return {l.split('\t')[0]: l.split('\t')[1:] for l in p.stdout.splitlines()}

    def test_the_entry_loads_code_and_the_signed_library_only(self):
        got = self.loaded()
        print('\n  G0 modules loaded by code/feed_v17_2_main.py (module, sha16, file):')
        for m, (s, f) in sorted(got.items()): print('    %-18s %s %s' % (m, s, os.path.relpath(f, HOME) if f.startswith('/') else f))
        fa = sorted(n[:-3] for n in os.listdir(CODE) if n.startswith('fa_') and n.endswith('.py'))
        self.assertEqual(sorted(m for m in got if m.startswith('fa_')), fa)
        for m in fa + ['fd_pulse', 'fd_recvp99', 'feed_v17_2_main']:
            self.assertEqual(os.path.dirname(got[m][1]), CODE, m)
        for m in [m for m in got if m.startswith('feed_v2_')]:
            self.assertEqual(os.path.dirname(got[m][1]), SIGNED, m)
            self.assertEqual(got[m][0], sha16(os.path.join(SIGNED, m + '.py')), m)
        self.assertEqual([m for m in OLD_TWIN if m in got], [], 'an old twin module loaded by the new entry')
        print('  G0 V1.6 copies (tree/team/FEED/release_v17_2), not loaded by the new entry:')
        for m in OLD_TWIN:
            print('    %-18s %s' % (m, sha16(os.path.join(FEED, 'release_v17_2', m + '.py'))))
        self.assertEqual(got['fd_pulse'][0], sha16(os.path.join(FEED, 'release_v17_2', 'feed_v16_pulse.py')))       # the same format bytes
        self.assertEqual(got['fd_recvp99'][0], sha16(os.path.join(FEED, 'release_v17_2', 'feed_v16_recvp99.py')))
        self.assertEqual(got['SIGNED_LIB'][1], SIGNED)

    def test_feed_signed_code_names_another_folder(self):
        d = tempfile.mkdtemp(prefix='fa_g0_'); other = os.path.join(d, 'signed_copy')
        try:
            shutil.copytree(SIGNED, other)
            got = self.loaded(other)
            self.assertEqual(got['SIGNED_LIB'][1], other); self.assertEqual(os.path.dirname(got['feed_v2_main'][1]), other)
        finally:
            shutil.rmtree(d, ignore_errors=True)


class G1Base(unittest.TestCase):
    def test_names_and_numbers(self):
        self.assertEqual(L0.PROCESS, 'FEED-A')
        self.assertIs(L0.M, sys.modules['feed_v2_main']); self.assertIs(L0.RS, L0.M.RS); self.assertIs(L0.V, L0.M.V); self.assertIs(L0.B, L0.M.B)
        self.assertEqual((L0.SIGNED_RECORDER.__name__, L0.SIGNED_LANE.__name__, L0.SIGNED_FILL.__name__), ('Recorder', 'Lane', 'AggFill'))
        self.assertIs(L0.SIGNED_LANE.__module__, 'feed_v2_rest')
        self.assertEqual((L0.COOL_S, L0.RETRY_S, L0.REFILL, L0.MIN_MS, L0.GRACE_S, L0.HOUR_NS, L0.TARGETS),
                         (600, (30, 120, 600), ('fill', 'kfill'), 60000, 2, 3600 * 10**9, ('router', 'rpc')))
        self.assertEqual(L0.PRIO, {'fill': 0, 'snapshot': 1, 'oi': 2, 'ls': 3, 'kfill': 0})
        v16 = {'aggTrade': 'E', 'trade': 'E', 'forceOrder': 'E', 'bookTicker': 'E', 'depth': 'E', 'markPrice': 'E', 'ticker': 'E',
               'kline1m': 'E', 'dvol': 'timestamp', 'hl_trade': 'T', 'hl_book': 'T'}            # V1.6's literal (feed_v16_recvhook)
        self.assertEqual(L0.EVENT_COL, v16); self.assertEqual(L0.EVENT_COL, R.event_col())
        self.assertEqual((L1.FILL_CEIL_LO, L1.FILL_CEIL_HI), (1300, 1800))


class G2TwinMain(unittest.TestCase):
    def setUp(self):
        self.saved = (L5.RecorderV172.fill_ceil, L5.RecorderV172.kline_fill, L0.M.Recorder)
        self.calls = []

    def tearDown(self):
        L5.RecorderV172.fill_ceil, L5.RecorderV172.kline_fill, L0.M.Recorder = self.saved

    def run_main(self, argv):
        with mock.patch.object(L0.M, 'main', lambda a: self.calls.append((L0.M.Recorder, list(a))) or 7):
            return quiet(E.main, list(argv))

    def test_fill_ceil_bounds(self):
        for n, ok in ((1299, False), (1300, True), (1800, True), (1801, False)):
            self.calls = []; L5.RecorderV172.fill_ceil = None
            rc, out = self.run_main(['record', '--settings', 's.json', '--fill-ceil', str(n)])
            if ok:
                self.assertEqual((rc, out, L5.RecorderV172.fill_ceil), (7, '', n)); self.assertEqual(self.calls[0][1], ['record', '--settings', 's.json'])
            else:
                self.assertEqual((rc, self.calls), (2, [])); self.assertEqual(out, 'REFUSED: --fill-ceil must be 1300..1800 (75 % of 2,400 at most)\n')

    def test_kline_flag_recorder_and_argv(self):
        L5.RecorderV172.kline_fill = True
        rc, _ = self.run_main(['record', '--no-kline-fill', '--settings', 's.json', '--fill-ceil', '1500'])
        self.assertEqual(rc, 7); self.assertIs(self.calls[0][0], L5.RecorderV172); self.assertIs(L0.M.Recorder, L5.RecorderV172)
        self.assertEqual(self.calls[0][1], ['record', '--settings', 's.json']); self.assertFalse(L5.RecorderV172.kline_fill)
        rc, _ = self.run_main(['seal', '--settings', 's.json', '--hour', '2026103023'])
        self.assertEqual(self.calls[1][1], ['seal', '--settings', 's.json', '--hour', '2026103023'])

    def test_argv_none_reads_sys_argv(self):
        with mock.patch.object(sys, 'argv', ['feed_v17_2_main.py', 'downtime', '--settings', 'x.json', '--reason', 'r']):
            with mock.patch.object(L0.M, 'main', lambda a: self.calls.append(list(a)) or 0):
                self.assertEqual(L5.twin_main(None), 0)
        self.assertEqual(self.calls[-1], ['downtime', '--settings', 'x.json', '--reason', 'r'])


class G3Build(unittest.TestCase):
    def test_swap_and_restore_kline_wrapper(self):
        seen = {}

        def fake_build(rec):
            seen['lane'], seen['fill'] = L0.M.RS.Lane, L0.M.RS.AggFill
            rec.lane = 'LANE'; rec.writers = types.SimpleNamespace(put=lambda b, r: None)
            rec.router = types.SimpleNamespace(out=lambda blk, r: rec.out_rows.append((blk, r)))
        r = bare(s={'ws_streams': ['trade', 'kline1m']}, fill_ceil=1800, kline_fill=True, out_rows=[], marks_safe=lambda *a, **k: None)
        with mock.patch.object(L5.RecorderV17, 'build', fake_build):
            r.build()
        self.assertEqual((seen['lane'], seen['fill']), (L3F.LaneV172, L3F.AggFillV172))
        self.assertEqual((L0.M.RS.Lane, L0.M.RS.AggFill), (L0.SIGNED_LANE, L0.SIGNED_FILL)); self.assertEqual(L3F.LaneV172.fill_ceil, 1800)
        self.assertIsInstance(r.kfill, L3F.KlineFill); observed = []
        r.kfill.observe = lambda row: observed.append(row['src'])
        for blk, src in (('kline1m', 'ws'), ('kline1m', 'kline_rest_fill'), ('trade', 'ws')):
            r.router.out(blk, {'src': src})
        self.assertEqual(observed, ['ws']); self.assertEqual([b for b, _ in r.out_rows], ['kline1m', 'kline1m', 'trade'])
        L3F.LaneV172.fill_ceil = None

    def test_no_kline_fill_and_restore_on_error(self):
        def boom(rec): raise RuntimeError('build failed')
        r = bare(s={'ws_streams': ['kline1m']}, fill_ceil=None, kline_fill=True)
        with mock.patch.object(L5.RecorderV17, 'build', boom):
            self.assertRaises(RuntimeError, r.build)
        self.assertEqual((L0.M.RS.Lane, L0.M.RS.AggFill), (L0.SIGNED_LANE, L0.SIGNED_FILL))
        for streams, flag in ((['trade'], True), (['kline1m'], False)):
            r = bare(s={'ws_streams': streams}, fill_ceil=None, kline_fill=flag)
            with mock.patch.object(L5.RecorderV17, 'build', lambda rec: None):
                r.build()
            self.assertIsNone(r.kfill)


class G4Health(unittest.TestCase):
    def test_anchor_first_then_the_signed_line(self):
        order = []
        r = bare(router=types.SimpleNamespace(anchor_ns=0), rpc=types.SimpleNamespace(anchor_ns=0))
        with mock.patch.object(L0.SIGNED_RECORDER, 'health', lambda rec: order.append(('health', rec.router.anchor_ns, rec.rpc.anchor_ns)) or 'H'):
            self.assertEqual(r.health(), 'H')
        self.assertEqual(order[0][0], 'health'); self.assertNotEqual(order[0][1], 0); self.assertEqual(order[0][1], order[0][2])
        with mock.patch.object(L5, 'reanchor', mock.Mock(side_effect=ValueError('x'))), mock.patch.object(L0.SIGNED_RECORDER, 'health', lambda rec: 'H2'):
            self.assertEqual(r.health(), 'H2')
        self.assertEqual(r.alarms, [('ANCHOR', "REANCHOR FAILED ValueError('x')", 600)])


class Stop(object):
    """a pulse loop's stop event: wait() answers False n times, then True"""
    def __init__(self, n): self.n = n; self.waits = []
    def wait(self, s):
        self.waits.append(s); self.n -= 1
        return self.n < 0


class G5Pulse(unittest.TestCase):
    def rec(self, cls, order, fail=None):
        hook = types.SimpleNamespace(epoch='e1', tick=lambda ns: order.append('hook'))
        r = bare(cls, hook=hook, rpc=object(), s={'health_dir': '/h'}, fill=types.SimpleNamespace(tick=lambda: order.append('fill')),
                 kfill=types.SimpleNamespace(tick=lambda: order.append('kfill')))
        r.pulse_streams = lambda: {'trade': {'frames': 1, 'rows': 1}}

        def wp(d, proc, pid, epoch, streams):
            order.append(('pulse', d, proc, epoch))
            if fail: raise fail
        return r, wp

    def test_order_v172_and_v17(self):
        for cls, want in ((L5.RecorderV172, ['hook', 'fill', 'kfill']), (L5.RecorderV17, ['hook'])):
            order = []; r, wp = self.rec(cls, order)
            with mock.patch.object(L5.PU, 'write_pulse', wp):
                st = Stop(1); cls.pulse_loop(r, st)
            self.assertEqual(order, [('pulse', '/h', 'FEED-A', 'e1')] + want); self.assertEqual(st.waits, [5, 5])

    def test_before_build_nothing_and_a_failure_alarmed(self):
        for cls in (L5.RecorderV172, L5.RecorderV17):
            order = []; r, wp = self.rec(cls, order); r.hook = None
            with mock.patch.object(L5.PU, 'write_pulse', wp):
                cls.pulse_loop(r, Stop(2))
            self.assertEqual(order, [])
            order = []; r, wp = self.rec(cls, order, fail=OSError('disk'))
            with mock.patch.object(L5.PU, 'write_pulse', wp):
                cls.pulse_loop(r, Stop(1))
            self.assertEqual(r.alarms, [('PULSE', "PULSE FAILED OSError('disk')", 600)])
        r, _ = self.rec(L5.RecorderV172, []); r.kfill = None; order = []
        r.fill = types.SimpleNamespace(tick=lambda: order.append('fill'))
        with mock.patch.object(L5.PU, 'write_pulse', lambda *a: order.append('pulse')):
            L5.RecorderV172.pulse_loop(r, Stop(1))
        self.assertEqual(order, ['pulse', 'fill'])


class G6Recorder17(unittest.TestCase):
    def test_build_hook_and_router_swap(self):
        d = tempfile.mkdtemp(prefix='fa_g6_'); seen = {}
        signed_router = L0.M.V.Router

        def fake(rec): seen['router'] = L0.M.V.Router
        r = bare(L5.RecorderV17, s={'health_dir': os.path.join(d, 'health')})
        with mock.patch.object(L0.SIGNED_RECORDER, 'build', fake):
            r.build()
        self.assertEqual((r.hook.process, r.hook.out), ('FEED-A', os.path.join(d, 'health')))
        self.assertEqual(seen['router'].__name__, 'RouterV16'); self.assertTrue(issubclass(seen['router'], signed_router))
        self.assertIs(L0.M.V.Router, signed_router)
        with mock.patch.object(L0.SIGNED_RECORDER, 'build', mock.Mock(side_effect=KeyError('k'))):
            self.assertRaises(KeyError, r.build)
        self.assertIs(L0.M.V.Router, signed_router)
        self.assertTrue(any(n.startswith('RECV_EPOCH_') for n in os.listdir(os.path.join(d, 'health'))))

    def test_pulse_streams(self):
        r = bare(L5.RecorderV17, router=types.SimpleNamespace(frames_by={'trade': 3, 'dvol': 1}), rpc=types.SimpleNamespace(frames_by={'dvol': 2}),
                 writers=types.SimpleNamespace(w={'trade': types.SimpleNamespace(rows=5), 'dvol': types.SimpleNamespace(rows=1), 'openInterest': types.SimpleNamespace(rows=4)}))
        self.assertEqual(r.pulse_streams(), {'trade': {'frames': 3, 'rows': 5}, 'dvol': {'frames': 3, 'rows': 1}, 'openInterest': {'frames': 0, 'rows': 4}})

    def test_run_joins_the_pulse_and_closes_the_hook(self):
        events = []
        r = bare(L5.RecorderV17, hook=types.SimpleNamespace(close=lambda ns: events.append('close')))
        r.pulse_loop = lambda stop: events.append(('pulse', stop.wait(5)))
        with mock.patch.object(L0.SIGNED_RECORDER, 'run', lambda rec: events.append('run') or 0):
            self.assertEqual(r.run(), 0)
        self.assertEqual(events[-1], 'close'); self.assertIn('run', events); self.assertIn(('pulse', True), events)
        r.hook = types.SimpleNamespace(close=mock.Mock(side_effect=OSError('x')))
        with mock.patch.object(L0.SIGNED_RECORDER, 'run', lambda rec: 0):
            rc, out = quiet(r.run)
        self.assertEqual((rc, out), (0, "RECV HOOK CLOSE FAILED OSError('x')\n"))
        r.hook = None
        with mock.patch.object(L0.SIGNED_RECORDER, 'run', lambda rec: 3):
            self.assertEqual(r.run(), 3)
        self.assertFalse([t for t in threading.enumerate() if t.name == 'pulse' and t.is_alive()])


class G7Fillers(unittest.TestCase):
    def test_open_count_unfillable_and_flush(self):
        asks = []
        lane = types.SimpleNamespace(submit=lambda kind, path, cb, **kw: asks.append((kind, path)))
        done = []; now = [10**13]
        f = L3F.AggFillV172(lane, lambda rows: None, clock_ms=lambda: now[0], on_done=done.append)
        f.gap('BTCUSDT', 5, 9, now[0] - 1000); f.gap('BTCUSDT', 12, 14, now[0] - 1000); f.gap('ETHUSDT', 1, 1, now[0] - 1000)
        self.assertEqual(f.open_count(), 3); self.assertEqual([p for _, p in asks], ['/fapi/v1/aggTrades?symbol=BTCUSDT&fromId=5&limit=1000',
                                                                                      '/fapi/v1/aggTrades?symbol=ETHUSDT&fromId=1&limit=1000'])
        g = f.gap('SOLUSDT', 1, 2, now[0] - L0.RS.WALL_MS - 1)
        self.assertEqual((g['status'], done[-1] is g, f.open_count()), ('UNFILLABLE', True, 3))
        self.assertIs(L4.RecvHook.flush, L4.RecvHook.tick)
        twin = L3R.router_v16(L0.V, types.SimpleNamespace(observe=lambda *a: None))
        self.assertIsNot(twin._route, L0.V.Router._route); self.assertTrue(issubclass(twin, L0.V.Router))   # the one method it overrides
        self.assertEqual(L3F.kline_weight(99), 1); self.assertEqual(L3F.kline_weight(100), 2); self.assertEqual(L3F.kline_weight(1000), 5)
        self.assertEqual(L3F.kline_weight(1001), 10)
        rec = types.SimpleNamespace(router=types.SimpleNamespace(anchor_ns=1), rpc=None)
        a, n = L3R.reanchor(rec, wall=lambda: 1000, mono=iter([10, 20]).__next__)
        self.assertEqual((a, n, rec.router.anchor_ns), (985, 1, 985))
        self.assertEqual(json.dumps(R.event_col(), sort_keys=True), json.dumps(L0.EVENT_COL, sort_keys=True))


class G8Rules(unittest.TestCase):
    def test_partial_on_a_short_page_asked_once(self):
        asks = []; done = []
        lane = types.SimpleNamespace(submit=lambda kind, path, cb, **kw: asks.append((path, cb)))
        f = L3F.AggFillV172(lane, lambda rows: None, clock_ms=lambda: 10**13, on_done=done.append)
        g = f.gap('BTCUSDT', 100, 110, 10**13 - 1000)
        page = json.dumps([{'a': a, 'p': '1.5', 'q': '2', 'f': a, 'l': a, 'T': 10**13 - 5000, 'm': False} for a in range(100, 106)])
        asks.pop(0)[1](200, page, {'req_sent_ns': 1, 'resp_recv_ns': 2, 'resp_recv_mono_ns': 3, 'used_weight': 1})
        self.assertEqual((g['status'], g['filled'], done, asks), ('PARTIAL', 6, [g], []))

    def test_kline_weight_by_limit(self):
        lane = L3F.LaneV172(get=lambda url: (200, {}, '[]'), clock_ms=lambda: 120000, hold=1200, ceil=1300, base='http://x')
        lane.used, lane.used_minute = 1298, 2
        lane.submit('kfill', '/fapi/v1/klines?limit=2', lambda *a: None, weight=L3F.kline_weight(2))
        self.assertTrue(lane.allowed('kfill', False, 120000, '/fapi/v1/klines?limit=2'))     # 1298 + 1 < 1300
        self.assertFalse(lane.allowed('fill', False, 120000, '/fapi/v1/aggTrades'))          # 1298 + 20 >= 1300

    def test_unclosed_bar_written_after_its_close(self):
        now = [10 * 60000 + 30000]; put = []; asks = []
        lane = types.SimpleNamespace(submit=lambda kind, path, cb, weight=None: asks.append(cb))
        kf = L3F.KlineFill(lane, lambda st, r: put.append(r['t_open']), clock_ms=lambda: now[0])
        kf.observe({'symbol': 'ETHUSDT', 't_open': 7 * 60000}); kf.observe({'symbol': 'ETHUSDT', 't_open': 11 * 60000})   # bars 8, 9, 10 missed
        bars = json.dumps([[t * 60000, '1', '1', '1', '1', '1', t * 60000 + 59999, '1', 1, '1', '1', '0'] for t in (8, 9, 10)])
        meta = {'req_sent_ns': 1, 'resp_recv_ns': 2, 'resp_recv_mono_ns': 3, 'used_weight': 1}
        asks.pop(0)(200, bars, meta)
        self.assertEqual(put, [8 * 60000, 9 * 60000]); self.assertEqual(len(kf.retry), 1)       # bar 10 closes at 10:59.999: not yet
        now[0] = 11 * 60000 + 31000; kf.tick(); asks.pop(0)(200, bars, meta)
        self.assertEqual(put, [8 * 60000, 9 * 60000, 10 * 60000]); self.assertEqual(kf.retry, {})


if __name__ == '__main__':
    unittest.main(verbosity=2)
