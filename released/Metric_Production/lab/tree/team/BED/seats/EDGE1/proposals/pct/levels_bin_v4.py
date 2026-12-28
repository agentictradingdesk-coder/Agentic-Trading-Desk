"""OWNER: EDGE1. levels_bin_v4.py = levels_bin_v3.py (imported whole) with the cut step made cheap (13870: cuts 340 cpu s a day, summaries
52; profile 13893). The same rule, the same rows; only the work per (key, window, side) shrinks:
  - edges_for(n) and the band bounds cached by n (pct_rule_v2 builds Fractions on every call);
  - the cut of band k found by one lookup per band bound in the runs' rising x, not a band for every run and a pass per edge;
  - the second pooled base v1 made from the two sides (sorted, cut, then thrown away) not made;
  - the late rows of a day gathered into one array, not one numpy array per row;
  - the grid columns and the fifths' edge spans computed once.
Tests test_levels_bin_v4.py LB11, LB12: positions_fast = pct_rule_v2.positions on random bases (ties, small n, every REACH);
v4's rows_for = v3's rows_for, every key, every column.
USE  python3 -B levels_bin_v4.py <binary root> <out root> <code dir of prod_FIFTHS_v11> <first day> <last day> [windows 14,30] [workers 6]"""
import functools
import os
import sys
from fractions import Fraction

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import levels_bin_v1 as V1  # noqa: E402
import levels_bin_v3 as L3  # noqa: E402


@functools.lru_cache(maxsize=None)
def _full():
    import pct_rule_v2 as PR
    return PR._edges(PR.EDGES)


@functools.lru_cache(maxsize=200000)
def _used(n):
    import pct_rule_v2 as PR
    return PR.edges_for(n, PR.EDGES)


@functools.lru_cache(maxsize=200000)
def _T(n):
    return np.array([2 * n * int(10 * e) for e in _used(n)], np.int64)


@functools.lru_cache(maxsize=None)
def _cols():
    return {e: V1.edge_col(e) for e in _full()[:-1]}


def positions_fast(sizes):
    """LB12: pct_rule_v2.positions(sizes, edges_for(len(sizes))) with cached bounds and searchsorted per band"""
    import fifths_rule_v2 as FR
    n = len(sizes)
    st, ln = FR._runs(sizes)
    x = 1000 * (2 * st + ln)                         # rises run by run; a run's band is 1 + the bounds below its x (pct_rule_v2._bands)
    hi = np.searchsorted(x, _T(n)[:-1], side='right')  # runs in bands 1..k, for k = 1 .. len(used) - 1: one lookup per band
    lo = np.concatenate(([0], hi[:-1]))
    return tuple(FR.num(sizes[int(st[h - 1])]) if h > l_ else None for h, l_ in zip(hi, lo))


def _mk(sizes):
    import pct_rule_v2 as PR
    c = PR.Cuts(positions_fast(sizes))
    c.edges, c.full = _used(len(sizes)), _full()
    return c


def cuts(sizes, min_count, n_none=0, signs=1):
    n = len(sizes)
    if n == 0 or n < min_count:
        return 'FEW_VALUES'
    if n_none == 0 and signs <= 1 and sizes[0] == sizes[n - 1]:
        return 'ONE_VALUE'
    return _mk(sizes)


def _side(sizes, min_count, pooled):
    import fifths_rule_v2 as FR
    if len(sizes) < max(min_count, 1) or sizes[0] == sizes[len(sizes) - 1]:
        return pooled, FR.FALLBACK
    return _mk(sizes), None


def record24(sums, days, key, D0, mc):
    """levels_bin_v1.record24 on the full grid, the late rows gathered once"""
    import fifths_rule_v2 as FR
    arrs, n0, nN, ng, negs, poss = [], 0, 0, 0, [], []
    for d in days:
        p = sums[d]['rows'].get(key)
        if p is None:
            continue
        arrs.append(p[0]); n0 += p[1]; nN += p[2]; ng += p[7]; negs.append(p[9]); poss.append(p[11])
        if p[5]:
            late, ln_, lp_ = [], [], []
            for k, z, g, s in p[5]:
                if k <= D0:
                    if z == 'N':
                        nN += 1
                    elif z == 'Z':
                        n0 += 1
                    else:
                        late.append(z)
                        (ln_ if g else lp_).append(z)
                    ng += g
            if late:
                arrs.append(np.array(late, dtype=np.float64))
            if ln_:
                negs.append(np.array(ln_, dtype=np.float64))
            if lp_:
                poss.append(np.array(lp_, dtype=np.float64))
    if n0:
        arrs.append(np.zeros(n0, dtype=np.float64))
    a = np.sort(np.concatenate(arrs)) if arrs else np.zeros(0)
    sg = 2 if 0 < ng < len(a) else 1
    q = cuts(a, mc, nN, sg)
    if sg == 2 and not isinstance(q, str):
        neg = np.sort(np.concatenate(negs)) if negs else np.zeros(0)
        pos = np.sort(np.concatenate(poss)) if poss else np.zeros(0)
        mi = _side(neg, mc, q)                       # v1 made a second pooled base from the sides here, sorted and cut it, and threw it
        pl_ = _side(pos, mc, q)                      # away (a side that falls back is answered (q, FALLBACK) below): not made
        return q, (mi if mi[1] is None else (q, FR.FALLBACK)), (pl_ if pl_[1] is None else (q, FR.FALLBACK)), (len(a), nN)
    return q, (q, 'UNSIGNED'), (q, 'UNSIGNED'), (len(a), nN)


@functools.lru_cache(maxsize=None)
def _spans(used):
    """for the fifths: per edge index of `used`, which of the four fifths it falls in (0..3) or -1"""
    F = [Fraction(e) for e in used]
    span = []
    for i, e in enumerate(F):
        k = -1
        for j, hi in enumerate(L3.EDGE_F):
            if (Fraction(L3.EDGE_F[j - 1]) if j else Fraction(0)) < e <= hi:
                k = j
        span.append(k)
    return tuple(span)


def fifths_fast(c):
    """levels_bin_v3.fifths_of with the spans cached by the edge set"""
    if isinstance(c, str):
        return None
    out = [float('nan')] * 4
    for i, k in enumerate(_spans(tuple(c.edges))[:len(c)]):
        if k >= 0 and c[i] is not None:
            out[k] = float(c[i])
    return out


def grid_fast(c):
    """levels_bin_v1.grid_row: {column: value or NaN}, the empty bands"""
    cols = _cols()
    out = {v: float('nan') for v in cols.values()}
    empty = []
    if isinstance(c, str):
        return out, empty
    for e, v in zip(c.edges, c):
        if v is None:
            empty.append(str(e))
        else:
            out[cols[Fraction(e)]] = float(v)
    return out, empty


def rows_for(P, D, sD, sums, rules, windows):
    """LB11: levels_bin_v3.rows_for, the same rows, the fast cut step"""
    rows = []
    d0 = V1.day_start(D)
    W = max(windows)
    back = [V1.shift(D, -j) for j in range(1, W + 1)]
    built = {k: all(d in sums for d in back[:k]) for k in windows}
    has = {d: {nm for (nm, w) in sm['rows']} for d, sm in sums.items()}
    for (name, who) in sorted(sD['rows']):
        sid, s, none = rules.classify_for(P, name, who)
        if s['fifth'] != 'yes':
            continue
        mc = int(s['min_count_market'] if who == 'MARKET' else s['min_count'])
        if who == 'MARKET' and (P, name) in rules.fires:
            mc = int(s['min_count_fires'])
        for k in windows:
            filled = built[k] and all(name in has[d] for d in back[:k])
            if who != 'MARKET':
                filled = filled and all((name, who) in sums[d]['rows'] for d in back[:k])
            base = dict(metric='%s.%s' % (P, name), owner=who, window=k, min_count=mc)
            if not filled:
                for side in ('pooled', 'minus', 'plus'):
                    rows.append(dict(base, side=side, code='NOT_FILLED', n=-1, n_none=-1, n_empty=-1))
                continue
            days = back[:k]
            q, mi, pl_, (n, nn) = record24(sums, days, (name, who), d0, mc)
            ne = sum(sums[d]['rows'][(name, who)][3] for d in days if (name, who) in sums[d]['rows'])
            signed = not isinstance(q, str) and mi[1] != 'UNSIGNED'
            for side, (c, flag) in (('pooled', (q, None)), ('minus', mi), ('plus', pl_)):
                code = c if isinstance(c, str) else (flag or 'CUTS')
                g, empty = grid_fast(c)
                f = fifths_fast(c) if (side == 'pooled' or signed) else None
                r = dict(base, side=side, code=code, n=n, n_none=nn, n_empty=ne, empty=','.join(empty))
                for i in range(4):
                    r['f%d' % (i + 1)] = f[i] if f is not None else float('nan')
                r.update(g)
                rows.append(r)
    return rows


def worker(args):
    """v3's worker (one producer over every day), v4's cut step: set in the worker process itself (macOS spawns fresh processes)"""
    L3.rows_for = rows_for
    return L3.worker(args)


def main(a):
    """v3's main with v4's worker"""
    import concurrent.futures as CF
    import time
    root, out, code, first, last = a[:5]
    windows = [int(x) for x in a[5].split(',')] if len(a) > 5 and a[5] else [14, 30]
    workers = int(a[6]) if len(a) > 6 else 6
    sys.path.insert(0, code)
    import prod_FIFTHS_v11 as PF
    rules = PF.rules_of([PF.SETTINGS, PF.CATALOGUE, PF.LVSET, PF.E1M, PF.LISTING, PF.NONELIST, PF.NOLIST, PF.NONEVAL])
    days = L3.days_between(first, last)
    sizes = {}
    for P in rules.prods:
        p = os.path.join(root, 'day=%s' % days[-1], P + '.parquet')
        sizes[P] = os.path.getsize(p) if os.path.exists(p) else 0
    prods = sorted(rules.prods, key=lambda P: -sizes[P])
    print('PCT24 v4: %d days %s to %s, windows %s, %d producers, %d workers' % (len(days), first, last, windows, len(prods), workers), flush=True)
    t0 = time.perf_counter()
    with CF.ProcessPoolExecutor(workers) as ex:
        for P, done, ts, tc in ex.map(worker, [(P, days, windows, root, out, code) for P in prods]):
            print('  %-9s %3d days written; summaries %6.1f s, cuts %6.1f s; %.0f s since start' % (P, done, ts, tc, time.perf_counter() - t0), flush=True)
    print('PCT24 v4 DONE %.0f s' % (time.perf_counter() - t0), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
