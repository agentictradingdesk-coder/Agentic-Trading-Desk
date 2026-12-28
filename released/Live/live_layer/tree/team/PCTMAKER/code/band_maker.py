"""band_maker.py (EDGE2, kanban 6.19, PLAN_6_19_V1 T5 to T7, T12): BAND.<PART> of day D. THE RULE IS IMPORTED, NEVER RE-MADE:
lab3/bands.py Bands.p_window (pct_read_v3's band of each cell, the 30-day fallback, the none value, the reason grades) on the part's
values (v) and reason texts (e -> REASONS), coin by coin, with PCT of D's rows (table PCTX; PCT24 for the B groups next).
Refused, named: no PCT of D (lab3_tb); a producer with no band rule (ARCH 14.13 S6: FLOWX until its rule row is in OFFICIAL_RULES).
make_band_day(root, D, part, none_values, reason_grades, ruled, table='PCTX', table_metric=None) -> the BAND part's index.
ruled: the groups with a band rule (RulesX.prods); table_metric: {code: metric} when a code reads another metric's rows (tests)."""
import importlib.util, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PURPOSE = 'build'
NO_BAND = -128


def _tb():
    """lab3.tb from its home team/LAB3/code/lab3 (6.12c LANDED 08:28:16Z, 3de643cd; LAB1 item 08:21:43Z: never the proposal)"""
    from lab3 import tb
    return tb


class TableRows:
    """the rows14 / has_window source lab3/bands.py Bands reads (as PctTable), from a PCT part's table"""
    def __init__(self, t):
        self.idx = {}
        for r in t.to_pylist():
            self.idx.setdefault((str(r['metric']), str(r['owner']), int(r['window'])), []).append(r)
        self.win = {(k[0], k[2]) for k in self.idx}

    def rows14(self, metric, owner, day, window=14, group=None):
        return self.idx.get((metric, owner, window))

    def has_window(self, metric, day, window, group=None):
        return (metric, window) in self.win


def cell_reasons(rs, e_row):
    """the reason each cell's grade reads: lab3.reader._grade_reason of the part's reason text (';STALE' dropped; no row, not built,
    STALE alone: ''), as the grid edition 2 graded it (gridbuild_v1 line 206); one definition, imported (rule 32)"""
    from lab3 import reader as RDR
    return [RDR._grade_reason(rs[int(x)]) if 0 < int(x) < len(rs) else '' for x in e_row]


def _group(part):
    return part.split('.', 1)[1] if part.startswith('X1.') else part


def make_band_day(root, D, part, none_values, reason_grades, ruled, table='PCTX', table_metric=None):
    from lab3 import days as DY, bands as LB
    TB = _tb()
    if part.startswith('X1.') and _group(part) not in ruled:
        raise DY.NotBuilt('BAND.%s %s: no band rule for %s in OFFICIAL_RULES (ARCH 14.13 S6): NOT BUILT, named' % (part, D, part))
    rd = DY.Days(root, PURPOSE)
    rows = TableRows(TB.read_table(rd, table, D))
    B = LB.Bands(table=rows, none_values=none_values, reason_grades=reason_grades)
    ix = rd.index(str(int(D)), part); coins = ix['coins']; out = {}
    for code in sorted(ix['readings']):
        r = ix['readings'][code]
        if r.get('kind') != 'CLOCK' or r.get('value_kind') == 'WORD':
            continue
        metric = (table_metric or {}).get(code, code)
        v = rd.read(code, 'v', [D], coins)[0]; e = rd.read(code, 'e', [D], coins)[0]; rs = rd.reasons(code, D)
        p = np.full(v.shape, NO_BAND, np.int8); win = None
        for ci, coin in enumerate(coins):
            why = cell_reasons(rs, e[ci])
            vals = [None if np.isnan(x) else float(x) for x in v[ci]]
            if metric != code:
                b, w = LB.Bands(table=rows, none_values={(metric, ''): none_values[(code, '')]}, reason_grades=reason_grades).p_window(metric, coin, D, vals, why)
            else:
                b, w = B.p_window(code, coin, D, vals, why)
            p[ci] = np.array(b, np.int64).astype(np.int8)
            win = win or w
        out[code] = (p, win)
    return TB.write_band_part(root, D, part, out)
