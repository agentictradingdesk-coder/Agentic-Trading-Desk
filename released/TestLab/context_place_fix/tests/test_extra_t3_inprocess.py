"""T3 extra tests for context_place_fix (tester2, 2026-12-09): the T2 real runs are child processes the line count never
sees, so these run every function in-process: exact answers for the helpers, and main(argv) / run() on a small lab in a
temp folder read through a fake guard (the guard's calls as the tool uses them: COINS, ALLOWED_CD, open_numbers,
prices with bins in (a, b], path). The V0_1 lines table copies the real V0_1 CONTEXT.parquet schema."""
import json
import math
import os
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import context_place_fix as T

REAL_LINES = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE/CONTEXT_V0_1/coin=BTC/day=20260102/CONTEXT.parquet'
DAYS = ['2026-01-%02d' % d for d in range(1, 10)] + ['2026-01-11']  # 2026-01-10 refused: a gap inside the grid
NAMES = ['coin', 'market', 'BTC']
TFN = [w for w, *_ in T.TF]
ROWKEYS = ('net', 'rank', 'change', 'crank', 'erank') + T.STATS


def d0(day):
    return int(np.datetime64(day, 's').astype(np.int64))


# ---------------- naive recounts (loops) ----------------
def naive_stats(x, W, s, k):
    if k - W < 0:
        return None
    P = [x[j] for j in range(k - W, k + 1, s)]
    if not all(np.isfinite(v) for v in P):
        return None
    hi, lo, last = max(P), min(P), P[-1]
    fall = min(P[j] - max(P[:j + 1]) for j in range(len(P)))
    rise = max(P[j] - min(P[:j + 1]) for j in range(len(P)))
    steps = sum(abs(P[j] - P[j - 1]) for j in range(1, len(P)))
    return {'fall': fall, 'rise': rise, 'place': 100 * (last - lo) / (hi - lo) if hi > lo else np.nan,
            'newlows': float(sum(1 for j in range(1, len(P)) if P[j] < min(P[:j]))),
            'newhighs': float(sum(1 for j in range(1, len(P)) if P[j] > max(P[:j]))),
            'since_low': float((len(P) - 1 - max(j for j in range(len(P)) if P[j] == lo)) * s),
            'since_high': float((len(P) - 1 - max(j for j in range(len(P)) if P[j] == hi)) * s),
            'eff': abs(last - P[0]) / steps if steps > 0 else np.nan}


def same1(a, b, tol=1e-7):
    a, b = float(a), float(b)
    if np.isnan(a) or np.isnan(b):
        return np.isnan(a) and np.isnan(b)
    return abs(a - b) <= tol * max(1.0, abs(b))


def naive_roll_max(a, L):
    out = []
    for k in range(len(a)):
        w = a[k - L + 1:k + 1] if k - L + 1 >= 0 else None
        out.append(np.nan if w is None or not np.isfinite(w).all() else max(w))
    return np.array(out, float)


def eq(a, b, tol=1e-9):
    a, b = np.asarray(a, float), np.asarray(b, float)
    assert a.shape == b.shape
    assert (np.isnan(a) == np.isnan(b)).all(), (a, b)
    ok = ~np.isnan(a)
    assert np.allclose(a[ok], b[ok], rtol=tol, atol=tol), (a[ok], b[ok])


# ---------------- pure helpers ----------------
def test_extra_net_at_short_series_all_nan():
    eq(T.net_at(np.array([1.0, 2.0]), 2), [np.nan, np.nan])
    eq(T.net_at(np.array([1.0, 2.0, 5.0]), 2), [np.nan, np.nan, 4.0])


def test_extra_path_stats_chunks_match_naive(monkeypatch):
    monkeypatch.setattr(T, 'CHUNK', 7)
    rng = np.random.default_rng(5)
    x = np.round(np.cumsum(rng.normal(size=60)), 3)
    x[33] = np.nan
    out = T.path_stats_at(x, 6, 2, np.arange(60))
    for k in range(60):
        ref = naive_stats(x, 6, 2, k)
        for key in T.STATS:
            want = ref[key] if ref else np.nan
            eq([out[key][k]], [want])
        for key in ('newlows', 'newhighs', 'since_low', 'since_high'):
            assert out[key].dtype == np.float64


def test_extra_roll_max_naive():
    rng = np.random.default_rng(1)
    a = rng.normal(size=23)
    a[[4, 17]] = np.nan
    for L in (1, 2, 3, 5, 7, 23):
        eq(T.roll_max(a, L), naive_roll_max(a, L))
    eq(T.roll_max(a, 24), np.full(23, np.nan))
    eq(T.roll_max(np.array([-5.0, -3.0, -4.0]), 2), [np.nan, -3.0, -3.0])
    eq(T.roll_max(np.array([2.0, 1.0, 3.0, 0.0, 5.0, 4.0]), 3), [np.nan, np.nan, 3.0, 3.0, 5.0, 5.0])


def test_extra_place_3s_exact():
    hi = np.array([10.0, 12.0, 11.0, 15.0, 9.0])
    lo = np.array([8.0, 9.0, 7.0, 10.0, 8.0])
    cl = np.array([9.0, 10.0, 8.0, 14.0, 8.5])
    p = T.place_3s(hi, lo, cl, 1)
    # k=1: high 12, low 8, close 10 -> 50; k=2: 12, 7, 8 -> 20; k=3: 15 7 14 -> 87.5; k=4: 15 8 8.5 -> 100*0.5/7
    eq(p, [np.nan, 50.0, 20.0, 87.5, 100 * 0.5 / 7])
    flat = T.place_3s(np.array([5.0, 5.0]), np.array([5.0, 5.0]), np.array([5.0, 5.0]), 1)
    eq(flat, [np.nan, np.nan])
    eq(T.place_3s(hi, lo, np.array([9.0, np.nan, 8.0, 14.0, 8.5]), 1)[1:3], [np.nan, 20.0])
    eq(T.place_3s(np.array([10.0, np.nan, 11.0]), lo[:3], cl[:3], 1), [np.nan, np.nan, np.nan])


def naive_rank(start, data_days, x, win, days):
    x = np.round(np.asarray(x, float), 9)
    out = np.full(len(x), np.nan)
    for dd in days:
        n = len([p for p in data_days if dd - win <= p < dd])
        if n < 7:
            continue
        a = start[dd - win] if dd - win in start else max(0, start[dd] - win * 1440)
        ref = [v for v in x[a:start[dd]] if np.isfinite(v)]
        if not ref:
            continue
        for i in range(start[dd], start[dd] + 1440):
            if np.isfinite(x[i]):
                below = sum(1 for r in ref if r < x[i])
                same = sum(1 for r in ref if r == x[i])
                out[i] = 100 * (below + same / 2) / len(ref)
    return out


def test_extra_frozen_rank_naive():
    rng = np.random.default_rng(2)
    nd = 10
    start = {dn: (dn - 100) * 1440 for dn in range(100, 100 + nd)}
    x = np.round(rng.normal(size=nd * 1440), 1)
    x[1440 * 8 + 5] = np.nan
    data = set(range(100, 100 + nd)) - {103}
    for win in (3, 7, 8, 30):
        got = T.frozen_rank(start, data, x, win, list(range(100, 100 + nd)))
        want = naive_rank(start, data, x, win, list(range(100, 100 + nd)))
        eq(got, want)
    got = T.frozen_rank(start, set(range(100, 110)), x, 8, list(range(100, 110)))
    assert np.isnan(got[:1440 * 7]).all() and np.isfinite(got[1440 * 7:1440 * 8]).all()
    empty = T.frozen_rank(start, set(range(100, 110)), np.full(nd * 1440, np.nan), 8, list(range(100, 110)))
    assert np.isnan(empty).all()


def test_extra_ffill_residue_running():
    eq(T.ffill(np.array([np.nan, 1.0, np.nan, np.nan, 3.0, np.nan])), [np.nan, 1.0, 1.0, 1.0, 3.0, 3.0])
    v = np.array([np.nan, 1.0, 2.0, 3.0, np.nan, 5.0, 6.0])
    # residues of 3: (0, 3, 6) nan 3 6 -> nan 3 9; (1, 4) 1 nan -> 1 1; (2, 5) 2 5 -> 2 7
    eq(T.residue_path(v, 3), [np.nan, 1.0, 2.0, 3.0, 1.0, 7.0, 9.0])
    eq(T.running_sum(np.array([np.nan, np.nan, 2.0, np.nan, 3.0])), [np.nan, np.nan, 2.0, 2.0, 5.0])


def test_extra_words_exact():
    r = np.array([np.nan, 9.99, 10, 74.9, 75, 89.9, 90, 97.9, 98, 100])
    assert list(T.size_word(r)) == ['rank not known', 'unusually small', 'within usual', 'within usual', 'large', 'large',
                                    'very large', 'very large', 'huge', 'huge']
    m = np.array([np.nan, 0, 59, 60, 61, 1439, 1440, 1501, 2.7])
    assert list(T.ago(m)) == ['?', '0 min', '59 min', '1h 0m', '1h 1m', '23h 59m', '1d 0h', '1d 1h', '2 min']
    assert list(T.fmt(np.array([1.235, np.nan, -2.0]))) == ['1.24', '?', '-2.00']
    assert list(T.fmt(np.array([12.6, np.nan]), 0)) == ['13', '?']
    assert T.pct(np.array([0.0]))[0] == 0.0
    assert T.pct(np.array([100 * math.log(1.1)]))[0] == pytest.approx(10.0)
    assert list(T.cat('a', np.array(['x', 'y']), 1)) == ['ax1', 'ay1']


def test_extra_picture_text_exact():
    g = {'net': np.array([100 * math.log(1.05), -1.0, 0.0, np.nan]), 'rank': np.array([80.0, 5.0, np.nan, 50.0]),
         'change': np.array([2.0, 1.0, 0.0, 1.0]), 'crank': np.array([99.0, 50.0, 10.0, 1.0]),
         'eff': np.array([0.5, 0.1, np.nan, 0.2]), 'erank': np.array([75.0, 24.0, np.nan, 50.0]),
         'fall': np.array([-100 * math.log(1.02), 0.0, 0.0, 0.0]), 'rise': np.array([100 * math.log(1.03), 0.0, 0.0, 0.0]),
         'place': np.array([40.4, 0.0, np.nan, 1.0]), 'newlows': np.array([1.0, 2.0, 0.0, 0.0]),
         'newhighs': np.array([3.0, 0.0, 0.0, 0.0]), 'since_low': np.array([5.0, 61.0, np.nan, 0.0]),
         'since_high': np.array([1500.0, 0.0, np.nan, 0.0])}
    txt, cls = T.picture_text('1h', g)
    assert txt[0] == ('1h: up 5.00%, large (rank 80); building 2.00 points (huge); clean (eff 0.50, rank 75); '
                      'deepest fall -1.96%, highest rise 3.00%; now at 40% of the range; 1 new lows, 3 new highs; '
                      'low 5 min ago, high 1d 1h ago')
    assert txt[1].startswith('1h: down -1.00%, unusually small (rank 5); fading 1.00 points (within usual); choppy')
    assert 'low 1h 1m ago' in txt[1]
    assert txt[2].startswith('1h: flat 0.00%, rank not known (rank ?); building 0.00 points (within usual); inside not ranked')
    assert 'usual inside' not in txt[0]
    assert txt[3] == '1h: not known (window not complete)'
    assert list(cls) == ['large', 'unusually small', 'rank not known', 'not known']
    txt2, _ = T.picture_text('4h', {**g, 'erank': np.array([74.9, 25.0, 50.0, 50.0])})
    assert 'usual inside (eff' in txt2[0] and 'usual inside (eff' in txt2[1]


def test_extra_d0_and_grid():
    assert T.d0_of('2026-01-02') == 1767312000
    g = T.Grid(['2026-01-01', '2026-01-03'])
    assert g.g0 == d0('2026-01-01') + 60
    assert g.n == 3 * 1440
    assert g.t[0] == g.g0 and g.t[-1] == d0('2026-01-03') + 86400 and g.t.dtype == np.int64
    dn = d0('2026-01-01') // 86400
    assert g.dayno == [dn, dn + 2]
    assert g.start == {dn: 0, dn + 1: 1440, dn + 2: 2880}
    assert list(g.rows) == list(range(1440)) + list(range(2880, 4320))
    x = np.full(g.n, np.nan)
    t = np.array([g.g0, g.g0, g.g0 + 30, g.g0 - 60, g.t[-1], g.t[-1] + 60, g.g0 + 120], np.int64)
    g.put(t, np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]), x)
    assert x[0] == 1.0 and x[2] == 7.0 and x[-1] == 5.0
    assert np.isfinite(x).sum() == 3


# ---------------- settings and guard ----------------
def write_settings(folder, S):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'settings.json').write_text(json.dumps(S))


def test_extra_read_settings(tmp_path, monkeypatch):
    monkeypatch.setattr(T, 'ONE', T.ONE)
    monkeypatch.setattr(T, 'NUM', T.NUM)
    monkeypatch.setattr(T, 'SRC', tmp_path / 'none')
    with pytest.raises(T.Refused, match='settings settings.json'):
        T.read_settings()
    src = tmp_path / 'src'
    monkeypatch.setattr(T, 'SRC', src)
    src.mkdir()
    (src / 'settings.json').write_text('{not json')
    with pytest.raises(T.Refused, match='settings settings.json'):
        T.read_settings()
    write_settings(src, {'guard_dir': str(tmp_path)})
    with pytest.raises(T.Refused, match='settings key one_place missing or not a folder'):
        T.read_settings()
    write_settings(src, {'guard_dir': str(tmp_path / 'nope'), 'one_place': str(tmp_path)})
    with pytest.raises(T.Refused, match='settings key guard_dir missing or not a folder'):
        T.read_settings()
    write_settings(src, {'guard_dir': 5, 'one_place': str(tmp_path)})
    with pytest.raises(T.Refused, match='guard_dir'):
        T.read_settings()
    write_settings(src, {'guard_dir': str(tmp_path), 'one_place': str(tmp_path)})
    S = T.read_settings()
    assert S['one_place'] == str(tmp_path)
    assert T.ONE == str(tmp_path) and T.NUM == str(tmp_path) + '/numbers'


def test_extra_load_guard(tmp_path, monkeypatch):
    fake = types.ModuleType('guard_v9g')
    monkeypatch.setitem(sys.modules, 'guard_v9g', fake)
    monkeypatch.setattr(sys, 'path', list(sys.path))
    assert T.load_guard(str(tmp_path)) is fake
    assert sys.path[0] == str(tmp_path)
    n = len(sys.path)
    T.load_guard(str(tmp_path))
    assert len(sys.path) == n


# ---------------- a small lab and a fake guard ----------------
def price_at(tb):
    tb = np.asarray(tb, float)
    p = 100 + 5 * np.sin(tb / 20000.0) + 0.7 * np.sin(tb / 97.0) + 0.2 * np.cos(tb / 7.0)
    p[(np.asarray(tb, np.int64) % 997) == 0] = np.nan
    return p


class Lab:
    """the stores of a small lab in tmp_path; files read through the fake guard below"""

    def __init__(self, root, coins_dim2):
        self.root = root
        self.one = str(root / 'ONE')
        self.num = self.one + '/numbers'
        os.makedirs(self.num, exist_ok=True)
        self.files = {}
        self.schema = pq.ParquetFile(REAL_LINES).schema_arrow
        rng = np.random.default_rng(9)
        for coin in ('BTC', 'ETH'):
            t = np.concatenate([d0(d) + 60 * np.arange(1, 1441) for d in DAYS]).astype(np.int64)
            mid = 100 * np.exp(np.cumsum(rng.normal(scale=1e-3, size=len(t))))
            keep = rng.random(len(t)) > 0.05
            self.files['%s/MID_%s.parquet' % (self.num, coin)] = {'t': t[keep], 'mid': mid[keep]}
            v15 = rng.normal(size=len(t))
            v15[rng.random(len(t)) < 0.03] = np.nan
            col = 'market_ex.v15' if coin in coins_dim2 else 'market.v15'
            name = 'NUM_%s_dim2_coin_vs_market' % coin if coin in coins_dim2 else 'NUM_%s_price_words' % coin
            self.files['%s/%s.parquet' % (self.num, name)] = {'t': t, col: v15}
            if coin in coins_dim2:
                Path('%s/%s.parquet' % (self.num, name)).touch()
            v1 = rng.normal(size=len(t))
            v1[:30] = np.nan
            self.files['%s/NUM_%s_dim3_market.parquet' % (self.num, coin)] = {'t': t, 'btc.v1': v1}
            cols = ['t'] + ['%s_%s_%s' % (nm, w, k) for nm in NAMES for w in TFN for k in ROWKEYS]
            v01 = '%s/CONTEXT_V0_1/%s/price_picture.parquet' % (self.num, coin)
            os.makedirs(os.path.dirname(v01), exist_ok=True)
            Path(v01).touch()
            self.files[v01] = {c: (t if c == 't' else np.zeros(len(t))) for c in cols}
            for day in DAYS:
                self.write_old_lines(coin, day)

    def write_old_lines(self, coin, day):
        n = 6
        dims = ['price picture'] * 3 + ['volatility'] * 3
        val = {'dim': dims, 'edition': ['CONTEXT_V0_1'] * n, 'text': ['old %d' % i for i in range(n)],
               'column': ['coin'] * n, 'window': ['1h'] * n}
        arrays = []
        for f in self.schema:
            if f.name in val:
                arrays.append(pa.array(val[f.name], type=f.type))
            elif pa.types.is_integer(f.type):
                arrays.append(pa.array([d0(day) + 60] * n, type=f.type))
            elif pa.types.is_floating(f.type):
                arrays.append(pa.array([0.0] * n, type=f.type))
            elif pa.types.is_string(f.type) or pa.types.is_large_string(f.type):
                arrays.append(pa.array(['x'] * n, type=f.type))
            else:
                arrays.append(pa.nulls(n, type=f.type))
        out = '%s/CONTEXT_V0_1/coin=%s/day=%s' % (self.one, coin, day.replace('-', ''))
        os.makedirs(out, exist_ok=True)
        pq.write_table(pa.table(arrays, schema=self.schema), out + '/CONTEXT.parquet')

    def guard(self):
        G = types.ModuleType('guard_v9g')
        G.COINS = ('BTC', 'ETH')
        G.ALLOWED_CD = {(c, d) for c in ('BTC', 'ETH') for d in DAYS}
        G.calls = []

        def open_numbers(f, coin, day, columns):
            assert (coin, day) in G.ALLOWED_CD
            data = self.files[f]
            t = data['t']
            m = (t > d0(day)) & (t <= d0(day) + 86400)
            cols = list(data) if columns is None else columns
            return pd.DataFrame({c: data[c][m] for c in cols})

        def prices(coin, a, b):
            G.calls.append((coin, a, b))
            tb = np.arange(a + 3, b + 1, 3, dtype=np.int64)
            return tb, price_at(tb)

        def path(coin, day, table):
            return '%s/TABLE/coin=%s/day=%s/%s.parquet' % (self.root, coin, day.replace('-', ''), table)

        G.open_numbers, G.prices, G.path = open_numbers, prices, path
        return G


@pytest.fixture(scope='module')
def lab(tmp_path_factory):
    root = tmp_path_factory.mktemp('lab')
    L = Lab(root, coins_dim2=('BTC',))
    G = L.guard()
    mp = pytest.MonkeyPatch()
    src = root / 'src'
    write_settings(src, {'guard_dir': str(root), 'one_place': L.one})
    mp.setattr(T, 'SRC', src)
    mp.setattr(T, 'HOME', root)
    mp.setattr(T, 'ONE', T.ONE)
    mp.setattr(T, 'NUM', T.NUM)
    mp.setitem(sys.modules, 'guard_v9g', G)
    mp.setattr(sys, 'path', list(sys.path))
    # a stale link temp file from an earlier broken run must be replaced
    stale = G.path('BTC', DAYS[0], 'CONTEXT') + '.link.tmp'
    os.makedirs(os.path.dirname(stale), exist_ok=True)
    Path(stale).touch()
    codes = {c: T.main([c]) for c in ('BTC', 'ETH')}
    yield L, G, codes
    mp.undo()


def receipts(root):
    pf = pq.ParquetFile(str(root / 'receipts' / 'receipts.parquet'))
    return pf.read(columns=pf.schema_arrow.names).to_pylist()


def numbers(L, coin):
    pf = pq.ParquetFile('%s/CONTEXT_V0_2/%s/price_picture.parquet' % (L.num, coin))
    return pf.schema_arrow, pf.read(columns=pf.schema_arrow.names).to_pydict()


def test_extra_main_runs_both_coins(lab):
    L, G, codes = lab
    assert codes == {'BTC': 0, 'ETH': 0}
    rows = receipts(L.root)[:2]  # the fixture's two runs come first, whatever test order
    for r, coin in zip(rows, ('BTC', 'ETH'), strict=True):
        assert r['result'] == 'done' and r['coin'] == coin and r['edition'] == 'CONTEXT_V0_2'
        assert r['tool'] == 'context_place_fix' and r['lag_check'] == T.LAG_CHECK
        assert r['days_written'] == str(len(DAYS))
        assert r['rows_written'] == str(len(DAYS) * 1440)
        assert r['table_links'] == 'TABLE CONTEXT linked to CONTEXT_V0_2 for 10 days (20260101 .. 20260111)'
        assert r['v01_unchanged'] == 'True' and r['v01_before'] == r['v01_after']
        assert r['numbers_file'] == '%s/CONTEXT_V0_2/%s/price_picture.parquet' % (L.num, coin)
        assert r['command'].startswith('python -B')
        assert r['started_utc'].endswith('Z') and r['finished_utc'].endswith('Z') and float(r['run_s']) >= 0
        assert r.get('reason') is None


def test_extra_prices_read_per_run_of_days(lab):
    _, G, _ = lab
    a, b = d0('2026-01-01'), d0('2026-01-09')
    assert G.calls == [('BTC', a, b + 86400), ('BTC', d0('2026-01-11'), d0('2026-01-11') + 86400),
                       ('ETH', a, b + 86400), ('ETH', d0('2026-01-11'), d0('2026-01-11') + 86400)]


def grid_and_paths(L, coin, dim2):
    g = T.Grid(DAYS)
    t = g.t
    x = {}
    for key, col in (('MID_%s' % coin, 'mid'),
                     ('NUM_%s_dim2_coin_vs_market' % coin if dim2 else 'NUM_%s_price_words' % coin,
                      'market_ex.v15' if dim2 else 'market.v15'),
                     ('NUM_%s_dim3_market' % coin, 'btc.v1')):
        d = L.files['%s/%s.parquet' % (L.num, key)]
        v = np.full(len(t), np.nan)
        v[np.searchsorted(t, d['t'])] = d[col]
        x[col] = v
    mid = x['mid'].copy()
    for j in range(1, len(mid)):
        if np.isnan(mid[j]):
            mid[j] = mid[j - 1]
    m15 = x['market_ex.v15' if dim2 else 'market.v15']
    mk = np.full(len(t), np.nan)
    acc, seen = [0.0] * 15, [False] * 15
    for j in range(len(t)):
        if np.isfinite(m15[j]):
            acc[j % 15] += m15[j]  # sequential sum: a flat stretch keeps the same float, so ties stay ties
            seen[j % 15] = True
        if seen[j % 15]:
            mk[j] = acc[j % 15]
    b1 = x['btc.v1']
    bt = np.where(np.cumsum(np.isfinite(b1)) > 0, np.cumsum(np.nan_to_num(b1)), np.nan)
    return g, {'coin': 100 * np.log(mid), 'market': mk, 'BTC': bt}


def minute_px(g):
    hi, lo, cl = (np.full(g.n, np.nan) for _ in range(3))
    for i, t in enumerate(g.t):
        if (t - 60) // 86400 * 86400 == d0('2026-01-10'):
            continue
        p = price_at(np.arange(t - 57, t + 1, 3))
        if np.isfinite(p).any():
            hi[i], lo[i] = np.nanmax(p), np.nanmin(p)
        cl[i] = p[-1]
    return hi, lo, cl


@pytest.mark.parametrize('coin,dim2', [('BTC', True), ('ETH', False)])
def test_extra_numbers_recount(lab, coin, dim2):
    L, _, _ = lab
    schema, N = numbers(L, coin)
    assert schema.field('t').type == pa.int64()
    assert all(schema.field(c).type == pa.float64() for c in schema.names if c != 't')
    assert schema.names == list(L.files['%s/CONTEXT_V0_1/%s/price_picture.parquet' % (L.num, coin)])
    g, X = grid_and_paths(L, coin, dim2)
    hi, lo, cl = minute_px(g)
    t = np.asarray(N['t'])
    assert list(t) == list(g.t[g.rows])
    rng = np.random.default_rng(4)
    picks = sorted(set(rng.choice(len(t), 25, replace=False).tolist()) | {0, len(t) - 1, 8 * 1440, 9 * 1440})
    for nm in NAMES:
        x = X[nm]
        for w, W, s, sp, _ in T.TF:
            s2 = max(s, 15) if nm == 'market' else s
            for i in picks:
                k = int(g.rows[i])
                ref = naive_stats(x, W, s2, k)
                net = x[k] - x[k - W] if k >= W else np.nan
                ch = net - (x[k - sp] - x[k - sp - W]) if k - sp >= W else np.nan
                eq([N['%s_%s_net' % (nm, w)][i]], [net], 1e-7)
                eq([N['%s_%s_change' % (nm, w)][i]], [ch], 1e-7)
                for key in T.STATS:
                    if key == 'place' and nm == 'coin':
                        H, Lo = hi[k - W:k + 1], lo[k - W:k + 1]
                        ok = k >= W and np.isfinite(H).all() and np.isfinite(Lo).all() and np.isfinite(cl[k])
                        want = 100 * (cl[k] - Lo.min()) / (H.max() - Lo.min()) if ok and H.max() > Lo.min() else np.nan
                    else:
                        want = ref[key] if ref else np.nan
                    assert same1(N['%s_%s_%s' % (nm, w, key)][i], want), (nm, w, key, i, N['%s_%s_%s' % (nm, w, key)][i], want)
    for key in ('rank', 'crank', 'erank'):
        r = np.asarray(N['coin_1h_%s' % key], float)
        assert np.isnan(r[:7 * 1440]).all(), key
        assert np.isfinite(r[8 * 1440:]).mean() > 0.9, key
        assert ((r[np.isfinite(r)] >= 0) & (r[np.isfinite(r)] <= 100)).all()


def test_extra_ranks_recount(lab):
    L, _, _ = lab
    _, N = numbers(L, 'BTC')
    g, X = grid_and_paths(L, 'BTC', True)
    data = set(g.dayno)
    net = np.full(g.n, np.nan)
    net[60:] = X['coin'][60:] - X['coin'][:-60]
    ch = net - np.r_[np.full(15, np.nan), net[:-15]]
    eff = np.full(g.n, np.nan)
    eff[g.rows] = N['coin_1h_eff']
    for key, v in (('rank', np.abs(net)), ('crank', np.abs(ch)), ('erank', eff)):
        want = naive_rank(g.start, data, v, 30, g.dayno)[g.rows]
        got = np.asarray(N['coin_1h_%s' % key], float)
        eq(got[8 * 1440:8 * 1440 + 200], want[8 * 1440:8 * 1440 + 200], 1e-7)
        eq(got[-200:], want[-200:], 1e-7)


def test_extra_lines_written_and_linked(lab):
    L, G, _ = lab
    _, N = numbers(L, 'BTC')
    for coin in ('BTC', 'ETH'):
        for day in DAYS:
            d8 = day.replace('-', '')
            f = '%s/CONTEXT_V0_2/coin=%s/day=%s/CONTEXT.parquet' % (L.one, coin, d8)
            tab = G.path(coin, day, 'CONTEXT')
            assert os.path.islink(tab) and os.readlink(tab) == f
            assert not os.path.lexists(tab + '.link.tmp') and not os.path.exists(f + '.tmp')
            pf = pq.ParquetFile(f)
            assert pf.schema_arrow == L.schema
            rows = pf.read(columns=L.schema.names).to_pylist()
            pic = [r for r in rows if r['dim'] == 'price picture']
            rest = [r for r in rows if r['dim'] != 'price picture']
            assert len(pic) == 3 * 5 * 1440 and len(rest) == 3
            assert rows[len(pic):] == rest
            assert [r['text'] for r in rest] == ['old 3', 'old 4', 'old 5']
            assert {r['edition'] for r in rows} == {'CONTEXT_V0_2'}
            assert {r['source_file'] for r in pic} == {'numbers/CONTEXT_V0_2/%s/price_picture.parquet' % coin}
            assert {(r['column'], r['label']) for r in pic} == {('coin', 'coin price'), ('market', 'market (other coins)'),
                                                               ('BTC', 'BTC')}
            assert {r['window'] for r in pic} == set(TFN)
            for c, v in (('part', 'INTO'), ('tool', 'context'), ('offset', -1), ('availability', 'SHOWN_UNPROVEN'),
                         ('causal', 'UNPROVEN')):
                if c in L.schema.names:
                    assert {r[c] for r in pic} == {v}, c
            assert pic[0]['minute_t'] == d0(day) + 60 and pic[1439]['minute_t'] == d0(day) + 86400
            assert all(r['row_t'] == r['minute_t'] for r in pic if 'row_t' in r)
            assert [r['window'] for r in pic[::1440]] == TFN * 3
            assert [r['column'] for r in pic[::1440 * 5]] == NAMES
    i = 8 * 1440 + 725
    rows = pq.ParquetFile('%s/CONTEXT_V0_2/coin=BTC/day=20260109/CONTEXT.parquet' % L.one).read(
        columns=['minute_t', 'column', 'window', 'text', 'class']).to_pylist()
    r = [r for r in rows if r['minute_t'] == N['t'][i] and r['column'] == 'coin' and r['window'] == '1h'][0]
    g = {k: np.array([N['coin_1h_%s' % k][i]]) for k in ROWKEYS}
    txt, cls = T.picture_text('1h', g)
    assert r['text'] == txt[0] and r['class'] == cls[0]
    assert ('now at %.0f%% of the range' % N['coin_1h_place'][i]) in r['text']


def test_extra_main_refusals(lab, capsys):
    L, _, _ = lab
    n0 = len(receipts(L.root))
    assert T.main([]) == 2
    assert T.main(['BTC', 'ETH']) == 2
    assert T.main(['DOGE']) == 2
    err = capsys.readouterr().err
    assert 'REFUSED: one argument: the coin' in err and 'REFUSED: coin not one of guard_v9g.COINS' in err
    rows = receipts(L.root)[n0:]
    assert [r['result'] for r in rows] == ['refused'] * 3
    assert [r['rows_written'] for r in rows] == ['0'] * 3
    assert [r['coin'] for r in rows] == ['', 'BTC', 'DOGE']
    assert not os.path.exists('%s/CONTEXT_V0_2/DOGE' % L.num)


def test_extra_main_failed_read_exit_3(lab, capsys, monkeypatch):
    L, G, _ = lab
    n0 = len(receipts(L.root))
    G2 = types.ModuleType('guard_v9g')
    G2.COINS, G2.ALLOWED_CD = ('XRP',), {('XRP', '2026-01-01')}
    monkeypatch.setitem(sys.modules, 'guard_v9g', G2)
    assert T.main(['XRP']) == 3
    r = receipts(L.root)[n0]
    assert r['result'] == 'failed' and r['reason'].startswith('FileNotFoundError: ')
    assert 'REFUSED: FileNotFoundError' in capsys.readouterr().err


def test_extra_main_reads_sys_argv(lab, monkeypatch):
    L, _, _ = lab
    n0 = len(receipts(L.root))
    monkeypatch.setattr(sys, 'argv', ['context_place_fix.py'])
    assert T.main() == 2
    r = receipts(L.root)[n0]
    assert r['command'] == 'python -B context_place_fix.py' and r['coin'] == ''


def test_extra_receipt_union_of_keys(tmp_path, monkeypatch):
    monkeypatch.setattr(T, 'HOME', tmp_path)
    T.write_receipt({'a': 1, 'b': None})
    T.write_receipt({'b': 2.5, 'c': 'x'})
    rows = receipts(tmp_path)
    assert rows == [{'a': '1', 'b': None, 'c': None}, {'a': None, 'b': '2.5', 'c': 'x'}]
    assert not os.path.exists(str(tmp_path / 'receipts' / 'receipts.parquet') + '.tmp')
