"""T3 extra test for compare: the one command run as the main program in this process (so its last line is counted)."""
import glob
import importlib
import os
import runpy
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest


def test_extra_run_as_main_exits_with_its_code(tmp_path, monkeypatch):
    """F7, ARCHITECTURE 6.5: run as the main program, compare exits with its code (2 for a duplicate key)."""
    compare = importlib.import_module("compare")
    tmp = str(tmp_path)
    a = os.path.join(tmp, "first.parquet")
    b = os.path.join(tmp, "second.parquet")
    pq.write_table(pa.table({"id": [1, 1], "v": [1, 2]}), a)
    pq.write_table(pa.table({"id": [1], "v": [1]}), b)
    out = os.path.join(tmp, "out")
    os.mkdir(out)
    monkeypatch.setattr(sys, "argv", ["compare.py", "--first", a, "--second", b, "--keys", "id", "--out", out])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(os.path.abspath(compare.__file__), run_name="__main__")
    assert stop.value.code == 2
    assert glob.glob(os.path.join(out, "**", "*"), recursive=True) == []
