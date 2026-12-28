"""T3 (tester3, 2026-12-09): swings_order_fix called in process, so the line count sees the code the subprocess tests run.

Same real stores as test_swings_order_fix.py (guard_v9g, BTC), written under pytest's tmp_path only.
"""
import contextlib
import io

import numpy as np
import pyarrow.parquet as pq
import pytest

import swings_order_fix

SIZES = ('s', 'm', 'l')
POINTS = ('start', 'p1', 'p2', 'p3')
DAYS = '20251231,20260101,20260102'


def call(args):
    """-> (exit code, output text) of swings_order_fix.main in this process"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            rc = swings_order_fix.main(list(args))
        except SystemExit as e:
            rc = e.code if isinstance(e.code, int) else 2
    return (0 if rc is None else rc), buf.getvalue()


@pytest.fixture(scope='module')
def direct(tmp_path_factory):
    """the tool on BTC, three allowed days, with --link, in process"""
    out = tmp_path_factory.mktemp('direct')
    rc, txt = call(['--coin', 'BTC', '--days', DAYS, '--out', str(out), '--link'])
    assert rc == 0, txt[-2000:]
    num = pq.ParquetFile(str(out / 'numbers' / 'SWINGS_V0_2' / 'BTC' / 'SWINGS_NUM.parquet')).read().to_pandas()
    return {'out': out, 'num': num}


def test_real_direct_points_in_order(direct):
    """claim 1, in process: every known point list has times strictly falling and kinds alternating"""
    num = direct['num']
    assert len(num) > 0
    for k in SIZES:
        t = np.stack([num[f'{p}_t_{k}'].to_numpy(np.int64) for p in POINTS], axis=1)
        px = np.stack([num[f'{p}_px_{k}'].to_numpy(np.float64) for p in POINTS], axis=1)
        for a in range(3):
            both = (t[:, a] >= 0) & (t[:, a + 1] >= 0)
            assert np.all(t[both, a] > t[both, a + 1]), (k, a)
        for a in range(2):
            known = (t[:, a] >= 0) & (t[:, a + 1] >= 0) & (t[:, a + 2] >= 0)
            d1 = px[known, a] - px[known, a + 1]
            d2 = px[known, a + 1] - px[known, a + 2]
            assert np.all(d1 * d2 <= 0), (k, a)


def test_real_direct_lines_written(direct):
    """claim 7, in process: one lines file per run day, under SWINGS_V0_2"""
    for d in DAYS.split(','):
        p = direct['out'] / 'SWINGS_V0_2' / 'coin=BTC' / f'day={d}' / 'SWINGS.parquet'
        assert p.exists(), d
        assert pq.ParquetFile(str(p)).metadata.num_rows > 0, d


def test_real_direct_refuses_day_not_allowed(tmp_path):
    """claim 6, in process: a day not in ALLOWED_CD (after the 1 June 2026 cut-off) is refused with no row"""
    rc, txt = call(['--coin', 'BTC', '--days', '20260615', '--out', str(tmp_path)])
    assert rc != 0, txt
    assert not (tmp_path / 'numbers' / 'SWINGS_V0_2' / 'BTC' / 'SWINGS_NUM.parquet').exists()


def test_extra_direct_needs_coin(tmp_path):
    """the command without --coin stops with a usage error"""
    rc, _ = call(['--out', str(tmp_path)])
    assert rc != 0
