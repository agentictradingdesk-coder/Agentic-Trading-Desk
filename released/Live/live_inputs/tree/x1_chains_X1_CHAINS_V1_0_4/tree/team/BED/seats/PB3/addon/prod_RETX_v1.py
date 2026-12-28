"""prod_RETX_v1.py (PB3, edition 1, 18 Oct 2026; DRAFT in PB3's sandbox; tester METRIC_AUDIT; placed in layer 0 only by the lead and the JUDGE).
The RETX producer (PRODUCER_RETX_V1 edition 3, signed) to the add-on contract (addon_contract_v1 EDITION 7 33e2152bd1dda1a3), minute grid,
9 names: R1 (S01, S02), R2 (S03, S04), R3 (S05, S06, S07), R4 (S08, S09). R5 is LOW: not built.
PR-RETX handed over by PB5 at 21:42:12Z (hb/PB5.txt); built from the cards (team/RAWCHECK/notes/BUILD/RETX, sha16s in CARDS).

SCOPES: S06, S07 'market' ([1 x 1,440]); every other name 'coin'.
PHASES (EDGE1's MX6 and chunk rulings, contract ed6/ed7): every name needs BTC's row and every coin (R1's x is BTC's C1 S25, R2 the BTC
row's S16, S18, R3 the market median), so a chunk of coins without BTC cannot make them: phase_a returns no keys (NEEDS chunk True, the
join of empty partials is empty), phase_b makes all 9 names from the year grids (no packs: none are read). No CARRY (year inputs only,
B holds D-1: ADDON_ARCHITECTURE_V4 section 4); carry_out is {}.
THE INPUTS (addon_inputs_v1): inp['year'][G][S] of D and inp['year_hist'][G][S] of D-4 .. D-1 (window_days 4: R1 reads D-4's 23:58 and
23:59, the lags of its first rows at u = 00:00, 00:01); rows = the roster coins (base symbols, BTC the leader), C1's S15, S16, S18 written
on the BTC row only (scope BTC). C1 comes on the 5 s grid (17,280 points): its minute ends are every 12th point (00:00 = point 0);
a planted [.. x 1,440] grid is read as it is. inp.get('no_roster') True = no roster file for D's week (NO_ROSTER).
THE FIT TABLE (fit(D, coins, inp), X1/fit/RETX/<D>, B's schema: name R3.m_B on BTC's row, as_of 00:00 of D, count): R3's m_B of D from BTC's C1 S25 of D-3 to D-1 (known before 00:00 of D).
R1 BY EXACT SUMS: the C1 S25 decimals (8 of a fraction) read as integers (x 1e8, exact); the 15 sums of the normal equations per coin by
int64 cumulative sums over D-3 .. D (exact), the window = the 4,320 rows before u; n x the centred moments exact in int64 where they fit
(else float64 from the exact sums); one 3 x 3 solve per coin and minute end (numpy.linalg.solve on a stack); SSE clamped at 0 (the card).
READINGS where a card is silent (posted on hb/PB3.txt): R1's NO_HISTORY is the coin's own B rows of D-3 .. D-1 (a day with no row of the
coin); BTC's own S01 = 1, S02 = 0 keep NO_ROSTER and NO_HISTORY, known_at u; R1's known_at = the latest known_at of the rows that entered
the fit (y, x and its two lags); m_B's known_at = the latest of its rows.
"""
import os
import sys
import warnings

import numpy as np

_K = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'EDGE1', 'proposals', 'addon'))
if _K not in sys.path:
    sys.path.insert(0, _K)
import addon_contract_v1 as CT     # noqa: E402

GROUP = 'RETX'
EDITION = 1
_C = 'team/RAWCHECK/notes/BUILD/RETX/'
CARDS = {
    'PRODUCER_RETX': (_C + 'PRODUCER_RETX_V1.yaml', 'c9994e9250b36969'),
    'R1': (_C + 'R1_V1.yaml', 'e931e75a5c6e2983'), 'R2': (_C + 'R2_V1.yaml', '5c9443b02dd4844c'),
    'R3': (_C + 'R3_V1.yaml', '3a271b73a5b75cf9'), 'R4': (_C + 'R4_V1.yaml', '9cd628cec36b7d8f'),
    'R5': (_C + 'R5_V1.yaml', '6554669f2114ced0'),
}
US = 1_000_000
MIN = 60 * US
BTC = 'BTC'                       # BTC's coin label in B and in D's roster (base symbols, J16036)
W = 4320                          # R1's window: the minute ends u - 4,320 min .. u - 1 min
NMIN = 3456                       # R1's floor and m_B's: 80 percent of 4,320
SCALE = 1e8                       # C1 S25: 8 decimals of a fraction


def _n(label, reasons, scope='coin', kind='float', decimals=None):
    return dict(label=label, scope=scope, grid='minute', kind=kind, decimals=decimals, reasons=list(reasons), flag_words=[],
                phase='B', max_staleness_s=60)


R1_REASONS = ['NO_ROSTER', 'NO_HISTORY', 'FEW_VALUES', 'FIT_SINGULAR']
R2_REASONS = R1_REASONS + ['NO_INPUT']
R3_REASONS = ['NO_ROSTER', 'IS_LEADER', 'NO_HISTORY', 'FEW_VALUES', 'FIT_SINGULAR', 'NO_INPUT', 'BTC_QUIET', 'NO_MOVE', 'FEW_COINS']
R4_REASONS = ['NO_ROSTER', 'NO_INPUT', 'NO_TRADES', 'NO_HISTORY', 'FEW_VALUES', 'FIT_SINGULAR', 'NOT_TAKER_DRIVEN']
NAMES = {
    'S01': _n('binance_beta_btc_dimson_3d', R1_REASONS),
    'S02': _n('binance_resid_sd_60s_3d', R1_REASONS),
    'S03': _n('binance_resid_ret_15m_pct', R2_REASONS),
    'S04': _n('binance_resid_ret_60m_pct', R2_REASONS),
    'S05': _n('binance_btc_explained_share_60s', R3_REASONS),
    'S06': _n('binance_btc_led_share_median', R3_REASONS, scope='market'),
    'S07': _n('binance_btc_led_coins', R3_REASONS, scope='market', kind='whole', decimals=0),
    'S08': _n('binance_taker_reversal_signal_15m', R4_REASONS),
    'S09': _n('binance_taker_share_15m', R4_REASONS),
}
NEEDS = dict(readers={}, year={'C1': ['S12', 'S13', 'S15', 'S16', 'S18', 'S25'], 'B1': ['S01', 'S02']}, addon={}, files={},
             window_days=4, carry=False, chunk=True)


def _code(s, word):
    return NAMES[s]['reasons'].index(word) + 1


def _word(s, code):
    """the reason word of code (0 = valued: '')"""
    return '' if code == 0 else NAMES[s]['reasons'][code - 1]


def _map(code_src, s_src, s_dst):
    """S_src's codes as S_dst's codes (the same reason words; a word S_dst does not list stays 0)"""
    lut = np.zeros(len(NAMES[s_src]['reasons']) + 1, np.int8)
    for i, w in enumerate(NAMES[s_src]['reasons']):
        lut[i + 1] = _code(s_dst, w) if w in NAMES[s_dst]['reasons'] else 0
    return lut[np.asarray(code_src, np.int64)]


def _out(D, value, code, known_at, stale=None):
    """the contract's arrays from a value grid and an empty-code grid: NaN exactly where empty; empty rows known_at = u"""
    u = CT.grid(D, 'minute')[None, :]
    code = np.asarray(code, np.int8)
    v = np.where(code > 0, np.nan, np.asarray(value, np.float64))
    ka = np.where(code > 0, u, np.asarray(known_at, np.int64)).astype(np.int64)
    st = np.zeros(code.shape, np.int8)
    return dict(value=v, empty=code, stale=st, known_at=ka, flags=np.zeros(code.shape, np.uint16))


def _first(code, cond, c):
    """set code c where cond and no earlier reason applies (the card's empty order)"""
    return np.where((code == 0) & cond, c, code).astype(np.int8)


# ---------------------------------------------------------------- reading inp
def _minute_ends(a):
    """C1 on the 5 s grid: the minute ends are every 12th point (views, no copy); a [.. x 1,440] grid as it is"""
    if a is None or np.asarray(a['value']).shape[-1] == 1440:
        return a
    o = dict(a)
    for k in ('value', 'empty', 'stale', 'known_at', 'has'):
        if o.get(k) is not None:
            o[k] = np.asarray(o[k])[..., ::12]
    return o


def _has(a, e):
    h = a.get('has')
    return (np.asarray(e) != -1) if h is None else np.asarray(h, bool)


def _rowidx(a, coins):
    labels = a.get('rows')
    if labels is None:
        return list(range(len(coins)))
    lab = list(labels)
    return [lab.index(c) if c in lab else -1 for c in coins]


def _take(x, idx, axis, fill):
    idx = np.asarray(idx, np.int64)
    out = np.take(x, np.maximum(idx, 0), axis=axis)
    if (idx < 0).any():
        sl = [slice(None)] * x.ndim; sl[axis] = np.flatnonzero(idx < 0)
        out[tuple(sl)] = fill
    return out


def _today(inp, G_, s, coins):
    """D's grid of name s: value [C, 1,440] NaN where not valued, known_at [C, 1,440] (-1 where no row)"""
    a = _minute_ends(((inp.get('year') or {}).get(G_) or {}).get(s))
    C = len(coins)
    if a is None:
        return np.full((C, 1440), np.nan), np.full((C, 1440), -1, np.int64)
    v = np.asarray(a['value'], np.float64); e = np.asarray(a['empty']); has = _has(a, e)
    idx = _rowidx(a, coins)
    v, e, has = _take(v, idx, 0, np.nan), _take(e, idx, 0, 0), _take(has, idx, 0, False)
    ka = _take(np.asarray(a['known_at'], np.int64), idx, 0, -1)
    ok = has & (e == 0) & np.isfinite(v)
    return np.where(ok, v, np.nan), np.where(has, ka, -1)


def _hist(inp, G_, s, coins, n):
    """the last n days before D: value [C, n, 1,440] NaN where not valued, known_at [C, n, 1,440], rows [C, n] (the coin has B rows
    that day), present [n] (the day's B file)"""
    a = _minute_ends(((inp.get('year_hist') or {}).get(G_) or {}).get(s))
    C = len(coins)
    if a is None:
        return (np.full((C, n, 1440), np.nan), np.full((C, n, 1440), -1, np.int64), np.zeros((C, n), bool), np.zeros(n, bool))
    v = np.asarray(a['value'], np.float64)[-n:]
    if v.shape[0] < n:                         # fewer days given than asked: the missing ones in front are absent
        k = n - v.shape[0]
        pad = lambda x, f: np.concatenate([np.full((k,) + x.shape[1:], f, x.dtype), x], axis=0)
    else:
        k = 0
        pad = lambda x, f: x
    e = np.asarray(a['empty'])[-n:]
    has = _has(a, np.asarray(a['empty']))[-n:]
    ka0 = np.asarray(a['known_at'], np.int64)[-n:]
    idx = _rowidx(a, coins)
    v, e, ka0, has = _take(v, idx, 1, np.nan), _take(e, idx, 1, 0), _take(ka0, idx, 1, -1), _take(has, idx, 1, False)
    ok = has & (e == 0) & np.isfinite(v)
    val = pad(np.where(ok, v, np.nan), np.nan).transpose(1, 0, 2)
    ka = pad(np.where(has, ka0, -1), -1).transpose(1, 0, 2)
    rows = pad(has, False).any(axis=2).T
    if a.get('day_ok') is not None:
        pres = pad(np.asarray(a['day_ok'], bool)[-n:], False)
    else:
        pres = pad(has, False).any(axis=(1, 2))
    return val, ka, rows, pres


def _btc(coins):
    if BTC not in coins and any(str(c).endswith('USDT') for c in coins):
        raise ValueError('RETX: coins are base symbols (BTC, not BTCUSDT; J16036): got %r' % (list(coins)[:3],))
    return list(coins).index(BTC) if BTC in coins else -1


# ================================================================ R1 (S01, S02): Dimson's beta to BTC over the 3 days before u
def _s25_flat(D, coins, inp):
    """C1 S25 of D-4 .. D per coin: value [C, 7,200], known_at [C, 7,200], the coin's B rows on D-3 .. D-1 [C] (NO_HISTORY)"""
    hv, hk, rows, pres = _hist(inp, 'C1', 'S25', coins, 4)
    tv, tk = _today(inp, 'C1', 'S25', coins)
    C = len(coins)
    val = np.concatenate([hv.reshape(C, -1), tv], axis=1)
    ka = np.concatenate([hk.reshape(C, -1), tk], axis=1)
    hist_ok = (rows[:, 1:] & pres[None, 1:]).all(axis=1)
    return val, ka, hist_ok


def _ints(v):
    """the 8-decimal fractions as exact integers (x 1e8); 0 where empty"""
    fin = np.isfinite(v)
    return np.where(fin, np.rint(np.where(fin, v, 0.0) * SCALE), 0.0).astype(np.int64)


def _wsum(p):
    """the window sums over the 4,320 rows before each u: p [C, 7,200] -> [C, 1,440] (exact cumulative sums from D-3's first row)"""
    cs = np.zeros((p.shape[0], 5761), p.dtype)
    np.cumsum(p[:, 1440:], axis=1, out=cs[:, 1:])
    return cs[:, 4320:5760] - cs[:, :1440]


def dimson_sums(x, Y):
    """x [7,200] BTC's C1 S25 (D-4 .. D), Y [C, 7,200] the coins'; a row m enters when y(m), x(m), x(m - 1), x(m - 2) are valued ->
    (entered [C, 7,200], n [C, 1,440], b [C, 1,440, 3], sse [C, 1,440] (a fraction squared; float64, before the clamp), eig ratio test)"""
    C = Y.shape[0]
    xv = np.isfinite(x)
    lag_ok = np.zeros(x.shape[0], bool)
    lag_ok[2:] = xv[2:] & xv[1:-1] & xv[:-2]
    ent = np.isfinite(Y) & lag_ok[None, :]
    ent[:, :1440] = False                      # rows before D-3 are never in a window (only D-4's 23:58, 23:59 as lags)
    xi = _ints(x)
    z = (xi, np.r_[0, xi[:-1]], np.r_[0, 0, xi[:-2]])
    w = ent.astype(np.int64)
    Z = [zz[None, :] * w for zz in z]
    Yw = _ints(Y) * w
    big = max(int(np.abs(xi).max(initial=0)), int(np.abs(Yw).max(initial=0)))
    dt = np.int64 if big < 39_000_000 else np.float64       # int64 sums of squares stay below 2^63 (|r| < 0.39); else float64
    Z = [zz.astype(dt) for zz in Z]; Yw = Yw.astype(dt); w = w.astype(dt)
    n = _wsum(w)
    Sz = np.stack([_wsum(zz) for zz in Z], -1)
    Sy = _wsum(Yw)
    Szz = np.zeros((C, 1440, 3, 3), dt)
    for i in range(3):
        for j in range(i, 3):
            Szz[..., i, j] = Szz[..., j, i] = _wsum(Z[i] * Z[j])
    Szy = np.stack([_wsum(zz * Yw) for zz in Z], -1)
    Syy = _wsum(Yw * Yw)
    nf = np.maximum(n, 1).astype(np.float64)
    exact = dt == np.int64
    if exact:                                   # n x the centred moments, exact in int64 where they fit
        fit_ok = ((np.abs(Szz).max(axis=(2, 3)) < 2 * 10 ** 15) & (np.abs(Sz).max(axis=2) < 3 * 10 ** 9) & (np.abs(Szy).max(axis=2) < 2 * 10 ** 15)
                  & (Syy < 2 * 10 ** 15) & (np.abs(Sy) < 3 * 10 ** 9))
        with np.errstate(over='ignore'):
            A_i = (n[..., None, None] * Szz - Sz[..., :, None] * Sz[..., None, :]).astype(np.float64) / nf[..., None, None]
            c_i = (n[..., None] * Szy - Sz * Sy[..., None]).astype(np.float64) / nf[..., None]
            y_i = (n * Syy - Sy * Sy).astype(np.float64) / nf
    Szf, Syf = Sz.astype(np.float64), Sy.astype(np.float64)
    A = Szz.astype(np.float64) - Szf[..., :, None] * Szf[..., None, :] / nf[..., None, None]
    cy = Szy.astype(np.float64) - Szf * (Syf / nf)[..., None]
    yy = Syy.astype(np.float64) - Syf * Syf / nf
    if exact:
        A = np.where(fit_ok[..., None, None], A_i, A); cy = np.where(fit_ok[..., None], c_i, cy); yy = np.where(fit_ok, y_i, yy)
    ev = np.linalg.eigvalsh(A)                 # the centred 3 x 3 regressor block (scale free test)
    sing = ev[..., 0] <= 1e-12 * ev[..., 2]
    As = np.where(sing[..., None, None], np.eye(3), A)
    b = np.linalg.solve(As, cy[..., None])[..., 0]
    sse = (yy - (b * cy).sum(-1)) / (SCALE * SCALE)
    return ent, n, b, sse, sing


def _window_max(kaf):
    """the latest known_at over each window [u - 4,320 min, u - 1 min] of the rows that entered: [C, 7,200] -> [C, 1,440] (-1 none)"""
    B3 = kaf[:, 1440:2880]
    suf = np.maximum.accumulate(B3[:, ::-1], axis=1)[:, ::-1]
    mid = kaf[:, 2880:5760].max(axis=1)[:, None]
    pre = np.full((kaf.shape[0], 1440), -1, np.int64)
    pre[:, 1:] = np.maximum.accumulate(kaf[:, 5760:7199], axis=1)
    return np.maximum(np.maximum(suf, mid), pre)


def r1(D, coins, inp):
    """S01, S02 at every minute end of D -> (names, n [C, 1,440] the rows in each fit)"""
    coins = list(coins)
    C = len(coins)
    val, ka, hist_ok = _s25_flat(D, coins, inp)
    b_ = _btc(coins)
    x = val[b_] if b_ >= 0 else np.full(7200, np.nan)
    kx = ka[b_] if b_ >= 0 else np.full(7200, -1, np.int64)
    ent, n, b, sse, sing = dimson_sums(x, val)
    with np.errstate(invalid='ignore', divide='ignore'):
        s01 = b.sum(-1)
        s02 = np.sqrt(np.maximum(sse, 0.0) / (n - 4))
    lagka = np.maximum(np.maximum(kx, np.r_[-1, kx[:-1]]), np.r_[-1, -1, kx[:-2]])
    kaf = np.where(ent, np.maximum(ka, lagka[None, :]), -1)
    kaw = _window_max(kaf)
    code = np.zeros((C, 1440), np.int8)
    code = _first(code, np.full((C, 1440), bool(inp.get('no_roster'))), 1)       # NO_ROSTER (the same codes in S01 and S02)
    code = _first(code, ~hist_ok[:, None], _code('S01', 'NO_HISTORY'))
    lead = np.zeros(C, bool)
    if b_ >= 0:
        lead[b_] = True
    code = _first(code, (n < NMIN) & ~lead[:, None], _code('S01', 'FEW_VALUES'))
    code = _first(code, sing & ~lead[:, None], _code('S01', 'FIT_SINGULAR'))
    u = CT.grid(D, 'minute')[None, :]
    s01 = np.where(lead[:, None], 1.0, s01)
    s02 = np.where(lead[:, None], 0.0, s02)
    kaw = np.where(lead[:, None], u, kaw)
    names = {'S01': _out(D, s01, code, kaw), 'S02': _out(D, s02, code, kaw)}
    return names, n


def lstsq_twin(val, b_, c, k):
    """the brute twin: numpy.linalg.lstsq on the window rows m = u - 4,320 .. u - 1 with y, x, x(-1), x(-2) valued -> (S01, S02, n)"""
    i = 5760 + k
    m = np.arange(i - W, i)
    y, x0, x1, x2 = val[c, m], val[b_, m], val[b_, m - 1], val[b_, m - 2]
    ok = np.isfinite(y) & np.isfinite(x0) & np.isfinite(x1) & np.isfinite(x2)
    A = np.column_stack([np.ones(ok.sum()), x0[ok], x1[ok], x2[ok]])
    coef = np.linalg.lstsq(A, y[ok], rcond=None)[0]
    r = y[ok] - A @ coef
    return float(coef[1:].sum()), float(np.sqrt(max(float(r @ r), 0.0) / (ok.sum() - 4))), int(ok.sum())


# ================================================================ R2 (S03, S04): the residual returns over 15 and 60 minutes
def r2(D, coins, inp, s01):
    """S03 = C1 S12(c, u) - S01(c, u) x C1 S16(BTC row, u); S04 = C1 S13(c, u) - S01(c, u) x C1 S18(BTC row, u); D's own rows at u"""
    coins = list(coins)
    C = len(coins)
    b_ = _btc(coins)
    out = {}
    for s, (sc, sb) in (('S03', ('S12', 'S16')), ('S04', ('S13', 'S18'))):
        rc, kc = _today(inp, 'C1', sc, coins)
        rb_all, kb_all = _today(inp, 'C1', sb, coins)
        rb = rb_all[b_] if b_ >= 0 else np.full(1440, np.nan)          # scope BTC: the one BTC row, for every coin
        kb = kb_all[b_] if b_ >= 0 else np.full(1440, -1, np.int64)
        beta = s01['value']
        rbc = np.broadcast_to(rb[None, :], (C, 1440))
        kbc = np.broadcast_to(kb[None, :], (C, 1440))
        code = np.zeros((C, 1440), np.int8)
        code = _first(code, np.full((C, 1440), bool(inp.get('no_roster'))), _code(s, 'NO_ROSTER'))
        code = _first(code, s01['empty'] > 0, _map(s01['empty'], 'S01', s))
        code = _first(code, ~np.isfinite(rc) | ~np.isfinite(rbc), _code(s, 'NO_INPUT'))
        with np.errstate(invalid='ignore'):
            v = rc - beta * rbc
        ka = np.maximum(np.maximum(kc, kbc), s01['known_at'])
        out[s] = _out(D, v, code, ka)
    return out


# ================================================================ R3 (S05, S06, S07): the BTC-led share
def fit(D, coins, inp):
    """THE FIT TABLE of D (X1/fit/RETX/<D>): m_B = the nearest-rank 80th percentile (rank ceil(0.8 n)) of |BTC's C1 S25| over its
    valued minute ends of D-3 to D-1, n >= 3,456 else NaN (NO_HISTORY); known_at the latest of its rows (before 00:00 of D)"""
    coins = list(coins)
    b_ = _btc(coins)
    hv, hk, _, _ = _hist(inp, 'C1', 'S25', coins, 3)
    if b_ < 0:
        a = np.zeros(0)
        ka = CT.day0_us(D) - 1
    else:
        fin = np.isfinite(hv[b_])
        a = np.abs(hv[b_][fin])
        ka = int(hk[b_][fin].max()) if fin.any() else CT.day0_us(D) - 1
    n = int(a.size)
    m = np.nan
    if n >= NMIN:
        r = (4 * n + 4) // 5                                       # ceil(0.8 n), in integers
        m = float(np.partition(a, r - 1)[r - 1])
    return fit_table(D, m, n, min(ka, CT.day0_us(D) - 1))


def fit_table(D, m, n, ka):
    """the fit table in B's schema (R3_V1 fit_rule: name R3.m_B on BTCUSDT's row with its count, as_of 00:00 of D, known_at the latest
    of its rows): one row, columns name, coin, as_of_us, value_f64, count, known_at_us (numpy arrays: the day job's write_fit npz)"""
    return {'name': np.array(['R3.m_B']), 'coin': np.array([BTC]), 'as_of_us': np.array([CT.day0_us(D)], np.int64),
            'value_f64': np.array([m], np.float64), 'count': np.array([n], np.int64), 'known_at_us': np.array([ka], np.int64)}


def _m_B(mb):
    """R3.m_B from the fit table (NaN when n < 3,456: NO_HISTORY)"""
    i = list(np.asarray(mb['name'])).index('R3.m_B')
    return float(np.asarray(mb['value_f64'])[i])


def r3_market(D, S05, pre_code, btc_ka):
    """S06 (the median of the coins' valued S05, at least 10, else FEW_COINS) and S07 (their count) on MARKET; pre_code [1,440]: the
    market's reason before the count (NO_ROSTER, NO_HISTORY, NO_INPUT, BTC_QUIET) in R3's codes; known_at the latest of the coins
    counted (BTC's when none)"""
    ok = S05['empty'] == 0
    cnt = ok.sum(axis=0)
    vals = np.where(ok, S05['value'], np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        med = np.nanmedian(vals, axis=0)
    kc = np.where(ok, S05['known_at'], -1).max(axis=0)
    ka = np.where(cnt > 0, kc, np.asarray(btc_ka, np.int64))
    pre = np.asarray(pre_code, np.int8)[None, :]
    c6 = _first(pre.copy(), (cnt < 10)[None, :], _code('S06', 'FEW_COINS'))
    m6 = _out(D, med[None, :], c6, ka[None, :])
    m7 = _out(D, cnt[None, :].astype(np.float64), pre, ka[None, :])
    return m6, m7


def r3(D, coins, inp, s01, mb):
    """S05 per coin (BTC's row IS_LEADER), S06, S07 on MARKET"""
    coins = list(coins)
    C = len(coins)
    b_ = _btc(coins)
    rc, kc = _today(inp, 'C1', 'S25', coins)
    rb = rc[b_] if b_ >= 0 else np.full(1440, np.nan)
    kb = kc[b_] if b_ >= 0 else np.full(1440, -1, np.int64)
    m_B = _m_B(mb)
    nohist_m = not np.isfinite(m_B)
    with np.errstate(invalid='ignore'):
        moved = np.abs(rb) >= m_B
    nr = bool(inp.get('no_roster'))
    lead = np.zeros(C, bool)
    if b_ >= 0:
        lead[b_] = True
    s = 'S05'
    code = np.zeros((C, 1440), np.int8)
    code = _first(code, np.full((C, 1440), nr), _code(s, 'NO_ROSTER'))
    code = _first(code, np.broadcast_to(lead[:, None], (C, 1440)), _code(s, 'IS_LEADER'))
    code = _first(code, np.full((C, 1440), nohist_m), _code(s, 'NO_HISTORY'))
    code = _first(code, s01['empty'] > 0, _map(s01['empty'], 'S01', s))
    code = _first(code, ~np.isfinite(rc) | ~np.isfinite(rb)[None, :], _code(s, 'NO_INPUT'))
    code = _first(code, ~moved[None, :], _code(s, 'BTC_QUIET'))
    p = s01['value'] * rb[None, :]
    code = _first(code, (p == 0) & (rc == 0), _code(s, 'NO_MOVE'))
    with np.errstate(invalid='ignore', divide='ignore'):
        v = 2.0 * p * rc / (p * p + rc * rc)
    ka = np.maximum(np.maximum(kc, kb[None, :]), s01['known_at'])
    S05 = _out(D, v, code, ka)
    pre = np.zeros(1440, np.int8)
    pre = _first(pre, np.full(1440, nr), _code('S06', 'NO_ROSTER'))
    pre = _first(pre, np.full(1440, nohist_m), _code('S06', 'NO_HISTORY'))
    pre = _first(pre, ~np.isfinite(rb), _code('S06', 'NO_INPUT'))
    pre = _first(pre, ~moved, _code('S06', 'BTC_QUIET'))
    u = CT.grid(D, 'minute')
    m6, m7 = r3_market(D, S05, pre, np.where(kb >= 0, kb, u))
    return {'S05': S05, 'S06': m6, 'S07': m7}


# ================================================================ R4 (S08, S09): the taker-driven residual reversal signal
def _b1_15(D, coins, inp, s):
    """the sum of B1 s over the 15 minute ends u - 14 .. u (D-1's last 14 first), the count valued, the latest known_at -> [C, 1,440] x 3"""
    hv, hk, _, _ = _hist(inp, 'B1', s, coins, 1)
    tv, tk = _today(inp, 'B1', s, coins)
    v = np.concatenate([hv[:, 0, -14:], tv], axis=1)
    k = np.concatenate([hk[:, 0, -14:], tk], axis=1)
    sw = np.lib.stride_tricks.sliding_window_view
    fin = np.isfinite(v)
    tot = sw(np.where(fin, v, 0.0), 15, axis=1).sum(axis=2)
    cnt = sw(fin, 15, axis=1).sum(axis=2)
    kmax = sw(np.where(fin, k, -1), 15, axis=1).max(axis=2)
    return tot, cnt, kmax


def r4(D, coins, inp, s03):
    """S09 = (B15 - S15) / (B15 + S15); S08 = -S03 when |S09| > 0.3 and sign(S09) = sign(S03) (S03 != 0)"""
    coins = list(coins)
    C = len(coins)
    B, nb, kb = _b1_15(D, coins, inp, 'S01')
    S, ns, ks = _b1_15(D, coins, inp, 'S02')
    full = (nb == 15) & (ns == 15)
    g = B + S
    net = B - S
    nr = np.full((C, 1440), bool(inp.get('no_roster')))
    c9 = np.zeros((C, 1440), np.int8)
    c9 = _first(c9, nr, _code('S09', 'NO_ROSTER'))
    c9 = _first(c9, ~full, _code('S09', 'NO_INPUT'))
    c9 = _first(c9, g == 0, _code('S09', 'NO_TRADES'))
    with np.errstate(invalid='ignore', divide='ignore'):
        v9 = net / g
    ka9 = np.maximum(kb, ks)
    S09 = _out(D, v9, c9, ka9)
    s3 = s03['value']
    driven = (10.0 * np.abs(net) > 3.0 * g) & (np.sign(net) == np.sign(s3)) & (s3 != 0)
    c8 = c9.copy()
    c8 = _first(c8, s03['empty'] > 0, _map(s03['empty'], 'S03', 'S08'))
    c8 = _first(c8, ~driven, _code('S08', 'NOT_TAKER_DRIVEN'))
    S08 = _out(D, -s3, c8, np.maximum(ka9, s03['known_at']))
    return {'S08': S08, 'S09': S09}


# ================================================================ the raw check (PRODUCER_RETX raw_check)
def _raw_rows(D, coins, inp, val=None, names1=None):
    """(a) BTC's C1 S25 = the BTC row's C1 S15 / 100 (as decimals); (b) BTC's S12 = S16, S13 = S18 on the BTC row; (c) R1's beta and
    residual sd = numpy.linalg.lstsq at 20 seeded coin-minutes (1e-9 relative) -> rows [check, coin, minute_end, value, expected]"""
    coins = list(coins)
    b_ = _btc(coins)
    rows = []
    hm = lambda k: '%02d:%02d' % (k // 60, k % 60)
    fmt = lambda x: '' if not np.isfinite(x) else repr(float(x))
    if b_ < 0:
        return rows
    s25, _ = _today(inp, 'C1', 'S25', coins)
    s15, _ = _today(inp, 'C1', 'S15', coins)
    a8 = np.where(np.isfinite(s25[b_]), np.rint(np.nan_to_num(s25[b_]) * 1e8), np.nan)
    b8 = np.where(np.isfinite(s15[b_]), np.rint(np.nan_to_num(s15[b_]) * 1e6), np.nan)
    for k in np.flatnonzero(~((a8 == b8) | (np.isnan(a8) & np.isnan(b8)))):
        rows.append(['a_S25_eq_S15', BTC, hm(k), fmt(s25[b_, k]), fmt(s15[b_, k] / 100.0)])
    for sc, sb, tag in (('S12', 'S16', 'b_S12_eq_S16'), ('S13', 'S18', 'b_S13_eq_S18')):
        x, _ = _today(inp, 'C1', sc, coins)
        y, _ = _today(inp, 'C1', sb, coins)
        for k in np.flatnonzero(~((x[b_] == y[b_]) | (np.isnan(x[b_]) & np.isnan(y[b_])))):
            rows.append([tag, BTC, hm(k), fmt(x[b_, k]), fmt(y[b_, k])])
    if val is None:
        val, _, _ = _s25_flat(D, coins, inp)
    if names1 is None:
        names1, _ = r1(D, coins, inp)
    okm = names1['S01']['empty'] == 0
    okm[b_] = False
    cand = [tuple(x) for x in np.argwhere(okm)]
    if cand:
        rng = np.random.default_rng(int(D))
        pick = rng.choice(len(cand), size=min(20, len(cand)), replace=False)
        for i in sorted(pick):
            c, k = cand[i]
            b, sd, _ = lstsq_twin(val, b_, c, k)
            for tag, mine, twin in (('c_S01_lstsq', names1['S01']['value'][c, k], b), ('c_S02_lstsq', names1['S02']['value'][c, k], sd)):
                if not abs(mine - twin) <= 1e-9 * max(abs(twin), 1e-300) and not (twin == 0 and abs(mine) <= 1e-12):
                    rows.append([tag, coins[c], hm(k), fmt(mine), fmt(twin)])
    return rows


def raw_checks(D, coins, partials, carry_in, inp):
    """the contract's raw check (edition 5): RAWCHECK_X1_<D>_RETX.tsv rows; refuse False (the threshold is EDGE1's)"""
    return dict(header=['check', 'coin', 'minute_end', 'value', 'expected'], rows=_raw_rows(D, coins, inp), refuse=False)


# ================================================================ the contract's two phases
def phase_a(D, coins, inp):
    """phase A (per chunk of coins): no keys. Every RETX name needs BTC's row and every coin (R1's x, R2's BTC row, R3's median): all
    9 names are made in phase B from the year grids"""
    return {}


def phase_b(D, coins, partials, carry_in, inp):
    """phase B (every coin, no packs): R1 -> R2, R3 (the beta) -> R4 (S03) -> (names, carry_out {}: no CARRY)"""
    coins = list(coins)
    names, _ = r1(D, coins, inp)
    names.update(r2(D, coins, inp, names['S01']))
    mb = (inp.get('fit') or {}).get(GROUP)
    if mb is None:
        mb = fit(D, coins, inp)
    names.update(r3(D, coins, inp, names['S01'], mb))
    names.update(r4(D, coins, inp, names['S03']))
    return names, {}
