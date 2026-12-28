"""T3 extra tests for open_log: the start command run in-process (claims 1-2: the log of the run id given, in the
LOG_DIR given, never one taken from a leftover environment), the run parser's name, the last-day refusal text, and an
allowed-day table whose day column is not its first."""
import datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import open_log


def test_run_in_process_writes_the_given_log(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    decoy = tmp_path / "decoy"
    decoy.mkdir()
    monkeypatch.setenv("OPEN_LOG_RUN_ID", "decoy_run")
    monkeypatch.setenv("OPEN_LOG_DIR", str(decoy))
    target = tmp_path / "day_2026-01-03.txt"
    target.write_text("x", encoding="utf-8")
    child = tmp_path / "child.py"
    child.write_text(f"open({str(target)!r}).read()\n", encoding="utf-8")
    logs = tmp_path / "logs"
    logs.mkdir()
    monkeypatch.chdir(tmp_path)
    assert open_log.main(["run", "--run-id", "given", "--log-dir", "logs", "--", str(child)]) == 0
    assert sorted(p.name for p in logs.iterdir()) == ["given.parquet"]
    assert list(decoy.iterdir()) == []
    rows = pq.ParquetFile(str(logs / "given.parquet")).read().to_pylist()
    assert {r["run_id"] for r in rows} == {"given"}
    assert str(target.resolve()) in {str(Path(r["path"]).resolve()) for r in rows}


def test_run_parser_usage_names_open_log_run(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        open_log.main(["run", "--log-dir", "x", "--", "p.py"])
    assert capsys.readouterr().err.startswith("usage: open_log run ")


def test_bad_last_day_is_named(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code = tmp_path / "c.py"
    code.write_text("print(1)\n", encoding="utf-8")
    argv = ["check", "--run-id", "r", "--log-dir", str(tmp_path), "--first-day", "2026-01-02", "--last-day", "bad",
            "--day-pattern", "x", "--day-format", "%Y", "--code", str(code), "--out", str(tmp_path)]
    assert open_log.main(argv) == 2
    assert "REFUSED: --last-day 'bad' is not YYYY-MM-DD" in capsys.readouterr().err.splitlines()


def test_allowed_table_reads_the_named_column(tmp_path: Path) -> None:
    days = tmp_path / "days.parquet"
    pq.write_table(pa.table({"other": pa.array(["x"]), "d": pa.array([datetime.date(2026, 1, 3)], pa.date32())}),
                   str(days))
    ns = open_log.check_parser().parse_args(
        ["--run-id", "r", "--log-dir", ".", "--allowed-days", str(days), "--day-column", "d",
         "--day-pattern", "x", "--day-format", "%Y-%m-%d", "--code", ".", "--out", "."])
    allowed = open_log.read_allowed(ns)
    assert allowed(datetime.date(2026, 1, 3))
    assert not allowed(datetime.date(2026, 1, 4))
