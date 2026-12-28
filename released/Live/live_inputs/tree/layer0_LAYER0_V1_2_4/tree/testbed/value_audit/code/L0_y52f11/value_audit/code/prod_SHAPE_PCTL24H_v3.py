#!/usr/bin/env python3
"""prod_SHAPE_PCTL24H_v3.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258. EDITION 3 (the core) = edition 1 (prod_SHAPE_PCTL24H_v1.py 1d4262f104524224) with ONLY its input layer
imported as prod_SHAPE_INPUT_v3 (A1 through the one loader, A1 read at the minute ends). Every rule, value, setting and name unchanged. EDITION 1 FOLLOWS.
prod_SHAPE_PCTL24H_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF SHAPE_PCTL24H, written from its
card registers/CARD_SHAPE_PCTL24H_V1.md (15 rules) and its settings registers/SETTINGS_SHAPE_PCTL24H_V1.tsv (2 settings: the value and
the count of its base), nothing else. The fire value F (the input's row at the minute end in the day call, the input producer's read at
e in a read at e) is placed among its base, the input's minute ends of the same day from 00:00 strictly before F's own moment tau: the
value is 100 b / n, b the base values strictly below F and n the base points with a value, exact, rounded once to 6 decimals; the count
is n. The base is held as a sorted list of D's values that grows one minute end at a time, b found by bisection; the rows of D-1 are
never read. Beside, switched off: 'S01.with_newest_off', the base up to and including the minute end at tau when tau is a minute end.
Input through the input layer prod_SHAPE_INPUT_v1.py (for the 8 test inputs, A1's prod_A1_v1.day() and at()).
  day(D, input, rows, rows_prev=None, manifest='')                  every setting at each of the 1,440 minute ends of D, per coin or market
  at(e_us, coin, input, rows, rows_prev=None, fire=None, manifest='') the read at e: fire = the input producer's read at e (its row)
Both return ({name: [row]} or {name: row}, manifest text); a row is (coin or MARKET, as_of_us, value (Decimal; the count an int) or
None, known_at_us, stale, empty_reason, flags); stamp_rows() gives the 8 stamps. Each rule is one line marked '# M:r<n>_<name>' (card
rule numbers). No band and no bar is applied in the number (rule 14); no clock, no randomness, no file written (rule 15)."""
import bisect, csv, os, sys
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_SHAPE_INPUT_v3 as I                                                             # edition 3: the input layer edition 3 (A1 through the loader)
import prod_stamper_v2 as ST
N, MIN = I.N, I.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_SHAPE_PCTL24H_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__), I.THIS, os.path.abspath(ST.__file__), SETTINGS]
BASE_FROM = N                                                                              # M:r4_the_day_from_00_00_of_D


def kaprep(S):
    """KA[t + 1] = the latest known_at of the base points with a value in the slots BASE_FROM to t (None when none)"""
    KA = [None] * (2 * N + 1)
    for t in range(BASE_FROM, 2 * N):
        KA[t + 1] = KA[t] if not S.ok[t] else (S.ka[t] if KA[t] is None else max(KA[t], S.ka[t]))   # M:r5_skip_points_without_value
    return KA


def pct(b, n):
    return I.r6(Fraction(100 * b, n))                                                      # M:r8_percent_exact_round_once


def value_row(who, tau, b, n, k, ffl):
    if n == 0:
        return I.row(who, tau, None, tau, False, 'FEW_POINTS', '')                          # M:r9_no_base_point_few_points
    return I.row(who, tau, pct(b, n), k, False, None, ffl)                                  # M:r10_fire_value_flags


def settle(who, tau, f, fka, ffl, S, KA, hi, base, newest_ok):
    """every setting's row for a valued fire value f at tau; base = the sorted values of the base slots before slot hi: {name: row}"""
    n = len(base)                                                                           # M:r6_count_n
    b = bisect.bisect_left(base, f)                                                         # M:r7_strictly_below
    ka = KA[hi]; k = fka if ka is None else max(fka, ka)                                    # M:r10_known_at_latest
    if newest_ok and S.ok[hi]:
        b2, n2, k2 = b + (1 if S.val[hi] < f else 0), n + 1, max(k, S.ka[hi])               # M:r13_with_newest_variant
    else:
        b2, n2, k2 = b, n, k
    out = {}
    for s in SET:
        if s['kind'] == 'count':
            out[s['setting']] = I.row(who, tau, n, k, False, None, ffl); continue           # M:r6_count_row
        out[s['setting']] = value_row(who, tau, b, n, k, ffl)
        out[s['setting'] + '.with_newest_off'] = value_row(who, tau, b2, n2, k2, ffl)
    return out


def passed(who, tau, reason, stale):
    e = I.row(who, tau, None, tau, stale, reason, '')                                       # M:r3_empty_fire_value_passes
    out = {}
    for s in SET:
        out[s['setting']] = e
        if s['kind'] == 'value':
            out[s['setting'] + '.with_newest_off'] = e
    return out


def day(D, input, rows, rows_prev=None, manifest=''):
    """every setting at the 1,440 minute ends of D, per coin or market: ({name: [row]}, manifest text)"""
    out = {}
    for who in I.whos(rows):                                                                # M:r1_per_who
        S = I.Series(who, D, rows, rows_prev); KA = kaprep(S)
        base = sorted(S.val[t] for t in range(BASE_FROM, N) if S.ok[t])
        for i in range(N, 2 * N):                                                           # M:r11_day_call
            if S.has[i]:
                P = S.as_of(i)
                got = passed(who, P, S.rs[i], S.st[i]) if S.val[i] is None else settle(who, P, S.val[i], S.ka[i], S.fl[i], S, KA, i, base, True)   # M:r2_fire_value_is_the_row_at_P
                for name, r in got.items():
                    out.setdefault(name, []).append(r)
            if S.ok[i]:
                bisect.insort(base, S.val[i])                                               # M:r4_the_day_base_grows
    return out, I.manifest(input, manifest)


def at(e_us, coin, input, rows, rows_prev=None, fire=None, manifest=''):
    """the read at the moment e: fire = the input producer's read at e for the coin named or the market: ({name: row}, manifest text)"""
    if fire is None:
        return {}, I.manifest(input, manifest)
    D = I.day_of(e_us); d0 = I.d0_of(D)
    ws = I.whos(rows); who = 'MARKET' if ws == ['MARKET'] else coin
    S = I.Series(who, D, rows, rows_prev); KA = kaprep(S); tau = fire[1]                     # M:r2_tau_is_the_fire_value_as_of
    on_minute = (tau - d0) % MIN == 0
    hi = S.slot(tau) if on_minute else S.slot(tau - (tau - d0) % MIN) + 1                   # M:r4_base_strictly_before_tau M:r12_read_at_e
    if fire[2] is None:
        return passed(who, tau, fire[5], fire[4]), I.manifest(input, manifest)
    base = sorted(S.val[t] for t in range(BASE_FROM, hi) if S.ok[t])
    return settle(who, tau, I.exact(fire[2]), fire[3], fire[6] or '', S, KA, hi, base, on_minute), I.manifest(input, manifest)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    return I.stamp_rows(PRODUCER, name, rows, manifest_text, D, entry_us)
