#!/usr/bin/env python3
"""prod_SHAPE_SLOPE_v3.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258. EDITION 3 (the core) = edition 1 (prod_SHAPE_SLOPE_v1.py 505ef3d641d8b12d) with ONLY its input layer
imported as prod_SHAPE_INPUT_v3 (A1 through the one loader, A1 read at the minute ends). Every rule, value, setting and name unchanged. EDITION 1 FOLLOWS.
prod_SHAPE_SLOPE_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF SHAPE_SLOPE, written from its card
registers/CARD_SHAPE_SLOPE_V1.md (15 rules) and its settings registers/SETTINGS_SHAPE_SLOPE_V1.tsv (4 settings: 2, 5, 15, 60 minutes),
nothing else. One function over any producer's values: the input is a setting, handed in as the input producer's day rows of D and D-1
through the input layer prod_SHAPE_INPUT_v1.py (for the 8 test inputs, A1's prod_A1_v1.day()). The slope of a window of w minutes at the
minute end m0 is the least-squares slope through the w + 1 minute ends m0 - w to m0 against their time in minutes, exact, rounded once
to 6 decimals; every point is needed (else FEW_POINTS); an empty newest point passes its reason through.
  day(D, input, rows, rows_prev=None, manifest='')       every setting at each of the 1,440 minute ends of D, per coin or market, with
                                                          '<setting>.endtoend_off' beside (the slope from the two end points)
  at(e_us, coin, input, rows, rows_prev=None, manifest='') the read at e: the value of the last full minute m0 (as_of m0), for the coin
                                                          named (a coin input) or the market (a market input)
Both return ({name: [row]} or {name: row}, manifest text); a row is (coin or MARKET, as_of_us, value (Decimal) or None, known_at_us,
stale, empty_reason, flags); stamp_rows() gives the 8 stamps. Each rule is one line marked '# M:r<n>_<name>' (card rule numbers)."""
import csv, os, sys
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_SHAPE_INPUT_v3 as I                                                             # edition 3: the input layer edition 3 (A1 through the loader)
import prod_stamper_v2 as ST
N, MIN = I.N, I.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_SHAPE_SLOPE_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__), I.THIS, os.path.abspath(ST.__file__), SETTINGS]


def prefix(S):
    """exact running sums over the 2,880 slots of the points with a value: x, slot x x, and how many"""
    P0, P1, C = [0], [0], [0]
    for t in range(2 * N):
        x = S.val[t] if S.ok[t] else 0
        P0.append(P0[-1] + x); P1.append(P1[-1] + t * x); C.append(C[-1] + (1 if S.ok[t] else 0))
    return P0, P1, C


def slopes(S, pre, w, slots):
    """card rules 2 to 10 and 14 at each slot: None (no row), ('EMPTY', reason, stale), ('FEW',) or ('V', slope, end points, known_at, flags)"""
    P0, P1, C = pre; out = []
    for i in slots:
        if not S.has[i]:
            out.append(None); continue
        if S.val[i] is None:
            out.append(('EMPTY', S.rs[i], S.st[i])); continue                               # M:r4_newest_empty_passes
        lo = i - w                                                                          # M:r2_points_m0_minus_w_to_m0
        if lo < 0 or C[i + 1] - C[lo] != w + 1:
            out.append(('FEW',)); continue                                                  # M:r5_every_point_needed
        s0 = P0[i + 1] - P0[lo]; s1 = P1[i + 1] - P1[lo]
        b = Fraction(6 * (2 * s1 - (2 * i - w) * s0), w * (w + 1) * (w + 2))               # M:r6_least_squares
        e2e = Fraction(S.val[i] - S.val[lo], w)                                             # M:r14_end_points_variant
        out.append(('V', b, e2e, max(S.ka[lo:i + 1]), S.fl[i]))                             # M:r10_known_at_latest M:r9_newest_flags
    return out


def mk(who, P, r):
    if r[0] == 'EMPTY':
        e = I.row(who, P, None, P, r[2], r[1], ''); return e, e
    if r[0] == 'FEW':
        e = I.row(who, P, None, P, False, 'FEW_POINTS', ''); return e, e                    # M:r5_few_points_not_stale
    return I.row(who, P, I.r6(r[1]), r[3], False, None, r[4]), I.row(who, P, I.r6(r[2]), r[3], False, None, r[4])   # M:r7_round_once


def day(D, input, rows, rows_prev=None, manifest=''):
    """every setting at the 1,440 minute ends of D, per coin or market: ({name: [row]}, manifest text)"""
    out = {}
    for who in I.whos(rows):                                                                # M:r1_per_who
        S = I.Series(who, D, rows, rows_prev); pre = prefix(S); slots = range(N, 2 * N)     # M:r11_day_call
        for s in SET:
            sid = s['setting']; res = slopes(S, pre, int(s['window_min']), slots)
            for i, r in zip(slots, res):
                if r is None:
                    continue
                v, var = mk(who, S.as_of(i), r)
                out.setdefault(sid, []).append(v); out.setdefault(sid + '.endtoend_off', []).append(var)
    return out, I.manifest(input, manifest)


def at(e_us, coin, input, rows, rows_prev=None, manifest=''):
    """the read at the moment e: the value of the last full minute m0 for the coin named or the market: ({name: row}, manifest text)"""
    D = I.day_of(e_us); d0 = I.d0_of(D); m0 = e_us - (e_us - d0) % MIN                      # M:r12_last_full_minute
    ws = I.whos(rows); who = 'MARKET' if ws == ['MARKET'] else coin
    S = I.Series(who, D, rows, rows_prev); pre = prefix(S); i = S.slot(m0); out = {}
    for s in SET:
        r = slopes(S, pre, int(s['window_min']), [i])[0]
        if r is None:
            continue
        v, var = mk(who, m0, r)
        out[s['setting']] = v; out[s['setting'] + '.endtoend_off'] = var
    return out, I.manifest(input, manifest)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    return I.stamp_rows(PRODUCER, name, rows, manifest_text, D, entry_us)
