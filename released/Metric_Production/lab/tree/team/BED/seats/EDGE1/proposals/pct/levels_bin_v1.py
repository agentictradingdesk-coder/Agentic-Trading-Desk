"""OWNER: EDGE1. levels_bin_v1.py: THE % TABLES (PCT24) of every graded layer 0 metric, from binary layer 0 (07:47 to 07:49: the lab reads our percentages, FIFTHS leaves the year build).
Tests test_levels_bin_v1.py LB1 to LB6, written first.
ONE RULE, NOT A COPY: the base of a (metric, owner, window) is layer 0's own FIFTHS producer's (prod_FIFTHS_v11.py, imported: its Rules
for the classes, none values by owner, own clocks and floors; its record() for the five-grade cuts), fed from the binary instead of the
text: summarize_bin() makes, per producer and day, the very structure prod_FIFTHS_v11.summarize() makes from the gzip lines (sizes at the
marks of the name's own clock, zeros that are not the none value, none values, empties, the rows known after the day's end with their
known time, the sides). record24() is record() with the 24-band grid of pct_rule_v2 (EDGES, REACH) in place of the five grades; on the
edges 20, 40, 60, 80 it answers as record() (pct_rule_v2 PR1), and the day job checks that against the FIFTHS rows wherever they exist.
OUT  <out>/day=<D>/PCT24.parquet: metric (P.name), owner, window, side (pooled, minus, plus), code (CUTS, FEW_VALUES, ONE_VALUE,
     NOT_FILLED, FALLBACK, UNSIGNED, NOT_SIGNED), n, n_none, n_empty, f1..f4 (the five-grade cuts of that side), c_<edge> for the 23 edges
     below 100 (NaN: an edge the base cannot reach, or an empty band; 'empty' lists the empty bands), min_count.
USE  python3 -B levels_bin_v1.py <binary root> <out root> <code dir of prod_FIFTHS_v11> <days a,b,..> [windows 14,30] [cache dir]"""
import os
import pickle
import sys
import time

import numpy as np

US = 1000000
DAY_US = 86400 * US
NUMERIC = (1, 2, 4)                       # l0bin_v1 value kinds that hold a number (FLOAT, WHOLE, OTHER)


def day_start(D):
    import calendar
    import datetime
    return calendar.timegm(datetime.datetime.strptime(D, '%Y%m%d').timetuple()) * US


def shift(D, k):
    import datetime
    return (datetime.datetime.strptime(D, '%Y%m%d') + datetime.timedelta(days=k)).strftime('%Y%m%d')


def summarize_bin(b, P, rules, d):
    """LB1, LB2: one producer-day of binary rows -> {(name, owner): [sizes, n0, n_none, n_empty, ka, late, rows, n_neg, 0, neg sizes,
    acc, pos sizes]} exactly as prod_FIFTHS_v11.summarize builds it (lag1 and 'unchanged' left at 0: they feed no cut)"""
    import polars as pl
    df = pl.from_arrow(b).select(pl.col('name').cast(pl.String), pl.col('coin').cast(pl.String).alias('who'), 'as_of_us', 'value_kind',
                                 'value_f64', 'known_at_us')
    end = day_start(shift(d, 1))
    out = {}
    for (name, who), g in df.group_by(['name', 'who'], maintain_order=True):
        sid, s, none = rules.classify_for(P, name, who)
        if s['written'] != 'yes':
            continue
        o = out[(name, who)] = [np.zeros(0), 0, 0, 0, None, [], g.height, 0, 0, np.zeros(0), [0, 0.0, 0.0, 0.0, 0.0, 0.0], np.zeros(0)]
        if s['fifth'] != 'yes':
            continue
        step = rules.step.get((P, name), 60 * US)
        g = g.filter(pl.col('as_of_us') % step == 0)
        if g.height == 0:
            continue
        kind = g['value_kind'].to_numpy()
        x = g['value_f64'].to_numpy()
        ka = g['known_at_us'].to_numpy(allow_copy=True) if g['known_at_us'].null_count() == 0 else g['known_at_us'].fill_null(-1).to_numpy()
        num = np.isin(kind, NUMERIC) & np.isfinite(x) & (ka >= 0)
        o[3] = int((~num).sum())                                                          # rule 7: an empty is left out, counted
        x, ka = x[num], ka[num]
        nv = float(none) if none is not None else None
        isn = (x == nv) if nv is not None else np.zeros(len(x), bool)
        isz = (x == 0) & ~isn
        neg = (x < 0) & ~isn
        late = ka >= end
        if late.any():                                                                    # the late rows: (known_at, class or size, negative)
            xl = x[late]
            o[5] = [(int(k), 'N' if n_ else ('Z' if z_ else abs(float(v))), int(g_), 0) for k, n_, z_, v, g_ in
                    zip(ka[late], isn[late], isz[late], xl, neg[late])]
        keep = ~late
        o[2] = int((isn & keep).sum())
        o[1] = int((isz & keep).sum())
        sz = keep & ~isn & ~isz
        o[0] = np.sort(np.abs(x[sz]))
        o[7] = int((neg & keep).sum())
        o[9] = np.sort(np.abs(x[sz & (x < 0)]))
        o[11] = np.sort(np.abs(x[sz & (x > 0)]))
        o[4] = int(ka[keep].max()) if keep.any() else None
    return out


def record24(sums, days, key, D0, mc, edges):
    """LB3: record()'s base, the 24-band grid: (pooled cuts or reason, (minus, flag), (plus, flag), (n, n_none)) or None"""
    import fifths_rule_v2 as FR
    import pct_rule_v2 as V2
    arrs, n0, nN, ng, negs, poss = [], 0, 0, 0, [], []
    for d in days:
        p = sums[d]['rows'].get(key)
        if p is None:
            continue
        arrs.append(p[0]); n0 += p[1]; nN += p[2]; ng += p[7]; negs.append(p[9]); poss.append(p[11])
        late = []
        for k, z, g, s in p[5]:
            if k <= D0:
                if z == 'N':
                    nN += 1
                elif z == 'Z':
                    n0 += 1
                else:
                    late.append(z)
                    (negs if g else poss).append(np.array([z], dtype=np.float64))
                ng += g
        if late:
            arrs.append(np.array(late, dtype=np.float64))
    if n0:
        arrs.append(np.zeros(n0, dtype=np.float64))
    a = np.sort(np.concatenate(arrs)) if arrs else np.zeros(0)
    sg = 2 if 0 < ng < len(a) else 1
    q = V2.cuts(a, mc, nN, sg, edges)
    if sg == 2 and not isinstance(q, str):
        neg = np.sort(np.concatenate(negs)) if negs else np.zeros(0)
        pos = np.sort(np.concatenate(poss)) if poss else np.zeros(0)
        _, mi, pl_ = V2.cuts_signed(neg, pos, mc, nN, edges)
        return q, (mi if mi[1] is None else (q, FR.FALLBACK)), (pl_ if pl_[1] is None else (q, FR.FALLBACK)), (len(a), nN)
    return q, (q, 'UNSIGNED'), (q, 'UNSIGNED'), (len(a), nN)


def grid_row(c, edges_full):
    """LB4: the cuts of one side on the full grid: {edge: value or NaN}, the empty bands"""
    from fractions import Fraction
    out = {e: float('nan') for e in edges_full[:-1]}
    empty = []
    if isinstance(c, str):
        return out, empty
    used = list(c.edges)
    for i, v in enumerate(c):
        e = used[i]
        if v is None:
            empty.append(str(e))
        else:
            out[Fraction(e)] = float(v)
    return out, empty


def edge_col(e):
    return 'c_' + str(float(e)).rstrip('0').rstrip('.').replace('.', '_')


def day_table(D, prods, sums_of, rules, windows, rec5):
    """LB5: the % rows of day D for every producer; sums_of(P, d) -> summary dict or None (a day not built); rec5 = prod_FIFTHS record"""
    import pct_rule_v2 as V2
    from fractions import Fraction
    E = V2._edges(V2.EDGES)
    rows = []
    d0 = day_start(D)
    W = max(windows)
    for P in prods:
        sD = sums_of(P, D)
        if sD is None:
            continue
        back = [shift(D, -j) for j in range(1, W + 1)]
        sums = {}
        for d in back:
            s = sums_of(P, d)
            if s is not None:
                sums[d] = s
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
                q5, _, cnt, _, _, _, cs5, _ = rec5(sums, days, (name, who), d0, mc, None)
                q, mi, pl_, (n, nn) = record24(sums, days, (name, who), d0, mc, V2.EDGES)
                ne = sum(sums[d]['rows'][(name, who)][3] for d in days if (name, who) in sums[d]['rows'])
                f_sides = {'pooled': q5, 'minus': None, 'plus': None}
                if cs5 is not None:
                    f_sides['minus'], f_sides['plus'] = cs5[1][0], cs5[2][0]
                for side, (c, flag) in (('pooled', (q, None)), ('minus', mi), ('plus', pl_)):
                    code = c if isinstance(c, str) else (flag or 'CUTS')
                    g, empty = grid_row(c, E)
                    f = f_sides[side]
                    r = dict(base, side=side, code=code, n=n, n_none=nn, n_empty=ne, empty=','.join(empty))
                    for i in range(4):
                        r['f%d' % (i + 1)] = (float(f[i]) if f[i] is not None else float('nan')) if (f is not None and not isinstance(f, str)) else float('nan')
                    for e, v in g.items():
                        r[edge_col(e)] = v
                    rows.append(r)
    return rows


class Summaries:
    """per (producer, day) summaries from the binary root, kept in memory and pickled in a cache folder"""

    def __init__(self, root, rules, cache=None):
        self.root, self.rules, self.cache, self.mem = root, rules, cache, {}

    def __call__(self, P, d):
        k = (P, d)
        if k in self.mem:
            return self.mem[k]
        p = os.path.join(self.root, 'day=%s' % d, P + '.parquet')
        if not os.path.exists(os.path.join(self.root, 'day=%s' % d, 'MANIFEST_L0BIN.tsv')) or not os.path.exists(p):
            self.mem[k] = None
            return None
        cp = os.path.join(self.cache, d, P + '.pkl') if self.cache else None
        if cp and os.path.exists(cp):
            with open(cp, 'rb') as fh:
                self.mem[k] = pickle.load(fh)
            return self.mem[k]
        import pyarrow.parquet as pq
        s = dict(day=d, producer=P, edition='l0bin', rows=summarize_bin(pq.read_table(p), P, self.rules, d))
        if cp:
            os.makedirs(os.path.dirname(cp), exist_ok=True)
            with open(cp + '.part%d' % os.getpid(), 'wb') as fh:
                pickle.dump(s, fh, protocol=4)
            os.replace(cp + '.part%d' % os.getpid(), cp)
        self.mem[k] = s
        return s

    def drop_before(self, d):
        for k in [k for k in self.mem if k[1] < d]:
            del self.mem[k]


def main(a):
    root, out, code, days = a[0], a[1], a[2], a[3].split(',')
    windows = [int(x) for x in a[4].split(',')] if len(a) > 4 and a[4] else [14, 30]
    cache = a[5] if len(a) > 5 else None
    sys.path.insert(0, code)
    import prod_FIFTHS_v11 as PF
    import pyarrow as pa
    import pyarrow.parquet as pq
    rules = PF.rules_of([PF.SETTINGS, PF.CATALOGUE, PF.LVSET, PF.E1M, PF.LISTING, PF.NONELIST, PF.NOLIST, PF.NONEVAL])
    prods = rules.prods
    S = Summaries(root, rules, cache)
    print('PCT24 %d days, windows %s, producers %d: %s' % (len(days), windows, len(prods), ' '.join(prods)), flush=True)
    for D in days:
        t0 = time.perf_counter()
        fin = os.path.join(out, 'day=%s' % D)
        if os.path.exists(os.path.join(fin, 'PCT24.parquet')):
            print('ALREADY %s' % D, flush=True)
            continue
        rows = day_table(D, prods, S, rules, windows, PF.record)
        if not rows:
            print('NOTHING %s (no binary day)' % D, flush=True)
            continue
        cols = sorted({k for r in rows for k in r})
        tab = pa.table({c: [r.get(c) for r in rows] for c in cols})
        tmp = fin + '_tmp%d' % os.getpid()
        os.makedirs(tmp)
        pq.write_table(tab, os.path.join(tmp, 'PCT24.parquet'), compression='zstd')
        os.makedirs(out, exist_ok=True)
        os.rename(tmp, fin)
        S.drop_before(shift(D, -max(windows)))
        cuts = sum(1 for r in rows if r['code'] in ('CUTS', 'FALLBACK', 'UNSIGNED'))
        print('PCT24 %s: %d rows (%d metric x owner x window x side), %d with cuts, %.1f s' % (D, len(rows), len(rows), cuts, time.perf_counter() - t0), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
