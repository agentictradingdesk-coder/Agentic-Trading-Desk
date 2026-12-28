# why: team/RESEARCH/plans/COIN_CLASSIFICATION_RESULT_20261102.md; team/RESEARCH/CTXPROD/DESIGN_COIN_MINUTE_20261102.md
"""ctxp_coin_v1.py (CTXPROD, 2 Nov 2026): STRATEGY's coin level at every minute, 37 level parts and 36 curve parts, storing only what no table holds. Numbers, rolling cuts and reasons; bands, keys and labels stay in the classifier.
Formulas: market_coin_v1 398a23754a2c093a, market_coin_readings_v1 511399ba9def795b, market_coin_windows_v1 30f78779e52028f2, market_coin_curve_v1 96d316f8bbf96023, rolling rule market_rolling_v1. Added information is UNPROVEN on every row.
Not stored: 7 figures the lab holds (READ_FROM); an early twin is last minute's row of the part; a curve's start is the row one lag back.
Own past: the UTC 15 minute marks u in [t - 30 d, t - W], W at least 15 min, nearest rank, inclusive, 12 disjoint windows. WARMUP, THIN, COLLAPSED, NOVALUE are four things. Liquidations: an observed zero is a value 0 with no reason, the band reads positive past values only. Beta and sd: raw only: no part of their own."""
import bisect
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

M, Q = 1440, 15
L_S = 30 * 86400
FLOOR = 12
REF_FIELDS = (('n_ref', 'whole'), ('first_u', 'whole'), ('last_u', 'whole'), ('p10', 'float'), ('p90', 'float'), ('position', 'float'), ('reason', 'word'), ('first_known', 'whole'))
RANK_FIELDS = (('rank', 'float'), ('rank_den', 'whole'))
LEVELS = (('own_move', 15), ('own_move', 60), ('own_move', 240), ('own_move', 1440), ('c_resid', 15), ('c_resid', 60), ('c_beta', 0), ('c_range', 15), ('c_range', 60), ('c_range', 240), ('c_range', 1440), ('c_spread', 0), ('c_spread', 60), ('c_spread', 1440), ('c_depth', 0), ('c_depth', 60), ('c_depth', 1440), ('c_liq_l', 15), ('c_liq_l', 60), ('c_liq_l', 240), ('c_liq_l', 1440), ('c_liq_s', 15), ('c_liq_s', 60), ('c_liq_s', 240), ('c_liq_s', 1440), ('c_oi', 15), ('c_oi', 60), ('c_oi', 240), ('c_oi', 1440), ('c_fund', 0), ('c_prem', 0), ('c_prem', 60), ('c_prem', 1440), ('c_taker', 15), ('c_taker', 60), ('c_taker', 240), ('c_taker', 1440))
CURVES = tuple(p for p in LEVELS if p[0] != 'c_beta')
READ_FROM = {('c_resid', 15): 'X1.RETX.S03', ('c_resid', 60): 'X1.RETX.S04', ('c_beta', 0): 'X1.RETX.S01', ('c_spread', 0): '2 x X1.COST.S01', ('c_depth', 0): 'D3.S01', ('c_fund', 0): 'E1.S01', ('c_prem', 0): 'E3.S01'}
CURVE_FIELDS = (('d', 'float'),) + REF_FIELDS + RANK_FIELDS
TAG = {0: 'now', 15: '15m', 60: '1h', 240: '4h', 1440: '24h'}
LIQ = ('c_liq_l', 'c_liq_s')
MEDIAN = {'c_spread': 'COST', 'c_depth': 'TOP', 'c_prem': 'PREM'}


def dec_of(r):
    return 10 if r == 'c_fund' else 6


def lag_of(w):
    return 1440 if w == 0 else max(15, min(w, 1440))


def foot(w):
    return w + lag_of(w)


def part_name(kind, r, w):
    return '%s_%s_%s' % (kind, r.replace('c_', '').replace('own_', ''), TAG[w])


def value_fields(r, w):
    """the figure and its coverage, for a figure no table holds; none for one the lab holds"""
    if (r, w) in READ_FROM:
        return ()
    extra = {'own_move': ('ends',), 'c_range': ('known', 'ends', 'physical') if w > 15 else ('known', 'physical'), 'c_spread': ('known', 'physical'), 'c_depth': ('known', 'physical'), 'c_prem': ('known', 'physical'), 'c_liq_l': ('known', 'den', 'physical'), 'c_liq_s': ('known', 'den', 'physical'), 'c_oi': ('den', 'physical'), 'c_taker': ('known', 'den', 'physical')}[r]
    kinds = {'known': 'whole', 'den': 'float', 'ends': 'word', 'physical': 'word'}
    return (('value', 'float'),) + tuple((x, kinds[x]) for x in extra)


def fields(r, w):
    return value_fields(r, w) + RANK_FIELDS + (() if r == 'c_beta' else REF_FIELDS)


def registry_rows():
    """(label, group, kind, (source, part kind, reading, w, field)); a part stays whole inside its group; a group holds at most 99, the register's S01 to S99"""
    rows = []; g = 0; used = 0; letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    def group(n):
        nonlocal g, used
        if used + n > 99:
            g += 1; used = 0
        used += n
        return 'X1.CTC' + letters[g]
    for r, w in LEVELS:
        fs = fields(r, w); g_ = group(len(fs)); p = part_name('cl', r, w); rows += [('%s_%s' % (p, f), g_, k, ('coin', 'L', r, w, f)) for f, k in fs]
    for r, w in CURVES:
        g_ = group(len(CURVE_FIELDS)); p = part_name('cc', r, w); rows += [('%s_%s' % (p, f), g_, k, ('coin', 'C', r, w, f)) for f, k in CURVE_FIELDS]
    return rows


def floor90(n):
    return (9 * n + 9) // 10


def decide_array(x, dec):
    """x at its decimals, as '%.nf' prints: np.round, the rounding edges redone by the text"""
    out = np.round(x, dec); s = 10.0 ** dec; f = np.isfinite(x)
    near = f & (np.abs(np.abs(x * s - np.trunc(x * s)) - 0.5) < 1e-5)
    for i in zip(*np.nonzero(near)):
        out[i] = float('%.*f' % (dec, x[i]))
    return out


def count_window(fin, ends, w):
    c = np.concatenate((np.zeros((fin.shape[0], 1), np.int64), np.cumsum(fin, axis=1)), axis=1); lo = ends - w + 1
    return c[:, ends + 1] - c[:, lo]


def sum_window(x, ends, w):
    c = np.concatenate((np.zeros((x.shape[0], 1)), np.cumsum(np.where(np.isfinite(x), x, 0.0), axis=1)), axis=1); return c[:, ends + 1] - c[:, ends + 1 - w]


def range_observed(mid, ends, w):
    """(value, known): percent range of the observed positive mids from t - W to t, W + 1 samples; 90 pct known; (15 min: all 16)"""
    C = mid.shape[0]; v = np.full((C, len(ends)), np.nan); n = np.zeros((C, len(ends)))
    x = np.where(mid > 0, mid, np.nan)
    for i in range(C):
        win = sliding_window_view(x[i], w + 1)[ends - w]; k = np.isfinite(win); nn = k.sum(1); n[i] = nn; need = 16 if w == 15 else floor90(w + 1); g = nn >= need
        if g.any():
            with np.errstate(invalid='ignore'):
                v[i, g] = (np.nanmax(win[g], axis=1) / np.nanmin(win[g], axis=1) - 1.0) * 100.0
    return v, n


def median_window(x, ends, w):
    """(value, known): the median of the W cells ending at each minute, 90 pct known; a kept sorted list per coin"""
    C = x.shape[0]; v = np.full((C, len(ends)), np.nan); n = np.zeros((C, len(ends))); need = floor90(w)
    if len(ends) == 1:                                                 # one minute: one sort per coin
        j = int(ends[0]); y = np.sort(x[:, j - w + 1:j + 1], axis=1); c = np.isfinite(y).sum(1); r = np.arange(C); n[:, 0] = c; g = (c >= need) & (c > 0); m = (y[r, np.maximum(c - 1, 0) // 2] + y[r, c // 2 % w]) / 2.0; v[g, 0] = m[g]
        return v, n
    for i in range(C):
        a = x[i].tolist(); j0 = int(ends[0]); s = sorted(y for y in a[j0 - w + 1:j0 + 1] if y == y)
        for q, j in enumerate(ends.tolist()):
            if q and j != int(ends[q - 1]) + 1:                        # minutes apart: the window anew
                s = sorted(y for y in a[j - w + 1:j + 1] if y == y)
            elif q:
                o, nw = a[j - w], a[j]
                if o == o:
                    del s[bisect.bisect_left(s, o)]
                if nw == nw:
                    bisect.insort(s, nw)
            c = len(s); n[i, q] = c
            if c >= need and c:
                v[i, q] = s[c // 2] if c % 2 else (s[c // 2 - 1] + s[c // 2]) / 2.0
    return v, n


def words_where(shape, pairs):
    """an object array of words, the first true mask winning; a word may be an array of texts"""
    out = np.full(shape, '', dtype=object); done = np.zeros(shape, bool)
    for mask, text in pairs:
        m = mask & ~done; out[m] = text[m] if isinstance(text, np.ndarray) else text; done |= m
    return out


def level_day(a, j0, minutes=None):
    """{(r, w): {field: (coins, 1440)}} for the minutes j0 .. j0 + 1439; a figure the lab holds is read for the references and not stored. minutes: only those of the day, same answers, each array that long"""
    ends = j0 + (np.arange(M) if minutes is None else np.asarray(minutes, int)); out = {}; C = len(a['names']); shape = (C, len(ends)); no = np.full(shape, np.nan)
    for r, w in LEVELS:
        d = {'known': no, 'den': no, 'ends': None, 'physical': None}
        if r == 'own_move':
            p1, p0 = a['MID'][:, ends], a['MID'][:, ends - w]; g = np.isfinite(p1) & np.isfinite(p0) & (p1 > 0) & (p0 > 0); v = np.full(shape, np.nan)
            v[g] = 100.0 * (p1[g] / p0[g] - 1.0); v = decide_array(v, 6); f1, f0 = np.isfinite(p1), np.isfinite(p0); d['ends'] = words_where(shape, [(~f1 & ~f0, 'both'), (~f1, 'end'), (~f0, 'start')])
        elif r == 'c_resid':
            v = a['R15' if w == 15 else 'R60'][:, ends].copy()
            if 'BTC' in a['names']:
                v[a['names'].index('BTC')] = np.nan
        elif r == 'c_beta':
            v = a['BETA'][:, ends]
        elif r == 'c_range':
            v, kn = range_observed(a['MID'], ends, w); d['known'] = kn; cells = w + 1; need = 16 if w == 15 else floor90(cells); bad = kn < need; ph = np.full(shape, '', dtype=object)
            for i in zip(*np.nonzero(bad)):
                ph[i] = '%d of %d mids usable' % (kn[i], cells)
            d['physical'] = ph
            if w > 15:
                x = a['MID']; e1, e0 = (np.isfinite(x[:, ends]) & (x[:, ends] > 0)), (np.isfinite(x[:, ends - w]) & (x[:, ends - w] > 0)); d['ends'] = words_where(shape, [(e1 & e0, 'both ends known'), (e1, 'start missing'), (e0, 'end missing'), (np.ones(shape, bool), 'both ends missing')])
        elif w == 0:
            x = {'c_spread': 'COST', 'c_depth': 'TOP', 'c_prem': 'PREM', 'c_fund': 'FUND'}[r]; v = a[x][:, ends] * (2.0 if r == 'c_spread' else 1.0)
        elif r in MEDIAN:
            m, kn = median_window(a[MEDIAN[r]], ends, w); v = m * (2.0 if r == 'c_spread' else 1.0); d['known'] = kn; ph = np.full(shape, '', dtype=object)
            for i in zip(*np.nonzero(kn < floor90(w))):
                ph[i] = '%d of %d minutes known' % (kn[i], w)
            d['physical'] = ph
        elif r in LIQ:
            x = a['LU' if r == 'c_liq_l' else 'SU']; kn = count_window(np.isfinite(x), ends, w); oi = a['V'][:, ends - w]; g = (kn > 0) & np.isfinite(oi) & (oi > 0); v = np.full(shape, np.nan); s = sum_window(x, ends, w); v[g] = s[g] / oi[g] * 1e4; d['known'] = kn.astype(float); d['den'] = oi; d['physical'] = words_where(shape, [(kn == 0, 'no recorded minute known'), (~(np.isfinite(oi) & (oi > 0)), 'no positive start OI dollars')])
        elif r == 'c_oi':
            q1, q0 = a['Q'][:, ends], a['Q'][:, ends - w]; g = np.isfinite(q1) & np.isfinite(q0) & (q0 > 0); v = np.full(shape, np.nan); v[g] = 100.0 * (q1[g] / q0[g] - 1.0); d['den'] = q0; d['physical'] = words_where(shape, [(~np.isfinite(q1), 'end quantity missing'), (~(np.isfinite(q0) & (q0 > 0)), 'no positive start quantity')])
        else:
            b, s = a['BUY'], a['SELL']; pair = np.isfinite(b) & np.isfinite(s); kn = count_window(pair, ends, w); tb, ts = sum_window(np.where(pair, b, 0.0), ends, w), sum_window(np.where(pair, s, 0.0), ends, w); tot = tb + ts; g = (kn >= floor90(w)) & (tot > 0); v = np.full(shape, np.nan); v[g] = (tb[g] - ts[g]) / tot[g]; d['known'] = kn.astype(float); d['den'] = np.where(kn > 0, tot, np.nan); ph = np.full(shape, '', dtype=object)
            for i in zip(*np.nonzero(kn < floor90(w))):
                ph[i] = 'both sides known on %d of %d' % (kn[i], w)
            ph[(kn >= floor90(w)) & ~(tot > 0)] = 'zero total'; d['physical'] = ph
        d['value'] = v; d['rank'], d['rank_den'] = ranks_matrix(v, dec_of(r)); out[(r, w)] = d
    return out


def ranks_matrix(v, dec):
    """(rank, eligible) per minute: 1 the largest, ties averaged, among the finite values at the reading's decimals"""
    x = decide_array(v, dec); rk = np.full(x.shape, np.nan); den = np.zeros(x.shape)
    for q in range(x.shape[1]):
        col = x[:, q]; k = np.isfinite(col); y = col[k]; n = len(y); den[:, q] = n
        if n:
            s = np.sort(-y); first = np.searchsorted(s, -y, side='left') + 1; ties = np.searchsorted(s, -y, side='right') - first + 1; rk[k, q] = first + (ties - 1) / 2.0
    return rk, den


def rolling_day(day0, v, kt, kx, width, first=None, minutes=None, memo=None):
    """the rolling fields at the 1,440 minutes of one coin, or at the minutes named, v then holding those; kt, kx its known values at the marks, oldest first; v at its decimals. Each reference is cut once, then used by every minute it answers. memo: a dict kept for one coin and part while kt and kx stay the same; a reference cut on an earlier call is used again"""
    t = day0 + 60 * (np.arange(M, dtype=np.int64) if minutes is None else np.asarray(minutes, np.int64)); N = len(t); o = {f: np.full(N, np.nan) for f in ('n_ref', 'first_u', 'last_u', 'p10', 'p90', 'position')}; why = np.full(N, '', dtype=object); first = first if first is not None else kt[0] if len(kt) else None
    if first is None:
        why[:] = 'WARMUP'; o['n_ref'][:] = 0
        return o, why
    warm = t - L_S < first; why[warm] = 'WARMUP'; o['n_ref'][warm] = 0
    A = np.searchsorted(kt, t - L_S, side='left'); B = np.searchsorted(kt, t - width, side='right'); s = []; lo = hi = None; i = int(np.argmax(~warm)) if (~warm).any() else N
    while i < N:
        a, b = int(A[i]), int(B[i]); e = i + 1
        while e < N and A[e] == a and B[e] == b:
            e += 1
        m = b - a; o['n_ref'][i:e] = m
        hit = memo.get((a, b)) if memo is not None else None
        if hit is not None:
            first_u, last_u, good, s = hit
            if m:
                o['first_u'][i:e], o['last_u'][i:e] = first_u, last_u
            if not good:
                why[i:e] = 'THIN'
            else:
                p10, p90 = s[max((10 * m + 99) // 100, 1) - 1], s[max((90 * m + 99) // 100, 1) - 1]; o['p10'][i:e], o['p90'][i:e] = p10, p90
                if p10 == p90:
                    why[i:e] = 'COLLAPSED'
                else:
                    y = v[i:e]; f = np.isfinite(y); why[i:e][~f] = 'NOVALUE'; pos = np.full(e - i, np.nan); pos[f] = 100.0 * np.searchsorted(s, y[f], side='left') / m; o['position'][i:e] = pos
            i = e; lo = None
            continue
        if lo is not None and a >= lo and b >= hi and a - lo + b - hi < 16:
            for y in kx[lo:a].tolist():
                del s[bisect.bisect_left(s, y)]
            for y in kx[hi:b].tolist():
                bisect.insort(s, y)
        else:
            s = sorted(kx[a:b].tolist())
        lo, hi = a, b; good = m > 0
        if m:
            o['first_u'][i:e], o['last_u'][i:e] = kt[a], kt[b - 1]; c, last = 1, kt[b - 1]
            while good and c < FLOOR:
                q = int(np.searchsorted(kt[a:b], last - width, side='right'))
                if q == 0:
                    good = False
                else:
                    last = kt[a + q - 1]; c += 1
        if memo is not None:
            memo[(a, b)] = (kt[a] if m else None, kt[b - 1] if m else None, good, np.asarray(s))
        if not good:
            why[i:e] = 'THIN'
        else:
            p10, p90 = s[max((10 * m + 99) // 100, 1) - 1], s[max((90 * m + 99) // 100, 1) - 1]; o['p10'][i:e], o['p90'][i:e] = p10, p90
            if p10 == p90:
                why[i:e] = 'COLLAPSED'
            else:
                y = v[i:e]; f = np.isfinite(y); why[i:e][~f] = 'NOVALUE'; arr = np.asarray(s); pos = np.full(e - i, np.nan); pos[f] = 100.0 * np.searchsorted(arr, y[f], side='left') / m; o['position'][i:e] = pos
        i = e
    return o, why
