# why: team/RESEARCH/plans/V13_V14_METRICS_RESULT_20261101.md; team/RESEARCH/CTXPROD/HANDOVER_V13_V14_FROM_STRATEGY_20261101.md
"""ctxp_metrics13_v1.py (CTXPROD, 1 Nov 2026): STRATEGY's V1.3 and V1.4 metrics at every minute, the (metric, window) pairs of the 67 signed parts. Numbers only: cuts and labels stay in the classifier. Formulas: market_metrics13_v1 e0b1fb50093740f7, its functions kept whole here, one minute at a time, except the 24 h medians and the 24 h correlation, which are the same numbers kept rolling (tested against it).
RULES each minute on its own day's roster; a coin is out of a figure when its window has under 90 pct known minutes; a figure under 20 coins is empty, its counts kept; nothing after the minute is read; a window that reaches before the first built day reads what it finds, under the same 90 pct rule, as the playground's book did. The twin of their test is not built.
num, den and n are three fields; for forced side, num and den are the two dollar totals, long and short."""
import numpy as np

M = 1440
MIN_N, KNOWN, GRID, WEEK = 20, 0.9, 15, 10080
BACK_DAYS = 8
FULL, SHORT = ('value', 'num', 'den', 'n'), ('value', 'n')
PAIRS = {'m_disp': ((60, 240, 1440, WEEK), FULL), 'm_taker': ((60, 240, 1440, WEEK), FULL), 'b_rel': ((60, 240, 1440, WEEK), SHORT), 'b_same': ((240,), FULL), 'br_ma': ((1440, WEEK), FULL), 'br_high': ((1440, WEEK), FULL), 'br_low': ((1440, WEEK), FULL), 'v_down': ((60, 240, 1440), FULL), 'v_corr': ((60, 240, 1440), SHORT), 's_tail': ((1440,), SHORT), 'd_usd': ((60, 1440), SHORT), 'd_imb': ((60,), FULL), 'f_conc_l': ((60, 240), SHORT), 'f_conc_s': ((60, 240), SHORT), 'f_side': ((60, 240, 1440), FULL), 'p_usd': ((60, 240, 1440, WEEK), FULL), 'p_add_up': ((60, 240, 1440, WEEK), FULL), 'p_add_down': ((60, 240, 1440, WEEK), FULL), 'fu_disp': ((0,), FULL), 'fu_prem': ((0, 60), FULL)}
GROUP_A = ('m_disp', 'm_taker', 'b_rel', 'b_same', 'br_ma', 'br_high', 'br_low', 'v_down', 'v_corr', 's_tail', 'd_usd', 'd_imb')
TAG = {0: 'now', 60: '1h', 240: '4h', 1440: '24h', WEEK: '7d'}


def label(m, w, f):
    return 'x_%s_%s_%s' % (m, TAG[w], f)


def registry_rows():
    rows = []
    for m, (ws, fields) in PAIRS.items():
        g = 'X1.CTXG' if m in GROUP_A else 'X1.CTXH'
        for w in ws:
            rows += [(label(m, w, f), g, 'float' if f == 'value' or m == 'f_side' and f in ('num', 'den') else 'whole', ('m13', m, w, f)) for f in fields]
    return rows


def trim(x):
    y = np.sort(np.round(x[np.isfinite(x)], 6))
    return float(y[3:-3].mean()) if len(y) >= MIN_N else np.nan


def enough(x):
    return np.isfinite(x).mean(axis=1) >= KNOWN


def nansum0(x):
    return np.where(np.isfinite(x), x, 0.0).sum(axis=1)


def moves(mid, j, w):
    e, s = mid[:, j], mid[:, j - w]; k = np.isfinite(e) & np.isfinite(s) & (e > 0) & (s > 0); m = np.full(len(e), np.nan); m[k] = np.round(100.0 * (e[k] / s[k] - 1.0), 6)
    return m


def tail_gap(x):
    y = np.sort(x[np.isfinite(x)])
    return float(y[-5:].mean() - y[:5].mean()) if len(y) >= MIN_N else np.nan


def m_disp(a, j, w):
    m = moves(a['mid'], j, w); k = m[np.isfinite(m)]; med = float(np.median(k)) if len(k) else np.nan
    return tail_gap(m), int((k > med + 1.0).sum()) if len(k) else 0, len(k), len(k)


def m_taker(a, j, w):
    b, s = a['buy'][:, j - w + 1:j + 1], a['sell'][:, j - w + 1:j + 1]; ok = enough(b) & enough(s); x, y = nansum0(b), nansum0(s); t = x + y; v = np.full(len(x), np.nan); k = ok & (t > 0); v[k] = (x[k] - y[k]) / t[k]; f = v[np.isfinite(v)]
    return trim(v), int((f > 0).sum()), len(f), len(f)


def b_rel(a, j, w):
    m = moves(a['mid'], j, w); i = a['btc']; r = float(m[i]) if i is not None else np.nan
    return r - trim(m), np.nan, np.nan, int(np.isfinite(m).sum())


def b_same(a, j, w):
    m = moves(a['mid'], j, w); i = a['btc']
    if i is None or not np.isfinite(m[i]) or m[i] == 0:
        return np.nan, np.nan, np.nan, 0
    o = np.delete(m, i); o = o[np.isfinite(o)]; h = int((np.sign(o) == np.sign(m[i])).sum())
    return (100.0 * h / len(o) if len(o) >= MIN_N else np.nan), h, len(o), len(o)


def past_grid(mid, j, w):
    return mid[:, j - w:j:GRID]


def br_ma(a, j, w):
    p = past_grid(a['mid'], j, w); ok = enough(p); e = a['mid'][:, j]; k = ok & np.isfinite(e); up = int((e[k] > np.nanmean(p[k], axis=1)).sum()) if k.any() else 0; n = int(k.sum())
    return (100.0 * up / n if n >= MIN_N else np.nan), up, n, n


def extreme(a, j, w, high):
    p = past_grid(a['mid'], j, w); ok = enough(p); e = a['mid'][:, j]; k = ok & np.isfinite(e); n = int(k.sum())
    if not k.any():
        return np.nan, 0, 0, 0
    h = int((e[k] >= np.nanmax(p[k], axis=1)).sum()) if high else int((e[k] <= np.nanmin(p[k], axis=1)).sum())
    return (100.0 * h / n if n >= MIN_N else np.nan), h, n, n


def br_high(a, j, w):
    return extreme(a, j, w, True)


def br_low(a, j, w):
    return extreme(a, j, w, False)


def minute_returns(mid, j, w):
    x = mid[:, j - w:j + 1]
    with np.errstate(invalid='ignore', divide='ignore'):
        return x[:, 1:] / x[:, :-1] - 1.0


def v_down(a, j, w):
    r = minute_returns(a['mid'], j, w); ok = enough(r); sq = np.where(np.isfinite(r), r * r, 0.0); tot = sq.sum(1); d = np.where(np.isfinite(r) & (r < 0), r * r, 0.0).sum(1); v = np.full(r.shape[0], np.nan); k = ok & (tot > 0); v[k] = d[k] / tot[k]; f = v[np.isfinite(v)]
    return trim(v), int((f > 0.5).sum()), len(f), len(f)


def v_corr(a, j, w):
    r = minute_returns(a['mid'], j, w); k = np.isfinite(r).all(1) & (np.nanstd(r, axis=1) > 0); n = int(k.sum())
    if n < MIN_N:
        return np.nan, np.nan, np.nan, n
    c = np.corrcoef(r[k])
    return float(c[np.triu_indices(n, 1)].mean()), np.nan, np.nan, n


def window_median(x, j, w):
    if w == 0:
        return x[:, j].copy()
    v = x[:, j - w + 1:j + 1]; out = np.full(x.shape[0], np.nan); k = enough(v)
    if k.any():
        out[k] = np.nanmedian(v[k], axis=1)
    return out


def s_tail(a, j, w):
    v = 2.0 * window_median(a['cost'], j, w); f = np.sort(v[np.isfinite(v)])
    return (float(f[-5:].mean() / np.median(f)) if len(f) >= MIN_N and np.median(f) > 0 else np.nan), np.nan, np.nan, len(f)


def d_usd(a, j, w):
    v = window_median(a['top'], j, w); f = v[np.isfinite(v)]
    return (float(np.median(f)) if len(f) >= MIN_N else np.nan), np.nan, np.nan, len(f)


def d_imb(a, j, w):
    v = a['imb'][:, j] if w == 0 else window_median(a['imb'], j, w); f = v[np.isfinite(v)]
    return trim(v), int((f < 0).sum()), len(f), len(f)


def conc(x):
    got = np.isfinite(x).any(1); u = nansum0(x)[got]; n = int(got.sum())
    return (float(u.max() / u.sum()) if n >= MIN_N and u.sum() > 0 else np.nan), n


def f_conc_l(a, j, w):
    v, n = conc(a['lu'][:, j - w + 1:j + 1])
    return v, np.nan, np.nan, n


def f_conc_s(a, j, w):
    v, n = conc(a['su'][:, j - w + 1:j + 1])
    return v, np.nan, np.nan, n


def f_side(a, j, w):
    l, s = a['lu'][:, j - w + 1:j + 1], a['su'][:, j - w + 1:j + 1]; g = np.isfinite(l).any(1) & np.isfinite(s).any(1); n = int(g.sum()); x, y = nansum0(l)[g].sum(), nansum0(s)[g].sum()
    return (float((x - y) / (x + y)) if n >= MIN_N and x + y > 0 else np.nan), float(x), float(y), n


def oi_change(q, j, w):
    e, s = q[:, j], q[:, j - w]; k = np.isfinite(e) & np.isfinite(s) & (e > 0) & (s > 0); m = np.full(len(e), np.nan); m[k] = 100.0 * (e[k] / s[k] - 1.0)
    return m


def p_usd(a, j, w):
    v = oi_change(a['v'], j, w); q = oi_change(a['q'], j, w); k = np.isfinite(v) & np.isfinite(q)
    return trim(v), int(((v[k] > 0) & (q[k] < 0)).sum()), int(k.sum()), int(np.isfinite(v).sum())


def quad(a, j, w, up):
    q = oi_change(a['q'], j, w); m = moves(a['mid'], j, w); k = np.isfinite(q) & np.isfinite(m); n = int(k.sum()); h = int(((q[k] > 0) & ((m[k] > 0) if up else (m[k] < 0))).sum())
    return (100.0 * h / n if n >= MIN_N else np.nan), h, n, n


def p_add_up(a, j, w):
    return quad(a, j, w, True)


def p_add_down(a, j, w):
    return quad(a, j, w, False)


def fu_disp(a, j, w):
    v = a['fund'][:, j]; f = v[np.isfinite(v)]
    return tail_gap(v), int((f > 0.0001).sum()), len(f), len(f)


def fu_prem(a, j, w):
    v = a['prem'][:, j] if w == 0 else window_median(a['prem'], j, w); f = v[np.isfinite(v)]
    return trim(v), int((f < 0).sum()), len(f), len(f)


FN = {k: v for k, v in globals().items() if k in PAIRS}


def corr_rolling(mid, ends, w):
    """(value, n) of v_corr at each end, the same number by a running sum of the cross products, resummed every 15 minutes so no error gathers"""
    r = np.full(mid.shape, np.nan)
    with np.errstate(invalid='ignore', divide='ignore'):
        r[:, 1:] = mid[:, 1:] / mid[:, :-1] - 1.0
    z = np.where(np.isfinite(r), r, 0.0); fin = np.isfinite(r); C = S = None; val = np.full(len(ends), np.nan); nn = np.zeros(len(ends))
    for i, j in enumerate(ends):
        lo = j - w + 1
        if i % GRID == 0 or C is None:
            X = z[:, lo:j + 1]; C = X @ X.T; S = X.sum(1)
        else:
            a, b = z[:, lo - 1], z[:, j]; C = C - np.outer(a, a) + np.outer(b, b); S = S - a + b
        k = fin[:, lo:j + 1].all(1)
        var = np.diag(C)[k] / w - (S[k] / w) ** 2; good = var > 1e-30; idx = np.flatnonzero(k)[good]; n = len(idx); nn[i] = n
        if n >= MIN_N:
            cov = C[np.ix_(idx, idx)] / w - np.outer(S[idx], S[idx]) / (w * w); sd = np.sqrt(np.diag(cov)); c = cov / np.outer(sd, sd); val[i] = float(c[np.triu_indices(n, 1)].mean())
    return val, nn


def medians_rolling(x, ends, w):
    """(coins, len(ends)): window_median at each end, the same number from a kept sorted list per coin"""
    import bisect
    out = np.full((x.shape[0], len(ends)), np.nan); need = KNOWN * w
    for r in range(x.shape[0]):
        a = x[r]; lo0 = ends[0] - w + 1; s = sorted(v for v in a[lo0:ends[0] + 1].tolist() if v == v)
        for i, j in enumerate(ends):
            if i:
                o, n = a[j - w], a[j]
                if o == o:
                    del s[bisect.bisect_left(s, o)]
                if n == n:
                    bisect.insort(s, n)
            c = len(s)
            if c >= need and c:
                out[r, i] = s[c // 2] if c % 2 else (s[c // 2 - 1] + s[c // 2]) / 2.0
    return out


def day(a, coins, j0, minutes=None):
    """{label: (1440,)} for the minutes j0 .. j0 + 1439 of the arrays a, or the minutes named, each array that long"""
    ks = np.arange(M) if minutes is None else np.asarray(minutes, int); ends = j0 + ks; N = len(ks); out = {}
    for m, (ws, fields) in PAIRS.items():
        for w in ws:
            res = {f: np.full(N, np.nan) for f in FULL}; live = np.ones(N, bool)
            if m == 'v_corr' and w == 1440 and minutes is not None:
                for i, k in enumerate(ks.tolist()):                    # from the resum before it, the very sums of a whole-day run
                    V_, N_ = corr_rolling(a['mid'], j0 + np.arange(k - k % GRID, k + 1), w); res['value'][i], res['n'][i] = V_[-1], N_[-1]
            elif m in ('s_tail', 'd_usd') and w == 1440 and minutes is not None:
                for i, e in enumerate(ends):
                    M_ = medians_rolling(a['cost' if m == 's_tail' else 'top'], np.array([e]), w)
                    if m == 's_tail':
                        v = 2.0 * M_[:, 0]; f = np.sort(v[np.isfinite(v)]); res['value'][i] = float(f[-5:].mean() / np.median(f)) if len(f) >= MIN_N and np.median(f) > 0 else np.nan; res['n'][i] = len(f)
                    else:
                        f = M_[:, 0]; f = f[np.isfinite(f)]; res['value'][i] = float(np.median(f)) if len(f) >= MIN_N else np.nan; res['n'][i] = len(f)
            elif m == 'v_corr' and w == 1440 and live.any():
                res['value'][live], res['n'][live] = corr_rolling(a['mid'], ends[live], w)
            elif m in ('s_tail', 'd_usd') and w == 1440 and live.any():
                M_ = medians_rolling(a['cost' if m == 's_tail' else 'top'], ends[live], w)
                for i, k in enumerate(np.flatnonzero(live)):
                    if m == 's_tail':
                        v = 2.0 * M_[:, i]; f = np.sort(v[np.isfinite(v)]); res['value'][k] = float(f[-5:].mean() / np.median(f)) if len(f) >= MIN_N and np.median(f) > 0 else np.nan; res['n'][k] = len(f)
                    else:
                        f = M_[:, i]; f = f[np.isfinite(f)]; res['value'][k] = float(np.median(f)) if len(f) >= MIN_N else np.nan; res['n'][k] = len(f)
            else:
                fn = FN[m]
                for k in np.flatnonzero(live):
                    res['value'][k], res['num'][k], res['den'][k], res['n'][k] = fn(a, int(ends[k]), w)
            for f in fields:
                out[label(m, w, f)] = res[f]
    return out
