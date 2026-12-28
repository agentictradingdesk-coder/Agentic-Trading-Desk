#!/usr/bin/env python3
"""oracle_SHAPE_BURST_v2.py (A1E for the JUDGE, 6 Oct 2026, board 2f). PAPER F258. = oracle_SHAPE_BURST_v1.py (07adf46adca10937) with ONLY the readings it is built on
changed to their A1 rule 16 editions: oracle_SHAPE_SLOPE_v2 (A1's reading of CARD_A1_V4.md rule 16: an empty A1 input point is also stale when
the whole market's liquidation stream is silent over T at its moment); nothing else changed. EDITION BEFORE:
oracle_SHAPE_BURST_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF CARD_SHAPE_BURST_V1 on
a planted input: the answer of a BURST setting (a z value or its count, plain or over 2, 5, 15 or 60 minute ends) for a coin or the
market, at m or at a fire, with its flags, known_at, stale and the variant V-NEWEST. Written from the card only, never from the producer.
It uses the input reading of oracle_SHAPE_SLOPE_v1.py (its plant grammar, point() and fire_point()); the z is taken from the sums
n, S = sum of b, Q = sum of b x b of the base, recomputed for every answer: z squared = (n F - S)^2 / (n Q - S^2), and its rounding is
done on whole numbers (the largest odd j with j^2 <= 4 x z^2 x 10^12 gives the half-up rounding), apart from the producer's decimals."""
from fractions import Fraction
from math import isqrt
import oracle_SHAPE_SLOPE_v2 as OS
parse = OS.parse
index = OS.index


def zround(sign, num, den):
    """sign x sqrt(num / den) rounded half away from 0 to 6 decimals, shown as the card shows it"""
    q = Fraction(num, den) * 10 ** 12; J = isqrt(4 * q.numerator // q.denominator)
    j = J if J % 2 else J - 1; k = (j + 1) // 2
    return '0' if k == 0 else OS.r6(Fraction(sign * k, 10 ** 6))


def burst(vals, f):
    """(value, n) of card rules 6 to 10 on the base values and the fire value"""
    n = len(vals); S = sum(vals, Fraction(0)); Q = sum((v * v for v in vals), Fraction(0))
    if n < 2:
        return 'EMPTY:FEW_POINTS', n
    d = n * Q - S * S
    if d == 0:
        return 'EMPTY:FLAT_BASE', n
    a = n * f - S
    return zround(1 if a >= 0 else -1, a * a, d), n


def base_times(tau, w, day0, newest=False):
    """the base minute ends, in seconds from m: plain (w = 0) from day0 (00:00 of D) up to tau; windowed the w before tau (card rule 4);
    newest: up to and including tau when tau is a minute end (rule 15)"""
    top = tau if (newest and tau % 60 == 0) else (tau - 60 if tau % 60 == 0 else tau - tau % 60)
    lo = day0 if w == 0 else tau - 60 * w
    out, t = [], top
    while t >= lo:
        out.append(t); t -= 60
    return out[::-1]


def answer_on(F, tau, pts_of, w, kind, day0):
    """the answer from the fire point F at tau and a function giving the base point of a minute end"""
    if F is None:
        return None
    if F[0] is None:
        e = 'EMPTY:' + F[1]
        return dict(value=e, flags=[], known_at=tau, stale=F[3], variants={'V-NEWEST': e} if kind == 'value' else {})
    out = {}
    for tag, nw in (('v', False), ('n', True)):
        bp = [p for p in (pts_of(t) for t in base_times(tau, w, day0, nw)) if p is not None and p[0] is not None]
        v, n = burst([p[0] for p in bp], F[0])
        out[tag] = (v, n, max([F[2]] + [p[2] for p in bp]))
    v, n, ka = out['v']
    if kind == 'count':
        return dict(value=str(n), flags=sorted(F[4]), known_at=ka, stale=False, variants={})
    return dict(value=v, flags=[] if v.startswith('EMPTY') else sorted(F[4]), known_at=tau if v.startswith('EMPTY') else ka,
                stale=False, variants={'V-NEWEST': out['n'][0]})


def answer(P, s, at='m', coin=None):
    """the answer of BURST setting s (a SETTINGS_SHAPE_BURST row) at 'at' (m or fire+<s>): dict(value, flags, known_at, stale, variants)"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    who = OS.who_of(P, coin); x = OS.at_seconds(at)
    F, tau = (OS.point(P, who, 0.0), 0.0) if at == 'm' else OS.fire_point(P, who, x)
    r = answer_on(F, tau, lambda t: OS.point(P, who, float(t)), int(s['window_min']), s['kind'], -60.0 * OS.O1.mclock(P))
    return r if r is not None else dict(value='NO ROW', flags=[], known_at=None, stale=None, variants={})


def real_answer(ix, who, s, P, d0):
    """a day row on real rows (microseconds): the fire value is the row at P itself; ix from index(); known_at in microseconds"""
    US = 1000000
    r = answer_on(ix.get((who, P)), 0.0, lambda t: ix.get((who, P + int(t) * US)), int(s['window_min']), s['kind'], (d0 - P) / US)
    ka = P if r['value'].startswith('EMPTY') else r['known_at']
    return r['value'], r['flags'], ka, r['stale'], r['variants'].get('V-NEWEST')


def real_day(ix, who, d0, settings):
    """T3: every day row of one coin or the market on real rows (ix from index(), microseconds), the reading's own loop: the plain base
    is kept as running sums of the minute ends already passed; the windowed bases are read point by point. {setting: [(value, flags,
    known_at, stale, variant)]} in minute order, for the minute ends the who has a row at"""
    US = 1000000; M = 60 * US; out = {x['setting']: [] for x in settings}
    run = [0, Fraction(0), Fraction(0), None]                       # the plain base: n, sum, sum of squares, latest known_at
    def z_of(n, S, Q, f):
        if n < 2:
            return 'EMPTY:FEW_POINTS'
        d = n * Q - S * S
        if d == 0:
            return 'EMPTY:FLAT_BASE'
        a = n * f - S
        return zround(1 if a >= 0 else -1, a * a, d)
    for k in range(1440):
        P = d0 + k * M; F = ix.get((who, P))
        if F is not None:
            for x in settings:
                w = int(x['window_min']); sid = x['setting']
                if F[0] is None:
                    out[sid].append(('EMPTY:' + F[1], [], P, F[3], ('EMPTY:' + F[1]) if x['kind'] == 'value' else None)); continue
                if w == 0:
                    n, S, Q, ka = run
                else:
                    bp = [p for p in (ix.get((who, P - j * M)) for j in range(1, w + 1)) if p is not None and p[0] is not None]
                    n = len(bp); S = sum((p[0] for p in bp), Fraction(0)); Q = sum((p[0] * p[0] for p in bp), Fraction(0))
                    ka = max((p[2] for p in bp), default=None)
                kk = F[2] if ka is None else max(F[2], ka)
                if x['kind'] == 'count':
                    out[sid].append((str(n), sorted(F[4]), kk, False, None)); continue
                v = z_of(n, S, Q, F[0]); vb = z_of(n + 1, S + F[0], Q + F[0] * F[0], F[0])
                out[sid].append((v, [] if v.startswith('EMPTY') else sorted(F[4]), P if v.startswith('EMPTY') else kk, False, vb))
            if F[0] is not None:
                run = [run[0] + 1, run[1] + F[0], run[2] + F[0] * F[0], F[2] if run[3] is None else max(run[3], F[2])]
    return out
