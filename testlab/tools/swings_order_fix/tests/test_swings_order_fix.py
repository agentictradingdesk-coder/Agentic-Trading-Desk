"""T2 (tester3, 2026-12-09): swings_order_fix, the tests before the code, from SCOPE.md, answers.toml and ARCHITECTURE.md only.

real_sample (the keeper's card, the stores the tool reads through guard_v9g):
${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/SWINGS_V0_1/BTC/SWINGS_NUM.parquet
${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/MID_BTC.parquet

The tool reads only the lab's real stores (no input folder in its command), so every run here is on real BTC data, written
under a temp --out root. The guard's day edge: day d0 owns minutes (d0, d0+86400], a minute ending at 00:00 belongs to the
day before. Under KEEPER_MUTATION=1 the tool runs in process (main(argv)) so planted faults are seen.
"""
import contextlib
import importlib.util
import io
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parents[1]
SRC = HOME / 'src' / 'swings_order_fix.py'
GUARD = '${HOME_DIR}/volat_release/TestLab/day_guard/current/src/guard_v9g.py'
REAL_SWINGS = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/SWINGS_V0_1/BTC/SWINGS_NUM.parquet'
REAL_MID = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/numbers/MID_BTC.parquet'
SIZES = ('s', 'm', 'l')
POINTS = ('start', 'p1', 'p2', 'p3')
RUN_DAYS = ('20251231', '20260101', '20260102')        # example 1: BTC 2026-01-02 12:07Z, its 31 Dec points
EX_MINUTE = 1767355620                                  # 2026-01-02 12:07:00Z
HIGH_31DEC = 89152.1
RECEIPT_FIELDS = ('coin', 'days_in', 'days_out', 'minutes', 'lists_out_of_order_v0_1', 'lists_out_of_order_v0_2',
                  'points_not_known', 'cause', 'clock_mismatch_days', 'numbers_path', 'lines_written', 'links_made', 'secs')


def d0_of(day):
    """unix s of 00:00Z of YYYYMMDD"""
    return int(datetime.strptime(day, '%Y%m%d').replace(tzinfo=timezone.utc).timestamp())


def guard():
    """guard_v9g loaded by path, once per process"""
    if 'guard_v9g' in sys.modules:
        return sys.modules['guard_v9g']
    spec = importlib.util.spec_from_file_location('guard_v9g', GUARD)
    mod = importlib.util.module_from_spec(spec)
    sys.modules['guard_v9g'] = mod
    spec.loader.exec_module(mod)
    return mod


def run_tool(args, timeout=900):
    """-> (exit code, output text). In process under mutation testing, else the one command as a child process."""
    if os.environ.get('KEEPER_MUTATION') == '1':
        import swings_order_fix
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            try:
                rc = swings_order_fix.main(list(args))
            except SystemExit as e:
                rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 2)
                if not isinstance(e.code, int) and e.code is not None:
                    buf.write(str(e.code))
        return (0 if rc is None else rc), buf.getvalue()
    p = subprocess.run([sys.executable, '-B', str(SRC), *args], capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout + p.stderr


def refused(txt):
    """the tool's own refusal (the guard's REFUSED text or a refusal word), never a missing script"""
    return "can't open file" not in txt and 'No such file or directory' not in txt and 'refus' in txt.lower()


def read(p):
    return pq.ParquetFile(str(p)).read().to_pandas()


def numbers_path(out, coin='BTC'):
    return Path(out) / 'numbers' / 'SWINGS_V0_2' / coin / 'SWINGS_NUM.parquet'


def lines_path(out, day, coin='BTC'):
    return Path(out) / 'SWINGS_V0_2' / f'coin={coin}' / f'day={day}' / 'SWINGS.parquet'


def find_receipts(out, since):
    """every parquet under the out root or the tool's receipts/ written since `since` holding all receipt fields"""
    found = []
    for root in (Path(out), HOME / 'receipts'):
        for p in root.rglob('*.parquet'):
            if p.stat().st_mtime < since - 1:
                continue
            names = set(pq.ParquetFile(str(p)).schema_arrow.names)
            if set(RECEIPT_FIELDS) <= names:
                found.append(read(p))
    return found


@pytest.fixture(scope='module')
def run3(tmp_path_factory):
    """the tool on BTC, three allowed days around example 1, with --link"""
    out = tmp_path_factory.mktemp('run3')
    since = time.time()
    rc, txt = run_tool(['--coin', 'BTC', '--days', ','.join(RUN_DAYS), '--out', str(out), '--link'])
    assert rc == 0, txt[-2000:]
    return {'out': out, 'num': read(numbers_path(out)), 'since': since}


@pytest.fixture(scope='module')
def stored():
    """the real V0_1 rows of the run days, read through guard_v9g open_numbers (the guard owns the day edge)"""
    g = guard()
    return {d: g.open_numbers(REAL_SWINGS, 'BTC', d) for d in RUN_DAYS}


@pytest.fixture(scope='module')
def bars():
    """stored C13.S02 high / C13.S03 low minute bars of the 30 days up to the last run day that are allowed, via the guard"""
    g = guard()
    last = d0_of(RUN_DAYS[-1])
    days = [datetime.fromtimestamp(last - 86400 * i, timezone.utc).strftime('%Y-%m-%d') for i in range(30)]
    parts = [g.open_numbers(REAL_SWINGS, 'BTC', d, ['high', 'low']) for d in days if ('BTC', d) in g.ALLOWED_CD]
    t = np.concatenate([x['t'].to_numpy(np.int64) for x in parts])
    o = np.argsort(t)
    return {'t': t[o], 'high': np.concatenate([x['high'].to_numpy(float) for x in parts])[o],
            'low': np.concatenate([x['low'].to_numpy(float) for x in parts])[o], 'first': last - 86400 * 29}


# ---------------- separate recount code ----------------
def known_points(row, k):
    """[(name, px, t)] of the known points start, p1, p2, p3 in that order"""
    return [(n, float(row[f'{n}_px_{k}']), int(row[f'{n}_t_{k}'])) for n in POINTS if int(row[f'{n}_t_{k}']) != -1]


def list_faults(row, k):
    """the meaning decided (ruling 4): a point time not strictly before the one after it, or a high below a neighbouring low;
    plus kinds alternating and no point after the row's minute"""
    f = []
    pts = known_points(row, k)
    ts = [p[2] for p in pts]
    if any(a <= b for a, b in zip(ts, ts[1:])):
        f.append('times not strictly falling')
    if ts and ts[0] > int(row['t']):
        f.append('point after the row minute')
    seq = [(float(row[f'{n}_px_{k}']), int(row[f'{n}_t_{k}'])) for n in POINTS]
    signs = [np.sign(b[0] - a[0]) for a, b in zip(seq, seq[1:]) if a[1] != -1 and b[1] != -1]
    if any(s == 0 for s in signs) or any(a == b for a, b in zip(signs, signs[1:])):
        f.append('kinds not alternating')
    return f


def kinds(row, k):
    """{name: 'HIGH'|'LOW'} for known points, from the alternation start/p1"""
    s, p = row[f'start_px_{k}'], row[f'p1_px_{k}']
    if int(row[f'start_t_{k}']) == -1 or int(row[f'p1_t_{k}']) == -1:
        return {}
    first = 'LOW' if s < p else 'HIGH'
    other = 'HIGH' if first == 'LOW' else 'LOW'
    return {n: (first if i % 2 == 0 else other) for i, n in enumerate(POINTS) if int(row[f'{n}_t_{k}']) != -1}


def span_of(row, k, i):
    """(older bound, newer bound) unix s of point i's span: the neighbouring points; the newer side of start is ext"""
    names = ['ext'] + list(POINTS)
    j = i + 1
    newer = int(row[f'{names[j - 1]}_t_{k}'])
    older = int(row[f'{names[j + 1]}_t_{k}']) if j + 1 < len(names) else -1
    return older, newer


def extreme_faults(row, k, B):
    """each known point recounted on the stored bars of allowed days (B holds only allowed days, read through the guard):
    its price is its own minute bar's high (HIGH) or low (LOW), and the highest high / lowest low of the ALLOWED bars strictly
    between its neighbours. Ruling 21 point 2 (rulings 16, 18): a span reaching into a refused day is judged over its allowed
    bars, never skipped; a known point whose own minute is not on an allowed bar, or whose span has no allowed bar, is a fault
    (it must be not known). Only spans reaching before the 30 days B was read for are left out: B does not hold those bars."""
    f, kd = [], kinds(row, k)
    first = int(B['first'])
    for i, n in enumerate(POINTS):
        if n not in kd:
            continue
        px, tp = float(row[f'{n}_px_{k}']), int(row[f'{n}_t_{k}'])
        col = 'high' if kd[n] == 'HIGH' else 'low'
        j = np.searchsorted(B['t'], tp)
        on_bar = j < len(B['t']) and B['t'][j] == tp
        if on_bar and B[col][j] != px:
            f.append(f'{n} {kd[n]} {px} is not its minute bar {B[col][j]}')
        if not on_bar and tp > first:
            f.append(f'{n} {kd[n]} {px} is known but its minute {tp} is not on an allowed bar')
        a, b = span_of(row, k, i)
        if a == -1 or b == -1 or a < first:
            continue
        lo, hi = np.searchsorted(B['t'], a, 'right'), np.searchsorted(B['t'], b, 'left')
        if hi <= lo:
            f.append(f'{n} {kd[n]} {px} is known but its span ({a}, {b}) has no allowed bar')
            continue
        ext = B[col][lo:hi].max() if col == 'high' else B[col][lo:hi].min()
        if ext != px:
            f.append(f'{n} {kd[n]} {px} is not the extreme {ext} of its span')
    return f


# ---------------- known answers ----------------
def test_known_example1_btc_20260102_1207_large(run3, bars):
    """ruling 1 point 3: times falling, kinds alternate, every point the extreme bar, the 31 Dec 14:09-14:10Z point a HIGH
    within 0.05 percent of 89152.1, the top of 31 Dec 12:00-17:30Z"""
    num = run3['num']
    rows = num[num['t'].isin([EX_MINUTE, EX_MINUTE + 60])]
    assert len(rows) == 2
    top_from, top_to = d0_of('20251231') + 12 * 3600, d0_of('20251231') + 17 * 3600 + 1800
    sel = (bars['t'] > top_from) & (bars['t'] <= top_to)
    top = bars['high'][sel].max()
    for _, row in rows.iterrows():
        assert list_faults(row, 'l') == []
        assert extreme_faults(row, 'l', bars) == []
        kd = kinds(row, 'l')
        hit = [n for n in POINTS if int(row[f'{n}_t_l']) in (d0_of('20251231') + 14 * 3600 + 540, d0_of('20251231') + 14 * 3600 + 600)]
        assert len(hit) == 1, 'no point at 31 Dec 14:09-14:10Z'
        n = hit[0]
        assert kd[n] == 'HIGH'
        px = float(row[f'{n}_px_l'])
        assert abs(px - HIGH_31DEC) <= 0.0005 * HIGH_31DEC
        assert px == top


def test_known_example2_no_list_out_of_order(run3):
    """example 2: 0 lists out of order on every minute-size of the run (282 on V0_1)"""
    num = run3['num']
    bad = [(int(r['t']), k, list_faults(r, k)) for _, r in num.iterrows() for k in SIZES if list_faults(r, k)]
    assert bad == [], bad[:5]


def test_known_copies_stored_columns_and_types(run3, stored):
    """t, close, high, low, dir, age, size, back copied as stored, with the same types as SWINGS_V0_1"""
    num = run3['num']
    want = pd.concat([stored[d] for d in RUN_DAYS], ignore_index=True)
    got = num.sort_values('t').reset_index(drop=True)
    assert got['t'].tolist() == sorted(want['t'].tolist())
    want = want.sort_values('t').reset_index(drop=True)
    cols = ['t', 'close', 'high', 'low'] + [f'{x}_{k}' for x in ('dir', 'age', 'size', 'back') for k in SIZES]
    for c in cols:
        assert str(got[c].dtype) == str(want[c].dtype), c
        assert np.array_equal(got[c].to_numpy(), want[c].to_numpy(), equal_nan=True), c
    for k in SIZES:
        for n in POINTS + ('ext',):
            assert str(got[f'{n}_t_{k}'].dtype) == 'int64'
            assert str(got[f'{n}_px_{k}'].dtype) == 'float64'


def test_known_schema_as_real_sample(run3):
    """the numbers file keeps every SWINGS column of the real V0_1 schema the keeper stored, with its type"""
    # the receipt is a table of rows (path, column, type), one row per column of each real store (dispute 2026-12-09)
    rows = pd.read_parquet(str(HOME / 'receipts' / 'real_sample_schema.parquet'),
                           columns=['path', 'column', 'type'])
    rows = rows[rows['path'].astype(str).str.contains('SWINGS_V0_1')]
    got = pq.ParquetFile(str(numbers_path(run3['out']))).schema_arrow
    rx = re.compile(r'^(t|close|high|low|(dir|age|size|back)_[sml]|(start|p1|p2|p3|ext)_(px|t)_[sml])$')
    want = {str(c): str(t) for c, t in zip(rows['column'], rows['type']) if rx.match(str(c))}
    assert want
    for nm, typ in want.items():
        assert str(got.field(nm).type) == typ, nm


def test_known_lines_per_day_and_link(run3):
    """lines: one file per coin-day, one row per minute and size, column small/medium/large, edition SWINGS_V0_2,
    15 columns; --link makes TABLE/coin=BTC/day=D/SWINGS.parquet the V0_2 file"""
    num = run3['num']
    for day in RUN_DAYS:
        p = lines_path(run3['out'], day)
        L = read(p)
        d0 = d0_of(day)
        ts = set(num['t'][(num['t'] > d0) & (num['t'] <= d0 + 86400)].tolist())
        assert len(L.columns) == 15
        assert set(L['column']) == {'small', 'medium', 'large'}
        assert len(L) == 3 * len(ts)
        assert set(L['minute_t'].astype('int64')) == ts
        assert any((L[c].astype(str) == 'SWINGS_V0_2').all() for c in L.columns)
        link = Path(run3['out']) / 'TABLE' / 'coin=BTC' / f'day={day}' / 'SWINGS.parquet'
        assert link.read_bytes() == p.read_bytes()


def test_known_receipt_fields(run3):
    """the receipt names the cause line of swings_one, the V0_1 bad lists, 0 after the fix, and the run's counts"""
    recs = find_receipts(run3['out'], run3['since'])
    assert len(recs) >= 1
    r = recs[-1].iloc[-1]
    assert str(r['coin']) == 'BTC'
    assert 'swings_one' in str(r['cause'])
    assert int(r['lists_out_of_order_v0_2']) == 0
    assert int(r['lists_out_of_order_v0_1']) >= 1
    assert int(r['minutes']) == len(run3['num'])
    assert int(r['links_made']) == len(RUN_DAYS)


# ---------------- planted wrong inputs ----------------
def test_planted_day_not_allowed_refused_no_row(tmp_path):
    """example 3: a day not in ALLOWED_CD is refused by the guard, with no row"""
    rc, txt = run_tool(['--coin', 'BTC', '--days', '19990101', '--out', str(tmp_path)])
    assert rc == 2
    assert refused(txt), txt[-2000:]
    assert not numbers_path(tmp_path).exists()
    assert not lines_path(tmp_path, '19990101').exists()


def test_planted_unknown_coin_refused(tmp_path):
    rc, txt = run_tool(['--coin', 'NOTACOIN', '--days', RUN_DAYS[-1], '--out', str(tmp_path)])
    assert rc == 2
    assert refused(txt) or 'NOTACOIN' in txt, txt[-2000:]
    assert not numbers_path(tmp_path, 'NOTACOIN').exists()


def test_planted_v0_1_never_overwritten(tmp_path):
    """an out root already holding a SWINGS_V0_1 edition and a TABLE link to it: V0_1 stays byte for byte, --link moves
    the TABLE file to V0_2"""
    day = RUN_DAYS[-1]
    old_num = tmp_path / 'numbers' / 'SWINGS_V0_1' / 'BTC' / 'SWINGS_NUM.parquet'
    old_line = tmp_path / 'SWINGS_V0_1' / 'coin=BTC' / f'day={day}' / 'SWINGS.parquet'
    for p in (old_num, old_line):
        p.parent.mkdir(parents=True)
        p.write_bytes(b'V0_1 planted, must stay')
    tab = tmp_path / 'TABLE' / 'coin=BTC' / f'day={day}' / 'SWINGS.parquet'
    tab.parent.mkdir(parents=True)
    tab.symlink_to(old_line)
    rc, txt = run_tool(['--coin', 'BTC', '--days', day, '--out', str(tmp_path), '--link'])
    assert rc == 0, txt[-2000:]
    assert old_num.read_bytes() == b'V0_1 planted, must stay'
    assert old_line.read_bytes() == b'V0_1 planted, must stay'
    assert tab.read_bytes() == lines_path(tmp_path, day).read_bytes()


def test_planted_no_link_without_flag(tmp_path):
    day = RUN_DAYS[-1]
    rc, txt = run_tool(['--coin', 'BTC', '--days', day, '--out', str(tmp_path)])
    assert rc == 0, txt[-2000:]
    assert lines_path(tmp_path, day).is_file()
    assert not (tmp_path / 'TABLE').exists()


def test_cutoff_day_from_1_jun_2026_refused(tmp_path):
    """no day from 1 Jun 2026 on is read (ARCHITECTURE 15): such a day is refused with no row"""
    rc, txt = run_tool(['--coin', 'BTC', '--days', '20260601', '--out', str(tmp_path)])
    assert rc == 2
    assert refused(txt), txt[-2000:]
    assert not numbers_path(tmp_path).exists()


# ---------------- rules that always hold ----------------
@settings(max_examples=60, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(i=st.integers(min_value=0, max_value=10 ** 9), k=st.sampled_from(SIZES))
def test_property_any_minute_list_ok(run3, i, k):
    """any minute and size: times strictly falling, kinds alternating, no point after the minute, NaN iff t -1"""
    row = run3['num'].iloc[i % len(run3['num'])]
    assert list_faults(row, k) == []
    for n in POINTS + ('ext',):
        assert (int(row[f'{n}_t_{k}']) == -1) == bool(np.isnan(row[f'{n}_px_{k}']))
        assert int(row[f'{n}_t_{k}']) == -1 or int(row[f'{n}_t_{k}']) % 60 == 0


@settings(max_examples=60, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(i=st.integers(min_value=0, max_value=10 ** 9), k=st.sampled_from(SIZES))
def test_property_any_minute_points_extreme(run3, bars, i, k):
    row = run3['num'].iloc[i % len(run3['num'])]
    assert extreme_faults(row, k, bars) == []


def test_property_rows_on_guard_days_only(run3):
    """one row per minute end t, sorted, unique, every t inside (d0, d0+86400] of a run day"""
    t = run3['num']['t'].to_numpy(np.int64)
    assert np.all(np.diff(t) > 0)
    inside = np.zeros(len(t), bool)
    for d in RUN_DAYS:
        inside |= (t > d0_of(d)) & (t <= d0_of(d) + 86400)
    assert inside.all()


# ---------------- recount by separate code ----------------
def test_recount_every_point_extreme_of_span_on_bars(run3, bars):
    """every known point of every minute-size equals the extreme stored bar of its span"""
    num = run3['num']
    bad = [(int(r['t']), k, f) for _, r in num.iterrows() for k in SIZES for f in extreme_faults(r, k, bars)]
    assert bad == [], bad[:5]


def test_recount_50_random_minutes_on_3_second_prices(run3):
    """on 50 random minutes each point is the extreme of its span on guard_v9g G.prices, within 0.05 percent (ruling 1 point 3);
    spans reaching a day the guard refuses are left out"""
    g = guard()
    num = run3['num']
    rng = np.random.default_rng(20261209)
    checked = 0
    for i in rng.choice(len(num), 50, replace=False):
        row = num.iloc[int(i)]
        for k in SIZES:
            kd = kinds(row, k)
            for j, n in enumerate(POINTS):
                a, b = span_of(row, k, j)
                if n not in kd or a == -1 or b == -1 or b - a < 180:
                    continue
                tp = int(row[f'{n}_t_{k}'])
                try:
                    ends, px = g.prices('BTC', a, b - 60)
                except g.NotAllowedDay:
                    continue
                inside = (ends > tp - 60) & (ends <= tp)
                if not np.isfinite(px[inside]).any() or not np.isfinite(px).any():
                    continue
                if kd[n] == 'HIGH':
                    assert np.nanmax(px[inside]) >= (1 - 0.0005) * np.nanmax(px), (int(row['t']), k, n)
                else:
                    assert np.nanmin(px[inside]) <= (1 + 0.0005) * np.nanmin(px), (int(row['t']), k, n)
                checked += 1
    assert checked >= 50


def test_recount_points_not_known_in_receipt(run3):
    """points_not_known equals a separate count of t -1 points (start..p3, with or without ext)"""
    num = run3['num']
    four = sum(int((num[f'{n}_t_{k}'] == -1).sum()) for n in POINTS for k in SIZES)
    five = four + sum(int((num[f'ext_t_{k}'] == -1).sum()) for k in SIZES)
    r = find_receipts(run3['out'], run3['since'])[-1].iloc[-1]
    assert int(r['points_not_known']) in (four, five)


# ---------------- real stores and the guard's day edge ----------------
def test_real_sample_day_edge_0000_belongs_to_day_before(run3, stored):
    """the lines of day D hold exactly the guard's minutes of D: the minute ending 00:00 of D+1 is in D, the one ending 00:00 of D is not"""
    for day in RUN_DAYS:
        d0 = d0_of(day)
        want = set(stored[day]['t'].astype('int64').tolist())
        L = read(lines_path(run3['out'], day))
        got = set(L['minute_t'].astype('int64').tolist())
        assert got == want
        assert d0 not in got
        assert all(d0 < t <= d0 + 86400 for t in got)


def test_real_sample_mid_clock_matches(run3):
    """the receipt's clock_mismatch_days counts run days whose V0_1 minutes differ from MID_BTC's, recounted via the guard"""
    g = guard()
    mism = 0
    for day in RUN_DAYS:
        a = set(g.open_numbers(REAL_SWINGS, 'BTC', day, ['close'])['t'].tolist())
        b = set(g.open_numbers(REAL_MID, 'BTC', day, ['mid'])['t'].tolist())
        mism += a != b
    r = find_receipts(run3['out'], run3['since'])[-1].iloc[-1]
    assert int(r['clock_mismatch_days']) == mism


def test_real_sample_same_output_every_time(tmp_path):
    """N5: a re-run gives byte-identical numbers and lines"""
    day = RUN_DAYS[-1]
    outs = []
    for name in ('a', 'b'):
        o = tmp_path / name
        rc, txt = run_tool(['--coin', 'BTC', '--days', day, '--out', str(o)])
        assert rc == 0, txt[-2000:]
        outs.append((numbers_path(o).read_bytes(), lines_path(o, day).read_bytes()))
    assert outs[0] == outs[1]


# ---------------- speed ----------------
def test_speed_all_allowed_days_of_btc(tmp_path):
    """ASK speed budget: 300 s per coin, every allowed day; 1.5 times that for machine load (the keeper's real run measures secs)"""
    t0 = time.monotonic()
    rc, txt = run_tool(['--coin', 'BTC', '--out', str(tmp_path)], timeout=1200)
    secs = time.monotonic() - t0
    assert rc == 0, txt[-2000:]
    assert secs <= 450, secs
    t = read(numbers_path(tmp_path))['t'].to_numpy(np.int64)
    assert t.max() <= d0_of('20260601')
