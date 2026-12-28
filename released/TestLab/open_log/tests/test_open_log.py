"""Tests for open_log, written from SCOPE.md, ARCHITECTURE.md, answers.toml (the contract and claims) and
decisions.toml only, before the code.

Part 2 (the check) is driven in-process through open_log.main(argv) with the arguments of its one command (ARCHITECTURE
6.1 L5, 7.1): exit 0 = PASS, 1 = FAIL (outputs and receipt written), 2 = bad arguments (nothing written). Most check
tests read a run log the test writes by hand (LOG_DIR/<run id>.parquet: run_id, opened_utc, path, mode), so every answer
is known. Part 1 (the log) is driven by open_log.main(["run", ...]) and by a child program that imports open_log_hook
first with OPEN_LOG_RUN_ID and OPEN_LOG_DIR set; those runs are shared through module fixtures to keep the suite short.
A real run also logs the interpreter's own opens (its modules), so tests of real runs look only at the planted files
and recount n_cases from the log itself.

Not tested: the verdict when the code has an unlogged call but no outside open (decisions.toml says FAIL, the claims in
answers.toml say the unlogged rows do not decide the result); exit 3 (the receipt tool failing cannot be planted here).
"""
import datetime
import glob
import hashlib
import importlib
import importlib.util
import os
import random
import subprocess
import sys
import tempfile
import time

import pyarrow as pa
import pyarrow.parquet as pq
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st
import pytest

UTC = datetime.timezone.utc
T0 = datetime.datetime(2026, 1, 10, 8, 0, tzinfo=UTC)
TS = pa.timestamp("us", tz="UTC")
LOG_SCHEMA = pa.schema([("run_id", pa.string()), ("opened_utc", TS), ("path", pa.string()), ("mode", pa.string())])
PAT = r"day_\d{4}-\d{2}-\d{2}"
FMT = "day_%Y-%m-%d"
RT = "read" + "_table"

CLEAN_CODE = '''import sys


def go(p):
    with open(p) as f:
        return f.read()


print(go(sys.argv[1]))
'''

# the line numbers below are part of the known answer (lines 8, 12 and 13 open without the logged route)
SCAN_CODE = f'''import subprocess
import pyarrow.parquet as pq
from pyarrow.parquet import {RT} as rt
from open_log_hook import logged


def go(p):
    a = pq.{RT}(p)
    b = pq.{RT}(logged(p, "rb"))
    with open(p) as f:
        f.read()
    subprocess.run(["true"])
    c = rt(p)
    return a, b, c
'''

INNER_CODE = '''import os


def go():
    os.system("true")
'''

PROOF_PROG = '''import os
import sys

folder = sys.argv[1]
with open(os.path.join(folder, "day_2026-01-03.txt")) as f:
    f.read()
if sys.argv[2] == "shut":
    with open(os.path.join(folder, "day_2026-01-09.txt")) as f:
        f.read()
os.chdir(folder)
with open("nodate_out.txt", "w") as f:
    f.write("x")
sys.exit(int(sys.argv[3]))
'''

IMPORT_PROG = '''import sys

sys.path.insert(0, sys.argv[1])
import open_log_hook

folder = sys.argv[2]
with open(folder + "/day_2026-01-03.txt") as f:
    f.read()
back = open_log_hook.logged(folder + "/day_2026-01-08.parquet", "rb")
print(back)
'''


# ---------- helpers ----------

def call_main(argv):
    """Run open_log.main(argv); return its exit code, or None when there is no code."""
    try:
        tool = importlib.import_module("open_log")
    except ImportError:
        return None
    try:
        code = tool.main(argv)
    except SystemExit as stop:
        code = stop.code
    return 0 if code is None else code


def src_dir():
    """The folder that holds open_log_hook.py, or None when there is no code."""
    try:
        spec = importlib.util.find_spec("open_log_hook")
    except (ImportError, ValueError):
        return None
    if spec is None or spec.origin is None:
        return None
    return os.path.dirname(spec.origin)


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return str(path)


def write_log(log_dir, run_id, rows, seed=3):
    """rows: (run_id, opened_utc, path, mode); written shuffled, so order in the file means nothing."""
    rows = list(rows)
    random.Random(seed).shuffle(rows)
    data = [{"run_id": r, "opened_utc": t, "path": p, "mode": m} for r, t, p, m in rows]
    os.makedirs(log_dir, exist_ok=True)
    path = os.path.join(log_dir, f"{run_id}.parquet")
    pq.write_table(pa.Table.from_pylist(data, schema=LOG_SCHEMA), path)
    return path


def read_all(path):
    pf = pq.ParquetFile(str(path))
    return pf.read(columns=pf.schema_arrow.names)


def outside(out):
    return read_all(os.path.join(out, "outside.parquet")).to_pylist()


def unlogged(out):
    return read_all(os.path.join(out, "unlogged.parquet")).to_pylist()


def receipt(out):
    found = []
    for p in glob.glob(os.path.join(out, "**", "*.parquet"), recursive=True):
        if "written_utc" in pq.ParquetFile(p).schema_arrow.names:
            found.append(p)
    assert len(found) == 1, found
    rows = read_all(found[0]).to_pylist()
    assert len(rows) == 1
    return rows[0]


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def listing(folder):
    return sorted(os.path.relpath(p, folder) for p in glob.glob(os.path.join(folder, "**", "*"), recursive=True))


def same_path(a, b):
    return os.path.realpath(a) == os.path.realpath(b)


def as_utc(v):
    if v.tzinfo is None:
        v = v.replace(tzinfo=UTC)
    return v.astimezone(UTC)


def as_date(v):
    if isinstance(v, datetime.datetime):
        return v.date()
    return v


def run_check(folder, run_id, log_dir, days=None, pattern=PAT, fmt=FMT, code=None, name="out"):
    """Run the check once; return (exit code, OUT_DIR)."""
    if days is None:
        days = ["--first-day", "2026-01-02", "--last-day", "2026-01-04"]
    if code is None:
        code = write_text(os.path.join(folder, "clean_code.py"), CLEAN_CODE)
    out = os.path.join(folder, name)
    os.makedirs(out, exist_ok=True)
    argv = ["check", "--run-id", run_id, "--log-dir", log_dir, *days, "--day-pattern", pattern,
            "--day-format", fmt, "--code", code, "--out", out]
    return call_main(argv), out


def at(i):
    return T0 + datetime.timedelta(seconds=i, microseconds=250)


# the known log of run "runA": allowed days 2026-01-02..2026-01-04
KNOWN = [
    ("runA", at(0), "/data/x/day_2026-01-02/a.parquet", "r"),        # allowed (first day kept)
    ("runA", at(1), "/data/x/day_2026-01-05.parquet", "rb"),         # outside: 2026-01-05
    ("runA", at(2), "/data/x/nodate.txt", "w"),                      # no day
    ("runA", at(3), "/data/x/day_2026-01-04_day_2026-01-07.pq", "r"),  # outside: second day 01-07
    ("runA", at(4), "/data/x/day_2026-01-01.txt", "a"),              # outside: day before the first
    ("runA", at(5), "/data/x/day_2026-01-04.txt", "r"),              # allowed (last day kept)
    ("runA", at(6), "/data/x/day_2026-13-40.txt", "r"),              # outside: a match that is no day
    ("runB", at(7), "/data/x/day_2026-01-09.txt", "r"),              # another run's row: never judged
]
KNOWN_OUTSIDE = ["/data/x/day_2026-01-05.parquet", "/data/x/day_2026-01-04_day_2026-01-07.pq",
                 "/data/x/day_2026-01-01.txt", "/data/x/day_2026-13-40.txt"]
CLEAN_ROWS = [KNOWN[0], KNOWN[2], KNOWN[5]]


@pytest.fixture(scope="module")
def known(tmp_path_factory):
    """The known log of runA, plus a second run's log in the same LOG_DIR full of shut days."""
    folder = str(tmp_path_factory.mktemp("known"))
    log_dir = os.path.join(folder, "logs")
    log = write_log(log_dir, "runA", KNOWN)
    write_log(log_dir, "runC", [("runC", at(i), f"/d/day_2026-02-{i + 1:02d}.txt", "r") for i in range(5)])
    before = sha(log)
    code, out = run_check(folder, "runA", log_dir)
    return {"code": code, "out": out, "log": log, "sha": before, "folder": folder}


@pytest.fixture(scope="module")
def clean(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("clean"))
    log_dir = os.path.join(folder, "logs")
    write_log(log_dir, "runA", CLEAN_ROWS)
    code, out = run_check(folder, "runA", log_dir)
    return {"code": code, "out": out}


# ---------- known answers: the check ----------

def test_known_outside_rows_are_the_shut_day_opens_in_time_order(known):
    assert known["code"] == 1
    rows = outside(known["out"])
    assert [r["path"] for r in rows] == KNOWN_OUTSIDE
    assert all(r["run_id"] == "runA" for r in rows)
    assert [r["mode"] for r in rows] == ["rb", "r", "a", "r"]
    assert [as_utc(r["opened_utc"]) for r in rows] == [at(1), at(3), at(4), at(6)]


def test_known_outside_day_column_holds_the_day_read(known):
    rows = outside(known["out"])
    assert as_date(rows[0]["day"]) == datetime.date(2026, 1, 5)
    assert as_date(rows[2]["day"]) == datetime.date(2026, 1, 1)


def test_known_receipt_counts_and_fail(known):
    r = receipt(known["out"])
    assert r["check"] == "open_log"
    assert r["result"] == "FAIL"
    assert (r["n_cases"], r["n_fail"], r["n_pass"]) == (7, 4, 3)
    assert r["input_fp"]
    assert r["tool_fp"]
    assert r["pass_line"]


def test_known_output_columns_and_types(known):
    o = pq.ParquetFile(os.path.join(known["out"], "outside.parquet")).schema_arrow
    for name in ("run_id", "opened_utc", "path", "mode", "day"):
        assert name in o.names, name
    assert pa.types.is_timestamp(o.field("opened_utc").type)
    assert pa.types.is_date(o.field("day").type)
    u = pq.ParquetFile(os.path.join(known["out"], "unlogged.parquet")).schema_arrow
    for name in ("code_file", "line", "call"):
        assert name in u.names, name
    assert pa.types.is_integer(u.field("line").type)


def test_known_clean_run_passes_with_empty_tables(clean):
    assert clean["code"] == 0
    assert outside(clean["out"]) == []
    assert unlogged(clean["out"]) == []
    r = receipt(clean["out"])
    assert r["result"] == "PASS"
    assert (r["n_cases"], r["n_fail"], r["n_pass"]) == (3, 0, 3)


def test_known_empty_tables_keep_their_columns(clean):
    o = pq.ParquetFile(os.path.join(clean["out"], "outside.parquet")).schema_arrow.names
    u = pq.ParquetFile(os.path.join(clean["out"], "unlogged.parquet")).schema_arrow.names
    assert {"run_id", "opened_utc", "path", "mode", "day"} <= set(o)
    assert {"code_file", "line", "call"} <= set(u)


def test_known_other_runs_never_change_the_result(known):
    """runB's row inside runA's file and runC's own log (shut days, same times) are never judged."""
    paths = [r["path"] for r in outside(known["out"])]
    assert "/data/x/day_2026-01-09.txt" not in paths
    assert not any("2026-02-" in p for p in paths)


def test_known_allowed_table_date_column_gives_the_same_result(tmp_path):
    folder = str(tmp_path)
    log_dir = os.path.join(folder, "logs")
    write_log(log_dir, "runA", KNOWN)
    table = os.path.join(folder, "days.parquet")
    days = [datetime.date(2026, 1, 2), datetime.date(2026, 1, 3), datetime.date(2026, 1, 4)]
    pq.write_table(pa.table({"d": pa.array(days, type=pa.date32())}), table)
    code, out = run_check(folder, "runA", log_dir, days=["--allowed-days", table, "--day-column", "d"])
    assert code == 1
    assert [r["path"] for r in outside(out)] == KNOWN_OUTSIDE
    r = receipt(out)
    assert (r["result"], r["n_cases"], r["n_fail"]) == ("FAIL", 7, 4)


def test_known_allowed_table_is_a_list_not_a_range(tmp_path):
    """A table of 2026-01-02 and 2026-01-04 does not allow 2026-01-03; text days read with --day-format."""
    folder = str(tmp_path)
    log_dir = os.path.join(folder, "logs")
    rows = [("r", at(0), "/a/2026-01-02.txt", "r"), ("r", at(1), "/a/2026-01-03.txt", "r"),
            ("r", at(2), "/a/2026-01-04.txt", "r")]
    write_log(log_dir, "r", rows)
    table = os.path.join(folder, "days.parquet")
    pq.write_table(pa.table({"day": ["2026-01-02", "2026-01-04"]}), table)
    code, out = run_check(folder, "r", log_dir, days=["--allowed-days", table, "--day-column", "day"],
                          pattern=r"\d{4}-\d{2}-\d{2}", fmt="%Y-%m-%d")
    assert code == 1
    got = outside(out)
    assert [r["path"] for r in got] == ["/a/2026-01-03.txt"]
    assert as_date(got[0]["day"]) == datetime.date(2026, 1, 3)


def test_known_any_pattern_and_format_from_the_caller(tmp_path):
    folder = str(tmp_path)
    log_dir = os.path.join(folder, "logs")
    rows = [("g", at(0), "/b/k20251231v.bin", "r"), ("g", at(1), "/b/k20260101v.bin", "r"),
            ("g", at(2), "/b/20260101.bin", "r"), ("g", at(3), "/b/plain.bin", "r")]
    write_log(log_dir, "g", rows)
    code, out = run_check(folder, "g", log_dir, days=["--first-day", "2026-01-01", "--last-day", "2026-01-01"],
                          pattern=r"k\d{8}v", fmt="k%Y%m%dv")
    assert code == 1
    got = outside(out)
    assert [r["path"] for r in got] == ["/b/k20251231v.bin"]
    assert as_date(got[0]["day"]) == datetime.date(2025, 12, 31)


# ---------- known answers: the code scan ----------

@pytest.fixture(scope="module")
def scanned(tmp_path_factory):
    """The check of a clean log with a code folder: scan_me.py, sub/inner.py and a file that does not parse."""
    folder = str(tmp_path_factory.mktemp("scan"))
    log_dir = os.path.join(folder, "logs")
    write_log(log_dir, "runA", CLEAN_ROWS)
    code_dir = os.path.join(folder, "prog")
    os.makedirs(os.path.join(code_dir, "sub"))
    write_text(os.path.join(code_dir, "scan_me.py"), SCAN_CODE)
    write_text(os.path.join(code_dir, "sub", "inner.py"), INNER_CODE)
    write_text(os.path.join(code_dir, "broken.py"), "def (:\n")
    write_text(os.path.join(code_dir, "notes.txt"), "pq.x(1)\n")
    shas = {p: sha(os.path.join(code_dir, p)) for p in listing(code_dir) if p.endswith((".py", ".txt"))}
    code, out = run_check(folder, "runA", log_dir, code=code_dir)
    return {"code": code, "out": out, "code_dir": code_dir, "shas": shas}


def rows_of(scanned, name):
    if scanned["code"] is None:
        return None
    return [r for r in unlogged(scanned["out"]) if os.path.basename(r["code_file"]) == name]


def test_known_unlogged_calls_by_line_and_name(scanned):
    rows = rows_of(scanned, "scan_me.py")
    assert rows is not None
    assert sorted(r["line"] for r in rows) == [8, 12, 13]
    by_line = {r["line"]: r["call"] for r in rows}
    assert RT in by_line[8]
    assert "subprocess" in by_line[12]
    assert by_line[13] == "rt"


def test_known_open_and_logged_route_are_no_rows(scanned):
    rows = rows_of(scanned, "scan_me.py")
    assert rows is not None
    lines = {r["line"] for r in rows}
    assert 9 not in lines
    assert 10 not in lines


def test_known_folder_scan_reads_every_py_file_below(scanned):
    inner = rows_of(scanned, "inner.py")
    assert inner is not None
    assert [r["line"] for r in inner] == [5]
    assert "system" in inner[0]["call"]
    assert rows_of(scanned, "notes.txt") == []


def test_planted_file_that_does_not_parse_is_one_unparsed_row(scanned):
    rows = rows_of(scanned, "broken.py")
    assert rows is not None
    assert len(rows) == 1
    assert rows[0]["call"] == "unparsed"


def test_known_unlogged_rows_sorted_by_file_then_line(scanned):
    assert scanned["code"] is not None
    rows = unlogged(scanned["out"])
    keys = [(r["code_file"], r["line"]) for r in rows]
    assert keys == sorted(keys)
    assert len(rows) == 5


def test_known_scan_does_not_change_the_outside_rows(scanned):
    assert scanned["code"] is not None
    assert outside(scanned["out"]) == []
    r = receipt(scanned["out"])
    assert (r["n_cases"], r["n_fail"]) == (3, 0)


def test_planted_code_files_left_unchanged(scanned):
    assert scanned["code"] is not None
    for p, before in scanned["shas"].items():
        assert sha(os.path.join(scanned["code_dir"], p)) == before, p


# ---------- planted inputs: the check ----------

def test_planted_input_log_left_unchanged(known):
    assert known["code"] is not None
    assert sha(known["log"]) == known["sha"]


def test_planted_missing_log_is_fail_never_pass(tmp_path):
    folder = str(tmp_path)
    log_dir = os.path.join(folder, "logs")
    write_log(log_dir, "other", CLEAN_ROWS)
    code, out = run_check(folder, "runA", log_dir)
    assert code == 1
    assert outside(out) == []
    assert receipt(out)["result"] == "FAIL"


def test_planted_unreadable_log_is_fail(tmp_path):
    folder = str(tmp_path)
    log_dir = os.path.join(folder, "logs")
    os.makedirs(log_dir)
    with open(os.path.join(log_dir, "runA.parquet"), "wb") as f:
        f.write(b"not a parquet file at all")
    code, out = run_check(folder, "runA", log_dir)
    assert code == 1
    assert outside(out) == []
    assert receipt(out)["result"] == "FAIL"


def test_planted_log_without_its_columns_is_fail(tmp_path):
    folder = str(tmp_path)
    log_dir = os.path.join(folder, "logs")
    os.makedirs(log_dir)
    pq.write_table(pa.table({"run_id": ["runA"], "path": ["/x/day_2026-01-03.txt"]}),
                   os.path.join(log_dir, "runA.parquet"))
    code, out = run_check(folder, "runA", log_dir)
    assert code == 1
    assert receipt(out)["result"] == "FAIL"


def refused(tmp_path, change):
    """Run the check with one argument made wrong; return its code and what OUT_DIR holds after."""
    folder = str(tmp_path)
    log_dir = os.path.join(folder, "logs")
    write_log(log_dir, "runA", CLEAN_ROWS)
    table = os.path.join(folder, "days.parquet")
    pq.write_table(pa.table({"d": pa.array([datetime.date(2026, 1, 3)], type=pa.date32())}), table)
    out = os.path.join(folder, "out")
    os.mkdir(out)
    args = {"--run-id": "runA", "--log-dir": log_dir, "--first-day": "2026-01-02", "--last-day": "2026-01-04",
            "--day-pattern": PAT, "--day-format": FMT,
            "--code": write_text(os.path.join(folder, "c.py"), CLEAN_CODE), "--out": out}
    args.update({k: v.replace("TABLE", table) if isinstance(v, str) else v for k, v in change.items()})
    argv = ["check"]
    for k, v in args.items():
        if v is not None:
            argv += [k, v]
    return call_main(argv), listing(out)


def test_planted_both_allowed_day_forms_are_refused(tmp_path):
    code, left = refused(tmp_path, {"--allowed-days": "TABLE", "--day-column": "d"})
    assert code == 2
    assert left == []


def test_planted_no_allowed_day_form_is_refused(tmp_path):
    code, left = refused(tmp_path, {"--first-day": None, "--last-day": None})
    assert code == 2
    assert left == []


def test_planted_pattern_that_does_not_compile_is_refused(tmp_path):
    code, left = refused(tmp_path, {"--day-pattern": r"day_(\d{4}"})
    assert code == 2
    assert left == []


def test_planted_missing_code_path_is_refused(tmp_path):
    code, left = refused(tmp_path, {"--code": os.path.join(str(tmp_path), "no_such_code.py")})
    assert code == 2
    assert left == []


def test_planted_missing_run_id_is_refused(tmp_path):
    code, left = refused(tmp_path, {"--run-id": None})
    assert code == 2
    assert left == []


# ---------- part 1: the log, by the start command and by the import route ----------

def prepare_proof(folder):
    data = os.path.join(folder, "data")
    os.makedirs(data)
    for name in ("day_2026-01-03.txt", "day_2026-01-09.txt"):
        write_text(os.path.join(data, name), "some bytes\n")
    return data, write_text(os.path.join(folder, "prog.py"), PROOF_PROG)


@pytest.fixture(scope="module")
def proof(tmp_path_factory):
    """The look-up proof: a program run under the start command opens an allowed day, a shut day and a no-day file
    (by a relative path, for writing) and exits 4; then the same program without the shut-day open, exiting 0."""
    folder = str(tmp_path_factory.mktemp("proof"))
    data, prog = prepare_proof(folder)
    log_dir = os.path.join(folder, "logs")
    os.makedirs(log_dir)
    start = datetime.datetime.now(UTC)
    code_a = call_main(["run", "--run-id", "proofA", "--log-dir", log_dir, "--", prog, data, "shut", "4"])
    code_b = call_main(["run", "--run-id", "proofB", "--log-dir", log_dir, "--", prog, data, "open", "0"])
    end = datetime.datetime.now(UTC)
    found = {}
    if code_a is not None:
        found["a"] = run_check(folder, "proofA", log_dir, code=prog, name="out_a")
        found["b"] = run_check(folder, "proofB", log_dir, code=prog, name="out_b")
    return {"code_a": code_a, "code_b": code_b, "data": data, "log_dir": log_dir, "start": start, "end": end,
            "checks": found}


def log_rows(log_dir, run_id):
    path = os.path.join(log_dir, f"{run_id}.parquet")
    assert os.path.exists(path), path
    return read_all(path).to_pylist()


def planted_rows(rows, data):
    return [r for r in rows if os.path.dirname(os.path.realpath(r["path"])) == os.path.realpath(data)]


def test_known_run_gives_the_child_exit_code(proof):
    assert proof["code_a"] == 4
    assert proof["code_b"] == 0


def test_known_run_log_holds_each_planted_open_with_mode(proof):
    assert proof["code_a"] is not None
    rows = planted_rows(log_rows(proof["log_dir"], "proofA"), proof["data"])
    names = sorted((os.path.basename(r["path"]), "w" in r["mode"]) for r in rows)
    assert names == [("day_2026-01-03.txt", False), ("day_2026-01-09.txt", False), ("nodate_out.txt", True)]
    assert all("r" in r["mode"] for r in rows if not r["path"].endswith("nodate_out.txt"))


def test_known_run_log_paths_absolute_run_id_given_times_utc(proof):
    assert proof["code_a"] is not None
    rows = log_rows(proof["log_dir"], "proofA")
    assert rows
    assert all(r["run_id"] == "proofA" for r in rows)
    assert all(os.path.isabs(r["path"]) for r in rows)
    lo = proof["start"].replace(microsecond=0) - datetime.timedelta(seconds=1)
    hi = proof["end"] + datetime.timedelta(seconds=1)
    for r in planted_rows(rows, proof["data"]):
        assert lo <= as_utc(r["opened_utc"]) <= hi


def test_known_run_log_columns_and_own_write_not_logged(proof):
    assert proof["code_a"] is not None
    schema = pq.ParquetFile(os.path.join(proof["log_dir"], "proofA.parquet")).schema_arrow
    assert {"run_id", "opened_utc", "path", "mode"} <= set(schema.names)
    assert pa.types.is_timestamp(schema.field("opened_utc").type)
    assert schema.field("opened_utc").type.tz in ("UTC", "+00:00", "Etc/UTC")
    rows = log_rows(proof["log_dir"], "proofA")
    assert not any(r["path"].endswith("proofA.parquet") for r in rows)


def test_known_proof_check_fails_with_exactly_the_shut_day(proof):
    assert proof["checks"], "no code"
    code, out = proof["checks"]["a"]
    assert code == 1
    rows = outside(out)
    assert len(rows) == 1
    assert rows[0]["path"].endswith("day_2026-01-09.txt")
    assert as_date(rows[0]["day"]) == datetime.date(2026, 1, 9)
    assert unlogged(out) == []
    assert receipt(out)["result"] == "FAIL"


def test_known_proof_check_passes_without_the_shut_day(proof):
    assert proof["checks"], "no code"
    code, out = proof["checks"]["b"]
    assert code == 0
    assert outside(out) == []
    assert receipt(out)["result"] == "PASS"


def test_recount_proof_receipt_counts_from_the_log_itself(proof):
    """n_cases is every logged open of the run (the interpreter's own too): recounted from the log by pyarrow."""
    assert proof["checks"], "no code"
    for key, run_id, n_fail in (("a", "proofA", 1), ("b", "proofB", 0)):
        n = sum(1 for r in log_rows(proof["log_dir"], run_id) if r["run_id"] == run_id)
        r = receipt(proof["checks"][key][1])
        assert (r["n_cases"], r["n_fail"], r["n_pass"]) == (n, n_fail, n - n_fail), key


def test_planted_run_without_run_id_is_refused_and_writes_no_log(tmp_path):
    folder = str(tmp_path)
    data, prog = prepare_proof(folder)
    log_dir = os.path.join(folder, "logs")
    os.makedirs(log_dir)
    code = call_main(["run", "--log-dir", log_dir, "--", prog, data, "open", "0"])
    assert code == 2
    assert listing(log_dir) == []


@pytest.fixture(scope="module")
def imported(tmp_path_factory):
    """A program that imports open_log_hook first, with the run id and log folder in its environment."""
    folder = str(tmp_path_factory.mktemp("imported"))
    data, _ = prepare_proof(folder)
    prog = write_text(os.path.join(folder, "imp.py"), IMPORT_PROG)
    log_dir = os.path.join(folder, "logs")
    os.makedirs(log_dir)
    where = src_dir()
    if where is None:
        return {"ok": False}
    env = dict(os.environ, OPEN_LOG_RUN_ID="impA", OPEN_LOG_DIR=log_dir)
    done = subprocess.run([sys.executable, "-B", prog, where, data], env=env, capture_output=True, text=True,
                          timeout=120, check=False)
    check = run_check(folder, "impA", log_dir, code=prog)
    return {"ok": True, "done": done, "data": data, "log_dir": log_dir, "check": check}


def test_known_import_route_logs_with_the_environment_run_id(imported):
    assert imported["ok"], "no code"
    assert imported["done"].returncode == 0, imported["done"].stderr
    rows = log_rows(imported["log_dir"], "impA")
    assert all(r["run_id"] == "impA" for r in rows)
    names = sorted(os.path.basename(r["path"]) for r in planted_rows(rows, imported["data"]))
    assert names == ["day_2026-01-03.txt", "day_2026-01-08.parquet"]


def test_known_logged_returns_the_path_and_records_its_mode(imported):
    assert imported["ok"], "no code"
    assert imported["done"].stdout.strip() == imported["data"] + "/day_2026-01-08.parquet"
    rows = planted_rows(log_rows(imported["log_dir"], "impA"), imported["data"])
    modes = {os.path.basename(r["path"]): r["mode"] for r in rows}
    assert modes["day_2026-01-08.parquet"] == "rb"


def test_known_import_route_check_finds_the_logged_shut_day(imported):
    assert imported["ok"], "no code"
    code, out = imported["check"]
    assert code == 1
    rows = outside(out)
    assert [os.path.basename(r["path"]) for r in rows] == ["day_2026-01-08.parquet"]
    assert unlogged(out) == []


# ---------- rules that always hold (hypothesis), with a recount by construction ----------

PATTERNS = [(PAT, FMT, "day_%Y-%m-%d"), (r"\d{8}", "%Y%m%d", "%Y%m%d"), (r"d=\d{4}_\d{2}_\d{2}", "d=%Y_%m_%d",
                                                                     "d=%Y_%m_%d")]
BASE_DAY = datetime.date(2026, 1, 1)


@st.composite
def logs(draw):
    n = draw(st.integers(min_value=1, max_value=12))
    entries = [draw(st.lists(st.integers(min_value=0, max_value=12), min_size=0, max_size=2)) for _ in range(n)]
    first = draw(st.integers(min_value=0, max_value=12))
    last = draw(st.integers(min_value=first, max_value=12))
    pick = draw(st.integers(min_value=0, max_value=len(PATTERNS) - 1))
    seed = draw(st.integers(min_value=0, max_value=1000))
    return entries, first, last, pick, seed


def build_path(i, offsets, out_fmt):
    parts = [(BASE_DAY + datetime.timedelta(days=o)).strftime(out_fmt) for o in offsets]
    return "/p/" + "/".join([f"f{i}"] + parts) + ".x"


@settings(max_examples=8, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(logs())
def test_property_outside_rows_follow_the_planted_days(case):
    """Expected outside opens come from how the paths were built (the offsets), never from reading them back."""
    entries, first, last, pick, seed = case
    pattern, fmt, out_fmt = PATTERNS[pick]
    rows, expect = [], []
    for i, offsets in enumerate(entries):
        path = build_path(i, offsets, out_fmt)
        rows.append(("h", at(i), path, "r"))
        if any(o < first or o > last for o in offsets):
            expect.append(path)
    days = ["--first-day", (BASE_DAY + datetime.timedelta(days=first)).isoformat(),
            "--last-day", (BASE_DAY + datetime.timedelta(days=last)).isoformat()]
    with tempfile.TemporaryDirectory() as folder:
        log_dir = os.path.join(folder, "logs")
        write_log(log_dir, "h", rows, seed=seed)
        code, out = run_check(folder, "h", log_dir, days=days, pattern=pattern, fmt=fmt)
        assert code == (1 if expect else 0)
        got = outside(out)
        assert [r["path"] for r in got] == expect
        r = receipt(out)
        assert (r["n_cases"], r["n_fail"], r["n_pass"]) == (len(rows), len(expect), len(rows) - len(expect))
        assert r["result"] == ("FAIL" if expect else "PASS")


@settings(max_examples=4, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(st.integers(min_value=0, max_value=10_000))
def test_property_shuffled_log_gives_the_same_outputs(seed):
    with tempfile.TemporaryDirectory() as folder:
        log_dir = os.path.join(folder, "logs")
        write_log(log_dir, "runA", KNOWN, seed=seed)
        code, out = run_check(folder, "runA", log_dir)
        assert code == 1
        assert [r["path"] for r in outside(out)] == KNOWN_OUTSIDE


def test_recount_outside_rows_by_date_ordinals(known):
    """A separate recount: split each known path on '/', '_' and '.', take every Y-M-D triple that is a real date,
    compare ordinals with the allowed range; a triple that is no date counts as outside."""
    assert known["code"] is not None
    lo, hi = datetime.date(2026, 1, 2).toordinal(), datetime.date(2026, 1, 4).toordinal()
    expect = []
    for run_id, _, path, _ in sorted(KNOWN, key=lambda r: r[1]):
        if run_id != "runA":
            continue
        bad = False
        for word in path.replace("/", " ").replace(".", " ").split():
            for piece in word.split("_"):
                bits = piece.split("-")
                if len(bits) == 3 and all(b.isdigit() for b in bits) and len(bits[0]) == 4:
                    try:
                        o = datetime.date(int(bits[0]), int(bits[1]), int(bits[2])).toordinal()
                    except ValueError:
                        bad = True
                        continue
                    bad = bad or not lo <= o <= hi
        if bad:
            expect.append(path)
    assert [r["path"] for r in outside(known["out"])] == expect


# ---------- speed ----------

def test_speed_five_thousand_opens_checked_under_20_seconds(tmp_path):
    folder = str(tmp_path)
    log_dir = os.path.join(folder, "logs")
    rows = []
    for i in range(5000):
        day = BASE_DAY + datetime.timedelta(days=i % 40)
        path = f"/s/day_{day.isoformat()}/part{i}.parquet" if i % 3 else f"/s/nodate/part{i}.bin"
        rows.append(("speed", T0 + datetime.timedelta(milliseconds=i), path, "rb"))
    write_log(log_dir, "speed", rows)
    expect = sum(1 for i in range(5000) if i % 3 and not 1 <= i % 40 <= 3)
    start = time.monotonic()
    code, out = run_check(folder, "speed", log_dir)
    secs = time.monotonic() - start
    assert code == 1
    assert secs < 20.0, secs
    assert receipt(out)["n_fail"] == expect
