"""D5 / V1_6 2.3: the ratio poller twin on a fake lane (no network)."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code_v17_test'))
import feed_v16_pollers as P

S13 = '[{"buySellRatio":"1.5402","sellVol":"45.8100","buyVol":"70.5570","timestamp":1793014500000}]'
S11 = '[{"symbol":"BTCUSDT","longAccount":"0.6999","longShortRatio":"2.3322","shortAccount":"0.3001","timestamp":1793014800000}]'
META = {'req_sent_ns': 1, 'resp_recv_ns': 2, 'resp_recv_mono_ns': 3, 'used_weight': 7}


def meta_cols(m): return {'recv_wall_ns': m['resp_recv_ns'], 'req_sent_ns': m['req_sent_ns'], 'used_weight': m['used_weight']}


class Lane(object):
    def __init__(self): self.sent = []
    def submit(self, kind, path, cb, episode=False): self.sent.append((kind, path, cb)); return True


class T(unittest.TestCase):
    def setUp(self):
        self.lane = Lane(); self.out = []
        self.ps = P.make_ratio_pollers(self.lane, lambda s, r: self.out.append((s, r)), {'ls_period_s': 300}, meta_cols)

    def test_paths_kind_period(self):
        self.ps[2].due(0.0, ['BTCUSDT', 'ETHUSDT'])
        self.assertEqual([(k, p) for k, p, _ in self.lane.sent],
                         [('ls', '/futures/data/takerlongshortRatio?symbol=BTCUSDT&period=5m&limit=1'),
                          ('ls', '/futures/data/takerlongshortRatio?symbol=ETHUSDT&period=5m&limit=1')])
        self.ps[2].due(299.0, ['BTCUSDT']); self.assertEqual(len(self.lane.sent), 2)       # not due yet

    def test_s13_row_gets_request_symbol(self):
        self.ps[2].due(0.0, ['ETHUSDT']); self.lane.sent[0][2](200, S13, META)
        (s, r), = self.out
        self.assertEqual((s, r['symbol'], r['ratio_m'], r['src'], r['recv_wall_ns'], r['used_weight']), ('takerLongShort', 'ETHUSDT', 15402, 'rest_poll', 2, 7))
        self.assertEqual(r['raw'], S13.encode())

    def test_wrong_symbol_dropped_and_counted(self):
        self.ps[0].due(0.0, ['ETHUSDT']); self.lane.sent[0][2](200, S11, META)
        self.assertEqual(self.out, []); self.assertEqual(self.ps[0].stats['parse_error'], 1)

    def test_inflight_and_http(self):
        p = self.ps[1]; p.due(0.0, ['BTCUSDT']); p.due(300.0, ['BTCUSDT'])
        self.assertEqual((len(self.lane.sent), p.stats['skipped_inflight']), (1, 1))
        self.lane.sent[0][2](429, '', META); self.assertEqual(p.stats['http_429'], 1)
        p.due(600.0, ['BTCUSDT']); self.assertEqual(len(self.lane.sent), 2)                  # freed after the answer

    def test_budget(self):
        self.assertEqual(P.data_requests_per_5m(84, 300, 300), 336)
        self.assertEqual(P.check_budget(84, 300, 300), 336)
        self.assertRaises(ValueError, P.check_budget, 84, 300, 60)                          # 84 + 3*84*5 = 1344: refused


if __name__ == '__main__':
    unittest.main()
