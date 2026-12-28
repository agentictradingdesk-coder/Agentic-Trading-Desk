#!/usr/bin/env python3
"""wiring tests for the re-anchor in feed_v17_2_main (needs the Mac: pyarrow + the signed code).
Run: FEED_RELEASE_V17=<release_v17_2> python3 -B test_feed_v17_2_wiring.py <dir holding the new feed_v17_2_main.py + feed_v17_2_anchor.py>"""
import inspect, os, sys, time, types, unittest
D = sys.argv.pop(1) if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import feed_v17_2_main as X
import feed_v17_2_anchor as AN
assert os.path.dirname(os.path.abspath(X.__file__)) == os.path.abspath(D), X.__file__
M = X.M


def bare():
    r = object.__new__(X.RecorderV172)
    r.router = types.SimpleNamespace(anchor_ns=0); r.rpc = types.SimpleNamespace(anchor_ns=0); r.alarms = []
    r.alarm = lambda kind, msg, every_s=None: r.alarms.append((kind, msg))
    return r


class W(unittest.TestCase):
    def setUp(self): self.signed = M.Recorder.health; self.real = AN.reanchor; self.seen = []
    def tearDown(self): M.Recorder.health = self.signed; AN.reanchor = self.real

    def fake(self):
        def h(rec): self.seen.append((rec.router.anchor_ns, rec.rpc.anchor_ns)); return 'H'
        M.Recorder.health = h

    def test_anchor_fresh_before_signed_health(self):
        self.fake(); r = bare(); out = r.health()
        self.assertEqual(out, 'H'); self.assertEqual(len(self.seen), 1)
        a, b = self.seen[0]; now = time.time_ns() - time.monotonic_ns()
        self.assertEqual(a, b); self.assertLess(abs(a - now), 50 * 10**6); self.assertEqual(r.alarms, [])

    def test_failure_alarmed_health_still_runs(self):
        self.fake()
        def boom(rec): raise RuntimeError('x')
        AN.reanchor = boom
        r = bare(); out = r.health()
        self.assertEqual(out, 'H'); self.assertEqual(len(self.seen), 1); self.assertEqual([k for k, _ in r.alarms], ['ANCHOR'])

    def test_signed_classes_carry_anchor(self):
        self.assertTrue(hasattr(M.RpcRouter(lambda *a: None), 'anchor_ns'))
        self.assertTrue(hasattr(M.V.Router(lambda *a: None), 'anchor_ns'))
        import feed_v16_recvhook as RH
        for f in (M.V.Router._route, M.RpcRouter.route, RH.router_v16):
            self.assertIn('+ self.anchor_ns', inspect.getsource(f))   # lag reads the attribute at every row, not a copy

    def test_run_loop_calls_health(self):
        self.assertIn('self.health()', inspect.getsource(M.Recorder.run))
        self.assertEqual(M.DEFAULTS['health_period_s'], 60)          # the prod settings file does not override it

    def test_main_installs_twin(self):
        seen = []; real_main, real_rec = M.main, M.Recorder
        M.main = lambda argv: seen.append((M.Recorder, list(argv))) or 0
        try: rc = X.main(['record', '--settings', 's.json', '--fill-ceil', '1800'])
        finally: M.main, M.Recorder = real_main, real_rec
        self.assertEqual(rc, 0); self.assertIs(seen[0][0], X.RecorderV172); self.assertEqual(seen[0][1], ['record', '--settings', 's.json'])
        self.assertIn('AN.reanchor(self)', inspect.getsource(seen[0][0].health))


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0], '-v'])
