#!/usr/bin/env python3
"""prod_SHAPE_TURN_v3.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258. EDITION 3 (the core) = edition 1 (prod_SHAPE_TURN_v1.py b73e754ba91dbc84) with ONLY its input layer
imported as prod_SHAPE_INPUT_v3 (A1 through the one loader, A1 read at the minute ends) and SHAPE_SLOPE through code/edition_loader_v1.py 175ef84d1e97c41a (SL = EL.load('SHAPE_SLOPE'), never prod_SHAPE_SLOPE_v1 by name). Every rule, value, setting and name unchanged. EDITION 1 FOLLOWS.
prod_SHAPE_TURN_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF SHAPE_TURN, written from its card
registers/CARD_SHAPE_TURN_V1.md (10 rules) and its settings registers/SETTINGS_SHAPE_TURN_V1.tsv (4 settings: 2, 5, 15, 60 minutes),
nothing else. Built on SHAPE_SLOPE (prod_SHAPE_SLOPE_v1.slopes(): its points, its empty rules and its exact least-squares slope): with
h = w // 2, the late half is SLOPE over h minutes ending at m0 and the early half SLOPE over h minutes ending at m0 - (w - h); the value
is the late slope when the two have strictly opposite signs, else 0, rounded once to 6 decimals. Input: the input producer's day rows of
D and D-1 (for the 8 test inputs, A1's prod_A1_v1.day()) through the input layer prod_SHAPE_INPUT_v1.py.
  day(D, input, rows, rows_prev=None, manifest='')         every setting at each of the 1,440 minute ends of D, per coin or market
  at(e_us, coin, input, rows, rows_prev=None, manifest='')  the read at e: the value of the last full minute m0 (as_of m0)
Both return ({name: [row]} or {name: row}, manifest text); a row is (coin or MARKET, as_of_us, value (Decimal) or None, known_at_us,
stale, empty_reason, flags); stamp_rows() gives the 8 stamps. Each rule is one line marked '# M:r<n>_<name>' (card rule numbers)."""
import csv, os, sys
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_SHAPE_INPUT_v3 as I                                                             # edition 3: the input layer edition 3 (A1 through the loader)
import edition_loader_v1 as EL
SL = EL.load('SHAPE_SLOPE')                                                                # edition 3: SHAPE_SLOPE through the one loader (its newest passed edition; its slopes() and prefix())
import prod_stamper_v2 as ST
N, MIN = I.N, I.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_SHAPE_TURN_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__), os.path.abspath(SL.__file__), I.THIS, os.path.abspath(ST.__file__), SETTINGS]


def turns(S, pre, w, slots):
    """card rules 2 to 7 at each slot: None (no row), ('EMPTY', reason, stale), ('FEW',) or ('V', value, known_at, flags)"""
    h = w // 2                                                                              # M:r3_halves_of_h_minutes
    late = SL.slopes(S, pre, h, slots)                                                      # M:r4_late_half_slope
    early = SL.slopes(S, pre, h, [i - (w - h) for i in slots])                              # M:r3_early_half_ends_at_m0_minus_w_plus_h M:r4_early_half_slope
    out = []
    for L, E in zip(late, early):
        if L is None:
            out.append(None); continue
        if L[0] == 'EMPTY':
            out.append(L); continue                                                         # M:r2_newest_empty_passes
        if L[0] == 'FEW' or E is None or E[0] != 'V':
            out.append(('FEW',)); continue                                                  # M:r2_every_point_needed
        a, b = E[1], L[1]
        v = b if (a < 0 < b or a > 0 > b) else Fraction(0)                                  # M:r5_late_slope_at_a_flip_else_0
        out.append(('V', v, max(E[3], L[3]), L[4]))                                         # M:r7_known_at_latest M:r7_newest_flags
    return out


def mk(who, P, r):
    if r[0] == 'EMPTY':
        return I.row(who, P, None, P, r[2], r[1], '')
    if r[0] == 'FEW':
        return I.row(who, P, None, P, False, 'FEW_POINTS', '')                              # M:r2_few_points_not_stale
    return I.row(who, P, I.r6(r[1]), r[2], False, None, r[3])                               # M:r6_round_once


def day(D, input, rows, rows_prev=None, manifest=''):
    """every setting at the 1,440 minute ends of D, per coin or market: ({name: [row]}, manifest text)"""
    out = {}
    for who in I.whos(rows):                                                                # M:r1_per_who
        S = I.Series(who, D, rows, rows_prev); pre = SL.prefix(S); slots = range(N, 2 * N)  # M:r8_day_call
        for s in SET:
            res = turns(S, pre, int(s['window_min']), slots)
            out.setdefault(s['setting'], []).extend(mk(who, S.as_of(i), r) for i, r in zip(slots, res) if r is not None)
    return out, I.manifest(input, manifest)


def at(e_us, coin, input, rows, rows_prev=None, manifest=''):
    """the read at the moment e: the value of the last full minute m0 for the coin named or the market: ({name: row}, manifest text)"""
    D = I.day_of(e_us); d0 = I.d0_of(D); m0 = e_us - (e_us - d0) % MIN                      # M:r9_last_full_minute
    ws = I.whos(rows); who = 'MARKET' if ws == ['MARKET'] else coin
    S = I.Series(who, D, rows, rows_prev); pre = SL.prefix(S); i = S.slot(m0); out = {}
    for s in SET:
        r = turns(S, pre, int(s['window_min']), [i])[0]
        if r is not None:
            out[s['setting']] = mk(who, m0, r)
    return out, I.manifest(input, manifest)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    return I.stamp_rows(PRODUCER, name, rows, manifest_text, D, entry_us)
