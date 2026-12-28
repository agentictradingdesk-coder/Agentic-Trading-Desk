# why: team/RESEARCH/plans/V11_MARKET_READINGS_RESULT_20261101.md; team/RESEARCH/CTXPROD/HANDOVER_V11_READINGS_FROM_STRATEGY_20261101.md
"""ctxp_windows_v1.py (CTXPROD, 1 Nov 2026): STRATEGY's V1.1 readings at every minute: the same market readings over more windows, only the windows ChatGPT signed. Numbers only: bands, C3 cuts and labels stay in the classifier.
Formulas: market_windows_v1 61c14d5dacc2bba0, market_windows2_v1 329acf3d4b19b9ab, market_windows3_v1 5d088cd909eb4ce9. Their early twins (*_e) are a noise control of their test, not a reading, and are not built.
A window signed for size alone or count alone keeps the whole line of numbers, as V1 does: the classifier gives a key only to signed parts; the other fields are its display."""
import numpy as np
import ctxp_market_v1 as MR

M = 1440
WORD = {15: '15m', 60: '1h', 240: '4h', 1440: '24h', 10080: '7d', 20160: '14d', 43200: '30d'}
MOVE_W, BTC_W, OI_W, FUND_W = (15, 240, 10080, 20160, 43200), (10080, 20160, 43200), (60, 240, 10080, 43200), (1440, 10080)
VOL_W, DEPTH_W, FORCED_W = (60, 240, 1440, 10080), (60, 1440), (60, 1440)
MIN_SHARE, MIN_USUAL, MIN_USUAL_7D, GRID = 0.9, 10, 27, 15
MIN_POS = {60: 50, 1440: 10}
FORCED_NUM = ('n_eligible', 'n_hit', 'hit', 'n_oi_w0')
SUMMARY = MR.SUM_INTS + MR.SUM_NUMS + MR.SUM_WORDS
USUAL_MIN = {60: 60 * np.arange(1, 168), 240: 240 * np.arange(1, 42), 1440: 1440 * np.arange(1, 30), 10080: 1440 * (7 + np.arange(30))}
HISTORY_DAYS = 39
FILES = ('LADDER', 'FORCED_W', 'FORCED_W_MAG', 'SLICE2', 'SLICE3', 'KEYS')


def label(reading, w, field):
    return 'w_%s_%s_%s' % (reading, WORD[w], field)


def _kind(c):
    return 'whole' if c in MR.SUM_INTS else 'word' if c in MR.SUM_WORDS else 'float'


def registry_rows():
    """(label, group, kind, (source, reading, w, column)): the order fixed once; four groups, because the metric register numbers a producer S01 to S99"""
    rows = []
    for w in MOVE_W:
        rows += [(label('move', w, c), 'X1.CTXA', _kind(c), ('LADDER', '', w, c)) for c in SUMMARY]
    rows += [('w_btc_%s' % WORD[w], 'X1.CTXA', 'float', ('LADDER', '', w, 'btc')) for w in BTC_W]
    for w in OI_W:
        rows += [(label('oi', w, c), 'X1.CTXB', _kind(c), ('SLICE2', 'oi', w, c)) for c in SUMMARY]
    for w in FUND_W:
        rows += [(label('fund', w, c), 'X1.CTXB', _kind(c), ('SLICE2', 'fund', w, c)) for c in SUMMARY]
    for w in VOL_W:
        rows += [(label('vol', w, c), 'X1.CTXC', _kind(c), ('SLICE3', 'range', w, c)) for c in SUMMARY]
        rows += [(label('vol', w, c), 'X1.CTXC', 'whole' if c != 'raw_trim' else 'float', ('SLICE3', 'range', w, c)) for c in ('n_cond', 'n_cond_elig', 'raw_trim')]
    for w in DEPTH_W:
        rows += [(label('depth', w, c), 'X1.CTXD', _kind(c), ('SLICE3', 'depth', w, c)) for c in SUMMARY]
        rows += [(label('depth', w, c), 'X1.CTXD', 'whole' if c != 'raw_trim' else 'float', ('SLICE3', 'depth', w, c)) for c in ('n_cond', 'n_cond_elig', 'raw_trim')]
    for s, side in (('forced_l', 'L'), ('forced_s', 'S')):
        for w in FORCED_W:
            rows += [(label(s, w, c), 'X1.CTXD', 'float' if c == 'hit' else 'whole', ('FORCED_W', side, w, c)) for c in FORCED_NUM]
            rows += [(label(s, w, c), 'X1.CTXD', 'float' if c in ('bp', 'magnitude', 'ref_median', 'zero_share') else 'whole', ('FORCED_W_MAG', side, w, c)) for c in MR.MAG_FIELDS]
    return rows


def known_mean(x, ends, w):
    """(coins, len(ends)): the mean of x over the w minutes ending at each column; empty under 90 pct known or before the start"""
    c = np.concatenate((np.zeros((x.shape[0], 1)), np.nancumsum(x, axis=1)), axis=1); k = np.concatenate((np.zeros((x.shape[0], 1), int), np.cumsum(np.isfinite(x), axis=1)), axis=1)
    return mean_of(c, k, ends, w)


def mean_of(c, k, ends, w):
    """known_mean from the running sum and count, a first column of zeros; held across calls by a one-minute run"""
    out = np.full((c.shape[0], len(ends)), np.nan); lo = ends + 1 - w; ok = lo >= 0
    n = k[:, ends[ok] + 1] - k[:, lo[ok]]
    with np.errstate(invalid='ignore', divide='ignore'):
        v = (c[:, ends[ok] + 1] - c[:, lo[ok]]) / n
    out[:, ok] = np.where(n >= MIN_SHARE * w, v, np.nan)
    return out


def sampled_median(x, ends, n, step):
    """(coins, len(ends)): the median of the n values read every step minutes ending at each column; empty under 90 pct known"""
    out = np.full((x.shape[0], len(ends)), np.nan); span = (n - 1) * step; ok = ends - span >= 0; e = ends[ok]
    if not len(e):
        return out
    idx = e[:, None] - step * np.arange(n)[::-1]
    for r in range(x.shape[0]):
        v = x[r][idx]; good = np.isfinite(v).sum(1) >= MIN_SHARE * n
        if good.any():
            s = np.sort(v[good], axis=1); c = np.isfinite(s).sum(1); i = np.arange(len(s)); g = np.flatnonzero(ok)[good]
            out[r, g] = (s[i, (c - 1) // 2] + s[i, c // 2]) / 2.0
    return out


def usual_table(series, j0, w, minutes=None):
    """for each coin and minute of the day, or the minutes named: the sorted earlier values of the same statistic, finite first, their count"""
    off = USUAL_MIN[w]; idx = (j0 + (np.arange(M) if minutes is None else np.asarray(minutes, int)))[:, None] - off; ok = idx >= 0; out = []
    for r in range(series.shape[0]):
        v = np.where(ok, series[r][np.where(ok, idx, 0)], np.nan); s = np.sort(v, axis=1); out.append((s, np.isfinite(s).sum(1)))
    return out


def ratios(stat_now, table, w, above, base7=None):
    """(ratio (coins, 1440), counted (coins, 1440) as 0/1 or -1 when out): the statistic against its own usual; W = 7 d counts against 1, others strictly past their own p90 or p10"""
    C, N = stat_now.shape; R = np.full((C, N), np.nan); K = np.full((C, N), -1, int); i = np.arange(N); p = 90 if above else 10
    for r in range(C):
        s, n = table[r]; need = MIN_USUAL_7D if w == 10080 else MIN_USUAL; g = n >= need
        den = np.full(N, np.nan); den[g] = (s[i[g], (n[g] - 1) // 2] + s[i[g], n[g] // 2]) / 2.0
        with np.errstate(invalid='ignore', divide='ignore'):
            good = g & (den > 0); x = stat_now[r]; have = good & np.isfinite(x); R[r, have] = x[have] / den[have]
        if w == 10080:
            K[r, have] = (R[r, have] > 1) if above else (R[r, have] < 1)
        else:
            q = s[i[have], np.maximum((p * n[have] + 99) // 100, 1) - 1]; sx = np.array([float('%.6f' % y) for y in x[have]])
            K[r, have] = (sx > q) if above else (sx < q)
    return R, K


def summarize(prefix, w, x, coins, places, out, words):
    N = x.shape[1]
    for c in MR.SUM_INTS + MR.SUM_NUMS:
        out[label(prefix, w, c)] = np.full(N, np.nan)
    for c in MR.SUM_WORDS:
        words[label(prefix, w, c)] = [''] * N
    for k in range(N):
        r = MR.summary(x[:, k], coins, places)
        for c in MR.SUM_INTS + MR.SUM_NUMS:
            out[label(prefix, w, c)][k] = r[c]
        for c in MR.SUM_WORDS:
            words[label(prefix, w, c)][k] = r[c]


def forced_day(X, one, MO, NC, w, j_all):
    """n_eligible, n_hit, hit, n_oi_w0, bp over the w minute ends ending at each minute of the day: V1's rules; numerator and base over their own coins"""
    N = len(j_all); ne, nh, hh, nc, bp = np.zeros(N), np.zeros(N), np.full(N, np.nan), np.zeros(N), np.full(N, np.nan)
    for k, j in enumerate(j_all):
        ne[k], nh[k], hh[k] = MR.hit_of(X[:, j - w + 1:j + 1]); w0 = j - w; nc[k] = NC[w0]; x = one[j - w + 1:j + 1]; g = np.isfinite(x); mo = MO[w0]
        if g.any() and ne[k] >= MIN_COINS_ and nc[k] >= MIN_COINS_ and np.isfinite(mo) and mo > 0:
            bp[k] = float(x[g].sum()) / mo * 1e4
    return ne, nh, hh, nc, bp


MIN_COINS_ = MR.MIN_COINS


def one_disjoint(bp, t, w_s, ts, vals, min_pos):
    """MR.magnitude's fields against the disjoint earlier windows only: ts in [t - 30 days, t - w] that sit a whole number of windows back"""
    k = (ts <= t - w_s) & (ts >= t - MR.DAYS30) & ((t - ts) % w_s == 0); tr = ts[k]; ref = vals[k]; f = np.isfinite(ref); r = ref[f]; rt = tr[f]; pos = r[r > 0]; n = len(r)
    out = {'bp': bp, 'n_ref': n, 'n_pos': len(pos), 'zero_share': float((r == 0).mean()) if n else np.nan, 'earliest': float(rt[0]) if n else np.nan, 'latest': float(rt[-1]) if n else np.nan, 'ref_median': np.nan, 'magnitude': np.nan, 'below': np.nan, 'equal': np.nan, 'above': np.nan}
    adm = n > 0 and t - rt[0] >= MR.DAYS14 and len(pos) >= min_pos
    if adm:
        out['ref_median'] = float(np.median(pos))
    if np.isfinite(bp) and adm and bp > 0:
        m_ = bp / out['ref_median']; out['magnitude'] = MR.six(m_) if m_ >= 1e-6 else m_
    if np.isfinite(bp) and len(pos):
        out['below'], out['equal'], out['above'] = int((pos < bp).sum()), int((pos == bp).sum()), int((pos > bp).sum())
    return out
