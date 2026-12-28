"""Tests for compare, written from SCOPE.md, ARCHITECTURE.md, the card and the claims (T1) only, before the code.

The tool is driven in-process through its entry: compare.main(argv) (ARCHITECTURE 6.1 L5), with the same arguments
as its one command. Exit 0 = done (PASS or FAIL), 2 = bad arguments or input (nothing written), 3 = OUT_DIR missing
or an output name taken. Claims C1-C12 are in answers.toml; F1-F9 and N1, N5 are ARCHITECTURE section 3.
"""
import datetime
import glob
import hashlib
import importlib
import math
import os
import random
import tempfile
import time

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

UTC = datetime.timezone.utc
OUTPUTS = ("only_first.parquet", "only_second.parquet", "cells.parquet")


# ---------- helpers ----------

def run(first, second, keys, out, tol=None):
    """Run compare.main with the one command's arguments; return the exit code."""
    compare = importlib.import_module("compare")
    argv = ["--first", str(first), "--second", str(second), "--keys", ",".join(keys), "--out", str(out)]
    if tol:
        argv += ["--tol", ",".join(f"{c}={v}" for c, v in tol.items())]
    try:
        code = compare.main(argv)
    except SystemExit as stop:
        code = stop.code
    return 0 if code is None else code


def write(path, cols, schema=None):
    pq.write_table(pa.table(cols, schema=schema), str(path))
    return path


def pair(tmp, a_cols, b_cols, a_schema=None, b_schema=None):
    a = write(os.path.join(tmp, "first.parquet"), a_cols, a_schema)
    b = write(os.path.join(tmp, "second.parquet"), b_cols, b_schema)
    out = os.path.join(tmp, "out")
    os.mkdir(out)
    return a, b, out


def read_all(path):
    """A small test table, every column named (the tests check whole outputs)."""
    path = str(path)
    pf = pq.ParquetFile(path)
    return pf.read(columns=pf.schema_arrow.names)


def read(out, name):
    return read_all(os.path.join(out, name))


def receipt(out):
    found = glob.glob(os.path.join(out, "**", "receipt*.parquet"), recursive=True)
    assert len(found) == 1, found
    rows = read_all(found[0]).to_pylist()
    assert len(rows) == 1
    return rows[0]


def cell_set(out, keys):
    """{(key tuple, column): (first, second)} from cells.parquet."""
    rows = read(out, "cells.parquet").to_pylist()
    return {(tuple(r[k] for k in keys), r["column"]): (r["first"], r["second"]) for r in rows}


def key_set(out, name, keys):
    return {tuple(r[k] for k in keys) for r in read(out, name).to_pylist()}


def all_files(d):
    return sorted(os.path.relpath(p, d) for p in glob.glob(os.path.join(d, "**", "*"), recursive=True)
                  if os.path.isfile(p))


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ---------- the separate recount (dict loops, R9) ----------

def to_second(v):
    return datetime.datetime(*v.astimezone(UTC).timetuple()[:6], tzinfo=UTC)


def equal(a, b, tol):
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, datetime.datetime):
        return to_second(a) == to_second(b)
    if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
        return True
    if tol is not None:
        return abs(a - b) <= tol
    return a == b


def recount(first, second, keys, tol=None):
    tol = tol or {}
    a = {tuple(r[k] for k in keys): r for r in read_all(first).to_pylist()}
    b = {tuple(r[k] for k in keys): r for r in read_all(second).to_pylist()}
    only_a = set(a) - set(b)
    only_b = set(b) - set(a)
    cells = set()
    bad_keys = set()
    for k in set(a) & set(b):
        for col in a[k]:
            if col in keys:
                continue
            if not equal(a[k][col], b[k][col], tol.get(col)):
                cells.add((k, col))
                bad_keys.add(k)
    n_cases = len(set(a) | set(b))
    n_pass = len(set(a) & set(b)) - len(bad_keys)
    result = "PASS" if not (only_a or only_b or cells) else "FAIL"
    return only_a, only_b, cells, n_cases, n_pass, result


def assert_matches_recount(first, second, out, keys, tol=None):
    only_a, only_b, cells, n_cases, n_pass, result = recount(first, second, keys, tol)
    assert key_set(out, "only_first.parquet", keys) == only_a
    assert key_set(out, "only_second.parquet", keys) == only_b
    assert set(cell_set(out, keys)) == cells
    r = receipt(out)
    assert (r["n_cases"], r["n_pass"], r["n_fail"], r["result"]) == (n_cases, n_pass, n_cases - n_pass, result)


# ---------- known answers ----------

def test_known_identical_tables_pass_with_empty_outputs(tmp_path):
    """C7, F1-F3, F8: identical tables give three empty outputs with their columns and a PASS receipt."""
    cols = {"id": [1, 2, 3], "x": [1.5, 2.5, None], "s": ["a", "b", "c"]}
    a, b, out = pair(str(tmp_path), cols, cols)
    assert run(a, b, ["id"], out) == 0
    for name in OUTPUTS:
        assert read(out, name).num_rows == 0
    assert read(out, "only_first.parquet").column_names == ["id", "x", "s"]
    assert read(out, "only_second.parquet").column_names == ["id", "x", "s"]
    assert read(out, "cells.parquet").column_names == ["id", "column", "first", "second"]
    r = receipt(out)
    assert (r["result"], r["n_cases"], r["n_pass"], r["n_fail"]) == ("PASS", 3, 3, 0)
    assert r["tool"] == "compare"


def test_known_rows_only_in_one_table(tmp_path):
    """C2, F1, F2: rows whose key is in one table only, with all their columns as read."""
    a, b, out = pair(str(tmp_path), {"id": [1, 2, 3], "v": [10, 20, 30]}, {"id": [2, 3, 4], "v": [20, 30, 40]})
    assert run(a, b, ["id"], out) == 0
    assert read(out, "only_first.parquet").to_pylist() == [{"id": 1, "v": 10}]
    assert read(out, "only_second.parquet").to_pylist() == [{"id": 4, "v": 40}]
    assert read(out, "cells.parquet").num_rows == 0
    r = receipt(out)
    assert (r["result"], r["n_cases"], r["n_pass"], r["n_fail"]) == ("FAIL", 4, 2, 2)


def test_known_differing_cells(tmp_path):
    """C3, F3: one row per differing cell, key columns never listed, values as text."""
    a, b, out = pair(str(tmp_path),
                     {"id": [1, 2, 3], "n": [5, 6, 7], "s": ["a", "b", "c"]},
                     {"id": [1, 2, 3], "n": [5, 9, 7], "s": ["a", "b", "z"]})
    assert run(a, b, ["id"], out) == 0
    t = read(out, "cells.parquet")
    assert t.schema.field("first").type == pa.string()
    assert t.schema.field("second").type == pa.string()
    assert cell_set(out, ["id"]) == {((2,), "n"): ("6", "9"), ((3,), "s"): ("c", "z")}
    r = receipt(out)
    assert (r["result"], r["n_cases"], r["n_pass"], r["n_fail"]) == ("FAIL", 3, 1, 2)


def test_known_two_key_columns(tmp_path):
    """C9, C1: two key columns of different types; a row matches only on both."""
    a, b, out = pair(str(tmp_path),
                     {"coin": ["btc", "btc", "eth"], "day": [1, 2, 1], "v": [1.0, 2.0, 3.0]},
                     {"coin": ["btc", "eth", "eth"], "day": [1, 1, 2], "v": [1.0, 3.5, 4.0]})
    assert run(a, b, ["coin", "day"], out) == 0
    assert key_set(out, "only_first.parquet", ["coin", "day"]) == {("btc", 2)}
    assert key_set(out, "only_second.parquet", ["coin", "day"]) == {("eth", 2)}
    assert set(cell_set(out, ["coin", "day"])) == {(("eth", 1), "v")}
    assert read(out, "cells.parquet").column_names == ["coin", "day", "column", "first", "second"]


def test_known_tolerance_at_and_over_the_line(tmp_path):
    """C4, F5: equal when abs difference <= tol, differs above; a column without tol compares exactly."""
    a, b, out = pair(str(tmp_path),
                     {"id": [1, 2, 3, 4], "x": [1.0, 1.0, 1.0, 1.0], "y": [1.0, 1.0, 1.0, 1.0], "k": [10, 10, 10, 10]},
                     {"id": [1, 2, 3, 4], "x": [1.5, 1.75, 0.5, 1.0], "y": [1.0, 1.0, 1.0, 1.0 + 1e-12],
                      "k": [12, 13, 8, 10]})
    assert run(a, b, ["id"], out, tol={"x": 0.5, "k": 2}) == 0
    assert set(cell_set(out, ["id"])) == {((2,), "x"), ((2,), "k"), ((4,), "y")}


def test_known_missing_equals_only_missing(tmp_path):
    """C5, F4: null = null; null against 0, empty text or a value differs, the null side written as null."""
    a, b, out = pair(str(tmp_path),
                     {"id": [1, 2, 3, 4], "n": [None, None, 0, 5], "s": [None, None, "", "a"]},
                     {"id": [1, 2, 3, 4], "n": [None, 0, None, 5], "s": [None, "", None, "a"]},
                     pa.schema([("id", pa.int64()), ("n", pa.int64()), ("s", pa.string())]),
                     pa.schema([("id", pa.int64()), ("n", pa.int64()), ("s", pa.string())]))
    assert run(a, b, ["id"], out, tol={"n": 100}) == 0
    cells = cell_set(out, ["id"])
    assert set(cells) == {((2,), "n"), ((2,), "s"), ((3,), "n"), ((3,), "s")}
    assert cells[((2,), "n")][0] is None and cells[((2,), "n")][1] == "0"
    assert cells[((3,), "s")] == ("", None)


def test_known_nan_equals_nan(tmp_path):
    """ARCHITECTURE 5.4: NaN on both sides of a float is equal; NaN against a number differs."""
    nan = float("nan")
    a, b, out = pair(str(tmp_path), {"id": [1, 2], "x": [nan, nan]}, {"id": [1, 2], "x": [nan, 1.0]})
    assert run(a, b, ["id"], out) == 0
    assert set(cell_set(out, ["id"])) == {((2,), "x")}


def test_known_times_to_the_second_whatever_the_unit(tmp_path):
    """C6, F6 (CL01, TL01): the same second in s and in ms is equal; one second apart differs."""
    t0 = datetime.datetime(2026, 5, 1, 12, 0, 0, tzinfo=UTC)
    t1 = t0 + datetime.timedelta(seconds=1)
    a, b, out = pair(str(tmp_path),
                     {"id": [1, 2], "t": [t0, t0]}, {"id": [1, 2], "t": [t0, t1]},
                     pa.schema([("id", pa.int64()), ("t", pa.timestamp("s", tz="UTC"))]),
                     pa.schema([("id", pa.int64()), ("t", pa.timestamp("ms", tz="UTC"))]))
    assert run(a, b, ["id"], out) == 0
    assert set(cell_set(out, ["id"])) == {((2,), "t")}


@pytest.mark.parametrize("unit", ["s", "ms", "us", "ns"])
def test_known_time_units_all_equal_to_seconds(tmp_path, unit):
    """C6: a time stored in any unit equals the same second stored in seconds."""
    t0 = datetime.datetime(2026, 3, 9, 23, 59, 59, tzinfo=UTC)
    a, b, out = pair(str(tmp_path), {"id": [7], "t": [t0]}, {"id": [7], "t": [t0]},
                     pa.schema([("id", pa.int64()), ("t", pa.timestamp("s", tz="UTC"))]),
                     pa.schema([("id", pa.int64()), ("t", pa.timestamp(unit, tz="UTC"))]))
    assert run(a, b, ["id"], out) == 0
    assert receipt(out)["result"] == "PASS"


def test_known_bool_and_text_compare_exactly(tmp_path):
    """C9: boolean and text columns compare exactly (case matters)."""
    a, b, out = pair(str(tmp_path), {"id": [1, 2, 3], "f": [True, False, True], "s": ["A", "b", "c"]},
                     {"id": [1, 2, 3], "f": [True, True, True], "s": ["a", "b", "c"]})
    assert run(a, b, ["id"], out) == 0
    assert set(cell_set(out, ["id"])) == {((2,), "f"), ((1,), "s")}


def test_known_inputs_unchanged_and_writes_only_in_out(tmp_path):
    """C10: both inputs keep their bytes; nothing is written outside OUT_DIR."""
    a, b, out = pair(str(tmp_path), {"id": [1, 2], "v": [1, 2]}, {"id": [2, 3], "v": [5, 3]})
    before = (sha(a), sha(b))
    outside = sorted(os.listdir(tmp_path))
    assert run(a, b, ["id"], out) == 0
    assert (sha(a), sha(b)) == before
    assert sorted(os.listdir(tmp_path)) == outside
    assert all(f.endswith(".parquet") for f in all_files(out))
    for name in OUTPUTS:
        assert os.path.isfile(os.path.join(out, name))


def test_known_same_output_every_run(tmp_path):
    """C12, N5: two runs on the same inputs write the same three outputs."""
    a, b, _ = pair(str(tmp_path), {"id": [3, 1, 2, 5], "v": [1, 2, 3, 4]}, {"id": [2, 1, 4, 3], "v": [3, 9, 1, 0]})
    out2 = os.path.join(str(tmp_path), "out2")
    os.mkdir(out2)
    out1 = os.path.join(str(tmp_path), "out")
    assert run(a, b, ["id"], out1) == 0
    assert run(a, b, ["id"], out2) == 0
    for name in OUTPUTS:
        assert read(out1, name).equals(read(out2, name))


def test_known_input_fp_follows_both_inputs(tmp_path):
    """C8: input_fp covers both inputs: changing either one changes it; the same pair gives the same."""
    tmp = str(tmp_path)
    a = write(os.path.join(tmp, "a.parquet"), {"id": [1], "v": [1]})
    b = write(os.path.join(tmp, "b.parquet"), {"id": [1], "v": [1]})
    c = write(os.path.join(tmp, "c.parquet"), {"id": [1], "v": [2]})
    fps = []
    for i, (x, y) in enumerate([(a, b), (a, b), (a, c), (c, b)]):
        out = os.path.join(tmp, f"o{i}")
        os.mkdir(out)
        assert run(x, y, ["id"], out) == 0
        fps.append(receipt(out)["input_fp"])
    assert fps[0] == fps[1]
    assert len({fps[0], fps[2], fps[3]}) == 3


# ---------- planted wrong inputs: refused, exit 2, nothing written ----------

def refused(tmp, a_cols, b_cols, keys, tol=None, a_schema=None, b_schema=None):
    a, b, out = pair(tmp, a_cols, b_cols, a_schema, b_schema)
    code = run(a, b, keys, out, tol)
    return code, all_files(out)


def test_planted_duplicate_key_refused(tmp_path):
    """F7: a duplicate key in either table is refused."""
    assert refused(str(tmp_path), {"id": [1, 1], "v": [1, 2]}, {"id": [1, 2], "v": [1, 2]}, ["id"]) == (2, [])


def test_planted_duplicate_key_in_second_refused(tmp_path):
    assert refused(str(tmp_path), {"id": [1, 2], "v": [1, 2]}, {"id": [2, 2], "v": [1, 2]}, ["id"]) == (2, [])


def test_planted_key_not_in_both_refused(tmp_path):
    """F7: a key column missing from a table is refused."""
    assert refused(str(tmp_path), {"id": [1], "v": [1]}, {"id": [1], "v": [1]}, ["nope"]) == (2, [])


def test_planted_column_names_differ_refused(tmp_path):
    """F7, SCOPE: column names that differ are refused, never renamed."""
    assert refused(str(tmp_path), {"id": [1], "v": [1]}, {"id": [1], "w": [1]}, ["id"]) == (2, [])


def test_planted_column_types_differ_refused(tmp_path):
    """F7: a column of another type (int against text) is refused."""
    assert refused(str(tmp_path), {"id": [1], "v": [1]}, {"id": [1], "v": ["1"]}, ["id"]) == (2, [])


def test_planted_tol_on_text_column_refused(tmp_path):
    """F7, C4: a tolerance on a non-number column is refused."""
    assert refused(str(tmp_path), {"id": [1], "s": ["a"]}, {"id": [1], "s": ["a"]}, ["id"], {"s": 1}) == (2, [])


def test_planted_tol_on_unknown_column_refused(tmp_path):
    assert refused(str(tmp_path), {"id": [1], "v": [1.0]}, {"id": [1], "v": [1.0]}, ["id"], {"zz": 1}) == (2, [])


@pytest.mark.parametrize("bad", ["-0.5", "nan", "inf"])
def test_planted_bad_tolerance_refused(tmp_path, bad):
    """F7: a negative or non-finite tolerance is refused."""
    assert refused(str(tmp_path), {"id": [1], "v": [1.0]}, {"id": [1], "v": [1.0]}, ["id"], {"v": bad}) == (2, [])


def test_planted_missing_input_refused(tmp_path):
    """F7: a missing input file is refused, nothing written."""
    tmp = str(tmp_path)
    a = write(os.path.join(tmp, "a.parquet"), {"id": [1], "v": [1]})
    out = os.path.join(tmp, "out")
    os.mkdir(out)
    assert run(a, os.path.join(tmp, "missing.parquet"), ["id"], out) == 2
    assert all_files(out) == []


def test_planted_out_dir_missing_exit_3(tmp_path):
    """ARCHITECTURE 6.5: OUT_DIR missing is exit 3, nothing written."""
    tmp = str(tmp_path)
    a = write(os.path.join(tmp, "a.parquet"), {"id": [1], "v": [1]})
    assert run(a, a, ["id"], os.path.join(tmp, "nowhere")) == 3
    assert not os.path.exists(os.path.join(tmp, "nowhere"))


def test_planted_outputs_never_overwritten(tmp_path):
    """ARCHITECTURE 6.5, 15: a second run into the same OUT_DIR is exit 3 and the first outputs stay."""
    a, b, out = pair(str(tmp_path), {"id": [1, 2], "v": [1, 2]}, {"id": [1, 2], "v": [1, 3]})
    assert run(a, b, ["id"], out) == 0
    before = {f: sha(os.path.join(out, f)) for f in all_files(out)}
    assert run(a, a, ["id"], out) == 3
    assert {f: sha(os.path.join(out, f)) for f in all_files(out)} == before


# ---------- random inputs (hypothesis): rules that always hold ----------

def table_pair():
    """Two tables keyed by id: an int column, a float column with tolerance, a text column, each with nulls."""
    key = st.integers(0, 30)
    row = st.tuples(st.one_of(st.none(), st.integers(-5, 5)),
                    st.one_of(st.none(), st.sampled_from([0.0, 0.25, 0.5, 1.0, 1.5])),
                    st.one_of(st.none(), st.sampled_from(["", "a", "b"])))
    side = st.dictionaries(key, row, min_size=1, max_size=20)
    return st.tuples(side, side)


SCHEMA = pa.schema([("id", pa.int64()), ("n", pa.int64()), ("x", pa.float64()), ("s", pa.string())])


def cols_of(rows, order=None):
    ids = list(rows) if order is None else order
    return {"id": ids, "n": [rows[i][0] for i in ids], "x": [rows[i][1] for i in ids], "s": [rows[i][2] for i in ids]}


PROPS = settings(max_examples=25, deadline=None, suppress_health_check=[HealthCheck.too_slow])


@PROPS
@given(table_pair())
def test_property_counts_add_up_and_result_rule(tp):
    """C8: n_fail = n_cases - n_pass; PASS exactly when all three outputs are empty."""
    with tempfile.TemporaryDirectory() as tmp:
        a, b, out = pair(tmp, cols_of(tp[0]), cols_of(tp[1]), SCHEMA, SCHEMA)
        assert run(a, b, ["id"], out, tol={"x": 0.5}) == 0
        r = receipt(out)
        empty = all(read(out, n).num_rows == 0 for n in OUTPUTS)
        assert r["n_fail"] == r["n_cases"] - r["n_pass"]
        assert r["n_cases"] == len(set(tp[0]) | set(tp[1]))
        assert (r["result"] == "PASS") == empty


@PROPS
@given(table_pair())
def test_property_swap_mirrors(tp):
    """C2, C3: swapping first and second swaps only_first and only_second and the first and second values."""
    with tempfile.TemporaryDirectory() as tmp:
        a, b, out = pair(tmp, cols_of(tp[0]), cols_of(tp[1]), SCHEMA, SCHEMA)
        out2 = os.path.join(tmp, "out2")
        os.mkdir(out2)
        assert run(a, b, ["id"], out) == 0
        assert run(b, a, ["id"], out2) == 0
        assert key_set(out, "only_first.parquet", ["id"]) == key_set(out2, "only_second.parquet", ["id"])
        assert key_set(out, "only_second.parquet", ["id"]) == key_set(out2, "only_first.parquet", ["id"])
        assert {k: (v[1], v[0]) for k, v in cell_set(out, ["id"]).items()} == cell_set(out2, ["id"])


@PROPS
@given(table_pair(), st.randoms(use_true_random=False))
def test_property_row_order_does_not_matter(tp, rnd):
    """C1, C12: shuffling the rows of both inputs gives the same three outputs."""
    with tempfile.TemporaryDirectory() as tmp:
        a, b, out = pair(tmp, cols_of(tp[0]), cols_of(tp[1]), SCHEMA, SCHEMA)
        oa, ob = list(tp[0]), list(tp[1])
        rnd.shuffle(oa)
        rnd.shuffle(ob)
        a2 = write(os.path.join(tmp, "a2.parquet"), cols_of(tp[0], oa), SCHEMA)
        b2 = write(os.path.join(tmp, "b2.parquet"), cols_of(tp[1], ob), SCHEMA)
        out2 = os.path.join(tmp, "out2")
        os.mkdir(out2)
        assert run(a, b, ["id"], out, tol={"x": 0.5}) == 0
        assert run(a2, b2, ["id"], out2, tol={"x": 0.5}) == 0
        for name in OUTPUTS:
            assert read(out, name).to_pylist() == read(out2, name).to_pylist()


@PROPS
@given(st.dictionaries(st.integers(0, 50), st.tuples(st.one_of(st.none(), st.integers(-5, 5)),
                                                     st.one_of(st.none(), st.floats(allow_nan=True)),
                                                     st.one_of(st.none(), st.text(max_size=3))), min_size=1))
def test_property_table_against_itself_passes(rows):
    """C7: any table compared with itself (nulls and NaN included) gives PASS and empty outputs."""
    with tempfile.TemporaryDirectory() as tmp:
        a = write(os.path.join(tmp, "a.parquet"), cols_of(rows), SCHEMA)
        out = os.path.join(tmp, "out")
        os.mkdir(out)
        assert run(a, a, ["id"], out) == 0
        assert receipt(out)["result"] == "PASS"
        assert all(read(out, n).num_rows == 0 for n in OUTPUTS)


# ---------- the recount by separate code (R9, F9) ----------

@PROPS
@given(table_pair())
def test_recount_random_pairs_match_dict_recount(tp):
    """F9: the three outputs and the receipt counts equal a dict-loop recount."""
    with tempfile.TemporaryDirectory() as tmp:
        a, b, out = pair(tmp, cols_of(tp[0]), cols_of(tp[1]), SCHEMA, SCHEMA)
        assert run(a, b, ["id"], out, tol={"x": 0.5}) == 0
        assert_matches_recount(a, b, out, ["id"], {"x": 0.5})


def test_recount_planted_mixed_pair(tmp_path):
    """F9: a planted pair with every kind of difference, two keys, a time column, checked against the recount."""
    t0 = datetime.datetime(2026, 4, 1, tzinfo=UTC)
    sch_a = pa.schema([("coin", pa.string()), ("h", pa.int64()), ("t", pa.timestamp("ms", tz="UTC")),
                       ("p", pa.float64()), ("ok", pa.bool_())])
    sch_b = pa.schema([("coin", pa.string()), ("h", pa.int64()), ("t", pa.timestamp("us", tz="UTC")),
                       ("p", pa.float64()), ("ok", pa.bool_())])
    a_cols = {"coin": ["btc"] * 4 + ["eth"] * 2, "h": [0, 1, 2, 3, 0, 1],
              "t": [t0 + datetime.timedelta(hours=i) for i in range(6)],
              "p": [1.0, 2.0, None, 4.0, 5.0, 6.0], "ok": [True, False, True, None, True, True]}
    b_cols = {"coin": ["btc"] * 4 + ["sol"], "h": [0, 1, 2, 3, 0],
              "t": [t0, t0 + datetime.timedelta(hours=1, seconds=1), t0 + datetime.timedelta(hours=2),
                    t0 + datetime.timedelta(hours=3), t0],
              "p": [1.01, 2.0, 3.0, 4.2, 9.0], "ok": [True, False, True, None, False]}
    a, b, out = pair(str(tmp_path), a_cols, b_cols, sch_a, sch_b)
    assert run(a, b, ["coin", "h"], out, tol={"p": 0.05}) == 0
    assert_matches_recount(a, b, out, ["coin", "h"], {"p": 0.05})
    assert set(cell_set(out, ["coin", "h"])) == {(("btc", 1), "t"), (("btc", 2), "p"), (("btc", 3), "p")}


# ---------- speed (N1, C11) ----------

def test_speed_million_rows_ten_columns_under_10s(tmp_path):
    """N1, C11: two 1,000,000-row tables with 10 columns compare in under 10 s."""
    n = 1_000_000
    rng = random.Random(7)
    ids = pa.array(range(n), pa.int64())
    cols = {"id": ids}
    for j in range(9):
        cols[f"c{j}"] = pa.array([float(i % 997) + j for i in range(n)], pa.float64())
    first = pa.table(cols)
    changed = dict(cols)
    vals = cols["c0"].to_pylist()
    for i in rng.sample(range(n), 1000):
        vals[i] += 1.0
    changed["c0"] = pa.array(vals, pa.float64())
    second = pa.table(changed)
    tmp = str(tmp_path)
    pq.write_table(first, os.path.join(tmp, "a.parquet"))
    pq.write_table(second, os.path.join(tmp, "b.parquet"))
    out = os.path.join(tmp, "out")
    os.mkdir(out)
    t = time.monotonic()
    assert run(os.path.join(tmp, "a.parquet"), os.path.join(tmp, "b.parquet"), ["id"], out) == 0
    took = time.monotonic() - t
    assert took < 10.0, took
    assert read(out, "cells.parquet").num_rows == 1000
    r = receipt(out)
    assert (r["n_cases"], r["n_pass"]) == (n, n - 1000)
    assert r["run_s"] < 10.0
