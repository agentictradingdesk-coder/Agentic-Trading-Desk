"""V1.1 (LIVE4 30 Oct 2026): PROCESS DOWN limits follow each recorder's own sign of life.
FEED-A: its 5 s pulse (PULSE_FEED-A.json), 30 s AMBER / 90 s RED, unchanged. FEED-HL: no pulse, one health row a minute
(hl_health_<day>.jsonl), so 30 s read AMBER for ever ('PROCESS DOWN/FEED-HL' AMBER since 27 Oct 07:40Z): now 90 s / 180 s.
Fails on the V1.0 code (feed_v16_health_proc 714edaf0c90721f7): test_hl_rows_once_a_minute_stay_green and test_levels."""
import calendar, json, os, shutil, sys, tempfile, time, unittest
sys.path.insert(0, os.environ.get('HP_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'code'))   # V1.4: the home's code/
import hc_l5_process as HP, hc_l3_table as H                              # V1.4 names (were feed_v16_health_proc, feed_v16_health)

T0 = calendar.timegm((2026, 10, 26, 10, 20, 0))       # 10:20:00Z


def iso(s): return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(s))


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='hl11_'); self.root = os.path.join(self.d, 'feed'); self.out = os.path.join(self.d, 'out')
        self.hd = os.path.join(self.root, 'health'); os.makedirs(self.hd)
        p = os.path.join(self.root, 'sealed', 'day=20261026'); os.makedirs(p)
        open(os.path.join(p, 'SEALED_2026102609.ok'), 'w').write('2026-10-26T10:02:00Z\tok\n')
        self.h = HP.Health(self.root, self.out, {'FEED-HL': (self.hd, 'hl_health_')}, ceilings_mb={'FEED-HL': 400}, clock_fn=lambda: 3.0)
        self.n = 0

    def tearDown(self): shutil.rmtree(self.d)

    def hl(self, s):
        self.n += 100
        row = {'utc': iso(s), 'pid': 7429, 'rss_mb': 84.0, 'coins': 74, 'fatal': None, 'conn': {'drops': 0, 'silent': 0},
               'streams': {'hl_trade': {'last_T': s * 1000, 'queued': 0, 'rows_written': self.n},
                           'hl_book': {'last_T': s * 1000, 'queued': 0, 'rows_written': self.n}}}
        with open(os.path.join(self.hd, 'hl_health_%s.jsonl' % time.strftime('%Y-%m-%d', time.gmtime(s))), 'a') as f:
            f.write(json.dumps(row) + '\n')

    def alerts(self):
        p = os.path.join(self.out, 'alerts_2026-10-26.tsv')
        return open(p).read() if os.path.exists(p) else ''

    def test_levels(self):
        self.assertEqual(HP.process_level(45, 'FEED-HL'), H.GREEN)
        self.assertEqual(HP.process_level(90, 'FEED-HL'), H.GREEN)
        self.assertEqual(HP.process_level(100, 'FEED-HL'), H.AMBER)
        self.assertEqual(HP.process_level(200, 'FEED-HL'), H.RED)
        self.assertEqual(HP.process_level(None, 'FEED-HL'), H.RED)
        self.assertEqual(HP.process_level(45, 'FEED-A'), H.AMBER)          # FEED-A unchanged (5 s pulse)
        self.assertEqual(HP.process_level(100, 'FEED-A'), H.RED)
        self.assertEqual(HP.process_level(45), H.AMBER)                   # no name: the old limits

    def test_hl_rows_once_a_minute_stay_green(self):
        for k in range(0, 600, 5):                                         # 10 min, a cycle every 5 s, a row every 60 s (as on the Mac)
            if k % 60 == 0: self.hl(T0 + k - 1)
            o = self.h.cycle(T0 + k)
            self.assertEqual(o['processes']['FEED-HL']['status'], 'GREEN', 'at +%d s' % k)
        self.assertNotIn('PROCESS DOWN/FEED-HL', self.alerts())

    def test_hl_stopped_goes_amber_then_red(self):
        self.hl(T0 - 1)
        self.assertEqual(self.h.cycle(T0 + 60)['processes']['FEED-HL']['status'], 'GREEN')     # 61 s: one row late is normal
        self.assertEqual(self.h.cycle(T0 + 100)['processes']['FEED-HL']['status'], 'AMBER')    # 101 s
        self.assertEqual(self.h.cycle(T0 + 200)['processes']['FEED-HL']['status'], 'RED')      # 201 s
        self.assertIn('PROCESS DOWN/FEED-HL\tGREEN\tAMBER\tSTART', self.alerts())


if __name__ == '__main__':
    unittest.main()
