"""F3 (rulings record 115e07c5): phone only for RED held 5 min, a process down at once, one daily summary."""
import os, shutil, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'code_v17_test'))
import feed_v16_phone as P, feed_v16_health as H

LAG = ('LAG', 'FEED-A', 'aggTrade'); DOWN = ('PROCESS DOWN', 'FEED-B')


class T(unittest.TestCase):
    def setUp(self): self.d = tempfile.mkdtemp(prefix='ph16_'); self.g = P.PhoneGate(self.d)
    def tearDown(self): shutil.rmtree(self.d)

    def test_red_needs_5_minutes(self):
        self.assertEqual(self.g.update(0, {LAG: H.RED}), [])
        self.assertEqual(self.g.update(295, {LAG: H.RED}), [])
        (k, t), = self.g.update(300, {LAG: H.RED}); self.assertEqual(k, 'RED')
        self.assertEqual(self.g.update(305, {LAG: H.RED}), [])                         # once per episode
        (k, t), = self.g.update(400, {LAG: H.AMBER}); self.assertEqual((k, 'AMBER' in t), ('CLEARED', True))

    def test_short_red_and_amber_never_sent(self):
        self.g.update(0, {LAG: H.RED}); self.g.update(200, {LAG: H.AMBER}); self.g.update(250, {LAG: H.RED})
        self.assertEqual(self.g.update(500, {LAG: H.RED}), [])                         # the 5 minutes restart after a drop
        self.assertEqual(self.g.update(10**6, {('CLOCK',): H.AMBER}), [])
        self.assertFalse(os.path.exists(os.path.join(self.d, 'PHONE_OUTBOX.tsv')))

    def test_process_down_at_once(self):
        (k, t), = self.g.update(0, {DOWN: H.RED}); self.assertIn('PROCESS DOWN/FEED-B', t)
        self.assertEqual(open(os.path.join(self.d, 'PHONE_OUTBOX.tsv')).read().count('\n'), 2)

    def test_summary(self):
        a = os.path.join(self.d, 'alerts.tsv')
        open(a, 'w').write('utc\talert\tfrom\tto\tline\n'
                           '2026-10-26T01:00:00Z\tLAG/FEED-A/trade\tGREEN\tAMBER\tSTART\n'
                           '2026-10-26T01:01:00Z\tLAG/FEED-A/trade\tAMBER\tRED\tSTART\n'
                           '2026-10-26T01:09:00Z\tLAG/FEED-A/trade\tRED\tGREEN\tEND\n'
                           '2026-10-26T02:00:00Z\tCLOCK\tGREEN\tAMBER\tSTART\n')
        self.assertEqual(self.g.daily_summary('2026-10-26', a), 'FEED 2026-10-26: 2 alert episodes, 1 reached RED: LAG/FEED-A/trade')


if __name__ == '__main__':
    unittest.main()
