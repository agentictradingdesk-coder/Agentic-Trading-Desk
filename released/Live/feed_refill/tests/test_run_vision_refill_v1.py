"""unit tests for run_vision_refill_v1 (LIVE4, 27 Oct 2026): planted marks + tiny planted daily zips, no network, seconds.
Run: python3 -B -m unittest tests/test_run_vision_refill_v1.py (from the home folder; needs pyarrow for the parquet tests)."""
import hashlib, io, json, os, sys, tempfile, unittest, urllib.error, zipfile
HOME = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'code'); sys.path.insert(0, HOME)   # V1.2: the code is in code/
import run_vision_refill_v1 as V

DAY = '20261026'; D0 = V.day_start_ns(DAY)                    # 26 Oct 00:00Z
URL = 'https://data.binance.vision/data/futures/um/daily/trades/%s/%s-trades-%s.zip'
HDR = 'id,price,qty,quote_qty,time,is_buyer_maker\n'


def zbytes(rows):
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w') as z: z.writestr('x.csv', HDR + ''.join('%d,%s,%s,0,%d,%s\n' % r for r in rows))
    return b.getvalue()


class Web(object):
    def __init__(self): self.files = {}; self.calls = []
    def put(self, sym, day, rows, bad_sum=False):
        z = zbytes(rows); u = URL % (sym, sym, day); self.files[u] = z
        self.files[u + '.CHECKSUM'] = (('0' * 64) if bad_sum else hashlib.sha256(z).hexdigest()).encode() + b'  x.zip\n'
    def __call__(self, url):
        self.calls.append(url)
        if url not in self.files: raise urllib.error.HTTPError(url, 404, 'nf', None, None)
        return io.BytesIO(self.files[url])


def marks(path, gaps):
    with open(path, 'w') as f:
        f.write('utc_ns\tkind\tstream\tsymbol\tfrom_id\tto_id\tcount\tdetail\n')
        for seen, stream, sym, a, b in gaps: f.write('%d\tGAP\t%s\t%s\t%d\t%d\t%d\t\n' % (seen, stream, sym, a, b, b - a + 1))


H = 3600 * 10**9; MS = lambda ns: ns // 10**6


class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(); self.m = os.path.join(self.tmp, 'marks.tsv')
        self.cache = os.path.join(self.tmp, 'cache'); self.out = os.path.join(self.tmp, 'out'); self.web = Web(); self.gates = []
    def gate(self, log=None): self.gates.append(1); return 0
    def go(self, **kw):
        return V.run(self.m, DAY, self.cache, self.out, opener=self.web, gate_wait=self.gate, clock_ns=lambda: 7, log=lambda s: None, **kw)
    def read(self, rel):
        import pyarrow.parquet as pq
        return pq.read_table(os.path.join(self.out, rel))

    def test_fills_only_hole_ids_into_their_hour(self):
        marks(self.m, [(D0 + 5 * H, 'trade', 'BTCUSDT', 101, 102), (D0 + 5 * H, 'aggTrade', 'BTCUSDT', 1, 9)])
        self.web.put('BTCUSDT', '2026-10-26', [(100, '1.5', '2', MS(D0 + 5 * H), 'true'), (101, '1.50', '0.001', MS(D0 + 5 * H + 1), 'false'),
                                             (102, '2', '3', MS(D0 + 6 * H), 'True'), (103, '9', '9', MS(D0 + 6 * H), 'false')])
        rep = self.go()
        self.assertEqual((rep['rows'], rep['gaps'], rep['ids'], rep['open'], rep['unfillable']), (2, 1, 2, [], []))
        t5 = self.read('day=20261026/trade/hour=05.refill.parquet').to_pylist(); t6 = self.read('day=20261026/trade/hour=06.refill.parquet').to_pylist()
        self.assertEqual([r['t'] for r in t5], [101]); self.assertEqual([r['t'] for r in t6], [102])
        r = t5[0]
        self.assertEqual((r['p_m'], r['p_e'], r['q_m'], r['q_e'], r['m'], r['src'], r['feed_known_ns'], r['E'], r['X'], r['recv_wall_ns']),
                         (150, -2, 1, -3, False, 'vision_refill', 7, None, None, None))
        self.assertTrue(t6[0]['m'])

    def test_schema_is_sealed_trade_plus_feed_known_ns(self):
        marks(self.m, [(D0 + H, 'trade', 'ETHUSDT', 5, 5)]); self.web.put('ETHUSDT', '2026-10-26', [(5, '1', '1', MS(D0 + H), 'false')])
        self.go(); s = self.read('day=20261026/trade/hour=01.refill.parquet').schema
        self.assertEqual([(f.name, str(f.type)) for f in s],
                         [(n, {'bool': 'bool', 'string': 'string'}.get(t, t)) for n, t in V.COLS])
        self.assertEqual(s.names[-1], 'feed_known_ns'); self.assertEqual(len(s.names), 21)

    def test_not_published_is_open_rc3(self):
        marks(self.m, [(D0 + H, 'trade', 'SOLUSDT', 5, 7)])
        rep = self.go(); self.assertEqual(rep['open'], [['SOLUSDT', 5, 7]] if isinstance(rep['open'][0], list) else [('SOLUSDT', 5, 7)])
        self.assertEqual(rep['rows'], 0)

    def test_ids_absent_are_vision_missing(self):
        marks(self.m, [(D0 + H, 'trade', 'XRPUSDT', 5, 8)]); self.web.put('XRPUSDT', '2026-10-26', [(6, '1', '1', MS(D0 + H), 'false')])
        rep = self.go(); self.assertEqual(rep['rows'], 1)
        self.assertEqual(sorted(tuple(u) for u in rep['unfillable']), [('XRPUSDT', 5, 5, 'vision_missing'), ('XRPUSDT', 7, 8, 'vision_missing')])
        self.assertEqual(rep['unfillable_ids'], 3)

    def test_checksum_mismatch_raises_and_writes_nothing(self):
        marks(self.m, [(D0 + H, 'trade', 'BNBUSDT', 5, 5)]); self.web.put('BNBUSDT', '2026-10-26', [(5, '1', '1', MS(D0 + H), 'false')], bad_sum=True)
        with self.assertRaises(IOError): self.go()
        self.assertFalse(os.path.exists(os.path.join(self.out, 'day=20261026')))
        self.assertFalse(os.path.exists(os.path.join(self.out, 'REFILL_REPORT_20261026.json')))

    def test_first_hour_hole_reads_day_before(self):
        marks(self.m, [(D0 + 60 * 10**9, 'trade', 'BTCUSDT', 50, 51)])
        self.web.put('BTCUSDT', '2026-10-25', [(50, '1', '1', MS(D0 - 1000 * 10**6), 'false')])
        self.web.put('BTCUSDT', '2026-10-26', [(51, '1', '1', MS(D0 + 1), 'false')])
        rep = self.go(); self.assertEqual(rep['rows'], 2)
        self.assertTrue(os.path.exists(os.path.join(self.out, 'day=20261025/trade/hour=23.refill.parquet')))
        self.assertTrue(os.path.exists(os.path.join(self.out, 'day=20261026/trade/hour=00.refill.parquet')))

    def test_gate_before_every_daily_file(self):
        marks(self.m, [(D0 + 2 * H, 'trade', 'AUSDT', 1, 1), (D0 + 2 * H, 'trade', 'BUSDT', 1, 1)])
        self.web.put('AUSDT', '2026-10-26', [(1, '1', '1', MS(D0 + 2 * H), 'false')]); self.web.put('BUSDT', '2026-10-26', [(1, '1', '1', MS(D0 + 2 * H), 'false')])
        self.go(); self.assertEqual(len(self.gates), 2)

    def test_seen_window_picks_gaps(self):
        marks(self.m, [(D0 + 2 * H, 'trade', 'AUSDT', 1, 1), (D0 + 9 * H, 'trade', 'AUSDT', 3, 3)])
        self.web.put('AUSDT', '2026-10-26', [(1, '1', '1', MS(D0 + 2 * H), 'false'), (3, '1', '1', MS(D0 + 9 * H), 'false')])
        rep = self.go(seen_from=D0 + 8 * H, seen_to=D0 + 10 * H); self.assertEqual((rep['gaps'], rep['rows']), (1, 1))

    def test_rerun_same_bytes_no_double(self):
        marks(self.m, [(D0 + H, 'trade', 'ETHUSDT', 5, 6)]); self.web.put('ETHUSDT', '2026-10-26', [(5, '1', '1', MS(D0 + H), 'false'), (6, '1', '1', MS(D0 + H), 'false')])
        a = self.go()['parts']; b = self.go()['parts']
        self.assertEqual(a, b); self.assertEqual(a[0][2], 2); self.assertEqual(self.read('day=20261026/trade/hour=01.refill.parquet').num_rows, 2)
        self.assertFalse([n for n in os.listdir(os.path.join(self.out, 'day=20261026/trade')) if n.endswith('.part')])

    def test_refuses_live_tree_and_sealed(self):
        marks(self.m, [])
        for bad in ('/x/_feed_ssd/feed_v2/refill', '/x/y/sealed/day=1'):
            with self.assertRaises(ValueError): V.run(self.m, DAY, self.cache, bad, opener=self.web, gate_wait=self.gate, log=lambda s: None)
        self.assertEqual(V.main(['--marks', self.m, '--day', DAY, '--cache', self.cache, '--out', '/q/_feed_ssd/o']), 2)

    def test_bad_day_refused(self):
        with self.assertRaises(ValueError): V.day_start_ns('2026-10-26')
        with self.assertRaises(ValueError): V.day_start_ns('2026102')      # V1.2 (LIVE4): 7 digits parse as a date without the length rule

    def test_scientific_decimals_exact(self):
        marks(self.m, [(D0 + H, 'trade', 'PEPEUSDT', 5, 7)])
        self.web.put('PEPEUSDT', '2026-10-26', [(5, '1.5E-7', '1.174164E7', MS(D0 + H), 'false'), (6, '0.0000043702', '2E+3', MS(D0 + H), 'false'),
                                              (7, '4.37E-6', '1869', MS(D0 + H), 'false')])
        self.go(); r = self.read('day=20261026/trade/hour=01.refill.parquet').to_pylist()
        self.assertEqual([(x['p_m'], x['p_e'], x['q_m'], x['q_e']) for x in r], [(15, -8, 11741640, 0), (43702, -10, 2000, 0), (437, -8, 1869, 0)])
        for bad in ('1E', 'Infe', '1e5x'):
            with self.assertRaises(ValueError): V.dec_plain(lambda s: s, bad)

    def test_report_written(self):
        marks(self.m, [(D0 + H, 'trade', 'ETHUSDT', 5, 5)]); self.web.put('ETHUSDT', '2026-10-26', [(5, '1', '1', MS(D0 + H), 'false')])
        self.go(); r = json.load(open(os.path.join(self.out, 'REFILL_REPORT_20261026.json')))
        self.assertEqual((r['rows'], r['code']['feed_v16_refill.py'], len(r['parts'][0][1])), (1, V.REFILL_PIN, 16))


if __name__ == '__main__':
    unittest.main()
