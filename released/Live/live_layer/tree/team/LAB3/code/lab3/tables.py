"""lab3/tables.py (LAB2, builder, 19 Oct 2026; kanban 4.17, ARCH 5.1 tables/). The whole-day tables of the lab v3 (not per coin):
<root>/tables/<TABLE>/<YYYY>.bin, the same 366-slot head as a series file (binfmt: the slot is the commit, a failed crc is NOT BUILT),
one block a day = 'T1', rows u32, then zlib level 1 of ONE arrow IPC stream of the day's rows, column by column (every value bit for bit:
NaN payloads, -0.0, nulls, '' apart from null). Tests first: tests/test_tables_v1.py.
PCT24 = the day's pct24_y52v3/day=<D>/<GROUP>.parquet files in name order, each row with its group (column 'group'); the manifest
days/<D>/table_PCT24.tsv (every file's sha16) is written last. Sized by J23163: 20251010 = 32 files, 126,864 rows, 10.9 MB a block,
encode 0.21 s, decode 0.034 s. PCTX = the add-on % tables, pctx_v1/day=<D>/X1.parquet (one file a day, pct24's columns, metric
X1.<G>.<Sxx>; EDGE1 16:44:32Z), the same way: build_pctx_day."""
import os, time, zlib, struct
import pyarrow as pa, pyarrow.ipc as ipc, pyarrow.parquet as pq
from . import binfmt
from .build_day import root_lock, sha16, SOURCE_ROOTS

TMAGIC = binfmt.TMAGIC
T2MAGIC = binfmt.T2MAGIC
PCT24 = 'PCT24'
PCTX = 'PCTX'

def encode_table(t):
    sink = pa.BufferOutputStream()
    with ipc.new_stream(sink, t.schema) as w:
        w.write_table(t)
    return binfmt.BHEAD.pack(TMAGIC, t.num_rows) + zlib.compress(sink.getvalue().to_pybytes(), 1)

def decode_table(block):
    magic, n = binfmt.BHEAD.unpack_from(block, 0)
    if magic != TMAGIC:
        raise ValueError('not a lab3 table block (magic %r)' % magic)
    t = ipc.open_stream(zlib.decompress(block[binfmt.BHEAD.size:])).read_all()
    if t.num_rows != n:
        raise ValueError('table block says %d rows, holds %d' % (n, t.num_rows))
    return t

def table_path(root, table, day):
    return os.path.join(root, 'tables', table, '%s.bin' % str(day)[:4])

def _stream(t):
    sink = pa.BufferOutputStream()
    with ipc.new_stream(sink, t.schema) as w:
        w.write_table(t)
    return sink.getvalue().to_pybytes()

def encode_groups(groups):
    """T2 (J23216: 20250924's COIN_C2 has no cut columns): the day's groups whose schemas differ, each its own arrow IPC stream, in order:
    'T2', rows u32, zlib 1 of [u32 groups] then a group [u16 name bytes, name, u64 stream bytes, stream]"""
    out = [struct.pack('<I', len(groups))]; n = 0
    for name, t in groups:
        nb = name.encode('utf-8'); sb = _stream(t); n += t.num_rows
        out += [struct.pack('<H', len(nb)), nb, struct.pack('<Q', len(sb)), sb]
    return binfmt.BHEAD.pack(T2MAGIC, n) + zlib.compress(b''.join(out), 1)

def decode_groups(block):
    """-> [(group, table)] of a T2 block, or of a T1 block split by its group column (the column dropped), in the files' order"""
    magic, n = binfmt.BHEAD.unpack_from(block, 0)
    if magic == TMAGIC:
        t = decode_table(block)
        names = list(dict.fromkeys(t.column('group').to_pylist()))
        import pyarrow.compute as pc
        return [(g, t.filter(pc.equal(t.column('group'), g)).drop(['group'])) for g in names]
    if magic != T2MAGIC:
        raise ValueError('not a lab3 table block (magic %r)' % magic)
    b = zlib.decompress(block[binfmt.BHEAD.size:]); at = 0
    (k,) = struct.unpack_from('<I', b, at); at += 4; out = []; rows = 0
    for _ in range(k):
        (ln,) = struct.unpack_from('<H', b, at); at += 2; name = b[at:at + ln].decode('utf-8'); at += ln
        (sl,) = struct.unpack_from('<Q', b, at); at += 8
        t = ipc.open_stream(b[at:at + sl]).read_all(); at += sl
        out.append((name, t)); rows += t.num_rows
    if rows != n or at != len(b):
        raise ValueError('T2 block says %d rows, holds %d (%d of %d bytes read)' % (n, rows, at, len(b)))
    return out

def read_table(root, table, day):
    """the day's table (one schema, with its group column), or binfmt.NOT_BUILT (no file, an empty slot, a block failing its crc);
    a T2 day (its groups' schemas differ, or a group has 0 rows) is refused here: read_groups"""
    b = binfmt.read_day(table_path(root, table, day), day)
    if b is not binfmt.NOT_BUILT and b[:2] == T2MAGIC:
        raise ValueError('%s %s is a T2 day (its groups have different schemas, or a group has 0 rows); read it with read_groups'
                         % (table, day))
    return b if b is binfmt.NOT_BUILT else decode_table(b)

def read_groups(root, table, day):
    """the day's [(group, table)] whatever the block (T1 or T2), each group's table as its parquet file; or binfmt.NOT_BUILT"""
    b = binfmt.read_day(table_path(root, table, day), day)
    return b if b is binfmt.NOT_BUILT else decode_groups(b)

def _outside_sources(out_root, src_root):
    ro = os.path.realpath(out_root)
    for s in SOURCE_ROOTS + (os.path.realpath(src_root),):
        if ro == s or ro.startswith(s.rstrip('/') + '/'):
            raise ValueError('out_root %s is inside a source root %s' % (out_root, s))

def build_pct24_day(pct_root, day, out_root, log=print):
    """one day of tables/PCT24 from pct24_y52v3/day=<D>/*.parquet"""
    return build_table_day(pct_root, PCT24, day, out_root, log)

def build_pctx_day(pctx_root, day, out_root, log=print):
    """one day of tables/PCTX from pctx_v1/day=<D>/X1.parquet"""
    return build_table_day(pctx_root, PCTX, day, out_root, log)

def build_table_day(pct_root, table, day, out_root, log=print):
    """one day of tables/<TABLE> from <src>/day=<D>/*.parquet (each file a group); refused: a day already built (a slot passing its crc,
    or the manifest), files whose schemas differ, a source with a 'group' column, no day folder, an out_root inside a source root"""
    _outside_sources(out_root, pct_root)
    ddir = os.path.join(pct_root, 'day=%s' % day)
    files = sorted(f for f in os.listdir(ddir) if f.endswith('.parquet'))        # FileNotFoundError when the day is not there
    if not files:
        raise FileNotFoundError('%s holds no parquet file' % ddir)
    man = os.path.join(out_root, 'days', str(day), 'table_%s.tsv' % table)
    lock = root_lock(out_root)
    try:
        if os.path.exists(man):
            raise FileExistsError('%s exists: the day of %s is built' % (man, table))
        t0 = time.perf_counter(); tabs = []; shas = []
        for f in files:
            p = os.path.join(ddir, f); shas.append((f, sha16(p)))
            t = pq.read_table(p); t = t.replace_schema_metadata(None)
            if 'group' in t.column_names:
                raise ValueError('%s already has a column named group' % p)
            tabs.append((f[:-8], t))
        if all(t.schema.equals(tabs[0][1].schema) and t.num_rows > 0 for g, t in tabs):   # one schema, no empty file: T1 (a 0-row
                                                                         # file has no row to carry its group: T2, LAB4 19:21:38Z)
            blk = encode_table(pa.concat_tables([t.append_column('group', pa.array([g] * t.num_rows, pa.string())) for g, t in tabs]))
        else:                                                            # schemas differ: T2, each group as its file
            blk = encode_groups(tabs)
        nrows = sum(t.num_rows for g, t in tabs); del tabs
        slot = binfmt.append_day(table_path(out_root, table, day), day, blk)       # FileExistsError when the slot is built
        secs = time.perf_counter() - t0
        os.makedirs(os.path.dirname(man), exist_ok=True)
        tmp = man + '.part'
        with open(tmp, 'x') as fh:
            fh.write('# lab3 table %s %s source %s rows %d bytes %d crc32 %08x files %d seconds %.2f\n'
                     % (table, day, ddir, nrows, len(blk), slot[3], len(files), secs))
            fh.write('file\tsha16\n'); fh.write(''.join('%s\t%s\n' % x for x in shas))
            fh.flush(); os.fsync(fh.fileno())
        os.rename(tmp, man)
        log('built table %s %s rows %d bytes %d files %d %.2f s' % (table, day, nrows, len(blk), len(files), secs))
        return {'rows': nrows, 'bytes': len(blk), 'files': len(files), 'seconds': secs, 'crc32': slot[3]}
    finally:
        lock.close()
