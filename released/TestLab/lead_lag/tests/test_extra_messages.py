"""T3 extra tests for lead_lag (tester6, 8 Dec 2026): what the refusals say, and a column name holding a colon.

A series is coin:column split at the first colon (decisions.toml), so a column may itself hold a colon.
A refusal names what is wrong: the missing coin, the cut-off.
"""

import argparse

import polars as pl
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import lead_lag

SEC = lead_lag.SEC


def test_extra_cutoff_refusal_names_the_cutoff():
    df = pl.DataFrame({"coin": ["btc"], SEC: [lead_lag.CUTOFF_S]})
    with pytest.raises(lead_lag.Refused) as exc:
        lead_lag.check_days(df, "coin", "no_guard_needed.py")
    assert exc.value.code == 3
    assert "cut-off" in str(exc.value)


def test_extra_missing_coin_refusal_names_the_coin(tmp_path):
    path = tmp_path / "in.parquet"
    table = pa.table({"coin": pa.array(["btc", "btc"]),
                      "t": pa.array([1767225600, 1767225660], type=pa.timestamp("s", tz="UTC")),
                      "x": pa.array([1.0, 2.0])})
    pq.write_table(table, path)
    args = argparse.Namespace(input=str(path), coin="coin", time="t")
    with pytest.raises(lead_lag.Refused) as exc:
        lead_lag.read_input(args, [("btc:x", "zzq:x"), ("zzq:x", "btc:x")])
    assert exc.value.code == 2
    assert str(exc.value) == "series coin zzq is not in the input"


def test_extra_column_with_colon_is_split_at_first_colon():
    df = pl.DataFrame({"coin": ["btc", "btc", "btc"], SEC: [60, 120, 180], "a:b": [1.0, 3.0, 7.0]})
    got = lead_lag.moves(df, "coin", "btc:a:b", 60, "diff")
    assert got.sort(SEC).rows() == [(120, 2.0), (180, 4.0)]
