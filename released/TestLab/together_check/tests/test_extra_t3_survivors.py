"""T3: tests for the planted faults that survived the first T3 run (each test names the fault it catches).

Fast, in-process calls of the module's own functions; the keeper puts src/ on the path.
"""
from types import SimpleNamespace

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import together_check as tc

D0 = 20375 * 86400  # a UTC day start (2025-10-14 00:00)


def test_lookup_minute_past_the_end_is_minus_one():
    """x_lookup__mutmut_4: a grid minute after the last row is -1, never an index past the end."""
    got = tc.lookup(np.array([60, 120], dtype=np.int64), np.array([60, 180], dtype=np.int64))
    assert got.tolist() == [0, -1]


def test_on_grid_row_zero_is_kept():
    """x_on_grid__mutmut_8: the first row of the table (row 0) is a real minute; -1 is missing."""
    got = tc.on_grid(np.array([True, False]), np.array([0, 1, -1]))
    assert got.tolist() == [True, False, False]


def test_segments_stretch_cuts_at_the_gap():
    """x_segments__mutmut_46: with --gaps stretch a missing minute splits the series exactly at the gap."""
    t = np.array([60, 120, 240, 300], dtype=np.int64)
    segs = tc.segments(t, t, "stretch")
    assert [g.tolist() for g, _, _ in segs] == [[60, 120], [240, 300]]
    assert [ra.tolist() for _, ra, _ in segs] == [[0, 1], [2, 3]]


def test_bare_int_column_with_a_null_is_no_event():
    """x_event_mask__mutmut_39: a null in a 0/1 int column is no event, not a refusal."""
    col = pa.chunked_array([pa.array([1, None, 0, 1], type=pa.int8())])
    assert tc.event_mask(col, "flag", "", 0.0).tolist() == [True, False, False, True]


def test_whole_list_bad_text_exit_code_2():
    """x_whole_list__mutmut_7: a window that is not a number is refused with exit code 2."""
    with pytest.raises(tc.Refused) as got:
        tc.whole_list("1,abc", "window")
    assert got.value.code == 2


def _table(tmp_path):
    path = tmp_path / "in.parquet"
    pq.write_table(pa.table({"coin": ["SOL", "SOL"], "t": pa.array([D0 + 60, D0 + 120], type=pa.int64()),
                             "ret_1m": [0.1, -0.1]}), path)
    return SimpleNamespace(input=str(path), coin="coin", time="t")


def test_read_input_missing_column_exit_code_2(tmp_path):
    """x_read_input__mutmut_11: a named column missing from the input is refused with exit code 2."""
    args = _table(tmp_path)
    with pytest.raises(tc.Refused) as got:
        tc.read_input(args, {"parsed": {"nope>=1": ("nope", ">=", 1.0)}})
    assert got.value.code == 2
    assert "nope" in str(got.value)


def test_read_input_level_on_text_names_the_column(tmp_path):
    """x_read_input__mutmut_47: a level on a text column is refused naming that column."""
    args = _table(tmp_path)
    with pytest.raises(tc.Refused) as got:
        tc.read_input(args, {"parsed": {"coin>=1": ("coin", ">=", 1.0)}})
    assert got.value.code == 2
    assert "column coin of type" in str(got.value)


def test_main_without_out_exact_text(capsys):
    """x_main__mutmut_14: no --out gives exactly this refusal line and exit 2."""
    assert tc.main(["--input", "x.parquet"]) == 2
    assert capsys.readouterr().err == "REFUSED: not given: --out\n"


def test_hour_null_stays_in_the_same_hour_of_day_over_two_days():
    """x_pair_rows__mutmut_18: --null hour shuffles A within the UTC hour of day (24 hours), across days.

    Two days of minutes. A: 30 events in hour 0 of day 1. B: every minute of hour 0 on both days. Window 0,
    lag 0, so a draw's rate is the A events on hour-0 minutes over 120 B events: 30/120 in every draw when A stays
    in hour 0 of day; a 25-hour cycle would move A to hour 1 of day 2 and spread the draws.
    """
    n = 2 * 1440
    secs = D0 + 60 * np.arange(1, n + 1, dtype=np.int64)
    minute = np.arange(n)
    a = minute < 30
    b = (minute % 1440) < 60
    idx = np.arange(n)
    cfg = {"a": ["A"], "b": ["B"], "windows": [0], "lags": [0], "draws": 5, "seed": 7, "pair_no": 0}
    rows = tc.pair_rows("SOL", "SOL", [(idx, secs), (idx, secs)], {"A": a, "B": b}, cfg,
                        SimpleNamespace(gaps="fill", null="hour"))
    assert len(rows) == 1
    assert rows[0]["n_b_events"] == 120
    assert rows[0]["coincidence_rate"] == pytest.approx(0.25)
    assert rows[0]["null_rate"] == pytest.approx(0.25)
    assert rows[0]["null_spread"] == pytest.approx(0.0)
