"""test_referee_rpv2a_v2.py (Live/paper_trading V2_0, REPLAY, 22 Nov 2026): the discriminating tests of review RPV2A F1 to F4
(team/OUTSIDE/REVIEW_BOARD/reviews/REVIEW_RPV2A.md), written before the fixes; each failed on the code before them.
  python3 -B test_referee_rpv2a_v2.py"""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rf_fixtures_v2 as F  # noqa: E402
import pt_l0_base as B  # noqa: E402
import pt_l1_decisions_v2 as DEC  # noqa: E402
import pt_l5_referee_v2 as REF  # noqa: E402

US = F.US


def run(rows, paths, targets=(1.0,), windows=(15,), stop_u=1.0, cost=None):
    w = tempfile.mkdtemp(prefix='rpv2a_')
    ok, bad = DEC.load_decisions(F.write_decisions(os.path.join(w, 'D.parquet'), rows), F.WINDOW, F.SEAL)
    assert bad == [], bad
    c = REF.Config(delay_us=F.DELAY, fill=REF.load_fill(F.FILL_CODE, F.FILL_SHA256), lag_us=F.LAG, hole_us=30 * US, cost_pct=cost or F.COST_PCT,
                   targets=targets, stop_u=stop_u, windows_min=windows)
    return REF.Referee(c).run(ok, REF.PlantedPriceSource(paths, F.WINDOW, F.SEAL))


class F4ExitPrice(unittest.TestCase):
    def test_P7_stop_exits_at_the_stop_level_not_the_close(self):
        t = F.D0 + 3600 * US
        path = F.flat_path(t - 60 * US, 30) + [(t + 33 * US, 101.5, 101.8, 98.0)] + F.flat_path(t + 33 * US, 400, 101.5)
        r = run([F.decision_row(0, 'HYPE', 'C', t, unit=1.0)], {'HYPE': path}, targets=(2.0,), cost={'HYPE': 0.1})[0]
        self.assertEqual((r['reason'], r['exit_px']), ('STOP', 99.0))
        self.assertAlmostEqual(r['net_units'], -1.0 - 0.1, places=12)

    def test_P7_short_mirror(self):
        t = F.D0 + 3600 * US
        path = F.flat_path(t - 60 * US, 30) + [(t + 33 * US, 98.5, 102.0, 98.2)] + F.flat_path(t + 33 * US, 400, 98.5)
        r = run([F.decision_row(0, 'HYPE', 'C', t, unit=1.0, side='short')], {'HYPE': path}, targets=(2.0,), cost={'HYPE': 0.1})[0]
        self.assertEqual((r['reason'], r['exit_px']), ('STOP', 101.0))
        self.assertAlmostEqual(r['net_units'], -1.0 - 0.1, places=12)

    def test_stop_u_two(self):
        t = F.D0 + 3600 * US
        path = F.flat_path(t - 60 * US, 30) + F.ramp(t + 30 * US, 100.0, [-1] * 25, 0.05) + F.flat_path(t + 105 * US, 400, 98.75)
        r = run([F.decision_row(0, 'HYPE', 'C', t)], {'HYPE': path}, targets=(1.0,), stop_u=2.0)[0]
        self.assertEqual((r['reason'], r['exit_px'], r['exit_te_us']), ('STOP', 99.0, t + 90 * US))   # 2 units of 0.5 = 1.0 below 100
        self.assertAlmostEqual(r['net_units'], -2.0 - 0.29924, places=12)


class F3Clocks(unittest.TestCase):
    def test_P6_no_fill_known_after_the_last_eligible_bin_is_known(self):
        t = F.D0 + 3600 * US
        r = run([F.decision_row(0, 'HYPE', 'C', t)], {'HYPE': F.flat_path(t - 60 * US, 22)})[0]
        self.assertEqual(r['reason'], 'NO_FILL')
        self.assertEqual(r['exit_known_us'], t + F.LAT + 60 * US + F.LAG)

    def test_P5_time_known_at_horizon_plus_lag(self):
        t = F.D0 + 3600 * US
        path = [b for b in F.flat_path(t - 60 * US, 400) if not (t + 900 * US < b[0] <= t + 915 * US)]   # last bin before the horizon ends t + 900
        r = run([F.decision_row(0, 'HYPE', 'C', t)], {'HYPE': path})[0]
        self.assertEqual((r['reason'], r['exit_te_us']), ('TIME', t + 900 * US))
        self.assertEqual(r['exit_known_us'], t + 912 * US + F.LAG)      # never the last bin's known time t + 905 s

    def test_case_busy_between_event_and_known_time_free_at_known_time(self):
        coin, case, ts, path = F.template('SOL'); t = ts[0]            # STOP at t + 60 s, known t + 65 s
        rows = [F.decision_row(0, coin, case, t), F.decision_row(1, coin, case, t + 62 * US), F.decision_row(2, coin, case, t + 65 * US)]
        out = {r['decision_id']: r for r in run(rows, {coin: path})}
        self.assertEqual(out['D000']['reason'], 'STOP')
        self.assertEqual((out['D001']['reason'], out['D001']['skip']), ('SKIPPED_CASE', 'BUSY'))
        self.assertNotEqual(out['D002']['reason'], 'SKIPPED_CASE')

    def test_pending_no_fill_holds_the_case(self):
        t = F.D0 + 3600 * US
        rows = [F.decision_row(0, 'HYPE', 'C', t), F.decision_row(1, 'HYPE', 'C', t + 1 * US)]
        out = {r['decision_id']: r for r in run(rows, {'HYPE': F.flat_path(t - 60 * US, 22)})}
        self.assertEqual(out['D000']['reason'], 'NO_FILL')
        self.assertEqual((out['D001']['reason'], out['D001']['skip']), ('SKIPPED_CASE', 'BUSY'))


class F2Audit(unittest.TestCase):
    def test_P2_best_of_case_on_an_opportunity_schedule(self):
        cand = [(60, 1.0), (120, 2.0)]

        def brain(cut):
            seen = [c for c in cand if c[0] <= cut]
            return [] if not seen else [(max(seen, key=lambda c: c[1])[0], 'HYPE', 'C', 1)]
        self.assertEqual(REF.audit_prefix(brain, [120], 1000), [])            # the trap: cuts from the full run's own decisions pass
        diff = REF.audit_prefix(brain, [60, 120], 1000)                         # the opportunity schedule catches it
        self.assertEqual((diff[0][0], diff[0][1]), ('SELECTION_NEEDS_LATER_ROWS', 60))

    def test_empty_full_run_with_a_nonempty_prefix(self):
        def brain(cut):
            return [(50, 'HYPE', 'C', 1)] if cut < 100 else []                 # later data removes an earlier decision
        self.assertTrue(REF.audit_prefix(brain, [50, 100], 1000))

    def test_case_id_change_caused_by_later_data(self):
        def brain(cut):
            return [(50, 'HYPE', 'C1' if cut < 100 else 'C2', 1)]
        self.assertTrue(REF.audit_prefix(brain, [50, 100], 1000))

    def test_more_than_500_cuts_all_run(self):
        def brain(cut):
            return [(700, 'HYPE', 'C', 1)] if cut >= 700 or cut < 600 else []    # the only leak is at cut 650, past any 500 cap
        self.assertTrue(REF.audit_prefix(brain, list(range(1, 701)), 1000))


class Provider(unittest.TestCase):
    """STRATEGY 22 Nov: a brain reading through the provider cannot reach a row known after the cut"""

    def test_later_rows_unreachable(self):
        coin, case, ts, path = F.template('HYPE'); t = ts[0]
        v = REF.CutView(REF.PlantedPriceSource({coin: path}, F.WINDOW, F.SEAL), t, F.LAG)
        p = v.path(coin, t - 60 * US, t + 3600 * US)                             # the brain asks for an hour after its cut
        self.assertTrue(p.te)
        self.assertTrue(all(te + F.LAG <= t for te in p.te))                    # only bins known at or before the cut
        self.assertEqual(v.path(coin, t - F.LAG, t + 60 * US).te, [])           # nothing at all past the cut

    def test_peeking_brain_through_the_provider_passes_honestly(self):
        coin, case, ts, path = F.template('HYPE'); t = ts[0]
        src = REF.PlantedPriceSource({coin: path}, F.WINDOW, F.SEAL)

        def brain(view):                                                         # tries to decide on the high of the next 10 minutes
            p = view.path(coin, t - 60 * US, t + 600 * US)
            return [(t, coin, case, 1)] if p.hi and max(p.hi) >= 100.5 and view.cut_us >= t else []
        cuts = [t + k * 60 * US for k in range(0, 11)]
        diff = REF.audit_with_view(brain, cuts, t + 3600 * US, src, F.LAG)
        self.assertTrue(diff)                                                    # the full view sees the rise, a cut at t does not


class F1Receipt(unittest.TestCase):
    def setUp(self):
        self.w = tempfile.mkdtemp(prefix='rcpt_')
        coin, case, ts, _ = F.template('HYPE')
        self.d = F.write_decisions(os.path.join(self.w, 'a', 'D.parquet'), [F.decision_row(0, coin, case, ts[0])])
        self.d2 = F.write_decisions(os.path.join(self.w, 'b', 'D.parquet'), [F.decision_row(0, coin, case, ts[0], unit=0.6)])
        self.opp = os.path.join(self.w, 'OPP.txt'); open(self.opp, 'w').write('%d\n' % ts[0])

    def test_exact_receipt_passes(self):
        p = os.path.join(self.w, 'A.json'); REF.write_receipt(p, self.d, 'brain', self.opp, 1, [], provider='CUT_VIEW')
        self.assertTrue(REF.check_receipt(p, self.d).startswith('PASSED '))

    def test_receipt_of_other_bytes_refused(self):
        p = os.path.join(self.w, 'A.json'); REF.write_receipt(p, self.d, 'brain', self.opp, 1, [])
        with self.assertRaises(B.Refused) as e:
            REF.check_receipt(p, self.d2)                                       # a changed unit changes the bytes
        self.assertEqual(e.exception.word, 'AUDIT_MISMATCH')

    def test_failed_audit_refused(self):
        p = os.path.join(self.w, 'A.json'); REF.write_receipt(p, self.d, 'brain', self.opp, 1, [('SELECTION_NEEDS_LATER_ROWS', 1, 'x')], provider='CUT_VIEW')
        with self.assertRaises(B.Refused) as e:
            REF.check_receipt(p, self.d)
        self.assertEqual(e.exception.word, 'AUDIT_FAILED')

    def test_receipt_without_the_provider_refused(self):
        p = os.path.join(self.w, 'A.json'); REF.write_receipt(p, self.d, 'external brain', self.opp, 1, [])   # provider NONE
        with self.assertRaises(B.Refused) as e:
            REF.check_receipt(p, self.d)
        self.assertEqual(e.exception.word, 'AUDIT_NO_PROVIDER')

    def test_receipt_names_its_inputs(self):
        p = os.path.join(self.w, 'A.json'); rec = REF.write_receipt(p, self.d, 'brain x', self.opp, 1, [])
        self.assertEqual(json.load(open(p))['brain_cmd'], 'brain x')
        self.assertEqual(rec['decisions_sha16'], REF._file16(self.d))


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    bad = len(r.failures) + len(r.errors)
    print('%s test_referee_rpv2a_v2: %d tests, %d failures, %d errors' % ('PASS' if bad == 0 else 'FAIL', r.testsRun, len(r.failures), len(r.errors)))
    sys.exit(1 if bad else 0)
