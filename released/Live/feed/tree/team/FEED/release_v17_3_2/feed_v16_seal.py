"""feed_v16_seal (team/FEED, FEED V1_7 TEST build, 26 Oct 2026; FEED_SCOPE_ARCH_V1_7 s3.2, s3.4, B01, B05): the V1_6 sealer as a TWIN of the
signed feed_v2_seal (imported unchanged; its hour rule, cutoff, sort, writer settings, read-back-equal and MANIFEST are reused).
What is new:
- PASS 1 reads BOTH roles (A = <stream>.r<k>.arrow, B = <stream>.b.r<k>.arrow); every row carries declared_ns = the wall time of the
  fsync line that declared its batch (feed_v2_read.follow_declared), or null for a batch written but never declared (a crash tail);
  role A or B.
- PASS 2, per symbol: merge_key (feed_v16_read, V1.7 B05) gives one row per block key: the first DECLARED copy unchanged (its own
  recv_wall_ns), first_declared_ns = feed_known_ns (null when no copy was declared: such a row is MODELLED-only), role_first_declared,
  and the later-known audit columns min_recv_wall_ns_audit, role_first_received_audit, audit_known_ns. The seam rule (exchange hour H,
  received by H end + 60 s) is the signed one, on the kept row's recv_wall_ns.
- Output goes ONLY under out_root (a test root). out_root must not be the record root: this twin never writes the real sealed tree.
TEST build: never run by launchd; run by hand on one stream-hour at nice 10."""
import hashlib, json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SIGNED = os.environ.get('FEED_SIGNED_CODE', os.path.join(HERE, '..', 'code'))
if SIGNED not in sys.path:
    sys.path.insert(0, SIGNED)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import feed_v2_seal as S0, feed_v2_read as R, feed_v2_blocks as B      # signed, unchanged
import feed_v16_read as V
import pyarrow as pa, pyarrow.compute as pc

SCHEMA_VERSION = 'v17-test-1'
NEVER = 2**63 - 1
NEW_COLS = [('first_declared_ns', pa.int64()), ('feed_known_ns', pa.int64()), ('role_first_declared', pa.string()),
            ('min_recv_wall_ns_audit', pa.int64()), ('role_first_received_audit', pa.string()), ('audit_known_ns', pa.int64())]


def _stamped_batches(path, role):
    """(batch with declared_ns and role) for every complete batch of one finished live part: declared ones first with their fsync wall
    time, then any complete but undeclared batch (crash tail) with declared_ns null."""
    st = R.new_state(); declared = R.follow_declared(path, st, finished=True)
    n = 0
    for wall, b in declared:
        n += 1
        yield b.append_column('declared_ns', pa.array([wall] * b.num_rows, pa.int64())).append_column('role', pa.array([role] * b.num_rows, pa.string()))
    for i, b in enumerate(R.iter_segment_batches(path)):
        if i < n:
            continue
        yield b.append_column('declared_ns', pa.array([None] * b.num_rows, pa.int64())).append_column('role', pa.array([role] * b.num_rows, pa.string()))


def _merge(t, stream):
    key = list(B.BLOCKS[stream].key)
    d = t.column('declared_ns')
    t = t.set_column(t.column_names.index('declared_ns'), 'declared_ns', pc.fill_null(d, pa.scalar(NEVER, pa.int64())))
    m, twins = V.merge_key(t, key)
    for c in ('first_declared_ns', 'feed_known_ns', 'audit_known_ns'):
        col = m.column(c)
        m = m.set_column(m.column_names.index(c), c, pc.if_else(pc.equal(col, NEVER), pa.scalar(None, pa.int64()), col))
    return m.drop_columns(['declared_ns', 'role']), twins


def seal_hour_v16(root, out_root, stream, H, settings_json, code_sha16, spill_dir):
    """like feed_v2_seal.seal_hour, reading root's live parts (both roles) and writing ONLY under out_root/sealed."""
    if os.path.realpath(out_root) == os.path.realpath(root) or os.path.realpath(out_root).startswith(os.path.realpath(root) + os.sep):
        raise ValueError('out_root must be outside the record root (TEST build)')
    S0.raise_nofile()
    hours = (S0.hour_add(H, -1), H, S0.hour_add(H, 1))
    parts = [(p, 'A') for h in hours for p in R.live_parts(root, h, stream, role='a')] + \
            [(p, 'B') for h in hours for p in R.live_parts(root, h, stream, role='b')]
    out = {'stream': stream, 'hour': H, 'main': None, 'rows': 0, 'twins': 0, 'undeclared_rows': 0, 'late': {}, 'parts': [p for p, _ in parts]}
    if not parts:
        return out
    blk = B.BLOCKS[stream]; sc = S0.sym_col(stream); et = S0.EXCH_TIME[stream]
    sealed = os.path.join(out_root, 'sealed'); settings_sha = hashlib.sha256(settings_json.encode()).hexdigest()[:16]
    h0 = S0.hour_start_ms(H); h1 = h0 + 3600 * 1000; cut = S0.cutoff_ns(H); cut_prev = S0.cutoff_ns(S0.hour_add(H, -1))
    src = ','.join('%s:%d' % (os.path.relpath(p, root), os.path.getsize(p)) for p, _ in parts)
    spill_root = os.path.realpath(spill_dir); os.makedirs(spill_root, exist_ok=True)
    tmp = os.path.realpath(tempfile.mkdtemp(prefix='seal16_', dir=spill_root))
    assert not tmp.startswith(os.path.realpath(root) + os.sep + 'live') and not tmp.startswith(os.path.realpath(root) + os.sep + 'sealed'), tmp
    schema = None; main = late = None
    try:
        for p, role in parts:
            for batch in _stamped_batches(p, role):
                if not blk.raw_sealed and 'raw' in batch.schema.names:
                    batch = batch.drop_columns(['raw'])
                if schema is None:
                    schema = batch.schema; main = S0._Spill(tmp, schema); late = S0._Spill(tmp, schema)
                out['undeclared_rows'] += batch.column('declared_ns').null_count
                e = batch.column(et); rv = batch.column('recv_wall_ns')
                m = batch.filter(pc.and_(pc.and_(pc.greater_equal(e, h0), pc.less(e, h1)), pc.less_equal(rv, cut)))
                for s in pc.unique(m.column(sc)).to_pylist():
                    main.add(('main', s), m.filter(pc.equal(m.column(sc), s)))
                l = batch.filter(pc.and_(pc.less(e, h0), pc.and_(pc.less_equal(rv, cut), pc.greater(rv, cut_prev))))
                if l.num_rows:
                    eh = [S0.hour_of_ms(x) for x in l.column(et).to_pylist()]; rl = l.column('recv_wall_ns').to_pylist()
                    for i in range(len(eh)):
                        if rl[i] > S0.cutoff_ns(eh[i]):
                            late.add((eh[i], l.column(sc)[i].as_py()), l.slice(i, 1))
        if schema is None:
            return out
        main.close(); late.close()
        def write(spill, keys, path, kind, Hfile):
            os.makedirs(os.path.join(tmp, 'm_' + kind + Hfile), exist_ok=True)
            ms = None; total_twins = 0
            for k in keys:
                t, tw = _merge(spill.table(k), stream); total_twins += tw
                if ms is None:
                    ms = S0._Spill(os.path.join(tmp, 'm_' + kind + Hfile), t.schema)
                for rb in t.combine_chunks().to_batches():
                    ms.add(k, rb)
            ms.close()
            sha, rows, ids = S0._write_groups(ms, ms.keys(), stream, path, ms.schema)
            return sha, rows, ids, total_twins
        if main.keys():
            pth = os.path.join(sealed, 'day=%s' % H[:8], stream, 'hour=%s.parquet' % H[8:])
            sha, rows, ids, tw = write(main, main.keys(), pth, 'main', H)
            S0._manifest(sealed, H[:8], [stream, H, 'main', os.path.relpath(pth, sealed), sha, rows, json.dumps(ids, sort_keys=True), 0, code_sha16, settings_sha, SCHEMA_VERSION, src])
            out.update(main=pth, rows=rows); out['twins'] += tw
        for Hp in sorted(set(k[0] for k in late.keys())):
            keys = [k for k in late.keys() if k[0] == Hp]
            lp = os.path.join(sealed, 'day=%s' % Hp[:8], stream, 'hour=%s.late_by_%s.parquet' % (Hp[8:], H))
            sha, rows, ids, tw = write(late, keys, lp, 'late', Hp)
            S0._manifest(sealed, Hp[:8], [stream, Hp, 'late', os.path.relpath(lp, sealed), sha, rows, json.dumps(ids, sort_keys=True), rows, code_sha16, settings_sha, SCHEMA_VERSION, src])
            out['late'][Hp] = rows; out['twins'] += tw
        return out
    finally:
        assert os.path.basename(tmp).startswith('seal16_') and os.path.dirname(tmp) == spill_root, tmp
        shutil.rmtree(tmp, ignore_errors=True)
