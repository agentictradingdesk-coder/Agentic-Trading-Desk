#!/usr/bin/env python3
"""prod_reader_book_snapshot_25_v5.py (SPEED, 19 Oct 2026; card SPEED-1MIN step 1b; EDIT 1 and EDIT 2 by EDGE1, 20 Oct 2026). PAPER F258.
EDIT 2 (EDGE1, the CPU is the limit, LAB1 16:42:50Z; J31637: the row rules in numpy and _exact were about 3.4 of DOGE 0415's 6.7 s): the
row rules of a block run in C, snaprules_v1.c (built with -ffp-contract=off, pinned by sha16 below with its .dylib), in one pass over
the C parser's block as it comes (no level split, no stacked copies): snap_exact is edition 1's _exact on the block's prices and
amounts (a scale restart still decided by edition 1's own _scale_of), snap_rules gives why, nb, na, the four level int arrays, the
block's largest ints, same, dup, tt, aa and the last row for the next block: the same values, bits and order as _parse5 of edit 1, whose
Python lines it replaces. Members, content sha16s, meta and levels as edit 1. Tests test_snaprules_v1 (C against edit 1's numpy on
random and edge blocks), edition 5's suite and test_prod_reader_book_snapshot_25_v5_e1_v1 run on edit 2.
EDIT 1 (EDGE1, LAB1 15:16:54Z BUILD SPEED, the part peak; J31637: DOGE 0415 kept 592 MB of level npy members next to its 1,112 MB of
levels): _parse5 hands the level members to _HASH_ONLY: edition 1's _put still hashes each one into content (the same sha16s, so the
same meta), but no member bytes are kept, because memory mode never reads a level member back (BookReader.pack keeps the levels it
made; a file edition 4 hands back goes to edition 2 whole, members and all). Nothing else changed. Tests test_prod_reader_book_snapshot_25_v5
(edition 5's own) and test_prod_reader_book_snapshot_25_v5_e1_v1 (edit 1 against edition 5: meta, levels, row members, packs).
EDITION 5 = edition 4 (prod_reader_book_snapshot_25_v4.py, sha16 pinned below; its C parser snapfast_v1 and its hand-back to edition 2)
+ ONE CHANGE: the row rules of edition 1's _parse run on the four (rows x 25) level arrays cut once from the C parser's block (a reshape of
the file's own column order) in place of 102 single columns stacked again (np.stack was 1.5 s of 9.1 on BTC 26 Nov 2025, J18262), and the
day's levels are the int64 arrays the rules already made, joined once (edition 2 read them back from the members: 1.0 s). _parse5 is
edition 1's _parse (lines 140 to 191 of dc08ebf5b8795e5b) statement for statement: the same rules, bits, order, scale restarts (the
smallest exact scale by edition 1's own _exact and _scale_of), members and their content sha16s (_put, _npy, _small: edition 1's own
functions), the same meta. Only the place the values come from changed. Any file edition 4 hands back goes to edition 2 whole, as before.
Tests: test_prod_reader_book_snapshot_25_v5.py (every case of edition 4's tests, edition 5 against edition 2 and edition 1)."""
import ctypes, gzip, hashlib, importlib.util, os, sys
import numpy as np

V4_NAME, V4_SHA16 = 'prod_reader_book_snapshot_25_v4', '3333fe29119bfa0e'
THIS = os.path.abspath(__file__); HERE = os.path.dirname(THIS)
STATS = dict(fast=0, not_clean=0)


def _sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


MODULE_SHA16 = _sha16_file(THIS)


def _load_v4():
    p = os.environ.get('SNAP25_V5_V4')
    if not p:
        for d in [HERE] + sys.path:
            q = os.path.join(d or '.', V4_NAME + '.py')
            if os.path.isfile(q):
                p = q; break
    if not p:
        raise RuntimeError('%s.py is not on the path' % V4_NAME)
    h = _sha16_file(p)
    if h != V4_SHA16:
        raise RuntimeError('%s is %s, not the pinned %s' % (p, h, V4_SHA16))
    sp = importlib.util.spec_from_file_location('_snap25_v4_private_for_v5', p)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


V4 = _load_v4()
V2 = V4.V2; M = V4.M                                   # edition 2 and the private edition 1 (their sha16s checked by edition 4)
Refused, ChecksumError, ROW_ARRAYS, KINDS, DEPTH = M.Refused, M.ChecksumError, M.ROW_ARRAYS, M.KINDS, M.DEPTH
_NotClean = V4._NotClean


class _HashOnlyZip:
    """edit 1: where _parse5 puts the level members: edition 1's _put hashes the data into content before writestr; nothing is kept"""
    def writestr(self, zi, data, compress_type=None, compresslevel=None):
        pass


_HASH_ONLY = _HashOnlyZip()
RULES_C_SHA16, RULES_LIB_SHA16 = '0a5659d3b326b8cb', '6ff9780c3ba4a9e1'   # edit 2: snaprules_v1.c and its build (Apple clang 21.0.0: cc -O2 -ffp-contract=off -shared -fPIC, J32060)
_RULES = None


def _rules():
    """edit 2: the C row rules (snap_exact, snap_rules), the .c and the .dylib checked against their pins"""
    global _RULES
    if _RULES is None:
        p = os.environ.get('SNAPRULES_LIB') or os.path.join(HERE, 'snaprules_v1.dylib')
        c = os.path.join(os.path.dirname(p), 'snaprules_v1.c')
        for f, want in ((c, RULES_C_SHA16), (p, RULES_LIB_SHA16)):
            if want is not None and _sha16_file(f) != want:
                raise RuntimeError('%s is %s, not the pinned %s' % (f, _sha16_file(f), want))
        L = ctypes.CDLL(p); P = ctypes.c_void_p; I = ctypes.c_int64; Dd = ctypes.c_double
        L.snap_exact.argtypes = [P, I, Dd, Dd]; L.snap_exact.restype = I
        L.snap_rules.argtypes = [P, I, Dd, Dd, P, I, P, I] + [P] * 14; L.snap_rules.restype = I
        _RULES = L
    return _RULES


def _ptr(a):
    return a.ctypes.data


def _blocks6(p, symbol):
    """edit 2: edition 5's _blocks5 without the level split: (n, nm uint8 [n], X float64 [n x 102]) a block at a time"""
    if V4._FN is None:
        V4._FN = V4._lib()
    FN = V4._FN; B = M.BLOCK; ex = M.EXCHANGE.encode(); sy = symbol.encode()
    with gzip.open(p, 'rb') as g:
        if g.readline() != V4.HEADER_LINE:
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
                bp = ctypes.cast(ctypes.c_char_p(buf), ctypes.c_void_p).value
                k = FN(bp + off, left, B - n, 1 if eof else 0, ex, len(ex), sy, len(sy), out[n:].ctypes.data, nm[n:].ctypes.data,
                       ctypes.byref(cons), ctypes.byref(err))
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
            yield n, nm[:n], out[:n]
            if n < B and eof and len(buf) == off:
                return
NUM = M.HEADER[2:]
# the file's column order per level: asks price, asks amount, bids price, bids amount (edition 1's HEADER)
assert NUM[:2] == ['timestamp', 'local_timestamp'] and all(NUM[2 + 4 * i:6 + 4 * i] == [c % i for c in
       ('asks[%d].price', 'asks[%d].amount', 'bids[%d].price', 'bids[%d].amount')] for i in range(DEPTH))
PIECE = 1 << 25


def _blocks5(p, symbol):
    """the file's rows BLOCK at a time from the C parser: (n, names wrong, t, a, {side: (P, Q)}) as float64; _NotClean as edition 4"""
    if V4._FN is None:
        V4._FN = V4._lib()
    FN = V4._FN; B = M.BLOCK; ex = M.EXCHANGE.encode(); sy = symbol.encode()
    with gzip.open(p, 'rb') as g:
        if g.readline() != V4.HEADER_LINE:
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
                bp = ctypes.cast(ctypes.c_char_p(buf), ctypes.c_void_p).value
                k = FN(bp + off, left, B - n, 1 if eof else 0, ex, len(ex), sy, len(sy), out[n:].ctypes.data, nm[n:].ctypes.data,
                       ctypes.byref(cons), ctypes.byref(err))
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
            X = out[:n]; L = X[:, 2:].reshape(n, DEPTH, 4)
            side = {'ask': (np.ascontiguousarray(L[:, :, 0]), np.ascontiguousarray(L[:, :, 1])),
                    'bid': (np.ascontiguousarray(L[:, :, 2]), np.ascontiguousarray(L[:, :, 3]))}
            yield n, nm[:n] != 0, np.ascontiguousarray(X[:, 0]), np.ascontiguousarray(X[:, 1]), side
            if n < B and eof and len(buf) == off:
                return


def _parse5_numpy(p, symbol, pp, qp, content, zf, lv):
    """edit 1's _parse5: edition 1's _parse (fast path: slow False) statement for statement on the C parser's blocks; the level blocks also kept in lv"""
    _exact, _scale_of, _put, _npy, _small = M._exact, M._scale_of, M._put, M._npy, M._small
    acc = {k: [] for k in ROW_ARRAYS}; prev = None; n0 = 0; mx = dict(px=0, qty=0); b = 0
    for kk in KINDS:
        lv[kk] = []
    for n, nmw, t, a, side in _blocks5(p, symbol):
        if n == 0:
            continue
        tp_ = ~np.isnan(t); ap_ = ~np.isnan(a)
        st = tp_ & ap_ & np.isfinite(t) & np.isfinite(a) & (t == np.rint(t)) & (a == np.rint(a)) & (t >= 0) & (a >= 0) & (t < 2.0 ** 53) & (a < 2.0 ** 53)
        why = np.where(st, 0, 1).astype(np.uint8)
        why |= np.where(nmw, 64, 0).astype(np.uint8)
        S = {}
        for s in ('bid', 'ask'):
            P, Q = side[s]; S[s] = (P, Q, ~np.isnan(P), ~np.isnan(Q))
        allp = np.concatenate([S['bid'][0], S['ask'][0]], 1); allq = np.concatenate([S['bid'][1], S['ask'][1]], 1)
        if not _exact(allp, pp) or not _exact(allq, qp):
            return None, max(pp, _scale_of(allp, pp)), max(qp, _scale_of(allq, qp)), None
        nb_na = {}
        for s in ('bid', 'ask'):
            P, Q, PP, QP = S[s]; okP = PP & np.isfinite(P); okQ = QP & np.isfinite(Q)
            why |= np.where((PP != QP).any(1), 2, 0).astype(np.uint8)
            why |= np.where(((okP & (P <= 0)) | (okQ & (Q <= 0))).any(1), 4, 0).astype(np.uint8)
            fill = PP | QP
            why |= np.where((fill[:, 1:] & ~fill[:, :-1]).any(1), 8, 0).astype(np.uint8)
            both = okP[:, 1:] & okP[:, :-1]
            wrong = both & ~((P[:, 1:] > P[:, :-1]) if s == 'ask' else (P[:, 1:] < P[:, :-1]))
            why |= np.where(wrong.any(1), 16, 0).astype(np.uint8)
            why |= np.where(((PP & ~np.isfinite(P)) | (QP & ~np.isfinite(Q))).any(1), 128, 0).astype(np.uint8)
            nb_na[s] = np.cumprod(fill, 1).sum(1).astype(np.int8)
            for kind, X, ok, k in ((s + '_px', P, okP, pp), (s + '_qty', Q, okQ, qp)):
                I = np.where(ok, np.rint(X * (10.0 ** k)), 0).astype(np.int64)
                mx['px' if kind.endswith('px') else 'qty'] = max(mx['px' if kind.endswith('px') else 'qty'], int(I.max()) if I.size else 0)
                _put(_HASH_ONLY, '%s_%05d.npy' % (kind, b), _npy(_small(I)), content)   # edit 1: hashed, not kept
                lv[kind].append(I)
        bP, aP = S['bid'][0][:, 0], S['ask'][0][:, 0]
        cr = np.isfinite(bP) & np.isfinite(aP) & (bP >= aP)
        why |= np.where(cr, 32, 0).astype(np.uint8)
        F = np.concatenate([S['bid'][0], S['bid'][1], S['ask'][0], S['ask'][1]], 1)
        Fp = np.vstack([prev[0][None, :] if prev is not None else np.full((1, F.shape[1]), np.inf), F[:-1]])
        same = ((F == Fp) | (np.isnan(F) & np.isnan(Fp))).all(1)
        tt = np.where(st, t, -1).astype(np.int64); aa = np.where(st, a, -1).astype(np.int64)
        tprev = np.concatenate([[prev[1] if prev is not None else -2], tt[:-1]])
        dup = same & st & (tt == tprev)
        for k, v in (('t', tt), ('arr', aa), ('bad', why > 0), ('why', why), ('dup', dup), ('same', same),
                     ('line', np.arange(n0 + 2, n0 + n + 2, dtype=np.int32)), ('nb', nb_na['bid']), ('na', nb_na['ask'])):
            acc[k].append(v)
        prev = (F[-1].copy(), int(tt[-1])); n0 += n; b += 1
    rows = {k: (np.concatenate(v) if v else np.zeros(0)) for k, v in acc.items()}
    return rows, pp, qp, dict(blocks=b, max_px=mx['px'], max_qty=mx['qty'])


def _parse5(p, symbol, pp, qp, content, zf, lv):
    """edit 2: edit 1's _parse5 with the row rules in C (snaprules_v1): the same rows, members (hashed as edit 1), levels and extra"""
    _scale_of, _put, _npy, _small = M._scale_of, M._put, M._npy, M._small
    L = _rules()
    acc = {k: [] for k in ROW_ARRAYS}; prev = None; n0 = 0; mx = dict(px=0, qty=0); b = 0
    for kk in KINDS:
        lv[kk] = []
    p10p, p10q = 10.0 ** pp, 10.0 ** qp
    for n, nm, X in _blocks6(p, symbol):
        if n == 0:
            continue
        X = np.ascontiguousarray(X); nm = np.ascontiguousarray(nm)
        if L.snap_exact(_ptr(X), n, p10p, p10q):
            Lv = X[:, 2:].reshape(n, DEPTH, 4)
            allp = np.concatenate([Lv[:, :, 2], Lv[:, :, 0]], 1); allq = np.concatenate([Lv[:, :, 3], Lv[:, :, 1]], 1)
            return None, max(pp, _scale_of(allp, pp)), max(qp, _scale_of(allq, qp)), None
        why = np.empty(n, np.uint8); nb = np.empty(n, np.int8); na = np.empty(n, np.int8)
        I = {k: np.empty((n, DEPTH), np.int64) for k in ('bid_px', 'bid_qty', 'ask_px', 'ask_qty')}
        mxb = np.empty(2, np.int64); same = np.empty(n, np.uint8); dup = np.empty(n, np.uint8)
        tt = np.empty(n, np.int64); aa = np.empty(n, np.int64); lastF = np.empty(4 * DEPTH, np.float64); lt = np.empty(1, np.int64)
        pf = prev[0] if prev is not None else np.zeros(4 * DEPTH, np.float64)
        L.snap_rules(_ptr(X), n, p10p, p10q, _ptr(nm), 1 if prev is not None else 0, _ptr(pf), prev[1] if prev is not None else 0,
                     _ptr(why), _ptr(nb), _ptr(na), _ptr(I['bid_px']), _ptr(I['bid_qty']), _ptr(I['ask_px']), _ptr(I['ask_qty']),
                     _ptr(mxb), _ptr(same), _ptr(dup), _ptr(tt), _ptr(aa), _ptr(lastF), _ptr(lt))
        for s_ in ('bid', 'ask'):
            for kind in (s_ + '_px', s_ + '_qty'):
                _put(_HASH_ONLY, '%s_%05d.npy' % (kind, b), _npy(_small(I[kind])), content)   # edit 1: hashed, not kept
                lv[kind].append(I[kind])
        mx['px'] = max(mx['px'], int(mxb[0])); mx['qty'] = max(mx['qty'], int(mxb[1]))
        for k, v in (('t', tt), ('arr', aa), ('bad', why > 0), ('why', why), ('dup', dup.astype(bool)), ('same', same.astype(bool)),
                     ('line', np.arange(n0 + 2, n0 + n + 2, dtype=np.int32)), ('nb', nb), ('na', na)):
            acc[k].append(v)
        prev = (lastF, int(lt[0])); n0 += n; b += 1
    rows = {k: (np.concatenate(v) if v else np.zeros(0)) for k, v in acc.items()}
    return rows, pp, qp, dict(blocks=b, max_px=mx['px'], max_qty=mx['qty'])


def build_mem5(base, D, store=None):
    """edition 2's build_mem (lines 74 to 112 of 08751c13) with _parse5; (members, meta, levels {kind: (rows, 25) int64} or None)"""
    store = store or M.STORE
    p = M.path_of(store, base, D); symbol = base + 'USDT'
    has = os.path.exists(p)
    meta = dict(base=base, symbol=symbol, day=D, module=os.path.basename(M.THIS), module_sha16=M.MODULE_SHA16, block_rows=M.BLOCK,
                why_names={str(k): v for k, v in M.WHY.items()}, part=os.path.exists(p + '.part'), manifest=[], pp=0, qp=0, rows=0,
                blocks=0, max_px=0, max_qty=0, state='ROWS' if has else 'NO_FILE')
    rows = M._typed_empty(); zf = V2._MemZip(); content = {}; lv = {}
    if has:
        st = os.stat(p); meta['manifest'] = [[os.path.basename(p), st.st_size, M.sha16_file(p), st.st_mtime_ns]]
        with gzip.open(p, 'rb') as g:
            blank = len(g.read(1)) == 0
        if blank:
            meta['state'] = 'EMPTY'
        else:
            pp = qp = 0
            while True:
                zf = V2._MemZip(); content = {}; lv = {}
                r, pp2, qp2, extra = _parse5(p, symbol, pp, qp, content, zf, lv)     # Refused, ValueError, _NotClean: the caller
                if r is None:
                    pp, qp = pp2, qp2; continue
                break
            meta.update(pp=pp, qp=qp, slow=False, **extra)
            if len(r['t']):
                rows = r
            meta.update(rows=int(len(rows['t'])), state='ROWS' if len(rows['t']) else 'EMPTY')
    for k in ROW_ARRAYS:
        M._put(zf, k + '.npy', M._npy(rows[k]), content)
    meta['content'] = content
    levels = None
    if meta['state'] == 'ROWS':
        levels = {k: (np.concatenate(lv[k]) if len(lv[k]) > 1 else lv[k][0]) for k in KINDS}
        for k in KINDS:
            if levels[k].dtype != np.int64 or levels[k].shape != (meta['rows'], DEPTH):
                raise ChecksumError('%s %s: the %s levels are %s %s' % (base, D, k, levels[k].dtype, levels[k].shape))
    return zf.members, meta, levels


def stats():
    return dict(STATS)


class BookReader(V2.BookReader):
    """edition 2's reader; in memory mode pack() builds with build_mem5 (any file edition 4 would hand back: edition 2's build_mem)"""
    def pack(self, D):
        if not self.memory:
            return super().pack(D)
        if D in self._pk:
            return self._pk[D]
        back = False
        try:
            members, meta, levels = build_mem5(self.base, D, self.store)
            STATS['fast'] += 1
        except (_NotClean, ValueError):                 # ValueError: edition 1's own errors and Refused, decided again by edition 2
            back = True                                 # outside the except block: its traceback would keep _parse5's arrays alive
        if back:
            STATS['not_clean'] += 1
            members, meta = V2.build_mem(self.base, D, self.store); levels = None
        d = {k: V2._arr(members[k + '.npy']) for k in ROW_ARRAYS}
        d['meta'] = meta
        for n, b, h, m in meta['manifest']:
            if n in self.expected and self.expected[n] != h:
                raise ChecksumError('%s is %s, expected %s' % (n, h, self.expected[n]))
            self.sources[os.path.join(self.store, n)] = h
        if levels is not None:
            self._mem.pop(D, None); self._lv[D] = levels         # the levels are made: no member is read back
        else:
            self._mem[D] = members
        self._pk[D] = d
        return d
