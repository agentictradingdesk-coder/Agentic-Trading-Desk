"""BASKET (T15 / WP2 change (6); EDGE1's proposed module for BED to adopt, 15 Oct 2026; BED 21:35:19Z; REVIEW_LAB_V3_WP_V2_BED_V1
WP-3). Layer 0's C2 rules 3 and 4 (prod_C2_v8c 010c34ef: S02 basket = the median of the roster coins' moves, the mean of the two
middle when even, the coin included; S04 = the coin's move less it; S03, S05 over 1 h) applied to the 3 s closes over ANY window
(t0, t1]: after a moment an outcome, before it a price-only reading (2022 to 2024). A coin's move = 100 x (exp(lp(t1) - lp(t0)) - 1),
percent (as C1 S12, a percent return), each end read at the last close at or before it (as opportunity()). The basket = the coins with
a close at both ends and neither end inside a gap over 40 s (reader.gaps_last); the others are named (NO_CLOSE, GAP), their count
printed beside (n). A separate file (not opportunity.py) so tonight's pins on opportunity.py hold; BED folds it in on adoption.
EDITION 2 (BED 22:00:02Z, after R-REL-1 12784): an end counts only if its last trade is within 60 s of it, else NO_DATA (never a
move of 0 from a stale close); a basket needs 10 defined coins, else None (NO DATA).
No rounding here (layer 0 rounds to 6 decimals once, rule 10): R-REL-1's line compares against S04 inside a tolerance measured first."""
import numpy as np


FRESH_S = 60                                                                        # edition 2 (BED 22:00:02Z)
MIN_COINS = 10


def _end(ts, lp, ga, gb, t, fresh_s=FRESH_S):
    i = int(np.searchsorted(ts, t, side='right')) - 1
    if i < 0:
        return None, 'NO_CLOSE'
    if len(ga) and np.any((ga < t) & (gb > t)):
        return None, 'GAP'
    if fresh_s is not None and t - ts[i] > fresh_s:
        return None, 'NO_DATA'                                                        # ed. 2: a stale close is no data, never 0
    return float(lp[i]), None


def window_moves(series, t0, t1, fresh_s=FRESH_S, min_coins=MIN_COINS):
    """series: {coin: (ts, lp, ga, gb)} as opportunity() takes them; t0 < t1 in seconds. Edition 2: an end counts only if its last
    trade is within fresh_s (60 s) of it, else the coin is NO_DATA (left out, named); fewer than min_coins (10) defined coins: the
    basket is None (NO DATA) and every rel is absent."""
    moves, left = {}, {}
    for c in sorted(series):
        ts, lp, ga, gb = series[c]
        a, ra = _end(ts, lp, ga, gb, t0, fresh_s)
        b, rb = _end(ts, lp, ga, gb, t1, fresh_s)
        if ra or rb:
            left[c] = ra or rb
            continue
        moves[c] = 100.0 * float(np.expm1(b - a))
    v = sorted(moves.values())
    n = len(v)
    if n < max(1, min_coins):
        return dict(moves=moves, basket=None, n=n, rel={}, left=left)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    return dict(moves=moves, basket=med, n=n, rel={c: m - med for c, m in moves.items()}, left=left)
