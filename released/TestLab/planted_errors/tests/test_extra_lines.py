"""T3 extra: the refusals and time types the T2 tests left unrun (contract: a bad argument or input stops with exit 2
and nothing written; a failed receipt tool or write stops with exit 3; --time may be a time or a number)."""
import datetime
import importlib.util
import os
import runpy
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import planted_errors

UTC = datetime.timezone.utc
T0 = datetime.datetime(2026, 1, 5, tzinfo=UTC)
PLANTS_SCHEMA = pa.schema([("kind", pa.string()), ("n", pa.int64()), ("columns", pa.string()),
                           ("size", pa.float64())])
EMPTY_CHECK = '''
import sys

import pyarrow.parquet as pq

src, dst = sys.argv[1:3]
with pq.ParquetFile(src) as pf:
    copy = pf.read()
pq.write_table(copy.select(["id"]).slice(0, 0), dst)
'''
OUTPUTS = ("results.parquet", "kinds.parquet", "plants.parquet")


def run_tool(argv):
    spec = importlib.util.find_spec("planted_errors")
    old = sys.argv
    sys.argv = ["planted_errors.py", *argv]
    try:
        runpy.run_path(spec.origin, run_name="__main__")
    except SystemExit as stop:
        return 0 if stop.code is None else int(stop.code)
    finally:
        sys.argv = old
    return 0


def table(times, kind):
    n = len(times)
    return pa.table({"id": pa.array(list(range(n)), pa.int64()), "t": pa.array(times, kind),
                     "price": pa.array([100.0 + i for i in range(n)], pa.float64()),
                     "flat": pa.array([1] * n, pa.int64())})


def go(tmp, tab, entries, key="id", time_col="t", out=None):
    src = tmp / "in.parquet"
    pq.write_table(tab, src)
    plants = tmp / "plants.parquet"
    pq.write_table(pa.Table.from_pylist([dict(zip(("kind", "n", "columns", "size"), e)) for e in entries],
                                        schema=PLANTS_SCHEMA), plants)
    check = tmp / "check.py"
    check.write_text(EMPTY_CHECK)
    if out is None:
        out = tmp / "out"
        out.mkdir()
    argv = ["--check", f"{sys.executable} -B {check} {{input}} {{output}}", "--input", str(src),
            "--plants", str(plants), "--seed", "3", "--key", key, "--out", str(out)]
    if time_col is not None:
        argv += ["--time", time_col]
    return run_tool(argv), out


TIMES = [T0 + datetime.timedelta(minutes=i) for i in range(10)]
TS = pa.timestamp("s", tz="UTC")


@pytest.mark.parametrize("entries,key,time_col", [
    ([("wrong_value", 1, "", None)], "id", "t"),          # a value plant with no column listed
    ([("removed_row", 1, "", None)], "", "t"),            # --key names no column
    ([], "id", "t"),                                       # an empty plant list
    ([("extra_event", 1, "", None)], "id", "nope"),        # --time not in the table
    ([("wrong_value", 1, "flat", None)], "id", "t"),       # wrong_value on a column with one value only
])
def test_refused_exit_2_nothing_written(tmp_path, entries, key, time_col):
    code, out = go(tmp_path, table(TIMES, TS), entries, key=key, time_col=time_col)
    assert code == 2
    assert not any((out / n).exists() for n in OUTPUTS)


def test_text_time_column_refused(tmp_path):
    code, out = go(tmp_path, table([str(t) for t in TIMES], pa.string()), [("time_out_of_order", 1, "", None)])
    assert code == 2
    assert not any((out / n).exists() for n in OUTPUTS)


def test_no_later_pair_refused(tmp_path):
    code, out = go(tmp_path, table(list(reversed(TIMES)), TS), [("time_out_of_order", 1, "", None)])
    assert code == 2
    assert not any((out / n).exists() for n in OUTPUTS)


def test_out_not_a_folder_refused(tmp_path):
    code, _ = go(tmp_path, table(TIMES, TS), [("removed_row", 1, "", None)], out=tmp_path / "missing")
    assert code == 2
    assert not (tmp_path / "missing").exists()


@pytest.mark.parametrize("kind", [pa.int64(), pa.float64()])
def test_numeric_time_column(tmp_path, kind):
    times = [1767571200 + 60 * i for i in range(10)]
    code, out = go(tmp_path, table(times, kind), [("extra_event", 1, "", None), ("time_out_of_order", 1, "", None)])
    assert code == 0
    planted = pq.ParquetFile(out / "plants.parquet").read().to_pylist()
    assert sorted(p["kind"] for p in planted) == ["extra_event", "time_out_of_order"]
    extra = [p for p in planted if p["kind"] == "extra_event"]
    new = float(extra[0]["new"])
    assert times[0] < new < times[-1]
    assert new not in [float(t) for t in times]


def test_unwritable_out_exit_3(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    os.chmod(out, 0o500)
    try:
        code, _ = go(tmp_path, table(TIMES, TS), [("removed_row", 1, "", None)], out=out)
    finally:
        os.chmod(out, 0o700)
    assert code == 3


def test_lab_tool_not_found():
    with pytest.raises(planted_errors.ToolFailed):
        planted_errors.find_lab_tool("no_such_tool_zz")


def test_receipt_tool_failure(tmp_path):
    with pytest.raises(planted_errors.ToolFailed):
        planted_errors.write_receipt(pa.table({"nothing": [1]}), tmp_path)
