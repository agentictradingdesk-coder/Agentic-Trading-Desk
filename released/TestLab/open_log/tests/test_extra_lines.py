"""T3 extra tests for open_log: the lines no T2 test ran.

The hook module is tested in-process here without adding a real audit hook to the test process: sys.addaudithook and
atexit.register are replaced for the test, and the module's LOG is a fresh RunLog per test. The check's refusals and its
exit 3 paths are driven through open_log.main(argv), as the T2 tests do.
"""
import datetime
import importlib
import importlib.util
import os
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import open_log
import open_log_hook as hook

UTC = datetime.timezone.utc
TS = pa.timestamp("us", tz="UTC")
LOG_SCHEMA = pa.schema([("run_id", pa.string()), ("opened_utc", TS), ("path", pa.string()), ("mode", pa.string())])
PAT = r"day_\d{4}-\d{2}-\d{2}"
FMT = "day_%Y-%m-%d"
T0 = datetime.datetime(2026, 1, 10, 8, 0, tzinfo=UTC)


# ---------- helpers ----------

def code_file(folder: Path) -> str:
    p = folder / "clean.py"
    p.write_text("print(1)\n", encoding="utf-8")
    return str(p)


def one_row_log(folder: Path, run_id: str = "r1") -> str:
    log_dir = folder / "logs"
    log_dir.mkdir(exist_ok=True)
    rows = [{"run_id": run_id, "opened_utc": T0, "path": "/d/day_2026-01-03.txt", "mode": "r"}]
    pq.write_table(pa.Table.from_pylist(rows, schema=LOG_SCHEMA), str(log_dir / f"{run_id}.parquet"))
    return str(log_dir)


def check_argv(folder: Path, days: list[str], run_id: str = "r1", out: str | None = None) -> list[str]:
    log_dir = one_row_log(folder, "r1")
    if out is None:
        out_dir = folder / "out"
        out_dir.mkdir(exist_ok=True)
        out = str(out_dir)
    return ["check", "--run-id", run_id, "--log-dir", log_dir, *days, "--day-pattern", PAT,
            "--day-format", FMT, "--code", code_file(folder), "--out", out]


RANGE = ["--first-day", "2026-01-02", "--last-day", "2026-01-04"]


def day_table(folder: Path, values: list, typ: pa.DataType) -> str:
    p = folder / "days.parquet"
    pq.write_table(pa.table({"d": pa.array(values, type=typ)}), str(p))
    return str(p)


def out_files(folder: Path) -> list[str]:
    out = folder / "out"
    return sorted(os.listdir(out)) if out.is_dir() else []


# ---------- part 1 run: refusals ----------

def test_run_refuses_without_program(tmp_path: Path) -> None:
    assert open_log.main(["run", "--run-id", "r1", "--log-dir", str(tmp_path)]) == 2
    assert open_log.main(["run", "--run-id", "r1", "--log-dir", str(tmp_path), "--"]) == 2
    assert os.listdir(tmp_path) == []


def test_run_refuses_empty_run_id_and_missing_folder(tmp_path: Path) -> None:
    prog = tmp_path / "p.py"
    prog.write_text("print(1)\n", encoding="utf-8")
    assert open_log.main(["run", "--run-id", "  ", "--log-dir", str(tmp_path), "--", str(prog)]) == 2
    missing = str(tmp_path / "nope")
    assert open_log.main(["run", "--run-id", "r1", "--log-dir", missing, "--", str(prog)]) == 2
    assert sorted(os.listdir(tmp_path)) == ["p.py"]


def test_main_refuses_bad_first_word() -> None:
    assert open_log.main(["walk"]) == 2
    assert open_log.main([]) == 2


# ---------- part 2 check: refusals, nothing written ----------

@pytest.mark.parametrize("days", [
    ["--first-day", "2026-1-2", "--last-day", "2026-01-04"],
    ["--first-day", "2026-01-02"],
    ["--first-day", "2026-01-05", "--last-day", "2026-01-04"],
])
def test_check_refuses_bad_ranges(tmp_path: Path, days: list[str]) -> None:
    assert open_log.main(check_argv(tmp_path, days)) == 2
    assert out_files(tmp_path) == []


def test_check_refuses_table_without_column(tmp_path: Path) -> None:
    table = day_table(tmp_path, [datetime.date(2026, 1, 3)], pa.date32())
    assert open_log.main(check_argv(tmp_path, ["--allowed-days", table])) == 2
    assert open_log.main(check_argv(tmp_path, ["--allowed-days", table, "--day-column", "zz"])) == 2
    assert out_files(tmp_path) == []


def test_check_refuses_unreadable_table(tmp_path: Path) -> None:
    bad = tmp_path / "days.parquet"
    bad.write_bytes(b"not parquet at all")
    assert open_log.main(check_argv(tmp_path, ["--allowed-days", str(bad), "--day-column", "d"])) == 2
    assert out_files(tmp_path) == []


def test_check_refuses_bad_table_values(tmp_path: Path) -> None:
    table = day_table(tmp_path, ["day_2026-01-03", "03/01/2026"], pa.string())
    assert open_log.main(check_argv(tmp_path, ["--allowed-days", table, "--day-column", "d"])) == 2
    table = day_table(tmp_path, [20260103], pa.int64())
    assert open_log.main(check_argv(tmp_path, ["--allowed-days", table, "--day-column", "d"])) == 2
    assert out_files(tmp_path) == []


def test_check_reads_timestamp_day_column(tmp_path: Path) -> None:
    table = day_table(tmp_path, [datetime.datetime(2026, 1, 3, 23, 59, tzinfo=UTC)], TS)
    assert open_log.main(check_argv(tmp_path, ["--allowed-days", table, "--day-column", "d"])) == 0


def test_check_timestamp_day_outside(tmp_path: Path) -> None:
    table = day_table(tmp_path, [datetime.datetime(2026, 1, 4, 0, 0, tzinfo=UTC)], TS)
    assert open_log.main(check_argv(tmp_path, ["--allowed-days", table, "--day-column", "d"])) == 1


def test_check_refuses_empty_run_id_and_missing_out(tmp_path: Path) -> None:
    assert open_log.main(check_argv(tmp_path, RANGE, run_id="  ")) == 2
    assert open_log.main(check_argv(tmp_path, RANGE, out=str(tmp_path / "nope"))) == 2
    assert out_files(tmp_path) == []


def test_check_exit_3_when_out_taken(tmp_path: Path) -> None:
    argv = check_argv(tmp_path, RANGE)
    (tmp_path / "out" / "outside.parquet").write_bytes(b"keep")
    assert open_log.main(argv) == 3
    assert (tmp_path / "out" / "outside.parquet").read_bytes() == b"keep"
    assert out_files(tmp_path) == ["outside.parquet"]


def test_check_exit_3_when_receipt_tool_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    failing = tmp_path / "failing_receipt.py"
    failing.write_text("import sys\nsys.exit(4)\n", encoding="utf-8")
    monkeypatch.setattr(open_log, "find_lab_tool", lambda name: failing)
    assert open_log.main(check_argv(tmp_path, RANGE)) == 3


def test_find_lab_tool_not_found(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(open_log, "LAB_LAYOUTS", (("no_such_layout_zz9",),))
    with pytest.raises(open_log.ToolFailed):
        open_log.find_lab_tool("receipt")


def test_find_lab_tool_finds_receipt() -> None:
    found = open_log.find_lab_tool("receipt")
    assert found.name == "receipt.py" and found.parent.name == "src" and found.is_file()


# ---------- the code scan ----------

def test_scan_pandas_and_calls_not_on_names(tmp_path: Path) -> None:
    p = tmp_path / "c.py"
    p.write_text("import pandas as pd\nx = [len]\npd.read_csv('a')\nx[0]('b')\npd.DataFrame()\n", encoding="utf-8")
    rows = open_log.unlogged_calls([p])
    assert rows == [{"code_file": str(p), "line": 3, "call": "pd.read_csv"}]


def test_opens_unlogged_names() -> None:
    assert open_log.opens_unlogged("pandas.read_parquet")
    assert open_log.opens_unlogged("polars.scan_csv")
    assert not open_log.opens_unlogged("pandas.DataFrame")
    assert open_log.opens_unlogged("subprocess.run")
    assert not open_log.opens_unlogged("subprocess")
    assert open_log.opens_unlogged("os.system")
    assert open_log.opens_unlogged("os.execv")
    assert not open_log.opens_unlogged("os.path.join")
    assert not open_log.opens_unlogged("os.getcwd")
    assert open_log.opens_unlogged("pyarrow.parquet.read_table")
    assert not open_log.opens_unlogged("pyarrow.table")
    assert not open_log.opens_unlogged("json.load")


def test_dotted_names() -> None:
    import ast
    call = ast.parse("a.b.c(1)").body[0].value  # type: ignore[attr-defined]
    assert open_log.dotted(call.func) == "a.b.c"
    call = ast.parse("f()(1)").body[0].value  # type: ignore[attr-defined]
    assert open_log.dotted(call.func) is None
    call = ast.parse("x[0].read_table(1)").body[0].value  # type: ignore[attr-defined]
    assert open_log.dotted(call.func) is None


# ---------- the hook module, in-process ----------

@pytest.fixture
def fresh_log(monkeypatch: pytest.MonkeyPatch) -> hook.RunLog:
    log = hook.RunLog()
    monkeypatch.setattr(hook, "LOG", log)
    return log


def test_path_text() -> None:
    assert hook.path_text(7) == "fd:7"
    assert hook.path_text("rel/a.txt") == os.path.join(os.getcwd(), "rel", "a.txt")
    assert hook.path_text(b"/x/y.txt") == "/x/y.txt"
    assert hook.path_text(Path("/x/z.txt")) == "/x/z.txt"
    assert hook.path_text(None) == "None"


def test_path_text_keeps_text_when_abspath_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    def broken(_p: str) -> str:
        raise OSError("gone")
    with monkeypatch.context() as m:
        m.setattr(hook.os.path, "abspath", broken)
        got = hook.path_text("rel/b.txt")
    assert got == "rel/b.txt"


def test_mode_of() -> None:
    assert hook.mode_of("rb", 0) == "rb"
    assert hook.mode_of("", None) == "r"
    assert hook.mode_of(None, "x") == "r"
    assert hook.mode_of(None, os.O_RDONLY) == "r"
    assert hook.mode_of(None, os.O_WRONLY | os.O_CREAT) == "w"
    assert hook.mode_of(None, os.O_RDWR) == "r+"
    assert hook.mode_of(None, os.O_WRONLY | os.O_APPEND) == "a"
    assert hook.mode_of(None, os.O_RDWR | os.O_APPEND) == "a+"
    assert hook.mode_of(None, os.O_RDONLY | os.O_APPEND) == "a"


def test_audit_records_only_open_while_on(fresh_log: hook.RunLog) -> None:
    fresh_log.run_id = "rX"
    hook.audit("open", ("/a/day_2026-01-03.txt", "rb", 0))
    assert fresh_log.rows == []
    fresh_log.on = True
    before = datetime.datetime.now(UTC)
    hook.audit("open", ("/a/day_2026-01-03.txt", "rb", 0))
    hook.audit("exec", ("/a/other",))
    hook.audit("open", ("/a/w.txt", None, os.O_WRONLY))
    hook.audit("open", (5,))
    after = datetime.datetime.now(UTC)
    assert [(r[0], r[2], r[3]) for r in fresh_log.rows] == [
        ("rX", "/a/day_2026-01-03.txt", "rb"), ("rX", "/a/w.txt", "w"), ("rX", "fd:5", "r")]
    for r in fresh_log.rows:
        assert r[1].tzinfo is not None and before <= r[1] <= after


def test_logged_gives_path_back(fresh_log: hook.RunLog) -> None:
    p = Path("/a/day_2026-01-08.parquet")
    assert hook.logged(p, "rb") is p
    assert fresh_log.rows == []
    fresh_log.on = True
    fresh_log.run_id = "rY"
    assert hook.logged("/a/b.parquet") == "/a/b.parquet"
    assert hook.logged(p, "wb") is p
    assert [(r[0], r[2], r[3]) for r in fresh_log.rows] == [
        ("rY", "/a/b.parquet", "r"), ("rY", "/a/day_2026-01-08.parquet", "wb")]


def test_log_table_and_write_log(fresh_log: hook.RunLog, tmp_path: Path) -> None:
    fresh_log.run_id = "rZ"
    fresh_log.log_dir = str(tmp_path)
    fresh_log.rows = [("rZ", T0, "/a/x.txt", "r"), ("rZ", T0 + datetime.timedelta(microseconds=7), "/a/y.txt", "w")]
    hook.write_log()
    assert os.listdir(tmp_path) == []
    fresh_log.on = True
    hook.write_log()
    assert fresh_log.on is False
    assert os.listdir(tmp_path) == ["rZ.parquet"]
    pf = pq.ParquetFile(str(tmp_path / "rZ.parquet"))
    table = pf.read(columns=["run_id", "opened_utc", "path", "mode"])
    assert table.schema.equals(hook.LOG_SCHEMA)
    assert table.to_pylist() == [
        {"run_id": "rZ", "opened_utc": T0, "path": "/a/x.txt", "mode": "r"},
        {"run_id": "rZ", "opened_utc": T0 + datetime.timedelta(microseconds=7), "path": "/a/y.txt", "mode": "w"}]
    assert hook.log_table([]).num_rows == 0
    hook.warm_up()


def test_start(fresh_log: hook.RunLog, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    hooks: list = []
    ends: list = []
    monkeypatch.setattr(sys, "addaudithook", hooks.append)
    monkeypatch.setattr(hook.atexit, "register", ends.append)
    with pytest.raises(ValueError):
        hook.start("", str(tmp_path))
    with pytest.raises(ValueError):
        hook.start("r1", "")
    assert hooks == [] and ends == [] and fresh_log.on is False
    monkeypatch.chdir(tmp_path)
    hook.start("r1", "logs")
    assert hooks == [hook.audit] and ends == [hook.write_log]
    assert fresh_log.run_id == "r1" and fresh_log.log_dir == os.path.join(os.getcwd(), "logs")
    assert fresh_log.on is True and fresh_log.hooked is True
    hook.start("r2", str(tmp_path))
    assert len(hooks) == 1 and len(ends) == 1 and fresh_log.run_id == "r2"


def test_run_program(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    started: list = []
    ran: list = []
    monkeypatch.setattr(sys, "argv", list(sys.argv))
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(hook, "start", lambda r, d: started.append((r, d)))
    monkeypatch.setattr(hook.runpy, "run_path", lambda p, run_name: ran.append((p, run_name)))
    prog = tmp_path / "sub" / "prog.py"
    hook.run_program(["r9", str(tmp_path), str(prog), "a1", "a2"])
    assert started == [("r9", str(tmp_path))]
    assert ran == [(str(prog), "__main__")]
    assert sys.argv == [str(prog), "a1", "a2"]
    assert sys.path[0] == str(tmp_path / "sub")


def test_import_with_environment_starts(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    hooks: list = []
    monkeypatch.setattr(sys, "addaudithook", hooks.append)
    monkeypatch.setattr("atexit.register", lambda f: f)
    monkeypatch.setenv("OPEN_LOG_RUN_ID", "envrun")
    monkeypatch.setenv("OPEN_LOG_DIR", str(tmp_path))
    origin = importlib.util.find_spec("open_log_hook").origin  # type: ignore[union-attr]
    spec = importlib.util.spec_from_file_location("open_log_hook_envcopy", origin)
    mod = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    assert mod.LOG.on is True and mod.LOG.run_id == "envrun" and mod.LOG.log_dir == os.path.abspath(str(tmp_path))
    assert len(hooks) == 1
    mod.LOG.on = False
