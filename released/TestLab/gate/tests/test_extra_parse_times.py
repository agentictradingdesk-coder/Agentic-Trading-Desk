"""T3 extra tests for gate (tester5, 8 Dec 2026), third round: every argument is required and named in
argparse's own refusal under the program name gate; the own receipt's times are the run's own.
"""

import contextlib
import datetime
import io
import os
from pathlib import Path

import gate
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

FPA = "0123456789abcdef"
NAMES = ("--tool", "--tool-fp", "--checks", "--receipts", "--out", "--receipt-dir")


def full(root):
    return {"--tool": "alpha", "--tool-fp": FPA, "--checks": str(root / "checks.parquet"),
            "--receipts": str(root / "rc"), "--out": str(root / "out"), "--receipt-dir": str(root / "own")}


@pytest.mark.parametrize("drop", NAMES)
def test_extra_parse_every_argument_required(tmp_path, drop):
    args = full(tmp_path)
    argv = [x for k, v in args.items() if k != drop for x in (k, v)]
    se = io.StringIO()
    with contextlib.redirect_stderr(se), pytest.raises(SystemExit) as e:
        gate.parse(argv)
    assert e.value.code == 2
    text = se.getvalue()
    assert text.startswith("usage: gate "), text
    assert f"gate: error: the following arguments are required: {drop}" in text, text


def test_extra_parse_values_kept():
    a = gate.parse([x for k, v in {"--tool": "t", "--tool-fp": FPA, "--checks": "c", "--receipts": "r",
                                    "--out": "o", "--receipt-dir": "d"}.items() for x in (k, v)])
    assert (a.tool, a.tool_fp, a.checks, a.receipts, a.out, a.receipt_dir) == ("t", FPA, "c", "r", "o", "d")


def test_extra_own_receipt_times_are_the_runs(tmp_path):
    pq.write_table(pa.table({"tool": ["alpha"], "check": ["c1"], "required": [False]}), tmp_path / "checks.parquet")
    (tmp_path / "rc").mkdir()
    (tmp_path / "out").mkdir()
    (tmp_path / "own").mkdir()
    before = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    so = io.StringIO()
    with contextlib.redirect_stdout(so), contextlib.redirect_stderr(io.StringIO()):
        code = gate.main([x for k, v in full(tmp_path).items() for x in (k, v)])
    after = datetime.datetime.now(datetime.timezone.utc)
    assert code == 1
    draft = pq.ParquetFile(tmp_path / "out" / "gate_receipt_draft.parquet").read().to_pylist()[0]
    own = sorted((tmp_path / "own").glob("receipt_*.parquet"))
    assert so.getvalue() == f"{tmp_path / 'out' / 'gate.parquet'}\n{own[0]}\n"
    r = pq.ParquetFile(own[0]).read().to_pylist()[0]
    for row in (draft, r):
        assert before <= row["started_utc"] <= after
        mtime = int(os.stat(Path(gate.__file__).resolve()).st_mtime)
        assert row["pass_line_utc"] == datetime.datetime.fromtimestamp(mtime, datetime.timezone.utc)
        assert 0.0 <= row["run_s"] < 60.0
        assert (row["result"], row["n_cases"], row["n_pass"], row["n_fail"]) == ("FAIL", 0, 0, 0)
