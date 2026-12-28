"""lab3/build_day.py (LAB2, builder, 19 Oct 2026). Builds ONE day of the lab v3's lossless layer from the binary files
(LAB3_ARCH_V1 rev 7 729f0767, sections 5.1, 5.2, 5.4 steps 1, 2, 2b). Runs in a runner job on the Mac (pyarrow and numpy); the
reader side (binfmt, reader) stays standard Python. Tests first: tests/test_build_day_v1.py.

build_day(src_root, kind, day, out_root, groups=None) reads <src_root>/day=<day>/<GROUP>.parquet (kind 'l0bin' or 'x1'), and for every
(name, coin) of every group appends ONE block to <out_root>/series/<CODE>/<COIN>/<YYYY>.bin, CODE = GROUP.NAME (l0bin) or
X1.GROUP.NAME (x1). Rows keep the binary's order sorted stably by (as_of_us, known_at_us): ties keep file order; nothing merged or
dropped; full-duplicate rows are counted. Writes <out_root>/days/<day>/<kind>_<GROUP>.tsv (the manifest) last, so a group is done only
when its manifest exists. Refuses: a day already built for a code and coin (binfmt), an out_root inside a source root, a name that
cannot be a path, a source file whose schema lacks a binary field."""
import os, sys, time, hashlib, zlib, struct, fcntl
import numpy as np, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
from . import binfmt

TABLE_GROUPS = ('FIFTHS',)   # whole-day tables, ARCH 5.1 tables/ (not series/): never built here (LAB4 10:38:38Z: 51,100 names a day)
FIELDS = ['name', 'coin', 'as_of_us', 'value_kind', 'value_f64', 'value_txt', 'known_at_us', 'stale', 'empty_reason', 'flags']
SOURCE_ROOTS = ('${HOME_DIR}/volat_store/l0bin_y52', '${HOME_DIR}/volat_store/lab_v2', '${HOME_DIR}/volat_store/pct24_y52v3',
                '${DATA_DRIVE}/volat_addon_run6')   # the HOT root ${HOME_DIR}/volat_store/lab_v3 sits beside them (ARCH rev 9)

def sha16(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(8 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]

def _plain(col):
    a = col.combine_chunks() if isinstance(col, pa.ChunkedArray) else col
    return a.dictionary_decode() if pa.types.is_dictionary(a.type) else a

def _bitmap_np(valid):
    """valid: numpy bool array (True = has a value). Same bytes as binfmt._bitmap."""
    if valid.all():
        return b'\x00'
    return b'\x01' + np.packbits(~valid, bitorder='little').tobytes()

def _ints(a, dtype):
    valid = a.is_valid().to_numpy(zero_copy_only=False) if a.null_count else np.ones(len(a), bool)
    x = a.fill_null(0).to_numpy(zero_copy_only=False).astype(dtype, copy=False) if a.null_count else a.to_numpy(zero_copy_only=False).astype(dtype, copy=False)
    return x, valid

def _texts(a):
    a = _plain(a)
    if len(a) == 0:
        return struct.pack('<I', 0) + b''
    d = pc.dictionary_encode(a)                               # first-seen order, like binfmt's setdefault
    words = d.dictionary.to_pylist(); idx = d.indices
    codes = (idx.fill_null(-1).to_numpy(zero_copy_only=False).astype(np.int64) + 1).astype('<u4')
    wb = [w.encode('utf-8') for w in words]
    return (struct.pack('<I', len(wb)) + np.asarray([len(w) for w in wb], '<u4').tobytes() + b''.join(wb) + codes.tobytes())

def encode_block_arrow(t):
    """t: an Arrow table of one (name, coin) with the binary's fields, rows in final order. Returns the same bytes as
    binfmt.encode_block of the same rows (tested)."""
    n = t.num_rows; out = []
    a, av = _ints(_plain(t.column('as_of_us')), '<i8')
    a0 = np.where(av, a, 0).astype('<i8')
    st = np.empty(n, '<i8')
    if n:
        st[0] = a0[0]; st[1:] = np.diff(a0)
    out.append(_bitmap_np(av)); out.append(st.tobytes())
    k, kv = _ints(_plain(t.column('known_at_us')), '<i8')
    out.append(_bitmap_np(kv)); out.append(np.where(kv, k - a0, 0).astype('<i8').tobytes())
    v = _plain(t.column('value_f64'))
    vv = v.is_valid().to_numpy(zero_copy_only=False) if v.null_count else np.ones(n, bool)
    vb = v.fill_null(0.0).to_numpy(zero_copy_only=False) if v.null_count else v.to_numpy(zero_copy_only=False)
    vb = np.ascontiguousarray(vb, dtype='<f8').view('<u8')
    vb = np.where(vv, vb, np.uint64(0)).astype('<u8')
    out.append(_bitmap_np(vv)); out.append(vb.tobytes())
    for c in ('value_kind', 'stale'):
        x, xv = _ints(_plain(t.column(c)), np.int64)
        if ((x < -128) | (x > 127)).any():
            raise ValueError('%s outside int8' % c)
        out.append(_bitmap_np(xv)); out.append(np.where(xv, x, 0).astype('i1').tobytes())
    for c in ('value_txt', 'empty_reason', 'flags'):
        out.append(_texts(t.column(c)))
    return binfmt.BHEAD.pack(binfmt.BMAGIC, n) + zlib.compress(b''.join(out), 1)

ENCODE_THREADS = int(os.environ.get('LAB3_ENCODE_THREADS', '1'))   # 2 when the job declares 2 cores (zlib frees the GIL; profile J22843)

def _encoded(T, starts, ends, threads=None):
    """(start, end, block) for every block, in order. threads > 1: the blocks are encoded ahead on a pool, at most 2 x threads at once
    (memory bounded); the caller appends them one by one in the same order, so the files and the manifest are the same bytes."""
    threads = ENCODE_THREADS if threads is None else threads
    pairs = list(zip(starts, ends))
    enc = lambda se: encode_block_arrow(T.slice(int(se[0]), int(se[1] - se[0])))
    if threads <= 1 or len(pairs) < 2:
        for se in pairs:
            yield se[0], se[1], enc(se)
        return
    from concurrent.futures import ThreadPoolExecutor
    from collections import deque
    with ThreadPoolExecutor(max_workers=threads) as ex:
        q = deque(); it = iter(pairs)
        for se in it:
            q.append((se, ex.submit(enc, se)))
            if len(q) >= 2 * threads:
                break
        while q:
            se, f = q.popleft()
            blk = f.result()
            nxt = next(it, None)
            if nxt is not None:
                q.append((nxt, ex.submit(enc, nxt)))
            yield se[0], se[1], blk

def _codes_of(col):
    a = _plain(col)
    d = pc.dictionary_encode(a)
    return d.indices.fill_null(-1).to_numpy(zero_copy_only=False).astype(np.int64)

def _dups_by_key(T, nis, cis):
    """T sorted by (name, coin, as_of, known_at, row); nis, cis its name and coin codes. -> {(name code, coin code): rows equal in all
    10 fields to another row of that key, counted once each beyond the first}. Equal rows share (name, coin, as_of, known_at), so only
    rows in runs of equal keys are candidates; those are compared on every field (values by their 64 bits, nulls apart) in numpy."""
    n = T.num_rows
    if n < 2:
        return {}
    lo = -2 ** 63
    a = _plain(T.column('as_of_us')).fill_null(lo).to_numpy(zero_copy_only=False)
    k = _plain(T.column('known_at_us')).fill_null(lo).to_numpy(zero_copy_only=False)
    same = (nis[1:] == nis[:-1]) & (cis[1:] == cis[:-1]) & (a[1:] == a[:-1]) & (k[1:] == k[:-1])
    if not same.any():
        return {}
    cand = np.zeros(n, bool); cand[1:] |= same; cand[:-1] |= same
    idx = np.flatnonzero(cand); C = T.take(pa.array(idx))
    cols = [nis[idx], cis[idx], a[idx], k[idx],
            _plain(C.column('as_of_us')).is_valid().to_numpy(zero_copy_only=False).astype(np.int64),
            _plain(C.column('known_at_us')).is_valid().to_numpy(zero_copy_only=False).astype(np.int64)]
    v = _plain(C.column('value_f64'))
    cols.append(np.ascontiguousarray(v.fill_null(0.0).to_numpy(zero_copy_only=False), '<f8').view('<u8').astype(np.uint64).view(np.int64))
    cols.append(v.is_valid().to_numpy(zero_copy_only=False).astype(np.int64))
    for c in ('value_kind', 'stale'):
        x = _plain(C.column(c))
        cols.append(x.fill_null(0).to_numpy(zero_copy_only=False).astype(np.int64))
        cols.append(x.is_valid().to_numpy(zero_copy_only=False).astype(np.int64))
    for c in ('value_txt', 'empty_reason', 'flags'):
        cols.append(_codes_of(C.column(c)))
    M = np.stack(cols, axis=1)
    u, cnt = np.unique(M, axis=0, return_counts=True)
    out = {}
    for row, c in zip(u[cnt > 1], cnt[cnt > 1]):
        key = (int(row[0]), int(row[1])); out[key] = out.get(key, 0) + int(c) - 1
    return out

def _safe(part):
    if not part or '/' in part or part.startswith('.') or '\x00' in part:
        raise ValueError('cannot be a path part: %r' % part)
    return part

def series_path(out_root, code, coin, day):
    return os.path.join(out_root, 'series', _safe(code), _safe(coin), '%s.bin' % str(day)[:4])

LOCK_NAME = '.lab3_write.lock'

def root_lock(out_root):
    """ONE writer a root (ARCH 5.4 step 2b): an exclusive flock on <out_root>/.lab3_write.lock, held by the open file; refused at once
    if another writer holds it (J19157 and J19158 wrote the same year files at once, 19 Oct 11:08Z: never again)."""
    os.makedirs(out_root, exist_ok=True)
    fh = open(os.path.join(out_root, LOCK_NAME), 'a')
    try:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.close()
        raise RuntimeError('another writer holds %s: one writer a root' % os.path.join(out_root, LOCK_NAME))
    return fh

def build_day(src_root, kind, day, out_root, groups=None, log=print, codes=None):
    if kind not in ('l0bin', 'x1', 'lab'):
        raise ValueError('kind is l0bin, x1 or lab')
    lock = root_lock(out_root)
    try:
        if kind == 'lab':                                # 4.41: one LAB group a call (LAB when none given, or LABTOP)
            from . import labgroups as LG
            if groups and (len(groups) != 1 or groups[0] not in LG.GROUPS):
                raise ValueError('kind lab takes one group of %s, not %r' % (LG.GROUPS, groups))
            return _build_lab_day(src_root, day, out_root, codes, log, groups[0] if groups else 'LAB')
        return _build_day(src_root, kind, day, out_root, groups, log)
    finally:
        lock.close()

def lab_codes(cat=None):
    """the LAB.<name> codes of the catalog that are built (build not LEFT_OUT), sorted"""
    if cat is None:
        from . import catalog
        cat = catalog.Catalog()
    return sorted(c for c, r in cat.lines.items() if c.startswith('LAB.') and r.get('build', '') != 'LEFT_OUT')

def _build_lab_day(src_root, day, out_root, codes, log, group='LAB'):
    """kind 'lab' (kanban 4.8, ARCH 6.5): the lab's readings of one lab_v2 day as LAB.<name> blocks (lab_readings, LAB1 a352ae7e),
    appended under the caller's root lock; manifest days/<D>/lab_<GROUP>.tsv written last; source = the lab_v2 group files read.
    4.41: group LAB (the catalog's LAB codes but the split ones) or LABTOP (the 4 split codes, lab3/labgroups.py); a code of the
    other group is refused."""
    from . import lab_readings as LR, labgroups as LG
    ro = os.path.realpath(out_root)
    for s in SOURCE_ROOTS + (os.path.realpath(src_root),):
        if ro == s or ro.startswith(s.rstrip('/') + '/'):
            raise ValueError('out_root %s is inside a source root %s' % (out_root, s))
    if codes:
        codes = sorted(codes)
    else:
        codes = LG.codes_of(group) if group == 'LABTOP' else [c for c in lab_codes() if LG.lab_group(c) == 'LAB']
    other = [c for c in codes if LG.lab_group(c) != group]
    if other:
        raise ValueError('codes of another LAB group than %s: %s' % (group, other))
    man = os.path.join(out_root, 'days', str(day), 'lab_%s.tsv' % group)
    if os.path.exists(man):
        raise FileExistsError('%s exists: the lab readings of the day are built' % man)
    t0 = time.perf_counter()
    groups = LR.columns_by_group(src_root, day, [c[4:] for c in codes])
    files = sorted(os.path.join(src_root, 'minute', g, 'day=%s' % day, 'part-0.parquet') for g in groups)
    src_sha = hashlib.sha256(''.join('%s %s\n' % (f, sha16(f)) for f in files).encode()).hexdigest()[:16]
    blocks = LR.blocks_for_day(src_root, day, codes, binfmt)
    lines = []; nbytes = 0; nrows = 0
    for (code, coin) in sorted(blocks):
        blk = blocks[(code, coin)]
        slot = binfmt.append_day(series_path(out_root, code, coin, day), day, blk)
        n = binfmt.block_rows(blk); nrows += n; nbytes += len(blk)
        lines.append('%s\t%s\t%d\t%d\t%08x\t0' % (code, coin, n, len(blk), slot[3]))
    secs = time.perf_counter() - t0
    os.makedirs(os.path.dirname(man), exist_ok=True)
    tmp = man + '.part'
    with open(tmp, 'x') as fh:
        fh.write('# lab3 build_day lab %s %s source %s/minute/<group>/day=%s (%d files) sha16 %s seal_sha16 - rows %d blocks %d bytes %d '
                 'dup_rows 0 seconds %.1f codes %d\n' % (group, day, src_root, day, len(files), src_sha, nrows, len(lines), nbytes, secs, len(codes)))
        fh.write('code\tcoin\trows\tbytes\tcrc32\tdup_rows\n'); fh.write('\n'.join(lines) + ('\n' if lines else ''))
        fh.flush(); os.fsync(fh.fileno())
    os.rename(tmp, man)
    log('built lab %s %s rows %d blocks %d bytes %d %.1f s' % (group, day, nrows, len(lines), nbytes, secs))
    return [(group, nrows, len(lines), nbytes, 0, secs, src_sha)]

def _build_day(src_root, kind, day, out_root, groups, log):
    ro = os.path.realpath(out_root)
    for s in SOURCE_ROOTS + (os.path.realpath(src_root),):
        if ro == s or ro.startswith(s.rstrip('/') + '/'):
            raise ValueError('out_root %s is inside a source root %s' % (out_root, s))
    ddir = os.path.join(src_root, 'day=%s' % day)
    files = sorted(f for f in os.listdir(ddir) if f.endswith('.parquet'))
    if groups:
        bad = [g for g in groups if g in TABLE_GROUPS]
        if bad:
            raise ValueError('%s is a whole-day table (ARCH 5.1 tables/), not series: not built here' % bad)
        files = [f for f in files if f[:-8] in groups]
    skipped = [f for f in files if f[:-8] in TABLE_GROUPS]
    for f in skipped:
        log('skipped %s %s %s: a table, ARCH 5.1 tables/' % (kind, f[:-8], day))
    files = [f for f in files if f[:-8] not in TABLE_GROUPS]
    if kind == 'x1':                       # an add-on group of a day is built only when its producer sealed it (RUN6 SEAL_X1_<D>_<G>.tsv)
        unsealed = [f for f in files if not os.path.exists(os.path.join(ddir, 'SEAL_X1_%s_%s.tsv' % (day, f[:-8])))]
        for f in unsealed:
            log('skipped x1 %s %s: no SEAL_X1_%s_%s.tsv' % (f[:-8], day, day, f[:-8]))
        files = [f for f in files if f not in unsealed]
    res = []
    for f in files:
        g = f[:-8]; p = os.path.join(ddir, f); t0 = time.perf_counter()
        man = os.path.join(out_root, 'days', str(day), '%s_%s.tsv' % (kind, g))
        if os.path.exists(man):
            raise FileExistsError('%s exists: the group is built' % man)
        src_sha = sha16(p)
        seal = os.path.join(ddir, 'SEAL_X1_%s_%s.tsv' % (day, g))
        seal_sha = sha16(seal) if kind == 'x1' else '-'
        T = pq.read_table(p)
        miss = [c for c in FIELDS if c not in T.column_names]
        if miss:
            raise ValueError('%s lacks fields %s' % (p, miss))
        T = T.select(FIELDS)
        # memory (J18952: 5.8 GB peak on D1 when the whole table was decoded, sorted and copied): sort a light key table
        # (name index, coin index, as_of, known_at, file row) and take each block from T by its slice of the order
        def codes(col):
            a = col.combine_chunks() if isinstance(col, pa.ChunkedArray) else col
            if not pa.types.is_dictionary(a.type):
                a = pc.dictionary_encode(a)
            return a.indices.to_numpy(zero_copy_only=False).astype(np.int64), a.dictionary.to_pylist()
        ni, ndict = codes(T.column('name')); ci, cdict = codes(T.column('coin'))
        K = pa.table({'ni': ni, 'ci': ci, 'a': T.column('as_of_us'), 'k': T.column('known_at_us'),
                      'r': pa.array(np.arange(T.num_rows, dtype=np.int64))})
        order = pc.sort_indices(K, sort_keys=[('ni', 'ascending'), ('ci', 'ascending'), ('a', 'ascending'), ('k', 'ascending'),
                                              ('r', 'ascending')]).to_numpy()
        del K
        nis = ni[order]; cis = ci[order]; del ni, ci
        cut = np.flatnonzero((nis[1:] != nis[:-1]) | (cis[1:] != cis[:-1])) + 1
        starts = np.concatenate([[0], cut]).astype(np.int64) if T.num_rows else np.array([], np.int64)
        ends = np.concatenate([cut, [T.num_rows]]).astype(np.int64) if T.num_rows else np.array([], np.int64)
        nrows = T.num_rows
        T = T.take(pa.array(order)); del order        # one take, name/coin/reason/flags stay dictionary-coded (J19010: 1.58 GB, 45.6 s
                                                        # when each block was taken from the unsorted table)
        dup_of = _dups_by_key(T, nis, cis)           # once per group, vectorized (J19084: per-block counting made D1 45 s)
        lines = []; nbytes = 0; dups = sum(dup_of.values())
        for s, e, blk in _encoded(T, starts, ends):          # encoded on ENCODE_THREADS threads, appended here in order: one writer
            name = ndict[nis[s]]; coin = cdict[cis[s]]
            code = ('X1.%s.%s' if kind == 'x1' else '%s.%s') % (g, name)
            slot = binfmt.append_day(series_path(out_root, code, coin, day), day, blk)
            d = dup_of.get((int(nis[s]), int(cis[s])), 0); nbytes += len(blk)
            lines.append('%s\t%s\t%d\t%d\t%08x\t%d' % (code, coin, int(e - s), len(blk), slot[3], d))
        secs = time.perf_counter() - t0
        os.makedirs(os.path.dirname(man), exist_ok=True)
        tmp = man + '.part'
        with open(tmp, 'x') as fh:
            fh.write('# lab3 build_day %s %s %s source %s sha16 %s seal_sha16 %s rows %d blocks %d bytes %d dup_rows %d seconds %.1f\n' % (
                kind, g, day, p, src_sha, seal_sha, nrows, len(lines), nbytes, dups, secs))
            fh.write('code\tcoin\trows\tbytes\tcrc32\tdup_rows\n'); fh.write('\n'.join(lines) + ('\n' if lines else ''))
            fh.flush(); os.fsync(fh.fileno())
        os.rename(tmp, man)
        log('built %s %s %s rows %d blocks %d bytes %d dup %d %.1f s' % (kind, g, day, nrows, len(lines), nbytes, dups, secs))
        res.append((g, nrows, len(lines), nbytes, dups, secs, src_sha))
        del T
    return res

if __name__ == '__main__':
    # python -m lab3.build_day <src_root> <kind> <day> <out_root> [GROUP,GROUP]
    a = sys.argv[1:]
    build_day(a[0], a[1], a[2], a[3], groups=a[4].split(',') if len(a) > 4 else None)       # 4.41: lab takes LAB or LABTOP
