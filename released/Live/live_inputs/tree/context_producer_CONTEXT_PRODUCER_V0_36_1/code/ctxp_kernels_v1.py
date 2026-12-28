# why: team/RESEARCH/plans/PLAN_CONTEXT_PRODUCER_20261101.md
"""ctxp_kernels_v1.py (CTXPROD, 1 Nov 2026): the pure arithmetic of the Context producer X1.CTXP. No file, no clock, no reader here.
Every kernel takes arrays on one minute-end timeline (index j = minutes since the window's first 00:00 UTC; NaN = absent, never 0) and the
minute indexes j to answer for; it reads only indexes <= j. Formulas are the playgrounds' (source of truth, PROMPT_BUILDER_CONTEXT_PRODUCER_V1):
trend_v1.py ebdbf9cdf724ed1a, liq5_v1.py 4abefe3f36ce99ff, oi_v1.py acd557a005b6c9d5, oi_v2.py 19489c270f3d714d, mkt_v1_1.py cf7e84b59b893d45,
mc_v16.py 476abaf2776e8901. tests/test_ctxp_kernels_v1.py holds hand-worked answers and the old-against-new comparison."""
import numpy as np

M = 1440
W5 = 5                     # minute ends j-4 .. j = (m - 300, m]
HMIN = 1439                # history minute ends j-1439 .. j-1 = (m - 24 h, m)
HFLOOR = 720               # the lab's THIN_HISTORY floor
VOL_MIN_DAYS = 10
ROLL_MIN = 1368            # the all-moves spread needs 95 percent of its 1,440 moves known
MAX_AGE_S = 900            # the oldest OI or close a coin may carry into the market sum
TREND = (('6h', 360, 1.0), ('24h', 1440, 2.0), ('7d', 10080, 5.0))   # thresholds in pct: dirty and hypothetical (trend_v1), kept: V1.6 froze on them


def take(x, idx):
    """x at idx, NaN outside the array; a negative index never wraps"""
    idx = np.asarray(idx, np.int64)
    ok = (idx >= 0) & (idx < len(x))
    out = np.full(idx.shape, np.nan)
    out[ok] = x[idx[ok]]
    return out


def lag_of(x, j, lag):
    if lag < 0:
        raise ValueError('lag %d < 0 reads after the minute: forbidden' % lag)
    return take(x, np.asarray(j, np.int64) - lag)


def sum5(x, j):
    """the sum over the 5 minute ends j-4 .. j that have a value, and their count; NaN when none (0 = data and no liquidation)"""
    v = take(x, np.asarray(j, np.int64)[:, None] + np.arange(-(W5 - 1), 1)[None, :])
    n = np.isfinite(v).sum(1)
    return np.where(n > 0, np.where(np.isfinite(v), v, 0.0).sum(1), np.nan), n


def med5(x, j):
    """the median over the 5 minute ends j-4 .. j that have a value, and their count; NaN when none"""
    v = take(x, np.asarray(j, np.int64)[:, None] + np.arange(-(W5 - 1), 1)[None, :])
    n = np.isfinite(v).sum(1); out = np.full(len(v), np.nan)
    if (n > 0).any():
        out[n > 0] = np.nanmedian(v[n > 0], axis=1)
    return out, n


def hist_med(x, j, chunk=2048):
    """the median and count of x over the history minute ends j-1439 .. j-1, the minute j itself not in it"""
    j = np.asarray(j, np.int64); out = np.full(len(j), np.nan); cnt = np.zeros(len(j), np.int64)
    for a in range(0, len(j), chunk):
        jj = j[a:a + chunk]
        v = take(x, jj[:, None] + np.arange(-HMIN, 0)[None, :])
        n = np.isfinite(v).sum(1); tmp = np.full(len(jj), np.nan)
        if (n > 0).any():
            tmp[n > 0] = np.nanmedian(v[n > 0], axis=1)
        out[a:a + len(jj)] = tmp; cnt[a:a + len(jj)] = n
    return out, cnt


def ratio_floor(num, den, n):
    """num / den where both are values, den > 0 and the history holds at least 720 values; else NaN"""
    with np.errstate(invalid='ignore', divide='ignore'):
        ok = np.isfinite(num) & np.isfinite(den) & (den > 0) & (n >= HFLOOR)
        return np.where(ok, num / np.where(ok, den, 1.0), np.nan)


def trend(mid, rost, have, btc_i, j, H, T):
    """mid (coins, N), rost (days, coins) bool, have (days,) bool, btc_i the BTC row or None, j the minutes, H minutes, T pct -> n, btc, med,
    down, up, below0. A move is rounded to 6 decimals before it is compared or taken a median of, as trend_v1."""
    j = np.asarray(j, np.int64); di = j // M; j0 = j - H; ok0 = j0 >= 0
    P1 = mid[:, j].T; P0 = np.full(P1.shape, np.nan); P0[ok0] = mid[:, j0[ok0]].T
    with np.errstate(invalid='ignore', divide='ignore'):
        good = np.isfinite(P1) & np.isfinite(P0) & (P1 > 0) & (P0 > 0)
        mv = np.where(good, np.round(100.0 * (P1 / np.where(good, P0, 1.0) - 1.0), 6), np.nan)
    v = good & rost[di]; X = np.where(v, mv, np.nan); n = v.sum(1); rows = n > 0
    nan = np.full(len(j), np.nan); med, down, up, below0 = nan.copy(), nan.copy(), nan.copy(), nan.copy()
    if rows.any():
        Xr = X[rows]; nr = n[rows].astype(float)
        with np.errstate(invalid='ignore'):
            med[rows] = np.nanmedian(Xr, axis=1)
            down[rows] = (Xr <= -T).sum(1) / nr
            up[rows] = (Xr >= T).sum(1) / nr
            below0[rows] = (Xr < 0).sum(1) / nr
    btc = mv[:, btc_i] if btc_i is not None else nan.copy()
    return {'n': np.where(have[di], n.astype(float), np.nan), 'btc': btc, 'med': med, 'down': down, 'up': up, 'below0': below0}


def compound(r):
    """(n, k) pct moves -> the pct move of all of them in a row; NaN if any is missing"""
    r = np.asarray(r, float); ok = np.isfinite(r).all(1); out = np.full(r.shape[0], np.nan)
    out[ok] = 100.0 * (np.prod(1.0 + r[ok] / 100.0, axis=1) - 1.0)
    return out


def btc_7d_compound(daily, j):
    return compound(np.column_stack([lag_of(daily, j, M * k) for k in range(7)]))


def vol_num(hourly, j):
    """std (ddof 0) of the 24 hourly moves at lags 0, 60, .., 1380; NaN unless all 24 are known. Lag order is the playground's."""
    x = np.column_stack([lag_of(hourly, j, 60 * k) for k in range(24)])
    ok = np.isfinite(x).all(1); out = np.full(len(x), np.nan)
    out[ok] = np.std(x[ok], axis=1)
    return out


def vol_parts(hourly, j, min_days=VOL_MIN_DAYS):
    """(num, den, days): den = the median over d = 1..30 of num at j - 1440 d; a day counts only with all 24 known; NaN under 10 days.
    num at every minute of the window is computed once (j - 1440 d reads it)."""
    j = np.asarray(j, np.int64); now = vol_num(hourly, j)
    past = np.full((len(j), 30), np.nan)
    for d in range(1, 31):
        past[:, d - 1] = vol_num(hourly, j - M * d)
    cnt = np.isfinite(past).sum(1); med = np.full(len(j), np.nan); k = cnt >= min_days
    if k.any():
        med[k] = np.nanmedian(past[k], axis=1)
    return now, med, cnt.astype(float)


def roll_all(x2):
    """x2: (2 x 1440,) of known moves, the day before then the day. For each minute of the day: the std (ddof 0) of the known values among the last 1,440 minutes, and how many are known; NaN under
    1,368 known (95 percent; STRATEGY's rule, bgvol_replay_v1 roll_std). Summed window by window, so a day's value does not depend on where a run began (roll_std's running sums do, by float rounding)."""
    w = np.lib.stride_tricks.sliding_window_view(np.asarray(x2, float), M)[1:]
    ok = np.isfinite(w); z = np.where(ok, w, 0.0); n = ok.sum(1)
    a, b = z.sum(1), (z * z).sum(1); out = np.full(len(w), np.nan); good = n >= ROLL_MIN
    out[good] = np.sqrt(np.maximum(b[good] / n[good] - (a[good] / n[good]) ** 2, 0.0))
    return out, n.astype(float)


def den_past(past):
    """past: (n, 30), the value at the same minute on each of the 30 days before -> the median with at least 10 known, and the day count"""
    cnt = np.isfinite(past).sum(1); med = np.full(len(past), np.nan); k = cnt >= VOL_MIN_DAYS
    if k.any():
        med[k] = np.nanmedian(past[k], axis=1)
    return med, cnt.astype(float)


def count_window(hole, j, W):
    """hole (N,) bool; the hole minutes among the W minute ends j-W+1 .. j, by running count; a window reaching before index 0 reads only what exists"""
    c = np.concatenate([[0], np.cumsum(hole)]); j = np.asarray(j, np.int64)
    return (c[j + 1] - c[np.maximum(j - W + 1, 0)]).astype(float)


def div0(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); ok = np.isfinite(b) & (b != 0)
    return np.where(ok, a / np.where(ok, b, 1.0), np.nan)


def usdc_holes(A, U, u_nofile):
    """one side, (coins, N): a coin-minute whose all-contract value exists, whose USDC value does not, and whose USDC reason at THAT minute is
    not NO_FILE. oi_v2 asked instead 'any USDC value on this UTC day', which reads later minutes of the day (CTXPROD finding, census J20265656:
    6 coin-minutes on 3 days of Sep-Feb differ). -> holes (bool)"""
    return np.isfinite(A) & ~np.isfinite(U) & ~u_nofile


def usdt_market(A, U, holes):
    """one side of one day: (market USDT sum per minute, NaN where no coin has a USDT part; valued mask per coin). a USDC value that is absent
    subtracts 0 (no contract); a hole leaves the coin out of that minute. The order of the two sums is oi_v2's."""
    fin, fu = np.isfinite(A), np.isfinite(U)
    val = fin & ~holes
    usdc = np.where(fin & fu, U, 0.0)
    n = val.sum(0)
    return np.where(n > 0, np.where(val, A, 0.0).sum(0) - np.where(val, usdc, 0.0).sum(0), np.nan), val


def coins_any5(val, j):
    """val (coins, N) bool: per minute j the coins valued in at least one of j-4 .. j, truncated at index 0"""
    C, N = val.shape
    cs = np.zeros((C, N + 1), np.int32); cs[:, 1:] = np.cumsum(val, axis=1, dtype=np.int32)
    j = np.asarray(j, np.int64); lo = np.maximum(j - (W5 - 1), 0)
    return ((cs[:, j + 1] - cs[:, lo]) > 0).sum(0).astype(float)


def market_oi(OI, OIA, PX, ROS, max_age=MAX_AGE_S):
    """(coins, N) -> Q, P, V, AGE per coin and MO, NC, AG for the market. As-of: the latest OI and close at or before each minute end, both at
    most max_age seconds old, the coin in that day's roster. The OI age = 60 x the minutes carried + the row age a."""
    C, N = OI.shape; ar = np.arange(N)
    with np.errstate(invalid='ignore'):
        vo = np.isfinite(OI) & (OI >= 0); vp = np.isfinite(PX) & (PX > 0)
    lo = np.maximum.accumulate(np.where(vo, ar[None, :], -1), axis=1); lp = np.maximum.accumulate(np.where(vp, ar[None, :], -1), axis=1)
    loc = np.where(lo >= 0, lo, 0); lpc = np.where(lp >= 0, lp, 0)
    age = 60.0 * (ar[None, :] - loc) + np.take_along_axis(OIA, loc, axis=1)
    with np.errstate(invalid='ignore'):
        ok = ROS & (lo >= 0) & (lp >= 0) & (age <= max_age) & (60.0 * (ar[None, :] - lpc) <= max_age)
    Q = np.where(ok, np.take_along_axis(OI, loc, axis=1), np.nan); P = np.where(ok, np.take_along_axis(PX, lpc, axis=1), np.nan)
    AGE = np.where(ok, age, np.nan); V = Q * P; used = np.isfinite(V); NC = used.sum(0)
    MO = np.where(NC > 0, np.where(used, V, 0.0).sum(0), np.nan)
    AG = np.where(NC > 0, np.where(used, AGE, -np.inf).max(0), np.nan)
    CLOSE = np.where(ok, 60.0 * (ar[None, :] - lpc), np.nan)
    AGC = np.where(NC > 0, np.where(used, np.maximum(AGE, CLOSE), -np.inf).max(0), np.nan)
    return {'Q': Q, 'P': P, 'V': V, 'AGE': AGE, 'MO': MO, 'NC': NC.astype(float), 'AG': AG, 'CLOSE': CLOSE, 'AGC': AGC}


def bp(num, den):
    with np.errstate(invalid='ignore', divide='ignore'):
        ok = np.isfinite(num) & np.isfinite(den) & (den > 0)
        return np.where(ok, num / np.where(ok, den, 1.0) * 1e4, np.nan)


def oi_change(K, j, lag):
    """over the coins counted at BOTH ends only: pct change of the OI dollars, pct change at the earlier close (positions alone), coins"""
    j = np.asarray(j, np.int64); jj = j - lag; ok = jj >= 0; j0 = np.where(ok, jj, 0)
    Vt, V0 = K['V'][:, j], K['V'][:, j0]
    both = np.isfinite(Vt) & np.isfinite(V0) & ok[None, :]
    n = both.sum(0)
    num = np.where(both, Vt, 0.0).sum(0); den = np.where(both, V0, 0.0).sum(0)
    qn = np.where(both, K['Q'][:, j] * K['P'][:, j0], 0.0).sum(0)
    good = (n > 0) & (den > 0)
    with np.errstate(invalid='ignore', divide='ignore'):
        d = np.where(good, den, 1.0)
        return np.where(good, 100.0 * (num / d - 1.0), np.nan), np.where(good, 100.0 * (qn / d - 1.0), np.nan), n.astype(float)
