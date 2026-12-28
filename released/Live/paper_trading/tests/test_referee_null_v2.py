"""test_referee_null_v2.py (Live/paper_trading V2_0, REPLAY, 22 Nov 2026): SCOPE 8 T3 and T4, written before the code.
T3: random decisions on a planted driftless walk (steps of +-0.05 around 100, unit 0.5 pct, target 1 unit before stop 1 unit, 15 min):
    the mean net is within 2 standard errors of minus the cost in units. T4: 20 shuffled-label runs (sides drawn at random, seeds 1 to 20,
    fixed before any run) against the bar "mean net > 0 and its 95% lower bound > 0": at most 1 of 20 passes.
  python3 -B test_referee_null_v2.py"""
import math
import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rf_fixtures_v2 as F  # noqa: E402
import pt_l1_decisions_v2 as DEC  # noqa: E402
import pt_l5_referee_v2 as REF  # noqa: E402

US = F.US
N_BINS = 28800                      # one day of 3 s bins
N_DEC = 600


def walk(seed):
    rnd = random.Random(seed); p = 100.0; out = []
    for i in range(N_BINS):
        q = round(p + rnd.choice((-0.05, 0.05)), 10)
        out.append((F.D0 + (i + 1) * F.S3, q, max(p, q), min(p, q))); p = q
    return out


def decisions(seed, path):
    rnd = random.Random(1000 + seed)
    ts = sorted(rnd.sample(range(F.D0 + 600 * US, F.D0 + 86400 * US - 1800 * US, 3 * US), N_DEC))
    return [F.decision_row(i, 'HYPE', 'CASE%04d' % i, t, side=rnd.choice(('long', 'short'))) for i, t in enumerate(ts)]


def nets(seed):
    path = walk(seed); rows = decisions(seed, path)
    w = tempfile.mkdtemp(prefix='null_')
    ok, bad = DEC.load_decisions(F.write_decisions(os.path.join(w, 'D.parquet'), rows), F.WINDOW, F.SEAL)
    c = REF.Config(delay_us=F.DELAY, fill=REF.load_fill(F.FILL_CODE, F.FILL_SHA256), lag_us=F.LAG, hole_us=30 * US, cost_pct=F.COST_PCT,
                   targets=(1.0,), stop_u=1.0, windows_min=(15,))
    out = REF.Referee(c).run(ok, REF.PlantedPriceSource({'HYPE': path}, F.WINDOW, F.SEAL))
    return [r['net_units'] for r in out if r['net_units'] is not None]


def mean_se(x):
    m = sum(x) / len(x); v = sum((a - m) ** 2 for a in x) / (len(x) - 1)
    return m, math.sqrt(v / len(x))


class Null(unittest.TestCase):
    def test_T3_no_signal_loses_the_cost(self):
        # the unit price is 0.5 % of each fill price, not exactly 0.5: levels are not on the 0.05 grid; units here are close to 0.1 per step
        x = nets(7)
        m, se = mean_se(x)
        cost_u = 0.14962 / 0.5
        self.assertGreater(len(x), 500)
        self.assertLess(abs(m + cost_u), 2 * se, 'mean %.4f vs -%.4f (se %.4f, %d trades)' % (m, cost_u, se, len(x)))

    def test_T4_shuffled_labels_rarely_pass(self):
        passes = 0
        for seed in range(1, 21):
            m, se = mean_se(nets(seed))
            passes += (m > 0 and m - 1.96 * se > 0)
        self.assertLessEqual(passes, 1)


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    bad = len(r.failures) + len(r.errors)
    print('%s test_referee_null_v2: %d tests, %d failures, %d errors' % ('PASS' if bad == 0 else 'FAIL', r.testsRun, len(r.failures), len(r.errors)))
    sys.exit(1 if bad else 0)
