"""OWNER: EDGE1. levels_bin_v3.py = levels_bin_v2.py (imported whole) made fast (job 13856: one day took minutes in one process):
  - one worker per producer (a process pool), each walking the days in order with its own sliding window of day summaries in memory:
    no disk cache (v1/v2's cache held every size again: 23 GB for 31 days, job 13863);
  - the five-grade cuts are read off our own 24-band cuts at the edges 20, 40, 60, 80 (pct_rule_v2 PR1 says they are equal; the day job
    verifies them against layer 0's FIFTHS rows), so layer 0's record() is not run a second time;
  - one file per producer and day: <out>/day=<D>/<P>.parquet (same columns as v1's PCT24.parquet), written by rename.
Tests test_levels_bin_v3.py LB9, LB10 (written first): v3's rows = v1's day_table rows (pooled and side cuts, codes, counts, f1..f4).
USE  python3 -B levels_bin_v3.py <binary root> <out root> <code dir of prod_FIFTHS_v11> <first day> <last day> [windows 14,30] [workers 6]"""
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import levels_bin_v1 as V1  # noqa: E402
import levels_bin_v2 as V2B  # noqa: E402

EDGE_F = (20, 40, 60, 80)


def fifths_of(c, E):
    """LB10: the five-grade cut k from a 24-band side: the biggest size of the bands whose upper edge is in (E_k-1, E_k], i.e. the
    last cut that is a number among those edges (a fifth spans several bands; an empty band at the edge itself does not empty the
    fifth); NaN when every band of the fifth is empty (layer 0's EMPTY_GRADE); None for a reason"""
    if isinstance(c, str):
        return None
    from fractions import Fraction
    used = [Fraction(e) for e in c.edges]
    out, lo = [], Fraction(0)
    for hi in EDGE_F:
        v = float('nan')
        for i, e in enumerate(used[:len(c)]):
            if lo < e <= hi and c[i] is not None:
                v = float(c[i])
        out.append(v)
        lo = Fraction(hi)
    return out


def rows_for(P, D, sD, sums, rules, windows):
    """LB9: the rows of one producer and day (v1's day_table for one producer, the fifths read off the 24-band cuts)"""
    import pct_rule_v2 as PR
    E = PR._edges(PR.EDGES)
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
            q, mi, pl_, (n, nn) = V1.record24(sums, days, (name, who), d0, mc, PR.EDGES)
            ne = sum(sums[d]['rows'][(name, who)][3] for d in days if (name, who) in sums[d]['rows'])
            signed = not isinstance(q, str) and mi[1] != 'UNSIGNED'
            for side, (c, flag) in (('pooled', (q, None)), ('minus', mi), ('plus', pl_)):
                code = c if isinstance(c, str) else (flag or 'CUTS')
                g, empty = V1.grid_row(c, E)
                f = fifths_of(c, E) if (side == 'pooled' or signed) else None
                r = dict(base, side=side, code=code, n=n, n_none=nn, n_empty=ne, empty=','.join(empty))
                for i in range(4):
                    r['f%d' % (i + 1)] = f[i] if f is not None else float('nan')
                for e, v in g.items():
                    r[V1.edge_col(e)] = v
                rows.append(r)
    return rows


def days_between(a, b):
    out, d = [], a
    while d <= b:
        out.append(d)
        d = V1.shift(d, 1)
    return out


def worker(args):
    """one producer over every day, in order, its window of summaries in memory"""
    P, days, windows, root, out, code = args
    sys.path.insert(0, code)
    import prod_FIFTHS_v11 as PF
    import pyarrow as pa
    import pyarrow.parquet as pq
    rules = PF.rules_of([PF.SETTINGS, PF.CATALOGUE, PF.LVSET, PF.E1M, PF.LISTING, PF.NONELIST, PF.NOLIST, PF.NONEVAL])
    W = max(windows)
    mem = {}
    t_s = t_c = 0.0
    done = 0

    def summ(d):
        if d not in mem:
            p = os.path.join(root, 'day=%s' % d, P + '.parquet')
            if not (os.path.exists(os.path.join(root, 'day=%s' % d, 'MANIFEST_L0BIN.tsv')) and os.path.exists(p)):
                mem[d] = None
            else:
                mem[d] = dict(day=d, producer=P, edition='l0bin', rows=V2B.summarize_fast(pq.read_table(p), P, rules, d))
        return mem[d]
    for D in days:
        fin = os.path.join(out, 'day=%s' % D, P + '.parquet')
        if os.path.exists(fin):
            continue
        t0 = time.perf_counter()
        sD = summ(D)
        sums = {}
        for j in range(1, W + 1):
            s = summ(V1.shift(D, -j))
            if s is not None:
                sums[V1.shift(D, -j)] = s
        t1 = time.perf_counter()
        for d in [d for d in mem if d < V1.shift(D, -W)]:
            del mem[d]
        if sD is None:
            continue
        rows = rows_for(P, D, sD, sums, rules, windows)
        t2 = time.perf_counter()
        t_s += t1 - t0
        t_c += t2 - t1
        if rows:
            cols = sorted({k for r in rows for k in r})
            tab = pa.table({c: [r.get(c) for r in rows] for c in cols})
            os.makedirs(os.path.dirname(fin), exist_ok=True)
            tmp = fin + '.part%d' % os.getpid()
            pq.write_table(tab, tmp, compression='zstd')
            os.replace(tmp, fin)
            done += 1
    return P, done, round(t_s, 1), round(t_c, 1)


def main(a):
    import concurrent.futures as CF
    root, out, code, first, last = a[:5]
    windows = [int(x) for x in a[5].split(',')] if len(a) > 5 and a[5] else [14, 30]
    workers = int(a[6]) if len(a) > 6 else 6
    sys.path.insert(0, code)
    import prod_FIFTHS_v11 as PF
    rules = PF.rules_of([PF.SETTINGS, PF.CATALOGUE, PF.LVSET, PF.E1M, PF.LISTING, PF.NONELIST, PF.NOLIST, PF.NONEVAL])
    days = days_between(first, last)
    sizes = {}
    for P in rules.prods:
        p = os.path.join(root, 'day=%s' % days[-1], P + '.parquet')
        sizes[P] = os.path.getsize(p) if os.path.exists(p) else 0
    prods = sorted(rules.prods, key=lambda P: -sizes[P])
    print('PCT24 v3: %d days %s to %s, windows %s, %d producers, %d workers' % (len(days), first, last, windows, len(prods), workers), flush=True)
    t0 = time.perf_counter()
    with CF.ProcessPoolExecutor(workers) as ex:
        for P, done, ts, tc in ex.map(worker, [(P, days, windows, root, out, code) for P in prods]):
            print('  %-9s %3d days written; summaries %6.1f s, cuts %6.1f s; %.0f s since start' % (P, done, ts, tc, time.perf_counter() - t0), flush=True)
    print('PCT24 v3 DONE %.0f s' % (time.perf_counter() - t0), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
