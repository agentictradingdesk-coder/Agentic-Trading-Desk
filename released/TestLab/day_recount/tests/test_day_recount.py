"""T2 tests for day_recount (tester5, 8 Dec 2026), written from SCOPE.md, ARCHITECTURE.md, answers.toml and
decisions.toml only, before any code.

Each test makes a small lab in a temp folder: raw trade parquet files with the REAL schema of the recorder
(receipts/real_sample_schema.parquet, cast column by column), the Mac day folder or the archive tars, a
UNION_D_D.tsv like the real one (venue, name, root, bytes, mtime_ns; trades_BTCUSDT_YYYY-MM-DD.csv.gz), a
BUILT_D.ok, and a PRICE part written by the REAL lab3 writer (bins.write_bins) from bins this file counts with
its own code. The tool runs in-process (import day_recount; main), with lab3 loaded by the tool from --lab3-code.
"""
import calendar
import contextlib
import datetime
import hashlib
import importlib
import inspect
import io
import json
import random
import sys
import tarfile
import tempfile
import time
from decimal import Decimal
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, assume, given, settings
from hypothesis import strategies as st

HERE = Path(__file__).resolve().parent
LAB3_CODE = Path('${HOME_DIR}/volat_release/Metric_Production/price/current/tree/team/LAB3/code')
FIELDS = ('n', 'px', 'hi', 'lo', 'tl', 'buy_usd', 'sell_usd')
BUILD_NAME = {'n': 'n', 'px': 'px', 'hi': 'hi', 'lo': 'lo', 'tl': 'tl', 'buy_usd': 'buy', 'sell_usd': 'sell'}
COLUMNS = ('day', 'item', 'build_value', 'recount_value', 'diff', 'status', 'raw_source', 'bins_equal',
           'first_diff_te', 'first_build', 'first_recount', 'reason')
META_KEYS = ('day', 'sample_sha16', 'built_marker', 'price_index_sha16', 'rows', 'rows_equal', 'rows_different',
             'rows_no_raw', 'started_utc', 'run_s')
HOUR_MS = 3_600_000
BIN_MS = 3000


def find_schema_file():
    """the keeper's real raw schema, found by walking up from this file (mutmut runs a copy deeper down)"""
    rel = Path('receipts') / 'real_sample_schema.parquet'
    for p in [HERE, *HERE.parents]:
        for cand in (p / rel, p / 'testlab' / 'tools' / 'day_recount' / rel):
            if cand.is_file():
                return cand
    raise FileNotFoundError('receipts/real_sample_schema.parquet not found above %s' % HERE)


def type_of(text):
    """a pyarrow type from the keeper's type text (int64, string, bool, timestamp[ns, tz=UTC], dictionary<...>)"""
    s = str(text).strip()
    if s.startswith('dictionary<'):
        inner = dict(part.split('=', 1) for part in s[len('dictionary<'):-1].split(', '))
        return pa.dictionary(type_of(inner['indices']), type_of(inner['values']))
    if s.startswith('timestamp[') and 'tz=' in s:
        unit, tz = s[len('timestamp['):-1].split(', tz=')
        return pa.timestamp(unit, tz)
    return pa.type_for_alias(s)


def schema_of(path):
    """the real recorder schema: the keeper's file is a listing (path, column, type), one row per real column;
    the group of the store holding symbol and T is the raw trade schema (dispute 8 Dec 2026, 20:09Z)"""
    table = pq.ParquetFile(path).read()
    if not {'column', 'type'} <= set(table.column_names):
        return table.schema
    groups = {}
    for row in table.to_pylist():
        if row['column']:
            groups.setdefault(row.get('path', ''), []).append((row['column'], row['type']))
    for cols in groups.values():
        if {'symbol', 'T'} <= {c for c, _ in cols}:
            return pa.schema([pa.field(c, type_of(t)) for c, t in cols])
    raise ValueError('no store with symbol and T in %s: %s' % (path, sorted(groups)))


SCHEMA = schema_of(find_schema_file())


def purge_lab3():
    """drop every lab3 module, so each run loads lab3 from its own --lab3-code"""
    for name in list(sys.modules):
        mod = sys.modules.get(name)
        f = str(getattr(mod, '__file__', '') or '')
        if name == 'lab3' or name.startswith('lab3.') or '/lab3/' in f:
            del sys.modules[name]


def load_real_lab3():
    """the real lab3 bins module, used by the tests to WRITE the build side (never by the recount)"""
    saved = list(sys.path)
    purge_lab3()
    sys.path.insert(0, str(LAB3_CODE))
    try:
        bins = importlib.import_module('lab3.bins')
    finally:
        sys.path[:] = saved
        purge_lab3()
    return bins


LAB3_BINS = load_real_lab3()


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def day_ms(day):
    return calendar.timegm(time.strptime(day, '%Y%m%d')) * 1000


def next_day(day):
    d = datetime.datetime.strptime(day, '%Y%m%d') + datetime.timedelta(days=1)
    return d.strftime('%Y%m%d')


def prev_day(day):
    d = datetime.datetime.strptime(day, '%Y%m%d') - datetime.timedelta(days=1)
    return d.strftime('%Y%m%d')


def dashed(day):
    return '%s-%s-%s' % (day[:4], day[4:6], day[6:])


def agree(pm, pe):
    """a price whose every honest reading (p_m x 10^p_e) gives the same float"""
    a = pm * 10.0 ** pe
    b = pm / 10 ** (-pe) if pe < 0 else float(pm * 10 ** pe)
    c = float(Decimal(pm).scaleb(pe))
    return a == b == c


PRICES = ([(pm, -1) for pm in range(900_001, 903_000, 7) if agree(pm, -1)][:30]
          + [(pm, -2) for pm in range(9_000_003, 9_003_000, 13) if agree(pm, -2)][:30])


def price(r):
    return r['p_m'] * 10.0 ** r['p_e']


def qty(r):
    return r['q_m'] * 10.0 ** r['q_e']


def item(coin, hour, field):
    return '%s %02d %s' % (coin, hour, field)


def file_of(day, t_ms):
    """the (day, hour) of the recorder's file holding a receipt at t_ms"""
    d = day
    dt = t_ms - day_ms(day)
    while dt >= 86_400_000:
        d = next_day(d)
        dt -= 86_400_000
    while dt < 0:
        d = prev_day(d)
        dt += 86_400_000
    return d, dt // HOUR_MS


def trade(day, symbol, t_ms, tid, pm=None, pe=None, qm=100, qe=-3, m=False, x='MARKET', delay=40):
    if pm is None:
        pm, pe = PRICES[0]
    assert agree(pm, pe), (pm, pe)
    return {'symbol': symbol, 't': tid, 'p_m': pm, 'p_e': pe, 'q_m': qm, 'q_e': qe, 'T': t_ms, 'm': m, 'X': x,
            'file': file_of(day, t_ms + delay)}


def gen_hour(rng, day, hour, symbol, every_bin=True, late_share=0.05):
    """trades in every (or every other) 3 s bin of the hour; a few received after the hour (file HH+1)"""
    start = day_ms(day) + hour * HOUR_MS
    times = []
    for b in range(1200):
        if not every_bin and b % 2:
            continue
        for _ in range(rng.randint(1, 4)):
            times.append(start + b * BIN_MS + rng.randrange(BIN_MS))
    times.sort()
    tid = rng.randrange(10**9, 2 * 10**9)
    rows = []
    for t_ms in times:
        tid += 1
        pm, pe = rng.choice(PRICES)
        delay = 2500 if rng.random() < late_share else 40
        rows.append(trade(day, symbol, t_ms, tid, pm, pe, rng.randint(1, 5000), -3, rng.random() < 0.5, 'MARKET',
                          delay))
    return rows


def noise(rng, day, hour, symbol):
    """rows the recount must leave out: late receipts of the hour before (file HH), trades after the hour
    (file HH+1), other X kinds inside the hour, another coin inside the hour"""
    start = day_ms(day) + hour * HOUR_MS
    rows = []
    tid = 5 * 10**9 + rng.randrange(10**6)
    for k in range(40):
        tid += 1
        rows.append(trade(day, symbol, start - 2900 + k * 70, tid, delay=3000))
    for k in range(200):
        tid += 1
        rows.append(trade(day, symbol, start + HOUR_MS + k * 1777, tid))
    for k in range(30):
        tid += 1
        rows.append(trade(day, symbol, start + 1000 + k * 117_000, tid, x='INSURANCE_FUND'))
    other = 'ETHUSDT' if symbol != 'ETHUSDT' else 'SOLUSDT'
    for k in range(100):
        tid += 1
        rows.append(trade(day, other, start + 500 + k * 35_000, tid, pm=PRICES[1][0], pe=PRICES[1][1]))
    return rows


def recount(rows, symbol):
    """this test file's own 3 s bins: {te_us: {n, px, hi, lo, tl, buy, sell}}"""
    keep = sorted((r for r in rows if r['symbol'] == symbol and r['X'] == 'MARKET'), key=lambda r: (r['T'], r['t']))
    out = {}
    for r in keep:
        te = (r['T'] // BIN_MS + 1) * BIN_MS * 1000
        p, q = price(r), qty(r)
        b = out.get(te)
        if b is None:
            b = out[te] = {'n': 0, 'px': p, 'hi': p, 'lo': p, 'tl': 0, 'buy': 0.0, 'sell': 0.0}
        b['n'] += 1
        b['px'] = p
        b['hi'] = max(b['hi'], p)
        b['lo'] = min(b['lo'], p)
        b['tl'] = r['T'] * 1000
        if r['m']:
            b['sell'] += p * q
        else:
            b['buy'] += p * q
    return out


def window(bins, day, hour):
    lo = (day_ms(day) + hour * HOUR_MS) * 1000
    return {te: b for te, b in bins.items() if lo < te <= lo + HOUR_MS * 1000}


def table_of(rows):
    """rows -> a table with the real recorder schema, every column in its stored type"""
    cols = []
    for f in SCHEMA:
        if f.name in ('symbol', 'X'):
            arr = pa.array([r[f.name] for r in rows], pa.string())
        elif f.name == 'm':
            arr = pa.array([bool(r['m']) for r in rows], pa.bool_())
        elif f.name in ('t', 'p_m', 'p_e', 'q_m', 'q_e', 'T'):
            arr = pa.array([int(r[f.name]) for r in rows], pa.int64())
        elif pa.types.is_string(f.type) or pa.types.is_large_string(f.type) or pa.types.is_dictionary(f.type):
            arr = pa.array([''] * len(rows), pa.string())
        elif pa.types.is_boolean(f.type):
            arr = pa.array([False] * len(rows), pa.bool_())
        else:
            arr = pa.array([int(r['T']) * 1_000_000 + 40_000_000 for r in rows], pa.int64())
        cols.append(arr.cast(f.type))
    return pa.Table.from_arrays(cols, schema=SCHEMA)


def member(day, hour):
    return 'sealed/day=%s/trade/hour=%02d.parquet' % (day, hour)


def files_sha(root):
    return {str(p): sha16_bytes(p.read_bytes()) for p in sorted(Path(root).rglob('*')) if p.is_file()}


def run_tool(args):
    """the tool in-process: (exit code, stdout, stderr)"""
    import day_recount
    saved_path, saved_argv = list(sys.path), sys.argv
    purge_lab3()
    out, err = io.StringIO(), io.StringIO()
    sys.argv = ['day_recount.py', *args]
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                params = inspect.signature(day_recount.main).parameters
                rv = day_recount.main(list(args)) if params else day_recount.main()
                code = 0 if rv is None else int(rv)
            except SystemExit as exc:
                if exc.code is None:
                    code = 0
                elif isinstance(exc.code, int):
                    code = exc.code
                else:
                    err.write(str(exc.code))
                    code = 1
    finally:
        sys.argv = saved_argv
        sys.path[:] = saved_path
        purge_lab3()
    return code, out.getvalue(), err.getvalue()


class World:
    """one temp lab: raw files, archive, union, BUILT marker, lab_days, out"""

    def __init__(self, base, day):
        self.base, self.day = Path(base), day
        for sub in ('feed', 'archive', 'union', 'built', 'lab', 'out'):
            (self.base / sub).mkdir(parents=True, exist_ok=True)
        self.feed, self.archive = self.base / 'feed', self.base / 'archive'
        self.union_root, self.built, self.lab = self.base / 'union', self.base / 'built', self.base / 'lab'
        self.out = self.base / 'out'
        self.rows = []
        self.lab3_code = LAB3_CODE
        self.price_sha = None

    def raw_files(self, rows=None):
        """rows by recorder file; the file after each one is there too (the recorder writes every hour), with one
        trade of a coin no test samples"""
        files = {}
        for r in (self.rows if rows is None else rows):
            files.setdefault(r['file'], []).append(r)
        for d, h in sorted(files):
            nd, nh = (d, h + 1) if h < 23 else (next_day(d), 0)
            if (nd, nh) not in files:
                t_ms = day_ms(nd) + nh * HOUR_MS + 1234
                files[(nd, nh)] = [trade(nd, 'XRPUSDT', t_ms, 4 * 10**9, pm=2, pe=0)]
        return files

    def write_raw(self, where='mac', rows=None, skip=()):
        """where: 'mac', 'daytar', 'hourtar', or {(day, hour): place}; skip: files not written anywhere"""
        files = self.raw_files(rows)
        tars = {}
        stage = self.base / 'stage'
        stage.mkdir(exist_ok=True)
        for (d, h), rs in sorted(files.items()):
            if (d, h) in skip:
                continue
            place = where.get((d, h), 'mac') if isinstance(where, dict) else where
            if place == 'mac':
                p = self.feed / ('day=%s' % d) / 'trade' / ('hour=%02d.parquet' % h)
                p.parent.mkdir(parents=True, exist_ok=True)
                pq.write_table(table_of(rs), p)
                continue
            p = stage / ('%s_%02d_%s.parquet' % (d, h, place))
            pq.write_table(table_of(rs), p)
            name = 'feed_v2_sealed_day=%s.tar' % d if place == 'daytar' else 'feed_v2_sealed_hour=%s%02d.tar' % (d, h)
            tars.setdefault(name, []).append((p, member(d, h)))
        for name, members in tars.items():
            with tarfile.open(self.archive / name, 'w') as tf:
                for p, arc in members:
                    tf.add(str(p), arcname=arc)
        for p in stage.iterdir():
            p.unlink()
        stage.rmdir()

    def bins(self, rows=None):
        rows = self.rows if rows is None else rows
        coins = sorted({r['symbol'][:-4] for r in rows if r['symbol'].endswith('USDT')})
        return {c: recount(rows, c + 'USDT') for c in coins}

    def write_build(self, bins, day=None, marker=True):
        """bins {coin: {te: rec}} -> a PRICE part by the real lab3 writer, and BUILT_D.ok naming its index sha16"""
        day = day or self.day
        d0 = day_ms(day) * 1000
        arrays = {}
        for coin, bs in bins.items():
            tes = sorted(te for te in bs if d0 < te <= d0 + 86_400_000_000)
            arrays[coin] = {
                'te': np.array(tes, dtype='<i8'), 'tl': np.array([bs[t]['tl'] for t in tes], dtype='<i8'),
                'px': np.array([bs[t]['px'] for t in tes], dtype='<f8'),
                'hi': np.array([bs[t]['hi'] for t in tes], dtype='<f8'),
                'lo': np.array([bs[t]['lo'] for t in tes], dtype='<f8'),
                'n': np.array([bs[t]['n'] for t in tes], dtype='<i4'),
                'buy': np.array([bs[t]['buy'] for t in tes], dtype='<f8'),
                'sell': np.array([bs[t]['sell'] for t in tes], dtype='<f8')}
        LAB3_BINS.write_bins(str(self.lab), int(day), sorted(arrays), arrays)
        self.price_sha = sha16_bytes((self.lab / ('day=%s' % day) / 'PRICE' / 'index.json').read_bytes())
        if marker:
            text = '# BUILT %s (test lab): 1 part, every one with its index.json\nPRICE\t%s\n' % (day, self.price_sha)
            (self.built / ('BUILT_%s.ok' % day)).write_text(text)

    def write_union(self, coins, root='feed', decoy=True, day=None):
        day = day or self.day
        lines = ['venue\tname\troot\tbytes\tmtime_ns']
        for c in coins:
            if decoy:
                lines.append('binance-futures\tbook_snapshot_25_%sUSDT_%s.csv.gz\tfeed\t120442555\t1796715268914027468'
                             % (c, dashed(day)))
            lines.append('binance-futures\ttrades_%sUSDT_%s.csv.gz\t%s\t101551874\t1796718027670641114'
                         % (c, dashed(day), root))
        (self.union_root / ('UNION_%s_%s.tsv' % (day, day))).write_text('\n'.join(lines) + '\n')

    def write_sample(self, pairs, name='sample.parquet'):
        p = self.base / name
        t = pa.table({'coin': pa.array([c for c, _ in pairs], pa.string()),
                      'hour': pa.array([h for _, h in pairs], pa.int64())})
        pq.write_table(t, p)
        return p

    def args(self, sample, day=None, out=None):
        return ['--day', day or self.day, '--quote', 'USDT', '--sample', str(sample), '--built-root', str(self.built),
                '--lab-days', str(self.lab), '--lab3-code', str(self.lab3_code), '--feed-root', str(self.feed),
                '--archive-root', str(self.archive), '--union-root', str(self.union_root),
                '--out', str(out or self.out)]

    def out_file(self, day=None, out=None):
        return Path(out or self.out) / ('RECOUNT_%s.parquet' % (day or self.day))

    def run(self, pairs, day=None, out=None):
        sample = self.write_sample(pairs)
        code, so, se = run_tool(self.args(sample, day, out))
        f = self.out_file(day, out)
        rows = read_rows(f) if f.exists() else None
        return code, so, se, rows


def read_rows(path):
    pf = pq.ParquetFile(path)
    t = pf.read(columns=list(pf.schema_arrow.names))
    return t.to_pylist()


def read_meta(path):
    raw = pq.ParquetFile(path).metadata.metadata or {}
    out = {}
    for k, v in raw.items():
        key, val = k.decode(), v.decode()
        try:
            out[key] = json.loads(val)
        except ValueError:
            out[key] = val
    return out


def by_item(rows):
    return {r['item']: r for r in rows}


def dense_world(base, day, hour, coin='BTC', seed=1, where='mac', union=True):
    w = World(base, day)
    rng = random.Random(seed)
    w.rows = gen_hour(rng, day, hour, coin + 'USDT') + noise(rng, day, hour, coin + 'USDT')
    w.write_raw(where)
    w.write_build(w.bins())
    if union:
        w.write_union([coin, 'ETH' if coin != 'ETH' else 'SOL'])
    return w


def assert_all_equal(rows, coin, hour, nbins):
    got = by_item(rows)
    for f in FIELDS:
        r = got[item(coin, hour, f)]
        assert r['status'] == 'EQUAL', (f, r)
        assert r['build_value'] == nbins and r['recount_value'] == nbins, (f, r)
        assert r['diff'] == 0
        assert r['bins_equal'] == nbins
        assert r['first_diff_te'] is None and r['first_build'] is None and r['first_recount'] is None
        assert r['reason'] in ('', None)


def hand(world, hour, b, specs, coin='BTC'):
    """replace the trades of bin b of the hour by specs: (dt_ms in the bin, p_m, p_e, q_m, m, X)"""
    start = day_ms(world.day) + hour * HOUR_MS + b * BIN_MS
    sym = coin + 'USDT'
    world.rows = [r for r in world.rows if not (r['symbol'] == sym and start <= r['T'] < start + BIN_MS)]
    tid = 9 * 10**9 + b * 10
    for dt, pm, pe, qm, m, x in specs:
        tid += 1
        world.rows.append(trade(world.day, sym, start + dt, tid, pm, pe, qm, -3, m, x))
    return (start + BIN_MS) * 1000


# ---------------------------------------------------------------- known answers (ask examples, by shape)

def test_known_example1_mac_sealed_day_equal(tmp_path):
    """example 1 by shape: 20261206 BTC 12 from the Mac sealed day, a correct build: 1200 bins, EQUAL"""
    w = dense_world(tmp_path, '20261206', 12)
    code, so, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    assert len(rows) == 7
    assert [r['item'] for r in rows] == [item('BTC', 12, f) for f in FIELDS]
    assert all(r['day'] == '20261206' for r in rows)
    assert_all_equal(rows, 'BTC', 12, 1200)
    src = rows[0]['raw_source']
    assert str(w.feed) in src and 'hour=12.parquet' in src
    assert 'recount 7 of 7 equal' in so.splitlines()


def test_known_example2a_day_tar_member(tmp_path):
    """example 2a by shape: 20261125 BTC 23 only in the day tar (hour 00 of 26 Nov in its own day tar)"""
    w = dense_world(tmp_path, '20261125', 23, where='daytar')
    assert not any(w.feed.iterdir())
    code, so, se, rows = w.run([('BTC', 23)])
    assert code == 0, se
    assert_all_equal(rows, 'BTC', 23, 1200)
    assert 'feed_v2_sealed_day=20261125.tar' in rows[0]['raw_source']
    assert 'recount 7 of 7 equal' in so.splitlines()


def test_known_example2b_hour_tar_member(tmp_path):
    """example 2b by shape: 20261031 BTC 12, no day tar, the hour tars 2026103112 and 2026103113"""
    w = dense_world(tmp_path, '20261031', 12, where='hourtar')
    assert not (w.archive / 'feed_v2_sealed_day=20261031.tar').exists()
    code, so, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    assert_all_equal(rows, 'BTC', 12, 1200)
    assert 'feed_v2_sealed_hour=2026103112.tar' in rows[0]['raw_source']


def test_known_example2c_no_union_no_raw_is_no_raw(tmp_path):
    """example 2c by shape: 20261022 BTC 12, no union file and no raw anywhere: NO_RAW, nothing compared"""
    w = World(tmp_path, '20261022')
    rng = random.Random(3)
    w.rows = gen_hour(rng, '20261022', 12, 'BTCUSDT')
    w.write_build(w.bins())
    code, so, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    assert len(rows) == 7
    for r in rows:
        assert r['status'] == 'NO_RAW'
        assert r['build_value'] is None and r['recount_value'] is None
        assert r['raw_source']
    assert item('BTC', 12, 'n') in so


def test_known_example3_not_built_refused(tmp_path):
    """example 3: 20261207 with no BUILT_20261207.ok (the PRICE part there all the same): refused, exit 3"""
    w = dense_world(tmp_path, '20261207', 12)
    (w.built / 'BUILT_20261207.ok').unlink()
    code, so, se, rows = w.run([('BTC', 12)])
    assert code == 3
    assert '20261207 not built: no BUILT_20261207.ok; nothing recounted' in [ln.strip() for ln in se.splitlines()]
    assert rows is None
    assert list(w.out.iterdir()) == []


def test_known_metadata_receipt(tmp_path):
    w = dense_world(tmp_path, '20261206', 12)
    sample = w.write_sample([('BTC', 12)])
    code, _, se = run_tool(w.args(sample))
    assert code == 0, se
    meta = read_meta(w.out_file())
    for k in META_KEYS:
        assert k in meta, k
    assert str(meta['day']) == '20261206'
    assert meta['sample_sha16'] == sha16_bytes(sample.read_bytes())
    assert str(meta['built_marker']).endswith('BUILT_20261206.ok')
    assert meta['price_index_sha16'] == w.price_sha
    assert int(meta['rows']) == 7 and int(meta['rows_equal']) == 7
    assert int(meta['rows_different']) == 0 and int(meta['rows_no_raw']) == 0
    assert float(meta['run_s']) >= 0


def test_known_columns_types_and_row_order(tmp_path):
    """rows sorted by coin, hour, then the fields n, px, hi, lo, tl, buy_usd, sell_usd; the sample order does not count"""
    w = World(tmp_path, '20261206')
    rng = random.Random(5)
    w.rows = (gen_hour(rng, w.day, 12, 'BTCUSDT') + gen_hour(rng, w.day, 13, 'BTCUSDT')
              + gen_hour(rng, w.day, 12, 'ETHUSDT') + gen_hour(rng, w.day, 13, 'ETHUSDT'))
    w.write_raw()
    w.write_build(w.bins())
    w.write_union(['BTC', 'ETH'])
    code, _, se, rows = w.run([('ETH', 12), ('BTC', 13), ('BTC', 12)])
    assert code == 0, se
    want = [item(c, h, f) for c, h in (('BTC', 12), ('BTC', 13), ('ETH', 12)) for f in FIELDS]
    assert [r['item'] for r in rows] == want
    schema = pq.ParquetFile(w.out_file()).schema_arrow
    assert tuple(schema.names) == COLUMNS
    for name in ('day', 'item', 'status', 'raw_source', 'reason'):
        assert pa.types.is_string(schema.field(name).type) or pa.types.is_large_string(schema.field(name).type)
    for name in ('build_value', 'recount_value', 'diff', 'first_build', 'first_recount'):
        assert schema.field(name).type == pa.float64(), name
    for name in ('bins_equal', 'first_diff_te'):
        assert schema.field(name).type == pa.int64(), name
    assert all(r['status'] == 'EQUAL' for r in rows)


def test_known_rerun_same_rows(tmp_path):
    w = dense_world(tmp_path, '20261206', 12, seed=8)
    sample = w.write_sample([('BTC', 12)])
    out2 = tmp_path / 'out2'
    out2.mkdir()
    assert run_tool(w.args(sample))[0] == 0
    assert run_tool(w.args(sample, out=out2))[0] == 0
    assert read_rows(w.out_file()) == read_rows(w.out_file(out=out2))


def test_known_inputs_stay_byte_identical(tmp_path):
    w = dense_world(tmp_path, '20261206', 12, seed=9)
    before = {k: files_sha(getattr(w, k)) for k in ('feed', 'archive', 'union_root', 'built', 'lab')}
    code, _, se, _ = w.run([('BTC', 12)])
    assert code == 0, se
    after = {k: files_sha(getattr(w, k)) for k in ('feed', 'archive', 'union_root', 'built', 'lab')}
    assert after == before
    assert [p.name for p in w.out.iterdir()] == ['RECOUNT_20261206.parquet']


def test_known_other_x_and_other_coins_left_out(tmp_path):
    """the raw holds INSURANCE_FUND rows and another coin inside the hour; a MARKET-only build is EQUAL"""
    w = dense_world(tmp_path, '20261206', 12, seed=10)
    assert any(r['X'] != 'MARKET' for r in w.rows)
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    assert_all_equal(rows, 'BTC', 12, 1200)


def test_known_raw_order_mac_before_tars(tmp_path):
    """the Mac day folder is read first: a wrong copy in the day tar and the hour tar is never read"""
    w = dense_world(tmp_path, '20261206', 12, seed=11)
    bad = [dict(r, p_m=PRICES[0][0], p_e=PRICES[0][1]) for r in w.rows]
    w.write_raw('daytar', rows=bad)
    w.write_raw('hourtar', rows=bad)
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    assert_all_equal(rows, 'BTC', 12, 1200)
    assert '.tar' not in rows[0]['raw_source']


def test_known_raw_order_day_tar_before_hour_tar(tmp_path):
    w = dense_world(tmp_path, '20261206', 12, seed=12, where='daytar')
    bad = [dict(r, p_m=PRICES[0][0], p_e=PRICES[0][1]) for r in w.rows]
    w.write_raw('hourtar', rows=bad)
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    assert_all_equal(rows, 'BTC', 12, 1200)
    assert 'feed_v2_sealed_day=20261206.tar' in rows[0]['raw_source']


def test_known_sparse_hour_counts_present_bins(tmp_path):
    """bins with no trade are on neither side: 600 bins of 1200 present, EQUAL with 600 on each side"""
    w = World(tmp_path, '20261206')
    w.rows = gen_hour(random.Random(13), w.day, 12, 'BTCUSDT', every_bin=False)
    w.write_raw()
    w.write_build(w.bins())
    w.write_union(['BTC'])
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    assert_all_equal(rows, 'BTC', 12, 600)


def test_known_tolerance_of_notionals(tmp_path):
    """buy_usd within 1e-9 relative is equal; 1e-6 relative is not; px one float step away is not"""
    w = dense_world(tmp_path, '20261206', 12, seed=14)
    te = hand(w, 12, 10, [(100, 990, 0, 1000, False, 'MARKET'), (200, 1010, 0, 2000, True, 'MARKET'),
                          (300, 1000, 0, 1500, False, 'MARKET')])
    w.write_raw()
    good = w.bins()
    good['BTC'][te]['buy'] *= 1 + 1e-12
    w.write_build(good)
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    assert_all_equal(rows, 'BTC', 12, 1200)
    for k, (field, change) in enumerate((('buy', lambda v: v * (1 + 1e-6)), ('px', lambda v: np.nextafter(v, 0.0)))):
        w2 = World(tmp_path / ('w%d' % k), w.day)
        w2.rows = w.rows
        w2.write_raw()
        w2.write_union(['BTC', 'ETH'])
        b = w2.bins()
        b['BTC'][te][field] = float(change(b['BTC'][te][field]))
        w2.write_build(b)
        code, _, se, rows = w2.run([('BTC', 12)])
        assert code == 0, se
        got = by_item(rows)
        name = 'buy_usd' if field == 'buy' else 'px'
        assert got[item('BTC', 12, name)]['status'] == 'DIFFERENT'
        assert got[item('BTC', 12, name)]['first_diff_te'] == te
        for f in FIELDS:
            if f != name:
                assert got[item('BTC', 12, f)]['status'] == 'EQUAL', f


# ---------------------------------------------------------------- the hour window and the guard day edge

def test_known_day_edge_hour23_reads_next_day_hour00(tmp_path):
    """hour 23 holds the bin ending at D+1 00:00 (from late receipts in D+1 hour 00); a trade at D+1 00:00:00.000
    exactly belongs to D+1 and is not counted"""
    day = '20261206'
    w = World(tmp_path, day)
    rng = random.Random(15)
    w.rows = gen_hour(rng, day, 23, 'BTCUSDT', late_share=0.3)
    end = day_ms(day) + 86_400_000
    w.rows.append(trade(day, 'BTCUSDT', end - 1, 7 * 10**9, delay=900))
    w.rows.append(trade(day, 'BTCUSDT', end, 7 * 10**9 + 1, pm=PRICES[5][0], pe=PRICES[5][1]))
    w.rows += gen_hour(rng, next_day(day), 0, 'BTCUSDT')
    assert any(r['file'] == (next_day(day), 0) and r['T'] < end for r in w.rows)
    w.write_raw()
    w.write_build(w.bins())
    w.write_union(['BTC'])
    code, _, se, rows = w.run([('BTC', 23)])
    assert code == 0, se
    assert_all_equal(rows, 'BTC', 23, 1200)


def test_known_day_edge_hour00_leaves_out_the_day_before(tmp_path):
    """hour 00 never asks for the bin ending at D 00:00: file 00 holds late receipts of D-1 23:59:5x"""
    day = '20261206'
    w = World(tmp_path, day)
    rng = random.Random(16)
    w.rows = gen_hour(rng, prev_day(day), 23, 'BTCUSDT', late_share=0.5) + gen_hour(rng, day, 0, 'BTCUSDT')
    assert any(r['file'] == (day, 0) and r['T'] < day_ms(day) for r in w.rows)
    w.write_raw()
    w.write_build(w.bins())
    w.write_union(['BTC'])
    code, _, se, rows = w.run([('BTC', 0)])
    assert code == 0, se
    assert_all_equal(rows, 'BTC', 0, 1200)


def test_cutoff_no_hour_file_past_hh_plus_1_is_read(tmp_path):
    """hour 23 reads D+1 hour 00 and no later file: a (planted) window trade filed in D+1 hour 01 is never read"""
    day = '20261206'
    w = World(tmp_path, day)
    w.rows = gen_hour(random.Random(17), day, 23, 'BTCUSDT') + gen_hour(random.Random(18), next_day(day), 0,
                                                                        'BTCUSDT')
    good = w.bins()
    planted = trade(day, 'BTCUSDT', day_ms(day) + 23 * HOUR_MS + 30_000, 8 * 10**9, delay=2 * HOUR_MS + 60_000)
    assert planted['file'] == (next_day(day), 1)
    w.rows.append(planted)
    w.write_raw()
    w.write_build(good)
    w.write_union(['BTC'])
    code, _, se, rows = w.run([('BTC', 23)])
    assert code == 0, se
    assert_all_equal(rows, 'BTC', 23, 1200)


def test_cutoff_hour_file_hh_minus_1_is_never_read(tmp_path):
    """hour 12 reads hour files 12 and 13 only: a (planted) window trade filed in hour file 11 is never read"""
    day = '20261206'
    w = World(tmp_path, day)
    w.rows = gen_hour(random.Random(19), day, 12, 'BTCUSDT') + gen_hour(random.Random(20), day, 11, 'BTCUSDT')
    good = w.bins()
    planted = trade(day, 'BTCUSDT', day_ms(day) + 12 * HOUR_MS + 30_000, 8 * 10**9, delay=-HOUR_MS)
    assert planted['file'] == (day, 11)
    w.rows.append(planted)
    w.write_raw()
    w.write_build(good)
    w.write_union(['BTC'])
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    assert_all_equal(rows, 'BTC', 12, 1200)


def test_known_build_bins_outside_the_hour_are_not_compared(tmp_path):
    """the build part holds the whole day; only the bins ending in (12:00, 13:00] are compared"""
    w = World(tmp_path, '20261206')
    rng = random.Random(21)
    w.rows = gen_hour(rng, w.day, 11, 'BTCUSDT') + gen_hour(rng, w.day, 12, 'BTCUSDT') + gen_hour(rng, w.day, 13,
                                                                                                  'BTCUSDT')
    w.write_raw()
    w.write_build(w.bins())
    w.write_union(['BTC'])
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    assert_all_equal(rows, 'BTC', 12, 1200)


# ---------------------------------------------------------------- planted inputs

def test_planted_price_changed_makes_exactly_its_bin_different(tmp_path):
    w = dense_world(tmp_path, '20261206', 12, seed=22)
    te = hand(w, 12, 600, [(100, 1000, 0, 1000, False, 'MARKET'), (200, 990, 0, 1000, False, 'MARKET'),
                           (300, 1010, 0, 1000, False, 'MARKET')])
    w.write_build(w.bins())
    w.rows = [dict(r, p_m=1500) if r['T'] * 1000 == te - 3_000_000 + 300_000 and r['symbol'] == 'BTCUSDT' else r
              for r in w.rows]
    w.write_raw()
    code, so, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    got = by_item(rows)
    for f in ('px', 'hi', 'buy_usd'):
        r = got[item('BTC', 12, f)]
        assert r['status'] == 'DIFFERENT', f
        assert r['bins_equal'] == 1199
        assert r['first_diff_te'] == te
        assert r['build_value'] == 1200 and r['recount_value'] == 1200 and r['diff'] == 0
    assert got[item('BTC', 12, 'px')]['first_build'] == 1010.0
    assert got[item('BTC', 12, 'px')]['first_recount'] == 1500.0
    assert got[item('BTC', 12, 'hi')]['first_recount'] == 1500.0
    buy = got[item('BTC', 12, 'buy_usd')]
    assert buy['first_build'] == pytest.approx(3000.0, rel=1e-9)
    assert buy['first_recount'] == pytest.approx(3490.0, rel=1e-9)
    for f in ('n', 'lo', 'tl', 'sell_usd'):
        assert got[item('BTC', 12, f)]['status'] == 'EQUAL', f
    assert item('BTC', 12, 'px') in so
    meta = read_meta(w.out_file())
    assert int(meta['rows_different']) == 3 and int(meta['rows_equal']) == 4


def test_planted_trade_removed_changes_n_in_its_bin(tmp_path):
    w = dense_world(tmp_path, '20261206', 12, seed=23)
    te = hand(w, 12, 700, [(100, 990, 0, 1000, False, 'MARKET'), (200, 1000, 0, 1000, False, 'MARKET'),
                           (300, 1010, 0, 1000, False, 'MARKET')])
    w.write_build(w.bins())
    w.rows = [r for r in w.rows if not (r['symbol'] == 'BTCUSDT' and r['T'] * 1000 == te - 3_000_000 + 200_000)]
    w.write_raw()
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    got = by_item(rows)
    n = got[item('BTC', 12, 'n')]
    assert n['status'] == 'DIFFERENT'
    assert n['first_diff_te'] == te and n['first_build'] == 3.0 and n['first_recount'] == 2.0
    assert n['bins_equal'] == 1199
    assert got[item('BTC', 12, 'buy_usd')]['status'] == 'DIFFERENT'
    for f in ('px', 'hi', 'lo', 'tl', 'sell_usd'):
        assert got[item('BTC', 12, f)]['status'] == 'EQUAL', f


def test_planted_build_counted_other_x_gets_that_reason(tmp_path):
    """a build that binned an INSURANCE_FUND trade differs in n there, and the row names the other X as reason"""
    w = dense_world(tmp_path, '20261206', 12, seed=24)
    te = hand(w, 12, 800, [(100, 990, 0, 1000, False, 'MARKET'), (200, 1000, 0, 1000, False, 'INSURANCE_FUND'),
                           (300, 1010, 0, 1000, False, 'MARKET')])
    w.write_raw()
    planted_t = (te - 3_000_000 + 200_000) // 1000
    wrong = [dict(r, X='MARKET') if (r['symbol'] == 'BTCUSDT' and r['T'] == planted_t) else r for r in w.rows]
    w.write_build(w.bins(wrong))
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    n = by_item(rows)[item('BTC', 12, 'n')]
    assert n['status'] == 'DIFFERENT'
    assert n['first_diff_te'] == te and n['first_build'] == 3.0 and n['first_recount'] == 2.0
    assert 'MARKET' in (n['reason'] or '')


def test_planted_bin_on_one_side_only_is_a_difference(tmp_path):
    w = World(tmp_path, '20261206')
    w.rows = gen_hour(random.Random(25), w.day, 12, 'BTCUSDT', every_bin=False)
    w.write_raw()
    w.write_union(['BTC'])
    b = w.bins()
    te = (day_ms(w.day) + 12 * HOUR_MS + 6 * BIN_MS) * 1000
    assert te not in b['BTC']
    b['BTC'][te] = {'n': 1, 'px': 1000.0, 'hi': 1000.0, 'lo': 1000.0, 'tl': te - 1_000_000, 'buy': 10.0, 'sell': 0.0}
    w.write_build(b)
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    for f in FIELDS:
        r = by_item(rows)[item('BTC', 12, f)]
        assert r['status'] == 'DIFFERENT', f
        assert r['build_value'] == 601 and r['recount_value'] == 600 and r['diff'] == -1
        assert r['first_diff_te'] == te
        assert r['reason'], f


def test_planted_union_names_another_root_gives_no_raw(tmp_path):
    w = dense_world(tmp_path, '20261206', 12, seed=26, union=False)
    w.write_union(['BTC', 'ETH'], root='tardis', decoy=True)
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    for r in rows:
        assert r['status'] == 'NO_RAW'
        assert r['build_value'] is None and r['recount_value'] is None
        assert r['raw_source']
    assert int(read_meta(w.out_file())['rows_no_raw']) == 7


def test_planted_union_missing_gives_no_raw_never_equal(tmp_path):
    w = dense_world(tmp_path, '20261206', 12, seed=27, union=False)
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    assert {r['status'] for r in rows} == {'NO_RAW'}
    assert all(r['raw_source'] for r in rows)


def test_planted_raw_missing_everywhere_gives_no_raw(tmp_path):
    w = World(tmp_path, '20261206')
    w.rows = gen_hour(random.Random(28), w.day, 12, 'BTCUSDT') + gen_hour(random.Random(29), w.day, 15, 'BTCUSDT')
    w.write_raw(skip={('20261206', 12), ('20261206', 13)})
    w.write_build(w.bins())
    w.write_union(['BTC'])
    code, so, se, rows = w.run([('BTC', 12), ('BTC', 15)])
    assert code == 0, se
    got = by_item(rows)
    for f in FIELDS:
        assert got[item('BTC', 12, f)]['status'] == 'NO_RAW'
        assert got[item('BTC', 12, f)]['build_value'] is None
    assert item('BTC', 12, 'n') in so
    assert_all_equal([r for r in rows if r['item'].startswith('BTC 15 ')], 'BTC', 15, 1200)
    assert 'recount 14 of 14 equal' not in so.splitlines()


def test_planted_held_back_day_refused(tmp_path):
    """a Days check reader that refuses the day: 'refused: held-back data', exit 3, nothing written"""
    w = dense_world(tmp_path, '20261206', 12, seed=30)
    fake = tmp_path / 'fake_code' / 'lab3'
    fake.mkdir(parents=True)
    for name in ('__init__.py', 'days.py', 'bins.py', 'write.py', 'law.py', 'asof.py'):
        src = LAB3_CODE / 'lab3' / name
        if src.is_file():
            (fake / name).write_text(src.read_text())
    with open(fake / 'days.py', 'a') as fh:
        fh.write('\n\ndef _held_back(self, *a, **k):\n    raise Refused("held back (test lab)")\n\n\n'
                 'Days._guard = _held_back\nDays._seal = _held_back\n')
    w.lab3_code = fake.parent
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 3
    assert 'refused: held-back data' in [ln.strip() for ln in se.splitlines()]
    assert rows is None
    assert list(w.out.iterdir()) == []


@pytest.mark.parametrize('bad', ['no_hour', 'hour_24', 'no_coin', 'no_file'])
def test_planted_bad_sample_exits_2(tmp_path, bad):
    w = dense_world(tmp_path, '20261206', 12, seed=31)
    p = tmp_path / 'bad.parquet'
    if bad == 'no_hour':
        pq.write_table(pa.table({'coin': ['BTC']}), p)
    elif bad == 'hour_24':
        pq.write_table(pa.table({'coin': ['BTC'], 'hour': pa.array([24], pa.int64())}), p)
    elif bad == 'no_coin':
        pq.write_table(pa.table({'hour': pa.array([12], pa.int64())}), p)
    code, _, _ = run_tool(w.args(p))
    assert code == 2
    assert list(w.out.iterdir()) == []


@pytest.mark.parametrize('drop', ['--day', '--quote', '--sample', '--built-root', '--lab-days', '--out'])
def test_planted_missing_argument_exits_2(tmp_path, drop):
    w = dense_world(tmp_path, '20261206', 12, seed=32)
    args = w.args(w.write_sample([('BTC', 12)]))
    i = args.index(drop)
    del args[i:i + 2]
    code, _, _ = run_tool(args)
    assert code == 2
    assert list(w.out.iterdir()) == []


def test_planted_existing_output_never_overwritten(tmp_path):
    w = dense_world(tmp_path, '20261206', 12, seed=33)
    sample = w.write_sample([('BTC', 12)])
    assert run_tool(w.args(sample))[0] == 0
    first = w.out_file().read_bytes()
    code, _, _ = run_tool(w.args(sample))
    assert code == 2
    assert w.out_file().read_bytes() == first


# ---------------------------------------------------------------- random inputs (hypothesis)

TRADES = st.lists(st.tuples(st.integers(0, HOUR_MS - 1), st.integers(0, len(PRICES) - 1), st.integers(1, 9999),
                            st.booleans(), st.sampled_from(['MARKET', 'MARKET', 'MARKET', 'INSURANCE_FUND']),
                            st.sampled_from([40, 40, 2500, 0])),
                  min_size=1, max_size=80)


@settings(max_examples=12, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(spec=TRADES, hour=st.sampled_from([0, 12, 23]), shuffle=st.randoms(use_true_random=False))
def test_property_correct_build_is_equal_whatever_the_trades_and_row_order(spec, hour, shuffle):
    """any trades, same-ms ties, late receipts, other X, rows in any order: a correct build is EQUAL, with the
    present bins of the hour counted on both sides"""
    assume(any(x == 'MARKET' for _, _, _, _, x, _ in spec))
    day = '20261206'
    with tempfile.TemporaryDirectory() as tmp:
        w = World(tmp, day)
        start = day_ms(day) + hour * HOUR_MS
        rows = []
        for k, (off, pi, qm, m, x, delay) in enumerate(sorted(spec)):
            pm, pe = PRICES[pi]
            rows.append(trade(day, 'BTCUSDT', start + off, 10**9 + k, pm, pe, qm, -3, m, x, delay))
        shuffle.shuffle(rows)
        w.rows = rows
        w.write_raw()
        b = w.bins()
        w.write_build(b)
        w.write_union(['BTC'])
        code, _, se, out = w.run([('BTC', hour)])
        assert code == 0, se
        assert_all_equal(out, 'BTC', hour, len(window(b['BTC'], day, hour)))


# ---------------------------------------------------------------- a recount by separate code

def expected_compare(build, raw, field):
    """this file's own bin-by-bin comparison: (bins_equal, first_diff_te, first_build, first_recount)"""
    name = BUILD_NAME[field]
    eq, first = 0, None
    for te in sorted(set(build) | set(raw)):
        a, b = build.get(te), raw.get(te)
        if a is not None and b is not None:
            x, y = a[name], b[name]
            same = abs(x - y) <= 1e-9 * max(abs(x), abs(y)) if name in ('buy', 'sell') else x == y
            if same:
                eq += 1
                continue
        if first is None:
            first = (te, None if a is None else float(a[name]), None if b is None else float(b[name]))
    return eq, first


@pytest.mark.parametrize('seed', [41, 42, 43])
def test_recount_random_faults_match_a_separate_comparison(tmp_path, seed):
    """random faults planted in the build (n, tl, px, hi, lo, buy, sell of random bins): the tool's bins_equal,
    first differing bin and both its values equal this file's own comparison"""
    rng = random.Random(seed)
    w = dense_world(tmp_path, '20261206', 12, seed=seed)
    raw = w.bins()
    build = {c: {te: dict(b) for te, b in bs.items()} for c, bs in raw.items()}
    hour_tes = sorted(window(raw['BTC'], '20261206', 12))
    for te in rng.sample(hour_tes, 6):
        b = build['BTC'][te]
        f = rng.choice(['n', 'tl', 'hi', 'lo', 'buy', 'sell', 'px'])
        if f == 'n':
            b['n'] += 1
        elif f == 'tl':
            b['tl'] = b['tl'] - 1000 if b['tl'] - 1000 >= te - 3_000_000 else b['tl'] + 1000
        elif f == 'hi':
            b['hi'] += 1.0
        elif f == 'lo':
            b['lo'] -= 1.0
        elif f == 'px':
            b['hi'] += 1.0
            b['px'] = b['hi']
        else:
            b[f] = b[f] * 1.01 + 1.0
    w.write_build(build)
    code, _, se, rows = w.run([('BTC', 12)])
    assert code == 0, se
    got = by_item(rows)
    bw, rw = window(build['BTC'], '20261206', 12), window(raw['BTC'], '20261206', 12)
    for f in FIELDS:
        eq, first = expected_compare(bw, rw, f)
        r = got[item('BTC', 12, f)]
        assert r['bins_equal'] == eq, f
        if first is None:
            assert r['status'] == 'EQUAL' and r['first_diff_te'] is None, f
        else:
            assert r['status'] == 'DIFFERENT', f
            assert r['first_diff_te'] == first[0], f
            assert r['first_build'] == pytest.approx(first[1], rel=1e-9), f
            assert r['first_recount'] == pytest.approx(first[2], rel=1e-9), f


# ---------------------------------------------------------------- speed

def test_speed_one_coin_hour_under_1s(tmp_path):
    w = dense_world(tmp_path, '20261206', 12, seed=50)
    sample = w.write_sample([('BTC', 12)])
    t0 = time.perf_counter()
    code, _, se = run_tool(w.args(sample))
    took = time.perf_counter() - t0
    assert code == 0, se
    assert took < 1.0, took


def test_speed_three_coins_three_hours_under_15s(tmp_path):
    day = '20261206'
    w = World(tmp_path, day)
    rng = random.Random(51)
    for coin in ('BTC', 'ETH', 'SOL'):
        for h in (0, 12, 13, 23):
            w.rows += gen_hour(rng, day, h, coin + 'USDT')
        w.rows += gen_hour(rng, next_day(day), 0, coin + 'USDT')
        w.rows += gen_hour(rng, day, 1, coin + 'USDT')
    w.write_raw()
    w.write_build(w.bins())
    w.write_union(['BTC', 'ETH', 'SOL'])
    sample = w.write_sample([(c, h) for c in ('BTC', 'ETH', 'SOL') for h in (0, 12, 23)])
    t0 = time.perf_counter()
    code, _, se = run_tool(w.args(sample))
    took = time.perf_counter() - t0
    assert code == 0, se
    assert took < 15.0, took
    rows = read_rows(w.out_file())
    assert len(rows) == 63 and {r['status'] for r in rows} == {'EQUAL'}
