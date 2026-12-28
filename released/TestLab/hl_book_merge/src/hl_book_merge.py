"""hl_book_merge: fill named days of the stored Hyperliquid book minute files from the LAYERS day files.

Inputs (all required arguments, no default): the stored HLBOOK_<COIN>.parquet files and their pin json, the day files
HLBOOK_<COIN>_<D>.parquet, the HYPE minute pilot files HLMIN_<COIN>_<D>.tsv and their pin tsv, the coins, the days, a new
out folder. Output in out: new HLBOOK files, PINS.json, HLMIN/<COIN>/ files, HLMIN/HLMIN_INPUTS.tsv, and
MERGE_RECEIPT.parquet written last. Refuses (exit 2, nothing written) on: out exists, a pin differs, a day file missing,
other columns or types, or t not the 1440 minute ends of its day.
Minute rule, per whole row: the stored row when it knows the minute; else the day file row when it knows; else stored.
"""
import argparse
import calendar
import hashlib
import json
import math
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

DAY = 86400
MAX_AGE = 60.0
AGE = 'book_age_s'
SPREAD = 'spread_bp'
OTHER = 'ALL_OTHER'
RECEIPT_SCHEMA = pa.schema([('coin', pa.string()), ('file', pa.string()), ('day', pa.string()), ('rows', pa.int64()),
                            ('known_before', pa.int64()), ('known_day_file', pa.int64()), ('known_after', pa.int64()),
                            ('rows_from_day_file', pa.int64()), ('rows_equal_stored', pa.int64()),
                            ('verdict', pa.string())])


class Refusal(Exception):
    """A cause to stop before anything is written."""


# ---------------------------------------------------------------- L1 arguments
def parse_args():
    """The nine named arguments, all required; returns the namespace with coin and day lists split."""
    ap = argparse.ArgumentParser(description='Fill named days of the stored HLBOOK files from the day files.')
    for name in ('--stored-dir', '--stored-pins', '--days-dir', '--coins', '--hlmin-dir', '--hlmin-pins', '--hlmin-coins',
                 '--days', '--out'):
        ap.add_argument(name, required=True)
    a = ap.parse_args()
    a.coins = [c for c in a.coins.split(',') if c]
    a.hlmin_coins = [c for c in a.hlmin_coins.split(',') if c]
    a.days = sorted({d for d in a.days.split(',') if d})
    return a


# ---------------------------------------------------------------- L2 readers
def sha256_bytes(b):
    """Hex sha256 of bytes."""
    return hashlib.sha256(b).hexdigest()


def day_start(day):
    """Unix s of day YYYYMMDD 00:00Z."""
    return calendar.timegm((int(day[:4]), int(day[4:6]), int(day[6:8]), 0, 0, 0))


def day_ends(day):
    """The 1440 minute ends of day: (d0, d0 + 86400]."""
    d0 = day_start(day)
    return list(range(d0 + 60, d0 + DAY + 1, 60))


def read_hlmin_pins(path, coin):
    """{file: sha16} of the pin rows of coin in the pin tsv."""
    pre = 'HLMIN_%s_' % coin
    out = {}
    for ln in Path(path).read_text().split('\n'):
        f = ln.split('\t')
        if len(f) >= 2 and f[0].startswith(pre):
            out[f[0]] = f[1].strip()
    return out


def book_path(folder, coin):
    """Path of HLBOOK_<coin>.parquet."""
    return Path(folder) / ('HLBOOK_%s.parquet' % coin)


def day_path(folder, coin, day):
    """Path of HLBOOK_<coin>_<day>.parquet."""
    return Path(folder) / ('HLBOOK_%s_%s.parquet' % (coin, day))


# ---------------------------------------------------------------- L3 checks before writing
def check_stored(a):
    """Pin check of every stored file; returns {coin: stored schema}."""
    pins = json.loads(Path(a.stored_pins).read_text()).get('files', {})
    schemas = {}
    for c in a.coins:
        p = book_path(a.stored_dir, c)
        e = pins.get(p.name)
        if e is None:
            raise Refusal('stored file %s has no entry in %s' % (p.name, a.stored_pins))
        if not p.is_file():
            raise Refusal('stored file %s is missing' % p)
        b = p.read_bytes()
        if sha256_bytes(b) != e.get('sha256') or len(b) != e.get('bytes'):
            raise Refusal('stored file %s differs from its pin' % p)
        schemas[c] = pq.ParquetFile(p).schema_arrow.remove_metadata()
    return schemas


def check_day_files(a, coin, schema):
    """Read and check the day files of coin; returns {day: table}."""
    out = {}
    for d in a.days:
        p = day_path(a.days_dir, coin, d)
        if not p.is_file():
            raise Refusal('day file %s is missing' % p)
        tb = pq.ParquetFile(p).read()
        if not tb.schema.remove_metadata().equals(schema):
            raise Refusal('day file %s has other columns or types than the stored file' % p)
        if tb.column('t').to_pylist() != day_ends(d):
            raise Refusal('day file %s: t is not the 1440 minute ends of %s in steps of 60 s' % (p, d))
        out[d] = tb.combine_chunks()
    return out


def check_hlmin(a, coin, book_cols):
    """Pin and header check of every pinned minute pilot file of coin; returns {file: bytes}."""
    pins = read_hlmin_pins(a.hlmin_pins, coin)
    if not pins:
        raise Refusal('no pin row for coin %s in %s' % (coin, a.hlmin_pins))
    out = {}
    for name in sorted(pins):
        p = Path(a.hlmin_dir) / coin / name
        if not p.is_file():
            raise Refusal('minute pilot file %s is missing' % p)
        b = p.read_bytes()
        if sha256_bytes(b)[:16] != pins[name]:
            raise Refusal('minute pilot file %s differs from its pin' % p)
        head = b.split(b'\n', 2)[1].decode().split('\t') if b.count(b'\n') >= 2 else []
        if not set(book_cols) <= set(head):
            raise Refusal('minute pilot file %s: its header lacks a book column' % p)
        out[name] = b
    return out


def refuse_inputs(a):
    """Every check before writing; returns (day tables {(coin, day): table}, hlmin bytes {coin: {file: bytes}})."""
    if Path(a.out).exists():
        raise Refusal('out folder %s already exists' % a.out)
    schemas = check_stored(a)
    ref = next(iter(schemas.values()))
    days = {}
    for c in a.coins:
        for d, tb in check_day_files(a, c, schemas[c]).items():
            days[(c, d)] = tb
    hl = {}
    for c in a.hlmin_coins:
        for d, tb in check_day_files(a, c, ref).items():
            days[(c, d)] = tb
        hl[c] = check_hlmin(a, c, [n for n in ref.names if n != 't'])
    return days, hl


# ---------------------------------------------------------------- L4 rule and counts
def fn(name, *args):
    """pyarrow.compute by name."""
    return pc.call_function(name, list(args))


def known_mask(tb):
    """Known minute per row: spread_bp finite and book_age_s finite in 0 to 60 s; never null."""
    age, spr = tb.column(AGE), tb.column(SPREAD)
    m = fn('and', fn('and', fn('is_finite', spr), fn('is_finite', age)),
           fn('and', fn('greater_equal', age, pa.scalar(0.0)), fn('less_equal', age, pa.scalar(MAX_AGE))))
    return fn('coalesce', m, pa.scalar(False))


def count(mask):
    """Number of true values."""
    return int(fn('sum', mask.cast(pa.int64())).as_py() or 0)


def rows_equal(x, y):
    """Per row: every value equal, NaN equal to NaN, null equal to null."""
    acc = None
    for name in x.column_names:
        u, v = x.column(name), y.column(name)
        e = fn('coalesce', fn('equal', u, v), pa.scalar(False))
        if pa.types.is_floating(u.type):
            e = fn('or', e, fn('coalesce', fn('and', fn('is_nan', u), fn('is_nan', v)), pa.scalar(False)))
        e = fn('or', e, fn('and', fn('is_null', u), fn('is_null', v)))
        acc = e if acc is None else fn('and', acc, e)
    return acc


def verdict_for(rows, want_rows, mixed, lost, outside_changed):
    """The first rule broken of ROWS, OUTSIDE_CHANGED, MIXED_ROW, KNOWN_LOST, or OK."""
    for word, broken in (('ROWS', rows != want_rows), ('OUTSIDE_CHANGED', outside_changed), ('MIXED_ROW', mixed),
                         ('KNOWN_LOST', lost)):
        if broken:
            return word
    return 'OK'


def receipt_row(coin, file, day, n):
    """A receipt row dict from counts n (rows, kb, kd, ka, fd, es)."""
    rows, kb, kd, ka, fd, es = n
    if day == OTHER:
        v = verdict_for(rows, rows, False, ka < kb, es != rows)
    else:
        v = verdict_for(rows, 1440, rows - es - fd > 0, ka < kb, False)
    return {'coin': coin, 'file': file, 'day': day, 'rows': rows, 'known_before': kb, 'known_day_file': kd,
            'known_after': ka, 'rows_from_day_file': fd, 'rows_equal_stored': es, 'verdict': v}


def merge_block(s, d):
    """The minute rule on aligned stored and day blocks; returns the new block."""
    take = fn('and', fn('invert', known_mask(s)), known_mask(d))
    cols = [fn('if_else', take, d.column(n), s.column(n)) for n in s.column_names]
    return pa.Table.from_arrays(cols, schema=s.schema)


def merge_book(stored, dayfiles, days):
    """New table and receipt counts {day or ALL_OTHER: counts} of one coin."""
    n = stored.num_rows
    first = stored.column('t')[0].as_py()
    pieces, counts, pos = [], {}, 0
    for day in days:
        d = dayfiles[day]
        r0 = (day_ends(day)[0] - first) // 60
        lo, hi = max(r0, 0), min(r0 + 1440, n)
        lo, hi = max(lo, pos), max(hi, max(lo, pos))
        s_blk = stored.slice(lo, hi - lo)
        d_blk = d.slice(lo - r0, hi - lo)
        new = merge_block(s_blk, d_blk)
        es, ed = rows_equal(new, s_blk), rows_equal(new, d_blk)
        counts[day] = (hi - lo, count(known_mask(s_blk)), count(known_mask(d)), count(known_mask(new)),
                       count(fn('and', ed, fn('invert', es))), count(es))
        pieces += [stored.slice(pos, lo - pos), new]
        pos = hi
    pieces.append(stored.slice(pos, n - pos))
    table = pa.concat_tables(pieces).combine_chunks()
    inside = pa.array([i % 2 == 1 for i, p in enumerate(pieces) for _ in range(p.num_rows)], pa.bool_())
    out_new = table.filter(fn('invert', inside))
    out_old = stored.filter(fn('invert', inside))
    kb = count(known_mask(out_old))
    counts[OTHER] = (out_old.num_rows, kb, 0, count(known_mask(out_new)), 0, count(rows_equal(out_new, out_old)))
    return table, counts


# ---------------------------------------------------------------- L4 HYPE lines
def fmt(v):
    """A day-file value as the minute pilot files write it: %.6g, empty text when missing."""
    return '' if v is None or (isinstance(v, float) and math.isnan(v)) else '%.6g' % v


def text_known(fields, i_age, i_spr):
    """Known for a line's text fields."""
    try:
        age = float(fields[i_age]) if fields[i_age] != '' else math.nan
        spr = float(fields[i_spr]) if fields[i_spr] != '' else math.nan
    except ValueError:
        return False
    return math.isfinite(age) and math.isfinite(spr) and 0.0 <= age <= MAX_AGE


class DayLookup:
    """t to (day, minute offset) for the given days, and the day file values as text and known flags."""

    def __init__(self, days, dayfiles, book_cols):
        self.at = {}
        self.text = {}
        self.known = {}
        for day in days:
            for k, t in enumerate(day_ends(day)):
                self.at[t] = (day, k)
            tb = dayfiles[day]
            vals = [tb.column(c).to_pylist() for c in book_cols]
            self.text[day] = [[fmt(col[k]) for col in vals] for k in range(tb.num_rows)]
            self.known[day] = known_mask(tb).to_pylist()


def line_t(as_of, starts):
    """Unix s of 'YYYY-MM-DDTHH:MMZ', with the day starts cached in starts."""
    key = as_of[:10]
    if key not in starts:
        starts[key] = day_start(key.replace('-', ''))
    return starts[key] + int(as_of[11:13]) * 3600 + int(as_of[14:16]) * 60


def merge_hlmin_file(b, look, book_cols, tally, starts):
    """New bytes of one minute pilot file; adds per-day counts to tally {day: [rows, kb, ka, fd, es]}."""
    lines = b.decode().split('\n')
    head = lines[1].split('\t')
    idx = [head.index(c) for c in book_cols]
    i_age, i_spr = idx[book_cols.index(AGE)], idx[book_cols.index(SPREAD)]
    changed = False
    for n in range(2, len(lines)):
        if not lines[n]:
            continue
        f = lines[n].split('\t')
        hit = look.at.get(line_t(f[0], starts))
        day = OTHER if hit is None else hit[0]
        kb = text_known(f, i_age, i_spr)
        took = False
        if hit is not None and not kb and look.known[hit[0]][hit[1]]:
            for j, v in zip(idx, look.text[hit[0]][hit[1]], strict=True):
                f[j] = v
            lines[n] = '\t'.join(f)
            took = changed = True
        c = tally.setdefault(day, [0, 0, 0, 0, 0])
        ka = text_known(f, i_age, i_spr) if took else kb
        for i, x in enumerate((1, kb, ka, took, not took)):
            c[i] += int(x)
    return '\n'.join(lines).encode() if changed else b


def merge_hlmin(coin, files, dayfiles, days, book_cols):
    """New bytes {file: bytes} and receipt counts {day or ALL_OTHER: counts} of one minute pilot coin."""
    look = DayLookup(days, dayfiles, book_cols)
    tally, starts, new = {}, {}, {}
    for name, b in files.items():
        new[name] = merge_hlmin_file(b, look, book_cols, tally, starts)
    counts = {}
    for day in list(days) + [OTHER]:
        rows, kb, ka, fd, es = tally.get(day, [0, 0, 0, 0, 0])
        kd = 0 if day == OTHER else sum(look.known[day])
        counts[day] = (rows, kb, kd, ka, fd, es)
    return new, counts


# ---------------------------------------------------------------- L6 writers
def write_book(out, coin, table):
    """Write HLBOOK_<coin>.parquet; returns its pin entry."""
    p = book_path(out, coin)
    pq.write_table(table, p)
    b = p.read_bytes()
    t = table.column('t')
    return {'sha256': sha256_bytes(b), 'bytes': len(b), 'rows': table.num_rows, 'first_t': t[0].as_py(),
            'last_t': t[-1].as_py()}


def write_pins_json(out, pins):
    """PINS.json in the form of the stored pin file."""
    doc = {'note': 'PINS.json of hl_book_merge: sha256, bytes, rows, first_t, last_t of the HLBOOK files in this folder',
           'files': pins}
    (Path(out) / 'PINS.json').write_text(json.dumps(doc, indent=1, sort_keys=True) + '\n')


def write_hlmin(out, coin, files):
    """Write HLMIN/<coin>/ files; returns rows 'file<TAB>sha16'."""
    d = Path(out) / 'HLMIN' / coin
    d.mkdir(parents=True)
    rows = []
    for name in sorted(files):
        (d / name).write_bytes(files[name])
        rows.append('%s\t%s' % (name, sha256_bytes(files[name])[:16]))
    return rows


def write_receipt(out, rows):
    """MERGE_RECEIPT.parquet, sorted by coin, file, day with ALL_OTHER last."""
    rows = sorted(rows, key=lambda r: (r['coin'], r['file'], r['day'] == OTHER, r['day']))
    pq.write_table(pa.Table.from_pylist(rows, schema=RECEIPT_SCHEMA), Path(out) / 'MERGE_RECEIPT.parquet')
    return len(rows)


# ---------------------------------------------------------------- L7 entry
def run(a):
    """Check, merge, write; returns the receipt row count."""
    dayfiles, hl = refuse_inputs(a)
    out = Path(a.out)
    out.mkdir(parents=True)
    pins, receipt = {}, []
    book_cols = []
    for c in a.coins:
        stored = pq.ParquetFile(book_path(a.stored_dir, c)).read()
        book_cols = [n for n in stored.column_names if n != 't']
        table, counts = merge_book(stored, {d: dayfiles[(c, d)] for d in a.days}, a.days)
        pins[book_path(out, c).name] = write_book(out, c, table)
        receipt += [receipt_row(c, book_path(out, c).name, day, n) for day, n in counts.items()]
    write_pins_json(out, pins)
    inputs = []
    for c in a.hlmin_coins:
        cols = [n for n in dayfiles[(c, a.days[0])].column_names if n != 't'] if a.days else book_cols
        new, counts = merge_hlmin(c, hl[c], {d: dayfiles[(c, d)] for d in a.days}, a.days, cols)
        inputs += write_hlmin(out, c, new)
        receipt += [receipt_row(c, 'HLMIN_%s' % c, day, n) for day, n in counts.items()]
    hd = out / 'HLMIN'
    hd.mkdir(exist_ok=True)
    (hd / 'HLMIN_INPUTS.tsv').write_text('file\tsha16\n' + ''.join(r + '\n' for r in sorted(inputs)))
    return write_receipt(out, receipt)


def main():
    """Entry: exit 0 done, 2 refused before writing."""
    a = parse_args()
    try:
        n = run(a)
    except Refusal as e:
        print('REFUSED: %s' % e, file=sys.stderr)
        return 2
    print('done: %s, MERGE_RECEIPT.parquet %d rows' % (a.out, n))
    return 0


if __name__ == '__main__':
    sys.exit(main())
