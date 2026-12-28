#!/usr/bin/env python3
"""prod_COST_v1.py (PB1, 18 Oct 2026; SANDBOX team/BED/seats/PB1/addon, placed in layer 0 only by the lead and the JUDGE). PAPER mode.
THE COST PRODUCER of the add-on: what crossing Binance's book costs per coin every 5 s (17,280 points a coin, 00:00:00 to 23:59:55 of
D), written from the signed cards COST edition 6 (PRODUCER_COST_V1, K1 to K3) to the contract K/addon_contract_v1.py (edition 4) on the
kernels K/addon_grid_v3.py (edit 2: in_force, walk_book_exact) and the row helpers of prod_BOOKX_v1.py (one place: WORKING_SESSION_V12
rule 32; the two run in one process on the same packs, PRODUCER_COST_V1 implementation).
  S01        K1  half the quoted spread of the bookTicker row in force, bps of its mid; S02, S03 its hour cell over the 14 days before D
  S04, S05   K2  the cost of a 10,000 USDT buy (sell: proceeds) walking the snapshot levels in force, bps of the same row's mid;
  S06 to S11 K2  the hour cells: median and nearest-rank p90 of S04 (S05), and the EXHAUSTED share
  S12 to S19 K3  the same at 50,000 USDT
THE PHASES (ADDON_ARCHITECTURE_V4 section 4): phase_a(D) reads D's packs only (every point 00:00:05 to 24:00:00 from D's rows, D's head
and tail rows); phase_b(D) joins the CARRY of D-1 (its tail rows, in file order before D's) to D's head and recomputes every point whose
row in force or seen test can reach a row of D-1 (the 00:00:00 point, a row stamped and received at exactly 00:00:00.000000, the first
points), then the table pass from inp['x1']['COST'] (S01, S04, S05, S12, S13 of D-14 to D-1, the minute ends of each UTC hour).
R1 (rows with no stamp): K1 is the D2 family, K2 and K3 the D3 family: the row stands at the row before's stamp and arrival ('fill').
EXACT: the spread and the walks on the readers' integers (walk_book_exact: int64 dollars at 10^(pp + qp), the last level's part a
fraction); each cost is one integer numerator over one integer denominator, divided once (float64 when both are below 2^53, which IEEE
rounds correctly; Python integers otherwise). No pandas, no text, no loop over rows or points (a loop over coins)."""
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.append(_HERE)
import prod_BOOKX_v1 as BX                   # noqa: E402  (the shared row helpers: one place)
G = BX.G                                     # addon_grid_v3 edit 2
C = BX.C                                     # addon_contract_v1 edition 4

GROUP = 'COST'
EDITION = 1
_CD = 'team/RAWCHECK/notes/BUILD/COST/'
CARDS = {
    'PRODUCER_COST': (_CD + 'PRODUCER_COST_V1.yaml', '545898a3f80ebd6f'),
    'K1': (_CD + 'K1_V1.yaml', '3347a81d3ae36c77'),
    'K2': (_CD + 'K2_V1.yaml', '7c794b9649f14ade'),
    'K3': (_CD + 'K3_V1.yaml', 'e44921cc569d0c56'),
}
US = BX.US
STEP = BX.STEP
NPT = BX.NPT
DAY = BX.DAY
CAP1 = 30 * US                                # K1's seen rule (CARD_D2_V3 rule 3)
CAP2 = 15 * US                                # K2, K3's seen rule (CARD_D3_V4 rule 3)
KEEP1 = CAP1 + 5 * US                         # the CARRY's tails
KEEP2 = CAP2 + 5 * US
HEAD_MARGIN = 1_800 * US   # 30 min (was 60 s): a CARRY row received up to HEAD_MARGIN - STEP = 1,795 s after D's first good row is recomputed, not refused (METRIC_AUDIT2 measured the edge)
NOTIONAL = (10_000, 50_000)                   # USDT: K2, K3
FIT_DAYS = 14
FLOOR = 600                                   # the cells' floor: at least 600 of the 840 minute ends

R1 = ['NO_FILE', 'BOOK_HOLE', 'BAD_INPUT', 'NO_HISTORY', 'FEW_VALUES']
R2 = ['NO_FILE', 'BOOK_HOLE', 'BAD_INPUT', 'NO_LEVELS', 'EXHAUSTED', 'NO_HISTORY', 'FEW_VALUES']


def _n(label, reasons, stal):
    return dict(label=label, scope='coin', grid='5s', kind='float', decimals=None, reasons=list(reasons), flag_words=[], phase='B',
                max_staleness_s=stal)


NAMES = {
    'S01': _n('half_spread_bps', R1, 30),
    'S02': _n('half_spread_hour_median_bps', R1, 86400),
    'S03': _n('half_spread_hour_p90_bps', R1, 86400),
    'S04': _n('walk_buy_10k_bps', R2, 15),
    'S05': _n('walk_sell_10k_bps', R2, 15),
    'S06': _n('walk_buy_10k_hour_median_bps', R2, 86400),
    'S07': _n('walk_buy_10k_hour_p90_bps', R2, 86400),
    'S08': _n('walk_sell_10k_hour_median_bps', R2, 86400),
    'S09': _n('walk_sell_10k_hour_p90_bps', R2, 86400),
    'S10': _n('walk_buy_10k_hour_exhausted_share', R2, 86400),
    'S11': _n('walk_sell_10k_hour_exhausted_share', R2, 86400),
    'S12': _n('walk_buy_50k_bps', R2, 15),
    'S13': _n('walk_sell_50k_bps', R2, 15),
    'S14': _n('walk_buy_50k_hour_median_bps', R2, 86400),
    'S15': _n('walk_buy_50k_hour_p90_bps', R2, 86400),
    'S16': _n('walk_sell_50k_hour_median_bps', R2, 86400),
    'S17': _n('walk_sell_50k_hour_p90_bps', R2, 86400),
    'S18': _n('walk_buy_50k_hour_exhausted_share', R2, 86400),
    'S19': _n('walk_sell_50k_hour_exhausted_share', R2, 86400),
}
POINT = {'S04': (0, 'buy'), 'S05': (0, 'sell'), 'S12': (1, 'buy'), 'S13': (1, 'sell')}
# the hour cells: name -> (the point name it reads, 'median' | 'p90' | 'share')
TABLE = {'S02': ('S01', 'median'), 'S03': ('S01', 'p90'),
         'S06': ('S04', 'median'), 'S07': ('S04', 'p90'), 'S08': ('S05', 'median'), 'S09': ('S05', 'p90'),
         'S10': ('S04', 'share'), 'S11': ('S05', 'share'),
         'S14': ('S12', 'median'), 'S15': ('S12', 'p90'), 'S16': ('S13', 'median'), 'S17': ('S13', 'p90'),
         'S18': ('S12', 'share'), 'S19': ('S13', 'share')}
NEEDS = dict(
    readers={'book_ticker': BX.BT_KEYS, 'book_snapshot_25': BX.SS_KEYS},
    year={'D2': ['S04'], 'D3': ['S01']},                  # the raw checks only (minute ends): D2 S04 (MARKET), D3 S01
    addon={'COST': ['S01', 'S04', 'S05', 'S12', 'S13']},  # inp['x1']['COST'][Snn]: D-14 .. D-1 with a leading day axis
    files={},
    window_days=FIT_DAYS,
    carry=True,
    chunk=True,                                           # contract ed7: phase_a per chunk of coins (per-coin calls joined = one call: tested)
)
CarryRefused = BX.CarryRefused


# ----------------------------------------------------------------------------------------------------------------- exact ratios
def ratio_bps(num, den):
    """num / den x 10,000 for integer arrays (object or int64), correctly rounded: float64 when num x 10,000 and den are below 2^53
    (exact operands, one IEEE division), Python integers otherwise"""
    num = np.asarray(num, dtype=object); den = np.asarray(den, dtype=object)
    out = np.full(num.shape, np.nan)
    for i in range(num.size):
        n, d = int(num.flat[i]) * 10_000, int(den.flat[i])
        if d == 0:
            continue
        out.flat[i] = (float(n) / float(d)) if (abs(n) < 2 ** 53 and abs(d) < 2 ** 53) else n / d
    return out


def _ratio_vec(num, den):
    """the same on int64 arrays without a Python loop where num x 10,000 and den are below 2^53 (the usual case)"""
    num = np.asarray(num, np.int64); den = np.asarray(den, np.int64)
    out = np.full(num.shape, np.nan)
    with np.errstate(over='ignore'):
        fast = (np.abs(num.astype(np.float64)) * 10_000 < 2.0 ** 53) & (np.abs(den.astype(np.float64)) < 2.0 ** 53) & (den != 0)
    if fast.any():
        out[fast] = (num[fast] * 10_000).astype(np.float64) / den[fast].astype(np.float64)
    slow = np.flatnonzero(~fast & (den != 0))
    if len(slow):
        out[slow] = ratio_bps(num[slow], den[slow])
    return out


# ----------------------------------------------------------------------------------------------------------------- K1
def k1_points(R, t, a, u, day0, d_ok, m1_ok):
    """K1 at the points: the row in force (the last row read, good or bad, in file order, stamped and received by u: CARD_D2_V3 rule
    2), seen (a row read stamped in [u - 30 s, u] and received by u: rule 3); S01 = (P_ask - P_bid) / (P_ask + P_bid) x 10,000"""
    P = len(u)
    nofile = BX._need(u, CAP1, day0, d_ok, m1_ok)
    if len(t):
        f = G.in_force(t, a, np.ones(len(t)), ~R['bad'], u, CAP1, bad_ends=True, no_stamp='fill')
        r = np.maximum(f['row'], 0)
        seen, good = f['seen'], f['has']
        bp, ap = R['bp'][r], R['ap'][r]
        ka = np.where(f['row'] >= 0, f['known_at'], -1)
    else:
        seen = good = np.zeros(P, bool); bp = ap = np.zeros(P, np.int64); ka = np.full(P, -1, np.int64)
    code = np.where(nofile, 1, np.where(~seen, 2, np.where(~good, 3, 0))).astype(np.int8)
    v = np.full(P, np.nan)
    ok = code == 0
    if ok.any():
        v[ok] = _ratio_vec(ap[ok] - bp[ok], ap[ok] + bp[ok])
    return dict(code=code, v=v, ka=ka.astype(np.int64), snum=np.where(ok, ap - bp, 0).astype(np.int64),
                sden=np.where(ok, ap + bp, 0).astype(np.int64))                          # the raw check (a): S01 = snum / sden x 10,000


# ----------------------------------------------------------------------------------------------------------------- K2, K3
def walk_cost(px, qty, a0, b0, N, pp, qp, side):
    """the exact walk of N USDT over one side's levels [rows x levels] (best first, empty 0) with the same row's best ask a0 and bid
    b0: (bps, exhausted). Buy: VWAP = N / coins over the asks, (VWAP - M) / M x 10,000; sell: N of proceeds over the bids,
    (M - VWAP) / M x 10,000; M = (a0 + b0) / 2. With Nu = N x 10^(pp + qp), j the completing level, Q its coins before, R its dollars
    left: VWAP = Nu p_j / (Q p_j + R) at 10^pp, so bps = (+-)(2 Nu p_j - (a0 + b0)(Q p_j + R)) x 10,000 / ((a0 + b0)(Q p_j + R))"""
    rows = px.shape[0]
    if rows == 0:
        return np.zeros(0), np.zeros(0, bool)
    Nu = int(N) * 10 ** (int(pp) + int(qp))
    avg, exh, Q, Rr, j = G.walk_book_exact(px, qty, Nu, pp)
    pj = np.take_along_axis(np.asarray(px, np.int64), np.maximum(j, 0)[:, None], 1)[:, 0]
    s = (np.asarray(a0, np.int64) + np.asarray(b0, np.int64))
    ok = ~exh
    out = np.full(rows, np.nan)
    if ok.any():
        big = (float(Nu) * pj[ok].astype(np.float64) * 2 >= 2.0 ** 62) | \
              (s[ok].astype(np.float64) * (Q[ok].astype(np.float64) * pj[ok].astype(np.float64) + Rr[ok]) >= 2.0 ** 62)
        idx = np.flatnonzero(ok)
        if (~big).any():
            ii = idx[~big]
            den = s[ii] * (Q[ii] * pj[ii] + Rr[ii])
            num = 2 * np.int64(Nu) * pj[ii] - den
            out[ii] = _ratio_vec(num if side == 'buy' else -num, den)
        if big.any():
            ii = idx[big]
            den = [int(x) * (int(q) * int(p) + int(r)) for x, q, p, r in zip(s[ii], Q[ii], pj[ii], Rr[ii])]
            num = [2 * Nu * int(p) - d for p, d in zip(pj[ii], den)]
            out[ii] = ratio_bps([n if side == 'buy' else -n for n in num], den)
    return out, exh


def walk_points(S, t, a, u, day0, d_ok, m1_ok):
    """K2, K3 at the points: the snapshot row in force (CARD_D3_V4 rules 2, 3, 4: the last row read in file order, good or bad,
    stamped and received by u; seen within 15 s), NO_LEVELS when either side has no filled level, the walks at 10,000 and 50,000"""
    P = len(u)
    nofile = BX._need(u, CAP2, day0, d_ok, m1_ok)
    if len(t):
        f = G.in_force(t, a, np.ones(len(t)), ~S['bad'], u, CAP2, bad_ends=True, no_stamp='fill')
        r = np.maximum(f['row'], 0)
        seen, good = f['seen'], f['has']
        ka = np.where(f['row'] >= 0, f['known_at'], -1)
        nol = (S['bp'][r, 0] <= 0) | (S['ap'][r, 0] <= 0) | (S['bq'][r, 0] <= 0) | (S['aq'][r, 0] <= 0)
    else:
        seen = good = np.zeros(P, bool); ka = np.full(P, -1, np.int64); nol = np.zeros(P, bool); r = np.zeros(P, np.int64)
    code = np.where(nofile, 1, np.where(~seen, 2, np.where(~good, 3, np.where(nol, 4, 0)))).astype(np.int8)
    rowok = (code == 0) | (code == 4)
    topd = np.where(rowok, S['bp'][r, 0] * S['bq'][r, 0] + S['ap'][r, 0] * S['aq'][r, 0], 0) if len(t) else np.zeros(P, np.int64)
    out = dict(code=code, ka=ka.astype(np.int64), topd=np.asarray(topd, np.int64),            # the raw check (b): D3 S01's dollars
               tsc=np.full(P, S['pp'] + S['qp'], np.int8))
    ok = code == 0
    rows = np.unique(r[ok]) if ok.any() else np.zeros(0, np.int64)
    pos = np.searchsorted(rows, r)
    for k, N in enumerate(NOTIONAL):
        for side in ('buy', 'sell'):
            v = np.full(P, np.nan); ex = np.zeros(P, bool)
            if len(rows):
                px = S['ap'][rows] if side == 'buy' else S['bp'][rows]
                qt = S['aq'][rows] if side == 'buy' else S['bq'][rows]
                c, e = walk_cost(px, qt, S['ap'][rows, 0], S['bp'][rows, 0], N, S['pp'], S['qp'], side)
                v[ok] = c[pos[ok]]; ex[ok] = e[pos[ok]]
            out[(k, side)] = (v, ex)
    return out


# ----------------------------------------------------------------------------------------------------------------- phase A
def _coin_a(D, day0, pk_bt, pk_ss):
    ua = C.grid_a(D, '5s')
    E = day0 + DAY
    o = {}
    R = BX._bt_rows(pk_bt)
    d_ok = R['status'] != 'NO_FILE'
    t, a = BX._fill(R) if len(R['t']) else (R['t'], R['arr'])
    o['bt_status'] = R['status']
    o['k1'] = k1_points(R, t, a, ua, day0, d_ok, True)
    T = BX._firsts(t, a, ~R['bad'])
    o['bt_T'] = T
    o['bt_lim'] = (E + DAY) if BX._FULL_B else (T if T is not None else E) + CAP1 + HEAD_MARGIN
    o['bt_head'], o['bt_tail'] = _head_tail(R, t, a, o['bt_lim'], E, KEEP1)
    S = BX._ss_rows(pk_ss, 25)                                               # the walks read all 25 levels
    s_ok = S['status'] != 'NO_FILE'
    st, sa = BX._fill(S) if len(S['t']) else (S['t'], S['arr'])
    o['ss_status'] = S['status']
    o['wk'] = walk_points(S, st, sa, ua, day0, s_ok, True)
    T2 = BX._firsts(st, sa, ~S['bad'])
    o['ss_T'] = T2
    o['ss_lim'] = (E + DAY) if BX._FULL_B else (T2 if T2 is not None else E) + CAP2 + HEAD_MARGIN
    o['ss_head'], o['ss_tail'] = _head_tail(S, st, sa, o['ss_lim'], E, KEEP2)
    return o


def _head_tail(R, t, a, lim, E, keep):
    if not len(t):
        return R, R
    hit = np.flatnonzero((t <= lim) | (a <= lim))
    head = BX._take(R, slice(0, int(hit[-1]) + 1 if len(hit) else 0))
    s0 = BX._tail_start(t, a, ~R['bad'], E, keep)
    tail = BX._take(R, slice(s0, len(t)))
    tail['t'], tail['arr'] = t[s0:], a[s0:]                                   # the stamps as filled (D2, D3 rule 1)
    return head, tail


def phase_a(D, coins, inp):
    """point-local work of D from D's packs only (days in parallel): per coin K1, K2, K3 at the points 00:00:05 to 24:00:00, D's head
    and tail rows"""
    day0 = C.day0_us(D)
    packs = inp.get('packs', {})
    return BX.flat({'all': dict(D=str(D)), 'coins': list(coins),      # contract ed7 (NEEDS chunk): 'all.D', 'coins' [chunk coins], 'coin.<C>.*'
                        'coin': {c: _coin_a(D, day0, packs.get('book_ticker', {}).get(c), packs.get('book_snapshot_25', {}).get(c)) for c in coins}})


# ----------------------------------------------------------------------------------------------------------------- phase B
def _reach(day0, E, T_D, lim, cin, cap, D, c, what):
    Ts = [day0 + 1, T_D if T_D is not None else E]
    if cin is not None and len(cin['t']):
        Ts.append(int(np.max(np.maximum(cin['t'], cin['arr']))))
    reach = E if BX._FULL_B else max(Ts) + cap + STEP
    if reach > lim + 1 and T_D is not None:                     # no exemption at reach >= E (METRIC_AUDIT2 03:01:47Z)
        raise ValueError('%s %s: the %s CARRY reaches past D\'s head rows' % (D, c, what))
    return reach


def _coin_b(D, day0, c, pa, carry_in):
    u = C.grid(D, '5s')
    E = day0 + DAY
    cb = BX._unpack_rows(carry_in, 'bt', c)
    m1_ok = cb is not None and cb['status'] != 'NO_FILE'
    d_ok = pa['bt_status'] != 'NO_FILE'
    head = pa['bt_head']
    J = BX._join(cb, head, 'bt') if cb is not None else head
    t, a = BX._fill(J) if len(J['t']) else (J['t'], J['arr'])
    P = int(min(np.searchsorted(u, _reach(day0, E, pa['bt_T'], pa['bt_lim'], cb, CAP1, D, c, 'bookTicker'), side='right') - 1, NPT - 1))
    k1 = BX._mergek(pa['k1'], k1_points(J, t, a, u[:P + 1], day0, d_ok, m1_ok), P)
    cs = BX._unpack_rows(carry_in, 'ss', c)
    s1_ok = cs is not None and cs['status'] != 'NO_FILE'
    s_ok = pa['ss_status'] != 'NO_FILE'
    sh = pa['ss_head']
    JS = BX._join(cs, sh, 'ss') if cs is not None else sh
    st, sa = BX._fill(JS) if len(JS['t']) else (JS['t'], JS['arr'])
    P2 = int(min(np.searchsorted(u, _reach(day0, E, pa['ss_T'], pa['ss_lim'], cs, CAP2, D, c, 'snapshot'), side='right') - 1, NPT - 1))
    wb = walk_points(JS, st, sa, u[:P2 + 1], day0, s_ok, s1_ok)
    wk = {k: BX._merge(pa['wk'][k], wb[k], P2) for k in ('code', 'ka', 'topd', 'tsc')}
    for key in POINT.values():
        wk[key] = (BX._merge(pa['wk'][key][0], wb[key][0], P2), BX._merge(pa['wk'][key][1], wb[key][1], P2))
    out = {}
    code = k1['code']
    f = np.where(code == 1, R1.index('NO_FILE') + 1, np.where(code == 2, R1.index('BOOK_HOLE') + 1,
                                                               np.where(code == 3, R1.index('BAD_INPUT') + 1, 0))).astype(np.int8)
    out['S01'] = dict(value=np.where(f == 0, k1['v'], np.nan), empty=f, stale=(f == R1.index('BOOK_HOLE') + 1).astype(np.int8),
                      known_at=np.where(f == 0, k1['ka'], u).astype(np.int64), flags=np.zeros(NPT, np.uint16))
    wc = wk['code']
    for s, key in POINT.items():
        v, ex = wk[key]
        e = np.where(wc == 1, R2.index('NO_FILE') + 1, np.where(wc == 2, R2.index('BOOK_HOLE') + 1, np.where(
            wc == 3, R2.index('BAD_INPUT') + 1, np.where(wc == 4, R2.index('NO_LEVELS') + 1, np.where(ex, R2.index('EXHAUSTED') + 1, 0))))).astype(np.int8)
        out[s] = dict(value=np.where(e == 0, v, np.nan), empty=e, stale=(e == R2.index('BOOK_HOLE') + 1).astype(np.int8),
                      known_at=np.where(e == 0, wk['ka'], u).astype(np.int64), flags=np.zeros(NPT, np.uint16))
    tb = BX._tail_join(cb, pa['bt_tail'], 'bt', E, KEEP1)
    ts = BX._tail_join(cs, pa['ss_tail'], 'ss', E, KEEP2)
    m = slice(None, None, 12)
    rc = dict(snum=k1['snum'][m], sden=k1['sden'][m], topd=wk['topd'][m], tsc=wk['tsc'][m])
    return out, tb, ts, rc


# ----------------------------------------------------------------------------------------------------------------- the hour tables
def _x1_minutes(x, nc):
    """one past name of inp['x1']['COST'] as [days x coins x 1,440] arrays (value, valued, exhausted, day there per coin); a 5 s array
    is read at its minute ends (every 12th point: the 5 s points between minute ends are not in the table)"""
    v = np.asarray(x['value'], np.float64); e = np.asarray(x['empty'])
    if v.ndim == 2:
        v = v[:, None, :]; e = e[:, None, :]
    has = np.asarray(x.get('has', np.ones(v.shape, bool)), bool)
    if has.ndim == 2:
        has = has[:, None, :]
    if v.shape[-1] == NPT:
        v, e, has = v[..., ::12], e[..., ::12], has[..., ::12]
    words = list(x.get('reasons', R2))
    exh_code = words.index('EXHAUSTED') + 1 if 'EXHAUSTED' in words else -9
    valued = has & (e == 0) & np.isfinite(v)
    exhausted = has & (e == exh_code)
    books = valued | exhausted                                              # the share's books: valued or EXHAUSTED only
    there = has.any(axis=2)
    if 'day_ok' in x:
        there &= np.asarray(x['day_ok'], bool)[:, None]
    return v, valued, exhausted, books, there


def hour_cells(vals, valued, exhausted, books, what):
    """the 24 hour cells of one coin: vals, valued, exhausted, books [days x 1,440]; returns (value [24], reason [24] or None words):
    median (the middle value, or the mean of the two middle values), p90 (nearest rank ceil(0.9 n)) of the valued, at least 600; share
    = EXHAUSTED over the books valued or EXHAUSTED, at least 600 books"""
    nd = vals.shape[0]
    cell = lambda x: x.reshape(nd, 24, 60).transpose(1, 0, 2).reshape(24, nd * 60)
    V, ok, ex, bk = cell(vals), cell(valued), cell(exhausted), cell(books)
    n = ok.sum(1)
    out = np.full(24, np.nan); why = np.array([None] * 24, dtype=object)
    if what == 'share':
        m = bk.sum(1)
        good = m >= FLOOR
        out[good] = ex.sum(1)[good] / m[good]
        why[~good] = 'FEW_VALUES'
        return out, why
    s = np.sort(np.where(ok, V, np.inf), axis=1)
    good = n >= FLOOR
    if what == 'median':
        lo = np.take_along_axis(s, np.maximum((n - 1) // 2, 0)[:, None], 1)[:, 0]
        hi = np.take_along_axis(s, np.maximum(n // 2, 0)[:, None], 1)[:, 0]
        val = np.where(n % 2 == 1, lo, (lo + hi) / 2)
    else:
        k = np.clip(np.ceil(0.9 * n).astype(np.int64) - 1, 0, None)
        val = np.take_along_axis(s, k[:, None], 1)[:, 0]
    out[good] = val[good]
    why[~good] = 'FEW_VALUES'
    return out, why


def _days_sel(D, x):
    """the day axis's rows of D-14 .. D-1 (by x['days'] labels when given, else the last 14 rows); nothing of D enters"""
    want = [BX._shift(D, -k) for k in range(FIT_DAYS, 0, -1)]
    if 'days' in x:
        lab = [str(d) for d in np.asarray(x['days']).ravel()]
        return np.array([lab.index(w) for w in want if w in lab], np.int64)
    nd = np.asarray(x['value']).shape[0]
    return np.arange(max(nd - FIT_DAYS, 0), nd)


def tables(D, coins, inp):
    """the hour-cell names S02, S03, S06 to S11, S14 to S19 at every point of D (00:00 of D on, known at 00:00 of D) from COST of the
    14 days before D in inp['x1']['COST'] (a missing day: NO_HISTORY; nothing of D enters)"""
    x1 = (inp.get('x1') or {}).get(GROUP) or {}
    day0 = C.day0_us(D)
    u = C.grid(D, '5s')
    hour = ((u - day0) // (3600 * US)).astype(np.int64)
    nc = len(coins)
    out = {}
    cache = {}
    for s, (src, what) in TABLE.items():
        reasons = NAMES[s]['reasons']
        val = np.full((nc, NPT), np.nan); emp = np.zeros((nc, NPT), np.int8)
        x = x1.get(src)
        if x is None:
            emp[:] = reasons.index('NO_HISTORY') + 1
        else:
            if src not in cache:
                cache[src] = _x1_minutes(x, nc)
            v, valued, exh, books, there = cache[src]
            sel = _days_sel(D, x)
            v, valued, exh, books, there = v[sel], valued[sel], exh[sel], books[sel], there[sel]
            for i in range(nc):
                if len(sel) < FIT_DAYS or not there[:, i].all():
                    emp[i] = reasons.index('NO_HISTORY') + 1
                    continue
                cell, why = hour_cells(v[:, i], valued[:, i], exh[:, i], books[:, i], what)
                val[i] = cell[hour]
                emp[i] = np.array([0 if w is None else reasons.index(w) + 1 for w in why], np.int8)[hour]
        val = np.where(emp == 0, val, np.nan)
        out[s] = dict(value=val, empty=emp, stale=np.zeros((nc, NPT), np.int8),
                      known_at=np.where(emp == 0, day0, u[None, :]).astype(np.int64), flags=np.zeros((nc, NPT), np.uint16))
    return out


def phase_b(D, coins, partials, carry_in, inp):
    """D's final arrays from phase A's partials, the CARRY of D-1 (None: no CARRY; the points that need D-1 are NO_FILE) and the hour
    tables from COST of the 14 days before D: (names, carry_out)"""
    exp = inp.get('carry_sha16')
    if carry_in is not None and exp is not None and BX.carry_sha16(carry_in) != exp:
        raise CarryRefused('the CARRY of D-1 has sha16 %s, D-1\'s manifest says %s (C3)' % (BX.carry_sha16(carry_in), exp))
    day0 = C.day0_us(D)
    nc = len(coins)
    names = {s: dict(value=np.full((nc, NPT), np.nan), empty=np.zeros((nc, NPT), np.int8), stale=np.zeros((nc, NPT), np.int8),
                     known_at=np.zeros((nc, NPT), np.int64), flags=np.zeros((nc, NPT), np.uint16)) for s in ['S01'] + list(POINT)}
    tb, ts, rc = {}, {}, {}
    PA = BX.unflat(partials)
    for i, c in enumerate(coins):
        o, tb[c], ts[c], rc[c] = _coin_b(D, day0, c, PA['coin'][c], carry_in)
        for s in o:
            for f in ('value', 'empty', 'stale', 'known_at', 'flags'):
                names[s][f][i] = o[s][f]
    names.update(tables(D, coins, inp))
    names = {s: names[s] for s in NAMES}
    partials.update(BX.flat(dict(__after_b__=dict(names=names, rc=rc))))   # for raw_checks() after phase_b (MX6: no packs in phase B)
    carry_out = dict(day=np.asarray(str(D)), coins=np.asarray(list(coins)))
    carry_out.update(BX._pack_rows(tb, 'bt', coins))
    carry_out.update(BX._pack_rows(ts, 'ss', coins))
    return names, carry_out


# ----------------------------------------------------------------------------------------------------------------- the raw checks
def raw_checks(D, coins, partials, carry_in, inp):
    """the raw check of PRODUCER_COST_V1 at the year's minute ends of D, from what phase_b leaves in the partials (MX6): (a) the exact
    median over the roster coins with a value of (P_ask - P_bid) / M x 10,000 (2 x S01 before the float), rounded once to 4 decimals
    half up (CARD_D2_V3 rule 11) = D2 S04 (its MARKET row); (b) the exact dollars at the best bid and ask of the snapshot row in force,
    p_bid0 q_bid0 + p_ask0 q_ask0, rounded once to the whole dollar half up (CARD_D3_V4 rule 7) = D3 S01 per coin. Empties compared
    as empties by their word (a walk's EXHAUSTED has a two-sided row in force: compared by its dollars; NO_LEVELS, a one-sided row,
    is compared as the word: the year's D3 edition 4, prod_D3_v4 f09c72c6, empties every D3 name there, S01 too). Refuse when any minute
    differs (the threshold is EDGE1's); (a) needs every roster coin of the day."""
    from fractions import Fraction
    ab = BX._after_b(partials)
    names, rcs = ab['names'], ab['rc']
    um = C.grid(D, 'minute')
    header = ['check', 'coin', 'minutes_compared', 'equal', 'differ', 'year_missing', 'first_differ', 'ours', 'year']
    rows = []
    for i, c in enumerate(coins):
        rc = rcs[c]
        e = names['S04']['empty'][i][::12].copy()
        e = np.where(e == R2.index('EXHAUSTED') + 1, 0, e)               # EDGE2 fix1: a one-sided row is NO_LEVELS in the year's D3 too (prod_D3_v4)
        rows.append(BX._compare('b D3 S01', c, BX._year_at(inp, 'D3', 'S01', c), e, R2,
                                lambda j, rc=rc: float(BX._half_up(int(rc['topd'][j]), 10 ** int(rc['tsc'][j]), 0)), um))
    y = BX._year_at(inp, 'D2', 'S04', 'MARKET')
    if y is None:
        rows.insert(0, ['a D2 S04', 'MARKET', 0, 0, 0, len(um), '', '', ''])
    else:
        yv, yw = y
        n = eq = df = miss = 0; first = ['', '', '']
        for j in range(len(um)):
            if yw[j] == 'NO_ROW':
                miss += 1; continue
            n += 1
            v = sorted(Fraction(2 * 10_000 * int(rcs[c]['snum'][j]), int(rcs[c]['sden'][j])) for i, c in enumerate(coins)
                       if names['S01']['empty'][i][j * 12] == 0)
            if not v:
                same = yw[j] is not None; o_s, y_s = 'empty', (yw[j] or 'valued')
            else:
                md = v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2
                x = float(BX._half_up(md.numerator, md.denominator, 4))
                same = yw[j] is None and x == float(yv[j]); o_s, y_s = '%.12g' % x, (yw[j] or '%.12g' % float(yv[j]))
            eq += same; df += not same
            if not same and first[0] == '':
                first = ['%d' % j, o_s, y_s]
        rows.insert(0, ['a D2 S04', 'MARKET', n, eq, df, miss] + first)
    return dict(header=header, rows=rows, refuse=bool(any(int(r[4]) > 0 for r in rows)))
