"""ll_ownday_v2.py = ll_ownday_v1 (a9966fd02ae87ea3) with its WRITER replaced by the kit's (LIVE4 lane KIT2, live_inputs V0_14; kit REGISTER LK-R0, LK-R5): seal() writes the same ARRAYS.npz bytes layout through tree/live_kit_LIVE_LIVE_KIT_V1_0_1 lk_l4_ownday.OwnDays.write (O_EXCL temp, fsync, publish_once: of two writers one day is kept, never rewritten, nothing removed); the parse (parse_day), load and Past stay here (LK-R5: the export parse stays in live_inputs). The CLI prints 'SEALED <D> <path>' (the ok text of the kit SpawnTask that runs it) and exits 3 'NO ROWS <D>' when the day has no own rows. v1 text follows.
ll_ownday_v1.py (LIVE4, 6 Nov 2026; LIVE_CHANGE T4 step 7; the owner D202611061410_b4e8 ): live_inputs' own past days.
Two sources, both live_inputs' own, never lab_days or a research store:
  SEED  a Days root (lab3 format) holding a ONE-TIME byte copy of the lab_days parts this tool reads, for the days before its own
        history (made once by the release build, every file's sha16 in history/SEED_MANIFEST.tsv); days <= seed_last.
  OWN   OWN_ROOT/day=<D>/ARRAYS.npz, sealed at D+1 00:02Z by a child of main from this tool's own export rows of day D (the values as
        published, the same parse as ll_ctx_live_v2.CtxLive.exported, which this module now holds); and, until a day is sealed, the
        export files themselves.
  parse_day(roots, d, coins, coin_codes, row_keys) -> (v, e, rv, re, n): {code: (coins, 1440)} values and reason flags, {(code, who): (1440,)}
  seal(own_root, d, roots, coins, coin_codes, row_keys) -> path (tmp + os.replace; an existing sealed day is kept, never rewritten)
  load(own_root, d, coins, coin_codes, row_keys) -> (v, e, rv, re) or None
  Past(seed_rd, own_root, roots, coins, seed_last, not_built): .coin(code, d) (coins, 1440) or None; .market(code, d) (1440,) or None;
      .have(d) a day with any value; the day <= seed_last reads SEED (rd.read), a later day OWN (sealed npz, else export files)
CLI (the seal child's work, also usable by a job for days whose exports exist):
  python3 -B ll_ownday_v1.py seal <own_root> <D> <roster tsv> <export root> [<export root> ...]"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tree', 'live_kit_LIVE_LIVE_KIT_V1_0_1', 'code'))
from lk_l4_ownday import OwnDays

M = 1440
# the codes this tool reads of a past day: the context inputs (ll_ctx_live COIN and ROW), main's E1/C1/D2/D3 history and flush's lines
COIN_CODES = ('C13.S05', 'C13.S01', 'E2.S02', 'A1.S08', 'A1.S09', 'A1.S10', 'A1.S11', 'C1.S13', 'X1.COST.S01', 'D3.S01', 'E1.S01', 'D3.S03',
              'E3.S01', 'X1.RETX.S01', 'X1.RETX.S03', 'X1.RETX.S04', 'B1.S01', 'B1.S02', 'C1.S25', 'C4.S01')
ROW_KEYS = (('C1.S18', 'BTC'), ('C1.S14', 'BTC'), ('D2.S04', 'MARKET'), ('D3.S16', 'MARKET'), ('C2.S02', 'MARKET'), ('C2.S02.coverage', 'MARKET'),
            ('E1.S05', 'MARKET'))


def parse_day(roots, d, coins, coin_codes=COIN_CODES, row_keys=ROW_KEYS):
    """this tool's own export rows of day d, minute stamps only (the code of ll_ctx_live_v2.CtxLive.exported, V0_6, moved here)"""
    pos = {c: i for i, c in enumerate(coins)}; rk = set(row_keys); rc = {x[0] for x in row_keys}
    v = {c: np.full((len(coins), M), np.nan) for c in coin_codes}; e = {c: np.ones((len(coins), M), np.int64) for c in coin_codes}
    rv = {x: np.full(M, np.nan) for x in row_keys}; re = {x: np.ones(M, np.int64) for x in row_keys}; n = 0
    for root in roots:
        for h in range(24):
            q = '%s/day=%s/export_%02d.tsv' % (root, d, h)
            if not os.path.exists(q):
                continue
            with open(q) as f:
                for l in f:
                    c = l[:l.find('\t')]
                    if c in v or c in rc:
                        a = l.rstrip('\n').split('\t')
                        if len(a) < 5:
                            continue
                        k = int(a[2]) // 1_000_000 % 86400
                        if k % 60:
                            continue
                        k //= 60; x = np.nan if a[4] == 'NaN' else float(a[4]); okc = a[4] != 'NaN' and not (len(a) > 7 and a[7]); n += 1
                        if c in v and a[1] in pos:
                            v[c][pos[a[1]], k] = x; e[c][pos[a[1]], k] = 0 if okc else 1
                        elif (c, a[1]) in rk:
                            rv[(c, a[1])][k] = x; re[(c, a[1])][k] = 0 if okc else 1
    return v, e, rv, re, n


def _path(own_root, d):
    return os.path.join(own_root, 'day=%s' % d, 'ARRAYS.npz')


def seal(own_root, d, roots, coins, coin_codes=COIN_CODES, row_keys=ROW_KEYS):
    p = _path(own_root, d)
    if os.path.exists(p):
        return p
    v, e, rv, re, n = parse_day(roots, d, coins, coin_codes, row_keys)
    if not n:
        return None
    z = {'coins': np.array(list(coins)).astype(str), 'rows': np.array([n], np.int64)}
    for c in coin_codes:
        z['v|' + c] = v[c]; z['e|' + c] = e[c].astype(np.int8)
    for x in row_keys:
        z['rv|%s|%s' % x] = rv[x]; z['re|%s|%s' % x] = re[x].astype(np.int8)
    return OwnDays(own_root, os.path.join(own_root, 'carry')).write(d, z)          # V0_14: the kit's writer (same path, same arrays)


def load(own_root, d, coins, coin_codes=COIN_CODES, row_keys=ROW_KEYS):
    p = _path(own_root, d) if own_root else None
    if not p or not os.path.exists(p):
        return None
    z = np.load(p, allow_pickle=False); have = list(z['coins']); at = {c: i for i, c in enumerate(have)}; ix = [at.get(c) for c in coins]
    def coinarr(k, fill, dt):
        o = np.full((len(coins), M), fill, dt)
        if k in z.files:
            a = z[k]
            for i, j in enumerate(ix):
                if j is not None:
                    o[i] = a[j]
        return o
    v = {c: coinarr('v|' + c, np.nan, float) for c in coin_codes}; e = {c: coinarr('e|' + c, 1, np.int64) for c in coin_codes}
    rv = {x: (z['rv|%s|%s' % x].astype(float) if 'rv|%s|%s' % x in z.files else np.full(M, np.nan)) for x in row_keys}
    re = {x: (z['re|%s|%s' % x].astype(np.int64) if 're|%s|%s' % x in z.files else np.ones(M, np.int64)) for x in row_keys}
    return v, e, rv, re


class Past:
    def __init__(self, seed_rd, own_root, roots, coins, seed_last, not_built=Exception):
        self.rd, self.own, self.roots, self.coins, self.last, self.nb = seed_rd, own_root, tuple(roots), list(coins), str(seed_last or '0'), not_built
        self.days = {}

    def _own(self, d):
        d = str(d)
        if d not in self.days:
            x = load(self.own, d, self.coins)
            if x is None:
                v, e, rv, re, n = parse_day(self.roots, d, self.coins)
                x = (v, e, rv, re) if n else None
            self.days[d] = x
        return self.days[d]

    def forget(self, keep_from):
        for d in [d for d in self.days if d < str(keep_from)]:
            del self.days[d]

    def seed(self, d):
        return self.rd is not None and str(d) <= self.last

    def have(self, d):
        if self.seed(d):
            try:
                self.rd.part_of('C13.S05', str(d)); return True
            except Exception:
                return False
        return self._own(d) is not None

    def coin(self, code, d, coins=None):
        cs = coins or self.coins
        if self.seed(d):
            try:
                return np.asarray(self.rd.read(code, 'v', [str(d)], cs)[0], float)
            except self.nb:
                return None
        x = self._own(d)
        if x is None or code not in x[0]:
            return None
        if cs is self.coins or list(cs) == self.coins:
            return x[0][code]
        at = {c: i for i, c in enumerate(self.coins)}; o = np.full((len(cs), M), np.nan)
        for i, c in enumerate(cs):
            if c in at:
                o[i] = x[0][code][at[c]]
        return o

    def market(self, code, d, who='MARKET'):
        if self.seed(d):
            try:
                return np.asarray(self.rd.read(code, 'v', [str(d)], [who])[0][0], float)
            except self.nb:
                return None
        x = self._own(d)
        if x is None or (code, who) not in x[2]:
            return None
        return x[2][(code, who)]


if __name__ == '__main__':
    if len(sys.argv) < 6 or sys.argv[1] != 'seal':
        sys.exit('usage: ll_ownday_v2.py seal <own_root> <D> <roster tsv> <export root> [...]')
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import ll_roster_v1 as RO
    own, D, tsv, roots = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
    p = seal(own, D, roots, [c for c, s in RO.load(tsv)[2]])
    if p is None:
        print('NO ROWS %s' % D, flush=True); sys.exit(3)
    print('SEALED %s %s' % (D, p), flush=True)
