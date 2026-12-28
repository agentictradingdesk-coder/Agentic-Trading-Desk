"""D5 / O6 (FEED_SCOPE_ARCH_V1_6): the S11-S13 ratio blocks on the exact answers the Mac recorded 26 Oct (O6)."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code_v17_test'))
import feed_v16_blocks_ratios as R
B = R.B

S11 = '[{"symbol":"BTCUSDT","longAccount":"0.6999","longShortRatio":"2.3322","shortAccount":"0.3001","timestamp":1793014800000}]'
S12 = '[{"symbol":"BTCUSDT","longAccount":"0.6885","longShortRatio":"2.2103","shortAccount":"0.3115","timestamp":1793014800000}]'
S13 = '[{"buySellRatio":"1.5402","sellVol":"45.8100","buyVol":"70.5570","timestamp":1793014500000}]'
S13_TWO = ('[{"buySellRatio":"1.2793","sellVol":"83.3150","buyVol":"106.5880","timestamp":1793014200000},'
           '{"buySellRatio":"1.5402","sellVol":"45.8100","buyVol":"70.5570","timestamp":1793014500000}]')


def cols(stream): return [c[0] for c in B.BLOCKS[stream].columns]


class T(unittest.TestCase):
    def test_registered_beside_signed(self):
        for s in R.STREAMS: self.assertIn(s, B.BLOCKS)
        self.assertIn('topLongShort', B.BLOCKS)                     # the signed S9 block is still there, untouched
        self.assertEqual(B.BLOCKS['topLongShort'].subscribe.split('?')[0], 'REST GET /futures/data/topLongShortPositionRatio')

    def test_s11_exact(self):
        r, = R.parse_for_request('topLongShortAccount', S11, 'BTCUSDT')
        self.assertEqual(r, {'symbol': 'BTCUSDT', 'timestamp': 1793014800000, 'ratio_m': 23322, 'ratio_e': -4,
                             'long_acc_m': 6999, 'long_acc_e': -4, 'short_acc_m': 3001, 'short_acc_e': -4})
        self.assertEqual(sorted(r), sorted(cols('topLongShortAccount')))

    def test_s12_exact(self):
        r, = R.parse_for_request('globalLongShortAccount', S12, 'BTCUSDT')
        self.assertEqual((r['ratio_m'], r['ratio_e'], r['long_acc_m'], r['short_acc_m']), (22103, -4, 6885, 3115))
        self.assertEqual(B.undec(r['ratio_m'], r['ratio_e']), '2.2103')

    def test_s13_symbol_from_request(self):
        r, = R.parse_for_request('takerLongShort', S13, 'ETHUSDT')
        self.assertEqual(r, {'symbol': 'ETHUSDT', 'timestamp': 1793014500000, 'ratio_m': 15402, 'ratio_e': -4,
                             'buy_vol_m': 705570, 'buy_vol_e': -4, 'sell_vol_m': 458100, 'sell_vol_e': -4})
        self.assertEqual(B.undec(r['sell_vol_m'], r['sell_vol_e']), '45.8100')   # trailing zeros kept, byte for byte
        self.assertEqual(sorted(r), sorted(cols('takerLongShort')))
        rows = R.parse_for_request('takerLongShort', S13_TWO, 'ETHUSDT')
        self.assertEqual([x['timestamp'] for x in rows], [1793014200000, 1793014500000])

    def test_wrong_symbol_refused(self):
        with self.assertRaises(B.ParseError): R.parse_for_request('topLongShortAccount', S11, 'ETHUSDT')
        with self.assertRaises(B.ParseError): R.parse_for_request('takerLongShort', S13, '')
        with self.assertRaises(B.ParseError): R.parse_for_request('takerLongShort', S11.replace('longAccount', 'buyVol'), 'BTCUSDT')

    def test_bad_numbers_refused(self):
        with self.assertRaises(B.ParseError): R.parse_for_request('globalLongShortAccount', S12.replace('"2.2103"', '"2e0"'), 'BTCUSDT')
        with self.assertRaises(B.ParseError): R.parse_for_request('takerLongShort', S13.replace(',"timestamp":1793014500000', ''), 'BTCUSDT')
        with self.assertRaises(B.ParseError): R.parse_for_request('topLongShortAccount', S11.replace('"longShortRatio":"2.3322",', ''), 'BTCUSDT')
        with self.assertRaises(KeyError): R.parse_for_request('topLongShort', S11, 'BTCUSDT')

    def test_paths_and_key(self):
        for s in R.STREAMS:
            self.assertEqual(R.PATHS[s] % 'BTCUSDT', R.PATHS[s].replace('%s', 'BTCUSDT'))
            self.assertIn('period=5m&limit=1', R.PATHS[s])
            self.assertEqual(B.BLOCKS[s].key, ['symbol', 'timestamp'])
            self.assertEqual(R.EVENT_FIELD[s], 'timestamp')


if __name__ == '__main__':
    unittest.main()
