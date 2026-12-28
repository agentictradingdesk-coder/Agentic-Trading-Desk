"""KEYS_NEAR (BED's ruling 21:34:17Z 15 Oct 2026, N2's owner; built by EDGE1 for BED to adopt, as keys.py). draw_keys_near: c4's
draw() on stored keys (keys.draw_keys) with N2 CHANGED, N1 as before:
  N2 = the K minutes NEAREST in size to the signal's own move S: |ln(mv / S)| smallest, inside [S / band, band x S] (band 1.1; 1.25
       only if BED's declared fallback is called, more than 10% of moments with too few N2), the same side, the day window +-n2_days,
       the exclusion; a signal with fewer than 5 candidates in the band gets no N2 (the 5-candidate floor); ties by time order (the
       earlier minute first); the chosen minutes returned nearest first (TREE's test_n2_nearest_tree). S = 0 takes the minutes with mv = 0 exactly; S not a number,
       none. N1 lists equal keys.draw_keys' on every signal: after N1, the old N2 draw (mv >= S) is made and thrown away, so the
       random stream advances as before (BED 21:53:36Z; TREE's Q9).
Why (EDGE1 12673, 12676; BED 21:34:17Z): N2 with mv >= S moved more than the moment, so N2 read high and every ratio low (x0.81 at
x1.0). keys.py is NOT changed (PRICE STATE's builds pin it; RD8's known answer K1 keeps the old rule through keys.draw_keys)."""
import numpy as np


def _near(mv, S, band, K):
    """indices (into mv) of the K nearest in size inside the band, nearest first, ties by index; [] under 5 candidates"""
    if not (S == S):
        return np.array([], int), 0
    if S > 0:
        ok = (mv >= S / band) & (mv <= S * band)
    else:
        ok = mv == S
    c = np.flatnonzero(ok)
    if len(c) < 5:
        return np.array([], int), len(c)
    with np.errstate(divide='ignore', invalid='ignore'):
        dist = np.where(mv[c] == S, 0.0, np.abs(np.log(mv[c] / S)))
    order = np.lexsort((c, dist))
    return c[order[:K]], len(c)


def draw_keys_near(M, p, th, lo, hi, sig_t, sig_d, sig_S, excl_t=None, K=20, seed=20261015, excl_s=1800, n2_days=1, band=1.1):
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
        i = int(np.searchsorted(M, t, side='right')) - 1
        i = max(i, 0); sd = sday[i]; sh = shour[i]
        near = free & (np.abs(sday - sd) <= 1)
        dh = np.abs(shour - sh); dh = np.minimum(dh, 24 - dh)
        c1 = np.flatnonzero(near & (dh <= 1) & (th == th[i])) if th[i] == th[i] else np.array([], int)
        mv = d * (p - lo) if d == 1 else d * (p - hi)
        pool = np.flatnonzero(free & (np.abs(sday - sd) <= n2_days))
        sel, n2c = _near(mv[pool], S, band, K)
        n1 = rng.choice(c1, min(K, len(c1)), replace=False) if len(c1) >= 5 else np.array([], int)
        c2_old = pool[mv[pool] >= S]                                                  # BED 21:53:36Z: burn the old N2 draw, unused,
        if len(c2_old) >= 5:                                                          # so every N1 list = keys.draw_keys' (one stream)
            rng.choice(c2_old, min(K, len(c2_old)), replace=False)
        out.append((M[n1], len(c1), M[pool[sel]], n2c))
    return out
