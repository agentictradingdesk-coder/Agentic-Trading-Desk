"""test_null_lookahead_v1.py (Live/paper_trading V1.0, a LIVE4 helper, 1 Nov 2026): PASS RULES 2 and 3.
2 PLANTED NULL: a random metric (uniform 0..1 every 10 s, known 2 s after its as_of) over an additive random walk (a martingale: the
  expected later price is the price now). A long and a short strategy (cross up / down 0.5, hold 60 s). With no edge, the mean net PnL
  per trade must be within 2 standard errors of minus the costs; the costs by hand (E[later px / entry px] = 1):
    long:  E[net] = size ((1 - s)/(1 + s) - 1) - f size - f size (1 - s)/(1 + s)
    short: E[net] = size (1 - (1 + s)/(1 - s)) - f size - f size (1 + s)/(1 - s)          (s slippage, f fee, as fractions)
  A second check: the same run with costs 0 has a mean within 2 standard errors of 0.
3 NO LOOK-AHEAD: the planted path and a slice of the null data, cut at every event time t (rows known by t, bins KNOWN by t (te +
  KNOWN_LAG_US, the planted lag 2 s), the
  clock ended at t): every decision made so far, and every fill so far, identical to the full run's. (Kill rule: a failure stops the
  build: redesign, do not tune.)
  python3 -B tests/test_null_lookahead_v1.py"""
import math
import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pt_fixtures_v1 as F  # noqa: E402
import pt_l2_inputs as I  # noqa: E402
import pt_l5_engine as E  # noqa: E402

US = F.US


def null_world(work, n_bins=40000, seed=7, fee=5, slip=10):
    rnd = random.Random(seed)
    px, bins = 1000.0, []
    for j in range(1, n_bins + 1):
        px += rnd.gauss(0, 0.5)
        bins.append((F.D0 + 3 * j * US, px, px + 0.1, px - 0.1))
    obs = [(F.D0 + t * US, F.D0 + (t + 2) * US, rnd.random()) for t in range(5, 3 * n_bins - 100, 10)]
    strat = ('strategy_id\tstrategy_type\tmetric\tcoins\tcross\tthreshold\tside\texits\tsize_usd\tfee_bps\tslippage_bps\n'
             'N_L\tPLANT.threshold_cross\tPLANT.M\tAAA\tup\t0.5\tlong\ttime_limit:hold_s=60\t1000\t%s\t%s\n'
             'N_S\tPLANT.threshold_cross\tPLANT.M\tAAA\tdown\t0.5\tshort\ttime_limit:hold_s=60\t1000\t%s\t%s\n' % (fee, slip, fee, slip))
    return F.planted_world(work, strategies_tsv=strat, obs={F.CODE_M: {'AAA': obs}}, bins={'AAA': bins})


def stats(xs):
    n = len(xs); m = sum(xs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    return n, m, sd / math.sqrt(n)


class PlantedNull(unittest.TestCase):
    def run_null(self, fee, slip):
        with tempfile.TemporaryDirectory() as w:
            eng = E.Engine(*null_world(w, fee=fee, slip=slip))
            eng.run()
        return eng.trades

    def test_mean_net_within_2_se_of_minus_costs(self):
        size, s, f = 1000.0, 10 / 1e4, 5 / 1e4
        want = {'long': size * ((1 - s) / (1 + s) - 1) - f * size - f * size * (1 - s) / (1 + s),
                'short': size * (1 - (1 + s) / (1 - s)) - f * size - f * size * (1 + s) / (1 - s)}
        trades = self.run_null(5, 10)
        for side in ('long', 'short'):
            n, m, se = stats([t['net_usd'] for t in trades if t['side'] == side])
            self.assertGreater(n, 1000, side)
            self.assertLessEqual(abs(m - want[side]), 2 * se, '%s: mean %.4f, minus costs %.4f, 2 SE %.4f' % (side, m, want[side], 2 * se))
            print('NULL %s: %d trades, mean net %.4f USD, minus costs %.4f, 2 SE %.4f' % (side, n, m, want[side], 2 * se))

    def test_costs_zero_mean_within_2_se_of_zero(self):
        trades = self.run_null(0, 0)
        for side in ('long', 'short'):
            n, m, se = stats([t['net_usd'] for t in trades if t['side'] == side])
            self.assertLessEqual(abs(m), 2 * se, '%s: mean %.4f, 2 SE %.4f' % (side, m, 2 * se))
            self.assertTrue(all(t['fees_usd'] == 0 for t in trades))


def cut_identical(test, strats, reg, src):
    full = E.Engine(strats, reg, src); full.run()
    times = sorted({b.known_us for b in src.bins(src.coins())} |
                   {o.known_at_us for r in reg.values() if r.part != 'PRICE' for o in src.obs(r, src.coins())})
    times += sorted({d.t_us for d in full.decisions})                           # timer decisions too
    for t in sorted(set(times)):
        cut = E.Engine(strats, reg, I.CutSource(src, t)); cut.run()
        test.assertEqual(cut.decisions, [d for d in full.decisions if d.t_us <= t], 'decisions differ at cut %d' % t)
        test.assertEqual(cut.fills, [x for x in full.fills if x.known_us <= t], 'fills differ at cut %d' % t)
    return full, len(set(times))


class NoLookAhead(unittest.TestCase):
    def test_planted_path_cut_at_every_step(self):
        with tempfile.TemporaryDirectory() as w:
            full, n = cut_identical(self, *F.planted_world(w))
        self.assertEqual(len(full.decisions), 16)
        self.assertGreater(n, 100)

    def test_null_slice_cut_at_every_step(self):
        with tempfile.TemporaryDirectory() as w:
            full, n = cut_identical(self, *null_world(w, n_bins=300, seed=11))
        self.assertGreater(len(full.decisions), 20)

    def test_cut_source_hides_the_future(self):
        with tempfile.TemporaryDirectory() as w:
            strats, reg, src = F.planted_world(w)
            c = I.CutSource(src, F.D0 + 45 * US)
            self.assertEqual(max(b.te_us for b in c.bins(['AAA'])), F.D0 + 42 * US)          # te 45 is known at 47: hidden
            self.assertEqual([o.known_at_us - F.D0 for o in c.obs(reg['PLANT.M'], ['AAA'])], [t * US for t in (10, 20, 30, 40, 45)])
            self.assertEqual(c.end_us(), F.D0 + 45 * US)


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    ok = r.wasSuccessful() and r.testsRun > 0
    print('%s test_null_lookahead_v1: %d tests, %d failures, %d errors' % ('PASS' if ok else 'FAIL', r.testsRun, len(r.failures), len(r.errors)))
    sys.exit(0 if ok else 1)
