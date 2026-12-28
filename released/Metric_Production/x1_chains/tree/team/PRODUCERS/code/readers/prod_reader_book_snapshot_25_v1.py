#!/usr/bin/env python3
"""prod_reader_book_snapshot_25_v1.py (the JUDGE, 4 Oct 2026; owner ruling 3 Oct: one reader per stream). PAPER F258.
THE BOOK READER: every row of a coin's USDT perpetual book_snapshot_25 file for a day, read ONCE from the raw Tardis file into a pack
(packs/book_snapshot_25_v1) that every producer and every run then loads. What a row is (SOURCE_SPEC_book_snapshot_25_V1.md): the top 25
levels of each side of the book as Tardis rebuilt it from Binance's depth stream, written each time one of those levels changed (Q-B1,
Q-C1); timestamp = the exchange event time E of the last depth update applied (Q-N7, Q-C2); local_timestamp = the arrival of the message
that made the row (Q-B2, Q-C2); asks rise from the best ask, bids fall from the best bid, a level is empty when its side has fewer levels
(Q-B3); a level's price and amount are a price and the absolute quantity resting at it (Q-X3).
EXACT: every level of every row is kept as integers: price x 10^pp, amount x 10^qp (pp, qp = the smallest scales at which every price and
every amount of the file is a whole number; a value not whole at any scale up to 12 is refused); an empty level is 0. A level's dollars
are px x qty / 10^(pp + qp), exact in int64 while px x qty stays below 9.2 x 10^18 (the meta keeps the largest px and qty).
A ROW IS BAD (kept and marked, never dropped; why = the sum of its reasons): 1 a stamp missing or not a whole number; 2 a level with a
price and no amount, or an amount and no price; 4 a price or an amount 0 or below; 8 a filled level after an empty one on its side;
16 asks not rising or bids not falling from level to level; 32 crossed (best bid at or above the best ask: Q-B4 says the rebuild removes
such levels); 64 the exchange or the symbol is not the file's; 128 a value that is not a number (text, inf).
REPEATED: same = the 100 level values are the row before's; dup = same and the same exchange timestamp (one moment written twice).
THE PACK of (symbol, day): per row t, arr (microseconds), bad, why, dup, same, line (the file's line), nb, na (filled bid and ask
levels); the levels in blocks of BLOCK rows (bid_px, bid_qty, ask_px, ask_qty: rows x 25); the meta: the manifest (file, bytes, sha16,
mtime_ns), this module's sha16, pp, qp, rows, state (ROWS, EMPTY, NO_FILE) and the sha16 of every array, checked when the array is
loaded (ChecksumError). A pack is rebuilt when the source's bytes or mtime or the module's sha16 differ from its manifest; the old pack
is moved aside, never written over. A missing file or a .part file is NO_FILE; a file with only its header (or an empty gzip) is an
empty pack, not a missing one.
in_force(D, taus): the row that stands for the book at each moment (OPEN B1, applied: the last row of the file stamped at or before the
moment and received by it; rule='stamped' gives the other option). silences(D): the exchange-time gaps between rows longer than
NORMAL_GAP_S (from the facts), with the day's edges, as (from, to) in microseconds. It never decides a value: the producers do."""
import calendar, gzip, hashlib, io, json, os, zipfile, zlib
import numpy as np
import pandas as pd
import paths_v1 as PT

STORE = PT.STORE; US = 1_000_000; DAY = 86400 * US; DEPTH = 25
THIS = os.path.abspath(__file__)
BLOCK = 65536                      # rows parsed at a time = rows per level block of a pack
MAXK = 12                          # the largest decimal scale tried
ZLEVEL = 1                         # deflate level of a pack's members
NORMAL_GAP_S = 15                  # from the facts: SOURCE_SPEC_book_snapshot_25_V1.md F5 and OPEN B2
EXCHANGE = 'binance-futures'
KINDS = ('bid_px', 'bid_qty', 'ask_px', 'ask_qty')
COL = {'bid_px': 'bids[%d].price', 'bid_qty': 'bids[%d].amount', 'ask_px': 'asks[%d].price', 'ask_qty': 'asks[%d].amount'}
LEVEL_COLS = {k: [COL[k] % i for i in range(DEPTH)] for k in KINDS}
HEADER = ['exchange', 'symbol', 'timestamp', 'local_timestamp'] + [c % i for i in range(DEPTH) for c in
                                                                  ('asks[%d].price', 'asks[%d].amount', 'bids[%d].price', 'bids[%d].amount')]
WHY = {1: 'stamp', 2: 'half_level', 4: 'zero_or_below', 8: 'gap_in_side', 16: 'not_in_order', 32: 'crossed', 64: 'not_the_file',
       128: 'not_a_number'}
ROW_ARRAYS = ('t', 'arr', 'bad', 'why', 'dup', 'same', 'line', 'nb', 'na')
ZDATE = (1980, 1, 1, 0, 0, 0)


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


MODULE_SHA16 = sha16_file(THIS)


class Refused(ValueError):
    """a file the reader will not read: not a book_snapshot_25 file, or a decimal it cannot hold exactly"""


class ChecksumError(Exception):
    pass


def ymd(D):
    return '%s-%s-%s' % (D[:4], D[4:6], D[6:])


def d0_us(D):
    return calendar.timegm((int(D[:4]), int(D[4:6]), int(D[6:]), 0, 0, 0)) * US


def path_of(store, base, D):
    return '%s/book_snapshot_25_%sUSDT_%s.csv.gz' % (store, base, ymd(D))


def _exact(x, k):
    """True when every finite value of x is a whole number of 10^-k that 53 bits hold"""
    v = x[np.isfinite(x)]
    if v.size == 0:
        return True
    y = v * (10.0 ** k); r = np.rint(y)
    return bool(np.all(np.abs(y - r) <= 1e-9 + np.abs(r) * 2.0 ** -50) and np.abs(r).max() <= 2.0 ** 53)


def _scale_of(x, k0):
    """the smallest scale k >= k0 at which x is exact; refuses when there is none up to MAXK"""
    for k in range(k0, MAXK + 1):
        if _exact(x, k):
            return k
    raise Refused('a decimal that is not exact at any scale up to 10^-%d' % MAXK)      # M:exact_units


def _npy(a):
    b = io.BytesIO(); np.lib.format.write_array(b, np.ascontiguousarray(a), allow_pickle=False)
    return b.getvalue()


def _put(zf, name, data, content):
    zi = zipfile.ZipInfo(name, date_time=ZDATE); zi.compress_type = zipfile.ZIP_DEFLATED
    zf.writestr(zi, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=ZLEVEL)
    content[name] = hashlib.sha256(data).hexdigest()[:16]


def _small(a):
    """int32 when every value fits, else int64 (the reader gives int64 back)"""
    if a.size and (a.min() < -2 ** 31 or a.max() >= 2 ** 31):
        return a.astype(np.int64)
    return a.astype(np.int32)


def _chunks(p, slow):
    """the file's rows, BLOCK at a time: (frame, {kind: (values float64, present bool)}); slow reads every field as text first"""
    hdr = pd.read_csv(p, nrows=0).columns.tolist()
    if sorted(hdr) != sorted(HEADER):
        raise Refused('not a book_snapshot_25 file: %s' % os.path.basename(p))
    num = HEADER[2:]
    dt = {c: str for c in HEADER} if slow else dict({c: np.float64 for c in num}, exchange=str, symbol=str)
    for df in pd.read_csv(p, dtype=dt, chunksize=BLOCK, keep_default_na=False, na_values=[''], engine='c'):
        cols = {}
        for c in num:
            if slow:
                raw = df[c]; v = pd.to_numeric(raw, errors='coerce').to_numpy(np.float64); pres = raw.notna().to_numpy()
            else:
                v = df[c].to_numpy(np.float64); pres = ~np.isnan(v)
            cols[c] = (v, pres)
        yield df, cols


def _side(cols, side):
    """(px values, qty values, px present, qty present) of one side as (rows, 25) arrays"""
    P = np.stack([cols[COL[side + '_px'] % i][0] for i in range(DEPTH)], 1); Q = np.stack([cols[COL[side + '_qty'] % i][0] for i in range(DEPTH)], 1)
    PP = np.stack([cols[COL[side + '_px'] % i][1] for i in range(DEPTH)], 1); QP = np.stack([cols[COL[side + '_qty'] % i][1] for i in range(DEPTH)], 1)
    return P, Q, PP, QP


def _parse(p, symbol, slow, pp, qp, content, zf):
    """one pass over the file: the per-row arrays, the level blocks written into zf; returns (rows dict, pp, qp, extra) or a bigger
    (pp, qp) to start again with when a block needs more decimals than the scale so far"""
    acc = {k: [] for k in ROW_ARRAYS}; prev = None; n0 = 0; mx = dict(px=0, qty=0); b = 0
    for df, cols in _chunks(p, slow):
        n = len(df)
        if n == 0:
            continue                                                                            # M:header_only
        t, tp_ = cols['timestamp']; a, ap_ = cols['local_timestamp']
        st = tp_ & ap_ & np.isfinite(t) & np.isfinite(a) & (t == np.rint(t)) & (a == np.rint(a)) & (t >= 0) & (a >= 0) & (t < 2.0 ** 53) & (a < 2.0 ** 53)
        why = np.where(st, 0, 1).astype(np.uint8)                                              # M:bad_stamp
        nm = (df['exchange'].to_numpy() != EXCHANGE) | (df['symbol'].to_numpy() != symbol)
        why |= np.where(nm, 64, 0).astype(np.uint8)                                            # M:bad_name
        S = {s: _side(cols, s) for s in ('bid', 'ask')}
        allp = np.concatenate([S['bid'][0], S['ask'][0]], 1); allq = np.concatenate([S['bid'][1], S['ask'][1]], 1)
        if not _exact(allp, pp) or not _exact(allq, qp):
            return None, max(pp, _scale_of(allp, pp)), max(qp, _scale_of(allq, qp)), None   # M:exact_units
        nb_na = {}
        for s in ('bid', 'ask'):
            P, Q, PP, QP = S[s]; okP = PP & np.isfinite(P); okQ = QP & np.isfinite(Q)
            why |= np.where((PP != QP).any(1), 2, 0).astype(np.uint8)                            # M:half_level
            why |= np.where(((okP & (P <= 0)) | (okQ & (Q <= 0))).any(1), 4, 0).astype(np.uint8)  # M:zero_or_below
            fill = PP | QP
            why |= np.where((fill[:, 1:] & ~fill[:, :-1]).any(1), 8, 0).astype(np.uint8)         # M:gap_in_side
            both = okP[:, 1:] & okP[:, :-1]
            wrong = both & ~((P[:, 1:] > P[:, :-1]) if s == 'ask' else (P[:, 1:] < P[:, :-1]))
            why |= np.where(wrong.any(1), 16, 0).astype(np.uint8)                                # M:not_in_order
            why |= np.where(((PP & ~np.isfinite(P)) | (QP & ~np.isfinite(Q))).any(1), 128, 0).astype(np.uint8)  # M:not_a_number
            nb_na[s] = np.cumprod(fill, 1).sum(1).astype(np.int8)
            for kind, X, ok, k in ((s + '_px', P, okP, pp), (s + '_qty', Q, okQ, qp)):
                I = np.where(ok, np.rint(X * (10.0 ** k)), 0).astype(np.int64)
                mx['px' if kind.endswith('px') else 'qty'] = max(mx['px' if kind.endswith('px') else 'qty'], int(I.max()) if I.size else 0)
                _put(zf, '%s_%05d.npy' % (kind, b), _npy(_small(I)), content)
        bP, aP = S['bid'][0][:, 0], S['ask'][0][:, 0]
        cr = np.isfinite(bP) & np.isfinite(aP) & (bP >= aP)
        why |= np.where(cr, 32, 0).astype(np.uint8)                                              # M:crossed
        F = np.concatenate([S['bid'][0], S['bid'][1], S['ask'][0], S['ask'][1]], 1)
        Fp = np.vstack([prev[0][None, :] if prev is not None else np.full((1, F.shape[1]), np.inf), F[:-1]])
        same = ((F == Fp) | (np.isnan(F) & np.isnan(Fp))).all(1)                                # M:same
        tt = np.where(st, t, -1).astype(np.int64); aa = np.where(st, a, -1).astype(np.int64)
        tprev = np.concatenate([[prev[1] if prev is not None else -2], tt[:-1]])
        dup = same & st & (tt == tprev)                                                         # M:dup
        for k, v in (('t', tt), ('arr', aa), ('bad', why > 0), ('why', why), ('dup', dup), ('same', same),
                     ('line', np.arange(n0 + 2, n0 + n + 2, dtype=np.int32)), ('nb', nb_na['bid']), ('na', nb_na['ask'])):
            acc[k].append(v)
        prev = (F[-1].copy(), int(tt[-1])); n0 += n; b += 1
    rows = {k: (np.concatenate(v) if v else np.zeros(0)) for k, v in acc.items()}
    return rows, pp, qp, dict(blocks=b, max_px=mx['px'], max_qty=mx['qty'])


def _typed_empty():
    return {k: np.zeros(0, t) for k, t in (('t', np.int64), ('arr', np.int64), ('bad', bool), ('why', np.uint8), ('dup', bool),
                                            ('same', bool), ('line', np.int32), ('nb', np.int8), ('na', np.int8))}


def _read_meta(out):
    try:
        with zipfile.ZipFile(out) as zf:
            return json.loads(zf.read('meta.json').decode())
    except Exception:
        return None


def _aside(out):
    """a stale or unreadable pack is moved aside to <pack>.old<k>: never written over, never removed"""
    k = 1
    while os.path.exists('%s.old%d' % (out, k)):
        k += 1
    os.rename(out, '%s.old%d' % (out, k))


def build_pack(base, D, store=STORE, packs=None):
    packs = packs or os.path.join(PT.PACKS, 'book_snapshot_25_v1'); p = path_of(store, base, D); symbol = base + 'USDT'
    out = os.path.join(packs, base, '%s.npz' % D); os.makedirs(os.path.dirname(out), exist_ok=True)
    has = os.path.exists(p)
    meta = dict(base=base, symbol=symbol, day=D, module=os.path.basename(THIS), module_sha16=MODULE_SHA16, block_rows=BLOCK,
                why_names={str(k): v for k, v in WHY.items()}, part=os.path.exists(p + '.part'), manifest=[], pp=0, qp=0, rows=0,
                blocks=0, max_px=0, max_qty=0, state='ROWS' if has else 'NO_FILE')                    # M:no_file (a .part is not the file)
    rows = _typed_empty(); buf = io.BytesIO(); zf = zipfile.ZipFile(buf, 'w'); content = {}
    if has:
        st = os.stat(p); meta['manifest'] = [[os.path.basename(p), st.st_size, sha16_file(p), st.st_mtime_ns]]
        with gzip.open(p, 'rb') as g:
            blank = len(g.read(1)) == 0
        if blank:
            meta['state'] = 'EMPTY'                                                                       # M:empty_file_no_rows
        else:
            pp = qp = 0; slow = False
            while True:
                buf = io.BytesIO(); zf = zipfile.ZipFile(buf, 'w'); content = {}
                try:
                    r, pp2, qp2, extra = _parse(p, symbol, slow, pp, qp, content, zf)
                except Refused:
                    raise
                except ValueError:
                    if slow:
                        raise
                    slow = True; zf.close(); continue                                                    # M:text_in_a_number
                if r is None:
                    pp, qp = pp2, qp2; zf.close(); continue                                               # M:exact_units
                break
            meta.update(pp=pp, qp=qp, slow=slow, **extra)
            if len(r['t']):
                rows = r
            meta.update(rows=int(len(rows['t'])), state='ROWS' if len(rows['t']) else 'EMPTY')            # M:header_only
    for k in ROW_ARRAYS:
        _put(zf, k + '.npy', _npy(rows[k]), content)
    meta['content'] = content
    zi = zipfile.ZipInfo('meta.json', date_time=ZDATE)
    zf.writestr(zi, json.dumps(meta, sort_keys=True).encode(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=ZLEVEL)
    zf.close(); data = buf.getvalue()
    if os.path.exists(out):
        _aside(out)
    with open(out, 'xb') as f:
        f.write(data)
    return out


def pack_fresh(out, base, D, store=STORE):
    if not os.path.exists(out):
        return False
    meta = _read_meta(out)
    if meta is None or meta.get('module_sha16') != MODULE_SHA16:
        return False
    p = path_of(store, base, D); has = os.path.exists(p)
    if (meta.get('state') != 'NO_FILE') != has:
        return False
    if not has:
        return meta.get('part') == os.path.exists(p + '.part')
    st = os.stat(p); m = meta['manifest'][0]
    return m[1] == st.st_size and m[3] == st.st_mtime_ns                                                 # M:changed_source


def _member(zf, name, meta):
    """one array of a pack, checked against the sha16 its meta holds"""
    try:
        b = zf.read(name)
    except (zipfile.BadZipFile, zlib.error, KeyError, OSError, EOFError) as e:
        raise ChecksumError('%s: %s cannot be read (%s)' % (zf.filename, name, e))                     # M:checksum
    if hashlib.sha256(b).hexdigest()[:16] != meta['content'].get(name):
        raise ChecksumError('%s: %s differs from its manifest' % (zf.filename, name))                   # M:checksum
    return np.lib.format.read_array(io.BytesIO(b), allow_pickle=False)


class BookReader:
    def __init__(self, coin, store=STORE, expected=None, symbol=None, packs=None):
        self.coin, self.store, self.expected = coin, store, expected or {}
        self.packs = packs or os.path.join(PT.PACKS, 'book_snapshot_25_v1')
        self.symbol = symbol or coin + 'USDT'
        if not self.symbol.endswith('USDT'):
            raise ValueError('a USDT symbol is expected: %s' % self.symbol)
        self.base = self.symbol[:-4]; self.sources = {}; self._pk = {}

    def _out(self, D):
        return os.path.join(self.packs, self.base, '%s.npz' % D)

    def pack(self, D):
        """the day's rows: {t, arr, bad, why, dup, same, line, nb, na, meta}; the levels stay in the pack until levels() or blocks()"""
        if D in self._pk:
            return self._pk[D]
        out = self._out(D)
        if not pack_fresh(out, self.base, D, self.store):
            build_pack(self.base, D, self.store, self.packs)
        meta = _read_meta(out)
        if meta is None:
            raise ChecksumError('%s: its meta cannot be read' % out)
        with zipfile.ZipFile(out) as zf:
            d = {k: _member(zf, k + '.npy', meta) for k in ROW_ARRAYS}
        d['meta'] = meta
        for n, b, h, m in meta['manifest']:
            if n in self.expected and self.expected[n] != h:
                raise ChecksumError('%s is %s, expected %s' % (n, h, self.expected[n]))                  # M:checksum
            self.sources[os.path.join(self.store, n)] = h
        self._pk[D] = d
        return d

    def state(self, D):
        """ROWS, EMPTY (a file with no rows) or NO_FILE (no file, or only a .part)"""
        return self.pack(D)['meta']['state']

    def has(self, D):
        return self.state(D) != 'NO_FILE'

    def scale(self, D):
        """(10^pp, 10^qp): the units of a price and of an amount in the day's pack"""
        m = self.pack(D)['meta']
        return 10 ** m['pp'], 10 ** m['qp']

    def levels(self, D, rows=None, lo=0, hi=None, kinds=KINDS):
        """{kind: (k, 25) int64} for the given row numbers (or rows lo to hi); an empty level is 0"""
        pk = self.pack(D); n = pk['meta']['rows']; B = pk['meta']['block_rows']
        rows = np.arange(lo, n if hi is None else min(hi, n), dtype=np.int64) if rows is None else np.asarray(rows, dtype=np.int64)
        if rows.size and (rows.min() < 0 or rows.max() >= n):
            raise IndexError('rows outside 0 to %d' % (n - 1))
        out = {k: np.zeros((rows.size, DEPTH), np.int64) for k in kinds}; blk = rows // B
        with zipfile.ZipFile(self._out(D)) as zf:
            for b in np.unique(blk):
                sel = np.nonzero(blk == b)[0]; r = rows[sel] - b * B
                for k in kinds:
                    out[k][sel] = _member(zf, '%s_%05d.npy' % (k, b), pk['meta'])[r]
        return out

    def blocks(self, D, kinds=KINDS):
        """(lo, hi, {kind: (hi - lo, 25) int64}) block by block, so a whole day never has to sit in memory"""
        pk = self.pack(D); n = pk['meta']['rows']; B = pk['meta']['block_rows']
        with zipfile.ZipFile(self._out(D)) as zf:
            for b in range(pk['meta']['blocks']):
                yield b * B, min(n, (b + 1) * B), {k: _member(zf, '%s_%05d.npy' % (k, b), pk['meta']).astype(np.int64) for k in kinds}

    def in_force(self, D, taus, rule='stamped_and_received'):
        """for each moment tau (microseconds) the row that stands for the book then, -1 when no row of the day does (OPEN B1);
        applied: the last row of the file stamped at or before tau AND received by tau; rule='stamped': stamped at or before tau"""
        pk = self.pack(D); t, a = pk['t'], pk['arr']; ok = (t >= 0) & (a >= 0)
        key = np.maximum(t, a) if rule == 'stamped_and_received' else t
        if rule not in ('stamped_and_received', 'stamped'):
            raise ValueError(rule)
        key = np.where(ok, key, np.iinfo(np.int64).max)                                                    # M:in_force
        order = np.argsort(key, kind='stable'); ks = key[order]; pm = np.maximum.accumulate(order) if order.size else order
        j = np.searchsorted(ks, np.asarray(taus, dtype=np.int64), side='right') - 1
        return np.where(j >= 0, pm[np.maximum(j, 0)] if pm.size else -1, -1).astype(np.int64)

    def silences(self, D, gap_s=None):
        """the exchange-time gaps longer than gap_s (default NORMAL_GAP_S) between the day's rows and at its two edges, as
        [(from, to)] in microseconds; None when there is no file"""
        pk = self.pack(D)
        if pk['meta']['state'] == 'NO_FILE':
            return None
        g = NORMAL_GAP_S if gap_s is None else gap_s; d0 = d0_us(D); t = pk['t'][pk['t'] >= 0]
        e = np.clip(np.concatenate([[d0], np.sort(t), [d0 + DAY]]), d0, d0 + DAY)
        i = np.nonzero(np.diff(e) > g * US)[0]                                                              # M:silence
        return [(int(e[k]), int(e[k + 1])) for k in i]


if __name__ == '__main__':
    import sys, time
    t0 = time.time(); r = BookReader(sys.argv[1]); d = r.pack(sys.argv[2]); m = d['meta']
    print(sys.argv[1], sys.argv[2], m['state'], 'rows', m['rows'], 'pp', m['pp'], 'qp', m['qp'], 'bad', int(d['bad'].sum()),
          'dup', int(d['dup'].sum()), 'same', int(d['same'].sum()), 'silences', len(r.silences(sys.argv[2]) or []), '%.1f s' % (time.time() - t0))
