#!/usr/bin/env python3
"""oracle_SHAPE_TENURE_v3.py (A1E for the JUDGE, 6 Oct 2026, board 2f). PAPER F258. = oracle_SHAPE_TENURE_v2.py (31610ae3b75d75cc) with ONLY the readings it is built on
changed to their A1 rule 16 editions: oracle_SHAPE_SLOPE_v2 and oracle_SHAPE_BURST_v2 (A1's reading of CARD_A1_V4.md rule 16: an empty A1 input point is also stale when
the whole market's liquidation stream is silent over T at its moment); nothing else changed. EDITION BEFORE:
oracle_SHAPE_TENURE_v2.py (the JUDGE lane, 4 Oct 2026). PAPER F258. Edition 2 = edition 1 (1ab8cd6917447c2d) with a faster real_day() for T3 only: the day base is kept as a count of each value (its share below summed over the values, memoised per minute end), so a full day of 48 coins fits in the shell's time; answer() and every rule are edition 1's, word for word. STEP 3 (test): THE INDEPENDENT READING OF CARD_SHAPE_TENURE_V1
on a planted input: the answer of a TENURE setting (the minutes the fire value's band has held, plain or over 2, 5, 15 or 60 minute ends,
or the count of the plain base) for a coin or the market, at m or at a fire, with its flags, known_at and stale. Written from the card
only, never from the producer. It uses the input reading of oracle_SHAPE_SLOPE_v1.py (plant grammar, point(), fire_point()) and the base
minute ends of oracle_SHAPE_BURST_v1.base_times() (the card's rule 4 is BURST's). A band is found by counting the base values strictly
below a value (memoised per value), and the count walks the base minute ends one by one, newest first."""
from fractions import Fraction
import oracle_SHAPE_SLOPE_v2 as OS
import oracle_SHAPE_BURST_v2 as OB
parse = OS.parse
index = OS.index


def band_of(vals):
    """the band function of card rule 5 over the base values: 0 low, 1 middle, 2 high"""
    n = len(vals); memo = {}
    def band(x):
        if x not in memo:
            s = Fraction(sum(1 for v in vals if v < x), n)
            memo[x] = 0 if s < Fraction(1, 3) else (1 if s < Fraction(2, 3) else 2)
        return memo[x]
    return band


def tenure(f, pts):
    """(value, n, latest known_at of the base points with a value) of card rules 5 to 7 on the base points (oldest first)"""
    vp = [p for p in pts if p is not None and p[0] is not None]; n = len(vp)
    if n == 0:
        return 'EMPTY:FEW_POINTS', 0, None
    band = band_of([p[0] for p in vp]); b = band(f); k = 0
    for p in reversed(pts):
        if p is None or p[0] is None or band(p[0]) != b:
            break
        k += 1
    return str(k), n, max(p[2] for p in vp)


def answer_on(F, tau, pts_of, w, kind, day0):
    if F is None:
        return None
    if F[0] is None:
        return dict(value='EMPTY:' + F[1], flags=[], known_at=tau, stale=F[3], variants={})
    v, n, ka = tenure(F[0], [pts_of(t) for t in OB.base_times(tau, w, day0)])
    kk = F[2] if ka is None else max(F[2], ka)
    if kind == 'count':
        return dict(value=str(n), flags=sorted(F[4]), known_at=kk, stale=False, variants={})
    e = v.startswith('EMPTY')
    return dict(value=v, flags=[] if e else sorted(F[4]), known_at=tau if e else kk, stale=False, variants={})


def answer(P, s, at='m', coin=None):
    """the answer of TENURE setting s at 'at' (m or fire+<s>): dict(value, flags, known_at, stale, variants)"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    who = OS.who_of(P, coin); x = OS.at_seconds(at)
    F, tau = (OS.point(P, who, 0.0), 0.0) if at == 'm' else OS.fire_point(P, who, x)
    r = answer_on(F, tau, lambda t: OS.point(P, who, float(t)), int(s['window_min']), s['kind'], -60.0 * OS.O1.mclock(P))
    return r if r is not None else dict(value='NO ROW', flags=[], known_at=None, stale=None, variants={})


def real_day(ix, who, d0, settings):
    """T3: every day row of one coin or the market on real rows (ix from index(), microseconds), the reading's own loop: the day base
    is a count of each value of the minute ends of D already passed; a band by summing the counts of the values below (memoised for the
    minute end); the count walks back one minute end at a time; the windowed bases through tenure(). {setting: [(value, flags,
    known_at, stale, None)]} in minute order"""
    US = 1000000; M = 60 * US; out = {x['setting']: [] for x in settings}; day = []; freq = {}; n = 0; kmax = None
    for k in range(1440):
        P = d0 + k * M; F = ix.get((who, P))
        if F is not None:
            memo = {}
            def band(x):
                if x not in memo:
                    below = sum(c for v, c in freq.items() if v < x)
                    memo[x] = 0 if 3 * below < n else (1 if 3 * below < 2 * n else 2)
                return memo[x]
            for x in settings:
                w = int(x['window_min']); sid = x['setting']
                if F[0] is None:
                    out[sid].append(('EMPTY:' + F[1], [], P, F[3], None)); continue
                if w == 0:
                    kk = F[2] if kmax is None else max(F[2], kmax)
                    if x['kind'] == 'count':
                        out[sid].append((str(n), sorted(F[4]), kk, False, None)); continue
                    if n == 0:
                        out[sid].append(('EMPTY:FEW_POINTS', [], P, False, None)); continue
                    b = band(F[0]); run = 0
                    for p in reversed(day):
                        if p is None or p[0] is None or band(p[0]) != b:
                            break
                        run += 1
                    out[sid].append((str(run), sorted(F[4]), kk, False, None)); continue
                v, nn, ka = tenure(F[0], [ix.get((who, P - j * M)) for j in range(w, 0, -1)])
                kk = F[2] if ka is None else max(F[2], ka); e = v.startswith('EMPTY')
                out[sid].append((v, [] if e else sorted(F[4]), P if e else kk, False, None))
        day.append(F)
        if F is not None and F[0] is not None:
            freq[F[0]] = freq.get(F[0], 0) + 1; n += 1; kmax = F[2] if kmax is None else max(kmax, F[2])
    return out
