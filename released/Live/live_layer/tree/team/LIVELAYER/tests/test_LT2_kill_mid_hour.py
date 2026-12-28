"""L-T2 KILL MID-HOUR (V3 716edd7f s7 L-T2, s3.7; [L 4, S 1]). WHAT IT PROVES: an engine killed in the middle of an hour and started
again rebuilds what the cards need (A01's 6 h ring and fire chain from the record, C0 and A02's open episodes from the checkpoint) and
every fire after the kill equals the fires of an engine that never stopped.
PLANTED: coin X, 21 Oct 00:00Z to 08:00Z: a big SELL burst at 02:30 lifts that side's 6 h bar (so the SELL bursts at 06:30 and 07:45
do NOT fire while the ring holds it), BUY bursts at 07:25 (its A02 episode still OPEN at the kill) and 07:50; trades with a price run at 07:28 (C0). KILL at 07:25:30. Two ways back: (A) restart_from_record(rows written by the kill),
(B) checkpoint() at the kill -> a new engine -> restore(). Both then follow the feed from the kill.
PASS: fires after the kill equal the uninterrupted run's, both ways, and at least one A02 fire comes from the episode open at the kill.
MUTANTS: ring_1h (the record replays only the last hour: no 6 h ring), no_ring_restart (the checkpoint drops the ring)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lt_common_v2 as LC, planted_v2 as P, expect_v1 as X

T0 = P.D21 + P.US; T1 = P.D21 + 8 * 3600 * P.US; KILL = P.D21 + (7 * 3600 + 25 * 60 + 30) * P.US
H = 3600 * P.US


def case():
    b = ((P.D21 + 2 * H + 1800 * P.US, 'SELL', [50000] * 12),                 # lifts the SELL side's 6 h bar until 08:30
         (P.D21 + 6 * H + 1800 * P.US, 'SELL', P.burst(45000, quiet_steps=12)),
         (P.D21 + 7 * H + 3000 * P.US, 'BUY', P.burst(45000, quiet_steps=12)),
         (P.D21 + 7 * H + 1500 * P.US, 'BUY', [6000, 9000, 12000, 30000, 40000, 30000] + [0] * 30 + [0] * 20),
         (P.D21 + 7 * H + 2700 * P.US, 'SELL', P.burst(50000, quiet_steps=12)))
    return P.a01_background('X', T0, T1, 41, bursts=b, trades_rate=2.0, runs=((P.D21 + 7 * H + 1680 * P.US, 150, 0.012),))


def key(f):
    return (f['alarm'], f['setting'], f['coin'], f['side'], f['as_of_us'])


def check(make, label):
    data = case(); cfg = dict(coins=['X'], start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}, c22=LC.C22 if LC.c22_ok() else None)
    ref = P.deliver(make(cfg), data, T0, T1, tick_us=P.US)
    want = {key(f) for f in ref.fires() if f['as_of_us'] > KILL}
    e = P.deliver(make(cfg), data, T0, KILL, tick_us=P.US)
    blob = e.checkpoint()
    eA = e.restart_from_record(P.record_until(data, KILL), KILL)
    P.deliver(eA, data, KILL + P.US, T1, tick_us=P.US, t_skip=KILL)
    eB = make(cfg); eB.restore(blob)
    P.deliver(eB, data, KILL + P.US, T1, tick_us=P.US, t_skip=KILL)
    gA = {key(f) for f in eA.fires() if f['as_of_us'] > KILL}; gB = {key(f) for f in eB.fires() if f['as_of_us'] > KILL}
    open_ep = [f for f in ref.fires() if f['alarm'] == 'A02' and f['as_of_us'] > KILL and f.get('onset_k', 0) * 5 * P.US < KILL]
    kinds = sorted({k[0] for k in want})
    ok = gA == want and gB == want and len(open_ep) >= 1 and 'A01' in kinds
    return ok, 'fires after the kill: uninterrupted %d, record restart equal %d, checkpoint restart equal %d (A02 from the open episode %d; %s)' % (
        len(want), len(gA & want) - len(gA - want), len(gB & want) - len(gB - want), len(open_ep), ','.join(kinds))


if __name__ == '__main__':
    ok = LC.run('L-T2', check, ['ring_1h', 'no_ring_restart'])
    sys.exit(0 if ok else 1)
