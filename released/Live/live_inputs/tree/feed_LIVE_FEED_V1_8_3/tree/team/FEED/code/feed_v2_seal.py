"""feed_v2_seal (team/FEED, LIVE4, 22 Oct 2026; ARCH_FEED_V3 s4 'SEALED', s5.6, s5.9 SEAM AND HOUR RULE, s5.10 SEAL; R8, R9; T7, T22, T25, T27).

THE SEALER (run at nice 10, one stream-hour at a time, never a day in memory). Edition 2 (LAB1 11:00:09Z B3 MUSTs): STREAMED and raw by block.
seal_hour(root, stream, H, settings_json, code_sha16, spill_dir) for exchange hour H (YYYYMMDDHH); spill_dir REQUIRED, normally
<root>/spill on the SSD (LAB1 11:18:23Z ruling: only <spill_dir>/seal_* folders this call made are ever removed):
- PASS 1 streams the record batches of receive hours H-1, H, H+1 one at a time (a negative lag puts a row of H in segment H-1; the
  grace puts it in H+1) and splits the rows it keeps by symbol into per-symbol spill files (Arrow IPC) in a temp folder: memory holds
  one batch, never the hour (R8);
- PASS 2 per symbol, in symbol order: read its spill, sort by (exchange time, key, arrival_seq), write it as ONE row group, read that row
  group back and compare it with Table.equals (READ BACK EQUAL, one coin-hour in memory at most), then the next symbol;
- MAIN FILE sealed/day=<D>/<stream>/hour=<HH>.parquet: rows whose EXCHANGE time is in H and received by the CUTOFF H end + 60 s (a fixed
  time, so the output never depends on when the sealer ran);
- LATE FILE sealed/day=<D'>/<stream>/hour=<HH'>.late_by_<H>.parquet for each earlier hour H': rows of exchange hour H' received after H''s
  cutoff and by H's cutoff (never mixed into a main file);
- the raw payload column is KEPT ONLY where the block says raw_sealed (S3, S6, S7, S8, S9, S11); live segments keep it for all (V3 s4);
- zstd level 3, fixed writer settings: the same input gives the same sha16 (R9, T22); a sealed file is never written over (open 'x');
- MANIFEST sealed/day=<D>/MANIFEST.tsv: stream, hour, kind, file, sha16, rows, ids (first/last/holes per symbol, id streams), late rows,
  code sha16, settings sha16, schema version, and the SOURCE PARTS read (file:bytes): a failed or skipped seal is redone by running
  seal_hour again on those live parts, kept K days (LAB1 SHOULD)."""
import os, json, hashlib, calendar, time, tempfile, shutil
import pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc, pyarrow.ipc as ipc
import feed_v2_blocks as B, feed_v2_read as R

GRACE_S = 60
SCHEMA_VERSION = 2
EXCH_TIME = {'aggTrade': 'T', 'trade': 'T', 'forceOrder': 'T', 'bookTicker': 'T', 'depth': 'T', 'markPrice': 'E', 'ticker': 'E', 'kline1m': 't_open',
             'openInterest': 'time', 'topLongShort': 'timestamp', 'dvol': 'timestamp', 'depthSnapshot': 'T',
             'hl_trade': 'T', 'hl_ctx': 'T', 'hl_book': 'T', 'hl_bbo': 'T'}
ID_COL = {'aggTrade': 'a', 'trade': 't'}
WRITER = dict(compression='zstd', compression_level=3, use_dictionary=False, write_statistics=True, version='2.6', data_page_size=1 << 20)


def hour_start_ms(H):
    return calendar.timegm(time.strptime(H, '%Y%m%d%H')) * 1000


def hour_add(H, n):
    return time.strftime('%Y%m%d%H', time.gmtime(hour_start_ms(H) // 1000 + 3600 * n))


def hour_of_ms(ms):
    return time.strftime('%Y%m%d%H', time.gmtime(ms // 1000))


def cutoff_ns(H):
    return (hour_start_ms(H) + 3600 * 1000 + GRACE_S * 1000) * 1_000_000


def sym_col(stream):
    return 'symbol' if any(c[0] == 'symbol' for c in B.BLOCKS[stream].columns) else 'index_name'


def _sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()[:16]


class _Spill(object):
    """per (target, symbol) Arrow IPC spill files: add(batch) appends; tables() yields (key, table) sorted by key, one at a time."""
    def __init__(self, d, schema):
        self.d = d; self.schema = schema; self.w = {}; self.f = {}; self.n = {}
    def add(self, key, batch):
        if batch.num_rows == 0: return
        if key not in self.w:
            p = os.path.join(self.d, '%s__%s.arrow' % key); self.f[key] = open(p, 'xb')
            self.w[key] = ipc.new_stream(self.f[key], self.schema); self.n[key] = 0
        self.w[key].write_batch(batch); self.n[key] += batch.num_rows
    def close(self):
        for k in self.w: self.w[k].close(); self.f[k].close()
    def keys(self):
        return sorted(self.w)
    def table(self, key):
        with open(os.path.join(self.d, '%s__%s.arrow' % key), 'rb') as f:
            return ipc.open_stream(f).read_all()


def _sort(t, stream):
    key = [k for k in B.BLOCKS[stream].key if k not in ('symbol', 'index_name', EXCH_TIME[stream])]
    order = [(EXCH_TIME[stream], 'ascending')] + [(k, 'ascending') for k in key] + [('arrival_seq', 'ascending')]
    return t.take(pc.sort_indices(t, sort_keys=order))


def _ids_one(t, stream):
    col = ID_COL.get(stream)
    if col is None or t.num_rows == 0: return None
    ids = pc.unique(t.column(col)); lo = pc.min(ids).as_py(); hi = pc.max(ids).as_py()
    return [lo, hi, (hi - lo + 1) - len(ids)]


def _write_groups(spill, keys, stream, path, schema):
    """one row group per symbol, each read back and compared; returns (sha16, rows, ids)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rows = 0; ids = {}
    with open(path, 'xb') as f:                                             # never written over
        w = pq.ParquetWriter(f, schema, **WRITER)
        for k in keys:
            t = _sort(spill.table(k), stream).select(schema.names)
            w.write_table(t, row_group_size=max(1, t.num_rows))
            rows += t.num_rows
            i = _ids_one(t, stream)
            if i is not None: ids[k[1]] = i
        w.close()
    pf = pq.ParquetFile(path)                                               # READ BACK EQUAL, one row group (one coin-hour) at a time
    if pf.metadata.num_row_groups != len(keys): raise RuntimeError('READ BACK: row groups %d != %d' % (pf.metadata.num_row_groups, len(keys)))
    for g, k in enumerate(keys):
        want = _sort(spill.table(k), stream).select(schema.names)
        if not pf.read_row_group(g).equals(want): raise RuntimeError('READ BACK DIFFERS: %s group %d (%s)' % (path, g, k[1]))
    return _sha16_file(path), rows, ids


def _manifest(sealed, D, row):
    p = os.path.join(sealed, 'day=%s' % D, 'MANIFEST.tsv')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    new = not os.path.exists(p)
    with open(p, 'a') as f:
        if new: f.write('stream\thour\tkind\tfile\tsha16\trows\tids\tlate_rows\tcode_sha16\tsettings_sha16\tschema\tsource_parts\n')
        f.write('\t'.join(str(x) for x in row) + '\n')


def raise_nofile(want=16384):
    """the shadow's first seal (22 Oct 2026, hour 16) died with EMFILE: launchd gives a soft limit of 256 open files and PASS 1 holds one
    spill file per symbol (forceOrder: every USDT and USDC contract, hundreds). Raise the soft limit toward want, never above the hard
    limit; on a refusal try smaller steps. Returns the soft limit in force."""
    import resource
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    for n in (want, 10240, 4096, 2048, 1024):
        if n <= soft: break
        if hard != resource.RLIM_INFINITY and n > hard: continue
        try:
            resource.setrlimit(resource.RLIMIT_NOFILE, (n, hard)); break
        except (ValueError, OSError):
            continue
    return resource.getrlimit(resource.RLIMIT_NOFILE)[0]


def seal_hour(root, stream, H, settings_json, code_sha16, spill_dir):
    """returns {'main': path or None, 'rows': n, 'late': {hour: rows}, 'max_batch_rows': n, 'parts': [...]}."""
    raise_nofile()
    parts = [p for h in (hour_add(H, -1), H, hour_add(H, 1)) for p in R.live_parts(root, h, stream)]
    out = {'stream': stream, 'hour': H, 'main': None, 'rows': 0, 'late': {}, 'max_batch_rows': 0, 'parts': parts}
    if not parts: return out
    b = B.BLOCKS[stream]; sc = sym_col(stream); et = EXCH_TIME[stream]
    sealed = os.path.join(root, 'sealed'); settings_sha = hashlib.sha256(settings_json.encode()).hexdigest()[:16]
    h0 = hour_start_ms(H); h1 = h0 + 3600 * 1000; cut = cutoff_ns(H); cut_prev = cutoff_ns(hour_add(H, -1))
    src = ','.join('%s:%d' % (os.path.relpath(p, root), os.path.getsize(p)) for p in parts)
    # LAB1 11:18:23Z ruling: spill_dir is REQUIRED (= <record root>/spill on the SSD, never TMPDIR); only a folder this call made under
    # <spill_dir>/seal_ is ever removed (asserted); the space guard watches spill_dir.
    spill_root = os.path.realpath(spill_dir); os.makedirs(spill_root, exist_ok=True)
    tmp = os.path.realpath(tempfile.mkdtemp(prefix='seal_', dir=spill_root)); schema = None
    rr = os.path.realpath(root)
    assert tmp.startswith(os.path.join(spill_root, 'seal_')), tmp
    assert not any((tmp + '/').startswith(os.path.join(rr, d) + '/') for d in ('live', 'sealed')), tmp     # never inside the record
    try:
        main = late = None
        for p in parts:                                                     # PASS 1: one batch in memory at a time
            for batch in R.iter_segment_batches(p):
                if not b.raw_sealed: batch = batch.drop_columns(['raw'])
                if schema is None:
                    schema = batch.schema; main = _Spill(tmp, schema); late = _Spill(tmp, schema)
                out['max_batch_rows'] = max(out['max_batch_rows'], batch.num_rows)
                e = batch.column(et); rv = batch.column('recv_wall_ns')
                m = batch.filter(pc.and_(pc.and_(pc.greater_equal(e, h0), pc.less(e, h1)), pc.less_equal(rv, cut)))
                for s in pc.unique(m.column(sc)).to_pylist(): main.add(('main', s), m.filter(pc.equal(m.column(sc), s)))
                l = batch.filter(pc.and_(pc.less(e, h0), pc.and_(pc.less_equal(rv, cut), pc.greater(rv, cut_prev))))
                if l.num_rows:
                    eh = [hour_of_ms(x) for x in l.column(et).to_pylist()]; rl = l.column('recv_wall_ns').to_pylist()
                    keep = [rl[i] > cutoff_ns(eh[i]) for i in range(len(eh))]
                    for i in range(len(eh)):
                        if keep[i]: late.add((eh[i], l.column(sc)[i].as_py()), l.slice(i, 1))
        if schema is None: return out
        main.close(); late.close()
        if main.keys():
            pth = os.path.join(sealed, 'day=%s' % H[:8], stream, 'hour=%s.parquet' % H[8:])
            sha, rows, ids = _write_groups(main, main.keys(), stream, pth, schema)
            _manifest(sealed, H[:8], [stream, H, 'main', os.path.relpath(pth, sealed), sha, rows, json.dumps(ids, sort_keys=True), 0, code_sha16, settings_sha, SCHEMA_VERSION, src])
            out.update(main=pth, rows=rows)
        for Hp in sorted(set(k[0] for k in late.keys())):
            keys = [k for k in late.keys() if k[0] == Hp]
            lp = os.path.join(sealed, 'day=%s' % Hp[:8], stream, 'hour=%s.late_by_%s.parquet' % (Hp[8:], H))
            sha, rows, ids = _write_groups(late, keys, stream, lp, schema)
            _manifest(sealed, Hp[:8], [stream, Hp, 'late', os.path.relpath(lp, sealed), sha, rows, json.dumps(ids, sort_keys=True), rows, code_sha16, settings_sha, SCHEMA_VERSION, src])
            out['late'][Hp] = rows
        return out
    finally:
        assert os.path.basename(tmp).startswith('seal_') and os.path.dirname(tmp) == spill_root, tmp
        shutil.rmtree(tmp, ignore_errors=True)                              # the sealer's own temp spill only, never the record
