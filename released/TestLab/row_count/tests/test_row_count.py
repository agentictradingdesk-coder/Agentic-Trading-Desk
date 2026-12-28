"""Tests for row_count, written from SCOPE.md, ARCHITECTURE.md and the claims in answers.toml only, before the code.

The tool is driven in-process through its entry: row_count.main(argv) (ARCHITECTURE 6.1 L5), with the same arguments
as its one command: --table TABLE.parquet --column NAME --out OUT_DIR. Exit 0 = done; non-zero = refused.
F1-F9, N1, N5 and N7 are ARCHITECTURE section 3; the claims are answers.toml "claims".
pass_line's text is left untested: answers.toml says empty, ARCHITECTURE D6 fills it (open question, section 19).
"""
import collections
import datetime
import glob
import hashlib
import importlib
import os
import random
import tempfile
import time

import pyarrow as pa
import pyarrow.parquet as pq
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

UTC = datetime.timezone.utc
RECEIPT_FIELDS = {"tool", "tool_fp", "check", "input_fp", "pass_line", "pass_line_utc", "started_utc", "result",
                  "n_cases", "n_pass", "n_fail", "run_s", "written_utc"}


# ---------- helpers ----------

def run(table, column, out):
    """Run row_count.main with the one command's arguments; return the exit code."""
    row_count = importlib.import_module("row_count")
    argv = ["--table", str(table), "--column", column, "--out", str(out)]
    try:
        code = row_count.main(argv)
    except SystemExit as stop:
        code = stop.code
    return 0 if code is None else code


def write(path, cols, schema=None):
    pq.write_table(pa.table(cols, schema=schema), str(path))
    return str(path)


def make_table_and_out(tmp, cols, schema=None):
    table = write(os.path.join(tmp, "table.parquet"), cols, schema)
    out = os.path.join(tmp, "out")
    os.mkdir(out)
    return table, out


def read_all(path):
    pf = pq.ParquetFile(str(path))
    return pf.read(columns=pf.schema_arrow.names)


def counts(out):
    return read_all(os.path.join(out, "counts.parquet"))


def receipt(out):
    found = [p for p in glob.glob(os.path.join(out, "receipt_*.parquet"))
             if os.path.basename(p) != "receipt_draft.parquet"]
    assert len(found) == 1, found
    rows = read_all(found[0]).to_pylist()
    assert len(rows) == 1
    return rows[0]


def sha16(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def file_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def recount(values):
    """Separate recount with collections.Counter; sorted by value, None last (the claims' order)."""
    found = collections.Counter(values)
    keys = sorted(k for k in found if k is not None)
    pairs = [(k, found[k]) for k in keys]
    if None in found:
        pairs.append((None, found[None]))
    return pairs


def as_pairs(tab, column):
    return list(zip(tab.column(column).to_pylist(), tab.column("n_rows").to_pylist()))


# ---------- known answers ----------

def test_known_small_int_table_counts_and_order():
    """F1, F3: one row per distinct value with n_rows, sorted ascending by the value."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"x": pa.array([3, 1, 3, 2, 3, 1], pa.int64())})
        assert run(table, "x", out) == 0
        tab = counts(out)
        assert tab.column_names == ["x", "n_rows"]
        assert as_pairs(tab, "x") == [(1, 2), (2, 1), (3, 3)]
        assert tab.schema.field("n_rows").type == pa.int64()


def test_known_null_is_one_group_last():
    """F2, F3: nulls are one group of their own, once, in the last row."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"s": pa.array(["b", None, "a", None, "b", None], pa.string())})
        assert run(table, "s", out) == 0
        assert as_pairs(counts(out), "s") == [("a", 1), ("b", 2), (None, 3)]


def test_known_value_column_keeps_name_and_type():
    """F4, N7: the value column keeps the input column's name and type, for several plain types."""
    cases = [
        ("an_int32", pa.array([5, 5, -1], pa.int32()), [(-1, 1), (5, 2)]),
        ("a_float", pa.array([0.5, 0.5, 2.25], pa.float64()), [(0.5, 2), (2.25, 1)]),
        ("a_bool", pa.array([True, False, True], pa.bool_()), [(False, 1), (True, 2)]),
        ("a_day", pa.array([datetime.date(2026, 1, 2), datetime.date(2026, 1, 1)] * 2, pa.date32()),
         [(datetime.date(2026, 1, 1), 2), (datetime.date(2026, 1, 2), 2)]),
    ]
    for name, arr, want in cases:
        with tempfile.TemporaryDirectory() as tmp:
            table, out = make_table_and_out(tmp, {name: arr, "other": pa.array(range(len(arr)), pa.int64())})
            assert run(table, name, out) == 0, name
            tab = counts(out)
            assert tab.column_names == [name, "n_rows"], name
            assert tab.schema.field(name).type == arr.type, name
            assert as_pairs(tab, name) == want, name


def test_known_counts_only_the_named_column():
    """F1: another column of the table changes nothing."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"a": pa.array([1, 1, 2], pa.int64()), "b": pa.array([9, 8, 7], pa.int64())})
        assert run(table, "a", out) == 0
        assert as_pairs(counts(out), "a") == [(1, 2), (2, 1)]


def test_known_empty_table_gives_zero_rows_and_two_columns():
    """F5: an empty table gives counts.parquet with zero rows and both columns."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"x": pa.array([], pa.string())})
        assert run(table, "x", out) == 0
        tab = counts(out)
        assert tab.num_rows == 0
        assert tab.column_names == ["x", "n_rows"]
        assert tab.schema.field("x").type == pa.string()
        assert receipt(out)["n_cases"] == 0


def test_known_all_null_column():
    """F2: a column of nulls only is one row: null, with every row."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"x": pa.array([None, None, None, None], pa.int64())})
        assert run(table, "x", out) == 0
        assert as_pairs(counts(out), "x") == [(None, 4)]


def test_known_receipt_holds_the_total():
    """F7: one receipt in the lab shape: n_cases = input rows, n_pass = sum of n_rows, n_fail 0, PASS."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"x": pa.array([1, 2, 2, None, 7], pa.int64())})
        before = datetime.datetime.now(UTC).replace(microsecond=0)
        assert run(table, "x", out) == 0
        rec = receipt(out)
        assert set(rec) == RECEIPT_FIELDS
        assert rec["tool"] == "row_count"
        assert rec["check"] == "row_count"
        assert rec["n_cases"] == 5
        assert rec["n_pass"] == 5
        assert rec["n_fail"] == 0
        assert rec["result"] == "PASS"
        assert rec["input_fp"] == sha16(table)
        assert len(rec["tool_fp"]) == 16
        assert rec["run_s"] >= 0
        start = rec["started_utc"]
        if start.tzinfo is None:
            start = start.replace(tzinfo=UTC)
        assert before - datetime.timedelta(seconds=1) <= start <= before + datetime.timedelta(seconds=60)


def test_known_writes_only_its_files():
    """N3: OUT_DIR holds counts.parquet, the draft and one receipt, nothing else."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"x": pa.array([1, 2], pa.int64())})
        assert run(table, "x", out) == 0
        names = sorted(os.listdir(out))
        assert "counts.parquet" in names
        assert "receipt_draft.parquet" in names
        rest = [n for n in names if n not in ("counts.parquet", "receipt_draft.parquet")]
        assert len(rest) == 1 and rest[0].startswith("receipt_") and rest[0].endswith(".parquet"), names
        assert sorted(os.listdir(tmp)) == ["out", "table.parquet"]


# ---------- planted wrong inputs ----------

def test_planted_missing_column_refused_nothing_written():
    """F6: a column not in the table is refused, non-zero exit, nothing written."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"x": pa.array([1, 2], pa.int64())})
        assert run(table, "y", out) != 0
        assert os.listdir(out) == []


def test_planted_unreadable_table_refused_nothing_written():
    """F6: a file that is not parquet is refused, nothing written."""
    with tempfile.TemporaryDirectory() as tmp:
        table = os.path.join(tmp, "table.parquet")
        with open(table, "w", encoding="utf-8") as fh:
            fh.write("x\n1\n2\n")
        out = os.path.join(tmp, "out")
        os.mkdir(out)
        assert run(table, "x", out) != 0
        assert os.listdir(out) == []


def test_planted_absent_table_refused_nothing_written():
    """F6: a table path that does not exist is refused, nothing written."""
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "out")
        os.mkdir(out)
        assert run(os.path.join(tmp, "nope.parquet"), "x", out) != 0
        assert os.listdir(out) == []


def test_planted_counts_already_there_not_replaced():
    """ARCHITECTURE 6.5: counts.parquet already in OUT_DIR is refused and never replaced."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"x": pa.array([1, 2], pa.int64())})
        old = os.path.join(out, "counts.parquet")
        with open(old, "wb") as fh:
            fh.write(b"keep me")
        assert run(table, "x", out) != 0
        assert file_bytes(old) == b"keep me"


def test_planted_input_table_unchanged():
    """F9: the input table's bytes and time are the same after a run."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"x": pa.array([4, None, 4, 1], pa.int64()), "y": pa.array(list("abcd"))})
        before = file_bytes(table)
        mtime = os.stat(table).st_mtime_ns
        assert run(table, "x", out) == 0
        assert file_bytes(table) == before
        assert os.stat(table).st_mtime_ns == mtime


# ---------- recount by separate code ----------

def test_recount_random_strings_equal_counter():
    """F8: counts.parquet equals a collections.Counter recount on a seeded random table."""
    rng = random.Random(20261207)
    values = [rng.choice(["aa", "b", "c", "dd", "e", None]) for _ in range(5000)]
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"v": pa.array(values, pa.string())})
        assert run(table, "v", out) == 0
        assert as_pairs(counts(out), "v") == recount(values)
        rec = receipt(out)
        assert rec["n_cases"] == len(values) == sum(counts(out).column("n_rows").to_pylist())


def test_recount_random_ints_equal_counter():
    """F8: the same with many distinct integers, negatives included."""
    rng = random.Random(7)
    values = [rng.randint(-300, 300) if rng.random() > 0.05 else None for _ in range(20000)]
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"v": pa.array(values, pa.int64())})
        assert run(table, "v", out) == 0
        assert as_pairs(counts(out), "v") == recount(values)


# ---------- properties (hypothesis) ----------

VALUES = st.lists(st.one_of(st.none(), st.integers(min_value=-50, max_value=50)), max_size=200)
SETTINGS = settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.too_slow])


@SETTINGS
@given(VALUES)
def test_property_counts_match_recount_and_total(values):
    """F1-F3, F7, F8: any int column: equals the recount, sums to the total, nulls once and last, receipt agrees."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"v": pa.array(values, pa.int64())})
        assert run(table, "v", out) == 0
        tab = counts(out)
        pairs = as_pairs(tab, "v")
        assert pairs == recount(values)
        assert sum(n for _, n in pairs) == len(values)
        assert all(n > 0 for _, n in pairs)
        keys = [k for k, _ in pairs]
        assert keys.count(None) == (1 if None in values else 0)
        rec = receipt(out)
        assert rec["n_cases"] == len(values) and rec["n_pass"] == len(values)
        assert rec["n_fail"] == 0 and rec["result"] == "PASS"


@SETTINGS
@given(st.lists(st.one_of(st.none(), st.text(alphabet="abc", max_size=3)), max_size=100), st.randoms())
def test_property_order_blind_and_same_bytes(values, rnd):
    """N5 and chance_line N/A: shuffled input gives the same counts; a re-run gives byte-identical counts.parquet."""
    shuffled = list(values)
    rnd.shuffle(shuffled)
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"s": pa.array(values, pa.string())})
        out2 = os.path.join(tmp, "out2")
        os.mkdir(out2)
        assert run(table, "s", out) == 0
        assert run(table, "s", out2) == 0
        assert file_bytes(os.path.join(out, "counts.parquet")) == file_bytes(os.path.join(out2, "counts.parquet"))
        table3 = write(os.path.join(tmp, "shuffled.parquet"), {"s": pa.array(shuffled, pa.string())})
        out3 = os.path.join(tmp, "out3")
        os.mkdir(out3)
        assert run(table3, "s", out3) == 0
        assert as_pairs(counts(out3), "s") == as_pairs(counts(out), "s") == recount(values)


@SETTINGS
@given(VALUES)
def test_property_input_never_changed(values):
    """F9: the input table's bytes are the same after any run."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"v": pa.array(values, pa.int64())})
        before = file_bytes(table)
        assert run(table, "v", out) == 0
        assert file_bytes(table) == before


# ---------- speed ----------

def test_speed_one_million_rows_under_5_s():
    """N1: one run on a table of 1,000,000 rows takes under 5 s, and is still right."""
    rng = random.Random(1)
    values = [rng.randrange(1000) for _ in range(1_000_000)]
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make_table_and_out(tmp, {"v": pa.array(values, pa.int64()), "w": pa.array(values, pa.int64())})
        start = time.perf_counter()
        assert run(table, "v", out) == 0
        took = time.perf_counter() - start
        assert took < 5.0, took
        tab = counts(out)
        assert tab.num_rows == len(set(values))
        assert sum(tab.column("n_rows").to_pylist()) == 1_000_000
