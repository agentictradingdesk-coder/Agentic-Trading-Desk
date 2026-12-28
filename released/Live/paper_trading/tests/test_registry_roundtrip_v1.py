"""test_registry_roundtrip_v1.py (Live/paper_trading V1.0, a LIVE4 helper, 1 Nov 2026): PASS RULES 4 and 5, and the settings refusals.
4 REGISTRY: a planted NEW METRICS.tsv row (a code no code of this home names) trades with no code change; a row whose code is not in
  its part's index.json readings is refused (NOT_IN_READINGS); the home's own METRICS.tsv loads and every row is well formed.
5 ROUND TRIP: planted parts written by the LIVE LAYER'S OWN WRITERS (lab3.bins.write_bins for PRICE, lab3.write.write_part for a
  ROWS part and a CLOCK part: exact copies in tree/team/LAB3/code/lab3, VENDOR.tsv), read back by pt_l2_inputs.SealedDaySource:
  every value equal to what was written; a changed block is refused (BLOCK_CHANGED); the CLOCK reading's rows appear at the first
  grid cell that answers them (lab3's C1 rule: as_of <= t_k and known_at <= t_k), worked out here by hand.
  python3 -B tests/test_registry_roundtrip_v1.py"""
import os
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pt_fixtures_v1 as F  # noqa: E402
import pt_l0_base as B  # noqa: E402
import pt_l0_metrics as M  # noqa: E402
import pt_l1_settings as S  # noqa: E402
import pt_l2_inputs as I  # noqa: E402
import pt_l5_engine as E  # noqa: E402

US = F.US
LAB3 = os.path.join(F.HOME, 'tree', 'team', 'LAB3', 'code')
NEW = 'PLANT.BRAND_NEW_7'
LAG = 5 * US                                                   # a non-zero KNOWN_LAG_US for the sealed reads


class Registry(unittest.TestCase):
    def test_new_row_trades_without_code_change(self):
        with tempfile.TemporaryDirectory() as w:
            tsv = F.METRICS_TSV + '%s\tMETRICS_LIVE\tv\tusd\tevent\ta row added by the test only\n' % NEW
            strat = F.STRATEGIES_TSV.replace('PLANT.M', NEW)
            obs = F.planted_obs(code=NEW)
            strats, reg, src = F.planted_world(w, metrics_tsv=tsv, strategies_tsv=strat, obs=obs,
                                               indexes=F.planted_indexes(codes=(F.CODE_M, NEW)))
            eng = E.Engine(strats, reg, src); eng.run()
            self.assertEqual(len(eng.trades), 8)
            self.assertEqual({t['metric'] for t in eng.trades}, {NEW})

    def test_row_not_in_readings_refused(self):
        with tempfile.TemporaryDirectory() as w:
            tsv = F.METRICS_TSV + '%s\tMETRICS_LIVE\tv\tusd\tevent\tnot in the part\n' % NEW
            strats, reg, src = F.planted_world(w, metrics_tsv=tsv, strategies_tsv=F.STRATEGIES_TSV.replace('PLANT.M', NEW))
            with self.assertRaises(B.Refused) as c:
                E.Engine(strats, reg, src)
            self.assertEqual(c.exception.word, 'NOT_IN_READINGS')

    def test_check_row_rules(self):
        ix = F.planted_indexes()['METRICS_LIVE']
        M.check_row(M.MetricRow('PLANT.M', 'METRICS_LIVE', 'v', 'u', 'event', ''), ix)
        for row, word in ((M.MetricRow('PLANT.M', 'METRICS_LIVE', 'v', 'u', 5, ''), 'STEP_MISMATCH'),
                          (M.MetricRow('PLANT.M', 'METRICS_LIVE', 'k', 'u', 'event', ''), 'FIELD_NOT_TRADABLE'),
                          (M.MetricRow('NOPE', 'METRICS_LIVE', 'v', 'u', 'event', ''), 'NOT_IN_READINGS')):
            with self.assertRaises(B.Refused) as c:
                M.check_row(row, ix)
            self.assertEqual(c.exception.word, word, row)
        px = F.planted_indexes()['PRICE']
        M.check_row(M.MetricRow('PRICE.px', 'PRICE', 'px', 'price', 3, ''), px)
        with self.assertRaises(B.Refused):
            M.check_row(M.MetricRow('PRICE.n', 'PRICE', 'n', 'count', 3, ''), px)

    def test_unknown_metric_and_bad_files_refused(self):
        with tempfile.TemporaryDirectory() as w:
            strats, reg, src = F.planted_world(w, strategies_tsv=F.STRATEGIES_TSV.replace('PLANT.M', 'NOT.A.ROW'))
            with self.assertRaises(B.Refused) as c:
                E.Engine(strats, reg, src)
            self.assertEqual(c.exception.word, 'UNKNOWN_METRIC')
            for text, word in ((F.METRICS_TSV + F.METRICS_TSV.split('\n')[1] + '\n', 'BAD_METRICS'),
                               ('code\tpart\n', 'BAD_METRICS'),
                               (F.METRICS_TSV.replace('event', 'often'), 'BAD_METRICS')):
                with self.assertRaises(B.Refused) as c:
                    M.load_registry(F.write(os.path.join(w, 'bad.tsv'), text))
                self.assertEqual(c.exception.word, word)

    def test_home_metrics_tsv_loads(self):
        reg = M.load_registry(os.path.join(F.HOME, 'METRICS.tsv'))
        self.assertIn('PRICE.px', reg)
        self.assertGreaterEqual(len(reg), 10)
        for r in reg.values():
            self.assertTrue(r.unit and r.notes, r.code)

    def test_strategy_refusals(self):
        head = F.STRATEGIES_TSV.split('\n')[0] + '\n'
        good = 'X\tPLANT.threshold_cross\tPLANT.M\tAAA\tup\t1\tlong\ttime_limit:hold_s=5\t100\t1\t1\n'
        S.load_strategies(F.write(os.path.join(tempfile.gettempdir(), 'pt_ok_%d.tsv' % os.getpid()), head + good))
        bad = [good.replace('\tup\t', '\tsideways\t'), good.replace('long', 'flat'), good.replace('time_limit:hold_s=5', ''),
               good.replace('\t100\t', '\t-1\t'), good + good, good.replace('hold_s=5', 'hold_s=x'),
               good.replace('\t1\t1\n', '\t-1\t1\n')]
        with tempfile.TemporaryDirectory() as w:
            for i, b in enumerate(bad):
                with self.assertRaises(B.Refused, msg=b) as c:
                    S.load_strategies(F.write(os.path.join(w, '%d.tsv' % i), head + b))
                self.assertEqual(c.exception.word, 'BAD_STRATEGY')
            strats, reg, src = F.planted_world(w, strategies_tsv=head + good.replace('time_limit:hold_s=5', 'warp_drive'))
            with self.assertRaises(B.Refused) as c:
                E.Engine(strats, reg, src)
            self.assertEqual(c.exception.word, 'UNKNOWN_EXIT')
            for later in ('sl:pct=1', 'tp:pct=1', 'trail:pct=1', 'giveback:share=0.5'):
                strats, reg, src = F.planted_world(w, strategies_tsv=head + good.replace('time_limit:hold_s=5', later))
                with self.assertRaises(NotImplementedError):
                    E.Engine(strats, reg, src)
            strats, reg, src = F.planted_world(w, strategies_tsv=head + good.replace('\tAAA\t', '\tZZZ\t'))
            with self.assertRaises(B.Refused) as c:
                E.Engine(strats, reg, src)
            self.assertEqual(c.exception.word, 'UNKNOWN_COIN')


def bits(x):
    return struct.unpack('<Q', struct.pack('<d', x))[0]


def lab_rows(day, rows):
    """lab3's row columns for write_part: rows = [(as_of_us, known_at_us, value[, stale])]"""
    return {'day': [day] * len(rows), 'as_of_us': [r[0] for r in rows], 'known_at_us': [r[1] for r in rows],
            'value_kind': [1] * len(rows), 'value_bits': [bits(r[2]) for r in rows], 'value_txt': [None] * len(rows),
            'empty_reason': [None] * len(rows), 'stale': [r[3] if len(r) > 3 else 0 for r in rows]}


class RoundTrip(unittest.TestCase):
    """the faithful path: the live layer's own lab3 writers (imported from this home's exact copies), our reader"""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, LAB3)
        from lab3 import bins as BN, write as W
        cls.tmp = tempfile.TemporaryDirectory(); root = cls.tmp.name
        cls.D, D0 = F.DAY, F.D0
        cls.coins = ['AAA', 'BBB']
        cls.bins = {'AAA': dict(te=[D0 + 3 * US, D0 + 6 * US, D0 + 30 * US], tl=[D0 + 2_500_000, D0 + 5_001_000, D0 + 28_000_000],
                                px=[100.5, 101.25, 99.125], hi=[100.75, 101.5, 99.5], lo=[100.25, 101.0, 99.0], n=[3, 1, 2],
                                buy=[10.0, 0.0, 5.0], sell=[1.0, 2.0, 0.0]),
                    'BBB': dict(te=[D0 + 9 * US, D0 + 86400 * US], tl=[D0 + 7_000_000, D0 + 86398 * US], px=[2.5, 2.75], hi=[2.5, 2.75],
                                lo=[2.5, 2.75], n=[1, 1], buy=[1.0, 1.0], sell=[0.0, 0.0])}         # BBB's last bin ends at midnight
        BN.write_bins(root, cls.D, cls.coins, cls.bins)
        cls.rows = {'AAA': [(D0 + 1 * US, D0 + 4 * US, 1.5), (D0 + 2 * US, D0 + 3 * US, -2.25), (D0 + 60 * US, D0 + 61 * US, 7.0)],
                    'BBB': [(D0 + 100 * US, D0 + 100_500_000, 3.0, 1)]}                                 # a stale row
        cat = {'PLANT.ROWS': {'kind': 'ROWS', 'clock': 'event', 'exact_k': False, 'scope': 'coin'},
               'PLANT.CLK': {'kind': 'CLOCK', 'clock': 5, 'exact_k': False, 'scope': 'coin'}}
        W.write_part(root, cls.D, 'METRICS_LIVE', {'PLANT.ROWS': {'step': 'event', 'kind': 'NUMBER',
                     'rows': {c: lab_rows(cls.D, r) for c, r in cls.rows.items()}}}, cls.coins, catalog=cat)
        cls.clk = {'AAA': [(D0 + 7 * US, D0 + 9 * US, 4.0), (D0 + 12 * US, D0 + 13 * US, 5.0), (D0 + 14 * US, D0 + 30 * US, 6.0, 1)]}
        W.write_part(root, cls.D, 'A1', {'PLANT.CLK': {'step': 5, 'kind': 'NUMBER',
                     'rows': {c: lab_rows(cls.D, r) for c, r in cls.clk.items()}}}, cls.coins, catalog=cat)
        cls.day_dir = os.path.join(root, 'day=%d' % cls.D)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()
        sys.path.remove(LAB3)

    def test_price_bins_equal(self):
        src = I.SealedDaySource(self.day_dir, LAG)
        self.assertEqual(src.day(), self.D)
        self.assertEqual(src.coins(), self.coins)
        got = src.bins(self.coins)
        want = [B.Bin(c, te, te + LAG, px, hi, lo) for c in self.coins
                for te, px, hi, lo in zip(self.bins[c]['te'], self.bins[c]['px'], self.bins[c]['hi'], self.bins[c]['lo'])]
        self.assertEqual(sorted(got, key=lambda b: (b.coin, b.te_us)), sorted(want, key=lambda b: (b.coin, b.te_us)))
        self.assertEqual(src.bins(['BBB']), [B.Bin('BBB', F.D0 + 9 * US, F.D0 + 14 * US, 2.5, 2.5, 2.5),
                                             B.Bin('BBB', F.D0 + 86400 * US, F.D0 + 86405 * US, 2.75, 2.75, 2.75)])

    def test_rows_reading_equal(self):
        src = I.SealedDaySource(self.day_dir, LAG)
        row = M.MetricRow('PLANT.ROWS', 'METRICS_LIVE', 'v', 'u', 'event', '')
        M.check_row(row, src.index('METRICS_LIVE'))
        got = sorted((o.coin, o.as_of_us, o.known_at_us, o.value, o.stale) for o in src.obs(row, self.coins))
        want = sorted((c, r[0], r[1], r[2], bool(r[3]) if len(r) > 3 else False) for c, rs in self.rows.items() for r in rs)
        self.assertEqual(got, want)

    def test_clock_reading_by_hand(self):
        src = I.SealedDaySource(self.day_dir, LAG)
        row = M.MetricRow('PLANT.CLK', 'A1', 'v', 'u', 5, '')
        M.check_row(row, src.index('A1'))
        got = [(o.coin, (o.as_of_us - F.D0) // US, (o.known_at_us - F.D0) // US, o.value, o.stale) for o in src.obs(row, self.coins)]
        # 5 s grid: row (7, 9) answers from cell 10; (12, 13) from 15; (14, 30, stale) from 30 (its reason ';STALE'); BBB no row
        self.assertEqual(got, [('AAA', 7, 10, 4.0, False), ('AAA', 12, 15, 5.0, False), ('AAA', 14, 30, 6.0, True)])

    def test_price_as_a_metric(self):
        src = I.SealedDaySource(self.day_dir, LAG)
        row = M.MetricRow('PRICE.px', 'PRICE', 'px', 'price', 3, '')
        M.check_row(row, src.index('PRICE'))
        got = [(o.coin, o.known_at_us, o.value) for o in src.obs(row, ['AAA'])]
        self.assertEqual(got, [('AAA', te + LAG, px) for te, px in zip(self.bins['AAA']['te'], self.bins['AAA']['px'])])

    def test_changed_block_refused(self):
        import shutil
        with tempfile.TemporaryDirectory() as w:
            d = os.path.join(w, 'day=%d' % self.D)
            shutil.copytree(self.day_dir, d)
            p = os.path.join(d, 'METRICS_LIVE', 'PLANT.ROWS.v.lz4')
            data = bytearray(open(p, 'rb').read()); data[-1] ^= 1
            open(p, 'wb').write(bytes(data))
            src = I.SealedDaySource(d, LAG)
            with self.assertRaises(B.Refused) as c:
                src.obs(M.MetricRow('PLANT.ROWS', 'METRICS_LIVE', 'v', 'u', 'event', ''), self.coins)
            self.assertEqual(c.exception.word, 'BLOCK_CHANGED')
            with self.assertRaises(B.Refused) as c:
                src.index('IND_LIVE')
            self.assertEqual(c.exception.word, 'NO_PART')

    def test_replay_on_the_written_day(self):
        with tempfile.TemporaryDirectory() as w:
            tsv = 'code\tpart\tfield\tunit\tstep\tnotes\nPLANT.ROWS\tMETRICS_LIVE\tv\tu\tevent\tplanted\n'
            st = ('strategy_id\tstrategy_type\tmetric\tcoins\tcross\tthreshold\tside\texits\tsize_usd\tfee_bps\tslippage_bps\n'
                  'R\tPLANT.threshold_cross\tPLANT.ROWS\tALL\tup\t0\tlong\ttime_limit:hold_s=20\t1000\t0\t0\n')
            reg = M.load_registry(F.write(os.path.join(w, 'M.tsv'), tsv))
            strats = S.load_strategies(F.write(os.path.join(w, 'S.tsv'), st))
            eng = E.Engine(strats, reg, I.SealedDaySource(self.day_dir, LAG)); eng.run()
            # AAA known order: 3 s -2.25, 4 s 1.5 (up through 0: entry at 4), deadline 24, exit bin 30 (99.125); entry bin 6 (101.25)
            self.assertEqual([(t['coin'], t['entry_px'], t['exit_px']) for t in eng.trades], [('AAA', 101.25, 99.125)])
            self.assertEqual(eng.trades[0]['entry_decision_us'], F.D0 + 4 * US)
            self.assertEqual(eng.clock.now_us, F.D0 + 86400 * US + LAG)          # the midnight bin is known 5 s later: the run ends then


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    ok = r.wasSuccessful() and r.testsRun > 0
    print('%s test_registry_roundtrip_v1: %d tests, %d failures, %d errors' % ('PASS' if ok else 'FAIL', r.testsRun, len(r.failures), len(r.errors)))
    sys.exit(0 if ok else 1)
