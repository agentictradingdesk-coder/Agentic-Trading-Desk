"""T3 extra tests for row_count: the draft keeps the receipt tool's DRAFT_SCHEMA (ARCHITECTURE 4, 5.2), each refusal
names what is wrong (6.5: "REFUSED, names it"), and the receipt's run_s is the run's own seconds (5.3).
"""
import datetime
import glob
import importlib
import os
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq

UTC = datetime.timezone.utc


def tool():
    return importlib.import_module("row_count")


def make(tmp, arr=None, field=None):
    table = os.path.join(tmp, "table.parquet")
    arr = pa.array([1, 2, 2], pa.int64()) if arr is None else arr
    schema = pa.schema([field]) if field is not None else None
    pq.write_table(pa.table({"x": arr}, schema=schema), table)
    out = os.path.join(tmp, "out")
    os.mkdir(out)
    return table, out


def read_all(path):
    pf = pq.ParquetFile(str(path))
    return pf.read(columns=pf.schema_arrow.names)


def test_extra_draft_has_the_receipt_draft_schema():
    """5.2: the draft is written in the receipt tool's DRAFT_SCHEMA: second timestamps in UTC, int64 counts."""
    rc = tool()
    started = datetime.datetime(2026, 1, 1, 12, 0, 0, tzinfo=UTC)
    draft = rc.draft_table(3, 3, ("a" * 16, "b" * 16), started, 0.25)
    assert draft.schema.equals(rc.DRAFT_SCHEMA)
    assert draft.schema.field("started_utc").type == pa.timestamp("s", tz="UTC")
    assert draft.schema.field("n_cases").type == pa.int64()


def test_extra_draft_file_in_out_dir_has_the_schema():
    """5.2: receipt_draft.parquet on disk holds DRAFT_SCHEMA and the run's counts."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make(tmp)
        assert tool().main(["--table", table, "--column", "x", "--out", out]) == 0
        draft = read_all(os.path.join(out, "receipt_draft.parquet"))
        assert draft.schema.names == tool().DRAFT_SCHEMA.names
        assert pa.types.is_timestamp(draft.schema.field("started_utc").type)
        assert draft.schema.field("started_utc").type.tz == "UTC"
        row = draft.to_pylist()[0]
        assert row["started_utc"].microsecond == 0
        assert row["n_cases"] == 3 and row["n_pass"] == 3 and row["n_fail"] == 0
        assert 0 <= row["run_s"] < 60


def test_extra_receipt_run_s_is_the_run_seconds():
    """5.3: run_s is seconds from the start of the run to the draft: small, never negative."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make(tmp)
        assert tool().main(["--table", table, "--column", "x", "--out", out]) == 0
        found = [p for p in glob.glob(os.path.join(out, "receipt_*.parquet"))
                 if os.path.basename(p) != "receipt_draft.parquet"]
        rec = read_all(found[0]).to_pylist()[0]
        assert 0 <= rec["run_s"] < 60
        assert rec["pass_line"]


def test_extra_counts_keep_the_input_field():
    """F4: the value field of counts.parquet is the input's field, its nullability and metadata kept."""
    field = pa.field("x", pa.int64(), nullable=False, metadata={"unit": "rows"})
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make(tmp, field=field)
        assert tool().main(["--table", table, "--column", "x", "--out", out]) == 0
        got = read_all(os.path.join(out, "counts.parquet")).schema
        assert got.field("x").type == pa.int64()
        assert got.field("x").nullable is False
        assert got.field("n_rows").type == pa.int64()


def test_extra_refusal_names_the_missing_column(capsys):
    """6.5: the missing column is named on stderr after REFUSED."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make(tmp)
        assert tool().main(["--table", table, "--column", "zcol", "--out", out]) == 2
        err = capsys.readouterr().err
        assert err.startswith("REFUSED: ")
        assert "zcol" in err and "is not a column of the table" in err


def test_extra_refusal_names_an_unreadable_table(capsys):
    """6.5: an unreadable table is named as such on stderr."""
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "out")
        os.mkdir(out)
        bad = os.path.join(tmp, "bad.parquet")
        with open(bad, "w", encoding="utf-8") as fh:
            fh.write("not parquet\n")
        assert tool().main(["--table", bad, "--column", "x", "--out", out]) == 2
        err = capsys.readouterr().err
        assert err.startswith("REFUSED: ") and "cannot read table" in err


def test_extra_refusal_names_out_not_a_folder(capsys):
    """6.5: an OUT_DIR that is not a folder is named on stderr."""
    with tempfile.TemporaryDirectory() as tmp:
        table, _ = make(tmp)
        out = os.path.join(tmp, "nowhere")
        assert tool().main(["--table", table, "--column", "x", "--out", out]) == 2
        err = capsys.readouterr().err
        assert err.startswith("REFUSED: ") and "OUT_DIR is not a folder" in err and "nowhere" in err


def test_extra_refusal_names_the_taken_output(capsys):
    """6.5: an output name already in OUT_DIR is named on stderr."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make(tmp)
        with open(os.path.join(out, "counts.parquet"), "wb") as fh:
            fh.write(b"keep")
        assert tool().main(["--table", table, "--column", "x", "--out", out]) == 3
        err = capsys.readouterr().err
        assert err.startswith("REFUSED: ") and "already holds" in err and "counts.parquet" in err


def test_extra_stdout_has_counts_then_receipt_lines(capsys):
    """6.5: stdout holds the counts path on its own line, then the receipt tool's output."""
    with tempfile.TemporaryDirectory() as tmp:
        table, out = make(tmp)
        assert tool().main(["--table", table, "--column", "x", "--out", out]) == 0
        lines = capsys.readouterr().out.splitlines()
        assert lines[0] == os.path.join(out, "counts.parquet")
        assert len(lines) >= 2
