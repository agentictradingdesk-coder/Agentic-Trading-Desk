"""prod_VOLX_v1.py (PB3, edition 1, 18 Oct 2026; DRAFT in PB3's sandbox; tester BED; placed in layer 0 only by the lead and the JUDGE).
The VOLX producer (PRODUCER_VOLX_V1 edition 4) to the add-on contract (addon_contract_v1 EDITION 2 f4ff7cdd45d8004c; PRODUCER_BUILD_WORKPACKAGE_V1
section 3), kernels addon_grid_v3 edit 2 (74cc95a56777a95a). Minute grid, 21 names S01 to S21 (V13 LOW, not built).
V1 (S01, S02), V2 (S03, S04, edition 5), V3 (S05, S06), V4 (S07), V5 (S08), V6 (S09, S10), V7 to V9 (S11 to S13), V10 (S14, S15), V11
(S16, S17), V12 (S18 to S21).

SCOPES (contract edition 3 and later, EDGE1 20:17:38Z on PB3's Q1): S01 'coin+market' ([coins + 1 x 1,440], MARKET the last row), S07 to S10
'only:BTC' (B writes base symbols, EDGE1 20:24:53Z, J16036), S18 'market', every other name 'coin'.

THE INPUTS (inp; EDGE1's rulings 20:17:38Z on PB3's Q2 to Q4, MX4 addon_inputs_v1):
  inp['coins']                   D's roster, base symbols (never MARKET); inp.get('no_roster') True = no roster file for D's week (NO_ROSTER)
  inp['year'][G][S]              dict(value, empty (int8 codes into reasons), reasons, stale, known_at, has) [coin x 1,440] of D from B;
                                 B1 S10, S11 and C7 S07 on the MARKET axis [1 x 1,440]; has False = no row (NO_ROW), empty 0 there
  inp['year_hist'][G][S]         the same with a leading day axis [day x coin x 1,440], days D-n .. D-1 oldest first (n >= 30); a missing
                                 day or coin = has False (a day with no row at all = that day's B file missing)
  inp['x1']['VOLX'][S]           the same for VOLX S03, S04 of D-36 .. D-1 (sealed X1 days), n >= 36
  inp['packs']['deribit_dvol']['BTC'] dict(ts int64 us (the candle's start), close float64, bad bool, meta=dict(status 'OK' |
                                 'EMPTY' | 'NO_FILE')); the reader prod_reader_deribit_dvol_v1 does not exist yet (V4 data check)
  inp['fit']['VOLX']             V3's table of D: the day job calls fit(D, coins, inp), writes X1/fit/VOLX/<D>.parquet, passes it here;
                                 absent (unit tests): v3 calls fit itself
  inp['packs']['book_ticker'][coin] the reader's pack (t, arr, bid_px, ask_px, bad, meta status and pp): V2, V10
THE CARRY (carry_out, X1/carry/VOLX/<D>.npz): dvol_ts, dvol_close, dvol_bad (D's candles, for D+1's 00:00 to 02:00), v5_tail (2,162
hourly closes 22:00 of D-90 to 23:00 of D, NaN where none); bt_coins, bt_status (D's book_ticker file per coin: rule 5's NO_FILE for D+1),
bt_tail_mid, bt_tail_status, bt_tail_ka (D's 15 s samples 23:00:00 to 23:59:45), bt_row_* (the good row in force at 24:00 and the good
rows not in force by then), bt_bad_* (the bad rows stamped from 23:00: BAD_ROW in D+1's windows).
OPTIONAL CONTRACT FUNCTIONS (edition 5): fit(D, coins, inp) (V3's table), raw_checks(D, coins, partials, carry_in, inp) (the raw check
rows; refuse False: the threshold is EDGE1's). No stats.
READINGS where a card is silent (posted hb/PB3.txt 20:4xZ): a slot with S02 = 0 gives r* not valued (V11); V6's empty_order over its
formula's sentence; DVOL status BROKEN read as NO_CANDLE (V4); V1's day count on B1 S01 / C13 S05 / B1 S10 rows.
"""
import math
import os
import sys
import warnings

import numpy as np

_K = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'EDGE1', 'proposals', 'addon'))
if _K not in sys.path:
    sys.path.insert(0, _K)
import addon_contract_v1 as CT     # noqa: E402
import addon_grid_v3 as G          # noqa: E402

GROUP = 'VOLX'
EDITION = 1
_C = 'team/RAWCHECK/notes/BUILD/VOLX/'
CARDS = {
    'PRODUCER_VOLX': (_C + 'PRODUCER_VOLX_V1.yaml', 'cf1662d40f5e6db9'),
    'V1': (_C + 'V1_V1.yaml', '8fa9ae6b61fd0acd'), 'V2': (_C + 'V2_V1.yaml', '7dea949ed805dc9b'),
    'V3': (_C + 'V3_V1.yaml', '3b8e41184df5b57c'), 'V4': (_C + 'V4_V1.yaml', '6bf2824723ca0f43'),
    'V5': (_C + 'V5_V1.yaml', 'af311161bdb86889'), 'V6': (_C + 'V6_V1.yaml', '66be26819a0f3bc6'),
    'V7': (_C + 'V7_V1.yaml', 'e59eceadb525af9d'), 'V8': (_C + 'V8_V1.yaml', '5c95e9dccc76832f'),
    'V9': (_C + 'V9_V1.yaml', '1ded0b059942a735'), 'V10': (_C + 'V10_V1.yaml', '8e841fbdf8c83343'),
    'V11': (_C + 'V11_V1.yaml', '13942af84a68cf78'), 'V12': (_C + 'V12_V1.yaml', '097043bf66b1f02d'),
    'V13': (_C + 'V13_V1.yaml', '72f96e3213410abf'),
}
FIRST_YEAR_DAY = '20250910'
US = 1_000_000
MIN = 60 * US
HOUR = 3600 * US
DAY = 86400 * US
LN2 = math.log(2.0)


BTC = 'BTC'                     # BTC's coin label in B and in D's roster (base symbols, J16036)


def _n(label, reasons, flags=(), phase='A', mx=60, scope='coin', kind='float', decimals=None):
    return dict(label=label, scope=scope, grid='minute', kind=kind, decimals=decimals, reasons=list(reasons), flag_words=list(flags),
                phase=phase, max_staleness_s=mx)


V1_REASONS = ['NO_HISTORY', 'FEW_OBS', 'NO_BASE', 'NO_ROSTER']
V2_REASONS = ['NO_FILE', 'TOP_HOLE', 'NO_ROSTER']
V3_REASONS = ['NO_HISTORY', 'FEW_ROWS', 'SINGULAR', 'NO_RV', 'FEW_HOURS', 'NO_ROSTER']
V6_REASONS = ['NO_HISTORY', 'FEW_MINUTES', 'NO_CANDLE', 'NO_FILE']
V7_REASONS = ['FEW_BARS', 'NO_HISTORY', 'NO_ROSTER']
V10_REASONS = ['NO_FILE', 'TOP_HOLE', 'NO_MOVE', 'NO_ROSTER']
V11_REASONS = ['NO_HISTORY', 'NO_RETURN', 'FEW_OBS', 'NO_BASE', 'NO_ROSTER']
V12_REASONS = ['NO_HISTORY', 'NO_INPUT', 'NO_ROSTER']
NAMES = {
    'S01': _n('act_curve_mow', V1_REASONS, mx=86400, scope='coin+market'),
    'S02': _n('move_curve_mow', V1_REASONS, mx=86400),
    'S03': _n('rv_5m_grid15s', V2_REASONS, ['RAW_DIFFERS', 'BAD_ROW'], phase='B'),
    'S04': _n('quartic_5m_grid15s', V2_REASONS, ['RAW_DIFFERS', 'BAD_ROW'], phase='B'),
    'S05': _n('har_rv_hour_forecast', V3_REASONS, ['INSANE'], phase='B', mx=3600),
    'S06': _n('harq_rv_hour_forecast', V3_REASONS, ['INSANE'], phase='B', mx=3600),
    'S07': _n('dvol_btc_close', ['NO_FILE', 'NO_CANDLE'], ['BAD_INPUT'], phase='B', mx=7200, scope='only:' + BTC),
    'S08': _n('dvol_btc_pct_90d', ['NO_HISTORY', 'NO_CANDLE', 'NO_FILE'], phase='B', mx=7200, scope='only:' + BTC),
    'S09': _n('iv_minus_rv30_btc_pts', V6_REASONS, phase='B', mx=7200, scope='only:' + BTC),
    'S10': _n('rv30_btc_ann_pct', V6_REASONS, mx=60, scope='only:' + BTC),
    'S11': _n('parkinson_vol_60m_pct', V7_REASONS, ['SHORT_WINDOW']),
    'S12': _n('garman_klass_vol_60m_pct', V7_REASONS, ['SHORT_WINDOW']),
    'S13': _n('rogers_satchell_vol_60m_pct', V7_REASONS, ['SHORT_WINDOW']),
    'S14': _n('bv_60m_grid15s', V10_REASONS, ['RAW_DIFFERS', 'BAD_ROW'], phase='B'),
    'S15': _n('jump_share_60m', V10_REASONS, ['RAW_DIFFERS', 'BAD_ROW'], phase='B'),
    'S16': _n('lee_mykland_stat', V11_REASONS),
    'S17': _n('lee_mykland_jump', V11_REASONS, kind='whole', decimals=0),
    'S18': _n('c7_dial2h_rank30d', V12_REASONS, scope='market'),
    'S19': _n('c9_width60_rank30d', V12_REASONS),
    'S20': _n('c9_width120_rank30d', V12_REASONS),
    'S21': _n('c9_width240_rank30d', V12_REASONS),
}
NEEDS = dict(readers={'deribit_dvol': ['ts', 'close', 'bad'], 'book_ticker': ['t', 'arr', 'bid_px', 'ask_px', 'bad']},
             year={'B1': ['S01', 'S02', 'S10', 'S11'], 'C13': ['S01', 'S02', 'S03', 'S05'], 'C7': ['S07'], 'C9': ['S01', 'S08', 'S15']},
             addon={'VOLX': ['S03', 'S04']}, files={}, window_days=36, carry=True, chunk=True)


def name_coins(s, coins):
    """the row labels of name s for D's roster coins (the contract's scope_rows)"""
    return list(CT.scope_rows(NAMES[s]['scope'], list(coins)))


def dshift(D, k):
    import datetime as _dt
    return (_dt.datetime.strptime(D, '%Y%m%d') + _dt.timedelta(days=k)).strftime('%Y%m%d')


def _code(s, word):
    return NAMES[s]['reasons'].index(word) + 1


def _bit(s, word):
    return np.uint16(1 << NAMES[s]['flag_words'].index(word))


def _out(D, value, code, known_at, stale=None, flags=None, d00_known=False, stale_empty=False):
    """the contract's arrays from a value grid and an empty-code grid: NaN exactly where empty; empty rows known_at = u (or 00:00 of D)"""
    u = CT.grid(D, 'minute')[None, :]
    code = np.asarray(code, np.int8)
    v = np.where(code > 0, np.nan, np.asarray(value, np.float64))
    if d00_known:
        ka = np.broadcast_to(np.int64(CT.day0_us(D)), code.shape).astype(np.int64)
    else:
        ka = np.where(code > 0, u, np.asarray(known_at, np.int64)).astype(np.int64)
    st = np.zeros(code.shape, np.int8) if stale is None else np.where((code > 0) & (not stale_empty), 0, stale).astype(np.int8)
    fl = np.zeros(code.shape, np.uint16) if flags is None else np.where(code > 0, 0, flags).astype(np.uint16)
    return dict(value=v, empty=code, stale=st, known_at=ka, flags=fl)


def _first(code, cond, c):
    """set code c where cond and no earlier reason applies (the card's empty order)"""
    return np.where((code == 0) & cond, c, code).astype(np.int8)


# ---------------------------------------------------------------- reading inp
def _has(a, e):
    h = a.get('has')
    return (np.asarray(e) != -1) if h is None else np.asarray(h, bool)


def _rowsel(a, inp, scope, nrow):
    """the row indices of the coin axis (D's roster, in order) or of MARKET: by the 'rows' labels addon_inputs_v1 gives (coins in roster
    order, then MARKET when the name has MARKET rows), else the planted layout (a market name has the MARKET row last)"""
    labels = a.get('rows')
    coins = list(inp['coins'])
    if scope == 'market':
        if labels is not None:
            return [list(labels).index('MARKET')] if 'MARKET' in list(labels) else []
        return [nrow - 1]
    if labels is not None:
        lab = list(labels)
        return [lab.index(c) if c in lab else -1 for c in coins]
    return list(range(len(coins)))


def _take(x, idx, axis, fill):
    idx = np.asarray(idx, np.int64)
    if len(idx) == 0:
        sh = list(x.shape); sh[axis] = 1
        return np.full(sh, fill, dtype=x.dtype)
    out = np.take(x, np.maximum(idx, 0), axis=axis)
    if (idx < 0).any():
        sl = [slice(None)] * x.ndim; sl[axis] = np.flatnonzero(idx < 0)
        out[tuple(sl)] = fill
    return out


def _hist(inp, src, G_, s, n, scope='coin'):
    """the last n days of a stack: value [R, n, 1,440] NaN where not valued, known_at [R, n, 1,440] (-1 where no row), rows [R, n] (the
    row has data that day), present [n] (the day's file there: day_ok, else any row); R = D's coins (scope coin) or 1 (MARKET)"""
    a = ((inp.get(src) or {}).get(G_) or {}).get(s)
    if a is None:                              # the input not given (a day with no B file at all, e.g. the first CARRY's D-1): no rows
        R = 1 if scope == 'market' else len(inp['coins'])
        return np.full((R, n, 1440), np.nan), np.full((R, n, 1440), -1, np.int64), np.zeros((R, n), bool), np.zeros(n, bool)
    v = np.asarray(a['value'], np.float64)[-n:]
    if v.shape[0] < n:
        raise ValueError('%s %s %s: %d days given, %d needed' % (src, G_, s, v.shape[0], n))
    e = np.asarray(a['empty'])[-n:]
    has = _has(a, np.asarray(a['empty']))[-n:]
    ka0 = np.asarray(a['known_at'], np.int64)[-n:]
    idx = _rowsel(a, inp, scope, v.shape[1])
    v, e, ka0 = _take(v, idx, 1, np.nan), _take(e, idx, 1, 0), _take(ka0, idx, 1, -1)
    has = _take(has, idx, 1, False)
    ok = has & (e == 0) & np.isfinite(v)
    val = np.where(ok, v, np.nan).transpose(1, 0, 2)
    ka = np.where(has, ka0, -1).transpose(1, 0, 2)
    rows = has.any(axis=2).T
    pres = np.asarray(a['day_ok'], bool)[-n:] if a.get('day_ok') is not None else _has(a, np.asarray(a['empty']))[-n:].any(axis=(1, 2))
    return val, ka, rows, pres


def _today(inp, G_, s, scope='coin'):
    a = ((inp.get('year') or {}).get(G_) or {}).get(s)
    if a is None:                              # no B file of D (the first CARRY's D-1): no rows
        R = 1 if scope == 'market' else len(inp['coins'])
        return np.full((R, 1440), np.nan), np.full((R, 1440), -1, np.int64)
    v = np.asarray(a['value'], np.float64)
    e = np.asarray(a['empty'])
    has = _has(a, e)
    idx = _rowsel(a, inp, scope, v.shape[0])
    v, e, has = _take(v, idx, 0, np.nan), _take(e, idx, 0, 0), _take(has, idx, 0, False)
    ka = _take(np.asarray(a['known_at'], np.int64), idx, 0, -1)
    ok = has & (e == 0) & np.isfinite(v)
    return np.where(ok, v, np.nan), np.where(has, ka, -1)


def _roll_sum(x, n):
    """sum and count of the finite values over the last n points (full windows; points before the first full window NaN)"""
    fin = np.isfinite(x)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        s = G.roll_points(np.where(fin, x, 0.0), n, 'sum', min_count=n)
        c = G.roll_points(fin.astype(np.float64), n, 'sum', min_count=n)
    return s, c


def _roll_max(x, n):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        return G.roll_points(np.asarray(x, np.float64), n, 'max', min_count=n)


# ================================================================ V1: the minute-of-week curve (S01, S02)
def tau_of(u):
    """the minute-of-week slot of the minute START u - 60 s, Monday 00:00 = 0 (1970-01-01 was a Thursday, weekday 3)"""
    s = (np.asarray(u, np.int64) - MIN) // MIN
    return ((s // 1440 + 3) % 7) * 1440 + s % 1440


def v1_returns(mid):
    """mid [C, n, 1,440] (NaN = empty) -> abs(log(mid(u) / mid(u - 60 s))) on the same shape; the stack's first minute end has none"""
    C, n, m = mid.shape
    f = mid.reshape(C, n * m)
    r = np.full(f.shape, np.nan)
    with np.errstate(all='ignore'):
        r[:, 1:] = np.abs(np.log(f[:, 1:] / f[:, :-1]))
    r[~np.isfinite(r)] = np.nan
    return r.reshape(C, n, m)


def v1_table(obs, rows, D):
    """obs [C, 28, 1,440] the observations of W(D) = D-28 .. D-1 (NaN = not one), rows [C, 28] -> dict(val [C, 10,080] slot median over the
    overall median, code [C, 10,080] (V1_REASONS codes, 0 valued), nohist [C])"""
    C = obs.shape[0]
    flat = obs.reshape(C, 4, 10080)                          # time order: position p = w x 10,080 + q, slot of q = (tau0 + q) mod 10,080
    tau0 = int(tau_of(np.array([CT.day0_us(dshift(D, -28))]))[0])
    cnt = np.isfinite(flat).sum(axis=1)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        med = np.nanmedian(flat, axis=1)
        overall = np.nanmedian(obs.reshape(C, -1), axis=1)
    with np.errstate(all='ignore'):
        val = med / overall[:, None]
    val = np.roll(val, tau0, axis=1)
    cnt = np.roll(cnt, tau0, axis=1)
    nohist = ~rows.all(axis=1)
    code = np.zeros((C, 10080), np.int8)
    code = _first(code, nohist[:, None], V1_REASONS.index('NO_HISTORY') + 1)
    nobase = ~np.isfinite(overall) | (overall == 0)
    code = _first(code, nobase[:, None], V1_REASONS.index('NO_BASE') + 1)
    code = _first(code, cnt < 3, V1_REASONS.index('FEW_OBS') + 1)
    return dict(val=np.where(code > 0, np.nan, val), code=code, nohist=nohist)


def v1(D, coins, inp, which=('S01', 'S02')):
    """-> (names S01 [coins + MARKET], S02 [coins], tab: the S02 table for V11); which: the names to make (chunks: S02 in phase A,
    S01 with its MARKET row in phase B)"""
    s01, _, rows01, _ = _hist(inp, 'year_hist', 'B1', 'S01', 28)
    s02, _, _, _ = _hist(inp, 'year_hist', 'B1', 'S02', 28)
    m10, _, rowsm, _ = _hist(inp, 'year_hist', 'B1', 'S10', 28, 'market')
    m11, _, _, _ = _hist(inp, 'year_hist', 'B1', 'S11', 28, 'market')
    mid, _, rows13, _ = _hist(inp, 'year_hist', 'C13', 'S05', 28)
    a = np.concatenate([s01 + s02, m10 + m11], axis=0)
    t1 = v1_table(a, np.concatenate([rows01, rowsm], axis=0), D) if 'S01' in which else None
    t2 = v1_table(v1_returns(mid), rows13, D) if 'S02' in which else None
    tau = tau_of(CT.grid(D, 'minute'))
    nr = bool(inp.get('no_roster'))
    names = {}
    for s, t in (('S01', t1), ('S02', t2)):
        if t is None:
            continue
        code = t['code'][:, tau]
        if nr:
            code = np.full(code.shape, _code(s, 'NO_ROSTER'), np.int8)
        names[s] = _out(D, t['val'][:, tau], code, None, d00_known=True)
    return names, (dict(s02=t2['val'], nohist=t2['nohist']) if t2 is not None else None)


# ================================================================ V11: Lee-Mykland (S16, S17)
def lm_constants(n):
    c = math.sqrt(2.0 / math.pi)
    ln = math.sqrt(2.0 * math.log(n))
    Cn = ln / c - (math.log(math.pi) + math.log(math.log(n))) / (2.0 * c * ln)
    Sn = 1.0 / (c * ln)
    beta = -math.log(-math.log(0.99))
    return Cn, Sn, beta


def _lm_sigma2(rstar, K):
    """the mean of the valued products |r*(j)| |r*(j - 1)| over the K - 2 points ending at each index, and their count"""
    m = K - 2
    p = np.full(rstar.shape, np.nan)
    p[:, 1:] = np.abs(rstar[:, 1:]) * np.abs(rstar[:, :-1])
    s, c = _roll_sum(p, m)
    with np.errstate(all='ignore'):
        return s / c, c


def lm_L(rstar, K):
    """L at each index j = r*(j) / sigma, sigma^2 the mean of the products of the K - 2 points before j (at least 90 percent valued)"""
    s2, c = _lm_sigma2(rstar, K)
    L = np.full(rstar.shape, np.nan)
    need = math.ceil(0.9 * (K - 2))
    with np.errstate(all='ignore'):
        L[:, 1:] = np.where(c[:, :-1] >= need, rstar[:, 1:] / np.sqrt(s2[:, :-1]), np.nan)
    return L


def v11(D, mids, ka, s02, nohist, no_roster=False, K=725, n=1440):
    """mids, ka [C, 2,880] (D-1 then D), s02 [C, 10,080] V1's S02 table of D (NaN = an empty slot), nohist [C] -> (S16, S17)"""
    C = mids.shape[0]
    with np.errstate(all='ignore'):
        r = np.full(mids.shape, np.nan)
        r[:, 1:] = np.log(mids[:, 1:] / mids[:, :-1])
        r[~np.isfinite(r)] = np.nan
        t2 = np.concatenate([CT.grid(dshift(D, -1), 'minute'), CT.grid(D, 'minute')])
        sv = s02[:, tau_of(t2)]
        rs = np.where(np.isfinite(sv) & (sv != 0), r / sv, np.nan)
    s2, cnt = _lm_sigma2(rs, K)
    need = math.ceil(0.9 * (K - 2))
    i = 1440 + np.arange(1440)
    ru = rs[:, i]
    sg2 = s2[:, i - 1]
    cu = cnt[:, i - 1]
    with np.errstate(all='ignore'):
        L = ru / np.sqrt(sg2)
    Cn, Sn, beta = lm_constants(n)
    with np.errstate(all='ignore'):
        jump = np.where((np.abs(L) - Cn) / Sn > beta, np.sign(L), 0.0)
    code = np.zeros((C, 1440), np.int8)
    code = _first(code, np.full((C, 1440), bool(no_roster)), V11_REASONS.index('NO_ROSTER') + 1)
    code = _first(code, np.asarray(nohist, bool)[:, None] & np.ones((1, 1440), bool), V11_REASONS.index('NO_HISTORY') + 1)
    code = _first(code, ~np.isfinite(ru), V11_REASONS.index('NO_RETURN') + 1)
    code = _first(code, ~(cu >= need), V11_REASONS.index('FEW_OBS') + 1)
    code = _first(code, ~(sg2 > 0), V11_REASONS.index('NO_BASE') + 1)
    kmax = _roll_max(np.asarray(ka, np.float64), K + 1)[:, i]
    known = np.maximum(np.nan_to_num(kmax, nan=-1.0), CT.day0_us(D)).astype(np.int64)
    return _out(D, L, code, known), _out(D, jump, code, known)


# ================================================================ V7, V8, V9: range estimators (S11, S12, S13)
def range_bars(s01, s02, s03):
    """[C, T] closes, highs, lows -> the per-bar Parkinson p, Garman-Klass g, Rogers-Satchell s ([C, T], NaN where the bar is not
    valued); O = the previous minute's close, H = max(high, O), L = min(low, O) (V7's bar)"""
    O = np.full(s01.shape, np.nan)
    O[:, 1:] = s01[:, :-1]
    ok = np.isfinite(O) & np.isfinite(s01) & np.isfinite(s02) & np.isfinite(s03)
    with np.errstate(all='ignore'):
        H = np.maximum(s02, O)
        L = np.minimum(s03, O)
        u_ = np.log(H / O)
        d_ = np.log(L / O)
        c_ = np.log(s01 / O)
        p = np.log(H / L) ** 2 / (4.0 * LN2)
        g = 0.5 * (u_ - d_) ** 2 - (2.0 * LN2 - 1.0) * c_ ** 2
        s = u_ * (u_ - c_) + d_ * (d_ - c_)
    return [np.where(ok, x, np.nan) for x in (p, g, s)]


def v789(D, coins, inp):
    two = []
    kas = []
    for s in ('S01', 'S02', 'S03'):
        hv, hk, _, pres = _hist(inp, 'year_hist', 'C13', s, 1)
        tv, tk = _today(inp, 'C13', s)
        two.append(np.concatenate([hv[:, 0], tv], axis=1))
        kas.append(np.concatenate([hk[:, 0], tk], axis=1).astype(np.float64))
    prev_missing = not bool(pres[-1])
    bars = range_bars(*two)
    i = 1440 + np.arange(1440)
    k_read = np.maximum(_roll_max(kas[0], 61), _roll_max(np.maximum(kas[1], kas[2]), 60))[:, i]
    k_read = np.nan_to_num(k_read, nan=-1.0).astype(np.int64)
    nr = bool(inp.get('no_roster'))
    C = len(coins)
    names = {}
    for s, b in zip(('S11', 'S12', 'S13'), bars):
        sm, cn = _roll_sum(b, 60)
        sm, cn = sm[:, i], cn[:, i]
        with np.errstate(all='ignore'):
            val = 100.0 * np.sqrt(60.0 * sm / cn)
        code = np.zeros((C, 1440), np.int8)
        code = _first(code, np.full((C, 1440), nr), _code(s, 'NO_ROSTER'))
        reach = np.zeros((C, 1440), bool)
        reach[:, :60] = prev_missing and D != FIRST_YEAR_DAY
        code = _first(code, reach, _code(s, 'NO_HISTORY'))
        code = _first(code, ~(cn >= 54), _code(s, 'FEW_BARS'))
        fl = np.where(cn < 60, _bit(s, 'SHORT_WINDOW'), np.uint16(0))
        names[s] = _out(D, val, code, k_read, flags=fl)
    return names


# ================================================================ V6: BTC's 30-day realised volatility (S10) and the gap to DVOL (S09)
def v6_s10(D, inp):
    """-> (S10 out [1 x 1,440], the count of valued returns [1 x 1,440]); the window (u - 30 days, u] = the 29 whole-day sums of D-29 to
    D-1 plus a 1,440-point window over D-30's and D's points (D-30's k + 1 .. 1,439 and D's 0 .. k)"""
    b = inp['coins'].index(BTC) if BTC in inp['coins'] else None
    hv, hk, _, _ = _hist(inp, 'year_hist', 'C13', 'S05', 30)
    tv, tk = _today(inp, 'C13', 'S05')
    if b is None:
        m = np.full(31 * 1440, np.nan); ka = np.full(31 * 1440, -1.0)
    else:
        m = np.concatenate([hv[b].reshape(-1), tv[b]])
        ka = np.concatenate([hk[b].reshape(-1), tk[b]]).astype(np.float64)
    r2 = np.full(m.shape, np.nan)
    with np.errstate(all='ignore'):
        r2[1:] = np.log(m[1:] / m[:-1]) ** 2
    r2[~np.isfinite(r2)] = np.nan
    days = r2.reshape(31, 1440)
    fin = np.isfinite(days)
    whole_s = np.where(fin[1:30], days[1:30], 0.0).sum(axis=1).sum()      # one sum per whole day, then the 29 day sums
    whole_n = int(fin[1:30].sum())
    pair = np.concatenate([days[0], days[30]])[None, :]
    ps, pc = _roll_sum(pair, 1440)
    i = 1440 + np.arange(1440)
    tot_s = whole_s + ps[0, i]
    tot_n = whole_n + pc[0, i]
    with np.errstate(all='ignore'):
        val = 100.0 * np.sqrt(525600.0 * tot_s / tot_n)
    kd = ka.reshape(31, 1440)
    kmax = np.maximum(kd[1:30].max(), _roll_max(np.concatenate([kd[0], kd[30]])[None, :], 1441)[0, i])
    code = np.zeros(1440, np.int8)
    code = _first(code, np.full(1440, dshift(D, -30) < FIRST_YEAR_DAY), _code('S10', 'NO_HISTORY'))
    code = _first(code, ~(tot_n >= 41040), _code('S10', 'FEW_MINUTES'))
    known = np.nan_to_num(kmax, nan=-1.0).astype(np.int64)
    return _out(D, val[None, :], code[None, :], known[None, :]), tot_n[None, :]


def v6_s09(o7, s10):
    """S09 = S07 - S10 at u; empty in the card's order NO_HISTORY, FEW_MINUTES (S10's), then S07's NO_FILE, NO_CANDLE; stale = S07's"""
    v = o7['value'] - s10['value']
    code = np.zeros(v.shape, np.int8)
    e10, e7 = s10['empty'], o7['empty']
    code = _first(code, e10 == _code('S10', 'NO_HISTORY'), _code('S09', 'NO_HISTORY'))
    code = _first(code, e10 == _code('S10', 'FEW_MINUTES'), _code('S09', 'FEW_MINUTES'))
    code = _first(code, e7 == _code('S07', 'NO_FILE'), _code('S09', 'NO_FILE'))
    code = _first(code, e7 == _code('S07', 'NO_CANDLE'), _code('S09', 'NO_CANDLE'))
    ka = np.maximum(o7['known_at'], s10['known_at'])          # an empty input row's known_at is u already, so empty rows get u
    return dict(value=np.where(code > 0, np.nan, v), empty=code, stale=np.where(code > 0, 0, o7['stale']).astype(np.int8),
                known_at=ka.astype(np.int64), flags=np.zeros(v.shape, np.uint16))


# ================================================================ V4: DVOL (S07)
CAP_US = 7_199_999_999          # empty from exactly 7,200 s: in_force's fresh_stamp is age <= cap (V4 kernel line)


def _candles(p):
    if p is None:
        return np.zeros(0, np.int64), np.zeros(0), np.zeros(0, bool)
    return np.asarray(p['ts'], np.int64), np.asarray(p['close'], np.float64), np.asarray(p['bad'], bool)


def v4(D, pack, carry):
    """pack: D's candles (dict ts, close, bad, meta status), carry: D-1's candles (or None) -> (S07 out [1 x 1,440], used ts [1,440])"""
    t1, c1, b1 = _candles(carry)
    t2, c2, b2 = _candles(pack)
    ts = np.concatenate([t1, t2]); cl = np.concatenate([c1, c2]); bd = np.concatenate([b1, b2])
    with np.errstate(all='ignore'):
        good = ~bd & np.isfinite(cl) & (cl > 0)
    arr = np.where(ts == -1, -1, ts + HOUR + MIN)                       # the modelled arrival: the candle's end plus 60 s
    u = CT.grid(D, 'minute')
    r = G.in_force(arr, arr, cl, good, u, CAP_US, bad=~good, no_stamp='drop')
    ok = r['fresh_stamp']
    status = 'NO_FILE' if pack is None else (pack.get('meta') or {}).get('status', 'OK')
    code = np.where(ok, 0, _code('S07', 'NO_FILE') if status == 'NO_FILE' else _code('S07', 'NO_CANDLE')).astype(np.int8)
    stale = (r['age_us'] >= HOUR).astype(np.int8)
    fl = np.where(r['skipped_bad'], _bit('S07', 'BAD_INPUT'), np.uint16(0))
    out = _out(D, r['value'][None, :], code[None, :], r['known_at'][None, :], stale=stale[None, :], flags=fl[None, :])
    used = np.where(ok, r['known_at'] - HOUR - MIN, -1)
    return out, used


# ================================================================ V5: DVOL's 90-day mid rank (S08)
def _midrank(lt, eq, n):
    """V5's and V12's mid rank: (count below + 0.5 x count equal) / count"""
    with np.errstate(all='ignore'):
        return (lt + 0.5 * eq) / n


def v5_midrank(W, x):
    W = np.asarray(W, np.float64)
    W = W[np.isfinite(W)]
    return float(_midrank(float((W < x).sum()), float((W == x).sum()), float(len(W))))


def rank_in_window(slots, ix, nwin, x=None):
    """counts below, equal and valued of x (default slots[ix]) among slots[ix - nwin .. ix - 1] (never slot ix itself; slots before 0
    are missing): -> (lt, eq, n) arrays like ix"""
    slots = np.asarray(slots, np.float64)
    ix = np.asarray(ix, np.int64)
    xs = slots[ix] if x is None else np.asarray(x, np.float64)
    pad = np.concatenate([np.full(nwin, np.nan), slots])
    ui, inv = np.unique(ix, return_inverse=True)
    W = np.lib.stride_tricks.sliding_window_view(pad, nwin)[ui][inv.reshape(-1)]   # pad[j .. j + nwin) = slots[j - nwin .. j)
    fin = np.isfinite(W)
    lt = (fin & (W < xs[:, None])).sum(axis=1)
    eq = (fin & (W == xs[:, None])).sum(axis=1)
    return lt, eq, fin.sum(axis=1)


def v5(D, o7, used, tail, pack):
    """-> (S08 out [1 x 1,440], the tail for D+1: 2,162 slots 22:00 of D-90 .. 23:00 of D)"""
    start = CT.day0_us(D) - 2162 * HOUR                                   # slot 0 = 22:00 of D-91
    slots = np.full(2162 + 24, np.nan)
    if tail is not None:
        slots[:2162] = np.asarray(tail, np.float64)
    ts, cl, bd = _candles(pack)
    with np.errstate(all='ignore'):
        g = ~bd & np.isfinite(cl) & (cl > 0) & (ts >= CT.day0_us(D)) & (ts < CT.day0_us(D) + DAY)
    slots[((ts[g] - start) // HOUR).astype(np.int64)] = cl[g]
    val = np.full(1440, np.nan)
    ok = o7['empty'][0] == 0
    nn = np.zeros(1440)
    if ok.any():
        ix = ((used[ok] - start) // HOUR).astype(np.int64)
        lt, eq, n = rank_in_window(slots, ix, 2160, x=o7['value'][0, ok])
        val[ok] = _midrank(lt, eq, n)
        nn[ok] = n
    e7 = o7['empty'][0]
    code = np.zeros(1440, np.int8)
    code = _first(code, e7 == _code('S07', 'NO_FILE'), _code('S08', 'NO_FILE'))
    code = _first(code, e7 == _code('S07', 'NO_CANDLE'), _code('S08', 'NO_CANDLE'))
    code = _first(code, nn < 1728, _code('S08', 'NO_HISTORY'))
    out = _out(D, val[None, :], code[None, :], o7['known_at'], stale=o7['stale'])
    return out, slots[24:].copy()


# ================================================================ V12: dials against their own 30 days (S18 to S21)
def v12_rank(W, x):
    """W [C, M] the comparison set (NaN = not valued), x [C, P] -> (mid rank [C, P], N [C]); exact: (lt + eq / 2) / N"""
    C = W.shape[0]
    srt = np.sort(W, axis=1)
    N = np.isfinite(W).sum(axis=1)
    out = np.full(x.shape, np.nan)
    for c in range(C):                         # a loop over coins around one searchsorted each
        w = srt[c, :N[c]]
        lt = np.searchsorted(w, x[c], 'left')
        le = np.searchsorted(w, x[c], 'right')
        out[c] = _midrank(lt, le - lt, N[c])
    return out, N


def v12(D, coins, inp, which=('S18', 'S19', 'S20', 'S21')):
    nr = bool(inp.get('no_roster'))
    names = {}
    d00 = CT.day0_us(D)
    for s, (G_, src) in (('S18', ('C7', 'S07')), ('S19', ('C9', 'S01')), ('S20', ('C9', 'S08')), ('S21', ('C9', 'S15'))):
        if s not in which:
            continue
        sc = NAMES[s]['scope']
        hv, _, _, pres = _hist(inp, 'year_hist', G_, src, 30, sc)
        tv, tk = _today(inp, G_, src, sc)
        W = hv.reshape(hv.shape[0], -1)
        val, N = v12_rank(W, tv)
        R = tv.shape[0]
        code = np.zeros((R, 1440), np.int8)
        code = _first(code, np.full((R, 1440), nr), _code(s, 'NO_ROSTER'))
        code = _first(code, np.full((R, 1440), not pres.all()) | (N < 34560)[:, None], _code(s, 'NO_HISTORY'))
        code = _first(code, ~np.isfinite(tv), _code(s, 'NO_INPUT'))
        names[s] = _out(D, val, code, np.maximum(tk, d00))
    return names


# ================================================================ V3: HAR and HARQ (S05, S06)
def v3_hourly(s03, s04):
    """[C, L] minute-end rows (flat) -> RV, RQ [C, (L - 5) // 60]: hour h sums the rows 60h + 5, ..., 60h + 60; valued when all 12 are"""
    C, L = s03.shape
    nh = (L - 5) // 60
    a = s03[:, 5:5 + 60 * nh].reshape(C, nh, 60)[:, :, ::5]
    q = s04[:, 5:5 + 60 * nh].reshape(C, nh, 60)[:, :, ::5]
    RV = np.where(np.isfinite(a).all(axis=2), a.sum(axis=2), np.nan)
    RQ = np.where(np.isfinite(q).all(axis=2), (240.0 / 3.0) * q.sum(axis=2), np.nan)
    return RV, RQ


def v3_regressors(RV, RQ):
    """-> x_h, x_d, x_w, q at each target hour j (H0 = hour j: the hours j - 1, j - 24 .. j - 1, j - 168 .. j - 1), NaN when not valued"""
    C, H = RV.shape
    xh = np.full((C, H), np.nan); q = np.full((C, H), np.nan)
    xh[:, 1:] = RV[:, :-1]
    with np.errstate(all='ignore'):
        q[:, 1:] = np.sqrt(RQ[:, :-1])
    xd = np.full((C, H), np.nan); xw = np.full((C, H), np.nan)
    for n, mn, out in ((24, 20, xd), (168, 150, xw)):
        if H > n:
            s, c = _roll_sum(RV, n)
            with np.errstate(all='ignore'):
                out[:, 1:] = np.where(c[:, :-1] >= mn, s[:, :-1] / c[:, :-1], np.nan)
    return xh, xd, xw, q, dict(nrv=~np.isfinite(xh), fh=~(np.isfinite(xd) & np.isfinite(xw)))


def v3_fit(X, y):
    """OLS by numpy.linalg.lstsq(rcond=None) on the regressor columns divided by their sd (ddof 0; column 0 the constant as is), the
    coefficients rescaled -> (coef, rank, singular): singular when a regressor sd is 0 or the rank is below the column count"""
    X = np.asarray(X, np.float64); y = np.asarray(y, np.float64)
    k = X.shape[1]
    sd = X[:, 1:].std(axis=0)
    if len(y) == 0 or (sd == 0).any():
        return np.full(k, np.nan), 0, True
    Xs = X.copy()
    Xs[:, 1:] /= sd
    beta, _, rank, _ = np.linalg.lstsq(Xs, y, rcond=None)
    coef = beta.copy()
    coef[1:] /= sd
    return coef, int(rank), int(rank) < k


def v3_fit_status(X, y, rows, kmin):
    """-> (coef, rank, reason None | 'FEW_ROWS' | 'SINGULAR')"""
    rows = np.asarray(rows, bool)
    if rows.sum() < 600:
        return np.full(X.shape[1], np.nan), 0, 'FEW_ROWS'
    coef, rank, sing = v3_fit(X[rows], y[rows])
    if sing or rank < kmin:
        return np.full(X.shape[1], np.nan), rank, 'SINGULAR'
    return coef, rank, None


def v3_filter(raw, ymin, ymax, ymean):
    raw = np.asarray(raw, np.float64)
    bad = (raw < ymin) | (raw > ymax)
    return np.where(bad, ymean, raw), bad


FIT_LABELS = ('b0', 'b_h', 'b_d', 'b_w', 'c0', 'c_h', 'c_q', 'c_d', 'c_w')


def fit(D, coins, inp):
    """V3's table of D from VOLX S03, S04 of D-36 .. D-1 only (targets 23:00 of D-29 to 22:00 of D-1): per coin the coefficients, the row
    counts, the reasons and the filter bounds (min, max, mean of the fit's targets); known_at 23:00 of D-1 (X1/fit/VOLX/<D>.parquet)"""
    v3_, _, _, pres = _hist(inp, 'x1', 'VOLX', 'S03', 36)
    v4_, _, _, _ = _hist(inp, 'x1', 'VOLX', 'S04', 36)
    C = v3_.shape[0]
    RV, RQ = v3_hourly(v3_.reshape(C, -1), v4_.reshape(C, -1))         # 863 hours: 00:00 of D-36 .. 22:00 of D-1
    xh, xd, xw, q, _ = v3_regressors(RV, RQ)
    T = np.arange(7 * 24 + 23, 35 * 24 + 23)                            # 672 targets: 23:00 of D-29 .. 22:00 of D-1
    tab = {k: np.full(C, np.nan) for k in FIT_LABELS + ('ymin5', 'ymax5', 'ymean5', 'ymin6', 'ymax6', 'ymean6')}
    tab['rows5'] = np.zeros(C, np.int64); tab['rows6'] = np.zeros(C, np.int64)
    tab['reason5'] = np.array([''] * C, dtype='U12'); tab['reason6'] = np.array([''] * C, dtype='U12')
    tab['known_at'] = np.full(C, CT.day0_us(D) - HOUR, np.int64)
    if not pres.all():
        tab['reason5'][:] = 'NO_HISTORY'; tab['reason6'][:] = 'NO_HISTORY'
        return tab
    for c in range(C):                         # a loop over coins around one small least squares each
        y = RV[c, T]
        X5 = np.column_stack([np.ones(len(T)), xh[c, T], xd[c, T], xw[c, T]])
        X6 = np.column_stack([np.ones(len(T)), xh[c, T], q[c, T] * xh[c, T], xd[c, T], xw[c, T]])
        r5 = np.isfinite(y) & np.isfinite(X5).all(axis=1)
        r6 = np.isfinite(y) & np.isfinite(X6).all(axis=1)
        c5, _, why5 = v3_fit_status(X5, y, r5, 4)
        c6, _, why6 = v3_fit_status(X6, y, r6, 5)
        tab['rows5'][c] = r5.sum(); tab['rows6'][c] = r6.sum()
        tab['reason5'][c] = why5 or ''; tab['reason6'][c] = why6 or ''
        for k, v in zip(FIT_LABELS[:4], c5):
            tab[k][c] = v
        for k, v in zip(FIT_LABELS[4:], c6):
            tab[k][c] = v
        if r5.any():
            tab['ymin5'][c], tab['ymax5'][c], tab['ymean5'][c] = y[r5].min(), y[r5].max(), y[r5].mean()
        if r6.any():
            tab['ymin6'][c], tab['ymax6'][c], tab['ymean6'][c] = y[r6].min(), y[r6].max(), y[r6].mean()
    return tab


def v3(D, coins, inp, s03_D, s04_D):
    """s03_D, s04_D: D's S03, S04 outs (this run's V2) -> (names S05, S06, the fit table)"""
    tab = (inp.get('fit') or {}).get('VOLX') or fit(D, coins, inp)
    h3, k3, _, pres = _hist(inp, 'x1', 'VOLX', 'S03', 36)
    h4, k4, _, _ = _hist(inp, 'x1', 'VOLX', 'S04', 36)
    C = h3.shape[0]
    t3 = np.where(s03_D['empty'] == 0, s03_D['value'], np.nan)
    t4 = np.where(s04_D['empty'] == 0, s04_D['value'], np.nan)
    f3 = np.concatenate([h3.reshape(C, -1), t3], axis=1)
    f4 = np.concatenate([h4.reshape(C, -1), t4], axis=1)
    ka = np.maximum(np.concatenate([k3.reshape(C, -1), s03_D['known_at']], axis=1),
                    np.concatenate([k4.reshape(C, -1), s04_D['known_at']], axis=1)).astype(np.float64)
    RV, RQ = v3_hourly(f3, f4)                                            # 887 hours: 00:00 of D-36 .. 22:00 of D
    RV = np.concatenate([RV, np.full((C, 1), np.nan)], axis=1)
    RQ = np.concatenate([RQ, np.full((C, 1), np.nan)], axis=1)
    xh, xd, xw, q, _ = v3_regressors(RV, RQ)
    H0 = 36 * 24 + np.arange(24)                                          # the clock hours of D
    nh = RV.shape[1]
    kah = np.full((C, nh), -1.0)
    kah[:, :nh - 1] = ka[:, 5:5 + 60 * (nh - 1)].reshape(C, nh - 1, 60)[:, :, ::5].max(axis=2)
    krd = np.full((C, nh), -1.0)
    krd[:, 1:] = np.nan_to_num(_roll_max(kah, 168), nan=-1.0)[:, :-1]
    known_h = np.maximum(krd[:, H0], np.asarray(tab['known_at'], np.float64)[:, None]).astype(np.int64)
    nr = bool(inp.get('no_roster'))
    names = {}
    hour_of = np.arange(1440) // 60
    x_h, x_d, x_w, qq = xh[:, H0], xd[:, H0], xw[:, H0], q[:, H0]
    for s, lab, why_key, sfx in (('S05', FIT_LABELS[:4], 'reason5', '5'), ('S06', FIT_LABELS[4:], 'reason6', '6')):
        cf = [np.asarray(tab[k], np.float64)[:, None] for k in lab]
        if s == 'S05':
            raw = cf[0] + cf[1] * x_h + cf[2] * x_d + cf[3] * x_w
            nrv = ~np.isfinite(x_h)
        else:
            raw = cf[0] + (cf[1] + cf[2] * qq) * x_h + cf[3] * x_d + cf[4] * x_w
            nrv = ~np.isfinite(x_h) | ~np.isfinite(qq)
        with np.errstate(invalid='ignore'):
            val, ins = v3_filter(raw, np.asarray(tab['ymin' + sfx])[:, None], np.asarray(tab['ymax' + sfx])[:, None],
                                 np.asarray(tab['ymean' + sfx])[:, None])
        why = np.asarray(tab[why_key]).astype(str)
        every = np.ones((1, 24), bool)
        code = np.zeros((C, 24), np.int8)
        code = _first(code, np.full((C, 24), nr), _code(s, 'NO_ROSTER'))
        code = _first(code, np.full((C, 24), not pres.all()) | ((why == 'NO_HISTORY')[:, None] & every), _code(s, 'NO_HISTORY'))
        code = _first(code, (why == 'FEW_ROWS')[:, None] & every, _code(s, 'FEW_ROWS'))
        code = _first(code, (why == 'SINGULAR')[:, None] & every, _code(s, 'SINGULAR'))
        code = _first(code, nrv, _code(s, 'NO_RV'))
        code = _first(code, ~(np.isfinite(x_d) & np.isfinite(x_w)), _code(s, 'FEW_HOURS'))
        fl = np.where(ins, _bit(s, 'INSANE'), np.uint16(0))
        names[s] = _out(D, val[:, hour_of], code[:, hour_of], known_h[:, hour_of], flags=fl[:, hour_of])
    return names, tab


# ================================================================ V2 (S03, S04), V10 (S14, S15): the 15 s grid of the book_ticker mid
STEP_S = 15                     # the sampling step (V2: 15 s, not C4's 1 s)
V2_W_S = 300                    # V2's window: the samples u, u - 15 s, ..., u - 300 s
V10_W_S = 3600                  # V10's window: u, ..., u - 3,600 s
KNOWN_US = 30 * US              # CARD_C4_V3 rule 3: known when the sample less the row's stamp is 30 s or less
ST_KNOWN, ST_HOLE, ST_NOFILE = 0, 1, 2
_STATUS = {'OK': 0, 'EMPTY': 1, 'NO_FILE': 2}


def _bt_rows(pk):
    """the reader's pack -> (t, arr, mid float (the double nearest the exact (bid + ask) / 2), good, bad); rows with no stamp (t or arr
    -1, the reader's why 2) are passed over by the kernel (no_stamp='drop', ruling R1, the C4 family: never in force, no flag)"""
    t = np.asarray(pk['t'], np.int64); a = np.asarray(pk['arr'], np.int64)
    pp = int(pk['meta']['pp'])
    mid = (np.asarray(pk['bid_px'], np.int64) + np.asarray(pk['ask_px'], np.int64)).astype(np.float64) / (2.0 * 10.0 ** pp)
    bad = np.asarray(pk['bad'], bool)
    return t, a, mid, ~bad, bad


def _status(pk):
    if pk is None:
        return 'NO_FILE'
    return (pk.get('meta') or {}).get('status', 'OK')


def bt_carry(coins, tail_mid, tail_status, tail_ka, rows_coin, rows_t, rows_arr, rows_mid, status, bad_coin=None, bad_t=None, bad_arr=None):
    """the book_ticker part of the CARRY (numbers and str only): per coin of D's roster its file status, the tail of 15 s samples
    23:00:00 .. 23:59:45 (mid, status 0 known 1 hole 2 no file, known_at), the good rows that stand at or after 24:00 (the row in force at
    24:00 and the rows not in force by then, max(t, arr) > 24:00), and the bad rows stamped from 23:00 (BAD_ROW for D+1's windows)"""
    z = np.zeros(0, np.int64)
    return dict(bt_coins=np.asarray(list(coins), dtype='U32'), bt_status=np.asarray([_STATUS[s] if isinstance(s, str) else int(s) for s in status], np.int8),
                bt_tail_mid=np.asarray(tail_mid, np.float64), bt_tail_status=np.asarray(tail_status, np.int8),
                bt_tail_ka=np.asarray(tail_ka, np.int64), bt_row_coin=np.asarray(rows_coin, np.int64), bt_row_t=np.asarray(rows_t, np.int64),
                bt_row_arr=np.asarray(rows_arr, np.int64), bt_row_mid=np.asarray(rows_mid, np.float64),
                bt_bad_coin=z if bad_coin is None else np.asarray(bad_coin, np.int64), bt_bad_t=z if bad_t is None else np.asarray(bad_t, np.int64),
                bt_bad_arr=z if bad_arr is None else np.asarray(bad_arr, np.int64))


def in_force_rows(t, a, good, u):
    """the row in force at each u by CARD_C4_V3 rule 1 (the last GOOD row in file order with max(t, arr) <= u; rows with no stamp passed
    over, R1 'drop') -> (row index or -1, has). Fast path (card-local, brute twin twin_v2v10 and test IFR): when the good rows' max(t, arr)
    never decreases in file order (files are cut and written by arrival), that row is one searchsorted; otherwise addon_grid_v3.in_force"""
    m = (t != -1) & (a != -1) & good
    u = np.asarray(u, np.int64)
    if not m.any():
        return np.full(len(u), -1, np.int64), np.zeros(len(u), bool)
    if m.all():                                    # every row good and stamped (most coin-days): no index copies
        g = None
        e = np.maximum(t, a)
    else:
        g = np.flatnonzero(m)
        e = np.maximum(t[g], a[g])
    if bool((e[1:] >= e[:-1]).all()):
        j = np.searchsorted(e, u, side='right') - 1
        has = j >= 0
        jj = np.maximum(j, 0)
        return np.where(has, jj if g is None else g[jj], -1), has
    r = G.in_force(t, a, np.arange(len(t), dtype=np.float64), good, u, KNOWN_US, bad=~good, no_stamp='drop')
    return np.where(r['has'], r['row'], -1), r['has']


def v2v10_phase_a(D, coins, inp):
    """D's rows only (phase A, days in parallel, the only step that reads the pack): per coin the row of D's file in force at the samples
    00:00:15 .. 24:00:00, and the few raw rows phase B needs (EDGE1's MX6 ruling 20:51:52Z: phase B has no packs): the rows stamped and
    received by 00:00:00.000000 (the 00:00 sample), the good row in force at 24:00 and the good rows not in force by then (the CARRY),
    the bad rows (BAD_ROW). A flat dict of numpy arrays ('bt_' keys; check_carry's rules)"""
    d0 = CT.day0_us(D)
    ns = 86400 // STEP_S
    tau = d0 + np.arange(1, ns + 1, dtype=np.int64) * STEP_S * US
    C = len(coins)
    packs = (inp.get('packs') or {}).get('book_ticker') or {}
    part = dict(bt_status=np.full(C, ST_NOFILE, np.int8), bt_has=np.zeros((C, ns), bool), bt_fresh=np.zeros((C, ns), bool),
                bt_mid=np.full((C, ns), np.nan), bt_ka=np.full((C, ns), -1, np.int64))
    for c, coin in enumerate(coins):              # a loop over coins around one in_force each (an event kernel)
        pk = packs.get(coin)
        st = _status(pk)
        part['bt_status'][c] = _STATUS.get(st, ST_NOFILE)
        if st not in ('OK', 'EMPTY'):
            continue
        t = np.asarray(pk['t'], np.int64); a = np.asarray(pk['arr'], np.int64)
        bad = np.asarray(pk['bad'], bool); good = ~bad
        if len(t) == 0:                                               # a header-only file: there, no rows
            continue
        sc = 2.0 * 10.0 ** int(pk['meta']['pp'])
        bp = np.asarray(pk['bid_px'], np.int64); ap = np.asarray(pk['ask_px'], np.int64)
        row, has = in_force_rows(t, a, good, tau)
        rr = np.maximum(row, 0)
        midr = (bp[rr] + ap[rr]).astype(np.float64) / sc                # the double nearest the exact (bid + ask) / 2, rows used only
        part['bt_has'][c] = has
        part['bt_fresh'][c] = has & (tau - t[rr] <= KNOWN_US)
        part['bt_mid'][c] = np.where(has, midr, np.nan); part['bt_ka'][c] = np.where(has, a[rr], -1)
        # the few raw rows phase B needs, by index (memory: no full-length float or int64 temporaries beyond in_force_rows')
        late = np.flatnonzero(good & (t > d0 + DAY) | good & (a > d0 + DAY))
        late = late[(t[late] != -1) & (a[late] != -1)]                 # good rows not in force by 24:00 (they stand in D+1)
        kidx = np.union1d(late, [int(row[-1])] if has[-1] else [])     # and the good row in force at 24:00, in file order
        kidx = kidx.astype(np.int64)
        z0 = np.flatnonzero((a <= d0) & (t <= d0))
        z0 = z0[(t[z0] != -1) & (a[z0] != -1)]                         # rows stamped and received by 00:00:00.000000 of D
        bi = np.flatnonzero(bad)
        bi = bi[(t[bi] != -1) & (a[bi] != -1)]
        mk = lambda ix: (bp[ix] + ap[ix]).astype(np.float64) / sc      # noqa: E731
        keep, at0, bm = kidx, z0, bi
        mid_keep, mid_at0 = mk(kidx), mk(z0)
        for k_, v in (('rows_t', t[keep]), ('rows_arr', a[keep]), ('rows_mid', mid_keep), ('bad_t', t[bm]), ('bad_arr', a[bm]),
                      ('at0_t', t[at0]), ('at0_arr', a[at0]), ('at0_mid', mid_at0), ('at0_good', good[at0]), ('at0_bad', bad[at0])):
            part['coin.%s.bt_%s' % (coin, k_)] = v                    # the coin's own rows (contract ed7: joined by key name)
    return part


_BT_EMPTY = dict(rows_t=np.int64, rows_arr=np.int64, rows_mid=np.float64, bad_t=np.int64, bad_arr=np.int64, at0_t=np.int64,
                 at0_arr=np.int64, at0_mid=np.float64, at0_good=bool, at0_bad=bool)


def _bt_coin(part, coin, k):
    v = part.get('coin.%s.bt_%s' % (coin, k))
    return np.zeros(0, _BT_EMPTY[k]) if v is None else np.asarray(v)


def v2v10_windows(S_mid, S_st, S_ka, d0, step_s=None):
    """the samples of one coin set [C, 240 + 1 + 5,760] (index 240 = 00:00:00 of D, 4 per minute) -> the window sums at the 1,440 minute
    ends: V2 (20 returns), V10 (240 returns, 239 adjacent products), the known and no-file counts, the latest known_at"""
    step_s = STEP_S if step_s is None else step_s
    per_min = 60 // step_s
    n2 = V2_W_S // step_s
    n10 = V10_W_S // step_s
    with np.errstate(all='ignore'):
        r = np.full(S_mid.shape, np.nan)
        r[:, 1:] = np.log(S_mid[:, 1:] / S_mid[:, :-1])
    r[~np.isfinite(r)] = np.nan
    pr = np.full(S_mid.shape, np.nan)
    pr[:, 1:] = np.abs(r[:, 1:]) * np.abs(r[:, :-1])
    head = V10_W_S // step_s
    I = head + per_min * np.arange(1440)
    known = (S_st == ST_KNOWN).astype(np.float64)
    nof = (S_st == ST_NOFILE).astype(np.float64)
    out = {}
    s2, _ = _roll_sum(r ** 2, n2)
    s4, _ = _roll_sum(r ** 4, n2)
    k2, _ = _roll_sum(known, n2 + 1)
    f2, _ = _roll_sum(nof, n2 + 1)
    out['S03'], out['S04'], out['known2'], out['nof2'] = s2[:, I], s4[:, I], k2[:, I], f2[:, I]
    rv, _ = _roll_sum(r ** 2, n10)
    bp, _ = _roll_sum(pr, n10 - 1)
    k10, _ = _roll_sum(known, n10 + 1)
    f10, _ = _roll_sum(nof, n10 + 1)
    out['RV'], out['BV'], out['known10'], out['nof10'] = rv[:, I], (math.pi / 2.0) * bp[:, I], k10[:, I], f10[:, I]
    kaf = np.where(S_st == ST_KNOWN, S_ka, -1).astype(np.float64)
    out['ka2'] = np.nan_to_num(_roll_max(kaf, n2 + 1), nan=-1.0)[:, I].astype(np.int64)
    out['ka10'] = np.nan_to_num(_roll_max(kaf, n10 + 1), nan=-1.0)[:, I].astype(np.int64)
    out['n2'], out['n10'] = n2, n10
    return out


def _bad_flags(bt, ba, d0, W_us):
    """minute ends j of D where a bad row is stamped in [u - W, u] and received by u (CARD_C4_V3 rule 12), by intervals of minute ends"""
    diff = np.zeros(1441, np.int64)
    if len(bt):
        lo = -(-(np.maximum(bt, ba) - d0) // MIN)                   # the first minute end at or after max(t, arr)
        hi = (bt + W_us - d0) // MIN                                  # the last minute end with t >= u - W
        lo = np.maximum(lo, 0); hi = np.minimum(hi, 1439)
        k = lo <= hi
        np.add.at(diff, lo[k], 1); np.add.at(diff, hi[k] + 1, -1)
    return np.cumsum(diff[:1440]) > 0


def _bt_build(D, coins, part, carry_in, inp):
    """the samples [C, 240 + 1 + 5,760] (D-1's tail from the CARRY, the 00:00:00 sample from the CARRY's rows and D's rows stamped and
    received by then (V2 E10, V10 E6), D's samples, those before D's first row in force from the CARRY's rows), the BAD_ROW minute ends,
    the CARRY part for D+1"""
    d0 = CT.day0_us(D)
    ns = 86400 // STEP_S
    head = V10_W_S // STEP_S
    tau = d0 + np.arange(1, ns + 1, dtype=np.int64) * STEP_S * US
    C = len(coins)
    cc = carry_in or {}
    ccoins = [str(x) for x in cc.get('bt_coins', [])]
    S_mid = np.full((C, head + 1 + ns), np.nan); S_st = np.full((C, head + 1 + ns), ST_NOFILE, np.int8)
    S_ka = np.full((C, head + 1 + ns), -1, np.int64)
    out_rows = ([], [], [], []); out_bad = ([], [], [])
    flags2 = np.zeros((C, 1440), bool); flags10 = np.zeros((C, 1440), bool)
    for c, coin in enumerate(coins):              # a loop over coins around the CARRY's few rows and one in_force each
        k = ccoins.index(coin) if coin in ccoins else None
        prev_ok = k is not None and int(cc['bt_status'][k]) != ST_NOFILE
        if k is not None:
            sel = np.asarray(cc['bt_row_coin']) == k
            ct, ca, cm = np.asarray(cc['bt_row_t'])[sel], np.asarray(cc['bt_row_arr'])[sel], np.asarray(cc['bt_row_mid'])[sel]
            bsel = np.asarray(cc['bt_bad_coin']) == k
            cbt, cba = np.asarray(cc['bt_bad_t'])[bsel], np.asarray(cc['bt_bad_arr'])[bsel]
            S_mid[c, :head] = cc['bt_tail_mid'][k]; S_st[c, :head] = cc['bt_tail_status'][k]; S_ka[c, :head] = cc['bt_tail_ka'][k]
        else:
            ct = ca = np.zeros(0, np.int64); cm = np.zeros(0); cbt = cba = np.zeros(0, np.int64)
        st_d = int(part['bt_status'][c])
        dbt, dba = _bt_coin(part, coin, 'bad_t'), _bt_coin(part, coin, 'bad_arr')
        if st_d != ST_NOFILE:
            has = part['bt_has'][c]
            mid = part['bt_mid'][c].copy(); ka = part['bt_ka'][c].copy()
            st = np.where(part['bt_fresh'][c], ST_KNOWN, ST_HOLE).astype(np.int8)
            pre = ~has
            if pre.any():
                if prev_ok:
                    r = G.in_force(ct, ca, cm, np.ones(len(ct), bool), tau[pre], KNOWN_US, no_stamp='drop')
                    mid[pre] = r['value']; ka[pre] = r['known_at']
                    st[pre] = np.where(r['fresh_stamp'], ST_KNOWN, ST_HOLE)
                else:
                    mid[pre] = np.nan; ka[pre] = -1; st[pre] = ST_NOFILE
            mid = np.where(st == ST_KNOWN, mid, np.nan)
            g0 = lambda k: _bt_coin(part, coin, k)      # noqa: E731
            r0 = G.in_force(np.concatenate([ct, g0('at0_t')]), np.concatenate([ca, g0('at0_arr')]),
                            np.concatenate([cm, g0('at0_mid')]), np.concatenate([np.ones(len(ct), bool), g0('at0_good')]),
                            np.array([d0]), KNOWN_US, bad=np.concatenate([np.zeros(len(ct), bool), g0('at0_bad')]), no_stamp='drop')
            d_at0 = bool(r0['has'][0]) and int(r0['row'][0]) >= len(ct)
            if prev_ok or d_at0:
                st0 = ST_KNOWN if r0['fresh_stamp'][0] else ST_HOLE
            else:
                st0 = ST_NOFILE
            S_mid[c, head] = r0['value'][0] if st0 == ST_KNOWN else np.nan
            S_st[c, head] = st0; S_ka[c, head] = r0['known_at'][0] if st0 == ST_KNOWN else -1
            S_mid[c, head + 1:] = mid; S_st[c, head + 1:] = st; S_ka[c, head + 1:] = ka
            # the CARRY for D+1: the good row in force at 24:00 and the good rows standing after 24:00
            rt, ra, rm = _bt_coin(part, coin, 'rows_t'), _bt_coin(part, coin, 'rows_arr'), _bt_coin(part, coin, 'rows_mid')
            if prev_ok and len(ct):                                    # the CARRY's rows that still stand, in their file order, first
                stay = np.maximum(ct, ca) > d0 + DAY
                if not has[-1]:
                    r24 = G.in_force(ct, ca, cm, np.ones(len(ct), bool), np.array([d0 + DAY]), KNOWN_US, no_stamp='drop')
                    if r24['has'][0]:
                        stay[int(r24['row'][0])] = True
                rt, ra, rm = np.r_[ct[stay], rt], np.r_[ca[stay], ra], np.r_[cm[stay], rm]
            for L_, v in zip(out_rows, (np.full(len(rt), c), rt, ra, rm)):
                L_.append(v)
            late_bad = dbt >= d0 + DAY - HOUR
            for L_, v in zip(out_bad, (np.full(int(late_bad.sum()), c), dbt[late_bad], dba[late_bad])):
                L_.append(v)
        bt_all = np.r_[cbt, dbt]; ba_all = np.r_[cba, dba]
        flags2[c] = _bad_flags(bt_all, ba_all, d0, V2_W_S * US)
        flags10[c] = _bad_flags(bt_all, ba_all, d0, V10_W_S * US)
    tail_mid = S_mid[:, -head - 1:-1]; tail_st = S_st[:, -head - 1:-1]; tail_ka = S_ka[:, -head - 1:-1]
    cat = lambda L_, dt: np.concatenate(L_).astype(dt) if L_ else np.zeros(0, dt)     # noqa: E731
    carry = bt_carry(coins, tail_mid, tail_st, tail_ka, cat(out_rows[0], np.int64), cat(out_rows[1], np.int64), cat(out_rows[2], np.int64),
                     cat(out_rows[3], np.float64), [int(x) for x in part['bt_status']], cat(out_bad[0], np.int64), cat(out_bad[1], np.int64),
                     cat(out_bad[2], np.int64))
    return S_mid, S_st, S_ka, flags2, flags10, carry


def v2v10_phase_b(D, coins, part, carry_in, inp, debug=False):
    """V2 and V10 at the 1,440 minute ends from the samples of _bt_build -> (S03, S04, S14, S15, the CARRY part[, the window sums])"""
    d0 = CT.day0_us(D)
    C = len(coins)
    S_mid, S_st, S_ka, flags2, flags10, carry = _bt_build(D, coins, part, carry_in, inp)
    w = v2v10_windows(S_mid, S_st, S_ka, d0)
    nr = bool(inp.get('no_roster'))
    raw = _raw_diff(D, coins, S_mid, S_st, inp)[0]
    names = {}
    for s, val, kn, nf, n_, kat, fl in (('S03', w['S03'], w['known2'], w['nof2'], w['n2'], w['ka2'], flags2),
                                       ('S04', w['S04'], w['known2'], w['nof2'], w['n2'], w['ka2'], flags2),
                                       ('S14', w['BV'], w['known10'], w['nof10'], w['n10'], w['ka10'], flags10),
                                       ('S15', None, w['known10'], w['nof10'], w['n10'], w['ka10'], flags10)):
        code = np.zeros((C, 1440), np.int8)
        code = _first(code, np.full((C, 1440), nr), _code(s, 'NO_ROSTER'))
        code = _first(code, nf > 0, _code(s, 'NO_FILE'))
        code = _first(code, kn < n_ + 1, _code(s, 'TOP_HOLE'))
        if s == 'S15':
            rv, bv = w['RV'], w['BV']
            with np.errstate(all='ignore'):
                val = np.maximum(0.0, (rv - bv) / rv)
            code = _first(code, ~(rv > 0), _code(s, 'NO_MOVE'))
        f = np.where(fl, _bit(s, 'BAD_ROW'), np.uint16(0)) | np.where(raw[:, None], _bit(s, 'RAW_DIFFERS'), np.uint16(0))
        stale = (code == _code(s, 'TOP_HOLE')).astype(np.int8)
        names[s] = _out(D, val, code, kat, stale=stale, flags=f, stale_empty=True)
    if debug:
        return names, carry, w
    return names, carry


def _raw_diff(D, coins, S_mid, S_st, inp):
    """PRODUCER_VOLX raw_check: the reader's mid at every minute end (the same rule as C13 S05: CARD_C13_V4 rules 9 to 12) against B's C13
    S05 of D: equal exactly where both are valued, empty together -> (a coin-day with any difference [C] (RAW_DIFFERS on S03, S04, S14,
    S15), the differing rows [coin, minute end, reader mid, B mid]); no C13 S05 given (unit tests): no check"""
    C = len(coins)
    if ((inp.get('year') or {}).get('C13') or {}).get('S05') is None:
        return np.zeros(C, bool), []
    bv, _ = _today(inp, 'C13', 'S05')
    j = V10_W_S // STEP_S + (60 // STEP_S) * np.arange(1440)
    mine = np.where(S_st[:, j] == ST_KNOWN, S_mid[:, j], np.nan)
    diff = (np.isfinite(mine) & np.isfinite(bv) & (mine != bv)) | (np.isfinite(mine) != np.isfinite(bv))
    rows = []
    for c, k in zip(*np.nonzero(diff)):
        rows.append([coins[c], '%02d:%02d' % (k // 60, k % 60), '' if not np.isfinite(mine[c, k]) else repr(float(mine[c, k])),
                     '' if not np.isfinite(bv[c, k]) else repr(float(bv[c, k]))])
    return diff.any(axis=1), rows


def raw_checks(D, coins, partials, carry_in, inp):
    """the contract's raw check (edition 5): RAWCHECK_X1_<D>_VOLX.tsv rows; refuse False (the threshold that refuses the seal is
    EDGE1's, PRODUCER_VOLX raw_check)"""
    S_mid, S_st, _, _, _, _ = _bt_build(D, list(coins), partials, carry_in, inp)
    _, rows = _raw_diff(D, list(coins), S_mid, S_st, inp)
    return dict(header=['coin', 'minute_end', 'reader_mid', 'b_c13_s05'], rows=rows, refuse=False)


def _v2_v10(D, coins, partials, carry_in, inp):
    return v2v10_phase_b(D, coins, partials, carry_in, inp)


# ================================================================ the contract's two phases
FIELDS = ('value', 'empty', 'stale', 'known_at', 'flags')
PHASE_A_NAMES = ('S02', 'S11', 'S12', 'S13', 'S16', 'S17', 'S19', 'S20', 'S21')   # coin-scope names, final in phase A (axis 0 = coins)
PHASE_B_YEAR = ('S01', 'S10', 'S18')       # coin+market, only:BTC, market: made in phase B from the year grids (EDGE1 21:26:15Z, chunks)


def phase_a(D, coins, inp):
    """phase A (a day worker with the packs, per CHUNK of coins: NEEDS chunk True, contract ed7; days in parallel): the coin-scope B-only
    names final (V1's S02, V7 to V9, V11, V12's S19 to S21), V2's and V10's samples and raw rows per coin, D's DVOL candles (V4).
    A FLAT dict of numpy arrays joined by key name: 'n_<Snn>_<field>' [chunk coins x 1,440] along axis 0, 'bt_*' [chunk coins x ...],
    'coin.<COIN>.bt_*' the coin's own rows, 'coin.BTC.dv_*' D's DVOL candles (BTC's pack: only BTC's chunk)"""
    coins = list(coins)
    names, tab = v1(D, coins, inp, which=('S02',))
    names.update(v789(D, coins, inp))
    hv, hk, _, _ = _hist(inp, 'year_hist', 'C13', 'S05', 1)
    tv, tk = _today(inp, 'C13', 'S05')
    s16, s17 = v11(D, np.concatenate([hv[:, 0], tv], axis=1), np.concatenate([hk[:, 0], tk], axis=1), tab['s02'], tab['nohist'],
                   no_roster=bool(inp.get('no_roster')))
    names['S16'], names['S17'] = s16, s17
    names.update(v12(D, coins, inp, which=('S19', 'S20', 'S21')))
    part = {'n_%s_%s' % (s, f): names[s][f] for s in PHASE_A_NAMES for f in FIELDS}
    part.update(v2v10_phase_a(D, coins, inp))
    if BTC in coins:       # the DVOL pack is BTC's: only the chunk holding BTC has it, so its keys are BTC's own (EDGE1 22:57:28Z, J16293)
        pack = ((inp.get('packs') or {}).get('deribit_dvol') or {}).get(BTC)
        ts, cl, bd = _candles(pack)
        part.update({'coin.%s.dv_ts' % BTC: ts, 'coin.%s.dv_close' % BTC: cl, 'coin.%s.dv_bad' % BTC: bd,
                     'coin.%s.dv_status' % BTC: np.array([_status(pack)], dtype='U16')})
    return part


def _dv_pack(partials):
    """D's DVOL candles from the partials: BTC's own keys, else the earlier 'all.dv_*' keys (parts in flight); none: no file"""
    for pre in ('coin.%s.dv_' % BTC, 'all.dv_'):
        if pre + 'ts' in partials:
            return dict(ts=partials[pre + 'ts'], close=partials[pre + 'close'], bad=partials[pre + 'bad'],
                        meta=dict(status=str(partials[pre + 'status'][0])))
    return None


def phase_b(D, coins, partials, carry_in, inp):
    """phase B (the ordered pass over the joined chunks, NO packs in inp): S01, S10, S18 from the year grids, V2's and V10's windows
    across 00:00 from the CARRY, V4 from the CARRY's candles and D's (from partials), V5 from the CARRY's tail, V6's S09, V3 on D's S03,
    S04 -> (names, carry_out)"""
    coins = list(coins)
    names = {s: {f: partials['n_%s_%s' % (s, f)] for f in FIELDS} for s in PHASE_A_NAMES}
    n1, _ = v1(D, coins, inp, which=('S01',))
    names['S01'] = n1['S01']
    names['S10'], _ = v6_s10(D, inp)
    names.update(v12(D, coins, inp, which=('S18',)))
    v2n, v2carry = _v2_v10(D, coins, partials, carry_in, inp)
    names.update(v2n)
    pack = _dv_pack(partials)
    prev = None
    if carry_in is not None and 'dvol_ts' in carry_in:
        prev = dict(ts=carry_in['dvol_ts'], close=carry_in['dvol_close'], bad=carry_in['dvol_bad'])
    o7, used = v4(D, pack, prev)
    names['S07'] = o7
    o8, tail = v5(D, o7, used, None if carry_in is None else carry_in.get('v5_tail'), pack)
    names['S08'] = o8
    names['S09'] = v6_s09(o7, names['S10'])
    s3, _ = v3(D, coins, inp, names['S03'], names['S04'])
    names.update(s3)
    dts, dcl, dbd = _candles(pack)
    carry_out = dict(dvol_ts=dts, dvol_close=dcl, dvol_bad=dbd, v5_tail=tail)
    carry_out.update(v2carry)
    return names, carry_out
