"""tests of planned and found downtime (LIVE4, 23 Oct 2026; the owner 06:45Z: log each downtime with start, end and reason): 'downtime'
opens one with a reason and a DOWNTIME begin mark, refuses a second; the next start closes it (end mark with seconds, file renamed); with
none open, a gap since the last health row is marked unplanned; a short gap is not. Seconds; no network."""
import os, sys, json, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code'))
import feed_v2_main as M, feed_v2_marks as MK, feed_v2_read as RD
T0 = 1792743600 * 10**9                                         # 2026-10-23T08:20:00Z


def marks(root): return RD.read_marks(root, '2026-10-23', kinds=['DOWNTIME'])


class Downtime(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(); self.s = {'root': self.root}

    def test_planned_open_then_closed_at_start(self):
        M.cmd_downtime(self.s, 'macOS 27.0.1 update', clock_ns=lambda: T0)
        with self.assertRaises(FileExistsError): M.cmd_downtime(self.s, 'again', clock_ns=lambda: T0)
        why = M.close_downtime(self.root, MK.Marks(self.root, clock_ns=lambda: T0 + 900 * 10**9), clock_ns=lambda: T0 + 900 * 10**9)
        self.assertEqual(why, 'end planned: macOS 27.0.1 update; down 900 s')
        m = marks(self.root); self.assertEqual([x['detail'] for x in m], ['begin planned: macOS 27.0.1 update', why])
        self.assertFalse(os.path.exists(os.path.join(self.root, 'state', M.DOWNTIME_OPEN)))
        self.assertTrue(any(n.startswith('downtime_closed_') for n in os.listdir(os.path.join(self.root, 'state'))))

    def test_reason_required(self):
        with self.assertRaises(M.SettingsError): M.cmd_downtime(self.s, '')

    def health(self, utc):
        d = os.path.join(self.root, 'health'); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'health_2026-10-23.jsonl'), 'a') as f: f.write(json.dumps({'utc': utc}) + '\n')

    def test_unplanned_gap_marked(self):
        self.health('2026-10-23T08:20:00Z')
        why = M.close_downtime(self.root, MK.Marks(self.root, clock_ns=lambda: T0 + 600 * 10**9), clock_ns=lambda: T0 + 600 * 10**9)
        self.assertTrue(why.startswith('end unplanned') and 'down about 600 s' in why, why)

    def test_short_gap_not_marked(self):
        self.health('2026-10-23T08:20:00Z')
        self.assertIsNone(M.close_downtime(self.root, MK.Marks(self.root), clock_ns=lambda: T0 + 30 * 10**9))
        self.assertEqual(marks(self.root), [])


if __name__ == '__main__':
    unittest.main()
