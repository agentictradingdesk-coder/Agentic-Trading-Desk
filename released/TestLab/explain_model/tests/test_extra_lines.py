"""T3 extra tests for explain_model (tester2, 8 Dec 2026): the lines no T2 test ran (195-196, 210, 225, 249).

- a --rows file that does not exist: its fingerprint is the hash of its path text, the run is refused (exit 2) with one
  FAIL receipt and no data file;
- the receipt tool not found: FileNotFoundError, never a silent run;
- the receipt tool failing: RuntimeError naming its error, never a PASS;
- the file run as a program (__main__) exits with main's code.
"""

import hashlib
import runpy
import sys
from pathlib import Path

import pyarrow.parquet as pq
import pytest

HOME = Path(__file__).resolve().parent.parent
SRC = HOME / "src" / "explain_model.py"


def test_extra_missing_file_fingerprint_is_hash_of_path(tmp_path):
    import explain_model
    gone = tmp_path / "no_such_rows.parquet"
    want = hashlib.sha256(str(gone).encode()).hexdigest()[:16]
    assert explain_model.sha16_file(gone) == want
    assert explain_model.input_fp([gone]) == hashlib.sha256(want.encode()).hexdigest()[:16]


def test_extra_receipt_tool_not_found(monkeypatch):
    import explain_model
    monkeypatch.setattr(explain_model, "RECEIPT_PARTS", ("no_such_folder_xyz", "receipt_none.py"))
    with pytest.raises(FileNotFoundError, match="receipt tool"):
        explain_model.receipt_tool()


def test_extra_receipt_tool_failure_raises(monkeypatch, tmp_path):
    import explain_model
    bad = tmp_path / "bad_receipt.py"
    bad.write_text("import sys\nsys.stderr.write('planted receipt failure')\nsys.exit(3)\n")
    monkeypatch.setattr(explain_model, "receipt_tool", lambda: bad)
    out = tmp_path / "out"
    out.mkdir()
    with pytest.raises(RuntimeError, match="planted receipt failure"):
        explain_model.write_receipt(out, "0" * 16, 0.0, "PASS", (1, 1, 0))
    assert not list(out.rglob("*.parquet"))


def test_extra_run_as_program_missing_rows_refused(monkeypatch, tmp_path):
    out = tmp_path / "out"
    gone = tmp_path / "no_such_rows.parquet"
    monkeypatch.setattr(sys, "argv", [str(SRC), "--model", str(tmp_path / "m.pkl"), "--rows", str(gone),
                                      "--background", str(gone), "--readings", "a", "--out", str(out)])
    with pytest.raises(SystemExit) as done:
        runpy.run_path(str(SRC), run_name="__main__")
    assert done.value.code == 2
    assert not (out / "shap_values.parquet").exists()
    assert not (out / "importance.parquet").exists()
    found = sorted(out.rglob("receipt*.parquet"))
    assert len(found) == 1, found
    row = pq.ParquetFile(found[0]).read().to_pylist()[0]
    assert row["result"] == "FAIL"
    assert (row["n_cases"], row["n_pass"], row["n_fail"]) == (0, 0, 0)
    want = hashlib.sha256(str(gone).encode()).hexdigest()[:16]
    assert row["input_fp"] == hashlib.sha256(want.encode()).hexdigest()[:16]
