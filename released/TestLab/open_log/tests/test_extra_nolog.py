"""T3 extra test for open_log: a run with no log counts no opens (answers.toml receipt_fields: n_cases = the logged
opens of the run; input: a missing run log gives no open rows and the receipt FAIL)."""
from pathlib import Path

import pyarrow.parquet as pq

import open_log


def test_no_log_receipt_counts_zero(tmp_path: Path) -> None:
    out = tmp_path / "out"
    out.mkdir()
    (tmp_path / "logs").mkdir()
    code = tmp_path / "code.py"
    code.write_text("print(1)\n", encoding="utf-8")
    argv = ["check", "--run-id", "ghost", "--log-dir", str(tmp_path / "logs"), "--first-day", "2026-01-02",
            "--last-day", "2026-01-04", "--day-pattern", r"day_\d{4}-\d{2}-\d{2}", "--day-format", "day_%Y-%m-%d",
            "--code", str(code), "--out", str(out)]
    assert open_log.main(argv) == 1
    found = [p for p in out.rglob("*.parquet") if "written_utc" in pq.ParquetFile(str(p)).schema_arrow.names]
    assert len(found) == 1
    r = pq.ParquetFile(str(found[0])).read().to_pylist()[0]
    assert (r["result"], r["n_cases"], r["n_pass"], r["n_fail"]) == ("FAIL", 0, 0, 0)
    assert pq.ParquetFile(str(out / "outside.parquet")).read().num_rows == 0
