#!/usr/bin/env python3
"""unit tests for feed_v17_2_anchor (no pyarrow). Run: python3 -B test_feed_v17_2_anchor.py [module_dir]"""
import os, sys, types, unittest
sys.path.insert(0, sys.argv.pop(1) if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
import feed_v17_2_anchor as A

H = 3600 * 10**9


class Clock(object):
    """true time t (ns); wall = t + wall_step; mono = slower than t by drift_ppm (the Mac case)."""
    def __init__(self, drift_ns_per_h=20 * 10**6):
        self.t = 1793086659888190000; self.t0 = self.t; self.step = 0; self.d = drift_ns_per_h
    def wall(self): return self.t + self.step
    def mono(self): e = self.t - self.t0; return 5 * 10**12 + e - e * self.d // H
    def lag_ms(self, anchor, exch_ns):   # the signed formula: (recv_mono_ns + anchor_ns)/1e6 - exchange ms
        return (self.mono() + anchor) / 1e6 - exch_ns / 1e6


def rec_with(router=True, rpc=True):
    r = types.SimpleNamespace()
    if router: r.router = types.SimpleNamespace(anchor_ns=0)
    if rpc: r.rpc = types.SimpleNamespace(anchor_ns=0)
    return r


class T(unittest.TestCase):
    def test_drift_once_vs_every_minute(self):
        c = Clock(); r = rec_with(); A.reanchor(r, c.wall, c.mono); once = r.router.anchor_ns
        c.t += 50 * H                                             # 50 h later, packet arrives with zero true delay
        self.assertGreater(abs(c.lag_ms(once, c.t)), 999)         # the bug: one anchor -> ~1,000 ms false lag
        A.reanchor(r, c.wall, c.mono)
        self.assertLess(abs(c.lag_ms(r.router.anchor_ns, c.t)), 1)
        c.t += 60 * 10**9                                         # one minute after the last re-anchor
        self.assertLess(abs(c.lag_ms(r.router.anchor_ns, c.t)), 1)

    def test_step_followed(self):
        c = Clock(drift_ns_per_h=0); r = rec_with(); a0, _ = A.reanchor(r, c.wall, c.mono)
        c.step = 5 * 10**9; a1, _ = A.reanchor(r, c.wall, c.mono)
        self.assertEqual(a1 - a0, 5 * 10**9)
        self.assertEqual(r.router.anchor_ns, a1); self.assertEqual(r.rpc.anchor_ns, a1)

    def test_both_targets_same_value(self):
        c = Clock(); r = rec_with(); a, n = A.reanchor(r, c.wall, c.mono)
        self.assertEqual(n, 2); self.assertEqual(r.router.anchor_ns, a); self.assertEqual(r.rpc.anchor_ns, a)

    def test_midpoint(self):
        it = iter([100, 300]); w = lambda: 1000                    # mono 100, wall 1000, mono 300 -> 1000 - 200
        self.assertEqual(A.offset_ns(w, lambda: next(it)), 800)

    def test_missing_rpc(self):
        c = Clock(); r = rec_with(rpc=False); a, n = A.reanchor(r, c.wall, c.mono)
        self.assertEqual(n, 1); self.assertEqual(r.router.anchor_ns, a)

    def test_none_and_foreign(self):
        r = types.SimpleNamespace(router=None, rpc=types.SimpleNamespace(x=1))
        a, n = A.reanchor(r); self.assertEqual(n, 0); self.assertFalse(hasattr(r.rpc, 'anchor_ns'))

    def test_real_clock_sane(self):
        import time
        a = A.offset_ns(); self.assertLess(abs(a - (time.time_ns() - time.monotonic_ns())), 50 * 10**6)


if __name__ == '__main__':
    unittest.main(argv=[sys.argv[0], '-v'])
