#!/usr/bin/env python3
"""prod_reader_book_snapshot_25_v2.py (EDGE1, 18 Oct 2026; the speed work, plan step 3; DRAFT for EDGE2's review). PAPER F258.
EDITION 2 = edition 1 (prod_reader_book_snapshot_25_v1.py by the JUDGE, its sha16 pinned in V1_SHA16 below, loaded from its own file as
a PRIVATE module and never edited) + ONE MEMORY MODE, nothing else. BookReader(..., memory=True) runs edition 1's own build line for line
(_parse with every row rule, the scale restarts, the blocks, _put's member bytes and content sha16s, the same meta, module and
module_sha16 included: they name the code that made the rows) but keeps the members in memory in place of a deflated zip on disk; pack()
gives the same row arrays and meta; levels() and blocks() the same values (int64), from the day's levels made once from the members, which
are then dropped (levels(D) for the whole day returns those arrays themselves, not a copy: callers must not write into them); in_force()
and silences() are edition 1's methods on the same pack. Without memory=True the class IS edition 1's (its pack file, its folder).
WHY (J16093, BTCUSDT 10 Sep 2025, 1,520,684 rows): edition 1's build 8.35 s, of which deflate 1.21 s, then the day job reads every level
member back (inflate, sha16 check, int64) to hand producers the levels; the add-on day job's packs are temporary, so memory skips both.
The tests (test_prod_reader_book_snapshot_25_v2.py) compare edition 1's pack file and edition 2's memory pack on planted files: rows,
meta, levels, blocks, in_force, silences, every case of edition 1 (clean, scale restart, bad rows, text in a number, empty, NO_FILE)."""
import hashlib, importlib.util, io, os, sys
import numpy as np

V1_NAME = 'prod_reader_book_snapshot_25_v1'
V1_SHA16 = 'dc08ebf5b8795e5b'
THIS = os.path.abspath(__file__)


def _sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


MODULE_SHA16 = _sha16_file(THIS)


class Stop(Exception):
    pass


def _v1_path():
    p = os.environ.get('SNAP25_V1')
    if p:
        return p
    for d in sys.path:
        q = os.path.join(d or '.', V1_NAME + '.py')
        if os.path.isfile(q):
            return q
    raise Stop('%s.py is not on the path' % V1_NAME)


def _load_v1():
    p = _v1_path()
    h = _sha16_file(p)
    if h != V1_SHA16:
        raise Stop('%s is %s, not the pinned edition 1 %s' % (p, h, V1_SHA16))
    sp = importlib.util.spec_from_file_location('_snap25_v1_private_for_v2', p)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


V1 = _load_v1()
Refused, ChecksumError, ROW_ARRAYS, KINDS, DEPTH = V1.Refused, V1.ChecksumError, V1.ROW_ARRAYS, V1.KINDS, V1.DEPTH


class _MemZip:
    """the zip edition 1's _put writes into, kept in memory: {member name: the .npy bytes}"""
    def __init__(self):
        self.members = {}

    def writestr(self, zi, data, compress_type=None, compresslevel=None):
        self.members[getattr(zi, 'filename', zi)] = data

    def close(self):
        pass


def build_mem(base, D, store=None):
    """edition 1's build_pack line for line, the members kept in memory: (members {name: npy bytes}, meta)"""
    M = V1
    store = store or M.STORE
    p = M.path_of(store, base, D); symbol = base + 'USDT'
    has = os.path.exists(p)
    meta = dict(base=base, symbol=symbol, day=D, module=os.path.basename(M.THIS), module_sha16=M.MODULE_SHA16, block_rows=M.BLOCK,
                why_names={str(k): v for k, v in M.WHY.items()}, part=os.path.exists(p + '.part'), manifest=[], pp=0, qp=0, rows=0,
                blocks=0, max_px=0, max_qty=0, state='ROWS' if has else 'NO_FILE')
    rows = M._typed_empty(); zf = _MemZip(); content = {}
    if has:
        st = os.stat(p); meta['manifest'] = [[os.path.basename(p), st.st_size, M.sha16_file(p), st.st_mtime_ns]]
        with M.gzip.open(p, 'rb') as g:
            blank = len(g.read(1)) == 0
        if blank:
            meta['state'] = 'EMPTY'
        else:
            pp = qp = 0; slow = False
            while True:
                zf = _MemZip(); content = {}
                try:
                    r, pp2, qp2, extra = M._parse(p, symbol, slow, pp, qp, content, zf)
                except Refused:
                    raise
                except ValueError:
                    if slow:
                        raise
                    slow = True; continue
                if r is None:
                    pp, qp = pp2, qp2; continue
                break
            meta.update(pp=pp, qp=qp, slow=slow, **extra)
            if len(r['t']):
                rows = r
            meta.update(rows=int(len(rows['t'])), state='ROWS' if len(rows['t']) else 'EMPTY')
    for k in ROW_ARRAYS:
        M._put(zf, k + '.npy', M._npy(rows[k]), content)
    meta['content'] = content
    return zf.members, meta


def _arr(b):
    return np.lib.format.read_array(io.BytesIO(b), allow_pickle=False)


class BookReader(V1.BookReader):
    def __init__(self, coin, store=V1.STORE, expected=None, symbol=None, packs=None, memory=False):
        super().__init__(coin, store=store, expected=expected, symbol=symbol, packs=packs)
        self.memory = bool(memory); self._mem = {}; self._lv = {}

    def pack(self, D):
        if not self.memory:
            return super().pack(D)
        if D in self._pk:
            return self._pk[D]
        members, meta = build_mem(self.base, D, self.store)
        d = {k: _arr(members[k + '.npy']) for k in ROW_ARRAYS}
        d['meta'] = meta
        for n, b, h, m in meta['manifest']:
            if n in self.expected and self.expected[n] != h:
                raise ChecksumError('%s is %s, expected %s' % (n, h, self.expected[n]))
            self.sources[os.path.join(self.store, n)] = h
        self._mem[D] = members; self._pk[D] = d
        return d

    def _levels_all(self, D):
        """the day's levels {kind: (rows, 25) int64}, made once from the members (then dropped)"""
        if D not in self._lv:
            pk = self.pack(D); n = pk['meta']['rows']; mem = self._mem.pop(D, {})
            out = {}; B = pk['meta']['block_rows']
            for k in KINDS:                                 # filled block by block, each member dropped once read (memory)
                out[k] = np.empty((n, DEPTH), np.int64); i = 0
                for b in range(pk['meta']['blocks']):
                    x = _arr(mem.pop('%s_%05d.npy' % (k, b))); m = len(x)
                    if i + m > n or (m != B and b != pk['meta']['blocks'] - 1):
                        raise ChecksumError('%s %s: the %s block %d has %d rows' % (self.base, D, k, b, m))
                    out[k][i:i + m] = x; i += m
                if i != n:
                    raise ChecksumError('%s %s: the %s levels hold %d rows, not %d' % (self.base, D, k, i, n))
            self._lv[D] = out
        return self._lv[D]

    def levels(self, D, rows=None, lo=0, hi=None, kinds=KINDS):
        if not self.memory:
            return super().levels(D, rows=rows, lo=lo, hi=hi, kinds=kinds)
        lv = self._levels_all(D); n = self.pack(D)['meta']['rows']
        if rows is None and lo == 0 and (hi is None or hi >= n):
            return {k: lv[k] for k in kinds}
        rows = np.arange(lo, n if hi is None else min(hi, n), dtype=np.int64) if rows is None else np.asarray(rows, dtype=np.int64)
        if rows.size and (rows.min() < 0 or rows.max() >= n):
            raise IndexError('rows outside 0 to %d' % (n - 1))
        return {k: lv[k][rows] for k in kinds}

    def blocks(self, D, kinds=KINDS):
        if not self.memory:
            yield from super().blocks(D, kinds=kinds)
            return
        pk = self.pack(D); n = pk['meta']['rows']; B = pk['meta']['block_rows']; lv = self._levels_all(D)
        for b in range(pk['meta']['blocks']):
            lo, hi = b * B, min(n, (b + 1) * B)
            yield lo, hi, {k: lv[k][lo:hi] for k in kinds}

    def forget(self, D):
        self._pk.pop(D, None); self._mem.pop(D, None); self._lv.pop(D, None)
