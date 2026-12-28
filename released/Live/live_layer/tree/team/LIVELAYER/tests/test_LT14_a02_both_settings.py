"""L-T14 A02 BOTH SETTINGS ON ONE STATE (V3 716edd7f s7 L-T14, s2 'SETTINGS (L3)'; card A02 5ac4318a s3, s3c, G6, G7). WHAT IT PROVES:
the card setting (G 3, D 0.10, Q 15 s) and the studied setting (G 2, D 0.10, Q 30 s) run on ONE episode state (one onset, one peak),
each fire carries its own tag, one setting firing never stops the other, and the card setting's fires equal the card's code.
PLANTED: coins X, Y, Z, 21 Oct 00:00Z to 07:40Z, background far under A01's 20,000 floor; one SELL burst a coin (USD a 5 s step;
one a coin because a burst lifts its own side's 6 h bar):
  E1 X 06:20 grows 2.5x then quiet 60 s: the studied setting fires, the card's (G 3) never.
  E2 Y 06:50 grows 3.6x, quiet 15 s, ONE print over 0.10 x the peak, then quiet 60 s: card fires at the first quiet 15 s, studied after.
  E3 Z 07:20 grows 3.6x then quiet 75 s: both fire, card first.
REFERENCE = a02_climax_v3.find_episode (SCOUT, by sha) at both settings on the A1 producer's arrays (V2, LAB1 Q1).
PASS: fires per tag = the reference (main 3, card 2 here), every A02 fire tagged with one of the two tags and the card sha16 5ac4318a,
the two settings' fires of one episode share its onset step. MUTANTS: a02_tag_swap, a02_shared_fired (one fired flag per episode)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import lt_common_v2 as LC, planted_v2 as P, oracle_v2 as O, expect_v1 as X
import test_LT1_code_tie as T1M

H = 3600 * P.US; T0 = P.D21 + P.US; T1 = P.D21 + 7 * H + 2400 * P.US
E1 = [6000, 9000, 12000, 20000, 20500] + [0] * 12
E2 = [6000, 9000, 12000, 30000, 40000, 0, 0, 0, 0, 0, 9000] + [0] * 12
E3 = [6000, 9000, 12000, 30000, 40000] + [0] * 15


COINS = {'X': (6 * H + 1200 * P.US, E1), 'Y': (6 * H + 3000 * P.US, E2), 'Z': (7 * H + 1200 * P.US, E3)}


def case():
    """one burst a coin: a burst lifts its own side's 6 h bar, so each episode starts from the 20,000 floor"""
    out = {'liq': [], 'trade': []}
    for i, (c, (t, prof)) in enumerate(COINS.items()):
        d = P.a01_background(c, T0, T1, 101 + i, bursts=((P.D21 + t, 'SELL', prof),))
        out['liq'] += d['liq']; out['trade'] += d['trade']
    return out


def reference(data):
    """V2: SCOUT's find / find_episode (by sha) on the A1 producer's arrays of each coin"""
    arr, _ = X.a1_arrays(data['liq'], data['trade'], list(COINS), T0, T1); out = set()
    for c in COINS:
        k0, xl, xs = arr[c]
        out |= {(c, tag, k * O.A1_US, ka) for a, tag, side, k, ka in X.ref_fires(k0, xl, xs) if a == 'A02'}
    return out, 'SCOUT code on the A1 producer'


def check(make, label):
    data = case(); ref, by = reference(data)
    e = P.deliver(make(dict(coins=list(COINS), start_us=T0, w_us={'trade': 250_000, 'liq': 250_000})), data, T0, T1, tick_us=P.US)
    a02 = [f for f in e.fires() if f['alarm'] == 'A02']
    got = {(f['coin'], f['setting'], f['as_of_us'], f['onset_k']) for f in a02}
    tags_ok = all(f['setting'] in ('card_G3_Q15', 'main_G2_Q30') and f['card'] == '5ac4318af95d7805' for f in a02)
    per = {t: (len({x for x in ref if x[1] == t} & got), len({x for x in ref if x[1] == t}), len({x for x in got if x[1] == t})) for t in
           ('main_G2_Q30', 'card_G3_Q15')}
    onsets = {}
    for c, t, _, ka in got:
        onsets.setdefault((c, ka), set()).add(t)
    shared = sum(1 for v in onsets.values() if len(v) == 2)
    ok = got == ref and tags_ok and per['main_G2_Q30'][1] == 3 and per['card_G3_Q15'][1] == 2 and shared == 2
    return ok, 'main %d/%d/%d, card %d/%d/%d (equal/ref/live; ref by %s); tags right %s; episodes with both settings %d' % (
        *per['main_G2_Q30'], *per['card_G3_Q15'], by, tags_ok, shared)


if __name__ == '__main__':
    ok = LC.run('L-T14', check, ['a02_tag_swap', 'a02_shared_fired'])
    sys.exit(0 if ok else 1)
