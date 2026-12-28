"""T3 extra tests for gate (tester5, 8 Dec 2026), fifth round: the receipt draft keeps the lab draft schema
exactly, and a receipt tool that exits 1 (or any nonzero) is a refusal, while exit 0 is not.
"""

import contextlib
import io

import gate
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

FPA = "0123456789abcdef"
TS = pa.timestamp("s", tz="UTC")
DRAFT = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])


def call(root):
    pq.write_table(pa.table({"tool": ["beta"], "check": ["c1"], "required": [True]}), root / "checks.parquet")
    for d in ("rc", "out", "own"):
        (root / d).mkdir(exist_ok=True)
    argv = ["--tool", "alpha", "--tool-fp", FPA, "--checks", str(root / "checks.parquet"),
            "--receipts", str(root / "rc"), "--out", str(root / "out"), "--receipt-dir", str(root / "own")]
    so, se = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(so), contextlib.redirect_stderr(se):
        code = gate.main(argv)
    return code, so.getvalue(), se.getvalue()


def test_extra_draft_schema_exact(tmp_path):
    code, _, err = call(tmp_path)
    assert code == 1, err
    t = pq.ParquetFile(tmp_path / "out" / "gate_receipt_draft.parquet").read()
    s = t.schema.remove_metadata()
    assert s.names == DRAFT.names, s
    for f in DRAFT:
        got = s.field(f.name).type
        if pa.types.is_timestamp(f.type):
            # parquet keeps a seconds column as milliseconds; a column written without the schema is microseconds
            assert pa.types.is_timestamp(got) and got.tz == "UTC" and got.unit in ("s", "ms"), (f.name, got)
            assert all(v.microsecond == 0 for v in t.column(f.name).to_pylist()), f.name
        else:
            assert got == f.type, (f.name, got)


@pytest.mark.parametrize("rc", [1, 2, 255])
def test_extra_receipt_tool_any_nonzero_exit_refused(tmp_path, monkeypatch, rc):
    bad = tmp_path / "fake_receipt.py"
    bad.write_text(f"import sys\nsys.stdout.write('ignored')\nsys.stderr.write('  said no  ')\nsys.exit({rc})\n")
    monkeypatch.setattr(gate, "find_receipt_tool", lambda: str(bad))
    code, out, err = call(tmp_path)
    assert code == 2 and err == "REFUSED: the receipt tool refused: said no\n", (code, err)
    assert out == ""


def test_extra_receipt_tool_exit_0_gives_its_stripped_line(tmp_path, monkeypatch):
    ok = tmp_path / "fake_receipt.py"
    ok.write_text("import sys\nsys.stdout.write('  /x/receipt_y.parquet \\n')\n")
    monkeypatch.setattr(gate, "find_receipt_tool", lambda: str(ok))
    code, out, err = call(tmp_path)
    assert code == 1, err
    assert out == f"{tmp_path / 'out' / 'gate.parquet'}\n/x/receipt_y.parquet\n"
