"""T3 extra tests for receipt: the two claims the T2 tests left unrun.

- F2: a draft whose columns are the right names and types but in another order is refused (the shape is fixed).
- L4: a write that fails after the file was created keeps no partial file, and the run exits 3.
"""
import builtins
import datetime
import errno
import os
import subprocess
import sys

import pyarrow as pa
import pyarrow.parquet as pq

import receipt

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(HOME, "src", "receipt.py")
UTC = datetime.timezone.utc


def good():
    return {
        "tool": "where_v2", "tool_fp": "0123456789abcdef", "check": "unit_tests", "input_fp": "fedcba9876543210",
        "pass_line": "all cases pass", "pass_line_utc": datetime.datetime(2026, 12, 1, 8, 0, 0, tzinfo=UTC),
        "started_utc": datetime.datetime(2026, 12, 7, 9, 30, 15, tzinfo=UTC), "result": "PASS",
        "n_cases": 10, "n_pass": 10, "n_fail": 0, "run_s": 1.25,
    }


def make_draft(path, fields):
    row = good()
    schema = pa.schema(fields)
    pq.write_table(pa.table({f.name: [row[f.name]] for f in fields}, schema=schema), path)
    return path


def files(d):
    return sorted(f for f in os.listdir(d) if not f.startswith("."))


def test_planted_columns_out_of_order_refused(tmp_path):
    out = tmp_path / "receipts"
    out.mkdir()
    fields = list(receipt.DRAFT_SCHEMA)
    fields[0], fields[1] = fields[1], fields[0]
    draft = make_draft(tmp_path / "swapped.parquet", fields)
    assert receipt.main([str(draft), str(out)]) == 2
    p =subprocess.run([sys.executable, "-B", SCRIPT, str(draft), str(out)], capture_output=True, text=True, timeout=60)
    assert p.returncode == 2 and "REFUSED" in p.stderr, (p.returncode, p.stderr)
    assert files(out) == []


class FullDisk:
    """A file handle whose write fails as a full disk does, after the file was created."""

    def __init__(self, fh):
        self.fh = fh

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.fh.close()
        return False

    def write(self, data):
        raise OSError(errno.ENOSPC, "No space left on device")


def test_planted_failed_write_leaves_no_partial_file(tmp_path, monkeypatch):
    out = tmp_path / "receipts"
    out.mkdir()
    draft = make_draft(tmp_path / "draft.parquet", list(receipt.DRAFT_SCHEMA))
    real_open = builtins.open

    def full_open(path, mode="r", *args, **kwargs):
        fh = real_open(path, mode, *args, **kwargs)
        return FullDisk(fh) if "x" in mode else fh

    monkeypatch.setattr(receipt, "open", full_open, raising=False)
    assert receipt.main([str(draft), str(out)]) == 3
    assert files(out) == []
