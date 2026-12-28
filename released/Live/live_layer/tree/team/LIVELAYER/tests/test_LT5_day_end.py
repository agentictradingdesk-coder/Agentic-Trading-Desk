"""L-T5 THE DAY END (V3 716edd7f s7 L-T5, s3.8; A01 card G2, G4; A02 card G7). WHAT IT PROVES: at 00:00 the states carry to D+1 exactly
as the build carries them: A01's refractory chain crosses midnight, an A02 episode open at midnight goes on, C0 is not reset; an engine
sealed at the day end and continued from its checkpoint gives the same D+1 fires as the build and as an engine that never stopped.
PLANTED: coin X, 20 Oct 17:00Z to 21 Oct 01:00Z. SELL burst 23:59:20 (A01 fires at 23:59:35; its A02 episode climaxes after 00:00), BUY burst 00:06
(inside the 15 min refractory: must NOT fire), SELL burst 00:30 (fires). Trades with a price run at 23:58 (C0 across midnight).
BUILD = the cards' code (SCOUT's a01_onset_v2/a02_climax_v3, by sha) on the A1 producer's arrays from 17:00 (V2, LAB1 Q1).
PASS: 21 Oct A01/A02 fires: build = continuous = split (seal 20 Oct, checkpoint, new engine, restore), and the 00:06 burst did not fire;
C0 fires of 21 Oct: continuous = split. MUTANT: refr_reset_midnight (the refractory chain is cut at 00:00)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tempfile
import numpy as np
import lt_common_v2 as LC, planted_v2 as P, oracle_v2 as O, expect_v1 as X
import test_LT1_code_tie as T1M

H = 3600 * P.US; T0 = P.D20 + 17 * H + P.US; T1 = P.D21 + H; MID = P.D21


def case():
    b = ((P.D21 - 40 * P.US, 'SELL', [6000, 9000, 12000, 30000, 40000, 30000] + [0] * 40),
         (P.D21 + 360 * P.US, 'BUY', P.burst(60000, quiet_steps=10)),
         (P.D21 + 1800 * P.US, 'SELL', P.burst(60000, quiet_steps=10)))
    return P.a01_background('X', T0, T1, 71, bursts=b, trades_rate=2.0, runs=((P.D21 - 120 * P.US, 150, 0.012),))


def build(data):
    """V2: the A1 producer's arrays from 17:00 (prod_A1_v3 day() on the rows, D-1 and D) through SCOUT's code"""
    arr, _ = X.a1_arrays(data['liq'], data['trade'], ['X'], T0, T1)
    k0, xl, xs = arr['X']
    return {(a, tag, side, k * O.A1_US) for a, tag, side, k, ka in X.ref_fires(k0, xl, xs) if k * O.A1_US >= MID}


def check(make, label):
    data = case(); cfg = dict(coins=['X'], start_us=T0, w_us={'trade': 250_000, 'liq': 250_000}, c22=LC.C22 if LC.c22_ok() else None)
    cont = P.deliver(make(cfg), data, T0, T1, tick_us=P.US)
    e = P.deliver(make(cfg), data, T0, MID + 250_000, tick_us=250_000)
    with tempfile.TemporaryDirectory() as td:
        e.seal('20261020', td)
    e2 = make(cfg); e2.restore(e.checkpoint())
    P.deliver(e2, data, MID + 500_000, T1, tick_us=P.US, t_skip=MID + 250_000)
    k = lambda x: {(f['alarm'], f['setting'], f['side'], f['as_of_us']) for f in x.fires() if f['as_of_us'] >= MID and f['alarm'] != 'C0'}
    c0 = lambda x: {(f['side'], f['as_of_us']) for f in x.fires() if f['as_of_us'] >= MID and f['alarm'] == 'C0'}
    b = build(data); kc, ks = k(cont), k(e2)
    blocked = not [f for f in kc if f[0] == 'A01' and MID + 360 * P.US <= f[3] <= MID + 500 * P.US]
    crossed = [f for f in kc if f[0] == 'A02' and f[3] < MID + 300 * P.US]
    ok = kc == b == ks and blocked and len(crossed) >= 1 and c0(cont) == c0(e2) and (not LC.c22_ok() or len(c0(cont)) >= 1)
    return ok, 'D+1 fires: build %d, continuous equal %d, split equal %d; 00:06 blocked %s; A02 across midnight %d; C0 continuous %d split equal %d' % (
        len(b), len(kc & b), len(ks & b), blocked, len(crossed), len(c0(cont)), len(c0(cont) & c0(e2)))


if __name__ == '__main__':
    ok = LC.run('L-T5', check, ['refr_reset_midnight'])
    sys.exit(0 if ok else 1)
