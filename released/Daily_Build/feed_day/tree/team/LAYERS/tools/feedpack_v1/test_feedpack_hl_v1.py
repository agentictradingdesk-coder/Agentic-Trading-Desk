"""unit tests of feedpack_hl_v1 on a planted feed (D-1 hour 23 + 24 hours of D), seconds. L0_HOME_CODE = the home code (the reader)."""
import calendar, gzip, os, sys, tempfile, time, unittest
import numpy as np, pyarrow as pa, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import feedpack_hl_v1 as H
CODE = os.environ.get('L0_HOME_CODE', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code')
D = '20261025'; P = '20261024'
d0 = calendar.timegm(time.strptime(D, '%Y%m%d')) * 10 ** 9; d1 = d0 + 86400 * 10 ** 9
SCH = pa.schema([('symbol', pa.string())] + [(c, pa.int64()) for c in H.COLS[1:9]] + [('recv_wall_ns', pa.int64()), ('arrival_seq', pa.int64())])


def plant(root, day, hours):
    man = ['stream\thour\tkind\tfile\tsha16\trows']
    for Hh, rs in hours.items():
        rel = 'day=%s/hl_ctx/hour=%02d.parquet' % (day, Hh); p = os.path.join(root, 'sealed', rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        pq.write_table(pa.table({k: [r[i] for r in rs] for i, k in enumerate(SCH.names)}, schema=SCH), p)
        man.append('hl_ctx\t%s%02d\tmain\t%s\tabc\t%d' % (day, Hh, rel, len(rs)))
    open(os.path.join(root, 'sealed', 'day=%s' % day, 'MANIFEST.tsv'), 'w').write('\n'.join(man) + '\n')


def row(sym, fr, oi, orc, mk, recv, seq):
    return (sym, fr[0], fr[1], oi[0], oi[1], orc[0], orc[1], mk[0], mk[1], recv, seq)


class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = self.tmp.name
        a = ((125, -7), (3841558, -1), (13581, -2), (13575, -2))
        plant(self.root, P, {23: [row('AAVE', *a, d0 - 5, 1), row('AAVE', (126, -7), *a[1:], d0 + 7000, 2)]})       # D-1: one before D, one received in D
        hours = {h: [] for h in range(24)}
        hours[0] = [row('AAVE', (126, -7), *a[1:], d0 + 10 ** 9, 3),                          # same values as the row before: no row
                    row('AAVE', (1260, -8), *a[1:], d0 + 2 * 10 ** 9, 4),                     # one value, another spelling: no row
                    row('AAVE', (126, -7), a[1], a[2], (13600, -2), d0 + 3 * 10 ** 9, 5),    # mark changed: a row, 136
                    row('kPEPE', (-5, -6), (10, 2), (7, -6), (7, -6), d0 + 4 * 10 ** 9, 6)]
        hours[23] = [row('AAVE', (127, -7), *a[1:], d1 - 1000, 7), row('AAVE', (128, -7), *a[1:], d1 + 1000, 8)]   # the last received after D: out
        plant(self.root, D, hours)

    def tearDown(self):
        self.tmp.cleanup()

    def test_h1_rows_by_arrival_and_change(self):
        day = H.read_day(self.root, D); r = H.rows_of('AAVE', day['AAVE'])
        a = (d0 + 7000) // 1000
        self.assertEqual(r[0], 'hyperliquid,AAVE,%d,%d,,0.0000126,,384155.8,,135.81,135.75' % (a, a))
        self.assertEqual(r[1].split(',')[-1], '136'); self.assertEqual(r[2].split(',')[5], '0.0000127'); self.assertEqual(len(r), 3)

    def test_h2_symbol_capitals_negative(self):
        r = H.rows_of('kPEPE', H.read_day(self.root, D)['kPEPE'])
        self.assertEqual(r[0].split(',')[1], 'KPEPE'); self.assertEqual(r[0].split(',')[5], '-0.000005'); self.assertEqual(r[0].split(',')[7], '1000')

    def test_h3_reader_builds_the_pack(self):
        out = os.path.join(self.root, 'o'); rc = H.main([D, '--feed', self.root, '--out', out, '--home-code', CODE])
        self.assertEqual(rc, 0)
        R, _ = H.reader(CODE); p, _m = R.build_pack('AAVE', D, os.path.join(out, 'hl_store'), os.path.join(out, R.PACKDIR))   # made by main: reused
        d, m = R.load_pack(p)
        self.assertEqual(m['status'], 'OK'); self.assertEqual(m['rows'], 3); self.assertEqual(m.get('bad', 0), 0)
        self.assertEqual(int(d['mark'][1]), 136 * 10 ** m['scales']['mark'])
        p2, _m2 = R.build_pack('kPEPE', D, os.path.join(out, 'hl_store'), os.path.join(out, R.PACKDIR)); d2, m2 = R.load_pack(p2)
        self.assertEqual(m2['status'], 'OK'); self.assertEqual(m2.get('bad', 0), 0)

    def test_h4_missing_hour_refused(self):
        os.rename(os.path.join(self.root, 'sealed', 'day=%s' % D, 'hl_ctx', 'hour=05.parquet'), os.path.join(self.root, 'x'))
        with self.assertRaises(SystemExit):
            H.read_day(self.root, D)

    def test_h6_dec_hl_double_expansion(self):
        self.assertEqual(H.dec_hl(7288874216000000238, -10), '728887421.6'); self.assertEqual(H.dec_hl(76032, -10), '0.0000076032')
        self.assertEqual(H.dec_hl(-5, -6), '-0.000005'); self.assertEqual(H.dec_hl(10, 2), '1000'); self.assertEqual(H.dec_hl(0, -3), '0')

    def test_h5_dec(self):
        for m, e, w in [(125, -7, '0.0000125'), (3841558, -1, '384155.8'), (13600, -2, '136'), (5, 2, '500'), (-1745085, -10, '-0.0001745085'), (0, -3, '0')]:
            self.assertEqual(H.dec(m, e), w)


if __name__ == '__main__':
    unittest.main(verbosity=2)
