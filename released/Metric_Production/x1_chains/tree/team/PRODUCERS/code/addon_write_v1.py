"""addon_write_v1.py (EDGE1, edition 2, 18 Oct 2026; MX2; edition 1 1364542747251e23 kept as its twin; DRAFT in EDGE1's sandbox for EDGE2's
review; placed in layer 0 only by the JUDGE).
EDITION 2 = REVIEW_LEAD_EDGE2_WRITE_V1 (33413327b512e1d7) W1 to W3 and REVIEW_LEAD_EDGE2_SEAL_V2 SL1 (the chain): W1 a row's flags text by
the unique (bits, values, row) keys, no Python loop over rows; W2 the proof hashes the floats' RAW bits (the writer writes one canonical
NaN, so a file holding any other payload fails the proof); W3 code given as (path, sha16 at import) is recorded as given; SL1
write_group(..., extras={'carry': path, 'stats': path, 'fit': path, 'rawcheck': path}) names each file saved before the write with its
bytes and sha16 in MANIFEST_X1 ('# files' section), which the seal lists and carry_in reads.
THE ADD-ON WRITER (ADDON_ARCHITECTURE_V4 sections 2, 3, 10; PRODUCER_BUILD_WORKPACKAGE_V1 section 3; contract addon_contract_v1 edition 3).
One call per group-day, after phase B:
  write_group(D, group, names, NAMES, coins, root, code, sources, seconds=None, row_group_size=1 << 20) -> manifest dict
    1. REFUSES (WriteRefused, nothing written) on any contract problem: addon_contract_v1.check_output(names, NAMES, D, coins) must be [].
    2. Builds B's ten columns by numpy (B's format exactly, probed in job 16036 on l0bin_y52 day 20260308: name, coin dictionaries of
       int32 indices; as_of_us int64; value_kind int8 (0 empty, 1 float, 2 whole, 3 word: from the CARD, V4 section 2; never 4); value_f64
       double (ONE canonical NaN, bits 0x7ff8000000000000, on every empty and word row: proof pin P2); value_txt string (null on number and
       empty rows, the word on word rows); known_at_us int64; stale int8; empty_reason dictionary ('' on valued rows, the card's word
       otherwise); flags dictionary ('' or the rendered words, sorted, joined by ',' as prod_stamper_v2's stamp())); rows sorted by (name,
       coin label, as_of_us) by construction; decimals applied once by numpy.round.
    3. Hashes the decoded columns (P1: dictionary columns by their VALUES through a canonical sorted dictionary, never the writer's
       indices; P3: one hash per name beside the file's), writes the Parquet (zstd 1 on every column, dictionaries on name, coin,
       empty_reason, flags, statistics, row groups of row_group_size, format 2.6) to a temporary name in the day folder, reads it back,
       hashes again, and only if equal links it to <root>/day=<D>/<GROUP>.parquet (os.link: never over an existing file; the temporary
       name is then unlinked, the data stays under the final name).
    4. Writes <root>/day=<D>/MANIFEST_X1_<D>_<GROUP>.tsv (opened 'x': never over a file): the group row (rows, names, coins, cols_sha16,
       parquet_bytes, parquet_sha16, kinds, duplicates 0, seconds per phase, writer and contract sha16s, code and sources with sha16s) and
       one row per name (rows, its own cols_sha16, max_staleness_s, kinds).
  read_group(path) -> pyarrow Table (for tests and readers)
Coin labels are written exactly as given (B writes the roster's base symbols, 'AAVE', 'BTC'; MARKET rows for market scopes).
"""
import datetime as _dt
import hashlib
import os
import time

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

import addon_contract_v1 as C

SCHEMA = pa.schema([('name', pa.dictionary(pa.int32(), pa.string())), ('coin', pa.dictionary(pa.int32(), pa.string())),
                    ('as_of_us', pa.int64()), ('value_kind', pa.int8()), ('value_f64', pa.float64()), ('value_txt', pa.string()),
                    ('known_at_us', pa.int64()), ('stale', pa.int8()), ('empty_reason', pa.dictionary(pa.int32(), pa.string())),
                    ('flags', pa.dictionary(pa.int32(), pa.string()))])
KIND_CODE = {'float': 1, 'whole': 2, 'word': 3}
CANON_NAN = np.frombuffer(np.array([0x7ff8000000000000], dtype=np.uint64).tobytes(), dtype=np.float64)[0]
DICT_COLS = ['name', 'coin', 'empty_reason', 'flags']


class WriteRefused(Exception):
    pass


def _sha16_file(p):
    return C.sha16(p)


WRITER_SHA16 = _sha16_file(os.path.abspath(__file__))
CONTRACT_SHA16 = _sha16_file(os.path.abspath(C.__file__))


def _flags_text(sp, o, rows_lab):
    """the rendered flags text per row (shape of the name's arrays) and its words: one rendering per unique (bits, values, row) key (W1)"""
    fl = o['flags']
    shape = fl.shape
    fw = list(sp.get('flag_words') or [])
    if not fw or not fl.any():
        return np.zeros(shape, np.int32), ['']
    fa = o.get('flag_args', {}) or {}
    flat = fl.ravel()
    on = np.flatnonzero(flat != 0)
    cols, decode = [flat[on].astype(np.int64)], []
    argw = [w for w in fw if C.needs_arg(w)]
    for w in argw:
        a = fa.get(w)
        if a is None:
            cols.append(np.zeros(len(on), np.int64)); decode.append(None)
        elif np.asarray(a).dtype.kind in 'iu':
            cols.append(np.asarray(a).ravel()[on].astype(np.int64)); decode.append(None)
        else:
            u, inv = np.unique(np.asarray(a).ravel()[on], return_inverse=True)
            cols.append(inv.astype(np.int64)); decode.append(u)
    coin_needed = any((C.flag_parts(w) or (0, 0, 0))[2] == 'coin' for w in fw)
    row_of = on // shape[1]
    cols.append(row_of.astype(np.int64) if coin_needed else np.zeros(len(on), np.int64))
    uk, inv = np.unique(np.stack(cols, axis=1), axis=0, return_inverse=True)
    words, widx = [''], np.zeros(len(uk), np.int32)
    for i, k in enumerate(uk):
        args = {}
        for n, w in enumerate(argw):
            args[w] = int(k[1 + n]) if decode[n] is None else decode[n][int(k[1 + n])]
        txt = C.render_flags(int(k[0]), fw, args, rows_lab[int(k[-1])] if coin_needed else '')
        if txt not in words:
            words.append(txt)
        widx[i] = words.index(txt)
    idx = np.zeros(flat.shape, np.int32)
    idx[on] = widx[np.asarray(inv).ravel()]
    return idx.reshape(shape), words


def _columns(D, names, NAMES, coins):
    """the ten columns as numpy pieces, sorted by (name, coin label, as_of)"""
    parts = dict(name=[], coin=[], as_of=[], kind=[], v=[], txt_mask=[], txt=[], ka=[], st=[], er=[], fl=[])
    name_dict = sorted(names)
    labels = set()
    for s in name_dict:
        labels.update(C.scope_rows(NAMES[s]['scope'], coins))
    coin_dict = sorted(labels)
    coin_pos = {c: i for i, c in enumerate(coin_dict)}
    er_dict = ['']
    fl_dict = ['']
    spans = []
    start = 0
    for ni, s in enumerate(name_dict):
        sp, o = NAMES[s], names[s]
        lab = C.scope_rows(sp['scope'], coins)
        order = np.argsort(np.array(lab, dtype=object), kind='stable')
        u = C.grid(D, sp['grid'])
        R, P = len(lab), len(u)
        e = o['empty'][order]
        kind = np.where(e > 0, 0, KIND_CODE[sp['kind']]).astype(np.int8)
        v = o['value'][order].astype(np.float64)
        if sp.get('decimals') is not None:
            v = np.round(v, sp['decimals'])
        v = np.where((e > 0) | ~np.isfinite(v) | (kind == 3), CANON_NAN, v)
        reasons = list(sp.get('reasons') or [])
        er_map = np.zeros(len(reasons) + 1, np.int32)
        for k, w in enumerate(reasons):
            if w not in er_dict:
                er_dict.append(w)
            er_map[k + 1] = er_dict.index(w)
        fidx, fwords = _flags_text(sp, o, [lab[i] for i in range(R)])
        fidx = fidx[order]
        fl_map = np.zeros(len(fwords), np.int32)
        for k, w in enumerate(fwords):
            if w not in fl_dict:
                fl_dict.append(w)
            fl_map[k] = fl_dict.index(w)
        parts['name'].append(np.full(R * P, ni, np.int32))
        parts['coin'].append(np.repeat(np.array([coin_pos[lab[i]] for i in order], np.int32), P))
        parts['as_of'].append(np.tile(u, R))
        parts['kind'].append(kind.ravel())
        parts['v'].append(v.ravel())
        if sp['kind'] == 'word':
            t = o['value_txt'][order].ravel()
            m = (e.ravel() == 0)
            parts['txt_mask'].append(m); parts['txt'].append(t)
        else:
            parts['txt_mask'].append(np.zeros(R * P, bool)); parts['txt'].append(None)
        parts['ka'].append(o['known_at'][order].ravel().astype(np.int64))
        parts['st'].append(o['stale'][order].ravel().astype(np.int8))
        parts['er'].append(er_map[e.ravel().astype(np.int64)])
        parts['fl'].append(fl_map[fidx.ravel()])
        spans.append((s, start, start + R * P))
        start += R * P
    return parts, name_dict, coin_dict, er_dict, fl_dict, spans


def _table(parts, name_dict, coin_dict, er_dict, fl_dict):
    cat = lambda k: np.concatenate(parts[k]) if parts[k] else np.zeros(0)
    n = int(sum(len(x) for x in parts['as_of']))
    pieces = [pa.nulls(len(m), pa.string()) if t is None else pa.array(np.where(m, t, None).astype(object), type=pa.string())
              for m, t in zip(parts['txt_mask'], parts['txt'])]
    txt_arr = pa.concat_arrays(pieces) if pieces else pa.nulls(0, pa.string())
    cols = [pa.DictionaryArray.from_arrays(pa.array(cat('name'), pa.int32()), pa.array(name_dict, pa.string())),
            pa.DictionaryArray.from_arrays(pa.array(cat('coin'), pa.int32()), pa.array(coin_dict, pa.string())),
            pa.array(cat('as_of'), pa.int64()), pa.array(cat('kind'), pa.int8()), pa.array(cat('v'), pa.float64()), txt_arr,
            pa.array(cat('ka'), pa.int64()), pa.array(cat('st'), pa.int8()),
            pa.DictionaryArray.from_arrays(pa.array(cat('er'), pa.int32()), pa.array(er_dict, pa.string())),
            pa.DictionaryArray.from_arrays(pa.array(cat('fl'), pa.int32()), pa.array(fl_dict, pa.string()))]
    return pa.Table.from_arrays(cols, schema=SCHEMA)


def _canon_columns(tbl):
    """each column once in a canonical numpy form: dictionary columns as (sorted unique values, rank per row) through unified
    dictionaries (P1: never the writer's indices; row groups each carry their own dictionary page), floats with one canonical NaN (P2),
    strings as (valid mask, the column), the rest as numpy"""
    out = []
    for nm in tbl.column_names:
        col = tbl.column(nm)
        if pa.types.is_dictionary(col.type):
            c = col.unify_dictionaries().combine_chunks()
            d = c.dictionary.to_pylist()
            idx = c.indices.to_numpy(zero_copy_only=False)
            order = sorted(range(len(d)), key=lambda i: d[i])
            rank = np.empty(len(d), np.int64); rank[order] = np.arange(len(d))
            out.append((nm, 'dict', ([d[i] for i in order], rank[idx] if len(idx) else np.zeros(0, np.int64))))
        elif pa.types.is_string(col.type):
            c = col.combine_chunks()
            out.append((nm, 'str', (c.is_valid().to_numpy(zero_copy_only=False), c)))
        elif pa.types.is_floating(col.type):
            out.append((nm, 'raw', col.to_numpy().view(np.uint64)))     # W2: the raw bits (the writer wrote one canonical NaN)
        else:
            out.append((nm, 'raw', col.to_numpy()))
    return out


def table_hashes(tbl, spans):
    """({name: cols_sha16 of its rows, from that name's own decoded values (P3)}, then the file's cols_sha16 = the hash of the column
    names and the per-name digests in name order); returns (cols_sha16, {name: sha16})"""
    cols = _canon_columns(tbl)
    per, whole = {}, hashlib.sha256()
    whole.update('\x1f'.join(tbl.column_names).encode())
    for s, lo, hi in spans:
        h = hashlib.sha256()
        for nm, kind, x in cols:
            h.update(nm.encode())
            if kind == 'dict':
                vals, rk = x
                sl = rk[lo:hi]
                present = np.bincount(sl, minlength=len(vals)) > 0          # O(n): ranks are small integers
                remap = np.cumsum(present) - 1
                h.update('\x1f'.join(vals[i] for i in np.flatnonzero(present)).encode('utf-8'))
                h.update(remap[sl].astype(np.int32).tobytes())
            elif kind == 'str':
                valid, c = x
                v = valid[lo:hi]
                h.update(v.tobytes())
                if v.any():
                    h.update('\x1f'.join(c.slice(lo, hi - lo).filter(pa.array(v)).to_pylist()).encode('utf-8'))
            else:
                h.update(x[lo:hi].tobytes())
        dg = h.digest()
        per[s] = dg.hex()[:16]
        whole.update(s.encode()); whole.update(dg)
    return whole.hexdigest()[:16], per


def _spans_of(tbl):
    """the name spans of a table read back (rows sorted by name): [(name, lo, hi)]"""
    c = tbl.column('name').unify_dictionaries().combine_chunks()
    idx = c.indices.to_numpy(zero_copy_only=False)
    d = c.dictionary.to_pylist()
    out = []
    if len(idx) == 0:
        return out
    cut = np.flatnonzero(idx[1:] != idx[:-1]) + 1
    bounds = np.concatenate([[0], cut, [len(idx)]])
    for a, b in zip(bounds[:-1], bounds[1:]):
        out.append((d[idx[a]], int(a), int(b)))
    return out


def manifest_of(root, D, group):
    """(the group row as a dict, {kind: (path relative to root, bytes, sha16)} of the '# files' section) of MANIFEST_X1_<D>_<G>.tsv, or
    (None, {}) when there is no manifest"""
    p = os.path.join(root, 'day=%s' % D, 'MANIFEST_X1_%s_%s.tsv' % (D, group))
    if not os.path.isfile(p):
        return None, {}
    lines = open(p).read().splitlines()
    row = dict(zip(lines[1].split('\t'), lines[2].split('\t')))
    files = {}
    if '# files' in lines:
        for l in lines[lines.index('# files') + 2:]:
            if l.strip():
                k, rel, n, h = l.split('\t')
                files[k] = (rel, int(n), h)
    return row, files


def read_group(path):
    return pq.read_table(path)


def _code_list(code):
    """W3: (path, sha16 taken when the job loaded it) kept as given; a bare path is hashed now (and said so with '@now')"""
    out = []
    for c in code:
        if isinstance(c, (tuple, list)):
            out.append('%s@%s' % (os.path.basename(c[0]), c[1]))
        else:
            out.append('%s@%s@now' % (os.path.basename(c), _sha16_file(c)))
    return ';'.join(out)


def write_group(D, group, names, NAMES, coins, root, code, sources, seconds=None, row_group_size=1 << 20, extras=None):
    t0 = time.perf_counter()
    prob = C.check_output(names, NAMES, D, coins)
    if prob:
        raise WriteRefused('%s %s: %d contract problems, nothing written: %s' % (group, D, len(prob), '; '.join(prob[:5])))
    day = os.path.join(root, 'day=%s' % D)
    final = os.path.join(day, '%s.parquet' % group)
    man = os.path.join(day, 'MANIFEST_X1_%s_%s.tsv' % (D, group))
    for p in (final, man):
        if os.path.exists(p):
            raise WriteRefused('%s exists: never written over' % p)
    for kind, path in (extras or {}).items():
        if kind not in ('carry', 'stats', 'fit', 'rawcheck') or not os.path.isfile(path):
            raise WriteRefused('extras[%s] = %s: a carry, stats, fit or rawcheck file saved before the write' % (kind, path))
    parts, name_dict, coin_dict, er_dict, fl_dict, spans = _columns(D, names, NAMES, coins)
    tbl = _table(parts, name_dict, coin_dict, er_dict, fl_dict)
    t1 = time.perf_counter()
    h_before, per_before = table_hashes(tbl, spans)
    t2 = time.perf_counter()
    os.makedirs(day, exist_ok=True)
    tmp = os.path.join(day, '.%s.parquet.tmp_%d' % (group, os.getpid()))
    if os.path.exists(tmp):
        raise WriteRefused('%s exists: a writer of this group-day is running or died; move it aside first' % tmp)
    pq.write_table(tbl, tmp, compression='zstd', compression_level=1, use_dictionary=DICT_COLS, write_statistics=True,
                   row_group_size=row_group_size, version='2.6')
    t3 = time.perf_counter()
    back = pq.read_table(tmp)
    h_after, per_after = table_hashes(back, _spans_of(back))
    t4 = time.perf_counter()
    if h_after != h_before or per_after != per_before:
        raise WriteRefused('%s %s: the column proof differs after the write (%s vs %s); the temporary file %s is kept for the look'
                           % (group, D, h_before, h_after, tmp))
    os.link(tmp, final)                      # never over an existing file (FileExistsError)
    os.unlink(tmp)                           # the data stays under the final name
    pbytes = os.path.getsize(final)
    psha = _sha16_file(final)
    kinds = np.bincount(np.concatenate(parts['kind']).astype(np.int64), minlength=4)
    md = pq.ParquetFile(final).metadata
    row = dict(group=group, day=D, rows=tbl.num_rows, names=len(name_dict), coins=len(coin_dict), row_groups=md.num_row_groups,
               cols_sha16=h_before, parquet_bytes=pbytes, parquet_sha16=psha,
               kinds='EMPTY=%d,FLOAT=%d,WHOLE=%d,WORD=%d' % tuple(int(x) for x in kinds[:4]), duplicates=0,
               s_build='%.3f' % (t1 - t0), s_hash='%.3f' % (t2 - t1), s_write='%.3f' % (t3 - t2), s_proof='%.3f' % (t4 - t3),
               s_producer='' if seconds is None else '%.3f' % seconds, writer_sha16=WRITER_SHA16, contract_sha16=CONTRACT_SHA16,
               code=_code_list(code),
               sources=';'.join('%s@%s' % (k, v) for k, v in sources),
               written_utc=_dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
    cols = list(row)
    lines = ['# MANIFEST_X1 (addon_write_v1.py %s, addon_contract_v1.py %s): group %s day %s' % (WRITER_SHA16, CONTRACT_SHA16, group, D),
             '\t'.join(cols), '\t'.join(str(row[k]) for k in cols),
             '# names', '\t'.join(['name', 'rows', 'cols_sha16', 'max_staleness_s', 'scope', 'grid', 'kind'])]
    for s, lo, hi in spans:
        sp = NAMES[s]
        lines.append('\t'.join([s, str(hi - lo), per_before[s], str(sp.get('max_staleness_s')), sp['scope'], sp['grid'], sp['kind']]))
    lines += ['# files', '\t'.join(['kind', 'path', 'bytes', 'sha16'])]
    for kind, path in sorted((extras or {}).items()):
        lines.append('\t'.join([kind, os.path.relpath(path, root), str(os.path.getsize(path)), _sha16_file(path)]))
    with open(man, 'x') as f:
        f.write('\n'.join(lines) + '\n')
    row['manifest'] = man
    row['manifest_sha16'] = _sha16_file(man)
    row['name_sha16'] = per_before
    row['s_total'] = '%.3f' % (time.perf_counter() - t0)
    return row
