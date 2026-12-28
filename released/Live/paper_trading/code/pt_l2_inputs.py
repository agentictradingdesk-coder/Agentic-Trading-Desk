"""pt_l2_inputs.py (Live/paper_trading V1.0, L2, a LIVE4 helper, 1 Nov 2026): THE ONE READER INTERFACE, read only, no computing.
Every source answers the same six calls (Source):
  day() -> YYYYMMDD;  coins() -> the coins that have a PRICE part row (the tradable coins, the part's order);
  index(part) -> the part's index.json as a dict (NO_PART when it is not there);
  obs(row, coins) -> [Obs] of one METRICS.tsv row for those coins;  bins(coins) -> [Bin];  end_us() -> the end of the source's time.
Sources:
  SealedDaySource(day folder, known_lag_us)  a sealed lab_days day <root>/day=<D>/ written by the live layer (lab3 edition 3): PRICE (BIN kind:
                               BIN.<field>.lz4, one lz4 frame a coin, index bins.<field>.frames [pos, bytes, sha16, rows]); ROWS parts
                               (<code>.<field>.lz4: off, u, k, v, x); CLOCK parts (<code>.<field>.lz4: v, o as (coins, 86,400 / step)).
                               Every block's sha16 is checked against its index (BLOCK_CHANGED). end_us = D + 1 day + KNOWN_LAG_US.
  PlantedSource(...)           in-memory data for the tests, the same answers.
  CutSource(source, t_us)      the source as it was known at t_us: rows known_at <= t, bins known_us <= t, end t (no look-ahead).
  LiveSource()                 S1: a stub with the same interface (every call: NotImplementedError).
The clock of a reading (ARCHITECTURE.md 5.3): ROWS: known_at = the row's k, as_of = D + u. CLOCK: cell j answers at t_j = D + step x j
the newest row known by t_j; a row appears once, at the first cell it answers (a new as_of or value): known_at = t_j, as_of = t_j - o. PRICE as a metric
(PRICE.px, .hi, .lo): as_of = te, known_at = te + KNOWN_LAG_US. A PRICE bin is known at te + KNOWN_LAG_US (Bin.known_us; the
settings' lag, required by every source: BAD_LAG). A metric row of a ROWS or CLOCK part keeps its own known_at (the live layer's
compute time, which already holds its w): the lag is not added twice. stale: ROWS x bit 3; CLOCK the cell's reason text (REASONS.txt
line e) holds the word STALE. A value of NaN (no value bits, or no row) is passed on as NaN."""
import hashlib
import json
import math
import os

import numpy as np
import pyarrow as pa

from pt_l0_base import DAY_US, Bin, Obs, Refused, day_start_us, known_lag

CODEC = pa.Codec('lz4')
DTYPE = {'off': '<i8', 'u': '<i8', 'k': '<i8', 'v': '<f8', 'x': '|u1', 'o': '<i8', 'e': '|u1', 'te': '<i8', 'px': '<f8', 'hi': '<f8', 'lo': '<f8'}
I64MIN = -(2 ** 63)                       # lab3's absent o (no row answers the cell)
X_STALE, X_NO_BITS = 8, 16


class Source:
    """the interface; every method is answered by each source"""

    def day(self):
        raise NotImplementedError

    def coins(self):
        raise NotImplementedError

    def index(self, part):
        raise NotImplementedError

    def obs(self, row, coins):
        raise NotImplementedError

    def bins(self, coins):
        raise NotImplementedError

    def end_us(self):
        raise NotImplementedError


def _sha16(data):
    return hashlib.sha256(data).hexdigest()[:16]


def _decode(data, sha, n, dtype, where):
    if _sha16(data) != sha:
        raise Refused('BLOCK_CHANGED', '%s is %s, its index names %s' % (where, _sha16(data), sha))
    dt = np.dtype(dtype)
    if n == 0:
        return np.zeros(0, dt)
    return np.frombuffer(CODEC.decompress(data, decompressed_size=int(n) * dt.itemsize, asbytes=True), dtype=dt)


class SealedDaySource(Source):
    def __init__(self, day_dir, known_lag_us):
        self.dir = day_dir
        self.lag = known_lag(known_lag_us)
        self._ix = {}

    def day(self):
        return int(self.index('PRICE')['day'])

    def coins(self):
        return list(self.index('PRICE')['coins'])

    def end_us(self):
        return day_start_us(self.day()) + DAY_US + self.lag              # the bin ending at D + 1 day is known lag later

    def index(self, part):
        if part not in self._ix:
            p = os.path.join(self.dir, part, 'index.json')
            if not os.path.isfile(p):
                raise Refused('NO_PART', '%s has no %s part' % (self.dir, part))
            with open(p, encoding='utf-8') as f:
                self._ix[part] = json.load(f)
        return self._ix[part]

    def _frame(self, field, i):
        ix = self.index('PRICE')
        pos, nb, sha, rows = ix['bins'][field]['frames'][i]
        p = os.path.join(self.dir, 'PRICE', 'BIN.%s.lz4' % field)
        with open(p, 'rb') as f:
            f.seek(pos); data = f.read(nb)
        return _decode(data, sha, rows, DTYPE[field], '%s frame %d' % (p, i))

    def _price(self, coins, fields):
        ix = self.index('PRICE'); pos = {c: i for i, c in enumerate(ix['coins'])}
        out = []
        for c in coins:
            if c not in pos:
                continue
            a = {f: self._frame(f, pos[c]) for f in fields}
            out.append((c, a))
        return out

    def bins(self, coins):
        return [Bin(c, int(te), int(te) + self.lag, float(px), float(hi), float(lo))
                for c, a in self._price(coins, ('te', 'px', 'hi', 'lo'))
                for te, px, hi, lo in zip(a['te'], a['px'], a['hi'], a['lo'])]

    def _block(self, part, code, field, n):
        r = self.index(part)['readings'][code]
        p = os.path.join(self.dir, part, '%s.%s.lz4' % (code, field))
        with open(p, 'rb') as f:
            data = f.read()
        return _decode(data, r['files'][field], n, DTYPE[field], p)

    def _stale_reasons(self, part):
        """the reason ids of the part's REASONS.txt whose text holds the word STALE (lab3: '<reason>;STALE')"""
        p = os.path.join(self.dir, part, 'REASONS.txt')
        with open(p, encoding='utf-8') as f:
            texts = [json.loads(l) for l in f if l.strip()]
        return {i for i, t in enumerate(texts) if 'STALE' in str(t).split(';')}

    def obs(self, row, coins):
        if row.part == 'PRICE':
            return [Obs(row.code, c, int(te), int(te) + self.lag, float(v)) for c, a in self._price(coins, ('te', row.field))
                    for te, v in zip(a['te'], a[row.field])]
        ix = self.index(row.part); r = ix['readings'][row.code]; allc = ix['coins']; pos = {c: i for i, c in enumerate(allc)}
        d0 = day_start_us(ix['day']); out = []
        if r['kind'] == 'ROWS':
            n = int(r['shape'][0])
            off = self._block(row.part, row.code, 'off', len(allc) + 1)
            u, k, v, x = (self._block(row.part, row.code, f, n) for f in ('u', 'k', 'v', 'x'))
            for c in coins:
                if c not in pos:
                    continue
                for j in range(int(off[pos[c]]), int(off[pos[c] + 1])):
                    val = math.nan if x[j] & X_NO_BITS else float(v[j])
                    out.append(Obs(row.code, c, d0 + int(u[j]), int(k[j]), val, bool(x[j] & X_STALE)))
            return out
        step = int(r['step']); ncell = 86400 // step
        v = self._block(row.part, row.code, 'v', len(allc) * ncell).reshape(len(allc), ncell)
        o = self._block(row.part, row.code, 'o', len(allc) * ncell).reshape(len(allc), ncell)
        e = self._block(row.part, row.code, 'e', len(allc) * ncell).reshape(len(allc), ncell)
        stale_ids = self._stale_reasons(row.part)
        for c in coins:
            if c not in pos:
                continue
            last = None
            for j in np.flatnonzero(o[pos[c]] != I64MIN).tolist():
                t = d0 + step * 1_000_000 * j; a = t - int(o[pos[c], j]); val = float(v[pos[c], j])
                key = (a, None if math.isnan(val) else val)          # a new answering row (or a new value of it): one Obs
                if key != last:
                    out.append(Obs(row.code, c, a, t, val, int(e[pos[c], j]) in stale_ids))
                    last = key
        return out


class PlantedSource(Source):
    """bins = {coin: [(te_us, px, hi, lo)]}; obs = {code: {coin: [(as_of_us, known_at_us, value[, stale])]}}; indexes = {part: index
    dict}; known_lag_us: the settings' lag (a bin is known at te + lag)"""

    def __init__(self, day, coins, bins, obs, indexes, known_lag_us, end_us=None):
        self._day, self._coins, self._bins, self._obs, self._indexes, self._end = int(day), list(coins), bins, obs, indexes, end_us
        self.lag = known_lag(known_lag_us)

    def day(self):
        return self._day

    def coins(self):
        return list(self._coins)

    def index(self, part):
        if part not in self._indexes:
            raise Refused('NO_PART', 'planted source has no %s part' % part)
        return self._indexes[part]

    def bins(self, coins):
        return [Bin(c, te, te + self.lag, px, hi, lo) for c in coins for te, px, hi, lo in self._bins.get(c, [])]

    def obs(self, row, coins):
        if row.part == 'PRICE':
            f = ('px', 'hi', 'lo').index(row.field) + 1
            return [Obs(row.code, c, b[0], b[0] + self.lag, b[f]) for c in coins for b in self._bins.get(c, [])]
        return [Obs(row.code, c, r[0], r[1], r[2], bool(r[3]) if len(r) > 3 else False)
                for c in coins for r in self._obs.get(row.code, {}).get(c, [])]

    def end_us(self):
        if self._end is not None:
            return self._end
        ts = [b[0] + self.lag for v in self._bins.values() for b in v] + [r[1] for m in self._obs.values() for v in m.values() for r in v]
        return max(ts)


class CutSource(Source):
    """what was known at t_us: rows with known_at <= t, bins with known_us <= t; the clock ends at t"""

    def __init__(self, src, t_us):
        self.src, self.t = src, t_us

    def day(self):
        return self.src.day()

    def coins(self):
        return self.src.coins()

    def index(self, part):
        return self.src.index(part)

    def bins(self, coins):
        return [b for b in self.src.bins(coins) if b.known_us <= self.t]

    def obs(self, row, coins):
        return [o for o in self.src.obs(row, coins) if o.known_at_us <= self.t]

    def end_us(self):
        return self.t


class LiveSource(Source):
    """S1: the live source is a stub with the reader interface; a later stage reads the live layer's parts as they grow"""

    def _stub(self):
        raise NotImplementedError('LiveSource: S1 replays sealed days only (the live source is a later stage)')

    def day(self):
        return self._stub()

    def coins(self):
        return self._stub()

    def index(self, part):
        return self._stub()

    def obs(self, row, coins):
        return self._stub()

    def bins(self, coins):
        return self._stub()

    def end_us(self):
        return self._stub()
