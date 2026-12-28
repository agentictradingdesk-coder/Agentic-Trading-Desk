"""T3 (tester3, 2026-12-09): the lines no T2 test ran: refusals, the guard load, empty legs, dropped pairs, texts, relink, exit 3.

Helpers get small arrays with the real SWINGS_V0_1 types (t int64 unix s minute END, prices and dials float64, point t -1 not known).
"""
import argparse
import json
import os
import runpy
import sys

import numpy as np
import pandas as pd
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


def test_extra_guard_not_found_refused(tmp_path, monkeypatch):
    """settings.json naming a folder without guard_v9g.py is refused"""
    bad = tmp_path / 'none'
    (tmp_path / 'settings.json').write_text(json.dumps({'guard': str(bad)}))
    monkeypatch.setattr(S, 'HERE', str(tmp_path))
    with pytest.raises(S.Refused) as e:
        S.load_guard()
    assert str(e.value) == f'REFUSED: the guard cannot be loaded from {bad} (settings.json key guard)'


def test_extra_unknown_coin_exit_2(tmp_path, capsys):
    """a coin not in guard_v9g.COINS: exit 2, the refusal on stderr, nothing written"""
    rc = S.main(['--coin', 'NOPE', '--out', str(tmp_path)])
    assert rc == 2
    assert capsys.readouterr().err.startswith('REFUSED: coin NOPE is not one of the guard coins [')
    assert not any(tmp_path.iterdir())


def test_extra_guard_refusal_in_read(guard, monkeypatch):
    """the guard's NotAllowedDay inside read_days becomes a Refused"""
    def boom(*a, **k):
        raise guard.NotAllowedDay('planted')
    monkeypatch.setattr(guard, 'open_numbers', boom)
    with pytest.raises(S.Refused) as e:
        S.read_days('x.parquet', 'BTC', [D], ['mid'])
    assert str(e.value) == 'REFUSED by the guard: planted'


def test_extra_missing_column_in_read(guard, monkeypatch):
    """a column the store lacks is refused by name"""
    monkeypatch.setattr(guard, 'open_numbers', lambda *a, **k: pd.DataFrame({'t': np.array([D0 + 60], np.int64)}))
    with pytest.raises(S.Refused) as e:
        S.read_days('x.parquet', 'BTC', [D], ['mid'])
    assert str(e.value) == 'REFUSED: column mid missing in x.parquet'


def test_extra_missing_column_in_run(guard, tmp_path, monkeypatch, capsys):
    """V0_1 lacking close: exit 2, named, nothing written"""
    monkeypatch.setattr(S, 'read_days', lambda *a, **k: {'t': np.array([D0 + 60], np.int64)})
    rc = S.main(['--coin', 'BTC', '--days', D, '--out', str(tmp_path)])
    assert rc == 2
    src = os.path.join(guard.NUM, 'SWINGS_V0_1', 'BTC', 'SWINGS_NUM.parquet')
    assert capsys.readouterr().err.strip() == f'REFUSED: column close missing in {src}'
    assert not any(tmp_path.iterdir())


def test_extra_legs_skip_rows_without_state():
    """a row with no dial state gets leg -1; the next row opens leg 0 confirmed at its own minute minus age"""
    t = np.array([D0 + 60, D0 + 120], np.int64)
    leg, dirs, conf = S.legs_of(t, np.array([False, True]), np.array([1.0, 1.0]), np.array([0.0, 0.0]))
    assert leg.tolist() == [-1, 0]
    assert dirs.tolist() == [1.0]
    assert conf.tolist() == [1]


def test_extra_place_keeps_leg_without_bar_as_not_known():
    """ruling 12 point 1 (ruling 21 point 4): a leg whose span has no bar keeps its place with its own point not known
    (row -1); the point before, on a bar, keeps its row and kind; nothing is dropped. One known point makes no pair, so the
    row's out-of-order count (what repair returns for the list) is 0 and its flag (count above 0) is not set."""
    B = S.Bars(np.array([1.0, np.nan]), np.array([0.5, np.nan]))
    xs, ks, _ = S.place(B, np.array([1.0, -1.0]), np.array([0, 1], np.int64), 1, 1)
    assert len(xs) == len(ks) == 2
    assert ks == [False, True]
    assert xs[0] == 0
    assert xs[1] == -1
    count = S.repair(B, xs, ks, -1, 1)
    assert count == 0
    assert bool(count) is False
    assert (xs, ks) == ([0, -1], [False, True])


def test_extra_repair_keeps_high_below_low_flagged():
    """ruling 12 point 2 (ruling 21 point 4): a high not above the low after it, both on bars: both points stay with their
    rows and kinds, never removed; the pair is counted out of order: repair returns the list's out-of-order count (1 here)
    and the row's flag (count above 0) is set"""
    B = S.Bars(np.array([1.0, 5.0]), np.array([0.5, 2.0]))
    xs, ks = [0, 1], [True, False]
    count = S.repair(B, xs, ks, -1, 1)
    assert (xs, ks) == ([0, 1], [True, False])
    assert count == 1
    assert bool(count) is True


def test_extra_points_row_without_leg():
    """a row with leg -1 has every point not known: price NaN, row -1"""
    B = S.Bars(np.array([1.0]), np.array([0.5]))
    out = S.extreme_points(B, np.array([-1], np.int64), np.zeros(0), np.zeros(0, np.int64))
    for p in S.POINTS + ('ext',):
        assert out.row[p].tolist() == [-1]
        assert np.isnan(out.px[p][0])


def lines_input():
    """one minute: small not known, medium up with no start, large down with every point known"""
    t = np.array([D0 + 3600], np.int64)
    cols = {'t': t, 'close': np.array([100.0]), 'high': np.array([101.0]), 'low': np.array([99.0]),
            'dir_s': np.array([np.nan]), 'age_s': np.array([np.nan]),
            'dir_m': np.array([1.0]), 'age_m': np.array([3.0]),
            'dir_l': np.array([-1.0]), 'age_l': np.array([5.0])}
    new = {}
    for k in 'sm':
        for p in S.POINTS + ('ext',):
            new[f'{p}_px_{k}'] = np.array([np.nan])
            new[f'{p}_t_{k}'] = np.array([-1], np.int64)
    for n, p in enumerate(S.POINTS):
        new[f'{p}_px_l'] = np.array([110.0 - 5 * n if n % 2 == 0 else 90.0 + n])
        new[f'{p}_t_l'] = np.array([D0 + 3600 - 600 * (n + 1)], np.int64)
    new['ext_px_l'] = np.array([95.0])
    new['ext_t_l'] = np.array([D0 + 3540], np.int64)
    return cols, new


def test_extra_texts_not_known_and_no_start():
    """the two short texts: no dial state, and a leg whose start is not known"""
    cols, new = lines_input()
    tab = S.lines_of('BTC', cols['t'], cols, new).to_pandas()
    txt = dict(zip(tab['column'], tab['text'], strict=True))
    cls = dict(zip(tab['column'], tab['class'], strict=True))
    assert txt['small'] == 'small swings: not known (no price bar or no swing size at this minute)'
    assert cls['small'] == 'not known'
    assert txt['medium'] == 'medium swings: up leg, confirmed 3 min ago; where it started is not known'
    assert cls['medium'] == 'up leg'
    assert txt['large'] == ('large swings: down leg, confirmed 5 min ago; from the high 110 (10 min ago) to the low so far 95 '
                            '(1 min ago); before: low 91 (20 min ago), high 100 (30 min ago), low 93 (40 min ago)')
    assert cls['large'] == 'down leg'


def test_extra_relink_replaces_old_link(tmp_path):
    """--link run twice: the old link is removed and made again, one link per day"""
    cols, new = lines_input()
    names = list(cols) + [c for c in new if c not in cols]
    args = argparse.Namespace(out=str(tmp_path), coin='BTC', link=True)
    ln = tmp_path / 'TABLE' / 'coin=BTC' / f'day={D}' / 'SWINGS.parquet'
    target = tmp_path / 'SWINGS_V0_2' / 'coin=BTC' / f'day={D}' / 'SWINGS.parquet'
    for _ in range(2):
        num, lines, links = S.write_all(args, [D], cols, new, names)
        assert (lines, links) == (3, 1)
        assert ln.is_symlink() and ln.resolve() == target.resolve()
    assert num == str(tmp_path / 'numbers' / 'SWINGS_V0_2' / 'BTC' / 'SWINGS_NUM.parquet')


def test_extra_write_failure_exit_3(tmp_path, monkeypatch, capsys):
    """an OSError in a step: exit 3 with the FAILED line"""
    def boom(args):
        raise OSError('planted')
    monkeypatch.setattr(S, 'run', boom)
    assert S.main(['--coin', 'BTC', '--out', str(tmp_path)]) == 3
    assert capsys.readouterr().err.strip() == 'FAILED: a write or read step: planted'


def test_extra_run_as_main(tmp_path, monkeypatch):
    """run as a script: the exit code of main reaches the shell"""
    monkeypatch.setattr(sys, 'argv', ['swings_order_fix.py', '--coin', 'NOPE', '--out', str(tmp_path)])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(S.__file__, run_name='__main__')
    assert e.value.code == 2
