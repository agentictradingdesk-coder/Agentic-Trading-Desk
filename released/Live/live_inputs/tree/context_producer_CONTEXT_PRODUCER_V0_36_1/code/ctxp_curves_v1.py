# why: team/RESEARCH/plans/V12_CURVES_RESULT_20261101.md; team/RESEARCH/CTXPROD/HANDOVER_V12_FROM_STRATEGY_20261101.md
"""ctxp_curves_v1.py (CTXPROD, 1 Nov 2026): STRATEGY's V1.2 at every minute, the 19 signed parts: 9 over-time changes and 10 rolling cuts. Numbers and rolling cuts only; the fixed lines, buckets and labels stay in the classifier.
Formulas: market_curve_v1 6760dd9193359749, market_rolling_v1 c9500ca0ae4cd2fe, market_range15_v1 5636cc3a197057c7. Their early twins are a control of their test and are not built.
CHANGE  D(t) = R(t) - R(t - lag), exact lookup, never a neighbour; empty if either R is empty or its n is under 20.
ROLLING every value on the UTC 15 minute marks u in [t - L, t - W], L 30 days, W at least 15 min; at least 12 disjoint W periods; V1's order statistic. Reason words WARMUP, THIN, COLLAPSED, NOVALUE. At a minute off the 15 minute grid the same marks are read: the grid is UTC's, not the minute's."""
import bisect
import numpy as np

M = 1440
DAYS = 32
FLOOR, L, MIN_N = 12, 30 * 86400, 20
# name: (figure, lag minutes)
CURVES = {'move': ('move24', 1440), 'btc': ('btc24', 1440), 'up': ('up1h', 60), 'down': ('down1h', 60), 'vol': ('range15', 15), 'spread': ('wider5', 15), 'depth': ('depth5', 15), 'forced_s': ('hit_s5', 15), 'fund': ('fund0', 1440)}
# name: (figure, W in minutes, decimals)
ROLLS = {'move_4h': ('move4h', 240, 6), 'move_24h': ('move24', 1440, 6), 'btc_24h': ('btc24', 1440, 6), 'oi_4h': ('oi4h', 240, 6), 'oi_24h': ('oi24', 1440, 6), 'vol_15m': ('range15', 15, 6), 'vol_24h': ('volr24', 1440, 6), 'depth_1h': ('depth1h', 60, 6), 'depth_24h': ('depth24', 1440, 6), 'fund_now': ('fund0', 0, 10)}
ROLL_FIELDS = (('value', 'float'), ('n_ref', 'whole'), ('first_u', 'whole'), ('last_u', 'whole'), ('p10', 'float'), ('p90', 'float'), ('position', 'float'), ('reason', 'word'))
FIGURES = {'move24': ('mr_move_trim3_mean', 'mr_move_n'), 'btc24': (None, None), 'up1h': (('mr_hour_n_up', 'mr_hour_n'), 'mr_hour_n'), 'down1h': (('mr_hour_n_down', 'mr_hour_n'), 'mr_hour_n'), 'range15': ('mr_range_trim3_mean', 'mr_range_n'), 'wider5': (('mr_spread_n_wider', 'mr_spread_n'), 'mr_spread_n'), 'depth5': ('mr_depth_trim3_mean', 'mr_depth_n'), 'hit_s5': (('mr_forced_s_n_hit', 'mr_forced_s_n_eligible'), 'mr_forced_s_n_eligible'), 'fund0': ('mr_fund_trim3_mean', 'mr_fund_n'), 'oi24': ('mr_oi_trim3_mean', 'mr_oi_n'),
           'move4h': ('w_move_4h_trim3_mean', 'w_move_4h_n'), 'oi4h': ('w_oi_4h_trim3_mean', 'w_oi_4h_n'), 'volr24': ('w_vol_24h_trim3_mean', 'w_vol_24h_n'), 'depth1h': ('w_depth_1h_trim3_mean', 'w_depth_1h_n'), 'depth24': ('w_depth_24h_trim3_mean', 'w_depth_24h_n')}


def registry_rows():
    rows = []
    for c in CURVES:
        rows += [('c_%s_d' % c, 'X1.CTXE', 'float', ('v12', 'curve', c, 'd')), ('c_%s_prev' % c, 'X1.CTXE', 'float', ('v12', 'curve', c, 'm_prev'))]
        if c != 'btc':
            rows.append(('c_%s_n_prev' % c, 'X1.CTXE', 'whole', ('v12', 'curve', c, 'n_prev')))
    for p in ROLLS:
        rows += [('r_%s_%s' % (p, f), 'X1.CTXF', k, ('v12', 'roll', p, f)) for f, k in ROLL_FIELDS]
    return rows


def figure(name, get, mids_btc):
    """(values (1440,), n (1440,) or None): one figure of one day, from the day's own readings"""
    if name == 'btc24':
        return np.where(np.isfinite(mids_btc), np.round(mids_btc, 6), np.nan), None
    a, n = FIGURES[name]; nn = get(n)
    if isinstance(a, tuple):
        x, b = get(a[0]), get(a[1])
        with np.errstate(invalid='ignore', divide='ignore'):
            return np.where(b > 0, 100.0 * x / np.where(b > 0, b, 1.0), np.nan), nn
    return get(a), nn


def change(now, n_now, prev_line, n_prev_line, lag, minutes=None):
    """(D, R at the lag, n at the lag) for the 1,440 minutes of the day, or the minutes named, now and n_now then that long; the lines hold the day before and the day, in that order"""
    j = M + (np.arange(M) if minutes is None else np.asarray(minutes, int)) - lag; p = prev_line[j]; q = None if n_prev_line is None else n_prev_line[j]
    known = np.isfinite(now) & np.isfinite(p)
    if q is not None:
        with np.errstate(invalid='ignore'):
            known &= (n_now >= MIN_N) & (q >= MIN_N)
    return np.where(known, now - p, np.nan), p, q


def decide(x, dec):
    return float('%.6f' % x) if dec == 6 else round(float(x), dec)


def clean(x, n, dec):
    """the figure at its own decimals; empty if under 20 coins"""
    v = np.full(len(x), np.nan)
    for i, y in enumerate(x):
        if y == y and (n is None or n[i] >= MIN_N):
            v[i] = decide(y, dec)
    return v


def enough(ts, w_s):
    """at least 12 disjoint periods among these clocks, back from the latest"""
    if not len(ts):
        return False
    c, last = 1, ts[-1]
    while c < FLOOR:
        i = np.searchsorted(ts, last - w_s, side='right')
        if i == 0:
            return False
        last = ts[i - 1]; c += 1
    return True


def order(r, p):
    return float(r[max((p * len(r) + 99) // 100, 1) - 1])


def rolling(values, day0, kt, kx, w_min, minutes=None):
    """the eight fields at the 1,440 minutes, or the minutes named, values then that long; kt, kx the known values at the marks, oldest first, all before the day's end; nothing at or after t - W is read"""
    ks = range(M) if minutes is None else minutes; N = len(ks); out = {f: np.full(N, np.nan) for f, _ in ROLL_FIELDS if f != 'reason'}; why = [''] * N; w = max(w_min * 60, 900); first = kt[0] if len(kt) else None; seen = None; r = None; ok = False
    for k, q_ in enumerate(ks):
        t = day0 + 60 * q_; v = values[k]
        if first is None or t - L < first:
            why[k] = 'WARMUP'; out['value'][k] = v; out['n_ref'][k] = 0
            continue
        a, b = np.searchsorted(kt, t - L, side='left'), np.searchsorted(kt, t - w, side='right')
        if (a, b) != seen:
            seen = (a, b); ok = enough(kt[a:b], w); r = np.sort(kx[a:b]) if ok else None
        out['value'][k] = v; out['n_ref'][k] = b - a
        if b > a:
            out['first_u'][k], out['last_u'][k] = kt[a], kt[b - 1]
        if not ok:
            why[k] = 'THIN'
            continue
        out['p10'][k], out['p90'][k] = order(r, 10), order(r, 90)
        if out['p10'][k] == out['p90'][k]:
            why[k] = 'COLLAPSED'
        elif v != v:
            why[k] = 'NOVALUE'
        else:
            out['position'][k] = 100.0 * float(np.searchsorted(r, v, side='left')) / (b - a)
    return out, why
