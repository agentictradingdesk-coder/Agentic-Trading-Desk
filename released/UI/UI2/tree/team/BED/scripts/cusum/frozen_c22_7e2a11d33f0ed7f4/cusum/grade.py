"""L5 GRADE (BED, 15 Oct 2026, code c4; NEW_ALARMS_CUSUM_PLAN_V2 E): shares and lifts with resampled bands.
A UNIT is one coin-day (the 3 s data's natural block; with few days the bench's whole-day resampling has too few units: said on the card).
For a claimed outcome k (EXHAUSTION claims COMES_BACK, IGNITION claims GOES_ON): share = k / (GOES_ON + COMES_BACK + NEITHER) (CUT and
UNMATCHED not counted); lift = signal share / null share; band = 2.5 and 97.5 percentiles of the lift over 2,000 draws of units with
replacement (seed fixed); head to head = (lift of A) - (lift of B) on the SAME draws, its band.
WP2 change (2) (EDGE1's proposed edition for BED, 15 Oct 2026, on the owner's word 17:03 Berlin): ratio_band() moved in from steps R4 to
R9 (their six inline copies are one text): the ratio of means and its band by whole units, at 1 - 0.05/B (Bonferroni), band_draws(B)
draws (2,000 x B, at least 20,000 above 99%; LAB_ARCH C5, R-ENG-4); for B = 1 the same bits as the inline copy. The unit is the caller's
(coin-day or whole day: the keys of fu and nu). Every other function here is unchanged."""
import numpy as np
VALID = ('GOES_ON', 'COMES_BACK', 'NEITHER')

def counts(rows, k):
    """rows: [(unit, outcome)] -> {unit: (n_k, n_valid)}."""
    out = {}
    for u, o in rows:
        if o in VALID:
            a, b = out.get(u, (0, 0)); out[u] = (a + (o == k), b + 1)
    return out

def share(c):
    a = sum(x[0] for x in c.values()); b = sum(x[1] for x in c.values())
    return (a / b if b else None), b

def lifts(units, cs, cn, draws=2000, seed=20261015):
    """point lift and the draws' lifts for signal counts cs and null counts cn over the unit list."""
    U = list(units); rng = np.random.default_rng(seed)
    if not U:
        return np.nan, np.full(draws, np.nan)
    S = np.array([cs.get(u, (0, 0)) for u in U], float); N = np.array([cn.get(u, (0, 0)) for u in U], float)
    def lift(ix):
        s = S[ix].sum(0); n = N[ix].sum(0)
        return (s[0] / s[1]) / (n[0] / n[1]) if s[1] > 0 and n[1] > 0 and n[0] > 0 else np.nan
    point = lift(np.arange(len(U)))
    dr = np.array([lift(rng.integers(0, len(U), len(U))) for _ in range(draws)])
    return point, dr

def diffs(units, cs, cn, draws=2000, seed=20261015):
    """c6 (M2, the directional readout): point and draws of (signal share) - (null share), on the same unit draws as lifts (same seed)."""
    U = list(units); rng = np.random.default_rng(seed)
    if not U:
        return np.nan, np.full(draws, np.nan)
    S = np.array([cs.get(u, (0, 0)) for u in U], float); N = np.array([cn.get(u, (0, 0)) for u in U], float)
    def df(ix):
        s = S[ix].sum(0); n = N[ix].sum(0)
        return s[0] / s[1] - n[0] / n[1] if s[1] > 0 and n[1] > 0 else np.nan
    point = df(np.arange(len(U)))
    dr = np.array([df(rng.integers(0, len(U), len(U))) for _ in range(draws)])
    return point, dr

def balanced_diffs(units, ts, tn, draws=2000, seed=20261015):
    """c7 (M2 v2, BED 07:0xZ): the BALANCED hit rate of a call, (hits among true GOES_ON / true GOES_ON + hits among true COMES_BACK /
    true COMES_BACK) / 2, so a call that always says one thing scores 0.5 whatever the outcome mix; ts, tn: {unit: (hit_on, n_on, hit_back,
    n_back)} for signals and nulls -> point and draws of (signals' balanced) - (nulls' balanced), on the same unit draws as lifts."""
    U = list(units); rng = np.random.default_rng(seed)
    if not U:
        return np.nan, np.full(draws, np.nan)
    S = np.array([ts.get(u, (0, 0, 0, 0)) for u in U], float); N = np.array([tn.get(u, (0, 0, 0, 0)) for u in U], float)
    def bal(x):
        return (x[0] / x[1] + x[2] / x[3]) / 2 if x[1] > 0 and x[3] > 0 else np.nan
    def df(ix):
        return bal(S[ix].sum(0)) - bal(N[ix].sum(0))
    point = df(np.arange(len(U)))
    dr = np.array([df(rng.integers(0, len(U), len(U))) for _ in range(draws)])
    return point, dr

def balanced(t):
    """{unit: (hit_on, n_on, hit_back, n_back)} -> the pooled balanced hit rate (None when a side is empty)."""
    x = np.array(list(t.values()), float).sum(0) if t else np.zeros(4)
    return (x[0] / x[1] + x[2] / x[3]) / 2 if x[1] > 0 and x[3] > 0 else None

def band(dr):
    return [float(np.nanpercentile(dr, 2.5)), float(np.nanpercentile(dr, 97.5))] if np.isfinite(dr).any() else [None, None]

def band_draws(B=1):
    """the draws for a band at 1 - 0.05/B: 2,000 x B, and at least 20,000 when the level is above 99%."""
    B = int(B)
    return max(2000 * B, 20000) if 1 - 0.05 / B > 0.99 else 2000 * B

def ratio_band(fu, nu, units, B=1, draws=None, seed=20261015):
    """fu, nu: unit -> [sum, n]; the ratio of means and its band at 1 - 0.05/B by whole units (the units' draws, with replacement).
    For B = 1, draws 2,000 and seed 20261015 it is steps R4 to R9's inline ratio_band, bit for bit."""
    draws = band_draws(B) if draws is None else int(draws)
    q = 0.05 / B / 2
    U = [u for u in units if u in fu or u in nu]; rng = np.random.default_rng(seed)
    A = np.array([fu.get(u, [0.0, 0])[0] for u in U]); An = np.array([fu.get(u, [0.0, 0])[1] for u in U])
    Bs = np.array([nu.get(u, [0.0, 0])[0] for u in U]); Bn = np.array([nu.get(u, [0.0, 0])[1] for u in U])
    pt = (A.sum() / An.sum()) / (Bs.sum() / Bn.sum()) if An.sum() and Bn.sum() and Bs.sum() else float('nan')
    out = []
    for _ in range(draws):
        ix = rng.integers(0, len(U), len(U)); a_, an_, b_, bn_ = A[ix].sum(), An[ix].sum(), Bs[ix].sum(), Bn[ix].sum()
        out.append((a_ / an_) / (b_ / bn_) if an_ and bn_ and b_ else np.nan)
    out = np.array(out, float)
    if B == 1:
        lo_p, hi_p = 2.5, 97.5
    else:
        lo_p, hi_p = 100 * q, 100 * (1 - q)
    return pt, (float(np.nanpercentile(out, lo_p)), float(np.nanpercentile(out, hi_p))) if np.isfinite(out).any() else (None, None)
