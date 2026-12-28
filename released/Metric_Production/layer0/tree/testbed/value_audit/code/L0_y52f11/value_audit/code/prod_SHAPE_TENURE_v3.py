#!/usr/bin/env python3
"""prod_SHAPE_TENURE_v3.py (A1E for the JUDGE, 6 Oct 2026, board gE; FOR A1E 21:52:59Z: one SHAPE chain fix, import-only). PAPER F258. EDITION 3 (the core) = edition 1 (prod_SHAPE_TENURE_v1.py 160dc505412c21ea) with ONLY its input layer
imported as prod_SHAPE_INPUT_v3 (A1 through the one loader, A1 read at the minute ends). Every rule, value, setting and name unchanged. EDITION 1 FOLLOWS.
prod_SHAPE_TENURE_v1.py (the JUDGE lane, 4 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF SHAPE_TENURE, written from its card
registers/CARD_SHAPE_TENURE_V1.md (12 rules) and its settings registers/SETTINGS_SHAPE_TENURE_V1.tsv (6 settings: plain, 2, 5, 15, 60 m;
the count of the plain base), nothing else. The fire value F (the input's row at the minute end in the day call, the input producer's
read at e in a read at e) is banded by the thirds of its base (the minute ends strictly before F's own moment tau: the day from 00:00, or
the w minute ends before tau), by the share of base values strictly below; TENURE counts the base minute ends, newest first, in F's band,
stopping at the first one out of it, empty or without a row. The band is held as a value interval (lo, hi] taken from the sorted base,
and a run of equal values is passed in one step. Input through the input layer prod_SHAPE_INPUT_v1.py (for the 8 test inputs, A1's
prod_A1_v1.day() and at()).
  day(D, input, rows, rows_prev=None, manifest='')                  every setting at each of the 1,440 minute ends of D, per coin or market
  at(e_us, coin, input, rows, rows_prev=None, fire=None, manifest='') the read at e: fire = the input producer's read at e (its row)
Both return ({name: [row]} or {name: row}, manifest text); a row is (coin or MARKET, as_of_us, value (int) or None, known_at_us, stale,
empty_reason, flags); stamp_rows() gives the 8 stamps. Each rule is one line marked '# M:r<n>_<name>' (card rule numbers)."""
import bisect, csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prod_SHAPE_INPUT_v3 as I                                                             # edition 3: the input layer edition 3 (A1 through the loader)
import prod_stamper_v2 as ST
N, MIN = I.N, I.MIN
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_SHAPE_TENURE_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
PRODUCER = [os.path.abspath(__file__), I.THIS, os.path.abspath(ST.__file__), SETTINGS]


def prep(S):
    """per slot: the first slot of the run of equal values ending there, and the latest known_at of the points with a value of D up to it"""
    rs, KA = [0] * (2 * N), [None] * (2 * N + 1)
    for t in range(2 * N):
        rs[t] = rs[t - 1] if (t > 0 and S.ok[t] and S.ok[t - 1] and S.val[t - 1] == S.val[t]) else t
        if t >= N:
            KA[t + 1] = KA[t] if not S.ok[t] else (S.ka[t] if KA[t] is None else max(KA[t], S.ka[t]))
    return rs, KA


def band_edges(sv, f):
    """the value interval (lo, hi] of f's band over the sorted base values sv (card rule 5); None for no bound"""
    n = len(sv); below = bisect.bisect_left(sv, f)                                         # M:r5_share_strictly_below
    b = 0 if 3 * below < n else (1 if 3 * below < 2 * n else 2)                            # M:r5_thirds_low_middle_high
    c1, c2 = -(-n // 3), -(-2 * n // 3)
    lo, hi = ((0, c1), (c1, c2), (c2, n + 1))[b]
    return (sv[lo - 1] if lo > 0 else None), (sv[hi - 1] if hi <= n else None)


def walk(S, rs, hi, lo, a, b):
    """card rule 6: the base minute ends from slot hi - 1 down to lo whose value lies in (a, b], stopping at the first that does not"""
    k, t = 0, hi - 1
    while t >= lo and S.ok[t] and (a is None or S.val[t] > a) and (b is None or S.val[t] <= b):   # M:r6_stop_out_of_band_or_empty
        s0 = max(rs[t], lo); k += t - s0 + 1; t = s0 - 1                                    # M:r6_count_minute_ends
    return k


def settle(who, tau, f, fka, ffl, S, rs, KA, hi, plain_sorted):
    """every setting's row for a valued fire value f at tau, the base ending before slot hi: {name: row}"""
    out = {}
    for s in SET:
        w = int(s['window_min']); lo = N if w == 0 else max(hi - w, 0)                       # M:r4_plain_from_00_00 M:r4_window_w_before_tau
        if w == 0:
            sv = plain_sorted; ka = KA[hi] if hi >= N else None
        else:
            sv = sorted(S.val[t] for t in range(lo, hi) if S.ok[t]); ka = max((S.ka[t] for t in range(lo, hi) if S.ok[t]), default=None)
        k = fka if ka is None else max(fka, ka)                                             # M:r9_known_at_latest
        if s['kind'] == 'count':
            out[s['setting']] = I.row(who, tau, len(sv), k, False, None, ffl); continue      # M:r8_count_of_the_plain_base
        if not sv:
            out[s['setting']] = I.row(who, tau, None, tau, False, 'FEW_POINTS', ''); continue   # M:r7_no_base_point
        a, b = band_edges(sv, f)
        out[s['setting']] = I.row(who, tau, walk(S, rs, hi, lo, a, b), k, False, None, ffl)    # M:r10_whole_minutes M:r9_fire_value_flags
    return out


def passed(who, tau, reason, stale):
    e = I.row(who, tau, None, tau, stale, reason, '')                                       # M:r3_empty_fire_value_passes
    return {s['setting']: e for s in SET}


def day(D, input, rows, rows_prev=None, manifest=''):
    """every setting at the 1,440 minute ends of D, per coin or market: ({name: [row]}, manifest text)"""
    out = {}
    for who in I.whos(rows):                                                                # M:r1_per_who
        S = I.Series(who, D, rows, rows_prev); rs, KA = prep(S); plain = []
        for i in range(N, 2 * N):                                                           # M:r11_day_call
            if S.has[i]:
                P = S.as_of(i)
                got = passed(who, P, S.rs[i], S.st[i]) if S.val[i] is None else settle(who, P, S.val[i], S.ka[i], S.fl[i], S, rs, KA, i, plain)   # M:r2_fire_value_is_the_row_at_P
                for name, r in got.items():
                    out.setdefault(name, []).append(r)
            if S.ok[i]:
                bisect.insort(plain, S.val[i])                                              # M:r4_the_day_base_grows
    return out, I.manifest(input, manifest)


def at(e_us, coin, input, rows, rows_prev=None, fire=None, manifest=''):
    """the read at the moment e: fire = the input producer's read at e for the coin named or the market: ({name: row}, manifest text)"""
    if fire is None:
        return {}, I.manifest(input, manifest)
    D = I.day_of(e_us); d0 = I.d0_of(D)
    ws = I.whos(rows); who = 'MARKET' if ws == ['MARKET'] else coin
    S = I.Series(who, D, rows, rows_prev); rs, KA = prep(S); tau = fire[1]                   # M:r2_tau_is_the_fire_value_as_of
    hi = S.slot(tau) if (tau - d0) % MIN == 0 else S.slot(tau - (tau - d0) % MIN) + 1       # M:r4_base_strictly_before_tau
    if fire[2] is None:
        return passed(who, tau, fire[5], fire[4]), I.manifest(input, manifest)
    plain = sorted(S.val[t] for t in range(N, hi) if S.ok[t])
    return settle(who, tau, I.exact(fire[2]), fire[3], fire[6] or '', S, rs, KA, hi, plain), I.manifest(input, manifest)


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    return I.stamp_rows(PRODUCER, name, rows, manifest_text, D, entry_us)
