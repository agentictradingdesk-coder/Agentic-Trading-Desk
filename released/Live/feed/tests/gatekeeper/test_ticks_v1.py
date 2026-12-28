"""test_ticks_v1.py (Live/feed V1.3, LIVE4 31 Oct 2026): the gatekeeper's TICKS on planted files, the parts V1.2 had no test for: V4's
tick (the flags RESEARCH_ALWAYS_RUN and IGNORE_RECV_LAG, RECORDER_STATE.txt, the machine samples, 5 calm minutes from PAUSE, the gate
written only on a change) and V3's tick just after midnight (yesterday's tail completes the hour). Planted clock, planted machine samples
(no iostat), temporary folders; seconds; no network. Written for the refactor's mutants (tests/gatekeeper/run_mutants_gate_v1.py); every
test passes on V1.2's code too (GK_CODE=<a V1.2 tree/team/FEED/code>), so they describe the behaviour, not the new layout.
Run: python3 -B test_ticks_v1.py (unittest; feed.sh units sets FEED_V2_HEALTH; the ticks here are given their folders)."""
import json
import os
import sys
import tempfile
import time
import unittest

HOME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = os.environ.get('GK_CODE') or os.path.join(HOME, 'code')
if not os.environ.get('FEED_V2_HEALTH'):                                        # the import refuses without it; every tick here names its folder
    os.environ['FEED_V2_HEALTH'] = tempfile.mkdtemp(prefix='gk_f2_')
sys.path.insert(0, CODE)
import feed_gatekeeper as G3                                                    # noqa: E402  V3's entry (tick = V3's tick)
import feed_gatekeeper_v4 as G4                                                 # noqa: E402  the service's entry (tick = V4's tick)

NOW = 1_761_177_600 + 12 * 3600                                                 # 2025-10-23T12:00:00Z: far from midnight
HEAVY = ('trade', 'aggTrade', 'depth')


def utc(t):
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))


def row(t, wl=100.0, rl=200.0, drops=0, fs=50.0, disk=False):
    """one feed_v2 health row as the recorder writes it (the fields the gate reads)"""
    st = {s: {'lag_ms': {'p99': rl}, 'write_lag_ms': {'p99': wl}, 'frames_s': fs} for s in HEAVY}
    st['bookTicker'] = {'lag_ms': {'p99': 9000.0}, 'write_lag_ms': {'p99': 50.0}, 'frames_s': 9.0}
    return {'utc': utc(t), 'streams': st, 'conns': {'A': {'drops': drops}}, 'disk_stopped': disk}


class Base(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix='gk_ticks_'); self.f2 = os.path.join(self.d, 'f2'); self.old = os.path.join(self.d, 'journal')
        os.makedirs(self.f2); os.makedirs(self.old)
        self.gate = os.path.join(self.d, 'BACKFILL_GATE.txt'); self.set_gate('RUN')

    def set_gate(self, state):
        with open(self.gate, 'w') as f:
            f.write('%s\n# planted\n' % state)

    def health(self, rows, now=NOW, day_of=None):
        p = os.path.join(self.f2, 'health_%s.jsonl' % time.strftime('%Y-%m-%d', time.gmtime(now if day_of is None else day_of)))
        with open(p, 'w') as f:
            for r in rows:
                f.write(json.dumps(r) + '\n')
        os.utime(p, (now, now)); return p

    def minutes(self, n=60, now=NOW, **kw):
        """n rows, one a minute, the last at `now`"""
        return [row(now - 60 * k, **kw) for k in range(n - 1, -1, -1)]

    def flag(self, name, age_s=0):
        p = os.path.join(self.d, name)
        with open(p, 'w') as f:
            f.write('planted\n')
        os.utime(p, (NOW - age_s, NOW - age_s)); return p

    def machine(self, ts, load1=2.0, idle=80.0):
        with open(os.path.join(self.d, 'gate_machine_v4.tsv'), 'w') as f:
            f.write('t\tload1\tidle_pct\n' + ''.join('%d\t%.2f\t%.1f\n' % (t, load1, idle) for t in ts))

    def tick4(self, load1=2.0, idle=80.0, now=NOW):
        return G4.tick(self.old, self.gate, now=now, feed2_dir=self.f2, sample=dict(t=int(now), load1=load1, idle_pct=idle))

    def first(self, p):
        with open(p) as f:
            return f.readline()

    def lines(self, name):
        p = os.path.join(self.d, name)
        if not os.path.exists(p):
            return []
        with open(p) as f:
            return f.read().splitlines()

    def log_lines(self):
        return self.lines('gate_log.tsv')


class V4Tick(Base):
    def test_calm_stays_run_and_the_gate_is_not_rewritten(self):
        self.health(self.minutes()); m = os.path.getmtime(self.gate)
        self.assertEqual(self.tick4(), ('RUN', 'calm: write lag p99 100 ms, load 2.0', 'RUN'))
        self.assertEqual((os.path.getmtime(self.gate), self.log_lines()), (m, []))

    def test_write_lag_pauses_once_whole_and_logged(self):
        self.health(self.minutes(59) + [row(NOW, wl=600.0)])
        self.assertEqual(self.tick4()[:2], ('PAUSE', 'write lag p99 600 ms > 500 (heavy streams)'))
        self.assertEqual(self.first(self.gate), 'PAUSE\n'); self.assertEqual(len(self.log_lines()), 2)
        m = os.path.getmtime(self.gate); self.tick4()                                                 # no change: not rewritten
        self.assertEqual((os.path.getmtime(self.gate), len(self.log_lines())), (m, 2))
        self.assertEqual([f for f in os.listdir(self.d) if '.new_' in f or '.tmp.' in f], [])

    def test_research_always_run_keeps_the_gate_run_and_records_the_recorder(self):
        self.flag('RESEARCH_ALWAYS_RUN'); self.health(self.minutes(59) + [row(NOW, wl=600.0)]); m = os.path.getmtime(self.gate)
        st, why, before = self.tick4()
        self.assertEqual((st, before), ('RUN', 'RUN'))
        self.assertEqual(why, '[RESEARCH_ALWAYS_RUN: research never paused; recorder WARN] write lag p99 600 ms > 500 (heavy streams)')
        self.assertEqual(os.path.getmtime(self.gate), m)                                              # the gate itself untouched
        self.assertEqual(self.first(os.path.join(self.d, 'RECORDER_HEALTH.txt')), 'WARN\n')          # V1.10.1: the real reading
        self.assertEqual(self.first(os.path.join(self.d, 'RECORDER_STATE.txt')), 'RUN\n')            # V1.10.1: jobs never held

    def test_v1_10_1_recorder_state_never_pauses_jobs_and_health_recovers_after_calm(self):
        # owner 27 Nov 16:26Z: the recorder never holds a job; its health still reads WARN until 5 calm minutes (fails on V1.10: PAUSE)
        self.flag('RESEARCH_ALWAYS_RUN'); rs = os.path.join(self.d, 'RECORDER_STATE.txt'); rh = os.path.join(self.d, 'RECORDER_HEALTH.txt')
        with open(rs, 'w') as f: f.write('PAUSE\n# planted: an old V1.10 reading\n')
        self.health(self.minutes(59) + [row(NOW, wl=600.0)]); self.tick4()
        self.assertEqual((self.first(rs), self.first(rh)), ('RUN\n', 'WARN\n'))
        self.health(self.minutes(60)); self.machine([int(NOW) - 60 * k for k in range(10, 0, -1)])
        self.tick4(now=NOW + 60)
        self.assertEqual(self.first(rs), 'RUN\n')
        self.assertIn(self.first(rh), ('WARN\n', 'OK\n'))

    def test_ignore_recv_lag_sets_the_receive_lag_aside(self):
        self.flag('IGNORE_RECV_LAG', age_s=3600); self.health(self.minutes(44) + self.minutes(16, rl=1500.0)[-16:])
        self.assertEqual(self.tick4()[:2], ('RUN', '[recv lag ignored: IGNORE_RECV_LAG] calm: write lag p99 100 ms, load 2.0'))

    def test_ignore_recv_lag_expires_after_12_hours(self):
        self.flag('IGNORE_RECV_LAG', age_s=13 * 3600); self.health(self.minutes(44) + self.minutes(16, rl=1500.0)[-16:])
        self.assertEqual(self.tick4()[:2], ('PAUSE', 'feed_v2: lag_red 16 of the last 30 rows'))

    def test_ignore_recv_lag_never_hides_a_stopped_disk(self):
        self.flag('IGNORE_RECV_LAG'); self.health(self.minutes(59) + [row(NOW, disk=True)])
        self.assertEqual(self.tick4()[:2], ('PAUSE', '[recv lag ignored: IGNORE_RECV_LAG] feed_v2: stall_red in the last 3 rows'))

    def test_load_with_little_idle_pauses_and_60_samples_are_kept(self):
        self.machine([NOW - 60 * k for k in range(70, 0, -1)])                                         # 70 planted samples
        self.health(self.minutes())
        self.assertEqual(self.tick4(load1=25.0, idle=20.0)[:2], ('PAUSE', 'load 25.0 > 20 with CPU idle 20 pct < 30'))
        rows = self.lines('gate_machine_v4.tsv')
        self.assertEqual((rows[0], len(rows) - 1, rows[-1]), ('t\tload1\tidle_pct', 60, '%d\t25.00\t20.0' % NOW))

    def test_from_pause_five_calm_minutes_first(self):
        self.set_gate('PAUSE'); self.health(self.minutes())
        self.machine([NOW - 300, NOW - 60])                                                         # 5 minutes, 3 samples with this tick's
        self.assertEqual(self.tick4()[:2], ('PAUSE', 'waiting for 5 calm minutes'))
        self.machine([NOW - 300, NOW - 240, NOW - 180, NOW - 120, NOW - 60])
        self.assertEqual(self.tick4()[:2], ('RUN', 'calm for 5 minutes: write lag p99 under 300 ms, load under 12'))
        self.assertEqual(self.first(self.gate), 'RUN\n')

    def test_both_health_files_stale_pause(self):
        self.health(self.minutes(), now=NOW - 1000, day_of=NOW)
        self.assertEqual(self.tick4()[:2], ('PAUSE', 'recorder health stale or missing (feed_%s.jsonl)' % time.strftime('%Y-%m-%d', time.gmtime(NOW))))


class V3Midnight(Base):
    def test_yesterday_completes_the_hour(self):
        now = NOW - 12 * 3600 + 600                                                                   # 00:10Z: 10 rows today
        self.set_gate('PAUSE'); self.health(self.minutes(10, now=now), now=now)
        self.assertEqual(G3.tick(self.old, self.gate, now=now, feed2_dir=self.f2)[:2], ('PAUSE', 'feed_v2: waiting for 60 calm rows (10 so far)'))
        self.health(self.minutes(60, now=now - 600), now=now, day_of=now - 86400)
        self.assertEqual(G3.tick(self.old, self.gate, now=now, feed2_dir=self.f2)[:2], ('RUN', 'feed_v2: calm for 60 rows'))


class V19NoJournal(Base):
    """V1.9 (LIVE4_FEEDNEWS 6 Nov 2026; 'FULLY INDEPENDENT ... NEVER DEPEND ON ANYTHING ELSE'): the service reads no folder
    the old recorder (journal_feed/health, retired 30 Oct). Its entry takes no --health-dir and ticks with no journal folder; then the live
    recorder's own health (FEED_ROOT/health/health_<D>.jsonl) is the only health read: missing or older than 300 s = PAUSE naming it."""
    def test_service_entry_takes_no_health_dir(self):
        seen = []
        real = G4.tick
        G4.tick = lambda hd, gate: (seen.append((hd, gate)), ('RUN', 'planted', 'RUN'))[1]
        try:
            rc = G4.main(['--gate', self.gate, '--once'])
        finally:
            G4.tick = real
        self.assertEqual((rc, seen), (0, [(None, self.gate)]))

    def test_no_journal_stale_live_health_pauses_naming_it(self):
        self.health(self.minutes(), now=NOW - 1000, day_of=NOW)
        r = G4.tick(None, self.gate, now=NOW, feed2_dir=self.f2, sample=dict(t=int(NOW), load1=2.0, idle_pct=80.0))
        self.assertEqual(r[:2], ('PAUSE', 'recorder health stale or missing (health_%s.jsonl)' % time.strftime('%Y-%m-%d', time.gmtime(NOW))))

    def test_no_journal_missing_live_health_pauses_naming_it(self):
        r = G4.tick(None, self.gate, now=NOW, feed2_dir=self.f2, sample=dict(t=int(NOW), load1=2.0, idle_pct=80.0))
        self.assertEqual(r[:2], ('PAUSE', 'recorder health stale or missing (health_%s.jsonl)' % time.strftime('%Y-%m-%d', time.gmtime(NOW))))

    def test_no_journal_fresh_live_health_same_answer_as_before(self):
        self.health(self.minutes())
        a = G4.tick(None, self.gate, now=NOW, feed2_dir=self.f2, sample=dict(t=int(NOW), load1=2.0, idle_pct=80.0))
        self.set_gate('RUN')
        b = self.tick4()
        self.assertEqual(a[:2], b[:2])
        self.assertEqual(a[0], 'RUN')

    def test_no_journal_file_written_between_two_reads_still_pauses(self):
        # R1 A1: the first read sees a stale file, FEED-A writes it, a second read would see it fresh. One read must decide: PAUSE
        # naming the live file (V1.9 first build fell into V3's journal branch here and raised TypeError with fewer than 60 rows).
        import gk_l5_tick as T5
        p = self.health(self.minutes(10))
        seq = iter([NOW - 1000] + [NOW] * 50)
        real = T5.os.path.getmtime
        T5.os.path.getmtime = lambda q: next(seq) if q == p else real(q)
        try:
            r = T5.v3_decision(None, NOW, 'RUN', 300, self.f2)
        finally:
            T5.os.path.getmtime = real
        self.assertEqual(r, ('PAUSE', 'recorder health stale or missing (health_%s.jsonl)' % time.strftime('%Y-%m-%d', time.gmtime(NOW))))


if __name__ == '__main__':
    unittest.main()
