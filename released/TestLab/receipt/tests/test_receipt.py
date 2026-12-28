"""Tests for receipt, written from SCOPE.md, ARCHITECTURE.md and the card only (before the code).

The tool is driven through its one command: python -B src/receipt.py DRAFT_PARQUET RECEIPTS_DIR
exit 0 = written (path on stdout), 2 = bad arguments / bad draft, 3 = receipts folder missing or name taken.
"""
import datetime
import math
import os
import subprocess
import sys
import time

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(HOME, "src", "receipt.py")
UTC = datetime.timezone.utc

TS = pa.timestamp("s", tz="UTC")
DRAFT_TYPES = [
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
]
RECEIPT_FIELDS = [n for n, _ in DRAFT_TYPES] + ["written_utc"]
TIME_FIELDS = {n for n, t in DRAFT_TYPES if pa.types.is_timestamp(t)} | {"written_utc"}


def is_utc_time_type(typ):
    """the owner-12-07 13:16Z: parquet stores times in ms or finer, never seconds; the unit is not checked."""
    return pa.types.is_timestamp(typ) and typ.tz == "UTC"


def to_second(v):
    """A time value as a plain UTC datetime to the second, whatever unit it was stored in."""
    assert isinstance(v, datetime.datetime) and v.tzinfo is not None, v
    return datetime.datetime(*v.astimezone(UTC).timetuple()[:6], tzinfo=UTC)


def same(k, a, b):
    return to_second(a) == to_second(b) if k in TIME_FIELDS else a == b


def good():
    return {
        "tool": "where_v2", "tool_fp": "0123456789abcdef", "check": "unit_tests", "input_fp": "fedcba9876543210",
        "pass_line": "all cases pass", "pass_line_utc": datetime.datetime(2026, 12, 1, 8, 0, 0, tzinfo=UTC),
        "started_utc": datetime.datetime(2026, 12, 7, 9, 30, 15, tzinfo=UTC), "result": "PASS",
        "n_cases": 10, "n_pass": 10, "n_fail": 0, "run_s": 1.25,
    }


def make_draft(path, rows, types=None):
    types = types if types is not None else DRAFT_TYPES
    schema = pa.schema([pa.field(n, t) for n, t in types])
    cols = {n: [r.get(n) for r in rows] for n, _ in types}
    pq.write_table(pa.table(cols, schema=schema), path)
    return path


def run(*args):
    return subprocess.run([sys.executable, "-B", SCRIPT, *map(str, args)], capture_output=True, text=True, timeout=60)


def files(d):
    return sorted(f for f in os.listdir(d) if not f.startswith("."))


@pytest.fixture
def dirs(tmp_path):
    out = tmp_path / "receipts"
    out.mkdir()
    return tmp_path, out


def write_ok(tmp, out, row, name="draft.parquet"):
    p = run(make_draft(tmp / name, [row]), out)
    assert p.returncode == 0, p.stderr
    return p


def recount(path):
    """Different code from the tool: row by row through ParquetFile batches to plain Python values."""
    pf = pq.ParquetFile(path)
    rows = []
    for batch in pf.iter_batches():
        rows.extend(batch.to_pylist())
    return pf.schema_arrow, rows


# ---------- known answers ----------

def test_known_valid_draft_writes_one_receipt(dirs):
    tmp, out = dirs
    before = datetime.datetime.now(UTC).replace(microsecond=0)
    p = write_ok(tmp, out, good())
    after = datetime.datetime.now(UTC)
    fs = files(out)
    assert len(fs) == 1 and fs[0].startswith("receipt_") and fs[0].endswith(".parquet")
    path = out / fs[0]
    assert str(path) in p.stdout or fs[0] in p.stdout
    assert os.path.getsize(path) < 10 * 1024
    t = pq.read_table(path)
    assert t.num_rows == 1
    assert t.column_names == RECEIPT_FIELDS
    for n, typ in DRAFT_TYPES:
        if n in TIME_FIELDS:
            assert is_utc_time_type(t.schema.field(n).type), n
        else:
            assert t.schema.field(n).type == typ, n
    assert is_utc_time_type(t.schema.field("written_utc").type)
    row = t.to_pylist()[0]
    for k, v in good().items():
        assert same(k, row[k], v), k
    assert before <= to_second(row["written_utc"]) <= after


def test_known_fail_result_recorded_as_given(dirs):
    tmp, out = dirs
    r = good() | {"result": "FAIL", "n_cases": 7, "n_pass": 4, "n_fail": 3, "run_s": 0.0}
    write_ok(tmp, out, r)
    row = pq.read_table(out / files(out)[0]).to_pylist()[0]
    assert (row["result"], row["n_cases"], row["n_pass"], row["n_fail"], row["run_s"]) == ("FAIL", 7, 4, 3, 0.0)


def test_known_exit_code_zero_and_path_exists(dirs):
    tmp, out = dirs
    p = write_ok(tmp, out, good())
    printed = p.stdout.strip().splitlines()[-1]
    assert os.path.exists(printed) or os.path.exists(out / printed)


# ---------- planted wrong inputs: refused, nothing written ----------

def refused(tmp, out, rows, types=None, code=2):
    p = run(make_draft(tmp / "bad.parquet", rows, types), out)
    assert p.returncode == code, (p.returncode, p.stdout, p.stderr)
    assert "REFUSED" in p.stderr, p.stderr
    assert files(out) == []
    return p


def test_planted_missing_column(dirs):
    refused(*dirs, [good()], [c for c in DRAFT_TYPES if c[0] != "input_fp"])


def test_planted_extra_column(dirs):
    refused(*dirs, [good() | {"log": "x"}], DRAFT_TYPES + [("log", pa.string())])


def test_planted_extra_written_utc_column(dirs):
    refused(*dirs, [good() | {"written_utc": datetime.datetime(2026, 1, 1, tzinfo=UTC)}], DRAFT_TYPES + [("written_utc", TS)])


def test_planted_wrong_type_count_as_text(dirs):
    types = [(n, pa.string()) if n == "n_cases" else (n, t) for n, t in DRAFT_TYPES]
    refused(*dirs, [good() | {"n_cases": "10"}], types)


def test_planted_wrong_type_naive_timestamp(dirs):
    types = [(n, pa.timestamp("s")) if n == "started_utc" else (n, t) for n, t in DRAFT_TYPES]
    refused(*dirs, [good() | {"started_utc": datetime.datetime(2026, 12, 7, 9, 30, 15)}], types)


def test_planted_two_rows(dirs):
    refused(*dirs, [good(), good()])


def test_planted_zero_rows(dirs):
    refused(*dirs, [])


@pytest.mark.parametrize("fp", ["0123456789ABCDEF", "0123456789abcde", "0123456789abcdef0", "0123456789abcdeg", ""])
def test_planted_bad_fingerprint(dirs, fp):
    refused(*dirs, [good() | {"tool_fp": fp}])


def test_planted_bad_input_fingerprint(dirs):
    refused(*dirs, [good() | {"input_fp": "not-a-fingerprint"}])


@pytest.mark.parametrize("res", ["pass", "OK", "", "PASSED"])
def test_planted_bad_result(dirs, res):
    refused(*dirs, [good() | {"result": res}])


@pytest.mark.parametrize("col", ["tool", "check", "pass_line"])
def test_planted_empty_text(dirs, col):
    refused(*dirs, [good() | {col: ""}])


@pytest.mark.parametrize("col", [n for n, _ in DRAFT_TYPES])
def test_planted_null(dirs, col):
    refused(*dirs, [good() | {col: None}])


def test_planted_counts_do_not_add(dirs):
    refused(*dirs, [good() | {"n_cases": 10, "n_pass": 8, "n_fail": 1}])


def test_planted_negative_count(dirs):
    refused(*dirs, [good() | {"n_cases": 0, "n_pass": 1, "n_fail": -1}])


@pytest.mark.parametrize("v", [-0.5, math.nan, math.inf])
def test_planted_bad_run_s(dirs, v):
    refused(*dirs, [good() | {"run_s": v}])


def test_planted_draft_missing(dirs):
    tmp, out = dirs
    p = run(tmp / "nope.parquet", out)
    assert p.returncode == 2 and "REFUSED" in p.stderr and files(out) == []


def test_planted_draft_not_parquet(dirs):
    tmp, out = dirs
    bad = tmp / "draft.parquet"
    bad.write_text("tool,result\nx,PASS\n")
    p = run(bad, out)
    assert p.returncode == 2 and "REFUSED" in p.stderr and files(out) == []


def test_planted_wrong_argument_count(dirs):
    tmp, out = dirs
    for p in (run(make_draft(tmp / "d.parquet", [good()])), run()):
        assert p.returncode == 2 and "usage" in p.stderr.lower(), p.stderr
    assert files(out) == []


def test_planted_receipts_folder_missing(dirs):
    tmp, _ = dirs
    p = run(make_draft(tmp / "d.parquet", [good()]), tmp / "no_such_dir")
    assert p.returncode == 3
    assert not (tmp / "no_such_dir").exists()


def test_planted_never_overwrites(dirs):
    tmp, out = dirs
    write_ok(tmp, out, good())
    first = files(out)[0]
    with open(out / first, "rb") as fh:
        before = fh.read()
    stat = os.stat(out / first)
    p = run(make_draft(tmp / "d2.parquet", [good() | {"result": "FAIL", "n_pass": 9, "n_fail": 1}]), out)
    assert p.returncode in (0, 3)
    with open(out / first, "rb") as fh:
        assert fh.read() == before
    assert os.stat(out / first).st_mtime_ns == stat.st_mtime_ns
    if p.returncode == 0:
        assert len(files(out)) == 2


def test_planted_bad_draft_leaves_existing_receipts_alone(dirs):
    tmp, out = dirs
    write_ok(tmp, out, good())
    first = files(out)
    p = run(make_draft(tmp / "bad.parquet", [good() | {"result": "maybe"}]), out)
    assert p.returncode == 2 and "REFUSED" in p.stderr
    assert files(out) == first


# ---------- cut-off: the R8 order is recorded, not refused (D3) ----------

def test_cutoff_pass_line_after_start_is_recorded(dirs):
    tmp, out = dirs
    r = good() | {"pass_line_utc": datetime.datetime(2026, 12, 7, 10, 0, 0, tzinfo=UTC)}
    write_ok(tmp, out, r)
    row = pq.read_table(out / files(out)[0]).to_pylist()[0]
    assert to_second(row["pass_line_utc"]) > to_second(row["started_utc"])


def test_cutoff_pass_line_equal_to_start_is_recorded(dirs):
    tmp, out = dirs
    r = good() | {"pass_line_utc": good()["started_utc"]}
    write_ok(tmp, out, r)
    assert len(files(out)) == 1


# ---------- recount by different code ----------

def test_recount_equal(dirs):
    tmp, out = dirs
    r = good() | {"tool": "café ünicode", "pass_line": "n_fail == 0 // and \"quotes\"", "run_s": 0.1 + 0.2,
                  "result": "FAIL", "n_cases": 3, "n_pass": 1, "n_fail": 2}
    write_ok(tmp, out, r)
    schema, rows = recount(out / files(out)[0])
    assert len(rows) == 1
    assert [f.name for f in schema] == RECEIPT_FIELDS
    for f in schema:
        assert not isinstance(f.type, pa.ExtensionType), f.name
    row = rows[0]
    for k in r:
        if k in TIME_FIELDS:
            assert same(k, row[k], r[k]), k
        else:
            assert type(row[k]) is type(r[k]) and row[k] == r[k], k
    w = row["written_utc"]
    assert w.tzinfo is not None and w.astimezone(UTC) == to_second(w)


def test_recount_same_values_twice(dirs):
    tmp, out = dirs
    write_ok(tmp, out, good())
    write_ok(tmp, out, good(), name="again.parquet")
    fs = files(out)
    if len(fs) == 2:
        a, b = (recount(out / f)[1][0] for f in fs)
        a.pop("written_utc"), b.pop("written_utc")
        assert a == b


# ---------- properties ----------

hexfp = st.text(alphabet="0123456789abcdef", min_size=16, max_size=16)
words = st.text(alphabet=st.characters(blacklist_categories=("Cs", "Cc")), min_size=1, max_size=40).filter(lambda s: s.strip())
times = st.datetimes(min_value=datetime.datetime(2000, 1, 1), max_value=datetime.datetime(2100, 1, 1),
                     timezones=st.just(UTC)).map(lambda d: d.replace(microsecond=0))


@st.composite
def drafts(draw):
    n_pass = draw(st.integers(0, 10**9))
    n_fail = draw(st.integers(0, 10**9))
    return {
        "tool": draw(words), "tool_fp": draw(hexfp), "check": draw(words), "input_fp": draw(hexfp),
        "pass_line": draw(words), "pass_line_utc": draw(times), "started_utc": draw(times),
        "result": draw(st.sampled_from(["PASS", "FAIL"])), "n_cases": n_pass + n_fail, "n_pass": n_pass,
        "n_fail": n_fail, "run_s": draw(st.floats(0, 1e7, allow_nan=False, allow_infinity=False)),
    }


@settings(max_examples=15, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(r=drafts())
def test_property_valid_draft_round_trips(tmp_path_factory, r):
    tmp = tmp_path_factory.mktemp("p")
    out = tmp / "receipts"
    out.mkdir()
    write_ok(tmp, out, r)
    fs = files(out)
    assert len(fs) == 1
    row = pq.read_table(out / fs[0]).to_pylist()[0]
    for k in r:
        assert same(k, row[k], r[k]), k
    assert list(row) == RECEIPT_FIELDS


@settings(max_examples=10, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(r=drafts(), delta=st.integers(1, 5).flatmap(lambda x: st.sampled_from([x, -x])))
def test_property_counts_that_do_not_add_are_refused(tmp_path_factory, r, delta):
    tmp = tmp_path_factory.mktemp("q")
    out = tmp / "receipts"
    out.mkdir()
    r = r | {"n_cases": r["n_cases"] + delta}
    if r["n_cases"] < 0:
        r["n_cases"] = r["n_pass"] + r["n_fail"] + 1
    refused(tmp, out, [r])


# ---------- speed ----------

def test_speed_one_receipt_under_one_second(dirs):
    tmp, out = dirs
    write_ok(tmp, out, good(), name="warm.parquet")
    d = make_draft(tmp / "timed.parquet", [good()])
    t0 = time.perf_counter()
    p = run(d, out)
    took = time.perf_counter() - t0
    assert p.returncode == 0, p.stderr
    assert took < 1.0, f"one receipt took {took:.2f} s"
