"""av_l2_inputs.py (Live/feed V1.5, LIVE4 31 Oct 2026; layer L2, the availability lane): what the lane reads, moved verbatim from
feed_v17_3_avail: the signed MANIFEST rows a seal wrote, a parquet file's key set, and the (stream, hour) pairs <out> already lists."""
import glob
import os

import pyarrow as pa
import pyarrow.parquet as pq

from av_l0_base import S0


def signed_rows(root, H):
    """the signed MANIFEST rows (stream, hour, kind, file, sha16, ...) that belong to the seal of H: its main files and the late files it wrote"""
    out = []
    for D in sorted({H[:8], S0.hour_add(H, -1)[:8]}):
        p = os.path.join(root, 'sealed', 'day=%s' % D, 'MANIFEST.tsv')
        if not os.path.exists(p): continue
        for l in open(p).read().splitlines()[1:]:
            c = l.split('\t')
            if c[2] == 'main' and c[1] == H: out.append(c)
            elif c[2] == 'late' and c[3].endswith('.late_by_%s.parquet' % H): out.append(c)
    return out


def keyset(path, key):
    t = pq.read_table(path, columns=key).to_pydict()
    return set(zip(*[t[k] for k in key]))


def done_pairs(out):
    """(stream, hour) pairs already listed in <out>'s AVAIL.tsv files."""
    done = set()
    for p in glob.glob(os.path.join(out, 'day=*', 'AVAIL.tsv')):
        for l in open(p).read().splitlines()[1:]:
            c = l.split('\t'); done.add((c[0], c[1]))
    return done


def _distinct_keys(path, key):
    """V1.10.4: the file's distinct key rows as an arrow table (a null cell is its own value, as in a Python set: a flag column per key
    beside the filled column), or None when a key column is not integer or string (then key_counts uses keyset)"""
    t = pq.read_table(path, columns=key); cols = {}
    for k in key:
        c = t.column(k); ty = c.type
        if not (pa.types.is_integer(ty) or pa.types.is_string(ty) or pa.types.is_large_string(ty)):
            return None
        cols['n|' + k] = c.is_null()
        cols['v|' + k] = c.fill_null(pa.scalar('' if pa.types.is_string(ty) or pa.types.is_large_string(ty) else 0, ty))
    del t
    x = pa.table(cols)
    return x.group_by(list(cols)).aggregate([])


def key_counts(signed_path, twin_path, key):
    """V1.10.4 (LIVE4 4 Dec 2026): (len(ks), len(kt), len(ks - kt), len(kt - ks))
    ks = keyset(signed_path), kt = keyset(twin_path), counted on arrow columns (distinct by group_by, differences by anti joins) instead
    of a Python set of tuples: a bookTicker hour (15-28 M rows) held two such sets, 12-16 GB, for 15-25 min every hour. The same four
    numbers (tests/avail/test_keycounts_v1.py). A key column of another type, or types that differ between the two files: keyset as before."""
    a = _distinct_keys(signed_path, key)
    b = _distinct_keys(twin_path, key) if a is not None else None
    if a is None or b is None or a.schema != b.schema:
        ks, kt = keyset(signed_path, key), keyset(twin_path, key)
        return len(ks), len(kt), len(ks - kt), len(kt - ks)
    names = a.column_names
    return (a.num_rows, b.num_rows, a.join(b, keys=names, join_type='left anti').num_rows, b.join(a, keys=names, join_type='left anti').num_rows)
