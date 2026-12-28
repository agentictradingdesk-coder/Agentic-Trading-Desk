"""T3 extra tests for compare: the paths the T2 tests did not run (bad tolerance text, a column named like the
row index, a failed write, a failed receipt, the one command run as a program).

Each test asks what SCOPE, the card and ARCHITECTURE say the tool must do (exit codes 2 and 3, rows as read).
"""
import glob
import importlib
import os
import stat
import subprocess
import sys

import pyarrow as pa
import pyarrow.parquet as pq

OUTPUTS = ("only_first.parquet", "only_second.parquet", "cells.parquet")


def run(first, second, keys, out, tol=""):
    compare = importlib.import_module("compare")
    argv = ["--first", str(first), "--second", str(second), "--keys", ",".join(keys), "--out", str(out)]
    if tol:
        argv += ["--tol", tol]
    try:
        code = compare.main(argv)
    except SystemExit as stop:
        code = stop.code
    return 0 if code is None else code


def pair(tmp, a_cols, b_cols):
    a = os.path.join(tmp, "first.parquet")
    b = os.path.join(tmp, "second.parquet")
    pq.write_table(pa.table(a_cols), a)
    pq.write_table(pa.table(b_cols), b)
    out = os.path.join(tmp, "out")
    os.mkdir(out)
    return a, b, out


def read(path):
    pf = pq.ParquetFile(path)
    return pf.read(columns=pf.schema_arrow.names)


def files(d):
    return sorted(os.path.relpath(p, d) for p in glob.glob(os.path.join(d, "**", "*"), recursive=True)
                  if os.path.isfile(p))


def test_extra_tolerance_not_a_number_refused(tmp_path):
    """F7: a tolerance that is not a number at all is refused, exit 2, nothing written."""
    a, b, out = pair(str(tmp_path), {"id": [1], "v": [1.0]}, {"id": [1], "v": [1.0]})
    assert run(a, b, ["id"], out, tol="v=abc") == 2
    assert files(out) == []


def test_extra_column_named_like_row_index_kept_as_read(tmp_path):
    """C2, F1: data columns named _row and _row_ are rows as read in only_first, whatever the tool uses inside."""
    a_cols = {"id": [1, 2], "_row": [10, 20], "_row_": ["x", "y"]}
    b_cols = {"id": [2, 3], "_row": [20, 30], "_row_": ["y", "z"]}
    a, b, out = pair(str(tmp_path), a_cols, b_cols)
    assert run(a, b, ["id"], out) == 0
    assert read(os.path.join(out, "only_first.parquet")).to_pylist() == [{"id": 1, "_row": 10, "_row_": "x"}]
    assert read(os.path.join(out, "only_second.parquet")).to_pylist() == [{"id": 3, "_row": 30, "_row_": "z"}]
    assert read(os.path.join(out, "cells.parquet")).num_rows == 0


def test_extra_write_failure_exit_3(tmp_path):
    """ARCHITECTURE 6.5: an OUT_DIR that cannot be written gives exit 3, not a crash."""
    a, b, out = pair(str(tmp_path), {"id": [1], "v": [1]}, {"id": [1], "v": [2]})
    os.chmod(out, stat.S_IRUSR | stat.S_IXUSR)
    try:
        assert run(a, b, ["id"], out) == 3
    finally:
        os.chmod(out, stat.S_IRWXU)


def test_extra_receipt_tool_failure_exit_3(tmp_path, monkeypatch):
    """C8, ARCHITECTURE 6.5: when the receipt tool fails, the run is exit 3 (no receipt, no PASS)."""
    compare = importlib.import_module("compare")
    monkeypatch.setattr(compare, "RECEIPT_TOOL", os.path.join(str(tmp_path), "no_such_receipt.py"))
    a, b, out = pair(str(tmp_path), {"id": [1], "v": [1]}, {"id": [1], "v": [1]})
    assert run(a, b, ["id"], out) == 3
    assert glob.glob(os.path.join(out, "**", "receipt*.parquet"), recursive=True) == []


def test_extra_one_command_as_a_program(tmp_path):
    """The card's one command: python -B src/compare.py ... exits 0 and writes the three outputs and a receipt."""
    compare = importlib.import_module("compare")
    a, b, out = pair(str(tmp_path), {"id": [1, 2], "v": [1, 2]}, {"id": [2, 3], "v": [2, 3]})
    cmd = [sys.executable, "-B", os.path.abspath(compare.__file__), "--first", a, "--second", b, "--keys", "id",
           "--out", out]
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=120, check=False)
    assert done.returncode == 0, done.stderr
    for name in OUTPUTS:
        assert os.path.isfile(os.path.join(out, name))
    assert len(glob.glob(os.path.join(out, "**", "receipt*.parquet"), recursive=True)) == 1
