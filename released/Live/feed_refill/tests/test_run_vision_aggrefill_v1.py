"""unit tests for run_vision_aggrefill_v1 (LIVE4, 27 Oct 2026): planted marks + planted aggTrades zips, no network, seconds."""
import hashlib, io, json, os, sys, tempfile, unittest, urllib.error, zipfile
HOME = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'code'); sys.path.insert(0, HOME)   # V1.2: the code is in code/
import run_vision_aggrefill_v1 as A, run_vision_refill_v1 as V

DAY = '20261027'; D0 = V.day_start_ns(DAY); H = 3600 * 10**9; MS = lambda ns: ns // 10**6
URL = A.VISION_AGG
HDR = 'agg_trade_id,price,quantity,first_trade_id,last_trade_id,transact_time,is_buyer_maker\n'


class Web(object):
    def __init__(self): self.files = {}
    def put(self, sym, day, rows, bad=False):
        b = io.BytesIO()
        with zipfile.ZipFile(b, 'w') as z: z.writestr('x.csv', HDR + ''.join('%d,%s,%s,%d,%d,%d,%s\n' % r for r in rows))
        u = URL % (sym, sym, day); self.files[u] = b.getvalue()
        self.files[u + '.CHECKSUM'] = (('0' * 64) if bad else hashlib.sha256(b.getvalue()).hexdigest()).encode() + b'  x\n'
    def __call__(self, url):
        if url not in self.files: raise urllib.error.HTTPError(url, 404, 'nf', None, None)
        return io.BytesIO(self.files[url])


def marks(path, rows):
    with open(path, 'w') as f:
        f.write('utc_ns\tkind\tstream\tsymbol\tfrom_id\tto_id\tcount\tdetail\n')
        for seen, kind, stream, sym, a, b in rows: f.write('%d\t%s\t%s\t%s\t%d\t%d\t%d\t\n' % (seen, kind, stream, sym, a, b, b - a + 1))


class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(); self.m = os.path.join(self.tmp, 'm.tsv'); self.out = os.path.join(self.tmp, 'out')
        self.cache = os.path.join(self.tmp, 'c'); self.web = Web(); self.gates = 0
    def gate(self, log=None): self.gates += 1; return 0
    def go(self, **kw): return A.run(self.m, DAY, self.cache, self.out, opener=self.web, gate_wait=self.gate, clock_ns=lambda: 9, log=lambda s: None, **kw)
    def read(self, rel):
        import pyarrow.parquet as pq
        return pq.read_table(os.path.join(self.out, rel))

    def test_holes_minus_filled(self):
        marks(self.m, [(D0 + 7 * H, 'GAP', 'aggTrade', 'X', 10, 20), (D0 + 7 * H, 'FILLED', 'aggTrade', 'X', 12, 13),
                       (D0 + 7 * H, 'PARTIAL', 'aggTrade', 'X', 18, 25), (D0 + 7 * H, 'GAP', 'trade', 'X', 1, 5),
                       (D0 + 7 * H, 'GAP', 'aggTrade', 'Y', 1, 3), (D0 + 7 * H, 'FILLED', 'aggTrade', 'Y', 1, 3),
                       (D0 + 7 * H, 'GAP', 'aggTrade', 'Z', 5, 6), (D0 + 7 * H, 'FILLED', 'aggTrade', 'X', 100, 200)])
        h = A.agg_holes(self.m)
        self.assertEqual({s: [(a, b) for a, b, _ in v] for s, v in h.items()}, {'X': [(10, 11), (14, 17)], 'Z': [(5, 6)]})

    def test_fills_hole_rows_exact(self):
        marks(self.m, [(D0 + 7 * H, 'GAP', 'aggTrade', 'QUSDT', 101, 102)])
        self.web.put('QUSDT', '2026-10-27', [(100, '1', '1', 1, 1, MS(D0 + 7 * H), 'true'), (101, '0.0123', '1.5E+3', 7, 9, MS(D0 + 7 * H + 5), 'true'),
                                           (102, '2', '3', 10, 10, MS(D0 + 8 * H), 'false')])
        rep = self.go(); self.assertEqual((rep['rows'], rep['unfillable'], rep['open']), (2, [], []))
        r = self.read('day=20261027/aggTrade/hour=07.refill.parquet').to_pylist()[0]
        self.assertEqual((r['a'], r['p_m'], r['p_e'], r['q_m'], r['q_e'], r['f'], r['l'], r['m'], r['E'], r['src'], r['feed_known_ns']),
                         (101, 123, -4, 1500, 0, 7, 9, True, None, 'vision_refill', 9))
        self.assertEqual(self.read('day=20261027/aggTrade/hour=08.refill.parquet').num_rows, 1)

    def test_schema_sealed_agg_plus_known(self):
        marks(self.m, [(D0 + 7 * H, 'GAP', 'aggTrade', 'QUSDT', 1, 1)]); self.web.put('QUSDT', '2026-10-27', [(1, '1', '1', 1, 1, MS(D0 + 7 * H), 'false')])
        self.go(); s = self.read('day=20261027/aggTrade/hour=07.refill.parquet').schema
        self.assertEqual(s.names, [n for n, _ in A.COLS]); self.assertEqual(len(s.names), 22); self.assertEqual(str(s.field('p_e').type), 'int8')

    def test_unpublished_open_and_missing(self):
        marks(self.m, [(D0 + 7 * H, 'GAP', 'aggTrade', 'AUSDT', 1, 3), (D0 + 7 * H, 'GAP', 'aggTrade', 'BUSDT', 5, 6)])
        self.web.put('BUSDT', '2026-10-27', [(5, '1', '1', 1, 1, MS(D0 + 7 * H), 'false')])
        rep = self.go()
        self.assertEqual(rep['open'], [('AUSDT', 1, 3)]); self.assertEqual(rep['unfillable'], [('BUSDT', 6, 6, 'vision_missing')]); self.assertEqual(self.gates, 2)

    def test_checksum_and_refusals(self):
        marks(self.m, [(D0 + 7 * H, 'GAP', 'aggTrade', 'AUSDT', 1, 1)]); self.web.put('AUSDT', '2026-10-27', [(1, '1', '1', 1, 1, MS(D0 + 7 * H), 'false')], bad=True)
        with self.assertRaises(IOError): self.go()
        self.assertFalse(os.path.exists(os.path.join(self.out, 'REFILL_REPORT_AGG_20261027.json')))
        self.assertEqual(A.main(['--marks', self.m, '--day', DAY, '--cache', self.cache, '--out', '/x/sealed/day=1']), 2)

    def test_window_and_rerun(self):
        marks(self.m, [(D0 + 7 * H, 'GAP', 'aggTrade', 'AUSDT', 1, 1), (D0 + 9 * H, 'GAP', 'aggTrade', 'AUSDT', 3, 3)])
        self.web.put('AUSDT', '2026-10-27', [(1, '1', '1', 1, 1, MS(D0 + 7 * H), 'false'), (3, '1', '1', 2, 2, MS(D0 + 9 * H), 'false')])
        a = self.go(seen_from=D0 + 6 * H, seen_to=D0 + 8 * H); self.assertEqual((a['gaps'], a['rows']), (1, 1))
        b = self.go(seen_from=D0 + 6 * H, seen_to=D0 + 8 * H); self.assertEqual(a['parts'], b['parts'])
        r = json.load(open(os.path.join(self.out, 'REFILL_REPORT_AGG_20261027.json'))); self.assertEqual(r['stream'], 'aggTrade')


if __name__ == '__main__':
    unittest.main()
