"""lab3/bands.py (LAB2, builder, 19 Oct 2026; kanban 4.7, BANDS_PLAN_V1 2f2531bc; ARCH rev 13 6.5). The percent band p of a value:
1 (bottom 0.1%) .. 24 (top 0.1%), the minus kept, 0 = the none value, NO_BAND (-128) = no grade or no percent row.
THE RULE IS IMPORTED, NEVER RE-MADE: pct_rule_v2 (4991e0b5), pct_read_v2 (04b92ad6), pct_read_v3 (f0978bb7) from team/LAB3/code/lab (kanban 4.25; the old address team/LAB/code/lab is a link to it)
(OFFICIAL_RULES_V1 3d045db9; env LAB3_PCT_CODE to point elsewhere). The VECTOR path is TREE's (tv2/grades_pct e215ae2b): each side's cut
numbers ascending with their band, the first number at or above |v| by numpy searchsorted, the band mapped to the full grid by
pct_rule_v2._to_full; equal to pct_read_v3.pct_grade_cell cell by cell (tests/test_bands_v1.py, written first).
PctTable reads the year's % tables pct24_y52v3/day=<D>/<GROUP>.parquet (one row per metric, owner, window 14 or 30, side);
PctTableV3 the same rows from the lab v3's tables/PCT24 (kanban 4.17)."""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PCT_CODE = os.environ.get('LAB3_PCT_CODE') or os.path.normpath(os.path.join(HERE, '..', 'lab'))   # team/LAB3/code/lab (4.25: not team/LAB/code/lab)
if PCT_CODE not in sys.path:
    sys.path.insert(0, PCT_CODE)
import pct_rule_v2 as V2          # noqa: E402
import pct_read_v2 as PRD2        # noqa: E402
import pct_read_v3 as PRD3        # noqa: E402

NO_BAND = -128
PCT_ROOT = os.environ.get('LAB3_PCT_ROOT', '')  # pct tool copy: the store from the settings (PCT24_ROOT; pct.sh exports LAB3_PCT_ROOT)
PCTX_ROOT = os.environ.get('LAB3_PCTX_ROOT', '')  # pct tool copy: from the settings (PCTX_ROOT)   # the add-on % tables (EDGE1 16:44:32Z)

class _Side:
    """one side's cuts as arrays (TREE's Bands): the cut numbers (ascending), their band k, the full band of each k; or a reason"""
    def __init__(self, c):
        self.reason = c if isinstance(c, str) else None
        if self.reason is not None:
            return
        vals = [None if x is None else float(x) for x in c]
        self.k = np.array([i + 1 for i, x in enumerate(vals) if x is not None], dtype=np.int64)
        self.v = np.array([x for x in vals if x is not None], dtype=float)
        self.top = len(vals) + 1
        self.full = np.array([0] + [V2._to_full(g, c.edges, c.full) if getattr(c, 'edges', None) is not None else g
                                    for g in range(1, self.top + 1)], dtype=np.int64)

    def grade(self, s):
        """bands of sizes s >= 0; -1 where the side has no cuts"""
        if self.reason is not None:
            return np.full(len(s), -1, dtype=np.int64)
        if len(self.v) == 0:
            return np.full(len(s), self.full[self.top], dtype=np.int64)
        j = np.searchsorted(self.v, s, side='left')
        g = np.where(j < len(self.v), self.k[np.minimum(j, len(self.k) - 1)], self.top)
        return self.full[g]

def grade_cells(metric, values, reasons, rows14, none, rg):
    """the band of each cell (value, reason) of one (metric, owner) on its window-14 rows; NO_BAND where pct_read_v3 gives None"""
    n = len(values)
    x = np.array([np.nan if v is None else float(v) for v in values], dtype=float)
    out = np.full(n, NO_BAND, dtype=np.int64)
    if not rows14:
        return out.tolist()
    s = {r['side']: r for r in rows14}
    empty = np.isnan(x)
    nv = None if none is None else float(none)
    isnone = (~empty) & (x == nv) if nv is not None else np.zeros(n, dtype=bool)
    out[isnone] = 0
    pooled = PRD2.cuts_from_row(s['pooled'])
    if not isinstance(pooled, str):
        sides = {'pooled': _Side(pooled), 'minus': _Side(PRD2.cuts_from_row(s['minus'])), 'plus': _Side(PRD2.cuts_from_row(s['plus']))}
        ok = (~empty) & (~isnone)
        for name, m, sg in (('minus', ok & (x < 0), -1), ('plus', ok & (x > 0), 1), ('pooled', ok & (x == 0), 1)):
            if m.any():
                r = sides[name].grade(np.abs(x[m]))
                out[m] = np.where(r < 0, NO_BAND, sg * r)
        if empty.any():                                   # pct_read_v3: a listed empty cell gets its band when the table has cuts
            for i in np.flatnonzero(empty):
                g = rg.get((metric, reasons[i] or ''))
                if g and PRD3._has_cuts(rows14):
                    out[i] = g
    return out.tolist()

def _has_window(idx, metric, window):
    w = idx.get(('__windows__',))
    if w is None:
        w = idx[('__windows__',)] = {(k[0], k[2]) for k in idx if len(k) == 3}
    return (metric, window) in w

class PctTable:
    """the % tables of a root, one (day, group) file read once (pyarrow), rows kept per (metric, owner, window)"""
    def __init__(self, root=None):
        self.root = root or PCT_ROOT
        self._days = {}

    def _load(self, day, group):
        key = (int(day), group)
        if key not in self._days:
            import pyarrow.parquet as pq
            p = os.path.join(self.root, 'day=%s' % day, '%s.parquet' % group)
            idx = {}
            if os.path.exists(p):
                t = pq.read_table(p).to_pylist()
                for r in t:
                    idx.setdefault((str(r['metric']), str(r['owner']), int(r['window'])), []).append(r)
            self._days[key] = idx
        return self._days[key]

    def rows14(self, metric, owner, day, window=14, group=None):
        """the three side rows of (metric, owner) on day D at the window, or None"""
        g = group or metric.split('.')[0]
        return self._load(day, g).get((metric, owner, window))

    def has_window(self, metric, day, window, group=None):
        """does day D's table hold any row of the metric at the window (any owner)"""
        return _has_window(self._load(day, group or metric.split('.')[0]), metric, window)

class PctTableV3:
    """the same rows as PctTable, read from the lab v3's tables/PCT24 (lab3/tables.py, kanban 4.17): one block a day, decoded once,
    indexed per group on first use; the 'group' column is not given back (rows equal to the parquet's, tests/test_tables_v1.py T6)"""
    def __init__(self, root, table='PCT24'):
        self.root = root; self.name = table
        self._days = {}; self._groups = {}

    def _load(self, day, group):
        from . import tables as TB, binfmt
        import pyarrow.compute as pc
        d = int(day)
        if d not in self._days:
            b = binfmt.read_day(TB.table_path(self.root, self.name, d), d)
            if b is binfmt.NOT_BUILT:
                self._days[d] = None
            elif b[:2] == TB.T2MAGIC:                                       # groups with schemas that differ: one table a group
                self._days[d] = dict(TB.decode_groups(b))
            else:
                self._days[d] = TB.decode_table(b)
        key = (d, group)
        if key not in self._groups:
            t = self._days[d]; idx = {}
            sub = None
            if isinstance(t, dict):
                sub = t.get(group)
            elif t is not None:
                sub = t.filter(pc.equal(t.column('group'), group)).drop(['group'])
            if sub is not None:
                for r in sub.to_pylist():
                    idx.setdefault((str(r['metric']), str(r['owner']), int(r['window'])), []).append(r)
            self._groups[key] = idx
        return self._groups[key]

    def rows14(self, metric, owner, day, window=14, group=None):
        g = group or metric.split('.')[0]
        return self._load(day, g).get((metric, owner, window))

    def has_window(self, metric, day, window, group=None):
        return _has_window(self._load(day, group or metric.split('.')[0]), metric, window)

class PctByCode:
    """the percent rows of any code: an add-on code (X1.<G>.<Sxx>) from the add-on % tables (PCTX, one group X1 a day), every other
    code from pct24 (its group = the code's head); each side a PctTable or a PctTableV3"""
    def __init__(self, pct24, pctx):
        self.pct24, self.pctx = pct24, pctx

    def rows14(self, metric, owner, day, window=14, group=None):
        if metric.startswith('X1.'):
            return self.pctx.rows14(metric, owner, day, window=window, group='X1')
        return self.pct24.rows14(metric, owner, day, window=window, group=group)

    def has_window(self, metric, day, window, group=None):
        if metric.startswith('X1.'):
            return self.pctx.has_window(metric, day, window, group='X1')
        return self.pct24.has_window(metric, day, window, group=group)

NONE_VALUES = os.environ.get('LAB3_NONE_VALUES') or os.path.normpath(os.path.join(HERE, '..', '..', 'NONE_VALUES_V1.tsv'))

def load_none_values(path=None):
    """team/LAB3/NONE_VALUES_V1.tsv (LAB1 15:38:40Z): code, [owner,] none_value (a number, or empty = no none value), source
    -> {(code, owner or ''): Decimal or None}; an owner row wins over the code's '' row (none_for).
    Refused: a code twice, a value that is not a finite number, a file without the columns."""
    import csv
    from decimal import Decimal, InvalidOperation
    out = {}
    with open(path or NONE_VALUES, newline='') as f:
        rd = csv.DictReader((l for l in f if not l.startswith('#')), delimiter='\t')
        if not rd.fieldnames or 'code' not in rd.fieldnames or 'none_value' not in rd.fieldnames:
            raise ValueError('columns %r: want code, none_value' % (rd.fieldnames,))
        for r in rd:
            c, v = r['code'], (r['none_value'] or '').strip()
            o = (r.get('owner') or '').strip()
            c = (c, '' if o == '*' else o)                  # EDGE1 15:44:48Z, LAB1 15:47:24Z: owner column; '*' or empty = every owner
            if c in out:
                raise ValueError('code %s owner %r twice' % c)
            if v == '':
                out[c] = None; continue
            try:
                d = Decimal(v)
            except InvalidOperation:
                raise ValueError('none_value %r of %s is not a number' % (v, c))
            if not d.is_finite():
                raise ValueError('none_value %r of %s is not finite' % (v, c))
            out[c] = d
    return out

def none_for(nv, code, owner):
    """the none value of (code, owner): the owner's own row, else the code's row for every owner; KeyError when neither"""
    if (code, owner) in nv:
        return nv[(code, owner)]
    return nv[(code, '')]

class Bands:
    """p for any code: the day's % rows (PctTable), the code's none value (NONE_VALUES_V1, never guessed: a code without a row is
    refused), the reason grades; grade_cells does the rest."""
    def __init__(self, pct_root=None, none_values=None, reason_grades=None, window=14, table=None):
        self.table = PctTable(pct_root) if table is None else table          # table: a PctTableV3 (tables/PCT24) or any rows14 source
        self.none = load_none_values() if none_values is None else none_values
        self.rg = {} if reason_grades is None else reason_grades
        self.window = window

    def p(self, code, owner, day, values, reasons):
        return self.p_window(code, owner, day, values, reasons)[0]

    def p_window(self, code, owner, day, values, reasons):
        """-> (bands, the window read: 14, 30, or None when no row). EDGE1 16:54:38Z: a name with no 14-day row in the day's table (its
        official rule has the 30-day window only: VOLX S20, S21, RETX S08) reads its band at 30; a name with 14-day rows reads 14 only."""
        w = self.window
        rows = self.table.rows14(code, owner, day, window=w)
        if not rows and w == 14 and not self.table.has_window(code, day, 14):
            w = 30; rows = self.table.rows14(code, owner, day, window=w)
        if not rows:
            return [NO_BAND] * len(values), None           # no percent row: -128 (ARCH 6.5), whatever the none table says
        try:
            none = none_for(self.none, code, owner)
        except KeyError:
            raise KeyError('%s %s has a percent row but no row in the none-value table: no band is guessed' % (code, owner))
        return grade_cells(code, values, reasons, rows, none, self.rg), w
