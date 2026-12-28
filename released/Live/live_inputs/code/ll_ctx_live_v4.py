"""ll_ctx_live_v4.py V0_14_14 (LIVE4 4 Dec 2026: Memory Used closer to 30 GB): this tool's own past days (CtxLive.pday: the sealed ARRAYS.npz, the export files, and yesterday at the roll) were held in the process's own memory, 28 days x ~35 MB = 980 MB in main (J20276717), the same again in coin and ctxm, growing a day at a time to 45 days. Now their v and e arrays are read-only memory maps of their own bytes in MM_DIR (map_day: the file named by the sha16 of the bytes, so the three processes share one file when their bytes are the same); the rows (rv, re) stay in memory. MM_DIR None: as before.
ll_ctx_live_v4.py = v3 (LIVE4 lane KIT2, live_inputs V0_14) reading own days through ll_ownday_v2 (the kit's writer; the reader is unchanged), plus the SEALED-DAY part of the context (design B): day_part(ctx) -> the caches that depend only on days before today (CtxLive.pday of past days, .nof, and every src.cache entry whose day keys are all before today and is not a today kind, the same rule roll_day keeps across a roll; an entry holding a memory map is left out: its file is mapped again at no cost); put_day_part(ctx, part) puts them back before the first family call, so a WARM start does not rebuild them. Each entry pickled on its own (an unpicklable one left out and named in part['skipped']). v3 text follows.
ll_ctx_live_v3.py = v2 + the day roll in place and own-first past days (LIVE4 6 Nov 2026, LIVE_CHANGE T4; the owner D202611060548_live, D202611061410_b4e8): CtxLive.roll_day(new day) turns today's arrays into yesterday's own rows in RAM (no file read), clears every cache made while the old day was today, and the process goes on; a past day after SEED_LAST is read from this tool's own rows first (ll_ownday_v1: sealed ARRAYS.npz, else the export files), a day up to SEED_LAST from the one-time SEED copy (the Days root given as rd). patch_wday follows the moving day (TODAY). v2: ll_ctx_live_v2.py = v1 + MM_DIR: a past day's input array, once read, is written to MM_DIR as .npy and held as a read-only memory map of that file (the same bytes, so the same answers; the Mac keeps it in its file cache, not in the process's own memory: 8 GB is key). MM_DIR None: as v1. v1: ll_ctx_live_v1.py (LIVE4 V72, 2 Nov 2026; plan decision 14, proof J20267092 1,150 cells equal): CTXPROD's released families on one minute. The families run unchanged. Only two things are live: LiveSource keeps today's inputs in arrays filled minute by minute (past days stay lab_days, through the released Source), and every kernel taking the answer minutes j is asked for minute k alone, padded back to 1,440. The market family runs by CTXPROD's own minutes= calls (J20267143, 16,300 cells equal), today's 15 minute marks held as they pass.
  CtxLive(B, K, REG, rd, not_built, day, coins); .put(code, who, k, value, known); .step(k) -> [(code, value or None, reason)]; .hydrate(rows)"""
import datetime, inspect, time
import numpy as np

M = 1440
MM_DIR = None
LAB_ROOT = None
SEED_LAST = None        # v3: the last day of the SEED copy; a later day is own-first. None: every past day own-first
OWN_ROOT = None         # v3: ll_ownday_v1 sealed days
TODAY = [None]          # v3: the day patch_wday treats as today (moves at roll_day)


def patch_wday(B, today):
    """the windows' per-day arrays (B.w_day, about 11 MB a day, 60 days and more held) of a past day as read-only memory maps too (V0_12_4, the owner: 8 GB is key; J20267949: w_day 0.62 GB of the market process's 1.13 GB). The folder is named by the lab_days day folder's change time, so a rebuilt day is a new file"""
    import os
    if MM_DIR is None or LAB_ROOT is None or getattr(B, '_wday_mm', False):
        return
    orig = B.w_day

    def w_day(src, d):
        x = orig(src, d)
        if x is None or int(d) >= int(TODAY[0] or today) or getattr(x, '_mm', False):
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
    TODAY[0] = today; B.w_day = w_day; B._wday_mm = True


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


def map_day(x, d):
    """V0_14_14: an own past day (v, e, rv, re) with every v and e array as a read-only memory map of its own bytes (mm; the name is the
    sha16 of the bytes: equal bytes, one file); rv and re as they are. None, and MM_DIR None, pass through"""
    import hashlib
    if x is None or MM_DIR is None:
        return x
    v, e, rv, re = x
    def one(a, code, field):
        if not isinstance(a, np.ndarray) or isinstance(a, np.memmap) or a.dtype == object:
            return a
        b = np.ascontiguousarray(a)
        return mm(b, d, 'own.' + code, field, hashlib.sha1(b.tobytes()).hexdigest()[:16] + '.' + str(b.dtype) + '.' + 'x'.join(map(str, b.shape)))
    return ({c: one(a, c, 'v') for c, a in v.items()}, {c: one(a, c, 'e') for c, a in e.items()}, rv, re)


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
                if d != outer.day and outer.own_first(d):
                    p = outer.exported(d)
                    if p is not None and code in p[0]:
                        return p[0][code] if field == 'v' else p[1][code] if field == 'e' else np.full((len(outer.coins), M), np.nan)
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
                if d != outer.day and outer.own_first(d):
                    p = outer.exported(d)
                    if p is not None and (code, row) in p[2]:
                        return np.where(p[3][(code, row)] == 0, p[2][(code, row)], np.nan) if use_known else p[2][(code, row)]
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

    def own_first(self, d):
        return SEED_LAST is None or int(d) > int(SEED_LAST)

    def exported(self, d):
        """a past day of this tool's own rows: its sealed ARRAYS.npz (ll_ownday_v1, any day), else its export files (d >= day - 3), else None.
        Read once per day (a day that becomes sealed later is the same rows); roll_day puts yesterday here from RAM"""
        if d not in self.pday:
            self.pday[d] = None
            if d != self.day:
                import ll_ownday_v2 as OD
                x = OD.load(OWN_ROOT, d, self.coins, COIN, sorted(ROW))
                if x is not None:
                    self.pday[d] = map_day(x, d); print('day', d, 'from this tool\'s sealed day', flush=True)
                elif int(d) >= int(self.B.day_add(self.day, -3)) and self.roots:
                    v, e, rv, re, n = OD.parse_day(self.roots, d, self.coins, COIN, sorted(ROW))
                    if n:
                        self.pday[d] = map_day((v, e, rv, re), d); print('day', d, 'from this tool\'s export', n, flush=True)
        return self.pday[d]

    def roll_day(self, new_day):
        """the day roll in place (T4; live_layer's pattern): today's arrays become yesterday's own rows, the new day starts empty, every
        cache made while yesterday was today is let go (the families compute it again as a past day), days older than the windows go"""
        old, new = self.day, int(new_day); B = self.B
        self.pday[old] = map_day((self.v, self.e, self.rv, self.re), old)      # V0_14_14: yesterday's v and e as memory maps of the same bytes
        self.v = {c: np.full((len(self.coins), M), np.nan) for c in COIN}; self.e = {c: np.ones((len(self.coins), M), np.int64) for c in COIN}
        self.rv = {x: np.full(M, np.nan) for x in ROW}; self.re = {x: np.ones(M, np.int64) for x in ROW}
        self.day = new; self.k = 0; TODAY[0] = str(new)
        for d in [d for d in self.pday if d == new or int(d) < int(B.day_add(new, -45))]:
            del self.pday[d]
        for k in [k for k in self.nof if k[2] == new or int(k[2]) < int(B.day_add(new, -45))]:
            del self.nof[k]
        c = self.src.cache; gone = 0
        for k in list(c):
            ds = [x for x in (k if isinstance(k, tuple) else (k,)) if isinstance(x, (int, np.integer)) and 19000000 < int(x) < 30000000]
            if any(int(x) >= old for x in ds) or (isinstance(k, tuple) and k and k[0] in ('w_res', 'm_res', 'x_res', 'n_full')):
                del c[k]; gone += 1
        try:
            self.src.forget_before(new)
        except Exception as e:
            print('roll: forget_before', repr(e)[:120], flush=True)
        for a in ('live_day', 'live_k'):
            if hasattr(self.src, a):
                setattr(self.src, a, None)
        return gone

    def roll_market(self, old):
        """main's market sheet after roll_day: the 31 past days now end at the old day (its marks from its own rows), today's marks start again"""
        B = self.B; lo = int(B.day_add(self.day, -31)); h = B.market_hist(self.src, old)
        keep = [(x, y) for x, y in zip(self.mdays, self.mhist) if int(x) >= lo]
        if h is not None:
            keep.append((old, h))
        self.mdays = [x for x, y in keep]; self.mhist = [y for x, y in keep]; self.mtoday = None
        return len(self.mdays)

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


TODAY_KINDS = ('w_res', 'm_res', 'x_res', 'n_full')
PUT_SKIPPED = []         # the last put_day_part's entries not put back, each named


def _days_in(k):
    return [int(x) for x in (k if isinstance(k, tuple) else (k,)) if isinstance(x, (int, np.integer)) and 19000000 < int(x) < 30000000]


def _has_mm(o, dep=0):
    if isinstance(o, np.memmap) or (isinstance(o, np.ndarray) and isinstance(o.base, np.memmap)):
        return True
    if dep > 4:
        return False
    if isinstance(o, dict):
        return any(_has_mm(v, dep + 1) for v in list(o.values()))
    if isinstance(o, (list, tuple)):
        return any(_has_mm(v, dep + 1) for v in list(o)[:1000])
    return False


_PUT = {}                # put_day_part: the live Source and the WDay class a loaded windows day is given back to


def _wday_back(items, d, mmf):
    """a pickled WDay made again on the live Source (J20270454: a WDay holds .src, the CtxLive's own local class, so it never pickled
    and ctxm rebuilt yesterday's windows at every WARM start: 62 s)"""
    x = _PUT['WDay'](items); x.src, x.d = _PUT['src'], d
    if mmf:
        x._mm = True
    return x


def _mm_back(f, shape, dtype):
    import os
    if MM_DIR is None or not os.path.realpath(f).startswith(os.path.realpath(MM_DIR).rstrip('/') + '/'):
        raise ValueError('MAP OUTSIDE MM_DIR %s: %s' % (MM_DIR, f))      # J20270522: a part made with another map folder
    y = np.load(f, mmap_mode='r')
    if y.shape != tuple(shape) or str(y.dtype) != dtype:
        raise ValueError('memory map %s changed' % f)
    return y


def _pk(v, B=None):
    """one cache entry pickled: a whole read-only memory map is kept as its file (mapped again at load, no bytes copied); a WDay without
    its .src (put back on the live Source at load)"""
    import io, mmap, pickle

    class P(pickle.Pickler):
        def reducer_override(self, o):
            if isinstance(o, np.memmap) and getattr(o, 'filename', None) and isinstance(o.base, mmap.mmap):
                return (_mm_back, (o.filename, o.shape, str(o.dtype)))
            if B is not None and type(o) is getattr(B, 'WDay', None):
                return (_wday_back, (dict(o), getattr(o, 'd', None), bool(getattr(o, '_mm', False))))
            return NotImplemented
    f = io.BytesIO(); P(f, protocol=4).dump(v)
    return f.getvalue()


def day_part(ctx):
    """V0_14: the context's sealed-day part: what a later start of the SAME day may take instead of rebuilding (see the module text). Each
    entry is pickled on its own: an entry that cannot be pickled is left out and named in 'skipped' (J20270399: a whole part failed at
    11.7 MB on one entry, every minute), never the whole part"""
    today = int(ctx.day); c = {}; skipped = []; B = getattr(ctx, 'B', None)
    def take(out, k, v):
        try:
            out[k] = _pk(v, B)
        except Exception as e:
            skipped.append('%r %s' % (k, type(e).__name__))
    for k, v in list(ctx.src.cache.items()):
        ds = _days_in(k)
        if not ds or max(ds) >= today or (isinstance(k, tuple) and k and k[0] in TODAY_KINDS):
            continue
        take(c, k, v)
    pday = {}; nof = {}
    for d, x in list(ctx.pday.items()):
        if int(d) < today and x is not None:
            take(pday, d, x)
    for k, x in list(ctx.nof.items()):
        if int(k[2]) < today:
            take(nof, k, x)
    return dict(day=today, cache=c, pday=pday, nof=nof, skipped=skipped)


def put_day_part(ctx, part):
    """V0_14: a day part of the same day put back (another day's part is refused: returns 0)"""
    if part is None or int(part.get('day', 0)) != int(ctx.day):
        return 0
    import pickle
    _PUT['src'] = ctx.src; _PUT['WDay'] = getattr(getattr(ctx, 'B', None), 'WDay', dict); n = 0; bad = PUT_SKIPPED; del bad[:]
    for store, items in ((ctx.src.cache, part['cache']), (ctx.pday, part['pday']), (ctx.nof, part['nof'])):
        for k, v in items.items():
            if k in store:
                continue
            try:                                                           # one entry at a time: a bad one is skipped and rebuilt as a COLD start would (J20270522)
                store[k] = pickle.loads(v); n += store is ctx.src.cache
            except Exception as e:
                bad.append('%r %s' % (k, repr(e)[:160]))
    if bad:
        print('DAY PART entries not put back (rebuilt instead): %d, first %s' % (len(bad), bad[:2]), flush=True)
    return n
