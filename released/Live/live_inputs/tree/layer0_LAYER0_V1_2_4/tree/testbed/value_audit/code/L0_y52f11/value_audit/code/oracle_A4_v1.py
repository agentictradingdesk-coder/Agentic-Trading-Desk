#!/usr/bin/env python3
"""oracle_A4_v1.py (the A4 lane for the JUDGE, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF A4 liq_wave, written from
registers/CARD_A4_V2.md part 3 (rules 1 to 15) and nothing else, never from the producer. A1's values come from oracle_A1_v1.a1() (A1's own
reading): the market long or short dollars of the 60 s ending at a moment e (seconds from m), with A1's reason, flags, known_at and stale.
The plant grammar is oracle_A1_v1's (its docstring), spread included. edges_check_v10.py calls parse(plant) and answer(P, setting row, at, coin).
READING NOTES (what the card leaves to the reading, for step 3):
 G1 the minutes read run from the minute ending 00:00 of D-1 (u0 = -(the clock minute of m + 1,440) x 60 s) to m (rule 1);
 G2 the minute ending 00:00 of D-1 reads D-2's files, which the plant grammar does not describe: no case states an answer that depends on it;
 G3 A1's reading models the trades states thin and lagD only near m: no case states a coverage or a flag that depends on such a minute away from m;
 G4 the fire-second variant uses the same rules on the grid e, e - 60 s, ... (rule 13); S04 and S05 have none (O6 A)."""
import oracle_A1_v1 as OA
FLOOR = 100000          # rule 2: a wave minute at 100,000 dollars or more
MEM = 14                # rules 5 and 9: the window is m - 14 to m; a beginning has no wave minute in the 14 before it
parse = OA.parse


def mn(P, side, e):
    """A1's market value of the side (long, short) for the 60 s ending at e, memoised in the plant: dict(empty, reason, val, flags, ka, stale)"""
    c = P.setdefault('_a4', {}); k = (side, float(e))
    if k not in c:
        v, fl, ka, st, cov, res = OA.a1(P, side, 60, 'market', float(e))
        c[k] = dict(empty=True, reason=v[6:], val=None, flags=[], ka=float(e), stale=bool(st)) if v.startswith('EMPTY:') else \
            dict(empty=False, reason='', val=int(v), flags=list(fl), ka=float(ka), stale=False)
    return c[k]


def wave(P, side, e):
    x = mn(P, side, e)
    return (not x['empty']) and x['val'] >= FLOOR                                  # rules 2 and 3: an empty minute is no wave minute


def u0(P):
    return -float((OA.mclock(P) + 1440) * 60)                                      # G1


def beginning(P, side, L):
    """the first minute of the wave whose latest wave minute is L, or None (NO_HISTORY): rule 9"""
    w, first = L, u0(P)
    while True:
        lo = w - 60.0 * MEM
        prev = [w - 60.0 * j for j in range(1, MEM + 1) if w - 60.0 * j >= first and wave(P, side, w - 60.0 * j)]
        if prev:
            w = prev[0]
            continue
        return None if lo < first else w


def evaluate(P, s, base, fire=False):
    """(value, flags, known_at, stale, coverage) of setting s on the minutes ending at base, base - 60 s, ... (seconds from m)"""
    side, W, me = s['side'], int(s['window_min']), s['measure']
    win = [base - 60.0 * k for k in range(W)]                                      # rule 5
    hits = [k for k in range(W) if wave(P, side, win[k])]
    span, nohist, age = win, False, None
    if me == 'age' and hits and not fire:
        w0 = beginning(P, side, win[min(hits)])
        if w0 is None:
            nohist = True
        else:
            age = int(round((base - w0) / 60.0)); span = [w0 - 60.0 * MEM + 60.0 * j for j in range(age + MEM + 1)]   # rule 10
    cov = 'EMPTY:NO_HISTORY' if nohist else str(sum(1 for u in span if not mn(P, side, u)['empty']))
    cur = mn(P, side, base)
    if cur['empty']:
        return 'EMPTY:' + cur['reason'], [], float(base), cur['stale'], cov           # rules 4, 11 and 12
    n = len(hits)
    if me == 'count':
        v = str(n)                                                                  # rule 6
    elif me == 'state':
        v = 'NO_FUEL' if n == 0 else ('FLUSH' if n <= 3 else 'CASCADE')             # rule 7
    elif me == 'minutes since':
        v = str(min(hits)) if hits else 'EMPTY:NO_WAVE'                             # rule 8
    elif me == 'age':
        v = 'EMPTY:NO_WAVE' if not hits else ('EMPTY:NO_HISTORY' if nohist else str(age))   # rule 9
    else:
        raise ValueError(me)
    if v.startswith('EMPTY:'):
        return v, [], float(base), False, cov
    fl = sorted({f for u in span if not mn(P, side, u)['empty'] for f in mn(P, side, u)['flags']})   # rule 12
    ka = max(mn(P, side, u)['ka'] for u in span)                                    # rule 11
    return v, fl, ka, False, cov


def answer(P, s, at='m', coin=None):
    """the answer of setting s (a SETTINGS_A4 row) at 'at' for the market: dict(value, flags, known_at, stale, variants)"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})   # rule 14
    v, fl, ka, st, cov = evaluate(P, s, 0.0)                                         # rule 13: the last full minute is m
    var = {'V-COV': cov}
    if at != 'm' and s['measure'] != 'age':
        var['V-FIRE'] = evaluate(P, s, OA.at_seconds(at), fire=True)[0]              # rule 13, G4
    return dict(value=v, flags=fl, known_at=ka, stale=st, variants=var)
