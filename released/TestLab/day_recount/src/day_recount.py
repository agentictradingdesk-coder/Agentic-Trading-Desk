"""day_recount: for a built day D, recount a fixed sample of the PRICE part's 3 s bins from the recorder's raw trades.

The build side is read as stored through lab3 read_bins (Days purpose 'check'), loaded from --lab3-code. The raw side is
made here, by this file's own lines, from the recorder's trade parquet (Mac sealed day, else the archive's day tar, else
its hour tar, a member read by its name alone). One parquet out: --out/RECOUNT_D.parquet (ARCHITECTURE.md, decisions.toml).
"""
import argparse
import importlib
import json
import sys
import tarfile
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pcsv
import pyarrow.parquet as pq

PART = 'PRICE'
FIELDS = ('n', 'px', 'hi', 'lo', 'tl', 'buy_usd', 'sell_usd')
BUILD_KEY = {'n': 'n', 'px': 'px', 'hi': 'hi', 'lo': 'lo', 'tl': 'tl', 'buy_usd': 'buy', 'sell_usd': 'sell'}
NEAR = ('buy_usd', 'sell_usd')
REL_TOL = 1e-9
RAW_COLUMNS = ['symbol', 't', 'p_m', 'p_e', 'q_m', 'q_e', 'T', 'm', 'X']
MARKET = 'MARKET'
BIN_MS = 3000
HOUR_MS = 3_600_000
DAY_MS = 86_400_000
POW10 = pa.array([float(10 ** k) for k in range(23)], pa.float64())
OUT_SCHEMA = pa.schema([
    ('day', pa.string()), ('item', pa.string()), ('build_value', pa.float64()), ('recount_value', pa.float64()),
    ('diff', pa.float64()), ('status', pa.string()), ('raw_source', pa.string()), ('bins_equal', pa.int64()),
    ('first_diff_te', pa.int64()), ('first_build', pa.float64()), ('first_recount', pa.float64()),
    ('reason', pa.string())])

EXIT_OK, EXIT_BAD, EXIT_REFUSED = 0, 2, 3


class BadInput(ValueError):
    """a bad argument or sample: exit 2, nothing written"""


class Refusal(PermissionError):
    """a day the tool must not recount: exit 3, nothing written"""


# ---------------------------------------------------------------- L3: days and clock (no reads)

def days_from_civil(y, m, d):
    """days since 1970-01-01 of a proleptic Gregorian date (H. Hinnant's algorithm)"""
    y -= m <= 2
    era = (y if y >= 0 else y - 399) // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def civil_from_days(z):
    z += 719468
    era = (z if z >= 0 else z - 146096) // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + (3 if mp < 10 else -9)
    return yoe + era * 400 + (m <= 2), m, d


def day_number(day):
    """'YYYYMMDD' -> days since 1970, or BadInput"""
    if len(day) != 8 or not day.isdigit():
        raise BadInput('--day %r: not YYYYMMDD' % day)
    y, m, d = int(day[:4]), int(day[4:6]), int(day[6:])
    z = days_from_civil(y, m, d)
    if civil_from_days(z) != (y, m, d):
        raise BadInput('--day %r: not a calendar day' % day)
    return z


def day_text(z):
    y, m, d = civil_from_days(z)
    return '%04d%02d%02d' % (y, m, d)


def dashed(day):
    return '%s-%s-%s' % (day[:4], day[4:6], day[6:])


def hour_files(day, hour):
    """the raw hour files of sampled hour HH: (D, HH) and the next one (HH+1, or D+1 hour 00); files are by receipt"""
    z = day_number(day)
    nxt = (day, hour + 1) if hour < 23 else (day_text(z + 1), 0)
    return [(day, hour), nxt]


def hour_window_ms(day, hour):
    """trades with T in [lo, hi) make the bins ending in (HH:00, HH+1:00] (the guard day edge)"""
    lo = day_number(day) * DAY_MS + hour * HOUR_MS
    return lo, lo + HOUR_MS


def pow10_scaled(mant, expo):
    """mant x 10^expo as the correctly rounded float64 (a division by an exact power of ten when expo < 0)"""
    f = pc.call_function('cast', [mant], pc.CastOptions(pa.float64()))
    scale = pc.call_function('take', [POW10, pc.call_function('abs', [expo])])
    neg = pc.call_function('less', [expo, pa.scalar(0, expo.type)])
    return pc.call_function('if_else', [neg, pc.call_function('divide', [f, scale]),
                                        pc.call_function('multiply', [f, scale])])


def raw_bins(trades):
    """MARKET trades (columns of RAW_COLUMNS, T in the window) -> {te_us: {n, px, hi, lo, tl, buy, sell}}"""
    if trades.num_rows == 0:
        return {}
    t = trades.sort_by([('T', 'ascending'), ('t', 'ascending')])
    tcol = t.column('T')
    te = pc.call_function('multiply', [pc.call_function('add', [pc.call_function('divide', [tcol, BIN_MS]), 1]),
                                       BIN_MS * 1000])
    price = pow10_scaled(t.column('p_m'), t.column('p_e'))
    qty = pow10_scaled(t.column('q_m'), t.column('q_e'))
    notional = pc.call_function('multiply', [price, qty])
    zero = pa.scalar(0.0, pa.float64())
    maker = t.column('m')
    sell = pc.call_function('if_else', [maker, notional, zero])
    buy = pc.call_function('if_else', [maker, zero, notional])
    work = pa.table({'te': te, 'p': price, 'T': tcol, 'buy': buy, 'sell': sell})
    g = work.group_by('te', use_threads=False).aggregate(
        [('p', 'count'), ('p', 'last'), ('p', 'max'), ('p', 'min'), ('T', 'max'), ('buy', 'sum'), ('sell', 'sum')])
    out = {}
    for r in g.to_pylist():
        out[int(r['te'])] = {'n': int(r['p_count']), 'px': float(r['p_last']), 'hi': float(r['p_max']),
                             'lo': float(r['p_min']), 'tl': int(r['T_max']) * 1000, 'buy': float(r['buy_sum']),
                             'sell': float(r['sell_sum'])}
    return out


def same(field, a, b):
    if field in NEAR:
        return abs(a - b) <= REL_TOL * max(abs(a), abs(b))
    return a == b


def compare_field(field, build, raw, other_x):
    """bin by bin on te -> (bins_equal, first_te, first_build, first_recount, reason)"""
    key = BUILD_KEY[field]
    equal, first = 0, None
    for te in sorted(set(build) | set(raw)):
        a, b = build.get(te), raw.get(te)
        if a is not None and b is not None and same(field, a[key], b[key]):
            equal += 1
            continue
        if first is None:
            first = (te, None if a is None else float(a[key]), None if b is None else float(b[key]))
    if first is None:
        return equal, None, None, None, ''
    te, fb, fr = first
    why = []
    if fb is None:
        why.append('bin on the raw side only')
    if fr is None:
        why.append('bin on the build side only')
    if te in other_x:
        why.append('non-MARKET trades in the raw bin (X: %s)' % ', '.join(sorted(other_x[te])))
    return equal, te, fb, fr, '; '.join(why)


# ---------------------------------------------------------------- L2: readers

def read_sample(path):
    """the sample parquet -> sorted unique [(coin, hour)], or BadInput"""
    p = Path(path)
    if not p.is_file():
        raise BadInput('--sample %s: no such file' % p)
    try:
        pf = pq.ParquetFile(p)
    except (OSError, pa.ArrowException) as exc:
        raise BadInput('--sample %s: not a parquet file (%s)' % (p, exc)) from exc
    names = pf.schema_arrow.names
    if 'coin' not in names or 'hour' not in names:
        raise BadInput('--sample %s: needs columns coin and hour, has %s' % (p, names))
    t = pf.read(columns=['coin', 'hour'])
    pairs = set()
    for coin, hour in zip(t.column('coin').to_pylist(), t.column('hour').to_pylist(), strict=True):
        if not isinstance(coin, str) or not coin or not coin.isalnum():
            raise BadInput('--sample %s: coin %r is not a coin name' % (p, coin))
        if isinstance(hour, bool) or not isinstance(hour, int) or not 0 <= hour <= 23:
            raise BadInput('--sample %s: hour %r is not 0..23' % (p, hour))
        pairs.add((coin, hour))
    if not pairs:
        raise BadInput('--sample %s: no rows' % p)
    return sorted(pairs)


def read_built(built_root, day):
    """BUILT_D.ok -> (its path, the PRICE line's sha16 or ''), or Refusal when it is not there"""
    p = Path(built_root) / ('BUILT_%s.ok' % day)
    if not p.is_file():
        raise Refusal('%s not built: no BUILT_%s.ok; nothing recounted' % (day, day))
    sha = ''
    with p.open() as fh:
        for line in fh:
            parts = line.rstrip('\n').split('\t')
            if len(parts) >= 2 and parts[0] == PART:
                sha = parts[1].strip()
    return p, sha


def read_union_roots(union_root, day):
    """UNION_D_D.tsv -> {file name: root}, or None when the file is not there"""
    p = Path(union_root) / ('UNION_%s_%s.tsv' % (day, day))
    if not p.is_file():
        return None
    reader = pcsv.open_csv(p, parse_options=pcsv.ParseOptions(delimiter='\t'),
                           convert_options=pcsv.ConvertOptions(include_columns=['name', 'root'],
                                                               column_types={'name': pa.string(), 'root': pa.string()}))
    roots = {}
    for batch in reader:
        roots.update(zip(batch.column(0).to_pylist(), batch.column(1).to_pylist(), strict=True))
    return roots


def union_verdict(roots, union_root, symbol, day):
    """'' when the union names root feed for the symbol's trades file (symbol = coin + --quote), else the reason for
    NO_RAW"""
    if roots is None:
        return 'NO_RAW: no %s' % (Path(union_root) / ('UNION_%s_%s.tsv' % (day, day)))
    name = 'trades_%s_%s.csv.gz' % (symbol, dashed(day))
    root = roots.get(name)
    if root is None:
        return 'NO_RAW: UNION_%s_%s.tsv names no %s' % (day, day, name)
    if root != 'feed':
        return 'NO_RAW: UNION_%s_%s.tsv names root %s for %s, not feed (the recorder)' % (day, day, root, name)
    return ''


def member_name(day, hour):
    return 'sealed/day=%s/trade/hour=%02d.parquet' % (day, hour)


def tar_member_bytes(tar_path, name):
    """one member of a tar, found by its name and read alone into memory; None when the tar does not hold it"""
    with tarfile.open(tar_path, 'r:') as tf:
        while True:
            ti = tf.next()
            if ti is None:
                return None
            if ti.name in (name, './' + name) and ti.isfile():
                fh = tf.extractfile(ti)
                return None if fh is None else fh.read()


def find_raw_hour(feed_root, archive_root, day, hour):
    """(where it was read, parquet source) for raw hour file (day, hour): Mac day folder, day tar, hour tar; or None"""
    mac = Path(feed_root) / ('day=%s' % day) / 'trade' / ('hour=%02d.parquet' % hour)
    if mac.is_file():
        return str(mac), mac
    name = member_name(day, hour)
    for tar in (Path(archive_root) / ('feed_v2_sealed_day=%s.tar' % day),
                Path(archive_root) / ('feed_v2_sealed_hour=%s%02d.tar' % (day, hour))):
        if tar.is_file():
            data = tar_member_bytes(tar, name)
            if data is not None:
                return '%s:%s' % (tar, name), pa.BufferReader(data)
    return None


def read_raw_trades(source, symbols):
    """the raw columns of the sampled coins' rows, as int64 / bool / string"""
    pf = pq.ParquetFile(source)
    t = pf.read(columns=RAW_COLUMNS)
    sym = pc.call_function('cast', [t.column('symbol')], pc.CastOptions(pa.string()))
    keep = pc.call_function('is_in', [sym], pc.SetLookupOptions(value_set=pa.array(sorted(symbols), pa.string())))
    t = t.filter(keep)
    cols = {}
    for name in RAW_COLUMNS:
        col = t.column(name)
        if name in ('symbol', 'X'):
            want = pa.string()
        elif name == 'm':
            want = pa.bool_()
        else:
            want = pa.int64()
        cols[name] = col if col.type == want else pc.call_function('cast', [col], pc.CastOptions(want))
    return pa.table(cols)


def not_readable(day, exc):
    """ruling 13: a BUILT_D.ok whose PRICE part the Days check reader cannot open is a refusal (exit 3)"""
    return Refusal('%s not built: PRICE part not readable (%s); nothing recounted' % (day, exc))


def load_lab3(code_root, lab_days, day):
    """lab3's bins module, loaded from --lab3-code; never lab/prices.py. The day's seal is asked first, through
    lab3.days alone (Days(lab_days, 'check').index(D, PRICE) seals before any index read), so a refused day is
    refused before the rest of lab3 is loaded."""
    root = Path(code_root)
    if not (root / 'lab3' / 'bins.py').is_file():
        raise BadInput('--lab3-code %s: no lab3/bins.py' % root)
    saved = list(sys.path)
    sys.path.insert(0, str(root))
    try:
        dy = importlib.import_module('lab3.days')
        try:
            dy.Days(str(lab_days), 'check').index(day, PART)
        except dy.Refused as exc:
            raise Refusal('refused: held-back data') from exc
        except (dy.NotBuilt, dy.StaleInput, dy.BlockChanged) as exc:
            raise not_readable(day, exc) from exc
        bins = importlib.import_module('lab3.bins')
    finally:
        sys.path[:] = saved
    return bins


def read_build_bins(bins_mod, lab_days, day, coins):
    """{coin: {te_us: {te, tl, px, hi, lo, n, buy, sell}}} through read_bins(Days(lab_days, 'check')); Refusal when the
    reader refuses the day"""
    dy = bins_mod.DY
    try:
        days = dy.Days(str(lab_days), 'check')
        off, arr = bins_mod.read_bins(days, day, coins)
    except dy.Refused as exc:
        raise Refusal('refused: held-back data') from exc
    except (dy.NotBuilt, dy.StaleInput, dy.BlockChanged) as exc:
        raise not_readable(day, exc) from exc
    cols = {k: arr[k].tolist() for k in ('te', 'tl', 'px', 'hi', 'lo', 'n', 'buy', 'sell')}
    out = {}
    for i, coin in enumerate(coins):
        a, b = int(off[i]), int(off[i + 1])
        out[coin] = {cols['te'][j]: {k: cols[k][j] for k in cols} for j in range(a, b)}
    return out


# ---------------------------------------------------------------- the recount of one coin-hour

class RawStore:
    """each raw hour file read once for every sampled coin"""

    def __init__(self, feed_root, archive_root, symbols):
        self.feed_root, self.archive_root, self.symbols = feed_root, archive_root, symbols
        self.cache = {}

    def get(self, day, hour):
        key = (day, hour)
        if key not in self.cache:
            found = find_raw_hour(self.feed_root, self.archive_root, day, hour)
            self.cache[key] = None if found is None else (found[0], read_raw_trades(found[1], self.symbols))
        return self.cache[key]


def raw_hour(store, symbol, day, hour):
    """(raw bins, {te: other X kinds}, source text) of a sampled coin-hour, or (None, None, reason) when raw is missing"""
    got, where = [], []
    for d, h in hour_files(day, hour):
        r = store.get(d, h)
        if r is None:
            return None, None, 'NO_RAW: raw hour file %s not in the Mac day folder, the day tar or the hour tar' % (
                member_name(d, h))
        where.append(r[0])
        got.append(r[1])
    t = pa.concat_tables(got)
    lo, hi = hour_window_ms(day, hour)
    mask = pc.call_function('and', [
        pc.call_function('equal', [t.column('symbol'), pa.scalar(symbol)]),
        pc.call_function('and', [pc.call_function('greater_equal', [t.column('T'), pa.scalar(lo)]),
                                 pc.call_function('less', [t.column('T'), pa.scalar(hi)])])])
    t = t.filter(mask)
    is_market = pc.call_function('equal', [t.column('X'), pa.scalar(MARKET)])
    other = t.filter(pc.call_function('invert', [is_market]))
    other_x = {}
    for tt, x in zip(other.column('T').to_pylist(), other.column('X').to_pylist(), strict=True):
        other_x.setdefault((tt // BIN_MS + 1) * BIN_MS * 1000, set()).add(x)
    return raw_bins(t.filter(is_market)), other_x, '; '.join(where)


def coin_hour_rows(day, coin, hour, build_day, store, union_reason, quote):
    lo, hi = hour_window_ms(day, hour)
    lo_us, hi_us = lo * 1000, hi * 1000
    rows = []
    if union_reason:
        raw, other_x, source = None, None, union_reason
    else:
        raw, other_x, source = raw_hour(store, coin + quote, day, hour)
    build = {te: b for te, b in build_day.items() if lo_us < te <= hi_us}
    for field in FIELDS:
        item = '%s %02d %s' % (coin, hour, field)
        if raw is None or other_x is None:
            rows.append({'day': day, 'item': item, 'build_value': None, 'recount_value': None, 'diff': None,
                         'status': 'NO_RAW', 'raw_source': source, 'bins_equal': None, 'first_diff_te': None,
                         'first_build': None, 'first_recount': None, 'reason': ''})
            continue
        equal, te, fb, fr, why = compare_field(field, build, raw, other_x)
        rows.append({'day': day, 'item': item, 'build_value': float(len(build)), 'recount_value': float(len(raw)),
                     'diff': float(len(raw) - len(build)), 'status': 'EQUAL' if te is None else 'DIFFERENT',
                     'raw_source': source, 'bins_equal': equal, 'first_diff_te': te, 'first_build': fb,
                     'first_recount': fr, 'reason': why})
    return rows


# ---------------------------------------------------------------- L4: writers

def write_recount(path, rows, meta):
    """one parquet, file metadata = the receipt; never over an existing file"""
    table = pa.Table.from_pylist(rows, schema=OUT_SCHEMA)
    table = table.replace_schema_metadata({k: json.dumps(v) for k, v in meta.items()})
    try:
        with path.open('xb') as fh:
            pq.write_table(table, fh)
    except FileExistsError as exc:
        raise BadInput('%s exists: never overwritten' % path) from exc
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def summary_lines(rows):
    lines = []
    for r in rows:
        if r['status'] == 'DIFFERENT':
            lines.append('DIFFERENT %s: bins %d build, %d recount, %d equal; first at te %d: build %r, recount %r%s'
                         % (r['item'], r['build_value'], r['recount_value'], r['bins_equal'], r['first_diff_te'],
                            r['first_build'], r['first_recount'], ' (%s)' % r['reason'] if r['reason'] else ''))
        elif r['status'] == 'NO_RAW':
            lines.append('NO_RAW %s: %s' % (r['item'], r['raw_source']))
    n_equal = sum(1 for r in rows if r['status'] == 'EQUAL')
    lines.append('recount %d of %d equal' % (n_equal, len(rows)))
    return lines


# ---------------------------------------------------------------- L5: entry

def parse(argv):
    ap = argparse.ArgumentParser(description='recount a sample of a built day\'s PRICE bins from the raw trades')
    for name in ('--day', '--sample', '--built-root', '--lab-days', '--lab3-code', '--feed-root', '--archive-root',
                 '--union-root', '--out'):
        ap.add_argument(name, required=True)
    ap.add_argument('--quote', required=True, help="the quote of the recorder's symbols; symbol = coin + quote (R7)")
    return ap.parse_args(argv)


def run(a, started, t0):
    day = a.day
    day_number(day)
    quote = a.quote
    if not quote or not quote.isalnum():
        raise BadInput('--quote %r: not a quote name' % quote)
    out = Path(a.out) / ('RECOUNT_%s.parquet' % day)
    if out.exists():
        raise BadInput('%s exists: never overwritten' % out)
    if not Path(a.out).is_dir():
        raise BadInput('--out %s: not a folder' % a.out)
    sample_path = Path(a.sample)
    pairs = read_sample(sample_path)
    marker, price_sha = read_built(a.built_root, day)
    coins = sorted({c for c, _ in pairs})
    bins_mod = load_lab3(a.lab3_code, a.lab_days, day)
    build = read_build_bins(bins_mod, a.lab_days, day, coins)
    roots = read_union_roots(a.union_root, day)
    store = RawStore(a.feed_root, a.archive_root, {c + quote for c in coins})
    rows = []
    for coin, hour in pairs:
        rows += coin_hour_rows(day, coin, hour, build[coin], store,
                               union_verdict(roots, a.union_root, coin + quote, day), quote)
    with sample_path.open('rb') as fh:
        sample_sha = bins_mod.DY.sha16_bytes(fh.read())
    meta = {'day': day, 'sample_sha16': sample_sha, 'built_marker': str(marker), 'price_index_sha16': price_sha,
            'rows': len(rows), 'rows_equal': sum(1 for r in rows if r['status'] == 'EQUAL'),
            'rows_different': sum(1 for r in rows if r['status'] == 'DIFFERENT'),
            'rows_no_raw': sum(1 for r in rows if r['status'] == 'NO_RAW'), 'started_utc': started,
            'run_s': round(time.perf_counter() - t0, 3)}
    write_recount(out, rows, meta)
    for line in summary_lines(rows):
        print(line)


def main(argv=None):
    t0 = time.perf_counter()
    started = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    a = parse(sys.argv[1:] if argv is None else argv)
    try:
        run(a, started, t0)
    except BadInput as exc:
        print(str(exc), file=sys.stderr)
        return EXIT_BAD
    except Refusal as exc:
        print(str(exc), file=sys.stderr)
        return EXIT_REFUSED
    return EXIT_OK


if __name__ == '__main__':
    sys.exit(main())
