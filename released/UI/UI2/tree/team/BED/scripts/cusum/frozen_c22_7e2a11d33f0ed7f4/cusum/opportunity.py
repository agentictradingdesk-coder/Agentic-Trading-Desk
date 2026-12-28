"""L9 OPPORTUNITY (BED, 15 Oct 2026, code c19: a good alarm = "what did it offer after the alarm? was
there any money to capture in any direction?"; "The alarm is when to look, not what to do"). ONE definition of the money check's measure.
The real-data steps RD4 to RD9 carry these same lines inline, exactly as they were run; unit 62 proves every inline copy equals this one.
OPPORTUNITY(t, H) = the biggest move EITHER WAY within H seconds after t, from the last close at or before t (what the engine sees):
max(highest close - entry, entry - lowest close) over the closes in (t, t + H], in log (about %). None (CUT, left out) when t + H passes
the series' last close or a gap (a, b) over 40 s (reader.gaps_last) lies in (t, t + H]. 0.0 when no close falls in the window.
MONEY = OPPORTUNITY - FEE, FEE = 0.0009 (one round trip of taker fees, about 0.09%).
WP2 change (1), BOTH SIDES (EDGE1's proposed edition for BED, 15 Oct 2026; opportunity() and money() untouched): both_sides(t, H) =
(up, down), up = highest close - entry, down = entry - lowest close over the same closes; None exactly when opportunity() is None;
(0.0, 0.0) when no close falls in the window; opportunity() = max(up, down), bit for bit (EDGE1's test_wp2_edge1 (1b), EDGE2's TP2 (1))."""
import numpy as np

FEE = 0.0009

def opportunity(ts, lp, ga, gb, t, H):
    """ts: close times (t_last, s) sorted (numpy); lp: log prices aligned; ga, gb: gap starts and ends (numpy); t: the moment; H: seconds."""
    i0 = int(np.searchsorted(ts, t, side='right')) - 1
    if i0 < 0 or t + H > ts[-1] or (len(ga) and np.any((gb > t) & (ga < t + H))):
        return None
    seg = lp[i0 + 1:int(np.searchsorted(ts, t + H, side='right'))]
    return 0.0 if len(seg) == 0 else float(max(seg.max() - lp[i0], lp[i0] - seg.min()))

def money(ts, lp, ga, gb, t, H, fee=FEE):
    o = opportunity(ts, lp, ga, gb, t, H)
    return None if o is None else o - fee

def both_sides(ts, lp, ga, gb, t, H):
    """WP2 (1): (up, down) in log over the closes in (t, t + H] from the last close at or before t; None (CUT) as opportunity()."""
    i0 = int(np.searchsorted(ts, t, side='right')) - 1
    if i0 < 0 or t + H > ts[-1] or (len(ga) and np.any((gb > t) & (ga < t + H))):
        return None
    seg = lp[i0 + 1:int(np.searchsorted(ts, t + H, side='right'))]
    return (0.0, 0.0) if len(seg) == 0 else (float(seg.max() - lp[i0]), float(lp[i0] - seg.min()))
