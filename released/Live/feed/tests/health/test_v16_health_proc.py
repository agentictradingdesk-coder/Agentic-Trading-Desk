"""V1_6 s5.4 / 5.5: the HEALTH process twin on planted health lines (signed format), seal markers and RECV_P99 parts."""
import calendar, json, os, shutil, sys, tempfile, time, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'code'))   # V1.4: the home's code/
import hc_l5_process as HP, fd_recvp99 as RP, hc_l3_table as H              # V1.4 names (were feed_v16_health_proc, feed_v16_recvp99, feed_v16_health)

T0 = calendar.timegm((2026, 10, 26, 10, 20, 0))       # 10:20:00Z


def iso(s): return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(s))


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='hp16_'); self.root = os.path.join(self.d, 'feed'); self.out = os.path.join(self.d, 'out')
        self.hd = os.path.join(self.root, 'health'); os.makedirs(self.hd)
        for hh in ('2026102608', '2026102609'):
            p = os.path.join(self.root, 'sealed', 'day=20261026'); os.makedirs(p, exist_ok=True)
            open(os.path.join(p, 'SEALED_%s.ok' % hh), 'w').write('2026-10-26T10:02:00Z\tok\n')
        self.h = HP.Health(self.root, self.out, {'FEED-A': self.hd}, ceilings_mb={'FEED-A': 1024}, clock_fn=lambda: 3.0)

    def tearDown(self): shutil.rmtree(self.d)

    def line(self, s, frames=10.0, p99=900.0, rss=500, rows=100):
        row = {'utc': iso(s), 'pid': 1, 'rss_mb': rss, 'cpu_pct': 30.0,
               'streams': {'aggTrade': {'frames_s': frames, 'rows_written': rows, 'lag_ms': {'n': 9, 'p50': 600.0, 'p99': p99},
                                        'write_lag_ms': {'n': 9, 'p50': 50.0, 'p99': 250.0}, 'queued': 0},
                           'openInterest': {'frames_s': 0, 'rows_written': rows, 'lag_ms': None, 'write_lag_ms': None, 'queued': 0}}}
        with open(os.path.join(self.hd, 'health_%s.jsonl' % time.strftime('%Y-%m-%d', time.gmtime(s))), 'a') as f:
            f.write(json.dumps(row) + '\n')

    def test_green_and_file(self):
        self.line(T0 - 5)
        o = self.h.cycle(T0)
        self.assertEqual(o['processes']['FEED-A']['status'], 'GREEN')
        self.assertEqual(o['streams']['FEED-A/aggTrade']['status'], 'GREEN')
        self.assertEqual(o['seal']['judged_hour'], '2026102609'); self.assertEqual(o['clock']['ntp_offset_ms'], 3.0)
        self.assertEqual(json.load(open(os.path.join(self.out, 'HEALTH_NOW.json')))['utc'], iso(T0))
        self.assertEqual(o['status'], 'RED')                          # RECV_P99: no parts for 3 hours in a row (true today: no hook yet)

    def test_process_down(self):
        self.line(T0 - 40); o = self.h.cycle(T0); self.assertEqual(o['processes']['FEED-A']['status'], 'AMBER')
        self.assertEqual(o['streams']['FEED-A/aggTrade']['status'], 'GREEN')                # a stale line is PROCESS DOWN, never STREAM DEAD
        self.assertEqual(self.h.cycle(T0 + 60)['processes']['FEED-A']['status'], 'RED')     # 100 s old
        self.assertIn('PROCESS DOWN/FEED-A\tGREEN\tAMBER\tSTART', open(os.path.join(self.out, 'alerts_2026-10-26.tsv')).read())

    def test_lag_dwell_and_recovery(self):
        for k in range(0, 56, 5): self.line(T0 + k - 1, p99=3000.0); o = self.h.cycle(T0 + k)
        self.assertEqual(o['streams']['FEED-A/aggTrade']['status'], 'GREEN')                # 55 s over 2 s: dwell not reached
        self.line(T0 + 59, p99=3000.0); o = self.h.cycle(T0 + 60)
        self.assertEqual(o['streams']['FEED-A/aggTrade']['status'], 'AMBER')                # 2 s < 3 s for 60 s
        for k in range(65, 120, 5): self.line(T0 + k - 1, p99=500.0); o = self.h.cycle(T0 + k)
        self.assertEqual(o['streams']['FEED-A/aggTrade']['status'], 'AMBER')                # 55 s clear: not yet
        self.line(T0 + 124, p99=500.0); o = self.h.cycle(T0 + 125)
        self.assertEqual(o['streams']['FEED-A/aggTrade']['status'], 'GREEN')

    def test_poll_alive_by_rows(self):
        self.line(T0 - 1, rows=100); self.h.cycle(T0)
        self.line(T0 + 700, rows=100); o = self.h.cycle(T0 + 701)                             # no new OI row for 701 s > 4 x 30
        self.assertEqual(o['streams']['FEED-A/openInterest']['status'], 'RED')

    def test_seal_late(self):
        os.remove(os.path.join(self.root, 'sealed', 'day=20261026', 'SEALED_2026102609.ok'))
        self.line(T0 - 5); o = self.h.cycle(T0)                                              # 10:20, H=09 missing at H+1:20
        self.assertEqual(o['seal'], {'judged_hour': '2026102609', 'status': 'AMBER'})
        self.line(T0 + 600); o = self.h.cycle(T0 + 605)
        self.assertEqual(o['seal']['status'], 'RED')

    def test_recv_p99_published_from_parts(self):
        hs = {'aggTrade': RP.RecvHist()}
        for d in (100, 200, 900): hs['aggTrade'].add(d * 10**6, 0)
        RP.write_epoch_start(self.hd, '2026102609', 'FEED-A', 'e1'); RP.write_part(self.hd, '2026102609', 'FEED-A', hs, epoch='e1')
        self.line(T0 - 5); o = self.h.cycle(T0)
        got = RP.read_recv_p99(self.out, '2026102609')
        self.assertEqual(got[1]['aggTrade'], (901, 3))
        self.line(T0); self.h.cycle(T0 + 5)
        self.assertEqual(RP.read_recv_p99(self.out, '2026102609')[0], got[0])                  # published once: committed_at never moves
        self.assertFalse(os.path.exists(os.path.join(self.root, 'health', 'RECV_P99_2026102609.tsv')))   # nothing written in the feed root

    def test_hl_lines_rows_prove_life(self):
        h = HP.Health(self.root, self.out, {'FEED-HL': (self.hd, 'hl_health_')}, clock_fn=lambda: 3.0)
        def hl(s, rows):
            with open(os.path.join(self.hd, 'hl_health_%s.jsonl' % time.strftime('%Y-%m-%d', time.gmtime(s))), 'a') as f:
                f.write(json.dumps({'utc': iso(s), 'pid': 2, 'rss_mb': 80.0, 'streams': {'hl_trade': {'rows_written': rows, 'queued': 0}}}) + '\n')
        hl(T0 - 1, 10); self.assertEqual(h.cycle(T0)['streams']['FEED-HL/hl_trade']['status'], 'GREEN')
        for k in range(10, 200, 10): hl(T0 + k - 1, 10); o = h.cycle(T0 + k)
        self.assertEqual(o['streams']['FEED-HL/hl_trade']['status'], 'RED')                  # no new row for 190 s > 3 x 60
        self.assertEqual(o['processes']['FEED-HL']['status'], 'GREEN')                       # the process itself still writes lines

    def test_recv_p99_waits_for_every_epoch(self):      # V1.7 B07: a started epoch without its part is never read as zero rows
        hs = {'aggTrade': RP.RecvHist()}; hs['aggTrade'].add(1000 * 10**6, 0)
        RP.write_epoch_start(self.hd, '2026102609', 'FEED-A', 'e1'); RP.write_part(self.hd, '2026102609', 'FEED-A', hs, epoch='e1')
        RP.write_epoch_start(self.hd, '2026102609', 'FEED-B', 'e1')
        t10 = calendar.timegm((2026, 10, 26, 10, 0, 10))
        self.line(t10 - 5); self.h.cycle(t10)
        self.assertIsNone(RP.read_recv_p99(self.out, '2026102609'))                       # 10 s after the hour: still waiting for B
        self.line(t10 + 20); o = self.h.cycle(t10 + 21)                                    # 31 s: published, incomplete
        self.assertEqual(RP.read_recv_p99(self.out, '2026102609')[1]['aggTrade'], (None, 1))
        self.assertFalse(RP.recv_p99_complete(self.out, '2026102609'))
        self.assertEqual(self.h.trackers[('RECV_P99',)].level, H.RED)                      # 09 incomplete, 08 and 07 never published

    def test_pulse_5s(self):                              # V1.7: 60 s health lines no longer make PROCESS DOWN fire
        import fd_pulse as PU                                                      # V1.4 name (was feed_v16_pulse)
        self.line(T0 - 55)                                                               # the 60 s line is 55 s old
        PU.write_pulse(self.hd, 'FEED-A', 1, 'e1', {'aggTrade': {'frames': 10, 'rows': 10}, 'forceOrder': {'frames': 3, 'rows': 0}}, now_ns=(T0 - 2) * 10**9)
        o = self.h.cycle(T0)
        self.assertEqual((o['processes']['FEED-A']['status'], o['processes']['FEED-A']['health_age_s']), ('GREEN', 2))
        self.assertEqual(o['streams']['FEED-A/aggTrade']['liveness_from'], 'pulse')
        for k in range(5, 130, 5):                                                       # aggTrade frames stop; forceOrder frames go on
            PU.write_pulse(self.hd, 'FEED-A', 1, 'e1', {'aggTrade': {'frames': 10, 'rows': 10}, 'forceOrder': {'frames': 3 + k, 'rows': 0}}, now_ns=(T0 + k - 2) * 10**9)
            if k % 60 == 0: self.line(T0 + k - 1)
            o = self.h.cycle(T0 + k)
            if k == 10: self.assertEqual(o['streams']['FEED-A/aggTrade']['status'], 'GREEN')     # 10 s: not yet
            if k == 15: self.assertEqual(o['streams']['FEED-A/aggTrade']['status'], 'AMBER')     # 15 s without a frame
        self.assertEqual(o['streams']['FEED-A/aggTrade']['status'], 'RED')
        self.assertEqual(o['streams']['FEED-A/forceOrder']['status'], 'GREEN')                  # no liquidations, frames fine
        self.assertEqual(o['processes']['FEED-A']['status'], 'GREEN')

    def test_out_dir_inside_root_refused(self):
        self.assertRaises(ValueError, HP.Health, self.root, os.path.join(self.root, 'x'), {})


if __name__ == '__main__':
    unittest.main()
