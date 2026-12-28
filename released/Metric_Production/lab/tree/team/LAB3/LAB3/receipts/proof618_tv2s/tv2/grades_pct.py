"""OWNER: TREE (card TABLES-V2, S3 from EDGE1's % tables; EDGE1 06:49:29Z: pct24_y52v3/day=<D>/<P>.parquet, one row per (metric 'P.name',
owner, window 14 or 30, side pooled/minus/plus): code, n, n_none, n_empty, min_count, f1..f4, c_<edge> (23 band cuts), empty; WINDOW 14
gives r_p and r_f; no row = no cuts: the none value 0, others empty).
  r_f: grades_v2.grade (C1's rule, proven against C1 and v5b) on the cuts dict made here from f1..f4: pooled -> c1..c4; a side whose
       code is a cut code and not UNSIGNED -> c1-..c4- / c1+..c4+ (UNSIGNED: no signed cuts, so the pooled ones, as C1); a pooled row
       without cuts (NOT_FILLED, FEW_VALUES, ONE_VALUE) -> the code present with no cut (only the none value grades, 0).
  r_p: EDGE1's own reader (pct_read_v1.cuts_from_row and pct_rule_v2.grade_signed: one definition), made VECTOR here: per (owner,
       metric) and side, the first cut at or above |v| among the side's numbers (an empty band is no number), then the band of the full
       grid by pct_rule_v2._to_full, the minus kept; the none value 0. Equal to pct_read_v1.pct_grade on every value (tests, and the gate).
Floats are compared as floats: pct_rule_v2 compares shortest decimal forms, and two doubles' shortest forms order as the doubles do."""
import os

import numpy as np
import polars as pl


def load(root, D, parts, window=14):
    """{(owner, metric): {side: row dict}} of the parts' % files of D at the window"""
    out = {}
    for P in sorted(set(parts)):
        p = os.path.join(root, 'day=%s' % D, '%s.parquet' % P)
        if not os.path.exists(p):
            continue
        f = pl.read_parquet(p).filter(pl.col('window') == window)
        for r in f.iter_rows(named=True):
            out.setdefault((str(r['owner']), str(r['metric'])), {})[str(r['side'])] = r
    return out


def cuts_f(rows, cut_codes):
    """the C1-form cuts dict for r_f: {(owner, metric): {ck: float}}"""
    out = {}
    nan = lambda x: x is None or x != x
    for key, s in rows.items():
        po = s.get('pooled')
        if po is None:
            continue
        cm = out.setdefault(key, {})
        if po['code'] not in cut_codes:
            continue
        for k in (1, 2, 3, 4):
            if not nan(po['f%d' % k]):
                cm['c%d' % k] = float(po['f%d' % k])
        for side, sg in (('minus', '-'), ('plus', '+')):
            r = s.get(side)
            if r is None or r['code'] not in cut_codes or r['code'] == 'UNSIGNED':
                continue
            for k in (1, 2, 3, 4):
                if not nan(r['f%d' % k]):
                    cm['c%d%s' % (k, sg)] = float(r['f%d' % k])
    return out


class Bands:
    """one side's band cuts as arrays: the cut values that are numbers (ascending), their band k, the full band of each k (1..len+1)"""
    def __init__(self, c, V2):
        if isinstance(c, str):
            self.reason = c
            return
        self.reason = None
        vals = [None if x is None else float(x) for x in c]
        self.k = np.array([i + 1 for i, x in enumerate(vals) if x is not None], dtype=np.int64)
        self.v = np.array([x for x in vals if x is not None], dtype=float)
        top = len(vals) + 1
        self.full = np.array([0] + [V2._to_full(g, c.edges, c.full) if getattr(c, 'edges', None) is not None else g
                                    for g in range(1, top + 1)], dtype=np.int64)
        self.top = top

    def grade(self, s):
        """bands of the sizes s (>= 0), or -1 for no grade (a reason)"""
        if self.reason is not None:
            return np.full(len(s), -1, dtype=np.int64)
        if len(self.v) == 0:
            return np.full(len(s), self.full[self.top], dtype=np.int64)
        j = np.searchsorted(self.v, s, side='left')          # the first number >= s (numbers ascend)
        g = np.where(j < len(self.v), self.k[np.minimum(j, len(self.k) - 1)], self.top)
        return self.full[g]


def bands(values, owners, metric, rows, none_for, PRD, V2):
    """r_p of one stored reading: values (NaN empty) per row, owners per row -> float array (NaN: no band)"""
    vals = np.asarray(values, dtype=float)
    own = np.asarray(owners, dtype=object)
    out = np.full(len(vals), np.nan)
    for ow in sorted(set(own.tolist())):
        idx = np.nonzero(own == ow)[0]
        x = vals[idx]
        nv = none_for(metric, ow)
        s = rows.get((ow, metric))
        g = np.full(len(x), np.nan)
        isnone = (~np.isnan(x)) & (nv is not None) & (x == (nv if nv is not None else 0.0))
        if s is not None:
            po = PRD.cuts_from_row(s['pooled'])
            if not isinstance(po, str):
                bp = Bands(po, V2)
                bm = Bands(PRD.cuts_from_row(s['minus']), V2)
                bq = Bands(PRD.cuts_from_row(s['plus']), V2)
                ok = ~np.isnan(x) & ~isnone
                for b, m, sg in ((bm, ok & (x < 0), -1), (bq, ok & (x > 0), 1), (bp, ok & (x == 0), 1)):
                    if m.any():
                        r = b.grade(np.abs(x[m]))
                        g[m] = np.where(r < 0, np.nan, sg * r)
        g[isnone] = 0
        out[idx] = g
    return out
