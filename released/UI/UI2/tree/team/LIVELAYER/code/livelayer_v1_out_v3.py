"""livelayer_v1_out_v3.py (BUILD1, 23 Oct 2026) = livelayer_v1_out_v2.py 0b875187 with ONE change (LAB1 MUST 06:08:56Z): a metric hour is
spilled to <file>.tmp, flushed and fsynced, then os.replace'd to its name, so a crash mid-write never leaves a part file under the final
name (v2 wrote in place). spill_loads(path) checks a spilled file loads whole (every STD field, equal lengths). Values unchanged.
out v2 text follows.
livelayer_v1_out_v2.py (BUILD1, 22 Oct 2026; J477005 E11 on the Mac: peak RSS growth 349, 390, then 426 MB for a 209 MB store while the
process footprint stayed near 310 MB): out v1's growing array.array columns are re-allocated as they grow (about 12% a step); on macOS the
freed blocks stay resident (counted in RSS, not in the footprint) until memory pressure, so RSS ran to twice the store. V2 keeps every column
as a list of FIXED chunks of CHUNK items, each allocated once at its full size and never re-allocated or freed before release_before():
no copy, no freed hole. Values, types, order and the interface (add_*, iter_*, release_before, nbytes) are out v1's; nbytes counts the
chunks allocated (the RAM held, at most one partly filled chunk per column). out v1 text follows.
livelayer_v1_out.py (BUILD1, 22 Oct 2026; LAB1 MUST 12:39:57Z, memory): the engine's open-day outputs AS USED, in fixed-type arrays
per day segment and coin, never Python tuples: a PRICE bin is 77 bytes (j, tl, px, n, buy, sell, hi, lo, known_at, stale), an A1 step 27
bytes (k, s01, s02, known_at, feed stale, reason id, card stale). 84 coins x 28,800 bins + 17,280 steps = about 225 MB a day (V3 s6.3: 1 GB
per engine). Segments are UTC days (PRICE by its bin's day (D, D+1], A1 and METRICS by as_of's day); release_before() frees the days
the seal no longer needs (it reads D and D-1's last hour). Values are read back as the interface's tuples, unchanged."""
from array import array
import math


CHUNK = 2048


class Col(object):
    """one fixed-type column as fixed chunks of CHUNK items (array(tc, [0]) * CHUNK: allocated once at its size)"""
    __slots__ = ('tc', 'chunks', 'n', 'itemsize')

    def __init__(self, tc):
        self.tc = tc; self.chunks = []; self.n = 0; self.itemsize = array(tc).itemsize

    def append(self, v):
        i = self.n % CHUNK
        if i == 0:
            self.chunks.append(array(self.tc, [0]) * CHUNK)
        self.chunks[-1][i] = v; self.n += 1

    def __len__(self):
        return self.n

    def __getitem__(self, i):
        if i < 0 or i >= self.n:
            raise IndexError(i)
        return self.chunks[i // CHUNK][i % CHUNK]

    def held(self):
        return len(self.chunks) * CHUNK * self.itemsize

US = 1_000_000
BIN_US = 3 * US
DAY_US = 86_400 * US
REASONS = (None, 'NO_FILE', 'TRADES_HOLE', 'THIN_FEED', 'BAD_INPUT')
RID = {r: i for i, r in enumerate(REASONS)}
NAN = float('nan')


def _day_px(te):
    return ((te - 1) // DAY_US) * DAY_US


def _day(t):
    return (t // DAY_US) * DAY_US


def _px_cols():
    return dict(j=Col('q'), tl=Col('q'), px=Col('d'), n=Col('i'), buy=Col('d'), sell=Col('d'), hi=Col('d'), lo=Col('d'),
                kn=Col('q'), st=Col('b'))


def _a1_cols():
    return dict(k=Col('q'), s01=Col('d'), s02=Col('d'), kn=Col('q'), st=Col('b'), why=Col('b'), cst=Col('b'))


def _ml_cols():
    return dict(s=Col('b'), k=Col('q'), a=Col('q'), cl=Col('q'), kn=Col('q'), st=Col('b'), n=Col('q'))


class Outputs:
    def __init__(self):
        self.px = {}; self.a1 = {}; self.ml = {}

    def add_px(self, c, j, te, full, kn, st):
        seg = self.px.setdefault(_day_px(te), {}); x = seg.get(c)
        if x is None:
            x = seg[c] = _px_cols()
        x['j'].append(j); x['kn'].append(kn); x['st'].append(1 if st else 0)
        if full is None:
            x['tl'].append(-1); x['px'].append(NAN); x['n'].append(0)
            for f in ('buy', 'sell', 'hi', 'lo'):
                x[f].append(NAN)
        else:
            te_s, tl_ms, px, n, bu, se, hi, lo = full
            x['tl'].append(int(tl_ms)); x['px'].append(px); x['n'].append(int(n)); x['buy'].append(bu); x['sell'].append(se)
            x['hi'].append(hi); x['lo'].append(lo)

    def add_a1(self, c, k, tk, s01, s02, kn, st, why, cst):
        seg = self.a1.setdefault(_day(tk), {}); x = seg.get(c)
        if x is None:
            x = seg[c] = _a1_cols()
        x['k'].append(k); x['s01'].append(NAN if s01 is None else float(s01)); x['s02'].append(NAN if s02 is None else float(s02))
        x['kn'].append(kn); x['st'].append(1 if st else 0); x['why'].append(RID[why]); x['cst'].append(1 if cst else 0)

    def add_ml(self, s, k, a, cl, kn, st, n):
        seg = self.ml.get(_day(a))
        if seg is None:
            seg = self.ml[_day(a)] = _ml_cols()
        for f, v in (('s', 0 if s == 'trade' else 1), ('k', k), ('a', a), ('cl', cl), ('kn', kn), ('st', 1 if st else 0), ('n', n)):
            seg[f].append(v)

    def _days(self, store, day):
        return sorted(store) if day is None else [d for d in sorted(store) if d in day]

    def iter_px(self, days=None):
        """(coin, j, te, (tl_us, px, n), full row or None, known_at, stale), segments in day order, coins in insertion order"""
        for d in self._days(self.px, days):
            for c, x in self.px[d].items():
                for i in range(len(x['j'])):
                    j = x['j'][i]; n = x['n'][i]
                    if n:
                        full = (j * 3, x['tl'][i], x['px'][i], n, x['buy'][i], x['sell'][i], x['hi'][i], x['lo'][i])
                        v = (x['tl'][i] * 1000, x['px'][i], n)
                    else:
                        full = None; v = (None, None, 0)
                    yield (c, j, j * BIN_US, v, full, x['kn'][i], bool(x['st'][i]))

    def iter_a1(self, days=None):
        for d in self._days(self.a1, days):
            for c, x in self.a1[d].items():
                for i in range(len(x['k'])):
                    s01 = x['s01'][i]; s02 = x['s02'][i]
                    yield (c, x['k'][i], x['k'][i] * 5 * US, None if math.isnan(s01) else s01, None if math.isnan(s02) else s02,
                           x['kn'][i], bool(x['st'][i]), REASONS[x['why'][i]], bool(x['cst'][i]))

    def iter_ml(self, days=None):
        for d in self._days(self.ml, days):
            x = self.ml[d]
            for i in range(len(x['k'])):
                yield ('trade' if x['s'][i] == 0 else 'liq', x['k'][i], x['a'][i], x['cl'][i], x['kn'][i], bool(x['st'][i]), x['n'][i])

    def release_before(self, d0):
        """free every segment of a day before d0 (the seal of D keeps D-1 for A1's first hour: call with d0 = D-1 00:00)"""
        for store in (self.px, self.a1, self.ml):
            for d in [x for x in store if x < d0]:
                del store[d]

    def nbytes(self):
        """the bytes the chunks hold (allocated, not only filled)"""
        t = 0
        for store in (self.px, self.a1):
            for seg in store.values():
                for x in seg.values():
                    t += sum(a.held() for a in x.values())
        for x in self.ml.values():
            t += sum(a.held() for a in x.values())
        return t


STD = ('code', 'coin', 'k', 'side', 'v', 'as_of_us', 'known_at_us', 'stale')


class MetricStore:
    """the alarm module's METRICS rows (HOOKS_V1 s3, drained at every advance: LAB1 MUST 12:52:09Z), in fixed-type arrays per UTC hour of
    as_of: code id, coin id, k, side, v, as_of, known_at, stale (8 + 8 + 8 + 1 + 8 + 8 + 8 + 1 bytes) and each other numeric key of a row as
    its own float column (NaN where a row lacks it). With a spill folder, every hour before the current one is written to
    <spill>/METRICS_ALARMS_<YYYYmmddHH>.npz (a transport only, V3 s1: never a second store) and freed; reading puts it back in order.
    HOUR-ROLL FIX (BUILD1 23 Oct 14:1xZ; LIVE4 14:02:54Z: v17 crash-looped at 14:00Z, FileExistsError on its own hour-13 spill): a row
    whose hour is already spilled (written or adopted) is a LATE row after the spill: counted (late_after_spill) and dropped, it never
    recreates the hour; a spill whose file already exists is counted (spill_conflicts) and skipped, never over the file and never a crash
    of the step. Values of every hour still in memory unchanged."""

    def __init__(self, spill_dir=None):
        self.codes = []; self.cid = {}; self.coins = []; self.kid = {}; self.hours = {}; self.spill = spill_dir; self.spilled = []
        self.late_after_spill = 0; self.spill_conflicts = []

    def _id(self, lst, ix, x):
        i = ix.get(x)
        if i is None:
            i = ix[x] = len(lst); lst.append(x)
        return i

    def add(self, rows):
        done = {hh for hh, _ in getattr(self, 'spilled', [])}
        for r in rows:
            a = int(r.get('as_of_us') or 0); h = a // 3_600_000_000
            x = self.hours.get(h)
            if x is None and h in done:                                     # a late row of a spilled hour: counted, never recreates it
                self.late_after_spill = getattr(self, 'late_after_spill', 0) + 1
                continue
            if x is None:
                x = self.hours[h] = dict(code=array('h'), coin=array('i'), k=array('q'), side=array('b'), v=array('d'), as_of_us=array('q'),
                                         known_at_us=array('q'), stale=array('b'), _extra={})
            n = len(x['code'])
            x['code'].append(self._id(self.codes, self.cid, r.get('code')))
            x['coin'].append(self._id(self.coins, self.kid, r.get('coin')))
            k = r.get('k'); x['k'].append(-1 if k is None else int(k))
            s = r.get('side'); x['side'].append(0 if s is None else int(s))
            v = r.get('v'); x['v'].append(NAN if v is None else float(v))
            x['as_of_us'].append(a); x['known_at_us'].append(int(r.get('known_at_us') or 0)); x['stale'].append(1 if r.get('stale') else 0)
            for key, val in r.items():
                if key in STD or not isinstance(val, (int, float)):
                    continue
                col = x['_extra'].get(key)
                if col is None:
                    col = x['_extra'][key] = array('d', [NAN] * n)
                col.append(float(val))
            for key, col in x['_extra'].items():
                if len(col) < n + 1:
                    col.append(NAN)

    def spill_before(self, hour):
        """write and free every hour < hour (only with a spill folder)"""
        if not self.spill:
            return
        import numpy as np, os
        os.makedirs(self.spill, exist_ok=True)
        for h in sorted(x for x in self.hours if x < hour):
            x = self.hours.pop(h)
            arrs = {f: np.frombuffer(x[f], dtype=x[f].typecode) if len(x[f]) else np.zeros(0) for f in STD}
            arrs.update({'x_' + k: np.frombuffer(c, 'd') for k, c in x['_extra'].items()})
            p = os.path.join(self.spill, 'METRICS_ALARMS_%d.npz' % h)
            if os.path.exists(p):                                           # never over a file of the name, never a crash (hour-roll fix)
                if not hasattr(self, 'spill_conflicts'):
                    self.spill_conflicts = []
                self.spill_conflicts.append((h, len(x['code'])))
                if (h, p) not in self.spilled:
                    self.spilled.append((h, p))
                continue
            with open(p + '.tmp', 'wb') as f:                               # v3: whole or not at all
                np.savez(f, **arrs); f.flush(); os.fsync(f.fileno())
            os.replace(p + '.tmp', p)
            self.spilled.append((h, p))

    def _hour_rows(self, h, x):
        n = len(x['code'])
        ex = list(x['_extra'].items())
        for i in range(n):
            r = dict(code=self.codes[x['code'][i]], coin=self.coins[x['coin'][i]], k=None if x['k'][i] < 0 else x['k'][i],
                     side=x['side'][i], v=None if math.isnan(x['v'][i]) else x['v'][i], as_of_us=x['as_of_us'][i],
                     known_at_us=x['known_at_us'][i], stale=bool(x['stale'][i]))
            for key, col in ex:
                if not math.isnan(col[i]):
                    r[key] = col[i]
            yield r

    def rows(self, hours=None):
        import numpy as np
        for h, p in sorted(self.spilled):
            if hours is not None and h not in hours:
                continue
            z = np.load(p)
            x = {f: z[f] for f in STD}; x['_extra'] = {k[2:]: z[k] for k in z.files if k.startswith('x_')}
            yield from self._hour_rows(h, x)
        for h in sorted(self.hours):
            if hours is None or h in hours:
                yield from self._hour_rows(h, self.hours[h])

    def nbytes(self):
        return sum(sum(a.itemsize * len(a) for f, a in x.items() if f != '_extra') + sum(8 * len(c) for c in x['_extra'].values())
                   for x in self.hours.values())

    def release_before(self, hour):
        for h in [x for x in self.hours if x < hour]:
            del self.hours[h]
        self.spilled = [(h, p) for h, p in self.spilled if h >= hour]


def spill_loads(path):
    """v3: True when a spilled hour file loads whole: every STD field present and all of one length"""
    import numpy as np
    try:
        z = np.load(path)
        n = {len(z[f]) for f in STD}
        return len(n) == 1
    except Exception:
        return False
