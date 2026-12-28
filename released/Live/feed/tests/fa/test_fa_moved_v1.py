"""test_fa_moved_v1.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026): THE TESTS OF THE MOVED CODE, run on code/fa_*. FEED-A's twin code was
tested in tree/ by three suites written for its V1.6 copies; those files stay where they are (feed.sh units runs them on the copies,
which other suites still load: MAP_FEED_A.md). This file runs the SAME test classes, unchanged, against the moved definitions: before
each suite is loaded, the module names it imports are planted in sys.modules as views of code/'s layers, so `import feed_v17_2_refill
as RF` gets fa_l3_refill's (and fa_l0_base's) names, and so on. Nothing of the suites is copied or edited:
  tree/team/FEED/tests_v17/test_v17_2_refill.py      T (13 tests: the lane twin, the aggTrade windows, retries, the ceilings, 429/418,
                                                     the storm, the kline refill), Late (a refill row after the seal: .late file),
                                                     Wiring (RecorderV172.build swaps and restores the signed names)
  tree/team/FEED/tests_v17/test_v16_recvhook.py      Hook (the RECV hook: counts, parts, epochs, late rows), Router (the twin _route is
                                                     the signed one plus one line; both copies counted, one written)
  tree/team/LIVE4/wip/ANCHOR_FIX_20261029/test_feed_v17_2_anchor.py   the re-anchor (offset_ns, reanchor) on a drifting clock
Each view is asserted to hold the fa_ objects themselves (not a copy), so a pass is a pass of code/. The views stay planted for
this process (a suite imports feed_v17_2_main inside a test); nothing else runs in it.
  python3 -B test_fa_moved_v1.py"""
import importlib.util, os, sys, types, unittest   # noqa: E401
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.abspath(os.path.join(HERE, '..', '..'))
FEED = os.path.join(HOME, 'tree', 'team', 'FEED')
CODE = os.path.join(HOME, 'code')
sys.path.insert(0, os.path.join(FEED, 'code'))
sys.path.insert(0, CODE)
import fa_l0_base as L0, fa_l2_inputs as L2, fa_l3_refill as L3F, fa_l3_router as L3R, fa_l4_store as L4, fa_l5_recorder as L5   # noqa: E402
import fd_recvp99                                                             # noqa: E402

SUITES = (('refill', os.path.join(FEED, 'tests_v17', 'test_v17_2_refill.py')),
          ('recvhook', os.path.join(FEED, 'tests_v17', 'test_v16_recvhook.py')),
          ('anchor', os.path.join(HOME, 'tree', 'team', 'LIVE4', 'wip', 'ANCHOR_FIX_20261029', 'test_feed_v17_2_anchor.py')))


def view(name, *parts, **extra):
    """a module named name whose attributes are the public names of parts (the same objects)"""
    m = types.ModuleType(name); m.__file__ = '<view of code/ for %s>' % name
    for p in parts:
        for k, v in vars(p).items():
            if not k.startswith('__'): setattr(m, k, v)
    for k, v in extra.items(): setattr(m, k, v)
    return m


VIEWS = {
    'feed_v17_2_refill': view('feed_v17_2_refill', L0, L3F),
    'feed_v16_recvhook': view('feed_v16_recvhook', L0, L3R, L4),
    'feed_v16_recvp99': fd_recvp99,
    'feed_v17_2_anchor': view('feed_v17_2_anchor', L0, L2, L3R),
    'feed_v17_2_main': view('feed_v17_2_main', L5, M=L0.M),                    # the Wiring test reads E.M and E.RecorderV172
}


def load(tag, path):
    """the suite's module, loaded with the views planted (they stay planted: a suite imports some names inside its tests)"""
    sys.modules.update(VIEWS)
    argv = sys.argv[:]
    try:
        sys.argv = [path, CODE]                                               # the anchor suite takes its module folder as argv[1]
        spec = importlib.util.spec_from_file_location('moved_%s' % tag, path)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)   # type: ignore[union-attr]
    finally:
        sys.argv = argv
    return mod


class Views(unittest.TestCase):
    def test_views_hold_code_objects(self):
        R, K, A, E = (VIEWS[k] for k in ('feed_v17_2_refill', 'feed_v16_recvhook', 'feed_v17_2_anchor', 'feed_v17_2_main'))
        self.assertIs(R.LaneV172, L3F.LaneV172); self.assertIs(R.AggFillV172, L3F.AggFillV172); self.assertIs(R.KlineFill, L3F.KlineFill)
        self.assertIs(R.kline_weight, L3F.kline_weight); self.assertEqual((R.COOL_S, R.RETRY_S, R.MIN_MS), (600, (30, 120, 600), 60000))
        self.assertIs(K.RecvHook, L4.RecvHook); self.assertIs(K.router_v16, L3R.router_v16); self.assertIs(K.hour_label, L4.hour_label)
        self.assertIs(A.offset_ns, L2.offset_ns); self.assertIs(A.reanchor, L3R.reanchor); self.assertEqual(A.TARGETS, ('router', 'rpc'))
        self.assertIs(E.RecorderV172, L5.RecorderV172); self.assertIs(E.M, L0.M)
        for m in (L0, L2, L3F, L3R, L4, L5):
            self.assertEqual(os.path.dirname(os.path.abspath(m.__file__)), CODE, m.__name__)


def load_tests(loader, tests, pattern):
    suite = unittest.TestSuite([loader.loadTestsFromTestCase(Views)])
    for tag, path in SUITES:
        mod = load(tag, path)
        for name in sorted(vars(mod)):
            obj = getattr(mod, name)
            if isinstance(obj, type) and issubclass(obj, unittest.TestCase) and obj.__module__ == mod.__name__:
                suite.addTests(loader.loadTestsFromTestCase(obj))
    return suite


if __name__ == '__main__':
    unittest.main(verbosity=2)
