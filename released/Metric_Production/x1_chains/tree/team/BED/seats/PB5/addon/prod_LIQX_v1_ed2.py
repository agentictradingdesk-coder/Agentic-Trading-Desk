"""prod_LIQX_v1.py (PB5, edition 1, 18 Oct 2026; SANDBOX team/BED/seats/PB5/addon, placed in layer 0 only by the lead and the JUDGE).
THE PRODUCER OF LIQX (the liquidation add-on), to the contract addon_contract_v1 edition 2 (f4ff7cdd45d8004c) and the cards
team/RAWCHECK/notes/BUILD/LIQX edition 4: L2_V1 (S01, S02), L3_V1 (S03, S04), L4_V1 (S05, S06), L5_V1 (LOW, not built),
PRODUCER_LIQX_V1. The year's code read for every rule (WORKING_SESSION_V12 rule 42): prod_A1_v3 98349a4f (the window, the seen rule,
thin_at, rule 16), prod_reader_liquidations_v6 8566228f (the rows, the live spans, thin()), prod_E2_v1 (CARD_E2_V1's reads: touched
files, bad rows after the row read, an arrival-less bad row received with the rows before it), prod_reader_derivative_ticker_v2
eff8ca4d (at(): the last good row RECEIVED by tau, else the day before's file).
INPUT (only inp; never a file, never text but the reader's decimal strings px, am, see FOR EDGE1 below):
  inp['packs']['liquidations'][coin]     = LiqReader(coin).pack(D) (t, arr, side, q, bad, dup, px, am, has_usdt, has_usdc, tr_has,
                                           tr_counts, live_s, live_e) plus 'usdc_expected' (reader v6 usdc_expected(D))
  inp['packs']['derivative_ticker'][coin] = DerivativeTickerReader(coin).pack(D) (t, arr, oi, has_oi, mark, has_mark, bad, dup, meta
                                           with status and scales)
  inp['year']['A1'][S12|S13]             = dict(value, empty_txt, stale, known_at [1 x 1440] of MARKET, day_ok) for D
  inp['year_hist']['A1'][S12|S13]        = the same [7 x 1 x 1440] for D-7 .. D-1, day_ok [7] (B file there, manifest sha16 right)
  inp.get('no_roster')                   True: every coin and MARKET empty NO_ROSTER (L2, L3 empty_reasons; L4 through A1's own reason)
PHASES: phase_a = the row preparation of D per coin as flat numpy partials 'coin.<COIN>.<x>' (NEEDS chunk); phase_b = L4 (B only) and = every S01 to S04 value
(the seen rule needs D-1's minute counts and thin end state at every point; the windows and reads reaching into D-1 come from carry_in).
THE CARRY (X1/carry/LIQX/<D>.npz; ADDON_ARCHITECTURE_V4 section 4, REVIEW_LEAD_EDGE1_V1 X4): per coin the rows of D's liquidation file
stamped after 23:59:00 (so every row stamped after 24:00 too), D's live spans reaching past 24:00, D's minute trade counts, thin(D, 0)'s
end state, the file states (has_usdt, has_usdc, usdc_expected), the ticker reads of open interest and mark at tau 23:59:00 to 23:59:55
and D's last good row per field with its bad-row marks and the file status; the market's latest liquidation stamp received by 24:00.
carry_in None (the first CARRY, contract C4): D-1 is read as having no file: NO_FILE where a window touches D-1, no thin base
(NO_RATE_BASE), no D-1 read for the ticker. A coin of D's roster missing from carry_in (a new roster week) is read the same way.
FOR EDGE1 (posted 20:3xZ): the exact dollars come from the reader's px, am strings (Decimal(px) x Decimal(am), reader v6 dollars()):
_dec_int turns them into integers at the day's decimals with a Fraction brute twin in the tests; a fast reader edition with px_i, am_i
would remove it.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_K = os.path.normpath(os.path.join(HERE, '..', '..', 'EDGE1', 'proposals', 'addon'))
if os.path.isdir(_K) and _K not in sys.path:
    sys.path.insert(0, _K)
import addon_contract_v1 as AC                                                             # edition 2 f4ff7cdd45d8004c

GROUP = 'LIQX'
EDITION = 2
_B = 'team/RAWCHECK/notes/BUILD/LIQX/'
CARDS = {'L2': (_B + 'L2_V1.yaml', 'fcfedb5f36b9004a'), 'L3': (_B + 'L3_V1.yaml', '01e93506bbf45914'),
         'L4': (_B + 'L4_V1.yaml', 'e3d2287be751c1d3'), 'L5': (_B + 'L5_V1.yaml', 'dc26088893ea3f00'),
         'PRODUCER_LIQX': (_B + 'PRODUCER_LIQX_V1.yaml', '2f905491f4f309b9')}
LIQ, TICK = 'liquidations', 'derivative_ticker'

US = 1_000_000
SEC = US
STEP = 5 * US
NPT = 17_280
MIN = 60 * US
DAYUS = 86_400 * US
W60 = 60 * US
TSIL = 960 * US                     # A1 rule 16's T (SETTINGS_A1_V3 market_silence_s, 960 s)
LEVEL = 61 * US                     # E2 rule 5: 61.0 s on Binance, exactly the level is not over it
WAVE = 100_000                      # A4 rule 2 (L4)
CAPM = 10_080                       # L4: the 7-day look-back in minutes
BIG = np.int64(1) << np.int64(62)
KK = np.arange(NPT)

R2 = ['NO_ROSTER', 'NO_FILE', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT']
F2 = ['DUPLICATE_ROW', 'USDC_MISSING', 'NO_RATE_BASE']
R3 = ['NO_ROSTER', 'NO_FILE', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT', 'NO_OI', 'STALE_OI', 'ZERO_OI']
F3 = ['DUPLICATE_ROW', 'NO_RATE_BASE']
R4 = ['NO_FILE', 'NO_WAVE', 'NO_HISTORY', 'ALL_COINS_EMPTY', 'NO_ROSTER', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT']   # L4's list, NO_FILE once


def _n(label, scope, kind, dec, reasons, flags, phase, ms):
    return dict(label=label, scope=scope, grid='5s', kind=kind, decimals=dec, reasons=list(reasons), flag_words=list(flags), phase=phase,
                max_staleness_s=ms)


NAMES = {'S01': _n('liq_print_seconds_share_60s', 'coin', 'float', None, R2, F2, 'B', 60),
         'S02': _n('liq_usdt_saturated_5s', 'coin', 'whole', 0, R2, ['DUPLICATE_ROW', 'NO_RATE_BASE'], 'B', 60),
         'S03': _n('liq_long_usdt_60s_over_oi_bp', 'coin', 'float', None, R3, F3, 'B', 121),
         'S04': _n('liq_short_usdt_60s_over_oi_bp', 'coin', 'float', None, R3, F3, 'B', 121),
         'S05': _n('min_since_long_wave_mkt', 'market', 'float', None, R4, [], 'B', 120),
         'S06': _n('min_since_short_wave_mkt', 'market', 'float', None, R4, [], 'B', 120)}
NEEDS = dict(readers={LIQ: ['t', 'arr', 'side', 'q', 'bad', 'dup', 'px', 'am', 'has_usdt', 'has_usdc', 'tr_has', 'tr_counts', 'live_s',
                            'live_e', 'usdc_expected'],
                      TICK: ['t', 'arr', 'oi', 'has_oi', 'mark', 'has_mark', 'bad', 'dup', 'meta']},
             year={'A1': ['S12', 'S13']}, addon={}, files={}, window_days=7, carry=True, chunk=True)
C2 = {w: i + 1 for i, w in enumerate(R2)}
C3 = {w: i + 1 for i, w in enumerate(R3)}
C4 = {w: i + 1 for i, w in enumerate(R4)}
TR_OK, TR_NOFILE, TR_BAD, TR_NOVAL = 0, 1, 2, 3                                            # a ticker read's raw reason (E2 rules 2 to 4)


class LiqxStop(Exception):
    """the run stops (a value the module cannot hold exactly, an input it cannot read)"""


# ---------------------------------------------------------------- small exact pieces (each with a brute twin in the tests)
def _ic(x, d0):
    """the first point index at or after the time x (ceil)"""
    return -((d0 - np.asarray(x, np.int64)) // STEP)


def _if(x, d0):
    """the last point index at or before the time x (floor)"""
    return (np.asarray(x, np.int64) - d0) // STEP


def _expand(lo, hi):
    """(row id, point index) for every point of each row's interval [lo, hi] clipped to the day (intervals are short: 13 points at most
    here, so the expansion is a few rows' worth)"""
    lo = np.maximum(np.asarray(lo, np.int64), 0); hi = np.minimum(np.asarray(hi, np.int64), NPT - 1)
    ok = lo <= hi; rid = np.flatnonzero(ok); lo, hi = lo[ok], hi[ok]; n = hi - lo + 1
    if len(n) == 0:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    rep = np.repeat(np.arange(len(n)), n); start = np.cumsum(n) - n
    return rid[rep], lo[rep] + (np.arange(int(n.sum())) - start[rep])


def _count(lo, hi):
    """per point the number of intervals [lo, hi] holding it (a difference array of integers, exact)"""
    lo = np.maximum(np.asarray(lo, np.int64), 0); hi = np.minimum(np.asarray(hi, np.int64), NPT - 1); ok = lo <= hi
    d = np.zeros(NPT + 1, np.int64); np.add.at(d, lo[ok], 1); np.add.at(d, hi[ok] + 1, -1)
    return np.cumsum(d)[:NPT]


def _first_per(key, arr):
    """the distinct keys and, per key, the first (smallest) arrival"""
    if len(key) == 0:
        return key, arr
    o = np.lexsort((arr, key)); k, a = key[o], arr[o]
    st = np.r_[True, k[1:] != k[:-1]]
    return k[st], a[st]


def _plain(s):
    p = np.char.partition(s, '.'); ip, dot, fp = p[:, 0], p[:, 1], p[:, 2]
    return np.char.isdigit(ip) & ((dot == '') | np.char.isdigit(fp))


def _fixed(s):
    """edition 2 (BED FINDING L2, 19 Oct 2026: PEPE 10 Oct 2025 file line 1177 px '1e-7', which reader v7 line 236 reads by Decimal):
    a string that is not plain digits but that Decimal reads as a finite number, not negative, is written in fixed point
    (format(Decimal(x), 'f'): '1e-7' -> '0.0000001', '5e2' -> '500'), then takes the same exact path; a plain string is never touched;
    anything else ('nan', 'inf', '-1', '', 'abc') is left as it is and stops the run below"""
    bad = ~_plain(s)
    if not bad.any():
        return s
    import decimal
    s = s.copy()
    for i in np.flatnonzero(bad):
        try:
            d = decimal.Decimal(str(s[i]).strip())
        except decimal.InvalidOperation:
            continue
        if not d.is_finite() or d.is_signed():
            continue
        f = format(d, 'f')
        if len(f) > s.dtype.itemsize // 4:
            s = s.astype('<U%d' % max(len(f), 32))
        s[i] = f
    return s


def _dec_int(s, scale=None):
    """decimal strings ('67000.10') to int64 at 10^-scale (scale = their largest number of decimals when None): (ints, scale); a string
    that is not a plain non-negative decimal stops the run (never a float)"""
    s = np.asarray(s).astype(str)
    if len(s) == 0:
        return np.zeros(0, np.int64), int(scale or 0)
    s = _fixed(s)                                                                         # edition 2 (BED FINDING L2): '1e-7' -> '0.0000001'
    p = np.char.partition(s, '.'); ip, dot, fp = p[:, 0], p[:, 1], p[:, 2]
    ok = np.char.isdigit(ip) & ((dot == '') | np.char.isdigit(fp)) & (np.char.str_len(ip) <= 15) & (np.char.str_len(fp) <= 15)
    if not ok.all():
        raise LiqxStop('a price or amount that is not a plain decimal: %r' % (s[~ok][:3],))
    sc = int(np.char.str_len(fp).max()) if scale is None else int(scale)
    if sc > 15:
        raise LiqxStop('more than 15 decimals')
    fr = np.where(fp == '', '0', np.char.ljust(fp, sc, '0')) if sc > 0 else np.zeros(len(s), '<U1')
    v = ip.astype(np.int64) * (10 ** sc) + (fr.astype(np.int64) if sc > 0 else 0)
    if (ip.astype(np.int64) >= (BIG // (10 ** sc))).any():
        raise LiqxStop('a value that cannot be held exactly')
    return v, sc


def _thin(cnt, base, on, good):
    """reader v6 thin()'s rule (CARD_A1_V5 rule 5, R8): (state per minute or None, end state); None when no count or no base"""
    if cnt is None or base <= 0:
        return None, (on, good)
    st = np.zeros(1440, bool); x = np.asarray(cnt, np.float64) / base
    for i in range(1440):                                                                 # the card's 1,440-step loop (L2 kernel line)
        if x[i] < 0.01:
            on, good = True, 0
        elif on:
            good = good + 1 if x[i] >= 0.20 else 0
            if good >= 5:
                on, good = False, 0
        st[i] = on
    return st, (on, good)


def _bad_eff(arr):
    """E2 rule 3: a row with no arrival of its own is received when the rows before it in the file were (prod_E2_v1 bads())"""
    run = np.maximum.accumulate(np.where(arr > 0, arr, -1)) if len(arr) else arr
    prev = np.r_[-1, run[:-1]] if len(arr) else arr
    eff = np.where(arr > 0, arr, prev)                                                    # M:E2_r3_no_arrival_with_the_row_before
    return eff


# ---------------------------------------------------------------- the ticker reads (CARD_E2_V1 rules 1 to 4; rule 5 by the caller)
def _tick_prep(pk, f):
    """per field: the good rows carrying it by arrival (file index, arrival), the bad rows by effective arrival with the running max of
    their file index, the status code, the scale, the value and dup arrays"""
    meta = pk['meta']; stt = meta.get('status', 'NO_FILE')
    code = TR_NOFILE if stt == 'NO_FILE' else (TR_BAD if stt == 'BROKEN' else TR_OK)
    hasf = np.asarray(pk.get('has_' + f, np.zeros(0, bool)), bool); arr = np.asarray(pk['arr'], np.int64)
    ix = np.flatnonzero(hasf); o = np.argsort(arr[ix], kind='stable'); ix = ix[o]
    bad = np.asarray(pk['bad'], bool); bi = np.flatnonzero(bad); be = _bad_eff(arr)[bi] if len(bi) else np.zeros(0, np.int64)
    ob = np.argsort(be, kind='stable')
    return dict(code=code, ix=ix, a=arr[ix], be=be[ob], bmax=np.maximum.accumulate(bi[ob]) if len(bi) else bi,
                sc=int((meta.get('scales') or {}).get(f, 0)), v=np.asarray(pk.get(f, np.zeros(0, np.int64)), np.int64),
                dup=np.asarray(pk.get('dup', np.zeros(0, bool)), bool), nbad=len(bi))


def _maxbad(T, taus):
    """the largest file index of a bad row received by tau (-1 when none)"""
    j = np.searchsorted(T['be'], taus, 'right') - 1
    return np.where(j >= 0, T['bmax'][np.maximum(j, 0)] if len(T['bmax']) else -1, -1)


def _read(T, taus, prevf):
    """E2 rules 1 to 4 at taus of D (tau >= 00:00 of D): D's file first, else D-1's last good row (prevf from the CARRY); returns
    (raw reason, value, scale, arrival, dup) per tau"""
    n = len(taus); j = np.searchsorted(T['a'], taus, 'right') - 1; foundD = j >= 0
    row = np.where(foundD, T['ix'][np.maximum(j, 0)] if len(T['ix']) else -1, -1)
    useP = ~foundD & bool(prevf['found'])                                                 # M:E2_r1_else_the_day_before
    rc = np.full(n, TR_OK, np.int8)
    tnofile = (T['code'] == TR_NOFILE) | (~foundD & (prevf['code'] == TR_NOFILE))
    tbroken = (T['code'] == TR_BAD) | (~foundD & (prevf['code'] == TR_BAD))
    rc = np.where(tnofile, TR_NOFILE, rc)                                                 # M:E2_r2_no_file
    rc = np.where((rc == TR_OK) & tbroken, TR_BAD, rc)                                    # M:E2_r2_broken_bad_input
    mb = _maxbad(T, taus)
    badD = np.where(foundD, mb > row, mb >= 0)                                            # M:E2_r3_bad_row_after_the_value_row
    badP = ~foundD & np.where(useP, bool(prevf['bad_after']), bool(prevf['any_bad']))
    rc = np.where((rc == TR_OK) & (badD | badP), TR_BAD, rc)
    rc = np.where((rc == TR_OK) & ~foundD & ~useP, TR_NOVAL, rc)                          # M:E2_r4_no_value
    v = np.where(foundD, T['v'][np.maximum(row, 0)] if len(T['v']) else 0, int(prevf['val']))
    sc = np.where(foundD, T['sc'], int(prevf['sc']))
    a = np.where(foundD, T['a'][np.maximum(j, 0)] if len(T['a']) else -1, int(prevf['arr']))
    dp = np.where(foundD, T['dup'][np.maximum(row, 0)] if len(T['dup']) else False, bool(prevf['dup']))
    return rc, v.astype(np.int64), sc.astype(np.int64), a.astype(np.int64), dp


def _lastrow(T):
    """what a read in D+1 falls back to: D's last good row carrying the field, whether a bad row comes after it, any bad row, status"""
    if len(T['ix']):
        r = int(T['ix'][-1]); a = int(T['a'][-1])
        mb = int(T['bmax'][-1]) if len(T['bmax']) else -1
        return dict(found=True, val=int(T['v'][r]), sc=T['sc'], arr=a, dup=bool(T['dup'][r]), bad_after=mb > r, any_bad=T['nbad'] > 0,
                    code=T['code'])
    return dict(found=False, val=0, sc=T['sc'], arr=-1, dup=False, bad_after=False, any_bad=T['nbad'] > 0, code=T['code'])


NOPREV = dict(found=False, val=0, sc=0, arr=-1, dup=False, bad_after=False, any_bad=False, code=TR_NOFILE)


# ---------------------------------------------------------------- phase A
def _prep_coin(D, pk):
    """D's liquidation rows as arrays, the exact USDT dollars of the good rows at the day's decimals"""
    t = np.asarray(pk['t'], np.int64); arr = np.asarray(pk['arr'], np.int64); q = np.asarray(pk['q'], np.int8)
    side = np.asarray(pk['side'], np.int8); bad = np.asarray(pk['bad'], bool); dup = np.asarray(pk['dup'], bool)
    num = np.zeros(len(t), np.int64); nsc = 0
    g = ~bad                                                                              # every good row; L3 keeps the USDT ones (m3)
    if g.any():
        pi, ps = _dec_int(np.asarray(pk['px'])[g]); ai, as_ = _dec_int(np.asarray(pk['am'])[g])
        if (pi > 0).any() and (ai.max() > (BIG // max(int(pi.max()), 1))):
            raise LiqxStop('a row of dollars that cannot be held exactly')
        num[g] = pi * ai; nsc = ps + as_                                                  # A1 rule 2: price x amount, exact
    return dict(t=t, arr=arr, q=q, side=side, bad=bad, dup=dup, num=num, nsc=nsc)


def _l4(D, inp):
    """L4 (S05, S06) for MARKET at the 17,280 points of D from A1 S12, S13 of D-7 to D (B only)"""
    d0 = AC.day0_us(D); U = d0 + KK * STEP; out = {}
    for s_out, s_in in (('S05', 'S12'), ('S06', 'S13')):
        cur = ((inp.get('year') or {}).get('A1') or {}).get(s_in); hist = ((inp.get('year_hist') or {}).get('A1') or {}).get(s_in)
        days = [_yday(hist, k) for k in range(7)] + [_yday(cur, None)]                     # D-7 .. D-1, D (EDGE1 MX4 ruling 20:17:38Z)
        val = np.concatenate([x[0] for x in days]); etx = np.concatenate([x[1] for x in days])
        sta = np.concatenate([x[2] for x in days]); kat = np.concatenate([x[3] for x in days])
        miss = ~np.concatenate([x[4] for x in days])                                      # has False: no B row (a missing day or row)
        ok = (etx == '') & ~miss & np.isfinite(val)
        wave = ok & (val >= WAVE)                                                         # M:L4_r2_wave_100000_or_more
        G = np.arange(len(val)); mw_all = np.maximum.accumulate(np.where(wave, G, -1))    # the last wave index (since_event)
        lm_all = np.maximum.accumulate(np.where(miss, G, -1))                             # the last missing minute
        j = KK // 12; g = 7 * 1440 + j                                                    # m(u): the minute end at or before u
        mw, lm = mw_all[g], lm_all[g]
        capm = CAPM
        found = (mw >= 0) & (g - mw <= capm)                                              # M:L4_cap_10080_minutes
        has_miss = (lm >= 0) & (g - lm <= CAPM)                                           # a missing day inside the look-back
        ok_val = found & (~has_miss | (mw > lm))                                          # M:L4_wave_later_than_the_last_missing_day
        uw, inv = np.unique(etx[g], return_inverse=True)
        unknown = sorted(set(uw) - set(R4) - {''})
        if unknown:
            raise LiqxStop('A1 reasons outside L4 empty_reasons: %s' % unknown)
        a1code = np.array([C4.get(w, 0) for w in uw], np.int8)[inv]                       # a loop over the distinct words only
        rr = np.zeros(NPT, np.int8)
        rr = np.where(miss[g], C4['NO_FILE'], rr)                                         # M:L4_B_file_of_D_missing (no A1 row at m(u))
        rr = np.where((rr == 0) & (a1code > 0), a1code, rr)                               # M:L4_r4_a1_minute_empty_gives_its_reason
        rr = np.where((rr == 0) & ~ok_val & has_miss, C4['NO_HISTORY'], rr)               # M:L4_no_history
        rr = np.where((rr == 0) & ~ok_val, C4['NO_WAVE'], rr)                             # M:L4_no_wave
        mw_us = d0 + (mw - 7 * 1440) * MIN
        MEND = d0 + j * MIN
        x = (U - mw_us) / MIN                                                             # M:L4_minutes_from_the_wave_end_to_u
        v = np.where(rr == 0, x, np.nan)
        stl = sta[g].astype(np.int8)                                                      # M:L4_stale_as_A1_minute
        ka = np.where(rr == 0, kat[g], U)
        out[s_out] = _pack1(v, rr, stl, ka, np.zeros(NPT, np.uint16))
    return out


def _yday(g, k):
    """one B day of A1 S12 or S13 for MARKET as (value, reason word or '', stale, known_at, has) over 1,440 minute ends; k = the day
    index of year_hist (None: year, day D); missing input = has False"""
    if g is None:
        return np.full(1440, np.nan), np.full(1440, ''), np.zeros(1440, np.int8), np.zeros(1440, np.int64), np.zeros(1440, bool)
    def pick(a):                                                                          # MARKET is the last row (addon_inputs_v1: roster, then MARKET)
        a = np.asarray(a)
        a = a[k] if k is not None else a
        a = (a[-1] if a.ndim == 2 else a).reshape(-1)
        return a[::12] if len(a) == NPT else a                                            # A1 comes on the 5 s grid (addon_day_v1): its minute ends
    v = pick(g['value']).astype(np.float64); e = pick(g['empty']).astype(np.int64)
    words = np.array([''] + list(g['reasons']))
    h = pick(g['has']).astype(bool)
    return v, np.where(h, words[e], ''), pick(g['stale']).astype(np.int8), pick(g['known_at']).astype(np.int64), h


def _pack1(v, e, st, ka, fl):
    return dict(value=np.asarray(v, np.float64).reshape(1, NPT), empty=np.asarray(e, np.int8).reshape(1, NPT),
                stale=np.asarray(st, np.int8).reshape(1, NPT), known_at=np.asarray(ka, np.int64).reshape(1, NPT),
                flags=np.asarray(fl, np.uint16).reshape(1, NPT))


TK_KEYS = ('t', 'arr', 'oi', 'has_oi', 'mark', 'has_mark', 'bad', 'dup')
ROW_KEYS = ('t', 'arr', 'q', 'side', 'bad', 'dup', 'num')


def phase_a(D, coins, inp):
    """point-local preparation of D (no D-1 needed), per coin, as a FLAT dict of numpy arrays keyed 'coin.<COIN>.<x>' (contract
    edition 7, NEEDS chunk: the day job may call it per chunk of coins and join the chunks by key name)"""
    if len(set(coins)) != len(coins) or 'MARKET' in coins:
        raise LiqxStop('the coin axis: no repeated coin, MARKET is a scope')
    P = {}
    for c in coins:
        pk = ((inp.get('packs') or {}).get(LIQ) or {}).get(c)
        if pk is None:
            raise LiqxStop('no liquidation pack for %s' % c)
        k = 'coin.%s.' % c
        rows = _prep_coin(D, pk)
        for x in ROW_KEYS:
            P[k + 'r_' + x] = rows[x]
        P[k + 'r_nsc'] = np.array([rows['nsc']], np.int64)
        P[k + 'has_usdt'] = np.array([bool(pk['has_usdt'])]); P[k + 'has_usdc'] = np.array([bool(pk['has_usdc'])])
        P[k + 'usdc_exp'] = np.array([bool(pk.get('usdc_expected', False))]); P[k + 'tr_has'] = np.array([bool(pk['tr_has'])])
        P[k + 'cnt'] = np.asarray(pk['tr_counts'], np.int64)
        P[k + 'live_s'] = np.asarray(pk['live_s'], np.int64); P[k + 'live_e'] = np.asarray(pk['live_e'], np.int64)
        tk = ((inp.get('packs') or {}).get(TICK) or {}).get(c)
        if tk is None:
            P[k + 'tk_status'] = np.array(['MISSING'])
            continue
        meta = tk['meta']
        P[k + 'tk_status'] = np.array([str(meta.get('status', 'NO_FILE'))])
        P[k + 'tk_sc'] = np.array([int((meta.get('scales') or {}).get('oi', 0)), int((meta.get('scales') or {}).get('mark', 0))], np.int64)
        for x in TK_KEYS:
            P[k + 'tk_' + x] = np.asarray(tk.get(x, np.zeros(0, bool if x.startswith('has') or x in ('bad', 'dup') else np.int64)))
    return P


def _unpack(P, c):
    """one coin's phase A arrays back as the dict _coin_values reads"""
    k = 'coin.%s.' % c
    if (k + 'r_t') not in P:
        raise LiqxStop('phase B: no phase A partials for %s' % c)
    rows = {x: P[k + 'r_' + x] for x in ROW_KEYS}; rows['nsc'] = int(P[k + 'r_nsc'][0])
    st = str(P[k + 'tk_status'][0])
    tick = None
    if st != 'MISSING':
        tick = {x: P[k + 'tk_' + x] for x in TK_KEYS}
        tick['meta'] = dict(status=st, scales=dict(oi=int(P[k + 'tk_sc'][0]), mark=int(P[k + 'tk_sc'][1])))
    return dict(rows=rows, has_usdt=bool(P[k + 'has_usdt'][0]), has_usdc=bool(P[k + 'has_usdc'][0]),
                usdc_exp=bool(P[k + 'usdc_exp'][0]), tr_has=bool(P[k + 'tr_has'][0]), cnt=P[k + 'cnt'],
                live_s=P[k + 'live_s'], live_e=P[k + 'live_e'], tick=tick)


# ---------------------------------------------------------------- phase B
def _carry_coin(cc, c):
    """the coin's part of carry_in, or None"""
    if cc is None or ('%s.t' % c) not in cc:
        return None
    return {k[len(c) + 1:]: v for k, v in cc.items() if k.startswith(c + '.')}


def _carry_rows(cp):
    if cp is None:
        z = np.zeros(0, np.int64)
        return dict(t=z, arr=z, q=z.astype(np.int8), side=z.astype(np.int8), bad=z.astype(bool), dup=z.astype(bool), num=z, nsc=0)
    return dict(t=cp['t'], arr=cp['arr'], q=cp['q'], side=cp['side'], bad=cp['bad'], dup=cp['dup'], num=cp['num'], nsc=int(cp['nsc'][0]))


def _merge(a, b):
    """two row sets at one dollar scale (the larger)"""
    sc = max(a['nsc'], b['nsc'])
    na = a['num'] * (10 ** (sc - a['nsc'])); nb = b['num'] * (10 ** (sc - b['nsc']))
    out = {k: np.concatenate([a[k], b[k]]) for k in ('t', 'arr', 'q', 'side', 'bad', 'dup')}
    out['num'] = np.concatenate([na, nb]); out['nsc'] = sc
    return out


def _coin_values(D, c, A, cp, mkt_stale, no_roster, keep_tick=True):
    """S01 to S04 of one coin at the 17,280 points; and the coin's CARRY for D+1"""
    d0 = AC.day0_us(D); d1 = d0 + DAYUS; U = d0 + KK * STEP
    Rd = A['rows']
    keepD = np.ones(len(Rd['t']), bool)                                                   # D's rows, the 00:00:00.000000 ones included (C4)
    rowsD = {k: (v[keepD] if isinstance(v, np.ndarray) else v) for k, v in Rd.items()}
    rowsP = _carry_rows(cp)                                                               # M:L3_M5_the_carry_rows
    R = _merge(rowsP, rowsD)
    t, arr, q, side, bad, dup, num = R['t'], R['arr'], R['q'], R['side'], R['bad'], R['dup'], R['num']
    st = t >= 0                                                                           # a row with no exchange stamp is in no window (X2)
    # --- the seen rule (A1 rule 5) at every point
    hasD = A['has_usdt']
    hasP = bool(cp['has_usdt'][0]) if cp is not None else False
    touchP = U - W60 < d0                                                                 # A1: the 60 s window reaches into D-1
    nofile = ~hasD | (touchP & ~hasP)                                                     # M:L2_X3_D_file_at_every_point
    nofile2 = ~hasD | ((U - 8 * SEC < d0) & ~hasP)                                        # S02: its own window [u - 8 s, u - 3 s)
    sP = cp['live_s'] if cp is not None else np.zeros(0, np.int64); eP = cp['live_e'] if cp is not None else np.zeros(0, np.int64)
    alive = _alive(A['live_s'], A['live_e'], U) | ((U < d0 + MIN) & _alive(sP, eP, U))   # reader v6 alive(): D-1's spans for tau < 00:01
    cntP = cp['cnt'] if (cp is not None and bool(cp['cnt_ok'][0])) else None
    base = float(np.median(cntP)) if cntP is not None else 0.0
    start = (False, 0)
    if cp is not None and not bool(cp['th_none'][0]):
        start = (bool(cp['th_on'][0]), int(cp['th_good'][0]))                             # M:L2_M12_thin_start_from_carry
    thD, _endD = _thin(A['cnt'] if A['tr_has'] else None, base, *start)                    # thin(D, depth 1)
    th0, end0 = _thin(A['cnt'] if A['tr_has'] else None, base, False, 0)                  # thin(D, 0): the CARRY's end state
    KM = KK // 12 - 1                                                                     # thin_at: the last full minute
    lastP_on = bool(cp['th_on'][0]) if (cp is not None and not bool(cp['th_none'][0])) else False
    missP = cp is None or bool(cp['th_none'][0])
    thin_at = np.where(KM < 0, lastP_on, thD[np.maximum(KM, 0)] if thD is not None else False)
    missD = thD is None
    nrb = np.where(KM < 0, missP, missD)                                                  # M:L2_NO_RATE_BASE
    def seen(nf):
        r = np.zeros(NPT, np.int8)
        r = np.where(no_roster, C2['NO_ROSTER'], r)
        r = np.where((r == 0) & nf, C2['NO_FILE'], r)                                     # M:L2_A1r5_no_file
        r = np.where((r == 0) & ~alive, C2['TRADES_HOLE'], r)                             # M:L2_A1r5_trades_hole
        r = np.where((r == 0) & thin_at, C2['THIN_FEED'], r)                              # M:L2_A1r5_thin_feed
        return r.astype(np.int8)
    seen_r, seen_r2 = seen(nofile), seen(nofile2)
    # --- the bad rows (A1 rule 4) per name's window
    tb, badw = t, bad & st                                                                # M:L2_X2_no_stamp_in_no_window
    bad1 = _count(_ic(np.maximum(tb[badw], arr[badw]), d0), _ic(tb[badw] + W60, d0) - 1) > 0
    b2m = badw & (q == 0)                                                                 # M:L2_M14_usdt_bad_rows_only_in_S02
    bad2 = _count(np.maximum(_if(tb[b2m] + 3 * SEC, d0) + 1, _ic(arr[b2m], d0)), _if(tb[b2m] + 8 * SEC, d0)) > 0
    b3 = badw & (q == 0)
    bad3 = _count(_ic(np.maximum(tb[b3], arr[b3]), d0), _ic(tb[b3] + W60, d0) - 1) > 0
    # --- S01: the seconds (s - 1 s, s] of (u - 60 s, u] holding a row received by u
    sec_all = (t[st] + SEC - 1) // SEC; arr_all = arr[st]
    sec, fa = _first_per(sec_all, arr_all)                                                # M:L2_M2_seconds_not_rows
    lo1 = _ic(np.maximum(sec * SEC, fa), d0)                                              # M:L2_M4_received_by_u
    hi1 = _ic((sec + 60) * SEC, d0) - 1                                                   # M:L2_M1_window_open_at_u_less_60
    n1 = _count(lo1, hi1)
    # --- S02: the 5 floor seconds [s, s + 1) of [u - 8 s, u - 3 s), USDT rows received by u
    m2 = st & (q == 0)                                                                    # M:L2_M3_usdt_only
    fs_all = t[m2] // SEC                                                                 # M:L2_M13_floor_seconds
    fs, fa2 = _first_per(fs_all, arr[m2])
    a2, b2 = (fs + 4) * SEC, (fs + 8) * SEC                                               # M:L2_M7_the_3_s_lag
    n2 = _count(_ic(np.maximum(a2, fa2), d0), _if(b2, d0))
    # --- known_at and DUPLICATE_ROW of S01, S02
    ka1 = _maxat(_ic(np.maximum(t[st], arr[st]), d0), _ic(t[st] + W60, d0) - 1, arr[st], U)
    dm = st & dup
    dup1 = _count(_ic(np.maximum(t[dm], arr[dm]), d0), _ic(t[dm] + W60, d0) - 1) > 0
    i2 = np.flatnonzero(m2)
    lo2r = np.maximum(_if(t[i2] + 3 * SEC, d0) + 1, _ic(arr[i2], d0)); hi2r = _if(t[i2] + 8 * SEC, d0)
    ka2 = _maxat(lo2r, hi2r, arr[i2], U)
    dup2 = _count(lo2r[dup[i2]], hi2r[dup[i2]]) > 0
    # --- USDC_MISSING (S01): a USDC file expected and missing for a day the window touches
    umP = (bool(cp['usdc_exp'][0]) and not bool(cp['has_usdc'][0])) if cp is not None else False
    um = (A['usdc_exp'] and not A['has_usdc']) | (touchP & umP)
    # --- S01, S02 out
    r1 = np.where((seen_r == 0) & bad1, C2['BAD_INPUT'], seen_r)
    r2 = np.where((seen_r2 == 0) & bad2, C2['BAD_INPUT'], seen_r2)
    stale1 = np.isin(seen_r, (C2['TRADES_HOLE'], C2['THIN_FEED'])) | mkt_stale            # A1 rule 7's stale reasons, rule 16
    stale2 = np.isin(seen_r2, (C2['TRADES_HOLE'], C2['THIN_FEED'])) | mkt_stale
    f1 = np.where(dup1, 1, 0) | np.where(um, 2, 0) | np.where(nrb, 4, 0)
    f2 = np.where(dup2, 1, 0) | np.where(nrb, 2, 0)
    out = {}
    out['S01'] = _packc(n1 / 60.0, r1, stale1, np.where((r1 == 0) & (ka1 >= 0), ka1, U), f1)
    out['S02'] = _packc((n2 >= 5).astype(np.float64), r2, stale2, np.where((r2 == 0) & (ka2 >= 0), ka2, U), f2)
    # --- L3: the USDT dollars by side over OI x mark at tau = u - 60 s
    good_st = st & ~bad
    m3 = good_st & (q == 0)                                                               # M:L3_M3_usdt_rows_only
    long_, short_ = side == 1, side == -1                                                 # M:L3_M4_sell_is_long
    taus = U - W60                                                                        # M:L3_M1_the_base_before_the_window
    rd = {}
    for f in ('oi', 'mark'):
        rd[f] = _reads(D, A['tick'], f, taus, cp, keep_tick)
    rr3 = {}
    for s_out, sm_ in (('S03', long_), ('S04', short_)):
        mm = m3 & sm_
        lo = _ic(np.maximum(t[mm], arr[mm]), d0); hi = _ic(t[mm] + W60, d0) - 1
        rid, pts = _expand(lo, hi)
        numer = np.zeros(NPT, np.int64); np.add.at(numer, pts, num[mm][rid])              # A1 rule 2, exact; a repeated row counts each time
        kal = np.full(NPT, -1, np.int64); np.maximum.at(kal, pts, arr[mm][rid])
        dmm = mm & dup; dupl = _count(_ic(np.maximum(t[dmm], arr[dmm]), d0), _ic(t[dmm] + W60, d0) - 1) > 0
        r = np.where((seen_r == 0) & bad3, C3['BAD_INPUT'], seen_r).astype(np.int8)
        for f in ('oi', 'mark'):
            rc, v, sc, a, dp = rd[f]
            r = np.where((r == 0) & (rc == TR_NOFILE), C3['NO_FILE'], r)
            r = np.where((r == 0) & (rc == TR_BAD), C3['BAD_INPUT'], r)
            r = np.where((r == 0) & (rc == TR_NOVAL), C3['NO_OI'], r)
            stale_r = (taus - a) > LEVEL                                                  # M:L3_M12_exactly_61_s_not_over
            r = np.where((r == 0) & stale_r, C3['STALE_OI'], r)
        oi, so, aoi, doi = rd['oi'][1], rd['oi'][2], rd['oi'][3], rd['oi'][4]
        mk, sm, amk, dmk = rd['mark'][1], rd['mark'][2], rd['mark'][3], rd['mark'][4]
        r = np.where((r == 0) & (oi == 0), C3['ZERO_OI'], r)
        oi_f, mk_f = oi.astype(np.float64), mk.astype(np.float64)                         # M:L3_M11_never_an_int64_product
        den = oi_f * mk_f                                                                 # M:L3_M2_oi_times_mark
        with np.errstate(divide='ignore', invalid='ignore'):
            val = numer.astype(np.float64) * (10.0 ** (4 + so + sm - R['nsc'])) / den
        ka = np.maximum(np.maximum(kal, aoi), amk)
        stl = np.isin(r, (C3['TRADES_HOLE'], C3['THIN_FEED'], C3['STALE_OI'])) | mkt_stale
        fl = np.where(dupl | doi | dmk, 1, 0) | np.where(nrb, 2, 0)
        out[s_out] = _packc(val, r, stl, np.where(r == 0, ka, U), fl)
    # --- the CARRY for D+1
    tail = t > d1 - W60                                                                   # M:L2_M10_rows_stamped_after_24_00_kept
    co = {k: R[k][tail] for k in ('t', 'arr', 'q', 'side', 'bad', 'dup', 'num')}
    co['nsc'] = np.array([R['nsc']], np.int64)
    pe = A['live_e'] >= d1
    co.update(live_s=A['live_s'][pe], live_e=A['live_e'][pe], cnt=A['cnt'].astype(np.int64), cnt_ok=np.array([A['tr_has']]),
              th_on=np.array([bool(end0[0])]), th_good=np.array([int(end0[1])], np.int64), th_none=np.array([th0 is None]),
              has_usdt=np.array([hasD]), has_usdc=np.array([A['has_usdc']]), usdc_exp=np.array([A['usdc_exp']]))
    taus_c = d1 - W60 + np.arange(12, dtype=np.int64) * STEP                               # tau 23:59:00 to 23:59:55 of D
    for f in ('oi', 'mark'):
        T = _tick_prep(A['tick'], f) if A['tick'] is not None else None
        prevf = _prevf(cp, f)
        if T is None:
            rc = np.full(12, TR_NOFILE, np.int8); v = np.zeros(12, np.int64); sc = np.zeros(12, np.int64); a = np.full(12, -1, np.int64)
            dp = np.zeros(12, bool); lr = dict(NOPREV)
        else:
            rc, v, sc, a, dp = _read(T, taus_c, prevf); lr = _lastrow(T)
        co.update({'r_%s_rc' % f: rc, 'r_%s_v' % f: v, 'r_%s_sc' % f: sc, 'r_%s_a' % f: a, 'r_%s_dup' % f: dp})
        co.update({'l_%s_%s' % (f, k): np.array([lr[k]]) for k in lr})
    return out, {'%s.%s' % (c, k): np.asarray(v) for k, v in co.items()}


def _prevf(cp, f):
    if cp is None or ('l_%s_found' % f) not in cp:
        return dict(NOPREV)
    return {k: cp['l_%s_%s' % (f, k)][0] for k in NOPREV}


def _reads(D, pk, f, taus, cp, keep):
    """the read of field f at every tau = u - 60 s: taus in D from D's file (else D-1's last row); taus in D-1 from the CARRY"""
    d0 = AC.day0_us(D); n = len(taus)
    rc = np.full(n, TR_NOFILE, np.int8); v = np.zeros(n, np.int64); sc = np.zeros(n, np.int64); a = np.full(n, -1, np.int64)
    dp = np.zeros(n, bool)
    inD = taus >= d0
    if pk is not None:
        T = _tick_prep(pk, f)
        x = _read(T, taus[inD], _prevf(cp, f))
        rc[inD], v[inD], sc[inD], a[inD], dp[inD] = x
    else:
        rc[inD] = TR_NOFILE
    if cp is not None and ('r_%s_rc' % f) in cp:
        k = ((taus[~inD] - (d0 - W60)) // STEP).astype(np.int64)                           # tau 23:59:00 + 5 s x k of D-1
        rc[~inD], v[~inD], sc[~inD] = cp['r_%s_rc' % f][k], cp['r_%s_v' % f][k], cp['r_%s_sc' % f][k]
        a[~inD], dp[~inD] = cp['r_%s_a' % f][k], cp['r_%s_dup' % f][k]
    return rc, v, sc, a, dp


def _alive(s, e, U):
    """reader v6 alive(tau): a merged live span [s, e] holds tau"""
    if len(s) == 0:
        return np.zeros(len(U), bool)
    i = np.searchsorted(s, U, 'right') - 1
    return (i >= 0) & (e[np.maximum(i, 0)] >= U)


def _maxat(lo, hi, w, U):
    """per point the largest w among the intervals [lo, hi] holding it (-1 when none)"""
    rid, pts = _expand(lo, hi)
    out = np.full(len(U), -1, np.int64)
    if len(pts):
        np.maximum.at(out, pts, np.asarray(w, np.int64)[rid])
    return out


def _packc(v, e, st, ka, fl):
    e = np.asarray(e, np.int8)
    return dict(value=np.where(e > 0, np.nan, np.asarray(v, np.float64)), empty=e, stale=np.asarray(st, np.int8),
                known_at=np.asarray(ka, np.int64), flags=np.where(e > 0, 0, np.asarray(fl)).astype(np.uint16))


def _market_stale(D, coins, PA, carry_in):
    """A1 rule 16: per point, the whole market's liquidation stream (every roster coin, both contracts, D-1's and D's files, bad and
    repeated rows included; a row with no stamp or no arrival has no time) silent over 960 s, or no such row: stale"""
    d0 = AC.day0_us(D); d1 = d0 + DAYUS; U = d0 + KK * STEP
    cs, ts = [], []
    base = int(carry_in['mkt_last'][0]) if (carry_in is not None and 'mkt_last' in carry_in) else -1
    for c in coins:
        rs = [PA[c]['rows']]
        cp = _carry_coin(carry_in, c)
        if cp is not None:
            rs.append(_carry_rows(cp))
        for r in rs:
            ok = (r['t'] >= 0) & (r['arr'] >= 0)
            cs.append(np.maximum(r['t'], r['arr'])[ok]); ts.append(r['t'][ok])
    c = np.concatenate(cs) if cs else np.zeros(0, np.int64); tt = np.concatenate(ts) if ts else np.zeros(0, np.int64)
    o = np.argsort(c, kind='stable'); c, tt = c[o], tt[o]
    run = np.maximum.accumulate(tt) if len(tt) else tt
    j = np.searchsorted(c, U, 'right') - 1
    L = np.where(j >= 0, run[np.maximum(j, 0)] if len(run) else -1, -1)
    L = np.maximum(L, base)
    silent = (L < 0) | (U - L > TSIL)                                                     # A1 rule 16 (exactly T is not over)
    own = [PA[x]['rows'] for x in coins]
    lastD = -1
    for r in own:
        ok = (r['t'] >= 0) & (r['arr'] >= 0) & (np.maximum(r['t'], r['arr']) <= d1)
        if ok.any():
            lastD = max(lastD, int(r['t'][ok].max()))
    return silent, lastD


def phase_b(D, coins, partials, carry_in, inp):
    """every S01 to S04 value (the windows and reads into D-1 from carry_in), L4 from phase A; carry_out for D+1"""
    A = {c: _unpack(partials, c) for c in coins}
    no_roster = bool(inp.get('no_roster', False))
    mkt_stale, lastD = _market_stale(D, coins, A, carry_in)
    if no_roster:
        mkt_stale = np.zeros(NPT, bool)                                                   # A1 rule 16 does not apply without a roster
    names = {s: dict(value=np.full((len(coins), NPT), np.nan), empty=np.zeros((len(coins), NPT), np.int8),
                     stale=np.zeros((len(coins), NPT), np.int8), known_at=np.zeros((len(coins), NPT), np.int64),
                     flags=np.zeros((len(coins), NPT), np.uint16)) for s in ('S01', 'S02', 'S03', 'S04')}
    carry_out = {'coins': np.array(list(coins)).astype(str), 'mkt_last': np.array([lastD], np.int64)}
    for i, c in enumerate(coins):
        cp = _carry_coin(carry_in, c)
        out, co = _coin_values(D, c, A[c], cp, mkt_stale, no_roster)
        for s, o in out.items():
            for f in AC.FIELDS:
                names[s][f][i] = o[f]
        carry_out.update(co)
    names.update(_l4(D, inp))                                                            # L4: B only, in phase B (inp holds the year grids)
    if no_roster:
        for s in ('S05', 'S06'):
            e = names[s]['empty']; names[s]['value'][:] = np.nan; e[:] = C4['NO_ROSTER']; names[s]['flags'][:] = 0
            names[s]['known_at'][:] = AC.grid(D, '5s')
    return names, carry_out
