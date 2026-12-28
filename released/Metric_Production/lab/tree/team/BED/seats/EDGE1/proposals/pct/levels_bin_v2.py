"""OWNER: EDGE1. levels_bin_v2.py = levels_bin_v1.py (imported whole) with summarize_fast(): the same summary, vectorized (one polars pass and
numpy splits, no Python loop over rows or groups), because v1's loop over every (name, owner) group took minutes a day (job 13843).
Tests test_levels_bin_v2.py LB7, LB8 (written first): summarize_fast = summarize_bin (v1) = prod_FIFTHS_v11.summarize on planted days.
USE  python3 -B levels_bin_v2.py <binary root> <out root> <code dir of prod_FIFTHS_v11> <days a,b,..> [windows 14,30] [cache dir]"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import levels_bin_v1 as V1  # noqa: E402
from levels_bin_v1 import *  # noqa: F401,F403,E402


def _runs(keys):
    """start indices of runs of equal consecutive keys (two arrays)"""
    a, b = keys
    if len(a) == 0:
        return np.zeros(0, np.int64)
    ch = np.ones(len(a), bool)
    ch[1:] = (a[1:] != a[:-1]) | (b[1:] != b[:-1])
    return np.flatnonzero(ch)


def summarize_fast(b, P, rules, d):
    """LB7, LB8: the structure of levels_bin_v1.summarize_bin (and prod_FIFTHS_v11.summarize), vectorized"""
    import polars as pl
    df = pl.from_arrow(b).select(pl.col('name').cast(pl.String), pl.col('coin').cast(pl.String).alias('who'), 'as_of_us', 'value_kind',
                                 'value_f64', 'known_at_us')
    pairs = df.group_by(['name', 'who']).agg(pl.len().alias('rows'))
    meta = []
    for name, who, rows in pairs.iter_rows():
        sid, s, none = rules.classify_for(P, name, who)
        meta.append((name, who, rows, s['written'] == 'yes', s['fifth'] == 'yes', none is not None,
                     float(none) if none is not None else 0.0, rules.step.get((P, name), 60 * V1.US)))
    M = pl.DataFrame(meta, schema=['name', 'who', 'rows', 'written', 'fifth', 'has_none', 'none', 'step'], orient='row')
    out = {}
    for name, who, rows, w, f, hn, nv, st in M.filter(pl.col('written')).iter_rows():
        out[(name, who)] = [np.zeros(0), 0, 0, 0, None, [], rows, 0, 0, np.zeros(0), [0, 0.0, 0.0, 0.0, 0.0, 0.0], np.zeros(0)]
    end = V1.day_start(V1.shift(d, 1))
    x = df.join(M.filter(pl.col('written') & pl.col('fifth')).select('name', 'who', 'has_none', 'none', 'step'), on=['name', 'who'], how='inner')
    x = x.filter(pl.col('as_of_us') % pl.col('step') == 0)
    num = pl.col('value_kind').is_in(list(V1.NUMERIC)) & pl.col('value_f64').is_finite() & pl.col('known_at_us').is_not_null()
    x = x.with_columns(num.fill_null(False).alias('num'))
    x = x.with_columns([
        (pl.col('num') & pl.col('has_none') & (pl.col('value_f64') == pl.col('none'))).alias('isn'),
        (pl.col('known_at_us') >= end).fill_null(False).alias('late')])
    x = x.with_columns([
        (pl.col('num') & ~pl.col('isn') & (pl.col('value_f64') == 0)).alias('isz'),
        (pl.col('num') & ~pl.col('isn') & (pl.col('value_f64') < 0)).alias('neg')])
    agg = x.group_by(['name', 'who']).agg([
        (~pl.col('num')).sum().alias('ne'),
        (pl.col('isn') & ~pl.col('late')).sum().alias('nN'),
        (pl.col('isz') & ~pl.col('late')).sum().alias('n0'),
        (pl.col('neg') & ~pl.col('late')).sum().alias('ng'),
        pl.col('known_at_us').filter(pl.col('num') & ~pl.col('late')).max().alias('ka')])
    for name, who, ne, nN, n0, ng, ka in agg.iter_rows():
        o = out[(name, who)]
        o[3], o[2], o[1], o[7] = int(ne), int(nN), int(n0), int(ng)
        o[4] = int(ka) if ka is not None else None
    size = pl.col('num') & ~pl.col('isn') & ~pl.col('isz') & ~pl.col('late')
    sz = x.filter(size).select('name', 'who', pl.col('value_f64').abs().alias('s'), (pl.col('value_f64') < 0).alias('ng')).sort(['name', 'who', 's'])
    for which, frame in (('all', sz), ('neg', sz.filter(pl.col('ng'))), ('pos', sz.filter(~pl.col('ng')))):
        nm, wh, s = frame['name'].to_numpy(), frame['who'].to_numpy(), frame['s'].to_numpy()
        st = _runs((nm, wh))
        ends = np.append(st[1:], len(s))
        for i, j in zip(st, ends):
            o = out[(nm[i], wh[i])]
            o[{'all': 0, 'neg': 9, 'pos': 11}[which]] = s[i:j].copy()
    lt = x.filter(pl.col('num') & pl.col('late')).select('name', 'who', 'known_at_us', 'isn', 'isz', 'value_f64', 'neg')
    for name, who, k, isn, isz, v, g in lt.iter_rows():
        out[(name, who)][5].append((int(k), 'N' if isn else ('Z' if isz else abs(float(v))), int(g), 0))
    return out


class SummariesFast(V1.Summaries):
    def __call__(self, P, d):
        k = (P, d)
        if k in self.mem:
            return self.mem[k]
        p = os.path.join(self.root, 'day=%s' % d, P + '.parquet')
        if not os.path.exists(os.path.join(self.root, 'day=%s' % d, 'MANIFEST_L0BIN.tsv')) or not os.path.exists(p):
            self.mem[k] = None
            return None
        import pickle
        cp = os.path.join(self.cache, d, P + '.v2.pkl') if self.cache else None
        if cp and os.path.exists(cp):
            with open(cp, 'rb') as fh:
                self.mem[k] = pickle.load(fh)
            return self.mem[k]
        import pyarrow.parquet as pq
        s = dict(day=d, producer=P, edition='l0bin', rows=summarize_fast(pq.read_table(p), P, self.rules, d))
        if cp:
            os.makedirs(os.path.dirname(cp), exist_ok=True)
            with open(cp + '.part%d' % os.getpid(), 'wb') as fh:
                pickle.dump(s, fh, protocol=4)
            os.replace(cp + '.part%d' % os.getpid(), cp)
        self.mem[k] = s
        return s


def main(a):
    V1.Summaries = SummariesFast                          # the same day job, the fast summaries
    return V1.main(a)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
