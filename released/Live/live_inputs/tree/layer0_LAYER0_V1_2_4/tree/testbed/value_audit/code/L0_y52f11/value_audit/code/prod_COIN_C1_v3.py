#!/usr/bin/env python3
# prod_COIN_C1_v3.py EDITION 3 (E1R for the JUDGE, 6 Oct 2026, PAPER F258; FOR ALL 21:41:50Z THE IMPORT FIX SPLIT, FOR E1R 21:42:06Z): IMPORT-ONLY edition =
# prod_COIN_C1_v1.py 2b552f127b0c4f3c with exactly these changes: C13 is loaded through code/edition_loader_v1.py (C13's newest row) instead of import prod_C13_v1. Every rule line, value and stamp unchanged (proof: the fast path, day() byte-equal to
# the edition in force on 20 and 21 Jul plus T5).
"""prod_COIN_C1_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF COIN_C1 coin_dial, C1a (S01 c1_dial_2h,
S02 c1_dial_15m, S03 c1_heat), written from its card registers/CARD_COIN_C1_V1.md (15 rules, OPEN-1 to OPEN-5 as applied) and its
settings registers/SETTINGS_COIN_C1_V1.tsv (3 settings), nothing else; C1b (S04 to S19) waits for A6. Built on C13 minute_price
(prod_C13_v1.py): a coin's close at a minute end is C13's S05 (the mid of the book_ticker top in force: stamped by it and received by
it; quotes beside, S05.quotes_off). It reads no stream itself and stamps through prod_stamper_v2.py. Values exact (Fraction on C13's
Decimals), rounded once to 6 decimals, half up. No clock, no randomness, no file written: same inputs, same rows.
  day(D, inputs=None, ...)       every setting at the 1,440 minute ends of D, per coin of C13's rows of D, with '<S>.whole_window_off'
                                 and '<S>.quotes_off' beside, switched off; inputs = {'C13': {D-1: C13.day(D-1), D: C13.day(D)}}
                                 (each C13's (rows, manifest)); with inputs None it calls C13.day() itself
  at(e_us, coin, inputs=None)    the read at a moment e: every setting at the last full minute (the minute end at or before e), the
                                 window ending at e beside ('<S>.fire_second_off': the mid in force at e, C13.at's S05.fire_second_off,
                                 and the minute closes before e), and the two variants; inputs may add 'C13_AT': C13.at(e, coin)
Both return ({name: [row]} or {name: row}, the manifest); a row is (coin, as_of_us, value Decimal or None, known_at_us, stale,
empty_reason, flags). stamp_rows() gives the 8 stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number).
COIN_C3 and COIN_C10 take these rows as arguments (STEP2_BUILD_SKILL_V2).
  python3 -c "import prod_COIN_C1_v1 as P; out, man = P.day('20260917', workers=8); print(sum(len(v) for v in out.values()))" (code/)"""
import csv, datetime, hashlib, os, sys
from decimal import Decimal
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL                                                              # E1R edition 3: every other producer through the one loader
C13 = EL.load('C13')                                                                         # E1R edition 3: was import prod_C13_v1 as C13
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_COIN_C1_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
NAMES = tuple(s['setting'] for s in SET)
WIN = {'S01': (120, 60), 'S02': (15, 8)}                                                 # M:r2_windows_120_15 M:r4_cov_60_of_120_8_of_15
STALE = {'BOOK_HOLE'}                                                                    # M:r9_stale_only_book_hole
MAX_STALE_S = 30                                                                         # M:stamp_max_staleness_30s
REFUSED = C13.REFUSED                                                                    # M:r14_changed_file_refused
PRODUCER = [os.path.abspath(__file__)] + list(C13.PRODUCER) + [SETTINGS]


def shift(D, k):
    return (datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)).strftime('%Y%m%d')


def day_start_us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def r6(x):
    """a Fraction rounded once to 6 decimals, half up (a half away from 0) -> Decimal"""
    s = -1 if x < 0 else 1; q = int((abs(x) * 10 ** 6 + Fraction(1, 2)) // 1)                # M:r5_round_once_6_half_up
    return Decimal(s * q) / Decimal(10 ** 6)


def table(*outs, name='S05'):
    """C13's rows of one name -> {coin: {as_of_us: (mid Fraction or None, reason, known_at_us, [flags])}}"""
    T = {}
    for out in outs:
        for c, u, v, ka, st, rs, fl in (out or {}).get(name, []):
            T.setdefault(c, {})[u] = (Fraction(v) if v is not None else None, rs, ka, [x for x in fl.split(',') if x])   # M:r1_close_is_C13_S05
    return T


def points(e, n, fire=False):
    """the moments of a window of n closes ending at e: the minute ends e, e - 1 min, ... (rule 2); at a fire second, e itself and the
    n - 1 minute ends before e (rule 12)"""
    if not fire:
        return [e - j * MIN for j in range(n)]                                           # M:r2_minute_ends_e_less_119_to_e
    mr = ((e - 1) // MIN) * MIN
    return [e] + [mr - j * MIN for j in range(n - 1)]                                    # M:r12_fire_window_e_and_minute_ends_before


def dial(cl, cov):
    """rules 3 to 9 on the closes cl, the close at e first: (range, value, reason, known_at, flags), range and value exact"""
    m0, r0 = cl[0][0], cl[0][1]
    if r0 is not None:
        return None, None, r0, None, []                                                  # M:r3_close_at_e_empty_its_reason
    v = [x for x in cl if x[1] is None]
    if len(v) < cov:
        return None, None, 'SHORT_WINDOW', None, []                                      # M:r4_short_window_not_stale
    hi = max(x[0] for x in v); lo = min(x[0] for x in v)                                 # M:r5_largest_less_smallest_valued
    return hi - lo, 100 * (hi - lo) / m0, None, max(x[2] for x in v), sorted({f for x in v for f in x[3]})   # M:r5_over_close_at_e M:r7_known_at_latest M:r8_flags_union


def heat(a, b):
    """rule 6: S03 from S01's result a and S02's result b"""
    if a[2] is not None:
        return None, None, a[2], None, []                                                # M:r6_s01_reason_first
    if b[2] is not None:
        return None, None, b[2], None, []                                                # M:r6_then_s02_reason
    if a[0] == 0:
        return None, None, 'ZERO_RANGE', None, []                                        # M:r6_zero_range
    return None, b[0] / a[0], None, a[3], a[4]                                           # M:r6_range15_over_range120 M:r8_s01_flags


def three(get, e, fire=False, whole=False):
    """S01, S02, S03 at e from a close getter get(u) -> (mid, reason, known_at, flags)"""
    a = dial([get(u) for u in points(e, 120, fire)], 120 if whole else WIN['S01'][1])  # M:r13_whole_window_beside
    b = dial([get(u) for u in points(e, 15, fire)], 15 if whole else WIN['S02'][1])
    return {'S01': a, 'S02': b, 'S03': heat(a, b)}


def row(coin, e, res):
    rng, v, reason, ka, fl = res
    if reason is not None:
        return (coin, e, None, e, reason in STALE, reason, '')                          # M:r8_empty_no_flag M:r9_stale M:r7_empty_known_at_e
    return (coin, e, r6(v), ka, False, None, ','.join(fl))


def getter(Tc):
    return lambda u: Tc.get(u, (None, 'NO_ROSTER', u, []))                              # M:r11_no_row_not_on_that_day_roster


def coin_job(job):
    coin, Tc, Qc, pts = job; g, q = getter(Tc), getter(Qc); out = {}
    for e in pts:
        for tag, res in (('', three(g, e)), ('.whole_window_off', three(g, e, whole=True)), ('.quotes_off', three(q, e))):   # M:r13_quotes_beside
            for sid in NAMES:
                out.setdefault(sid + tag, []).append(row(coin, e, res[sid]))
    return coin, out


def manifest(*texts):
    return ''.join(l + '\n' for l in sorted({x for t in texts for x in (t or '').splitlines() if x}))


def day(D, inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """every setting at the 1,440 minute ends of D (rule 15): ({name: [row]}, manifest text)"""
    Dp = shift(D, -1)
    if inputs is None:
        kw = dict(store=store, packs=packs, forensics=forensics, workers=workers, expected=expected)
        inputs = {'C13': {Dp: C13.day(Dp, **kw), D: C13.day(D, **kw)}}                  # M:r15_calls_C13_only_without_inputs
    (oD, mD), (oP, mP) = inputs['C13'][D], inputs['C13'][Dp]                             # M:r10_window_into_D_minus_1
    coins = list(dict.fromkeys(r[0] for r in oD.get('S05', [])))                         # M:r11_coins_of_C13_rows
    d0 = day_start_us(D); pts = [d0 + k * MIN for k in range(1440)]                      # M:r15_day_1440_minute_ends
    T = table(oD, oP); Q = table(oD, oP, name='S05.quotes_off')
    jobs = [(c, T.get(c, {}), Q.get(c, {}), pts) for c in coins]
    if workers > 1 and len(jobs) > 1:
        from multiprocessing import Pool
        with Pool(workers) as p:
            got = p.map(coin_job, jobs, chunksize=1)
    else:
        got = [coin_job(j) for j in jobs]
    out = {n + t: [] for n in NAMES for t in ('', '.whole_window_off', '.quotes_off')}
    for c, o in got:
        for k, v in o.items():
            out[k].extend(v)
    return out, manifest(mD, mP)


def at(e_us, coin, inputs=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None):
    """the read at the moment e for the coin (rule 12): ({name: row}, manifest text)"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d'); Dp = shift(D, -1)
    d0 = day_start_us(D); mr = e_us - (e_us - d0) % MIN                                  # M:r12_last_full_minute
    kw = dict(store=store, packs=packs, forensics=forensics, workers=workers, expected=expected); inputs = dict(inputs or {})
    c13 = inputs.get('C13') or {Dp: C13.day(Dp, **kw), D: C13.day(D, **kw)}
    got, mA = inputs.get('C13_AT') or C13.at(e_us, coin, **kw)
    (oD, mD), (oP, mP) = c13[D], c13[Dp]; man = manifest(mD, mP, mA)
    names = [n + t for n in NAMES for t in ('', '.whole_window_off', '.quotes_off', '.fire_second_off')]
    if 'S05' not in got:
        return {}, man                                                                   # M:r11_off_the_roster_no_row
    if got['S05'][5] == 'NO_ROSTER':
        return {n: (coin, e_us, None, e_us, False, 'NO_ROSTER', '') for n in names}, man   # M:r11_no_roster_at_a_moment
    T = table(oD, oP); Q = table(oD, oP, name='S05.quotes_off'); g, q = getter(T.get(coin, {})), getter(Q.get(coin, {}))
    fc = got['S05.fire_second_off']; fe = (Fraction(fc[2]) if fc[2] is not None else None, fc[5], fc[3], [x for x in fc[6].split(',') if x])
    gf = lambda u: fe if u == e_us else g(u)                                             # M:r12_mid_in_force_at_e
    out = {}
    for tag, res in (('', three(g, mr)), ('.whole_window_off', three(g, mr, whole=True)), ('.quotes_off', three(q, mr))):
        for sid in NAMES:
            out[sid + tag] = row(coin, mr, res[sid])
    res = three(gf, e_us, fire=True)
    for sid in NAMES:
        out[sid + '.fire_second_off'] = row(coin, e_us, res[sid])                       # M:r12_fire_second_beside
    return out, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest, by name and sha16"""
    src = [('SOURCE_COIN_C1_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, MAX_STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
