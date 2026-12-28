#!/usr/bin/env python3
"""prod_BOOKX_v1_ed2.py (EDGE1, 20 Oct 2026) = prod_BOOKX_v1.py c9bfaaced49c83f3 (PB1, 18 Oct 2026) + ONE SPEED CHANGE, the same values:
wsum_windows sums a column whose values are too big for one int64 running sum (big x n >= 2^62) by HALVES: each value = hi 2^31 + lo
(hi = x >> 31, lo = x & (2^31 - 1)), the prefix sums of hi and of lo in int64 a chunk at a time (no overflow when (big >> 31) n < 2^62
and n < 2^31), each block sum then 2^31 (Hi) + (Lo) as a Python integer: the same exact sums as the Python-integer loop it replaces
(J31895: that loop was 9.9 of BOOKX's 15.7 s on ETH 20260415, 67 M int() calls). Values beyond that guard still take the old loop.
Tests: test_prod_BOOKX_ed2_wsum_v1.py (old against new on random and edge cases); real proof: phase A partials equal on real parts.
v1's text follows.
prod_BOOKX_v1.py (PB1, 18 Oct 2026; SANDBOX team/BED/seats/PB1/addon, placed in layer 0 only by the lead and the JUDGE). PAPER mode.
THE BOOKX PRODUCER of the add-on: Binance's book signals every 5 s (17,280 points a coin, 00:00:00 to 23:59:55 of D), written from the
signed cards BOOKX edition 4 (PRODUCER_BOOKX_V1, K4 to K7; K8 is LOW and not built) to the contract K/addon_contract_v1.py
(PRODUCER_BUILD_WORKPACKAGE_V1 section 3) on the kernels K/addon_grid_v3.py (fill_no_stamp, in_force, seen_all).
  S01, S02 K4  Stoikov's micro-price (USDT) and its adjustment G* in bps of the mid; the chain fitted on the 14 days before D
  S03 to S06 K5  the order flow imbalance at the top (Cont, Kukanov, Stoikov) over 10 s and 60 s in contracts, and over the mean top depth
  S07, S08 K6  the integrated 10-level flow over 10 s and 60 s, each level over the levels' mean depth, weights = first principal vector
  S09, S10 K7  the price tick rate of the top over 5 s and 30 s, per second
THE PHASES (ADDON_ARCHITECTURE_V4 section 4): phase_a(D) reads D's packs only: K4's per-second transition counts of D (00:00:30 to
23:59:59), every point 00:00:05 to 24:00:00 computed from D's rows alone, D's first rows (the head) and D's last rows (the tail).
phase_b(D) joins the CARRY of D-1 (its tail rows, in file order before D's) to D's head and recomputes every point whose window, seen
test or row in force can reach a row of D-1 (the prefix: up to T* + 60 s + 30 s, T* the latest of 00:00, D's first row's stamp, the
first moment a row of D is in force, and the CARRY's latest stamp), the 00:00:00 point and a row stamped and received at exactly
00:00:00.000000 included (C4); then the fit pass: K4's chain and K6's weights from the 14 statistics files before D (stats(d) of D-14
to D-1), S01, S02, S07, S08 at every point; D's own statistics (K4's counts, K6's minute-end vector sums) are returned by stats(),
known at 24:00 of D (X5), never read by D's own fit. carry_in None = no CARRY: the points that need D-1 are empty NO_FILE (the cards).
R1 (rows with no stamp): K4, K5, K6 are the D1, D2, D3 family (the row stands at the row before's stamp and arrival, through
addon_grid_v3.fill_no_stamp); K7 is the C12 family (bad and passed over, on the reader's own t: never in a window, never flagged).
Exact: the flows, depths and counts are int64 sums at the reader's scales (D-1's rows brought to one scale, CARD_D1_V4 rule 1); a
float only at the last division. No pandas, no text, no loop over rows or points (a loop over coins and over the few points whose
latest arrival needs a second look)."""
import hashlib
import os
import sys
from fractions import Fraction
from math import gcd

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (_HERE, os.path.normpath(os.path.join(_HERE, '..', '..', 'EDGE1', 'proposals', 'addon'))):
    if _p not in sys.path:
        sys.path.append(_p)
import addon_grid_v3 as G                    # noqa: E402  (edit 2 74cc95a56777a95a; R1 no_stamp, R3)
import addon_contract_v1 as C                # noqa: E402  (edition 7 33e2152bd1dda1a3: NEEDS chunk, keys 'coin.<C>.*', 'all.*')

GROUP = 'BOOKX'
EDITION = 1
_CD = 'team/RAWCHECK/notes/BUILD/BOOKX/'
CARDS = {
    'PRODUCER_BOOKX': (_CD + 'PRODUCER_BOOKX_V1.yaml', '3add23d9b1763917'),     # edition 5 (the PILOT's first CARRY from 9 Sep)
    'K4': (_CD + 'K4_V1.yaml', '87f5e36853a16dd8'),                             # edition 5 (the real-check wording; values unchanged)
    'K5': (_CD + 'K5_V1.yaml', '29c5b648f118ab1e'),
    'K6': (_CD + 'K6_V1.yaml', '5147f9bdd26cdd17'),
    'K7': (_CD + 'K7_V1.yaml', '138877e3b829e2b6'),
}
US = 1_000_000
STEP = 5 * US
NPT = 17_280
DAY = 86_400 * US
CAP_BT = 30 * US                              # the bookTicker's seen and top rules (CARD_D2_V3 rule 3, D1 rule 6, C12 rule 4)
CAP_SS = 15 * US                              # the snapshot's seen rule (K6, D4)
W5 = (10 * US, 60 * US)                       # K5: S03, S04 and S05, S06
W6 = (10 * US, 60 * US)                       # K6: S07 and S08
W7 = (5 * US, 30 * US)                        # K7: S09 and S10
KEEP_BT = 60 * US + CAP_BT + 5 * US           # the CARRY's tail of the bookTicker (the longest window and its seen rule, a margin)
KEEP_SS = 60 * US + CAP_SS + 5 * US
CHUNK = 1 << 22                               # events per chunk where a day-long temporary is cut (memory)
HEAD_MARGIN = 1_800 * US   # 30 min (was 60 s): a CARRY row received up to HEAD_MARGIN - STEP = 1,795 s after D's first good row is recomputed, not refused (METRIC_AUDIT2 measured the edge)                         # D's head rows reach this far past the prefix (a CARRY row stamped after 24:00 by skew)
NB, NSP, NSTATE, KMAX = 10, 4, 40, 8          # K4: 10 buckets, spreads 1 to 4 ticks, 40 states, moves -8 to +8 half ticks
FEW_K4 = 604_800                              # K4 FEW_VALUES: good pairs in the 14 days, before the mirror
FEW_K6 = 16_128                               # K6 FEW_VALUES: 80% of 14 x 1,440 valued minute-end vectors
FIT_DAYS = 14
LEVELS = 10
BIGP = np.int64(1) << 62                      # an empty ask level's price: beyond the side (K6, FORMULA_D4_V2 line 48)

R4 = ['NO_FILE', 'BOOK_HOLE', 'BAD_INPUT', 'SPREAD_OFF_GRID', 'STATE_UNVISITED', 'FIT_TICK_CHANGED', 'FIT_SINGULAR', 'NO_HISTORY',
      'FEW_VALUES']
O4 = ['NO_FILE', 'BOOK_HOLE', 'BAD_INPUT', 'NO_HISTORY', 'FEW_VALUES', 'FIT_TICK_CHANGED', 'FIT_SINGULAR', 'SPREAD_OFF_GRID',
      'STATE_UNVISITED']                      # K4's first failing reason, in this order
R5 = ['NO_FILE', 'BOOK_HOLE', 'BAD_INPUT', 'NO_LEVELS', 'NO_EVENTS']
R6 = ['NO_FILE', 'BOOK_HOLE', 'BAD_INPUT', 'NO_LEVELS', 'NO_EVENTS', 'NO_HISTORY', 'FEW_VALUES', 'FIT_DEGENERATE']
O6 = ['NO_FILE', 'BOOK_HOLE', 'BAD_INPUT', 'NO_LEVELS', 'NO_HISTORY', 'FEW_VALUES', 'FIT_DEGENERATE', 'NO_EVENTS']
R7 = ['NO_FILE', 'TOP_HOLE']


def _n(label, reasons, flags, stal):
    return dict(label=label, scope='coin', grid='5s', kind='float', decimals=None, reasons=list(reasons), flag_words=list(flags),
                phase='B', max_staleness_s=stal)


NAMES = {
    'S01': _n('microprice_stoikov_usdt', R4, [], 30),
    'S02': _n('microprice_stoikov_dev_bps', R4, [], 30),
    'S03': _n('ofi_cks_10s_contracts', R5, ['DUPLICATE_ROW'], 30),
    'S04': _n('ofi_cks_10s_over_depth', R5, ['DUPLICATE_ROW'], 30),
    'S05': _n('ofi_cks_60s_contracts', R5, ['DUPLICATE_ROW'], 30),
    'S06': _n('ofi_cks_60s_over_depth', R5, ['DUPLICATE_ROW'], 30),
    'S07': _n('mlofi_integrated_10s', R6, [], 15),
    'S08': _n('mlofi_integrated_60s', R6, [], 15),
    'S09': _n('price_tick_rate_5s', R7, ['BAD_ROW'], 30),
    'S10': _n('price_tick_rate_30s', R7, ['BAD_ROW'], 30),
}
BT_KEYS = ['t', 'arr', 'bid_px', 'ask_px', 'bid_qty', 'ask_qty', 'bad', 'why', 'dup']
SS_KEYS = ['t', 'arr', 'bad', 'why', 'bid_px', 'bid_qty', 'ask_px', 'ask_qty']
NEEDS = dict(
    readers={'book_ticker': BT_KEYS, 'book_snapshot_25': SS_KEYS},
    year={},                                              # the raw check's D1, D2, D4, C12 names are read by raw_check(), not the values
    addon={},
    stats={'BOOKX': FIT_DAYS},                            # inp['stats']['BOOKX'][d] = stats() of day d (read_stats), d = D-14 .. D-1
    files={},
    window_days=FIT_DAYS,
    carry=True,
    chunk=True,                                           # contract ed7: phase_a per chunk of coins (per-coin calls joined = one call: tested)
)
NEEDS['year'] = {'D1': ['S04', 'S09'], 'D4': ['S04', 'S09'], 'D2': ['S01'], 'C12': ['S01', 'S02']}   # the raw checks only (minute ends)


class CarryRefused(ValueError):
    pass


# ----------------------------------------------------------------------------------------------------------------- small helpers
def _status(pk):
    if pk is None:
        return 'NO_FILE'
    m = pk.get('meta', {})
    s = m.get('status', m.get('state', 'OK'))
    return {'ROWS': 'OK'}.get(s, s)


def _first(order, conds, nc, npts):
    """the first failing reason: conds {word: bool array}; codes into reasons by the caller's order"""
    out = np.zeros((nc, npts), np.int8) if nc else np.zeros(npts, np.int8)
    for w in reversed(order):
        c = conds.get(w)
        if c is not None:
            out = np.where(c, np.int8(order.index(w) + 1), out)
    return out


def _codes(first, order, reasons):
    """first-failing positions (1-based into order) to the name's reason codes (1-based into reasons)"""
    m = np.zeros(len(order) + 1, np.int8)
    for i, w in enumerate(order):
        m[i + 1] = reasons.index(w) + 1
    return m[first]


def _ones(n, dt=np.float64):
    """n ones as a read-only broadcast view (no memory: the kernels' value and good arguments, EDGE1 21:20:45Z)"""
    return np.broadcast_to(np.asarray(1, dt), (int(n),))


def _sel(x, gi):
    """x, or its rows gi (None: every row, no copy)"""
    return x if gi is None else x[gi]


def _win_idx(ts, u, W):
    lo = np.searchsorted(ts, u - W, side='right')
    hi = np.searchsorted(ts, u, side='right')
    return lo, hi


HALF, HALF_MASK = 31, (1 << 31) - 1                # ed2


def _block_sums_halves(col, idx):
    """ed2: the exact sums of col over the blocks idx[m] .. idx[m + 1] - 1 (idx sorted) as Python integers (an object array, as the loop
    gave): each value split in hi 2^31 + lo, the prefix sums of hi and lo taken in int64 a chunk at a time at the positions idx only (the
    caller's guard keeps both under 2^62), then Hi 2^31 + Lo per block"""
    idx = np.asarray(idx, np.int64); n = len(col)
    ph = np.zeros(len(idx), np.int64); pl = np.zeros(len(idx), np.int64)      # the prefix sums at idx (a prefix of 0 values is 0)
    oh = 0; ol = 0
    for s0 in range(0, n, CHUNK):
        x = np.asarray(col[s0:s0 + CHUNK], np.int64)
        ch = np.cumsum(x >> HALF); cl = np.cumsum(x & HALF_MASK)
        a = np.searchsorted(idx, s0, side='right'); b = np.searchsorted(idx, s0 + len(x), side='right')
        if b > a:                                                             # positions p in (s0, s0 + len(x)]: prefix = off + cumsum[p - s0 - 1]
            q = idx[a:b] - s0 - 1
            ph[a:b] = oh + ch[q]; pl[a:b] = ol + cl[q]
        oh += int(ch[-1]); ol += int(cl[-1])
        del x, ch, cl
    bh = ph[1:] - ph[:-1]; bl = pl[1:] - pl[:-1]
    return np.array([(int(h) << HALF) + int(l) for h, l in zip(bh.tolist(), bl.tolist())], dtype=object)


def wsum_windows(ts, r, cols, u, Ws):
    """{W: int64 [k x len(u)]}: the sums of each integer weight column over the events STAMPED in (u - W, u] and RECEIVED by u
    (CARD_D1_V4 rules 3 to 5) for every W of Ws: the events' 5 s blocks (e0 + m g, e0 + (m + 1) g] found by one search of the sorted
    stamps, each block's sum exact (integers: a running int64 sum, guarded below 2^62, else Python integers), a window the sum of its
    blocks, less the events received after u (each late on the points u with t <= u < min(r, t + W)). ts, r int64; cols [k x n] int64;
    the events are sorted by stamp here when they are not already."""
    ts = np.asarray(ts, np.int64); r = np.asarray(r, np.int64)
    if isinstance(cols, (list, tuple)):                         # a list of 1-D columns (int or bool; views: no stacked copy)
        cols = [np.asarray(c_) for c_ in cols]
    else:
        cols = list(np.atleast_2d(np.asarray(cols, np.int64)))
    u = np.asarray(u, np.int64); P = len(u); k = len(cols)
    out = {W: np.zeros((k, P), np.int64) for W in Ws}
    if P == 0:
        return out
    g = STEP
    if P > 1 and np.any(np.diff(u) != g):
        raise ValueError('u is not the 5 s grid')
    if any(W % g for W in Ws):
        raise ValueError('W is not a whole number of steps')
    if len(ts) == 0:
        return out
    if len(ts) > 1 and np.any(ts[1:] < ts[:-1]):
        o = np.argsort(ts, kind='stable'); ts, r, cols = ts[o], r[o], [c_[o] for c_ in cols]
    Wmax = max(Ws); kmax = Wmax // g
    u0 = int(u[0]); e0 = u0 - Wmax; nb = P + kmax - 1
    edges = e0 + g * np.arange(nb + 1, dtype=np.int64)
    idx = np.searchsorted(ts, edges, side='right')              # block m = the events idx[m] .. idx[m + 1] - 1: e0 + m g < t <= e0 + (m + 1) g
    ar = np.arange(P)
    for c in range(k):
        col = cols[c]
        big = 1 if col.dtype == bool else max(abs(int(col.max(initial=0))), abs(int(col.min(initial=0))))
        if big * len(col) < (1 << 62):
            cs = np.empty(len(col) + 1, np.int64); cs[0] = 0
            np.cumsum(col, dtype=np.int64, out=cs[1:])
            B = cs[idx[1:]] - cs[idx[:-1]]
            del cs
        elif col.dtype.kind == 'i' and (big >> 31) * len(col) < (1 << 62) and len(col) < (1 << 31):    # ed2: exact by halves, in int64
            B = _block_sums_halves(col, idx)
        else:
            B = np.array([sum(int(x) for x in col[a:b]) for a, b in zip(idx[:-1], idx[1:])], dtype=object)
        cb = np.concatenate([[0], np.cumsum(B)])
        for W in Ws:
            kb = W // g
            out[W][c] = (cb[ar + kmax] - cb[ar + kmax - kb]).astype(np.int64)
    lis, i0s = [], []
    for c0 in range(0, len(ts), CHUNK):                         # by chunks of events (memory): the few received after a point
        tsc, rc = ts[c0:c0 + CHUNK], r[c0:c0 + CHUNK]
        late = rc > tsc
        i0c = np.maximum(-((u0 - tsc) // g), 0)                 # the first point u >= t
        cand = late & (u0 + i0c * g < rc) & (i0c < P)
        lc = np.flatnonzero(cand)
        if len(lc):
            lis.append(lc + c0); i0s.append(i0c[lc])
        del tsc, rc, late, i0c, cand
    if lis:
        li, i0 = np.concatenate(lis), np.concatenate(i0s)
        for W in Ws:
            al = np.minimum(r[li], ts[li] + W)
            i1 = np.minimum(-((u0 - al) // g), P)               # the first point u >= the end (excluded)
            cnt = np.maximum(i1 - i0, 0)
            sel = cnt > 0
            if not sel.any():
                continue
            rep = np.repeat(np.arange(int(sel.sum())), cnt[sel])
            off = np.arange(int(cnt[sel].sum())) - np.repeat(np.cumsum(cnt[sel]) - cnt[sel], cnt[sel])
            pts = i0[sel][rep] + off
            for c in range(k):
                wl = cols[c][li[sel]].astype(np.int64)
                if wl.any():
                    np.subtract.at(out[W][c], pts, wl[rep])
    return out


def wsum_multi(ts, r, cols, u, W):
    """wsum_windows for one W: int64 [k x len(u)]"""
    return wsum_windows(ts, r, cols, u, (W,))[W]


def wmax_arr(ts, r, u, W):
    """the latest arrival among the events stamped in (u - W, u] and received by u; -1 where none (the caller writes u)"""
    ts = np.asarray(ts, np.int64); r = np.asarray(r, np.int64); u = np.asarray(u, np.int64)
    P = len(u); out = np.full(P, -1, np.int64)
    if len(ts) == 0 or P == 0:
        return out
    if len(r) > 1 and not bool(np.all(r[1:] >= r[:-1])):
        o = np.argsort(r, kind='stable'); rs, tr = r[o], ts[o]; del o
    else:
        rs, tr = r, ts                                          # already in arrival order: views (memory)
    skew = max(int((ts - r).max()), 0)                       # an event stamped after its arrival: the scan stops past it
    j = np.searchsorted(rs, u, side='right') - 1
    todo = np.arange(P)
    for _ in range(64):
        if not len(todo):
            break
        jj = j[todo]
        none = (jj < 0) | (rs[np.maximum(jj, 0)] + skew <= u[todo] - W)
        todo = todo[~none]; jj = jj[~none]
        if not len(todo):
            break
        tt = tr[jj]; uu = u[todo]
        ok = (tt > uu - W) & (tt <= uu)
        out[todo[ok]] = rs[jj[ok]]
        todo = todo[~ok]; j[todo] = jj[~ok] - 1
    if len(todo):                                             # a few points: the exact read over the window's stamped range
        o2 = np.argsort(ts, kind='stable'); ts2, r2 = ts[o2], r[o2]
        lo, hi = _win_idx(ts2, u[todo], W)
        for q, a, b in zip(todo.tolist(), lo.tolist(), hi.tolist()):
            rr = r2[a:b]; rr = rr[rr <= u[q]]
            out[q] = int(rr.max()) if len(rr) else -1
    return out


def _scale_to(a, k):
    return a * (10 ** k) if k else a


def _need(u, back, day0, d_ok, m1_ok):
    """NO_FILE at u: D's file missing (every point), or D-1's needed (u - back before 00:00 of D) and its CARRY missing"""
    nf = np.zeros(len(u), bool) if d_ok else np.ones(len(u), bool)
    if not m1_ok:
        nf |= (u - back) < day0
    return nf


# ----------------------------------------------------------------------------------------------------------------- flat partials
def _kenc(k):
    if isinstance(k, str):
        return k
    if isinstance(k, (int, np.integer)):
        return '#%d' % int(k)
    if isinstance(k, tuple):
        return '@' + ','.join(_kenc(x) for x in k)
    raise TypeError('a key %r' % (k,))


def _kdec(k):
    if k.startswith('#'):
        return int(k[1:])
    if k.startswith('@'):
        return tuple(_kdec(x) for x in k[1:].split(','))
    return k


def flat(obj, prefix=''):
    """a nested dict of arrays and scalars as a flat dict of numpy arrays (numbers, bools, str: the MX6 ruling 20:51:52Z, saved as .npz
    between the phases); None, Fraction, lists and empty dicts are marked in the key"""
    out = {}
    if isinstance(obj, dict):
        if not obj:
            out[prefix + '~dict'] = np.zeros(0, np.int8)
        for k, v in obj.items():
            out.update(flat(v, prefix + _kenc(k) + '.'))
        return out
    key = prefix[:-1]
    if obj is None:
        out[key + '.~none'] = np.zeros(0, np.int8)
    elif isinstance(obj, Fraction):
        out[key + '.~frac'] = np.array([obj.numerator, obj.denominator], np.int64)
    elif isinstance(obj, list):
        out[key + '.~list'] = np.asarray(obj) if obj else np.zeros(0, np.int8)
    elif isinstance(obj, np.ndarray):
        if obj.dtype.kind == 'O':
            raise TypeError('%s: an object array' % key)
        out[key] = obj
    else:
        out[key] = np.asarray(obj)
    return out


def unflat(fl):
    """flat() undone (a dict that is already nested is returned as it is)"""
    if 'coin' in fl and isinstance(fl['coin'], dict):
        return fl
    root = {}
    for key, v in fl.items():
        parts = key.split('.')
        mark = parts[-1] if parts[-1].startswith('~') else None
        if mark:
            parts = parts[:-1]
        d = root
        for p_ in parts[:-1]:
            d = d.setdefault(_kdec(p_), {})
        last = _kdec(parts[-1]) if parts else None
        if mark == '~dict':
            if parts:
                d.setdefault(last, {})
            continue
        if mark == '~none':
            val = None
        elif mark == '~frac':
            val = Fraction(int(v[0]), int(v[1]))
        elif mark == '~list':
            val = [x.item() if hasattr(x, 'item') else x for x in v]
        elif v.ndim == 0:
            val = v.item()
        else:
            val = v
        d[last] = val
    return root


# ----------------------------------------------------------------------------------------------------------------- the rows
def _bt_rows(pk):
    """one bookTicker pack (the reader's load_pack dict) as the rows this producer reads; stamps as read (-1 when none)"""
    st = _status(pk)
    if pk is None or st == 'NO_FILE' or len(pk.get('t', ())) == 0:
        z = np.zeros(0, np.int64)
        m = (pk or {}).get('meta', {})
        return dict(t=z, arr=z, bp=z, ap=z, bq=z, aq=z, bad=np.zeros(0, bool), dup=np.zeros(0, bool), nost=np.zeros(0, bool),
                    pp=int(m.get('pp', 0) or 0), qp=int(m.get('qp', 0) or 0), status=st)
    m = pk['meta']
    t = np.asarray(pk['t'], np.int64); a = np.asarray(pk['arr'], np.int64)
    return dict(t=t, arr=a, bp=np.asarray(pk['bid_px'], np.int64), ap=np.asarray(pk['ask_px'], np.int64),
                bq=np.asarray(pk['bid_qty'], np.int64), aq=np.asarray(pk['ask_qty'], np.int64),
                bad=np.asarray(pk['bad'], bool), dup=np.asarray(pk['dup'], bool), nost=(t == -1) | (a == -1),
                pp=int(m['pp']), qp=int(m['qp']), status=st)


def _ss_rows(pk, depth=LEVELS):
    """one book_snapshot_25 pack (levels as [rows x 25] int64 at 10^pp, 10^qp; an empty level 0) as the rows K6 reads (its first 10
    levels; COST's walks read all 25: depth=25)"""
    st = _status(pk)
    if pk is None or st == 'NO_FILE' or len(pk.get('t', ())) == 0:
        z = np.zeros(0, np.int64); zl = np.zeros((0, depth), np.int64)
        m = (pk or {}).get('meta', {})
        return dict(t=z, arr=z, bp=zl, bq=zl, ap=zl, aq=zl, bad=np.zeros(0, bool), nost=np.zeros(0, bool),
                    pp=int(m.get('pp', 0) or 0), qp=int(m.get('qp', 0) or 0), status=st)
    m = pk['meta']
    t = np.asarray(pk['t'], np.int64); a = np.asarray(pk['arr'], np.int64)
    L = lambda k: np.asarray(pk[k], np.int64)[:, :depth]
    return dict(t=t, arr=a, bp=L('bid_px'), bq=L('bid_qty'), ap=L('ask_px'), aq=L('ask_qty'), bad=np.asarray(pk['bad'], bool),
                nost=(t == -1) | (a == -1), pp=int(m['pp']), qp=int(m['qp']), status=st)


_PX = {'bt': ('bp', 'ap'), 'ss': ('bp', 'ap')}
_QT = {'bt': ('bq', 'aq'), 'ss': ('bq', 'aq')}


def _take(R, sl):
    o = {k: (v[sl].copy() if isinstance(v, np.ndarray) else v) for k, v in R.items()}   # copies: a view keeps the day's rows alive
    return o


def _join(A, B, kind):
    """A's rows then B's (file order), brought to one scale (the larger pp and qp: CARD_D1_V4 rule 1); A may be None"""
    if A is None or len(A['t']) == 0:
        return dict(B)
    if len(B['t']) == 0:
        return dict(A, status=B['status'])
    pp, qp = max(A['pp'], B['pp']), max(A['qp'], B['qp'])
    out = dict(pp=pp, qp=qp, status=B['status'])
    for k in A:
        if k in ('pp', 'qp', 'status'):
            continue
        a, b = A[k], B[k]
        if k in _PX[kind]:
            a, b = _scale_to(a, pp - A['pp']), _scale_to(b, pp - B['pp'])
            if kind == 'ss' and k == 'ap':
                a = np.where(A['ap'] >= BIGP, BIGP, a); b = np.where(B['ap'] >= BIGP, BIGP, b)
        elif k in _QT[kind]:
            a, b = _scale_to(a, qp - A['qp']), _scale_to(b, qp - B['qp'])
        out[k] = np.concatenate([a, b])
    return out


def _fill(R):
    """rows with no stamp at the stamp and arrival of the row before them in file order (D1, D2, D3 rule 1; R1 D family)"""
    t, a = G.fill_no_stamp(R['t'], R['arr'])
    return t, a


# ----------------------------------------------------------------------------------------------------------------- K5, K7, K4 rows
def _top_events(R, t, a, pseudo_first):
    """K5's events (CARD_D1_V4 rule 2): row n with the row before it in file order, stamped as row n, received at the later arrival
    of the two; pseudo_first: the first row read (D's in phase A; the CARRY's first in phase B) also stands as an event of flow 0,
    counted in no window (not in N), so that it can be 'the row in force before' a window (rule 18: its own bad and one-sided marks);
    in phase A every window holding D's first row is recomputed in phase B with the row before it from the CARRY."""
    n = len(t)
    bad, dup = R['bad'], R['dup']
    one = (R['bp'] == 0) | (R['ap'] == 0)
    p = 1 if (pseudo_first and n >= 1) else 0                  # slot 0: the pseudo first event (memory: written in place, no copy)
    m = max(n - 1, 0) + p
    ev = dict(e=np.zeros(m, np.int64), dep=np.zeros(m, np.int64), dnet=np.zeros(m, np.int64), dgross=np.zeros(m, np.int64),
              bad=np.zeros(m, bool), nol=np.zeros(m, bool), pseudo=np.zeros(m, bool))
    if n >= 1:
        ev['ts'] = t if p else t[1:]                            # an event is stamped as its row n (the pseudo: the first row)
        ev['r'] = np.empty(m, np.int64)
        if p:
            ev['r'][0] = a[0]; ev['pseudo'][0] = True
        np.maximum(a[1:], a[:-1], out=ev['r'][p:])
        np.logical_or(bad[1:], bad[:-1], out=ev['bad'][p:])
        np.logical_or(one[1:], one[:-1], out=ev['nol'][p:])
        ev['badcur'] = bad if p else bad[1:]
        ev['onecur'] = one if p else one[1:]
        if p:
            ev['dup'] = dup.copy(); ev['dup'][0] = False
        else:
            ev['dup'] = dup[1:]
    else:
        z = np.zeros(0, np.int64); zb = np.zeros(0, bool)
        ev.update(ts=z, r=z, badcur=zb, onecur=zb, dup=zb)
    if n >= 2:
        bp0, bp1, bq0, bq1 = R['bp'][:-1], R['bp'][1:], R['bq'][:-1], R['bq'][1:]
        ap0, ap1, aq0, aq1 = R['ap'][:-1], R['ap'][1:], R['aq'][:-1], R['aq'][1:]
        E = ev['e'][p:]                                         # the paper's e_n in contracts
        E[:] = np.where(bp1 >= bp0, bq1, 0)
        E -= np.where(bp1 <= bp0, bq0, 0)
        E -= np.where(ap1 <= ap0, aq1, 0)
        E += np.where(ap1 >= ap0, aq0, 0)
        np.add(R['bq'][1:], R['aq'][1:], out=ev['dep'][p:])
        db = np.where(bp1 >= bp0, bp1 * bq1, 0)                 # D1's dollars (the raw check a)
        db -= np.where(bp1 <= bp0, bp0 * bq0, 0)
        da = np.where(ap1 >= ap0, ap0 * aq0, 0)
        da -= np.where(ap1 <= ap0, ap1 * aq1, 0)
        np.add(db, da, out=ev['dnet'][p:])
        np.abs(db, out=db); np.abs(da, out=da)
        np.add(db, da, out=ev['dgross'][p:])
        del db, da, E
    keep = ev['ts'] != G.NO_STAMP                               # the first rows with no stamp and none before: in no window
    if not keep.all():
        k0 = int(np.argmax(keep)) if keep.any() else len(keep)
        if keep[k0:].all():                                     # they lead (filled stamps): a slice, no copy
            ev = {k: v[k0:] for k, v in ev.items()}
        else:
            ev = {k: v[keep] for k, v in ev.items()}
    ts = ev['ts']
    if len(ts) > 1 and np.any(ts[1:] < ts[:-1]):
        o = np.argsort(ts, kind='stable')
        ev = {k: v[o] for k, v in ev.items()}
    return ev


def _k5(R, t, a, u, day0, d_ok, m1_ok, pseudo_first):
    # the holes first (memory: the kernel's day-long temporaries are not stacked on the events' arrays)
    holes = {W: (~G.seen_all(t, a, u, W, CAP_BT, no_stamp='fill') if len(t) else np.ones(len(u), bool)) for W in W5}
    ev = _top_events(R, t, a, pseudo_first)
    real = ~ev['pseudo']
    cols = [ev['e'], ev['dep'], real, ev['bad'], ev['nol'], ev['dup'], ev['dnet'], ev['dgross']]      # views (memory): no stacked copy
    pi = np.flatnonzero(ev['pseudo'])
    if len(pi) == 0:
        tr_, rr_ = ev['ts'], ev['r']
    elif len(pi) == 1 and pi[0] == 0:
        tr_, rr_ = ev['ts'][1:], ev['r'][1:]
    else:
        tr_, rr_ = ev['ts'][real], ev['r'][real]
    out = {}
    sums = wsum_windows(ev['ts'], ev['r'], cols, u, W5)
    sc = np.full(len(u), R['pp'] + R['qp'], np.int8)
    for W in W5:
        s = sums[W]
        lo, _ = _win_idx(ev['ts'], u, W)
        has = lo > 0
        prev = np.maximum(lo - 1, 0)
        badc = has & (ev['badcur'][prev] if len(prev) and len(ev['ts']) else False)
        onec = has & (ev['onecur'][prev] if len(prev) and len(ev['ts']) else False)
        hole = holes[W]
        nofile = _need(u, W + CAP_BT, day0, d_ok, m1_ok)
        ka = wmax_arr(tr_, rr_, u, W)
        out[W] = dict(ofi=s[0], dep=s[1], N=s[2], nofile=nofile, hole=hole,
                      bad=(s[3] > 0) | badc, nol=(s[4] > 0) | onec, dup=s[5] > 0, ka=ka, dnet=s[6], dgross=s[7], sc=sc)
    return out


def _k7(R, t_raw, a_raw, u, day0, d_ok, m1_ok, nD0):
    """K7 on the good rows (C12 family: a row with no stamp is bad, on its own -1 stamp, never in a window); nD0 = the index of D's
    first row in R (the rows before are the CARRY's)"""
    good = ~R['bad']
    allg = bool(good.all())
    gi = None if allg else np.flatnonzero(good)                 # None: every row good, views (memory)
    tg, ag = _sel(t_raw, gi), _sel(a_raw, gi)
    ng = len(tg)
    if ng >= 1:
        bpg, apg = _sel(R['bp'], gi), _sel(R['ap'], gi)
        tick = np.zeros(ng, bool)
        tick[1:] = (bpg[1:] != bpg[:-1]) | (apg[1:] != apg[:-1])                  # against the good row before (file order)
    else:
        tick = np.zeros(0, bool)
    bi = np.flatnonzero(R['bad'] & ~R['nost'])
    out = {}
    # the samples: every whole second from u[0] - 30 s to u[-1]
    s0 = int(u[0]) - max(W7)
    xs = s0 + US * np.arange((int(u[-1]) - s0) // US + 1, dtype=np.int64)
    if ng:
        f = G.in_force(tg, ag, _ones(ng), _ones(ng, bool), xs, CAP_BT, no_stamp='drop')
        known = f['has'] & f['fresh_stamp']                                         # C12 rule 4: in force and stamped within 30 s
        kax = np.where(f['row'] >= 0, f['known_at'], -1)
        rw = np.maximum(f['row'], 0)
        fromD = f['has'] & ((rw if gi is None else gi[rw]) >= nD0)
    else:
        known = np.zeros(len(xs), bool); kax = np.full(len(xs), -1, np.int64); fromD = np.zeros(len(xs), bool)
    unk = np.concatenate([[0], np.cumsum(~known)])
    xi = (u - s0) // US                                                             # the index of the sample at u
    cnts = wsum_windows(tg[tick], ag[tick], np.ones((1, int(tick.sum())), np.int64), u, W7)
    nbads = wsum_windows(t_raw[bi], a_raw[bi], np.ones((1, len(bi)), np.int64), u, W7)
    for W in W7:
        ws = W // US
        cnt, nbad = cnts[W][0], nbads[W][0]
        holes = (unk[xi + 1] - unk[xi - ws]) > 0
        lo_i = xi - ws
        need = ((u - W) < day0) | ~fromD[lo_i]
        nofile = np.zeros(len(u), bool) if d_ok else np.ones(len(u), bool)
        if not m1_ok:
            nofile |= need
        kat = wmax_arr(tg[tick], ag[tick], u, W)
        kas = np.lib.stride_tricks.sliding_window_view(kax, ws + 1)[lo_i].max(axis=1)
        out[W] = dict(cnt=cnt, nbad=nbad, hole=holes, nofile=nofile, ka=np.maximum(kat, kas))
    return out


def _k4_force(R, t, a, u):
    """K4's row in force at the moments u (CARD_D2_V3 rules 2, 3): one kernel call serves the counts and the points (memory, time)"""
    f = G.in_force(t, a, _ones(len(t)), ~R['bad'], u, CAP_BT, bad_ends=True, no_stamp='fill')
    return f


def _k4_at(fsec, day0, u):
    """K4's row in force at u from the call on every whole second 00:00:01 to 24:00:00 (fsec); None when u is not among them"""
    if fsec is None or len(u) == 0:
        return None
    k = (np.asarray(u, np.int64) - day0)
    if (k % US).any() or k.min() < US or k.max() > DAY:
        return None
    i = k // US - 1
    return {kk: (v[i] if isinstance(v, np.ndarray) else v) for kk, v in fsec.items()}


def _k4_points(R, t, a, u, day0, d_ok, m1_ok, fsec=None):
    """K4's top at the points: the row in force (the last row read, good or bad, in file order, stamped and received by u: CARD_D2_V3
    rule 2), seen (a row read stamped in [u - 30 s, u] and received by u: rule 3), its bucket, spread and mid at the rows' scale"""
    P = len(u)
    if len(t):
        f = _k4_at(fsec, day0, u) or _k4_force(R, t, a, u)
        r = np.maximum(f['row'], 0); row = f['row'] >= 0
        seen = f['seen']; good = f['has']
        qb, qa = R['bq'][r], R['aq'][r]
        tot = qb + qa
        b = np.where(row & (tot > 0), np.minimum((10 * qb) // np.maximum(tot, 1), NB - 1), 0)
        spr = np.where(row, R['ap'][r] - R['bp'][r], 0); m2 = np.where(row, R['bp'][r] + R['ap'][r], 0)
        ka = np.where(row, f['known_at'], -1)
        mnum = np.where(row, R['ap'][r] * qb + R['bp'][r] * qa, 0); mden = np.where(row, tot, 0)      # D2 S01 (the raw check c)
    else:
        seen = good = np.zeros(P, bool); b = spr = m2 = mnum = mden = np.zeros(P, np.int64); ka = np.full(P, -1, np.int64)
    nofile = _need(u, CAP_BT, day0, d_ok, m1_ok)
    code = np.where(nofile, 1, np.where(~seen, 2, np.where(~good, 3, 0))).astype(np.int8)
    return dict(code=code, b=b.astype(np.int8), spr=spr.astype(np.int64), m2=m2.astype(np.int64), ka=ka.astype(np.int64),
                mnum=mnum.astype(np.int64), mden=mden.astype(np.int64), pp=np.full(P, R['pp'], np.int8))


def k4_counts(R, day0, fsec=None):
    """K4's counts of one coin-day (phase A, D's rows only): the row in force at every whole second 00:00:30 to 23:59:59, good and
    seen, its state (bucket, spread in the day's ticks) and the pairs (s, s + 1 s) on grid; the tick = the gcd of the day's good best
    bid and ask prices (the reader's integers at 10^pp; exchangeInfo not held). Returns the counts before the mirror."""
    z = dict(tick=None, c0=np.zeros((NSTATE, NSTATE), np.int64), ct=np.zeros((NSTATE, NSTATE), np.int64),
             cr=np.zeros((NSTATE, 2 * KMAX + 1), np.int64), ngood=0, ndrop=0)
    if len(R['t']) == 0 or (~R['bad']).sum() == 0:
        return z
    g = ~R['bad']
    gs = None if g.all() else g
    tk = int(np.gcd(np.gcd.reduce(_sel(R['bp'], gs)), np.gcd.reduce(_sel(R['ap'], gs))))
    if tk <= 0:
        return z
    tick = Fraction(tk, 10 ** R['pp'])
    t, a = (R['t_f'], R['a_f']) if 't_f' in R else _fill(R)                      # phase A's filled stamps (memory: no second fill)
    s = day0 + US * np.arange(30, 86_400, dtype=np.int64)                         # 00:00:30 to 23:59:59 (K4 formula: the first 30 s out)
    f = _k4_at(fsec, day0, s) or _k4_force(R, t, a, s)
    r = np.maximum(f['row'], 0)
    ok = f['seen'] & f['has']
    qb, qa = R['bq'][r], R['aq'][r]
    b = np.minimum((10 * qb) // np.maximum(qb + qa, 1), NB - 1)
    spr = R['ap'][r] - R['bp'][r]
    S = spr // tk
    ong = ok & (spr % tk == 0) & (S >= 1) & (S <= NSP)
    st = b * NSP + (S - 1)
    m2 = R['bp'][r] + R['ap'][r]
    pv = ong[:-1] & ong[1:]
    i, j = st[:-1][pv], st[1:][pv]
    dm = (m2[1:][pv] - m2[:-1][pv]) // tk                                           # half ticks: (M' - M) / (tick / 2)
    keep = np.abs(dm) <= KMAX
    ndrop = int((~keep).sum())
    i, j, dm = i[keep], j[keep], dm[keep]
    z0 = dm == 0
    c0 = np.bincount(i[z0] * NSTATE + j[z0], minlength=NSTATE * NSTATE).reshape(NSTATE, NSTATE)
    ct = np.bincount(i[~z0] * NSTATE + j[~z0], minlength=NSTATE * NSTATE).reshape(NSTATE, NSTATE)
    cr = np.bincount(i[~z0] * (2 * KMAX + 1) + (dm[~z0] + KMAX), minlength=NSTATE * (2 * KMAX + 1)).reshape(NSTATE, 2 * KMAX + 1)
    return dict(tick=tick, c0=c0.astype(np.int64), ct=ct.astype(np.int64), cr=cr.astype(np.int64), ngood=int(keep.sum()), ndrop=ndrop)


def _mirror_idx():
    b = np.arange(NSTATE) // NSP; S = np.arange(NSTATE) % NSP
    return (NB - 1 - b) * NSP + S


def chain_gstar(Q, R1, T, tick):
    """Stoikov's G* per state in USDT: g1 = (I - Q)^-1 R1 k, B = (I - Q)^-1 T, G* = sum of g_n until max |g_n| < 1e-12 x tick
    (at most 1,000 terms); k the moves -8 .. +8 half ticks in USDT. Returns (G*, ok); ok False: I - Q singular or not converged."""
    n = len(Q)
    A = np.eye(n) - Q
    k = np.arange(-KMAX, KMAX + 1, dtype=np.float64) * (float(tick) / 2) if R1.shape[1] == 2 * KMAX + 1 else None
    return _gstar(A, R1, T, tick, k)


def _gstar(A, R1, T, tick, kvec):
    with np.errstate(all='ignore'):                     # macOS Accelerate raises spurious flags in matmul; finiteness is checked
        if np.linalg.matrix_rank(A) < len(A):
            return None, False
        try:
            g = np.linalg.solve(A, R1 @ kvec)
            B = np.linalg.solve(A, T)
        except np.linalg.LinAlgError:
            return None, False
        thr = 1e-12 * float(tick)
        Gs = np.zeros(len(A))
        for _ in range(1000):
            if not np.isfinite(g).all():
                return None, False
            Gs += g
            if np.max(np.abs(g)) < thr:
                return Gs, True
            g = B @ g
    return None, False


def k4_fit(days):
    """K4's chain of one coin from the 14 days' counts (each a k4_counts dict, or None when that day is missing): dict(reason, gstar,
    visited, tick); reason None or NO_HISTORY, FEW_VALUES, FIT_TICK_CHANGED, FIT_SINGULAR (that order)"""
    if len(days) < FIT_DAYS or any(d is None for d in days):
        return dict(reason='NO_HISTORY')
    ticks = {d['tick'] for d in days if d['tick'] is not None}
    ng = sum(int(d['ngood']) for d in days)
    if ng < FEW_K4:
        return dict(reason='FEW_VALUES')
    if len(ticks) != 1:
        return dict(reason='FIT_TICK_CHANGED')
    tick = ticks.pop()
    c0 = sum(d['c0'] for d in days); ct = sum(d['ct'] for d in days); cr = sum(d['cr'] for d in days)
    mi = _mirror_idx()
    c0m = c0 + c0[np.ix_(mi, mi)]
    ctm = ct + ct[np.ix_(mi, mi)]
    crm = cr + cr[mi][:, ::-1]                                                     # mirrored: (9 - b, S), -dM
    n = c0m.sum(1) + ctm.sum(1)
    vis = n > 0
    nn = np.where(vis, n, 1).astype(np.float64)[:, None]
    Q = np.where(vis[:, None], c0m / nn, 0.0); T = np.where(vis[:, None], ctm / nn, 0.0); R1 = np.where(vis[:, None], crm / nn, 0.0)
    gs, ok = chain_gstar(Q, R1, T, tick)
    if not ok:
        return dict(reason='FIT_SINGULAR')
    return dict(reason=None, gstar=gs, visited=vis, tick=tick)


# ----------------------------------------------------------------------------------------------------------------- K6
def _ss_events(R, t, a, pseudo_first):
    n = len(t)
    one = ((R['bp'][:, 0] == 0) | (R['ap'][:, 0] == 0) | (R['ap'][:, 0] >= BIGP)) if n else np.zeros(0, bool)
    if n >= 2:
        bp0, bp1, bq0, bq1 = R['bp'][:-1], R['bp'][1:], R['bq'][:-1], R['bq'][1:]
        ap0, ap1, aq0, aq1 = R['ap'][:-1], R['ap'][1:], R['aq'][:-1], R['aq'][1:]
        e = np.where(bp1 >= bp0, bq1, 0)                                            # [events x 10] (in place: memory)
        e -= np.where(bp1 <= bp0, bq0, 0)
        e -= np.where(ap1 <= ap0, aq1, 0)
        e += np.where(ap1 >= ap0, aq0, 0)
        db = np.where(bp1 >= bp0, bp1 * bq1, 0)                                     # D4's dollars (the raw check b)
        db -= np.where(bp1 <= bp0, bp0 * bq0, 0)
        A0 = np.where(ap0 >= BIGP, 0, ap0)
        da = np.where(ap1 >= ap0, A0 * aq0, 0); del A0
        A1 = np.where(ap1 >= BIGP, 0, ap1)
        da -= np.where(ap1 <= ap0, A1 * aq1, 0); del A1
        dnet = (db + da).sum(1)
        np.abs(db, out=db); np.abs(da, out=da); db += da
        dgross = db.sum(1); del db, da
        ev = dict(ts=t[1:], r=np.maximum(a[1:], a[:-1]), e=e, dep=(R['bq'][1:] + R['aq'][1:]).sum(1),
                  bad=R['bad'][1:] | R['bad'][:-1], nol=one[1:] | one[:-1], dnet=dnet, dgross=dgross)
    else:
        ev = dict(ts=np.zeros(0, np.int64), r=np.zeros(0, np.int64), e=np.zeros((0, LEVELS), np.int64), dep=np.zeros(0, np.int64),
                  bad=np.zeros(0, bool), nol=np.zeros(0, bool), dnet=np.zeros(0, np.int64), dgross=np.zeros(0, np.int64))
    ev['pseudo'] = np.zeros(len(ev['ts']), bool)
    keep = ev['ts'] != G.NO_STAMP
    if not keep.all():
        ev = {k: v[keep] for k, v in ev.items()}
    ts = ev['ts']
    if len(ts) > 1 and np.any(ts[1:] < ts[:-1]):
        o = np.argsort(ts, kind='stable')
        ev = {k: v[o] for k, v in ev.items()}
    return ev


def _k6(R, t, a, u, day0, d_ok, m1_ok):
    ev = _ss_events(R, t, a, False)
    ne = len(ev['ts'])
    cols = [ev['e'][:, lv] for lv in range(LEVELS)] + [ev['dep'], _ones(ne, bool), ev['bad'], ev['nol'], ev['dnet'], ev['dgross']]   # views
    sc = np.full(len(u), R['pp'] + R['qp'], np.int8)
    out = {}
    sums = wsum_windows(ev['ts'], ev['r'], cols, u, W6)
    for W in W6:
        s = sums[W]
        hole = ~G.seen_all(t, a, u, W, CAP_SS, no_stamp='fill') if len(t) else np.ones(len(u), bool)
        nofile = _need(u, W + CAP_SS, day0, d_ok, m1_ok)
        out[W] = dict(ofi=s[:LEVELS].T.copy(), dep=s[LEVELS], N=s[LEVELS + 1], bad=s[LEVELS + 2] > 0, nol=s[LEVELS + 3] > 0,
                      hole=hole, nofile=nofile, ka=wmax_arr(ev['ts'], ev['r'], u, W), dnet=s[LEVELS + 4], dgross=s[LEVELS + 5], sc=sc)
    return out


def k6_vectors(o):
    """the valued ofi vectors (ofi^m = OFI^m / Q, Q = the levels' mean depth a side) of a K6 window result; NaN rows where not valued"""
    ok = ~(o['nofile'] | o['hole'] | o['bad'] | o['nol']) & (o['N'] > 0) & (o['dep'] > 0)
    v = np.full(o['ofi'].shape, np.nan)
    if ok.any():
        v[ok] = (20.0 * o['N'][ok, None] * o['ofi'][ok].astype(np.float64)) / o['dep'][ok, None].astype(np.float64)
    return v, ok


def k6_weights(n, s, ss):
    """the first principal vector of the covariance (about the mean, divided by n): (w, reason); w signed so sum w > 0 and scaled to
    sum |w| = 1; FIT_DEGENERATE: a zero covariance, the two largest eigenvalues within 1e-12 relative, |sum w| <= 1e-12 sum |w|"""
    n = float(n)
    mu = np.asarray(s, np.float64) / n
    cov = np.asarray(ss, np.float64) / n - np.outer(mu, mu)
    cov = (cov + cov.T) / 2
    if not np.any(cov != 0):
        return None, 'FIT_DEGENERATE'
    lam, vec = np.linalg.eigh(cov)
    l1, l2 = lam[-1], lam[-2]
    if abs(l1 - l2) <= 1e-12 * abs(l1):
        return None, 'FIT_DEGENERATE'
    return sign_scale(vec[:, -1])


def sign_scale(w):
    """the eigenvector signed so that sum w > 0 and scaled to sum |w| = 1; |sum w| <= 1e-12 sum |w|: FIT_DEGENERATE (no sign)"""
    w = np.asarray(w, np.float64)
    sw, aw = w.sum(), np.abs(w).sum()
    if abs(sw) <= 1e-12 * aw:
        return None, 'FIT_DEGENERATE'
    if sw < 0:
        w = -w
    return w / np.abs(w).sum(), None


def k6_fit(days, W):
    """K6's weights for one coin and window from the 14 days' statistics (k6 stats dicts or None): (w, reason)"""
    if len(days) < FIT_DAYS or any(d is None for d in days):
        return None, 'NO_HISTORY'
    n = sum(int(d['n%d' % (W // US)]) for d in days)
    if n < FEW_K6:
        return None, 'FEW_VALUES'
    s = sum(np.asarray(d['s%d' % (W // US)], np.float64) for d in days)
    ss = sum(np.asarray(d['ss%d' % (W // US)], np.float64) for d in days)
    return k6_weights(n, s, ss)


# ----------------------------------------------------------------------------------------------------------------- the CARRY
def _tail_start(t, a, good, E, keep):
    """the first index of the rows the CARRY keeps (file order, contiguous to the end): the rows stamped in the last 'keep' before
    E, the rows not in force at E (max(t, arr) > E), the last row and the last good row, the rows in force at E (any, good), the row
    with the latest stamp before E - keep (the row in force before a window), each with the row before it"""
    n = len(t)
    if n == 0 or _FULL_B:
        return 0
    eff = np.maximum(t, a)
    cand = [n - 1]
    w = np.flatnonzero((t >= E - keep) | (eff > E))
    if len(w):
        cand.append(int(w[0]))
    gi = np.flatnonzero(good)
    if len(gi):
        cand.append(int(gi[-1]))
        ge = np.flatnonzero(good & (eff <= E))
        if len(ge):
            cand.append(int(ge[-1]))
    ae = np.flatnonzero(eff <= E)
    if len(ae):
        cand.append(int(ae[-1]))
    before = np.flatnonzero((t < E - keep) & (t != G.NO_STAMP))
    if len(before):
        cand.append(int(before[np.argmax(t[before])]))
    return max(min(cand) - 1, 0)


def _pack_rows(rows, kind, coins):
    """per-coin rows to flat arrays with offsets (the CARRY's npz)"""
    out = {}
    keys = ('t', 'arr', 'bp', 'ap', 'bq', 'aq', 'bad', 'dup', 'nost') if kind == 'bt' else ('t', 'arr', 'bp', 'ap', 'bq', 'aq', 'bad', 'nost')
    off = [0]
    for c in coins:
        off.append(off[-1] + len(rows[c]['t']))
    out[kind + '_off'] = np.asarray(off, np.int64)
    for k in keys:
        parts = [rows[c][k] for c in coins]
        out['%s_%s' % (kind, k)] = np.concatenate(parts) if parts else np.zeros(0)
    out[kind + '_pp'] = np.asarray([rows[c]['pp'] for c in coins], np.int64)
    out[kind + '_qp'] = np.asarray([rows[c]['qp'] for c in coins], np.int64)
    out[kind + '_status'] = np.asarray([rows[c]['status'] for c in coins])
    return out


def _unpack_rows(carry, kind, coin):
    if carry is None:
        return None
    coins = [str(x) for x in carry['coins']]
    if coin not in coins:
        return None
    i = coins.index(coin)
    off = carry[kind + '_off']
    sl = slice(int(off[i]), int(off[i + 1]))
    keys = ('t', 'arr', 'bp', 'ap', 'bq', 'aq', 'bad', 'dup', 'nost') if kind == 'bt' else ('t', 'arr', 'bp', 'ap', 'bq', 'aq', 'bad', 'nost')
    d = {k: np.asarray(carry['%s_%s' % (kind, k)][sl]) for k in keys}
    for k in ('bad', 'nost') + (('dup',) if kind == 'bt' else ()):
        d[k] = d[k].astype(bool)
    for k in ('t', 'arr', 'bp', 'ap', 'bq', 'aq'):
        d[k] = d[k].astype(np.int64)
    d.update(pp=int(carry[kind + '_pp'][i]), qp=int(carry[kind + '_qp'][i]), status=str(carry[kind + '_status'][i]))
    return d


def carry_sha16(carry):
    """sha16 of a CARRY (key by key, sorted: name, dtype, shape, bytes); D+1's phase B refuses one not in D's manifest (C3)"""
    h = hashlib.sha256()
    for k in sorted(carry):
        a = np.ascontiguousarray(np.asarray(carry[k]))
        h.update(k.encode()); h.update(str(a.dtype).encode()); h.update(str(a.shape).encode())
        h.update(a.tobytes() if a.dtype.kind not in 'OU' else '\x1f'.join(map(str, a.ravel())).encode())
    return h.hexdigest()[:16]


# ----------------------------------------------------------------------------------------------------------------- phase A
def _firsts(t, a, good):
    """T*_D: the latest of D's first row's stamp, the first moment a row of D is in force, the first good row's stamp and arrival"""
    if len(t) == 0:
        return None
    eff = np.maximum(t, a); v = t != G.NO_STAMP
    x = [int(t[v][0]) if v.any() else 0, int(eff[v].min()) if v.any() else 0]
    if not good.any():                          # no good row in D: T* undefined, the head keeps the day and phase B redoes it
        return None                             # as for a missing file (METRIC_AUDIT2 03:15:22Z: K7 reads D-1 all day)
    x += [int(t[good][0]), int(eff[good].min())]
    return max(x)


def _coin_a(D, day0, pk_bt, pk_ss):
    ua = C.grid_a(D, '5s')
    E = day0 + DAY
    o = {}
    # ---- the bookTicker: K4 counts, K4 points, K5, K7
    R = _bt_rows(pk_bt)
    d_ok = R['status'] != 'NO_FILE'
    t, a = _fill(R) if len(R['t']) else (R['t'], R['arr'])
    R = dict(R, t_f=t, a_f=a)
    o['bt_status'] = R['status']; o['bt_pp'] = R['pp']; o['bt_qp'] = R['qp']
    fsec = _k4_force(R, t, a, day0 + US * np.arange(1, 86_401, dtype=np.int64)) if len(t) else None   # K4: one kernel call
    o['k4c'] = k4_counts(R, day0, fsec)
    o['k4c']['status'] = R['status']
    o['k4'] = _k4_points(R, t, a, ua, day0, d_ok, True, fsec)
    del fsec
    o['k5'] = _k5(R, t, a, ua, day0, d_ok, True, True)
    o['k7'] = _k7(R, R['t'], R['arr'], ua, day0, d_ok, True, 0)
    good = ~R['bad']
    ts = _firsts(t, a, good)
    o['bt_T'] = ts
    lim = E + DAY if _FULL_B else (ts if ts is not None else E) + max(W5) + CAP_BT + HEAD_MARGIN
    o['bt_lim'] = lim
    if len(t):
        hit = np.flatnonzero((t <= lim) | (a <= lim))
        k = int(hit[-1]) + 1 if len(hit) else 0
        o['bt_head'] = _take(R, slice(0, k))
        st = _tail_start(t, a, good, E, KEEP_BT)
        Rt = _take(R, slice(st, len(t)))
        Rt['t'], Rt['arr'] = t[st:], a[st:]                                        # the stamps as filled (D1, D2 rule 1)
        o['bt_tail'] = {k2: v for k2, v in Rt.items() if k2 not in ('t_f', 'a_f')}
    else:
        o['bt_head'] = R
        o['bt_tail'] = {k2: v for k2, v in R.items() if k2 not in ('t_f', 'a_f')}
    o['bt_head'] = {k2: v for k2, v in o['bt_head'].items() if k2 not in ('t_f', 'a_f')}
    # ---- the snapshots: K6
    S = _ss_rows(pk_ss)
    s_ok = S['status'] != 'NO_FILE'
    st_, sa_ = _fill(S) if len(S['t']) else (S['t'], S['arr'])
    S = dict(S, ap=np.where((S['ap'] == 0) & (S['aq'] == 0), BIGP, S['ap']) if len(S['t']) else S['ap'])
    o['ss_status'] = S['status']
    o['k6'] = _k6(S, st_, sa_, ua, day0, s_ok, True)
    sg = ~S['bad']
    tss = _firsts(st_, sa_, sg)
    o['ss_T'] = tss
    lim2 = E + DAY if _FULL_B else (tss if tss is not None else E) + max(W6) + CAP_SS + HEAD_MARGIN
    o['ss_lim'] = lim2
    if len(st_):
        hit = np.flatnonzero((st_ <= lim2) | (sa_ <= lim2))
        k = int(hit[-1]) + 1 if len(hit) else 0
        o['ss_head'] = _take(S, slice(0, k))
        st = _tail_start(st_, sa_, sg, E, KEEP_SS)
        St = _take(S, slice(st, len(st_)))
        St['t'], St['arr'] = st_[st:], sa_[st:]
        o['ss_tail'] = St
    else:
        o['ss_head'] = S; o['ss_tail'] = S
    return o


def phase_a(D, coins, inp):
    """point-local work of D from D's packs only (days in parallel): per coin the K4 counts and points, K5, K6, K7 at the points
    00:00:05 to 24:00:00, D's head and tail rows"""
    day0 = C.day0_us(D)
    packs = inp.get('packs', {})
    return flat({'all': dict(D=str(D)), 'coins': list(coins),         # contract ed7 (NEEDS chunk): 'all.D', 'coins' [chunk coins], 'coin.<C>.*'
                     'coin': {c: _coin_a(D, day0, packs.get('book_ticker', {}).get(c), packs.get('book_snapshot_25', {}).get(c)) for c in coins}})


# ----------------------------------------------------------------------------------------------------------------- phase B
def _merge(A, Bp, P):
    """the written points: 0 .. P from phase B's recompute (Bp), P + 1 .. 17,279 from phase A (index j - 1)"""
    out = np.empty((NPT,) + A.shape[1:], A.dtype)
    out[:P + 1] = Bp[:P + 1]
    out[P + 1:] = A[P:NPT - 1]
    return out


def _mergek(A, Bp, P):
    return {k: _merge(np.asarray(A[k]), np.asarray(Bp[k]), P) for k in A}


_FULL_B = False                               # tests only: phase B recomputes every point (the single pass over D-1 and D joined)


def top_dollars(pk, u, W):
    """the raw check (a) (PRODUCER_BOOKX_V1; FORMULA_D1_V1 reading rules): the events of K5's window of W ending at each u priced
    as D1 (each side at its own prices), exact: (net X, gross G) as Fractions in USDT; a window with a bad event row gives (None, None)"""
    R = _bt_rows(pk)
    t, a = _fill(R)
    ev_t, ev_r = t[1:], np.maximum(a[1:], a[:-1])
    bp0, bp1, bq0, bq1 = R['bp'][:-1], R['bp'][1:], R['bq'][:-1], R['bq'][1:]
    ap0, ap1, aq0, aq1 = R['ap'][:-1], R['ap'][1:], R['aq'][:-1], R['aq'][1:]
    out = []
    sc = 10 ** (R['pp'] + R['qp'])
    for uu in np.atleast_1d(u).tolist():
        m = np.flatnonzero((ev_t > uu - W) & (ev_t <= uu) & (ev_r <= uu))
        if (R['bad'][1:][m] | R['bad'][:-1][m]).any():
            out.append((None, None)); continue
        X = Gs = 0
        for i in m.tolist():
            b = (int(bp1[i]) * int(bq1[i]) if bp1[i] >= bp0[i] else 0) - (int(bp0[i]) * int(bq0[i]) if bp1[i] <= bp0[i] else 0)
            s = (int(ap0[i]) * int(aq0[i]) if ap1[i] >= ap0[i] else 0) - (int(ap1[i]) * int(aq1[i]) if ap1[i] <= ap0[i] else 0)
            X += b + s; Gs += abs(b) + abs(s)
        out.append((Fraction(X, sc), Fraction(Gs, sc)))
    return out


def _coin_b(D, day0, c, pa, carry_in, stats_days, fitc):
    u = C.grid(D, '5s')
    E = day0 + DAY
    out = {}
    # ---------------- bookTicker
    cb = _unpack_rows(carry_in, 'bt', c)
    m1_ok = cb is not None and cb['status'] != 'NO_FILE'
    d_ok = pa['bt_status'] != 'NO_FILE'
    head = pa['bt_head']
    J = _join(cb, head, 'bt') if cb is not None else head
    nD0 = len(cb['t']) if cb is not None else 0
    t, a = _fill(J) if len(J['t']) else (J['t'], J['arr'])
    Tst = [day0 + 1]
    if pa['bt_T'] is not None:
        Tst.append(pa['bt_T'])
    else:
        Tst.append(E)
    if cb is not None and len(cb['t']):
        Tst.append(int(np.max(np.maximum(cb['t'], cb['arr']))))
    Tst = max(Tst)
    reach = E if _FULL_B else Tst + max(W5) + CAP_BT + STEP
    if reach > pa['bt_lim'] + 1 and pa['bt_T'] is not None:     # no exemption at reach >= E (METRIC_AUDIT2 03:01:47Z: rows past lim missing)
        raise ValueError('%s %s: the CARRY reaches past D\'s head rows (skew over %d s)' % (D, c, HEAD_MARGIN // US))
    P = int(min(np.searchsorted(u, reach, side='right') - 1, NPT - 1))
    up = u[:P + 1]
    k4p = _k4_points(J, t, a, up, day0, d_ok, m1_ok)
    k5p = _k5(J, t, a, up, day0, d_ok, m1_ok, True)
    k7p = _k7(J, J['t'], J['arr'], up, day0, d_ok, m1_ok, nD0)
    k4 = _mergek(pa['k4'], k4p, P)
    k5 = {W: _mergek(pa['k5'][W], k5p[W], P) for W in W5}
    k7 = {W: _mergek(pa['k7'][W], k7p[W], P) for W in W7}
    out.update(_names_k5(k5, u, pa['bt_qp'], J['qp'] if len(J['t']) else pa['bt_qp'], P))
    out.update(_names_k7(k7, u))
    out.update(_names_k4(k4, u, day0, pa['bt_pp'], J['pp'] if len(J['t']) else pa['bt_pp'], P, fitc['k4']))
    # ---------------- snapshots
    cs = _unpack_rows(carry_in, 'ss', c)
    s1_ok = cs is not None and cs['status'] != 'NO_FILE'
    s_ok = pa['ss_status'] != 'NO_FILE'
    sh = pa['ss_head']
    JS = _join(cs, sh, 'ss') if cs is not None else sh
    st_, sa_ = _fill(JS) if len(JS['t']) else (JS['t'], JS['arr'])
    Ts = [day0 + 1, pa['ss_T'] if pa['ss_T'] is not None else E]
    if cs is not None and len(cs['t']):
        Ts.append(int(np.max(np.maximum(cs['t'], cs['arr']))))
    reach2 = E if _FULL_B else max(Ts) + max(W6) + CAP_SS + STEP
    if reach2 > pa['ss_lim'] + 1 and pa['ss_T'] is not None:   # no exemption at reach >= E (METRIC_AUDIT2 03:01:47Z)
        raise ValueError('%s %s: the snapshot CARRY reaches past D\'s head rows' % (D, c))
    P2 = int(min(np.searchsorted(u, reach2, side='right') - 1, NPT - 1))
    k6p = _k6(JS, st_, sa_, u[:P2 + 1], day0, s_ok, s1_ok)
    k6 = {W: _mergek(pa['k6'][W], k6p[W], P2) for W in W6}
    out.update(_names_k6(k6, u, day0, fitc['k6']))
    # ---------------- D's statistics (X5: data of day D, known at 24:00 of D) and the CARRY rows
    st6 = {'status': pa['ss_status']}
    for W in W6:
        v, ok = k6_vectors({k: x[::12] for k, x in k6[W].items()})
        vv = v[ok]
        st6['n%d' % (W // US)] = int(ok.sum())
        st6['s%d' % (W // US)] = vv.sum(0) if len(vv) else np.zeros(LEVELS)
        with np.errstate(all='ignore'):
            st6['ss%d' % (W // US)] = vv.T @ vv if len(vv) else np.zeros((LEVELS, LEVELS))
    tail_b = _tail_join(cb, pa['bt_tail'], 'bt', E, KEEP_BT)
    tail_s = _tail_join(cs, pa['ss_tail'], 'ss', E, KEEP_SS)
    m = slice(None, None, 12)
    rc = dict(d1net=k5[60 * US]['dnet'][m], d1gross=k5[60 * US]['dgross'][m], d1sc=k5[60 * US]['sc'][m],
              d4net=k6[60 * US]['dnet'][m], d4gross=k6[60 * US]['dgross'][m], d4sc=k6[60 * US]['sc'][m],
              mnum=k4['mnum'][m], mden=k4['mden'][m], mpp=k4['pp'][m])
    return out, dict(k4=pa['k4c'], k6=st6), tail_b, tail_s, rc


def _tail_join(cin, tail, kind, E, keep):
    J = _join(cin, tail, kind) if cin is not None else tail
    J = dict(J)
    if len(J['t']):
        t, a = G.fill_no_stamp(J['t'], J['arr'])
        st = _tail_start(t, a, ~J['bad'], E, keep)
        J = _take(J, slice(st, len(t)))
        J['t'], J['arr'] = t[st:], a[st:]
    J['status'] = tail['status']
    return J


def _names_k5(k5, u, qp_d, qp_j, P):
    out = {}
    for W, (sa, sb) in zip(W5, (('S03', 'S04'), ('S05', 'S06'))):
        o = k5[W]
        q = np.full(NPT, float(10 ** qp_d)); q[:P + 1] = float(10 ** qp_j)
        f1 = _first(R5, dict(NO_FILE=o['nofile'], BOOK_HOLE=o['hole'], BAD_INPUT=o['bad'], NO_LEVELS=o['nol']), 0, NPT)
        f2 = _first(R5, dict(NO_FILE=o['nofile'], BOOK_HOLE=o['hole'], BAD_INPUT=o['bad'], NO_LEVELS=o['nol'],
                             NO_EVENTS=o['N'] == 0), 0, NPT)
        va = np.where(f1 == 0, o['ofi'] / q, np.nan)
        with np.errstate(divide='ignore', invalid='ignore'):
            vb = np.where(f2 == 0, (2.0 * o['N']) * o['ofi'].astype(np.float64) / o['dep'].astype(np.float64), np.nan)
        for s, v, f in ((sa, va, f1), (sb, vb, f2)):
            ka = np.where(f == 0, np.where(o['ka'] >= 0, o['ka'], u), u)
            out[s] = dict(value=v.astype(np.float64), empty=_codes(f, R5, R5), stale=(f == R5.index('BOOK_HOLE') + 1).astype(np.int8),
                          known_at=ka.astype(np.int64), flags=np.where((f == 0) & o['dup'], 1, 0).astype(np.uint16))
    return out


def _names_k7(k7, u):
    out = {}
    for W, s in zip(W7, ('S09', 'S10')):
        o = k7[W]
        f = _first(R7, dict(NO_FILE=o['nofile'], TOP_HOLE=o['hole']), 0, NPT)
        v = np.where(f == 0, o['cnt'] / (W / US), np.nan)
        ka = np.where(f == 0, np.where(o['ka'] >= 0, o['ka'], u), u)
        out[s] = dict(value=v.astype(np.float64), empty=_codes(f, R7, R7), stale=(f == 2).astype(np.int8), known_at=ka.astype(np.int64),
                      flags=np.where((f == 0) & (o['nbad'] > 0), 1, 0).astype(np.uint16))
    return out


def _names_k4(k4, u, day0, pp_d, pp_j, P, fit):
    code = k4['code']
    conds = dict(NO_FILE=code == 1, BOOK_HOLE=code == 2, BAD_INPUT=code == 3)
    pp = np.full(NPT, pp_d, np.int64); pp[:P + 1] = pp_j
    v1 = np.full(NPT, np.nan); v2 = np.full(NPT, np.nan)
    if fit.get('reason'):
        conds[fit['reason']] = np.ones(NPT, bool)
    else:
        tick = fit['tick']
        den = 10 ** pp
        # S = spread / tick: spread_int / 10^pp / (num / tden) = spread_int * tden / (num * 10^pp)
        num, tden = tick.numerator, tick.denominator
        x = k4['spr'].astype(object) * tden
        y = num * den.astype(object)
        S = np.where(x % y == 0, x // y, 0).astype(np.int64)
        off = (S < 1) | (S > NSP)
        st = k4['b'].astype(np.int64) * NSP + np.clip(S - 1, 0, NSP - 1)
        unv = ~fit['visited'][st]
        conds['SPREAD_OFF_GRID'] = off & (code == 0)
        conds['STATE_UNVISITED'] = unv & ~off & (code == 0)
        Mx = k4['m2'] / (2.0 * den)
        gs = fit['gstar'][st]
        with np.errstate(divide='ignore', invalid='ignore'):
            v1 = Mx + gs
            v2 = gs / Mx * 10_000.0
    f = _first(O4, conds, 0, NPT)
    ka = np.where(f == 0, np.maximum(k4['ka'], day0), u)
    out = {}
    for s, v in (('S01', v1), ('S02', v2)):
        out[s] = dict(value=np.where(f == 0, v, np.nan).astype(np.float64), empty=_codes(f, O4, R4),
                      stale=(f == O4.index('BOOK_HOLE') + 1).astype(np.int8), known_at=ka.astype(np.int64),
                      flags=np.zeros(NPT, np.uint16))
    return out


def _names_k6(k6, u, day0, fit):
    out = {}
    for W, s in zip(W6, ('S07', 'S08')):
        o = k6[W]
        w, reason = fit[W]
        conds = dict(NO_FILE=o['nofile'], BOOK_HOLE=o['hole'], BAD_INPUT=o['bad'], NO_LEVELS=o['nol'], NO_EVENTS=o['N'] == 0)
        if reason:
            conds[reason] = np.ones(NPT, bool)
        f = _first(O6, conds, 0, NPT)
        v = np.full(NPT, np.nan)
        if not reason:
            vec, ok = k6_vectors(o)
            ok = ok & (f == 0)
            v[ok] = vec[ok] @ w / np.abs(w).sum()
        ka = np.where(f == 0, np.maximum(np.where(o['ka'] >= 0, o['ka'], u), day0), u)
        out[s] = dict(value=np.where(f == 0, v, np.nan).astype(np.float64), empty=_codes(f, O6, R6),
                      stale=(f == O6.index('BOOK_HOLE') + 1).astype(np.int8), known_at=ka.astype(np.int64),
                      flags=np.zeros(NPT, np.uint16))
    return out


FIT_REASONS = ['', 'NO_HISTORY', 'FEW_VALUES', 'FIT_TICK_CHANGED', 'FIT_SINGULAR', 'FIT_DEGENERATE']
STATS_KEYS = ('k4_status', 'k4_tick_num', 'k4_tick_den', 'k4_c0', 'k4_ct', 'k4_cr', 'k4_ngood', 'k4_ndrop', 'k6_status',
              'k6_n10', 'k6_s10', 'k6_ss10', 'k6_n60', 'k6_s60', 'k6_ss60')


def _stats_coin(sd, c):
    """one coin's statistics of one day from a stats file's arrays (stats()) or from stats_of()'s dict; None when absent"""
    if sd is None:
        return None
    if 'coins' in sd:
        cs = [str(x) for x in np.asarray(sd['coins']).ravel()]
        if c not in cs:
            return None
        i = cs.index(c)
        n, dd = int(sd['k4_tick_num'][i]), int(sd['k4_tick_den'][i])
        k4 = dict(status=str(sd['k4_status'][i]), tick=Fraction(n, dd) if dd else None, c0=np.asarray(sd['k4_c0'][i], np.int64),
                  ct=np.asarray(sd['k4_ct'][i], np.int64), cr=np.asarray(sd['k4_cr'][i], np.int64), ngood=int(sd['k4_ngood'][i]),
                  ndrop=int(sd['k4_ndrop'][i]))
        k6 = dict(status=str(sd['k6_status'][i]))
        for w in (10, 60):
            k6.update({'n%d' % w: int(sd['k6_n%d' % w][i]), 's%d' % w: np.asarray(sd['k6_s%d' % w][i], np.float64),
                       'ss%d' % w: np.asarray(sd['k6_ss%d' % w][i], np.float64)})
        return dict(k4=k4, k6=k6)
    return sd.get(c)


def fit(D, coins, inp):
    """the contract's fit(D, coins, inp) -> {label: array}: D's chain (K4) and weights (K6) per coin from the statistics of the 14 days
    before D (inp['stats']['BOOKX'][d], d = D-14 .. D-1; a missing day or coin: NO_HISTORY), known at 24:00 of D-1. Labels:
    k4_reason, k6_reason10, k6_reason60 (codes into FIT_REASONS), k4_tick_num, k4_tick_den, k4_gstar [coin x 40] (USDT, NaN where
    the state had no pair), k6_w10, k6_w60 [coin x 10]"""
    allst = inp.get('stats', {}).get(GROUP, {}) or {}
    days = [_shift(D, -k) for k in range(FIT_DAYS, 0, -1)]
    n = len(coins)
    out = dict(coins=np.asarray(list(coins)), k4_reason=np.zeros(n, np.int8), k4_tick_num=np.zeros(n, np.int64),
               k4_tick_den=np.zeros(n, np.int64), k4_gstar=np.full((n, NSTATE), np.nan), k6_reason10=np.zeros(n, np.int8),
               k6_reason60=np.zeros(n, np.int8), k6_w10=np.full((n, LEVELS), np.nan), k6_w60=np.full((n, LEVELS), np.nan))
    for i, c in enumerate(coins):
        k4d, k6d = [], []
        for d in days:
            cc = _stats_coin(allst.get(d), c)
            k4d.append(cc['k4'] if cc is not None and cc['k4'].get('status', 'OK') != 'NO_FILE' else None)
            k6d.append(cc['k6'] if cc is not None and cc['k6'].get('status', 'OK') != 'NO_FILE' else None)
        f4 = k4_fit(k4d)
        if f4['reason']:
            out['k4_reason'][i] = FIT_REASONS.index(f4['reason'])
        else:
            out['k4_tick_num'][i] = f4['tick'].numerator; out['k4_tick_den'][i] = f4['tick'].denominator
            out['k4_gstar'][i] = np.where(f4['visited'], f4['gstar'], np.nan)
        for W in W6:
            w, r = k6_fit(k6d, W)
            if r:
                out['k6_reason%d' % (W // US)][i] = FIT_REASONS.index(r)
            else:
                out['k6_w%d' % (W // US)][i] = w
    return out


def fit_of(D, coins, inp):
    """D's fit per coin, from inp['fit']['BOOKX'] (the day job's table, as fit() made it) or else fit() itself"""
    ft = inp.get('fit', {}).get(GROUP) if isinstance(inp.get('fit'), dict) else None
    if ft is None:
        ft = fit(D, coins, inp)
    cs = [str(x) for x in np.asarray(ft['coins']).ravel()]
    out = {}
    for c in coins:
        i = cs.index(c)
        r4 = FIT_REASONS[int(ft['k4_reason'][i])]
        if r4:
            k4 = dict(reason=r4)
        else:
            g = np.asarray(ft['k4_gstar'][i], np.float64)
            k4 = dict(reason=None, gstar=np.where(np.isnan(g), 0.0, g), visited=~np.isnan(g),
                      tick=Fraction(int(ft['k4_tick_num'][i]), int(ft['k4_tick_den'][i])))
        k6 = {}
        for W in W6:
            r6 = FIT_REASONS[int(ft['k6_reason%d' % (W // US)][i])]
            k6[W] = (None, r6) if r6 else (np.asarray(ft['k6_w%d' % (W // US)][i], np.float64), None)
        out[c] = dict(k4=k4, k6=k6)
    return out


def _shift(D, k):
    import datetime as _dt
    d = _dt.datetime.strptime(str(D), '%Y%m%d') + _dt.timedelta(days=k)
    return d.strftime('%Y%m%d')


def phase_b(D, coins, partials, carry_in, inp):
    """D's final arrays from phase A's partials, the CARRY of D-1 (None: no CARRY) and D's fit (from the 14 days before D):
    (names, carry_out); D's own statistics go into partials for stats(D, coins, partials, names) (X5: never read by D's own fit)"""
    exp = inp.get('carry_sha16')
    if carry_in is not None and exp is not None and carry_sha16(carry_in) != exp:
        raise CarryRefused('the CARRY of D-1 has sha16 %s, D-1\'s manifest says %s (C3)' % (carry_sha16(carry_in), exp))
    day0 = C.day0_us(D)
    fits = fit_of(D, coins, inp)
    nc = len(coins)
    PA = unflat(partials)
    rc = {}
    names = {s: dict(value=np.full((nc, NPT), np.nan), empty=np.zeros((nc, NPT), np.int8), stale=np.zeros((nc, NPT), np.int8),
                     known_at=np.zeros((nc, NPT), np.int64), flags=np.zeros((nc, NPT), np.uint16)) for s in NAMES}
    tb, ts, stats = {}, {}, {}
    for i, c in enumerate(coins):
        o, st, tb[c], ts[c], rc[c] = _coin_b(D, day0, c, PA['coin'][c], carry_in, None, fits[c])
        stats[c] = st
        for s in NAMES:
            for f in ('value', 'empty', 'stale', 'known_at', 'flags'):
                names[s][f][i] = o[s][f]
    carry_out = dict(day=np.asarray(str(D)), coins=np.asarray(list(coins)))
    carry_out.update(_pack_rows(tb, 'bt', coins))
    carry_out.update(_pack_rows(ts, 'ss', coins))
    # for stats() and raw_checks(), called after phase_b on the same partials (MX6): D's own statistics (never D's own fit: X5), the
    # final names and the raw-check sums at the minute ends
    partials.update(flat(dict(__after_b__=dict(stats=stats, names=names, rc=rc))))
    return names, carry_out


def _after_b(partials):
    pa = unflat(partials)
    if '__after_b__' not in pa:
        raise ValueError('stats() and raw_checks() read what phase_b leaves in the partials: call phase_b on them first')
    return pa['__after_b__']


def stats_of(partials):
    """D's own statistics per coin (k4 = the counts of D's seconds before the mirror and D's tick; k6 = n, sum and sum of outer
    products of D's valued minute-end ofi vectors per W), made by phase_b(D) into its partials"""
    return _after_b(partials)['stats']


def stats(D, coins, partials, names):
    """the contract's stats(D, coins, partials, names) -> {label: array} (edition 5): D's own statistics (X5: data of day D, known at
    24:00 of D; the day job writes X1/stats/BOOKX/<D>.npz) over the coin axis: the K4 counts of D's seconds (before the mirror) and D's
    tick, the K6 n, sum and sum of outer products of D's valued minute-end vectors per W; read back by fit() of D+1 to D+14"""
    st = stats_of(partials)
    n = len(coins)
    out = dict(coins=np.asarray(list(coins)), k4_status=np.asarray([st[c]['k4']['status'] for c in coins]),
               k4_tick_num=np.zeros(n, np.int64), k4_tick_den=np.zeros(n, np.int64), k4_c0=np.zeros((n, NSTATE, NSTATE), np.int64),
               k4_ct=np.zeros((n, NSTATE, NSTATE), np.int64), k4_cr=np.zeros((n, NSTATE, 2 * KMAX + 1), np.int64),
               k4_ngood=np.zeros(n, np.int64), k4_ndrop=np.zeros(n, np.int64), k6_status=np.asarray([st[c]['k6']['status'] for c in coins]))
    for w in (10, 60):
        out['k6_n%d' % w] = np.zeros(n, np.int64); out['k6_s%d' % w] = np.zeros((n, LEVELS)); out['k6_ss%d' % w] = np.zeros((n, LEVELS, LEVELS))
    for i, c in enumerate(coins):
        k4, k6 = st[c]['k4'], st[c]['k6']
        if k4['tick'] is not None:
            out['k4_tick_num'][i] = k4['tick'].numerator; out['k4_tick_den'][i] = k4['tick'].denominator
        for k in ('c0', 'ct', 'cr'):
            out['k4_' + k][i] = k4[k]
        out['k4_ngood'][i] = k4['ngood']; out['k4_ndrop'][i] = k4['ndrop']
        for w in (10, 60):
            out['k6_n%d' % w][i] = k6['n%d' % w]; out['k6_s%d' % w][i] = k6['s%d' % w]; out['k6_ss%d' % w][i] = k6['ss%d' % w]
    return out


# ----------------------------------------------------------------------------------------------------------------- the raw checks
YEAR_NEEDS = {'D1': ['S04', 'S09'], 'D4': ['S04', 'S09'], 'D2': ['S01'], 'C12': ['S01', 'S02']}


def _half_up(num, den, k):
    """round(num / den, k decimals) half up, a tie away from 0 (CARD_D1_V4 rule 5), as a Fraction; 0 when den is 0"""
    if den == 0:
        return Fraction(0)
    q = Fraction(num, den) * 10 ** k
    s = -1 if q < 0 else 1
    return Fraction(s * int(abs(q) + Fraction(1, 2)), 10 ** k)


def _year_at(inp, G, S, c):
    """one coin's year grid row (minute ends): (value, empty word or None) per point, or None when the name was not handed"""
    g = (inp.get('year') or {}).get(G, {}).get(S)
    if g is None:
        return None
    rows = list(g.get('rows', inp.get('coins', [])))
    if c not in rows:
        return None
    i = rows.index(c)
    words = list(g.get('reasons', []))
    e = np.asarray(g['empty'])[i]; v = np.asarray(g['value'])[i]; has = np.asarray(g.get('has', np.ones(v.shape, bool)))[i]
    w = np.array([None if k == 0 else words[k - 1] for k in range(len(words) + 1)], dtype=object)[e]
    w = np.where(has, w, 'NO_ROW')
    return v, w


def raw_checks(D, coins, partials, carry_in, inp):
    """the raw check of PRODUCER_BOOKX_V1 at the year's minute ends of D (inp['year'] D1 S04, S09; D4 S04, S09; D2 S01; C12 S01, S02),
    from what phase_b leaves in the partials (MX6: phase B has no packs): (a) K5's 60 s events priced as D1, exact net X and gross G
    (int64 sums at 10^(pp + qp)): round(X / G, 6) = D1 S04 and round(G, 0) = D1 S09; (b) the same at the 10 levels against D4; (c) K4's
    row in force: the size-weighted mid (Pa qb + Pb qa) / (qb + qa) rounded once to 10 decimals = D2 S01; (d) round(S09 x 5) <=
    round(C12 S01 x 5) and round(S10 x 30) <= round(C12 S02 x 30) where both are valued. Empties compared as empties by their word
    (K4's chain reasons and K6's fit reasons and NO_EVENTS are values for the year's D2 and D4). One row per (check, coin): the counts
    and the first differing minute; refuse when any minute differs (the threshold is EDGE1's)."""
    ab = _after_b(partials)
    names, rcs = ab['names'], ab['rc']
    um = C.grid(D, 'minute')
    header = ['check', 'coin', 'minutes_compared', 'equal', 'differ', 'year_missing', 'first_differ', 'ours', 'year']
    rows = []
    for i, c in enumerate(coins):
        rc = rcs[c]
        e5 = names['S05']['empty'][i][::12]
        rows.append(_compare('a D1 S04', c, _year_at(inp, 'D1', 'S04', c), e5, R5,
                             lambda j, rc=rc: float(_half_up(int(rc['d1net'][j]), int(rc['d1gross'][j]), 6)), um))
        rows.append(_compare('a D1 S09', c, _year_at(inp, 'D1', 'S09', c), e5, R5,
                             lambda j, rc=rc: float(_half_up(int(rc['d1gross'][j]), 10 ** int(rc['d1sc'][j]), 0)), um))
        e6 = names['S08']['empty'][i][::12]
        e6 = np.where(np.isin(e6, [R6.index(w) + 1 for w in ('NO_HISTORY', 'FEW_VALUES', 'FIT_DEGENERATE', 'NO_EVENTS')]), 0, e6)
        rows.append(_compare('b D4 S04', c, _year_at(inp, 'D4', 'S04', c), e6, R6,
                             lambda j, rc=rc: float(_half_up(int(rc['d4net'][j]), int(rc['d4gross'][j]), 6)), um))
        rows.append(_compare('b D4 S09', c, _year_at(inp, 'D4', 'S09', c), e6, R6,
                             lambda j, rc=rc: float(_half_up(int(rc['d4gross'][j]), 10 ** int(rc['d4sc'][j]), 0)), um))
        e4 = names['S01']['empty'][i][::12]
        e4 = np.where(e4 > 3, 0, e4)                                    # D2 has no chain: its empties are the row's (NO_FILE, BOOK_HOLE, BAD_INPUT)
        rows.append(_compare('c D2 S01', c, _year_at(inp, 'D2', 'S01', c), e4, R4,
                             lambda j, rc=rc: float(_half_up(int(rc['mnum'][j]), int(rc['mden'][j]) * 10 ** int(rc['mpp'][j]), 10)), um))
        for Sk, Sy, W in (('S09', 'S01', 5), ('S10', 'S02', 30)):
            y = _year_at(inp, 'C12', Sy, c)
            if y is None:
                rows.append(['d C12 %s' % Sy, c, 0, 0, 0, len(um), '', '', '']); continue
            ov = names[Sk]['value'][i][::12]; yv, yw = y
            both = ~np.isnan(ov) & np.array([w is None for w in yw])
            bad_ = both & (np.round(ov * W) > np.round(yv * W))
            j = np.flatnonzero(bad_)
            rows.append(['d C12 %s' % Sy, c, int(both.sum()), int((both & ~bad_).sum()), int(bad_.sum()),
                         int(np.array([w == 'NO_ROW' for w in yw]).sum()), '%d' % j[0] if len(j) else '',
                         '%.12g' % ov[j[0]] if len(j) else '', '%.12g' % yv[j[0]] if len(j) else ''])
    return dict(header=header, rows=rows, refuse=bool(any(int(r_[4]) > 0 for r_ in rows)))


def _compare(what, c, y, ours_e, reasons, value_at, um):
    """one (check, coin) row: valued against valued by value_at(j); an empty against an empty equal (the same row's empties)"""
    if y is None or ours_e is None:
        return [what, c, 0, 0, 0, len(um), '', '', '']
    yv, yw = y
    n = eq = df = miss = 0
    first = ours_first = year_first = ''
    for j in range(len(um)):
        if yw[j] == 'NO_ROW':
            miss += 1; continue
        n += 1
        ov_empty = int(ours_e[j]) != 0
        if ov_empty or yw[j] is not None:
            ours_s, year_s = (reasons[int(ours_e[j]) - 1] if ov_empty else 'valued'), (yw[j] or 'valued')
            same = ours_s == year_s                                         # empties compared as empties: the same reason
        else:
            x = value_at(j)
            same = (x == float(yv[j]))
            ours_s, year_s = '%.12g' % x, '%.12g' % float(yv[j])
        if same:
            eq += 1
        else:
            df += 1
            if first == '':
                first, ours_first, year_first = '%d' % j, ours_s, year_s
    return [what, c, n, eq, df, miss, first, ours_first, year_first]
