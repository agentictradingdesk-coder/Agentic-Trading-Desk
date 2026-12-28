#!/usr/bin/env python3
"""prod_reader_liquidations_v7.py (SPEED, 4 Oct 2026; owner ruling 3 Oct: one reader per stream). PAPER F258.
EDITION 7 = edition 6 (8566228f82a32839) MADE FASTER, NO RULE CHANGED: every line that decides a value is edition 6's, word for word (so
the breaks of prove_liq_minute_v1.py apply to it unchanged). What changes is only how often the same work is done in one process:
  (1) this module's own sha16 (the packs' freshness key) is hashed once per process, not at every pack load;
  (2) a pack file is loaded once per process (np.load and its zip members), keyed by its path, size and mtime; every pack() call still
      checks the raw files' size and mtime against the pack's manifest, as edition 6's pack_fresh;
  (3) the exact dollars of a pack are made once per process (Decimal(price) x Decimal(amount), the same rule);
  (4) the merged live spans of a day range are merged once per process (the same merge), not at every alive() call;
  (5) usdc_expected (a USDC file within 3 days) is looked up once per process for a store, symbol and day.
Sources are still registered per reader, only when used (edition 6's rule), so every manifest is edition 6's. Its packs in their own
folder (packs/reader_v7; <store>/_packs_v7 for another store), whose content is edition 6's but for the module named in the meta.
EDITION 6 = edition 5 (a688e1463dea2b40) + a file is a source (and checked against the expected list) only when a caller uses its data:
liquidations(D) and dollars(D) use the liquidation files of D, minute_counts(D) and the live spans the trades file of D. Edition 5
named every file of every pack it loaded, so the liq_minute producer's source stamp listed the liquidation files of D - 2, whose data
no value uses and which its card does not name (S2: the files I2 to I4 name): 76, 75 and 72 files on 17 Sep, 28 Jul and 19 Aug, found
by the step 9 checker. Its packs in their own folder (packs/reader_v6).
EDITION 5 = edition 4 (25c9de51ce49b833) + the price and amount strings of each liquidation row kept in the pack (px, am) and dollars(D), each row's
dollars made exactly from them (Decimal), so a producer sums raw and rounds once, half up (ruling 2), with no binary error (0.35 x 10 is
3.5, never 3.4999...); its packs in their own folder (packs/reader_v5), so edition 4's packs, and liq_usd edition 3 that reads them, stay
untouched. Written for the liq_minute producer (workflow step 8).
EDITION 4 = edition 3 (d1f8139b0cbe85dd) read through A PACK: each coin-day's raw files are read ONCE into a pack (numpy, a few KB to MB)
that every producer and every run then loads in milliseconds (measured 4 Oct: an ETH trades day parses in 0.64 s, its binary loads in 0.002 s).
Same rules as edition 3; two changes the passes found: (1) an EMPTY file (20 bytes, no header: 17 USDC liquidation files of the test days,
the first liquidations_LTCUSDC_2026-09-17) is a file with no rows, never a stop (the hole tool's rule: an empty liquidations file is no
events); (2) the coin's trades are kept as what the liquidation producers read of them: the minute counts (a trade counted in its minute
when received by the minute's end) and THE LIVE SPANS: a trade stamped t and received a makes the coin alive at every moment tau with
max(t, a) <= tau <= t + 60 s; the union of those spans is exact, so alive(tau) = 'a trade stamped in [tau - 60 s, tau] was received by tau'.
THE PACK of (symbol, day): liquidation rows of both contracts (t, arr, side +1 sell -1 buy 0 other, usd, bad, dup, the file and line of
each row), has/empty per contract, the trades' minute counts and live spans, and the manifest (every source file, bytes, sha16) with
this module's sha16. A pack is rebuilt when a source's bytes or the module's sha16 differ from its manifest.
It never decides a value: the group producers do."""
import csv, datetime, gzip, hashlib, io, json, math, os
from decimal import Decimal
import numpy as np
import pandas as pd
import paths_v1 as PT
import prod_stamper_v1 as ST

STORE = PT.STORE
US = 1_000_000
MIN = 60 * US
THIS = os.path.abspath(__file__)


class ChecksumError(Exception):
    pass


def ymd(D):
    return '%s-%s-%s' % (D[:4], D[4:6], D[6:])


def shift(D, k):
    d = datetime.date(int(D[:4]), int(D[4:6]), int(D[6:])) + datetime.timedelta(days=k)
    return d.strftime('%Y%m%d')


def day_start_us(D):
    return int(datetime.datetime(int(D[:4]), int(D[4:6]), int(D[6:]), tzinfo=datetime.timezone.utc).timestamp()) * US


def _num(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


_SELF = []                                                                         # this module's sha16, hashed once per process


def _self_sha16():
    if not _SELF:
        _SELF.append(_sha16_file(THIS))
    return _SELF[0]


_LOADED = {}                                                                       # pack path -> ((size, mtime_ns), the loaded pack)
_DOLLARS = {}                                                                      # (pack path, (size, mtime_ns)) -> the exact dollars
_SPANS = {}                                                                        # ((day, pack path, key), ...) -> the merged spans
_USDC = {}                                                                         # (store, base, day) -> usdc_expected


def _key(p):
    st = os.stat(p)
    return (st.st_size, st.st_mtime_ns)


def _load(p):
    """the pack at p as edition 6's pack() makes it, loaded once per process while the file keeps its size and mtime"""
    k = _key(p); got = _LOADED.get(p)
    if got is not None and got[0] == k:
        return got[1], k
    z = np.load(p, allow_pickle=False)
    meta = json.loads(str(z['meta']))
    d = {k_[4:]: z[k_] for k_ in z.files if k_.startswith('liq_')}
    d.update(has_usdt=meta['has_usdt'], has_usdc=meta['has_usdc'], empty_usdt=meta['empty_usdt'], empty_usdc=meta['empty_usdc'],
             tr_has=meta['trades_has'], tr_counts=z['tr_counts'], live_s=z['tr_live_s'], live_e=z['tr_live_e'], meta=meta)
    for v in d.values():
        if isinstance(v, np.ndarray):
            v.flags.writeable = False                                              # shared by every reader of the process: read only
    _LOADED[p] = (k, d)
    return d, k


def _is_empty_gz(p):
    with gzip.open(p, 'rt') as f:
        return f.readline().strip() == ''


def build_pack(base, D, store=STORE, packs=PT.PACKS):
    """read the raw files of (base, D) once and write the pack; returns its path. base = the symbol less 'USDT' (BTC, 1000PEPE)."""
    man = []; cols = dict(t=[], arr=[], side=[], usd=[], bad=[], dup=[], q=[], line=[], px=[], am=[]); seen = set(); has = {}; empty = {}
    for qi, q in enumerate(('USDT', 'USDC')):
        p = '%s/liquidations_%s%s_%s.csv.gz' % (store, base, q, ymd(D)); has[q] = os.path.exists(p); empty[q] = False
        if not has[q]:
            continue
        man.append((os.path.basename(p), os.path.getsize(p), _sha16_file(p), os.stat(p).st_mtime_ns))
        if _is_empty_gz(p):
            empty[q] = True; continue
        df = pd.read_csv(p, dtype=str, keep_default_na=False)
        for ln, (sym, ts, lt, sd, px, am) in enumerate(zip(df['symbol'], df['timestamp'], df['local_timestamp'], df['side'], df['price'], df['amount']), start=2):
            t = _num(ts); a = _num(lt); pr = _num(px); qt = _num(am)
            s = 1 if sd == 'sell' else (-1 if sd == 'buy' else 0)
            bad = t is None or a is None or s == 0 or pr is None or qt is None or pr <= 0 or qt <= 0
            key = (sym, ts, sd, px, am)
            cols['dup'].append(key in seen); seen.add(key)
            cols['t'].append(int(t) if t is not None else -1); cols['arr'].append(int(a) if a is not None else -1)
            cols['side'].append(s); cols['usd'].append(float('nan') if bad else pr * qt); cols['bad'].append(bad)
            cols['q'].append(qi); cols['line'].append(ln); cols['px'].append(px); cols['am'].append(am)            # M:px_am
    dt = {'t': np.int64, 'arr': np.int64, 'side': np.int8, 'usd': np.float64, 'bad': bool, 'dup': bool, 'q': np.int8, 'line': np.int32, 'px': str, 'am': str}
    L = {k: np.array(v, dtype=dt[k]) for k, v in cols.items()}
    o = np.argsort(L['t'], kind='stable'); L = {k: v[o] for k, v in L.items()}
    # the trades: minute counts and the live spans
    tp = '%s/trades_%sUSDT_%s.csv.gz' % (store, base, ymd(D)); tr_has = os.path.exists(tp); counts = np.zeros(1440, np.int64)
    s0 = np.zeros(0, np.int64); e0 = np.zeros(0, np.int64); nrows = 0
    if tr_has:
        man.append((os.path.basename(tp), os.path.getsize(tp), _sha16_file(tp), os.stat(tp).st_mtime_ns))
        if not _is_empty_gz(tp):
            df = pd.read_csv(tp, usecols=['timestamp', 'local_timestamp'], dtype=np.int64)
            t = df['timestamp'].to_numpy(); a = df['local_timestamp'].to_numpy(); nrows = len(t)
            d0 = day_start_us(D); m = (t - d0) // MIN
            ok = (m >= 0) & (m < 1440) & (a <= d0 + (m + 1) * MIN)
            counts = np.bincount(m[ok], minlength=1440).astype(np.int64)[:1440]
            s = np.maximum(t, a); e = t + MIN
            keep = s <= e
            s, e = s[keep], e[keep]
            if len(s):
                o = np.argsort(s, kind='stable'); s, e = s[o], e[o]
                ce = np.maximum.accumulate(e)
                new = np.empty(len(s), bool); new[0] = True; new[1:] = s[1:] > ce[:-1]
                idx = np.flatnonzero(new)
                s0 = s[idx]; e0 = np.append(ce[idx[1:] - 1], ce[-1])
    out = os.path.join(packs, base); os.makedirs(out, exist_ok=True)
    path = os.path.join(out, '%s.npz' % D); tmp = path + '.tmp.npz'
    meta = dict(base=base, day=D, module=os.path.basename(THIS), module_sha16=_self_sha16(), manifest=man, has_usdt=has['USDT'], has_usdc=has['USDC'],
                empty_usdt=empty['USDT'], empty_usdc=empty['USDC'], trades_has=tr_has, trades_rows=nrows)
    np.savez(tmp, **{'liq_' + k: v for k, v in L.items()}, tr_counts=counts, tr_live_s=s0, tr_live_e=e0, meta=np.array(json.dumps(meta)))
    os.replace(tmp, path)
    return path


def pack_fresh(path, base, D, store=STORE):
    """True when the pack exists, was built by this module, and every source it names still has its bytes (and no file appeared)"""
    if not os.path.exists(path):
        return False
    got = _LOADED.get(path)
    meta = got[1]['meta'] if got is not None and got[0] == _key(path) else json.loads(str(np.load(path, allow_pickle=False)['meta']))
    if meta.get('module_sha16') != _self_sha16():
        return False
    names = {x[0]: (x[1], x[3]) for x in meta['manifest']}
    for st, q in (('liquidations', 'USDT'), ('liquidations', 'USDC'), ('trades', 'USDT')):
        p = '%s/%s_%s%s_%s.csv.gz' % (store, st, base, q, ymd(D)); n = os.path.basename(p)
        if os.path.exists(p) != (n in names) or (n in names and (os.path.getsize(p), os.stat(p).st_mtime_ns) != names[n]):
            return False
    return True


class LiqReader:
    THIN_START = 0.01                                                              # M:thin_start
    THIN_RECOVER = 0.20                                                            # M:thin_recover
    THIN_RUN = 5                                                                   # M:thin_run

    def __init__(self, coin, store=STORE, expected=None, symbol=None, packs=None):
        self.coin, self.store, self.expected = coin, store, expected or {}
        self.packs = packs or (os.path.join(PT.PACKS, 'reader_v7') if os.path.abspath(store) == os.path.abspath(STORE) else os.path.join(store, '_packs_v7'))
        self.symbol = symbol or coin + 'USDT'
        if not self.symbol.endswith('USDT'):
            raise ValueError('a USDT symbol is expected: %s' % self.symbol)
        self.base = self.symbol[:-4]
        self.sources = {}
        self._pk, self._usdc, self._thin, self._used, self._pkey = {}, {}, {}, set(), {}

    def path(self, stream, quote, D):
        return '%s/%s_%s%s_%s.csv.gz' % (self.store, stream, self.base, quote, ymd(D))

    def pack(self, D):
        if D in self._pk:
            return self._pk[D]
        p = os.path.join(self.packs, self.base, '%s.npz' % D)
        if not pack_fresh(p, self.base, D, self.store):
            build_pack(self.base, D, self.store, self.packs)
        d, k = _load(p)
        self._pk[D] = d; self._pkey[D] = (p, k)
        return d

    def use(self, D, stream):
        """the files of stream ('liquidations' or 'trades') of day D become sources, each checked against the expected list"""
        if (D, stream) in self._used:
            return
        for n, b, h, mt in self.pack(D)['meta']['manifest']:
            if n.startswith(stream + '_'):
                if n in self.expected and self.expected[n] != h:
                    raise ChecksumError('%s is %s, expected %s' % (n, h, self.expected[n]))
                self.sources[os.path.join(self.store, n)] = h                             # M:source_only_when_used
        self._used.add((D, stream))

    def liquidations(self, D):
        self.use(D, 'liquidations')
        return self.pack(D)

    def dollars(self, D):
        """each row's dollars, exact: Decimal(price) x Decimal(amount) from the file's strings; None for a bad row"""
        pk = self.pack(D); self.use(D, 'liquidations'); ck = self._pkey[D]
        if ck not in _DOLLARS:
            _DOLLARS[ck] = [None if b else Decimal(p) * Decimal(a) for p, a, b in zip(pk['px'], pk['am'], pk['bad'])]          # M:exact_dollars
        return list(_DOLLARS[ck])

    def usdc_expected(self, D):
        if D not in self._usdc:
            ck = (self.store, self.base, D)
            if ck not in _USDC:
                near = [shift(D, k) for k in (-3, -2, -1, 0, 1, 2, 3)]
                _USDC[ck] = any(os.path.exists(self.path('liquidations', 'USDC', d)) for d in near)
            self._usdc[D] = _USDC[ck]
        return self._usdc[D]

    def _spans(self, lo, hi):
        """the live spans of the days that can hold a trade making the coin alive in [lo, hi], merged"""
        D0 = datetime.datetime.fromtimestamp((lo - MIN) / US, datetime.timezone.utc).strftime('%Y%m%d')
        D1 = datetime.datetime.fromtimestamp(hi / US, datetime.timezone.utc).strftime('%Y%m%d')
        ss, ee = [], []; D = D0; ck = []
        while D <= D1:
            pk = self.pack(D); self.use(D, 'trades')
            ss.append(pk['live_s']); ee.append(pk['live_e']); ck.append((D,) + self._pkey[D]); D = shift(D, 1)
        ck = tuple(ck)
        if ck in _SPANS:
            return _SPANS[ck]
        s = np.concatenate(ss) if ss else np.zeros(0, np.int64); e = np.concatenate(ee) if ee else np.zeros(0, np.int64)
        if len(s) == 0:
            _SPANS[ck] = (s, e)
            return s, e
        o = np.argsort(s, kind='stable'); s, e = s[o], e[o]
        ce = np.maximum.accumulate(e)
        new = np.empty(len(s), bool); new[0] = True; new[1:] = s[1:] > ce[:-1]
        idx = np.flatnonzero(new)
        _SPANS[ck] = (s[idx], np.append(ce[idx[1:] - 1], ce[-1]))
        return _SPANS[ck]

    def alive(self, tau):
        """a trade of the coin stamped in [tau - 60 s, tau] was received by tau"""
        s, e = self._spans(tau, tau)
        i = np.searchsorted(s, tau, 'right') - 1
        return bool(i >= 0 and e[i] >= tau)

    def alive_all(self, lo, hi):
        """the coin was alive at every moment of [lo, hi]"""
        s, e = self._spans(lo, hi)
        i = np.searchsorted(s, lo, 'right') - 1
        return bool(i >= 0 and e[i] >= hi)

    def minute_counts(self, D):
        pk = self.pack(D); self.use(D, 'trades')
        return pk['tr_counts'] if pk['tr_has'] else None

    def thin(self, D, depth=1):
        """(state per minute of D, base_missing, end state): owner ruling 8, rule C, as edition 2"""
        key = (D, depth)
        if key in self._thin:
            return self._thin[key]
        on, good = False, 0
        if depth > 0:
            prev = self.thin(shift(D, -1), depth - 1)
            if prev[0] is not None:
                on, good = prev[2]                                                 # M:carry
        cnt = self.minute_counts(D); prevc = self.minute_counts(shift(D, -1))
        base = float(np.median(prevc)) if prevc is not None else 0.0
        if cnt is None or base <= 0:
            res = (None, True, (on, good))
        else:
            st = np.zeros(1440, bool)
            for i, x in enumerate(cnt / base):
                if x < self.THIN_START:
                    on, good = True, 0
                elif on:
                    good = good + 1 if x >= self.THIN_RECOVER else 0
                    if good >= self.THIN_RUN:
                        on, good = False, 0
                st[i] = on
            res = (st, False, (on, good))
        self._thin[key] = res
        return res
