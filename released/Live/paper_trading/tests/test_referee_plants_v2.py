"""test_referee_plants_v2.py (Live/paper_trading V2_0, REPLAY, 22 Nov 2026): SCOPE 8 T1 and T2, written before the code.
T1: 8 classes of planted look-ahead x 5 templates = 40 plants, each must be caught (refused with its code, or proven to have no effect).
T2: the 40 legal twins (same rows, honest stamps): none refused, and the referee's trades equal the independent oracle (rf_fixtures_v2.oracle).
Classes: 1 STAMP_AFTER_DECISION, 2 STAMP_BEFORE_ASOF (S1 live path, review probe P1), 3 top k of a period (prefix audit),
4 best of a case (prefix audit), 5 UNIT_AFTER_DECISION, 6 a price inside the latency must not fill, 7 an exit decided on a bin
before that bin is known (S1 price-exit slot, review probe P2), 8 a read outside the caller window.
  python3 -B test_referee_plants_v2.py      (last line: PASS test_referee_plants_v2: n tests ...)"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rf_fixtures_v2 as F  # noqa: E402
import pt_fixtures_v1 as FX  # noqa: E402  the V1_4 planted world (S1 path)

import pt_l0_base as B  # noqa: E402
import pt_l1_decisions_v2 as DEC  # noqa: E402
import pt_l3_rules as RULES  # noqa: E402
import pt_l5_engine as ENG  # noqa: E402
import pt_l5_referee_v2 as REF  # noqa: E402

US = F.US
GRID = dict(targets=(1.0, 1.5, 2.0), stop_u=1.0, windows_min=(15, 30, 45, 60))


def cfg():
    return REF.Config(delay_us=F.DELAY, fill=REF.load_fill(F.FILL_CODE, F.FILL_SHA256), lag_us=F.LAG, hole_us=30 * US, cost_pct=F.COST_PCT, **GRID)


def source(paths):
    return REF.PlantedPriceSource(paths, F.WINDOW, F.SEAL)


def load(rows, work):
    return DEC.load_decisions(F.write_decisions(os.path.join(work, 'D.parquet'), rows), F.WINDOW, F.SEAL)


def honest(name, i0=0):
    coin, case, ts, path = F.template(name)
    return [F.decision_row(i0 + k, coin, case, t) for k, t in enumerate(ts)], {coin: path}


class T1Plants(unittest.TestCase):
    def setUp(self):
        self.w = tempfile.mkdtemp(prefix='rf_')

    def refused_codes(self, rows):
        ok, bad = load(rows, self.w)
        return {d: c for d, c, _ in bad}, ok

    def test_class1_stamp_after_decision(self):
        for n in F.TEMPLATES:
            rows, _ = honest(n)
            rows[0]['known_at_us'] = str(int(rows[0]['decision_us']) + 1)            # one microsecond after the decision
            codes, _ = self.refused_codes(rows)
            self.assertEqual(codes.get(rows[0]['decision_id']), 'STAMP_AFTER_DECISION', n)

    def test_class5_unit_after_decision(self):
        for n in F.TEMPLATES:
            rows, _ = honest(n)
            rows[0]['unit_known_at_us'] = str(int(rows[0]['decision_us']) + 60 * US)
            codes, _ = self.refused_codes(rows)
            self.assertEqual(codes.get(rows[0]['decision_id']), 'UNIT_AFTER_DECISION', n)

    def test_class3_and_4_declared_selection_end(self):
        for n in F.TEMPLATES:
            rows, _ = honest(n)
            rows[0]['selection_end_us'] = str(int(rows[0]['decision_us']) + 30 * 86400 * US)   # "top k of the month"
            codes, _ = self.refused_codes(rows)
            self.assertEqual(codes.get(rows[0]['decision_id']), 'SELECTION_AFTER_DECISION', n)

    def _candidates(self, n):
        """per template: 4 candidate moments of its case with scores; later ones score higher (the trap of picking by later rows)"""
        coin, case, ts, _ = F.template(n)
        t = ts[0]
        return [(t + k * 120 * US, coin, case, 10.0 + k) for k in range(4)]

    def test_class3_top_k_of_period_caught_by_audit(self):
        for n in F.TEMPLATES:
            cand = self._candidates(n)

            def brain(cut, cand=cand):                    # top 2 by score over the whole period, as seen with data up to cut
                seen = [c for c in cand if c[0] <= cut]
                top = sorted(seen, key=lambda c: -c[3])[:2]
                return sorted((c[0], c[1], c[2], 'long') for c in top)
            diff = REF.audit_prefix(brain, [c[0] for c in cand], full_cut=cand[-1][0] + 86400 * US)
            self.assertTrue(diff, n)
            self.assertEqual(diff[0][0], 'SELECTION_NEEDS_LATER_ROWS', n)

    def test_class4_best_of_case_caught_by_audit(self):
        for n in F.TEMPLATES:
            cand = self._candidates(n)

            def brain(cut, cand=cand):                    # the best signal of the case, as seen with data up to cut
                seen = [c for c in cand if c[0] <= cut]
                best = max(seen, key=lambda c: c[3]) if seen else None
                return [] if best is None else [(best[0], best[1], best[2], 'long')]
            diff = REF.audit_prefix(brain, [c[0] for c in cand], full_cut=cand[-1][0] + 86400 * US)
            self.assertTrue(diff, n)
            self.assertEqual(diff[0][0], 'SELECTION_NEEDS_LATER_ROWS', n)

    def test_class6_price_inside_latency_never_fills(self):
        for n in F.TEMPLATES:
            rows, paths = honest(n)
            coin = rows[0]['coin']; t = int(rows[0]['decision_us'])
            base = REF.Referee(cfg()).run(load(rows, self.w)[0], source(paths))
            planted = [(te, (1000.0 if t < te <= t + F.LAT else px), (1000.0 if t < te <= t + F.LAT else hi), lo) for te, px, hi, lo in paths[coin]]
            got = REF.Referee(cfg()).run(load(rows, self.w)[0], source({coin: planted}))
            self.assertEqual(base, got, n)
            for r in got:
                if r['fill_te_us'] is not None:
                    self.assertGreater(r['fill_te_us'], int(r['decision_us']) + F.LAT, n)

    def test_class8_outside_window(self):
        for k, n in enumerate(F.TEMPLATES):
            rows, _ = honest(n)
            late = B.day_start_us(F.SEAL) + (k + 1) * 3600 * US                       # April 2026
            rows[0]['decision_us'] = rows[0]['known_at_us'] = rows[0]['unit_known_at_us'] = rows[0]['selection_end_us'] = str(late)
            codes, _ = self.refused_codes(rows)
            self.assertEqual(codes.get(rows[0]['decision_id']), 'DAY_OUTSIDE_WINDOW', n)
        with self.assertRaises(B.Refused) as e:
            REF.PlantedPriceSource({}, (20250901, F.SEAL), F.SEAL)                   # a window that reaches the seal day
        self.assertEqual(e.exception.word, 'OUTSIDE_WINDOW')

    def test_class8_support_outside_window_not_opened(self):
        coin, case, ts, path = F.template('MIDNIGHT')
        src = REF.PlantedPriceSource({coin: path}, (20250901, F.DAY), F.SEAL)          # the window ends on the decision's day
        out = REF.Referee(cfg()).run(load([F.decision_row(0, coin, case, ts[0])], self.w)[0], src)
        self.assertNotIn(F.DAY + 1, src.opened_days)
        self.assertTrue(all(r['reason'] in ('SUPPORT_UNAVAILABLE', 'TARGET', 'STOP') for r in out))
        self.assertTrue(any(r['reason'] == 'SUPPORT_UNAVAILABLE' for r in out))

    # S1 live path: classes 2 and 7
    def _s1_run(self, path, exits, lag):
        st, reg, src = FX.planted_world(tempfile.mkdtemp(prefix='s1_', dir=self.w), strategies_tsv=(
            'strategy_id\tstrategy_type\tmetric\tcoins\tcross\tthreshold\tside\texits\tsize_usd\tfee_bps\tslippage_bps\n'
            'S_L\tPLANT.threshold_cross\tPLANT.M\tAAA\tup\t10\tlong\t%s\t1000\t5\t0\n' % exits), obs=FX.planted_obs(path=path), lag_us=lag)
        return ENG.Engine(st, reg, src).run()

    def test_class2_stamp_before_asof_s1(self):
        plants = [[(10, 10, 5.0), (60, 20, 12.0)], [(10, 10, 5.0), (300, 200, 12.0)], [(100, 100, 5.0), (101, 100, 12.0)],
                  [(5, 5, 5.0), (9000, 50, 12.0)], [(10, 10, 5.0), (20, 19, 12.0)]]
        for p in plants:
            e = self._s1_run(p, 'time_limit:hold_s=30', 2 * US)
            self.assertEqual([d for d in e.decisions if d.action == 'entry'], [], p)
            self.assertEqual(e.stamp_refused, 1, p)

    def test_class7_price_exit_clock_s1(self):
        class ProbeExit(RULES.ExitRule):
            name = 'probe'

            def on_bin(self, b, entry_fill):
                return 'probe'
        RULES.EXITS['probe'] = ProbeExit
        try:
            for lag in (2 * US, 3 * US, 4 * US, 5 * US, 9 * US):
                e = self._s1_run([(10, 10, 5.0), (20, 20, 12.0)], 'probe;time_limit:hold_s=600', lag)
                xd = [d for d in e.decisions if d.action == 'exit']; xf = [f for f in e.fills if f.action == 'exit']
                self.assertTrue(xd and xf, lag)
                deciding = [b for b in e.src.bins(['AAA']) if b.known_us == xd[0].t_us]
                self.assertTrue(deciding, 'exit decision is not at a bin known time (lag %d)' % lag)
                self.assertGreater(xf[0].te_us, xd[0].t_us, lag)
        finally:
            del RULES.EXITS['probe']


class T2Twins(unittest.TestCase):
    def test_twins_not_refused_and_equal_oracle(self):
        w = tempfile.mkdtemp(prefix='rf_')
        n_checked = 0
        for n in F.TEMPLATES:
            rows, paths = honest(n)
            ok, bad = load(rows, w)
            self.assertEqual(bad, [], n)
            got = REF.Referee(cfg()).run(ok, source(paths))
            coin = rows[0]['coin']
            for r in got:
                if r['reason'] == 'SKIPPED_CASE':
                    continue
                exp = F.oracle(paths[coin], int(r['decision_us']), 1, 0.5, r['target_u'], 1.0, r['window_min'] * 60 * US, F.COST_PCT[coin])
                self.assertEqual((r['reason'], r['fill_te_us'], r['exit_te_us']), exp[:3], (n, r))
                if exp[3] is None:
                    self.assertIsNone(r['net_units'])
                else:
                    self.assertAlmostEqual(r['net_units'], exp[3], places=12)
                n_checked += 1
        self.assertGreater(n_checked, 50)

    def test_twin_brains_pass_audit(self):
        for n in F.TEMPLATES:
            coin, case, ts, _ = F.template(n)
            cand = [(ts[0] + k * 120 * US, coin, case, 10.0 + k) for k in range(4)]

            def brain(cut, cand=cand):                    # every candidate whose own score passes a fixed bar: prefix-invariant
                return sorted((c[0], c[1], c[2], 'long') for c in cand if c[0] <= cut and c[3] >= 11.0)
            self.assertEqual(REF.audit_prefix(brain, [c[0] for c in cand], full_cut=cand[-1][0] + 86400 * US), [], n)

    def test_twin_s1_stamps_kept(self):
        st, reg, src = FX.planted_world(tempfile.mkdtemp(prefix='s1t_'))
        e = ENG.Engine(st, reg, src).run()
        self.assertEqual(e.stamp_refused, 0)
        self.assertGreater(len(e.decisions), 0)


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    bad = len(r.failures) + len(r.errors)
    print('%s test_referee_plants_v2: %d tests, %d failures, %d errors' % ('PASS' if bad == 0 else 'FAIL', r.testsRun, len(r.failures), len(r.errors)))
    sys.exit(1 if bad else 0)
