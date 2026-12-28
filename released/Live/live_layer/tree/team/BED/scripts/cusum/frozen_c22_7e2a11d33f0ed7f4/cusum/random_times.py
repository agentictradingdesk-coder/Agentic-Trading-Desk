"""L4 RANDOM TIMES (BED, 15 Oct 2026, code c4; NEW_ALARMS_DEFS_V1 5, EDGE1 (b) (c), KILL 06:20:09Z and 06:34:24Z): for one coin's 3 s closes.
THE MINUTE GRID: minute ends M (UTC s, multiples of 60); p(M) = log of the last close with t_last <= M (none yet: no value).
SWING (the bench's prior-hour volatility, volbench null.prior_hour_vol, one definition): the standard deviation of the last 60 one-minute
  moves of p (at least 30 present), the minute's own move included.
SWING THIRD of a minute of UTC day D: 1, 2, 3 by the 33.3 and 66.7 percentiles of the swing over the minutes of the 7 WHOLE days D-7 to
  D-1 (all 7 present in the data, else NO_SCALE: the minute is never matched) (bench S3, KILL test 4 v2).
START HOUR / START DAY of a minute = the hour and day of the minute's START (M - 60) (bench S4b).
N1 (matched random): minutes of the same coin with start day within +-1 of the signal's, start hour within +-1 (on the 24 h circle), the
  same swing third, no signal of that coin within 30 min (bench B6). K drawn without replacement, seeded; under 5 candidates = UNMATCHED.
N2 (after a similar move, EDGE1 (c), the verdict's second line): minutes of the same coin, start day within +-1, no signal of that coin
  within 30 min, where price already moved at least S in the signal's direction within the 15 min before: d x (p(M) - the opposite
  extreme of p over the minutes M - 15 min .. M) >= S. K drawn, seeded; under 5 = UNMATCHED.
A null moment gets its parent signal's direction d and size S."""
import math
import numpy as np

def minute_grid(ts, px):
    """-> M (minute ends, int s), p (log price at M, NaN before the first close)."""
    ts = np.asarray(ts, float); lp = np.log(np.asarray(px, float))
    m0 = int(math.floor(ts[0] / 60.0)) * 60 + 60; m1 = int(math.floor(ts[-1] / 60.0)) * 60
    M = np.arange(m0, m1 + 1, 60, dtype=np.int64)
    k = np.searchsorted(ts, M, side='right') - 1
    p = np.where(k >= 0, lp[np.maximum(k, 0)], np.nan)
    return M, p

def swing(p):
    r = np.diff(p, prepend=np.nan)
    out = np.full(len(p), np.nan)
    for i in range(len(p)):
        w = r[max(0, i - 59):i + 1]; w = w[~np.isnan(w)]
        if len(w) >= 30:
            out[i] = np.std(w, ddof=1)
    return out

def swing_third(M, sw):
    """third (1, 2, 3 or NaN) per minute, cut points from the 7 whole days before the minute's start day."""
    sday = (M - 60) // 86400; th = np.full(len(M), np.nan)
    for d in np.unique(sday):
        prior = (sday >= d - 7) & (sday < d) & ~np.isnan(sw)
        if len(np.unique(sday[(sday >= d - 7) & (sday < d)])) < 7 or prior.sum() < 60:
            continue
        q1, q2 = np.percentile(sw[prior], [33.3, 66.7]); cur = sday == d
        th[cur & (sw <= q1)] = 1; th[cur & (sw > q1) & (sw <= q2)] = 2; th[cur & (sw > q2)] = 3
    return th

def draw(M, p, th, sig_t, sig_d, sig_S, excl_t=None, K=20, seed=20261015, excl_s=1800, look_s=900, n2_days=1):
    """sig_*: the coin's signals (time t, direction d, size S). -> list per signal: (n1 minutes, n1 candidates, n2 minutes, n2 candidates).
    A signal's own minute = the last minute end at or before t (what is known at t): its start day, start hour and swing third.
    excl_t: the times of ALL the variant's signals on the coin (scored or not) for the 30 min exclusion; default sig_t.
    n2_days: N2's start-day window (+-1 by DEFS; step 4 had 48 of 79 EXHAUSTION unmatched with +-1, so +-3 is offered as a declared cell)."""
    rng = np.random.default_rng(seed)
    sday = (M - 60) // 86400; shour = ((M - 60) % 86400) // 3600
    st = np.sort(np.asarray(sig_t if excl_t is None else excl_t, float))
    if len(st):
        j = np.searchsorted(st, M)
        dl = np.where(j > 0, M - st[np.maximum(j - 1, 0)], np.inf); dr = np.where(j < len(st), st[np.minimum(j, len(st) - 1)] - M, np.inf)
        free = np.minimum(dl, dr) > excl_s
    else:
        free = np.ones(len(M), bool)
    L = look_s // 60
    lo = np.array([np.nanmin(p[max(0, i - L):i + 1]) if not np.all(np.isnan(p[max(0, i - L):i + 1])) else np.nan for i in range(len(p))])
    hi = np.array([np.nanmax(p[max(0, i - L):i + 1]) if not np.all(np.isnan(p[max(0, i - L):i + 1])) else np.nan for i in range(len(p))])
    out = []
    for t, d, S in zip(sig_t, sig_d, sig_S):
        i = int(np.searchsorted(M, t, side='right')) - 1          # the signal's minute: the last minute end at or before t
        i = max(i, 0); sd = sday[i]; sh = shour[i]
        near = free & (np.abs(sday - sd) <= 1)
        dh = np.abs(shour - sh); dh = np.minimum(dh, 24 - dh)
        c1 = np.flatnonzero(near & (dh <= 1) & (th == th[i])) if th[i] == th[i] else np.array([], int)
        mv = d * (p - lo) if d == 1 else d * (p - hi)
        c2 = np.flatnonzero(free & (np.abs(sday - sd) <= n2_days) & (mv >= S))
        n1 = rng.choice(c1, min(K, len(c1)), replace=False) if len(c1) >= 5 else np.array([], int)
        n2 = rng.choice(c2, min(K, len(c2)), replace=False) if len(c2) >= 5 else np.array([], int)
        out.append((M[n1], len(c1), M[n2], len(c2)))
    return out
