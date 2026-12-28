"""L-T15 A COIN-START DAY (V3 716edd7f s7 L-T15, s3.7 [S 4.4]; A01 card s2 'cover'). WHAT IT PROVES: a coin added mid-day gets no A01 bar
until its history is long enough, AS IN THE BUILD: the build reads the coin's arrays from D-1 00:00 with its steps before the start
NOT VALID (ABSENT), so its first bar is the first step with >= 90 pct of the last 4,320 60 s sums valid: 3,888 valid sums after the
first full 60 s = about 5 h 25 min, NOT 6 h. TEST2 FINDING for LAB1: V3 says '6 h'; the card's cover rule and the build give ~5.4 h;
this test follows the build (the CODE TIE's reference) until LAB1 rules (TEST_PLAN_LIVE_V1 open item 3).
PLANTED: coin X from 00:00Z; coin Z added at 04:00 (no rows before). Z: a BUY burst at 05:00 (no bar yet: must NOT fire), a SELL
burst at 09:30 (5.5 h after the start: the build fires; a literal 6 h rule would not).
REFERENCE (V2): SCOUT's a01_onset_v2.find (by sha) on the A1 producer's arrays of Z from 00:00; Z has no rows before 04:00, so the
producer itself gives EMPTY (TRADES_HOLE) there; both coins trade thinly (0.5 a second) so they are SEEN (card rule 5).
PASS: Z's A01 fires = the reference, none before 09:25, the 09:30 burst fires. MUTANTS: zero_history (the steps before the start count
as valid zeros: a bar at once, 05:00 fires), fresh_ring_6h (the literal 6 h: 09:30 is missed)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import lt_common_v2 as LC, planted_v2 as P, oracle_v2 as O, expect_v1 as X
import test_LT1_code_tie as T1M

H = 3600 * P.US; T0 = P.D21 + P.US; ADD = P.D21 + 4 * H; T1 = P.D21 + 9 * H + 2700 * P.US


def case():
    x = P.liqs('X', T0, T1, 111)
    z = P.liqs('Z', ADD, T1, 112, bursts=((P.D21 + 5 * H, 'BUY', P.burst(60000, quiet_steps=10)),
                                          (P.D21 + 9 * H + 1800 * P.US, 'SELL', P.burst(60000, quiet_steps=10))))
    return {'liq': x + z, 'trade': P.alive_trades('X', T0, T1, 113) + P.alive_trades('Z', ADD, T1, 114)}


def reference(data):
    """V2: the A1 producer's arrays of Z from 00:00 (Z has no file rows before 04:00: the producer itself gives EMPTY there), through SCOUT"""
    zl = [r for r in data['liq'] if r['coin'] == 'Z']; zt = [r for r in data['trade'] if r['coin'] == 'Z']
    arr, _ = X.a1_arrays(zl, zt, ['Z'], T0, T1)
    k0, xl, xs = arr['Z']
    return {(side, k * O.A1_US) for a, tag, side, k, ka in X.ref_fires(k0, xl, xs) if a == 'A01'}, 'SCOUT code on the A1 producer'


def check(make, label):
    data = case(); ref, by = reference(data)
    e = make(dict(coins=['X'], start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}))
    P.deliver(e, data, T0, T1, tick_us=P.US, after_tick=lambda now: e.add_coin('Z', ADD) if now == ADD else None)
    got = {(f['side'], f['as_of_us']) for f in e.fires() if f['alarm'] == 'A01' and f['coin'] == 'Z'}
    early = [g for g in got if g[1] < P.D21 + 9 * H + 1500 * P.US]
    late_fire = [g for g in got if P.D21 + 9 * H + 1800 * P.US <= g[1] <= P.D21 + 9 * H + 1900 * P.US]
    ok = got == ref and not early and len(late_fire) == 1
    first = min((g[1] for g in got), default=None)
    return ok, 'Z A01 fires: reference %d (%s), live %d, equal %d; before 09:25 %d; 09:30 fired %d; first at %s' % (
        len(ref), by, len(got), len(got & ref), len(early), len(late_fire), 'none' if first is None else '%.2f h' % ((first - P.D21) / H))


if __name__ == '__main__':
    ok = LC.run('L-T15', check, ['zero_history', 'fresh_ring_6h'])
    sys.exit(0 if ok else 1)
