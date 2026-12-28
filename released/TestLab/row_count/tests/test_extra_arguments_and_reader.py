"""T3 extra tests for row_count: the one command's arguments (ARCHITECTURE 7.1: --table, --column, --out, each
required, read from the command line when main gets none) and the reader reading only the one column (6.6).
"""
import importlib
import os
import sys
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq
import pytest


def tool():
    return importlib.import_module("row_count")


def make(tmp):
    table = os.path.join(tmp, "table.parquet")
    pq.write_table(pa.table({"x": pa.array([1, 2, 2], pa.int64()), "y": pa.array(["a", "b", "c"])}), table)
    out = os.path.join(tmp, "out")
    os.mkdir(out)
    return table, out


def test_extra_reader_reads_only_the_named_column():
    """6.6: load_column returns the one named column, not the whole table."""
    with tempfile.TemporaryDirectory() as tmp:
        table, _ = make(tmp)
        got = tool().load_column(tool().Path(table), "x")
        assert got.column_names == ["x"]
        assert got.num_rows == 3


@pytest.mark.parametrize("drop", ["--table", "--column", "--out"])
def test_extra_each_argument_is_required(drop):
    """7.1: leaving out any one of the three arguments is a usage error (exit 2), nothing written."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make(tmp)
        full = {"--table": table, "--column": "x", "--out": out}
        argv = [part for key, value in full.items() if key != drop for part in (key, value)]
        with pytest.raises(SystemExit) as stop:
            tool().main(argv)
        assert stop.value.code == 2
        assert os.listdir(out) == []


def test_extra_main_reads_the_command_line(monkeypatch):
    """7.1: main() with no argv reads sys.argv after the program name."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make(tmp)
        monkeypatch.setattr(sys, "argv", ["row_count.py", "--table", table, "--column", "x", "--out", out])
        assert tool().main() == 0
        assert os.path.exists(os.path.join(out, "counts.parquet"))
