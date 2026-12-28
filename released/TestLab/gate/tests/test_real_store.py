"""T2 real case for gate (tester5, 7 Dec 2026): the real receipt written on a real run.

real_sample: testlab/real_cases/passline_ledger/receipt_20261207T213352Z_70055_879412cd.parquet
(released row_count on the big table, SOL 2025-09-11; keeper message 20261207T222848Z_keeper_58e388).
The answer is recounted from the stored receipt itself, never assumed.
"""

import subprocess
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
SRC = HOME / "src" / "gate.py"
REAL_RECEIPT = (LAB / "testlab" / "real_cases" / "passline_ledger"
                / "receipt_20261207T213352Z_70055_879412cd.parquet")


def run_gate(root, tool, tool_fp, out, own):
    out.mkdir(parents=True, exist_ok=True)
    own.mkdir(parents=True, exist_ok=True)
    return subprocess.run([sys.executable, "-B", str(SRC), "--tool", tool, "--tool-fp", tool_fp,
                           "--checks", str(root / "checks.parquet"), "--receipts", str(root / "rc"),
                           "--out", str(out), "--receipt-dir", str(own)],
                          capture_output=True, text=True, timeout=300)


def test_real_receipt_store_from_a_real_run(tmp_path):
    """The real receipt as stored, gated for its own tool and check, then under another fingerprint."""
    assert REAL_RECEIPT.exists(), REAL_RECEIPT
    rec = pq.ParquetFile(REAL_RECEIPT).read().to_pylist()[0]
    (tmp_path / "rc").mkdir()
    (tmp_path / "rc" / REAL_RECEIPT.name).write_bytes(REAL_RECEIPT.read_bytes())
    pq.write_table(pa.table({"tool": [rec["tool"]], "check": [rec["check"]],
                             "required": pa.array([True], pa.bool_())}), tmp_path / "checks.parquet")
    want = rec["result"] == "PASS" and rec["pass_line_utc"] < rec["started_utc"]
    r = run_gate(tmp_path, rec["tool"], rec["tool_fp"], tmp_path / "o1", tmp_path / "w1")
    assert r.returncode == (0 if want else 1), (r.returncode, r.stderr)
    rs = pq.ParquetFile(tmp_path / "o1" / "gate.parquet").read().to_pylist()
    assert rs[0]["check"] == rec["check"] and rs[0]["found"] is True
    assert rs[0]["passed"] is want and rs[-1]["passed"] is want
    other = "0" * 16 if rec["tool_fp"] != "0" * 16 else "1" * 16
    r2 = run_gate(tmp_path, rec["tool"], other, tmp_path / "o2", tmp_path / "w2")
    assert r2.returncode == 1, r2.stderr
    t = pq.ParquetFile(tmp_path / "o2" / "gate.parquet").read().to_pylist()
    assert t[0]["found"] is False and t[0]["passed"] is False
    assert (tmp_path / "rc" / REAL_RECEIPT.name).read_bytes() == REAL_RECEIPT.read_bytes()
