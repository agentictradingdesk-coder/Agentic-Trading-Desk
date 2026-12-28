"""test_livelayer_v1_out_v3_hourroll.py (BUILD1, 23 Oct 2026; LIVE4 14:02:54Z: v17 crash-looped at the 14:00Z roll on its own hour-13 spill).
The MetricStore at an hour roll, planted (seconds):
  H1 late rows of an hour already spilled are counted (late_after_spill) and dropped: the hour is not recreated, the next spill_before does
     not raise, the spilled file is unchanged
  H2 a WARM restart: a new store that ADOPTED the spilled hour (spilled list, as the shadow does) gets the hour's rows re-added: all counted
     and dropped, no crash, the file unchanged
  H3 a spill whose file already exists but was never adopted: counted in spill_conflicts and skipped, never over the file, no crash
  H4 the next hour still spills normally and reads back whole; rows() gives hour 13 from the file once, hour 14 from its file
  MUTANT (--mutant old_raise): the pre-fix spill_before (raise FileExistsError) must FAIL a check
USE: python3 -B test_livelayer_v1_out_v3_hourroll.py [--mutant old_raise]"""
import hashlib, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import livelayer_v1_out_v3 as O
H = 3_600_000_000
res = []


def ok(n, c, t=''):
    res.append(bool(c)); print('%s %s %s' % (n, 'PASS' if c else 'FAIL', t), flush=True)


def rows(h, n, tag=0):
    return [dict(code='C%d' % (i % 3), coin='X', k=i, side=1, v=float(i + tag), as_of_us=h * H + i * 1000, known_at_us=h * H + i * 1000 + 5) for i in range(n)]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def main(mutant=None):
    if mutant == 'old_raise':
        real = O.MetricStore.spill_before
        def old(self, hour):
            import os as _o
            for h in sorted(x for x in self.hours if x < hour):
                if _o.path.exists(_o.path.join(self.spill, 'METRICS_ALARMS_%d.npz' % h)):
                    raise FileExistsError(h)
            return real(self, hour)
        O.MetricStore.spill_before = old
        real_add = O.MetricStore.add
        def old_add(self, rs):
            sp, self.spilled = self.spilled, []
            try:
                return real_add(self, rs)
            finally:
                self.spilled = sp
        O.MetricStore.add = old_add
    d = tempfile.mkdtemp(prefix='b1hroll_'); h13 = 497989
    m = O.MetricStore(d); m.add(rows(h13, 50)); m.spill_before(h13 + 1)
    p13 = os.path.join(d, 'METRICS_ALARMS_%d.npz' % h13); s0 = sha(p13)
    try:
        m.add(rows(h13, 7, 100)); m.spill_before(h13 + 1); e1 = None
    except Exception as x:
        e1 = x
    ok('H1', e1 is None and m.late_after_spill == 7 and h13 not in m.hours and sha(p13) == s0, 'late %s, err %r' % (getattr(m, 'late_after_spill', '?'), e1))
    w = O.MetricStore(d); w.spilled.append((h13, p13))
    try:
        w.add(rows(h13, 50)); w.add(rows(h13 + 1, 20)); w.spill_before(h13 + 1); e2 = None
    except Exception as x:
        e2 = x
    ok('H2', e2 is None and w.late_after_spill == 50 and sha(p13) == s0 and h13 + 1 in w.hours, 'late %s, err %r' % (getattr(w, 'late_after_spill', '?'), e2))
    s = O.MetricStore(d)
    try:
        s.add(rows(h13, 9)); s.spill_before(h13 + 1); e3 = None
    except Exception as x:
        e3 = x
    ok('H3', e3 is None and s.spill_conflicts == [(h13, 9)] and sha(p13) == s0, 'conflicts %s, err %r' % (getattr(s, 'spill_conflicts', '?'), e3))
    try:
        w.spill_before(h13 + 2); e4 = None
    except Exception as x:
        e4 = x
    got = list(w.rows())
    ok('H4', e4 is None and os.path.exists(os.path.join(d, 'METRICS_ALARMS_%d.npz' % (h13 + 1))) and len(got) == 70
       and sum(1 for r in got if r['as_of_us'] // H == h13) == 50, '%d rows read back' % len(got))
    print('HOURROLL ALL %s: %d of %d PASS' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return 0 if all(res) else 1


if __name__ == '__main__':
    m = sys.argv[sys.argv.index('--mutant') + 1] if '--mutant' in sys.argv else None
    rc = main(m)
    if m:
        print('MUTANT %s %s' % (m, 'CAUGHT' if rc else 'MISSED')); sys.exit(0 if rc else 1)
    sys.exit(rc)
