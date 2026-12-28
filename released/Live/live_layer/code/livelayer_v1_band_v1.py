"""livelayer_v1_band_v1.py (BUILD1, 23 Oct 2026; V1.4.1 copy, LIVE4_LL 6 Nov 2026): THE LIVE BAND LOOKUP of a live value: lab3/bands.py
Bands.p_window (pct_read_v3's band, the 30-day fallback, the none value, the reason grades) on the value, against the table it is given.
Since V1.4 the table is the live layer's OWN (ll_l4_bandtable.OwnBands: own days, seed days, the release seed); this module keeps
only the lookup: LiveBands(root, table, codes) with _bands, loaded, band (every band carries its day), and FastBands (the cut arrays
built once per (code, owner, table), test G1: = BAND.BASE on every sampled cell). No store is read here and no default store exists
(V1.4.1, REVIEW_V1_4_R1 A1d, A9, A10: the research table_day, load, prefetch and child entry are removed). PAPER F258."""
import os, pickle, sys
import numpy as np

from ll_l1_paths import LAB3_DEFAULT, PCTMAKER_DEFAULT as PCTMAKER
LAB3 = os.environ.get('LIVELAYER_LAB3') or LAB3_DEFAULT
ROOT = ''                                                              # V1.4.1 (R1 A1d): no default store; never LIVELAYER_LAB_DAYS
NO_BAND = -128
MUTANT = {'load_on_lookup': False}                                     # the old behaviour: a lookup loads its table (engine test V6)
PURPOSE = 'build'


def _imports():
    for p in (LAB3, PCTMAKER, os.path.join(LAB3, 'lab')):
        if p not in sys.path:
            sys.path.insert(0, p)
    from lab3 import days as DY, bands as LB, tb as TB, reader as RDR
    import band_maker as BM
    return DY, LB, TB, RDR, BM


def _make_fast(LB):
    """lab3 Bands with grade_cells' sides cached per rows14 (the cut arrays depend on the table row only)"""
    NO_BAND_ = LB.NO_BAND

    class FastBands(LB.Bands):
        _sides = {}

        def _grade(self, metric, values, reasons, rows14, none, rg):
            n = len(values)
            x = np.array([np.nan if v is None else float(v) for v in values], dtype=float)
            out = np.full(n, NO_BAND_, dtype=np.int64)
            if not rows14:
                return out.tolist()
            key = id(rows14)
            got = self._sides.get(key)
            if got is None or got[0] is not rows14:
                s = {r['side']: r for r in rows14}
                pooled = LB.PRD2.cuts_from_row(s['pooled'])
                sides = None if isinstance(pooled, str) else {'pooled': LB._Side(pooled), 'minus': LB._Side(LB.PRD2.cuts_from_row(s['minus'])),
                                                             'plus': LB._Side(LB.PRD2.cuts_from_row(s['plus']))}
                got = self._sides[key] = (rows14, sides, LB.PRD3._has_cuts(rows14))
            sides = got[1]
            empty = np.isnan(x)
            nv = None if none is None else float(none)
            isnone = (~empty) & (x == nv) if nv is not None else np.zeros(n, dtype=bool)
            out[isnone] = 0
            if sides is not None:
                ok = (~empty) & (~isnone)
                for name, m, sg in (('minus', ok & (x < 0), -1), ('plus', ok & (x > 0), 1), ('pooled', ok & (x == 0), 1)):
                    if m.any():
                        r = sides[name].grade(np.abs(x[m]))
                        out[m] = np.where(r < 0, NO_BAND_, sg * r)
                if empty.any():
                    for i in np.flatnonzero(empty):
                        g = rg.get((metric, reasons[i] or ''))
                        if g and got[2]:
                            out[i] = g
            return out.tolist()

        def p_window(self, code, owner, day, values, reasons):
            w = self.window
            rows = self.table.rows14(code, owner, day, window=w)
            if not rows and w == 14 and not self.table.has_window(code, day, 14):
                w = 30; rows = self.table.rows14(code, owner, day, window=w)
            if not rows:
                return [NO_BAND_] * len(values), None
            try:
                none = LB.none_for(self.none, code, owner)
            except KeyError:
                raise KeyError('%s %s has a percent row but no row in the none-value table: no band is guessed' % (code, owner))
            return self._grade(code, values, reasons, rows, none, self.rg), w
    return FastBands


class LiveBands:
    def __init__(self, root=ROOT, table='PCT24', codes=None):
        self.root, self.table = root, table
        self.codes = None if codes is None else tuple(sorted(codes))
        self.DY, self.LB, self.TB, self.RDR, self.BM = _imports()
        self.rd = self.DY.Days(root, PURPOSE)
        self.none = self.LB.load_none_values()
        self.rg = self.LB.PRD3.load_reason_grades(self.RDR.REASON_GRADES)
        self._b = {}

    def _bands(self, d):
        """-> (bands, the table day actually used): the asked day if loaded; else the table already loaded (a lookup NEVER loads once a
        table is in: at midnight rows of two days meet in one close and a one-table holder reloaded 5 times, 4.5 s); none yet: a start load"""
        if d in self._b:
            return self._b[d], d
        if self._b and not MUTANT['load_on_lookup']:
            u = max(self._b)
            return self._b[u], u
        self.load(d)
        return self._b[d], d

    def loaded(self):
        return max(self._b) if self._b else None

    def band(self, code, coin, value, reason, now_day, table_day=None):
        d = table_day if table_day is not None else self.table_day(now_day)
        if d is None:
            return NO_BAND, None, 'TABLE_NOT_BUILT'
        why = self.RDR._grade_reason(reason or '')
        bands, d = self._bands(d)
        b, w = bands.p_window(code, coin, d, [None if value is None else float(value)], [why])
        return int(b[0]), d, ''


