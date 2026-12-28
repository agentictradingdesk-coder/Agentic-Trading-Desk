"""T3 extra tests for blind_sheet (tester5, 7 Dec 2026): the REAL GATE case and the lines no T2 test ran.

real_sample: testlab/real_cases/passline_ledger/receipt_20261207T213352Z_70055_879412cd.parquet, a receipt
written by the lab's receipt tool on a real run (released row_count on the big table, SOL 2025-09-11).
"""

import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

import blind_sheet

HOME = Path(__file__).resolve().parent.parent
LAB = next(p for p in HOME.parents if (p / "testlab" / "keeper" / "keeper.py").exists())
REAL = (LAB / "testlab" / "real_cases" / "passline_ledger"
        / "receipt_20261207T213352Z_70055_879412cd.parquet")


def small(tmp_path):
    out = pa.table({"id": pa.array([1, 2, 3, 4], pa.int64()), "ans": ["a", "a", "b", "b"]})
    raw = pa.table({"id": pa.array([1, 2, 3, 4], pa.int64()), "t": pa.array([10, 20, 30, 40], pa.int64()),
                    "x": [1.0, 2.0, 3.0, 4.0]})
    pq.write_table(out, tmp_path / "out.parquet")
    pq.write_table(raw, tmp_path / "raw.parquet")
    (tmp_path / "d").mkdir()


def draw(tmp_path, strata="ans=1", n=2, around="1", out=None, raw=None):
    return blind_sheet.main(["draw", "--output", str(tmp_path / "out.parquet"),
                             "--raw", str(raw or tmp_path / "raw.parquet"), "--case-key", "id",
                             "--order", "t", "--answer", "ans", "--around", around, "--n", str(n),
                             "--strata", strata, "--seed", "3", "--out", str(out or tmp_path / "d")])


def test_real_receipt_store_drawn_and_scored(tmp_path):
    """The real receipt as stored is the output and the raw table: drawn blind, then scored against its key."""
    assert REAL.exists(), REAL
    real = pq.ParquetFile(REAL).read()
    n = len(set(str(v) for v in real.column("result").to_pylist()))
    (tmp_path / "d").mkdir()
    code = blind_sheet.main(["draw", "--output", str(REAL), "--raw", str(REAL), "--case-key", "input_fp",
                             "--order", "started_utc", "--answer", "result", "--hide", "n_pass,n_fail",
                             "--around", "1", "--n", str(n), "--strata", "result=1", "--seed", "7",
                             "--out", str(tmp_path / "d")])
    assert code == 0
    sheet = pq.ParquetFile(tmp_path / "d" / "sheet.parquet").read()
    assert not {"result", "n_pass", "n_fail"} & set(sheet.column_names)
    kept = [c for c in real.column_names if c not in ("result", "n_pass", "n_fail")]
    assert sheet.column_names == ["case", "line", *kept]
    for c in kept:  # real columns, real types and clock, never cast
        assert sheet.schema.field(c).type == real.schema.field(c).type, c
    key = pq.ParquetFile(tmp_path / "d" / "key.parquet").read().to_pylist()
    assert sorted(k["answer"] for k in key) == sorted(set(str(v) for v in real.column("result").to_pylist()))
    pq.write_table(pa.table({"case": pa.array([k["case"] for k in key], pa.int64()),
                             "answer": [k["answer"] for k in key]}), tmp_path / "filled.parquet")
    (tmp_path / "s").mkdir()
    code = blind_sheet.main(["score", "--sheet", str(tmp_path / "filled.parquet"),
                             "--key", str(tmp_path / "d" / "key.parquet"),
                             "--key-fp", str(tmp_path / "d" / "key_fp.parquet"),
                             "--pass-line", "1", "--out", str(tmp_path / "s")])
    assert code == 0
    scores = pq.ParquetFile(tmp_path / "s" / "scores.parquet").read().to_pylist()
    assert scores[-1]["stratum"] == "ALL" and scores[-1]["agreement"] == 1.0
    rc = [p for p in (tmp_path / "s").glob("receipt_*.parquet") if p.name != "receipt_draft.parquet"]
    assert len(rc) == 1
    assert pq.ParquetFile(rc[0]).read().to_pylist()[0]["result"] == "PASS"


@pytest.mark.parametrize("strata", ["ans=x", "=1", "ans=-1"])
def test_extra_bad_strata_refused(tmp_path, capsys, strata):
    small(tmp_path)
    assert draw(tmp_path, strata=strata) == 2
    assert "REFUSED" in capsys.readouterr().err
    assert not list((tmp_path / "d").iterdir())


def test_extra_unreadable_table_refused(tmp_path, capsys):
    small(tmp_path)
    (tmp_path / "bad.parquet").write_bytes(b"not parquet")
    assert draw(tmp_path, raw=tmp_path / "bad.parquet") == 2
    assert "cannot read" in capsys.readouterr().err
    assert not list((tmp_path / "d").iterdir())


def test_extra_stratum_with_too_few_rows_left_refused(tmp_path, capsys):
    small(tmp_path)
    # row 4 is the only ans=b row and the only g=q row: ans=1 takes it, so g=q has no row left
    out = pa.table({"id": pa.array([1, 2, 3, 4], pa.int64()), "ans": ["a", "a", "a", "b"],
                    "g": ["p", "p", "p", "q"]})
    pq.write_table(out, tmp_path / "out.parquet")
    assert draw(tmp_path, strata="ans=1,g=1", n=4) == 2
    assert "rows left" in capsys.readouterr().err
    assert not list((tmp_path / "d").iterdir())


def test_extra_case_not_in_raw_refused(tmp_path, capsys):
    small(tmp_path)
    raw = pa.table({"id": pa.array([1, 2], pa.int64()), "t": pa.array([10, 20], pa.int64())})
    pq.write_table(raw, tmp_path / "raw.parquet")
    assert draw(tmp_path, strata="ans=0", n=4) == 2
    assert "not in the raw table" in capsys.readouterr().err
    assert not list((tmp_path / "d").iterdir())


def test_extra_out_not_a_folder_refused(tmp_path, capsys):
    small(tmp_path)
    assert draw(tmp_path, out=tmp_path / "nowhere") == 2
    assert "not a folder" in capsys.readouterr().err


def test_extra_negative_around_refused(tmp_path, capsys):
    small(tmp_path)
    assert draw(tmp_path, around="-1") == 2
    assert "--around" in capsys.readouterr().err
    assert not list((tmp_path / "d").iterdir())


def test_extra_receipt_tool_not_found(monkeypatch):
    monkeypatch.setattr(blind_sheet.os.path, "isfile", lambda p: False)
    with pytest.raises(blind_sheet.ToolFailed, match="not found"):
        blind_sheet.find_lab_tool("receipt")


def test_extra_receipt_tool_failure_is_exit_3(tmp_path, monkeypatch):
    bad = tmp_path / "bad_receipt.py"
    bad.write_text("import sys\nsys.stderr.write('planted failure')\nsys.exit(1)\n")
    monkeypatch.setattr(blind_sheet, "find_lab_tool", lambda name: str(bad))
    row = {"tool": "blind_sheet", "tool_fp": "0" * 16, "check": "blind_sheet score", "input_fp": "0" * 16,
           "pass_line": "x", "pass_line_utc": None, "started_utc": None, "result": "FAIL",
           "n_cases": 0, "n_pass": 0, "n_fail": 0, "run_s": 0.0}
    with pytest.raises(blind_sheet.ToolFailed, match="planted failure"):
        blind_sheet.write_receipt(row, str(tmp_path))
    assert sys.executable
