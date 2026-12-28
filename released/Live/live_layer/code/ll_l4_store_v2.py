"""ll_l4_store_v2.py (live_layer V1.6, LIVE4 27 Nov 2026): a byte copy of live_inputs V0_14_2's code/ll_store_v2.py under this tool's layer name
(one writer for every live export: the typed binary of the export, Arrow hour parts sealed to parquet, the newest-minute sidecars). ll_store_v2 text:
(live_inputs V0_14_2, LIVE4 27 Nov 2026) = ll_store_v1 + (1) after every append of an export, a small sidecar
<stem>.r<run>.last.json beside the part: the newest as_of of the batch, the rows of that minute, their lag (known_at - as_of) p50 and max, and per
code the rows and the non-empty values, so a monitor reads one small file, never the hour part; (2) append_table(path, row) for small logs
(GAPS.parquet: the table rewritten with the row added); (3) newest(d): the newest as_of of a day folder from the sidecars, the sealed parquets
and the text files (any of them), for the self-fill. ll_store_v1 text: (live_inputs V0_15, LIVE4 27 Nov 2026).
The runners' export files as TYPED binary: every minute's lines go to an Arrow IPC stream part of the hour (<day dir>/<name>_<HH>.r<N>.arrow,
one stream per process run, named r<start UTC>_<pid> so parts order by start; the recorder's live-part pattern: append-only, readable while written), and an hour whose parts are all closed is
sealed into one parquet (<name>_<HH>.parquet, zstd), the parts then removed. During the dual-write proof the text file is still written
(LL_TEXT=1, default); LL_TEXT=0 writes binary only.
Schemas: 'export' (8 columns of the export contract): code str, coin str, as_of_us int64, known_at_us int64, value float64 (NaN when the text
is not a number), value_text str (the text when it is not a float's own repr: kept exactly, so no value is lost), stale int8, side str,
setting str (the 8th column: setting / reason). Any other name (TICKS ...): every column a string (c0, c1, ...), exact.
Drop-in for the runners' fh(): TeeFile(path_tsv) has write() / close() / context manager like open(path, 'a')."""
import glob, json, os, re, threading, time
import pyarrow as pa, pyarrow.ipc as ipc, pyarrow.parquet as pq

TEXT = os.environ.get('LL_TEXT', '1') != '0'
EXPORT = pa.schema([('code', pa.string()), ('coin', pa.string()), ('as_of_us', pa.int64()), ('known_at_us', pa.int64()), ('value', pa.float64()),
                    ('value_text', pa.string()), ('stale', pa.int8()), ('side', pa.string()), ('setting', pa.string())])
_W = {}; _L = threading.Lock(); RUN = '%s_%d' % (time.strftime('%Y%m%dT%H%M%S', time.gmtime()), os.getpid())   # the run: its start (UTC) and pid; pids wrap, stamps order


def _float_exact(s):
    """(float, None) when float(s) prints back as s (repr), else (NaN or the float, s): the text is kept whenever it would not round-trip"""
    if s == 'NaN': return float('nan'), None                                # v2: the export's empty value: NaN, no text (read back as 'NaN')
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
            olds = set()                                                    # V1.6.1: a part of this name in ANOTHER day folder (hour 23 at midnight) is closed too
            for q in [q for q in _W if os.path.basename(q).startswith(name + '_') and (os.path.dirname(q) != d or os.path.basename(q).split('.r')[0] != stem)]:
                f_, wr_, _ = _W.pop(q); wr_.close(); f_.close(); _SC.pop(q, None)
                if os.path.dirname(q) != d: olds.add(os.path.dirname(q))   # v2: the closed part's sidecar leaves RAM (flat)                # the previous hour's part of this name: closed (the hour moved on)
            f = open(p, 'ab'); wr = ipc.new_stream(f, sch); w = _W[p] = (f, wr, sch)
            seal_dir(d, keep_stem=stem)
            for od in sorted(olds): seal_dir(od)                            # V1.6.1: the day before's last hour is sealed (it was never: no write came to that folder again)
        w[1].write_batch(b); w[0].flush()
        if name == 'export' and b.num_rows: _sidecar(p, b)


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



_SC = {}


def _sidecar(p, b):
    """per code, its newest minute in this part: as_of, rows, non-empty values, lag (known_at - as_of) p50 and max (s); the top as_of; kept in RAM
    for the part and written atomically after every append (a monitor reads this one small file, never the hour part)"""
    import pyarrow.compute as pc
    sc = _SC.setdefault(p, {}); per = {}
    for c, a, k, v, vt in zip(b.column('code').to_pylist(), b.column('as_of_us').to_pylist(), b.column('known_at_us').to_pylist(),
                              b.column('value').to_pylist(), b.column('value_text').to_pylist()):
        x = per.get(c)
        if x is None or a > x[0]: x = per[c] = [a, 0, 0, []]
        if a == x[0]: x[1] += 1; x[2] += 1 if (vt is not None or v == v) else 0; x[3].append((k - a) / 1e6)
    for c, (a, n, ne, lags) in per.items():
        old = sc.get(c)
        if old is None or a >= old['as_of_us']:
            lags.sort(); sc[c] = dict(as_of_us=a, rows=n, nonempty=ne, lag_p50_s=lags[len(lags) // 2], lag_max_s=lags[-1])
    j = dict(as_of_us=max(x['as_of_us'] for x in sc.values()), written_us=int(time.time() * 1e6), codes=sc)
    q = p[:-6] + '.last.json'; open(q + '.tmp', 'w').write(json.dumps(j)); os.replace(q + '.tmp', q)
