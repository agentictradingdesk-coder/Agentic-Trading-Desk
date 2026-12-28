"""L-T10 A RESTART RESTORES THE 6 H A01 RING (V3 716edd7f s7 L-T10, s3.7, s6.2). WHAT IT PROVES: after a restart from the record, A01's
6 h p99.9 line (its bar, written each step as a METRIC, V3 s2) is the same number at every step as in an uninterrupted run, and the
fires are the same: the ring is rebuilt, not restarted empty or short.
PLANTED: L-T2's day (coin X, a SELL burst at 02:30 that lifts that side's bar until 08:30). RESTART at 07:00:00 from the record.
PASS: A01.bar equal (as floats, both sides) at every step 07:00-08:00 and fires after 07:00 equal. MUTANTS: ring_1h, no_ring_restart."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_common_v2 as LC, planted_v2 as P, expect_v1 as X
import test_LT2_kill_mid_hour as T2

RST = P.D21 + 7 * 3600 * P.US


def check(make, label):
    data = T2.case(); cfg = dict(coins=['X'], start_us=T2.T0, w_us={'trade': 250_000, 'liq': 250_000})
    ref = P.deliver(make(cfg), data, T2.T0, T2.T1, tick_us=P.US)
    e = P.deliver(make(cfg), data, T2.T0, RST, tick_us=P.US)
    eA = e.restart_from_record(P.record_until(data, RST), RST)
    P.deliver(eA, data, RST + P.US, T2.T1, tick_us=P.US, t_skip=RST)
    eB = make(cfg); eB.restore(e.checkpoint())
    P.deliver(eB, data, RST + P.US, T2.T1, tick_us=P.US, t_skip=RST)
    m = lambda x: {(r['coin'], r['k'], r['side']): r['v'] for r in x.metrics() if r['code'] == 'A01.bar' and r['k'] * 5 * P.US > RST}
    mr, ma, mb = m(ref), m(eA), m(eB)
    eqA = sum(1 for k, v in mr.items() if repr(ma.get(k)) == repr(v)); eqB = sum(1 for k, v in mr.items() if repr(mb.get(k)) == repr(v))
    lifted = sum(1 for k, v in mr.items() if v is not None and v > 20000.0)
    fk = lambda x: {(f['alarm'], f['setting'], f['side'], f['as_of_us']) for f in x.fires() if f['as_of_us'] > RST and f['alarm'] != 'C0'}
    ok = eqA == len(mr) == eqB and len(mr) >= 1400 and lifted >= 700 and fk(eA) == fk(ref) == fk(eB)
    return ok, 'A01 bar equal: record restart %d, checkpoint restart %d of %d steps (%d above the floor); fires after equal %s/%s of %d' % (
        eqA, eqB, len(mr), lifted, len(fk(eA) & fk(ref)), len(fk(eB) & fk(ref)), len(fk(ref)))


if __name__ == '__main__':
    ok = LC.run('L-T10', check, ['ring_1h', 'no_ring_restart'])
    sys.exit(0 if ok else 1)
