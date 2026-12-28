"""EDGE2 6.19 tests FIRST for the B groups (PCT24): pct_maker.pct24_rows on part BASE = levels_bin_v4.rows_for (EDGE1's year
builder, imported) on the source rows; make_pct_day writes table PCT24 beside PCTX. Planted group C13 (S01 none 0, S02 no none),
2 coins, 31 days. Run: PYTHONPATH=/tmp/pa_vm python3 -m unittest test_pct24_b_v1"""
import os, struct, sys, tempfile, unittest
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import test_pct_maker_v1 as TP  # noqa: E402
import levels_bin_v4 as L4  # noqa: E402
from lab3 import write as W, days as DY  # noqa: E402
PB = 'C13'


class RulesB:
    """the prod_FIFTHS_v11 Rules interface rows_for reads, on two planted names (its parsing is EDGE1's and KILL's tests)"""
    step = {}
    fires = set()
    lst = {(PB, 'S01'): {'fifths': 'YES'}, (PB, 'S02'): {'fifths': 'YES'}}     # Rules.lst: the names it grades

    def classify_for(self, P, name, who):
        mc = '50'
        return 'F01', dict(written='yes', fifth='yes', min_count=mc, min_count_market=mc, min_count_fires=mc), \
            (Decimal('0') if name == 'S01' else None)


def plant_b(days, change=None):
    root = tempfile.mkdtemp(prefix='pb_'); specs = {}
    cat = {'%s.%s' % (PB, n): {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'} for n in ('S01', 'S02')}
    for i, day in enumerate(days):
        sp_ = TP.spec_day(day, (5000 if change and day in change else 500) + i); specs[day] = sp_
        codes = {'%s.%s' % (PB, n): {'step': 60, 'kind': 'NUMBER', 'rows': {c: TP.rows_of(sp_[(n, c)], day) for c in TP.COINS}} for n in ('S01', 'S02')}
        W.write_part(root, day, 'BASE', codes, TP.COINS, catalog=cat)
    return root, specs


def oracle(specs, Dd, rules):
    summ = {str(d): dict(day=str(d), producer=PB, edition='l0bin', rows=TP.V2B.summarize_fast(TP.table_of(s, d), PB, rules, str(d)))
            for d, s in specs.items()}
    sums = {str(TP.shift(Dd, -j)): summ[str(TP.shift(Dd, -j))] for j in range(1, 31) if str(TP.shift(Dd, -j)) in summ}
    return L4.rows_for(PB, str(Dd), summ[str(Dd)], sums, rules, [14, 30])


class RulesB2(RulesB):
    """the B rules grade S01 and the dotted name X.S02 of C13 (prod_FIFTHS_v11 Rules.lst: (producer, name) -> fifths YES); S09 is not graded"""
    lst = {(PB, 'S01'): {'fifths': 'YES'}, (PB, 'X.S02'): {'fifths': 'YES'}, (PB, 'S09'): {'fifths': 'NO'}}


def plant_b2(days):                              # LAB1 10:14:20Z (b): BASE holds C13.S01, C13.X.S02 (name with a dot), C13.S09 (not graded)
    root = tempfile.mkdtemp(prefix='pb2_'); specs = {}
    names = {'S01': 'S01', 'X.S02': 'S02', 'S09': 'S01'}
    cat = {'%s.%s' % (PB, n): {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'} for n in names}
    for i, day in enumerate(days):
        sp_ = TP.spec_day(day, 700 + i); sp9 = TP.spec_day(day, 900 + i)
        specs[day] = {(n, c): sp_[(names[n], c)] for n in ('S01', 'X.S02') for c in TP.COINS}
        codes = {'%s.%s' % (PB, n): {'step': 60, 'kind': 'NUMBER', 'rows': {c: TP.rows_of((sp9 if n == 'S09' else sp_)[(names[n], c)], day)
                 for c in TP.COINS}} for n in names}
        W.write_part(root, day, 'BASE', codes, TP.COINS, catalog=cat)
    return root, specs


class B(unittest.TestCase):
    def test_only_graded_names_whole_name(self):                    # LAB1 10:14:20Z (b): the B rules' names only; name = code less 'C13.'
        rules = RulesB2(); root, specs = plant_b2(TP.DAYS)
        got = TP.PM.pct24_rows(DY.Days(root, TP.PM.PURPOSE), PB, TP.D, rules)
        want = oracle(specs, TP.D, rules)
        self.assertTrue(any(r['metric'].endswith('X.S02') or r.get('name') == 'X.S02' for r in want), sorted({r['metric'] for r in want})[:4])
        self.assertEqual(TP.canon(got), TP.canon(want))

    def test_rows_equal_year_builder(self):
        rules = RulesB(); root, specs = plant_b(TP.DAYS)
        got = TP.PM.pct24_rows(DY.Days(root, TP.PM.PURPOSE), PB, TP.D, rules)
        want = oracle(specs, TP.D, rules)
        self.assertGreater(len(want), 0); self.assertTrue(any(r['code'] == 'CUTS' for r in want))
        self.assertEqual(TP.canon(got), TP.canon(want))

    def test_written_beside_pctx(self):
        rules = RulesB(); root, _ = plant_b(TP.DAYS)
        ix = TP.PM.make_pct_day(root, TP.D, {}, b_rules=rules, b_prods=[PB])
        self.assertEqual(sorted(ix['tables']), ['PCT24', 'PCTX'])
        t = TP.TB.read_table(DY.Days(root, 'build'), 'PCT24', TP.D)
        self.assertEqual(TP.canon(t.to_pylist()), TP.canon(sorted(TP.PM.lean(TP.PM.pct24_rows(DY.Days(root, 'build'), PB, TP.D, rules)),   # LAB3: the table holds lean rows (LAB1 lean spec)
                         key=lambda r: (r['metric'], r['owner'], r['window'], TP.PM._lx().SIDE_ORDER[r['side']]))))
        self.assertIn('%d/BASE' % TP.shift(TP.D, -30), ix['inputs'])

    def test_no_lookahead(self):
        rules = RulesB(); r0, _ = plant_b(TP.DAYS); r1, _ = plant_b(TP.DAYS, change={TP.D})
        self.assertEqual(TP.canon(TP.PM.pct24_rows(DY.Days(r0, 'build'), PB, TP.D, rules)),
                         TP.canon(TP.PM.pct24_rows(DY.Days(r1, 'build'), PB, TP.D, rules)))


class R(unittest.TestCase):                                         # edition 4 (LAB1 11:00:49Z): one name at a time, its days read once
    def test_range_rows_equal_edition2_each_day(self):
        rules = RulesB2(); root, _ = plant_b2(TP.DAYS); rd = DY.Days(root, TP.PM.PURPOSE)
        days = [TP.shift(TP.D, -2), TP.shift(TP.D, -1), TP.D]
        rng = TP.PM.pct24_range(rd, PB, days, rules)
        self.assertEqual(sorted(rng), days)
        for D in days:
            rows, used = rng[D]; u2 = []
            self.assertEqual(TP.canon(rows), TP.canon(TP.PM.pct24_rows(rd, PB, D, rules, used=u2)))
            self.assertEqual(sorted(set(used)), sorted(set(u2)))

    def test_range_reads_each_name_day_once(self):
        rules = RulesB2(); root, _ = plant_b2(TP.DAYS); rd = DY.Days(root, TP.PM.PURPOSE)
        seen = []; real = TP.PM.summary
        def count(rd_, G, d, rules_, base=False, names=None):
            seen.append((G, int(d), tuple(names or ()))); return real(rd_, G, d, rules_, base=base, names=names)
        TP.PM.summary = count
        try:
            TP.PM.pct24_range(rd, PB, [TP.shift(TP.D, -2), TP.shift(TP.D, -1), TP.D], rules)
        finally:
            TP.PM.summary = real
        self.assertEqual(len(seen), len(set(seen)))                                        # no name-day twice
        self.assertEqual({n for _, _, (n,) in seen}, {'S01', 'X.S02'})                      # graded names only

    def test_windows_named(self):
        rules = RulesB2(); root, _ = plant_b2(TP.DAYS); rd = DY.Days(root, TP.PM.PURPOSE)
        rng = TP.PM.pct24_range(rd, PB, [TP.D], rules, windows=(30,))
        self.assertEqual(TP.canon(rng[TP.D][0]), TP.canon(TP.PM.pct24_rows(rd, PB, TP.D, rules, windows=(30,))))
        self.assertEqual({r['window'] for r in rng[TP.D][0]}, {30})

    def test_make_pct_day_takes_the_range_rows(self):
        rules = RulesB2(); root, _ = plant_b2(TP.DAYS); rd = DY.Days(root, TP.PM.PURPOSE)
        rows, used = TP.PM.pct24_range(rd, PB, [TP.D], rules)[TP.D]
        ix = TP.PM.make_pct_day(root, TP.D, {}, b_rules=rules, b_prods=[PB], b_pre={PB: (rows, used)})
        t = TP.TB.read_table(DY.Days(root, 'build'), 'PCT24', TP.D)
        self.assertEqual(t.num_rows, len(rows)); self.assertIn('%d/BASE' % TP.shift(TP.D, -1), ix['inputs'])


class L(unittest.TestCase):                                         # EDGE2 6.19 (J20260752..755): lean keeps what every reader grades by
    def test_lean_keeps_the_cuts_bands_read(self):
        from lab3 import bands as LB
        cuts = {c: float(i + 1) for i, c in enumerate(('c_0_1', 'c_1', 'c_5', 'c_10', 'c_15', 'c_20', 'c_25', 'c_30', 'c_35', 'c_40', 'c_45',
                'c_50', 'c_55', 'c_60', 'c_65', 'c_70', 'c_75', 'c_80', 'c_85', 'c_90', 'c_95', 'c_99', 'c_99_9'))}
        base = dict(metric='M.S01', owner='BTC', window=14, empty=0, n=1000, f1=1.0, f2=2.0, f3=3.0, f4=4.0, n_none=0, n_empty=0, min_count=50)
        src = [dict(base, side='pooled', code='CUTS', **cuts), dict(base, side='minus', code='UNSIGNED', **cuts),
               dict(base, side='plus', code='UNSIGNED', **cuts)]
        ln = TP.PM.lean(src)
        self.assertTrue(all('f1' not in r and 'min_count' not in r for r in ln))
        vals = [None, 0.0, 0.5, 3.0, 11.0, 999.0, -0.5, -3.0, -11.0, -999.0]
        self.assertEqual(LB.grade_cells('M.S01', vals, [''] * len(vals), ln, None, {}),
                         LB.grade_cells('M.S01', vals, [''] * len(vals), src, None, {}))     # BAND unchanged by lean, for UNSIGNED too


class S(unittest.TestCase):                                         # edition 5 (LAB3 12:13:29Z: J27670 all producers in one process
    def test_stage_by_producer_gives_the_same_part(self):          #   hit 3800 MB): PCT24 by producer, its rows (cuts) staged, PCT written whole
        rules = RulesB2(); days = [TP.shift(TP.D, -1), TP.D]
        r1, _ = plant_b2(TP.DAYS); r2, _ = plant_b2(TP.DAYS); stage = tempfile.mkdtemp(prefix='st_')
        TP.PM.stage_group(DY.Days(r1, TP.PM.PURPOSE), stage, PB, days, rules)
        for D in days:
            a = TP.PM.make_pct_day(r1, D, {}, b_rules=rules, b_prods=[PB], b_pre=TP.PM.stage_read(stage, D, [PB]))
            rng = TP.PM.pct24_range(DY.Days(r2, TP.PM.PURPOSE), PB, [D], rules)
            b = TP.PM.make_pct_day(r2, D, {}, b_rules=rules, b_prods=[PB], b_pre={PB: rng[D]})
            ta = TP.TB.read_table(DY.Days(r1, 'build'), 'PCT24', D); tb_ = TP.TB.read_table(DY.Days(r2, 'build'), 'PCT24', D)
            self.assertEqual(TP.canon(ta.to_pylist()), TP.canon(tb_.to_pylist())); self.assertGreater(ta.num_rows, 0)
            self.assertEqual(ta.schema, tb_.schema)
            self.assertEqual(sorted(a['inputs']), sorted(b['inputs']))

    def test_stage_missing_producer_refused_by_name(self):
        stage = tempfile.mkdtemp(prefix='st_')
        with self.assertRaises(TP.PM.StageMissing) as c:
            TP.PM.stage_read(stage, TP.D, [PB])
        self.assertIn(PB, str(c.exception)); self.assertIn(str(TP.D), str(c.exception))

    def test_stage_input_rewritten_after_staging_refused(self):      # LAB3 12:19:49Z item: a BASE rewritten after staging (6.32 writes BASE now)
        rules = RulesB2(); root, _ = plant_b2(TP.DAYS); stage = tempfile.mkdtemp(prefix='st_')
        TP.PM.stage_group(DY.Days(root, TP.PM.PURPOSE), stage, PB, [TP.D], rules)
        TP.PM.stage_read(stage, TP.D, [PB], root=root)                                    # fresh: reads
        D1 = TP.shift(TP.D, -1); names = {'S01': 'S01', 'X.S02': 'S02', 'S09': 'S01'}; sp_ = TP.spec_day(D1, 777)
        cat = {'%s.%s' % (PB, n): {'kind': 'CLOCK', 'clock': 60, 'exact_k': False, 'scope': 'coin'} for n in names}
        W.write_part(root, D1, 'BASE', {'%s.%s' % (PB, n): {'step': 60, 'kind': 'NUMBER', 'rows': {c: TP.rows_of(sp_[(names[n], c)], D1)
                     for c in TP.COINS}} for n in names}, TP.COINS, catalog=cat)
        with self.assertRaises(TP.PM.StageStale) as c:
            TP.PM.stage_read(stage, TP.D, [PB], root=root)
        self.assertIn('%s/BASE' % D1, str(c.exception)); self.assertIn(PB, str(c.exception))

    def test_stage_holds_rows_only(self):                            # the owner: no saved copy of values; a stage file holds the rows (cuts)
        rules = RulesB2(); root, _ = plant_b2(TP.DAYS); stage = tempfile.mkdtemp(prefix='st_')
        TP.PM.stage_group(DY.Days(root, TP.PM.PURPOSE), stage, PB, [TP.D], rules)
        rows, used = TP.PM.stage_read(stage, TP.D, [PB])[PB]
        want = TP.PM.pct24_range(DY.Days(root, TP.PM.PURPOSE), PB, [TP.D], rules)[TP.D]
        self.assertEqual(TP.canon(rows), TP.canon(want[0])); self.assertEqual(sorted(used), sorted(want[1]))


if __name__ == '__main__':
    unittest.main()
