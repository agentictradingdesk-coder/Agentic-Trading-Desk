"""unit tests of feedunion_v2 on a planted feed (D-1 hour 23 + 24 hours of D; trade, bookTicker, forceOrder), seconds.
L0_HOME_CODE = the home code (its readers parse the files made)."""
import calendar, gzip, os, sys, tempfile, time, unittest, importlib.util
import pyarrow as pa, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import feedunion_v2 as U
CODE = os.environ.get('L0_HOME_CODE', '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/testbed/value_audit/code/L0_y52f11/value_audit/code')
D = '20261025'; P = '20261024'; d0 = calendar.timegm(time.strptime(D, '%Y%m%d')) * 10 ** 9; d1 = d0 + 86400 * 10 ** 9; HR = 3600 * 10 ** 9
SCH = {'trade': [('symbol', pa.string()), ('t', pa.int64()), ('p_m', pa.int64()), ('p_e', pa.int8()), ('q_m', pa.int64()), ('q_e', pa.int8()),
                 ('T', pa.int64()), ('m', pa.bool_())],
       'bookTicker': [('symbol', pa.string()), ('A_m', pa.int64()), ('A_e', pa.int8()), ('a_m', pa.int64()), ('a_e', pa.int8()), ('b_m', pa.int64()),
                      ('b_e', pa.int8()), ('B_m', pa.int64()), ('B_e', pa.int8()), ('E', pa.int64())],
       'forceOrder': [('symbol', pa.string()), ('S', pa.string()), ('p_m', pa.int64()), ('p_e', pa.int8()), ('q_m', pa.int64()), ('q_e', pa.int8()), ('T', pa.int64())]}


def plant(root, day, stream, hours):
    sch = pa.schema(SCH[stream] + [('recv_wall_ns', pa.int64()), ('arrival_seq', pa.int64())])
    mp = os.path.join(root, 'sealed', 'day=%s' % day, 'MANIFEST.tsv'); os.makedirs(os.path.dirname(mp), exist_ok=True)
    man = open(mp).read().splitlines() if os.path.exists(mp) else ['stream\thour\tkind\tfile\tsha16\trows']
    for H, rs in hours.items():
        rel = 'day=%s/%s/hour=%02d.parquet' % (day, stream, H); p = os.path.join(root, 'sealed', rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        pq.write_table(pa.table({k: [r[i] for r in rs] for i, k in enumerate(sch.names)}, schema=sch), p)
        man.append('%s\t%s%02d\tmain\t%s\tabc\t%d' % (stream, day, H, rel, len(rs)))
    open(mp, 'w').write('\n'.join(man) + '\n')


def trades():
    h = {H: [] for H in range(24)}
    h[0] = [('BTCUSDT', 12, 801144, -1, 7, -3, (d0 + 10 ** 9) // 10 ** 6, True, d0 + 2 * 10 ** 9, 900),       # old run, seq 900
            ('BTCUSDT', 13, 8011430, -2, 1, -3, (d0 + 10 ** 9) // 10 ** 6, False, d0 + 3 * 10 ** 9, 1),     # new run (seq 1), received later
            ('BTCUSDT', 14, 0, 0, 0, 0, (d0 + 10 ** 9) // 10 ** 6, False, d0 + 4 * 10 ** 9, 2),             # price 0 and amount 0: dropped
            ('ETHUSDT', 5, 30001, -1, 2, 0, (d0 + 10 ** 9) // 10 ** 6, False, d0 + 5 * 10 ** 9, 3)]
    h[0].append(('BTCUSDT', 15, 801150, -1, 1, -3, (d0 + HR - 1000) // 10 ** 6, False, d0 + HR + 5, 4))        # hour 0's row received in hour 1
    h[23] = [('BTCUSDT', 20, 801160, -1, 1, -3, (d1 - 100) // 10 ** 6, False, d1 - 50, 5), ('BTCUSDT', 21, 801170, -1, 1, -3, (d1 - 10) // 10 ** 6, False, d1 + 5, 6)]
    return h


class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = self.tmp.name
        plant(self.root, P, 'trade', {23: [('BTCUSDT', 10, 801140, -1, 1, -3, (d0 - 2000) // 10 ** 6, False, d0 - 1, 1),
                                         ('BTCUSDT', 11, 801141, -1, 1, -3, (d0 - 1000) // 10 ** 6, False, d0 + 7, 2)]})
        plant(self.root, D, 'trade', trades())
        bt = {H: [] for H in range(24)}; bt[0] = [('BTCUSDT', 2831, -3, 7967190, -2, 7967180, -2, 1078, -3, (d0 + 2000) // 10 ** 6, d0 + 3 * 10 ** 9, 7)]
        plant(self.root, D, 'bookTicker', bt)
        fo = {H: [] for H in range(24)}; fo[5] = [('BTCUSDC', 'BUY', 804353, -1, 17, -3, (d0 + 5 * HR) // 10 ** 6, d0 + 5 * HR + 10 ** 9, 8),
                                                  ('XRPUSDT', 'SELL', 25, -1, 100, 0, (d0 + 5 * HR) // 10 ** 6, d0 + 5 * HR + 10 ** 9, 9)]   # XRP is not ours
        plant(self.root, D, 'forceOrder', fo)
        self.out = os.path.join(self.root, 'u'); self.rc = U.main([D, '--feed', self.root, '--out', self.out, '--workers', '2'])

    def tearDown(self):
        self.tmp.cleanup()

    def rows(self, kind, sym):
        with gzip.open(os.path.join(self.out, 'binance-futures', '%s_%s_%s.csv.gz' % (kind, sym, U.ymd(D))), 'rt') as f:
            return f.read().splitlines()

    def test_u1_trades_by_arrival_receipt_order_text(self):
        r = self.rows('trades', 'BTCUSDT')
        self.assertEqual(r[0], U.HEAD['trades'])
        ids = [x.split(',')[4] for x in r[1:]]
        self.assertEqual(ids, ['11', '12', '13', '15', '20'])                         # D-1's received in D first; seq restart kept in receipt order; 0/0 dropped; D+1's out
        self.assertEqual(r[2], 'binance-futures,BTCUSDT,%d,%d,12,sell,80114.4,0.007' % ((d0 + 10 ** 9) // 10 ** 6 * 1000, (d0 + 2 * 10 ** 9) // 1000))
        self.assertEqual(r[3].split(',')[6:], ['80114.3', '0.001'])

    def test_u2_book_ticker_E_and_text(self):
        r = self.rows('book_ticker', 'BTCUSDT')
        self.assertEqual(r[1], 'binance-futures,BTCUSDT,%d,%d,2.831,79671.9,79671.8,1.078' % ((d0 + 2000) // 10 ** 6 * 1000, (d0 + 3 * 10 ** 9) // 1000))
        self.assertEqual(len(self.rows('book_ticker', 'ETHUSDT')), 1)                # a coin with no row: the header alone

    def test_u3_liquidations_files(self):
        self.assertEqual(self.rows('liquidations', 'BTCUSDC')[1], 'binance-futures,BTCUSDC,%d,%d,,buy,80435.3,0.017' % ((d0 + 5 * HR) // 10 ** 6 * 1000, (d0 + 5 * HR + 10 ** 9) // 1000))
        self.assertEqual(len(self.rows('liquidations', 'BTCUSDT')), 1); self.assertEqual(len(self.rows('liquidations', 'ETHUSDT')), 1)
        self.assertFalse(os.path.exists(os.path.join(self.out, 'binance-futures', 'liquidations_ETHUSDC_%s.csv.gz' % U.ymd(D))))
        self.assertFalse(any('XRP' in n for n in os.listdir(os.path.join(self.out, 'binance-futures'))))

    def test_u4_receipt_and_refusals(self):
        self.assertEqual(self.rc, 0); rec = open(os.path.join(self.out, 'UNION_%s_%s.tsv' % (D, D))).read().splitlines()
        self.assertEqual(len(rec) - 1, len(os.listdir(os.path.join(self.out, 'binance-futures'))))
        with self.assertRaises(SystemExit):
            U.main([D, '--feed', self.root, '--out', self.out])                          # the day is complete: never again
        os.rename(os.path.join(self.root, 'sealed', 'day=%s' % D, 'trade', 'hour=07.parquet'), os.path.join(self.root, 'x'))
        with self.assertRaises(SystemExit):
            U.main([D, '--feed', self.root, '--out', os.path.join(self.root, 'u2'), '--workers', '1'])

    def test_u5_home_readers_parse(self):
        for mod, call in (('prod_reader_trades_v1', lambda R: R.build_pack('BTC', D, store=os.path.join(self.out, 'binance-futures'), packs=os.path.join(self.root, 'pk'))),
                          ('prod_reader_book_ticker_v2', lambda R: R.build_pack('BTCUSDT', D, store=os.path.join(self.out, 'binance-futures'), packs=os.path.join(self.root, 'pk')))):
            if CODE not in sys.path:
                sys.path.insert(0, CODE)
            s = importlib.util.spec_from_file_location(mod, os.path.join(CODE, mod + '.py')); R = importlib.util.module_from_spec(s); s.loader.exec_module(R)
            got = call(R)
            self.assertTrue(got is not None, mod)

    def test_u6_roster_header_only(self):
        ro = os.path.join(self.root, 'ROSTER.csv')
        open(ro, 'w').write('# a comment line\nrank,coin,binance_symbol,onboard_date\n1,BTC,BTCUSDT,2019-09-08\n2,OP,OPUSDT,2022-06-01\n')
        out = os.path.join(self.root, 'u6'); self.assertEqual(U.main([D, '--feed', self.root, '--out', out, '--workers', '1', '--roster', ro]), 0)
        for k in U.ROSTER_KINDS:
            p = os.path.join(out, 'binance-futures', '%s_OPUSDT_%s.csv.gz' % (k, U.ymd(D)))
            with gzip.open(p, 'rt') as f:
                lines = f.read().splitlines()
            self.assertEqual(len(lines), 1, k); self.assertTrue(lines[0].startswith('exchange,symbol,timestamp,local_timestamp'), k)
        self.assertEqual(open(os.path.join(out, 'NOT_RECORDED_%s.tsv' % D)).read().count('OPUSDT'), 6)
        self.assertIn('asks[24].amount', U.book25_header()); self.assertTrue(U.book25_header().endswith('bids[24].amount'))
        self.assertIn('local_timestamp,asks[0].price,asks[0].amount,bids[0].price,bids[0].amount,asks[1].price', U.book25_header())   # Seller' order
        rec = open(os.path.join(out, 'UNION_%s_%s.tsv' % (D, D))).read()
        self.assertIn('trades_OPUSDT_%s.csv.gz' % U.ymd(D), rec)

    def test_u7_chunks_per_day(self):
        self.assertTrue(os.path.isdir(os.path.join(self.out, 'chunks', D, '00')))                   # a root that keeps many days: chunks/<D>/<HH>
        self.assertFalse(os.path.isdir(os.path.join(self.out, 'chunks', '00')))


if __name__ == '__main__':
    unittest.main(verbosity=2)
