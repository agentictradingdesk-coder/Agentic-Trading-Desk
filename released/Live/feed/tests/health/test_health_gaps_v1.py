"""test_health_gaps_v1.py (Live/feed V1.4, LIVE4 V71 31 Oct 2026; ARCHITECTURE.md 12.3): the health rules the moved tests did not pin,
so that a planted fault there is caught (tests/health/run_mutants_health_v1.py): the disk floors, the memory shares, the default process
limits, a sealed hour GREEN and the 15-minute judging window, the alert END line, the disk rows of a cycle, the MEMORY row, the tail
reader's yesterday file. Behaviour is V1.3's: these tests pass on V1.3's copies too (HEALTH_V13_DIR=<V1.3 home>/tree/team/FEED/
release_v17_1_1: the service's two modules, the table swapped in as its entry does), and on V1.4's code/ (the default).
  python3 -B test_health_gaps_v1.py"""
import calendar, json, os, shutil, sys, tempfile, time, unittest
V13 = os.environ.get('HEALTH_V13_DIR')
if V13:
    sys.path.insert(0, V13)
    import feed_v16_health_proc as HP, feed_v17_1_health as H                    # V1.3: the entry's swap HP.H = H1, done here too
    HP.H = H
else:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'code'))   # V1.4: the home's code/
    import hc_l5_process as HP, hc_l3_table as H

T0 = calendar.timegm((2026, 10, 26, 10, 20, 0))       # 10:20:00Z


def iso(s): return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(s))


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='hgap_'); self.root = os.path.join(self.d, 'feed'); self.out = os.path.join(self.d, 'out')
        self.hd = os.path.join(self.root, 'health'); os.makedirs(self.hd)
        p = os.path.join(self.root, 'sealed', 'day=20261026'); os.makedirs(p)
        open(os.path.join(p, 'SEALED_2026102609.ok'), 'w').write('2026-10-26T10:02:00Z\tok\n')

    def tearDown(self): shutil.rmtree(self.d)

    def line(self, s, rss=500, day_of=None):
        row = {'utc': iso(s), 'pid': 1, 'rss_mb': rss, 'cpu_pct': 30.0, 'streams': {}}
        d = time.strftime('%Y-%m-%d', time.gmtime(s if day_of is None else day_of))
        with open(os.path.join(self.hd, 'health_%s.jsonl' % d), 'a') as f:
            f.write(json.dumps(row) + '\n')

    def alerts(self):
        p = os.path.join(self.out, 'alerts_2026-10-26.tsv')
        return open(p).read() if os.path.exists(p) else ''

    def test_disk_floors(self):
        got = [(k, g, H.NAMES[HP.disk_level(k, g)]) for k, g in (('mac', 200.0), ('mac', 199.9), ('mac', 150.0), ('mac', 149.9),
                                                                   ('wdblack', 100.0), ('wdblack', 99.9), ('wdblack', 5000.0),
                                                                   ('seagate8', 500.0), ('seagate8', 499.9))]
        self.assertEqual([x[2] for x in got], ['GREEN', 'AMBER', 'AMBER', 'RED', 'GREEN', 'RED', 'GREEN', 'GREEN', 'RED'], got)
        self.assertEqual(HP.disk_level('mac', None), H.AMBER)                    # unreadable disk: AMBER, never GREEN

    def test_memory_shares(self):
        got = [H.NAMES[HP.mem_level(r, 1000)] for r in (600, 601, 800, 801)]
        self.assertEqual(got, ['GREEN', 'AMBER', 'AMBER', 'RED'])
        self.assertEqual(HP.mem_level(None, 1000), H.GREEN); self.assertEqual(HP.mem_level(900, None), H.GREEN)
        self.assertEqual(HP.mem_level(900, 0), H.GREEN)

    def test_default_process_limits(self):
        got = [H.NAMES[HP.process_level(a)] for a in (30, 31, 90, 91)]
        self.assertEqual(got, ['GREEN', 'AMBER', 'AMBER', 'RED'])
        self.assertEqual(HP.process_level(None), H.RED)

    def test_seal_green_and_window(self):
        self.assertEqual(HP.seal_level(self.root, T0), (H.GREEN, '2026102609'))
        t14 = calendar.timegm((2026, 10, 26, 10, 14, 59))                      # H=09 not due yet at 10:14:59: the hour before is judged
        self.assertEqual(HP.seal_level(self.root, t14)[1], '2026102608')
        t15 = calendar.timegm((2026, 10, 26, 10, 15, 0))
        self.assertEqual(HP.seal_level(self.root, t15), (H.GREEN, '2026102609'))

    def test_alert_end_line_after_60s_clear(self):
        h = HP.Health(self.root, self.out, {'FEED-A': self.hd}, clock_fn=lambda: 3.0)
        self.line(T0 - 40); h.cycle(T0)                                           # 40 s old: PROCESS DOWN AMBER starts
        self.line(T0 + 4); h.cycle(T0 + 5)                                        # back: the 60 s clear starts
        self.line(T0 + 63); h.cycle(T0 + 64)
        self.assertNotIn('PROCESS DOWN/FEED-A\tAMBER\tGREEN\tEND', self.alerts())   # 59 s clear: not yet
        self.line(T0 + 64); o = h.cycle(T0 + 65)
        self.assertEqual(o['processes']['FEED-A']['status'], 'GREEN')
        self.assertIn('PROCESS DOWN/FEED-A\tAMBER\tGREEN\tEND', self.alerts())
        self.assertTrue(self.alerts().startswith('utc\talert\tfrom\tto\tline\n'))
        self.assertEqual(self.alerts().count('utc\talert'), 1)                    # the header once

    def test_disk_rows_in_a_cycle(self):
        h = HP.Health(self.root, self.out, {'FEED-A': self.hd}, disks={'wdblack': os.path.join(self.d, 'no_such_disk'), 'mac': self.d},
                      clock_fn=lambda: 3.0)
        self.line(T0 - 5); o = h.cycle(T0)
        self.assertIsNone(o['disk']['wdblack'])                                   # missing: no number
        self.assertIsInstance(o['disk']['mac'], float)
        self.assertIn('DISK/wdblack\tGREEN\tAMBER\tSTART', self.alerts())
        self.assertEqual(json.load(open(os.path.join(self.out, 'HEALTH_NOW.json')))['disk'], o['disk'])

    def test_memory_row_in_a_cycle(self):
        h = HP.Health(self.root, self.out, {'FEED-A': self.hd}, ceilings_mb={'FEED-A': 1000}, clock_fn=lambda: 3.0)
        self.line(T0 - 5, rss=801); o = h.cycle(T0)
        self.assertEqual(o['processes']['FEED-A']['status'], 'RED')
        self.assertIn('MEMORY/FEED-A\tGREEN\tRED\tSTART', self.alerts())

    def test_recv_p99_levels_count_late_hours(self):
        RP = HP.RP

        def publish(hh, end_s):                                                    # complete, committed 10 s after the hour ended
            RP.write_recv_p99(self.out, hh, [], sorted(H.STREAMS), 'test', lambda: (end_s + 10) * 10**9)
        os.makedirs(self.out, exist_ok=True)
        h7 = calendar.timegm((2026, 10, 26, 8, 0, 0)); h8 = h7 + 3600; h9 = h8 + 3600
        publish('2026102607', h7)
        lv = []
        for hh, end_s in ((None, None), ('2026102608', h8), ('2026102609', h9)):
            if hh: publish(hh, end_s)
            h = HP.Health(self.root, self.out, {}, clock_fn=lambda: 3.0)
            h.cycle(T0); lv.append(H.NAMES[h.trackers[('RECV_P99',)].level])
        self.assertEqual(lv, ['AMBER', 'AMBER', 'GREEN'])                         # 2 hours late, 1 late, none late
        shutil.rmtree(self.out); os.makedirs(self.out)
        h = HP.Health(self.root, self.out, {}, clock_fn=lambda: 3.0); h.cycle(T0)
        self.assertEqual(h.trackers[('RECV_P99',)].level, H.RED)                   # 3 hours late

    def test_tail_reads_yesterday_after_midnight(self):
        t = calendar.timegm((2026, 10, 27, 0, 0, 20))                          # today's file not there yet
        self.line(t - 30, day_of=t - 86400)
        row = HP.last_health_row(self.hd, t)
        self.assertEqual(row['utc'], iso(t - 30))
        self.assertIsNone(HP.last_health_row(self.hd, t + 2 * 86400))             # two days on: nothing


if __name__ == '__main__':
    unittest.main()
