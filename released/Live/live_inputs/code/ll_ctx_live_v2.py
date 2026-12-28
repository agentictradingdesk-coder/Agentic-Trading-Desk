"""ll_ctx_live_v2.py = v1 + MM_DIR: a past day's input array, once read, is written to MM_DIR as .npy and held as a read-only memory map of that file (the same bytes, so the same answers; the Mac keeps it in its file cache, not in the process's own memory: 8 GB is key). MM_DIR None: as v1. v1: ll_ctx_live_v1.py (LIVE4 V72, 2 Nov 2026; plan decision 14, proof J20267092 1,150 cells equal): CTXPROD's released families on one minute. The families run unchanged. Only two things are live: LiveSource keeps today's inputs in arrays filled minute by minute (past days stay lab_days, through the released Source), and every kernel taking the answer minutes j is asked for minute k alone, padded back to 1,440. The market family runs by CTXPROD's own minutes= calls (J20267143, 16,300 cells equal), today's 15 minute marks held as they pass.
  CtxLive(B, K, REG, rd, not_built, day, coins); .put(code, who, k, value, known); .step(k) -> [(code, value or None, reason)]; .hydrate(rows)"""
import datetime, inspect, time
import numpy as np

M = 1440
MM_DIR = None
LAB_ROOT = None


def patch_wday(B, today):
    """the windows' per-day arrays (B.w_day, about 11 MB a day, 60 days and more held) of a past day as read-only memory maps too (V0_12_4, the owner: 8 GB is key; J20267949: w_day 0.62 GB of the market process's 1.13 GB). The folder is named by the lab_days day folder's change time, so a rebuilt day is a new file"""
    import os
    if MM_DIR is None or LAB_ROOT is None or getattr(B, '_wday_mm', False):
        return
    orig = B.w_day

    def w_day(src, d):
        x = orig(src, d)
        if x is None or int(d) >= int(today) or getattr(x, '_mm', False):
            return x
        try:
            tag = '%d' % os.stat(os.path.join(LAB_ROOT, 'day=%s' % d)).st_mtime_ns
        except OSError:
            return x
        for k_ in list(x.keys()):
            v_ = x[k_]
            if isinstance(v_, np.ndarray) and v_.dtype != object:
                dict.__setitem__(x, k_, mm(v_, d, 'wday.' + k_, 'v', tag))
        x._mm = True
        return x
    B.w_day = w_day; B._wday_mm = True


def mm(x, day, code, field, sha=''):
    """x as a read-only memory map of its own bytes in MM_DIR/day=<day>/; None and non-arrays pass through"""
    import os
    if MM_DIR is None or not isinstance(x, np.ndarray) or isinstance(x, np.memmap) or x.dtype == object:
        return x
    p = os.path.join(MM_DIR, 'day=%s' % day); os.makedirs(p, exist_ok=True); f = os.path.join(p, '%s.%s.%s.npy' % (code, field, sha))   # the input part's sha16 in the name: a day the build writes again is a new file, never a stale one
    if not os.path.exists(f):
        q = '%s.part%d.npy' % (f, os.getpid()); np.save(q, np.ascontiguousarray(x)); os.replace(q, f)   # one part per process: the coin and market processes may write the same day at once
    y = np.load(f, mmap_mode='r')
    if y.shape != x.shape or y.dtype != x.dtype:
        return x
    return y
COIN = ('C13.S05', 'C13.S01', 'E2.S02', 'A1.S08', 'A1.S09', 'A1.S10', 'A1.S11', 'C1.S13', 'X1.COST.S01', 'D3.S01', 'E1.S01', 'D3.S03', 'E3.S01', 'X1.RETX.S01', 'X1.RETX.S03', 'X1.RETX.S04', 'B1.S01', 'B1.S02')
ROW = {('C1.S18', 'BTC'), ('C1.S14', 'BTC'), ('D2.S04', 'MARKET'), ('D3.S16', 'MARKET'), ('C2.S02', 'MARKET'), ('C2.S02.coverage', 'MARKET')}
FAMS = ('roster', 'trend', 'btcvol', 'btcroll', 'liq5', 'book5', 'oi', 'b15', 'holes')


class CtxLive:
    def __init__(self, B, K, REG, rd, not_built, day, coins, roots=(), narrow=True):
        self.B, self.K, self.REG, self.day = B, K, REG, int(day); self.coins = list(coins); self.pos = {c: i for i, c in enumerate(coins)}; self.k = 0
        self.v = {c: np.full((len(coins), M), np.nan) for c in COIN}; self.e = {c: np.ones((len(coins), M), np.int64) for c in COIN}; self.rv = {x: np.full(M, np.nan) for x in ROW}; self.re = {x: np.ones(M, np.int64) for x in ROW}
        outer = self; self.roll_full = K.roll_all; self.roots = roots; self.pday = {}; self.nof = {}

        class LiveSource(B.Source):
            def roster(s, d):
                if d == outer.day:
                    return list(outer.coins)
                r = B.Source.roster(s, d)
                return r if r is not None or outer.exported(d) is None else list(outer.coins)

            def _used(s, code, d):
                pass                                                   # it names a stored day's sources, reading an index each call; nothing is stored here

            def coin(s, code, d, field='v'):
                if d != outer.day:
                    x = B.Source.coin(s, code, d, field)
                    if x is not None and MM_DIR is not None and not isinstance(x, np.memmap):
                        try:
                            sha = s.rd.index(str(d), s.rd.part_of(code, str(d))).get('_sha16') or ''
                        except Exception:
                            sha = None
                        if sha is not None:
                            x = s.cache[(code, d, field)] = mm(x, d, code, field, sha)
                    p = outer.exported(d) if x is None else None
                    if p is None or code not in p[0]:
                        return x
                    return p[0][code] if field == 'v' else p[1][code] if field == 'e' else np.full((len(outer.coins), M), np.nan)
                if code not in outer.v:
                    return None
                return outer.v[code] if field == 'v' else outer.e[code] if field == 'e' else np.full((len(outer.coins), M), np.nan)

            def nofile(s, code, d):
                if d == outer.day or B.Source.coin(s, code, d, 'e') is None:
                    return np.zeros((len(outer.coins), M), bool)
                k = ('nofile', code, d)                                # a past day's NO_FILE minutes, read once: each read listed the day's parts (1,292 stat calls, 60 of the 190 ms of a tick, J20268120)
                if k not in outer.nof:
                    outer.nof[k] = B.Source.nofile(s, code, d)
                return outer.nof[k].copy()                         # a copy: a caller may write into it

            def row(s, code, row, d, use_known):
                if d != outer.day:
                    x = B.Source.row(s, code, row, d, use_known)
                    p = outer.exported(d) if x is None else None
                    if p is None or (code, row) not in p[2]:
                        return x
                    return np.where(p[3][(code, row)] == 0, p[2][(code, row)], np.nan) if use_known else p[2][(code, row)]
                x = (code, row)
                if x not in outer.rv:
                    return None
                return np.where(outer.re[x] == 0, outer.rv[x], np.nan) if use_known else outer.rv[x]

            def roll(s, d):
                if d != outer.day:
                    return B.Source.roll(s, d)
                x = np.full(2 * M, np.nan)
                for i, dd in enumerate((B.day_add(d, -1), d)):
                    v = s.row('C1.S18', 'BTC', dd, True)
                    if v is not None:
                        x[i * M:(i + 1) * M] = v
                a, n = outer.roll_full(x[outer.k:outer.k + M + 1]); ra = np.full(M, np.nan); rn = np.zeros(M); ra[outer.k], rn[outer.k] = a[0], n[0]
                return ra, rn

            def holes(s, d):
                return None if d == outer.day else B.Source.holes(s, d)

        self.src = LiveSource(rd, not_built)
        for name, fn in (list(vars(K).items()) if narrow else []):
            if inspect.isfunction(fn) and 'j' in inspect.signature(fn).parameters:
                setattr(K, name, self._narrow(fn, list(inspect.signature(fn).parameters).index('j')))

    def exported(self, d):
        """a day the tables do not hold yet (last night until the build): this tool's own rows of it, None when it has none. Read once; the tables win as soon as they are built, at the next start"""
        if d not in self.pday:
            self.pday[d] = None
            if d != self.day and int(d) >= int(self.day) - 3 and self.roots:
                import os
                v = {c: np.full((len(self.coins), M), np.nan) for c in COIN}; e = {c: np.ones((len(self.coins), M), np.int64) for c in COIN}; rv = {x: np.full(M, np.nan) for x in ROW}; re = {x: np.ones(M, np.int64) for x in ROW}; n = 0; t0 = None
                for root in self.roots:
                    for h in range(24):
                        q = '%s/day=%d/export_%02d.tsv' % (root, d, h)
                        if not os.path.exists(q):
                            continue
                        with open(q) as f:
                            for l in f:
                                c = l[:l.find('\t')]
                                if c in v or c in {x[0] for x in ROW}:
                                    a = l.rstrip('\n').split('\t')
                                    if len(a) < 5:
                                        continue
                                    k = int(a[2]) // 1_000_000 % 86400
                                    if k % 60:
                                        continue
                                    k //= 60; x = np.nan if a[4] == 'NaN' else float(a[4]); okc = a[4] != 'NaN' and not (len(a) > 7 and a[7]); n += 1
                                    if c in v and a[1] in self.pos:
                                        v[c][self.pos[a[1]], k] = x; e[c][self.pos[a[1]], k] = 0 if okc else 1
                                    elif (c, a[1]) in rv:
                                        rv[(c, a[1])][k] = x; re[(c, a[1])][k] = 0 if okc else 1
                if n:
                    self.pday[d] = (v, e, rv, re); print('day', d, 'from this tool\'s export', n, flush=True)
        return self.pday[d]

    def _pad(self, x):
        if isinstance(x, np.ndarray) and x.ndim == 1 and x.shape[0] == 1:
            if x.dtype.kind == 'b':
                o = np.zeros(M, bool)
            elif x.dtype.kind == 'f':
                o = np.full(M, np.nan)
            elif x.dtype.kind in 'iu':
                o = np.zeros(M, x.dtype)
            else:
                o = np.full(M, '', dtype=object)
            o[self.k] = x[0]
            return o
        if isinstance(x, tuple):
            return tuple(self._pad(v) for v in x)
        if isinstance(x, dict):
            return {k: self._pad(v) for k, v in x.items()}
        return x

    def _narrow(self, fn, i):
        def w(*ar, **kw):
            ar = list(ar); j = np.asarray(ar[i])
            if len(j) != M:
                return fn(*ar, **kw)
            ar[i] = j[[self.k]]
            return self._pad(fn(*ar, **kw))
        return w

    def put(self, code, who, k, value, known=True):
        x = None if value is None else float(value)
        if code in self.v and who in self.pos:
            self.v[code][self.pos[who], k] = np.nan if x is None else x; self.e[code][self.pos[who], k] = 0 if known and x is not None else 1
        elif (code, who) in self.rv:
            self.rv[(code, who)][k] = np.nan if x is None else x; self.re[(code, who)][k] = 0 if known and x is not None else 1

    def _ep(self, x):
        return int(datetime.datetime.strptime(str(x), '%Y%m%d').replace(tzinfo=datetime.timezone.utc).timestamp())

    def market_start(self, k_now):
        """the 31 past days' marks once, then today's marks up to now"""
        B = self.B; self.mdays = [x for x in B.day_range(B.day_add(self.day, -31), B.day_add(self.day, -1)) if B.market_hist(self.src, x) is not None]; self.mhist = [B.market_hist(self.src, x) for x in self.mdays]; self.mtoday = None
        for k in range(0, k_now + 1, 15):
            self._market(k)

    def _market(self, k):
        B, MR = self.B, self.B.MR; coins, W, fund = B.market_arrays(self.src, self.day); o, words, bps = MR.day_readings(W, coins, fund, minutes=[k]); s = MR.sampled(o, bps, minutes=[k])
        self.mtoday = s if self.mtoday is None else {p: np.where(np.isfinite(s[p]), s[p], self.mtoday[p]) for p in s}
        MR.with_references(o, bps, self._ep(self.day), [self._ep(x) for x in self.mdays], self.mhist + [self.mtoday], None, minutes=[k])
        return o, words

    def market_lines(self, k):
        o, words = self._market(k); out = []
        for n in self.REG.NAMES:
            if n['family'] != 'market':
                continue
            lab = n['label']
            if n['kind'] == 'word':
                w = words[lab][0]; out.append((n['code'], w or None, None if w else 'UNDER_20'))
            else:
                x = o[lab][0]; out.append((n['code'], None if x != x else float(x), None if x == x else self.B.market_word(lab, o, 0)))
        return out

    def step(self, k):
        self.k = k; out = []
        self.ms = {}
        for f in FAMS:
            t0 = time.perf_counter(); r = self.B.FAMILIES[f](self.src, self.day); self.ms[f] = round((time.perf_counter() - t0) * 1e3)
            for lab, (v, rs) in r.items():
                n = self.REG.BY_LABEL.get(lab)
                if n is None:
                    continue
                x = v[k]
                out.append((n['code'], None if (x != x or x == '') else float(x), rs[k] or None))
        t0 = time.perf_counter(); out += self.market_lines(k); self.ms['market'] = round((time.perf_counter() - t0) * 1e3)
        return out
