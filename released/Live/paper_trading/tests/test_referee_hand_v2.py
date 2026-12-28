"""test_referee_hand_v2.py (Live/paper_trading V2_0, REPLAY, 22 Nov 2026): SCOPE 8 T6, exact hand answers, written before the code.
Unit 0.5 pct of 100 = 0.5 price; cost HYPE 0.14962 pct = 0.29924 unit; every number below is worked by hand in its comment.
  python3 -B test_referee_hand_v2.py"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rf_fixtures_v2 as F  # noqa: E402
import pt_l1_decisions_v2 as DEC  # noqa: E402
import pt_l3_case_v2 as CASE  # noqa: E402
import pt_l3_units_v2 as UN  # noqa: E402
import pt_l5_referee_v2 as REF  # noqa: E402

US = F.US


def run(rows, paths, targets=(1.0, 1.5, 2.0), windows=(15, 30, 45, 60)):
    w = tempfile.mkdtemp(prefix='hand_')
    ok, bad = DEC.load_decisions(F.write_decisions(os.path.join(w, 'D.parquet'), rows), F.WINDOW, F.SEAL)
    assert bad == [], bad
    c = REF.Config(delay_us=F.DELAY, fill=REF.load_fill(F.FILL_CODE, F.FILL_SHA256), lag_us=F.LAG, hole_us=30 * US, cost_pct=F.COST_PCT,
                   targets=targets, stop_u=1.0, windows_min=windows)
    return REF.Referee(c).run(ok, REF.PlantedPriceSource(paths, F.WINDOW, F.SEAL))


class Hand(unittest.TestCase):
    def test_targets_hit_at_known_bins(self):
        coin, case, ts, path = F.template('HYPE'); t = ts[0]
        out = {(r['target_u'], r['window_min']): r for r in run([F.decision_row(0, coin, case, t)], {coin: path})}
        # fill: first bin ending after t + 9 s: te = t + 12 s, px 100. 1 unit = 0.5. Target k at step 10 k (te = t + 30 s + 30 k s)
        for k, te in ((1.0, t + 60 * US), (1.5, t + 75 * US), (2.0, t + 90 * US)):
            r = out[(k, 15)]
            self.assertEqual((r['reason'], r['fill_te_us'], r['fill_px'], r['exit_te_us']), ('TARGET', t + 12 * US, 100.0, te))
            self.assertEqual(r['exit_known_us'], te + F.LAG)
            self.assertAlmostEqual(r['net_units'], k - 0.29924, places=12)          # k units less 0.14962 / 0.5

    def test_tie_goes_against_us(self):
        t = F.D0 + 3600 * US
        path = F.flat_path(t - 60 * US, 30) + [(t + 33 * US, 100.0, 100.6, 99.4)]   # one bin touches both 100.5 and 99.5
        path += F.flat_path(t + 33 * US, 400)
        r = run([F.decision_row(0, 'HYPE', 'C', t)], {'HYPE': path}, targets=(1.0,), windows=(15,))[0]
        self.assertEqual((r['reason'], r['exit_te_us'], r['exit_px']), ('STOP', t + 33 * US, 99.5))
        self.assertAlmostEqual(r['net_units'], -1 - 0.29924, places=12)

    def test_time_exit_on_a_flat_path(self):
        t = F.D0 + 3600 * US
        path = F.flat_path(t - 60 * US, 400)                                        # flat 100 for 20 minutes
        r = run([F.decision_row(0, 'HYPE', 'C', t)], {'HYPE': path}, targets=(1.0,), windows=(15,))[0]
        # fill te t + 12 s; window end t + 12 s + 900 s = t + 912 s, a bin end (t - 60 + 3 n): the TIME exit bin is t + 912 s
        self.assertEqual((r['reason'], r['exit_te_us'], r['exit_px']), ('TIME', t + 912 * US, 100.0))
        self.assertEqual(r['exit_known_us'], t + 912 * US + F.LAG)
        self.assertAlmostEqual(r['net_units'], -0.29924, places=12)

    def test_short_side_mirrors(self):
        coin, case, ts, path = F.template('SOL'); t = ts[0]                        # down 12 steps: a short reaches 1 unit at step 10
        rows = [F.decision_row(0, coin, case, t, side='short')]
        r = [x for x in run(rows, {coin: path}) if x['target_u'] == 1.0 and x['window_min'] == 15][0]
        self.assertEqual((r['reason'], r['exit_te_us'], r['exit_px']), ('TARGET', t + 60 * US, 99.5))
        self.assertAlmostEqual(r['net_units'], 1 - 0.11267 / 0.5, places=12)

    def test_no_fill(self):
        t = F.D0 + 3600 * US
        path = F.flat_path(t - 60 * US, 22)                                         # last bin ends t + 6 s: nothing after t + 9 s
        r = run([F.decision_row(0, 'HYPE', 'C', t)], {'HYPE': path}, targets=(1.0,), windows=(15,))[0]
        self.assertEqual(r['reason'], 'NO_FILL')
        self.assertIsNone(r['net_units'])
        self.assertEqual(r['exit_known_us'], t + F.LAT + 60 * US + F.LAG)           # known when the last eligible bin could be known (RPV2A F3)

    def test_hole(self):
        coin, case, ts, path = F.template('HOLE'); t = ts[0]
        r = [x for x in run([F.decision_row(0, coin, case, t)], {coin: path}) if x['target_u'] == 1.0][0]
        self.assertEqual(r['reason'], 'PATH_HOLE')
        self.assertIsNone(r['net_units'])

    def test_midnight_crossing(self):
        coin, case, ts, path = F.template('MIDNIGHT'); t = ts[0]                    # target 1 at t + 150 + 30 = 00:01:00 next day
        r = [x for x in run([F.decision_row(0, coin, case, t)], {coin: path}) if x['target_u'] == 1.0 and x['window_min'] == 15][0]
        self.assertEqual((r['reason'], r['exit_te_us']), ('TARGET', t + 180 * US))

    def test_case_rules(self):
        book = CASE.CaseBook()
        self.assertIsNone(book.skip('C', 100))
        book.trade('C', 100, 200, 'STOP')
        self.assertEqual(book.skip('C', 150), 'BUSY')                              # the first trade is not known closed at 150
        self.assertIsNone(book.skip('C', 200))                                       # one failed try: may enter again
        book.trade('C', 200, 300, 'TIME')
        self.assertEqual(book.skip('C', 300), 'TWO_LOSSES')
        book.trade('D', 10, 20, 'TARGET')
        self.assertEqual(book.skip('D', 20), 'WON')

    def test_units_functions_alone(self):
        te = [F.D0 + k * F.S3 for k in range(1, 10)]
        FV = REF.load_fill(F.FILL_CODE, F.FILL_SHA256); px = [100.0] * len(te)
        self.assertEqual(UN.fill_at(FV, 'X', te, te, px, px, px, F.D0 + 3 * US, 1, F.DELAY), ('FILLED', 4))   # decision D0 + 3 s: first last trade after D0 + 3 + 6 + 3 = D0 + 12 s is D0 + 15 s (index 4)
        self.assertEqual(UN.fill_at(FV, 'X', te, te, px, px, px, F.D0 + 30 * US, 1, F.DELAY)[0], 'NO_FILL')  # the bins end at D0 + 27 s
        self.assertAlmostEqual(UN.net_units(1, 100.0, 101.0, 0.5, 0.1), 2.0 - 0.2, places=12)
        self.assertAlmostEqual(UN.net_units(-1, 100.0, 101.0, 0.5, 0.1), -2.0 - 0.2, places=12)


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    bad = len(r.failures) + len(r.errors)
    print('%s test_referee_hand_v2: %d tests, %d failures, %d errors' % ('PASS' if bad == 0 else 'FAIL', r.testsRun, len(r.failures), len(r.errors)))
    sys.exit(1 if bad else 0)
