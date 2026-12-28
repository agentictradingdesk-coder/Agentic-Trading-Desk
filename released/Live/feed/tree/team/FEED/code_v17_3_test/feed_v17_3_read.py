"""feed_v17_3_read (team/FEED, TEST build V1_7_3; 26 Oct 2026): the V1_7 reader (release feed_v16_read.read_hour, the ONE signature of
FEED_SCOPE_ARCH_V1_7 s3.3) with two changes, every other rule the released reader's own (its helpers are imported, not copied):
1. A sealed file WITHOUT the availability clock (every hour sealed by the signed sealer) gets it from its side file: the AVAIL.tsv of the
   file's day (in avail_dir, default <root>/sealed) must list a row whose signed_file and signed_sha16 equal the MANIFEST row, with
   keys_missing 0 and keys_extra 0; the .avail file must re-hash to its listed sha16 (else FeedIntegrityError). Its clock columns are
   joined on the block key (row order kept). No listed side file: RECONSTRUCT answers Typed NO_AVAILABILITY_CLOCK exactly as before.
2. A requested column that neither the file nor its side file has is Typed MISSING_COLUMN (names in the detail), never
   FeedIntegrityError('undecodable'). A file that cannot be decoded is still FeedIntegrityError."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RELEASE = os.environ.get('FEED_RELEASE_V17', HERE if os.path.isfile(os.path.join(HERE, 'feed_v16_read.py')) else os.path.join(HERE, '..', 'release_v17_1'))
for p in (RELEASE, HERE):
    if p not in sys.path: sys.path.insert(0, p)
import feed_v16_read as V                                                  # noqa: E402 (released reader; imports the signed modules)
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq        # noqa: E402

import feed_v2_blocks as B                                               # noqa: E402 (signed; on the path through the released reader)
Typed, FeedIntegrityError, MODES, GRADES = V.Typed, V.FeedIntegrityError, V.MODES, V.GRADES
CLOCK = ['first_declared_ns', 'feed_known_ns', 'role_first_declared', 'min_recv_wall_ns_audit', 'role_first_received_audit', 'audit_known_ns']


def avail_for(avail_dir, r):
    """the verified side file path for MANIFEST row r, or None when none is listed; FeedIntegrityError when listed but wrong."""
    day = r['file'].split('/')[0]
    p = os.path.join(avail_dir, day, 'AVAIL.tsv')
    if not os.path.exists(p): return None
    hit = None
    for l in open(p).read().splitlines()[1:]:
        c = l.split('\t')
        if len(c) >= 12 and c[10] == r['file'] and c[11] == r['sha16'] and c[3] != '-': hit = c
    if hit is None: return None
    if hit[8] != '0' or hit[9] != '0':
        raise FeedIntegrityError('side file keys differ from the sealed file (%s missing, %s extra): %s' % (hit[8], hit[9], hit[3]))
    ap = os.path.join(avail_dir, hit[3])
    if not os.path.isfile(ap): raise FeedIntegrityError('listed side file missing: ' + hit[3])
    if V._sha16_file(ap) != hit[4]: raise FeedIntegrityError('side file sha16 differs: ' + hit[3])
    return ap


def read_hour(root, hour, stream, coins=None, columns=None, mode='RECONSTRUCT', cutoff_ns=None, grade=None, window=None, avail_dir=None):
    if mode not in MODES: raise ValueError('mode must be one of %s' % (MODES,))
    if grade is not None and grade not in GRADES: raise ValueError('grade must be one of %s' % (GRADES,))
    if mode in ('RECONSTRUCT', 'GRADE_KNOWN_AT') and cutoff_ns is None: raise ValueError('%s needs cutoff_ns' % mode)
    if mode == 'RECONSTRUCT' and grade == 'FINAL': raise ValueError('RECONSTRUCT reads the PROVISIONAL artifact only (FINAL sources are FINAL-only)')
    if mode == 'GRADE_KNOWN_AT':                                           # no file is read in this mode: the released answer
        return V.read_hour(root, hour, stream, coins=coins, columns=columns, mode=mode, cutoff_ns=cutoff_ns, grade=grade, window=window)
    avail_dir = avail_dir or os.path.join(root, 'sealed')
    days = V.manifest_days(hour)
    if window is not None:
        first, last = window
        if not (first <= hour[:8] <= last): return Typed('OUTSIDE_WINDOW', 'hour %s outside %s..%s' % (hour, first, last))
        if any(d > last for d in days): return Typed('OUTSIDE_WINDOW', 'hour %s needs the MANIFEST of %s, after the window end %s' % (hour, days[-1], last))
    sealed_at = V.sealed_marker(root, hour)
    rows = V.manifest_rows(root, hour, stream, days)
    if sealed_at is None and not rows: return Typed('NOT_SEALED', hour)
    if sealed_at is None: raise FeedIntegrityError('MANIFEST lists %s %s but no SEALED marker' % (stream, hour))
    fin = V.final_marker(root, hour)
    if mode == 'MODELLED' and grade == 'FINAL':
        if fin is None: return Typed('NOT_FINAL', hour)
        listed = {r['file'] for r in rows}
        if not set(fin[1]) <= listed: raise FeedIntegrityError('HOUR_FINAL lists a part the MANIFEST does not: %s' % sorted(set(fin[1]) - listed))
        rows = [r for r in rows if r['file'] in fin[1]]
    key = list(B.BLOCKS[stream].key)
    files = []
    for r in rows:
        p = os.path.join(root, 'sealed', r['file'])
        if not os.path.isfile(p): raise FeedIntegrityError('listed file missing: ' + r['file'])
        if V._sha16_file(p) != r['sha16']: raise FeedIntegrityError('sha16 differs: ' + r['file'])
        if mode == 'RECONSTRUCT' and '.refill' in os.path.basename(p): continue
        files.append((p, r))
    tabs, used_avail = [], []
    for p, r in files:
        names = pq.read_schema(p).names
        side = None if 'feed_known_ns' in names else avail_for(avail_dir, r)
        if mode == 'RECONSTRUCT' and 'feed_known_ns' not in names and side is None:
            return Typed('NO_AVAILABILITY_CLOCK', os.path.basename(p))
        have = set(names) | (set(CLOCK) if side else set())
        want = None if columns is None else list(dict.fromkeys(list(columns) + (['feed_known_ns'] if mode == 'RECONSTRUCT' else [])
                                                                + (['symbol'] if coins is not None and 'symbol' in names else [])))
        if want is not None:
            missing = [c for c in want if c not in have]
            if missing: return Typed('MISSING_COLUMN', '%s: %s' % (os.path.basename(p), ','.join(missing)))
        try:
            from_file = None if want is None else list(dict.fromkeys([c for c in want if c in names] + (key if side else [])))
            t = pq.read_table(p, columns=from_file)
            if side:
                a = pq.read_table(side)
                t = t.append_column('__order', pa.array(range(t.num_rows), pa.int64()))
                t = t.join(a, keys=key, join_type='left outer').sort_by('__order').drop_columns(['__order'])
                if want is not None: t = t.select(want)
                used_avail.append(os.path.basename(side))
        except Exception as e:
            raise FeedIntegrityError('undecodable %s: %s' % (p, e))
        if coins is not None and 'symbol' in t.column_names:
            t = t.filter(pc.is_in(t.column('symbol'), value_set=pa.array(list(coins))))
        if mode == 'RECONSTRUCT':
            t = t.filter(pc.less_equal(t.column('feed_known_ns'), pa.scalar(int(cutoff_ns), pa.int64())))
        tabs.append(t)
    t = pa.concat_tables(tabs, promote_options='default') if tabs else None
    header = {'mode': mode, 'grade': grade or 'PROVISIONAL', 'hour': hour, 'stream': stream, 'sealed_written_ns': sealed_at,
              'final_written_ns': None if fin is None else fin[0], 'files': [os.path.basename(p) for p, _ in files], 'avail_files': used_avail}
    if mode == 'MODELLED':
        header['clock_mode'] = 'MODELLED'
        header['max_feed_known_ns'] = int(pc.max(t.column('feed_known_ns')).as_py()) if (t is not None and 'feed_known_ns' in t.column_names and t.num_rows and t.column('feed_known_ns').null_count < t.num_rows) else None
    return header, t
