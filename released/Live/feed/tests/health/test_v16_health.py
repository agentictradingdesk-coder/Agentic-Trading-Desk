"""T41 / E29 / E38 / T28 parts (FEED_SCOPE_ARCH_V1_6, B06, C04): clock limits, liveness, lag meanings, dwell and recovery, reducer."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'code'))   # V1.4: the home's code/
import hc_l3_table as H                                                   # V1.4: the one health table (was feed_v16_health)


class T(unittest.TestCase):
    def test_e29_clock_boundaries(self):
        got = [H.NAMES[H.clock_level(x, 10)] for x in (50.000, 50.001, 250.000, 250.001, 300, -300)]
        self.assertEqual(got, ['GREEN', 'AMBER', 'AMBER', 'RED', 'RED', 'RED'])
        self.assertEqual(H.clock_level(0, 6 * 60), H.AMBER)
        self.assertEqual(H.clock_level(0, 31 * 60), H.RED)
        self.assertEqual(H.clock_level(None, None), H.RED)

    def test_quiet_and_polls(self):
        self.assertEqual(H.liveness_level('forceOrder', 5), H.GREEN)      # pings within the window: a quiet hour is fine
        self.assertEqual(H.liveness_level('openInterest', 30), H.GREEN)
        self.assertEqual(H.liveness_level('openInterest', 61), H.AMBER)
        self.assertEqual(H.liveness_level('openInterest', 121), H.RED)
        self.assertEqual(H.liveness_level('topLongShort', 599), H.GREEN)
        self.assertEqual(H.liveness_level('trade', 10), H.GREEN)
        self.assertEqual(H.liveness_level('trade', 10.1), H.AMBER)
        self.assertEqual(H.liveness_level('trade', 30.1), H.RED)

    def test_b06_forceorder_frame_window(self):           # V1.7 B06 closure: boundaries just below, at, just above, and recovery
        got = [H.NAMES[H.liveness_level('forceOrder', x)] for x in (119.9, 120, 120.1, 359.9, 360, 360.1)]
        self.assertEqual(got, ['GREEN', 'GREEN', 'AMBER', 'AMBER', 'AMBER', 'RED'])
        t = H.Tracker(0)
        for now, since in ((0, 5), (100, 105), (400, 361), (405, 3), (464, 2), (465, 1)):   # no rows ever; frames stop, then return
            lvl = t.update(now, H.liveness_level('forceOrder', since))
        self.assertEqual(lvl, H.GREEN)                                                 # 60 s clear after the frames came back
        t2 = H.Tracker(0); t2.update(400, H.RED); self.assertEqual(t2.update(459, H.GREEN), H.RED)   # 59 s clear: still RED

    def test_lag_meanings(self):
        self.assertEqual(H.lag_level('kline1m', 63.6), H.GREEN)          # bar age is never network lag
        self.assertEqual(H.lag_level('ticker', 2.55), H.AMBER)
        self.assertEqual(H.lag_level('trade', 0.5), H.GREEN)
        self.assertEqual(H.write_lag_level(2000), H.RED)                   # a 2 s queue backlog is WRITE LAG
        self.assertEqual(H.write_lag_level(250), H.GREEN)
        self.assertEqual(H.write_lag_level(251), H.AMBER)

    def test_dwell_and_recovery(self):
        t = H.Tracker(60)
        self.assertEqual(t.update(0, H.AMBER), H.GREEN)
        self.assertEqual(t.update(59, H.AMBER), H.GREEN)
        self.assertEqual(t.update(60, H.AMBER), H.AMBER)      # enters after its dwell
        self.assertEqual(t.update(65, H.GREEN), H.AMBER)
        self.assertEqual(t.update(124, H.GREEN), H.AMBER)
        self.assertEqual(t.update(125, H.GREEN), H.GREEN)     # leaves after 60 s clear
        u = H.Tracker(0)
        self.assertEqual(u.update(0, H.RED), H.RED)
        self.assertEqual(u.update(10, H.AMBER), H.RED)
        self.assertEqual(u.update(70, H.AMBER), H.AMBER)      # RED -> AMBER after 60 s below RED
        self.assertEqual(u.update(75, H.GREEN), H.AMBER)
        self.assertEqual(u.update(135, H.GREEN), H.GREEN)

    def test_flap_inside_dwell_never_enters(self):
        t = H.Tracker(60)
        for s in range(0, 600, 30):
            t.update(s, H.AMBER if (s // 30) % 2 == 0 else H.GREEN)
        self.assertEqual(t.level, H.GREEN)

    def test_reducer(self):
        self.assertEqual(H.reduce([]), H.GREEN)
        self.assertEqual(H.reduce([H.AMBER, H.RED, H.GREEN]), H.RED)


if __name__ == '__main__':
    unittest.main()
