#!/usr/bin/env python3
"""oracle_SHAPE_TURN_v2.py (A1E for the JUDGE, 6 Oct 2026, board 2f). PAPER F258. = oracle_SHAPE_TURN_v1.py (abd205dccbca6097) with ONLY the readings it is built on
changed to their A1 rule 16 editions: oracle_SHAPE_SLOPE_v2 (A1's reading of CARD_A1_V4.md rule 16: an empty A1 input point is also stale when
the whole market's liquidation stream is silent over T at its moment); nothing else changed. EDITION BEFORE:
oracle_SHAPE_TURN_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 3 (test): THE INDEPENDENT READING OF CARD_SHAPE_TURN_V1 on
a planted input: the answer of a TURN setting (2, 5, 15 or 60 minutes) for a coin or the market, at m or at a fire, with its flags,
known_at and stale. Written from the card only, never from the producer. Built on the reading of SHAPE_SLOPE (oracle_SHAPE_SLOPE_v1.py):
its plant grammar (A1's items and in:, mins:, series:, fire:, prev:), its input reading point() and its least-squares slope ls_slope().
The halves are taken by the card's words, the window cut at its middle moment: the early half is every point j with 2j <= w, the late
half every point with 2j >= w (j = 0 at m0 - w, j = w at m0)."""
from fractions import Fraction
import oracle_SHAPE_SLOPE_v2 as OS
parse = OS.parse
index = OS.index


def turn_value(pts):
    """(value, flags, known_at, stale) of card rules 2 to 7 on the w + 1 points (oldest first); None when the newest has no row"""
    new = pts[-1]
    if new is None:
        return None
    if new[0] is None:
        return 'EMPTY:' + new[1], [], new[2], new[3]
    if any(p is None or p[0] is None for p in pts[:-1]):
        return 'EMPTY:FEW_POINTS', [], None, False
    ys = [p[0] for p in pts]; w = len(ys) - 1
    a = OS.ls_slope([y for j, y in enumerate(ys) if 2 * j <= w])
    b = OS.ls_slope([y for j, y in enumerate(ys) if 2 * j >= w])
    v = b if (a < 0 < b or a > 0 > b) else Fraction(0)
    return OS.r6(v), list(new[4]), max(p[2] for p in pts), False


def answer(P, s, at='m', coin=None):
    """the answer of TURN setting s at 'at' (m or fire+<s>): dict(value, flags, known_at, stale, variants)"""
    if P['bad']:
        return None
    if any(v == 'changed' for v in P['files'].values()):
        return dict(value='REFUSED', flags=[], known_at=None, stale=None, variants={})
    w = int(s['window_min']); who = OS.who_of(P, coin); m0 = 0.0          # a fire under 60 s after m reads the minute end m (rule 9)
    r = turn_value(OS.window(P, who, w, m0))
    if r is None:
        return dict(value='NO ROW', flags=[], known_at=None, stale=None, variants={})
    v, fl, ka, st = r
    return dict(value=v, flags=sorted(fl), known_at=m0 if ka is None else ka, stale=st, variants={})


def real_answer(ix, who, w, P):
    """TURN_w at the minute end P (microseconds) on real rows: (value, flags, known_at_us, stale)"""
    v, fl, ka, st = turn_value([ix.get((who, P - (w - j) * 60000000)) for j in range(w + 1)])
    return v, sorted(fl), P if ka is None else ka, st
