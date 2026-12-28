"""x1_lab_v2.py (EDGE1, 20 Oct 2026, 6.9 edit 36: = v1 with (a) each code's rows handed to write_part one coin at a time (x1_part_v4.codes_lazy over the day's columns: J27587 COST peaked 9.33 GB with every row held), (b) the tail found with integer keys, no string per row, (c) the part's coins by lab3.parts.part_coins (LAB2 item 1, rule 32), (d) a rerun after a crash between the tail and the manifest accepts an existing tail of the same sha16, another is refused (LAB2 item 2). Below: v1 text.) x1_lab_v1.py (EDGE1, 20 Oct 2026; kanban 6.9 edit 35, LAB1 11:39:11Z, the owner 13:38 Berlin: 'write the ONE format directly, no
Parquet'): a producer-day written straight into the lab_days part X1.<P> through lab3.write (the one writer), no X1 Parquet.
THE ROWS: addon_write_v1 builds the day's table in memory as for the Parquet (C.check_output first, _columns, _table, table_hashes:
  the same columns and the same cols_sha16, kept in the manifest, so the RUN6 compare stays); x1_part_v3.codes_of with
  x1_part_v3.rows_of_table (THE row mapping, also the Parquet path's) makes write_part's codes.
D-1: lab3's C1 reads D-1 only for 00:00 to 00:59 and answers with the LAST row in (as_of, known_at, text, reason, day, position) order
  among rows known by t; every X1 row is known by its own as_of (contract), so of D-1's rows only those at each (name, coin)'s last
  as_of can answer on D: the TAIL. tail_of(table) keeps exactly those rows; the pass hands D's tail to D+1 in memory, and saves it as
  <x1>/tail/<G>/<D>.npz (plain arrays, no pickle), named with its bytes and sha16 in D's manifest '# files' (kind 'tail'), read back
  by tail_in(x1, G, D-1) for a D+1 built in another job (refused by name when missing or changed, as the CARRY); a D-1 made as
  Parquet (RUN6's 0309) gives the tail of its Parquet, checked by the manifest's parquet_sha16 (O2). Test: the part equals
  x1_part_v2/v3 of the old D and D-1 Parquet, byte for byte (test_x1_lab_v1).
UNDER THE X1 CONTRACT every coin of D has its own row at every grid point (00:00 on), so D-1's tail answers no cell of a valid day:
  mutants that drop it (mutants_x1_lab_v1 X1, X7) are equivalent there; it is kept so the part is x1_part's of D and D-1 exactly.
STATE stays in --x1: MANIFEST_X1 (parquet_bytes 0, parquet_sha16 'none', lab_part, lab_index_sha16), SEAL_X1 (the manifest, the
  extras and the part's index sha16), CARRY, stats, fit, rawcheck, tail."""
import datetime as _dt, hashlib, os
import numpy as np

US = 1_000_000
TAIL_COLS = ('name', 'coin', 'as_of_us', 'known_at_us', 'value_kind', 'value_f64', 'f64_null', 'value_txt', 'txt_null',
             'empty_reason', 'er_null', 'stale')


class LabWriteRefused(Exception):
    pass


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def tail_of(tbl):
    """{column: numpy array} of the rows at each (name, coin)'s last as_of, in table order (v2: integer keys from the dictionary
    indices, no string per row)"""
    def idx(c):
        c = tbl.column(c).combine_chunks()
        if hasattr(c.type, 'value_type'):
            return c.dictionary.to_pylist(), c.indices.to_numpy(zero_copy_only=False).astype(np.int64)
        vals = c.to_pylist(); labels = sorted(set(vals)); pos = {v: i for i, v in enumerate(labels)}
        return labels, np.array([pos[v] for v in vals], np.int64)
    nl, ni = idx('name'); cl, cix = idx('coin')
    a = np.asarray(tbl.column('as_of_us').to_numpy(zero_copy_only=False), np.int64)
    key = ni * (len(cl) + 1) + cix
    uk, inv = np.unique(key, return_inverse=True)
    mx = np.full(len(uk), np.iinfo(np.int64).min, np.int64); np.maximum.at(mx, inv, a)
    keep = np.flatnonzero(a == mx[inv])
    sub = tbl.take(keep)
    f = sub.column('value_f64'); t = sub.column('value_txt'); er = sub.column('empty_reason')
    tv = t.to_pylist(); ev = er.to_pylist()
    return dict(name=np.array([nl[i] for i in ni[keep].tolist()], dtype=str), coin=np.array([cl[i] for i in cix[keep].tolist()], dtype=str),
                as_of_us=a[keep], known_at_us=np.asarray(sub.column('known_at_us').to_numpy(zero_copy_only=False), np.int64),
                value_kind=np.asarray(sub.column('value_kind').to_numpy(zero_copy_only=False), np.int64),
                value_f64=np.asarray(f.fill_null(0.0).to_numpy(zero_copy_only=False), np.float64),
                f64_null=np.asarray(f.is_null().to_numpy(zero_copy_only=False), bool),
                value_txt=np.array(['' if x is None else x for x in tv], dtype=str), txt_null=np.array([x is None for x in tv], bool),
                empty_reason=np.array(['' if x is None else x for x in ev], dtype=str), er_null=np.array([x is None for x in ev], bool),
                stale=np.asarray(sub.column('stale').fill_null(0).to_numpy(zero_copy_only=False), np.int64))


def tail_table(tail):
    """the tail as a table rows_of_table reads (nulls restored)"""
    import pyarrow as pa
    n = len(tail['name'])
    f = pa.array(tail['value_f64'], pa.float64(), mask=np.asarray(tail['f64_null'], bool))
    t = pa.array([None if tail['txt_null'][i] else str(tail['value_txt'][i]) for i in range(n)], pa.string())
    e = pa.array([None if tail['er_null'][i] else str(tail['empty_reason'][i]) for i in range(n)], pa.string())
    return pa.table({'name': [str(x) for x in tail['name']], 'coin': [str(x) for x in tail['coin']],
                     'as_of_us': pa.array(tail['as_of_us'], pa.int64()), 'known_at_us': pa.array(tail['known_at_us'], pa.int64()),
                     'value_kind': pa.array(tail['value_kind'], pa.int8()), 'value_f64': f, 'value_txt': t, 'empty_reason': e,
                     'stale': pa.array(tail['stale'], pa.int8())})


def tail_path(x1_root, G, D):
    return os.path.join(x1_root, 'tail', G, '%s.npz' % D)


def tail_save(x1_root, G, D, tail):
    p = tail_path(x1_root, G, D)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + '.tmp_%d' % os.getpid()
    with open(tmp, 'xb') as f:
        np.savez(f, **{k: tail[k] for k in TAIL_COLS})
    if os.path.exists(p):                            # v2 (LAB2 item 2): a rerun after a crash before the manifest
        if sha16(p) == sha16(tmp):
            os.unlink(tmp); return p                 # the same tail: kept
        raise LabWriteRefused('%s exists with other bytes (%s, now %s): refused, never written over' % (p, sha16(p), sha16(tmp)))
    os.link(tmp, p); os.unlink(tmp)                  # never over an existing tail (FileExistsError)
    return p


def tail_in(x1_root, G, D_prev):
    """D-1's tail through D-1's MANIFEST_X1 '# files' (bytes, sha16): refused when the manifest names none or the file differs"""
    import addon_write_v1 as W
    row, files = W.manifest_of(x1_root, D_prev, G)
    if row is None:
        raise LabWriteRefused('%s %s: D-1 not built (no MANIFEST_X1): no tail, refused' % (G, D_prev))
    if 'tail' not in files:                         # a Parquet day (RUN6, edits before 35): the tail of its Parquet, checked by sha16
        pq_path = os.path.join(x1_root, 'day=%s' % D_prev, '%s.parquet' % G)
        if row.get('parquet_sha16') in (None, '', 'none') or not os.path.isfile(pq_path) or sha16(pq_path) != row.get('parquet_sha16'):
            raise LabWriteRefused('%s %s: D-1\'s manifest names no tail and no Parquet of its sha16: refused, never guessed' % (G, D_prev))
        import pyarrow.parquet as pq
        return tail_of(pq.read_table(pq_path))
    rel, n, h = files['tail']; p = os.path.join(x1_root, rel)
    if not os.path.isfile(p) or os.path.getsize(p) != n or sha16(p) != h:
        raise LabWriteRefused('%s %s: the tail %s is not the one D-1\'s manifest names (%d %s): refused' % (G, D_prev, p, n, h))
    with np.load(p, allow_pickle=False) as z:
        return {k: z[k] for k in TAIL_COLS}


def _names_in(tbl):
    return sorted(set(str(x) for x in tbl.column('name').to_pylist()))


def _by_name(tbl, s):
    import pyarrow.compute as pc
    return tbl.filter(pc.equal(tbl.column('name').cast('string') if hasattr(tbl.column('name').type, 'value_type') else tbl.column('name'), s))


def write_group_lab(D, group, names, NAMES, coins, x1_root, lab_root, code, sources, prev_tail=None, no_prev=False, seconds=None,
                    extras=None, metrics_path=None):
    """-> (manifest row, D's tail): the part X1.<group> of D in lab_root, the manifest and seal of D in x1_root (no Parquet)"""
    import addon_contract_v1 as C
    import addon_write_v1 as W
    import x1_part_v4 as XP
    from lab3 import write as LW
    t0 = _dt.datetime.now(_dt.timezone.utc)
    prob = C.check_output(names, NAMES, D, coins)
    if prob:
        raise LabWriteRefused('%s %s: %d contract problems, nothing written: %s' % (group, D, len(prob), '; '.join(prob[:5])))
    if (prev_tail is None) == (not no_prev):
        raise LabWriteRefused('%s %s: a D-1 tail XOR no_prev (FIRST_DAYS), never neither or both' % (group, D))
    day = os.path.join(x1_root, 'day=%s' % D)
    man = os.path.join(day, 'MANIFEST_X1_%s_%s.tsv' % (D, group))
    if os.path.exists(man):
        raise LabWriteRefused('%s exists: never written over' % man)
    for kind, path in (extras or {}).items():
        if kind not in ('carry', 'stats', 'fit', 'rawcheck') or not os.path.isfile(path):
            raise LabWriteRefused('extras[%s] = %s: a carry, stats, fit or rawcheck file saved before the write' % (kind, path))
    parts, name_dict, coin_dict, er_dict, fl_dict, spans = W._columns(D, names, NAMES, coins)
    names.clear()                                                                        # r2: the producer's arrays are in parts now (memory; the caller reads no name after the write)
    tbl = W._table(parts, name_dict, coin_dict, er_dict, fl_dict)
    h, per = W.table_hashes(tbl, spans)
    kinds = np.bincount(np.concatenate(parts['kind']).astype(np.int64), minlength=4)
    nn, nc = len(name_dict), len(coin_dict)
    del parts                                                                            # r2: the numpy pieces freed (memory)
    tail = tail_of(tbl)
    ptbl = tail_table(prev_tail) if prev_tail is not None else None
    nrows = tbl.num_rows
    codes, cat = XP.codes_lazy(int(D), group, tbl, spans, ptbl, no_prev, metrics_path)   # v2: one coin's rows at a time
    del tbl                                                                              # r2: only its value_txt column stays (cols)
    from lab3 import parts as LPT
    lab_coins = LPT.part_coins(coins, [cat[k].get('scope', 'coin') for k in codes])           # v2: rule 32's one rule (coins A..Z, MARKET last)
    ix = LW.write_part(lab_root, int(D), 'X1.%s' % group, codes, lab_coins, catalog={k: cat[k] for k in codes})
    ixp = os.path.join(lab_root, 'day=%s' % D, 'X1.%s' % group, 'index.json')
    ixsha = sha16(ixp)
    os.makedirs(day, exist_ok=True)
    ex = dict(extras or {}); ex['tail'] = tail_save(x1_root, group, D, tail)
    row = dict(group=group, day=D, rows=nrows, names=nn, coins=nc, row_groups=0, cols_sha16=h,
               parquet_bytes=0, parquet_sha16='none', lab_part='X1.%s' % group, lab_root=lab_root, lab_index_sha16=ixsha,
               kinds='EMPTY=%d,FLOAT=%d,WHOLE=%d,WORD=%d' % tuple(int(x) for x in kinds[:4]), duplicates=0,
               s_producer='' if seconds is None else '%.3f' % seconds, writer_sha16=W.WRITER_SHA16, contract_sha16=W.CONTRACT_SHA16,
               code=W._code_list(code), sources=';'.join('%s@%s' % (k, v) for k, v in sources),
               written_utc=_dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
    cols = list(row)
    lines = ['# MANIFEST_X1 (x1_lab_v1, addon_write_v1.py %s columns, no Parquet: the values are lab_days part X1.%s): group %s day %s'
             % (W.WRITER_SHA16, group, group, D), '\t'.join(cols), '\t'.join(str(row[k]) for k in cols),
             '# names', '\t'.join(['name', 'rows', 'cols_sha16', 'max_staleness_s', 'scope', 'grid', 'kind'])]
    for s, lo, hi in spans:
        sp = NAMES[s]
        lines.append('\t'.join([s, str(hi - lo), per[s], str(sp.get('max_staleness_s')), sp['scope'], sp['grid'], sp['kind']]))
    lines += ['# files', '\t'.join(['kind', 'path', 'bytes', 'sha16'])]
    for kind, path in sorted(ex.items()):
        lines.append('\t'.join([kind, os.path.relpath(path, x1_root), str(os.path.getsize(path)), sha16(path)]))
    with open(man, 'x') as f:
        f.write('\n'.join(lines) + '\n')
    seal = os.path.join(day, 'SEAL_X1_%s_%s.tsv' % (D, group))
    rows = ['%s\t%d\t%s' % (os.path.relpath(p, x1_root), os.path.getsize(p), sha16(p)) for p in [man] + [ex[k] for k in sorted(ex)]]
    rows.append('lab:%s\t%d\t%s' % (os.path.relpath(ixp, lab_root), os.path.getsize(ixp), ixsha))
    with open(seal, 'x') as f:
        f.write('# x1 seal (x1_lab_v1, no Parquet); day %s; group %s; sealed %s\npath\tsize\tsha16\n%s\n'
                % (D, group, t0.strftime('%Y-%m-%dT%H:%M:%SZ'), '\n'.join(rows)))
    row['manifest'] = man; row['manifest_sha16'] = sha16(man); row['seal_sha16'] = sha16(seal)
    return row, tail


def tail_of_names(D, names, NAMES, coins):
    """D's tail from a producer's names in memory (the first-carry day: nothing written, its tail kept for D+1, as its CARRY)"""
    import addon_write_v1 as W
    parts, name_dict, coin_dict, er_dict, fl_dict, spans = W._columns(D, names, NAMES, coins)
    return tail_of(W._table(parts, name_dict, coin_dict, er_dict, fl_dict))
