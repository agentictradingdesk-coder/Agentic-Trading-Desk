"""Tests for line_census, written from SCOPE.md, ARCHITECTURE.md, decisions.toml and the claims in answers.toml only,
before the code.

The tool is driven in-process through its entry line_census.main(argv) (ARCHITECTURE 6.1 L5), with the arguments of its
one command: --sources SOURCES.parquet --output OUTPUT.parquet --file-col COL --row-col COL --out OUT_DIR.
Exit 0 = done (PASS or FAIL receipt), 2 = refused (nothing written), 3 = an output already in OUT_DIR.
F1-F10, N1, N5 are ARCHITECTURE section 3. When there is no code, run() gives None, so every test FAILS (no ERROR).
"""
import collections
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

SOURCES_SCHEMA = pa.schema([("name", pa.string()), ("path", pa.string()), ("row_col", pa.string()),
                            ("first_row", pa.int64())])
OUT_SCHEMA = pa.schema([("file", pa.string()), ("row", pa.int64()), ("other", pa.int64())])
FILES_COLS = ["file", "lines_in", "lines_out", "missing", "doubled"]
LINES_COLS = ["file", "row", "kind", "n_out"]
RECEIPT_FIELDS = {"tool", "tool_fp", "check", "input_fp", "pass_line", "pass_line_utc", "started_utc", "result",
                  "n_cases", "n_pass", "n_fail", "run_s", "written_utc"}
HYP = settings(max_examples=25, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])


# ---------- helpers ----------

def run(sources, output, out, file_col="file", row_col="row"):
    """Run line_census.main with the one command's arguments; the exit code, or None when there is no code."""
    try:
        census = importlib.import_module("line_census")
    except ImportError:
        return None
    argv = ["--sources", str(sources), "--output", str(output), "--file-col", file_col, "--row-col", row_col,
            "--out", str(out)]
    try:
        code = census.main(argv)
    except SystemExit as stop:
        code = stop.code
    return 0 if code is None else code


def write_bytes(path, data):
    with open(path, "wb") as fh:
        fh.write(data)
    return str(path)


def file_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def make_parquet(folder, name, n, row_col=None, rows=None):
    path = os.path.join(folder, f"{name}.parquet")
    cols = {"v": list(range(n))}
    if row_col is not None:
        cols[row_col] = rows
    pq.write_table(pa.table(cols), path)
    return path


def make_csv(folder, name, n):
    body = "v,w\n" + "".join(f"{i},x{i}\n" for i in range(n))
    return write_bytes(os.path.join(folder, f"{name}.csv"), body.encode())


def make_text(folder, name, n, final_newline=True):
    lines = [f"line {i}" for i in range(n)]
    body = "\n".join(lines) + ("\n" if final_newline and n else "")
    return write_bytes(os.path.join(folder, f"{name}.txt"), body.encode())


def write_sources(folder, rows):
    """rows: (name, path, row_col or None, first_row)."""
    path = os.path.join(folder, "SOURCES.parquet")
    table = pa.Table.from_pylist([{"name": n, "path": p, "row_col": rc, "first_row": fr} for n, p, rc, fr in rows],
                                 schema=SOURCES_SCHEMA)
    pq.write_table(table, path)
    return path


def write_output(folder, pairs, name="OUTPUT.parquet"):
    path = os.path.join(folder, name)
    rows = [{"file": f, "row": r, "other": i} for i, (f, r) in enumerate(pairs)]
    pq.write_table(pa.Table.from_pylist(rows, schema=OUT_SCHEMA), path)
    return path


def new_out(folder, name="out"):
    path = os.path.join(folder, name)
    os.mkdir(path)
    return path


def read_all(path):
    pf = pq.ParquetFile(str(path))
    return pf.read(columns=pf.schema_arrow.names)


def files_rows(out):
    return read_all(os.path.join(out, "files.parquet")).to_pylist()


def lines_rows(out):
    return read_all(os.path.join(out, "lines.parquet")).to_pylist()


def receipt(out):
    found = [p for p in glob.glob(os.path.join(out, "receipt_*.parquet"))
             if os.path.basename(p) != "receipt_draft.parquet"]
    assert len(found) == 1, found
    rows = read_all(found[0]).to_pylist()
    assert len(rows) == 1
    return rows[0]


def recount(source_lines, pairs):
    """The census by separate code: Counter over the output pairs against each source's line numbers."""
    seen = collections.Counter(pairs)
    files, listed = [], []
    for name in sorted(source_lines):
        lines = set(source_lines[name])
        missing = sorted(r for r in lines if seen[(name, r)] == 0)
        doubled = sorted(r for r in lines if seen[(name, r)] >= 2)
        files.append({"file": name, "lines_in": len(lines), "lines_out": sum(1 for f, _ in pairs if f == name),
                      "missing": len(missing), "doubled": len(doubled)})
        listed += [{"file": name, "row": r, "kind": "missing", "n_out": 0} for r in missing]
        listed += [{"file": name, "row": r, "kind": "doubled", "n_out": seen[(name, r)]} for r in doubled]
    for (f, r), n in seen.items():
        if f is None or r is None or f not in source_lines or r not in set(source_lines[f]):
            listed.append({"file": f, "row": r, "kind": "no_source", "n_out": n})
    listed.sort(key=lambda d: (d["file"] is None, d["file"] or "", d["row"] is None, d["row"] or 0))
    return files, listed


def known_case(tmp):
    """a.parquet 5 rows from 0, b.csv 4 rows from 1, c.txt 3 lines from 1 with no final newline; planted faults."""
    sources = write_sources(tmp, [("a", make_parquet(tmp, "a", 5), None, 0), ("b", make_csv(tmp, "b", 4), None, 1),
                                  ("c", make_text(tmp, "c", 3, final_newline=False), None, 1)])
    pairs = [("a", r) for r in range(5)] + [("b", 1), ("b", 2), ("b", 2), ("b", 4)]
    pairs += [("c", 1), ("c", 2), ("c", 3), ("c", 9), ("zzz", 7), (None, 1)]
    return sources, write_output(tmp, pairs)


# ---------- known answers ----------

def test_known_files_table_three_source_kinds():
    with tempfile.TemporaryDirectory() as tmp:
        sources, output = known_case(tmp)
        out = new_out(tmp)
        assert run(sources, output, out) == 0
        assert files_rows(out) == [
            {"file": "a", "lines_in": 5, "lines_out": 5, "missing": 0, "doubled": 0},
            {"file": "b", "lines_in": 4, "lines_out": 4, "missing": 1, "doubled": 1},
            {"file": "c", "lines_in": 3, "lines_out": 4, "missing": 0, "doubled": 0}]


def test_known_lines_table_missing_doubled_no_source():
    with tempfile.TemporaryDirectory() as tmp:
        sources, output = known_case(tmp)
        out = new_out(tmp)
        assert run(sources, output, out) == 0
        assert lines_rows(out) == [
            {"file": "b", "row": 2, "kind": "doubled", "n_out": 2},
            {"file": "b", "row": 3, "kind": "missing", "n_out": 0},
            {"file": "c", "row": 9, "kind": "no_source", "n_out": 1},
            {"file": "zzz", "row": 7, "kind": "no_source", "n_out": 1},
            {"file": None, "row": 1, "kind": "no_source", "n_out": 1}]


def test_known_receipt_counts_fail():
    with tempfile.TemporaryDirectory() as tmp:
        sources, output = known_case(tmp)
        out = new_out(tmp)
        assert run(sources, output, out) == 0
        rec = receipt(out)
        assert RECEIPT_FIELDS <= set(rec)
        assert rec["check"] == "line_census"
        assert (rec["n_cases"], rec["n_fail"], rec["n_pass"], rec["result"]) == (15, 5, 10, "FAIL")
        assert rec["pass_line"] == "missing, doubled and no_source are 0"
        assert rec["pass_line_utc"] == rec["started_utc"]


def test_known_receipt_input_fp_is_the_output_table():
    with tempfile.TemporaryDirectory() as tmp:
        sources, output = known_case(tmp)
        out = new_out(tmp)
        assert run(sources, output, out) == 0
        full = hashlib.sha256(file_bytes(output)).hexdigest()
        fp = receipt(out)["input_fp"]
        assert fp and full.startswith(fp)


def test_known_clean_run_passes_with_empty_lines_table():
    with tempfile.TemporaryDirectory() as tmp:
        sources = write_sources(tmp, [("p", make_parquet(tmp, "p", 3), None, 1),
                                      ("t", make_text(tmp, "t", 2, final_newline=True), None, 0),
                                      ("e", make_text(tmp, "e", 0), None, 0)])
        output = write_output(tmp, [("p", 1), ("p", 2), ("p", 3), ("t", 0), ("t", 1)])
        out = new_out(tmp)
        assert run(sources, output, out) == 0
        lines = read_all(os.path.join(out, "lines.parquet"))
        assert lines.num_rows == 0
        assert lines.column_names == LINES_COLS
        assert {r["file"]: r["lines_in"] for r in files_rows(out)} == {"e": 0, "p": 3, "t": 2}
        rec = receipt(out)
        assert (rec["n_cases"], rec["n_fail"], rec["n_pass"], rec["result"]) == (5, 0, 5, "PASS")


def test_known_row_col_source_counts_its_row_numbers():
    with tempfile.TemporaryDirectory() as tmp:
        src = make_parquet(tmp, "r", 3, row_col="line_no", rows=[10, 20, 30])
        sources = write_sources(tmp, [("r", src, "line_no", 0)])
        output = write_output(tmp, [("r", 10), ("r", 30), ("r", 0)])
        out = new_out(tmp)
        assert run(sources, output, out) == 0
        assert files_rows(out) == [{"file": "r", "lines_in": 3, "lines_out": 3, "missing": 1, "doubled": 0}]
        assert lines_rows(out) == [{"file": "r", "row": 0, "kind": "no_source", "n_out": 1},
                                   {"file": "r", "row": 20, "kind": "missing", "n_out": 0}]


def test_known_csv_row_col_source():
    with tempfile.TemporaryDirectory() as tmp:
        src = write_bytes(os.path.join(tmp, "k.csv"), b"id,v\n7,a\n8,b\n9,c\n")
        sources = write_sources(tmp, [("k", src, "id", 0)])
        output = write_output(tmp, [("k", 7), ("k", 8), ("k", 9), ("k", 9)])
        out = new_out(tmp)
        assert run(sources, output, out) == 0
        assert files_rows(out) == [{"file": "k", "lines_in": 3, "lines_out": 4, "missing": 0, "doubled": 1}]


def test_known_table_types_and_column_order():
    with tempfile.TemporaryDirectory() as tmp:
        sources, output = known_case(tmp)
        out = new_out(tmp)
        assert run(sources, output, out) == 0
        files = read_all(os.path.join(out, "files.parquet"))
        lines = read_all(os.path.join(out, "lines.parquet"))
        assert files.column_names == FILES_COLS
        assert lines.column_names == LINES_COLS
        assert files.schema.field("file").type == pa.string()
        assert all(files.schema.field(c).type == pa.int64() for c in FILES_COLS[1:])
        assert lines.schema.field("row").type == pa.int64()
        assert lines.schema.field("n_out").type == pa.int64()
        assert lines.schema.field("kind").type == pa.string()


def test_known_rerun_tables_byte_identical():
    with tempfile.TemporaryDirectory() as tmp:
        sources, output = known_case(tmp)
        one, two = new_out(tmp, "one"), new_out(tmp, "two")
        assert run(sources, output, one) == 0
        assert run(sources, output, two) == 0
        for name in ("files.parquet", "lines.parquet"):
            assert file_bytes(os.path.join(one, name)) == file_bytes(os.path.join(two, name))


def test_known_other_column_names_generic():
    with tempfile.TemporaryDirectory() as tmp:
        sources = write_sources(tmp, [("s", make_parquet(tmp, "s", 2), None, 0)])
        path = os.path.join(tmp, "OUT2.parquet")
        pq.write_table(pa.table({"src": ["s", "s"], "line": pa.array([0, 1], pa.int64())}), path)
        out = new_out(tmp)
        assert run(sources, path, out, file_col="src", row_col="line") == 0
        assert files_rows(out) == [{"file": "s", "lines_in": 2, "lines_out": 2, "missing": 0, "doubled": 0}]


# ---------- planted inputs ----------

def assert_nothing_written(out):
    assert os.listdir(out) == []


def test_planted_unreadable_source_refused():
    with tempfile.TemporaryDirectory() as tmp:
        bad = write_bytes(os.path.join(tmp, "bad.parquet"), b"not a parquet file")
        sources = write_sources(tmp, [("bad", bad, None, 0)])
        output = write_output(tmp, [("bad", 0)])
        out = new_out(tmp)
        code = run(sources, output, out)
        assert code is not None and code != 0
        assert_nothing_written(out)


def test_planted_missing_source_file_refused():
    with tempfile.TemporaryDirectory() as tmp:
        sources = write_sources(tmp, [("gone", os.path.join(tmp, "gone.parquet"), None, 0)])
        output = write_output(tmp, [("gone", 0)])
        out = new_out(tmp)
        code = run(sources, output, out)
        assert code is not None and code != 0
        assert_nothing_written(out)


def test_planted_file_col_not_in_output_refused():
    with tempfile.TemporaryDirectory() as tmp:
        sources = write_sources(tmp, [("a", make_parquet(tmp, "a", 2), None, 0)])
        output = write_output(tmp, [("a", 0), ("a", 1)])
        out = new_out(tmp)
        code = run(sources, output, out, file_col="nofile")
        assert code is not None and code != 0
        assert_nothing_written(out)


def test_planted_row_col_not_in_output_refused():
    with tempfile.TemporaryDirectory() as tmp:
        sources = write_sources(tmp, [("a", make_parquet(tmp, "a", 2), None, 0)])
        output = write_output(tmp, [("a", 0), ("a", 1)])
        out = new_out(tmp)
        code = run(sources, output, out, row_col="norow")
        assert code is not None and code != 0
        assert_nothing_written(out)


def test_planted_text_source_with_row_col_refused():
    with tempfile.TemporaryDirectory() as tmp:
        sources = write_sources(tmp, [("t", make_text(tmp, "t", 3), "n", 0)])
        output = write_output(tmp, [("t", 0)])
        out = new_out(tmp)
        code = run(sources, output, out)
        assert code is not None and code != 0
        assert_nothing_written(out)


def test_planted_out_dir_taken_exit_3():
    with tempfile.TemporaryDirectory() as tmp:
        sources, output = known_case(tmp)
        out = new_out(tmp)
        write_bytes(os.path.join(out, "files.parquet"), b"keep me")
        assert run(sources, output, out) == 3
        assert file_bytes(os.path.join(out, "files.parquet")) == b"keep me"


def test_planted_one_dropped_line_is_listed():
    with tempfile.TemporaryDirectory() as tmp:
        sources = write_sources(tmp, [("a", make_parquet(tmp, "a", 50), None, 0)])
        drop = random.Random(7).randrange(50)
        output = write_output(tmp, [("a", r) for r in range(50) if r != drop])
        out = new_out(tmp)
        assert run(sources, output, out) == 0
        assert lines_rows(out) == [{"file": "a", "row": drop, "kind": "missing", "n_out": 0}]
        assert receipt(out)["result"] == "FAIL"


# ---------- random inputs (hypothesis) and the recount ----------

CASE = st.lists(st.tuples(st.sampled_from(["parquet", "csv", "text"]), st.integers(0, 8), st.integers(0, 1),
                          st.lists(st.integers(0, 3), min_size=8, max_size=8)), min_size=1, max_size=3)
EXTRA = st.lists(st.tuples(st.sampled_from(["a0", "nope", None]), st.one_of(st.none(), st.integers(-3, 20))),
                 max_size=4)


def build_case(tmp, case, extra, seed):
    """Sources a0, a1, ... of the drawn kinds; each line copied 0-3 times into the output; extras; shuffled."""
    makers = {"parquet": make_parquet, "csv": make_csv, "text": make_text}
    rows, source_lines, pairs = [], {}, []
    for i, (kind, n, first, copies) in enumerate(case):
        name = f"a{i}"
        rows.append((name, makers[kind](tmp, name, n), None, first))
        source_lines[name] = list(range(first, first + n))
        for j, r in enumerate(source_lines[name]):
            pairs += [(name, r)] * copies[j]
    pairs += list(extra)
    random.Random(seed).shuffle(pairs)
    return write_sources(tmp, rows), write_output(tmp, pairs), source_lines, pairs


@HYP
@given(case=CASE, extra=EXTRA, seed=st.integers(0, 10**6))
def test_recount_files_and_lines_equal_separate_count(case, extra, seed):
    with tempfile.TemporaryDirectory() as tmp:
        sources, output, source_lines, pairs = build_case(tmp, case, extra, seed)
        out = new_out(tmp)
        assert run(sources, output, out) == 0
        want_files, want_lines = recount(source_lines, pairs)
        assert files_rows(out) == want_files
        assert lines_rows(out) == want_lines


@HYP
@given(case=CASE, extra=EXTRA, seed=st.integers(0, 10**6))
def test_recount_receipt_counts(case, extra, seed):
    with tempfile.TemporaryDirectory() as tmp:
        sources, output, source_lines, pairs = build_case(tmp, case, extra, seed)
        out = new_out(tmp)
        assert run(sources, output, out) == 0
        want_files, want_lines = recount(source_lines, pairs)
        n_src = sum(f["lines_in"] for f in want_files)
        n_fail = len(want_lines)
        rec = receipt(out)
        assert rec["n_cases"] == n_src + sum(1 for d in want_lines if d["kind"] == "no_source")
        assert rec["n_fail"] == n_fail
        assert rec["n_pass"] == rec["n_cases"] - n_fail
        assert rec["result"] == ("PASS" if n_fail == 0 else "FAIL")


@HYP
@given(case=CASE, extra=EXTRA, seed=st.integers(0, 10**6), seed2=st.integers(0, 10**6))
def test_property_shuffled_output_same_census(case, extra, seed, seed2):
    with tempfile.TemporaryDirectory() as tmp:
        sources, output, _, pairs = build_case(tmp, case, extra, seed)
        shuffled = list(pairs)
        random.Random(seed2).shuffle(shuffled)
        output2 = write_output(tmp, shuffled, name="OUTPUT2.parquet")
        one, two = new_out(tmp, "one"), new_out(tmp, "two")
        assert run(sources, output, one) == 0
        assert run(sources, output2, two) == 0
        for name in ("files.parquet", "lines.parquet"):
            assert file_bytes(os.path.join(one, name)) == file_bytes(os.path.join(two, name))


@HYP
@given(case=CASE, extra=EXTRA, seed=st.integers(0, 10**6))
def test_property_inputs_never_changed(case, extra, seed):
    with tempfile.TemporaryDirectory() as tmp:
        sources, output, _, _ = build_case(tmp, case, extra, seed)
        inputs = sorted(glob.glob(os.path.join(tmp, "*")))
        before = {p: file_bytes(p) for p in inputs}
        out = new_out(tmp)
        assert run(sources, output, out) == 0
        assert {p: file_bytes(p) for p in inputs} == before


@HYP
@given(case=CASE, extra=EXTRA, seed=st.integers(0, 10**6))
def test_property_counts_add_up(case, extra, seed):
    with tempfile.TemporaryDirectory() as tmp:
        sources, output, _, _ = build_case(tmp, case, extra, seed)
        out = new_out(tmp)
        assert run(sources, output, out) == 0
        listed = lines_rows(out)
        for f in files_rows(out):
            mine = [d for d in listed if d["file"] == f["file"]]
            assert f["missing"] == sum(1 for d in mine if d["kind"] == "missing")
            assert f["doubled"] == sum(1 for d in mine if d["kind"] == "doubled")
        keys = [(d["file"] is None, d["file"] or "", d["row"] is None, d["row"] or 0) for d in listed]
        assert keys == sorted(keys)


# ---------- speed ----------

def test_speed_ten_million_lines_under_60_seconds():
    n = 10_000_000
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "big.parquet")
        pq.write_table(pa.table({"v": pa.array(range(n), pa.int64())}), src)
        sources = write_sources(tmp, [("big", src, None, 0)])
        output = os.path.join(tmp, "OUTPUT.parquet")
        pq.write_table(pa.table({"file": pa.array(["big"] * n, pa.string()),
                                 "row": pa.array(range(n), pa.int64())}), output)
        out = new_out(tmp)
        start = time.monotonic()
        code = run(sources, output, out)
        took = time.monotonic() - start
        assert code == 0
        assert took < 60, took
        assert files_rows(out) == [{"file": "big", "lines_in": n, "lines_out": n, "missing": 0, "doubled": 0}]
