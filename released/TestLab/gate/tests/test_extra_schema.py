"""T3 extra test for gate (tester5, 8 Dec 2026), fourth round: gate.parquet keeps its four typed columns even
when no check is needed and the only row is the verdict row, whose check and found are empty.
"""

import contextlib
import io

import gate
import pyarrow as pa
import pyarrow.parquet as pq

FPA = "0123456789abcdef"
WANT = pa.schema([("check", pa.string()), ("found", pa.bool_()), ("passed", pa.bool_()), ("why", pa.string())])


def test_extra_schema_kept_with_only_the_verdict_row(tmp_path):
    pq.write_table(pa.table({"tool": ["beta"], "check": ["c1"], "required": [True]}), tmp_path / "checks.parquet")
    for d in ("rc", "out", "own"):
        (tmp_path / d).mkdir()
    argv = ["--tool", "alpha", "--tool-fp", FPA, "--checks", str(tmp_path / "checks.parquet"),
            "--receipts", str(tmp_path / "rc"), "--out", str(tmp_path / "out"), "--receipt-dir", str(tmp_path / "own")]
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        assert gate.main(argv) == 1
    t = pq.ParquetFile(tmp_path / "out" / "gate.parquet").read()
    assert t.schema.remove_metadata().equals(WANT), t.schema
    assert t.to_pylist() == [{"check": None, "found": None, "passed": False,
                              "why": "no needed check is listed for tool alpha"}]
