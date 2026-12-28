"""u2_readers/live_rows.py -- the rows of Live/live_inputs' hour files, text or binary (UI2 V2.50, UI seat, 27 Nov 2026; the owner via the coordinator
).

LIVE4's writer (live_inputs V0_15, code/ll_store_v1.py) writes each hour of a store as <day dir>/<name>_<HH>.r<pid>.arrow (an Arrow IPC stream per
process, append only, readable while written) and seals a finished hour into <name>_<HH>.parquet (the parts then go). Until 15:30Z the text file
<name>_<HH>.tsv is written beside it with the same lines. THIS MODULE gives every UI2 reader the same tab-separated lines it read from the text, from
whichever form an hour has: the parquet, else the arrow parts (sorted by name, the writer's own order), else the tsv. 'export' rows come back as
the 8 text columns (code, coin, as_of_us, known_at_us, value, stale, side, setting): value is value_text when the writer kept the text, else the
float's own repr (the writer keeps value_text whenever repr would not give the text back, so the text is exact); stale is 1 or 0. Any other name
(TICKS ...) comes back as its string columns c0, c1, ... joined by tabs. READ ONLY; pyarrow is imported only when a binary file is there."""
import glob
import os

FORMS = ('parquet', 'arrow', 'tsv')


def arrow_main_thread():
    """V2.52 (UI seat, 27 Nov 2026): call once in the server's main thread, before any request thread. pyarrow 25's default allocator
    (mimalloc) crashes the process (SIGSEGV in mi_thread_init, crash reports Python-2026-11-27-130026.ips and -134043.ips: the 8762
    server died at 12:00:26Z and 12:40:43Z) when pyarrow is first imported in one thread and then used in another, which is what a lazy
    import in a request of the threaded server does. The system allocator, set before the first import, does not."""
    os.environ.setdefault('ARROW_DEFAULT_MEMORY_POOL', 'system')
    import pyarrow  # noqa: F401
    import pyarrow.ipc  # noqa: F401
    import pyarrow.parquet  # noqa: F401
    return pyarrow.default_memory_pool().backend_name


def _pa():
    import pyarrow as pa
    import pyarrow.ipc as ipc
    import pyarrow.parquet as pq
    return pa, ipc, pq


def stems(day_dir, name):
    """the hours of one name in a day folder, oldest first: ['<name>_00', ...], whatever form each is in"""
    try:
        files = os.listdir(day_dir)
    except OSError:
        return []
    out = set()
    pre = name + '_'
    for n in files:
        if not n.startswith(pre):
            continue
        st = n.split('.', 1)[0]
        if len(st) == len(pre) + 2 and st[len(pre):].isdigit() and (n.endswith('.tsv') or n.endswith('.parquet') or n.endswith('.arrow')):
            out.add(st)
    return sorted(out)


def form(day_dir, stem):
    """('parquet', [path]) | ('mixed', [parquet, parts...]) | ('arrow', [parts]) | ('tsv', [path]) | (None, [])
    V2.53 (LIVE4 13:25Z): a restart inside an hour can seal part of the open hour, so an hour may hold its parquet AND newer arrow parts:
    'mixed', read both, the parquet's rows first (LIVE4 V0_14_4 read_hour does the same)"""
    p = os.path.join(day_dir, stem + '.parquet')
    parts = sorted(glob.glob(os.path.join(day_dir, stem + '.r*.arrow')))
    if os.path.exists(p):
        return ('mixed', [p] + parts) if parts else ('parquet', [p])
    if parts:
        return 'arrow', parts
    t = os.path.join(day_dir, stem + '.tsv')
    if os.path.exists(t):
        return 'tsv', [t]
    return None, []


def _read_part(path):
    """the whole batches of one arrow stream part (a batch still being written is left for the next read)"""
    pa, ipc, _ = _pa()
    bs = []
    try:
        with pa.memory_map(path, 'r') as src:
            r = ipc.open_stream(src)
            try:
                for b in r:
                    bs.append(b)
            except Exception:
                pass
            sch = r.schema
    except Exception:
        return None
    return pa.Table.from_batches(bs, schema=sch) if bs else None


def tables(day_dir, stem):
    """(form, [(source path, table or None)]) of one hour, binary only; the tsv is not read here"""
    f, paths = form(day_dir, stem)
    if f in ('parquet', 'mixed', 'arrow'):
        return f, [(p, table_of(p)) for p in paths]
    return f, []


def counts(day_dir, stem):
    """(form, [(path, rows)]) of one binary hour, cheaply: the parquet's footer, the arrow parts' batches (memory-mapped, not converted)"""
    f, paths = form(day_dir, stem)
    out = []
    for p in paths if f in ('parquet', 'mixed', 'arrow') else []:
        if p.endswith('.parquet'):
            _, _, pq = _pa()
            try:
                out.append((p, pq.ParquetFile(p).metadata.num_rows))
            except Exception:
                out.append((p, 0))
        else:
            t = _read_part(p)
            out.append((p, 0 if t is None else t.num_rows))
    return f, out


def table_of(path):
    """one binary file's table: a parquet, or an arrow part"""
    if path.endswith('.parquet'):
        _, _, pq = _pa()
        try:
            return pq.read_table(path)
        except Exception:
            return None
    return _read_part(path)


def lines_of(table, start=0, stop=None):
    """rows [start:stop] of a table -> the text lines the tsv held"""
    if table is None:
        return []
    n = table.num_rows
    stop = n if stop is None else min(stop, n)
    if start >= stop:
        return []
    t = table.slice(start, stop - start)
    names = t.column_names
    if names[:2] == ['code', 'coin'] and 'value_text' in names:
        c = {k: t.column(k).to_pylist() for k in ('code', 'coin', 'as_of_us', 'known_at_us', 'value', 'value_text', 'stale', 'side', 'setting')}
        out = []
        for i in range(len(c['code'])):
            vt = c['value_text'][i]
            v = vt if vt is not None else ('' if c['value'][i] is None else repr(c['value'][i]))
            out.append('%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s' % (c['code'][i], c['coin'][i], c['as_of_us'][i], c['known_at_us'][i], v,
                                                           1 if c['stale'][i] else 0, c['side'][i] or '', c['setting'][i] or ''))
        return out
    cols = [t.column(k).to_pylist() for k in names]
    return ['\t'.join('' if x is None else str(x) for x in r) for r in zip(*cols)]


def newest(root, name, k=2):
    """the k newest hours of a store, newest first, over its two newest day folders: [(day dir, stem)]"""
    try:
        days = sorted((n for n in os.listdir(root) if n.startswith('day=') and len(n) == 12), reverse=True)
    except OSError:
        return []
    out = []
    for d in days[:2]:
        dd = os.path.join(root, d)
        out += [(dd, s) for s in reversed(stems(dd, name))]
        if len(out) >= k:
            break
    return out[:k]


def where(day_dir, stem):
    """the path(s) an hour was read from, for read_from words"""
    return form(day_dir, stem)[1]


def tail(day_dir, stem, n_bytes):
    """the newest whole lines of an hour, about n_bytes of text: the tsv's last bytes, or the binary's last rows (n_bytes // 90 rows)"""
    f, paths = form(day_dir, stem)
    if f == 'tsv':
        from u2_readers.live_cadence import tail_lines
        return tail_lines(paths[0], n_bytes)
    if f is None:
        return []
    n_rows = max(1, n_bytes // 90)
    _, tabs = tables(day_dir, stem)
    out = []
    for _, t in reversed(tabs):                      # the newest part last in name order: take from the end
        if t is None:
            continue
        take = n_rows - len(out)
        if take <= 0:
            break
        out = lines_of(t, max(0, t.num_rows - take)) + out
    return out


def size_hint(day_dir, stem):
    """bytes of text an hour stands for (the tsv's size, else rows x 90): to split a byte budget the old way"""
    f, paths = form(day_dir, stem)
    if f == 'tsv':
        return os.path.getsize(paths[0])
    if f is None:
        return 0
    _, tabs = tables(day_dir, stem)
    return 90 * sum(t.num_rows for _, t in tabs if t is not None)
