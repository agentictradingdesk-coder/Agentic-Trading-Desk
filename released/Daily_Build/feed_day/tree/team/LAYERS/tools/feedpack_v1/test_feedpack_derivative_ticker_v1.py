"""unit tests of feedpack_derivative_ticker_v1 on a planted feed day (24 tiny hours of markPrice, openInterest and trade), seconds.
Temp folders are made under $FP_TEST_TMP (else the system temp) and never deleted."""
import contextlib, gzip, io, json, os, sys, tempfile, unittest
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import feedpack_derivative_ticker_v1 as FD
CODE = os.environ.get('L0_HOME_CODE', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code')
D = '20261025'; D0 = 1792886400000; HMS = 3600000; NS = 1000000
I64, I8, STR = pa.int64(), pa.int8(), pa.string()
MSCH = [('symbol', STR), ('p_m', I64), ('p_e', I8), ('i_m', I64), ('i_e', I8), ('P_m', I64), ('P_e', I8), ('r_m', I64), ('r_e', I8),
        ('T_next_funding', I64), ('E', I64), ('recv_wall_ns', I64), ('arrival_seq', I64)]
OSCH = [('symbol', STR), ('oi_m', I64), ('oi_e', I8), ('time', I64), ('recv_wall_ns', I64), ('arrival_seq', I64)]
TSCH = [('symbol', STR), ('t', I64), ('p_m', I64), ('p_e', I8), ('q_m', I64), ('q_e', I8), ('T', I64), ('m', pa.bool_()), ('recv_wall_ns', I64),
        ('arrival_seq', I64)]
# markPrice: (hour, symbol, p_m, p_e, i_m, i_e, r_m, r_e, T_next_funding, E, recv ms)
MP = [(0, 'BTCUSDT', 8084676, -2, 8088933, -2, 9437, -8, D0, D0, D0 + 50),
      (0, 'BTCUSDT', 8084700, -2, 8088950, -2, 9409, -8, D0 + 8 * HMS, D0 + 1000, D0 + 1100),
      (0, 'BTCUSDT', 8084710, -2, 8088960, -2, 9409, -8, D0 + 8 * HMS, D0 + 2000, D0 + 2100),
      (0, 'BTCUSDT', 8084720, -2, 8088970, -2, 9409, -8, D0 + 8 * HMS, D0 + 3000, D0 + 3080),
      (1, 'BTCUSDT', 8084800, -2, 8089000, -2, 9500, -8, D0 + 8 * HMS, D0 + HMS + 500, D0 + HMS + 560),
      (1, 'BTCUSDT', 8084900, -2, 8089100, -2, 4, -8, D0 + 8 * HMS, D0 + HMS + 1000, D0 + HMS + 1050),
      (0, 'ETHUSDT', 234236, -2, 234300, -2, 100, -8, D0, D0, D0 + 40)]
# openInterest: (hour, symbol, oi_m, oi_e, time ms, recv ms)
OI = [(0, 'BTCUSDT', 95157644, -3, D0 + 500, D0 + 1500),
      (0, 'BTCUSDT', 95157619, -3, D0 + 400, D0 + 2050),         # an older time, received later: the newest RECEIVED wins
      (1, 'BTCUSDT', 95160000, -3, D0 + HMS + 100, D0 + HMS + 800)]
# trades: (hour, symbol, id, p_m, p_e, q_m, q_e, T ms)
TR = [(0, 'BTCUSDT', 10, 650001, -1, 1, -3, D0 + 900),
      (0, 'BTCUSDT', 12, 650003, -1, 1, -3, D0 + 1000),
      (0, 'BTCUSDT', 11, 650002, -1, 1, -3, D0 + 1000),          # the same T, a lower id: not the last
      (0, 'BTCUSDT', 13, 0, 0, 0, 0, D0 + 2500),                  # price 0 AND amount 0: not a trade
      (1, 'BTCUSDT', 20, 650010, -1, 2, -3, D0 + HMS + 700)]


def tmpdir():
    base = os.environ.get('FP_TEST_TMP')
    if base:
        os.makedirs(base, exist_ok=True)
    return tempfile.mkdtemp(prefix='fpdt_', dir=base)


def plant(root, skip=None):
    man = ['stream\thour\tkind\tfile\tsha16\trows']
    data = {'markPrice': (MSCH, [(r[0], (r[1], r[2], r[3], r[4], r[5], r[2], r[3], r[6], r[7], r[8], r[9], r[10] * NS, i)) for i, r in enumerate(MP)]),
            'openInterest': (OSCH, [(r[0], (r[1], r[2], r[3], r[4], r[5] * NS, None)) for r in OI]),
            'trade': (TSCH, [(r[0], (r[1], r[2], r[3], r[4], r[5], r[6], r[7], False, (r[7] + 30) * NS, i)) for i, r in enumerate(TR)])}
    for s, (sch, rows) in data.items():
        for H in range(24):
            rel = 'day=%s/%s/hour=%02d.parquet' % (D, s, H); p = os.path.join(root, 'sealed', rel); os.makedirs(os.path.dirname(p), exist_ok=True)
            rs = [r for h, r in rows if h == H]
            pq.write_table(pa.table({c: [r[i] for r in rs] for i, (c, _) in enumerate(sch)}, schema=pa.schema(sch)), p)
            if (s, H) != skip:
                man.append('%s\t%s%02d\tmain\t%s\ty%s%02d\t%d' % (s, D, H, rel, s[:2], H, len(rs)))
    with open(os.path.join(root, 'sealed', 'day=%s' % D, 'MANIFEST.tsv'), 'w') as f:
        f.write('\n'.join(man) + '\n')


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = FD.reader(CODE); cls.CV = FD.converter(); cls.root = tmpdir(); plant(cls.root)
        cls.text, cls.ml, cls.unread = FD.read_day(cls.CV, cls.root, D)
        cls.raw = {s: t.done() for s, t in cls.text.items()}

    def test_u1_values_through_the_readers_parse(self):
        arr, meta = FD.pack(self.R, 'BTCUSDT', D, *self.raw['BTCUSDT'], self.ml)
        self.assertEqual(meta['rows'], 6); self.assertEqual(meta['bad'], 0); self.assertEqual(meta['status'], 'OK')
        self.assertEqual(list(arr['t']), [x * 1000 for x in (D0, D0 + 1000, D0 + 2000, D0 + 3000, D0 + HMS + 500, D0 + HMS + 1000)])
        self.assertEqual(list(arr['arr']), [x * 1000 for x in (D0 + 50, D0 + 1100, D0 + 2100, D0 + 3080, D0 + HMS + 560, D0 + HMS + 1050)])
        self.assertEqual(meta['scales']['last'], 1); self.assertEqual(list(arr['has_last']), [False] + [True] * 5)
        self.assertEqual(list(arr['last']), [0, 650003, 650003, 650003, 650003, 650010])        # id 12 by (T, id); the zero trade not; the carry
        self.assertEqual(meta['scales']['oi'], 3); self.assertEqual(list(arr['has_oi']), [False, False, True, True, True, True])
        self.assertEqual(list(arr['oi']), [0, 0, 95157619, 95157619, 95157619, 95160000])     # the newest RECEIVED
        self.assertEqual(meta['scales']['fr'], 8); self.assertEqual(list(arr['fr']), [9437, 9409, 9409, 9409, 9500, 4])
        self.assertEqual(list(arr['fts'][:2]), [D0 * 1000, (D0 + 8 * HMS) * 1000]); self.assertEqual(int(arr['mark'][0]), 8084676)
        self.assertEqual(int(arr['has_pfr'].sum()), 0); self.assertEqual(list(arr['line']), [2, 3, 4, 5, 6, 7])
        e, _ = FD.pack(self.R, 'ETHUSDT', D, *self.raw['ETHUSDT'], self.ml)
        self.assertEqual((int(e['has_last'][0]), int(e['has_oi'][0]), int(e['mark'][0])), (0, 0, 234236))

    def test_u2_hour_walk_equals_the_converters_day_walk(self):
        CV = self.CV; c = {k: [] for k in ('p_m', 'p_e', 'i_m', 'i_e', 'r_m', 'r_e', 'T_next_funding', 'E', 'recv_wall_ns')}
        for r in MP:
            if r[1] == 'BTCUSDT':
                for k, v in zip(c, (r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10] * NS)):
                    c[k].append(v)
        oi = sorted((r[5] * NS, r[4], CV.num(r[2], r[3])) for r in OI)
        tr = sorted((r[7], r[2], CV.num(r[3], r[4])) for r in TR if not (r[3] == 0 and r[5] == 0))
        whole = gzip.decompress(CV.gz_bytes(CV.HEADERS['derivative_ticker'], CV.rows_derivative_ticker(c, 'BTCUSDT', oi, tr)))
        self.assertEqual(gzip.decompress(self.raw['BTCUSDT'][0]), whole)

    def test_u3_written_pack_name_meta_reuse(self):
        out = tmpdir(); argv = [D, '--feed', self.root, '--out', out, '--home-code', CODE]
        with contextlib.redirect_stdout(io.StringIO()) as so:
            FD.main(argv)
        p = FD.out_path(self.R, out, 'BTCUSDT', D, self.raw['BTCUSDT'][1]); self.assertTrue(os.path.exists(p), p)
        d, m = self.R.load_pack(p)                                                            # the reader's own load: arrays sha16 checked
        self.assertEqual(m['source'], 'feed'); self.assertEqual(len(m['manifest']), 72); self.assertEqual(len(m['manifest'][0]), 3)
        self.assertEqual(m['manifest'][0], ['day=%s/markPrice/hour=00.parquet' % D, os.path.getsize(os.path.join(self.root, 'sealed', m['manifest'][0][0])), 'yma00'])
        meta0 = self.R._meta0('BTCUSDT', D, 'x'); self.assertTrue(set(meta0) <= set(m)); self.assertEqual(m['module_sha16'], FD.MODULE_SHA16)
        self.assertIn('2 packs made, 0 reused', so.getvalue()); mt = os.stat(p).st_mtime_ns
        with contextlib.redirect_stdout(io.StringIO()) as so2:
            FD.main(argv + ['--coins', 'BTC'])
        self.assertIn('0 packs made, 1 reused', so2.getvalue()); self.assertEqual(os.stat(p).st_mtime_ns, mt)

    def test_u4_refused(self):
        r2 = tmpdir(); plant(r2, skip=('openInterest', 9))
        with self.assertRaises(SystemExit):
            FD.read_day(self.CV, r2, D)


if __name__ == '__main__':
    unittest.main(verbosity=2)
