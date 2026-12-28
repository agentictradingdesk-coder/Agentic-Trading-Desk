"""T3 extra tests for line_census (tester4, 7 Dec 2026): planted faults that survived the locked suite.

Each test names the claim it proves (ARCHITECTURE 3.1, 5.4, 6.5; answers.toml receipt_fields).
The tool is driven in-process through line_census.main(argv), as the locked tests do.
"""
import glob
import hashlib
import importlib
import os
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq

SOURCES_SCHEMA = pa.schema([("name", pa.string()), ("path", pa.string()), ("row_col", pa.string()),
                            ("first_row", pa.int64())])
OUT_SCHEMA = pa.schema([("file", pa.string()), ("row", pa.int64())])
FILES_COLS = ["file", "lines_in", "lines_out", "missing", "doubled"]
ARGS = ("--sources", "--output", "--file-col", "--row-col", "--out")


def tool():
    return importlib.import_module("line_census")


def argv_for(sources, output, out, file_col="file", row_col="row"):
    return ["--sources", str(sources), "--output", str(output), "--file-col", file_col, "--row-col", row_col,
            "--out", str(out)]


def call(argv):
    """main's exit code; a SystemExit counts by its code."""
    try:
        code = tool().main(argv)
    except SystemExit as stop:
        code = stop.code
    return 0 if code is None else code


def put_bytes(path, data):
    with open(path, "wb") as fh:
        fh.write(data)
    return str(path)


def bytes_of(path):
    with open(path, "rb") as fh:
        return fh.read()


def sources_file(folder, rows, name="SOURCES.parquet"):
    path = os.path.join(folder, name)
    table = pa.Table.from_pylist([{"name": n, "path": p, "row_col": rc, "first_row": fr} for n, p, rc, fr in rows],
                                 schema=SOURCES_SCHEMA)
    pq.write_table(table, path)
    return path


def output_file(folder, pairs, name="OUTPUT.parquet"):
    path = os.path.join(folder, name)
    pq.write_table(pa.Table.from_pylist([{"file": f, "row": r} for f, r in pairs], schema=OUT_SCHEMA), path)
    return path


def parquet_source(folder, name, n):
    path = os.path.join(folder, f"{name}.parquet")
    pq.write_table(pa.table({"v": pa.array(range(n), pa.int64())}), path)
    return path


def fresh_out(folder, name="out"):
    path = os.path.join(folder, name)
    os.mkdir(path)
    return path


def read_all(path):
    pf = pq.ParquetFile(str(path))
    return pf.read(columns=pf.schema_arrow.names)


def the_receipt(out):
    found = [p for p in glob.glob(os.path.join(out, "receipt_*.parquet"))
             if os.path.basename(p) != "receipt_draft.parquet"]
    assert len(found) == 1, found
    return read_all(found[0]).to_pylist()[0]


def refused_with(capsys, argv, word, out):
    """F7 / 6.5: exit 2, REFUSED on stderr naming the cause, nothing written."""
    capsys.readouterr()
    assert call(argv) == 2
    err = capsys.readouterr().err
    assert err.startswith("REFUSED:"), err
    assert word in err, err
    assert os.listdir(out) == []


# ---------- F7 / 6.5: wrong arguments ----------

def test_extra_F7_each_missing_argument_is_a_usage_exit_2():
    with tempfile.TemporaryDirectory() as tmp:
        sources = sources_file(tmp, [("a", parquet_source(tmp, "a", 2), None, 0)])
        output = output_file(tmp, [("a", 0), ("a", 1)])
        out = fresh_out(tmp)
        full = argv_for(sources, output, out)
        for flag in ARGS:
            at = full.index(flag)
            argv = full[:at] + full[at + 2:]
            try:
                tool().main(argv)
            except SystemExit as stop:
                assert stop.code == 2, flag
            else:
                raise AssertionError(f"no usage exit without {flag}")
            assert os.listdir(out) == [], flag


# ---------- F7 / 5.4: every refusal names its cause ----------

def test_extra_F7_unreadable_sources_list_named(capsys):
    with tempfile.TemporaryDirectory() as tmp:
        sources = put_bytes(os.path.join(tmp, "SOURCES.parquet"), b"not parquet")
        output = output_file(tmp, [("a", 0)])
        out = fresh_out(tmp)
        refused_with(capsys, argv_for(sources, output, out), "sources", out)


def test_extra_F7_sources_list_missing_column_named(capsys):
    with tempfile.TemporaryDirectory() as tmp:
        sources = os.path.join(tmp, "SOURCES.parquet")
        pq.write_table(pa.table({"name": ["a"], "path": [parquet_source(tmp, "a", 1)], "row_col": [None]}), sources)
        output = output_file(tmp, [("a", 0)])
        out = fresh_out(tmp)
        refused_with(capsys, argv_for(sources, output, out), "first_row", out)


def test_extra_F7_repeated_source_name_refused(capsys):
    with tempfile.TemporaryDirectory() as tmp:
        path = parquet_source(tmp, "a", 1)
        sources = sources_file(tmp, [("a", path, None, 0), ("a", path, None, 0)])
        output = output_file(tmp, [("a", 0)])
        out = fresh_out(tmp)
        refused_with(capsys, argv_for(sources, output, out), "name", out)


def test_extra_F7_empty_source_name_refused(capsys):
    with tempfile.TemporaryDirectory() as tmp:
        sources = sources_file(tmp, [(None, parquet_source(tmp, "a", 1), None, 0)])
        output = output_file(tmp, [("a", 0)])
        out = fresh_out(tmp)
        refused_with(capsys, argv_for(sources, output, out), "name", out)


def test_extra_F7_text_source_with_row_col_named(capsys):
    with tempfile.TemporaryDirectory() as tmp:
        text = put_bytes(os.path.join(tmp, "notes.txt"), b"one\ntwo\n")
        sources = sources_file(tmp, [("textsrc", text, "n", 0)])
        output = output_file(tmp, [("textsrc", 0)])
        out = fresh_out(tmp)
        refused_with(capsys, argv_for(sources, output, out), "textsrc", out)


def test_extra_F7_unreadable_source_named(capsys):
    with tempfile.TemporaryDirectory() as tmp:
        bad = put_bytes(os.path.join(tmp, "bad.parquet"), b"not parquet")
        sources = sources_file(tmp, [("badsrc", bad, None, 0)])
        output = output_file(tmp, [("badsrc", 0)])
        out = fresh_out(tmp)
        refused_with(capsys, argv_for(sources, output, out), "badsrc", out)


def test_extra_F7_source_row_col_not_in_parquet_named(capsys):
    with tempfile.TemporaryDirectory() as tmp:
        sources = sources_file(tmp, [("a", parquet_source(tmp, "a", 2), "line_no", 0)])
        output = output_file(tmp, [("a", 0)])
        out = fresh_out(tmp)
        refused_with(capsys, argv_for(sources, output, out), "line_no", out)


def test_extra_F7_output_column_missing_named(capsys):
    with tempfile.TemporaryDirectory() as tmp:
        sources = sources_file(tmp, [("a", parquet_source(tmp, "a", 2), None, 0)])
        output = output_file(tmp, [("a", 0)])
        out = fresh_out(tmp)
        refused_with(capsys, argv_for(sources, output, out, file_col="nofile"), "nofile", out)


def test_extra_F7_unreadable_output_named(capsys):
    with tempfile.TemporaryDirectory() as tmp:
        sources = sources_file(tmp, [("a", parquet_source(tmp, "a", 2), None, 0)])
        output = put_bytes(os.path.join(tmp, "OUTPUT.parquet"), b"not parquet")
        out = fresh_out(tmp)
        refused_with(capsys, argv_for(sources, output, out), "output", out)


def test_extra_F7_out_dir_not_a_folder_named(capsys):
    with tempfile.TemporaryDirectory() as tmp:
        sources = sources_file(tmp, [("a", parquet_source(tmp, "a", 2), None, 0)])
        output = output_file(tmp, [("a", 0)])
        missing = os.path.join(tmp, "no_such_folder")
        capsys.readouterr()
        assert call(argv_for(sources, output, missing)) == 2
        err = capsys.readouterr().err
        assert err.startswith("REFUSED:") and "no_such_folder" in err, err
        assert not os.path.exists(missing)


# ---------- 6.5: an output already in OUT_DIR, exit 3, nothing replaced ----------

def test_extra_F7_lines_or_draft_taken_exit_3():
    for taken in ("lines.parquet", "receipt_draft.parquet"):
        with tempfile.TemporaryDirectory() as tmp:
            sources = sources_file(tmp, [("a", parquet_source(tmp, "a", 2), None, 0)])
            output = output_file(tmp, [("a", 0), ("a", 1)])
            out = fresh_out(tmp)
            put_bytes(os.path.join(out, taken), b"keep me")
            assert call(argv_for(sources, output, out)) == 3, taken
            assert os.listdir(out) == [taken]
            assert bytes_of(os.path.join(out, taken)) == b"keep me"


# ---------- F1: a csv row-number column that is not the first column ----------

def test_extra_F1_csv_row_col_not_first_column():
    with tempfile.TemporaryDirectory() as tmp:
        src = put_bytes(os.path.join(tmp, "k.csv"), b"v,id\na,7\nb,8\nc,9\n")
        sources = sources_file(tmp, [("k", src, "id", 0)])
        output = output_file(tmp, [("k", 7), ("k", 9), ("k", 9)])
        out = fresh_out(tmp)
        assert call(argv_for(sources, output, out)) == 0
        assert read_all(os.path.join(out, "files.parquet")).to_pylist() == [
            {"file": "k", "lines_in": 3, "lines_out": 3, "missing": 1, "doubled": 1}]


# ---------- F6 / 5.4: no source at all still writes both tables with their columns ----------

def test_extra_F6_no_sources_tables_keep_columns_and_types():
    with tempfile.TemporaryDirectory() as tmp:
        sources = sources_file(tmp, [])
        output = output_file(tmp, [("x", 1)])
        out = fresh_out(tmp)
        assert call(argv_for(sources, output, out)) == 0
        files = read_all(os.path.join(out, "files.parquet"))
        assert files.num_rows == 0
        assert files.column_names == FILES_COLS
        assert files.schema.field("file").type == pa.string()
        assert all(files.schema.field(c).type == pa.int64() for c in FILES_COLS[1:])
        lines = read_all(os.path.join(out, "lines.parquet")).to_pylist()
        assert lines == [{"file": "x", "row": 1, "kind": "no_source", "n_out": 1}]
        rec = the_receipt(out)
        assert (rec["n_cases"], rec["n_fail"], rec["result"]) == (1, 1, "FAIL")


# ---------- F8: tool_fp is the code's own fingerprint, not the input's ----------

def test_extra_F8_tool_fp_is_the_code():
    with tempfile.TemporaryDirectory() as tmp:
        sources = sources_file(tmp, [("a", parquet_source(tmp, "a", 2), None, 0)])
        output = output_file(tmp, [("a", 0), ("a", 1)])
        out = fresh_out(tmp)
        assert call(argv_for(sources, output, out)) == 0
        rec = the_receipt(out)
        code_fp = hashlib.sha256(bytes_of(tool().__file__)).hexdigest()
        input_fp = hashlib.sha256(bytes_of(output)).hexdigest()
        assert rec["tool_fp"] and code_fp.startswith(rec["tool_fp"])
        assert input_fp.startswith(rec["input_fp"])
        assert rec["result"] == "PASS"
