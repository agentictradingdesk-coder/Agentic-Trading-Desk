"""part_census: for a built day D, each part's rows and bytes against the same part over the built days before D.

Inputs (all by argument, nothing fixed in the code): --day D (YYYYMMDD), --window (built days before D, default 7),
--markers (folder of BUILT_<day>.ok), --lab-days (lab days root), --lab-code (folder holding the lab3 package),
--store (census store), --out (result folder).
Outputs: OUT/PART_CENSUS_D.parquet (one row per part of D's marker, plus one GONE_PART row per part a window day has and
D's marker does not), STORE/CENSUS_<day>.parquet per counted day (written once, never overwritten), a summary on stdout.
Refusals: a day with no marker, or a window below 1: text on stderr, exit 2, nothing written.
Parts are opened only by the names in the markers, through lab3.days Days(root, 'check').index; no folder is listed and
no data block is opened (data files are only stat-ed by name).
"""
import argparse
import datetime
import importlib
import json
import os
import sys

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

STATUSES = ('SHA_DIFFERS', 'NO_FILE', 'NEW_PART', 'OFF_SPREAD', 'IN_SPREAD', 'GONE_PART')
SPREAD = ('rows_median7', 'rows_min7', 'rows_max7', 'bytes_median7', 'bytes_min7', 'bytes_max7')
OUT_SCHEMA = pa.schema([('day', pa.string()), ('part', pa.string()), ('index_sha16', pa.string()),
                        ('rows', pa.int64()), ('bytes', pa.int64())]
                       + [(c, pa.int64()) for c in SPREAD]
                       + [('days_in_window', pa.int64()), ('status', pa.string())])
STORE_SCHEMA = pa.schema([('day', pa.string()), ('part', pa.string()), ('index_sha16', pa.string()),
                          ('kind', pa.string()), ('rows', pa.int64()), ('bytes', pa.int64())])
DAY_FORMAT = '%Y%m%d'


class Refusal(Exception):
    """a run refused before any output: the text goes to stderr, exit 2"""


def parse_args(argv):
    """argv -> namespace of the seven settings; argparse exits 2 on a bad argument"""
    ap = argparse.ArgumentParser(prog='part_census', description='rows and bytes of each part of a built day against its window')
    ap.add_argument('--day', required=True)
    ap.add_argument('--window', type=int, default=7)
    ap.add_argument('--markers', required=True)
    ap.add_argument('--lab-days', required=True)
    ap.add_argument('--lab-code', required=True)
    ap.add_argument('--store', required=True)
    ap.add_argument('--out', required=True)
    return ap.parse_args(argv)


def shift_day(day, n):
    """YYYYMMDD text moved by n calendar days"""
    d = datetime.datetime.strptime(day, DAY_FORMAT) + datetime.timedelta(days=n)
    return d.strftime(DAY_FORMAT)


def marker_path(markers, day):
    """path of a day's BUILT marker"""
    return os.path.join(markers, 'BUILT_%s.ok' % day)


def read_marker(markers, day):
    """BUILT_<day>.ok -> list of (part, sha16) in the marker's order, or None when the day has no marker"""
    try:
        with open(marker_path(markers, day), encoding='utf-8') as f:
            lines = f.read().splitlines()
    except FileNotFoundError:
        return None
    out = []
    for ln in lines:
        if not ln.strip() or ln.startswith('#'):
            continue
        part, sha = ln.split('\t', 1)
        out.append((part.strip(), sha.strip()))
    return out


def load_days_module(lab_code):
    """the lab3.days module, loaded from the folder holding the lab3 package (no bytecode written there)"""
    sys.dont_write_bytecode = True
    if lab_code not in sys.path:
        sys.path.insert(0, lab_code)
    return importlib.import_module('lab3.days')


def window_days(markers, day, window):
    """the built days before day: walk back from day-1, at most 2 x window calendar days, until window are found"""
    found = []
    for k in range(1, 2 * window + 1):
        w = shift_day(day, -k)
        if os.path.isfile(marker_path(markers, w)):
            found.append(w)
            if len(found) == window:
                break
    return found


def shape_rows(shape):
    """product of a shape's sizes"""
    return int(np.prod([int(x) for x in shape], dtype=np.int64)) if shape else 0


def reading_rows(entry):
    """rows of one reading or band: the product of its recorded shape (shapes per field: the largest)"""
    if 'shape' in entry:
        return shape_rows(entry['shape'])
    shapes = entry.get('shapes') or {}
    return max((shape_rows(s) for s in shapes.values()), default=0)


def index_kind(ix):
    """BIN, TABLE, BAND or READINGS, from the index"""
    if 'bins' in ix:
        return 'BIN'
    if 'tables' in ix:
        return 'TABLE'
    if ix.get('kind') == 'BAND':
        return 'BAND'
    return 'READINGS'


def table_entries(ix):
    """(name, entry) of each table of a TABLE index (a dict or a list)"""
    tabs = ix['tables']
    if isinstance(tabs, dict):
        return sorted(tabs.items())
    return [(str(t.get('name', i)), t) for i, t in enumerate(tabs)]


def rows_of_index(ix, kind):
    """row count of a part from its index alone: BIN rows, TABLE sum of table rows, BAND/READINGS sum of shape products"""
    if kind == 'BIN':
        return int(ix['rows'])
    if kind == 'TABLE':
        return sum(int(t['rows']) for _, t in table_entries(ix))
    blocks = ix['bands'] if kind == 'BAND' else ix['readings']
    return sum(reading_rows(b) for b in blocks.values())


def data_files(ix, kind):
    """names of the data files the index names"""
    if kind == 'BIN':
        return ['BIN.%s.lz4' % field for field in sorted(ix['bins'])]
    if kind == 'TABLE':
        return ['%s.t.lz4' % name for name, _ in table_entries(ix)]
    blocks = ix['bands'] if kind == 'BAND' else ix['readings']
    return ['%s.%s.lz4' % (code, field) for code in sorted(blocks) for field in sorted(blocks[code]['files'])]


def bytes_of_index(pdir, ix, kind):
    """sum of os.stat sizes of the data files the index names, index.json not counted"""
    return sum(os.stat(os.path.join(pdir, name)).st_size for name in data_files(ix, kind))


def has_no_file(pdir):
    """True when the part's REASONS.txt names NO_FILE (absent file: False)"""
    try:
        with open(os.path.join(pdir, 'REASONS.txt'), encoding='utf-8') as f:
            return any('NO_FILE' in ln for ln in f)
    except FileNotFoundError:
        return False


def census_of_day(days, lab_days, day, marker):
    """count each marker part of day -> dict part: {index_sha16, kind, rows, bytes, no_file}"""
    out = {}
    for part, _ in marker:
        ix = days.index(day, part)
        kind = index_kind(ix)
        pdir = os.path.join(lab_days, 'day=%s' % day, part)
        out[part] = {'index_sha16': ix['_sha16'], 'kind': kind, 'rows': rows_of_index(ix, kind),
                     'bytes': bytes_of_index(pdir, ix, kind), 'no_file': has_no_file(pdir)}
    return out


def census_names(store, day, marker):
    """the store files a day's census may sit in: the first count, then one named by the marker's sha16 (a rebuild)"""
    tag = days_tag(marker)
    return [os.path.join(store, 'CENSUS_%s.parquet' % day), os.path.join(store, 'CENSUS_%s.%s.parquet' % (day, tag))]


def days_tag(marker):
    """a short stable tag of a marker's parts and sha16s"""
    import hashlib
    text = json.dumps([list(ps) for ps in marker], separators=(',', ':')).encode()
    return hashlib.sha256(text).hexdigest()[:16]


def read_stored_census(path):
    """a stored census -> dict part: {index_sha16, kind, rows, bytes}, or None when the file is absent"""
    if not os.path.isfile(path):
        return None
    t = pq.ParquetFile(path).read(columns=list(STORE_SCHEMA.names))
    return {r['part']: {'index_sha16': r['index_sha16'], 'kind': r['kind'], 'rows': r['rows'], 'bytes': r['bytes']}
            for r in t.to_pylist()}


def write_census(path, day, marker, census):
    """write a day's census once; an existing file is never overwritten"""
    if os.path.exists(path):
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    parts = [p for p, _ in marker if p in census]
    cols = {'day': [day] * len(parts), 'part': parts,
            'index_sha16': [census[p]['index_sha16'] for p in parts], 'kind': [census[p]['kind'] for p in parts],
            'rows': [census[p]['rows'] for p in parts], 'bytes': [census[p]['bytes'] for p in parts]}
    pq.write_table(pa.table(cols, schema=STORE_SCHEMA), path)


def stored_matches(stored, marker):
    """True when a stored census holds exactly the marker's parts with the marker's sha16s"""
    return stored is not None and {p: v['index_sha16'] for p, v in stored.items()} == dict(marker)


def window_census(days, args, w, marker):
    """a window day's census: read back from the store when its sha16s equal the marker now, else counted and stored"""
    names = census_names(args.store, w, marker)
    for path in names:
        stored = read_stored_census(path)
        if stored_matches(stored, marker):
            return stored
    census = census_of_day(days, args.lab_days, w, marker)
    for path in names:
        if not os.path.exists(path):
            write_census(path, w, marker, census)
            break
    return census


def store_day_census(args, day, marker, census):
    """store D's census unless a file already holds it; never overwrites"""
    names = census_names(args.store, day, marker)
    for path in names:
        stored = read_stored_census(path)
        if stored is not None and {p: v['index_sha16'] for p, v in stored.items()} == \
                {p: v['index_sha16'] for p, v in census.items()}:
            return
    for path in names:
        if not os.path.exists(path):
            write_census(path, day, marker, census)
            return


def lower_median(values):
    """the lower middle of the sorted values"""
    s = sorted(values)
    return s[(len(s) - 1) // 2]


def spread(values):
    """(median, min, max) of a list, or three None when empty"""
    if not values:
        return None, None, None
    return lower_median(values), min(values), max(values)


def status_of(sha_ok, no_file, spread_rows, spread_bytes, rows, nbytes):
    """one status: SHA_DIFFERS, NO_FILE, NEW_PART, OFF_SPREAD, else IN_SPREAD"""
    if not sha_ok:
        return 'SHA_DIFFERS'
    if no_file:
        return 'NO_FILE'
    if spread_rows[1] is None:
        return 'NEW_PART'
    if not (spread_rows[1] <= rows <= spread_rows[2]) or not (spread_bytes[1] <= nbytes <= spread_bytes[2]):
        return 'OFF_SPREAD'
    return 'IN_SPREAD'


def build_rows(day, marker, census, wcens, n_window):
    """the result rows: D's marker parts in order, then GONE_PART parts by name"""
    rows = []
    in_d = {p for p, _ in marker}
    seen = sorted({p for c in wcens for p in c} - in_d)
    for part in [p for p, _ in marker] + seen:
        wr = [int(c[part]['rows']) for c in wcens if part in c]
        wb = [int(c[part]['bytes']) for c in wcens if part in c]
        sr, sb = spread(wr), spread(wb)
        row = {'day': day, 'part': part, 'days_in_window': n_window,
               'rows_median7': sr[0], 'rows_min7': sr[1], 'rows_max7': sr[2],
               'bytes_median7': sb[0], 'bytes_min7': sb[1], 'bytes_max7': sb[2]}
        if part in in_d:
            c = census[part]
            row.update(index_sha16=c['index_sha16'], rows=c['rows'], bytes=c['bytes'],
                       status=status_of(c['index_sha16'] == dict(marker)[part], c['no_file'], sr, sb, c['rows'], c['bytes']))
        else:
            row.update(index_sha16=None, rows=None, bytes=None, status='GONE_PART')
        rows.append(row)
    return rows


def write_result(out, day, rows):
    """OUT/PART_CENSUS_D.parquet with the ask's columns"""
    os.makedirs(out, exist_ok=True)
    cols = {name: [r[name] for r in rows] for name in OUT_SCHEMA.names}
    pq.write_table(pa.table(cols, schema=OUT_SCHEMA), os.path.join(out, 'PART_CENSUS_%s.parquet' % day))


def print_summary(day, rows):
    """status counts and each OFF_SPREAD part with its numbers, on stdout"""
    counts = {s: sum(1 for r in rows if r['status'] == s) for s in STATUSES}
    print('part_census %s: %s' % (day, ', '.join('%s %d' % (s, n) for s, n in counts.items())))
    for r in rows:
        if r['status'] == 'OFF_SPREAD':
            print('OFF_SPREAD %s rows %d (window %s to %s) bytes %d (window %s to %s)'
                  % (r['part'], r['rows'], r['rows_min7'], r['rows_max7'], r['bytes'], r['bytes_min7'], r['bytes_max7']))


def run(args):
    """the census and verdict of one day; Refusal before any output"""
    if args.window < 1:
        raise Refusal('window %d: must be 1 or more' % args.window)
    marker = read_marker(args.markers, args.day)
    if marker is None:
        raise Refusal('%s not built: no BUILT_%s.ok; parts are read only for a built day, by the names in its marker'
                      % (args.day, args.day))
    days = load_days_module(args.lab_code).Days(args.lab_days, 'check')
    census = census_of_day(days, args.lab_days, args.day, marker)
    wlist = window_days(args.markers, args.day, args.window)
    wcens = []
    for w in wlist:
        wm = read_marker(args.markers, w)
        if wm is not None:
            wcens.append(window_census(days, args, w, wm))
    rows = build_rows(args.day, marker, census, wcens, len(wlist))
    store_day_census(args, args.day, marker, census)
    write_result(args.out, args.day, rows)
    print_summary(args.day, rows)


def main(argv=None):
    """entry: exit 0 for a written result, 2 for a refusal"""
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        run(args)
    except Refusal as e:
        print(str(e), file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
