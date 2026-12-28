#!/usr/bin/env python3
"""prod_C8_v3.py (LYD for the JUDGE, 6 Oct 2026, board gL, FOR LYD 21:42:06Z: IMPORT-ONLY EDITION 3 = prod_C8_v1.py 60f419fcc995bf17 with ONLY its producer import through code/edition_loader_v1.py, C13 = EL.load('C13'); no rule, line or name changed). Edition 1: prod_C8_v1.py (the JUDGE lane, 5 Oct 2026). PAPER F258. STEP 2 (build): THE PRODUCER OF C8 candle_anatomy, written from its card
registers/CARD_C8_V1.md (16 rules, OPEN O1 and O2 as applied) and its settings registers/SETTINGS_C8_V1.tsv (6 settings), nothing else.
Built on C13 minute_price (prod_C13_v1.py): it takes C13's rows as arguments and reads no file of its own. Per roster coin at a minute end
e: S01 wick share (close - low) / (high - low), S02 body share (close - previous close) / (high - low), S03 range pct 100 (high - low) /
close, from C13's close, high and low at e and C13's close at e - 60 s; the market S04 to S06, the median of each over the coins with a
value. Each quotient exact (integers), rounded once to 12 decimal places, half up, a tie away from zero; a median from the exact
quotients, rounded once. No clock, no randomness, no file written: same inputs, same rows.
  day(D, inputs=None)          every setting at the 1,440 minute ends of D, with the coverage of S04 to S06 beside; inputs =
                               {'C13': {D: C13 day rows, D-1: C13 rows of D-1 (at least 23:59)}}; when None C8 calls prod_C13_v1 itself
  at(e_us, coin, inputs=None)  the read at a moment e: every setting at the last full minute, the candle of the 60 s ending at e beside
                               ('<setting>.fire_second_off'); inputs = {'C13at': {coin: (C13.at(e) rows, C13.at(e - 60 s) rows)}}
A row is (coin or MARKET, as_of_us, value or None, known_at_us, stale, empty_reason, flags); value a Decimal. stamp_rows() gives the 8
stamps. Every rule is one line marked '# M:r<n>_<name>' (n = the card's rule number)."""
import csv, datetime, functools, hashlib, os, sys
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import paths_v1 as PT
import edition_loader_v1 as EL; C13 = EL.load('C13')  # edition 3: C13 through the loader (code/edition_loader_v1.py)
import prod_stamper_v2 as ST
US = 1_000_000; MIN = 60 * US
SETTINGS = os.path.abspath(os.path.join(HERE, '..', 'registers', 'SETTINGS_C8_V1.tsv'))
SET = [r for r in csv.DictReader((l for l in open(SETTINGS) if not l.startswith('#')), delimiter='\t')]
QTY = {s['setting']: s['quantity'] for s in SET}
COIN_SETS = [s['setting'] for s in SET if s['scope'] == 'coin']; MKT_SETS = [s['setting'] for s in SET if s['scope'] == 'market']
OF = {'S04': 'S01', 'S05': 'S02', 'S06': 'S03'}                                       # M:r10_market_of_the_coin_setting
STALE_REASONS = {'TRADES_HOLE', 'THIN_FEED'}                                          # M:stale_reasons
STALE_S = 60                                                                          # M:max_staleness_60s
DEC = 12                                                                              # M:r6_twelve_decimals
REFUSED = C13.REFUSED                                                                 # M:r15_checksum
PRODUCER = [os.path.abspath(__file__)] + C13.PRODUCER + [SETTINGS]


def ints(*xs):
    """Decimals -> integers on one scale (their ratio unchanged)"""
    e = min(min(x.as_tuple().exponent for x in xs), 0)
    return [int(x.scaleb(-e)) for x in xs]


def q12(n, d):
    """the quotient n / d (integers, d > 0) rounded once to 12 decimal places, half up, a tie away from zero"""
    q, r = divmod(abs(n) * 10 ** DEC, d)
    if 2 * r >= d:
        q += 1                                                                        # M:r6_half_up_away_from_zero
    return Decimal(-q if n < 0 else q).scaleb(-DEC)


def cmp(a, b):
    return (a[0] * b[1] > b[0] * a[1]) - (a[0] * b[1] < b[0] * a[1])


def median(xs):
    """the median of exact quotients (n, d), d > 0: the middle one, or the mean of the two middle ones"""
    s = sorted(xs, key=functools.cmp_to_key(cmp)); k = len(s)
    if k % 2:
        return s[k // 2]                                                              # M:r10_odd_middle
    (a, b), (c, d) = s[k // 2 - 1], s[k // 2]
    return (a * d + c * b, 2 * b * d)                                                 # M:r10_even_mean_of_two


def fl_of(row):
    return {x for x in (row[6] or '').split(',') if x}


def coin_value(q, cur, prev, P):
    """(reason or None, exact (n, d), value, known_at, stale, flags) of quantity q at P from C13's rows cur = (close, high, low, no
    trade) at P and prev = C13's close row at P - 60 s (rules 1 to 9)"""
    r1, r2, r3, r4 = cur                                                              # M:r1_candle_of_e
    if r1[5] is not None:
        return r1[5], None, None, P, bool(r1[4]), []                                  # M:r7_c13_reason_passes
    if r4[2] == 1:
        return 'NO_TRADE', None, None, P, False, []                                   # M:r7_no_trade
    cl, hi, lo = r1[2], r2[2], r3[2]; fl = fl_of(r1); ka = r1[3]
    if q == 'range pct':
        n, d = ints(hi - lo, cl); n *= 100                                            # M:r5_range_pct
    elif hi == lo:
        return 'NO_RANGE', None, None, P, False, []                                   # M:r7_no_range
    elif q == 'wick share':
        n, d = ints(cl - lo, hi - lo)                                                 # M:r3_wick_share
    else:
        if prev is None or prev[5] is not None:
            return 'NO_PREV_CLOSE', None, None, P, False, []                          # M:r7_no_prev_close
        n, d = ints(cl - prev[2], hi - lo)                                            # M:r2_previous_close M:r4_body_share
        fl |= fl_of(prev); ka = max(ka, prev[3])                                      # M:r8_flags_of_rows_read M:r9_known_at
    return None, (n, d), q12(n, d), ka, False, sorted(fl)


def coin_row(c, P, v):
    if v[0] is not None:
        return (c, P, None, P, v[4], v[0], '')                                        # M:r8_empty_no_flags
    return (c, P, v[2], v[3], False, None, ','.join(v[5]))


def market_value(vals, P):
    """vals = [(coin, coin_value)] -> (the market row, its coverage row) (rules 10 to 12)"""
    vis = [(c, v) for c, v in vals if v[0] is None]; left = {c: v[0] for c, v in vals if v[0] is not None}
    if not vis:
        rs = set(left.values()); common = (rs.pop() if len(rs) == 1 else 'ALL_COINS_EMPTY') if left else 'NO_ROSTER'   # M:r11_common_reason
        st = bool(left) and all(r in STALE_REASONS for r in left.values())            # M:r11_stale_when_every_reason_stale
        return ('MARKET', P, None, P, st, common, ''), ('MARKET', P, 0, P, False, None, '')
    n, d = median([v[1] for c, v in vis])                                             # M:r10_median_of_exact_quotients
    fl = sorted({f for c, v in vis for f in v[5]} | {'BAD_INPUT:%s' % c for c, r in left.items() if r == 'BAD_INPUT'})   # M:r12_market_flags
    return ('MARKET', P, q12(n, d), max(v[3] for c, v in vis), False, None, ','.join(fl)), ('MARKET', P, len(vis), P, False, None, '')   # M:r10_coverage


def index(*outs):
    """C13 day rows (one or more days) -> {(coin, as_of): (close, high, low, no trade rows)}"""
    ix = {}
    for out in outs:
        rows = {s: {(r[0], r[1]): r for r in out.get(s, [])} for s in ('S01', 'S02', 'S03', 'S04')}
        for k, r1 in rows['S01'].items():
            ix[k] = (r1, rows['S02'][k], rows['S03'][k], rows['S04'][k])
    return ix


def _c13_inputs(D, store, packs, forensics, workers, expected, ro):
    """C13's rows of D and of 23:59 of D - 1 (the previous close of 00:00), when the caller gives none"""
    cur, man = C13.day(D, store, packs, forensics, workers, expected); prev = {}
    for coin, sym in (ro[2] if ro else []):
        o, m2 = C13.at(C13.day_start_us(D) - MIN, coin, store, packs, forensics, 1, expected); man += m2
        for k in ('S01', 'S02', 'S03', 'S04'):
            if k in o:
                prev.setdefault(k, []).append(o[k])
    return {'C13': {D: cur, C13.shift(D, -1): prev}, 'manifest': man}


def day(D, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, inputs=None):
    """every setting at the 1,440 minute ends of D (rule 16): ({name: [row]}, manifest text)"""
    d0 = C13.day_start_us(D); points = [d0 + k * MIN for k in range(1440)]           # M:r16_day_call
    ro = C13.roster(D, forensics)
    if inputs is None:
        inputs = _c13_inputs(D, store, packs, forensics, workers, expected, ro)
    ix = index(*inputs['C13'].values()); coins = [c for c, s in ro[2]] if ro else []  # M:r14_roster_coins
    out = {s: [] for s in COIN_SETS + MKT_SETS + [s + '.coverage' for s in MKT_SETS]}
    for P in points:
        vals = {s: [] for s in COIN_SETS}
        for c in coins:
            cur, pv = ix[(c, P)], ix.get((c, P - MIN))
            for s in COIN_SETS:
                v = coin_value(QTY[s], cur, pv[0] if pv else None, P); vals[s].append((c, v)); out[s].append(coin_row(c, P, v))
        for s in MKT_SETS:
            row, cov = market_value(vals[OF[s]], P); out[s].append(row); out[s + '.coverage'].append(cov)
    return out, inputs.get('manifest', '')


def at(e_us, coin=None, store=None, packs=None, forensics=PT.FOR, workers=1, expected=None, inputs=None):
    """the read at the moment e (rule 13): the coin named and the market at the last full minute, the 60 s ending at e beside"""
    D = datetime.datetime.fromtimestamp(e_us // US, datetime.timezone.utc).strftime('%Y%m%d')
    d0 = C13.day_start_us(D); m_r = e_us - (e_us - d0) % MIN                         # M:r13_last_full_minute
    ro = C13.roster(D, forensics); coins = [c for c, s in ro[2]] if ro else []; man = ''
    if inputs is None:
        atr = {}
        for c in coins:
            a, m1 = C13.at(e_us, c, store, packs, forensics, 1, expected); b, m2 = C13.at(e_us - MIN, c, store, packs, forensics, 1, expected)
            atr[c] = (a, b); man += m1 + m2
    else:
        atr = inputs['C13at']; man = inputs.get('manifest', '')
    out = {}
    for P, sfx in ((m_r, ''), (e_us, '.fire_second_off')):                            # M:r13_fire_second_beside
        vals = {s: [] for s in COIN_SETS}
        for c in coins:
            a, b = atr[c]; cur = tuple(a[k + sfx] for k in ('S01', 'S02', 'S03', 'S04')); pv = b.get('S01' + sfx)
            for s in COIN_SETS:
                v = coin_value(QTY[s], cur, pv, P); vals[s].append((c, v))
                if c == coin:
                    out[s + sfx] = coin_row(c, P, v)
        for s in MKT_SETS:
            row, cov = market_value(vals[OF[s]], P); out[s + sfx] = row
            if not sfx:
                out[s + '.coverage'] = cov
    if ro is None and coin:
        for s in COIN_SETS:
            out[s] = (coin, m_r, None, m_r, False, 'NO_ROSTER', '')                   # M:r11_coin_no_roster
    return out, man


def stamp_rows(name, rows, manifest_text, D, entry_us=None):
    """the 8 stamps of each row: ST.stamp per value; source = the day's manifest (C13's files), by name and sha16"""
    src = [('SOURCE_C8_%s.txt' % D, hashlib.sha256(manifest_text.encode()).hexdigest()[:16])]
    return [ST.stamp('%s:%s' % (name, who), v, PRODUCER, src, P, ka, entry_us, STALE_S, st, rs, [x for x in fl.split(',') if x])
            for who, P, v, ka, st, rs, fl in rows]
