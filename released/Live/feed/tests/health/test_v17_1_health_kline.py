"""V1_7_1 health fix (26 Oct 14:06Z live false RED): kline1m liveness on connection frames, not rows. The recorder writes a kline row
only when a bar closes (once a minute) while frames arrive every 250 ms; a rows rule gave STREAM DEAD RED every minute."""
import calendar, os, shutil, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tree', 'team', 'FEED', 'code_v17_test'))   # V1.4: the released V1.6 table (the control)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'code'))                                      # V1.4: the home's code/
import hc_l5_process as HP, feed_v16_health as H16, hc_l3_table as H1, fd_pulse as PU          # V1.4 names (H1 was feed_v17_1_health)

T0 = calendar.timegm((2026, 10, 26, 14, 10, 0))


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='hk171_'); self.root = os.path.join(self.d, 'feed'); self.hd = os.path.join(self.root, 'health')
        os.makedirs(self.hd); self.saved = HP.H

    def tearDown(self):
        HP.H = self.saved; shutil.rmtree(self.d)

    def run_kline(self, table, frames_move):
        """130 s of pulses: kline rows only every 60 s (bar close), frames every pulse when frames_move; -> the status at each cycle."""
        HP.H = table
        h = HP.Health(self.root, os.path.join(self.d, 'out_%s' % table.__name__), {'FEED-A': self.hd}, clock_fn=lambda: 3.0)
        seen = {}
        for k in range(0, 130, 5):
            st = {'kline1m': {'frames': (100 + 20 * k) if frames_move else 100, 'rows': 84 * (k // 60)}}
            PU.write_pulse(self.hd, 'FEED-A', 1, 'e1', st, now_ns=(T0 + k - 1) * 10**9)
            seen[k] = h.cycle(T0 + k)['streams']['FEED-A/kline1m']['status']
        return seen

    def test_table_changes_kline_only(self):
        diff = {s for s in H16.STREAMS if H16.STREAMS[s] != H1.STREAMS[s]}
        self.assertEqual(diff, {'kline1m'}); self.assertEqual(H1.STREAMS['kline1m'], ('periodic', 10, 'frames'))

    def test_frames_flowing_rows_per_minute_is_green(self):
        seen = self.run_kline(H1, frames_move=True)
        self.assertEqual(set(seen.values()), {'GREEN'}, seen)

    def test_frames_stopped_is_red(self):                 # the fix must still catch a dead kline connection: AMBER after 10 s, RED after 30 s
        seen = self.run_kline(H1, frames_move=False)
        self.assertEqual(seen[10], 'GREEN'); self.assertEqual(seen[15], 'AMBER'); self.assertEqual(seen[35], 'RED')

    def test_old_rule_gave_the_false_red(self):          # control: the released table on the same live-like input
        seen = self.run_kline(H16, frames_move=True)
        self.assertIn('RED', seen.values())


if __name__ == '__main__':
    unittest.main()
