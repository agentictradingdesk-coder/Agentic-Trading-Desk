"""T2 tests for context_place_fix (tester2, 2026-12-09), written before the code from ASK.md, SCOPE.md, ARCHITECTURE.md,
decisions.toml and rulings 1-4; never from src/.
Window W at step s ending AT minute k: path points x[k-W], x[k-W+s], ..., x[k]; net = x[k] - x[k-W] (decisions 1-2).
The coin path is 100 * log(mid), mid forward-filled, as context_v0_1.load builds it (ASK.md Never recompute).
Real tests run the one command (python -B src/context_place_fix.py <COIN>) on the real stores and read the outputs through guard_v9g.
Ruling 5 (context_place_fix_5.md): coin_<w>_place takes its range from 3-second prices (G.prices): high = max of the minute highs,
low = min of the minute lows over every minute of the window (minutes t-W .. t, ruling 3), close = last 3-second price of minute t.
The other stats keep the path method on minute closes. So the real coin place is recounted from G.prices, the rest from MID."""
import os
import sys
import time
import subprocess

import numpy as np
import pyarrow.parquet as pq
import pytest
from hypothesis import given, settings, strategies as st

try:
    import context_place_fix as T
except ImportError:
    T = None

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HOME, 'src', 'context_place_fix.py')
GUARD_DIR = '${HOME_DIR}/volat_release/TestLab/day_guard/current/src'
ONE = '${DATA_DRIVE}/LAB_DATA/ONE_PLACE'
NUM = ONE + '/numbers'
TF = (('1h', 60, 1), ('4h', 240, 5), ('24h', 1440, 15), ('3d', 4320, 60), ('7d', 10080, 60))
STATS = ('fall', 'rise', 'place', 'newlows', 'newhighs', 'since_low', 'since_high', 'eff')
EX1_DAY = '2026-01-02'
EX1 = {'12:04': 17.6, '12:05': 30.9, '12:06': 28.5}   # ASK.md Example 1 (Sleuth), ruling 7c: a check within 2.5 points
RUNS = {}


def tool():
    assert T is not None, 'no code: src/context_place_fix.py cannot be imported'
    return T


def guard():
    if GUARD_DIR not in sys.path:
        sys.path.insert(0, GUARD_DIR)
    import guard_v9g
    return guard_v9g


def u(day, hhmm='00:00'):
    """unix seconds of a UTC day 'YYYY-MM-DD' and 'HH:MM'"""
    y, m, d = (int(v) for v in day.split('-'))
    hh, mm = (int(v) for v in hhmm.split(':'))
    return int(np.datetime64('%04d-%02d-%02dT%02d:%02d' % (y, m, d, hh, mm), 's').astype(np.int64))


def day_of(t0):
    return str(np.datetime64(int(t0), 's').astype('datetime64[D]'))


# ---------------- the naive recount (separate code, a loop per minute) ----------------
def naive(x, W, s, k):
    """all stats of the window ending AT k, by plain loops; None when not complete"""
    if k - W < 0:
        return None
    P = [x[j] for j in range(k - W, k + 1, s)]
    if not all(np.isfinite(v) for v in P):
        return None
    hi, lo, last = max(P), min(P), P[-1]
    fall, rise, newl, newh = 0.0, 0.0, 0, 0
    for j in range(len(P)):
        fall = min(fall, P[j] - max(P[:j + 1]))
        rise = max(rise, P[j] - min(P[:j + 1]))
        if j and P[j] < min(P[:j]):
            newl += 1
        if j and P[j] > max(P[:j]):
            newh += 1
    jl = max(j for j in range(len(P)) if P[j] == lo)
    jh = max(j for j in range(len(P)) if P[j] == hi)
    steps = sum(abs(P[j] - P[j - 1]) for j in range(1, len(P)))
    return {'fall': fall, 'rise': rise, 'place': 100 * (last - lo) / (hi - lo) if hi > lo else np.nan,
            'newlows': float(newl), 'newhighs': float(newh), 'since_low': float((len(P) - 1 - jl) * s),
            'since_high': float((len(P) - 1 - jh) * s), 'eff': abs(last - P[0]) / steps if steps > 0 else np.nan}


def same(a, b, tol=1e-9):
    a, b = float(a), float(b)
    if np.isnan(a) or np.isnan(b):
        return np.isnan(a) and np.isnan(b)
    return abs(a - b) <= tol * max(1.0, abs(b))


def stats(x, W, s, rows=None):
    x = np.asarray(x, float)
    rows = np.arange(len(x)) if rows is None else np.asarray(rows)
    return tool().path_stats_at(x, W, s, rows)


# ---------------- known answers (in-process, small hand cases) ----------------
def test_known_place_window_ends_at_k():
    out = stats([0.0, 1.0, 2.0, 3.0, 10.0, 4.0], 3, 1)
    # k=5: points x[2..5] = 2 3 10 4 -> 100 * (4 - 2) / (10 - 2) = 25 (V0_1, ending at k-1, would give 100)
    assert out['place'][5] == pytest.approx(25.0)
    # k=3: points x[0..3] = 0 1 2 3 -> 100; k=2: window not complete -> NaN
    assert out['place'][3] == pytest.approx(100.0)
    assert np.isnan(out['place'][2])


def test_known_all_stats_one_window():
    out = stats([5.0, 3.0, 4.0, 1.0, 2.0, 6.0, 2.0], 4, 1)
    # k=6: points x[2..6] = 4 1 2 6 2
    assert out['fall'][6] == pytest.approx(-4.0)
    assert out['rise'][6] == pytest.approx(5.0)
    assert out['place'][6] == pytest.approx(20.0)
    assert out['newlows'][6] == pytest.approx(1.0)
    assert out['newhighs'][6] == pytest.approx(1.0)
    assert out['since_low'][6] == pytest.approx(3.0)
    assert out['since_high'][6] == pytest.approx(1.0)
    assert out['eff'][6] == pytest.approx(2.0 / 12.0)


def test_known_step_points():
    x = np.arange(21, dtype=float)
    x[15] = 100.0
    out = stats(x, 10, 5)
    # k=20 at step 5: points x[10], x[15], x[20] = 10 100 20 -> place 100 * 10 / 90, high 5 minutes ago
    assert out['place'][20] == pytest.approx(100 * 10 / 90)
    assert out['since_high'][20] == pytest.approx(5.0)
    # k=19: points x[9], x[14], x[19] -> the 100 at 15 is not a point
    assert out['place'][19] == pytest.approx(100.0)


def test_known_net_ends_at_k():
    net = np.asarray(tool().net_at(np.array([1.0, 2.0, 4.0, 8.0, 16.0]), 2), float)
    assert np.isnan(net[0]) and np.isnan(net[1])
    assert list(net[2:]) == pytest.approx([3.0, 6.0, 12.0])


def test_known_rows_subset():
    x = np.array([0.0, 1.0, 2.0, 3.0, 10.0, 4.0])
    out = stats(x, 3, 1, rows=np.array([5, 3]))
    assert out['place'][0] == pytest.approx(25.0)
    assert out['place'][1] == pytest.approx(100.0)


# ---------------- planted inputs (in-process) ----------------
def test_planted_nan_inside_window_gives_nan():
    out = stats([1.0, 2.0, np.nan, 4.0, 5.0, 6.0], 2, 1)
    for k in (2, 3, 4):
        assert np.isnan(out['place'][k]), k
        assert np.isnan(out['fall'][k]), k
    assert out['place'][5] == pytest.approx(100.0)


def test_planted_flat_window_place_nan_not_zero():
    out = stats([3.0, 3.0, 3.0, 3.0], 2, 1)
    assert np.isnan(out['place'][3])
    assert np.isnan(out['eff'][3])
    assert out['fall'][3] == 0.0 and out['rise'][3] == 0.0


def test_planted_v01_lag_is_caught():
    """the V0_1 fault (window ending at k-1) differs from the tool; the check that compares to the recount catches it"""
    rng = np.random.default_rng(7)
    x = np.cumsum(rng.normal(size=400))
    out = stats(x, 60, 1)
    lagged = np.r_[np.nan, out['place'][:-1]]
    truth = np.array([naive(x, 60, 1, k)['place'] if naive(x, 60, 1, k) else np.nan for k in range(len(x))])
    ok = np.isfinite(truth) & np.isfinite(lagged)
    assert np.allclose(out['place'][ok], truth[ok])
    assert (np.abs(lagged[ok] - truth[ok]) > 1).sum() > 10


def test_planted_unknown_coin_refused_exit_2():
    assert os.path.isfile(SRC), 'no code: src/context_place_fix.py'
    r = subprocess.run([sys.executable, '-B', SRC, 'DOGE'], cwd=HOME, capture_output=True, text=True, timeout=300)
    assert r.returncode == 2, r.stderr[-2000:]
    assert not os.path.exists(NUM + '/CONTEXT_V0_2/DOGE')
    assert not os.path.exists(ONE + '/CONTEXT_V0_2/coin=DOGE')


def test_planted_no_argument_refused():
    assert os.path.isfile(SRC), 'no code: src/context_place_fix.py'
    r = subprocess.run([sys.executable, '-B', SRC], cwd=HOME, capture_output=True, text=True, timeout=300)
    assert r.returncode != 0


# ---------------- properties (hypothesis) ----------------
walks = st.lists(st.floats(min_value=-50, max_value=50, allow_nan=False), min_size=1, max_size=80)
wins = st.sampled_from([(1, 1), (3, 1), (6, 2), (10, 5), (12, 3)])


@settings(max_examples=150, deadline=None)
@given(walks, wins)
def test_property_place_in_range_or_nan(steps, ws):
    W, s = ws
    x = np.cumsum(np.round(steps, 3))
    out = stats(x, W, s)
    p = out['place']
    assert len(p) == len(x)
    ok = np.isfinite(p)
    assert ((p[ok] >= -1e-9) & (p[ok] <= 100 + 1e-9)).all()
    assert (~ok[:W]).all()
    assert (out['fall'][np.isfinite(out['fall'])] <= 0).all()
    assert (out['rise'][np.isfinite(out['rise'])] >= 0).all()


@settings(max_examples=100, deadline=None)
@given(walks, wins, st.data())
def test_property_no_look_ahead(steps, ws, data):
    """F9: changing values after minute k never moves the value at k"""
    W, s = ws
    x = np.cumsum(np.round(steps, 3))
    k = data.draw(st.integers(min_value=0, max_value=len(x) - 1))
    y = x.copy()
    y[k + 1:] = y[k + 1:] * -3.0 + 7.0
    a, b = stats(x, W, s), stats(y, W, s)
    for key in STATS:
        assert same(a[key][k], b[key][k]), key
    assert same(np.asarray(tool().net_at(x, W), float)[k], np.asarray(tool().net_at(y, W), float)[k])


@settings(max_examples=100, deadline=None)
@given(walks, wins)
def test_property_last_point_counts(steps, ws):
    """the close of minute k is inside its own window: a new top at k gives place 100, a new bottom gives 0"""
    W, s = ws
    x = np.cumsum(np.abs(np.round(steps, 3)) + 0.5)
    k = len(x) - 1
    if k - W < 0:
        return
    assert stats(x, W, s)['place'][k] == pytest.approx(100.0)
    assert stats(-x, W, s)['place'][k] == pytest.approx(0.0)


# ---------------- recount by separate code (in-process) ----------------
@settings(max_examples=120, deadline=None)
@given(st.lists(st.one_of(st.floats(min_value=-20, max_value=20, allow_nan=False), st.just(float('nan'))), min_size=1, max_size=70), wins)
def test_recount_path_stats_naive_loop(vals, ws):
    W, s = ws
    x = np.round(np.array(vals, float), 3)
    out = stats(x, W, s)
    for k in range(len(x)):
        ref = naive(x, W, s, k)
        for key in STATS:
            assert same(out[key][k], ref[key] if ref else np.nan), (key, k)


@settings(max_examples=100, deadline=None)
@given(st.lists(st.floats(min_value=-20, max_value=20, allow_nan=False), min_size=1, max_size=70), st.integers(1, 15))
def test_recount_net_naive(vals, W):
    x = np.array(vals, float)
    net = np.asarray(tool().net_at(x, W), float)
    for k in range(len(x)):
        assert same(net[k], x[k] - x[k - W] if k >= W else np.nan)


# ---------------- chance (in-process) ----------------
def test_chance_shuffled_place_far_from_recount():
    rng = np.random.default_rng(11)
    x = np.cumsum(rng.normal(size=1200))
    p = stats(x, 60, 1)['place']
    truth = np.array([naive(x, 60, 1, k)['place'] if naive(x, 60, 1, k) else np.nan for k in range(len(x))])
    ok = np.isfinite(truth)
    assert np.mean(np.abs(p[ok] - truth[ok]) <= 1) == 1.0
    sh = rng.permutation(p[ok])
    assert np.mean(np.abs(sh - truth[ok]) <= 1) < 0.3


# ---------------- speed ----------------
def test_speed_path_stats_one_coin_size():
    rng = np.random.default_rng(3)
    x = np.cumsum(rng.normal(size=350_000)) / 100
    t0 = time.time()
    for _, W, s in TF:
        stats(x, W, s)
    assert time.time() - t0 < 60


# ---------------- real runs (the one command on the real stores) ----------------
def run_coin(coin):
    """runs the tool once per coin for the whole module; returns (CompletedProcess, seconds, V0_1 stat before, after)"""
    if coin not in RUNS:
        assert os.path.isfile(SRC), 'no code: src/context_place_fix.py'
        v01 = NUM + '/CONTEXT_V0_1/%s/price_picture.parquet' % coin
        st0 = os.stat(v01)
        t0 = time.time()
        r = subprocess.run([sys.executable, '-B', SRC, coin], cwd=HOME, capture_output=True, text=True, timeout=1800)
        RUNS[coin] = (r, time.time() - t0, st0, os.stat(v01))
    r = RUNS[coin][0]
    assert r.returncode == 0, (r.stdout[-2000:], r.stderr[-3000:])
    return RUNS[coin]


def cols(df):
    return list(getattr(df, 'column_names', None) or df.columns)


def arr(df, c):
    return np.asarray(df[c], dtype=float) if c != 't' else np.asarray(df[c]).astype(np.int64)


def v_day(G, coin, day, edition, columns=None):
    df = G.open_numbers('%s/%s/%s/price_picture.parquet' % (NUM, edition, coin), coin, day, columns)
    t = arr(df, 't')
    o = np.argsort(t)
    return {c: arr(df, c)[o] for c in cols(df)}


def mid_path(G, coin, day):
    """the coin path 100 * log(mid) on the minute grid of the day before and the day, forward-filled; grid t, path"""
    d0 = u(day)
    grid = np.arange(d0 - 86400 + 60, d0 + 86400 + 60, 60, dtype=np.int64)
    x = np.full(len(grid), np.nan)
    for d in (day_of(d0 - 86400), day):
        if (coin, d) not in G.ALLOWED_CD:
            continue
        df = G.open_numbers(NUM + '/MID_%s.parquet' % coin, coin, d, ['t', 'mid'])
        t, m = arr(df, 't'), arr(df, 'mid')
        i = np.searchsorted(grid, t)
        ok = (i < len(grid)) & (grid[np.clip(i, 0, len(grid) - 1)] == t)
        x[i[ok]] = m[ok]
    for j in range(1, len(x)):
        if not np.isfinite(x[j]) and np.isfinite(x[j - 1]):
            x[j] = x[j - 1]
    return grid, 100 * np.log(x)


def px_minutes(G, coin, day):
    """3-second prices of the day before and the day, per minute: grid t (minute END), high, low, close (last bin of the minute)"""
    d0 = u(day)
    start = d0 - 86400 if (coin, day_of(d0 - 86400)) in G.ALLOWED_CD else d0
    tb, p = G.prices(coin, start, d0 + 86400)
    tb, p = np.asarray(tb).astype(np.int64), np.asarray(p, float)
    grid = np.arange(d0 - 86400 + 60, d0 + 86400 + 60, 60, dtype=np.int64)
    hi, lo, cl = np.full(len(grid), np.nan), np.full(len(grid), np.nan), np.full(len(grid), np.nan)
    m = (tb + 59) // 60 * 60
    i = np.searchsorted(grid, m)
    for j in range(len(tb)):
        if not np.isfinite(p[j]):
            continue
        k = i[j]
        hi[k] = p[j] if not np.isfinite(hi[k]) else max(hi[k], p[j])
        lo[k] = p[j] if not np.isfinite(lo[k]) else min(lo[k], p[j])
        if tb[j] == grid[k]:
            cl[k] = p[j]
    return grid, hi, lo, cl


def place3(hi, lo, cl, W, k):
    """place of the window of minutes k-W .. k from the 3-second minute highs, lows and the close of minute k; None when unknown"""
    if k - W < 0:
        return None
    H, L = hi[k - W:k + 1], lo[k - W:k + 1]
    if not (np.isfinite(H).all() and np.isfinite(L).all() and np.isfinite(cl[k])):
        return None
    h, low = max(H), min(L)
    return 100 * (cl[k] - low) / (h - low) if h > low else np.nan


def pick_days(G, coin, n):
    """n allowed days of the coin whose day before is allowed, spread over the list, never Example 1's day"""
    days = sorted(d for c, d in G.ALLOWED_CD if c == coin)
    ok = [d for d in days if (coin, day_of(u(d) - 86400)) in G.ALLOWED_CD and d != EX1_DAY]
    return [ok[(i + 1) * len(ok) // (n + 1)] for i in range(n)]


def recount_day(G, coin, day):
    """V0_2 rows of the day against the naive recount from MID for the coin path, windows 1h and 4h; place from 3-second prices"""
    V = v_day(G, coin, day, 'CONTEXT_V0_2')
    grid, x = mid_path(G, coin, day)
    pg, hi, lo, cl = px_minutes(G, coin, day)
    assert list(pg) == list(grid)
    bad = []
    n_place = 0
    for w, W, s in TF[:2]:
        for i, t in enumerate(V['t']):
            k = int(np.searchsorted(grid, t))
            ref = naive(x, W, s, k)
            for key in ('fall', 'rise', 'newlows', 'newhighs', 'since_low', 'since_high', 'eff'):
                if not same(V['coin_%s_%s' % (w, key)][i], ref[key] if ref else np.nan, 1e-6):
                    bad.append((w, key, int(t)))
            p3 = place3(hi, lo, cl, W, k)
            if p3 is not None:
                n_place += 1
                if not same(V['coin_%s_place' % w][i], p3, 1e-6):
                    bad.append((w, 'place3', int(t)))
            if ref and not same(V['coin_%s_net' % w][i], x[k] - x[k - W], 1e-6):
                bad.append((w, 'net', int(t)))
    assert n_place > 0.9 * 2 * len(V['t']), (day, n_place)
    return V, bad


def test_real_example1_place_at_minute_t():
    """ASK.md Example 1: BTC 2026-01-02 12:04/12:05/12:06Z equal to the test's own 3-second recount within 1e-6 (ruling 7c);
    Sleuth's 17.6 / 30.9 / 28.5 are a check within 2.5 points"""
    G = guard()
    run_coin('BTC')
    V = v_day(G, 'BTC', EX1_DAY, 'CONTEXT_V0_2', ['t', 'coin_1h_place'])
    pg, hi, lo, cl = px_minutes(G, 'BTC', EX1_DAY)
    for hhmm, want in EX1.items():
        i = np.where(V['t'] == u(EX1_DAY, hhmm))[0]
        assert len(i) == 1, hhmm
        p3 = place3(hi, lo, cl, 60, int(np.searchsorted(pg, u(EX1_DAY, hhmm))))
        assert p3 is not None and np.isfinite(p3), hhmm
        assert same(V['coin_1h_place'][i[0]], p3, 1e-6), (hhmm, V['coin_1h_place'][i[0]], p3)
        assert abs(V['coin_1h_place'][i[0]] - want) <= 2.5, (hhmm, V['coin_1h_place'][i[0]], want)
        assert abs(p3 - want) <= 2.5, (hhmm, p3, want)


def test_real_recount_btc_two_days():
    G = guard()
    run_coin('BTC')
    for day in pick_days(G, 'BTC', 2):
        V, bad = recount_day(G, 'BTC', day)
        assert len(V['t']) > 0, day
        assert not bad, (day, bad[:10], len(bad))


def test_real_recount_eth_two_days():
    G = guard()
    run_coin('ETH')
    for day in pick_days(G, 'ETH', 2):
        V, bad = recount_day(G, 'ETH', day)
        assert len(V['t']) > 0, day
        assert not bad, (day, bad[:10], len(bad))


def test_real_day_edge_crosses_midnight():
    """ASK.md Example 2: the first minute of a day uses the day before; minute 00:00 belongs to the day before"""
    G = guard()
    run_coin('BTC')
    day = EX1_DAY if ('BTC', '2026-01-01') in G.ALLOWED_CD else pick_days(G, 'BTC', 1)[0]
    d0 = u(day)
    V = v_day(G, 'BTC', day, 'CONTEXT_V0_2')
    assert ((V['t'] > d0) & (V['t'] <= d0 + 86400)).all()
    assert V['t'][0] == d0 + 60 and V['t'][-1] == d0 + 86400
    grid, x = mid_path(G, 'BTC', day)
    pg, hi, lo, cl = px_minutes(G, 'BTC', day)
    k = int(np.searchsorted(grid, d0 + 60))
    for w, W, s in TF[:3]:
        ref = naive(x, W, s, k)
        assert ref is not None
        for key in ('fall', 'rise', 'eff'):
            assert same(V['coin_%s_%s' % (w, key)][0], ref[key], 1e-6), (w, key)
        p3 = place3(hi, lo, cl, W, int(np.searchsorted(pg, d0 + 60)))
        assert p3 is not None and np.isfinite(p3), w
        assert np.isfinite(V['coin_%s_place' % w][0]), w
        assert same(V['coin_%s_place' % w][0], p3, 1e-6), w


def test_real_shift_equals_v01_minute_after():
    """the fix is a one-minute shift: V0_2 at t equals V0_1 at t+60 for every path and stat on the 1h, 4h and 24h windows only
    (ruling 7a: V0_1's 3d and 7d read refused days, so they are no reference; V0_1 saved float32);
    place of the coin and BTC paths is left out: ruling 5 takes the coin's from 3-second prices (BTC path = the coin on BTC)"""
    G = guard()
    run_coin('BTC')
    for day in [EX1_DAY] + pick_days(G, 'BTC', 1):
        A = v_day(G, 'BTC', day, 'CONTEXT_V0_2')
        B = v_day(G, 'BTC', day, 'CONTEXT_V0_1')
        assert list(A['t']) == list(B['t'])
        n = 0
        for nm in ('coin', 'market', 'BTC'):
            for w, _, _ in TF[:3]:
                for key in ('net', 'change') + STATS:
                    if key == 'place' and nm != 'market':
                        continue
                    c = '%s_%s_%s' % (nm, w, key)
                    a, b = A[c][:-1], B[c][1:]
                    both = np.isfinite(a) & np.isfinite(b)
                    assert (np.isfinite(a) == np.isfinite(b)).mean() > 0.99, c
                    assert np.all(np.abs(a[both] - b[both]) <= 1e-3 * np.maximum(1.0, np.abs(b[both]))), c
                    n += int(both.sum())
        assert n > 0


def test_real_schema_same_columns_as_v01():
    G = guard()
    run_coin('BTC')
    A = G.open_numbers(NUM + '/CONTEXT_V0_2/BTC/price_picture.parquet', 'BTC', EX1_DAY, None)
    B = G.open_numbers(NUM + '/CONTEXT_V0_1/BTC/price_picture.parquet', 'BTC', EX1_DAY, None)
    assert sorted(cols(A)) == sorted(cols(B))
    for c in cols(A):
        kind = np.asarray(A[c]).dtype
        assert (kind == np.int64) if c == 't' else (kind == np.float64), (c, kind)
    t = np.asarray(A['t']).astype(np.int64)
    assert len(np.unique(t)) == len(t)


def test_real_ranks_recomputed_in_range():
    """ruling 7b: every rank within 0-100 and recomputed from V0_2's own values (not V0_1's copied); no equality with V0_1"""
    G = guard()
    run_coin('BTC')
    A = v_day(G, 'BTC', EX1_DAY, 'CONTEXT_V0_2')
    B = v_day(G, 'BTC', EX1_DAY, 'CONTEXT_V0_1')
    n_diff = 0
    for w, _, _ in TF:
        for key in ('rank', 'crank', 'erank'):
            c = 'coin_%s_%s' % (w, key)
            a = A[c]
            ok = np.isfinite(a)
            assert ok.mean() > 0.9, c
            assert ((a[ok] >= 0) & (a[ok] <= 100)).all(), c
            both = ok & np.isfinite(B[c])
            n_diff += int((np.abs(a[both] - B[c][both]) > 1e-6).sum())
    assert n_diff > 0, 'V0_2 ranks are V0_1 ranks copied, not recomputed'


def test_real_v01_never_written():
    _, _, st0, st1 = run_coin('BTC')
    assert (st0.st_size, st0.st_mtime_ns) == (st1.st_size, st1.st_mtime_ns)
    assert os.path.isdir(ONE + '/CONTEXT_V0_1/coin=BTC')


def test_real_lines_schema_and_link():
    G = guard()
    run_coin('BTC')
    d8 = EX1_DAY.replace('-', '')
    f1 = ONE + '/CONTEXT_V0_1/coin=BTC/day=%s/CONTEXT.parquet' % d8
    f2 = ONE + '/CONTEXT_V0_2/coin=BTC/day=%s/CONTEXT.parquet' % d8
    p1, p2 = pq.ParquetFile(f1), pq.ParquetFile(f2)
    assert p2.schema_arrow == p1.schema_arrow
    L2 = p2.read(columns=['minute_t', 'dim', 'column', 'window', 'edition', 'text']).to_pylist()
    L1 = p1.read(columns=['minute_t', 'dim', 'column', 'window']).to_pylist()
    key = lambda r: (r['minute_t'], r['dim'], r['column'], r['window'])
    assert sorted(map(key, L2)) == sorted(map(key, L1))
    assert {r['edition'] for r in L2} == {'CONTEXT_V0_2'}
    V = v_day(G, 'BTC', EX1_DAY, 'CONTEXT_V0_2', ['t', 'coin_1h_place'])
    t = u(EX1_DAY, '12:05')
    v = V['coin_1h_place'][V['t'] == t][0]
    txt = [r['text'] for r in L2 if r['minute_t'] == t and r['dim'] == 'price picture' and r['column'] == 'coin' and r['window'] == '1h']
    assert len(txt) == 1 and ('now at %.0f%% of the range' % v) in txt[0], (txt, v)
    T2 = G.open_table('BTC', d8, 'CONTEXT', columns=['edition'])
    assert set(np.asarray(T2['edition']).astype(str)) == {'CONTEXT_V0_2'}


def test_cutoff_lines_only_allowed_days():
    """every allowed BTC day has its lines, no other day does, none from 1 Jun 2026 on"""
    G = guard()
    run_coin('BTC')
    got = sorted(n[4:] for n in os.listdir(ONE + '/CONTEXT_V0_2/coin=BTC') if n.startswith('day='))
    want = sorted(d.replace('-', '') for c, d in G.ALLOWED_CD if c == 'BTC')
    assert got == want
    assert max(got) < '20260601'


def test_cutoff_no_minute_after_t_real():
    """F9 on real data: the value at t is the same whether or not the day's later minutes exist (recount on prices cut at t)"""
    G = guard()
    run_coin('BTC')
    V = v_day(G, 'BTC', EX1_DAY, 'CONTEXT_V0_2', ['t', 'coin_1h_place', 'coin_1h_eff'])
    grid, x = mid_path(G, 'BTC', EX1_DAY)
    pg, hi, lo, cl = px_minutes(G, 'BTC', EX1_DAY)
    k = int(np.searchsorted(grid, u(EX1_DAY, '12:05')))
    p3 = place3(hi[:k + 1], lo[:k + 1], cl[:k + 1], 60, k)
    assert p3 is not None
    assert same(V['coin_1h_place'][V['t'] == grid[k]][0], p3, 1e-6)
    assert same(V['coin_1h_eff'][V['t'] == grid[k]][0], naive(x[:k + 1], 60, 1, k)['eff'], 1e-6)


def test_speed_real_run_under_300s():
    _, secs, _, _ = run_coin('BTC')
    assert secs < 300, secs


def test_real_receipt_names_edition_and_lag_check():
    run_coin('BTC')
    pf = pq.ParquetFile(os.path.join(HOME, 'receipts', 'receipts.parquet'))
    rows = pf.read(columns=pf.schema_arrow.names).to_pylist()
    texts = [' '.join(str(v) for v in r.values()) for r in rows]
    mine = [s for s in texts if 'CONTEXT_V0_2' in s and 'BTC' in s]
    assert mine
    last = mine[-1].lower()
    for word in ('volatility', 'liquidity', 'events', 'table'):
        assert word in last, word
