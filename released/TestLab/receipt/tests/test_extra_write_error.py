"""ARCHITECTURE 6.5 / 14.2: a write error (OSError, e.g. disk full) is exit 3 and no receipt is kept.

Run in-process (runpy, as __main__) so the lines it runs are counted.
"""
import contextlib
import datetime
import io
import os
import runpy
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

UTC = datetime.timezone.utc
TS = pa.timestamp("s", tz="UTC")
ROW = {
    "tool": "where_v2", "tool_fp": "0123456789abcdef", "check": "unit_tests", "input_fp": "fedcba9876543210",
    "pass_line": "all cases pass", "pass_line_utc": datetime.datetime(2026, 12, 1, 8, 0, 0, tzinfo=UTC),
    "started_utc": datetime.datetime(2026, 12, 7, 9, 30, 15, tzinfo=UTC), "result": "PASS",
    "n_cases": 10, "n_pass": 10, "n_fail": 0, "run_s": 1.25,
}
TYPES = [
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
]


def run_in(*args):
    out, err = io.StringIO(), io.StringIO()
    old = sys.argv
    sys.argv = ["receipt.py", *map(str, args)]
    code = 0
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            runpy.run_module("receipt", run_name="__main__")
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    finally:
        sys.argv = old
    return code, out.getvalue(), err.getvalue()


@pytest.mark.skipif(hasattr(os, "geteuid") and os.geteuid() == 0, reason="root can write anywhere")
def test_extra_write_error_read_only_folder_exit_3(tmp_path):
    out = tmp_path / "receipts"
    out.mkdir()
    d = tmp_path / "d.parquet"
    pq.write_table(pa.table({n: [ROW[n]] for n, _ in TYPES}, schema=pa.schema(TYPES)), d)
    os.chmod(out, 0o500)
    try:
        code, so, se = run_in(d, out)
    finally:
        os.chmod(out, 0o700)
    assert code == 3, (code, so, se)
    assert [f for f in os.listdir(out) if not f.startswith(".")] == []
