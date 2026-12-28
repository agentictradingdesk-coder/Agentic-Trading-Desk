"""tests of feed_gatekeeper (LIVE4): the rule on planted health rows (21 Oct's starved shape pauses, today's calm runs, one calm hour before
RUN again, a stale file pauses), the gate written only on a change and whole, the log of changes. Seconds; no network."""
import os, sys, json, time, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'code'))   # V1.3: the home's code/
import feed_gatekeeper as G

def rows(pattern):
    """'l' lag_red, 's' stall_red (with lag), '.' calm."""
    return [{'utc': str(i), 'lag': c in 'ls', 'stall': c == 's'} for i, c in enumerate(pattern)]

def write_health(d, now, pattern):
    p = os.path.join(d, 'feed_%s.jsonl' % time.strftime('%Y-%m-%d', time.gmtime(now)))
    with open(p, 'w') as f:
        for i, c in enumerate(pattern):
            f.write(json.dumps({'utc': 'x%d' % i, 'red': c != '.', 'clock': {'n': 1}, 'feed': {'lag_red': c in 'ls', 'stall_red': c == 's'}}) + '\n')
        f.write('{"utc": "torn')                                            # a torn last line is skipped
    os.utime(p, (now, now)); return p


class Rule(unittest.TestCase):
    def test_starved_shape_pauses(self):
        self.assertEqual(G.decide(rows('.' * 57 + 's..'), 'RUN')[0], 'PAUSE')                       # a stall in the last 3
        self.assertEqual(G.decide(rows('.' * 30 + 'l' * 16 + '.' * 14), 'RUN')[0], 'PAUSE')        # 16 of 30 lag_red
    def test_calm_hour_today_runs(self):
        self.assertEqual(G.decide(rows(('l..' * 20)), 'RUN'), ('RUN', 'calm: lag_red 10 of 30, no stall'))   # 10 of 30: today's normal
        self.assertEqual(G.decide(rows('l' * 15 + '.' * 15), 'RUN')[0], 'RUN')                     # exactly 15 is allowed
    def test_back_to_run_needs_a_calm_hour(self):
        self.assertEqual(G.decide(rows('.' * 59), 'PAUSE')[0], 'PAUSE')                           # 59 rows: not yet
        self.assertEqual(G.decide(rows('s' + '.' * 59), 'PAUSE')[0], 'PAUSE')                     # a stall inside the hour
        self.assertEqual(G.decide(rows('l' * 16 + '.' * 44), 'PAUSE')[0], 'PAUSE')                # a lag window above 15 inside the hour
        self.assertEqual(G.decide(rows('.' * 60), 'PAUSE')[0], 'RUN')
    def test_no_rows_pauses(self):
        self.assertEqual(G.decide([], 'RUN')[0], 'PAUSE')


class Tick(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='gk_'); self.gate = os.path.join(self.d, 'BACKFILL_GATE.txt'); self.now = time.time()
        open(self.gate, 'w').write('RUN\n# hand-written\n')
    def log(self): return open(os.path.join(self.d, 'gate_log.tsv')).read().splitlines()
    def test_change_written_whole_and_logged_once(self):
        write_health(self.d, self.now, '.' * 50 + 'l' * 10 + 's')
        self.assertEqual(G.tick(self.d, self.gate, self.now, feed2_dir=None)[0], 'PAUSE')
        self.assertEqual(open(self.gate).readline(), 'PAUSE\n'); self.assertEqual(len(self.log()), 2)
        m = os.path.getmtime(self.gate); G.tick(self.d, self.gate, self.now, feed2_dir=None)                       # no change: not rewritten
        self.assertEqual((os.path.getmtime(self.gate), len(self.log())), (m, 2))
        self.assertEqual([f for f in os.listdir(self.d) if '.new_' in f], [])
    def test_stale_health_pauses(self):
        p = write_health(self.d, self.now, '.' * 60); os.utime(p, (self.now - 600, self.now - 600))
        self.assertEqual(G.tick(self.d, self.gate, self.now, feed2_dir=None)[:2], ('PAUSE', 'recorder health stale or missing (%s)' % os.path.basename(p)))
    def test_calm_keeps_run(self):
        write_health(self.d, self.now, 'l..' * 20)
        self.assertEqual(G.tick(self.d, self.gate, self.now, feed2_dir=None)[0], 'RUN'); self.assertFalse(os.path.exists(os.path.join(self.d, 'gate_log.tsv')))
    def test_unreadable_gate_counts_as_pause(self):
        open(self.gate, 'w').write('garbage\n'); write_health(self.d, self.now, '.' * 60)
        self.assertEqual(G.tick(self.d, self.gate, self.now, feed2_dir=None)[2], 'PAUSE')


class LagIgnore(unittest.TestCase):
    """V2: bookTicker's lag tail alone does not hold the gate; trades or depth lag still do; a lag_red row without a reason counts."""
    def row(self, lag, why, stall=False):
        return {'utc': 'x', 'lag_red': lag, 'lag_why': why, 'stall_red': stall, 'stall_why': []}
    def test_gate_lag(self):
        self.assertFalse(G.gate_lag(self.row(True, ['bookTicker lag p99 1392 ms'])))
        self.assertTrue(G.gate_lag(self.row(True, ['bookTicker lag p99 1392 ms', 'trades lag p99 1501 ms'])))
        self.assertTrue(G.gate_lag(self.row(True, ['depthdiff lag p99 1030 ms'])))
        self.assertTrue(G.gate_lag(self.row(True, [])))
        self.assertTrue(G.gate_lag({'feed': {'lag_red': True}}))
        self.assertFalse(G.gate_lag(self.row(False, ['trades lag p99 1501 ms'])))
        self.assertTrue(G.gate_lag(self.row(True, ['bookTicker lag p99 1392 ms']), ignore=()))
    def test_today_after_the_cable_runs_and_a_starved_hour_pauses(self):
        d = tempfile.mkdtemp(prefix='gk2_'); now = time.time(); gate = os.path.join(d, 'BACKFILL_GATE.txt'); open(gate, 'w').write('PAUSE\n')
        p = os.path.join(d, 'feed_%s.jsonl' % time.strftime('%Y-%m-%d', time.gmtime(now)))
        with open(p, 'w') as f:                                             # 60 rows: 40 bookTicker-only lag rows, 2 trades rows
            for i in range(60):
                why = ['bookTicker lag p99 1392 ms'] if i % 3 else []
                if i in (10, 40): why = why + ['trades lag p99 1501 ms']
                f.write(json.dumps(self.row(bool(why), why)) + '\n')
        os.utime(p, (now, now))
        self.assertEqual(G.tick(d, gate, now=now, feed2_dir=None)[0], 'RUN')
        with open(p, 'a') as f:                                             # then 16 rows of trades + depth lag (a starved Mac)
            for i in range(16): f.write(json.dumps(self.row(True, ['depthdiff lag p99 9825 ms', 'trades lag p99 10004 ms'])) + '\n')
        os.utime(p, (now, now))
        self.assertEqual(G.tick(d, gate, now=now, feed2_dir=None)[0], 'PAUSE')


class Feed2(unittest.TestCase):
    """V3: the new feed's health first when fresh; trade/aggTrade/depth lag over 1 s counts, bookTicker never; drops growth >= 3 or a dead
    heavy stream is a stall; the old recorder's file is read only when the new one is stale; both stale = PAUSE."""
    def row(self, lag=200, bt=9000, drops=0, fs=100.0):
        st = {s: {'lag_ms': {'p99': lag}, 'frames_s': fs} for s in ('trade', 'aggTrade', 'depth')}; st['bookTicker'] = {'lag_ms': {'p99': bt}, 'frames_s': 9.0}
        return {'utc': 'x', 'streams': st, 'conns': {'A': {'drops': drops}}, 'disk_stopped': False}
    def write(self, d, now, rows):
        p = os.path.join(d, 'health_%s.jsonl' % time.strftime('%Y-%m-%d', time.gmtime(now)))
        with open(p, 'w') as f:
            for r in rows: f.write(json.dumps(r) + '\n')
        os.utime(p, (now, now)); return p
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='gk3_'); self.f2 = os.path.join(self.d, 'f2'); os.makedirs(self.f2); self.now = time.time()
        self.gate = os.path.join(self.d, 'BACKFILL_GATE.txt'); open(self.gate, 'w').write('PAUSE\n')
    def test_calm_new_feed_runs_bookticker_ignored(self):
        self.write(self.f2, self.now, [self.row() for _ in range(60)])
        st, why, _ = G.tick(self.d, self.gate, now=self.now, feed2_dir=self.f2)
        self.assertEqual(st, 'RUN'); self.assertTrue(why.startswith('feed_v2'))
    def test_trade_lag_pauses(self):
        self.write(self.f2, self.now, [self.row()] * 44 + [self.row(lag=1500)] * 16)
        self.assertEqual(G.tick(self.d, self.gate, now=self.now, feed2_dir=self.f2)[0], 'PAUSE')
    def test_drop_burst_is_a_stall(self):
        rows = [self.row(drops=0)] * 58 + [self.row(drops=0), self.row(drops=5)]
        self.assertEqual(G.feed2_rows(self.write(self.f2, self.now, rows), 60)[-1]['stall'], True)
        self.assertEqual(G.tick(self.d, self.gate, now=self.now, feed2_dir=self.f2)[0], 'PAUSE')
    def test_dead_stream_is_a_stall(self):
        self.assertTrue(G.feed2_rows(self.write(self.f2, self.now, [self.row(fs=0.0)]), 60)[-1]['stall'])
    def test_stale_new_and_old_pause(self):
        self.write(self.f2, self.now - 1000, [self.row() for _ in range(60)])
        self.assertEqual(G.tick(self.d, self.gate, now=self.now, feed2_dir=self.f2)[0], 'PAUSE')


if __name__ == '__main__':
    unittest.main()
