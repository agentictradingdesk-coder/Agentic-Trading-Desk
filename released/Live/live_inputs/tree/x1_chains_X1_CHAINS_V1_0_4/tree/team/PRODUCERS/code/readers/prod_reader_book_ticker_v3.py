#!/usr/bin/env python3
"""prod_reader_book_ticker_v3.py (EDGE1, 18 Oct 2026; the owner 20:4x Berlin: 'yes to the fast readers'). PAPER F258.
EDIT 4 (EDGE1, 20 Oct 2026; LAB1 16:50:46Z: the CPU is the limit; J32058: the line count inflated every file a second time, ETH 0415
4.7 s): the fast path inflates the file ONCE: arrow reads the bytes from _CountGz (edition 2's gzip reader) which counts their newlines
as they pass (edition 2's _count_rows rule, on the same bytes arrow parses); the chunks are held until the count is known, then the
arrays are made at the count and filled by edition 2's own _fill, as before. The same arrays, meta and errors; the line count check
(rows read = lines counted) stays. Its cost: a day's judged chunks and its arrays are both alive while they are filled (about 1.6 GB
more for ETH's 32 M rows, for a few seconds; edition 2 had made the arrays first for the 3 GB VM of its time). Tests
test_prod_reader_book_ticker_v3_e4_v1 (edit 4 against edit 3: packs, errors, line counts).
EDIT 3 (EDGE1, 20 Oct 2026, kanban N10 S3, measure first: J29201, J29332): _judge works out each value column's decimals and exact
integers ONCE PER DISTINCT VALUE (pandas factorize) and maps them back to the rows, in place of once per row: both are a function of
the value alone (and of the chunk's scale), so every array, pp, qp and error is the same (tests/test_prod_reader_book_ticker_v3_e3_v1.py:
edit 3's _judge = edit 2's on random and edge batches; J29332 on real coin-days: DOGE 7.0 to 5.7 s, the same content_sha16).
EDITION 3 = edition 2 (prod_reader_book_ticker_v2.py, its sha16 in V2_SHA16 below) + ONE FAST PATH, nothing else: a file whose every
line edition 2's own fast path would take (no empty or non-numeric field, this exchange and symbol) is parsed by pyarrow's C CSV reader
(threads) in place of pandas, and every batch then goes through EDITION 2'S OWN _judge and _fill (the same float64 stamps and values,
pyarrow and pandas' round_trip both giving the nearest double; the same decimals, integers, rules, scales and line count check). ANY other
file, or any error on the way, falls back to edition 2's own path, unchanged (the pandas reader, then the csv module), so every rule of
a row and every error stays edition 2's. meta.parse is 'arrow' on the fast path. The arrays (KEYS) must equal edition 2's on every file: the tests compare
content_sha16 (tests/test_prod_reader_book_ticker_v3.py on planted files; runner jobs on real coin-days). Packs go to
packs/book_ticker_v3. Measured on BTCUSDT 8 Mar 2026 (J16027, a whole-file bench): 11.88 s against 123.30 s, equal on 27,112,018 rows.
EDIT 1 (21:3xZ, the speed work, J16096 on BTCUSDT 10 Sep 2025: 21.75 s, of which the pack's deflate 4.33 s, its reload 1.1 s, hashes
1.2 s): BookTickerReader(..., memory=True) gives the SAME arrays and meta (content_sha16 included) built by the same _build, kept in
memory, no pack file written or read (the add-on day job's packs are temporary). Nothing else changed.
EDIT 2 (21:5xZ, EDGE2 FASTREADERS F1): the fallback to edition 2 runs after the except block, not inside it (inside, the live traceback
kept _read_fast's arrays, 1.71 GB on a BTC day, while edition 2 made its own). No array changes.
EDITION 2's TEXT:
prod_reader_book_ticker_v2.py (step 0 of the book_ticker stream, 4 Oct 2026; owner ruling 3 Oct: one reader per stream). PAPER F258.
EDITION 2 = edition 1 (5b298fdc13091392) + two fixes found by its first planted cases, before any use: (1) a file with only its header
was status OK with a dup array one row long: it is now EMPTY with every array 0 rows long; (2) the arrays are made once at the file's
line count and filled chunk by chunk (edition 1 held every chunk and then joined them: 3.06 GB to build one BTC book_ticker day, more
than the 3 GB of the Cowork VM). No rule of a row changed.
THE BOOK_TICKER READER: every row of a coin's Tardis book_ticker file for a day (binance-futures, book_ticker_<SYMBOL>_<YYYY-MM-DD>.csv.gz),
read ONCE into a pack (packs/book_ticker_v2/<SYMBOL>/<YYYYMMDD>.npz) that every producer then loads. What a row is
(SOURCE_SPEC_book_ticker_V1.md): one message of Binance's bookTicker channel, the best bid and best ask (each a price in USDT and an amount
in the coin) as Binance sends them (Q-T2, Q-N1); timestamp = the message's E (Q-N1), local_timestamp = its arrival at Tardis (Q-T2).
Its twin is prod_reader_quotes_v2.py (the top of the book Tardis rebuilds from the depth stream, the same columns).
THE PACK (row i = data line i + 2 of the file; every line is a row, in file order, none dropped): t, arr (int64 microseconds), bid_px,
ask_px (int64, the price x 10^pp), bid_qty, ask_qty (int64, the amount x 10^qp), bad (bool), why (int8, the first rule the row breaks:
1 FIELDS not 8 fields, or another exchange or symbol; 2 STAMP a stamp missing or not a whole number above 0; 3 NOT_NUMBER a value that
is not a finite decimal the pack holds exactly, or a side with only one of its price and amount; 4 NOT_POSITIVE a value 0 or below;
5 EMPTY_SIDE a side with no price and no amount (the doc: no bids or no asks); 6 CROSSED the bid at or above the ask), dup (the row and
the row before it are good and equal in all six numbers: the same line twice). A value a row cannot hold is 0 (all four, and both
stamps -1, for FIELDS); a stamp that is not a whole number is -1. meta: status OK, EMPTY (only the header, or a gzip with nothing in it)
or NO_FILE (no file, or only a .part file: an unfinished download is never read), part (a .part file is there), the manifest
[[file, bytes, sha16]], pp, qp, rows, parse (fast, or slow when a line is not clean: then every line is read by the csv module),
content_sha16 (the arrays) and this module's sha16.
A pack is rebuilt when the source's bytes (size or sha16) or this module's sha16 differ from its manifest. ChecksumError: a pack that
cannot be opened or whose arrays differ from its content_sha16, or a source whose sha16 differs from the caller's expected list.
SourceError: a source that is not a whole gzip, or whose header is not the eight columns. silences(D): the coin's silences in exchange
time longer than NORMAL_GAP_S, as (from, to) in microseconds. It never decides a value: the producers do."""
import csv, gzip, hashlib, json, os, zipfile, zlib
import numpy as np
import pandas as pd
import paths_v1 as PT

STREAM = 'book_ticker'; PACK_DIR = 'book_ticker_v3'; EXCHANGE = 'binance-futures'
V2_SHA16 = '188dc357dba91bd1'     # the edition this one copies (prod_reader_book_ticker_v2.py)
BLOCK = 64 << 20            # the fast path's CSV block (bytes of text)
HEADER = 'exchange,symbol,timestamp,local_timestamp,ask_amount,ask_price,bid_price,bid_amount'
COLS = HEADER.split(','); VALS = COLS[4:]
NORMAL_GAP_S = 30           # SOURCE_SPEC_book_ticker_V1 F6: outside the outages no coin was silent longer than 22.2 s on the 6 days
KMAX = 12; CHUNK = 1_000_000; CHUNK_SLOW = 200_000; LEVEL = 1
STORE = PT.STORE; US = 1_000_000; DAY = 86_400 * US
WHY = ('GOOD', 'FIELDS', 'STAMP', 'NOT_NUMBER', 'NOT_POSITIVE', 'EMPTY_SIDE', 'CROSSED')
KEYS = ('t', 'arr', 'bid_px', 'ask_px', 'bid_qty', 'ask_qty', 'bad', 'why', 'dup')
DTYPES = dict(t=np.int64, arr=np.int64, bid_px=np.int64, ask_px=np.int64, bid_qty=np.int64, ask_qty=np.int64, bad=np.bool_,
              why=np.int8, dup=np.bool_)
DT = {'exchange': 'category', 'symbol': 'category', 'timestamp': 'Int64', 'local_timestamp': 'Int64', 'ask_amount': np.float64,
      'ask_price': np.float64, 'bid_price': np.float64, 'bid_amount': np.float64}
THIS = os.path.abspath(__file__)


def sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


MODULE_SHA16 = sha16_file(THIS)
_SRC = {}                                       # (path, size, mtime_ns) -> sha16: a source is hashed once per process


def source_sha16(p):
    st = os.stat(p); k = (p, st.st_size, st.st_mtime_ns)
    if k not in _SRC:
        _SRC[k] = sha16_file(p)
    return _SRC[k]


class ChecksumError(Exception):
    pass


class SourceError(Exception):
    pass


class _Slow(Exception):
    pass


def ymd(D):
    return '%s-%s-%s' % (D[:4], D[4:6], D[6:])


def d0_us(D):
    return int(pd.Timestamp(ymd(D), tz='UTC').value // 1000)


def path_of(store, symbol, D):
    return '%s/%s_%s_%s.csv.gz' % (store, STREAM, symbol, ymd(D))


def content_sha16(cols):
    """sha16 of the arrays, key by key in KEYS order (name, dtype, length, bytes)"""
    h = hashlib.sha256()
    for k in KEYS:
        a = np.ascontiguousarray(cols[k], DTYPES[k]); h.update(('%s|%s|%d|' % (k, a.dtype.str, len(a))).encode()); h.update(a)
    return h.hexdigest()[:16]


def _decimals(x):
    """per value: the smallest k in 0..KMAX at which x is a whole number of 10^-k: N = rint(x 10^k) with N < 2^53 and N / 10^k within
    one float step of x (a decimal of up to 15 digits read to its nearest float passes at its own number of decimals); -1 for none"""
    k = np.full(len(x), -1, np.int8); todo = np.flatnonzero(np.isfinite(x) & (x > 0))
    for j in range(KMAX + 1):
        if len(todo) == 0:
            break
        v = x[todo]; n = np.rint(v * 10.0 ** j)
        ok = (n < 2.0 ** 53) & (np.abs(n / 10.0 ** j - v) <= np.spacing(v))                    # M:exact_units
        k[todo[ok]] = j; todo = todo[~ok]
    return k


def _judge(t, a, v, empty, text, fields):
    """one chunk: the first rule each row breaks (WHY) and the exact integers at the chunk's own scales (pp, qp). t, a: float64 stamps
    (nan when missing or not a number); v: float64 (n, 4) in the file's order ask_amount, ask_price, bid_price, bid_amount (nan when
    empty or not a number); empty, text: (n, 4) the field was empty / held something that is not a finite number; fields: (n,) FIELDS.
    Edit 3: a column's decimals and integers are worked out once per distinct value (pandas factorize, NaN a value of its own) and
    mapped back to the rows: the same numbers as row by row"""
    n = len(t)
    cols = []                                                      # edit 3: per column (codes, the distinct values, their decimals)
    with np.errstate(invalid='ignore'):
        stamp = ~(np.isfinite(t) & np.isfinite(a)) | (t != np.floor(t)) | (a != np.floor(a)) | (t <= 0) | (a <= 0) | \
            (t >= 2.0 ** 53) | (a >= 2.0 ** 53)                                                      # M:stamp
        dec = np.empty((n, 4), np.int8)
        for j in range(4):
            codes, uq = pd.factorize(v[:, j], use_na_sentinel=False)
            uq = np.asarray(uq, np.float64); du = _decimals(uq)
            dec[:, j] = du[codes]; cols.append((codes, uq, du))
        fin = np.isfinite(v) & ~empty
        nonnum = (text | (~empty & ~np.isfinite(v)) | (fin & (v > 0) & (dec < 0))).any(axis=1) | \
            (empty[:, 0] ^ empty[:, 1]) | (empty[:, 2] ^ empty[:, 3])                                 # M:not_number
        nonpos = (fin & (v <= 0)).any(axis=1)                                                       # M:not_positive
    side = (empty[:, 0] & empty[:, 1]) | (empty[:, 2] & empty[:, 3])                                # M:empty_side
    ok = fin & (dec >= 0) & ~fields[:, None]
    qp = int(dec[:, [0, 3]][ok[:, [0, 3]]].max()) if ok[:, [0, 3]].any() else 0
    pp = int(dec[:, [1, 2]][ok[:, [1, 2]]].max()) if ok[:, [1, 2]].any() else 0
    ints = np.zeros((n, 4), np.int64)
    for j, s in ((0, qp), (1, pp), (2, pp), (3, qp)):
        m = ok[:, j]
        if not m.any():
            continue
        codes, uq, du = cols[j]
        used = np.zeros(len(uq), bool); used[codes[m]] = True         # the distinct values of the rows that are ok
        kj = np.where(used, du, 0).astype(np.int64)
        with np.errstate(invalid='ignore', over='ignore'):
            r = np.where(used, np.rint(uq * 10.0 ** kj), 0.0)
        if r[used].max() >= 2.0 ** 62 / 10.0 ** (s - kj[used].min()):
            raise ValueError('a value the pack cannot hold at 10^-%d' % s)
        iu = np.zeros(len(uq), np.int64); iu[used] = r[used].astype(np.int64) * (10 ** (s - kj[used]))
        ints[m, j] = iu[codes[m]]
    crossed = ok.all(axis=1) & (ints[:, 2] >= ints[:, 1])                                           # M:crossed
    why = np.select([fields, stamp, nonnum, nonpos, side, crossed], [1, 2, 3, 4, 5, 6], 0).astype(np.int8)
    ti = np.where(stamp, -1, np.nan_to_num(t, nan=-1)).astype(np.int64); ai = np.where(stamp, -1, np.nan_to_num(a, nan=-1)).astype(np.int64)
    f = why == 1
    ti[f] = -1; ai[f] = -1; ints[f] = 0
    c = dict(t=ti, arr=ai, ask_qty=ints[:, 0].copy(), ask_px=ints[:, 1].copy(), bid_px=ints[:, 2].copy(), bid_qty=ints[:, 3].copy(), why=why)
    return c, pp, qp


def _chunks_fast(p, symbol):
    """the pandas C reader, chunk by chunk; _Slow at the first line that is not clean (a missing or non-numeric field, another exchange
    or symbol, a blank line, a line with too many fields)"""
    try:
        it = pd.read_csv(p, dtype=DT, chunksize=CHUNK, float_precision='round_trip', skip_blank_lines=False, keep_default_na=False,
                         na_values=[''])
        for ch in it:
            if list(ch.columns) != COLS:
                raise SourceError('%s: the columns are %s' % (os.path.basename(p), list(ch.columns)))
            t = ch['timestamp'].to_numpy(np.float64, na_value=np.nan); a = ch['local_timestamp'].to_numpy(np.float64, na_value=np.nan)
            v = ch[VALS].to_numpy(np.float64)
            if np.isnan(t).any() or np.isnan(a).any() or np.isnan(v).any() or (ch['exchange'] != EXCHANGE).any() or \
                    (ch['symbol'] != symbol).any():
                raise _Slow()
            z = np.zeros(v.shape, bool); del ch
            yield _judge(t, a, v, z, z, np.zeros(len(t), bool))
    except (ValueError, TypeError, OverflowError, pd.errors.ParserError):
        raise _Slow()


def _num(s):
    try:
        return float(s)
    except ValueError:
        return np.nan


def _slow_rows(rows, symbol):
    n = len(rows); t = np.full(n, np.nan); a = np.full(n, np.nan); v = np.full((n, 4), np.nan)
    empty = np.zeros((n, 4), bool); text = np.zeros((n, 4), bool); fields = np.zeros(n, bool)
    for i, r in enumerate(rows):
        fields[i] = len(r) != 8 or r[0] != EXCHANGE or r[1] != symbol
        r = (r + [''] * 8)[:8]
        t[i] = _num(r[2]); a[i] = _num(r[3])
        for j in range(4):
            s = r[4 + j]
            if s == '':
                empty[i, j] = True
            else:
                x = _num(s)
                if np.isfinite(x):
                    v[i, j] = x
                else:
                    text[i, j] = True
    return t, a, v, empty, text, fields


def _chunks_slow(p, symbol):
    """every line through the csv module: the same rules, for a file with a line that is not clean"""
    with gzip.open(p, 'rt', newline='') as fh:
        r = csv.reader(fh); next(r, None); buf = []
        for row in r:
            buf.append(row)
            if len(buf) == CHUNK_SLOW:
                yield _judge(*_slow_rows(buf, symbol)); buf = []
        if buf:
            yield _judge(*_slow_rows(buf, symbol))


def _header(p):
    """the file's first line, None for a gzip with nothing in it; SourceError when the file is not a gzip"""
    try:
        with gzip.open(p, 'rt', newline='') as fh:
            h = fh.readline()
    except (EOFError, OSError, zlib.error) as e:
        raise SourceError('%s: %s' % (os.path.basename(p), e))
    return h.rstrip('\r\n') if h else None


def _count_rows(p):
    """the data lines of the file (every line after the header, a last line without its newline included)"""
    n = 0; last = b'\n'
    try:
        with gzip.open(p, 'rb') as f:
            for b in iter(lambda: f.read(1 << 24), b''):
                n += b.count(b'\n'); last = b[-1:]
    except (EOFError, OSError, zlib.error) as e:
        raise SourceError('%s: %s' % (os.path.basename(p), e))                                      # M:broken_source
    return n - 1 + (0 if last == b'\n' else 1)


def _rescale(cols, keys, i, e):
    """the first i rows of the columns keys, times 10^e in place (a later chunk has more decimals)"""
    for k in keys:
        x = cols[k][:i]
        if i and np.abs(x).max() >= 2 ** 62 // 10 ** e:
            raise ValueError('a value the pack cannot hold at 10^-%d more' % e)
        x *= 10 ** e


def _fill(chunks, cols):
    """the chunks into the arrays made at the line count; the scales rise to the largest decimals met"""
    pp = qp = i = 0; n = len(cols['t'])
    for c, cp, cq in chunks:
        m = len(c['t'])
        if i + m > n:
            raise SourceError('more rows than lines')
        if cp > pp:
            _rescale(cols, ('bid_px', 'ask_px'), i, cp - pp); pp = cp
        if cq > qp:
            _rescale(cols, ('bid_qty', 'ask_qty'), i, cq - qp); qp = cq
        for k in cols:
            x = c[k]; e = (pp - cp) if k.endswith('_px') else (qp - cq) if k.endswith('_qty') else 0
            if e:
                if m and np.abs(x).max() >= 2 ** 62 // 10 ** e:
                    raise ValueError('a value the pack cannot hold at the file scale')
                x = x * (10 ** e)
            cols[k][i:i + m] = x
        i += m; del c
    return pp, qp, i


class _CountGz:
    """edit 4: the file's bytes, inflated once by edition 2's gzip reader as arrow reads them, their newlines counted on the way"""
    def __init__(self, p):
        self.f = gzip.open(p, 'rb'); self.n = 0; self.last = b'\n'; self.closed = False

    def read(self, k=-1):
        b = self.f.read(-1 if k is None or k < 0 else k)
        if b:
            self.n += b.count(b'\n'); self.last = b[-1:]
        return b

    def readable(self):
        return True

    def seekable(self):
        return False

    def tell(self):
        return self.f.tell()

    def close(self):
        if not self.closed:
            self.f.close(); self.closed = True

    def rows(self):
        """edition 2's _count_rows on the bytes read: every line after the header, a last line without its newline included"""
        return self.n - 1 + (0 if self.last == b'\n' else 1)


def _chunks_arrow(p, symbol, src=None):
    """edition 2's _chunks_fast with pyarrow's C reader in place of pandas: the same columns, the stamps and values as float64 (pyarrow
    parses decimals to the nearest double, as pandas' round_trip does), each batch through edition 2's own _judge; _Slow at the first
    batch that is not clean (an empty or non-numeric field, another exchange or symbol), exactly where edition 2's fast path goes slow"""
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.csv as pcsv
    ro = pcsv.ReadOptions(block_size=BLOCK, use_threads=True)
    po = pcsv.ParseOptions(ignore_empty_lines=False, newlines_in_values=False)
    ct = {'exchange': pa.string(), 'symbol': pa.string(), 'timestamp': pa.int64(), 'local_timestamp': pa.int64()}
    ct.update({c: pa.float64() for c in VALS})
    co = pcsv.ConvertOptions(column_types=ct, strings_can_be_null=False, quoted_strings_can_be_null=False)
    with (pa.PythonFile(src, mode='r') if src is not None else pa.input_stream(p, compression='gzip')) as f:   # edit 4: src counts its newlines
        rd = pcsv.open_csv(f, read_options=ro, parse_options=po, convert_options=co)
        if rd.schema.names != COLS:
            raise _Slow()
        for b in rd:
            if b.num_rows == 0:
                continue
            if any(b.column(j).null_count for j in range(8)):
                raise _Slow()
            if not (pc.all(pc.equal(b.column(0), EXCHANGE)).as_py() and pc.all(pc.equal(b.column(1), symbol)).as_py()):
                raise _Slow()
            t = b.column(2).to_numpy().astype(np.float64); a = b.column(3).to_numpy().astype(np.float64)
            v = np.stack([b.column(4 + j).to_numpy() for j in range(4)], axis=1)
            if np.isnan(v).any():
                raise _Slow()
            z = np.zeros(v.shape, bool)
            yield _judge(t, a, v, z, z, np.zeros(len(t), bool))


def _read_fast(p, symbol, meta):
    """edition 3's path for a file edition 2 reads on its fast path: edition 2's header and line count, then the arrow chunks through
    edition 2's _judge and _fill; any _Slow or error sends the caller to edition 2's own path"""
    h = _header(p)
    if h is None or h != HEADER:
        raise _Slow()                                            # edition 2 decides EMPTY or the header error
    src = _CountGz(p)                                            # edit 4: one inflate; the chunks are held until the line count is known
    try:
        held = list(_chunks_arrow(p, symbol, src))
        n = src.rows()
    finally:
        src.close()
    if n <= 0:
        raise _Slow()
    cols = {k: np.zeros(n, DTYPES[k]) for k in ('t', 'arr', 'bid_px', 'ask_px', 'bid_qty', 'ask_qty', 'why')}

    def _take():                                                 # each chunk let go once _fill has copied it
        while held:
            yield held.pop(0)
    pp, qp, i = _fill(_take(), cols)
    if i != n:
        raise _Slow()
    good = cols['why'] == 0; cols['bad'] = ~good                  # M:bad_row
    eq = good[1:] & good[:-1]
    for k in ('t', 'arr', 'bid_px', 'ask_px', 'bid_qty', 'ask_qty'):
        eq &= cols[k][1:] == cols[k][:-1]
    cols['dup'] = np.concatenate([np.zeros(1, bool), eq]); del eq, good   # M:dup
    meta.update(pp=int(pp), qp=int(qp), rows=int(n), parse='arrow')
    return cols


def _read(p, symbol, meta):
    """edition 3: the fast path for a clean file, else edition 2's path unchanged (_read_v2)"""
    try:
        return _read_fast(p, symbol, meta)
    except MemoryError:
        raise
    except Exception:
        pass                       # edit 2 (EDGE2 FASTREADERS F1): leave the except block first; its traceback holds _read_fast's arrays
    meta.update(pp=0, qp=0, rows=0, parse='fast')
    return _read_v2(p, symbol, meta)


def _read_v2(p, symbol, meta):
    """the arrays of one file (KEYS), at the file's scales (pp, qp: the largest decimals of its prices and of its amounts)"""
    h = _header(p)
    if h is not None and h != HEADER:
        raise SourceError('%s: the header is %r' % (os.path.basename(p), h[:200]))                 # M:header
    n = _count_rows(p) if h is not None else 0
    if n <= 0:
        meta['status'] = 'EMPTY'                                                                     # M:empty_file_no_rows
        return {k: np.zeros(0, DTYPES[k]) for k in KEYS}
    cols = {k: np.zeros(n, DTYPES[k]) for k in ('t', 'arr', 'bid_px', 'ask_px', 'bid_qty', 'ask_qty', 'why')}
    try:
        try:
            pp, qp, i = _fill(_chunks_fast(p, symbol), cols)
        except _Slow:
            meta['parse'] = 'slow'; pp, qp, i = _fill(_chunks_slow(p, symbol), cols)
    except (EOFError, OSError, zlib.error) as e:
        raise SourceError('%s: %s' % (os.path.basename(p), e))                                      # M:broken_source
    if i != n:
        raise SourceError('%s: %d rows read, %d lines counted' % (os.path.basename(p), i, n))
    good = cols['why'] == 0; cols['bad'] = ~good                                                     # M:bad_row
    eq = good[1:] & good[:-1]
    for k in ('t', 'arr', 'bid_px', 'ask_px', 'bid_qty', 'ask_qty'):
        eq &= cols[k][1:] == cols[k][:-1]
    cols['dup'] = np.concatenate([np.zeros(1, bool), eq]); del eq, good                              # M:dup
    meta.update(pp=int(pp), qp=int(qp), rows=int(n))
    return cols


def _write(path, cols, meta):
    """the pack as a zip of .npy members with fixed dates and order, so the same arrays give the same bytes"""
    with zipfile.ZipFile(path, 'x', compression=zipfile.ZIP_DEFLATED) as zf:
        for k in KEYS + ('meta',):
            a = np.array(json.dumps(meta, sort_keys=True)) if k == 'meta' else np.ascontiguousarray(cols[k], DTYPES[k])
            zi = zipfile.ZipInfo(k + '.npy', date_time=(1980, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
            zi._compresslevel = LEVEL; zi.external_attr = 0o600 << 16
            with zf.open(zi, 'w', force_zip64=True) as f:
                np.lib.format.write_array(f, a, allow_pickle=False)


def _build(symbol, D, store=STORE):
    """the arrays (KEYS) and meta of one file, as build_pack writes them (edit 1: shared with memory mode)"""
    p = path_of(store, symbol, D)
    meta = dict(stream=STREAM, symbol=symbol, day=D, module=os.path.basename(THIS), module_sha16=MODULE_SHA16, status='OK',
                part=os.path.exists(p + '.part'), manifest=[[os.path.basename(p), os.path.getsize(p), source_sha16(p)]],
                pp=0, qp=0, rows=0, parse='fast')
    cols = _read(p, symbol, meta); meta['content_sha16'] = content_sha16(cols)
    return cols, meta


def build_pack(symbol, D, store=STORE, packs=None):
    packs = packs or os.path.join(PT.PACKS, PACK_DIR)
    out = os.path.join(packs, symbol, '%s.npz' % D); os.makedirs(os.path.dirname(out), exist_ok=True)
    cols, meta = _build(symbol, D, store)
    tmp = '%s.tmp%d' % (out, os.getpid())
    _write(tmp, cols, meta); del cols
    os.replace(tmp, out)
    return out


def _meta_of(out):
    try:
        with np.load(out, allow_pickle=False) as z:
            return json.loads(str(z['meta']))
    except MemoryError:
        raise
    except Exception as e:
        raise ChecksumError('%s cannot be read: %s' % (out, e))                                     # M:checksum


def load_pack(out):
    """the arrays and meta of a pack; ChecksumError when it cannot be opened or its arrays differ from its content_sha16"""
    try:
        with np.load(out, allow_pickle=False) as z:
            meta = json.loads(str(z['meta'])); d = {k: z[k] for k in KEYS}
    except MemoryError:
        raise
    except Exception as e:
        raise ChecksumError('%s cannot be read: %s' % (out, e))                                     # M:checksum
    got = content_sha16(d)
    if got != meta.get('content_sha16'):
        raise ChecksumError('%s: its arrays are %s, its manifest says %s' % (out, got, meta.get('content_sha16')))   # M:checksum
    d['meta'] = meta
    return d


def pack_fresh(out, p):
    """True when the pack at out is this module's and its source has the same bytes (size and sha16); ChecksumError if unreadable"""
    if not os.path.exists(out):
        return False
    meta = _meta_of(out)
    if meta.get('module_sha16') != MODULE_SHA16 or not meta.get('manifest'):
        return False
    n, b, h = meta['manifest'][0]
    return n == os.path.basename(p) and b == os.path.getsize(p) and h == source_sha16(p)            # M:rebuild


class BookTickerReader:
    def __init__(self, coin, store=STORE, expected=None, symbol=None, packs=None, memory=False):
        self.coin, self.store, self.expected, self.memory = coin, store, expected or {}, bool(memory)
        self.packs = packs or os.path.join(PT.PACKS, PACK_DIR)
        self.symbol = symbol or coin + 'USDT'
        if not self.symbol.endswith('USDT'):
            raise ValueError('a USDT symbol is expected: %s' % self.symbol)
        self.sources = {}; self._pk = {}

    def pack(self, D):
        """the day's rows {t, arr, bid_px, ask_px, bid_qty, ask_qty, bad, why, dup, meta}; NO_FILE when the file is missing or only a
        .part file is there; the file becomes a source, checked against the expected list"""
        if D in self._pk:
            return self._pk[D]
        p = path_of(self.store, self.symbol, D)
        if not os.path.exists(p):                                                                    # M:no_file
            d = {k: np.zeros(0, DTYPES[k]) for k in KEYS}
            d['meta'] = dict(stream=STREAM, symbol=self.symbol, day=D, module=os.path.basename(THIS), module_sha16=MODULE_SHA16,
                             status='NO_FILE', part=os.path.exists(p + '.part'), manifest=[], pp=0, qp=0, rows=0, parse='')
            self._pk[D] = d
            return d
        if self.memory:                                                                              # edit 1
            cols, meta = _build(self.symbol, D, self.store)
            d = {k: np.ascontiguousarray(cols[k], DTYPES[k]) for k in KEYS}; d['meta'] = meta; del cols
        else:
            out = os.path.join(self.packs, self.symbol, '%s.npz' % D)
            if not pack_fresh(out, p):
                build_pack(self.symbol, D, self.store, self.packs)
            d = load_pack(out)
        for n, b, h in d['meta']['manifest']:
            if n in self.expected and self.expected[n] != h:
                raise ChecksumError('%s is %s, expected %s' % (n, h, self.expected[n]))          # M:checksum
            self.sources[os.path.join(self.store, n)] = h
        self._pk[D] = d
        return d

    def forget(self, D):
        """drop the day's arrays from this reader (a book_ticker day of BTC holds about 1.5 GB)"""
        self._pk.pop(D, None)

    def status(self, D):
        return self.pack(D)['meta']['status']

    def has(self, D):
        return self.status(D) != 'NO_FILE'

    def price_scale(self, D):
        """10^pp: the units of one USDT in bid_px and ask_px"""
        return 10 ** self.pack(D)['meta']['pp']

    def amount_scale(self, D):
        """10^qp: the units of one coin in bid_qty and ask_qty"""
        return 10 ** self.pack(D)['meta']['qp']

    def silences(self, D, longer_than_s=NORMAL_GAP_S):
        """the coin's silences on day D in exchange time longer than longer_than_s seconds, as (from, to) in microseconds: from the
        day's start to the first stamp, between two stamps in time order, from the last stamp to the day's end; only rows with both
        stamps, stamped inside the day, count; a file with no rows is one silence over the whole day; None for NO_FILE"""
        d = self.pack(D)
        if d['meta']['status'] == 'NO_FILE':
            return None
        d0 = d0_us(D); t = d['t']; t = np.sort(t[(t >= d0) & (t < d0 + DAY) & (d['arr'] >= 0)])
        e = np.concatenate([[d0], t, [d0 + DAY]]); g = np.flatnonzero(np.diff(e) > longer_than_s * US)    # M:silence
        return [(int(e[i]), int(e[i + 1])) for i in g]


if __name__ == '__main__':
    import sys, time
    t0 = time.time(); r = BookTickerReader(sys.argv[1], symbol=sys.argv[3] if len(sys.argv) > 3 else None); d = r.pack(sys.argv[2])
    m = d['meta']
    print(r.symbol, sys.argv[2], m['status'], 'rows', m['rows'], 'pp', m['pp'], 'qp', m['qp'], 'bad', int(d['bad'].sum()), 'dup',
          int(d['dup'].sum()), 'parse', m['parse'], 'silences', len(r.silences(sys.argv[2]) or []), '%.1f s' % (time.time() - t0))
