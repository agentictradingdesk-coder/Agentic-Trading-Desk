"""T3 extra tests for cutoff: the refusals, the failed child tools and the command entries that the T2 suite left unrun.

Each refusal is driven through cutoff.main(argv) and must give exit 2; each failed lab tool must give ToolFailed or exit 3.
"""
import datetime
import runpy
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import cutoff
import passthrough

UTC = datetime.timezone.utc
TS = pa.timestamp("us", tz="UTC")
T0 = datetime.datetime(2026, 1, 5, 9, 0, tzinfo=UTC)


def small_input(folder: Path) -> Path:
    """Three rows id, t, x with t five minutes apart."""
    rows = [{"id": i, "t": T0 + datetime.timedelta(minutes=5 * i), "x": i * 10} for i in range(3)]
    path = folder / "in.parquet"
    pq.write_table(pa.Table.from_pylist(rows, schema=pa.schema([("id", pa.int64()), ("t", TS), ("x", pa.int64())])),
                   str(path))
    return path


def argv_for(folder: Path, **change: str) -> list[str]:
    """A valid argument list for the small input, with any argument replaced by change (key: argument without --)."""
    out = folder / "out"
    out.mkdir(exist_ok=True)
    args = {"run": f"{sys.executable} -B {Path(passthrough.__file__)} {{input}} {{output}}",
            "input": str(small_input(folder)), "in-time": "t", "out-time": "t", "key": "id",
            "cuts": "2026-01-05T09:05:00Z", "out": str(out)}
    args.update({k.replace("_", "-"): v for k, v in change.items()})
    found = []
    for name, value in args.items():
        found += [f"--{name}", value]
    return found


def test_extra_cut_time_not_iso_refused(tmp_path):
    assert cutoff.main(argv_for(tmp_path, cuts="not-a-time")) == 2


def test_extra_cut_time_without_zone_refused(tmp_path):
    assert cutoff.main(argv_for(tmp_path, cuts="2026-01-05T09:05:00")) == 2


def test_extra_unreadable_input_refused(tmp_path):
    bad = tmp_path / "bad.parquet"
    with bad.open("wb") as fh:
        fh.write(b"this is not parquet")
    assert cutoff.main(argv_for(tmp_path, input=str(bad))) == 2


def test_extra_in_time_not_a_time_column_refused(tmp_path):
    assert cutoff.main(argv_for(tmp_path, in_time="x")) == 2


def test_extra_random_without_seed_refused(tmp_path):
    argv = argv_for(tmp_path)
    at = argv.index("--cuts")
    argv[at:at + 2] = ["--random", "2"]
    assert cutoff.main(argv) == 2


def test_extra_empty_cut_list_refused(tmp_path):
    assert cutoff.main(argv_for(tmp_path, cuts=",")) == 2


def test_extra_out_dir_not_a_folder_refused(tmp_path):
    assert cutoff.main(argv_for(tmp_path, out=str(tmp_path / "missing"))) == 2


def test_extra_key_naming_no_column_refused(tmp_path):
    assert cutoff.main(argv_for(tmp_path, key=",")) == 2


def test_extra_lab_tool_not_found():
    with pytest.raises(cutoff.ToolFailed):
        cutoff.find_lab_tool("no_such_lab_tool_xyz")


def test_extra_tool_output_missing_is_a_failed_run(tmp_path):
    table, error = cutoff.run_tool([sys.executable, "-c", "pass"], tmp_path / "a.parquet", tmp_path / "b.parquet", "t")
    assert table is None
    assert "unreadable" in error


def test_extra_tool_output_without_time_column_is_a_failed_run(tmp_path):
    src = small_input(tmp_path)
    cmd = [sys.executable, "-B", str(Path(passthrough.__file__)), "{input}", "{output}"]
    table, error = cutoff.run_tool(cmd, src, tmp_path / "b.parquet", "no_time_col")
    assert table is None
    assert "no_time_col" in error


def test_extra_compare_failure_raises(tmp_path):
    first = pa.table({"a": [1, 2]})
    with pytest.raises(cutoff.ToolFailed):
        cutoff.run_compare(first, first, "no_such_key", tmp_path / "work")


def test_extra_receipt_failure_raises(tmp_path):
    with pytest.raises(cutoff.ToolFailed):
        cutoff.write_receipt(pa.table({"a": [1]}), tmp_path)


def test_extra_lab_tool_failure_gives_exit_3(tmp_path, monkeypatch):
    def missing(name: str) -> Path:
        raise cutoff.ToolFailed(f"{name} gone")
    monkeypatch.setattr(cutoff, "find_lab_tool", missing)
    assert cutoff.main(argv_for(tmp_path)) == 3


def test_extra_cutoff_command_entry_exits_2_on_refusal(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["cutoff.py", *argv_for(tmp_path, key=",")])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(cutoff.__file__, run_name="__main__")
    assert stop.value.code == 2


def test_extra_passthrough_copies_table(tmp_path):
    src = small_input(tmp_path)
    dst = tmp_path / "copy.parquet"
    assert passthrough.main([str(src), str(dst)]) == 0
    with pq.ParquetFile(str(dst)) as pf:
        got = pf.read(columns=pf.schema_arrow.names)
    with pq.ParquetFile(str(src)) as pf:
        want = pf.read(columns=pf.schema_arrow.names)
    assert got.equals(want)


def test_extra_passthrough_command_entry_wrong_arguments(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["passthrough.py"])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(passthrough.__file__, run_name="__main__")
    assert stop.value.code == 2
