# why: team/RESEARCH/plans/PROTOCOL_MARKET_READING_V1.md; team/RESEARCH/CTXPROD/HANDOVER_V1_READINGS_FROM_STRATEGY_20261101.md
"""ctxp_market_v1.py (CTXPROD, 1 Nov 2026): STRATEGY's V1 market readings at every minute: how many coins, how big, named literally. Numbers only: bands, cuts and labels stay in the classifier.
Formulas: market_readings_v1 a64f1fe7ff25dc6b, forced_pair_v1 59e088a4e18b5cef, forced_magnitude_v1 d140eff80b62780d, market_numbers_v1 d103fd0cbbf5e43e, market_buckets_v1 4dc0056790ac2977 prior(), half_roster_v1 and v2, market_bands_v1 (order_stat, six). GPT passed them on Sep-Dec 2025, stored inputs, 15 minute grid (V1_SCOPED_FINAL_PROOF_20261101).
Same answer at their moments, by design differences only where they read a file: 'prior' and 'magnitude' references are the readings at the 15 minute marks in [m - 30 days, m), at their published decimals, wherever m falls; the playground's reference starts at its grid's first moment, this one at the first built day.
A coin reading here applies the shared known rule (finite, reason 0): a stale-marked liquidation cell is OUT of forced_l, forced_s, unlike the S25-S26 family, which keeps it as liq5_v1 did. Two readings, on purpose, named on the cards."""
import bisect
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

M = 1440
MIN_COINS = 20
TRIM, TOP = 3, 5
MIN_REF, WIDER, W5, LAG24, HMIN = 720, 1.005, 5, 1440, 1439
REACH = LAG24 + 20                                                     # a minute's furthest look-back: a day, then the 16 or 5 minutes of the statistic
DAYS30, DAYS14, MIN_POS = 30 * 86400, 14 * 86400, 50
SUM_INTS = ('n', 'n_missing', 'n_up', 'n_down', 'n_zero')
SUM_NUMS = ('median', 'mean', 'trim3_mean', 'trim_gap', 'top5_mean', 'bot5_mean', 'max_value', 'min_value')
SUM_WORDS = ('max_coin', 'min_coin')
PREFIXES = ('move', 'hour', 'range', 'depth', 'oi', 'fund')
PRIOR_OF = ('move', 'BT1', 'hour', 'range', 'depth', 'oi', 'fund')
PRIOR_FIELDS = ('n', 'median', 'below', 'equal', 'above')
MAG_FIELDS = ('bp', 'magnitude', 'ref_median', 'n_ref', 'n_pos', 'zero_share', 'below', 'equal', 'above', 'earliest', 'latest')


def six(x):
    return float('%.6f' % x)


def round_text(places):
    return lambda x: float('%.*f' % (places, x))


def summary(values, coins, places=6):
    """one moment: the coins with a value, each at its published decimals; ties by coin name; under 20 coins the counts stay and the sizes are empty"""
    v0 = np.asarray(values, float); k = np.isfinite(v0); n = int(k.sum())
    pairs = sorted(zip([float('%.*f' % (places, x)) for x in v0[k]], [c for c, y in zip(coins, k) if y]), key=lambda p: (p[0], p[1])); v = np.array([p[0] for p in pairs], float)
    out = {'n': n, 'n_missing': len(coins) - n, 'n_up': int((v > 0).sum()), 'n_down': int((v < 0).sum()), 'n_zero': int((v == 0).sum()), 'max_coin': '', 'min_coin': '', **{c: np.nan for c in SUM_NUMS}}
    if n < MIN_COINS:
        return out
    out.update(median=float(np.median(v)), mean=float(v.mean()), trim3_mean=float(v[TRIM:-TRIM].mean()), top5_mean=float(v[-TOP:].mean()), bot5_mean=float(v[:TOP].mean()), max_value=float(v[-1]), max_coin=pairs[-1][1], min_value=float(v[0]), min_coin=pairs[0][1])
    out['trim_gap'] = out['mean'] - out['trim3_mean']
    return out


def range_series(mid):
    """(coins, N): (max / min - 1) x 100 of the 16 minute-end mids ending at each column; empty unless all 16 are valid and above 0"""
    out = np.full(mid.shape, np.nan)
    w = sliding_window_view(mid, 16, axis=1); ok = (np.isfinite(w) & (w > 0)).all(2)
    with np.errstate(invalid='ignore', divide='ignore'):
        r = (w.max(2) / w.min(2) - 1.0) * 100.0
    out[:, 15:] = np.where(ok, r, np.nan)
    return out


def median5_series(x):
    """(coins, N): the median of the 5 minute ends ending at each column, over those with a value"""
    out = np.full(x.shape, np.nan)
    w = sliding_window_view(x, W5, axis=1); ok = np.isfinite(w).any(2)
    s = np.sort(w[ok], axis=1); n = np.isfinite(s).sum(1); r = np.arange(len(s)); out[:, W5 - 1:][ok] = (s[r, (n - 1) // 2] + s[r, n // 2]) / 2.0     # the median over those with a value; a sort is 20 times nanmedian
    return out


def rolling_sorted(row, first, last, lo_off, hi_off, fn):
    """for each column j in first .. last - 1 call fn(k, the sorted finite values of row[j - lo_off .. j - hi_off]); one insert and one removal a step: the only Python loop over minutes here, measured"""
    w = []; a = row
    for j0 in range(first - lo_off, first - hi_off + 1):
        if a[j0] == a[j0]:
            bisect.insort(w, a[j0])
    for k, j in enumerate(range(first, last)):
        fn(k, w)
        out, inn = a[j - lo_off], a[j + 1 - hi_off] if j + 1 - hi_off < len(a) else np.nan
        if out == out:
            del w[bisect.bisect_left(w, out)]
        if inn == inn:
            bisect.insort(w, inn)


def sorted_at(row, columns, lo_off, hi_off, fn):
    """rolling_sorted at chosen columns only: each window sorted on its own"""
    for k, j in enumerate(columns):
        w = row[j - lo_off:j - hi_off + 1]; fn(k, np.sort(w[w == w]))


def coin_ratios(x, first=2 * M, last=3 * M, columns=None):
    """(coins, 1440, or len(columns)): the coin's 5 minute-end median over its own median of the 1,439 minute ends before m; empty under 720 values or a median not above 0; 9 decimals"""
    now = median5_series(x)[:, first:last] if columns is None else median5_series(x)[:, columns]; out = np.full(now.shape, np.nan)
    for i in range(x.shape[0]):
        def at(k, w, i=i):
            n = len(w)
            if n >= MIN_REF and now[i, k] == now[i, k]:
                den = w[n // 2] if n % 2 else (w[n // 2 - 1] + w[n // 2]) / 2.0
                if den > 0:
                    out[i, k] = now[i, k] / den
        if columns is None:
            rolling_sorted(x[i], first, last, HMIN, 1, at)
        else:
            sorted_at(x[i], columns, HMIN, 1, at)
    return np.round(out, 9)


def six_matrix(stat):
    """the array at 6 decimals as '%.6f' prints: numpy.round; the text itself near a rounding edge or at a size where 6 decimals pass float precision"""
    out = np.round(stat, 6); f = np.isfinite(stat); x = np.where(f, stat, 0.0) * 1e6
    for i, j in zip(*np.nonzero(f & ((np.abs(np.abs(x - np.trunc(x)) - 0.5) < 1e-3) | (np.abs(x) >= 1e15)))):
        out[i, j] = float('%.6f' % stat[i, j])
    return out


def own_rank_counts(stat, gap, p, above, first=2 * M, last=3 * M, columns=None):
    """(past, eligible) per minute: coins strictly past their own percentile p (inverted CDF) of the same statistic at columns j - 1440 .. j - gap, at least 720 valid, at published 6 decimals"""
    s6 = six_matrix(stat); n_out = last - first if columns is None else len(columns); past = np.zeros(n_out, int); elig = np.zeros(n_out, int)
    for i in range(stat.shape[0]):
        now = s6[i, first:last] if columns is None else s6[i, columns]

        def at(k, w, now=now):
            n = len(w); x = now[k]
            if n >= MIN_REF and x == x:
                q = w[max((p * n + 99) // 100, 1) - 1]; elig[k] += 1; past[k] += int(x > q if above else x < q)
        if columns is None:
            rolling_sorted(s6[i], first, last, LAG24, gap, at)
        else:
            sorted_at(s6[i], columns, LAG24, gap, at)
    return past, elig


def usdt_parts(a_long, a_short, u_long, u_short):
    """the USDT part per coin-minute; a coin holds a USDC contract once a USDC value appeared earlier in that UTC day; its later missing USDC cells are holes, left out"""
    has = np.logical_or.accumulate(np.isfinite(u_long) | np.isfinite(u_short), axis=1); out = []
    for a, u in ((a_long, u_long), (a_short, u_short)):
        fa, fu = np.isfinite(a), np.isfinite(u); hole = fa & ~fu & has
        out.append(np.where(fa & ~hole, a - np.where(fu, u, 0.0), np.nan))
    return out


def hit_of(x):
    """x: (coins, 5) recorded USDT dollars -> coins with a valued minute, coins above 0, the share (under 20 coins: empty)"""
    got = np.isfinite(x).any(1); usd = np.where(np.isfinite(x), x, 0.0).sum(1); n = int(got.sum()); h = int((usd[got] > 0).sum())
    return n, h, (h / n if n >= MIN_COINS else np.nan)


def prior(ts, vals, t, x):
    """reference: finite readings at ts in [t - 30 days, t). x: this minute's reading at its published decimals. prior_median needs 14 elapsed days from the first of them"""
    lo = np.searchsorted(ts, t - DAYS30, side='left'); hi = np.searchsorted(ts, t, side='left'); r = vals[lo:hi]; rt = ts[lo:hi]; k = np.isfinite(r); r = r[k]; rt = rt[k]; n = len(r)
    if not n or not np.isfinite(x):
        return {'n': n, 'median': np.nan, 'below': np.nan, 'equal': np.nan, 'above': np.nan}
    return {'n': n, 'median': float(np.median(r)) if t - rt[0] >= DAYS14 else np.nan, 'below': int((r < x).sum()), 'equal': int((r == x).sum()), 'above': int((r > x).sum())}


def magnitude(bp, t, ts, vals):
    """bp over the median of the positive reference windows in [t - 30 days, t); admitted with 14 elapsed days and 50 positive windows; rank counts literal"""
    lo = np.searchsorted(ts, t - DAYS30, side='left'); hi = np.searchsorted(ts, t, side='left'); ref = vals[lo:hi]; tr = ts[lo:hi]; k = np.isfinite(ref); r = ref[k]; rt = tr[k]
    pos = r[r > 0]; n = len(r); out = {'bp': bp, 'n_ref': n, 'n_pos': len(pos), 'zero_share': float((r == 0).mean()) if n else np.nan, 'earliest': float(rt[0]) if n else np.nan, 'latest': float(rt[-1]) if n else np.nan,
                                       'ref_median': np.nan, 'magnitude': np.nan, 'below': np.nan, 'equal': np.nan, 'above': np.nan}
    adm = n > 0 and t - rt[0] >= DAYS14 and len(pos) >= MIN_POS
    if adm:
        out['ref_median'] = float(np.median(pos))
    if np.isfinite(bp) and adm and bp > 0:
        m_ = bp / out['ref_median']; out['magnitude'] = six(m_) if m_ >= 1e-6 else m_      # a positive ratio under the printed resolution stays positive
    if np.isfinite(bp) and len(pos):
        out['below'], out['equal'], out['above'] = int((pos < bp).sum()), int((pos == bp).sum()), int((pos > bp).sum())
    return out


def label(prefix, field):
    return 'mr_%s_%s' % (prefix, field)


def registry_rows():
    """(label, family, kind, reference column in V1_MOMENTS): one row for every name, the order fixed once"""
    rows = []
    for p in PREFIXES:
        rows += [(label(p, c), 'market', 'whole', '%s.%s' % (p, c)) for c in SUM_INTS]
        rows += [(label(p, c), 'market', 'float', '%s.%s' % (p, c)) for c in SUM_NUMS]
        rows += [(label(p, c), 'market', 'word', '%s.%s' % (p, c)) for c in SUM_WORDS]
    rows += [(label('range', c), 'market', 'whole', 'range.' + c) for c in ('n_unusual', 'n_unusual_elig')]
    rows += [(label('spread', c), 'market', 'whole', 'spread.' + c) for c in ('n', 'n_wider', 'n_narrower')]
    rows += [(label('spread', c), 'market', 'float', 'spread.' + c) for c in ('wider_median', 'median')]
    rows += [(label('depth', c), 'market', 'whole', 'depth.' + c) for c in ('n_thin', 'n_thin_elig')]
    for s in ('forced_s', 'forced_l'):
        rows += [(label(s, 'n_eligible'), 'market', 'whole', s + '.n_eligible'), (label(s, 'n_hit'), 'market', 'whole', s + '.n_hit'), (label(s, 'hit'), 'market', 'float', s + '.hit')]
        for c in MAG_FIELDS:
            rows.append((label(s, c), 'market', 'float' if c in ('bp', 'magnitude', 'ref_median', 'zero_share') else 'whole', '%s.%s' % (s, c)))
    rows.append(('mr_btc_24h', 'market', 'float', 'BT1'))
    for p in PRIOR_OF:
        col = 'BT1' if p == 'BT1' else p + '.trim3_mean'
        for c in PRIOR_FIELDS:
            rows.append(('mr_prior_%s_%s' % (p.lower(), c), 'market', 'float' if c == 'median' else 'whole', 'prior.%s.%s' % (col, 'prior_median' if c == 'median' else c)))
    return rows


def day_readings(W, coins, fund_col, minutes=None):
    """every coin reading of one day at 1,440 minutes -> {label: (1440,)}, {label: words}. W: the arrays of D-2, D-1, D over D's roster (columns 2880 + k = minute k of D). minutes: only those minutes of D, same answers, each array that long, reading nothing after the last of them"""
    first = 2 * M; last = 3 * M; n_c = len(coins); out = {}; words = {}; ks = np.arange(M) if minutes is None else np.asarray(minutes, int); N = len(ks); cols = None
    if minutes is not None:                                            # keep only the columns a minute's look-backs reach
        cut = first + int(ks.min()) - REACH; W = {k: None if v is None else v[:, cut:first + int(ks.max()) + 1] for k, v in W.items()}; first -= cut; cols = first + ks; fund_col = fund_col[:, ks]
    mid = np.where(W['MID'] > 0, W['MID'], np.nan); j_all = first + ks
    P1, P0 = W['MID'][:, j_all], W['MID'][:, j_all - LAG24]
    with np.errstate(invalid='ignore', divide='ignore'):
        good = np.isfinite(P1) & np.isfinite(P0) & (P1 > 0) & (P0 > 0)
        moves = np.where(good, np.round(100.0 * (P1 / np.where(good, P0, 1.0) - 1.0), 6), np.nan)
    rng = range_series(mid); dep5 = median5_series(W['TOP']); depth = coin_ratios(W['TOP'], columns=cols)
    Vt, V0 = W['V'][:, j_all], W['V'][:, j_all - LAG24]; ok = np.isfinite(Vt) & np.isfinite(V0) & (V0 > 0)
    oi = np.full(Vt.shape, np.nan)
    with np.errstate(invalid='ignore', divide='ignore'):
        q = 100.0 * (W['Q'][:, j_all] / W['Q'][:, j_all - LAG24] - 1.0)
    oi[ok] = q[ok]
    src = {'move': moves, 'hour': W['R1H'][:, j_all], 'range': rng[:, j_all], 'depth': depth, 'oi': oi, 'fund': fund_col}
    for p in PREFIXES:
        for c in SUM_INTS + SUM_NUMS:
            out[label(p, c)] = np.full(N, np.nan)
        for c in SUM_WORDS:
            words[label(p, c)] = [''] * N
        for k in range(N):
            r = summary(src[p][:, k], coins, 10 if p == 'fund' else 6)
            for c in SUM_INTS + SUM_NUMS:
                out[label(p, c)][k] = r[c]
            for c in SUM_WORDS:
                words[label(p, c)][k] = r[c]
    out[label('range', 'n_unusual')], out[label('range', 'n_unusual_elig')] = [x.astype(float) for x in own_rank_counts(rng, 16, 90, True, columns=cols)]
    out[label('depth', 'n_thin')], out[label('depth', 'n_thin_elig')] = [x.astype(float) for x in own_rank_counts(dep5, W5, 10, False, columns=cols)]
    sp = coin_ratios(2.0 * W['COST'] * mid / 1e4, columns=cols); n_ok = np.isfinite(sp).sum(0).astype(float)
    with np.errstate(invalid='ignore'):
        wider = sp > WIDER; narrower = sp < 2.0 - WIDER
    wm = np.full(N, np.nan); md = np.full(N, np.nan)
    for k in range(N):
        g = sp[:, k]; g = g[np.isfinite(g)]; w = g[g > WIDER]
        if len(w):
            wm[k] = float(np.median(w))
        if len(g) >= MIN_COINS:
            md[k] = float(np.median(g))
    out.update({label('spread', 'n'): n_ok, label('spread', 'n_wider'): wider.sum(0).astype(float), label('spread', 'n_narrower'): narrower.sum(0).astype(float), label('spread', 'wider_median'): wm, label('spread', 'median'): md})
    for s, key in (('forced_s', 'SU'), ('forced_l', 'LU')):
        ne, nh, hh = np.zeros(N), np.zeros(N), np.full(N, np.nan)
        if W[key] is not None:
            for k, j in enumerate(j_all):
                ne[k], nh[k], hh[k] = hit_of(W[key][:, j - W5 + 1:j + 1])
        out[label(s, 'n_eligible')], out[label(s, 'n_hit')], out[label(s, 'hit')] = ne, nh, hh
    used = np.isfinite(W['V']); NC = used.sum(0); MO = np.where(used.any(0), np.where(used, W['V'], 0.0).sum(0), np.nan)
    bps = {}
    for s, key in (('forced_l', 'LU'), ('forced_s', 'SU')):
        x = W[key]; bp = np.full(N, np.nan)
        if x is not None:
            fin = np.isfinite(x); one = np.where(fin.sum(0) > 0, np.where(fin, x, 0.0).sum(0), np.nan)
            for k, j in enumerate(j_all):
                w = one[j - W5 + 1:j + 1]; g = np.isfinite(w); mo = MO[j - W5]; nc = int(NC[j - W5])
                if g.any() and int(fin[:, j - W5 + 1:j + 1].any(1).sum()) >= MIN_COINS and nc >= MIN_COINS and np.isfinite(mo) and mo > 0:
                    bp[k] = float(w[g].sum()) / mo * 1e4
        bps[s] = bp
    bi = coins.index('BTC') if 'BTC' in coins else None; bt = np.full(N, np.nan)
    if bi is not None:
        p1, p0 = W['MID'][bi, j_all], W['MID'][bi, j_all - LAG24]; g = np.isfinite(p1) & np.isfinite(p0) & (p1 > 0) & (p0 > 0)
        bt[g] = 100.0 * (p1[g] / p0[g] - 1.0)
    out['mr_btc_24h'] = bt
    return out, words, bps


def sampled(out, bps, minutes=None):
    """what a later day's references read: the readings at the 15 minute marks, at their published decimals. minutes: the minutes these arrays hold; a mark outside them is empty, 96 long all the same"""
    marks = np.arange(0, M, 15); h = {}; at = np.arange(M) if minutes is None else np.asarray(minutes, int)
    def of(x, f):
        o = np.full(96, np.nan)
        for q, k in zip(at, x):
            if q % 15 == 0 and k == k:
                o[q // 15] = f(k)
        return o
    for p in PRIOR_OF:
        x = out['mr_btc_24h'] if p == 'BT1' else out[label(p, 'trim3_mean')]; h[p] = of(x, round_text(10 if p == 'fund' else 6))
    for s in bps:
        h[s] = of(bps[s], six)
    return h


def with_references(out, bps, day0, hist_days, hist, ref_first=None, minutes=None):
    """adds mr_prior_* and the forced size names. hist_days: the earlier days in order, hist: their sampled() dicts then today's. ref_first: read no reference before this second (only to compare with a run whose grid began there). minutes: the minutes the arrays hold; today's marks in hist may be empty from the first of them on"""
    ts = np.concatenate([d0 + 60 * np.arange(0, M, 15) for d0 in hist_days] + [day0 + 60 * np.arange(0, M, 15)]).astype(np.int64)
    keep = np.ones(len(ts), bool) if ref_first is None else ts >= ref_first; ts = ts[keep]
    tm = day0 + 60 * (np.arange(M) if minutes is None else np.asarray(minutes, int)); N = len(tm)
    for p in PRIOR_OF:
        vals = np.concatenate([h[p] for h in hist])[keep]; lab = 'mr_prior_%s_' % p.lower(); now = out['mr_btc_24h'] if p == 'BT1' else out[label(p, 'trim3_mean')]; f = round_text(10 if p == 'fund' else 6)
        res = {c: np.full(N, np.nan) for c in PRIOR_FIELDS}
        for k in range(N):
            r = prior(ts, vals, int(tm[k]), f(now[k]) if now[k] == now[k] else np.nan)
            for c in PRIOR_FIELDS:
                res[c][k] = r[c]
        for c in PRIOR_FIELDS:
            out[lab + c] = res[c]
    for s in bps:
        vals = np.concatenate([h[s] for h in hist])[keep]; res = {c: np.full(N, np.nan) for c in MAG_FIELDS}
        for k in range(N):
            x = bps[s][k]; r = magnitude(six(x) if x == x else np.nan, int(tm[k]), ts, vals)
            for c in MAG_FIELDS:
                res[c][k] = r[c]
        for c in MAG_FIELDS:
            out[label(s, c)] = res[c]
    return out
