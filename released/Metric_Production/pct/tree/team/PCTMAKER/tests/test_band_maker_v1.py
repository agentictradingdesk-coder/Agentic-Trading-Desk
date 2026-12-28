"""EDGE2 6.19 tests FIRST for band_maker.py (T5, T6, T7, T12 of PLAN_6_19_V1): BAND.<PART> of D = lab3/bands.py Bands.p_window (the
rule imported) on the part's values and reason texts with PCT of D's rows, coin by coin; written through lab3_tb and read back; refused
without PCT; a producer with no band rule is NOT BUILT, named (ARCH 14.13 S6: FLOWX); a 5 s part's band has 17,280 steps and every 12th
equals the 60 s band of the same values (LAB4 item 2). Planted days from test_pct_maker_v1.
Run: PYTHONPATH=/tmp/pa_vm python3 -m unittest test_band_maker_v1"""
import os, struct, sys, tempfile, unittest
from decimal import Decimal
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import test_pct_maker_v1 as TP  # noqa: E402  (paths, planted days, TB, PM)
from lab3 import write as W, days as DY  # noqa: E402
os.environ.setdefault('LAB3_PCT_CODE', os.path.join(TP.TEAM, 'LAB3', 'code', 'lab'))
from lab3 import bands as LB  # noqa: E402
BM = TP.load(os.environ.get('BM') or os.path.join(HERE, '..', 'code', 'band_maker.py'), 'band_maker')

NONEV = {('X1.TEST.S01', ''): Decimal('1.25e-05'), ('X1.TEST.S02', ''): None}


class T5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = TP.Rules()
        cls.root, cls.specs = TP.plant(TP.DAYS)
        TP.PM.make_pct_day(cls.root, TP.D, {TP.G: cls.rules})

    def test_T5_p_equals_bands(self):
        BM.make_band_day(self.root, TP.D, TP.P, NONEV, {}, ruled={TP.G})
        rd = DY.Days(self.root, 'build')
        tab = BM.TableRows(TP.TB.read_table(rd, 'PCTX', TP.D))
        B = LB.Bands(table=tab, none_values=NONEV, reason_grades={})
        for name in ('S01', 'S02'):
            code = '%s.%s' % (TP.P, name)
            got = TP.TB.read_band(rd, code, [TP.D], TP.COINS)[0]
            v = rd.read(code, 'v', [TP.D], TP.COINS)[0]; e = rd.read(code, 'e', [TP.D], TP.COINS)[0]; rs = rd.reasons(code, TP.D)
            for ci, coin in enumerate(TP.COINS):
                why = [rs[int(x)] if 0 < int(x) < len(rs) else '' for x in e[ci]]
                want, w = B.p_window(code, coin, TP.D, [None if np.isnan(x) else float(x) for x in v[ci]], why)
                self.assertEqual(got[ci].tolist(), want, (code, coin))
            self.assertIn(rd.index(TP.D, 'BAND.' + TP.P)['bands'][code]['window'], (14, 30))
        p = TP.TB.read_band(rd, '%s.S01' % TP.P, [TP.D], TP.COINS)
        self.assertTrue((p[p != LB.NO_BAND] != 0).any()); self.assertTrue((np.abs(p[p != LB.NO_BAND]) <= 24).all())
        self.assertTrue((p == 0).any())                                         # the none value 1.25e-05 graded 0

    def test_T5c_reason_grades(self):                                       # an empty row's reason text reaches its grade
        root, _ = TP.plant(TP.DAYS); TP.PM.make_pct_day(root, TP.D, {TP.G: self.rules})
        code = '%s.S02' % TP.P
        BM.make_band_day(root, TP.D, TP.P, NONEV, {(code, 'NO_HISTORY'): 7}, ruled={TP.G})
        rd = DY.Days(root, 'build')
        p = TP.TB.read_band(rd, code, [TP.D], TP.COINS)[0]; v = rd.read(code, 'v', [TP.D], TP.COINS)[0]
        e = rd.read(code, 'e', [TP.D], TP.COINS)[0]; rs = rd.reasons(code, TP.D)
        hit = np.isnan(v) & np.array([[0 < int(x) < len(rs) and rs[int(x)] == 'NO_HISTORY' for x in row] for row in e])
        self.assertGreater(int(hit.sum()), 0)
        self.assertTrue((p[hit] == 7).all())

    def test_T5e_stale_reason_graded_as_the_grid(self):              # D's empty rows STALE: lab3 keeps 'NO_HISTORY;STALE', graded 'NO_HISTORY'
        root = tempfile.mkdtemp(prefix='bm_stale_')
        cat = {'%s.%s' % (TP.P, n): {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'} for n in ('S01', 'S02')}
        for i, day in enumerate(TP.DAYS):
            sp_ = TP.spec_day(day, i); codes = {}
            for n in ('S01', 'S02'):
                rows = {c: TP.rows_of(sp_[(n, c)], day) for c in TP.COINS}
                if day == TP.D:
                    for r in rows.values():
                        r['stale'] = [1 if er is not None else 0 for er in r['empty_reason']]
                codes['%s.%s' % (TP.P, n)] = {'step': 60, 'kind': 'NUMBER', 'rows': rows}
            W.write_part(root, day, TP.P, codes, TP.COINS, catalog=cat)
        TP.PM.make_pct_day(root, TP.D, {TP.G: self.rules})
        code = '%s.S02' % TP.P
        BM.make_band_day(root, TP.D, TP.P, NONEV, {(code, 'NO_HISTORY'): 7}, ruled={TP.G})
        rd = DY.Days(root, 'build')
        p = TP.TB.read_band(rd, code, [TP.D], TP.COINS)[0]; v = rd.read(code, 'v', [TP.D], TP.COINS)[0]
        e = rd.read(code, 'e', [TP.D], TP.COINS)[0]; rs = rd.reasons(code, TP.D)
        hit = np.isnan(v) & np.array([[0 < int(x) < len(rs) and rs[int(x)] == 'NO_HISTORY;STALE' for x in row] for row in e])
        self.assertGreater(int(hit.sum()), 0)
        self.assertTrue((p[hit] == 7).all())

    def test_T6_refused_without_pct(self):
        root, _ = TP.plant(TP.DAYS[-2:])
        with self.assertRaises(DY.NotBuilt):
            BM.make_band_day(root, TP.D, TP.P, NONEV, {}, ruled={TP.G})

    def test_T7_no_rule_not_built_named(self):
        with self.assertRaises(DY.NotBuilt) as cm:
            BM.make_band_day(self.root, TP.D, TP.P, NONEV, {}, ruled={'BOOKX'})
        self.assertIn('no band rule', str(cm.exception))
        self.assertIn(TP.P, str(cm.exception))


class T5d(unittest.TestCase):
    def test_T5d_reasons_graded_as_the_reader(self):              # the grid grades reader._grade_reason(text), never the raw text
        from lab3 import reader as RDR
        rs = ['', 'NO_HISTORY;STALE', 'STALE', RDR.A.NO_ROW, 'NOT_BUILT', 'NO_TRADES']
        e = np.array([0, 1, 2, 3, 4, 5, 9, 1], np.uint8)
        got = BM.cell_reasons(rs, e)
        self.assertEqual(got, ['', 'NO_HISTORY', '', '', '', 'NO_TRADES', '', 'NO_HISTORY'])
        self.assertEqual(got, [RDR._grade_reason(rs[int(x)]) if 0 < int(x) < len(rs) else '' for x in e])


class T12(unittest.TestCase):
    def test_T12_5s_band_every_12th_is_60s(self):
        rules = TP.Rules()
        root, specs = TP.plant(TP.DAYS)
        TP.PM.make_pct_day(root, TP.D, {TP.G: rules})
        code = '%s.S01' % TP.P
        p5 = 'X1.TEST5'
        rows = {c: TP.rows_of(specs[TP.D][('S01', c)], TP.D) for c in TP.COINS}
        W.write_part(root, TP.D, p5, {code + '5': {'step': 5, 'kind': 'NUMBER', 'rows': rows}}, TP.COINS,
                     catalog={code + '5': {'kind': 'CLOCK', 'clock': 5, 'exact_k': False, 'scope': 'coin'}})
        NV = dict(NONEV); NV[(code + '5', '')] = NONEV[(code, '')]
        BM.make_band_day(root, TP.D, p5, NV, {}, ruled={TP.G, 'TEST5'}, table_metric={code + '5': code})
        BM.make_band_day(root, TP.D, TP.P, NV, {}, ruled={TP.G})
        rd = DY.Days(root, 'build')
        b5 = TP.TB.read_band(rd, code + '5', [TP.D], TP.COINS)[0]; b60 = TP.TB.read_band(rd, code, [TP.D], TP.COINS)[0]
        self.assertEqual(b5.shape, (2, 17280))
        self.assertTrue((b5[:, ::12] == b60).all())


if __name__ == '__main__':
    unittest.main()
