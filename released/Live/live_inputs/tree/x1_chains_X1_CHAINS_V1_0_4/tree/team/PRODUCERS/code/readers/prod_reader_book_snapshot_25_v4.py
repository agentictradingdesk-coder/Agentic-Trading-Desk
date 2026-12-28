#!/usr/bin/env python3
"""prod_reader_book_snapshot_25_v4.py (SPEED, 19 Oct 2026; card SPEED-1MIN step 1). PAPER F258. DRAFT for EDGE1 and EDGE2's review.
EDITION 4 = edition 2 (prod_reader_book_snapshot_25_v2.py, its sha16 pinned below, loaded from its own file) + ONE CHANGE: in memory mode
the CSV numbers are read by a small C parser (snapfast_v1.c, built to snapfast_v1.dylib, both pinned by sha16) in place of pandas'
read_csv. Everything after the numbers is edition 1's own code: a PRIVATE copy of edition 1 (sha16 pinned) whose _chunks is swapped for
_chunks_fast, so _parse (every row rule, scale restarts, blocks, members, content sha16s) and edition 2's build line run unchanged.
EXACT: the C parser gives each number the float64 pandas gives it (pandas' precise_xstrtod: digits as a whole number, one division by
10^decimals) for plain numbers [-]digits[.digits] of at most 17 digits below 2^53, NaN for an empty field. Anything else in the file (the
header not edition 1's HEADER in order, text, a space, a quote, '+', 'e', an empty line, a line of another length) and the whole file is
read by edition 2 itself (edition 1's pandas parse), from the start: NOT_CLEAN counts these (stats()).
WHY (J18118, BTCUSDT 26 Nov 2025, 1,388,838 rows): edition 1's parse 14.1 s CPU, of which pandas read_csv 10.6 s; inflate 0.9 s.
The meta is edition 1's (module and module_sha16 name edition 1: they name the row rules; the engine's PINS name this file).
Tests: test_prod_reader_book_snapshot_25_v4.py (edition 2's planted cases, edition 4 against edition 2: rows, meta, levels, blocks)."""
import ctypes, gzip, hashlib, importlib.util, os, sys
import numpy as np

V2_NAME, V2_SHA16 = 'prod_reader_book_snapshot_25_v2', '08751c131f72654d'
V1_NAME, V1_SHA16 = 'prod_reader_book_snapshot_25_v1', 'dc08ebf5b8795e5b'
C_SHA16 = '5a8cf9f21ebf181b'           # snapfast_v1.c (J18225)
LIB_SHA16 = '8d6b2b4b848c8da3'         # snapfast_v1.dylib, cc -O2 -shared -fPIC from the pinned .c (J18225, Apple clang 21.0.0)
THIS = os.path.abspath(__file__); HERE = os.path.dirname(THIS)
PIECE = 1 << 25                     # inflated bytes read at a time
STATS = dict(fast=0, not_clean=0, slow=0)


def _sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


MODULE_SHA16 = _sha16_file(THIS)


class Stop(Exception):
    pass


class _NotClean(Exception):
    pass


def _find(name):
    for d in [HERE] + sys.path:
        q = os.path.join(d or '.', name + '.py')
        if os.path.isfile(q):
            return q
    raise Stop('%s.py is not on the path' % name)


def _load(name, sha, alias):
    p = os.environ.get('SNAP25_V4_' + name.upper()) or _find(name)
    h = _sha16_file(p)
    if h != sha:
        raise Stop('%s is %s, not the pinned %s' % (p, h, sha))
    sp = importlib.util.spec_from_file_location(alias, p)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


V2 = _load(V2_NAME, V2_SHA16, '_snap25_v2_private_for_v4')
M = _load(V1_NAME, V1_SHA16, '_snap25_v1_private_for_v4')     # edition 1, private: only its _chunks is swapped
Refused, ChecksumError, ROW_ARRAYS, KINDS, DEPTH = M.Refused, M.ChecksumError, M.ROW_ARRAYS, M.KINDS, M.DEPTH
NUM = M.HEADER[2:]; HEADER_LINE = (','.join(M.HEADER) + '\n').encode()


def _lib():
    p = os.environ.get('SNAPFAST_LIB') or os.path.join(HERE, 'snapfast_v1.dylib')
    c = os.path.join(os.path.dirname(p), 'snapfast_v1.c')
    for f, want in ((c, C_SHA16), (p, LIB_SHA16)):
        if want is not None and _sha16_file(f) != want:
            raise Stop('%s is %s, not the pinned %s' % (f, _sha16_file(f), want))
    L = ctypes.CDLL(p); fn = L.snap_parse
    P = ctypes.c_void_p; I = ctypes.c_int64
    fn.argtypes = [P, I, I, I, P, I, P, I, P, P, P, P]; fn.restype = I
    return fn


_FN = None


class _Col:
    def __init__(self, a):
        self.a = a

    def to_numpy(self):
        return self.a


class _Frame:
    """what edition 1's _parse asks of a chunk: len(df), df['exchange'].to_numpy(), df['symbol'].to_numpy()"""
    def __init__(self, n, nm, symbol):
        self.n = n
        ok = nm == 0
        self.ex = np.where(ok, M.EXCHANGE, '\x00not'); self.sy = np.where(ok, symbol, '\x00not')

    def __len__(self):
        return self.n

    def __getitem__(self, k):
        return _Col(self.ex if k == 'exchange' else self.sy)


def _chunks_fast_factory(symbol):
    def _chunks_fast(p, slow):
        if slow:
            raise _NotClean('slow')
        global _FN
        if _FN is None:
            _FN = _lib()
        B = M.BLOCK; ex = M.EXCHANGE.encode(); sy = symbol.encode()
        with gzip.open(p, 'rb') as g:
            head = g.readline()
            if head != HEADER_LINE:
                raise _NotClean('header')
            buf = b''; off = 0; eof = False
            while True:
                out = np.empty((B, len(NUM)), np.float64); nm = np.empty(B, np.uint8); n = 0
                while n < B:
                    if not eof and len(buf) - off < PIECE:
                        x = g.read(PIECE)
                        if x:
                            buf = buf[off:] + x; off = 0
                        else:
                            eof = True
                    left = len(buf) - off
                    if left == 0:
                        break
                    cons = ctypes.c_int64(0); err = ctypes.c_int64(0)
                    base_ptr = ctypes.cast(ctypes.c_char_p(buf), ctypes.c_void_p).value
                    k = _FN(base_ptr + off, left, B - n, 1 if eof else 0, ex, len(ex), sy, len(sy),
                            out[n:].ctypes.data, nm[n:].ctypes.data, ctypes.byref(cons), ctypes.byref(err))
                    if err.value:
                        raise _NotClean('err %d near row %d' % (err.value, n + k))
                    n += k; off += cons.value
                    if k == 0 and not eof and len(buf) - off >= PIECE:
                        raise _NotClean('a line longer than a piece')
                    if k == 0 and eof:
                        if len(buf) - off:
                            raise _NotClean('a tail it cannot read')
                        break
                if n == 0:
                    return
                X = out[:n]; cols = {}
                for i, c in enumerate(NUM):
                    v = np.ascontiguousarray(X[:, i]); cols[c] = (v, ~np.isnan(v))
                yield _Frame(n, nm[:n], symbol), cols
                if n < B and eof and len(buf) == off:
                    return
    return _chunks_fast


def build_mem_fast(base, D, store=None):
    """edition 2's build_mem with edition 1's numbers read by the C parser; any file it cannot read plainly: edition 2 itself"""
    store = store or M.STORE; symbol = base + 'USDT'
    keep = M._chunks; M._chunks = _chunks_fast_factory(symbol)
    keep_v1 = V2.V1
    try:
        V2.V1 = M
        mem, meta = V2.build_mem(base, D, store)
        STATS['fast'] += 1
        return mem, meta
    except _NotClean:
        STATS['not_clean'] += 1
    finally:
        M._chunks = keep; V2.V1 = keep_v1
    return V2.build_mem(base, D, store)


def stats():
    return dict(STATS)


class BookReader(V2.BookReader):
    """edition 2's reader; in memory mode pack() builds with build_mem_fast"""
    def pack(self, D):
        if not self.memory:
            return super().pack(D)
        if D in self._pk:
            return self._pk[D]
        members, meta = build_mem_fast(self.base, D, self.store)
        d = {k: V2._arr(members[k + '.npy']) for k in ROW_ARRAYS}
        d['meta'] = meta
        for n, b, h, m in meta['manifest']:
            if n in self.expected and self.expected[n] != h:
                raise ChecksumError('%s is %s, expected %s' % (n, h, self.expected[n]))
            self.sources[os.path.join(self.store, n)] = h
        self._mem[D] = members; self._pk[D] = d
        return d
