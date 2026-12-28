"""ll_store_v1.py (live_inputs V0_15, LIVE4 27 Nov 2026).
The runners' export files as TYPED binary: every minute's lines go to an Arrow IPC stream part of the hour (<day dir>/<name>_<HH>.r<N>.arrow,
one stream per process run, named r<start UTC>_<pid> so parts order by start; the recorder's live-part pattern: append-only, readable while written), and an hour whose parts are all closed is
sealed into one parquet (<name>_<HH>.parquet, zstd), the parts then removed. During the dual-write proof the text file is still written
(LL_TEXT=1, default); LL_TEXT=0 writes binary only.
Schemas: 'export' (8 columns of the export contract): code str, coin str, as_of_us int64, known_at_us int64, value float64 (NaN when the text
is not a number), value_text str (the text when it is not a float's own repr: kept exactly, so no value is lost), stale int8, side str,
setting str (the 8th column: setting / reason). Any other name (TICKS ...): every column a string (c0, c1, ...), exact.
Drop-in for the runners' fh(): TeeFile(path_tsv) has write() / close() / context manager like open(path, 'a')."""
import glob, os, re, threading, time
import pyarrow as pa, pyarrow.ipc as ipc, pyarrow.parquet as pq

TEXT = os.environ.get('LL_TEXT', '1') != '0'
EXPORT = pa.schema([('code', pa.string()), ('coin', pa.string()), ('as_of_us', pa.int64()), ('known_at_us', pa.int64()), ('value', pa.float64()),
                    ('value_text', pa.string()), ('stale', pa.int8()), ('side', pa.string()), ('setting', pa.string())])
_W = {}; _L = threading.Lock(); RUN = '%s_%d' % (time.strftime('%Y%m%dT%H%M%S', time.gmtime()), os.getpid())   # the run: its start (UTC) and pid; pids wrap, stamps order


def _float_exact(s):
    """(float, None) when float(s) prints back as s (repr), else (NaN or the float, s): the text is kept whenever it would not round-trip"""
    try: f = float(s)
    except ValueError: return float('nan'), s
    return (f, None) if repr(f) == s else (f, s)


def export_batch(lines):
    cols = {k: [] for k in EXPORT.names}
    for ln in lines:
        x = ln.split('\t')
        if len(x) < 5: continue
        x += [''] * (8 - len(x))
        try: a, k = int(x[2]), int(x[3])
        except ValueError: continue
        v, vt = _float_exact(x[4])
        cols['code'].append(x[0]); cols['coin'].append(x[1]); cols['as_of_us'].append(a); cols['known_at_us'].append(k)
        cols['value'].append(v); cols['value_text'].append(vt); cols['stale'].append(1 if x[5] in ('1', 'True', 'true') else 0)
        cols['side'].append(x[6]); cols['setting'].append(x[7])
    return pa.RecordBatch.from_pydict(cols, schema=EXPORT)


def text_batch(lines):
    rows = [ln.split('\t') for ln in lines if ln]
    n = max((len(r) for r in rows), default=0); sch = pa.schema([('c%d' % i, pa.string()) for i in range(n)])
    return pa.RecordBatch.from_pydict({'c%d' % i: [r[i] if i < len(r) else '' for r in rows] for i in range(n)}, schema=sch), sch


def _part_path(tsv):
    d, b = os.path.split(tsv); stem = b[:-4] if b.endswith('.tsv') else b
    return os.path.join(d, '%s.r%s.arrow' % (stem, RUN)), stem, d


def append(tsv, lines):
    """append the lines (no trailing newline) to the binary part of the file's hour; seals older hours of the day whose parts are closed"""
    if not lines: return
    p, stem, d = _part_path(tsv)
    name = stem.rsplit('_', 1)[0]
    if name == 'export': b = export_batch(lines); sch = EXPORT
    else: b, sch = text_batch(lines)
    with _L:
        w = _W.get(p)
        if w is not None and w[2] != sch:                                   # a text file whose column count changed: a new part
            w[1].close(); w[0].close(); _W.pop(p); p = p[:-6] + '.c%d.arrow' % len(sch.names); w = _W.get(p)
        if w is None:
            for q in [q for q in _W if os.path.dirname(q) == d and os.path.basename(q).split('.r')[0] != stem and os.path.basename(q).startswith(name + '_')]:
                f_, wr_, _ = _W.pop(q); wr_.close(); f_.close()                # the previous hour's part of this name: closed (the hour moved on)
            f = open(p, 'ab'); wr = ipc.new_stream(f, sch); w = _W[p] = (f, wr, sch)
            seal_dir(d, keep_stem=stem)
        w[1].write_batch(b); w[0].flush()


def seal_dir(d, keep_stem=None):
    """every hour of d whose parts are not open in this process and not the hour being written: parts -> one parquet, parts removed"""
    open_stems = {os.path.basename(q).split('.r')[0] for q in _W if os.path.dirname(q) == d}
    stems = {}
    for q in glob.glob(os.path.join(d, '*.r*.arrow')):
        stems.setdefault(os.path.basename(q).split('.r')[0], []).append(q)
    for stem, parts in stems.items():
        if stem == keep_stem or stem in open_stems or os.path.exists(os.path.join(d, stem + '.parquet')): continue
        tabs = []
        for q in sorted(parts):
            try:
                with open(q, 'rb') as f: tabs.append(ipc.open_stream(f).read_all())
            except Exception: continue                                         # a part another process still writes: next time
        if not tabs: continue
        T = pa.concat_tables(tabs, promote_options='default'); out = os.path.join(d, stem + '.parquet')
        pq.write_table(T, out + '.tmp', compression='zstd'); os.replace(out + '.tmp', out)
        for q in parts: os.remove(q)


def read_hour(d, stem):
    """the rows of an hour: the sealed parquet, else every part (the newest lines of a part being written included)"""
    p = os.path.join(d, stem + '.parquet')
    if os.path.exists(p): return pq.read_table(p)
    tabs = []
    for q in sorted(glob.glob(os.path.join(d, stem + '.r*.arrow'))):            # by the run's start stamp; rows: sort by as_of_us, known_at_us
        with open(q, 'rb') as f:
            r = ipc.open_stream(f); bs = []
            try:
                for b in r: bs.append(b)
            except Exception: pass                                             # a batch being written: the rest next read
            if bs: tabs.append(pa.Table.from_batches(bs))
    return pa.concat_tables(tabs, promote_options='default') if tabs else None


class TeeFile(object):
    """open(path, 'a') for the runners: the text file (while LL_TEXT=1) and the binary part get the same lines"""
    def __init__(self, path):
        self.path = path; self.buf = []

    def write(self, s):
        self.buf.append(s)

    def close(self):
        s = ''.join(self.buf); self.buf = []
        if TEXT:
            with open(self.path, 'a') as f: f.write(s)
        append(self.path, [ln for ln in s.split('\n') if ln])

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()
