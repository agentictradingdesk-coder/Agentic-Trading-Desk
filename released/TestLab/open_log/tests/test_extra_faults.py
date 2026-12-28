"""T3 extra tests for open_log: planted faults the earlier tests let live.

Each refusal must name what it refuses on stderr (ARCHITECTURE 6.5: "refuses before any output, names it"); the receipt's
times are UTC and lie inside the run; both outputs keep their exact schema (ARCHITECTURE 5.2) with zero rows and with rows.
"""
import datetime
import os
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import open_log

UTC = datetime.timezone.utc
TS = pa.timestamp("us", tz="UTC")
LOG_SCHEMA = pa.schema([("run_id", pa.string()), ("opened_utc", TS), ("path", pa.string()), ("mode", pa.string())])
OUTSIDE_SCHEMA = pa.schema([("run_id", pa.string()), ("opened_utc", TS), ("path", pa.string()),
                            ("mode", pa.string()), ("day", pa.date32())])
UNLOGGED_SCHEMA = pa.schema([("code_file", pa.string()), ("line", pa.int64()), ("call", pa.string())])
PAT = r"day_\d{4}-\d{2}-\d{2}"
FMT = "day_%Y-%m-%d"
T0 = datetime.datetime(2026, 1, 10, 8, 0, tzinfo=UTC)
RANGE = ["--first-day", "2026-01-02", "--last-day", "2026-01-04"]


def make_log(folder: Path, paths: list[str], run_id: str = "r1") -> str:
    log_dir = folder / "logs"
    log_dir.mkdir(exist_ok=True)
    rows = [{"run_id": run_id, "opened_utc": T0 + datetime.timedelta(seconds=i), "path": p, "mode": "r"}
            for i, p in enumerate(paths)]
    pq.write_table(pa.Table.from_pylist(rows, schema=LOG_SCHEMA), str(log_dir / f"{run_id}.parquet"))
    return str(log_dir)


def argv_for(folder: Path, days: list[str], paths: list[str] | None = None, run_id: str = "r1",
             code_text: str = "print(1)\n") -> list[str]:
    log_dir = make_log(folder, ["/d/day_2026-01-03.txt"] if paths is None else paths)
    out = folder / "out"
    out.mkdir(exist_ok=True)
    code = folder / "code.py"
    code.write_text(code_text, encoding="utf-8")
    return ["check", "--run-id", run_id, "--log-dir", log_dir, *days, "--day-pattern", PAT,
            "--day-format", FMT, "--code", str(code), "--out", str(out)]


def receipt_row(out: Path) -> dict:
    found = [p for p in out.rglob("*.parquet") if "written_utc" in pq.ParquetFile(str(p)).schema_arrow.names]
    assert len(found) == 1
    return pq.ParquetFile(str(found[0])).read().to_pylist()[0]


def refused(capsys: pytest.CaptureFixture[str], argv: list[str], *words: str) -> None:
    assert open_log.main(argv) == 2
    err = capsys.readouterr().err
    assert err.startswith("REFUSED: ") and "None" not in err, err
    for w in words:
        assert w in err, (w, err)


# ---------- refusals name what they refuse ----------

def test_refusal_messages(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    refused(capsys, ["walk"], "run or check")
    refused(capsys, argv_for(tmp_path, []), "exactly one")
    refused(capsys, argv_for(tmp_path, RANGE + ["--day-column", "d"]), "exactly one")
    refused(capsys, argv_for(tmp_path, ["--first-day", "2026-01-02"]), "--first-day", "--last-day")
    refused(capsys, argv_for(tmp_path, ["--last-day", "2026-01-02"]), "--first-day", "--last-day")
    refused(capsys, argv_for(tmp_path, ["--first-day", "2026-1-2", "--last-day", "2026-01-04"]), "--first-day",
            "2026-1-2")
    refused(capsys, argv_for(tmp_path, ["--first-day", "2026-01-02", "--last-day", "x4"]), "--last-day", "x4")
    refused(capsys, argv_for(tmp_path, ["--first-day", "2026-01-05", "--last-day", "2026-01-04"]), "before")
    refused(capsys, argv_for(tmp_path, ["--day-column", "d"]), "--allowed-days", "--day-column")
    refused(capsys, argv_for(tmp_path, RANGE, run_id=" "), "--run-id")


def test_refusal_messages_table(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    table = tmp_path / "days.parquet"
    pq.write_table(pa.table({"d": pa.array(["day_2026-01-03", "bad"], type=pa.string())}), str(table))
    refused(capsys, argv_for(tmp_path, ["--allowed-days", str(table), "--day-column", "zz"]), "zz")
    refused(capsys, argv_for(tmp_path, ["--allowed-days", str(table), "--day-column", "d"]), "'bad'", "--day-format")
    pq.write_table(pa.table({"d": pa.array([7], type=pa.int64())}), str(table))
    refused(capsys, argv_for(tmp_path, ["--allowed-days", str(table), "--day-column", "d"]), "7", "not a date")
    table.write_bytes(b"junk")
    refused(capsys, argv_for(tmp_path, ["--allowed-days", str(table), "--day-column", "d"]), "--allowed-days")


def test_refusal_messages_paths(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    argv = argv_for(tmp_path, RANGE)
    bad_out = argv.copy()
    bad_out[bad_out.index("--out") + 1] = str(tmp_path / "no_out")
    refused(capsys, bad_out, "--out", "no_out")
    bad_code = argv.copy()
    bad_code[bad_code.index("--code") + 1] = str(tmp_path / "no_code.py")
    refused(capsys, bad_code, "--code", "no_code.py")
    bad_pat = argv.copy()
    bad_pat[bad_pat.index("--day-pattern") + 1] = "day_(["
    refused(capsys, bad_pat, "--day-pattern")
    assert sorted(os.listdir(tmp_path / "out")) == []


def test_run_refusal_messages(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    refused(capsys, ["run", "--run-id", " ", "--log-dir", str(tmp_path), "--", "p.py"], "--run-id")
    refused(capsys, ["run", "--run-id", "r", "--log-dir", str(tmp_path / "nope"), "--", "p.py"], "--log-dir", "nope")
    refused(capsys, ["run", "--run-id", "r", "--log-dir", str(tmp_path)], "PROGRAM")


def test_exit_3_messages(capsys: pytest.CaptureFixture[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    argv = argv_for(tmp_path, RANGE)
    (tmp_path / "out" / "unlogged.parquet").write_bytes(b"keep")
    assert open_log.main(argv) == 3
    err = capsys.readouterr().err
    assert err.startswith("REFUSED: ") and "unlogged.parquet" in err and "outside.parquet" not in err
    (tmp_path / "out" / "unlogged.parquet").unlink()
    failing = tmp_path / "failing_receipt.py"
    failing.write_text("import sys\nsys.stderr.write('boom7')\nsys.exit(4)\n", encoding="utf-8")
    monkeypatch.setattr(open_log, "find_lab_tool", lambda name: failing)
    assert open_log.main(argv) == 3
    err = capsys.readouterr().err
    assert "exit 4" in err and "boom7" in err


def test_no_log_message(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    argv = argv_for(tmp_path, RANGE, run_id="ghost")
    assert open_log.main(argv) == 1
    err = capsys.readouterr().err
    assert "FAIL: " in err and "no log for run id ghost" in err


def test_bad_log_messages(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    argv = argv_for(tmp_path, RANGE)
    log = tmp_path / "logs" / "r1.parquet"
    pq.write_table(pa.table({"run_id": ["r1"], "path": ["/a"]}), str(log))
    assert open_log.main(argv) == 1
    err = capsys.readouterr().err
    assert "lacks columns" in err and "opened_utc" in err and "mode" in err and "'path'" not in err
    rows, why, _fp = open_log.read_log(str(tmp_path / "logs"), "r1")
    assert rows is None and "lacks columns" in why
    log.write_bytes(b"junk")
    rows, why, _fp = open_log.read_log(str(tmp_path / "logs"), "r1")
    assert rows is None and why.startswith("log unreadable")


# ---------- the receipt ----------

def test_receipt_times_and_fields(tmp_path: Path) -> None:
    argv = argv_for(tmp_path, RANGE, paths=["/d/day_2026-01-03.txt", "/d/day_2026-01-09.txt", "/d/x.txt"])
    before = datetime.datetime.now(UTC).replace(microsecond=0)
    assert open_log.main(argv) == 1
    after = datetime.datetime.now(UTC)
    r = receipt_row(tmp_path / "out")
    for key in ("started_utc", "pass_line_utc"):
        t = r[key]
        t = t.replace(tzinfo=UTC) if t.tzinfo is None else t.astimezone(UTC)
        assert before <= t <= after, (key, t, before, after)
    assert r["tool"] == "open_log" and r["check"] == "open_log" and r["result"] == "FAIL"
    assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (3, 2, 1)
    assert 0 <= r["run_s"] <= (after - before).total_seconds() + 1
    assert r["pass_line"] == open_log.PASS_LINE and len(r["tool_fp"]) == 16 and len(r["input_fp"]) == 16


# ---------- output schemas ----------

def test_output_schemas_empty_and_full(tmp_path: Path) -> None:
    clean = tmp_path / "clean"
    clean.mkdir()
    assert open_log.main(argv_for(clean, RANGE)) == 0
    for name, schema in (("outside.parquet", OUTSIDE_SCHEMA), ("unlogged.parquet", UNLOGGED_SCHEMA)):
        t = pq.ParquetFile(str(clean / "out" / name)).read()
        assert t.num_rows == 0 and t.schema.equals(schema), (name, t.schema)
    full = tmp_path / "full"
    full.mkdir()
    code = "import subprocess\nsubprocess.run(['true'])\n"
    assert open_log.main(argv_for(full, RANGE, paths=["/d/day_2026-01-09.txt"], code_text=code)) == 1
    for name, schema in (("outside.parquet", OUTSIDE_SCHEMA), ("unlogged.parquet", UNLOGGED_SCHEMA)):
        t = pq.ParquetFile(str(full / "out" / name)).read()
        assert t.num_rows == 1 and t.schema.equals(schema), (name, t.schema)
    row = pq.ParquetFile(str(full / "out" / "unlogged.parquet")).read().to_pylist()[0]
    assert row == {"code_file": str(full / "code.py"), "line": 2, "call": "subprocess.run"}


# ---------- the hook module's starting state ----------

def test_hook_starting_state() -> None:
    import open_log_hook as hook
    log = hook.RunLog()
    assert (log.run_id, log.log_dir, log.on, log.hooked, log.rows) == ("", "", False, False, [])
    assert hook.log_table([]).schema.equals(LOG_SCHEMA)
    assert hook.log_table([("r", T0, "/a", "w")]).schema.equals(LOG_SCHEMA)


# ---------- the code scan ----------

def test_unparsed_file_row(tmp_path: Path) -> None:
    bad = tmp_path / "bad.py"
    bad.write_text("x = 1\n\ndef f(:\n    pass\n", encoding="utf-8")
    assert open_log.unlogged_calls([bad]) == [{"code_file": str(bad), "line": 3, "call": "unparsed"}]
    nul = tmp_path / "nul.py"
    nul.write_bytes(b"x = 1\x00\n")
    rows = open_log.unlogged_calls([nul])
    assert len(rows) == 1 and rows[0]["call"] == "unparsed" and rows[0]["code_file"] == str(nul)


def test_scan_imports_and_logged(tmp_path: Path) -> None:
    p = tmp_path / "c.py"
    p.write_text(
        "import os.path\n"
        "import pyarrow.parquet\n"
        "import subprocess as sp\n"
        "from open_log_hook import logged as lg\n"
        "import open_log_hook\n"
        "pyarrow.parquet.read_table('a')\n"
        "sp.call(['x'])\n"
        "pyarrow.parquet.read_table(lg('a', 'rb'))\n"
        "pyarrow.parquet.read_table(source=open_log_hook.logged('a'))\n"
        "pyarrow.parquet.read_table(str('a'))\n"
        "os.path.join('a', 'b')\n"
        "os.system('x')\n",
        encoding="utf-8")
    rows = open_log.unlogged_calls([p])
    assert [(r["line"], r["call"]) for r in rows] == [
        (6, "pyarrow.parquet.read_table"), (7, "sp.call"), (10, "pyarrow.parquet.read_table"), (12, "os.system")]


def test_scan_folder_sorted(tmp_path: Path) -> None:
    (tmp_path / "b.py").write_text("import os\nos.system('a')\nos.system('b')\n", encoding="utf-8")
    sub = tmp_path / "a"
    sub.mkdir()
    (sub / "z.py").write_text("import ctypes\nctypes.CDLL('x')\n", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("import os\nos.system('a')\n", encoding="utf-8")
    files = sorted(p for p in tmp_path.rglob("*.py"))
    rows = open_log.unlogged_calls(list(reversed(files)))
    assert [(Path(r["code_file"]).name, r["line"]) for r in rows] == [("z.py", 2), ("b.py", 2), ("b.py", 3)]
