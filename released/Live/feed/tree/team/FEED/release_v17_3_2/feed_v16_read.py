"""feed_v16_read (team/FEED, FEED V1_7 TEST build, 26 Oct 2026; FEED_SCOPE_ARCH_V1_7 s3.2 and 3.3; B01, B05, B09, N01, R2-02): the canonical
A/B merge (merge_key) and THE ONE READER of a stored hour. It IMPORTS the signed feed_v2_read (never a copy, never an edit) and adds:
- merge_key(t, key) [V1.7 B05]: one row per key; the row is the FIRST DECLARED copy, unchanged: its payload, its own recv_wall_ns and its
  declaration (first_declared_ns = feed_known_ns, role_first_declared). Nothing in that row depends on a copy not yet declared, so live
  and replay give the same row. Later-known AUDIT metadata, in separate columns: min_recv_wall_ns_audit (earliest receipt over all
  copies), role_first_received_audit, audit_known_ns (the declaration of the last copy, when the audit value became known).
- read_live_declared(root, hour, stream): both roles to their last declared batch, stamped, then merge_key.
- read_hour(root, hour, stream, coins=None, columns=None, mode='RECONSTRUCT', cutoff_ns=None, grade=None, window=None) [V1.7 N01]:
    RECONSTRUCT   rows of the PROVISIONAL artifact with feed_known_ns <= cutoff_ns (cutoff required; grade None or PROVISIONAL);
                  never .refill parts; a pre-V1_6 hour has no feed_known_ns: NO_AVAILABILITY_CLOCK.
    GRADE_KNOWN_AT  Typed grade known at cutoff_ns: FINAL, PROVISIONAL or NOT_KNOWN_AT (marker times; cutoff required). With
                  grade=G it answers whether G (or better) was known: Typed(G) or NOT_KNOWN_AT.
    MODELLED      grade='PROVISIONAL' (default): sealed main + late parts and any refill; grade='FINAL': exactly the files of the
                  HOUR_FINAL snapshot (NOT_FINAL until it exists). Header carries clock_mode MODELLED and max_feed_known_ns.
  window=(first_day, last_day) 'YYYYMMDD' [V1.7 B09]: the caller's source days. The reader opens no path of a day outside it: an hour
  outside is OUTSIDE_WINDOW; hours 22 and 23, whose late parts may need the next day's MANIFEST beyond last_day is OUTSIDE_WINDOW too.
  Absent seal: NOT_SEALED. Listed but no marker, missing or changed file: FeedIntegrityError.
TEST build: reads only; writes nothing."""
import hashlib, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SIGNED = os.environ.get('FEED_SIGNED_CODE', os.path.join(HERE, '..', 'code'))
if SIGNED not in sys.path:
    sys.path.insert(0, SIGNED)
import feed_v2_read as R                        # the signed reader, imported unchanged
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import numpy as np

MODES = ('RECONSTRUCT', 'GRADE_KNOWN_AT', 'MODELLED')


class FeedIntegrityError(Exception):
    pass


class Typed(object):
    """a typed answer that is not rows: NOT_SEALED, NOT_KNOWN_AT, NO_AVAILABILITY_CLOCK."""
    def __init__(self, code, detail=''):
        self.code = code; self.detail = detail

    def __repr__(self):
        return 'Typed(%s, %s)' % (self.code, self.detail)


def merge_key(t, key):
    """t needs the key columns, recv_wall_ns, recv_mono_ns, declared_ns and role. Returns (merged table, twins dropped).
    Copies never declared (declared_ns null, NEVER) sort last and never become the row."""
    if t is None or t.num_rows == 0:
        return t, 0
    t = t.take(pc.sort_indices(t, sort_keys=[(k, 'ascending') for k in key] + [('declared_ns', 'ascending'), ('recv_mono_ns', 'ascending')]))
    n = t.num_rows
    same = np.ones(max(n - 1, 0), dtype=bool)
    for k in key:
        c = t.column(k).combine_chunks()
        same &= pc.fill_null(pc.equal(c.slice(1), c.slice(0, n - 1)), False).to_numpy(zero_copy_only=False).astype(bool)
    first = np.concatenate([[True], ~same])
    starts = np.nonzero(first)[0]
    recv = t.column('recv_wall_ns').to_numpy(zero_copy_only=False).astype('int64')
    decl = t.column('declared_ns').to_numpy(zero_copy_only=False).astype('int64')
    role = t.column('role').to_pylist()
    ends = np.append(starts[1:], n)
    out = t.filter(pa.array(first))                       # the first declared copy, its own recv_wall_ns kept as it is
    def put(tab, name, arr):
        if name in tab.column_names:
            return tab.set_column(tab.column_names.index(name), name, arr)
        return tab.append_column(name, arr)
    out = put(out, 'first_declared_ns', pa.array(decl[starts], pa.int64()))
    out = put(out, 'feed_known_ns', pa.array(decl[starts], pa.int64()))
    out = put(out, 'role_first_declared', pa.array([role[s] for s in starts], pa.string()))
    out = put(out, 'min_recv_wall_ns_audit', pa.array(np.minimum.reduceat(recv, starts), pa.int64()))
    out = put(out, 'role_first_received_audit', pa.array([role[s + int(np.argmin(recv[s:e]))] for s, e in zip(starts, ends)], pa.string()))
    out = put(out, 'audit_known_ns', pa.array(np.maximum.reduceat(decl, starts), pa.int64()))
    return out, int(n - len(starts))


def read_live_declared(root, hour, stream, key):
    """both roles of one live stream-hour, declared batches only, stamped and merged (merge_key)."""
    tabs = []
    for role in ('a', 'b'):
        ps = R.live_parts(root, hour, stream, role=role)
        for i, p in enumerate(ps):
            st = R.new_state()
            for wall, b in R.follow_declared(p, st, finished=True):
                tb = pa.Table.from_batches([b])
                tb = tb.append_column('declared_ns', pa.array([wall] * tb.num_rows, pa.int64()))
                tb = tb.append_column('role', pa.array([role.upper()] * tb.num_rows, pa.string()))
                tabs.append(tb)
    if not tabs:
        return None, 0
    return merge_key(pa.concat_tables(tabs), key)


def _sha16_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def next_day(D):
    import datetime
    return (datetime.datetime.strptime(D, '%Y%m%d') + datetime.timedelta(days=1)).strftime('%Y%m%d')


def manifest_days(hour):
    """the MANIFEST days one stream-hour may need: its day, and for hours 22 and 23 also the next day (their late parts come from the
    seal runs of hours 00 and 01 of the next day, which list them in the next day's MANIFEST)."""
    return (hour[:8], next_day(hour[:8])) if hour[8:] in ('22', '23') else (hour[:8],)


def manifest_rows(root, hour, stream, days=None):
    """the MANIFEST rows of one stream-hour (main, late, refill). days: the MANIFEST days allowed to be opened (default manifest_days)."""
    D = hour[:8]
    want_dir = 'day=%s/%s/' % (D, stream)
    rows = []; seen = set()
    for day in (days or manifest_days(hour)):
        p = os.path.join(root, 'sealed', 'day=%s' % day, 'MANIFEST.tsv')
        if not os.path.isfile(p):
            continue
        with open(p) as f:
            head = f.readline().rstrip('\n').split('\t')
            for line in f:
                v = line.rstrip('\n').split('\t')
                if len(v) != len(head):
                    raise FeedIntegrityError('MANIFEST line of %d fields in %s' % (len(v), p))
                r = dict(zip(head, v))
                if r['stream'] == stream and r['file'].startswith(want_dir) and r['file'].split('/')[-1].startswith('hour=%s.' % hour[8:]) \
                        and r['file'] not in seen:
                    seen.add(r['file']); rows.append(r)
    return rows


def sealed_marker(root, hour):
    """-> written time ns of SEALED_<H>.ok (first field, ISO UTC seconds, as the signed sealer writes it) or None."""
    import calendar, datetime
    p = os.path.join(root, 'sealed', 'day=%s' % hour[:8], 'SEALED_%s.ok' % hour)
    if not os.path.isfile(p):
        return None
    first = open(p).read().split('\t', 1)[0].strip()
    try:
        return calendar.timegm(datetime.datetime.strptime(first, '%Y-%m-%dT%H:%M:%SZ').timetuple()) * 10**9
    except ValueError:
        raise FeedIntegrityError('SEALED marker does not parse: ' + p)


def final_marker(root, hour):
    """HOUR_FINAL_<H>.ok: line 1 'ISO-time<TAB>snapshot sha16', then one 'file<TAB>sha16' line per snapshot part. -> (written ns,
    {file: sha16}) or None. The listed parts must give the snapshot sha16 (feed_v16_final.snapshot_sha16), else FeedIntegrityError."""
    import calendar, datetime
    p = os.path.join(root, 'sealed', 'day=%s' % hour[:8], 'HOUR_FINAL_%s.ok' % hour)
    if not os.path.isfile(p):
        return None
    lines = [l for l in open(p).read().split('\n') if l]
    try:
        when, snap = lines[0].split('\t')[:2]
        at = calendar.timegm(datetime.datetime.strptime(when, '%Y-%m-%dT%H:%M:%SZ').timetuple()) * 10**9
        parts = dict(l.split('\t')[:2] for l in lines[1:])
    except ValueError:
        raise FeedIntegrityError('HOUR_FINAL marker does not parse: ' + p)
    h = hashlib.sha256()
    for name, sha in sorted(parts.items()):
        h.update(('%s\t%s\n' % (name, sha)).encode())
    if h.hexdigest()[:16] != snap:
        raise FeedIntegrityError('HOUR_FINAL snapshot sha16 differs: ' + p)
    return at, parts


GRADES = ('PROVISIONAL', 'FINAL')


def read_hour(root, hour, stream, coins=None, columns=None, mode='RECONSTRUCT', cutoff_ns=None, grade=None, window=None):
    if mode not in MODES:
        raise ValueError('mode must be one of %s' % (MODES,))
    if grade is not None and grade not in GRADES:
        raise ValueError('grade must be one of %s' % (GRADES,))
    if mode in ('RECONSTRUCT', 'GRADE_KNOWN_AT') and cutoff_ns is None:
        raise ValueError('%s needs cutoff_ns' % mode)
    if mode == 'RECONSTRUCT' and grade == 'FINAL':
        raise ValueError('RECONSTRUCT reads the PROVISIONAL artifact only (FINAL sources are FINAL-only)')
    days = manifest_days(hour)
    if window is not None:                               # V1.7 B09: never open a path of a day outside the caller's window
        first, last = window
        if not (first <= hour[:8] <= last):
            return Typed('OUTSIDE_WINDOW', 'hour %s outside %s..%s' % (hour, first, last))
        if any(d > last for d in days):
            return Typed('OUTSIDE_WINDOW', 'hour %s needs the MANIFEST of %s, after the window end %s' % (hour, days[-1], last))
    sealed_at = sealed_marker(root, hour)
    rows = manifest_rows(root, hour, stream, days)
    if sealed_at is None and not rows:
        return Typed('NOT_SEALED', hour)
    if sealed_at is None:
        raise FeedIntegrityError('MANIFEST lists %s %s but no SEALED marker' % (stream, hour))
    fin = final_marker(root, hour)
    if mode == 'GRADE_KNOWN_AT':
        known = 'FINAL' if fin is not None and fin[0] <= cutoff_ns else 'PROVISIONAL' if sealed_at <= cutoff_ns else None
        if known is None or (grade == 'FINAL' and known != 'FINAL'):
            return Typed('NOT_KNOWN_AT', 'sealed %d final %s' % (sealed_at, None if fin is None else fin[0]))
        return Typed(grade or known)
    if mode == 'MODELLED' and grade == 'FINAL':
        if fin is None:
            return Typed('NOT_FINAL', hour)
        listed = {r['file'] for r in rows}
        if not set(fin[1]) <= listed:
            raise FeedIntegrityError('HOUR_FINAL lists a part the MANIFEST does not: %s' % sorted(set(fin[1]) - listed))
        rows = [r for r in rows if r['file'] in fin[1]]  # exactly the snapshot; a LATE_SOURCE part is never read here
    files = []
    for r in rows:
        p = os.path.join(root, 'sealed', r['file'])
        if not os.path.isfile(p):
            raise FeedIntegrityError('listed file missing: ' + r['file'])
        if _sha16_file(p) != r['sha16']:
            raise FeedIntegrityError('sha16 differs: ' + r['file'])
        is_refill = '.refill' in os.path.basename(p)
        if mode == 'RECONSTRUCT' and is_refill:
            continue                                     # FINAL-only source (s3.3)
        files.append(p)
    tabs = []
    for p in files:
        names = pq.read_schema(p).names
        if mode == 'RECONSTRUCT' and 'feed_known_ns' not in names:
            return Typed('NO_AVAILABILITY_CLOCK', os.path.basename(p))
        try:
            t = pq.read_table(p, columns=None if columns is None else list(dict.fromkeys(list(columns) + (['feed_known_ns'] if mode == 'RECONSTRUCT' else []) + (['symbol'] if coins is not None and 'symbol' in names else []))))
        except Exception as e:
            raise FeedIntegrityError('undecodable %s: %s' % (p, e))
        if coins is not None and 'symbol' in t.column_names:
            t = t.filter(pc.is_in(t.column('symbol'), value_set=pa.array(list(coins))))
        if mode == 'RECONSTRUCT':
            t = t.filter(pc.less_equal(t.column('feed_known_ns'), pa.scalar(int(cutoff_ns), pa.int64())))
        tabs.append(t)
    t = pa.concat_tables(tabs) if tabs else None
    header = {'mode': mode, 'grade': grade or 'PROVISIONAL', 'hour': hour, 'stream': stream, 'sealed_written_ns': sealed_at,
              'final_written_ns': None if fin is None else fin[0], 'files': [os.path.basename(p) for p in files]}
    if mode == 'MODELLED':
        header['clock_mode'] = 'MODELLED'
        if t is not None and 'feed_known_ns' in t.column_names and t.num_rows:
            header['max_feed_known_ns'] = int(pc.max(t.column('feed_known_ns')).as_py())
        else:
            header['max_feed_known_ns'] = None              # legacy hour: no availability clock in the files
    return header, t
