#!/usr/bin/env python3
"""prod_reader_trades_v2.py (EDGE1, 18 Oct 2026; the owner 20:4x Berlin: 'yes to the fast readers'; EDGE1 17:49:00Z: FLOWX needs each
trade's id). PAPER F258. EDITION 2 = edition 1 (prod_reader_trades_v1.py, V1_SHA16 below) + (a) ONE FAST PATH for a clean file (every
line 8 fields of this exchange and symbol; both stamps digits above 0 and below 2^53; the id digits without a leading zero; side buy or sell;
price and amount plain decimals above 0): one streamed pass of pyarrow's C CSV reader with every field as text, exact integers by string
operations (never through a float) at edition 1's scales (pp, qp = the largest WRITTEN decimals of the column, trailing zeros counted,
as edition 1's _scale), units = px x am, dup = an id seen before in the file, line = the file line; any other file or any error falls
back to edition 1's path unchanged; and (b) ONE NEW ARRAY id (int64, the trade id; -1 when not a whole number), both paths. Every array of
edition 1 must be equal (tests/test_prod_reader_trades_v2.py; runner jobs on real coin-days). Packs go to packs/trades_v2; meta adds parse
(arrow or v1) and content_sha16 (every array, KEYS order).
EDIT 1 (21:5xZ, EDGE2 FASTREADERS F1, F4): the fallback runs after the except block (no live traceback holding the fast path's arrays);
a file edition 1 refuses by its float test (a value x 10^k more than 1e-6 from its integer: long exact decimals) goes edition 1's path
and is refused there too, so 'every array of edition 1 equal' holds as an outcome. No array of an accepted file changes.
EDITION 1's TEXT:
prod_reader_trades_v1.py (the JUDGE, 4 Oct 2026, the trades stream; owner ruling 3 Oct: one reader per stream). PAPER F258.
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
V1_SHA16 = '926b7ff5dfa16411'
KEYS = ('t', 'arr', 'side', 'px', 'units', 'bad', 'dup', 'line', 'id')
DTYPES = dict(t=np.int64, arr=np.int64, side=np.int8, px=np.int64, units=np.int64, bad=np.bool_, dup=np.bool_, line=np.int32, id=np.int64)
EXCHANGE = 'binance-futures'
HEADER = 'exchange,symbol,timestamp,local_timestamp,id,side,price,amount'
BLOCK = 64 << 20


class _Slow(Exception):
    pass


def content_sha16(cols):
    h = hashlib.sha256()
    for k in KEYS:
        a = np.ascontiguousarray(cols[k], DTYPES[k]); h.update(('%s|%s|%d|' % (k, a.dtype.str, len(a))).encode()); h.update(a)
    return h.hexdigest()[:16]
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


def _digits(col, lead_zero_ok=True):
    import pyarrow.compute as pc
    if col.null_count or not pc.all(pc.utf8_is_digit(col)).as_py():
        raise _Slow()
    if not lead_zero_ok:
        ln = pc.utf8_length(col).to_numpy(zero_copy_only=False)
        first0 = pc.starts_with(col, '0').to_numpy(zero_copy_only=False)
        if (first0 & (ln > 1)).any():
            raise _Slow()
    if (pc.utf8_length(col).to_numpy(zero_copy_only=False) > 18).any():
        raise _Slow()
    return pc.cast(col, 'int64').to_numpy(zero_copy_only=False)


def _dec(col):
    """plain decimals above 0 -> (N: the digits without the point, dec_raw: the written decimals); _Slow otherwise"""
    import pyarrow.compute as pc
    if col.null_count:
        raise _Slow()
    dots = pc.count_substring(col, '.').to_numpy(zero_copy_only=False)
    digits = pc.replace_substring(col, '.', '')
    if (dots > 1).any() or not pc.all(pc.utf8_is_digit(digits)).as_py():
        raise _Slow()
    n = pc.utf8_length(col).to_numpy(zero_copy_only=False).astype(np.int64)
    pos = pc.find_substring(col, '.').to_numpy(zero_copy_only=False).astype(np.int64)
    dec = np.where(pos >= 0, n - pos - 1, 0)
    if ((pos >= 0) & ((pos == 0) | (dec == 0))).any() or (pc.utf8_length(digits).to_numpy(zero_copy_only=False) > 16).any():
        raise _Slow()
    N = pc.cast(digits, 'int64').to_numpy(zero_copy_only=False)
    if (N <= 0).any():
        raise _Slow()
    return N, dec


def _read_fast(p, base):
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.csv as pcsv
    with gzip.open(p, 'rt', newline='') as fh:
        if fh.readline().rstrip('\r\n') != HEADER:
            raise _Slow()
    sym = base + 'USDT'
    ro = pcsv.ReadOptions(block_size=BLOCK, use_threads=True)
    po = pcsv.ParseOptions(ignore_empty_lines=False, newlines_in_values=False)
    names = HEADER.split(',')
    co = pcsv.ConvertOptions(column_types={c: pa.string() for c in names}, strings_can_be_null=False, quoted_strings_can_be_null=False)
    parts = []
    with pa.input_stream(p, compression='gzip') as f:
        rd = pcsv.open_csv(f, read_options=ro, parse_options=po, convert_options=co)
        if rd.schema.names != names:
            raise _Slow()
        for b in rd:
            if b.num_rows == 0:
                continue
            if not (pc.all(pc.equal(b.column(0), EXCHANGE)).as_py() and pc.all(pc.equal(b.column(1), sym)).as_py()):
                raise _Slow()
            t = _digits(b.column(2)); a = _digits(b.column(3))
            if (t <= 0).any() or (a <= 0).any() or (t >= 2 ** 53).any() or (a >= 2 ** 53).any():
                raise _Slow()
            ids = _digits(b.column(4), lead_zero_ok=False)
            sdc = b.column(5)
            buy = pc.equal(sdc, 'buy').to_numpy(zero_copy_only=False); sell = pc.equal(sdc, 'sell').to_numpy(zero_copy_only=False)
            if not (buy | sell).all():
                raise _Slow()
            parts.append((t, a, ids, np.where(buy, 1, -1).astype(np.int8), _dec(b.column(6)), _dec(b.column(7)),
                          pc.cast(b.column(6), pa.float64()).to_numpy(zero_copy_only=False), pc.cast(b.column(7), pa.float64()).to_numpy(zero_copy_only=False)))
    n = sum(len(x[0]) for x in parts)
    if n == 0:
        raise _Slow()
    pp = max(int(x[4][1].max()) for x in parts); qp = max(int(x[5][1].max()) for x in parts)
    t = np.concatenate([x[0] for x in parts]); a = np.concatenate([x[1] for x in parts]); ids = np.concatenate([x[2] for x in parts])
    sd = np.concatenate([x[3] for x in parts])
    px = np.concatenate([x[4][0] * (10 ** (pp - x[4][1])) for x in parts])
    am = np.concatenate([x[5][0] * (10 ** (qp - x[5][1])) for x in parts])
    fp = np.concatenate([x[6] for x in parts]) * (10 ** pp); fa = np.concatenate([x[7] for x in parts]) * (10 ** qp)
    if np.abs(fp - px).max() > 1e-6 or np.abs(fa - am).max() > 1e-6:
        raise _Slow()                                            # edit 1 (EDGE2 F4): edition 1's float test refuses this file; keep its outcome
    del fp, fa
    del parts
    if np.abs(px).max() > 2 ** 52 or np.abs(am).max() > 2 ** 52:
        raise _Slow()                                            # edition 1 refuses such a file with its own ValueError
    order = np.argsort(ids, kind='stable'); s = ids[order]
    dsorted = np.concatenate([np.zeros(1, bool), s[1:] == s[:-1]])
    dup = np.empty(n, bool); dup[order] = dsorted
    bad = np.zeros(n, bool)
    cols = dict(t=t, arr=a, side=sd, px=px, units=px * am, bad=bad, dup=dup, line=np.arange(2, n + 2, dtype=np.int32), id=ids)
    return cols, pp, qp, n


def _read_v1(p, base, meta):
    """edition 1's path, unchanged, plus the id array"""
    cols = {k: np.zeros(0, t) for k, t in (('t', np.int64), ('arr', np.int64), ('side', np.int8), ('px', np.int64), ('units', np.int64),
                                            ('bad', bool), ('dup', bool), ('line', np.int32))}
    cols['id'] = np.zeros(0, np.int64)
    if os.path.getsize(p) <= 20:
        return cols                                                                      # M:empty_file_no_rows
    df = pd.read_csv(p, usecols=['timestamp', 'local_timestamp', 'id', 'side', 'price', 'amount'],
                     dtype={'timestamp': 'Int64', 'local_timestamp': 'Int64', 'id': str, 'side': str, 'price': str, 'amount': str})
    pp, qp = _scale(df['price'].fillna('')), _scale(df['amount'].fillna(''))
    px, okp = _ints(df['price'], pp); am, oka = _ints(df['amount'], qp)
    sd = df['side'].map({'buy': 1, 'sell': -1}).fillna(0).astype(np.int8).to_numpy()   # M:side_taker
    t = df['timestamp'].fillna(-1).astype(np.int64).to_numpy(); a = df['local_timestamp'].fillna(-1).astype(np.int64).to_numpy()
    bad = (sd == 0) | ~okp | ~oka | (px <= 0) | (am <= 0) | (t < 0) | (a < 0)       # M:bad_row
    units = np.where(bad, 0, px * am)
    dup = df['id'].duplicated(keep='first').to_numpy() & df['id'].notna().to_numpy()
    idn = pd.to_numeric(df['id'], errors='coerce').to_numpy(np.float64)
    idok = np.isfinite(idn) & (np.floor(idn) == idn) & (np.abs(idn) < 2 ** 53)
    cols = dict(t=t, arr=a, side=sd, px=np.where(bad, 0, px), units=units, bad=bad, dup=dup,
                line=np.arange(2, len(df) + 2, dtype=np.int32), id=np.where(idok, idn, -1).astype(np.int64))
    meta.update(pp=pp, qp=qp, rows=int(len(df)))
    return cols


def build_pack(base, D, store=STORE, packs=None):
    packs = packs or os.path.join(PT.PACKS, 'trades_v2'); p = path_of(store, base, D)
    out = os.path.join(packs, base, '%s.npz' % D); os.makedirs(os.path.dirname(out), exist_ok=True)
    meta = dict(base=base, day=D, module=os.path.basename(THIS), module_sha16=MODULE_SHA16, has=os.path.exists(p), manifest=[])
    cols = {k: np.zeros(0, DTYPES[k]) for k in KEYS}
    meta.update(pp=0, qp=0, rows=0, parse='')
    if meta['has']:
        meta['manifest'] = [[os.path.basename(p), os.path.getsize(p), sha16_file(p)]]
        fast = None
        try:
            if os.path.getsize(p) <= 20:
                raise _Slow()
            fast = _read_fast(p, base)
        except MemoryError:
            raise
        except Exception:
            fast = None                # edit 1 (EDGE2 F1): leave the except block before edition 1 reads the file (no traceback holding arrays)
        if fast is not None:
            cols, pp, qp, n = fast; del fast
            meta.update(pp=pp, qp=qp, rows=int(n), parse='arrow')
        else:
            meta.update(pp=0, qp=0, rows=0, parse='v1')
            cols = _read_v1(p, base, meta)
    meta['content_sha16'] = content_sha16(cols)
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
        self.packs = packs or os.path.join(PT.PACKS, 'trades_v2')
        self.symbol = symbol or coin + 'USDT'
        if not self.symbol.endswith('USDT'):
            raise ValueError('a USDT symbol is expected: %s' % self.symbol)
        self.base = self.symbol[:-4]; self.sources = {}; self._pk = {}

    def pack(self, D):
        """the day's rows: {t, arr, side, px, units, bad, dup, line, id, meta}; the file becomes a source, checked against the expected list"""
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
