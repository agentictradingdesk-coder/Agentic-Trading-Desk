"""T3 extra: tests for three planted faults that survived the outside run of 19:25Z
(cost_of__mutmut_2, load_named__mutmut_11, utc_day__mutmut_7)."""
import argparse
import datetime
import time

import pyarrow as pa
import pyarrow.parquet as pq
import pytest


def pr():
    import perf_report  # src/ is put on the path by the keeper
    return perf_report


def ns(**kw):
    base = {"cost_buy": None, "cost_sell": None, "gross": False, "per_coin": {}, "round_trip": 0.0017}
    base.update(kw)
    return argparse.Namespace(**base)


@pytest.mark.parametrize("one", [{"cost_buy": "b"}, {"cost_sell": "s"}])
def test_extra_cost_of_one_cost_column_alone_is_no_cost(one):
    """A cost is taken from the columns only when both are named; one alone (parse refuses it) gives no cost."""
    tab = pa.table({"b": pa.array([5.0, 7.0]), "s": pa.array([3.0, 1.0])})
    assert pr().cost_of(ns(**one), tab, []) == [0.0, 0.0]


def test_extra_load_named_reads_only_named_columns(tmp_path):
    """C8: columns that are not named are not read."""
    p = tmp_path / "in.parquet"
    pq.write_table(pa.table({"day": pa.array([1_700_000_000], type=pa.int64()), "r": pa.array([0.01]),
                             "other": pa.array(["x"])}), p)
    m = pr()
    a = m.parse(["--input", str(p), "--kind", "daily", "--time", "day", "--ret", "r", "--guard", "g.py",
                 "--out", str(tmp_path)])
    assert m.load_named(a).column_names == ["day", "r"]


@pytest.fixture
def far_east_clock(monkeypatch):
    """The local clock at UTC+14, so a local day differs from the UTC day after 10:00 UTC."""
    monkeypatch.setenv("TZ", "Pacific/Kiritimati")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


def test_extra_utc_day_of_unix_seconds_ignores_the_local_clock(far_east_clock):
    noon = int(datetime.datetime(2026, 3, 1, 12, 0, tzinfo=datetime.timezone.utc).timestamp())
    assert pr().utc_day(noon) == datetime.date(2026, 3, 1)
