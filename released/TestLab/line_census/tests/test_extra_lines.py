"""T3 extra tests for line_census: the refusals and receipt-tool failures no T2 test reached (F7, ARCHITECTURE 6.5).

Each test names the requirement it proves. Refusals exit 2 and write nothing; a receipt tool that is missing or fails
exits 3 (ARCHITECTURE 6.5).
"""
import os
import shutil
import subprocess
import sys

import line_census
import pyarrow as pa
import pyarrow.parquet as pq

SOURCES_SCHEMA = pa.schema([("name", pa.string()), ("path", pa.string()), ("row_col", pa.string()),
                            ("first_row", pa.int64())])
OUT_SCHEMA = pa.schema([("file", pa.string()), ("row", pa.int64())])


def write_sources(folder, rows):
    """rows: (name, path, row_col or None, first_row)."""
    path = os.path.join(folder, "SOURCES.parquet")
    table = pa.Table.from_pylist([{"name": n, "path": p, "row_col": rc, "first_row": fr} for n, p, rc, fr in rows],
                                 schema=SOURCES_SCHEMA)
    pq.write_table(table, path)
    return path


def write_output(folder, pairs):
    path = os.path.join(folder, "OUTPUT.parquet")
    pq.write_table(pa.Table.from_pylist([{"file": f, "row": r} for f, r in pairs], schema=OUT_SCHEMA), path)
    return path


def make_parquet(folder, n):
    path = os.path.join(folder, "a.parquet")
    pq.write_table(pa.table({"v": list(range(n))}), path)
    return path


def new_out(folder):
    path = os.path.join(folder, "out")
    os.mkdir(path)
    return path


def argv(sources, output, out, row_col="row"):
    return ["--sources", str(sources), "--output", str(output), "--file-col", "file", "--row-col", row_col,
            "--out", str(out)]


def good_case(folder):
    src = make_parquet(folder, 3)
    sources = write_sources(folder, [("a", src, None, 0)])
    output = write_output(folder, [("a", 0), ("a", 1), ("a", 2)])
    return sources, output, new_out(folder)


def test_extra_F7_unreadable_sources_refused(tmp_path):
    sources = os.path.join(tmp_path, "SOURCES.parquet")
    with open(sources, "wb") as fh:
        fh.write(b"not a parquet file")
    output = write_output(tmp_path, [("a", 0)])
    out = new_out(tmp_path)
    assert line_census.main(argv(sources, output, out)) == 2
    assert os.listdir(out) == []


def test_extra_F7_sources_missing_column_refused(tmp_path):
    src = make_parquet(tmp_path, 2)
    sources = os.path.join(tmp_path, "SOURCES.parquet")
    pq.write_table(pa.table({"name": ["a"], "path": [src]}), sources)
    output = write_output(tmp_path, [("a", 0)])
    out = new_out(tmp_path)
    assert line_census.main(argv(sources, output, out)) == 2
    assert os.listdir(out) == []


def test_extra_F7_sources_repeated_name_refused(tmp_path):
    src = make_parquet(tmp_path, 2)
    sources = write_sources(tmp_path, [("a", src, None, 0), ("a", src, None, 0)])
    output = write_output(tmp_path, [("a", 0)])
    out = new_out(tmp_path)
    assert line_census.main(argv(sources, output, out)) == 2
    assert os.listdir(out) == []


def test_extra_F7_sources_empty_name_refused(tmp_path):
    src = make_parquet(tmp_path, 2)
    sources = write_sources(tmp_path, [(None, src, None, 0)])
    output = write_output(tmp_path, [("a", 0)])
    out = new_out(tmp_path)
    assert line_census.main(argv(sources, output, out)) == 2
    assert os.listdir(out) == []


def test_extra_F7_parquet_source_without_its_row_col_refused(tmp_path):
    src = make_parquet(tmp_path, 2)
    sources = write_sources(tmp_path, [("a", src, "line_no", 0)])
    output = write_output(tmp_path, [("a", 0)])
    out = new_out(tmp_path)
    assert line_census.main(argv(sources, output, out)) == 2
    assert os.listdir(out) == []


def test_extra_F7_output_row_not_a_number_refused(tmp_path):
    src = make_parquet(tmp_path, 2)
    sources = write_sources(tmp_path, [("a", src, None, 0)])
    output = os.path.join(tmp_path, "OUTPUT.parquet")
    pq.write_table(pa.table({"file": ["a", "a"], "row": ["zero", "one"]}), output)
    out = new_out(tmp_path)
    assert line_census.main(argv(sources, output, out)) == 2
    assert os.listdir(out) == []


def test_extra_F8_receipt_tool_not_found_exits_3(tmp_path, monkeypatch):
    sources, output, out = good_case(tmp_path)
    monkeypatch.setattr(line_census, "LAB_LAYOUTS", ())
    assert line_census.main(argv(sources, output, out)) == 3
    assert not [n for n in os.listdir(out) if n.startswith("receipt_") and n != "receipt_draft.parquet"]


def test_extra_F8_receipt_tool_failing_exits_3(tmp_path, monkeypatch):
    sources, output, out = good_case(tmp_path)
    failing = shutil.which("false")
    assert failing is not None
    monkeypatch.setattr(line_census.sys, "executable", failing)
    assert line_census.main(argv(sources, output, out)) == 3
    assert not [n for n in os.listdir(out) if n.startswith("receipt_") and n != "receipt_draft.parquet"]


def test_extra_F8_one_command_runs_as_a_program(tmp_path):
    sources, output, out = good_case(tmp_path)
    done = subprocess.run([sys.executable, "-B", line_census.__file__, *argv(sources, output, out)],
                          capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr
    assert os.path.isfile(os.path.join(out, "files.parquet"))
    assert os.path.isfile(os.path.join(out, "lines.parquet"))
