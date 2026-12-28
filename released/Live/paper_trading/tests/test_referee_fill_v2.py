"""test_referee_fill_v2.py (Live/paper_trading V2_0, REPLAY2 for STRATEGY, 22 Nov 2026): THE ONE FILL. STRATEGY 22 Nov: the lab's fill is
fill_v2.fill of the entry ruler (the released Alarm 07_Price_path fill_v2.py), at the minute end + DELAY_S (6 s), called as the entry
ruler calls it: fill(price view, decision + DELAY_S, side, 'taker') (its own delay 3 s, wait 60 s, stale 60 s, gap 40 s). The engine imports it
by pinned path and sha256 (no copy); its "first bin ending after decision + 9 s" is withdrawn. PASS = exact, to the bin.
  F1 a file with another sha256 refuses FILL_CHANGED; the pinned file loads
  F2 on every planted template the referee's fill bin is fill_v2's fill bin (fill_v2 run on the same bins here)
  F3 a bin that ENDS after decision + 9 s whose LAST TRADE is at decision + 9 s exactly is not the fill (fill_v2: strictly after): the next is
  F4 no trade in the 60 s before decision + DELAY_S: STALE (fill_v2), no trade, the case held until it is known
  F5 the path the referee reads starts before the decision (the stale check needs it): a trade 30 s before the decision fills normally
  F6 the first touch is one importable function (pt_l3_units_v2.walk) for other tools (agent CURVE)
  python3 -B test_referee_fill_v2.py"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rf_fixtures_v2 as F  # noqa: E402
import pt_l0_base as B  # noqa: E402
import pt_l5_referee_v2 as REF  # noqa: E402

US = F.US
GRID = dict(targets=(1.0, 1.5, 2.0), stop_u=1.0, windows_min=(15, 30, 45, 60))


def cfg():
    return REF.Config(delay_us=F.DELAY, fill=REF.load_fill(F.FILL_CODE, F.FILL_SHA256), lag_us=F.LAG, hole_us=30 * US, cost_pct=F.COST_PCT, **GRID)


def run(paths, rows):
    w = tempfile.mkdtemp(prefix='fill_')
    ok, bad = REF.load_decisions(F.write_decisions(os.path.join(w, 'D.parquet'), rows), F.WINDOW, F.SEAL)
    return REF.Referee(cfg()).run(ok, REF.PlantedPriceSource(paths, F.WINDOW, F.SEAL))


def fv_fill_te(path, t, side):
    """fill_v2 itself on the same bins: -> (status, te of the fill bin or None)"""
    import numpy as np
    FV = REF.load_fill(F.FILL_CODE, F.FILL_SHA256)
    b = sorted(path)
    pv = FV.PriceView('X', np.array([x[0] for x in b], np.int64), np.array([(x[4] if len(x) > 4 else x[0]) for x in b], np.int64),
                      [x[1] for x in b], [x[2] for x in b], [x[3] for x in b])
    f = FV.fill(pv, t + F.DELAY, side, 'taker')
    return f.status, (b[f.i][0] if f.status == 'FILLED' else None)


class F1Pinned(unittest.TestCase):
    def test_other_bytes_refused(self):
        p = os.path.join(tempfile.mkdtemp(prefix='fv_'), 'fill_v2.py')
        with open(F.FILL_CODE) as a, open(p, 'w') as b:
            b.write(a.read() + '\n# changed\n')
        with self.assertRaises(B.Refused) as e:
            REF.load_fill(p, F.FILL_SHA256)
        self.assertEqual(e.exception.word, 'FILL_CHANGED')

    def test_pinned_loads(self):
        self.assertTrue(hasattr(REF.load_fill(F.FILL_CODE, F.FILL_SHA256), 'fill'))


class F2SameBin(unittest.TestCase):
    def test_every_template(self):
        n = 0
        for name in F.TEMPLATES:
            coin, case, ts, path = F.template(name)
            rows = [F.decision_row(i, coin, case, t) for i, t in enumerate(ts)]
            out = [r for r in run({coin: path}, rows) if r['target_u'] == 1.0 and r['window_min'] == 15 and r['reason'] != 'SKIPPED_CASE']
            for r in out:
                st, te = fv_fill_te(path, r['decision_us'], 1)
                self.assertEqual(r['fill_te_us'], te, (name, r['decision_id'], st)); n += 1
        self.assertGreater(n, 4)


class F3LastTrade(unittest.TestCase):
    def test_strictly_after(self):
        t = F.D0 + 3600 * US
        path = [(t - 30 * US + 3 * US * k, 100.0, 100.0, 100.0) for k in range(13)]          # to t + 6 s
        path += [(t + 12 * US, 101.0, 101.0, 101.0, t + 9 * US)]                            # ends after t + 9 s, last trade AT t + 9 s
        path += [(t + 15 * US, 102.0, 102.0, 102.0, t + 14 * US)] + [(t + 18 * US + 3 * US * k, 102.0, 102.1, 101.9) for k in range(400)]
        r = [x for x in run({'SOL': path}, [F.decision_row(0, 'SOL', 'SOL_case_20250924_0100', t)]) if x['target_u'] == 1.0 and x['window_min'] == 15][0]
        self.assertEqual((r['fill_te_us'], r['fill_px']), (t + 15 * US, 102.0))
        self.assertEqual(fv_fill_te(path, t, 1), ('FILLED', t + 15 * US))


class F4Stale(unittest.TestCase):
    def test_stale(self):
        t = F.D0 + 7200 * US
        path = [(t - 300 * US, 100.0, 100.0, 100.0)] + [(t + 12 * US + 3 * US * k, 100.0, 100.1, 99.9) for k in range(400)]
        r = [x for x in run({'SOL': path}, [F.decision_row(0, 'SOL', 'SOL_case_20250924_0200', t)]) if x['target_u'] == 1.0 and x['window_min'] == 15][0]
        self.assertEqual((r['reason'], r['fill_te_us'], r['net_units']), ('STALE', None, None))
        self.assertIsNotNone(r['exit_known_us'])


class F5Before(unittest.TestCase):
    def test_trade_before_the_decision(self):
        t = F.D0 + 10800 * US
        path = [(t - 20 * US, 100.0, 100.0, 100.0)] + [(t + 12 * US + 3 * US * k, 100.0, 100.1, 99.9) for k in range(400)]   # 32 s apart: no GAP (40 s)
        r = [x for x in run({'SOL': path}, [F.decision_row(0, 'SOL', 'SOL_case_20250924_0300', t)]) if x['target_u'] == 1.0 and x['window_min'] == 15][0]
        self.assertEqual((r['fill_te_us'], r['fill_px']), (t + 12 * US, 100.0))


class F6FirstTouch(unittest.TestCase):
    def test_walk_importable(self):
        import pt_l3_units_v2 as UN
        te = [0, 3, 6, 9]; px = [100.0] * 4; hi = [100.0, 100.5, 101.2, 100.0]; lo = [100.0, 99.8, 100.0, 100.0]
        self.assertEqual(UN.walk(te, px, hi, lo, 0, 1, 1.0, 1.0, 1.0, 100, 30, 10 ** 9)[:2], ('TARGET', 2))


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    bad = len(r.failures) + len(r.errors)
    print('%s test_referee_fill_v2: %d tests, %d failures, %d errors' % ('PASS' if bad == 0 else 'FAIL', r.testsRun, len(r.failures), len(r.errors)))
    sys.exit(1 if bad else 0)
