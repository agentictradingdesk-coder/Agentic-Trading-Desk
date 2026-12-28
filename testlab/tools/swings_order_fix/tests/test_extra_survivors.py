"""T3 (tester3, 2026-12-09): tests for the planted faults that survived round 5 of K check.

Small arrays copy the real SWINGS_V0_1 types (t int64 unix s minute END, prices and dials float64, point t -1 not known);
the receipt and print test runs the tool on the real BTC store through the guard, written under tmp_path only.
"""
import glob
import os

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

import swings_order_fix as S

D = '20260102'
D0 = 1767312000  # 2026-01-02 00:00Z


@pytest.fixture(scope='module')
def guard():
    """the real guard, loaded the tool's own way"""
    S.load_guard()
    import guard_v9g  # pyright: ignore[reportMissingImports]
    return guard_v9g


def test_extra_better_low_is_lower():
    """a low is more extreme when it is LOWER (x_better__mutmut_2)"""
    B = S.Bars(np.array([10.0, 11.0]), np.array([5.0, 3.0]))
    assert S.better(B, False, 1, 0) is True
    assert S.better(B, False, 0, 1) is False
    assert S.better(B, True, 1, 0) is True


def test_extra_best_low_with_no_bar_is_minus_one():
    """rows with no low bar give -1, never a row (xǁBarsǁbest__mutmut_22)"""
    B = S.Bars(np.array([np.nan, np.nan]), np.array([np.nan, np.nan]))
    assert B.best(False, 0, 1) == -1
    assert B.best(True, 0, 1) == -1


def test_extra_ext_moves_on_new_high_without_low_bar():
    """up leg: a new high at a minute whose low is missing still moves the running extreme (x_extreme_points__mutmut_91)"""
    B = S.Bars(np.array([10.0, 11.0, 12.0]), np.array([9.0, 9.5, np.nan]))
    out = S.extreme_points(B, np.array([0, 0, 0], np.int64), np.array([1.0]), np.array([0], np.int64))
    assert out.row['start'].tolist() == [0, 0, 0]
    assert out.row['ext'].tolist() == [-1, 1, 2]
    assert out.px['ext'][2] == 12.0


def test_extra_lines_window_now():
    """every line is of the window NOW, as the table form of V0_1 (x_lines_of__mutmut_76)"""
    t = np.array([D0 + 60], np.int64)
    cols = {'t': t}
    new = {}
    for k in 'sml':
        cols[f'dir_{k}'] = np.array([1.0])
        cols[f'age_{k}'] = np.array([1.0])
        for p in S.POINTS + ('ext',):
            new[f'{p}_px_{k}'] = np.array([np.nan])
            new[f'{p}_t_{k}'] = np.array([-1], np.int64)
    tab = S.lines_of('BTC', t, cols, new).to_pandas()
    assert tab['window'].tolist() == ['NOW'] * 3


def lists(rows):
    """-> (t, px, tt) for list_bad from rows of (start, p1, p2, p3) as (price, time) pairs"""
    t = np.array([D0 + 3600] * len(rows), np.int64)
    px = {p: np.array([r[n][0] for r in rows], float) for n, p in enumerate(S.POINTS)}
    tt = {p: np.array([r[n][1] for r in rows], np.int64) for n, p in enumerate(S.POINTS)}
    return t, px, tt


def test_extra_list_bad_good_list_not_bad():
    """an alternating list with falling times is not bad (x_list_bad__mutmut_83)"""
    good = [(90.0, D0 + 3000), (100.0, D0 + 2400), (80.0, D0 + 1800), (95.0, D0 + 1200)]
    assert S.list_bad(*lists([good])).tolist() == [False]


def test_extra_list_bad_kinds_and_equal_prices():
    """kinds repeating, or a high equal to its low, make the list bad (x_list_bad__mutmut_72)"""
    same_kind = [(90.0, D0 + 3000), (100.0, D0 + 2400), (110.0, D0 + 1800), (95.0, D0 + 1200)]
    equal = [(90.0, D0 + 3000), (90.0, D0 + 2400), (80.0, D0 + 1800), (95.0, D0 + 1200)]
    assert S.list_bad(*lists([same_kind, equal])).tolist() == [True, True]


def test_extra_clock_mismatch_counts_only_the_day(monkeypatch):
    """the day's own minutes are compared with MID's; minutes of other days do not count (x_clock_mismatch__mutmut_18, 19)"""
    day = np.arange(D0 + 60, D0 + 86400 + 1, 60, dtype=np.int64)
    other = day - 86400
    monkeypatch.setattr(S, 'read_days', lambda *a, **k: {'t': day.copy(), 'mid': np.ones(len(day))})
    t = np.concatenate([other, day])
    assert S.clock_mismatch('mid.parquet', 'BTC', [D], t) == 0
    assert S.clock_mismatch('mid.parquet', 'BTC', [D], t[t != D0 + 600]) == 1


def test_extra_read_days_asks_only_the_columns(guard, monkeypatch):
    """open_numbers is asked for the named columns only, one call per day (x_read_days__mutmut_10)"""
    seen = []

    def fake(path, coin, day, cols=None):
        seen.append((day, cols))
        return pd.DataFrame({'t': np.array([D0 + 60], np.int64), 'mid': np.array([1.0])})
    monkeypatch.setattr(guard, 'open_numbers', fake)
    S.read_days('x.parquet', 'BTC', [D], ['mid'])
    assert seen == [('2026-01-02', ['mid'])]


def test_extra_read_days_no_day_is_empty(guard):
    """no day asked: every column empty (x_read_days__mutmut_32)"""
    out = S.read_days('x.parquet', 'BTC', [], ['mid'])
    assert sorted(out) == ['mid', 't']
    assert all(v.shape == (0,) for v in out.values())


def test_extra_read_days_equal_minutes_keep_order(guard, monkeypatch):
    """rows of the same minute keep the order the days gave them (stable sort; x_read_days__mutmut_36)"""
    rng = np.random.default_rng(7)
    t = rng.integers(0, 10, 4000).astype(np.int64) * 60 + D0
    monkeypatch.setattr(guard, 'open_numbers',
                        lambda *a, **k: pd.DataFrame({'t': t, 'mid': np.arange(len(t), dtype=float)}))
    out = S.read_days('x.parquet', 'BTC', [D], ['mid'])
    for m in np.unique(t):
        sel = out['mid'][out['t'] == m]
        assert np.all(np.diff(sel) > 0), m


def test_extra_main_needs_coin_usage(tmp_path, capsys):
    """--coin is required by the command line itself (x_main__mutmut_4)"""
    with pytest.raises(SystemExit) as e:
        S.main(['--out', str(tmp_path)])
    assert e.value.code == 2
    assert 'the following arguments are required: --coin' in capsys.readouterr().err


def test_real_receipt_fields_and_print(guard, tmp_path, capsys):
    """real BTC day: the receipt has every contract field, minutes = rows written, and the run prints its summary
    (x_run__mutmut_111, x_run__mutmut_138)"""
    assert S.main(['--coin', 'BTC', '--days', D, '--out', str(tmp_path)]) == 0
    rows = pq.ParquetFile(str(tmp_path / 'numbers' / 'SWINGS_V0_2' / 'BTC' / 'SWINGS_NUM.parquet')).metadata.num_rows
    rec = glob.glob(os.path.join(str(tmp_path), 'SWINGS_V0_2', 'receipts', 'BTC_*.parquet'))
    assert len(rec) == 1
    fields = ['coin', 'days_in', 'days_out', 'minutes', 'lists_out_of_order_v0_1', 'lists_out_of_order_v0_2',
              'points_not_known', 'cause', 'clock_mismatch_days', 'numbers_path', 'lines_written', 'links_made', 'secs']
    assert pq.ParquetFile(rec[0]).schema_arrow.names == fields
    r = pq.ParquetFile(rec[0]).read(columns=fields).to_pylist()[0]
    assert r['minutes'] == rows > 0
    out = capsys.readouterr().out
    assert out.startswith(f'BTC: {rows} minutes, bad lists V0_1 {r["lists_out_of_order_v0_1"]} -> V0_2 '
                          f'{r["lists_out_of_order_v0_2"]}, {r["lines_written"]} lines, 0 links')
