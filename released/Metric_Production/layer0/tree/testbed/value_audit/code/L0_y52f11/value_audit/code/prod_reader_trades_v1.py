#!/usr/bin/env python3
"""prod_reader_trades_v1.py (the JUDGE, 4 Oct 2026, the trades stream; owner ruling 3 Oct: one reader per stream). PAPER F258.
THE TRADES READER: every trade row of a coin's USDT perpetual for a day, read ONCE from the raw Tardis file into a pack (packs/trades_v1)
that every producer and every run then loads in milliseconds. What a row is (SOURCE_SPEC_trades_V1.md): one trade of Binance's 'trade'
channel (Q-N2); off-book trades (insurance fund, ADL, NA) are not in the file (Q-N3); side = the taker side, buy or sell (Q-T3, Q-N2);
timestamp = the trade time T (Q-N2), local_timestamp = the arrival (Q-T3).
Each row's dollars are EXACT: price and amount are written as decimals; the pack keeps price x 10^pp and the row's dollars as an integer
count of 10^-(pp + qp) dollars (pp, qp = the file's largest number of decimals), so a sum and the 25,000 dollar test are exact.
A row is bad when its side is not buy or sell, its price or amount is missing, not finite, or 0 or below, or a stamp is missing.
THE PACK of (symbol, day): t, arr (microseconds), side (+1 buy, -1 sell, 0 bad), px (price units), units (the row's dollars in units),
bad, dup (an id seen before in the file), line (the file's line), and the manifest (file, bytes, sha16) with this module's sha16. A pack is
rebuilt when the source's bytes or the module's sha16 differ from its manifest. Whether a coin's feed is alive or thin at a moment is the
liquidation reader's proven rule on the same trades files (prod_reader_liquidations_v6.py: alive, thin); this reader does not decide it.
It never decides a value: the group producers do."""
import gzip, hashlib, json, os
import numpy as np
import pandas as pd
import paths_v1 as PT

STORE = PT.STORE; US = 1_000_000; MIN = 60 * US
THIS = os.path.abspath(__file__)


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


MODULE_SHA16 = sha16_file(THIS)


class ChecksumError(Exception):
    pass


def ymd(D):
    return '%s-%s-%s' % (D[:4], D[4:6], D[6:])


def path_of(store, base, D):
    return '%s/trades_%sUSDT_%s.csv.gz' % (store, base, ymd(D))


def _scale(s):
    """the largest number of decimals among the strings of a column"""
    d = s.str.len() - s.str.find('.') - 1
    return int(d.where(s.str.find('.') >= 0, 0).max()) if len(s) else 0


def _ints(s, k):
    """the decimal strings as exact integers x 10^k; refuses a value it cannot hold exactly"""
    x = pd.to_numeric(s, errors='coerce').to_numpy(np.float64) * (10 ** k)
    r = np.rint(x)
    ok = np.isfinite(x)
    if ok.any() and (np.abs(x[ok] - r[ok]).max() > 1e-6 or np.abs(r[ok]).max() > 2 ** 52):          # M:exact_units
        raise ValueError('a decimal that is not exact at 10^%d' % k)
    return np.where(ok, r, -1).astype(np.int64), ok


def build_pack(base, D, store=STORE, packs=None):
    packs = packs or os.path.join(PT.PACKS, 'trades_v1'); p = path_of(store, base, D)
    out = os.path.join(packs, base, '%s.npz' % D); os.makedirs(os.path.dirname(out), exist_ok=True)
    meta = dict(base=base, day=D, module=os.path.basename(THIS), module_sha16=MODULE_SHA16, has=os.path.exists(p), manifest=[])
    cols = {k: np.zeros(0, t) for k, t in (('t', np.int64), ('arr', np.int64), ('side', np.int8), ('px', np.int64), ('units', np.int64),
                                            ('bad', bool), ('dup', bool), ('line', np.int32))}
    meta.update(pp=0, qp=0, rows=0)
    if meta['has']:
        meta['manifest'] = [[os.path.basename(p), os.path.getsize(p), sha16_file(p)]]
        if os.path.getsize(p) <= 20:
            pass                                                                     # M:empty_file_no_rows
        else:
            df = pd.read_csv(p, usecols=['timestamp', 'local_timestamp', 'id', 'side', 'price', 'amount'],
                             dtype={'timestamp': 'Int64', 'local_timestamp': 'Int64', 'id': str, 'side': str, 'price': str, 'amount': str})
            pp, qp = _scale(df['price'].fillna('')), _scale(df['amount'].fillna(''))
            px, okp = _ints(df['price'], pp); am, oka = _ints(df['amount'], qp)
            sd = df['side'].map({'buy': 1, 'sell': -1}).fillna(0).astype(np.int8).to_numpy()   # M:side_taker
            t = df['timestamp'].fillna(-1).astype(np.int64).to_numpy(); a = df['local_timestamp'].fillna(-1).astype(np.int64).to_numpy()
            bad = (sd == 0) | ~okp | ~oka | (px <= 0) | (am <= 0) | (t < 0) | (a < 0)       # M:bad_row
            units = np.where(bad, 0, px * am)
            dup = df['id'].duplicated(keep='first').to_numpy() & df['id'].notna().to_numpy()
            cols = dict(t=t, arr=a, side=sd, px=np.where(bad, 0, px), units=units, bad=bad, dup=dup,
                        line=np.arange(2, len(df) + 2, dtype=np.int32))
            meta.update(pp=pp, qp=qp, rows=int(len(df)))
    tmp = out + '.tmp.npz'
    np.savez_compressed(tmp, **cols, meta=np.array(json.dumps(meta)))
    os.replace(tmp, out)
    return out


def pack_fresh(out, base, D, store=STORE):
    if not os.path.exists(out):
        return False
    try:
        meta = json.loads(str(np.load(out, allow_pickle=False)['meta']))
    except Exception:
        return False
    p = path_of(store, base, D)
    if meta.get('module_sha16') != MODULE_SHA16 or meta.get('has') != os.path.exists(p):
        return False
    return not meta['has'] or meta['manifest'][0][1] == os.path.getsize(p)


class TradesReader:
    def __init__(self, coin, store=STORE, expected=None, symbol=None, packs=None):
        self.coin, self.store, self.expected = coin, store, expected or {}
        self.packs = packs or os.path.join(PT.PACKS, 'trades_v1')
        self.symbol = symbol or coin + 'USDT'
        if not self.symbol.endswith('USDT'):
            raise ValueError('a USDT symbol is expected: %s' % self.symbol)
        self.base = self.symbol[:-4]; self.sources = {}; self._pk = {}

    def pack(self, D):
        """the day's rows: {t, arr, side, px, units, bad, dup, line, meta}; the file becomes a source, checked against the expected list"""
        if D in self._pk:
            return self._pk[D]
        out = os.path.join(self.packs, self.base, '%s.npz' % D)
        if not pack_fresh(out, self.base, D, self.store):
            build_pack(self.base, D, self.store, self.packs)
        z = np.load(out, allow_pickle=False); meta = json.loads(str(z['meta']))
        d = {k: z[k] for k in z.files if k != 'meta'}; d['meta'] = meta
        for n, b, h in meta['manifest']:
            if n in self.expected and self.expected[n] != h:
                raise ChecksumError('%s is %s, expected %s' % (n, h, self.expected[n]))      # M:checksum
            self.sources[os.path.join(self.store, n)] = h
        self._pk[D] = d
        return d

    def has(self, D):
        return self.pack(D)['meta']['has']

    def scale(self, D):
        """10^(pp + qp): the units of a dollar in the day's pack"""
        m = self.pack(D)['meta']
        return 10 ** (m['pp'] + m['qp'])


if __name__ == '__main__':
    import sys, time
    t0 = time.time(); r = TradesReader(sys.argv[1]); d = r.pack(sys.argv[2])
    print(sys.argv[1], sys.argv[2], 'rows', d['meta']['rows'], 'pp', d['meta']['pp'], 'qp', d['meta']['qp'], 'bad', int(d['bad'].sum()),
          'dup', int(d['dup'].sum()), '%.1f s' % (time.time() - t0))
