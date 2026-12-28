"""tests of feed_hl_v1 and the Hyperliquid blocks (LIVE4, 23 Oct 2026; P1b). Coin mapping, the meta fallback, the router (three channels,
ctx stamped with our receive ms, other channels and bad items counted, never fatal), exact decimals incl. the 24 h volume as text, the
int64 guard, the separate id-state file, and a sealed hour of each stream read back. Seconds; no network."""
import os, sys, json, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', 'tree', 'team', 'FEED', 'code')))   # V1.6: the signed library
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', 'code')))                                    # V1.6 (Live/feed): moved from tree/team/FEED/tests; the recorder's code by layer
import hl_l5_recorder as H, feed_v2_blocks as B, feed_v2_segment as S, feed_v2_seal as SL   # V1.6: H = the recorder's layer (it carries every name used below)
import pyarrow.parquet as pq
H10 = 1792663200 * 10**9

TRADE = {'channel': 'trades', 'data': [{'coin': 'BTC', 'side': 'A', 'px': '81360.0', 'sz': '0.08662', 'time': 1792663201000, 'hash': '0x5',
                                        'tid': 663154859107638, 'users': ['0xbuyer', '0xseller']}]}
CTX = {'channel': 'activeAssetCtx', 'data': {'coin': 'BTC', 'ctx': {'funding': '0.0000125', 'openInterest': '43814.79056', 'prevDayPx': '82808.0',
       'dayNtlVlm': '3076446133.0403013229', 'premium': '0.000048895', 'oraclePx': '81808.0', 'markPx': '81811.0', 'midPx': '81812.5',
       'impactPxs': ['81812.0', '81813.0'], 'dayBaseVlm': '37311.12345'}}}
BBO = {'channel': 'bbo', 'data': {'coin': 'BTC', 'time': 1792663201500, 'bbo': [{'px': '81812.0', 'sz': '3.66', 'n': 14}, None]}}
BOOK = {'channel': 'l2Book', 'data': {'coin': 'BTC', 'time': 1792663201500, 'levels': [[{'px': '81812.0', 'sz': '3.66', 'n': 14}, {'px': '81811.0', 'sz': '1', 'n': 2}],
                                                                                    [{'px': '81813.0', 'sz': '0.5', 'n': 1}]]}}


class Mapping(unittest.TestCase):
    def test_names(self):
        listed = {'BTC', 'kPEPE', 'ETH'}
        self.assertEqual(H.hl_name('BTCUSDT', listed), 'BTC'); self.assertEqual(H.hl_name('1000PEPEUSDT', listed), 'kPEPE')
        self.assertIsNone(H.hl_name('VETUSDT', listed))

    def test_meta_then_saved_then_none(self):
        d = tempfile.mkdtemp(); p = os.path.join(d, 'state', 'hl_coins.json')
        got, src = H.listed_coins(p, fetch=lambda: {'universe': [{'name': 'BTC'}, {'name': 'OLD', 'isDelisted': True}]})
        self.assertEqual((got, src), ({'BTC'}, 'meta'))
        def boom(): raise OSError('down')
        self.assertEqual(H.listed_coins(p, fetch=boom), ({'BTC'}, 'saved'))
        self.assertEqual(H.listed_coins(os.path.join(d, 'none.json'), fetch=boom), (set(), 'none'))

    def test_three_subscriptions_a_coin(self):
        self.assertEqual(len(H.subscriptions(['BTC', 'ETH'])), 8)


class Router(unittest.TestCase):
    def setUp(self):
        self.out = []; self.r = H.HLRouter(lambda s, row: self.out.append((s, row)))

    def test_three_channels(self):
        for m in (TRADE, CTX, BOOK, BBO): self.r.route('HL1', json.dumps(m), H10 + 5, 7, 1)
        self.assertEqual([s for s, _ in self.out], ['hl_trade', 'hl_ctx', 'hl_book', 'hl_bbo'])
        t = self.out[0][1]; self.assertEqual((t['px_m'], t['px_e'], t['sz_m'], t['sz_e'], t['buyer'], t['seller']), (813600, -1, 8662, -5, '0xbuyer', '0xseller'))
        c = self.out[1][1]; self.assertEqual(c['T'], (H10 + 5) // 10**6); self.assertEqual(c['day_ntl_vlm'], '3076446133.0403013229')
        self.assertEqual((c['funding_m'], c['funding_e']), (125, -7))
        b = self.out[2][1]; self.assertEqual((b['bid_px_m'], b['bid_n'], b['ask_sz_m']), ([818120, 818110], [14, 2], [5]))
        self.assertEqual(B.undec(b['bid_px_m'][0], b['bid_px_e'][0]), '81812.0')
        q = self.out[3][1]; self.assertEqual((q['bid_px_m'], q['bid_n'], q['ask_px_m'], q['ask_n']), (818120, 14, None, None))

    def test_frame_text_once_per_frame(self):                           # 23 Oct: 843 fills in one frame stored the text 843 times
        m = json.loads(json.dumps(TRADE)); m['data'] = [dict(m['data'][0], tid=i) for i in range(5)]; txt = json.dumps(m)
        self.r.route('HL1', txt, H10, 1, 9)
        raws = [r['raw'] for _, r in self.out]
        self.assertEqual(raws[0], txt.encode()); self.assertEqual(raws[1:], [None] * 4)
        self.assertEqual({r['frame_seq'] for _, r in self.out}, {9})
    def test_other_and_bad_are_counted(self):
        self.r.route('HL1', '{"channel":"subscriptionResponse","data":{}}', H10, 1, 1)
        self.r.route('HL1', '{"channel":"pong"}', H10, 1, 2)
        self.r.route('HL1', 'not json', H10, 1, 3)
        bad = json.loads(json.dumps(TRADE)); bad['data'][0]['side'] = 'X'; self.r.route('HL1', json.dumps(bad), H10, 1, 4)
        self.assertEqual(self.out, [])
        self.assertEqual((self.r.stats['other_subscriptionResponse'], self.r.stats['other_pong'], self.r.stats['bad_json'],
                          self.r.stats['parse_error_hl_trade']), (1, 1, 1, 1))

    def test_int64_guard_is_a_parse_error(self):
        with self.assertRaises(B.ParseError): B.dec('30764461330403013229')


class Store(unittest.TestCase):
    def test_own_id_state_file(self):
        root = tempfile.mkdtemp(); s = {'root': root, 'batch_s': 0.1, 'batch_bytes': 1 << 20, 'fsync_s': 1.0}
        rec = H.HLRecorder(s, ['BTC'], ws_url='ws://127.0.0.1:9')
        self.assertTrue(rec.writers.state_path.endswith('last_ids_hl.json'))

    def test_each_stream_seals_and_reads_back(self):
        root = tempfile.mkdtemp(); rows = []
        r = H.HLRouter(lambda s, row: rows.append((s, row)))
        for k, m in enumerate((TRADE, CTX, BOOK, BBO)): r.route('HL1', json.dumps(m), H10 + 1000 * 10**6 + k, 7, k)
        ws = {}
        for s, row in rows:
            w = ws.setdefault(s, S.SegmentWriter(root, s, fsync=lambda fd: None, clock_ns=lambda: H10 + 10**9)); w.add(row)
        for w in ws.values(): w.close()
        for s in H.STREAMS:
            o = SL.seal_hour(root, s, '2026102210', '{"s":1}', 'c0de', os.path.join(root, 'spill'))
            self.assertEqual(o['rows'], 1, s); self.assertEqual(pq.read_table(o['main']).num_rows, 1)


if __name__ == '__main__':
    unittest.main()
