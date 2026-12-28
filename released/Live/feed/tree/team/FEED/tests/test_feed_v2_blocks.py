"""tests of feed_v2_blocks + feed_v2_catalog (B1). Planted messages in the venues' documented shapes; seconds; no network."""
import os, sys, json, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_blocks as B, feed_v2_catalog as C

AGG = '{"stream":"btcusdt@aggTrade","data":{"e":"aggTrade","E":123456789,"s":"BTCUSDT","a":5933014,"p":"0.001","q":"100","f":100,"l":105,"T":123456785,"m":true}}'
TRADE = '{"e":"trade","E":1792665000123,"T":1792665000120,"s":"BTCUSDT","t":6789,"p":"108123.40","q":"0.010","X":"MARKET","m":false}'
FORCE = '{"e":"forceOrder","E":1568014460893,"o":{"s":"BTCUSDT","S":"SELL","o":"LIMIT","f":"IOC","q":"0.014","p":"9910","ap":"9910","X":"FILLED","l":"0.014","z":"0.014","T":1568014460893}}'
BT = '{"e":"bookTicker","u":400900217,"E":1568014460893,"T":1568014460891,"s":"BNBUSDT","b":"25.35190000","B":"31.21000000","a":"25.36520000","A":"40.66000000"}'
DEPTH = '{"e":"depthUpdate","E":123456789,"T":123456788,"s":"BTCUSDT","U":157,"u":160,"pu":149,"b":[["0.0024","10"]],"a":[["0.0026","100"],["0.0027","0"]]}'
MARK = '{"e":"markPriceUpdate","E":1562305380000,"s":"BTCUSDT","p":"11794.15000000","i":"11784.62659091","P":"11784.25641265","r":"0.00038167","T":1562306400000}'
TICKER = '{"e":"24hrTicker","E":1792748932685,"s":"BTCUSDT","p":"-216.40","P":"-0.264","w":"81588.18","c":"81607.40","Q":"0.008","o":"81823.80","h":"82145.00","l":"80888.90","v":"127112.044","q":"10370840056.58","O":1792662480000,"C":1792748932685,"F":8195388172,"L":8198164904,"n":2765945}'   # live 23 Oct 09:52Z
KOPEN = '{"e":"kline","E":1,"s":"BTCUSDT","k":{"t":0,"T":59999,"s":"BTCUSDT","i":"1m","f":100,"L":200,"o":"1","c":"2","h":"3","l":"0.5","v":"10","n":5,"x":false,"q":"20","V":"4","Q":"8","B":"0"}}'
KFIN = KOPEN.replace('"x":false', '"x":true')
OI = '{"openInterest":"10659.509","symbol":"BTCUSDT","time":1589437530011}'
LS = '{"symbol":"BTCUSDT","longShortRatio":"1.4342","longAccount":"0.5891","shortAccount":"0.4108","timestamp":"1583139600000"}'
DVOL = '{"jsonrpc":"2.0","method":"subscription","params":{"channel":"deribit_volatility_index.btc_usd","data":{"timestamp":1619777946007,"volatility":129.36,"index_name":"btc_usd"}}}'
SNAP = '{"lastUpdateId":1027024,"E":1589436922972,"T":1589436922959,"symbol":"BTCUSDT","bids":[["4.00000000","431.00000000"]],"asks":[["4.00000200","12.00000000"]]}'
HL_TRADE = '{"coin":"BTC","side":"A","px":"81360.0","sz":"0.08662","time":1792663201000,"hash":"0x5","tid":663154859107638,"users":["0xb","0xs"]}'
HL_CTX = ('{"coin":"BTC","ctx":{"funding":"0.0000125","openInterest":"43814.79056","prevDayPx":"82808.0","dayNtlVlm":"3076446133.0403013229",'
          '"premium":"0.000048895","oraclePx":"81808.0","markPx":"81811.0","midPx":"81812.5","impactPxs":["81812.0","81813.0"],"dayBaseVlm":"37311.1"}}')
HL_BOOK = '{"coin":"BTC","time":1792663201500,"levels":[[{"px":"81812.0","sz":"3.66","n":14}],[{"px":"81813.0","sz":"0.5","n":1}]]}'
HL_BBO = '{"coin":"BTC","time":1792663201500,"bbo":[{"px":"81812.0","sz":"3.66","n":14},{"px":"81813.0","sz":"0.5","n":1}]}'
SAMPLES = {'hl_trade': HL_TRADE, 'hl_ctx': HL_CTX, 'hl_book': HL_BOOK, 'hl_bbo': HL_BBO, 'aggTrade': AGG, 'trade': TRADE, 'forceOrder': FORCE, 'bookTicker': BT, 'depth': DEPTH, 'markPrice': MARK, 'ticker': TICKER, 'kline1m': KFIN,
           'openInterest': OI, 'topLongShort': LS, 'dvol': DVOL, 'depthSnapshot': SNAP}


class Dec(unittest.TestCase):
    def test_roundtrip(self):
        for t in ['0.001', '100', '108123.40', '0.010', '-0.5', '0', '25.35190000', '0.00038167', '129.36', '1000000', '0.000000000000000001']:
            self.assertEqual(B.undec(*B.dec(t)), t, t)
    def test_values(self):
        self.assertEqual(B.dec('65432.10'), (6543210, -2)); self.assertEqual(B.dec('7'), (7, 0)); self.assertEqual(B.dec('-0.5'), (-5, -1))
    def test_refused(self):
        for t in ['', '1e-5', 'abc', '1.2.3', ' ', 'NaN', '0.0000000000000000001']:
            self.assertRaises(B.ParseError, B.dec, t)


class Blocks(unittest.TestCase):
    def test_every_block_has_a_sample(self):
        self.assertEqual(set(SAMPLES), set(B.BLOCKS))
    def test_rows_have_exactly_the_columns(self):
        for s, raw in SAMPLES.items():
            rows = B.parse(s, raw); self.assertEqual(len(rows), 1, s)
            self.assertEqual(set(rows[0]), set(c[0] for c in B.BLOCKS[s].columns), s)
    def test_no_float_in_any_row(self):
        for s, raw in SAMPLES.items():
            for v in B.parse(s, raw)[0].values():
                vals = v if isinstance(v, list) else [v]
                self.assertFalse(any(isinstance(x, float) for x in vals), s)
    def test_agg_values(self):
        r = B.parse('aggTrade', AGG)[0]
        self.assertEqual((r['symbol'], r['a'], r['p_m'], r['p_e'], r['q_m'], r['q_e'], r['f'], r['l'], r['T'], r['m']), ('BTCUSDT', 5933014, 1, -3, 100, 0, 100, 105, 123456785, True))
    def test_trade_keeps_trailing_zero(self):
        r = B.parse('trade', TRADE)[0]; self.assertEqual(B.undec(r['p_m'], r['p_e']), '108123.40'); self.assertEqual(r['X'], 'MARKET')
    def test_force_side_and_times(self):
        r = B.parse('forceOrder', FORCE)[0]; self.assertEqual((r['S'], r['T'], r['E'], r['z_m'], r['z_e']), ('SELL', 1568014460893, 1568014460893, 14, -3))
        self.assertRaises(B.ParseError, B.parse, 'forceOrder', FORCE.replace('"SELL"', '"XX"'))
    def test_depth_levels(self):
        r = B.parse('depth', DEPTH)[0]
        self.assertEqual((r['pu'], r['b_px_m'], r['b_px_e'], r['a_q_m']), (149, [24], [-4], [100, 0]))
    def test_kline_open_not_recorded(self):
        self.assertEqual(B.parse('kline1m', KOPEN), []); self.assertEqual(B.parse('kline1m', KFIN)[0]['n'], 5)
    def test_dvol_number_kept_exact(self):
        r = B.parse('dvol', DVOL)[0]; self.assertEqual(B.undec(r['vol_m'], r['vol_e']), '129.36')
    def test_ls_timestamp_text(self):
        self.assertEqual(B.parse('topLongShort', LS)[0]['timestamp'], 1583139600000)
    def test_missing_field(self):
        self.assertRaises(B.ParseError, B.parse, 'aggTrade', AGG.replace('"a":5933014,', ''))
    def test_keys_are_columns(self):
        for b in B.BLOCKS.values(): self.assertTrue(all(k in [c[0] for c in b.columns] for k in b.key))


class Fields(unittest.TestCase):
    """R4 (LAB1 B1 MUST): a full documented message has NO field that is neither kept nor listed as dropped."""
    def test_full_messages_have_no_unlisted_field(self):
        for s, raw in SAMPLES.items():
            d = B.loads(raw); items = d if isinstance(d, list) else [d]
            for it in items: self.assertEqual(B.unlisted(s, it), [], s)
    def test_a_new_field_is_seen(self):
        d = B.loads(AGG.replace('"m":true', '"m":true,"nq":"5"')); self.assertEqual(B.unlisted('aggTrade', d), ['nq'])
        d = B.loads(FORCE.replace('"T":1568014460893}', '"T":1568014460893,"zz":1}')); self.assertEqual(B.unlisted('forceOrder', d), ['o.zz'])
    def test_kline_keeps_first_last_trade_ids(self):
        r = B.parse('kline1m', KFIN)[0]; self.assertEqual((r['f'], r['L']), (100, 200))
    def test_every_block_lists_e_or_has_none(self):
        for b in B.BLOCKS.values():
            if b.venue == 'binance-futures' and not b.subscribe.startswith('REST'): self.assertIn('e', b.dropped, b.stream)


class Catalog(unittest.TestCase):
    def test_check_equal_and_differs(self):
        d = tempfile.mkdtemp(); p = os.path.join(d, 'CATALOG_V1.tsv')
        self.assertEqual(C.main([p]), 0); self.assertEqual(C.main(['--check', p]), 0)
        open(p, 'a').write('x\n'); self.assertEqual(C.main(['--check', p]), 1)
    def test_no_float_types(self):
        for r in C.rows()[1:]: self.assertNotIn(r[4], ('float', 'double', 'float32', 'float64'), r)
    def test_dropped_fields_in_catalog(self):
        rows = [r for r in C.rows()[1:] if r[0] == 'kline1m' and r[4] == 'DROPPED']; self.assertEqual(sorted(r[5] for r in rows), ['e', 'k.B', 'k.i', 'k.s', 'k.x'])
    def test_every_column_once_per_stream(self):
        seen = set()
        for r in C.rows()[1:]:
            self.assertNotIn((r[0], r[3]), seen); seen.add((r[0], r[3]))

    def test_ticker_exact(self):                                         # 23 Oct: the last traded price c, every field kept exactly
        r = B.parse('ticker', TICKER)[0]
        self.assertEqual((r['c_m'], r['c_e'], r['Q_m'], r['Q_e'], r['p_m'], r['p_e']), (8160740, -2, 8, -3, -21640, -2))
        self.assertEqual((r['q_m'], r['q_e'], r['F'], r['L'], r['n'], r['E']), (1037084005658, -2, 8195388172, 8198164904, 2765945, 1792748932685))
        self.assertEqual(B.undec(r['c_m'], r['c_e']), '81607.40')


if __name__ == '__main__': unittest.main()
