"""T3 extra tests for open_log: every refusal names what it refuses in its own words (answers.toml command: exit 2 =
bad arguments, nothing written), the argument parsers name their command, the receipt draft keeps the lab receipt's
types (receipt_fields), and small helpers keep their edges (decisions.toml: which calls are unlogged opens)."""
import datetime
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import open_log
import open_log_hook


def refused_line(capsys: pytest.CaptureFixture[str]) -> str:
    lines = [ln for ln in capsys.readouterr().err.splitlines() if ln.startswith("REFUSED: ")]
    assert len(lines) == 1
    return lines[0][len("REFUSED: "):]


def check_argv(tmp_path: Path, **over: str | None) -> list[str]:
    code = tmp_path / "code.py"
    if not code.exists():
        code.write_text("print(1)\n", encoding="utf-8")
    out = tmp_path / "out"
    out.mkdir(exist_ok=True)
    logs = tmp_path / "logs"
    logs.mkdir(exist_ok=True)
    base: dict[str, str | None] = {"--run-id": "r1", "--log-dir": str(logs), "--first-day": "2026-01-02",
                                   "--last-day": "2026-01-04", "--allowed-days": None, "--day-column": None,
                                   "--day-pattern": r"\d{4}-\d{2}-\d{2}", "--day-format": "%Y-%m-%d",
                                   "--code": str(code), "--out": str(out)}
    base.update(over)
    argv = ["check"]
    for k, v in base.items():
        if v is not None:
            argv += [k, v]
    return argv


def test_main_refuses_unknown_word(capsys: pytest.CaptureFixture[str]) -> None:
    assert open_log.main(["walk"]) == 2
    assert refused_line(capsys) == "first word must be run or check"


def test_run_refusals_name_their_cause(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert open_log.main(["run", "--run-id", "  ", "--log-dir", str(tmp_path), "--", "x.py"]) == 2
    assert refused_line(capsys) == "--run-id is empty"
    missing = str(tmp_path / "nope")
    assert open_log.main(["run", "--run-id", "a", "--log-dir", missing, "--", "x.py"]) == 2
    assert refused_line(capsys) == f"--log-dir is not a folder: {missing}"
    assert open_log.main(["run", "--run-id", "a", "--log-dir", str(tmp_path)]) == 2
    assert refused_line(capsys) == "no PROGRAM after --"


def test_parsers_name_their_command(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        open_log.main(["run", "--log-dir", "x", "--", "p.py"])
    assert "open_log run" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        open_log.main(["check", "--run-id", "a"])
    assert "open_log check" in capsys.readouterr().err
    assert open_log.check_parser().prog == "open_log check"


@pytest.mark.parametrize(("over", "want"), [
    ({"--run-id": " "}, "--run-id is empty"),
    ({"--day-pattern": "("}, "--day-pattern does not compile: "),
    ({"--first-day": None, "--last-day": None}, "give exactly one of --allowed-days with --day-column, "
                                                "or --first-day with --last-day"),
    ({"--last-day": None}, "--first-day and --last-day go together"),
    ({"--first-day": "2026-01-05"}, "--last-day is before --first-day"),
    ({"--first-day": "2026/01/02"}, "--first-day '2026/01/02' is not YYYY-MM-DD"),
    ({"--first-day": None, "--last-day": None, "--allowed-days": "x.parquet"},
     "--allowed-days and --day-column go together"),
])
def test_check_refusals_name_their_cause(tmp_path: Path, capsys: pytest.CaptureFixture[str],
                                         over: dict[str, str | None], want: str) -> None:
    assert open_log.main(check_argv(tmp_path, **over)) == 2
    line = refused_line(capsys)
    assert line.startswith(want) if want.endswith(": ") else line == want
    assert not (tmp_path / "out" / "outside.parquet").exists()


def test_check_refusals_name_their_paths(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    gone = str(tmp_path / "gone")
    assert open_log.main(check_argv(tmp_path, **{"--out": gone})) == 2
    assert refused_line(capsys) == f"--out is not a folder: {gone}"
    assert open_log.main(check_argv(tmp_path, **{"--code": gone})) == 2
    assert refused_line(capsys) == f"--code does not exist: {gone}"
    days = tmp_path / "days.parquet"
    pq.write_table(pa.table({"d": pa.array([datetime.date(2026, 1, 2)], pa.date32())}), str(days))
    assert open_log.main(check_argv(tmp_path, **{"--first-day": None, "--last-day": None,
                                                 "--allowed-days": str(days), "--day-column": "nope"})) == 2
    assert refused_line(capsys) == f"--day-column nope is not in {days}"


def test_check_refuses_taken_out(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    argv = check_argv(tmp_path)
    (tmp_path / "out" / "outside.parquet").write_bytes(b"x")
    assert open_log.main(argv) == 3
    assert refused_line(capsys) == "--out already holds ['outside.parquet']"


def test_good_log_prints_no_fail_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    argv = check_argv(tmp_path)
    schema = pa.schema([("run_id", pa.string()), ("opened_utc", pa.timestamp("us", tz="UTC")),
                        ("path", pa.string()), ("mode", pa.string())])
    when = datetime.datetime(2026, 1, 3, tzinfo=datetime.timezone.utc)
    pq.write_table(pa.Table.from_pylist([{"run_id": "r1", "opened_utc": when, "path": "/a/2026-01-03.txt",
                                          "mode": "r"}], schema=schema), str(tmp_path / "logs" / "r1.parquet"))
    assert open_log.main(argv) == 0
    assert "FAIL" not in capsys.readouterr().err


def test_draft_keeps_receipt_types() -> None:
    started = datetime.datetime(2026, 1, 3, 4, 5, 6, tzinfo=datetime.timezone.utc)
    t = open_log.draft_table((5, 2), False, "fp", started, 1.5)
    types = {f.name: f.type for f in t.schema}
    assert types["started_utc"] == pa.timestamp("s", tz="UTC")
    assert types["pass_line_utc"] == pa.timestamp("s", tz="UTC")
    assert types["n_cases"] == pa.int64() and types["n_pass"] == pa.int64() and types["n_fail"] == pa.int64()
    assert types["run_s"] == pa.float64()
    assert types["tool"] == pa.string() and types["result"] == pa.string()
    row = t.to_pylist()[0]
    assert (row["n_cases"], row["n_pass"], row["n_fail"], row["result"]) == (5, 3, 2, "FAIL")


def test_missing_lab_tool_message_names_it() -> None:
    with pytest.raises(open_log.ToolFailed, match="lab tool no_such_tool_zz not found above"):
        open_log.find_lab_tool("no_such_tool_zz")


def test_two_part_name_outside_os_is_no_unlogged_open(tmp_path: Path) -> None:
    code = tmp_path / "c.py"
    code.write_text("import mylib\nmylib.popen('x')\nmylib.system('y')\n", encoding="utf-8")
    assert open_log.unlogged_calls([code]) == []


def test_path_text_of_an_odd_object_is_its_text() -> None:
    assert open_log_hook.path_text(1.5) == "1.5"


def test_start_refusal_names_what_it_needs() -> None:
    with pytest.raises(ValueError, match="^start needs a run id and a log folder$"):
        open_log_hook.start("", "x")
