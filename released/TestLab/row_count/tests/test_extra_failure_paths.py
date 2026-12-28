"""T3 extra tests for row_count: the refusal and failure paths (ARCHITECTURE 6.5, 14.2) no T2 test ran.

Exit 2 = bad argument or input, nothing written; exit 3 = an output name taken or the receipt tool failed.
"""
import datetime
import importlib
import os
import runpy
import sys
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

UTC = datetime.timezone.utc


def tool():
    return importlib.import_module("row_count")


def make(tmp):
    table = os.path.join(tmp, "table.parquet")
    pq.write_table(pa.table({"x": pa.array([1, 2, 2], pa.int64())}), table)
    out = os.path.join(tmp, "out")
    os.mkdir(out)
    return table, out


def test_extra_out_not_a_folder_exit_2_nothing_written():
    """6.5: --out that is not a folder is refused with exit 2 and no file appears."""
    with tempfile.TemporaryDirectory() as tmp:
        table, _ = make(tmp)
        out = os.path.join(tmp, "missing_dir")
        assert tool().main(["--table", table, "--column", "x", "--out", out]) == 2
        assert not os.path.exists(out)


def test_extra_missing_column_exit_2():
    """6.5: a missing column is exit 2 exactly."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make(tmp)
        assert tool().main(["--table", table, "--column", "y", "--out", out]) == 2
        assert os.listdir(out) == []


def test_extra_unreadable_table_exit_2():
    """6.5: a table that cannot be read is exit 2 exactly."""
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "out")
        os.mkdir(out)
        assert tool().main(["--table", os.path.join(tmp, "nope.parquet"), "--column", "x", "--out", out]) == 2


def test_extra_output_taken_exit_3():
    """6.5: counts.parquet or the draft already in OUT_DIR is exit 3, the old file kept."""
    for name in ("counts.parquet", "receipt_draft.parquet"):
        with tempfile.TemporaryDirectory() as tmp:
            table, out = make(tmp)
            with open(os.path.join(out, name), "wb") as fh:
                fh.write(b"keep")
            assert tool().main(["--table", table, "--column", "x", "--out", out]) == 3, name
            with open(os.path.join(out, name), "rb") as fh:
                assert fh.read() == b"keep"
            assert sorted(os.listdir(out)) == [name]


def test_extra_receipt_tool_refuses_exit_3(monkeypatch, capsys):
    """6.5, 14.2: when the receipt tool exits non-zero, row_count exits 3 and says so; counts are kept."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make(tmp)
        fake = os.path.join(tmp, "fake_receipt.py")
        with open(fake, "w", encoding="utf-8") as fh:
            fh.write("import sys\nsys.stderr.write('planted fault')\nsys.exit(4)\n")
        rc = tool()
        monkeypatch.setattr(rc, "find_lab_tool", lambda name: rc.Path(fake))
        assert rc.main(["--table", table, "--column", "x", "--out", out]) == 3
        err = capsys.readouterr().err
        assert "REFUSED" in err and "exit 4" in err and "planted fault" in err
        assert os.path.exists(os.path.join(out, "counts.parquet"))


def test_extra_lab_tool_not_found_raises():
    """14.2: a lab tool that is nowhere above the code or the working folder is a ToolFailed (exit 3 path)."""
    rc = tool()
    with pytest.raises(rc.ToolFailed, match="no_such_lab_tool_zz"):
        rc.find_lab_tool("no_such_lab_tool_zz")


def test_extra_lab_tool_found_is_the_receipt_source():
    """The receipt tool found is a real file named receipt.py inside a receipt/src folder."""
    found = tool().find_lab_tool("receipt")
    assert found.is_file()
    assert found.name == "receipt.py" and found.parent.name == "src" and found.parent.parent.name == "receipt"


def test_extra_draft_fail_when_rows_lost():
    """D5: n_fail = n_cases - n_pass, result FAIL when they differ, PASS when equal."""
    rc = tool()
    started = datetime.datetime(2026, 1, 1, tzinfo=UTC)
    bad = rc.draft_table(5, 4, ("a" * 16, "b" * 16), started, 0.5).to_pylist()[0]
    assert bad["n_fail"] == 1 and bad["result"] == "FAIL"
    assert bad["n_cases"] == 5 and bad["n_pass"] == 4
    assert bad["tool_fp"] == "a" * 16 and bad["input_fp"] == "b" * 16
    assert bad["started_utc"] == bad["pass_line_utc"]
    good = rc.draft_table(3, 3, ("a" * 16, "b" * 16), started, 0.5).to_pylist()[0]
    assert good["n_fail"] == 0 and good["result"] == "PASS"


def test_extra_stdout_names_counts(capsys):
    """6.5: on success the counts path is on stdout and the exit is 0."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make(tmp)
        assert tool().main(["--table", table, "--column", "x", "--out", out]) == 0
        assert os.path.join(out, "counts.parquet") in capsys.readouterr().out


def test_extra_run_as_command_exit_code(monkeypatch):
    """7.1: run as its own command, the exit code is main's (2 for a missing column)."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make(tmp)
        path = tool().__file__
        monkeypatch.setattr(sys, "argv", [path, "--table", table, "--column", "y", "--out", out])
        with pytest.raises(SystemExit) as stop:
            runpy.run_path(path, run_name="__main__")
        assert stop.value.code == 2
