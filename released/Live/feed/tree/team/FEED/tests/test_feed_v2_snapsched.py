"""tests of the scheduled depth snapshot (LIVE4, 23 Oct 2026; read_book25 needs a book base for every coin): the first round reaches every
coin within first_s, then every period_s each; a pause never fires a burst; a scheduled ask carries src rest_snapshot_sched and no RESYNC
mark; an ask in flight is not repeated. Seconds; no network."""
import os, sys, json, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_rest as RS


class Lane(object):
    def __init__(self): self.asks = []
    def submit(self, kind, path, cb): self.asks.append((kind, path, cb))


class Schedule(unittest.TestCase):
    def test_first_round_then_period(self):
        syms = ['C%02d' % i for i in range(84)]; s = RS.SnapSchedule(syms, 1000.0, 3600.0, 300.0)
        got = []
        for t in range(0, 301, 1): got += s.due(1000.0 + t)
        self.assertEqual(sorted(got), sorted(syms))                             # every coin within the first 300 s
        self.assertEqual(s.due(1000.0 + 301 + 3000), [])                        # nothing again before its period
        self.assertEqual(len(s.due(1000.0 + 300 + 3600)), 84)

    def test_pause_never_bursts(self):
        s = RS.SnapSchedule(['A', 'B'], 0.0, 100.0, 10.0)
        self.assertEqual(len(s.due(10_000.0)), 2)
        self.assertEqual(s.due(10_050.0), [])                                   # next = now + period, not the missed rounds


class Asks(unittest.TestCase):
    def test_scheduled_ask_no_mark_own_src(self):
        lane = Lane(); rows = []; marks = []
        d = RS.DepthResync(lane, rows.extend, on_mark=lambda *a: marks.append(a))
        self.assertTrue(d.scheduled('BTCUSDT')); self.assertFalse(d.scheduled('BTCUSDT'))   # in flight: not repeated
        self.assertEqual(marks, [])
        kind, path, cb = lane.asks[0]; self.assertIn('limit=1000', path)
        body = json.dumps({'lastUpdateId': 5, 'E': 1, 'T': 1, 'bids': [['1.5', '2']], 'asks': [['1.6', '3']]})
        cb(200, body, {'resp_recv_ns': 10, 'resp_recv_mono_ns': 1, 'req_sent_ns': 9, 'used_weight': 20})
        self.assertEqual(rows[0]['src'], 'rest_snapshot_sched'); self.assertEqual(d.scheduled_asked, 1)
        d.broken('ETHUSDT', 1, 3)
        self.assertEqual(marks[0][0], 'RESYNC')


if __name__ == '__main__':
    unittest.main()
