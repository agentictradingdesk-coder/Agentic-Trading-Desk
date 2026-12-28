"""Helpers for the hl_book_merge tests: planted worlds with the real schema, a runner, and a recount by other code.

The real schema (receipts/real_sample_schema.parquet, 23 Dec 2026): t int64 (minute end, unix s) and 22 double book columns.
A HYPE minute pilot file: a first line '# ...', a header line, then a line a minute end D 00:01 .. D+1 00:00; a missing value is
empty text (read in HLMIN_HYPE_20251117.tsv, 664 lines with empty book fields).
"""
import hashlib
import io
import json
import math
import sys
import time
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

COLS = ['book_age_s', 'bid_px', 'ask_px', 'mid', 'spread_bp', 'bid_usd_0.1', 'ask_usd_0.1', 'tilt_0.1', 'bid_usd_0.3',
        'ask_usd_0.3', 'tilt_0.3', 'bid_usd_0.5', 'ask_usd_0.5', 'tilt_0.5', 'bid_wall_dist_pct', 'bid_wall_usd', 'bid_wall_x',
        'ask_wall_dist_pct', 'ask_wall_usd', 'ask_wall_x', 'bid_reach_pct', 'ask_reach_pct']
SCHEMA = pa.schema([('t', pa.int64())] + [(c, pa.float64()) for c in COLS])
NONBOOK = ['price_last', 'price_first', 'vwap', 'move_pct', 'trades', 'volume_usd', 'taker_buy_usd', 'taker_sell_usd',
           'taker_net_usd', 'oi_change_usd', 'liq_long_usd', 'liq_short_usd', 'open_long_usd', 'open_short_usd',
           'close_long_usd', 'close_short_usd']
HEADER = '\t'.join(['as_of_utc'] + NONBOOK + COLS)
T0 = 1757462460            # first t of the stored files, 10 Sep 2025 00:01Z
NROWS = 380160             # rows of a stored file, to 1 Jun 2026 00:00Z
DAY = 86400
I_AGE = COLS.index('book_age_s')
I_SPREAD = COLS.index('spread_bp')


def _d0(day):
    """Unix s of day YYYYMMDD 00:00Z, by calendar arithmetic."""
    import calendar
    return calendar.timegm((int(day[:4]), int(day[4:6]), int(day[6:]), 0, 0, 0))


def day_ts(day):
    """The 1440 minute ends of day: (d0, d0 + 86400]."""
    d0 = _d0(day)
    return np.arange(d0 + 60, d0 + DAY + 1, 60, dtype=np.int64)


def known(age, spread):
    """A known minute: spread finite and age finite in 0 to 60 s."""
    return (age is not None and spread is not None and math.isfinite(age) and math.isfinite(spread) and 0.0 <= age <= 60.0)


def sha256_bytes(b):
    """Hex sha256."""
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- stored books
_BASE = {}


def base_stored():
    """The planted stored book: 380,160 rows, every row known, values that repeat each day (cheap to write)."""
    if 'v' not in _BASE:
        i = np.arange(NROWS, dtype=np.int64)
        k = (i % 1440).astype(np.float64)
        vals = np.empty((len(COLS), NROWS), dtype=np.float64)
        for j in range(len(COLS)):
            vals[j] = 1000.0 + j + k * 0.5
        vals[I_AGE] = 1.0 + (i % 7) * 0.1
        vals[I_SPREAD] = 0.5 + (i % 11) * 0.01
        _BASE['v'] = (T0 + 60 * i, vals)
    t, vals = _BASE['v']
    return t, vals.copy()


def index_of(t):
    """Row of minute end t in the stored files."""
    return (int(t) - T0) // 60


UNKNOWN_KINDS = {'nan_spread': (None, float('nan')), 'nan_age': (float('nan'), None), 'age61': (61.0, None),
                 'age_neg': (-0.5, None), 'age_inf': (float('inf'), None), 'inf_spread': (None, float('inf'))}


def set_state(vals, row, state):
    """Make a row known (state 'known', 'age60', 'age0') or unknown in one of the UNKNOWN_KINDS ways."""
    if state == 'age60':
        vals[I_AGE, row] = 60.0
    elif state == 'age0':
        vals[I_AGE, row] = 0.0
    elif state in UNKNOWN_KINDS:
        a, s = UNKNOWN_KINDS[state]
        if a is not None:
            vals[I_AGE, row] = a
        if s is not None:
            vals[I_SPREAD, row] = s


def table_of(t, vals):
    """A table with the real schema."""
    return pa.table([pa.array(t, pa.int64())] + [pa.array(vals[j], pa.float64()) for j in range(len(COLS))], schema=SCHEMA)


def day_vals(day, salt=0.0):
    """Planted day-file values: all known, every value different from the stored ones."""
    k = np.arange(1440, dtype=np.float64)
    vals = np.empty((len(COLS), 1440), dtype=np.float64)
    for j in range(len(COLS)):
        vals[j] = 5000.25 + j + k * 0.25 + salt
    vals[I_AGE] = 2.5 + (k % 5) * 0.25
    vals[I_SPREAD] = 0.75 + (k % 13) * 0.125
    return vals


def default_states(days):
    """Planted states per day: stored states and day-file states by minute offset 0..1439."""
    st = {}
    for n, d in enumerate(days):
        s = {}
        dd = {}
        kinds = list(UNKNOWN_KINDS)
        for k in range(1440):
            if n == 0:
                s[k] = 'known' if k % 3 == 0 else kinds[k % len(kinds)]
            else:
                s[k] = kinds[k % len(kinds)]
            if k % 10 == 7:
                dd[k] = kinds[(k // 10) % len(kinds)]
        if n == 0:
            s[1] = 'age60'
            s[2] = 'age0'
            s[1439] = 'nan_spread'      # the last minute (D+1 00:00) unknown in the stored file: the day edge
            dd[4] = 'age60'
            dd[5] = 'age0'
        st[d] = (s, dd)
    return st


def write_stored(folder, coin, t, vals):
    """Write HLBOOK_<coin>.parquet and return its pin entry."""
    p = Path(folder) / ('HLBOOK_%s.parquet' % coin)
    pq.write_table(table_of(t, vals), p)
    b = p.read_bytes()
    return {'sha256': sha256_bytes(b), 'bytes': len(b), 'rows': int(len(t)), 'first_t': int(t[0]), 'last_t': int(t[-1])}


def write_day_file(folder, coin, day, vals, t=None):
    """Write HLBOOK_<coin>_<day>.parquet."""
    tt = day_ts(day) if t is None else t
    pq.write_table(table_of(tt, vals), Path(folder) / ('HLBOOK_%s_%s.parquet' % (coin, day)))


# ---------------------------------------------------------------- HYPE minute pilot files
def fmt(v):
    """A book value as the old files write it: %.6g, empty when missing."""
    return '' if v is None or (isinstance(v, float) and math.isnan(v)) else '%.6g' % v


def hype_line(t, k, book):
    """One minute pilot line: as_of_utc, 16 non-book values, 22 book values."""
    ts = time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime(int(t)))
    nb = ['%.5g' % (37.0 + k * 0.001 + j) for j in range(len(NONBOOK))]
    return '\t'.join([ts] + nb + [fmt(v) for v in book])


def hype_file_text(day, state_of_k, books_none=False):
    """The text of HLMIN_HYPE_<day>.tsv: minute ends day 00:01 .. day+1 00:00; book values by state."""
    first = '# HLMIN pilot v0.1 HYPE %s: planted; %s' % (day, 'books none' if books_none else 'books planted')
    lines = [first, HEADER]
    for k, t in enumerate(day_ts(day)):
        st = state_of_k(k)
        if books_none or st == 'empty':
            book = [None] * len(COLS)
        else:
            book = [10.0 + j + k * 0.01 for j in range(len(COLS))]
            book[I_AGE] = 0.5 + (k % 4) * 0.125
            book[I_SPREAD] = 0.25 + (k % 9) * 0.03125
            if st == 'age61':
                book[I_AGE] = 61.0
        lines.append(hype_line(t, k, book))
    return '\n'.join(lines) + '\n'


HYPE_FILES = ('20251015', '20251016', '20251017', '20251018')


def write_hype(folder, pins_path, files=HYPE_FILES):
    """Write the planted two-day HYPE set and its pins; day 16 half known, day 17 'books none'."""
    hd = Path(folder) / 'HYPE'
    hd.mkdir(parents=True)
    rows = []
    for d in files:
        if d == '20251016':
            txt = hype_file_text(d, lambda k: 'known' if k % 2 == 0 else ('age61' if k % 4 == 1 else 'empty'))
        elif d == '20251017':
            txt = hype_file_text(d, lambda k: 'empty', books_none=True)
        else:
            txt = hype_file_text(d, lambda k: 'known' if k % 5 else 'empty')
        b = txt.encode()
        (hd / ('HLMIN_HYPE_%s.tsv' % d)).write_bytes(b)
        rows.append('HLMIN_HYPE_%s.tsv\t%s' % (d, sha256_bytes(b)[:16]))
    Path(pins_path).write_text('# planted pins\nfile\tsha16\n' + '\n'.join(rows) + '\n')


# ---------------------------------------------------------------- one planted world
def make_world(root, coins=('BTC',), days=('20251016', '20251017'), states=None, hype=True):
    """Build stored-dir, pins, days-dir, hlmin-dir and hlmin-pins under root; return (args, info)."""
    root = Path(root)
    sd, dd, hd = root / 'stored', root / 'days', root / 'hlmin'
    for p in (sd, dd):
        p.mkdir(parents=True)
    states = default_states(days) if states is None else states
    pins = {}
    info = {'stored': {}, 'dayfile': {}}
    for c in coins:
        t, vals = base_stored()
        for d in days:
            dv = day_vals(d)
            s, ds = states[d]
            r0 = index_of(day_ts(d)[0])
            for k, stt in s.items():
                set_state(vals, r0 + k, stt)
            for k, stt in ds.items():
                set_state(dv, k, stt)
            write_day_file(dd, c, d, dv)
            info['dayfile'][(c, d)] = dv
        pins['HLBOOK_%s.parquet' % c] = write_stored(sd, c, t, vals)
        info['stored'][c] = (t, vals)
    if hype:
        hd.mkdir(parents=True)
        write_hype(hd, root / 'HLMIN_PINS.tsv')
        for d in days:
            dv = day_vals(d, salt=0.5)
            for k in range(1440):
                if k % 10 == 7:
                    set_state(dv, k, 'nan_spread')
            write_day_file(dd, 'HYPE', d, dv)
            info['dayfile'][('HYPE', d)] = dv
    pf = root / 'STORED_PINS.json'
    pf.write_text(json.dumps({'note': 'planted', 'files': pins}, indent=1, sort_keys=True))
    args = {'--stored-dir': str(sd), '--stored-pins': str(pf), '--days-dir': str(dd), '--coins': ','.join(coins),
            '--hlmin-dir': str(hd), '--hlmin-pins': str(root / 'HLMIN_PINS.tsv'), '--hlmin-coins': 'HYPE',
            '--days': ','.join(days), '--out': str(root / 'out')}
    return args, info


def argv_of(args):
    """The command line of an args dict."""
    out = []
    for k, v in args.items():
        out += [k, v]
    return out


# ---------------------------------------------------------------- the runner
def tool():
    """The module under test (src/ is on the path, put there by the keeper's conftest)."""
    import hl_book_merge
    return hl_book_merge


def run_tool(args, argv=None):
    """Run main() in this process with sys.argv set; return (exit code, stdout, stderr)."""
    mod = tool()
    old = sys.argv
    sys.argv = ['hl_book_merge.py'] + (argv_of(args) if argv is None else argv)
    so, se = io.StringIO(), io.StringIO()
    try:
        with redirect_stdout(so), redirect_stderr(se):
            try:
                rc = mod.main()
            except SystemExit as e:
                rc = e.code
    finally:
        sys.argv = old
    if rc is None:
        rc = 0
    if not isinstance(rc, int):
        se.write(str(rc))
        rc = 1
    return rc, so.getvalue(), se.getvalue()


# ---------------------------------------------------------------- recount by other code
def read_cols(path):
    """t and the 22 columns as numpy arrays (row-major in a list of tuples is too slow for 380,160 rows)."""
    tb = pq.ParquetFile(path).read()
    return tb.column('t').to_numpy(), np.vstack([tb.column(c).to_numpy(zero_copy_only=False) for c in COLS])


def known_vec(vals):
    """Known mask of a (22, n) array."""
    a, s = vals[I_AGE], vals[I_SPREAD]
    with np.errstate(invalid='ignore'):
        return np.isfinite(a) & np.isfinite(s) & (a >= 0.0) & (a <= 60.0)


def same_rows(x, y):
    """Per row: every value equal, NaN equal to NaN."""
    eq = (x == y) | (np.isnan(x) & np.isnan(y))
    return eq.all(axis=0)


def recount_book(stored_vals, day_files, days, new_vals):
    """Per day the receipt numbers, counted here from the three tables; and the expected new rows by the minute rule."""
    out = {}
    expect = stored_vals.copy()
    for d in days:
        r0 = index_of(day_ts(d)[0])
        sv = stored_vals[:, r0:r0 + 1440]
        dv = day_files[d]
        ks, kd = known_vec(sv), known_vec(dv)
        take = ~ks & kd
        ex = np.where(take[None, :], dv, sv)
        expect[:, r0:r0 + 1440] = ex
        nv = new_vals[:, r0:r0 + 1440]
        out[d] = {'rows': 1440, 'known_before': int(ks.sum()), 'known_day_file': int(kd.sum()),
                  'known_after': int(known_vec(nv).sum()),
                  # taken from the day file: equal to the day row and not to the stored row (ruling 1: 839 = 1440 - 601,
                  # though the real BTC day file equals the stored row on 600 of the 601 minutes both know)
                  'rows_from_day_file': int((same_rows(nv, dv) & ~same_rows(nv, sv)).sum()),
                  'rows_equal_stored': int(same_rows(nv, sv).sum())}
    return out, expect


def read_receipt(out):
    """MERGE_RECEIPT.parquet as a list of dicts."""
    return pq.ParquetFile(Path(out) / 'MERGE_RECEIPT.parquet').read().to_pylist()


def receipt_row(rows, coin, day):
    """The one receipt row of coin and day."""
    hit = [r for r in rows if r['coin'] == coin and r['day'] == day]
    assert len(hit) == 1, (coin, day, rows)
    return hit[0]


def hype_known(fields):
    """Known for a HYPE line's book fields (text): spread and age numbers, age 0 to 60."""
    try:
        a = float(fields[I_AGE]) if fields[I_AGE] != '' else None
        s = float(fields[I_SPREAD]) if fields[I_SPREAD] != '' else None
    except ValueError:
        return False
    return known(a, s)


def expected_hype_lines(old_text, day, dv):
    """The expected lines of a HYPE file of day: the minute rule on the 22 book fields of each line of that day."""
    lines = old_text.split('\n')
    ts = {int(t): k for k, t in enumerate(day_ts(day))}
    kd = known_vec(dv)
    out = list(lines)
    for n, ln in enumerate(lines[2:], start=2):
        if not ln:
            continue
        f = ln.split('\t')
        t = _t_of(f[0])
        if t not in ts:
            continue
        k = ts[t]
        if hype_known(f[17:]) or not kd[k]:
            continue
        out[n] = '\t'.join(f[:17] + ['%.6g' % dv[j, k] for j in range(len(COLS))])
    return out


def _t_of(as_of):
    """Unix s of 'YYYY-MM-DDTHH:MMZ'."""
    import calendar
    return calendar.timegm(time.strptime(as_of, '%Y-%m-%dT%H:%MZ'))
