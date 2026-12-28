"""T3 extra tests for open_log: every required argument is refused when missing, and main() reads sys.argv.

ARCHITECTURE 6.5: a missing argument is refused (exit 2) before any output.
"""
import datetime
import os
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import open_log

UTC = datetime.timezone.utc
LOG_SCHEMA = pa.schema([("run_id", pa.string()), ("opened_utc", pa.timestamp("us", tz="UTC")),
                        ("path", pa.string()), ("mode", pa.string())])
RANGE = ["--first-day", "2026-01-02", "--last-day", "2026-01-04"]


def argv_for(folder: Path) -> list[str]:
    log_dir = folder / "logs"
    log_dir.mkdir(exist_ok=True)
    rows = [{"run_id": "r1", "opened_utc": datetime.datetime(2026, 1, 10, tzinfo=UTC),
             "path": "/d/day_2026-01-03.txt", "mode": "r"}]
    pq.write_table(pa.Table.from_pylist(rows, schema=LOG_SCHEMA), str(log_dir / "r1.parquet"))
    out = folder / "out"
    out.mkdir(exist_ok=True)
    code = folder / "code.py"
    code.write_text("print(1)\n", encoding="utf-8")
    return ["check", "--run-id", "r1", "--log-dir", str(log_dir), *RANGE, "--day-pattern", r"day_\d{4}-\d{2}-\d{2}",
            "--day-format", "day_%Y-%m-%d", "--code", str(code), "--out", str(out)]


@pytest.mark.parametrize("flag", ["--run-id", "--log-dir", "--day-pattern", "--day-format", "--code", "--out"])
def test_check_needs_each_required_argument(tmp_path: Path, flag: str) -> None:
    argv = argv_for(tmp_path)
    i = argv.index(flag)
    del argv[i:i + 2]
    with pytest.raises(SystemExit) as stop:
        open_log.main(argv)
    assert stop.value.code == 2
    assert os.listdir(tmp_path / "out") == []


@pytest.mark.parametrize("flag", ["--run-id", "--log-dir"])
def test_run_needs_each_required_argument(tmp_path: Path, flag: str) -> None:
    argv = ["run", "--run-id", "r", "--log-dir", str(tmp_path), "--", "p.py"]
    i = argv.index(flag)
    del argv[i:i + 2]
    with pytest.raises(SystemExit) as stop:
        open_log.main(argv)
    assert stop.value.code == 2


def test_main_reads_sys_argv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                             capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr("sys.argv", ["open_log.py", "walk"])
    assert open_log.main() == 2
    assert "run or check" in capsys.readouterr().err
    monkeypatch.setattr("sys.argv", ["open_log.py", *argv_for(tmp_path)])
    assert open_log.main() == 0
    assert (tmp_path / "out" / "outside.parquet").is_file() and (tmp_path / "out" / "unlogged.parquet").is_file()
