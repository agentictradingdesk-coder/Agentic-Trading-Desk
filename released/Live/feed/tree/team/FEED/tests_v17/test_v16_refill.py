"""V1_6 s6 raw trade refill: marks -> holes -> checked daily zip -> rows by hour; planted files, no network."""
import hashlib, io, os, shutil, sys, tempfile, unittest, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code_v17_test'))
import feed_v16_refill as R

HEAD = 'utc_ns\tkind\tstream\tsymbol\tfrom_id\tto_id\tcount\tdetail\n'


def day_ns(y, mo, d):
    import calendar; return calendar.timegm((y, mo, d, 0, 0, 0)) * 10**9


class Resp(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): self.close()


class NotFound(Exception):
    code = 404


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='rf16_'); self.cache = os.path.join(self.d, 'c'); os.makedirs(self.cache)
        self.D = day_ns(2026, 10, 25); self.files = {}; self.parts = {}

    def tearDown(self): shutil.rmtree(self.d)

    def zipfile_for(self, sym, day, rows, bad_sum=False):
        b = io.BytesIO()
        with zipfile.ZipFile(b, 'w') as z:
            z.writestr('%s-trades-%s.csv' % (sym, day), 'id,price,qty,quote_qty,time,is_buyer_maker\n' + ''.join(
                '%d,%s,%s,0,%d,%s\n' % r for r in rows))
        data = b.getvalue(); url = R.VISION % (sym, sym, day)
        self.files[url] = data
        self.files[url + '.CHECKSUM'] = ('%s  x.zip\n' % ('0' * 64 if bad_sum else hashlib.sha256(data).hexdigest())).encode()

    def opener(self, url):
        if url not in self.files: raise NotFound(url)
        return Resp(self.files[url])

    def run_day(self, holes):
        return R.refill_day(holes, self.D, self.cache, lambda hh, rows: self.parts.__setitem__(hh, rows), opener=self.opener, clock_ns=lambda: 7)

    def test_marks_to_holes(self):
        p = os.path.join(self.d, 'marks.tsv')
        open(p, 'w').write(HEAD + '1\tGAP\ttrade\tBTCUSDT\t10\t12\t3\t\n2\tGAP\taggTrade\tBTCUSDT\t1\t2\t2\t\n3\tFILLED\ttrade\tETHUSDT\t1\t1\t1\t\n')
        self.assertEqual(R.trade_holes([p]), {'BTCUSDT': [(10, 12, 1)]})

    def test_fill_exact_and_missing(self):
        t0 = self.D // 10**6 + 3600 * 1000 * 5                    # 05:00Z
        self.zipfile_for('BTCUSDT', '2026-10-25', [(9, '65000.10', '0.010', t0, 'true'), (10, '65000.20', '0.500', t0 + 1, 'false'),
                                                   (12, '65001.00', '1', t0 + 3600 * 1000, 'true')])
        r = self.run_day({'BTCUSDT': [(10, 12, self.D + 5 * 3600 * 10**9)]})
        self.assertEqual((r['rows'], r['open'], r['unfillable']), (2, [], [('BTCUSDT', 11, 11, 'vision_missing')]))
        self.assertEqual(sorted(self.parts), ['2026102505', '2026102506'])
        row = self.parts['2026102505'][0]
        self.assertEqual((row['t'], row['p_m'], row['p_e'], row['q_m'], row['q_e'], row['m'], row['E'], row['X'], row['src'], row['recv_wall_ns'], row['feed_known_ns']),
                         (10, 6500020, -2, 500, -3, False, None, None, 'vision_refill', None, 7))

    def test_first_hour_reads_day_before(self):
        self.zipfile_for('ETHUSDT', '2026-10-24', [(5, '3000.1', '1.0', self.D // 10**6 - 500, 'true')])
        self.zipfile_for('ETHUSDT', '2026-10-25', [(6, '3000.2', '1.0', self.D // 10**6 + 10, 'true')])
        r = self.run_day({'ETHUSDT': [(5, 6, self.D + 2 * 10**9)]})
        self.assertEqual((r['rows'], r['unfillable'], sorted(self.parts)), (2, [], ['2026102423', '2026102500']))

    def test_not_published_stays_open(self):
        r = self.run_day({'SOLUSDT': [(1, 3, self.D + 9 * 3600 * 10**9)]})
        self.assertEqual((r['rows'], r['open'], r['unfillable']), (0, [('SOLUSDT', 1, 3)], []))

    def test_checksum_refused(self):
        self.zipfile_for('BTCUSDT', '2026-10-25', [(10, '1', '1', self.D // 10**6, 'true')], bad_sum=True)
        self.assertRaises(IOError, self.run_day, {'BTCUSDT': [(10, 10, self.D + 9 * 3600 * 10**9)]})

    def test_retry_replaces_never_doubles(self):
        self.zipfile_for('BTCUSDT', '2026-10-25', [(10, '1', '1', self.D // 10**6, 'true')])
        h = {'BTCUSDT': [(10, 10, self.D + 9 * 3600 * 10**9)]}
        self.run_day(h); self.run_day(h)
        self.assertEqual(len(self.parts['2026102500']), 1)

    def test_ranges(self):
        g = R.Ranges([(5, 9, 0), (8, 12, 0), (20, 20, 0)])
        self.assertEqual(g.r, [[5, 12], [20, 20]]); self.assertTrue(7 in g and 20 in g and 13 not in g and 4 not in g)
        g.found.update({5, 6, 9, 20}); self.assertEqual(g.missing(), [(7, 8), (10, 12)])

    def test_dec(self):
        self.assertEqual([R.dec(x) for x in ('65432.10', '7', '-0.5')], [(6543210, -2), (7, 0), (-5, -1)])
        self.assertRaises(ValueError, R.dec, '1e5')


if __name__ == '__main__':
    unittest.main()
