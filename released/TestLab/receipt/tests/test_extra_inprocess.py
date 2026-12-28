"""The one command run in-process (runpy, as __main__) so the lines it runs are counted.

tests/test_receipt.py drives the tool as a subprocess, which line counting cannot see.
These tests drive the same command, same arguments, same exit codes (ARCHITECTURE 6.5, 7.1).
"""
import contextlib
import datetime
import io
import math
import os
import runpy
import sys

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

UTC = datetime.timezone.utc
TS = pa.timestamp("s", tz="UTC")
DRAFT_TYPES = [
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
]


def good():
    return {
        "tool": "where_v2", "tool_fp": "0123456789abcdef", "check": "unit_tests", "input_fp": "fedcba9876543210",
        "pass_line": "all cases pass", "pass_line_utc": datetime.datetime(2026, 12, 1, 8, 0, 0, tzinfo=UTC),
        "started_utc": datetime.datetime(2026, 12, 7, 9, 30, 15, tzinfo=UTC), "result": "PASS",
        "n_cases": 10, "n_pass": 10, "n_fail": 0, "run_s": 1.25,
    }


def make_draft(path, rows, types=None):
    types = types if types is not None else DRAFT_TYPES
    schema = pa.schema([pa.field(n, t) for n, t in types])
    pq.write_table(pa.table({n: [r.get(n) for r in rows] for n, _ in types}, schema=schema), path)
    return path


def run_in(*args):
    """Run receipt as __main__ with argv; return (exit code, stdout, stderr)."""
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


def files(d):
    return sorted(f for f in os.listdir(d) if not f.startswith("."))


@pytest.fixture
def dirs(tmp_path):
    out = tmp_path / "receipts"
    out.mkdir()
    return tmp_path, out


def test_extra_inprocess_valid_draft_written(dirs):
    tmp, out = dirs
    code, so, se = run_in(make_draft(tmp / "d.parquet", [good()]), out)
    assert code == 0, se
    fs = files(out)
    assert len(fs) == 1 and fs[0] in so
    assert pq.read_table(out / fs[0]).num_rows == 1


def test_extra_inprocess_second_write_never_overwrites(dirs):
    tmp, out = dirs
    assert run_in(make_draft(tmp / "a.parquet", [good()]), out)[0] == 0
    first = files(out)[0]
    with open(out / first, "rb") as fh:
        before = fh.read()
    code, _, _ = run_in(make_draft(tmp / "b.parquet", [good()]), out)
    assert code in (0, 3)
    with open(out / first, "rb") as fh:
        assert fh.read() == before


BAD = [
    ("missing_column", [good()], [c for c in DRAFT_TYPES if c[0] != "input_fp"]),
    ("extra_column", [good() | {"log": "x"}], DRAFT_TYPES + [("log", pa.string())]),
    ("count_as_text", [good() | {"n_cases": "10"}],
     [(n, pa.string()) if n == "n_cases" else (n, t) for n, t in DRAFT_TYPES]),
    ("naive_time", [good() | {"started_utc": datetime.datetime(2026, 12, 7, 9, 30, 15)}],
     [(n, pa.timestamp("s")) if n == "started_utc" else (n, t) for n, t in DRAFT_TYPES]),
    ("two_rows", [good(), good()], None),
    ("zero_rows", [], None),
    ("bad_fp", [good() | {"tool_fp": "0123456789ABCDEF"}], None),
    ("bad_result", [good() | {"result": "OK"}], None),
    ("empty_text", [good() | {"tool": ""}], None),
    ("null", [good() | {"check": None}], None),
    ("counts_do_not_add", [good() | {"n_pass": 8, "n_fail": 1}], None),
    ("negative_count", [good() | {"n_cases": 0, "n_pass": 1, "n_fail": -1}], None),
    ("negative_run_s", [good() | {"run_s": -0.5}], None),
    ("nan_run_s", [good() | {"run_s": math.nan}], None),
    ("many_faults", [good() | {"tool": "", "result": "x", "n_pass": 3, "run_s": math.inf}], None),
]


@pytest.mark.parametrize("name,rows,types", BAD, ids=[b[0] for b in BAD])
def test_extra_inprocess_bad_draft_refused(dirs, name, rows, types):
    tmp, out = dirs
    code, _, se = run_in(make_draft(tmp / "bad.parquet", rows, types), out)
    assert code == 2 and "REFUSED" in se, (name, code, se)
    assert files(out) == []


def test_extra_inprocess_draft_missing_or_not_parquet(dirs):
    tmp, out = dirs
    assert run_in(tmp / "nope.parquet", out)[0] == 2
    bad = tmp / "d.parquet"
    bad.write_text("tool,result\nx,PASS\n")
    code, _, se = run_in(bad, out)
    assert code == 2 and "REFUSED" in se
    assert files(out) == []


def test_extra_inprocess_wrong_argument_count(dirs):
    tmp, out = dirs
    for args in ((make_draft(tmp / "d.parquet", [good()]),), ()):
        code, _, se = run_in(*args)
        assert code == 2 and "usage" in se.lower()
    assert files(out) == []


def test_extra_inprocess_receipts_folder_missing(dirs):
    tmp, _ = dirs
    code, _, _ = run_in(make_draft(tmp / "d.parquet", [good()]), tmp / "no_such_dir")
    assert code == 3
    assert not (tmp / "no_such_dir").exists()
