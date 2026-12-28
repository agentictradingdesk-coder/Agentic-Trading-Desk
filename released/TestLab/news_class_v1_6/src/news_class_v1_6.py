#!/usr/bin/env python3
"""news_class_v1_6 (V1.6 of Live/news_class): V1_5's class.csv writer with one clean step, so a text field holding '\\r' or '\\n'
never ends a row (ruling testlab/rulings/news_class_v1_6_2.md points 1-3).

clean_value / clean_row: each '\\r' and each '\\n' of a str value becomes one space ('\\r\\n' two spaces); a str without them and
every non-str value come back as the same object. write_table keeps V1_5's signature and bytes: csv.writer with the same delimiter,
lineterminator '\\n' and quoting, tmp, fsync, os.replace; a row without '\\r' or '\\n' is written byte-identical to V1_5.
main re-makes history days D..D through V1_5's own history run (modules loaded with importlib from --code, never copied), with
this write_table put into V1_5's nc_l4_store for this process only. Days run one after the other in this process (V1_5's chunks of
--workers, kept for the receipt), so V1_6's writer is the one that writes.
Exit 0 done; 2 a refused argument (a day on or after the R12 cut-off, --out inside --code or inside a sealed store, --workers
outside 1-4, a bad day), before any read, nothing written; 3 an input that cannot be read, stderr naming it.
"""
import argparse
import csv
import datetime as dt
import importlib
import io
import itertools
import json
import operator
import os
import sys
import time

CUTOFF = 20260601                 # R12: never read data from 1 June 2026 on (ruling news_class_v1_6_3 point 1)
MAX_WORKERS = 4                   # history_run_v1 l.71: at most 4 workers
BATCH = 16384                     # rows written to memory at a time before the one check for '\r' / extra '\n'
V15_MODULES = ('nc_l0_base', 'nc_l1_settings', 'nc_l2_inputs', 'nc_l3_classify', 'nc_l4_store', 'adapters_v1', 'history_run_v1')
_SPACE = str.maketrans('\r\n', '  ')


def clean_value(v):
    """one field value -> the same value with each '\\r' and '\\n' one space when it is a str holding them; else the same object"""
    if isinstance(v, str) and ('\r' in v or '\n' in v):
        return v.translate(_SPACE)
    return v


def clean_row(values):
    """a list of field values -> a new list, each value through clean_value"""
    return [clean_value(v) for v in values]


def _getter(cols):
    """a function row -> the row's values in cols order (operator.itemgetter, C speed; a tuple for any number of columns)"""
    return operator.itemgetter(*cols) if len(cols) >= 2 else (lambda r: tuple(r[c] for c in cols))


def _write_rows(f, cols, rows, delimiter):
    """the data rows into the open file f: each batch written to memory as V1_5 writes it; a batch holding a '\\r', or more '\\n'
    than rows, is written again from cleaned rows (so a clean row keeps V1_5's bytes)"""
    it = map(_getter(cols), rows)
    while True:
        vals = list(itertools.islice(it, BATCH))
        if not vals:
            break
        f.write(_batch_text(vals, delimiter))


def _rows_text(vals, delimiter):
    """rows of values -> their text as V1_5's csv.writer writes them (a fresh StringIO, written once, read once)"""
    buf = io.StringIO()
    csv.writer(buf, delimiter=delimiter, lineterminator='\n').writerows(vals)
    return buf.getvalue()


def _batch_text(vals, delimiter):
    """the text of one batch of rows: V1_5's bytes when no field holds '\\r' or '\\n', else the cleaned rows' bytes"""
    text = _rows_text(vals, delimiter)
    if '\r' in text or text.count('\n') != len(vals):
        text = _rows_text([clean_row(v) for v in vals], delimiter)
    return text


def write_table(path, cols, rows, delimiter=','):
    """a table written whole (V1_5 nc_l4_store.write_table with the clean step): the header, then one line per row; tmp, fsync,
    os.replace, so a failed write (a missing column raises KeyError) leaves the final path as it was"""
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    tmp = path + '.tmp'
    try:
        with open(tmp, 'w', encoding='utf-8', newline='') as f:
            csv.writer(f, delimiter=delimiter, lineterminator='\n').writerow(cols)
            _write_rows(f, cols, rows, delimiter)
            f.flush()
            os.fsync(f.fileno())
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
    os.replace(tmp, path)
    return path


def parse_args(argv):
    """the command line (answers.toml command) -> argparse namespace; an unknown or missing argument exits 2 (argparse)"""
    ap = argparse.ArgumentParser(prog='news_class_v1_6')
    for k in ('--code', '--first', '--last', '--out', '--packs', '--for-root', '--rosters'):
        ap.add_argument(k, required=True)
    ap.add_argument('--calendar', required=True)
    ap.add_argument('--workers', type=int, required=True)
    return ap.parse_args(argv)


def _day(text):
    """YYYYMMDD text -> int day, or None when it is not a calendar day"""
    try:
        return int(dt.datetime.strptime(text, '%Y%m%d').strftime('%Y%m%d'))
    except ValueError:
        return None


def _inside(path, folder):
    """True when path is folder or lies under it (real paths)"""
    p, d = os.path.realpath(path), os.path.realpath(folder)
    return os.path.commonpath([p, d]) == d


def _in_sealed_store(out):
    """True when --out lies inside a sealed store: a part of its path is a 'sealed' folder, or a folder above it holds a
    'sealed' folder of day= folders (ruling news_class_v1_6_2 point 8)"""
    real = os.path.realpath(out)
    if 'sealed' in real.split(os.sep):
        return True
    up = os.path.dirname(real)
    while up and up != os.path.dirname(up):
        s = os.path.join(up, 'sealed')
        if os.path.isdir(s) and any(n.startswith('day=') for n in os.listdir(s)):
            return True
        up = os.path.dirname(up)
    return False


def refuse_args(o):
    """the reason an argument is refused (exit 2, before any read), or None"""
    first, last = _day(o.first), _day(o.last)
    if first is None or last is None:
        return 'a day is not YYYYMMDD: --first %s --last %s' % (o.first, o.last)
    if first > last:
        return '--first %d is after --last %d' % (first, last)
    if last >= CUTOFF:
        return 'day %d is on or after %d: refused (R12, never read data from 1 June 2026 on)' % (last, CUTOFF)
    if not 1 <= o.workers <= MAX_WORKERS:
        return '--workers %d: 1 to %d only' % (o.workers, MAX_WORKERS)
    if _inside(o.out, o.code):
        return '--out %s is inside the --code folder %s' % (o.out, o.code)
    if _in_sealed_store(o.out):
        return '--out %s is inside a sealed store (the store is re-made by TESTLAB, never by this tool)' % o.out
    return None


def missing_input(o):
    """the first input folder or V1_5 module file that does not exist, or None"""
    for p in (o.code, o.packs, o.for_root, o.rosters):
        if not os.path.isdir(p):
            return p
    for m in V15_MODULES:
        p = os.path.join(o.code, m + '.py')
        if not os.path.isfile(p):
            return p
    return None


def load_v1_5(code):
    """V1_5's modules from the --code folder (importlib, never copied), with V1_6's write_table put into its nc_l4_store for this
    process -> the history_run_v1 module"""
    if code not in sys.path:
        sys.path.insert(0, code)
    store = importlib.import_module('nc_l4_store')
    vars(store)['write_table'] = write_table
    return importlib.import_module('history_run_v1')


def run_days(hr, o):
    """V1_5's history run (history_run_v1.main's chunks and receipt) in this process -> the receipt's path"""
    a = dict(out=o.out, packs=o.packs, for_root=o.for_root, rosters=o.rosters, calendar=o.calendar)
    ds = hr.days(o.first, o.last)
    n = max(1, min(o.workers, len(ds)))
    size = -(-len(ds) // n)
    chunks = [(ds[i:i + size], a) for i in range(0, len(ds), size)]
    t0 = time.time()
    res = [hr.chunk_job(c) for c in chunks]
    rows = [r for x in res for r in x[0]]
    rec = dict(tool='history_run_v1.py', tool_sha16=hr.code_sha16(),
               first=o.first, last=o.last, class_name=res[0][2], rules_sha=res[0][3], coins_sha=res[0][4], calendar=o.calendar,
               calendar_sources=res[0][1], workers=len(chunks), days=len(rows), made=sum(1 for r in rows if r[1] == 'MADE'),
               stopped=sum(1 for r in rows if r[1] == 'STOPPED_QUIET_WINDOW'), rows=sum(r[2] for r in rows),
               seconds=round(time.time() - t0, 1), first_roster_used_before=min(hr.rosters(o.rosters)), per_day=rows)
    p = os.path.join(o.out, 'receipts', 'HISTORY_RUN_%s_%s_%s.json' % (o.first, o.last, res[0][2]))
    hr.write_whole(p, json.dumps(rec, indent=1))
    return p


def main(argv=None):
    """the one command -> exit code 0 / 2 / 3"""
    o = parse_args(argv)
    why = refuse_args(o)
    if why:
        print('REFUSED: ' + why, file=sys.stderr)
        return 2
    gone = missing_input(o)
    if gone:
        print('CANNOT READ: %s does not exist' % gone, file=sys.stderr)
        return 3
    try:
        p = run_days(load_v1_5(o.code), o)
    except OSError as e:
        print('CANNOT READ: %s (%s)' % (e.filename, e), file=sys.stderr)
        return 3
    print('END receipt %s' % p)
    return 0


if __name__ == '__main__':
    sys.exit(main())
