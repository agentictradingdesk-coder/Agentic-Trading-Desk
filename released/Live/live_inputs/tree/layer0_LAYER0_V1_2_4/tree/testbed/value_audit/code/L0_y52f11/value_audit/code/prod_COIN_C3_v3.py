#!/usr/bin/env python3
# prod_COIN_C3_v3.py EDITION 3 (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z): IMPORT-ONLY edition =
# prod_COIN_C3_v1.py ede3cb7cc06efe43 with exactly these changes: C13 and COIN_C1 are loaded through code/edition_loader_v1.py (each producer's newest row) instead of import prod_C13_v1 and prod_COIN_C1_v1. Every rule line, value and stamp unchanged (proof: the fast path, day() byte-equal to
# the edition in force on 20 and 21 Jul plus T5).
"""prod_COIN_C3_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C3 coin_strength, written from its
card registers/CARD_COIN_C3_V1.md (17 rules, OPEN-1 to OPEN-4 as applied) and its settings registers/SETTINGS_COIN_C3_V1.tsv (22
settings), nothing else. Built on C13 minute_price (prod_C13_v1.py: the minute closes S05 of every roster coin, BTC among them; quotes
beside) and COIN_C1 coin_dial (prod_COIN_C1_v1.py: the coin's 2-hour dial S01, as published), their rows passed as arguments. Per coin
and minute end e: the return over h = 5, 15, 60, 240 minutes, less BTC's, less the median of the roster less BTC (10 coins or more),
both excesses over the coin's dial, and the rank among the roster less BTC (h = 60, 240). Exact (Fraction on C13's Decimals), each value
rounded once to 6 decimals, half up. No clock, no randomness, no file written: same inputs, same rows.
  day(D, inputs=None, ...)       every setting at the 1,440 minute ends of D, per coin of C13's rows of D, with '<S>.quotes_off' and the
                                 population count '<S>.cov_off' (S09 to S12, S17 to S22) beside, switched off; inputs = {'C13': {D-1:
                                 C13.day(D-1), D: C13.day(D)}, 'COIN_C1': {D: COIN_C1.day(D)}} (each (rows, manifest)); with inputs
                                 None it calls C13 and COIN_C1 itself
  at(e_us, coin, inputs=None)    every setting at the last full minute (the same minute function as day()), the variants, and for S01
                                 to S08 and S13 to S16 the window ending at e ('<S>.fire_second_off'); inputs may add 'AT': {'C13':
                                 {coin: C13.at(e, coin), 'BTC': C13.at(e, 'BTC')}, 'COIN_C1': COIN_C1.at(e, coin)}
A row is (coin, as_of_us, value Decimal or None (an int for .cov_off), known_at_us, stale, empty_reason, flags). stamp_rows() gives
the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number).
  python3 -c "import prod_COIN_C3_v1 as P; out, man = P.day('20260917', workers=8); print(sum(len(v) for v in out.values()))" (code/)"""
import csv, datetime, hashlib, os, sys
from bisect import bisect_left
from decimal import Decimal
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL                                                              # E1R edition 3: every other producer through the one loader
C13 = EL.load('C13')                                                                         # E1R edition 3: was import prod_C13_v1 as C13
C1 = EL.load('COIN_C1')                                                                      # E1R edition 3: was import prod_COIN_C1_v1 as C1
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_COIN_C3_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
KIND = {s['setting']: (s['kind'], int(s['h_min'])) for s in SET}
HORIZONS = (5, 15, 60, 240)                                                              # M:r2_horizons_5_15_60_240
MIN_ROSTER = 10                                                                          # M:r5_min_roster_10
REF = 'BTC'                                                                              # M:r3_r4_the_reference_btc_out_of_the_population
STALE = {'BOOK_HOLE'}                                                                    # M:r11_stale_only_book_hole
MAX_STALE_S = 30
REFUSED = C13.REFUSED                                                                    # M:r16_changed_file_refused
PRODUCER = [os.path.abspath(__file__)] + list(C1.PRODUCER) + [SETTINGS]
COV = {s for s, (k, h) in KIND.items() if k in ('x_med', 'x_med_dial', 'rank')}
FIRE = [s for s, (k, h) in KIND.items() if k in ('ret', 'x_btc', 'x_btc_dial')]


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def day_start_us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def r6(x):
    """a Fraction rounded once to 6 decimals, half up (a half away from 0) -> Decimal"""
    s = -1 if x < 0 else 1; q = int((abs(x) * 10 ** 6 + Fraction(1, 2)) // 1)                # M:r2_round_once_6_half_up
    return Decimal(s * q) / Decimal(10 ** 6)


def table(*outs, name='S05'):
    """C13's (or COIN_C1's) rows of one name -> {coin: {as_of_us: (Fraction or None, reason, known_at_us, flags tuple)}}"""
    T = {}
    for out in outs:
        for c, u, v, ka, st, rs, fl in (out or {}).get(name, []):
            T.setdefault(c, {})[u] = (Fraction(v) if v is not None else None, rs, ka, tuple(x for x in fl.split(',') if x))   # M:r1_close_is_C13_S05
    return T


def ret_of(Tc, a, b):
    """rule 2: the return from the close at b to the close at a: (Fraction or None, reason, known_at, flags)"""
    ca = Tc.get(a, (None, 'NO_ROSTER', a, ())); cb = Tc.get(b, (None, 'NO_ROSTER', b, ()))
    if ca[1] is not None:
        return None, ca[1], None, ()                                                     # M:r2_reason_of_close_at_e_first
    if cb[1] is not None:
        return None, cb[1], None, ()                                                     # M:r2_then_the_close_h_back
    return 100 * (ca[0] / cb[0] - 1), None, max(ca[2], cb[2]), tuple(sorted(set(ca[3]) | set(cb[3])))   # M:r2_return_points M:r9_known_at M:r10_flags


def median(S):
    n = len(S)
    return S[n // 2] if n % 2 else (S[n // 2 - 1] + S[n // 2]) / 2                         # M:r5_median_even_mean_of_two


def over_dial(x, d):
    """rule 7: an excess over the coin's dial (as published): (Fraction or None, reason, known_at, flags)"""
    if x[1] is not None:
        return x                                                                         # M:r7_the_excess_reason_first
    if d[1] is not None:
        return None, d[1], None, ()                                                      # M:r7_then_the_dial_reason
    if d[0] == 0:
        return None, 'ZERO_RANGE', None, ()                                              # M:r7_zero_range
    return x[0] / d[0], None, max(x[2], d[2]), tuple(sorted(set(x[3]) | set(d[3])))


def minute(e, T, DL, coins):
    """every setting at the minute end e for every coin: {setting: {coin: (Fraction or None, reason, known_at, flags, n)}}"""
    out = {s: {} for s in KIND}; by = {(k, h): s for s, (k, h) in KIND.items()}
    for h in HORIZONS:
        R = {c: ret_of(T.get(c, {}), e, e - h * MIN) for c in coins}                    # M:r12_D_minus_1_closes_in_T
        pop = [R[c] for c in coins if c != REF and R[c][1] is None]                    # M:r4_population_roster_less_btc_valued
        n = len(pop)
        if n >= MIN_ROSTER:
            S = sorted(q[0] for q in pop); med = median(S)
            pka = max(q[2] for q in pop); pfl = set().union(*[set(q[3]) for q in pop])
        b = R.get(REF)
        for c in coins:
            r = R[c]; d = DL.get(c, {}).get(e, (None, 'NO_ROSTER', e, ()))
            out[by[('ret', h)]][c] = r + (None,)
            if r[1] is not None:
                xb = r                                                                   # M:r3_coin_reason_first
            elif b is None:
                xb = (None, 'NO_BTC', None, ())                                          # M:r3_no_btc
            elif b[1] is not None:
                xb = (None, b[1], None, ())                                              # M:r3_btc_reason
            else:
                xb = (r[0] - b[0], None, max(r[2], b[2]), tuple(sorted(set(r[3]) | set(b[3]))))   # M:r3_x_btc
            if r[1] is not None:
                xm = r                                                                   # M:r6_coin_reason_first
            elif n < MIN_ROSTER:
                xm = (None, 'THIN_ROSTER', None, ())                                     # M:r5_thin_roster
            else:
                xm = (r[0] - med, None, max(r[2], pka), tuple(sorted(set(r[3]) | pfl)))   # M:r6_x_med M:r9_population_known_at
            out[by[('x_btc', h)]][c] = xb + (None,)
            out[by[('x_med', h)]][c] = xm + (n,)
            out[by[('x_btc_dial', h)]][c] = over_dial(xb, d) + (None,)
            out[by[('x_med_dial', h)]][c] = over_dial(xm, d) + (n,)
            if ('rank', h) in by:
                if r[1] is not None or n < MIN_ROSTER:
                    rk = xm                                                              # M:r8_coin_reason_then_thin_roster
                else:
                    others = n - 1 if c != REF else n                                  # M:r8_others_than_the_coin
                    rk = (Fraction(100 * bisect_left(S, r[0]), others), None, xm[2], xm[3])   # M:r8_strictly_below_tie_not_below
                out[by[('rank', h)]][c] = rk + (n,)
    return out


def row(coin, e, x):
    v, reason, ka, fl = x[:4]
    if reason is not None:
        return (coin, e, None, e, reason in STALE, reason, '')                          # M:r10_empty_no_flag M:r11_stale
    return (coin, e, r6(v), ka, False, None, ','.join(fl))


def chunk_job(job):
    es, T, DL, TQ, DQ, coins = job; out = {}
    for e in es:
        a, q = minute(e, T, DL, coins), minute(e, TQ, DQ, coins)                         # M:r15_quotes_beside
        for s in KIND:
            for c in coins:
                out.setdefault((s, c), []).append(row(c, e, a[s][c]))
                out.setdefault((s + '.quotes_off', c), []).append(row(c, e, q[s][c]))
                if s in COV:
                    out.setdefault((s + '.cov_off', c), []).append((c, e, a[s][c][4], e, False, None, ''))   # M:r4_count_beside
    return out


def manifest(*texts):
    return ''.join(l + '\n' for l in sorted({x for t in texts for x in (t or '').splitlines() if x}))


def inputs_of(D, inputs, kw):
    Dp = shift(D, -1); inputs = dict(inputs or {})
    if 'C13' not in inputs:
        inputs['C13'] = {Dp: C13.day(Dp, **kw), D: C13.day(D, **kw)}                     # M:r17_calls_inputs_only_without_them
    if 'COIN_C1' not in inputs:
        inputs['COIN_C1'] = {D: C1.day(D, inputs={'C13': inputs['C13']}, workers=kw.get('workers', 1))}
    return inputs


def tables(D, inputs):
    Dp = shift(D, -1); (oD, mD), (oP, mP) = inputs['C13'][D], inputs['C13'][Dp]; o1, m1 = inputs['COIN_C1'][D]
    coins = list(dict.fromkeys(r[0] for r in oD.get('S05', [])))                         # M:r13_coins_of_C13_rows
    return (coins, table(oD, oP), table(o1, name='S01'), table(oD, oP, name='S05.quotes_off'), table(o1, name='S01.quotes_off'),
            manifest(mD, mP, m1))


def day(D, inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D (rule 17): ({name: [row]}, manifest text)"""
    kw = dict(store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)
    inputs = inputs_of(D, inputs, kw); coins, T, DL, TQ, DQ, man = tables(D, inputs)
    d0 = day_start_us(D); pts = [d0 + k * MIN for k in range(1440)]                      # M:r17_day_1440_minute_ends
    n = max(1, min(workers, 24)); parts = [pts[i::n] for i in range(n)]
    jobs = [(p, T, DL, TQ, DQ, coins) for p in parts if p]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(chunk_job, jobs, chunksize=1)
    else:
        got = [chunk_job(j) for j in jobs]
    names = [s + t for s in KIND for t in ('', '.quotes_off')] + [s + '.cov_off' for s in KIND if s in COV]
    out = {nm: [] for nm in names}
    for nm in names:
        for c in coins:
            rows = [r for g in got for r in g.get((nm, c), [])]
            out[nm].extend(sorted(rows, key=lambda r: r[1]))
    return out, man


def at(e_us, coin, inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin (rule 14): ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = day_start_us(D); mr = e_us - (e_us - d0) % MIN                                  # M:r14_last_full_minute
    kw = dict(store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)
    inputs = inputs_of(D, inputs, kw); coins, T, DL, TQ, DQ, man = tables(D, inputs)
    AT = dict(inputs.get('AT') or {}); ac = dict(AT.get('C13') or {})
    for c in (coin, REF):
        if c not in ac:
            ac[c] = C13.at(e_us, c, **kw)
    a1 = AT.get('COIN_C1') or C1.at(e_us, coin, inputs={'C13': inputs['C13'], 'C13_AT': ac[coin]}, **kw)
    man = manifest(man, ac[coin][1], ac[REF][1], a1[1])
    if ac[coin][0].get('S05', (0,) * 6)[5] == 'NO_ROSTER':
        names = [s + t for s in KIND for t in ('', '.quotes_off')] + [s + '.cov_off' for s in COV] + [s + '.fire_second_off' for s in FIRE]
        return {nm: (coin, e_us, None, e_us, False, 'NO_ROSTER', '') for nm in names}, man   # M:r13_no_roster_at_a_moment
    if coin not in coins:
        return {}, man                                                                   # M:r13_off_the_roster_no_row
    a, q = minute(mr, T, DL, coins), minute(mr, TQ, DQ, coins); out = {}
    for s in KIND:
        out[s] = row(coin, mr, a[s][coin]); out[s + '.quotes_off'] = row(coin, mr, q[s][coin])
        if s in COV:
            out[s + '.cov_off'] = (coin, mr, a[s][coin][4], mr, False, None, '')
    fe = {}
    for c in (coin, REF):
        r = ac[c][0].get('S05.fire_second_off')
        if r is not None:
            fe[c] = dict(T.get(c, {})); fe[c][e_us] = (Fraction(r[2]) if r[2] is not None else None, r[5], r[3], tuple(x for x in r[6].split(',') if x))   # M:r14_mid_in_force_at_e
    dr = a1[0].get('S01.fire_second_off')
    dfe = (Fraction(dr[2]) if dr[2] is not None else None, dr[5], dr[3], tuple(x for x in dr[6].split(',') if x)) if dr else (None, 'NO_ROSTER', e_us, ())
    for s in FIRE:
        k, h = KIND[s]; back = C1.points(e_us, h + 1, True)[h]                           # M:r14_close_h_back_on_the_window_ending_at_e
        r = ret_of(fe.get(coin, {}), e_us, back)
        if k == 'ret':
            x = r
        else:
            b = ret_of(fe.get(REF, {}), e_us, back) if REF in fe else (None, 'NO_BTC', None, ())
            x = r if r[1] is not None else (b if b[1] is not None else (r[0] - b[0], None, max(r[2], b[2]), tuple(sorted(set(r[3]) | set(b[3])))))
            if k == 'x_btc_dial':
                x = over_dial(x, dfe)                                                    # M:r14_over_the_dial_ending_at_e
        out[s + '.fire_second_off'] = row(coin, e_us, x)
    return out, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_COIN_C3_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, MAX_STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
