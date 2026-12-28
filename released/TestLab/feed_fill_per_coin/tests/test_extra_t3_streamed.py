"""feed_fill_per_coin T3 (tester2, 10 Dec 2026): the streamed zip count (zip_batches, streamed_counts, add_counts), which
the planted worlds never reach with ascending ids: per-hour counts on the day [d0, d0 + 1 day) in ms, one batch and one
row per batch, ids repeated or going back across batches (None, the whole-file way), an empty csv and an empty batch."""
import zipfile
from datetime import datetime, timezone

import pyarrow as pa
import pytest

import feed_fill_per_coin as tool

D0 = int(datetime(2026, 11, 16, tzinfo=timezone.utc).timestamp()) * 1000
HOUR = 3600 * 1000
DAY = 86400 * 1000


def plant_zip(tmp_path, rows):
    """A Binance trades zip with no header: id, price, qty, quote_qty, time (ms), is_buyer_maker."""
    z = tmp_path / 'X-trades-2026-11-16.zip'
    text = ''.join('%d,100.5,1.0,100.5,%d,true\n' % (i, t) for i, t in rows)
    with zipfile.ZipFile(z, 'w') as f:
        f.writestr('X-trades-2026-11-16.csv', text)
    return str(z)


ROWS = [(1, D0 - 1), (2, D0), (3, D0 + 10), (4, D0 + HOUR), (5, D0 + HOUR + 5), (6, D0 + DAY)]


@pytest.mark.parametrize('block', [None, 40])
def test_extra_streamed_counts_by_hour(tmp_path, monkeypatch, block):
    if block:
        monkeypatch.setattr(tool, 'ZIP_BLOCK', block)       # one row per batch: the out-of-day batches are skipped
    path = plant_zip(tmp_path, ROWS)
    if block:
        assert len(list(tool.zip_batches(path))) == len(ROWS)
    rec_t = pa.array([2, 4, 100], pa.int64())
    added_t = pa.array([3], pa.int64())
    got = tool.streamed_counts(path, rec_t, added_t, D0)
    assert got == ({0: 2, 1: 2}, {0: 1, 1: 1}, {0: 1})
    assert tool.caught_lines('X', path, rec_t, added_t, D0) == ['X\t0\t2\t1\t2\t100.0', 'X\t1\t2\t1\t1\t50.0']


def test_extra_streamed_no_recorder_no_added(tmp_path):
    path = plant_zip(tmp_path, ROWS)
    empty = pa.array([], pa.int64())
    assert tool.streamed_counts(path, empty, empty, D0) == ({0: 2, 1: 2}, {}, {})


@pytest.mark.parametrize('ids', [[5, 5], [5, 4]])
def test_extra_streamed_ids_not_ascending_across_batches(tmp_path, monkeypatch, ids):
    monkeypatch.setattr(tool, 'ZIP_BLOCK', 40)
    path = plant_zip(tmp_path, [(i, D0 + 1) for i in ids])
    assert len(list(tool.zip_batches(path))) == 2
    assert tool.streamed_counts(path, pa.array([5], pa.int64()), pa.array([], pa.int64()), D0) is None


def test_extra_streamed_all_outside_day(tmp_path):
    path = plant_zip(tmp_path, [(1, D0 - 5), (2, D0 + DAY)])
    assert tool.streamed_counts(path, pa.array([1], pa.int64()), pa.array([2], pa.int64()), D0) == ({}, {}, {})


def test_extra_streamed_empty_csv(tmp_path):
    z = tmp_path / 'X-trades-2026-11-16.zip'
    with zipfile.ZipFile(z, 'w') as f:
        f.writestr('X-trades-2026-11-16.csv', '')
    assert list(tool.zip_batches(str(z))) == []
    assert tool.streamed_counts(str(z), pa.array([], pa.int64()), pa.array([], pa.int64()), D0) == ({}, {}, {})


def test_extra_streamed_empty_batch_skipped(monkeypatch):
    empty = pa.record_batch({'id': pa.array([], pa.int64()), 'time': pa.array([], pa.int64())})
    full = pa.record_batch({'id': pa.array([7], pa.int64()), 'time': pa.array([D0 + 2 * HOUR], pa.int64())})
    monkeypatch.setattr(tool, 'zip_batches', lambda path: iter([empty, full]))
    assert tool.streamed_counts('x.zip', pa.array([7], pa.int64()), pa.array([], pa.int64()), D0) == (
        {2: 1}, {2: 1}, {})


def test_extra_add_counts_adds_to_total():
    total = {0: 3}
    tool.add_counts(total, pa.array([0, 1, 1], pa.int64()))
    assert total == {0: 4, 1: 2}
