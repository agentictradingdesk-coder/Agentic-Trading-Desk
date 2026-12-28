"""ll_held_tops_v1.py (LIVE4 V72, 2 Nov 2026; plan PLAN_LIVE_CLASSIFICATION_METRICS_20261102, rule ARCHITECTURE 3.5): the top of book of each coin at each minute end, held so a return with a long window needs one lookup, not a day of book. Each value comes from prod_C1's own Tops on a live Book (only the reader's constructor is re-made); nothing here computes a return. Past hours come from the recorder's sealed hours, one file read per hour for the asked symbols, and are cached per hour.
  HeldTops(C1, LB, root, pairs, folder); .sealed_hour(D, hh) -> taus; .at(coin, tau); .put(coin, tau, top); .cut(tau)"""
import os
import numpy as np

MIN = 60_000_000; COLS = ('T', 'recv_wall_ns', 'u', 'b_m', 'b_e', 'B_m', 'B_e', 'a_m', 'a_e', 'A_m', 'A_e')


def add_table(books, bysym, c, sy):
    """rows of one table to each coin's Book, by the order the live feed uses"""
    arr = c['recv_wall_ns'] // 1000; n = 0
    for s in set(sy.tolist()):
        if s not in bysym:
            continue
        i = np.flatnonzero(sy == s); i = i[np.lexsort((c['u'][i], c['T'][i]))]; f = lambda k: c[k][i].astype('int64')
        import time
        dd = time.strftime('%Y%m%d', time.gmtime(int(c['T'][i[0]]) / 1000))
        books[bysym[s]].add(dd, f('T') * 1000, arr[i], f('b_m'), f('b_e'), f('B_m'), f('B_e'), f('a_m'), f('a_e'), f('A_m'), f('A_e')); n += len(i)
    return n


class HeldTops:
    def __init__(self, C1, LB, root, pairs, folder):
        self.C1, self.root, self.pairs, self.folder = C1, root, pairs, folder; self.bysym = {s: c for c, s in pairs}
        self.m = {c: {} for c, s in pairs}; self.bk = {c: LB.Book(c, s, MIN) for c, s in pairs}; self.cur = self.bk
        C1.STREAMS['B'] = (lambda coin, store=None, expected=None, symbol=None, packs=None: self.cur[coin], 'live')
        os.makedirs(folder, exist_ok=True)

    def put(self, coin, tau, top):
        self.m[coin][tau] = top

    def at(self, coin, tau):
        """the top at tau; ('BOOK_HOLE',) when none is held: a missing moment is a hole, never a borrowed value"""
        return self.m[coin].get(tau, ('BOOK_HOLE',))

    def cut(self, tau):
        for d in self.m.values():
            for k in [k for k in d if k < tau]:
                del d[k]

    def tops(self, books, taus):
        self.cur = books; n = 0
        for c, s in self.pairs:
            g = self.C1.Tops(c, s, 'B', 'live').get(taus)
            for x, r in g.items():
                self.m[c][x] = r; n += 1
        return n

    def _load(self, p):
        with open(p) as f:
            for l in f:
                a = l.rstrip('\n').split('\t'); c, x = a[0], int(a[1])
                if c in self.m:
                    self.m[c][x] = (a[2],) if a[2] else ('', int(a[3]), int(a[4]), int(a[5]), int(a[6]))

    def sealed_hour(self, D, hh):
        """minute ends of the hour hh of D, from the cache or the sealed files; False when that hour is not sealed yet"""
        import pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
        p = '%s/tops_%s%02d.tsv' % (self.folder, D, hh)
        d0 = self.C1.day_start(D) + hh * 3600_000_000; taus = [d0 + k * MIN for k in range(1, 61)]
        if os.path.exists(p):
            self._load(p); return taus
        d = os.path.join(self.root, 'sealed', 'day=%s' % D, 'bookTicker')
        if not os.path.exists(os.path.join(self.root, 'sealed', 'day=%s' % D, 'SEALED_%s%02d.ok' % (D, hh))) or not os.path.isdir(d):
            return False
        names = sorted(os.listdir(d)); main = 'hour=%02d.parquet' % hh; cols = list(COLS) + ['symbol']
        tabs = [pq.read_table(os.path.join(d, n), columns=cols, filters=[('symbol', 'in', sorted(self.bysym))]) for n in ([main] if main in names else []) + [n for n in names if n.startswith('hour=%02d.late_by_' % hh) and n.endswith('.parquet')]]
        if not tabs:
            return False
        t = pa.concat_tables(tabs); c = {k: t.column(k).to_numpy(zero_copy_only=False) for k in COLS}
        add_table(self.bk, self.bysym, c, np.asarray(t.column('symbol').to_pylist(), dtype=object)); del t, tabs, c
        self.tops(self.bk, taus)
        for b in self.bk.values():
            for dd in sorted(b._d):
                b.trim(dd, taus[-1])
            for dd in sorted(b._d)[:-2]:
                del b._d[dd]
        tmp = p + '.part'
        with open(tmp, 'w') as f:
            for k, s in self.pairs:
                for x in taus:
                    r = self.m[k][x]
                    f.write('%s\t%d\t%s\n' % (k, x, r[0] if r[0] else '\t'.join(map(str, r))) if r[0] else '%s\t%d\t\t%d\t%d\t%d\t%d\n' % (k, x, r[1], r[2], r[3], r[4]))
        os.replace(tmp, p)
        return taus
