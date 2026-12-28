"""x1_part_v4.py (EDGE1 20 Oct 12:3xZ, 6.9 edit 36: = v3 with THE row mapping as rows_from_idx(columns_of(table), positions, day), the same values; rows_of_table uses it; codes_lazy hands each code its rows one coin at a time (LazyRows) from the day's columns, for the big producers (J27587: COST 9.33 GB with every row held). Below: v3 text.) x1_part_v3.py (EDGE1 20 Oct 11:5xZ, 6.9 edit 35: = v2 ad7ad686 with the row mapping split out, rows_of_table(table, day), and the codes made by codes_of(...), so addon_day edit 35 writes from its in-memory table through the SAME mapping; write_x1_part unchanged in what it writes. Below: v2 text.) x1_part_v2.py (BED 20 Oct 10:2xZ; = v1 62b9f944 with LAB2's FAIL items 10:21:04Z and TREE's item 10:20:29Z: (1) rows of a coin
not in coins are passed, so write_part refuses them by name (never dropped); (2) the names of D AND D-1 (a D-1-only name keeps its tail
for 00:00 to 00:59 on D); (3) memory: the Parquet is read ONE NAME AT A TIME (pyarrow filter), columns built by numpy .tolist(), the
arrow table freed before the next name. x1_part_v1 (BED, 20 Oct 2026; deliverable 2 (6.9) part (b), LAB1 YES 10:18:21Z): a producer day's X1 rows -> ONE part
'X1.<PRODUCER>' of a lab_days root, through the one writer lab3.write.write_part (never a second writer).
Rows: day D's Parquet (addon_write_v1's schema) + day D-1's Parquet of the same producer (C1 reads day(t - 1 h) in 00:00 to 00:59);
no D-1 file: refused by name unless no_prev (FIRST_DAYS), as 6.20. Each name S of producer P is code 'X1.P.S' (addon_days.code_of);
its clock from METRICS (lab3.write.load_catalog), WORD or NUMBER by METRICS' unit ('word' -> WORD), as 6.20's value_kinds; a name the
catalog does not hold is refused by name. The row mapping is EDGE1's write_both's (test_addon_days_v1): value_bits = the f64's bits for
value_kind 1, 2; None for 0 (empty) and 3 (word); value_txt, empty_reason ('' for null), stale (0 for null).
USE (lib): write_x1_part(root, D, producer, pq_D, pq_prev, coins, metrics_path=None, no_prev=False, sources=None) -> index"""
import csv, os, struct  # noqa

US = 1_000_000
COLS = ('day', 'as_of_us', 'known_at_us', 'value_kind', 'value_bits', 'value_txt', 'empty_reason', 'stale')


def _bits(x):
    return struct.unpack('<Q', struct.pack('<d', float(x)))[0]


def units(path):
    csv.field_size_limit(10 ** 9)
    with open(path, newline='') as f:
        r = csv.reader((l for l in f if not l.startswith('#')), delimiter='\t'); h = next(r)
        ic, iu = h.index('code'), h.index('unit')
        return {row[ic]: ('WORD' if row[iu].strip().lower() == 'word' else 'NUMBER') for row in r}


def names_of(pq_path):
    import pyarrow.parquet as pq
    return sorted(set(str(x) for x in pq.read_table(pq_path, columns=['name']).column('name').to_pylist()))


def read_name(pq_path, day, name):
    """{coin: lab3.rows columns} of one name of one producer-day Parquet, in file order per coin"""
    import pyarrow.parquet as pq
    return rows_of_table(pq.read_table(pq_path, filters=[('name', '==', name)]), day)


def columns_of(t):
    """v4: a table's columns as numpy ONCE (dictionary columns by their indices, the f64 by its bits): what rows_from_idx slices"""
    import numpy as np
    def dict_col(name):
        c = t.column(name).combine_chunks()
        if hasattr(c.type, 'value_type'):
            labels = c.dictionary.to_pylist(); idx = c.indices.fill_null(-1).to_numpy(zero_copy_only=False).astype(np.int32)
        else:
            vals = c.to_pylist(); labels = sorted(set(v for v in vals if v is not None))
            pos = {v: i for i, v in enumerate(labels)}; idx = np.array([pos[v] if v is not None else -1 for v in vals], np.int32)
        return labels, idx
    coin_labels, coin_idx = dict_col('coin'); er_labels, er_idx = dict_col('empty_reason')
    vk = np.asarray(t.column('value_kind').to_numpy(zero_copy_only=False), np.int8)                 # r2: small dtypes (memory)
    fcol = t.column('value_f64'); fnull = np.asarray(fcol.is_null().to_numpy(zero_copy_only=False), bool)
    bits = np.asarray(fcol.fill_null(0.0).to_numpy(zero_copy_only=False), np.float64).view(np.uint64)
    return dict(coin_labels=coin_labels, coin_idx=coin_idx, er_labels=er_labels, er_idx=er_idx, vk=vk, bits=bits,
                nob=fnull | (vk == 0) | (vk == 3), txt=t.column('value_txt').combine_chunks(),
                a=np.asarray(t.column('as_of_us').to_numpy(zero_copy_only=False), np.int64),
                k=np.asarray(t.column('known_at_us').to_numpy(zero_copy_only=False), np.int64),
                st=np.asarray(t.column('stale').fill_null(0).to_numpy(zero_copy_only=False), np.int8))


def rows_from_idx(cols, ix, day):
    """v4: THE row mapping of the rows at positions ix (one coin's, in table order): lab3.rows columns, value_bits None for empty and
    word rows (and a null f64), empty_reason '' for null"""
    import numpy as np
    import pyarrow as pa
    vb = np.array(cols['bits'][ix].tolist(), dtype=object); vb[cols['nob'][ix]] = None
    er = cols['er_idx'][ix]; L = np.array(cols['er_labels'] + [''], dtype=object)
    why = L[np.where(er >= 0, er, len(L) - 1)]; why = np.array([w or '' for w in why.tolist()], dtype=object)
    txt = np.array(cols['txt'].take(pa.array(np.asarray(ix, np.int64))).to_pylist(), dtype=object)
    return {'day': np.full(len(ix), int(day), np.int64), 'as_of_us': cols['a'][ix], 'known_at_us': cols['k'][ix],
            'value_kind': cols['vk'][ix].astype(np.int64), 'value_bits': vb, 'value_txt': txt, 'empty_reason': why,
            'stale': cols['st'][ix].astype(np.int64)}


def rows_of_table(t, day):
    """v3/v4: {coin: rows} of a table holding one name's rows (a Parquet slice, a tail): rows_from_idx per coin, in table order"""
    import numpy as np
    if t.num_rows == 0:
        return {}
    cols = columns_of(t); ci = cols['coin_idx']
    return {cols['coin_labels'][c]: rows_from_idx(cols, np.flatnonzero(ci == c), day) for c in np.unique(ci).tolist()}


class LazyRows:
    """v4: {coin: rows} of ONE code, built on demand, one coin at a time, from the day's columns (rows lo..hi of the code's name,
    sorted by coin then as_of) with D-1's rows of the coin first (a small dict): memory is one coin's rows, not the day's"""
    def __init__(self, cols, lo, hi, day, prev=None):
        import numpy as np
        self.cols, self.day, self.prev = cols, int(day), prev or {}
        ci = cols['coin_idx'][lo:hi]; self.span = {}
        if hi > lo:
            cut = np.flatnonzero(np.diff(ci)) + 1
            starts = np.concatenate([[0], cut]); ends = np.concatenate([cut, [hi - lo]])
            for s0, e0 in zip(starts.tolist(), ends.tolist()):
                lab = cols['coin_labels'][int(ci[s0])]
                if lab in self.span:
                    raise ValueError('coin %s twice in one name span: the day table is not sorted by coin' % lab)
                self.span[lab] = (lo + s0, lo + e0)
        self._keys = sorted(set(self.span) | set(self.prev))

    def __iter__(self):
        return iter(self._keys)

    def __len__(self):
        return len(self._keys)

    def __contains__(self, k):
        return k in self.span or k in self.prev

    def keys(self):
        return list(self._keys)

    def get(self, coin, default=None):
        if coin not in self:
            return default
        return self[coin]

    def __getitem__(self, coin):
        import numpy as np
        pc = self.prev.get(coin)
        if coin not in self.span:
            if pc is None:
                raise KeyError(coin)
            return pc
        lo, hi = self.span[coin]
        tc = rows_from_idx(self.cols, np.arange(lo, hi), self.day)
        return {k: np.concatenate([pc[k], tc[k]]) for k in COLS} if pc else tc


def codes_lazy(D, producer, tbl, spans, prev_tbl, no_prev=False, metrics_path=None):
    """v4: write_part's codes of one producer-day from the day's in-memory table (sorted by name, coin, as_of; spans = (name, lo, hi))
    and D-1's rows (a small table: the tail) -- each code's rows a LazyRows (one coin at a time); -> (codes, catalog)"""
    from lab3 import write as W
    D = int(D); P = int(W._prev(D))
    cat = W.load_catalog(metrics_path) if metrics_path else W.load_catalog()
    kinds = units(metrics_path or W.METRICS)
    cols = columns_of(tbl)
    prev = {}
    if prev_tbl is not None and prev_tbl.num_rows:
        import pyarrow.compute as pc
        for s in sorted(set(str(x) for x in prev_tbl.column('name').to_pylist())):
            prev[s] = rows_of_table(prev_tbl.filter(pc.equal(prev_tbl.column('name'), s)), P)
    span = {s: (lo, hi) for s, lo, hi in spans}
    codes = {}
    for s in sorted(set(span) | set(prev)):
        code = 'X1.%s.%s' % (producer, s)
        if code not in cat:
            raise ValueError('%s: not in METRICS: refused by name' % code)
        if code not in kinds:
            raise ValueError('%s: no unit in METRICS: refused by name' % code)
        lo, hi = span.get(s, (0, 0))
        c = {'step': cat[code]['clock'], 'kind': kinds[code], 'rows': LazyRows(cols, lo, hi, D, prev.get(s))}
        if no_prev:
            c['no_prev'] = True
        codes[code] = c
    return codes, cat


def write_x1_part(root, D, producer, pq_D, pq_prev, coins, metrics_path=None, no_prev=False, sources=None):
    from lab3 import write as W
    D = int(D)
    if pq_prev is None and not no_prev:
        raise ValueError('X1.%s %d: no D-1 file and no no_prev: refused (C1 needs D-1 for 00:00 to 00:59)' % (producer, D))
    if pq_prev is not None and no_prev:
        raise ValueError('X1.%s %d: no_prev but a D-1 file was given: refused, never dropped' % (producer, D))
    names = sorted(set(names_of(pq_D)) | (set(names_of(pq_prev)) if pq_prev is not None else set()))
    codes, cat = codes_of(D, producer, names, lambda s: read_name(pq_D, D, s),
                          (lambda s: read_name(pq_prev, int(W._prev(D)), s)) if pq_prev is not None else None, no_prev, metrics_path)
    return W.write_part(root, D, 'X1.%s' % producer, codes, list(coins), catalog={k: cat[k] for k in codes}, sources=sources)


def codes_of(D, producer, names, today_of, prev_of, no_prev=False, metrics_path=None):
    """v3: write_part's codes of one producer-day: for each name, D-1's rows (prev_of(name), when given) then D's (today_of(name)) by
    coin; the clock and WORD/NUMBER from METRICS; a name METRICS does not hold refused by name. -> (codes, catalog)"""
    import numpy as np
    from lab3 import write as W
    D = int(D)
    cat = W.load_catalog(metrics_path) if metrics_path else W.load_catalog()
    kinds = units(metrics_path or W.METRICS)                                   # the same file load_catalog reads
    codes = {}
    for s in names:
        code = 'X1.%s.%s' % (producer, s)
        if code not in cat:
            raise ValueError('%s: not in METRICS: refused by name' % code)
        if code not in kinds:
            raise ValueError('%s: no unit in METRICS: refused by name' % code)
        today = today_of(s)
        prev = prev_of(s) if prev_of is not None else {}
        per = {}
        for coin in sorted(set(today) | set(prev)):
            pc, tc = prev.get(coin), today.get(coin)
            per[coin] = {k: (np.concatenate([pc[k], tc[k]]) if pc and tc else (pc or tc)[k]) for k in COLS}   # v3: D-1's rows, then D's
        del today, prev
        c = {'step': cat[code]['clock'], 'kind': kinds[code], 'rows': per}
        if no_prev:
            c['no_prev'] = True
        codes[code] = c
    return codes, cat
