#!/usr/bin/env python3
"""oracle_SHAPE_PCTL24H_v2.py (A1E for the JUDGE, 6 Oct 2026, board 2f). PAPER F258. = oracle_SHAPE_PCTL24H_v1.py (828a988922ad0382) with ONLY the readings it is built on
changed to their A1 rule 16 editions: oracle_SHAPE_SLOPE_v2 and oracle_SHAPE_BURST_v2 (A1's reading of CARD_A1_V4.md rule 16: an empty A1 input point is also stale when
the whole market's liquidation stream is silent over T at its moment); nothing else changed. EDITION BEFORE:
oracle_SHAPE_PCTL24H_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF CARD_SHAPE_PCTL24H_V1
on a planted input: the answer of a PCTL24H setting (the percent of the same day's earlier minute ends strictly below the fire value, or
the count of the base points it used) for a coin or the market, at m or at a fire, with its flags, known_at, stale and the variant
V-NEWEST. Written from the card only, never from the producer. It uses the input reading of oracle_SHAPE_SLOPE_v1.py (its plant grammar,
point() and fire_point()) and the base minute ends of oracle_SHAPE_BURST_v1.base_times() with no window (the card's rule 4 is BURST's
plain base). The rank is a plain count: every base value is compared with the fire value one by one (card rule 7), and the percent is
the exact fraction 100 b / n rounded by oracle_SHAPE_SLOPE_v1.r6() (card rule 8). real_day() is the reading's own loop over a real day
for T3: the base kept as a count of each value already passed, the values below the fire value summed from those counts."""
from fractions import Fraction
import oracle_SHAPE_SLOPE_v2 as OS
import oracle_SHAPE_BURST_v2 as OB
parse = OS.parse
index = OS.index


def rank(vals, f):
    """(value, n) of card rules 6 to 9 on the base values and the fire value"""
    n = len(vals)
    if n == 0:
        return 'EMPTY:FEW_POINTS', 0
    b = 0
    for v in vals:
        if v < f:
            b += 1
    return OS.r6(Fraction(100 * b, n)), n


def answer_on(F, tau, pts_of, w, kind, day0):
    """the answer from the fire point F at tau and a function giving the base point of a minute end (seconds from m); w is 0 (no window)"""
    if F is None:
        return None
    if F[0] is None:
        e = 'EMPTY:' + F[1]
        return dict(value=e, flags=[], known_at=tau, stale=F[3], variants={'V-NEWEST': e} if kind == 'value' else {})
    out = {}
    for tag, nw in (('v', False), ('n', True)):
        bp = [p for p in (pts_of(t) for t in OB.base_times(tau, 0, day0, nw)) if p is not None and p[0] is not None]
        v, n = rank([p[0] for p in bp], F[0])
        out[tag] = (v, n, max([F[2]] + [p[2] for p in bp]))
    v, n, ka = out['v']
    if kind == 'count':
        return dict(value=str(n), flags=sorted(F[4]), known_at=ka, stale=False, variants={})
    return dict(value=v, flags=[] if v.startswith('EMPTY') else sorted(F[4]), known_at=tau if v.startswith('EMPTY') else ka,
                stale=False, variants={'V-NEWEST': out['n'][0]})


def answer(P, s, at='m', coin=None):
    """the answer of PCTL24H setting s (a SETTINGS_SHAPE_PCTL24H row) at 'at' (m or fire+<s>): dict(value, flags, known_at, stale, variants)"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    who = OS.who_of(P, coin); x = OS.at_seconds(at)
    F, tau = (OS.point(P, who, 0.0), 0.0) if at == 'm' else OS.fire_point(P, who, x)
    r = answer_on(F, tau, lambda t: OS.point(P, who, float(t)), int(s['window_min']), s['kind'], -60.0 * OS.O1.mclock(P))
    return r if r is not None else dict(value='NO ROW', flags=[], known_at=None, stale=None, variants={})


def real_day(ix, who, d0, settings):
    """T3: every day row of one coin or the market on real rows (ix from index(), microseconds), the reading's own loop: the base is a
    count of each value of the minute ends of D already passed, its latest known_at kept beside; b sums the counts of the values below
    the fire value. {setting: [(value, flags, known_at, stale, variant)]} in minute order, for the minute ends the who has a row at"""
    US = 1000000; M = 60 * US; out = {x['setting']: [] for x in settings}; freq = {}; n = 0; kmax = None
    for k in range(1440):
        P = d0 + k * M; F = ix.get((who, P))
        if F is not None:
            if F[0] is not None:
                b = sum(c for v, c in freq.items() if v < F[0]); kk = F[2] if kmax is None else max(F[2], kmax)
            for x in settings:
                sid = x['setting']
                if F[0] is None:
                    out[sid].append(('EMPTY:' + F[1], [], P, F[3], ('EMPTY:' + F[1]) if x['kind'] == 'value' else None)); continue
                if x['kind'] == 'count':
                    out[sid].append((str(n), sorted(F[4]), kk, False, None)); continue
                v = 'EMPTY:FEW_POINTS' if n == 0 else OS.r6(Fraction(100 * b, n))
                vb = OS.r6(Fraction(100 * b, n + 1))                  # the newest is F itself, which is not below F
                out[sid].append((v, [] if v.startswith('EMPTY') else sorted(F[4]), P if v.startswith('EMPTY') else kk, False, vb))
            if F[0] is not None:
                freq[F[0]] = freq.get(F[0], 0) + 1; n += 1; kmax = F[2] if kmax is None else max(kmax, F[2])
    return out
