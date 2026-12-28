"""feed_fill_per_coin: the fill of feed_fill_before_build (the same trade hours, CAUGHT_<D>.tsv, FILLED/WAIT, B0 line
and exit codes), with the work done one coin at a time so that the peak memory stays small.

fill D: runs the released feed_refill as released and refuses or waits before anything is written, as the parent; then
  split pass: each sealed hour of D, day P hour 23, day D+1 hour 00 and the refill parts are read once by key columns
  (symbol, t, T) and written under fill_<D>/.work/keys/ with one row group per coin;
  coin pass: per coin (sorted), its repeated sealed rows (drops), its refill rows the recorder lacks (added) and its CAUGHT
  rows, written to .work/coin/, with one stderr line 'coin <C> rows <n> rss_gb <x>';
  hour pass: each hour of D read whole, drops taken out, added rows appended in (T, t, r) order, into .work/hours/;
  end: hours moved into feed/, symlinks for every other file, CAUGHT_<D>.tsv, FILLED_<D>.ok last with the sha16 lines and
  '# peak_rss_gb <x>', then .work/ removed.
check D: prints one line and writes nothing; FILLED lines that start with '#' are skipped.
Every path is a caller argument (answers.toml command); no coin and no date is in the code.
"""
import argparse
import hashlib
import json
import os
import resource
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timedelta, timezone

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pa_csv
import pyarrow.parquet as pq

HOUR_MS = 3_600_000
DAY_MS = 86_400_000
NS_PER_MS = 1_000_000
LATE_HOUR = 10          # DAY_LATE from D+1 10:00Z on (parent ruling 3)
EXPECTED_HOUR = 8       # FILL_WAITING ... expected <D+1>T08:00Z (parent ruling 3)
EXIT_WAIT = 3
WORK = '.work'
KEY_HOURS = list(range(-1, 25))     # -1: day P hour 23, 0-23: day D, 24: day D+1 hour 00 (DESIGN step 3)
GB = 1024 ** 3
BATCH_ROWS = 1 << 20    # rows held at once when an hour file or a refill part is streamed
ZIP_BLOCK = 8 << 20     # bytes of zip csv text parsed at once in the CAUGHT count


class Refused(Exception):
    """A fault that ends the run with exit 3 and writes nothing more."""


# ---------- small helpers ----------
def sha16(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()[:16]


def day_start(day):
    return datetime.strptime(day, '%Y%m%d').replace(tzinfo=timezone.utc)


def shift(day, n):
    return (day_start(day) + timedelta(days=n)).strftime('%Y%m%d')


def utc_text(moment):
    return moment.strftime('%Y-%m-%dT%H:%MZ')


def parse_day(text):
    if len(text) != 8 or not text.isdigit():
        raise argparse.ArgumentTypeError('D must be YYYYMMDD, got %r' % text)
    try:
        day_start(text)
    except ValueError as e:
        raise argparse.ArgumentTypeError('D must be a real day: %s' % e) from e
    return text


def parse_now(text):
    for fmt in ('%Y-%m-%dT%H:%MZ', '%Y-%m-%dT%H:%M:%SZ'):
        try:
            return datetime.strptime(text, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    raise argparse.ArgumentTypeError('--now must be YYYY-MM-DDTHH:MMZ, got %r' % text)


def call(name, *args):
    return pc.call_function(name, list(args))


def is_in(values, value_set):
    return pc.call_function('is_in', [values], pc.SetLookupOptions(value_set))


def in_day_mask(times, d0):
    return call('and', call('greater_equal', times, d0), call('less', times, d0 + DAY_MS))


def hour_of(times, d0):
    return call('divide', call('subtract', times, d0), HOUR_MS)


def whole(values):
    """One Array from an Array or a ChunkedArray."""
    return values.combine_chunks() if isinstance(values, pa.ChunkedArray) else values


def first_in_runs(values):
    """True at the first row of each run of equal values (values sorted)."""
    arr = whole(values)
    n = len(arr)
    if n < 2:
        return pa.array([True] * n, pa.bool_())
    same = call('equal', arr.slice(1), arr.slice(0, n - 1))
    return pa.concat_arrays([pa.array([True], pa.bool_()), call('invert', same)])


def filled_with(value, n, kind):
    return pa.repeat(pa.scalar(value, kind), n)


def rss_gb():
    """Peak RSS of this process so far, GB with one decimal (ru_maxrss: bytes on macOS, KB on Linux)."""
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    scale = 1 if sys.platform == 'darwin' else 1024
    return '%.1f' % (peak * scale / GB)


def read_settings(path):
    values = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            key, value = line.split('=', 1)
            key = key.replace('export ', '').strip()
            values[key] = os.path.expanduser(os.path.expandvars(value.strip().strip('"').strip("'")))
    for key in ('REFILL_OUT', 'CACHE_TRADES'):
        if not values.get(key):
            raise Refused('the settings file %s has no %s' % (path, key))
    return values


# ---------- paths ----------
def trade_file(feed, day, hh):
    return os.path.join(feed, 'sealed', 'day=' + day, 'trade', 'hour=%02d.parquet' % hh)


def key_hour_file(feed, day, h):
    if h < 0:
        return trade_file(feed, shift(day, -1), 23)
    if h > 23:
        return trade_file(feed, shift(day, 1), 0)
    return trade_file(feed, day, h)


def fill_root(out_root, day):
    return os.path.join(out_root, 'fill_' + day)


def caught_name(day):
    return 'CAUGHT_%s.tsv' % day


def mark_name(day):
    return 'FILLED_%s.ok' % day


def wait_name(day):
    return 'WAIT_%s.txt' % day


# ---------- feed_refill ----------
def run_refill(args):
    """Runs feed_refill as released; returns (rc, last log line)."""
    r = subprocess.run(['bash', args.refill_tool, 'refill', args.settings, args.day], capture_output=True, text=True, check=False)
    lines = [x for x in (r.stdout + '\n' + r.stderr).splitlines() if x.strip()]
    return r.returncode, (lines[-1].strip() if lines else '')


def read_report(refill_out, day):
    path = os.path.join(refill_out, 'REFILL_REPORT_%s.json' % day)
    if not os.path.isfile(path):
        raise Refused('feed_refill wrote no report %s' % path)
    with open(path) as f:
        return json.load(f)


def first_open_coin(report):
    for entry in report.get('open') or []:
        coin = entry[0] if isinstance(entry, list) else entry.get('symbol') if isinstance(entry, dict) else entry
        if coin:
            return str(coin)
    return 'unknown'


def checked_parts(refill_out, report):
    """The part paths of the report, each checked against its sha16 before anything is written."""
    paths = []
    for part in report.get('parts') or []:
        rel, want = (part[0], part[1]) if isinstance(part, list) else (part['path'], part['sha16'])
        path = os.path.join(refill_out, rel)
        if not os.path.isfile(path):
            raise Refused('feed_refill part missing: %s' % path)
        got = sha16(path)
        if got != want:
            raise Refused('feed_refill part %s sha16 %s, its report says %s' % (rel, got, want))
        paths.append(path)
    return paths


# ---------- reading ----------
def read_keys(path, columns):
    """Columns of one parquet file, the symbol as a dictionary."""
    return pq.ParquetFile(path, read_dictionary=['symbol']).read(columns=columns)


def used_symbols(col):
    """The non-null symbol values a column holds."""
    found = set()
    for chunk in col.chunks:
        if pa.types.is_dictionary(chunk.type):
            vals = chunk.dictionary.take(call('drop_null', call('unique', chunk.indices)))
        else:
            vals = call('drop_null', call('unique', chunk))
        found.update(v for v in vals.cast(pa.string()).to_pylist() if v is not None)
    return found


def symbol_codes(col, coins):
    """Per row, the place of its symbol in coins (int32); null for a null symbol or one not in coins."""
    lookup = pc.SetLookupOptions(coins)
    out = []
    for chunk in col.chunks:
        if pa.types.is_dictionary(chunk.type):
            per_value = pc.call_function('index_in', [chunk.dictionary.cast(pa.string())], lookup)
            out.append(call('take', per_value, chunk.indices))
        else:
            out.append(pc.call_function('index_in', [chunk.cast(pa.string())], lookup))
    return pa.chunked_array(out, pa.int32())


def zip_paths(cache, day):
    tail = '-trades-%s.zip' % day_start(day).strftime('%Y-%m-%d')
    found = {}
    for name in sorted(os.listdir(cache)) if os.path.isdir(cache) else []:
        if name.endswith(tail):
            found[name[: -len(tail)]] = os.path.join(cache, name)
    return found


def read_zip_ids(path):
    """id and time (int64) of a Binance trades zip, read by column."""
    types = {'id': pa.int64(), 'time': pa.int64()}
    with zipfile.ZipFile(path) as z:
        member = [n for n in z.namelist() if n.endswith('.csv')][0]
        with z.open(member) as f:
            first = f.readline().decode().strip()
        if not first:
            return pa.table({'id': pa.array([], pa.int64()), 'time': pa.array([], pa.int64())})
        names = None if not first[:1].isdigit() else ['id', 'price', 'qty', 'quote_qty', 'time', 'is_buyer_maker']
        with z.open(member) as f:
            reader = pa_csv.open_csv(f, read_options=pa_csv.ReadOptions(column_names=names),
                                     convert_options=pa_csv.ConvertOptions(include_columns=['id', 'time'],
                                                                           column_types=types))
            return reader.read_all()


# ---------- split pass ----------
def write_by_coin(tab, path):
    """Writes tab sorted by its coin code c, one row group (or more) per code; returns {code: [row group indexes]}."""
    tab = tab.sort_by([('c', 'ascending')])
    writer = pq.ParquetWriter(path, tab.schema)
    try:
        if tab.num_rows:
            off = 0
            for item in call('value_counts', whole(tab['c'])).to_pylist():
                n = item['counts']
                writer.write_table(tab.slice(off, n), row_group_size=n)
                off += n
    finally:
        writer.close()
    groups = {}
    meta = pq.ParquetFile(path).metadata
    for i in range(meta.num_row_groups):
        stats = meta.row_group(i).column(0).statistics
        if stats is None or not stats.has_min_max or stats.min != stats.max:
            raise Refused('work file %s row group %d has no single coin' % (path, i))
        groups.setdefault(stats.min, []).append(i)
    return groups


def split_pass(args, coins, part_paths, work):
    """The key columns of the 26 sealed hours and of the refill parts, by coin code, under .work/keys/.
    Returns ({h: (ParquetFile, groups)}, (ParquetFile, groups) of the parts)."""
    keys_dir = os.path.join(work, 'keys')
    os.makedirs(keys_dir)
    coin_list = pa.array(coins, pa.string())
    sources = {}
    for h in KEY_HOURS:
        path = key_hour_file(args.feed, args.day, h)
        if not os.path.isfile(path):
            continue
        tab = read_keys(path, ['symbol', 't', 'T'])
        keys = pa.table({'c': symbol_codes(tab['symbol'], coin_list), 't': tab['t'].cast(pa.int64()),
                         'T': tab['T'].cast(pa.int64()), 'pos': pa.array(range(tab.num_rows), pa.int64())})
        del tab
        keys = keys.filter(call('is_valid', keys['c']))
        out = os.path.join(keys_dir, 'hour_%02d.parquet' % (h + 1))
        groups = write_by_coin(keys, out)
        del keys
        pa.default_memory_pool().release_unused()
        sources[h] = (pq.ParquetFile(out), groups)
    null_code = pa.scalar(len(coins), pa.int32())     # refill rows with a null symbol: their own unit (meaning 9)
    tabs, rows = [], 0
    for p in part_paths:
        tab = read_keys(p, ['symbol', 't', 'T'])
        n = tab.num_rows
        tabs.append(pa.table({'c': call('coalesce', symbol_codes(tab['symbol'], coin_list), null_code),
                              't': tab['t'].cast(pa.int64()), 'T': tab['T'].cast(pa.int64()),
                              'r': pa.array(range(rows, rows + n), pa.int64())}))
        rows += n
    if tabs:
        parts = pa.concat_tables(tabs)
    else:
        parts = pa.table({'c': pa.array([], pa.int32()), 't': pa.array([], pa.int64()), 'T': pa.array([], pa.int64()),
                          'r': pa.array([], pa.int64())})
    del tabs
    out = os.path.join(keys_dir, 'parts.parquet')
    groups = write_by_coin(parts, out)
    return sources, (pq.ParquetFile(out), groups)


# ---------- coin pass ----------
def read_unit(source, code, columns):
    pf, groups = source
    if code not in groups:
        return None
    return pf.read_row_groups(groups[code], columns=columns)


def unit_keys(sources, code):
    """(h, pos, t, T) of one coin's sealed rows, in (h, pos) order."""
    tabs = []
    for h, source in sources.items():
        tab = read_unit(source, code, ['t', 'T', 'pos'])
        if tab is not None and tab.num_rows:
            tabs.append(pa.table({'h': filled_with(h, tab.num_rows, pa.int8()), 'pos': tab['pos'], 't': tab['t'],
                                  'T': tab['T']}))
    if not tabs:
        return pa.table({'h': pa.array([], pa.int8()), 'pos': pa.array([], pa.int64()), 't': pa.array([], pa.int64()),
                         'T': pa.array([], pa.int64())})
    return pa.concat_tables(tabs)


def unit_added(parts_source, code, rec_t, d0):
    """(r, t) of one coin's refill rows with T in D whose t the recorder lacks, one per t (the first r)."""
    tab = read_unit(parts_source, code, ['t', 'T', 'r'])
    if tab is None:
        return pa.table({'r': pa.array([], pa.int64()), 't': pa.array([], pa.int64())})
    tab = tab.filter(in_day_mask(tab['T'], d0))
    if len(rec_t) and tab.num_rows:
        small = call('unique', whole(tab['t']))
        held = call('unique', rec_t.filter(is_in(rec_t, small)))
        tab = tab.filter(call('invert', is_in(tab['t'], held)))
    tab = tab.sort_by([('t', 'ascending')])
    return tab.filter(first_in_runs(tab['t'])).select(['r', 't'])


def hour_counts(hours):
    if len(hours) == 0:
        return {}
    return {x['values']: x['counts'] for x in call('value_counts', hours).to_pylist()}


def pct_text(after, binance):
    tenths = (2000 * after + binance) // (2 * binance)
    if tenths >= 1000 and after != binance:
        tenths = 999
    return '%d.%d' % (tenths // 10, tenths % 10)


def zip_batches(path):
    """id and time (int64) batches of a Binance trades zip, streamed a block at a time."""
    types = {'id': pa.int64(), 'time': pa.int64()}
    with zipfile.ZipFile(path) as z:
        member = [n for n in z.namelist() if n.endswith('.csv')][0]
        with z.open(member) as f:
            first = f.readline().decode().strip()
        if not first:
            return
        names = None if not first[:1].isdigit() else ['id', 'price', 'qty', 'quote_qty', 'time', 'is_buyer_maker']
        with z.open(member) as f:
            reader = pa_csv.open_csv(f, read_options=pa_csv.ReadOptions(column_names=names, block_size=ZIP_BLOCK),
                                     convert_options=pa_csv.ConvertOptions(include_columns=['id', 'time'],
                                                                           column_types=types))
            for batch in reader:
                yield batch


def add_counts(total, hours):
    for hour, n in hour_counts(hours).items():
        total[hour] = total.get(hour, 0) + n


def streamed_counts(zip_path, rec_t, added_t, d0):
    """(binance, held, plus) per hour from the zip streamed a block at a time; None when the ids are not strictly
    ascending through the file (then repeated ids may exist and the whole-file way is used)."""
    binance, held, plus = {}, {}, {}
    last = None
    for batch in zip_batches(zip_path):
        ids, times = batch.column('id'), batch.column('time')
        n = len(ids)
        if n == 0:
            continue
        if n > 1 and call('min', call('subtract', ids.slice(1), ids.slice(0, n - 1))).as_py() <= 0:
            return None
        lo, hi = ids[0].as_py(), ids[n - 1].as_py()
        if last is not None and lo <= last:
            return None
        last = hi
        keep = in_day_mask(times, d0)
        ids, hours = ids.filter(keep), hour_of(times.filter(keep), d0)
        if len(ids) == 0:
            continue
        add_counts(binance, hours)
        near = rec_t.filter(call('and', call('greater_equal', rec_t, lo), call('less_equal', rec_t, hi)))
        if len(near):
            add_counts(held, hours.filter(is_in(ids, near)))
        if len(added_t):
            add_counts(plus, hours.filter(is_in(ids, added_t)))
    return binance, held, plus


def caught_lines(coin, zip_path, rec_t, added_t, d0):
    """CAUGHT rows of one coin: per UTC hour of the zip time, ids_binance, ids_recorder, ids_after_fill, pct."""
    counts = streamed_counts(zip_path, rec_t, added_t, d0)
    if counts is not None:
        return counted_lines(coin, *counts)
    z = read_zip_ids(zip_path)
    z = z.filter(in_day_mask(z['time'], d0))
    z = pa.table({'id': z['id'], 'hour': hour_of(z['time'], d0)})
    z = z.sort_by([('id', 'ascending'), ('hour', 'ascending')])
    z = z.filter(first_in_runs(z['id']))
    ids, hours = whole(z['id']), whole(z['hour'])
    del z
    binance = hour_counts(hours)
    held = hour_counts(hours.filter(is_in(ids, rec_t)))
    plus = hour_counts(hours.filter(is_in(ids, added_t)))
    return counted_lines(coin, binance, held, plus)


def counted_lines(coin, binance, held, plus):
    lines = []
    for hour in sorted(binance):
        b, h = binance[hour], held.get(hour, 0)
        a = h + plus.get(hour, 0)
        lines.append('%s\t%d\t%d\t%d\t%d\t%s' % (coin, hour, b, h, a, pct_text(a, b)))
    return lines


def coin_pass(coins, zips, sources, parts_source, d0, work):
    """Every coin in sorted order, then the null-symbol unit; returns (unit work files, CAUGHT lines)."""
    coin_dir = os.path.join(work, 'coin')
    os.makedirs(coin_dir)
    files, lines = [], []
    for code, coin in list(enumerate(coins)) + [(len(coins), None)]:
        keys = unit_keys(sources, code)
        own_mask = call('and', call('greater_equal', keys['h'], 0), call('less_equal', keys['h'], 23))
        own_t = keys['t'].filter(own_mask)
        order = call('sort_indices', own_t)              # stable: ties keep (h, pos) order
        pick = order.filter(call('invert', first_in_runs(own_t.take(order))))
        drops = pa.table({'h': keys['h'].filter(own_mask).take(pick).cast(pa.int64()),
                          'pos': keys['pos'].filter(own_mask).take(pick)})
        del own_t, order, pick
        rec_t = whole(keys['t'].filter(in_day_mask(keys['T'], d0)))
        n_rows = keys.num_rows
        del keys, own_mask
        added = unit_added(parts_source, code, rec_t, d0)
        meta = parts_source[0].metadata
        n_rows += sum(meta.row_group(i).num_rows for i in parts_source[1].get(code, []))
        if coin is not None and coin in zips:
            lines += caught_lines(coin, zips[coin], rec_t, whole(added['t']), d0)
        unit = pa.concat_tables([
            pa.table({'kind': filled_with(0, drops.num_rows, pa.int8()), 'a': drops['h'], 'b': drops['pos']}),
            pa.table({'kind': filled_with(1, added.num_rows, pa.int8()), 'a': added['r'], 'b': added['t']})])
        path = os.path.join(coin_dir, '%05d.parquet' % code)
        pq.write_table(unit, path)
        files.append(path)
        del drops, added, rec_t, unit
        pa.default_memory_pool().release_unused()
        if coin is not None:
            print('coin %s rows %d rss_gb %s' % (coin, n_rows, rss_gb()), file=sys.stderr, flush=True)
    return files, lines


# ---------- hour pass ----------
def refill_full(part_paths, schema, rs):
    """The whole refill rows at the global places rs (ascending), cast to the sealed schema, in r order.
    Each part is read one batch at a time, so only the taken rows are held."""
    out, off = [], 0
    for p in part_paths:
        pf = pq.ParquetFile(p)
        for batch in pf.iter_batches(batch_size=BATCH_ROWS, columns=schema.names):
            n = batch.num_rows
            sel = rs.filter(call('and', call('greater_equal', rs, off), call('less', rs, off + n)))
            if len(sel):
                out.append(pa.Table.from_batches([batch]).take(call('subtract', sel, off)).cast(schema))
            off += n
    if not out:
        return pa.Table.from_batches([], schema=schema)
    return pa.concat_tables(out)


def added_for_hour(added, hh, d0, schema, last):
    """The refill rows of hour hh by T, with recv_wall_ns = T x 1e6 and arrival_seq after last, the hour's last kept
    sealed one (None when none is kept)."""
    rows = added.filter(call('equal', hour_of(added['T'], d0), hh))
    if rows.num_rows == 0:
        return None
    rows = rows.sort_by([('T', 'ascending'), ('t', 'ascending')])
    start = (last or 0) + 1
    seq = pa.array(range(start, start + rows.num_rows), pa.int64()).cast(schema.field('arrival_seq').type)
    recv = call('multiply', rows['T'].cast(pa.int64()), NS_PER_MS).cast(schema.field('recv_wall_ns').type)
    rows = rows.set_column(schema.get_field_index('recv_wall_ns'), 'recv_wall_ns', recv)
    rows = rows.set_column(schema.get_field_index('arrival_seq'), 'arrival_seq', seq)
    return rows.cast(schema)


def hour_pass(args, part_paths, unit_files, d0, work):
    """The 24 filled hours under .work/hours/; returns their paths and the number of added rows."""
    units = pa.concat_tables([pq.ParquetFile(p).read() for p in unit_files])
    drops = units.filter(call('equal', units['kind'], 0)).select(['a', 'b'])
    rs = whole(units.filter(call('equal', units['kind'], 1))['a'])
    rs = rs.take(call('sort_indices', rs))
    del units
    hours_dir = os.path.join(work, 'hours')
    os.makedirs(hours_dir)
    written, added = [], None
    for hh in range(24):
        pf = pq.ParquetFile(trade_file(args.feed, args.day, hh))
        schema = pf.schema_arrow
        if added is None:
            added = refill_full(part_paths, schema, rs)
        gone = whole(drops.filter(call('equal', drops['a'], hh))['b'])
        path = os.path.join(hours_dir, 'hour=%02d.parquet' % hh)
        last, off = None, 0
        with pq.ParquetWriter(path, schema) as writer:
            for batch in pf.iter_batches(batch_size=BATCH_ROWS):        # one batch held at a time
                tab = pa.Table.from_batches([batch], schema=schema)
                n = tab.num_rows
                if len(gone):
                    g = pa.array(range(off, off + n), pa.int64())
                    tab = tab.filter(call('invert', is_in(g, gone)))
                off += n
                if tab.num_rows:
                    top = call('max', tab['arrival_seq']).as_py()
                    last = top if last is None or top > last else last
                    writer.write_table(tab)
                del tab, batch
            extra = added_for_hour(added, hh, d0, schema, last)
            if extra is not None:
                writer.write_table(extra)
        written.append(path)
        pa.default_memory_pool().release_unused()
    return written, (added.num_rows if added is not None else 0)


# ---------- the end ----------
def link(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.lexists(dst):
        os.unlink(dst)
    os.symlink(os.path.abspath(src), dst)


def link_others(feed, day, root):
    """Every other file of the sealed day D, and day P hour 23, as a symlink to the sealed one."""
    src_day = os.path.join(feed, 'sealed', 'day=' + day)
    own = {os.path.join('trade', 'hour=%02d.parquet' % hh) for hh in range(24)}
    for top, _dirs, files in os.walk(src_day):
        for name in files:
            rel = os.path.relpath(os.path.join(top, name), src_day)
            if rel not in own:
                link(os.path.join(src_day, rel), os.path.join(root, 'feed', 'sealed', 'day=' + day, rel))
    prev = trade_file(feed, shift(day, -1), 23)
    if os.path.isfile(prev):
        link(prev, os.path.join(root, 'feed', 'sealed', 'day=' + shift(day, -1), 'trade', 'hour=23.parquet'))


def write_wait(root, day, coin, now):
    os.makedirs(root, exist_ok=True)
    with open(os.path.join(root, wait_name(day)), 'w') as f:
        f.write('WAIT %s: Binance trades zip of %s not out at %s\n' % (day, coin, utc_text(now)))
    return EXIT_WAIT


def remove_work(work):
    if os.path.islink(work):
        os.unlink(work)
    elif os.path.lexists(work):
        shutil.rmtree(work)


def finish(args, root, work_hours, lines):
    """Hours moved into feed/, symlinks, CAUGHT, FILLED last with the peak RSS line, .work/ removed."""
    for name in (mark_name(args.day), wait_name(args.day)):
        if os.path.lexists(os.path.join(root, name)):
            os.unlink(os.path.join(root, name))
    trade_dir = os.path.join(root, 'feed', 'sealed', 'day=' + args.day, 'trade')
    os.makedirs(trade_dir, exist_ok=True)
    written = []
    for src in work_hours:
        dst = os.path.join(trade_dir, os.path.basename(src))
        if os.path.lexists(dst):
            os.unlink(dst)
        os.replace(src, dst)
        written.append(dst)
    link_others(args.feed, args.day, root)
    caught = os.path.join(root, caught_name(args.day))
    with open(caught, 'w') as f:
        f.write('\n'.join(['coin\thour\tids_binance\tids_recorder\tids_after_fill\tpct_after_fill'] + lines) + '\n')
    marks = ['%s  %s' % (sha16(p), os.path.relpath(p, root)) for p in written + [caught]]
    marks.append('# peak_rss_gb %s' % rss_gb())
    with open(os.path.join(root, mark_name(args.day)), 'w') as f:
        f.write('\n'.join(marks) + '\n')
    remove_work(os.path.join(root, WORK))
    return caught


def do_fill(args):
    pa.set_memory_pool(pa.system_memory_pool())          # freed buffers go back to the system, so RSS tracks what is held
    root = fill_root(args.out_root, args.day)
    rc, last = run_refill(args)
    settings = read_settings(args.settings)
    if rc == EXIT_WAIT:
        report = read_report(settings['REFILL_OUT'], args.day) if os.path.isfile(
            os.path.join(settings['REFILL_OUT'], 'REFILL_REPORT_%s.json' % args.day)) else {}
        return write_wait(root, args.day, first_open_coin(report), args.now)
    if rc != 0:
        print('feed_refill exit %d: %s' % (rc, last), file=sys.stderr)
        return rc
    part_paths = checked_parts(settings['REFILL_OUT'], read_report(settings['REFILL_OUT'], args.day))
    d0 = int(day_start(args.day).timestamp()) * 1000
    for hh in range(24):
        if not os.path.isfile(trade_file(args.feed, args.day, hh)):
            raise Refused('sealed trade hour missing: %s' % trade_file(args.feed, args.day, hh))
    zips = zip_paths(settings['CACHE_TRADES'], args.day)
    own_coins = set()
    for hh in range(24):
        own_coins |= used_symbols(read_keys(trade_file(args.feed, args.day, hh), ['symbol'])['symbol'])
    missing = sorted(c for c in own_coins if c not in zips)
    if missing:
        return write_wait(root, args.day, missing[0], args.now)
    refill_coins = set()
    for p in part_paths:
        refill_coins |= used_symbols(read_keys(p, ['symbol'])['symbol'])
    coins = sorted(own_coins | refill_coins | set(zips))
    work = os.path.join(root, WORK)
    remove_work(work)                                    # a crashed run's .work/ is emptied first
    os.makedirs(work)
    sources, parts_source = split_pass(args, coins, part_paths, work)
    unit_files, lines = coin_pass(coins, zips, sources, parts_source, d0, work)
    del sources, parts_source
    work_hours, n_added = hour_pass(args, part_paths, unit_files, d0, work)
    caught = finish(args, root, work_hours, lines)
    print('FILLED %s: %d rows added, %s' % (args.day, n_added, caught))
    return 0


# ---------- the check ----------
def check_filled(root, day):
    """(line, rc) for a day with its table and mark; mark lines that start with '#' are skipped."""
    with open(os.path.join(root, mark_name(day))) as f:
        for line in f:
            if not line.strip() or line.startswith('#'):
                continue
            want, rel = line.split(None, 1)
            path = os.path.join(root, rel.strip())
            if not os.path.isfile(path) or sha16(path) != want:
                return 'FILL_BAD %s %s sha16' % (day, rel.strip()), EXIT_WAIT
    short = []
    with open(os.path.join(root, caught_name(day))) as f:
        next(f)
        for line in f:
            cells = line.rstrip('\n').split('\t')
            if len(cells) == 6 and cells[2] != cells[4]:
                short.append(cells)
    if short:
        c = short[0]
        return 'FILL_SHORT %s %s %s short_rows %d' % (c[0], c[1], c[5], len(short)), EXIT_WAIT
    return 'B0 fill OK', 0


def check_wait(root, day, now):
    with open(os.path.join(root, wait_name(day))) as f:
        text = f.read().strip()
    coin = text.split(' zip of ', 1)[1].split(' ', 1)[0] if ' zip of ' in text else 'unknown'
    next_day = day_start(day) + timedelta(days=1)
    if now < next_day + timedelta(hours=LATE_HOUR):
        return 'FILL_WAITING %s %s expected %sT%02d:00Z' % (day, coin, next_day.strftime('%Y%m%d'), EXPECTED_HOUR), 0
    return 'DAY_LATE %s %s' % (day, coin), EXIT_WAIT


def do_check(args):
    root = fill_root(args.out_root, args.day)
    if os.path.isfile(os.path.join(root, mark_name(args.day))) and os.path.isfile(os.path.join(root, caught_name(args.day))):
        line, rc = check_filled(root, args.day)
    elif os.path.isfile(os.path.join(root, wait_name(args.day))):
        line, rc = check_wait(root, args.day, args.now)
    else:
        line, rc = 'FILL_MISSING %s' % args.day, EXIT_WAIT
    print(line)
    return rc


# ---------- the command ----------
def parser():
    p = argparse.ArgumentParser(prog='feed_fill_per_coin', description=__doc__)
    sub = p.add_subparsers(dest='cmd', required=True)
    f = sub.add_parser('fill')
    f.add_argument('day', type=parse_day)
    f.add_argument('--out-root', required=True)
    f.add_argument('--feed', required=True)
    f.add_argument('--refill-tool', required=True)
    f.add_argument('--settings', required=True)
    f.add_argument('--now', type=parse_now, default=None)
    c = sub.add_parser('check')
    c.add_argument('day', type=parse_day)
    c.add_argument('--out-root', required=True)
    c.add_argument('--now', type=parse_now, default=None)
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    if args.now is None:
        args.now = datetime.now(timezone.utc)
    try:
        return do_fill(args) if args.cmd == 'fill' else do_check(args)
    except Refused as e:
        print('REFUSED: %s' % e, file=sys.stderr)
        return EXIT_WAIT


if __name__ == '__main__':
    raise SystemExit(main())
