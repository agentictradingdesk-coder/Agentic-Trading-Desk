"""EDGE2 6.19 tests FIRST for code/pct_day.py make_day(root, D, ...): the production command of a day = PART PCT of D (every ruled
X1.<G> part present on D; PCT24 when B rules and a BASE part are given), then BAND.<PART> for every part graded from it. Same bytes as
calling the two makers by hand; a part with no % rule (FLOWX today) is NOT_BUILT, named; a ruled group with no part on D is named and
skipped; a second run SKIPs built parts (a built part is never written again) unless rebuild=True; purpose 'build' fixed in code.
Planted days from test_pct_maker_v1 (seconds). Run: LAB3_DIR=<team/LAB3/code> PYTHONPATH=/tmp/pa_vm python3 -B test_pct_day_v1.py"""
import os, sys, tempfile, unittest
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import test_pct_maker_v1 as TP  # noqa: E402
import test_band_maker_v1 as TB_  # noqa: E402  (NONEV, BM)
from lab3 import write as W, days as DY  # noqa: E402
PD = TP.load(os.environ.get('PD') or os.path.join(HERE, '..', 'code', 'pct_day.py'), 'pct_day')


def files(root, D):
    out = {}
    d = os.path.join(root, 'day=%s' % D)
    for dp, dn, fn in os.walk(d):
        if '.tmp_' in dp or '.aside_' in dp:
            continue
        for f in fn:
            if f.endswith('.lz4') or f == 'REASONS.txt':
                out[os.path.relpath(os.path.join(dp, f), d)] = open(os.path.join(dp, f), 'rb').read()
    return out


def plant_other(root, D):                       # a part with no % rule on D (as FLOWX today)
    code = 'X1.OTHER.S01'
    rows = TP.rows_of([(m * 60, float(m)) for m in range(0, 1440, 7)], D)
    W.write_part(root, D, 'X1.OTHER', {code: {'step': 60, 'kind': 'NUMBER', 'rows': {c: rows for c in TP.COINS}}}, TP.COINS,
                 catalog={code: {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'}})


class Rules2(TP.Rules):
    """two ruled groups: TEST (planted by TP.plant) and TWO (planted by plant_two)"""
    def __init__(self):
        super().__init__()
        self.rule = dict(self.rule); self.rule[('TWO', 'S01')] = dict(self.rule[(TP.G, 'S02')])
        self.step = dict(self.step); self.step[('X1.TWO', 'S01')] = 60 * TP.US


def plant_two(root, days):
    code = 'X1.TWO.S01'; cat = {code: {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'}}
    for i, day in enumerate(days):
        sp_ = TP.spec_day(day, 500 + i)
        W.write_part(root, day, 'X1.TWO', {code: {'step': 60, 'kind': 'NUMBER', 'rows': {c: TP.rows_of(sp_[('S02', c)], day) for c in TP.COINS}}},
                     TP.COINS, catalog=cat)


class E(unittest.TestCase):                                         # LAB1 09:28:23Z item 1 (testing-strategy: idempotency, a group arriving late)
    def test_wanted_group_missing_is_partial_nothing_written(self):
        root, _ = TP.plant(TP.DAYS)
        res = PD.make_day(root, TP.D, rules=Rules2(), none_values=TB_.NONEV, reason_grades={})   # default: every ruled group wanted
        self.assertEqual(res['rc'], 3); self.assertTrue(res['pct'].startswith('PARTIAL') and 'X1.TWO' in res['pct'], res['pct'])
        d = os.path.join(root, 'day=%s' % TP.D)
        self.assertFalse(DY.is_part(d, 'PCT')); self.assertFalse(DY.is_part(d, 'BAND.' + TP.P))

    def test_late_group_rebuilds_then_skips(self):
        root, _ = TP.plant(TP.DAYS); nv = dict(TB_.NONEV); nv[('X1.TWO.S01', '')] = None
        r1 = PD.make_day(root, TP.D, rules=Rules2(), none_values=nv, reason_grades={}, expect=[TP.G])
        self.assertEqual((r1['rc'], r1['pct']), (0, 'WROTE'))
        plant_two(root, TP.DAYS)                                        # the second group arrives after PCT was built
        r2 = PD.make_day(root, TP.D, rules=Rules2(), none_values=nv, reason_grades={})
        self.assertEqual((r2['rc'], r2['pct']), (0, 'WROTE'))           # built PCT lacked X1.TWO: rebuilt, the old one aside
        self.assertEqual(r2['band']['X1.TWO'], 'WROTE'); self.assertEqual(r2['band'][TP.P], 'WROTE')   # a band of the old PCT is redone
        d = os.path.join(root, 'day=%s' % TP.D)
        self.assertTrue(any(x.startswith('PCT.aside_') for x in os.listdir(d)))
        r3 = PD.make_day(root, TP.D, rules=Rules2(), none_values=nv, reason_grades={})
        self.assertEqual((r3['rc'], r3['pct']), (0, 'SKIP built'))
        self.assertEqual(r3['band'], {TP.P: 'SKIP built', 'X1.TWO': 'SKIP built'})

    def test_pct24_wanted_without_base_is_partial(self):
        root, _ = TP.plant(TP.DAYS)
        res = PD.make_day(root, TP.D, rules=TP.Rules(), none_values=TB_.NONEV, reason_grades={}, expect=[TP.G], expect_pct24=True)
        self.assertEqual(res['rc'], 3); self.assertIn('PCT24', res['pct'])


class D1(unittest.TestCase):
    def test_same_bytes_as_the_makers_by_hand(self):
        rules = TP.Rules()
        a, _ = TP.plant(TP.DAYS); b, _ = TP.plant(TP.DAYS)
        res = PD.make_day(a, TP.D, rules=rules, none_values=TB_.NONEV, reason_grades={})
        TP.PM.make_pct_day(b, TP.D, {TP.G: rules}); TB_.BM.make_band_day(b, TP.D, TP.P, TB_.NONEV, {}, ruled={TP.G})
        fa, fb = files(a, TP.D), files(b, TP.D)
        self.assertTrue(any(k.startswith('PCT/') for k in fa) and any(k.startswith('BAND.' + TP.P + '/') for k in fa), sorted(fa))
        self.assertEqual(sorted(fa), sorted(fb))
        for k in fa:
            self.assertEqual(fa[k], fb[k], k)
        self.assertEqual(res['pct'], 'WROTE'); self.assertEqual(res['band'][TP.P], 'WROTE')

    def test_unruled_part_not_built_named(self):
        rules = TP.Rules(); root, _ = TP.plant(TP.DAYS); plant_other(root, TP.D)
        res = PD.make_day(root, TP.D, rules=rules, none_values=TB_.NONEV, reason_grades={})
        self.assertTrue(res['band']['X1.OTHER'].startswith('NOT_BUILT'))
        self.assertFalse(DY.is_part(os.path.join(root, 'day=%s' % TP.D), 'BAND.X1.OTHER'))

    def test_ruled_group_without_part_named(self):
        rules = TP.Rules(); root, _ = TP.plant(TP.DAYS[:-1])           # no part on D
        res = PD.make_day(root, TP.D, rules=rules, none_values=TB_.NONEV, reason_grades={})
        self.assertEqual(res['pct'], 'NOT_BUILT no ruled X1 part on %s' % TP.D)
        self.assertFalse(DY.is_part(os.path.join(root, 'day=%s' % TP.D), 'PCT'))

    def test_second_run_skips_unless_rebuild(self):
        rules = TP.Rules(); root, _ = TP.plant(TP.DAYS)
        PD.make_day(root, TP.D, rules=rules, none_values=TB_.NONEV, reason_grades={})
        res = PD.make_day(root, TP.D, rules=rules, none_values=TB_.NONEV, reason_grades={})
        self.assertEqual(res['pct'], 'SKIP built'); self.assertEqual(res['band'][TP.P], 'SKIP built')
        res = PD.make_day(root, TP.D, rules=rules, none_values=TB_.NONEV, reason_grades={}, rebuild=True)
        self.assertEqual(res['pct'], 'WROTE'); self.assertEqual(res['band'][TP.P], 'WROTE')
        asides = [x for x in os.listdir(os.path.join(root, 'day=%s' % TP.D)) if '.aside_' in x]
        self.assertTrue(any(x.startswith('PCT.aside_') for x in asides), asides)

    def test_purpose_fixed(self):
        self.assertEqual(PD.PURPOSE, 'build')
        import inspect
        self.assertNotIn('purpose', inspect.signature(PD.make_day).parameters)


if __name__ == '__main__':
    unittest.main(verbosity=2)
