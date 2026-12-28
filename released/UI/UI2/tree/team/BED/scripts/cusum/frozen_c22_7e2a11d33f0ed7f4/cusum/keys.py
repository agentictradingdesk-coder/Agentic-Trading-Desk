"""KEYS (WP2 change (3); EDGE1's proposed module for BED, 15 Oct 2026, on the owner's word 17:03 Berlin). draw() on stored keys.
random_times.py (c4 490aa62f) is NOT changed: RD9's pin (cusum_check.RD9_PIN) and gate 3's pin (PIN_R14_PROOF 44dbeff5) hold it.
  extremes_15m(p, look_s): the 15 min low and high of p at each minute (nanmin, nanmax over p[i - L : i + 1]; NaN when all are NaN):
                           the two lines c4's draw() computes inline, the very expressions, so PRICE STATE stores exactly them.
  draw_keys(M, p, th, lo, hi, ...): c4's draw() with lo and hi given (read from PRICE STATE) instead of computed. Its body is c4's
                           draw body less those two lines: a second copy until BED folds draw() onto it after gate 3 (c22), held equal
                           to draw() signal for signal by EDGE1's test (3b) and EDGE2's TP2 (3)."""
import numpy as np


def extremes_15m(p, look_s=900):
    L = look_s // 60
    lo = np.array([np.nanmin(p[max(0, i - L):i + 1]) if not np.all(np.isnan(p[max(0, i - L):i + 1])) else np.nan for i in range(len(p))])
    hi = np.array([np.nanmax(p[max(0, i - L):i + 1]) if not np.all(np.isnan(p[max(0, i - L):i + 1])) else np.nan for i in range(len(p))])
    return lo, hi


def draw_keys(M, p, th, lo, hi, sig_t, sig_d, sig_S, excl_t=None, K=20, seed=20261015, excl_s=1800, n2_days=1):
    """c4's draw() on stored keys: th (the swing third), lo and hi (extremes_15m) given. The same list per signal as draw()."""
    rng = np.random.default_rng(seed)
    sday = (M - 60) // 86400; shour = ((M - 60) % 86400) // 3600
    st = np.sort(np.asarray(sig_t if excl_t is None else excl_t, float))
    if len(st):
        j = np.searchsorted(st, M)
        dl = np.where(j > 0, M - st[np.maximum(j - 1, 0)], np.inf); dr = np.where(j < len(st), st[np.minimum(j, len(st) - 1)] - M, np.inf)
        free = np.minimum(dl, dr) > excl_s
    else:
        free = np.ones(len(M), bool)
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
