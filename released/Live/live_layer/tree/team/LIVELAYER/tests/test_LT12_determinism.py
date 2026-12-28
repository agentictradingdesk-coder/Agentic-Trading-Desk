"""L-T12 DETERMINISM (V3 716edd7f s7 L-T12, s3.8, s5). WHAT IT PROVES: the same day replayed twice into two temp roots gives the same
sha16 for every sealed part (PRICE, A1, ALARM_LIVE, LATE): nothing in a part depends on the wall clock, the process, or dict order.
PLANTED: L-T1's two coins, 20 Oct 18:00Z to 21 Oct 02:10Z (replay clock; A01 and A02 fire at 01:00 and 02:00), sealed as 20261021 into two new temp folders.
PASS: every part's sha16 equal and each part non-empty where the day has rows. MUTANT: wallclock_known_at (known_at from the wall
clock in a replay).
REAL: python3 test_LT12_determinism.py --real <root1> <root2> <day>: every file under day=<day>/ of both roots by sha16."""
import hashlib, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_common_v2 as LC, planted_v2 as P, expect_v1 as X
import test_LT1_code_tie as T1M


def check(make, label):
    data = T1M.case(); t0 = T1M.T0; t1 = P.D21 + 2 * 3600 * P.US + 600 * P.US; shas = []
    rows = {'trade': [r for c in data for r in data[c][0] if t0 <= r['t_ex_us'] < t1],
            'liq': [r for c in data for r in data[c][1] if t0 <= r['t_recv_us'] < t1]}
    for _ in range(2):
        e = make(dict(coins=['X', 'Y'], start_us=t0, w_us={'trade': 250_000, 'liq': 250_000}))
        T1M.replay(e, rows, t0, t1)
        with tempfile.TemporaryDirectory() as td:
            shas.append(e.seal('20261021', td))
    same = [p for p in shas[0] if shas[0][p] == shas[1].get(p)]
    ok = len(same) == len(shas[0]) == len(shas[1]) >= 4 and shas[0].get('ALARM_LIVE') != 'e3b0c44298fc1c14'
    return ok, 'parts equal %d of %d (%s)' % (len(same), len(shas[0]), ', '.join('%s %s' % (p, shas[0][p][:8]) for p in sorted(shas[0])))


def real(a):
    r1, r2, day = a[:3]; out = {}
    for r in (r1, r2):
        d = os.path.join(r, 'day=%s' % day); m = {}
        for dp, _, fs in os.walk(d):
            for f in fs:
                p = os.path.join(dp, f); m[os.path.relpath(p, d)] = hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]
        out[r] = m
    a1, a2 = out[r1], out[r2]; same = [k for k in a1 if a1[k] == a2.get(k)]
    ok = bool(a1) and len(same) == len(a1) == len(a2)
    print('L-T12 REAL %s files equal %d of %d / %d' % ('PASS' if ok else 'FAIL', len(same), len(a1), len(a2))); return ok


if __name__ == '__main__':
    if '--real' in sys.argv:
        sys.exit(0 if real(sys.argv[sys.argv.index('--real') + 1:]) else 1)
    ok = LC.run('L-T12', check, ['wallclock_known_at'])
    sys.exit(0 if ok else 1)
