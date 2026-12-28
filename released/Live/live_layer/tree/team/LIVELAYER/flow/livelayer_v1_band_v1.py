"""livelayer_v1_band_v1.py (BUILD1, 23 Oct 2026; flow/README.md; LAB1 RULING 09:18:31Z; the owner 09:13Z 'the percentages come from the pct
table and bands ... fixed from the previous day'). THE LIVE BAND of a live value: lab3/bands.py Bands.p_window (pct_read_v3's band, the
30-day fallback, the none value, the reason grades) on the value, against the NEWEST BUILT PCT part of lab_days (normally D-1's), never a
table of its own and never an older one silently: every band carries its table day. Nothing is computed here but the lookup: the rule
is PCTMAKER's band_maker one (TableRows, Bands, cell_reasons' reader grade), imported, not re-made.
  LiveBands(root).table_day(now_day)     the newest built PCT day at or before now_day (None: TABLE_NOT_BUILT)
  LiveBands(root).band(code, coin, value, reason, now_day) -> (p int, table_day or None, why '')
COST (named re-code, the only one): lab3's grade_cells builds the three sides' cut arrays (_Side, from pct_read_v2.cuts_from_row) at
every call (0.7 ms a value: 3,000 values a minute would be 2 s); here they are built ONCE per (code, owner, table) and kept, the rest of
grade_cells and p_window line for line (test G1: = BAND.BASE on every sampled cell).
LOADING A NEW TABLE (1.3 s: read_table and TableRows) never runs on the live step: load(d) is for a start (before any step); later
a newer table is made by a CHILD PROCESS (prefetch: a fresh python started by posix_spawn under taskpolicy -b + nice 10, never os.fork:
a fork copies the live process's memory map, 1.1 s of CPU in a big process; it writes the rows pickled, whole, tmp + os.replace) and
taken (0.15 s) once its file is whole; until then the table already loaded is used, its day carried with every band (LAB1: never an older table silently).
MEMORY (v18 now): codes= keeps only the table rows of the codes the live layer bands (prefixes, e.g. A1.S01, A1.S02
B1., B2., B3.): the whole PCT24 table as Python rows is about 306 MB of footprint; None (default, the build-equality test G1) keeps all.
Reads lab_days with purpose 'build' (the band maker's own purpose: the table of a blind month is read to place a live value, never for
research). PAPER F258."""
import os, pickle, sys
import numpy as np

LAB3 = os.environ.get('LIVELAYER_LAB3') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'LAB3', 'code')
PCTMAKER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'PCTMAKER', 'code')
ROOT = os.environ.get('LIVELAYER_LAB_DAYS', '')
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

    def table_day(self, now_day):
        """the newest day <= now_day whose PCT part is built (the folder scan is cheap: days are folders)"""
        days = sorted(int(n[4:]) for n in os.listdir(self.root) if n.startswith('day=') and n[4:].isdigit() and int(n[4:]) <= int(now_day))
        for d in reversed(days[-5:]):
            if self.DY.is_part(os.path.join(self.root, 'day=%d' % d), 'PCT'):
                return d
        return None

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

    def _rows(self, d):
        """day d's table as TableRows, only the rows of self.codes (prefixes) when set"""
        t = self.TB.read_table(self.rd, self.table, d)
        if self.codes is not None:
            import pyarrow.compute as pc
            m = None
            for c in self.codes:
                x = pc.starts_with(t['metric'], c)
                m = x if m is None else pc.or_(m, x)
            t = t.filter(m)
        return self.BM.TableRows(t)

    def load(self, d):
        """make day d's table ready now (a start: before any live step)"""
        rows = self._rows(d)
        self._b = {d: _make_fast(self.LB)(table=rows, none_values=self.none, reason_grades=self.rg)}

    def loaded(self):
        return max(self._b) if self._b else None

    def _file(self, cache, d):
        import hashlib                                                     # the root is in the name: two roots never share a table
        r = hashlib.sha256(('%s|%s' % (os.path.abspath(self.root), self.codes)).encode()).hexdigest()[:8]   # root and codes in the name
        return os.path.join(cache, 'PCT_ROWS_%s_%s_%d.pkl' % (r, self.table, d))

    def prefetch(self, d, cache):
        """day d's rows made by a forked child into cache (once); -> True when ready and taken"""
        f = self._file(cache, d)
        if os.path.exists(f):
            try:
                rows = pickle.load(open(f, 'rb'))
            except Exception:
                return False                                          # not whole yet (the child writes tmp then replaces)
            self._b = {d: _make_fast(self.LB)(table=rows, none_values=self.none, reason_grades=self.rg)}
            return True
        ch = getattr(self, '_child', None)
        if ch is not None and ch[0] == d:
            if ch[1].poll() is not None and ch[1].returncode != 0:         # the child failed: named, retried at a later minute
                self.prefetch_failed = (d, ch[1].returncode); self._child = None
            return False
        import subprocess
        os.makedirs(cache, exist_ok=True)
        pre = ['/usr/sbin/taskpolicy', '-b', 'nice', '-n', '10'] if os.path.exists('/usr/sbin/taskpolicy') else []
        p = subprocess.Popen(pre + [sys.executable, '-B', os.path.abspath(__file__), 'build', self.root, self.table, str(d), f, ','.join(self.codes or ())],
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)
        self._child = (d, p)
        return False

    def build_file(self, d, f):
        """the child's work: day d's rows, pickled, written whole"""
        rows = self._rows(d)
        with open(f + '.tmp', 'wb') as fh:
            pickle.dump(rows, fh, protocol=4); fh.flush(); os.fsync(fh.fileno())
        os.replace(f + '.tmp', f)

    def band(self, code, coin, value, reason, now_day, table_day=None):
        d = table_day if table_day is not None else self.table_day(now_day)
        if d is None:
            return NO_BAND, None, 'TABLE_NOT_BUILT'
        why = self.RDR._grade_reason(reason or '')
        bands, d = self._bands(d)
        b, w = bands.p_window(code, coin, d, [None if value is None else float(value)], [why])
        return int(b[0]), d, ''


if __name__ == '__main__' and len(sys.argv) == 7 and sys.argv[1] == 'build':      # the prefetch child: build ROOT TABLE DAY FILE CODES
    LiveBands(sys.argv[2], sys.argv[3], codes=[c for c in sys.argv[6].split(',') if c] or None).build_file(int(sys.argv[4]), sys.argv[5])
