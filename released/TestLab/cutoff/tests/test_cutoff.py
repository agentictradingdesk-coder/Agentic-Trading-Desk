"""Tests for cutoff, written from SCOPE.md, ARCHITECTURE.md, the card and the claims (answers.toml) only, before the code.

The tool is driven in-process through its entry cutoff.main(argv) (ARCHITECTURE 6.1 L5), with the same arguments as its
one command. Exit 0 = done (PASS or FAIL receipt), 2 = bad arguments or input (nothing written), 3 = findings.parquet
already in OUT_DIR. The tools under test are small scripts the tests write (modes: leak, lead2, clean, fail, extra),
each run by cutoff as its own command. Cutoff runs are few and shared through module fixtures: every cutoff run starts
several child processes, and the suite must stay short for the planted-fault level (T3).
"""
import datetime
import glob
import hashlib
import importlib
import os
import random
import re
import sys
import tempfile
import time

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

UTC = datetime.timezone.utc
BASE = datetime.datetime(2026, 1, 5, 9, 0, tzinfo=UTC)
TS = pa.timestamp("us", tz="UTC")
IN_SCHEMA = pa.schema([("id", pa.int64()), ("t", TS), ("x", pa.int64())])
MISSING_TEXT = {None, "", "None", "none", "null", "NULL", "nan", "NaN", "<NA>", "NA"}

TOOL_CODE = '''
import sys
import pyarrow as pa
import pyarrow.parquet as pq

TS = pa.timestamp("us", tz="UTC")
BASE = [("id", pa.int64()), ("t", TS), ("x", pa.int64())]
SCHEMAS = {
    "leak": pa.schema(BASE + [("nxt", pa.int64())]),
    "lead2": pa.schema([("id", pa.int64()), ("t", TS), ("y", pa.int64())]),
    "clean": pa.schema([("id", pa.int64()), ("ts", TS), ("y", pa.int64())]),
    "fail": pa.schema(BASE),
    "extra": pa.schema(BASE),
}


def build(rows, mode, full):
    n = len(rows)
    if mode == "fail" and n < full:
        sys.stderr.write("BOOM_SHORT_INPUT\\n")
        sys.exit(1)
    out = []
    for i, r in enumerate(rows):
        if mode == "leak":
            out.append({"id": r["id"], "t": r["t"], "x": r["x"], "nxt": rows[i + 1]["x"] if i + 1 < n else None})
        elif mode == "lead2":
            out.append({"id": r["id"], "t": r["t"], "y": rows[i + 2]["x"] if i + 2 < n else None})
        elif mode == "clean":
            out.append({"id": r["id"], "ts": r["t"], "y": r["x"] * 3})
        else:
            out.append({"id": r["id"], "t": r["t"], "x": r["x"]})
    if mode == "extra" and n >= full:
        out.append({"id": 99, "t": rows[0]["t"], "x": -1})
    return out


def run_tool():
    src, dst, mode, full = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    pf = pq.ParquetFile(src)
    rows = sorted(pf.read(columns=pf.schema_arrow.names).to_pylist(), key=lambda r: r["t"])
    pq.write_table(pa.Table.from_pylist(build(rows, mode, full), schema=SCHEMAS[mode]), dst)


run_tool()
'''


# ---------- helpers ----------

def run_cutoff(argv):
    """Run cutoff.main with the one command's arguments; return the exit code, or None when there is no code."""
    try:
        cutoff = importlib.import_module("cutoff")
    except ImportError:
        return None
    try:
        code = cutoff.main(argv)
    except SystemExit as stop:
        code = stop.code
    return 0 if code is None else code


def tool_script(folder):
    path = os.path.join(folder, "tool_under_test.py")
    with open(path, "w", encoding="utf-8") as f:
        f.write(TOOL_CODE)
    return path


def run_text(script, mode, full):
    return f"{sys.executable} -B {script} {{input}} {{output}} {mode} {full}"


def times(n, step_min=5):
    return [BASE + datetime.timedelta(minutes=step_min * i) for i in range(n)]


def write_input(path, ts, xs, shuffle_seed=None):
    rows = [{"id": i, "t": t, "x": x} for i, (t, x) in enumerate(zip(ts, xs))]
    if shuffle_seed is not None:
        random.Random(shuffle_seed).shuffle(rows)
    pq.write_table(pa.Table.from_pylist(rows, schema=IN_SCHEMA), str(path))
    return str(path)


def cut_text(dt):
    return dt.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def to_utc(v):
    if v.tzinfo is None:
        v = v.replace(tzinfo=UTC)
    return v.astimezone(UTC).replace(microsecond=0)


def read_all(path):
    pf = pq.ParquetFile(str(path))
    return pf.read(columns=pf.schema_arrow.names)


def findings(out, planted=False):
    rows = read_all(os.path.join(out, "findings.parquet")).to_pylist()
    return [r for r in rows if bool(r["planted"]) == planted]


def cuts(out, planted=False):
    rows = read_all(os.path.join(out, "cuts.parquet")).to_pylist()
    return [r for r in rows if bool(r["planted"]) == planted]


def receipt(out):
    found = []
    for p in glob.glob(os.path.join(out, "**", "*receipt*.parquet"), recursive=True):
        if "written_utc" in pq.ParquetFile(p).schema_arrow.names:
            found.append(p)
    assert len(found) == 1, found
    rows = read_all(found[0]).to_pylist()
    assert len(rows) == 1
    return rows[0]


def key_id(key_text):
    nums = re.findall(r"-?\d+", str(key_text))
    assert nums, key_text
    return int(nums[-1])


def is_missing(text):
    return text in MISSING_TEXT


def same_number(text, value):
    try:
        return float(text) == float(value)
    except (TypeError, ValueError):
        return False


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def listing(folder):
    return sorted(os.path.relpath(p, folder) for p in glob.glob(os.path.join(folder, "**", "*"), recursive=True))


def do_run(folder, ts, xs, mode, cut_args, in_time="t", out_time="t", shuffle_seed=11, name="out"):
    """Write the input and the tool, run cutoff once; return what the tests read."""
    in_dir = os.path.join(folder, "in")
    os.makedirs(in_dir, exist_ok=True)
    inp = write_input(os.path.join(in_dir, "input.parquet"), ts, xs, shuffle_seed)
    before = sha(inp)
    script = tool_script(folder)
    out = os.path.join(folder, name)
    os.mkdir(out)
    argv = ["--run", run_text(script, mode, len(ts)), "--input", inp, "--in-time", in_time,
            "--out-time", out_time, "--key", "id", *cut_args, "--out", out]
    start = time.monotonic()
    code = run_cutoff(argv)
    return {"code": code, "out": out, "inp": inp, "in_dir": in_dir, "sha_before": before,
            "secs": time.monotonic() - start, "ts": ts, "xs": xs}


# ---------- the separate recount (index arithmetic on the sorted input, R9) ----------

def recount(ts, xs, mode, cut_list):
    """{(cut, id, column): with_later value} for modes leak (nxt = next x) and lead2 (y = x two rows on).

    Rows are ids 0..n-1 in time order. A cut keeps m = rows with time at or before it; an output row i <= cut holds
    the value from the full input (n rows) and from the copy (m rows); they differ when the copy lacks the row."""
    n = len(ts)
    step, col = (1, "nxt") if mode == "leak" else (2, "y")
    found = {}
    for c in cut_list:
        m = sum(1 for t in ts if t <= c)
        for i in range(m):
            full = xs[i + step] if i + step < n else None
            cut = xs[i + step] if i + step < m else None
            if full != cut:
                found[(to_utc(c), i, col)] = full
    return found


def as_found(out):
    return {(to_utc(r["cut"]), key_id(r["key"]), r["column"]): r["with_later"] for r in findings(out)}


# ---------- module runs (shared) ----------

T6 = times(6)
X6 = [10, 20, 30, 40, 50, 60]
LEAK_CUTS = [T6[1], T6[3] + datetime.timedelta(seconds=150), T6[5]]


@pytest.fixture(scope="module")
def leak(tmp_path_factory):
    """Leak tool (nxt = the next row's x), shuffled input, cuts: at t1, between t3 and t4, at the last time t5."""
    folder = str(tmp_path_factory.mktemp("leak"))
    return do_run(folder, T6, X6, "leak", ["--cuts", ",".join(cut_text(c) for c in LEAK_CUTS)])


@pytest.fixture(scope="module")
def clean(tmp_path_factory):
    """Clean tool that renames the time column (t in, ts out), cuts at t1 and t3."""
    folder = str(tmp_path_factory.mktemp("clean"))
    return do_run(folder, T6, X6, "clean", ["--cuts", f"{cut_text(T6[1])},{cut_text(T6[3])}"], out_time="ts")


@pytest.fixture(scope="module")
def last_only(tmp_path_factory):
    """Clean tool, one cut at the last input time: no row is hidden, so the planted column cannot be caught."""
    folder = str(tmp_path_factory.mktemp("last"))
    return do_run(folder, T6, X6, "clean", ["--cuts", cut_text(T6[5])], out_time="ts")


@pytest.fixture(scope="module")
def failing(tmp_path_factory):
    """A tool that fails on any input shorter than the full one, one cut at t2."""
    folder = str(tmp_path_factory.mktemp("fail"))
    return do_run(folder, T6, X6, "fail", ["--cuts", cut_text(T6[2])])


@pytest.fixture(scope="module")
def extra(tmp_path_factory):
    """A tool that adds a row (id 99 at t0) only when it sees the full input, one cut at t2."""
    folder = str(tmp_path_factory.mktemp("extra"))
    return do_run(folder, T6, X6, "extra", ["--cuts", cut_text(T6[2])])


T4 = times(4, step_min=7)
X4 = [5, 6, 7, 8]


@pytest.fixture(scope="module")
def seeded(tmp_path_factory):
    """Two runs with --random 2 --seed 5 (leak tool), one with --random 9 --seed 1 on 4 input times."""
    folder = str(tmp_path_factory.mktemp("seeded"))
    a = do_run(folder, T4, X4, "leak", ["--random", "2", "--seed", "5"], name="a")
    b = do_run(folder, T4, X4, "leak", ["--random", "2", "--seed", "5"], name="b")
    c = do_run(folder, T4, X4, "leak", ["--random", "9", "--seed", "1"], name="c")
    return a, b, c


def ok(run):
    assert run["code"] == 0, run["code"]
    return run["out"]


# ---------- known answers ----------

def test_known_leak_findings_cut_key_column_values(leak):
    out = ok(leak)
    rows = findings(out)
    got = {(to_utc(r["cut"]), key_id(r["key"]), r["column"]) for r in rows}
    assert got == {(to_utc(T6[1]), 1, "nxt"), (to_utc(LEAK_CUTS[1]), 3, "nxt")}
    by_id = {key_id(r["key"]): r for r in rows}
    assert same_number(by_id[1]["with_later"], 30)
    assert same_number(by_id[3]["with_later"], 50)
    assert is_missing(by_id[1]["without_later"])
    assert is_missing(by_id[3]["without_later"])


def test_known_leak_cuts_rows_and_counts(leak):
    out = ok(leak)
    rows = {to_utc(r["cut"]): r for r in cuts(out)}
    assert set(rows) == {to_utc(c) for c in LEAK_CUTS}
    expect = {to_utc(T6[1]): (2, 1), to_utc(LEAK_CUTS[1]): (4, 1), to_utc(T6[5]): (6, 0)}
    for c, (n_rows, n_find) in expect.items():
        assert rows[c]["n_rows_full"] == n_rows
        assert rows[c]["n_rows_cut"] == n_rows
        assert rows[c]["n_findings"] == n_find


def test_known_leak_receipt_fail_with_counts(leak):
    r = receipt(ok(leak))
    assert r["check"] == "cutoff"
    assert r["result"] == "FAIL"
    assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (3, 1, 2)
    assert r["input_fp"]
    assert r["tool_fp"]
    assert r["pass_line"]


def test_known_clean_tool_gives_no_finding_and_pass(clean):
    out = ok(clean)
    assert findings(out) == []
    rows = {to_utc(r["cut"]): r for r in cuts(out)}
    assert set(rows) == {to_utc(T6[1]), to_utc(T6[3])}
    for c, n_rows in ((to_utc(T6[1]), 2), (to_utc(T6[3]), 4)):
        assert (rows[c]["n_rows_full"], rows[c]["n_rows_cut"], rows[c]["n_findings"]) == (n_rows, n_rows, 0)
    r = receipt(out)
    assert r["result"] == "PASS"
    assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (2, 2, 0)


def test_known_output_columns_and_types(clean):
    out = ok(clean)
    f = pq.ParquetFile(os.path.join(out, "findings.parquet")).schema_arrow
    for name in ("cut", "key", "column", "with_later", "without_later", "planted"):
        assert name in f.names, name
    assert pa.types.is_timestamp(f.field("cut").type)
    for name in ("key", "column", "with_later", "without_later"):
        assert pa.types.is_string(f.field(name).type) or pa.types.is_large_string(f.field(name).type), name
    assert pa.types.is_boolean(f.field("planted").type)
    c = pq.ParquetFile(os.path.join(out, "cuts.parquet")).schema_arrow
    for name in ("n_rows_full", "n_rows_cut", "n_findings"):
        assert pa.types.is_integer(c.field(name).type), name
    assert pa.types.is_timestamp(c.field("cut").type)
    assert pa.types.is_boolean(c.field("planted").type)


def test_known_row_in_one_run_only_is_a_finding(extra):
    out = ok(extra)
    rows = findings(out)
    assert len(rows) == 1
    r = rows[0]
    assert to_utc(r["cut"]) == to_utc(T6[2])
    assert key_id(r["key"]) == 99
    assert r["column"] in (None, "")
    assert not is_missing(r["with_later"])
    assert is_missing(r["without_later"])
    assert receipt(out)["result"] == "FAIL"


# ---------- the cut-off itself ----------

def test_cutoff_row_at_the_cut_is_kept_and_rows_after_it_are_not_compared(leak):
    """A cut at t1 keeps the row at t1 (at or before): its nxt differs, so it is a finding; the rows after t1 are
    never compared at that cut, so no finding at t1 names id 2..5."""
    out = ok(leak)
    at_t1 = [key_id(r["key"]) for r in findings(out) if to_utc(r["cut"]) == to_utc(T6[1])]
    assert at_t1 == [1]
    row = [r for r in cuts(out) if to_utc(r["cut"]) == to_utc(T6[1])][0]
    assert row["n_rows_full"] == 2


def test_cutoff_cut_between_input_times_keeps_rows_before_it(leak):
    out = ok(leak)
    between = [key_id(r["key"]) for r in findings(out) if to_utc(r["cut"]) == to_utc(LEAK_CUTS[1])]
    assert between == [3]


# ---------- planted inputs ----------

def test_planted_next_row_column_is_caught(leak):
    out = ok(leak)
    planted = findings(out, planted=True)
    assert len(planted) >= 1
    assert {r["column"] for r in planted} == {"planted_next"}
    assert all(to_utc(r["cut"]) != to_utc(T6[5]) for r in planted)
    assert len(cuts(out, planted=True)) == 1


def test_planted_check_caught_on_clean_tool_too(clean):
    out = ok(clean)
    assert len(findings(out, planted=True)) >= 1
    assert len(cuts(out, planted=True)) == 1


def test_planted_missed_when_no_cut_hides_a_row_gives_fail(last_only):
    out = ok(last_only)
    assert findings(out) == []
    assert findings(out, planted=True) == []
    r = receipt(out)
    assert (r["n_cases"], r["n_pass"], r["n_fail"]) == (1, 1, 0)
    assert r["result"] == "FAIL"


def test_planted_failing_tool_run_is_a_finding_with_its_error(failing):
    out = ok(failing)
    rows = findings(out)
    assert len(rows) == 1
    assert to_utc(rows[0]["cut"]) == to_utc(T6[2])
    assert rows[0]["column"] in (None, "")
    assert "BOOM_SHORT_INPUT" in rows[0]["with_later"]
    assert [r["n_findings"] for r in cuts(out)] == [1]
    r = receipt(out)
    assert r["result"] == "FAIL"
    assert (r["n_cases"], r["n_fail"]) == (1, 1)


def test_planted_input_file_left_unchanged(leak):
    ok(leak)
    assert sha(leak["inp"]) == leak["sha_before"]
    assert listing(leak["in_dir"]) == ["input.parquet"]


def refused(tmp_path, change):
    """Run cutoff with one argument made wrong; return its code and what OUT_DIR holds after."""
    folder = str(tmp_path)
    inp = write_input(os.path.join(folder, "input.parquet"), T6, X6)
    script = tool_script(folder)
    out = os.path.join(folder, "out")
    os.mkdir(out)
    args = {"--run": run_text(script, "clean", 6), "--input": inp, "--in-time": "t", "--out-time": "ts",
            "--key": "id", "--cuts": cut_text(T6[1]), "--out": out}
    args.update(change)
    argv = []
    for k, v in args.items():
        if v is not None:
            argv += [k, v]
    return run_cutoff(argv), listing(out)


def test_planted_run_text_without_output_is_refused(tmp_path):
    script = tool_script(str(tmp_path))
    code, left = refused(tmp_path, {"--run": f"{sys.executable} -B {script} {{input}} clean 6"})
    assert code == 2
    assert left == []


def test_planted_missing_in_time_column_is_refused(tmp_path):
    code, left = refused(tmp_path, {"--in-time": "no_such_column"})
    assert code == 2
    assert left == []


def test_planted_cuts_and_random_together_are_refused(tmp_path):
    code, left = refused(tmp_path, {"--random": "2", "--seed": "1"})
    assert code == 2
    assert left == []


def test_planted_no_cuts_at_all_is_refused(tmp_path):
    code, left = refused(tmp_path, {"--cuts": None})
    assert code == 2
    assert left == []


def test_planted_findings_already_in_out_dir_is_refused(tmp_path):
    folder = str(tmp_path)
    out = os.path.join(folder, "out")
    os.mkdir(out)
    old = os.path.join(out, "findings.parquet")
    with open(old, "wb") as f:
        f.write(b"keep me")
    inp = write_input(os.path.join(folder, "input.parquet"), T6, X6)
    argv = ["--run", run_text(tool_script(folder), "clean", 6), "--input", inp, "--in-time", "t",
            "--out-time", "ts", "--key", "id", "--cuts", cut_text(T6[1]), "--out", out]
    assert run_cutoff(argv) == 3
    with open(old, "rb") as f:
        assert f.read() == b"keep me"


# ---------- random cuts and same output ----------

def test_known_random_cuts_are_distinct_input_times(seeded):
    a, _, c = seeded
    got = [to_utc(r["cut"]) for r in cuts(ok(a))]
    assert len(got) == 2
    assert len(set(got)) == 2
    assert set(got) <= {to_utc(t) for t in T4}
    assert sorted(to_utc(r["cut"]) for r in cuts(ok(c))) == [to_utc(t) for t in T4]


def test_known_same_seed_gives_same_cuts_and_findings(seeded):
    a, b, _ = seeded
    for name in ("cuts", "findings"):
        rows_a = sorted(cuts(ok(a)) if name == "cuts" else findings(ok(a)), key=repr)
        rows_b = sorted(cuts(ok(b)) if name == "cuts" else findings(ok(b)), key=repr)
        assert rows_a == rows_b, name
    ra, rb = receipt(a["out"]), receipt(b["out"])
    assert (ra["result"], ra["n_cases"], ra["n_pass"], ra["n_fail"]) == (rb["result"], rb["n_cases"], rb["n_pass"],
                                                                        rb["n_fail"])


# ---------- recount by separate code ----------

def test_recount_leak_findings_match_index_arithmetic(leak):
    out = ok(leak)
    expect = recount(T6, X6, "leak", LEAK_CUTS)
    got = as_found(out)
    assert set(got) == set(expect)
    for k, v in expect.items():
        assert same_number(got[k], v), (k, got[k], v)


def test_recount_random_cut_findings_match(seeded):
    _, _, c = seeded
    out = ok(c)
    expect = recount(T4, X4, "leak", T4)
    assert set(as_found(out)) == set(expect)
    r = receipt(out)
    n_fail = len({k[0] for k in expect})
    assert (r["n_cases"], r["n_fail"], r["n_pass"]) == (4, n_fail, 4 - n_fail)


# ---------- rules that always hold (hypothesis) ----------

@st.composite
def cases(draw):
    n = draw(st.integers(min_value=3, max_value=6))
    offsets = sorted(draw(st.lists(st.integers(min_value=0, max_value=600), min_size=n, max_size=n, unique=True)))
    xs = draw(st.lists(st.integers(min_value=0, max_value=99), min_size=n, max_size=n))
    picks = draw(st.lists(st.integers(min_value=0, max_value=n - 1), min_size=1, max_size=2, unique=True))
    shift = draw(st.sampled_from([0, 0, 30]))
    ts = [BASE + datetime.timedelta(minutes=o) for o in offsets]
    cut_list = [ts[i] + datetime.timedelta(seconds=shift) for i in picks]
    return ts, xs, cut_list, draw(st.integers(min_value=0, max_value=1000))


@settings(max_examples=3, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(cases())
def test_property_findings_and_counts_follow_the_recount(case):
    ts, xs, cut_list, seed = case
    with tempfile.TemporaryDirectory() as folder:
        run = do_run(folder, ts, xs, "lead2", ["--cuts", ",".join(cut_text(c) for c in cut_list)], shuffle_seed=seed)
        out = ok(run)
        expect = recount(ts, xs, "lead2", cut_list)
        got = as_found(out)
        assert set(got) == set(expect)
        for k, v in expect.items():
            assert same_number(got[k], v)
        per_cut = {to_utc(r["cut"]): r["n_findings"] for r in cuts(out)}
        assert set(per_cut) == {to_utc(c) for c in cut_list}
        for c in per_cut:
            assert per_cut[c] == sum(1 for k in expect if k[0] == c)
        r = receipt(out)
        n_fail = sum(1 for c in per_cut if per_cut[c] > 0)
        assert (r["n_cases"], r["n_fail"], r["n_pass"]) == (len(per_cut), n_fail, len(per_cut) - n_fail)
        assert sha(run["inp"]) == run["sha_before"]


# ---------- speed ----------

def test_speed_three_thousand_rows_two_cuts_under_30_seconds(tmp_path):
    ts = [BASE + datetime.timedelta(seconds=30 * i) for i in range(3000)]
    xs = [i % 97 for i in range(3000)]
    run = do_run(str(tmp_path), ts, xs, "clean", ["--cuts", f"{cut_text(ts[999])},{cut_text(ts[1999])}"],
                 out_time="ts")
    assert run["code"] == 0
    assert run["secs"] < 30.0, run["secs"]
    assert findings(run["out"]) == []
