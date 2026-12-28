"""Extra T3 tests (tester2, 7 Dec 2026): each one catches planted faults that survived the first full mutation run.

Every test names the claim or contract line it holds and the survivors it is written for.
"""
import datetime
import os
import time

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import compare

TS = pa.timestamp("s", tz="UTC")
T0 = datetime.datetime(2026, 1, 5, 10, 0, 0, tzinfo=datetime.timezone.utc)


def write(path: str, data: dict[str, list[object]], schema: pa.Schema | None = None) -> str:
    pq.write_table(pa.table(data, schema=schema), path)
    return path


def pair(tmp: str) -> tuple[str, str]:
    a = write(os.path.join(tmp, "a.parquet"), {"k": [1, 2, 3], "v": [1.0, 2.0, 3.0]})
    b = write(os.path.join(tmp, "b.parquet"), {"k": [1, 2, 4], "v": [1.0, 2.5, 4.0]})
    return a, b


def out_dir(tmp: str) -> str:
    out = os.path.join(tmp, "out")
    os.mkdir(out)
    return out


def receipt_rows(out: str) -> dict[str, list[object]]:
    """Every receipt row the receipt tool wrote under OUT_DIR/receipts, the columns it has."""
    rows: dict[str, list[object]] = {}
    for root, _, files in os.walk(os.path.join(out, "receipts")):
        for f in files:
            if f.endswith(".parquet"):
                pf = pq.ParquetFile(os.path.join(root, f))
                for name, values in pf.read(columns=pf.schema_arrow.names).to_pydict().items():
                    rows.setdefault(name, []).extend(values)
    return rows


# ---------- command line (survivors x_parse_args__mutmut_2..39) ----------

@pytest.mark.parametrize("drop", ["--first", "--second", "--keys", "--out"])
def test_planted_missing_required_argument_is_a_usage_error(tmp_path, capsys, drop):
    """Contract command: --first, --second, --keys and --out are all needed; without one, a usage error (exit 2)."""
    a, b = pair(str(tmp_path))
    full = {"--first": a, "--second": b, "--keys": "k", "--out": out_dir(str(tmp_path))}
    argv = [x for name, value in full.items() if name != drop for x in (name, value)]
    with pytest.raises(SystemExit) as stop:
        compare.main(argv)
    assert stop.value.code == 2
    err = capsys.readouterr().err
    assert err.startswith("usage: compare ")
    assert drop in err
    assert os.listdir(full["--out"]) == []


def test_known_no_tol_argument_runs(tmp_path):
    """Contract command: --tol is optional; without it every column compares exactly and the run is done (exit 0)."""
    a, b = pair(str(tmp_path))
    out = out_dir(str(tmp_path))
    assert compare.main(["--first", a, "--second", b, "--keys", "k", "--out", out]) == 0
    cells = pq.ParquetFile(os.path.join(out, "cells.parquet"))
    assert cells.read(columns=["column"]).num_rows == 1


# ---------- tolerances (survivors x_parse_tol__mutmut_7, _18) ----------

def test_known_zero_tolerance_is_allowed():
    """C4 and the contract: a tolerance is a finite number >= 0, so 0 is allowed."""
    tol, faults = compare.parse_tol("v=0")
    assert faults == []
    assert tol == {"v": 0.0}


def test_planted_tolerance_with_two_equals_is_a_fault():
    """C4: 'v=1=2' gives no finite number for v, so it is a fault."""
    _, faults = compare.parse_tol("v=1=2")
    assert len(faults) == 1


# ---------- types (survivor x_same_type__mutmut_1) ----------

def test_planted_time_against_number_column_is_a_type_fault():
    """Input: the two tables have the same types; a time column in one and a number in the other is refused."""
    a = pa.table({"k": [1], "t": pa.array([T0], TS)})
    b = pa.table({"k": [1], "t": pa.array([5], pa.int64())})
    faults = compare.check_inputs(a, b, ["k"], {})
    assert len(faults) == 1


# ---------- times keep their zone (survivors x_to_seconds__mutmut_25, _27) ----------

def test_known_time_key_keeps_its_zone_in_cells():
    """C3 and C6: the key columns of cells.parquet are the --keys columns, a UTC time key stays a UTC time."""
    keys = pa.array([T0, T0 + datetime.timedelta(seconds=1)], TS)
    a = pa.table({"t": keys, "v": [1, 2]})
    b = pa.table({"t": keys, "v": [1, 3]})
    tables, _ = compare.compare(a, b, ["t"], {})
    assert tables[2].num_rows == 1
    assert tables[2].schema.field("t").type.tz == "UTC"


# ---------- odd key names (survivor x_row_name__mutmut_7) ----------

def test_known_keys_named_like_a_row_index():
    """C9: any column names; keys named '_row' and '_' still match rows by key."""
    a = pa.table({"_row": [1, 2], "_": ["x", "y"], "v": [1, 2]})
    b = pa.table({"_row": [1], "_": ["x"], "v": [1]})
    tables, counts = compare.compare(a, b, ["_row", "_"], {})
    assert tables[0].to_pydict() == {"_row": [2], "_": ["y"], "v": [2]}
    assert tables[1].num_rows == 0
    assert counts["clean"] == 0


# ---------- a taken name writes nothing (survivors x_taken_names__mutmut_5, x_main__mutmut_45) ----------

def test_planted_taken_draft_name_writes_nothing(tmp_path):
    """Contract: exit 3 when a name in OUT_DIR is taken, and then nothing is written."""
    a, b = pair(str(tmp_path))
    out = out_dir(str(tmp_path))
    with open(os.path.join(out, "draft.parquet"), "wb") as fh:
        fh.write(b"mine")
    assert compare.main(["--first", a, "--second", b, "--keys", "k", "--out", out]) == 3
    assert os.listdir(out) == ["draft.parquet"]


# ---------- the draft is in the receipt shape (survivors x_draft_table__mutmut_44, _62, _64) ----------

def test_known_draft_types_are_the_receipt_shape():
    """C8: times in seconds and UTC (CL01), counts as integers, run_s as a float."""
    counts = {"n_cases": 3, "n_pass": 2, "clean": 0}
    draft = compare.draft_table(counts, ("a" * 16, "b" * 16), T0, 0.5)
    assert draft.schema.field("started_utc").type == TS
    assert draft.schema.field("pass_line_utc").type == TS
    assert draft.schema.field("n_cases").type == pa.int64()
    assert draft.schema.field("run_s").type == pa.float64()


# ---------- the receipt itself (survivors x_main__mutmut_3, _4, _100, _114) ----------

def test_known_receipt_times_and_place(tmp_path, monkeypatch):
    """C8 and C10: the receipt is written in OUT_DIR/receipts, started_utc is the UTC start, run_s is the run time."""
    monkeypatch.setenv("TZ", "America/New_York")
    time.tzset()
    try:
        a, b = pair(str(tmp_path))
        out = out_dir(str(tmp_path))
        before = datetime.datetime.now(datetime.timezone.utc)
        assert compare.main(["--first", a, "--second", b, "--keys", "k", "--out", out]) == 0
        after = datetime.datetime.now(datetime.timezone.utc)
    finally:
        monkeypatch.delenv("TZ")
        time.tzset()
    assert set(os.listdir(out)) <= {"only_first.parquet", "only_second.parquet", "cells.parquet", "draft.parquet",
                                    "receipts"}
    rows = receipt_rows(out)
    assert len(rows["run_s"]) == 1
    assert 0 <= rows["run_s"][0] < 120
    started = rows["started_utc"][0]
    assert before - datetime.timedelta(seconds=2) <= started <= after


# ---------- finding the receipt tool (survivors x_find_receipt_tool__mutmut_4, _8, _10, _12) ----------

def test_known_receipt_tool_not_found_names_first_place(tmp_path):
    """The run names where the receipt tool was first looked for when it is missing."""
    start = str(tmp_path / "x")
    os.mkdir(start)
    assert compare.find_receipt_tool([start]) == os.path.join(start, "receipt", "src", "receipt.py")


def test_known_receipt_tool_found_in_testlab_tools_layout(tmp_path):
    """The receipt tool is found from a lab root that holds it under testlab/tools/receipt."""
    tool = tmp_path / "testlab" / "tools" / "receipt" / "src" / "receipt.py"
    tool.parent.mkdir(parents=True)
    tool.write_text("")
    start = tmp_path / "work"
    start.mkdir()
    assert compare.find_receipt_tool([str(start)]) == str(tool)


# ---------- the receipt tool has a time limit (survivors x_run_receipt__mutmut_12, _17) ----------

def test_planted_slow_receipt_tool_is_stopped(tmp_path, monkeypatch):
    """Contract: exit 3 when a write fails; a receipt tool that does not finish in its time limit is a failed write."""
    slow = tmp_path / "slow.py"
    slow.write_text("import time\ntime.sleep(4)\n")
    monkeypatch.setattr(compare, "RECEIPT_TOOL", str(slow))
    monkeypatch.setattr(compare, "RECEIPT_LIMIT_S", 1)
    a, b = pair(str(tmp_path))
    out = out_dir(str(tmp_path))
    assert compare.main(["--first", a, "--second", b, "--keys", "k", "--out", out]) == 3
