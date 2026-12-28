"""addon_grid_v3.py (EDGE1, edition 3 EDIT 2, 18 Oct 2026; edit 1 a9a28f89a107e236 kept as its twin; DRAFT in EDGE1's sandbox for EDGE2's
review; placed in layer 0 only by the JUDGE).
EDIT 2 = REVIEW_LEAD_EDGE2_GRID_V3_V1 (99d5969a87526057) G1 to G8 and the lead's ruling R1 (PRODUCER_BUILD_WORKPACKAGE_V1 section 4):
  R1  no_stamp='drop' | 'fill' on in_force, tw_states, window_stamped, seen_all: rows with t or arr == -1 are PASSED OVER ('drop': never
      in force, in no window, never seen, no flag; the C12, C13, C4 family, prod_C13_v3 line 142) or FILLED from the row before in file
      order ('fill': the D family, prod_D2_v2 lines 84 to 87); with such rows present and no_stamp not given the call is REFUSED (ValueError)
  G1  tw_states(..., bad=None): under bad_ends only a reader-bad row ends the state (default bad = not good), as in_force
  G2  roll_points: a non-finite value never counts, on every path (inf = missing, K4)
  G3  roll_points: the first n - 1 points without a head (the first year day) by cumulative sums and fmin/fmax accumulate (inside one
      window: no spike from outside), not O(n^2); std and median keep the per-point loop
  G4  roll_points median: bottleneck's move_median (exact: a double heap, not running moments) where bottleneck is installed (the
      analyst venv; the year python has none: then the sliding path); a producer's medians are timed in RUN1
  G5  window_stamped: the late events go in chunks of at most 4 million (event, point) pairs
  G6  a row missing EITHER stamp takes BOTH from the row before ('fill'), as prod_D2_v2's own mask does (lines 84 to 87)
  G7  seen_all takes carry_t, carry_arr and no_stamp
  G8  (d) D-1's TAIL, how it enters: the caller puts D-1's rows first, in file order, then D's: in_force from D-1's last good row on;
      seen and seen_all from u[0] - W - cap; tw_states from u[0] - W - cap (and the row in force at that moment); window_stamped from
      u[0] - W (and every row of D-1 received after u[0] - W); roll_points' head = D-1's last n - 1 points
EDITION 3 (edit 1) TEXT:
EDITION 3 = edition 2 (addon_grid_v2.py 85c8ece1fd68ac04, kept) + REVIEW_LEAD_EDGE1_V1 section 6 item 1 (the lead review's kernel gaps):
  fill_no_stamp(t, arr, carry_t, carry_arr)   rows with no stamp (the readers' -1, NO_STAMP) stand at the stamp and arrival of the row before them
                                              in file order (CARD_D1_V4, D2_V3, D3_V4 rule 1); the first such rows with none before stay -1
                                              and are in no window and never in force (in_force and tw_states call it themselves)
  in_force(..., bad=None)                     skipped_bad and bad_ends use the READER-bad mask 'bad' (default: not good); a row that is
                                              good but lacks the field (good False, bad False) neither stands nor is flagged (CARD_E1_V9,
                                              E2_V1, E3_V1 rule 3); fresh_stamp is age_us <= cap_us (INCLUSIVE: pass cap - 1 us for 'from
                                              exactly cap on'); bad_ends uses max(t, arr) as the default rule does
  window_stamped(t, arr, weights, u, window_us, integer=False)
                                              sums of the events STAMPED in (u - W, u] AND RECEIVED by u (CARD_D1_V4 rules 3 to 5): exact
                                              pieces by grid blocks of the stamps, less the events received after u (each event late on the
                                              points u with t <= u < min(arr, t + W)); integer=True sums int64 weights exactly
  seen_all(t, arr, u, window_us, cap_us)      True at u when the book is seen at EVERY moment of [u - W, u] (CARD_D1_V4 rule 6): seen at x
                                              when some row read (good or bad) is stamped in [x - cap, x] and received by x
  walk_book_exact(px, qty, notional_units, pp) the walk on the readers' integers: exact cumulative dollars (int64, guarded), exhausted
                                              strictly when the levels hold less than the notional, the average price N px_j /
                                              (10^pp (Q px_j + R)) correctly rounded (= float(Fraction)) (K2, K3)
  roll_points(..., method='auto')             the short windows are computed only for points the caller keeps (edition 2 computed every
                                              head point and threw it away: 3.3 s and 600 MB a coin at n = 43,200, the lead review);
                                              sum, mean, min, max from n >= 64 by blocks of n (suffix of one block + prefix of the next:
                                              O(T), sums only over points inside the window); std and median chunked to about max_mb
Everything else is edition 2's, unchanged. Each kernel has a brute twin and a mutant in tests/test_addon_grid_v3.py.
EDITION 2's TEXT:
addon_grid_v2.py (EDGE1, edition 2, 18 Oct 2026; DRAFT in EDGE1's sandbox for EDGE2's review; placed in layer 0 only by the JUDGE).
EDITION 2 = edition 1 (addon_grid_v1.py 2b7b22fbc29425c5, kept) + every kernel finding of REVIEW_V4_EDGE2_V1 (d5e97c2dea95df09) and
TREE's 17:56:47Z:
  K2  in_force and tw_states follow the year's row in force (CARD_C13_V4 rules 9, 11, 12): the last GOOD row in FILE ORDER stamped at or
      before u AND received by u (eff = max(t, arr) <= u); its age on the STAMP (u - t); a bad row never stands, the earlier good row does,
      flagged; and D2's 'seen' rule (CARD_D2_V3 rule 3: any row read, good or bad, stamped in [u - cap, u] and received by u) beside it.
      The edition 1 rule (arrival only, a bad row ends the state) stays as bad_ends=True for a card that names it.
  K3  no whole-day cumulative sums: time integrals and event sums go to grid blocks as exact pieces, a window is the sum of its few blocks.
  S1  no bottleneck running moments (wrong after a spike): rolling windows by sliding_window_view with numpy's pairwise reductions;
      bottleneck only for min and max (exact), when present.
  K4  a non-finite value never counts as good; K5 walk_book never multiplies NaN by 0; K6 an unsorted arr is refused where order is assumed;
  K7  the CARRY head is the point before the grid's first point; K8 mutants on every kernel (the tests); K9 the docstring is the interface.
  N1  robust_z takes the spread array (the card's rule: 1.4826 MAD, max(1.4826 MAD, 1.2533 MeanAD), a floor) from spread_* helpers.
  NEW next_last_event (CALX T3; CARD_Z1_V2 rules 3, 4).
Times are int64 microseconds; a grid u is uniform (step g) and a window W is a whole number of steps; a point u describes (u - W, u].
  in_force(t, arr, value, good, u, cap_us, bad_ends=False)
      -> dict(value, row, has, age_us, fresh_stamp, seen, known_at, skipped_bad)
         value: the row in force's value (NaN when none, or a bad row stands under bad_ends); fresh_stamp: age_us <= cap (C13 rule 11);
         seen: a row read (good or bad) with eff <= u stamped at or after u - cap (D2 rule 3); known_at: the row's arr (<= u);
         skipped_bad: a bad row later in file order with eff <= u (C13 rule 12's flag). The card picks the freshness rule.
  tw_states(t, arr, value, good, u, window_us, cap_us, bad_ends=False) -> (tw, cover)
         time-weighted value of the row in force over (u - W, u], counted only while fresh by the stamp (t_row + cap); cover in [0, 1].
  per_window(arr, weights, u, window_us) -> sums of weights of events with u - W < arr <= u (arr must be sorted)
  roll_points(grid, n, how, min_count, head) -> rolling sum, mean, std (ddof 0), median, min, max over the last n points (axis 1);
         head = the n - 1 points before the grid's first point (from the CARRY), so the first points see across 00:00
  since_event(flag, head_since, step) -> steps x step since the last True; before the first: head_since + elapsed (head_since = the value
         at the point before the grid's first point), or NaN without a CARRY
  rank_coins(grid, method) -> rank across coins (axis 0) at each point, 1 = the smallest, ties 'average' or 'min', NaN stays NaN
  med_mad(base, axis), mean_ad(base, axis), spread_mad(mad), spread_mad_meanad(mad, meanad), robust_z(x, med, spread)
  nearest_rank(a, q, axis) -> the value at rank ceil(q x n) of the finite values (not C6 S11's k-th highest: a card says which)
  run_beta(x, y, n, min_count) -> (beta, alpha, count) of y on x over the last n points by running sums (held after a crash: EDGE2)
  walk_book(px, qty, notional) -> (average fill price, exhausted)
  next_last_event(times_us, u, cap_us) -> (to_next_us, found_next, since_last_us, found_last): next in (u, u + cap], last in [u - cap, u]
"""
import numpy as np

try:
    import bottleneck as bn
except ImportError:
    bn = None

US = 1_000_000
MIN_US = 60 * US
BIG = np.iinfo(np.int64).max // 4
NO_STAMP = -1                                       # the readers' mark for a row with no stamp (exactly -1; other negative times are times)


def minute_ends(d0, first=1, n=1440, step_us=MIN_US):
    return d0 + (np.arange(n, dtype=np.int64) + first) * step_us


def _sorted_or_refuse(a, name):
    a = np.asarray(a, np.int64)
    if len(a) > 1 and np.any(a[1:] < a[:-1]):
        raise ValueError('%s is not sorted (K6): refused' % name)
    return a


def _in_force_index(eff, stand):
    """rows sorted by eff (stable); m[j] = the largest file index among standing rows of the first j + 1 in that order."""
    n = len(eff)
    key = np.where(stand, eff, BIG)
    order = np.argsort(key, kind='stable')
    k = int(stand.sum())
    e_sorted = key[order][:k]
    m = np.maximum.accumulate(order[:k]) if k else np.zeros(0, np.int64)
    return e_sorted, m


def fill_no_stamp(t, arr, carry_t=None, carry_arr=None):
    """rows with t or arr == NO_STAMP (-1) take BOTH the stamp and the arrival of the row before them in file order (prod_D2_v2 lines 84 to 87,
    its own mask: a row missing either stamp is not its own) (the CARRY's last row for D's first rows when given); rows with none before
    keep -1 (never in force, in no window)"""
    t = np.asarray(t, np.int64).copy(); arr = np.asarray(arr, np.int64).copy()
    ok = (t != NO_STAMP) & (arr != NO_STAMP)
    if ok.all():
        return t, arr
    idx = np.where(ok, np.arange(len(t)), -1)
    last = np.maximum.accumulate(idx) if len(t) else idx
    has = last >= 0
    lt, la = t[np.maximum(last, 0)], arr[np.maximum(last, 0)]
    t2 = np.where(ok, t, np.where(has, lt, -1)); a2 = np.where(ok, arr, np.where(has, la, -1))
    if carry_t is not None and carry_t != NO_STAMP and carry_arr is not None and carry_arr != NO_STAMP:
        none = ~ok & ~has
        t2[none] = carry_t; a2[none] = carry_arr
    return t2, a2


def _stamps(t, arr, no_stamp, carry_t=None, carry_arr=None):
    """(t, arr, valid) under ruling R1: 'drop' passes rows missing a stamp over, 'fill' fills them from the row before; None refuses them"""
    t = np.asarray(t, np.int64); arr = np.asarray(arr, np.int64)
    own = (t != NO_STAMP) & (arr != NO_STAMP)
    if own.all():
        return t, arr, own
    if no_stamp == 'drop':
        return t, arr, own
    if no_stamp == 'fill':
        t2, a2 = fill_no_stamp(t, arr, carry_t, carry_arr)
        return t2, a2, (t2 != NO_STAMP) & (a2 != NO_STAMP)
    raise ValueError('%d rows with no stamp: pass no_stamp=\'drop\' (C12, C13, C4 family) or \'fill\' (D family), ruling R1'
                     % int((~own).sum()))


def in_force(t, arr, value, good, u, cap_us, bad_ends=False, bad=None, carry_t=None, carry_arr=None, no_stamp=None):
    t, arr, valid = _stamps(t, arr, no_stamp, carry_t, carry_arr)
    u = np.asarray(u, np.int64)
    value = np.asarray(value, np.float64)
    ok = np.asarray(good, bool) & np.isfinite(value)
    badm = (~np.asarray(good, bool)) if bad is None else np.asarray(bad, bool)
    eff = np.where(valid, np.maximum(t, arr), BIG)
    n = len(t)
    stand = (ok | (badm if bad_ends else np.zeros(n, bool))) & valid
    e_sorted, m = _in_force_index(eff, stand)
    j = np.searchsorted(e_sorted, u, side='right') - 1
    row = np.where(j >= 0, m[np.maximum(j, 0)] if len(m) else -1, -1)
    r = np.maximum(row, 0)
    has = (row >= 0) & (ok[r] if n else False)
    age = np.where(row >= 0, u - (t[r] if n else 0), -1)
    out_value = np.where(has, value[r] if n else np.nan, np.nan)
    order_all = np.argsort(np.where(valid, eff, BIG), kind='stable')
    nv = int(valid.sum())
    maxt = np.maximum.accumulate(t[order_all][:nv]) if nv else np.zeros(0, np.int64)
    ja = np.searchsorted(eff[order_all][:nv], u, side='right') - 1
    seen = (ja >= 0) & (np.where(ja >= 0, maxt[np.maximum(ja, 0)] if nv else -BIG, -BIG) >= u - int(cap_us))
    eb, mb = _in_force_index(eff, badm & valid)
    jb = np.searchsorted(eb, u, side='right') - 1
    skipped = (jb >= 0) & (np.where(jb >= 0, mb[np.maximum(jb, 0)] if len(mb) else -1, -1) > row)
    return dict(value=out_value, row=row, has=has, age_us=age, fresh_stamp=has & (age <= int(cap_us)), seen=seen,
                known_at=np.where(row >= 0, arr[r] if n else -1, -1), skipped_bad=skipped & (not bad_ends))


def _blocks(u, window_us):
    u = np.asarray(u, np.int64)
    g = int(u[1] - u[0]) if len(u) > 1 else int(window_us)
    if len(u) > 1 and np.any(np.diff(u) != g):
        raise ValueError('the grid u is not uniform')
    if int(window_us) % g:
        raise ValueError('the window is not a whole number of grid steps')
    k = int(window_us) // g
    e0 = int(u[0]) - int(window_us)
    nb = len(u) + k - 1
    return g, k, e0, nb


def _block_integrals(s, f, v, g, e0, nb):
    """exact pieces of the segments [s, f) with value v into the blocks (e0 + m g, e0 + (m + 1) g]; returns (integral, covered time)."""
    lo_edge, hi_edge = e0, e0 + nb * g
    s = np.maximum(s, lo_edge); f = np.minimum(f, hi_edge)
    keep = f > s
    s, f, v = s[keep], f[keep], v[keep]
    if not len(s):
        return np.zeros(nb), np.zeros(nb)
    bs = (s - e0) // g
    bf = (f - 1 - e0) // g
    one = bs == bf
    I = np.zeros(nb + 1); C = np.zeros(nb + 1)
    if one.any():
        I[:nb] += np.bincount(bs[one], weights=(f[one] - s[one]) * v[one], minlength=nb)[:nb]
        C[:nb] += np.bincount(bs[one], weights=(f[one] - s[one]).astype(np.float64), minlength=nb)[:nb]
    cr = ~one
    if cr.any():
        cnt = (bf[cr] - bs[cr] + 1)
        seg = np.repeat(np.arange(cr.sum()), cnt)
        off = np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt)
        blk = bs[cr][seg] + off
        lo = np.maximum(s[cr][seg], e0 + blk * g)
        hi = np.minimum(f[cr][seg], e0 + (blk + 1) * g)
        ln = (hi - lo).astype(np.float64)
        I[:nb] += np.bincount(blk, weights=ln * v[cr][seg], minlength=nb)[:nb]
        C[:nb] += np.bincount(blk, weights=ln, minlength=nb)[:nb]
    return I[:nb], C[:nb]


def _window_sum(blocks, k):
    if k == 1:
        return blocks.copy()
    return np.lib.stride_tricks.sliding_window_view(blocks, k).sum(axis=-1)


def tw_states(t, arr, value, good, u, window_us, cap_us, bad_ends=False, carry_t=None, carry_arr=None, bad=None, no_stamp=None):
    t, arr, keep = _stamps(t, arr, no_stamp, carry_t, carry_arr)
    badm = (~np.asarray(good, bool)) if bad is None else np.asarray(bad, bool)
    if not keep.all():
        t, arr, value, good, badm = t[keep], arr[keep], np.asarray(value)[keep], np.asarray(good)[keep], badm[keep]
    u = np.asarray(u, np.int64)
    value = np.asarray(value, np.float64)
    g, k, e0, nb = _blocks(u, window_us)
    if len(t) == 0:
        return np.full(len(u), np.nan), np.zeros(len(u))
    ok = np.asarray(good, bool) & np.isfinite(value)
    eff = np.maximum(t, arr)
    stand = (ok | badm) if bad_ends else ok              # G1: under bad_ends only a reader-bad row ends the state (as in_force)
    e_sorted, m = _in_force_index(eff, stand)
    if not len(m):
        return np.full(len(u), np.nan), np.zeros(len(u))
    nxt = np.append(e_sorted[1:], BIG)
    r = m
    s = e_sorted
    f = np.minimum(nxt, t[r] + int(cap_us))
    cov = ok[r] & (f > s)
    vv = np.where(cov, value[r], 0.0)
    I, C = _block_integrals(s[cov], f[cov], vv[cov], g, e0, nb)
    Iw, Cw = _window_sum(I, k), _window_sum(C, k)
    with np.errstate(invalid='ignore', divide='ignore'):
        tw = np.where(Cw > 0, Iw / np.where(Cw > 0, Cw, 1.0), np.nan)
    return tw, Cw / float(window_us)


def per_window(arr, weights, u, window_us):
    arr = _sorted_or_refuse(arr, 'arr')
    u = np.asarray(u, np.int64)
    g, k, e0, nb = _blocks(u, window_us)
    w = np.asarray(weights, np.float64)
    blk = -((e0 - arr) // g) - 1                     # ceil((arr - e0) / g) - 1: the block (e0 + m g, e0 + (m + 1) g] holding arr
    keep = (blk >= 0) & (blk < nb)
    B = np.bincount(blk[keep], weights=w[keep], minlength=nb)[:nb]
    return _window_sum(B, k)


def window_stamped(t, arr, weights, u, window_us, integer=False, carry_t=None, carry_arr=None, no_stamp=None, max_pairs=4_000_000):
    """sums of the weights of events with u - W < t <= u and arr <= u (stamped in the window, received by u); rows with no stamp at
    the row before them (fill_no_stamp); integer=True sums int64 weights exactly (the caller keeps the sums below 2^63)"""
    t, arr, keep = _stamps(t, arr, no_stamp, carry_t, carry_arr)
    t, arr = t[keep], arr[keep]
    w = np.asarray(weights)[keep]
    u = np.asarray(u, np.int64)
    g, k, e0, nb = _blocks(u, window_us)
    blk = -((e0 - t) // g) - 1                       # the block (e0 + m g, e0 + (m + 1) g] holding t
    inb = (blk >= 0) & (blk < nb)
    if integer:
        B = np.zeros(nb, np.int64)
        np.add.at(B, blk[inb], np.asarray(w, np.int64)[inb])
    else:
        B = np.bincount(blk[inb], weights=np.asarray(w, np.float64)[inb], minlength=nb)[:nb]
    S = _window_sum(B, k) if not integer else (np.lib.stride_tricks.sliding_window_view(B, k).sum(axis=-1) if k > 1 else B.copy())
    # events late on points u with t <= u < min(arr, t + W): stamped in the window but not yet received
    late = arr > t
    if late.any():
        tl, al, wl = t[late], np.minimum(arr[late], t[late] + int(window_us)), w[late]
        u0 = int(u[0])
        i0 = np.maximum(-((u0 - tl) // g), 0)            # the first point u_i >= t
        i1 = np.minimum(-((u0 - al) // g), len(u))       # the first point u_i >= the end (excluded)
        cnt = np.maximum(i1 - i0, 0)
        sel = np.flatnonzero(cnt > 0)
        cum = np.cumsum(cnt[sel])
        a = 0
        while a < len(sel):                              # G5: chunks of at most max_pairs (event, point) pairs
            b = int(np.searchsorted(cum, (cum[a - 1] if a else 0) + max_pairs, side='right'))
            b = max(b, a + 1)
            ch = sel[a:b]; c = cnt[ch]
            rep = np.repeat(np.arange(len(ch)), c)
            off = np.arange(c.sum()) - np.repeat(np.cumsum(c) - c, c)
            idx = i0[ch][rep] + off
            if integer:
                np.subtract.at(S, idx, np.asarray(wl, np.int64)[ch][rep])
            else:
                S = S - np.bincount(idx, weights=np.asarray(wl, np.float64)[ch][rep], minlength=len(u))[:len(u)]
            a = b
    return S


def seen_all(t, arr, u, window_us, cap_us, carry_t=None, carry_arr=None, no_stamp=None):
    """True at u when at every moment x of [u - W, u] some row read (good or bad, a row with no stamp at the row before it) is stamped in
    [x - cap, x] and received by x"""
    t, arr, keep = _stamps(t, arr, no_stamp, carry_t, carry_arr)
    t, arr = t[keep], arr[keep]
    u = np.asarray(u, np.int64)
    if not len(t):
        return np.zeros(len(u), bool)
    eff = np.maximum(t, arr)
    o = np.argsort(eff, kind='stable')
    es, ts = eff[o], np.maximum.accumulate(t[o])
    # maxT is ts[j] on [es[j], es[j + 1]); unseen on (ts[j] + cap, es[j + 1]); before es[0] unseen
    lo = np.concatenate([[-BIG], ts + int(cap_us)])
    hi = np.concatenate([[es[0]], np.append(es[1:], BIG)])
    gap = lo < hi
    lo, hi = lo[gap], hi[gap]
    W = int(window_us)
    # [u - W, u] meets (lo, hi) when u - W < hi and u > lo
    a = np.searchsorted(u, lo, side='right')                 # the first point u > lo
    b = np.searchsorted(u, np.minimum(hi + W, BIG), side='left')   # the first point u >= hi + W (excluded)
    diff = np.zeros(len(u) + 1, np.int64)
    np.add.at(diff, np.clip(a, 0, len(u)), 1)
    np.add.at(diff, np.clip(b, 0, len(u)), -1)
    bad = np.cumsum(diff)[:len(u)] > 0
    return ~bad


def walk_book_exact(px, qty, notional_units, pp):
    """px [rows x levels] at 10^pp, qty at 10^qp (int64, 0 or less for an empty level), best first; notional_units = N x 10^(pp + qp),
    0 < N < 2^62. Returns (avg, exhausted, Q, R, j): avg = N px_j / (10^pp (Q px_j + R)) CORRECTLY ROUNDED (equal to
    float(Fraction(...))): float64 division where numerator and denominator are below 2^52 (exact in float64, IEEE division rounds
    correctly), Python integer true division otherwise (also correctly rounded); exhausted = the levels hold strictly less than N;
    j = the level that completes N, Q = the coin units of the levels before j, R = N less their dollar units; on an exhausted row
    avg is NaN and j, Q, R are -1. The cumulative dollars and Q px_j are int64, refused (OverflowError) from 2^62."""
    px = np.asarray(px, np.int64); qty = np.asarray(qty, np.int64)
    N = int(notional_units)
    if not 0 < N < 2 ** 62:
        raise ValueError('walk_book_exact: the notional must be in (0, 2^62) units')
    rows = px.shape[0]
    if rows == 0:
        z = np.zeros(0, np.int64)
        return np.zeros(0), np.zeros(0, bool), z, z, z
    okl = (px > 0) & (qty > 0)
    pxz = np.where(okl, px, 0); qz = np.where(okl, qty, 0)
    pf, qf = pxz.astype(np.float64), qz.astype(np.float64)
    if (pf * qf).sum(axis=1).max() >= 2.0 ** 62 or (qf.sum(axis=1) * pf.max(axis=1)).max() >= 2.0 ** 62:
        raise OverflowError('walk_book_exact: the cumulative dollars or Q px_j would pass 2^62')
    cn = np.cumsum(pxz * qz, axis=1)
    exhausted = cn[:, -1] < N
    j = np.argmax(cn >= N, axis=1)
    jm = np.maximum(j - 1, 0)[:, None]
    before = np.where(j > 0, np.take_along_axis(cn, jm, 1)[:, 0], 0)
    Q = np.where(j > 0, np.take_along_axis(np.cumsum(qz, axis=1), jm, 1)[:, 0], 0)
    pj = np.take_along_axis(pxz, j[:, None], 1)[:, 0]
    R = N - before
    scale = 10 ** int(pp)
    numf = float(N) * pj.astype(np.float64)
    denf = float(scale) * (Q.astype(np.float64) * pj.astype(np.float64) + R.astype(np.float64))
    fast = (~exhausted) & (numf < 2.0 ** 52) & (denf < 2.0 ** 52)
    avg = np.full(rows, np.nan)
    if fast.any():
        num = np.int64(N) * pj[fast]
        den = np.int64(scale) * (Q[fast] * pj[fast] + R[fast])
        avg[fast] = num.astype(np.float64) / den.astype(np.float64)
    slow = np.flatnonzero((~exhausted) & ~fast)
    if len(slow):
        avg[slow] = [N * p / (scale * (q * p + r)) for p, q, r in zip(pj[slow].tolist(), Q[slow].tolist(), R[slow].tolist())]
    neg = np.int64(-1)
    return avg, exhausted, np.where(exhausted, neg, Q), np.where(exhausted, neg, R), np.where(exhausted, neg, j)


def _chunks(nrows, per):
    step = max(1, per)
    for a in range(0, nrows, step):
        yield slice(a, min(nrows, a + step))


_NANF = {'sum': np.nansum, 'mean': np.nanmean, 'std': np.nanstd, 'median': np.nanmedian, 'min': np.nanmin, 'max': np.nanmax}


def _block_roll(g, n, how):
    """full windows of n points ending at j = n - 1 .. T - 1 by blocks of n (van Herk / Gil-Werman): the window from s = j - n + 1 is
    the suffix of s's block plus the prefix of j's block (j's block is the next one unless s starts a block). Sums run only over
    points inside the window (no whole-day cumulative sum: a spike before s never enters); min and max are exact.
    Returns (value, count) for the T - n + 1 full windows."""
    R, T = g.shape
    nb = -(-T // n)
    P = nb * n
    fin = np.isfinite(g)
    c = np.zeros((R, P)); c[:, :T] = fin
    if how in ('sum', 'mean'):
        x = np.zeros((R, P)); x[:, :T] = np.where(fin, g, 0.0)
        acc = np.cumsum
    else:
        x = np.full((R, P), np.nan); x[:, :T] = g
        acc = (np.fmin if how == 'min' else np.fmax).accumulate
    j = np.arange(n - 1, T)
    s = j - n + 1
    aligned = (s % n) == 0

    def pre_suf(a, f):
        b = a.reshape(R, nb, n)
        return f(b, axis=2).reshape(R, P), f(b[:, :, ::-1], axis=2)[:, :, ::-1].reshape(R, P)
    cp, cs = pre_suf(c, np.cumsum)
    cnt = cs[:, s] + np.where(aligned, 0.0, cp[:, j])
    xp, xs = pre_suf(x, acc)
    if how in ('sum', 'mean'):
        val = xs[:, s] + np.where(aligned, 0.0, xp[:, j])
        if how == 'mean':
            with np.errstate(invalid='ignore', divide='ignore'):
                val = np.where(cnt > 0, val / np.where(cnt > 0, cnt, 1.0), np.nan)
    else:
        val = np.where(aligned, xs[:, s], (np.fmin if how == 'min' else np.fmax)(xs[:, s], xp[:, j]))
    return val, cnt


def roll_points(grid, n, how='mean', min_count=None, head=None, max_mb=256, method='auto'):
    """method 'auto': sum, mean, min, max by blocks (_block_roll) from n >= 64 (n = 43,200 in 0.0x s a coin, not 3.3 s), else and for
    std and median by sliding_window_view chunked over rows AND windows (at most about max_mb at once); 'block' or 'slide' forces one"""
    g = np.asarray(grid, np.float64)
    h = 0
    if head is not None and n > 1:
        head = np.asarray(head, np.float64)[:, -(n - 1):]
        h = head.shape[1]
        g = np.concatenate([head, g], axis=1)
    g = np.where(np.isfinite(g), g, np.nan)             # G2: a non-finite value never counts, on every path
    mc = n if min_count is None else min_count
    R, T = g.shape
    out = np.full(g.shape, np.nan)
    if bn is not None and method == 'auto' and how in ('min', 'max', 'median') and T >= n:
        f = {'min': bn.move_min, 'max': bn.move_max, 'median': bn.move_median}[how]
        return f(g, window=n, min_count=max(mc, 1), axis=1)[:, h:]      # exact on every point, the short windows too (min_count)
    if T >= n:
        use_block = how in ('sum', 'mean', 'min', 'max') and (method == 'block' or (method == 'auto' and n >= 64))
        if use_block:
            val, cnt = _block_roll(g, n, how)
            out[:, n - 1:] = np.where(cnt >= mc, val, np.nan)
        else:
            if method == 'block':
                raise ValueError('roll_points: no block method for %s' % how)
            f = _NANF[how]
            J = T - n + 1
            budget = max(1, int(max_mb * 1e6 // (8 * n * 3)))    # windows held at once
            rstep = max(1, min(R, budget // J))
            cstep = max(1, budget // rstep)
            import warnings
            for r0 in range(0, R, rstep):
                for c0 in range(0, J, cstep):
                    c1 = min(J, c0 + cstep)
                    v = np.lib.stride_tricks.sliding_window_view(g[r0:r0 + rstep, c0:c1 + n - 1], n, axis=1)
                    cnt = np.isfinite(v).sum(axis=-1)
                    with np.errstate(all='ignore'), warnings.catch_warnings():
                        warnings.simplefilter('ignore', RuntimeWarning)
                        r = f(v, axis=-1)
                    out[r0:r0 + rstep, n - 1 + c0:n - 1 + c1] = np.where(cnt >= mc, r, np.nan)
    m = min(n - 1, T)
    if mc < n and m > h and how in ('sum', 'mean', 'min', 'max'):    # G3: the first n - 1 points by cumulative pieces (all inside one window)
        gm = g[:, :m]
        fin = np.isfinite(gm)
        cnt = np.cumsum(fin, axis=1)
        if how in ('sum', 'mean'):
            cs = np.cumsum(np.where(fin, gm, 0.0), axis=1)
            with np.errstate(invalid='ignore', divide='ignore'):
                val = cs if how == 'sum' else np.where(cnt > 0, cs / np.maximum(cnt, 1), np.nan)
        else:
            val = (np.fmin if how == 'min' else np.fmax).accumulate(gm, axis=1)
        out[:, h:m] = np.where(cnt[:, h:m] >= mc, val[:, h:m], np.nan)
    elif mc < n:                                       # std and median: the first n - 1 points one by one (only those the caller keeps)
        for j in range(h, min(n - 1, T)):
            w = g[:, :j + 1]
            cnt = np.isfinite(w).sum(axis=1)
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', RuntimeWarning)
                r = {'sum': np.nansum, 'mean': np.nanmean, 'std': np.nanstd, 'median': np.nanmedian, 'min': np.nanmin, 'max': np.nanmax}[how](w, axis=1)
            out[:, j] = np.where(cnt >= mc, r, np.nan)
    return out[:, h:]


def since_event(flag, head_since=None, step=1.0):
    f = np.asarray(flag, bool)
    T = f.shape[1]
    idx = np.where(f, np.arange(T), -1)
    last = np.maximum.accumulate(idx, axis=1)
    out = np.where(last >= 0, (np.arange(T) - last) * step, np.nan).astype(np.float64)
    if head_since is not None:
        hs = np.asarray(head_since, np.float64)[:, None]
        out = np.where(last >= 0, out, hs + np.arange(1, T + 1) * step)
    return out


def rank_coins(grid, method='average'):
    g = np.asarray(grid, np.float64)
    try:
        from scipy.stats import rankdata
        return rankdata(np.where(np.isfinite(g), g, np.nan), method=method, axis=0, nan_policy='omit')
    except (ImportError, TypeError):
        pass
    out = np.full(g.shape, np.nan)
    order = np.argsort(np.where(np.isfinite(g), g, np.inf), axis=0, kind='stable')
    srt = np.take_along_axis(g, order, axis=0)
    n_ok = np.isfinite(g).sum(axis=0)
    pos = np.arange(1, g.shape[0] + 1, dtype=np.float64)
    new = np.ones(g.shape, bool)
    new[1:] = srt[1:] != srt[:-1]
    r = np.empty(g.shape)
    for j in range(g.shape[1]):                        # the VM fallback only (scipy is in the analyst venv)
        gid = np.cumsum(new[:, j]) - 1
        r[:, j] = pos[np.flatnonzero(new[:, j])][gid] if method == 'min' else (np.bincount(gid, weights=pos) / np.bincount(gid))[gid]
    np.put_along_axis(out, order, np.where(pos[:, None] <= n_ok[None, :], r, np.nan), axis=0)
    return out


def med_mad(base, axis=-1):
    m = np.nanmedian(base, axis=axis, keepdims=True)
    return np.squeeze(m, axis), np.nanmedian(np.abs(base - m), axis=axis)


def mean_ad(base, axis=-1):
    m = np.nanmedian(base, axis=axis, keepdims=True)
    return np.nanmean(np.abs(base - m), axis=axis)


def spread_mad(mad):
    return 1.4826 * np.asarray(mad, np.float64)


def spread_mad_meanad(mad, meanad):
    return np.maximum(1.4826 * np.asarray(mad, np.float64), 1.2533 * np.asarray(meanad, np.float64))


def robust_z(x, med, spread):
    spread = np.asarray(spread, np.float64)
    spread0 = ~(spread > 0)
    with np.errstate(invalid='ignore', divide='ignore'):
        z = np.where(spread0, np.nan, (np.asarray(x, np.float64) - med) / np.where(spread0, 1.0, spread))
    return z, spread0


def nearest_rank(a, q, axis=-1):
    s = np.sort(np.where(np.isfinite(a), a, np.inf), axis=axis)
    n = np.isfinite(a).sum(axis=axis)
    k = np.clip(np.ceil(q * n).astype(np.int64) - 1, 0, None)
    v = np.take_along_axis(s, np.expand_dims(k, axis), axis=axis).squeeze(axis)
    return np.where(n > 0, v, np.nan)


def run_beta(x, y, n, min_count=None):
    x = np.asarray(x, np.float64); y = np.asarray(y, np.float64)
    ok = np.isfinite(x) & np.isfinite(y)
    xs, ys = np.where(ok, x, 0.0), np.where(ok, y, 0.0)

    def rs(a):
        c = np.concatenate([np.zeros(a.shape[:-1] + (1,)), np.cumsum(a, axis=-1)], axis=-1)
        T = a.shape[-1]
        lo = np.maximum(np.arange(T) + 1 - n, 0)
        return c[..., np.arange(1, T + 1)] - c[..., lo]
    k = rs(ok.astype(np.float64)); sx, sy, sxy, sxx = rs(xs), rs(ys), rs(xs * ys), rs(xs * xs)
    den = k * sxx - sx * sx
    mc = n if min_count is None else min_count
    good = (k >= mc) & (den > 0)
    with np.errstate(invalid='ignore', divide='ignore'):
        beta = np.where(good, (k * sxy - sx * sy) / np.where(good, den, 1.0), np.nan)
        alpha = np.where(good, (sy - beta * sx) / np.where(k > 0, k, 1.0), np.nan)
    return beta, alpha, k


def walk_book(px, qty, notional):
    px = np.asarray(px, np.float64); qty = np.asarray(qty, np.float64)
    okl = np.isfinite(px) & np.isfinite(qty) & (qty > 0) & (px > 0)
    q = np.where(okl, qty, 0.0)
    cn = np.cumsum(np.where(okl, px * q, 0.0), axis=1)
    exhausted = cn[:, -1] < notional
    j = np.argmax(cn >= notional, axis=1)
    before_n = np.where(j > 0, np.take_along_axis(cn, np.maximum(j - 1, 0)[:, None], 1)[:, 0], 0.0)
    cq = np.cumsum(q, axis=1)
    before_q = np.where(j > 0, np.take_along_axis(cq, np.maximum(j - 1, 0)[:, None], 1)[:, 0], 0.0)
    pj = np.take_along_axis(np.where(okl, px, np.nan), j[:, None], 1)[:, 0]
    with np.errstate(invalid='ignore', divide='ignore'):
        avg = np.where(exhausted, np.nan, notional / (before_q + (notional - before_n) / pj))
    return avg, exhausted


def next_last_event(times_us, u, cap_us):
    tt = _sorted_or_refuse(times_us, 'times_us')
    u = np.asarray(u, np.int64)
    i = np.searchsorted(tt, u, side='right')                       # the first event after u
    has_n = i < len(tt)
    tn = np.where(has_n, tt[np.minimum(i, max(len(tt) - 1, 0))] if len(tt) else 0, 0)
    found_next = has_n & (tn - u <= int(cap_us))
    j = i - 1                                                      # the last event at or before u
    has_l = j >= 0
    tl = np.where(has_l, tt[np.maximum(j, 0)] if len(tt) else 0, 0)
    found_last = has_l & (u - tl <= int(cap_us))
    return np.where(found_next, tn - u, -1), found_next, np.where(found_last, u - tl, -1), found_last
