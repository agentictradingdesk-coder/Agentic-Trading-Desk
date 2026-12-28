#!/usr/bin/env python3
"""prod_SHAPE_BURST_v3.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258. EDITION 3 (the core) = edition 1 (prod_SHAPE_BURST_v1.py ce75e69f7d0a7ab5) with ONLY its input layer
imported as prod_SHAPE_INPUT_v3 (A1 through the one loader, A1 read at the minute ends). Every rule, value, setting and name unchanged. EDITION 1 FOLLOWS.
prod_SHAPE_BURST_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF SHAPE_BURST, written from its card
registers/CARD_SHAPE_BURST_V1.md (16 rules) and its settings registers/SETTINGS_SHAPE_BURST_V1.tsv (10 settings: z plain, 2, 5, 15, 60 m;
their counts), nothing else. The fire value F (the input's row at the minute end in the day call, the input producer's read at e in a
read at e) against its base: the input's values at the minute ends strictly before F's own moment tau: the day from 00:00 (plain) or
the w minute ends before tau (those of D-1 from its rows); base points with no value are skipped. z = (F - mean) / sd (sd dividing by
n), from exact running sums, the square root taken in 100-digit decimals and rounded once, half away from 0, to 6 decimals; fewer than
2 points: FEW_POINTS; no spread: FLAT_BASE; an empty F passes its reason through. The counts give n. Input through the input layer
prod_SHAPE_INPUT_v1.py (for the 8 test inputs, A1's prod_A1_v1.day() and at()).
  day(D, input, rows, rows_prev=None, manifest='')                  every setting at each of the 1,440 minute ends of D, per coin or
                                                                     market, with '<value setting>.with_newest_off' beside
  at(e_us, coin, input, rows, rows_prev=None, fire=None, manifest='') the read at e: fire = the input producer's read at e (its row)
Both return ({name: [row]} or {name: row}, manifest text); a row is (coin or MARKET, as_of_us, value (Decimal or int) or None,
known_at_us, stale, empty_reason, flags); stamp_rows() gives the 8 stamps. Each rule is one line marked '# M:r<n>_<name>'."""
import csv, os, sys
from decimal import Decimal, ROUND_HALF_UP, localcontext
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_SHAPE_INPUT_v3 as I                                                             # edition 3: the input layer edition 3 (A1 through the loader)
import prod_stamper_v2 as ST
N, MIN = I.N, I.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_SHAPE_BURST_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__), I.THIS, os.path.abspath(ST.__file__), SETTINGS]


def sums(S):
    """exact running sums over the 2,880 slots of the points with a value (how many, x, x x x), and a table of the latest known_at of
    the points with a value over any run of slots (doubling blocks, read in two lookups)"""
    C, S1, S2 = [0], [0], [0]
    for t in range(2 * N):
        ok = S.ok[t]; x = S.val[t] if ok else 0
        C.append(C[-1] + (1 if ok else 0)); S1.append(S1[-1] + x); S2.append(S2[-1] + x * x)
    T = [[S.ka[t] if S.ok[t] else -1 for t in range(2 * N)]]; j = 1
    while (1 << j) <= 2 * N:
        p, h = T[-1], 1 << (j - 1)
        T.append([max(p[i], p[i + h]) for i in range(2 * N - (1 << j) + 1)]); j += 1
    return C, S1, S2, T


def latest(T, lo, hi):
    """the latest known_at of the points with a value in the slots [lo, hi), None when none"""
    if hi <= lo:
        return None
    k = (hi - lo).bit_length() - 1; m = max(T[k][lo], T[k][hi - (1 << k)])
    return None if m < 0 else m


def zdec(a, d):
    """sign(a) x sqrt(a^2 / d), exact up to the root, rounded once, half away from 0, to 6 decimals (card rule 8)"""
    if isinstance(a, int) and isinstance(d, int):
        num, den = a * a, d
    else:
        q = Fraction(a) ** 2 / Fraction(d); num, den = q.numerator, q.denominator
    with localcontext() as c:
        c.prec = 100
        r = (Decimal(num) / Decimal(den)).sqrt().quantize(Decimal('0.000001'), rounding=ROUND_HALF_UP)   # M:r8_round_once_6_half_up
        if r == 0:
            return Decimal(0)
        return Decimal(format((r if a >= 0 else -r).normalize(), 'f'))


def burst(S, sm, f, lo, hi):
    """card rules 5 to 10 on the base slots [lo, hi): (('Z', z) | ('FEW',) | ('FLAT',), n, latest known_at of the base points)"""
    C, S1, S2, T = sm; lo = max(lo, 0)
    n = C[hi] - C[lo] if hi > lo else 0                                                     # M:r5_skip_points_without_value M:r6_count_n
    s = S1[hi] - S1[lo] if hi > lo else 0; q = S2[hi] - S2[lo] if hi > lo else 0
    ka = latest(T, lo, hi)
    if n < 2:
        return ('FEW',), n, ka                                                              # M:r9_fewer_than_2_points
    d = n * q - s * s                                                                       # M:r7_population_spread
    if d == 0:
        return ('FLAT',), n, ka                                                             # M:r10_flat_base
    return ('Z', zdec(n * f - s, d)), n, ka                                                 # M:r8_z_of_the_fire_value


def settle(who, tau, f, fka, ffl, S, sm, hi, newest_ok):
    """every setting's row for a valued fire value f at tau, the base ending before slot hi: {name: row}"""
    out = {}
    for s in SET:
        w = int(s['window_min']); lo = N if w == 0 else hi - w                              # M:r4_plain_from_00_00 M:r4_window_w_before_tau
        res, n, ka = burst(S, sm, f, lo, hi)
        k = fka if ka is None else max(fka, ka)                                             # M:r11_known_at_latest
        if s['kind'] == 'count':
            out[s['setting']] = I.row(who, tau, n, k, False, None, ffl)                     # M:r6_count_row
            continue
        out[s['setting']] = zrow(who, tau, res, k, ffl)
        resB, nB, kaB = burst(S, sm, f, lo, hi + 1) if newest_ok else (res, n, ka)          # M:r15_with_newest_variant
        out[s['setting'] + '.with_newest_off'] = zrow(who, tau, resB, fka if kaB is None else max(fka, kaB), ffl)
    return out


def zrow(who, tau, res, k, ffl):
    if res[0] == 'FEW':
        return I.row(who, tau, None, tau, False, 'FEW_POINTS', '')                          # M:r9_few_points_not_stale
    if res[0] == 'FLAT':
        return I.row(who, tau, None, tau, False, 'FLAT_BASE', '')                           # M:r10_flat_base_not_stale
    return I.row(who, tau, res[1], k, False, None, ffl)                                     # M:r11_fire_value_flags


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
        S = I.Series(who, D, rows, rows_prev); sm = sums(S)
        for i in range(N, 2 * N):                                                           # M:r12_day_call
            if not S.has[i]:
                continue
            P = S.as_of(i)
            got = passed(who, P, S.rs[i], S.st[i]) if S.val[i] is None else settle(who, P, S.val[i], S.ka[i], S.fl[i], S, sm, i, True)   # M:r2_fire_value_is_the_row_at_P
            for name, r in got.items():
                out.setdefault(name, []).append(r)
    return out, I.manifest(input, manifest)


def at(e_us, coin, input, rows, rows_prev=None, fire=None, manifest=''):
    """the read at the moment e: fire = the input producer's read at e for the coin named or the market: ({name: row}, manifest text)"""
    if fire is None:
        return {}, I.manifest(input, manifest)
    D = I.day_of(e_us); d0 = I.d0_of(D)
    ws = I.whos(rows); who = 'MARKET' if ws == ['MARKET'] else coin
    S = I.Series(who, D, rows, rows_prev); sm = sums(S); tau = fire[1]                       # M:r2_tau_is_the_fire_value_as_of
    on_minute = (tau - d0) % MIN == 0
    hi = S.slot(tau) if on_minute else S.slot(tau - (tau - d0) % MIN) + 1                   # M:r4_base_strictly_before_tau M:r13_read_at_e
    if fire[2] is None:
        return passed(who, tau, fire[5], fire[4]), I.manifest(input, manifest)
    return settle(who, tau, I.exact(fire[2]), fire[3], fire[6] or '', S, sm, hi, on_minute), I.manifest(input, manifest)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    return I.stamp_rows(PRODUCER, name, rows, manifest_text, D, entry_us)
