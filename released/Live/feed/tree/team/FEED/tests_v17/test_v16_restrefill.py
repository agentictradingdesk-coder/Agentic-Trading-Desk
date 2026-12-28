"""V1_6 s6: kline, ratio and DVOL REST refills on planted answers (shapes as documented by Binance and Deribit)."""
import json, os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code_v17_test'))
import feed_v16_restrefill as F

H = 1793008800 * 1000          # 2026-10-26 10:00Z in ms
NOW_NS = (H + 2 * 3600 * 1000) * 10**6


def kl(t, o='65000.1'):
    return [t, o, '65010.0', '64990.5', '65001.2', '12.345', t + 59999, '802345.67', 1234, '6.100', '396500.00', '0']


class Kline(unittest.TestCase):
    def test_fills_missing_minutes_exact(self):
        have = [t for t in F.expected(H, 60000) if t not in (H + 60000 * 5, H + 60000 * 6)]
        urls = []
        def get(u): urls.append(u); return [kl(H + 60000 * 5), kl(H + 60000 * 6, '65000.10')]
        r = F.kline_refill('BTCUSDT', H, have, get, clock_ns=lambda: NOW_NS)
        self.assertEqual(urls, ['/fapi/v1/klines?symbol=BTCUSDT&interval=1m&startTime=%d&endTime=%d&limit=1500' % (H + 300000, H + 420000 - 1)])
        self.assertEqual([x['t_open'] for x in r['rows']], [H + 300000, H + 360000])
        x = r['rows'][1]
        self.assertEqual((x['o_m'], x['o_e'], x['v_m'], x['n'], x['E'], x['src'], x['recv_wall_ns'], x['feed_known_ns']),
                         (6500010, -2, 12345, 1234, None, 'kline_rest_fill', None, NOW_NS))
        self.assertEqual((r['unfillable'], r['open']), ([], []))

    def test_not_returned_is_rest_missing_and_error_stays_open(self):
        have = F.expected(H, 60000)[:-1]
        self.assertEqual(F.kline_refill('BTCUSDT', H, have, lambda u: [], clock_ns=lambda: NOW_NS)['unfillable'], [(H + 59 * 60000, 'rest_missing')])
        def bad(u): raise F.HttpError(429)
        r = F.kline_refill('BTCUSDT', H, have, bad); self.assertEqual((r['open'], r['unfillable']), ([H + 59 * 60000], []))   # an error is retried, never rest_missing

    def test_open_candle_not_kept(self):
        have = F.expected(H, 60000)[:-1]
        r = F.kline_refill('BTCUSDT', H, have, lambda u: [kl(H + 59 * 60000)], clock_ns=lambda: (H + 59 * 60000 + 30000) * 10**6)
        self.assertEqual((r['rows'], r['unfillable']), ([], [(H + 59 * 60000, 'rest_missing')]))

    def test_nothing_missing_no_request(self):
        def boom(u): raise AssertionError('asked')
        self.assertEqual(F.kline_refill('BTCUSDT', H, F.expected(H, 60000), boom)['rows'], [])


class Ratio(unittest.TestCase):
    def test_taker_history_symbol_from_request(self):
        have = [t for t in F.expected(H, 300000) if t != H + 600000]
        ans = [{'buySellRatio': '1.5402', 'sellVol': '45.8100', 'buyVol': '70.5570', 'timestamp': H + 600000},
               {'buySellRatio': '1.1', 'sellVol': '1', 'buyVol': '1.1', 'timestamp': H + 900000}]
        urls = []
        def get(u): urls.append(u); return ans
        r = F.ratio_refill('takerLongShort', 'ETHUSDT', H, have, get, now_ms=H, clock_ns=lambda: NOW_NS)
        self.assertEqual(urls, ['/futures/data/takerlongshortRatio?symbol=ETHUSDT&period=5m&startTime=%d&endTime=%d&limit=500' % (H + 600000, H + 600000)])
        (x,) = r['rows']
        self.assertEqual((x['symbol'], x['timestamp'], x['ratio_m'], x['src']), ('ETHUSDT', H + 600000, 15402, 'ratio_hist'))

    def test_signed_s10_and_wrong_symbol(self):
        have = F.expected(H, 300000)[1:]
        ans = [{'symbol': 'BTCUSDT', 'longShortRatio': '2.1', 'longAccount': '0.6774', 'shortAccount': '0.3226', 'timestamp': H}]
        r = F.ratio_refill('topLongShort', 'BTCUSDT', H, have, lambda u: ans, now_ms=H)
        self.assertEqual([x['timestamp'] for x in r['rows']], [H])
        self.assertRaises(F.B.ParseError, F.ratio_refill, 'topLongShort', 'ETHUSDT', H, have, lambda u: ans, now_ms=H)

    def test_beyond_30_days(self):
        r = F.ratio_refill('topLongShortAccount', 'BTCUSDT', H, [], lambda u: 1 / 0, now_ms=H + 31 * 86400 * 1000)
        self.assertEqual(len(r['unfillable']), 12)


class Dvol(unittest.TestCase):
    def test_pages_exact_and_dedupe(self):
        have = [t for t in F.expected(H, 1000) if not (H + 5000 <= t <= H + 8000)]
        pages = {H + 8000: '{"result":{"data":[[%d,45.10,45.2,45.0,45.15],[%d,45.15,45.15,45.15,45.15]],"continuation":%d}}' % (H + 7000, H + 8000, H + 7000),
                 H + 7000: '{"result":{"data":[[%d,45.1,45.1,45.1,45.1],[%d,45.0,45.0,45.0,45.00],[%d,1,1,1,1]],"continuation":null}}' % (H + 5000, H + 6000, H + 7000)}
        def get(u): return pages[int(u.split('end_timestamp=')[1].split('&')[0])]
        r = F.dvol_refill('BTC', H, have, get, clock_ns=lambda: NOW_NS)
        self.assertEqual([x['timestamp'] for x in r['rows']], [H + 5000, H + 6000, H + 7000, H + 8000])
        x = r['rows'][2]
        self.assertEqual((x['index_name'], x['open_m'], x['open_e'], x['close_m'], x['close_e'], x['src']), ('btc_usd', 4510, -2, 4515, -2, 'dvol_rest_ohlc'))
        self.assertEqual(r['rows'][1]['close_e'], -2)                           # '45.00' kept with its two decimals


    def test_b10_hour_boundary_candles(self):               # V1.7 B10 closure fixture (Codex round 2)
        import calendar
        t1 = calendar.timegm((2025, 12, 1, 23, 59, 59)) * 1000; t2 = t1 + 1000            # 23:59:59 and 2 Dec 00:00:00
        body = '{"result":{"data":[[%d,10,14,8,12],[%d,12,16,9,15]],"continuation":null}}' % (t1, t2)
        h23 = calendar.timegm((2025, 12, 1, 23, 0, 0)) * 1000; h00 = h23 + 3600 * 1000
        r23 = F.dvol_refill('BTC', h23, [t for t in F.expected(h23, 1000) if t != t1], lambda u: body, clock_ns=lambda: 77)
        r00 = F.dvol_refill('BTC', h00, [t for t in F.expected(h00, 1000) if t != t2], lambda u: body, clock_ns=lambda: 78)
        (a,), (b,) = r23['rows'], r00['rows']                                               # each candle in its own source hour only
        ohlc = lambda r: tuple(F.B.undec(r[k + '_m'], r[k + '_e']) for k in ('open', 'high', 'low', 'close'))
        self.assertEqual((a['timestamp'], ohlc(a)), (t1, ('10', '14', '8', '12')))
        self.assertEqual((b['timestamp'], ohlc(b)), (t2, ('12', '16', '9', '15')))
        for r, k in ((a, 77), (b, 78)):
            self.assertEqual((r['src'], r['recv_wall_ns'], r['feed_known_ns']), ('dvol_rest_ohlc', None, k))   # null live receipt, check time
        self.assertEqual((r23['unfillable'], r00['unfillable'], r23['open']), ([], [], []))


if __name__ == '__main__':
    unittest.main()
