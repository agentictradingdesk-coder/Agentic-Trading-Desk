"""T3 round 2 extra tests for data_layouts (Tester 4, 12 Dec 2026): each one catches a planted fault that survived the
first T3 run (.keeper/t3_outside.json, 17 survivors). Every expected value is worked out by hand.

Covers: the calendar step over month, year and leap days; a guard child that prints a line and then exits non-zero; a
coin list written with no space after its colon; an empty text cell written as a missing cell; a text value in the run
receipt; the receipt's exact column names and an empty reader_path when SETTINGS names no reader; the note of an
--extra-root gap row; the layout verb on a store in DATA_STORES.tsv that has no rows, and on an unknown store; build
without --out.
"""
import json
import sys
from pathlib import Path

import pyarrow.parquet as pq
import pytest

HOME = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOME / "src"))

import data_layouts as D  # noqa: E402
import dl_compute as C  # noqa: E402
import dl_read as R  # noqa: E402
import dl_write as W  # noqa: E402

HEADER = ["store", "part", "kind", "what", "readings", "days", "first", "last", "coins", "market_row_days", "tables",
          "of_part", "root", "reader"]


def write_index(idx, stores, settings):
    """stores: (name, root, reader text) rows of DATA_STORES.tsv; settings: the SETTINGS.json dict."""
    idx.mkdir(parents=True, exist_ok=True)
    with open(idx / "DATA_STORES.tsv", "w") as f:
        f.write("\t".join(HEADER) + "\n")
        for name, root, reader in stores:
            row = dict.fromkeys(HEADER, "")
            row.update(store=name, part="BASE", kind="CLOCK", what="planted", root=str(root), reader=reader)
            f.write("\t".join(row[k] for k in HEADER) + "\n")
    with open(idx / "SETTINGS.json", "w") as f:
        json.dump(settings, f)


def plant_days(root, days):
    for d in days:
        (root / f"day={d}" / "BASE").mkdir(parents=True)


NO_READER = {"first_open_day_reader": 20260103, "last_open_day": 20260110}


# ---------------------------------------------------------------- dl_compute.next_day (mutants 29, 40)
@pytest.mark.parametrize(("day", "want"), [
    (20250228, 20250301),  # not a leap year: February has 28 days
    (20240228, 20240229),  # leap year
    (20240229, 20240301),
    (20240129, 20240130),  # January of a leap year still has 31 days
    (20240430, 20240501),
    (20241231, 20250101),  # year end
    (20251231, 20260101),
])
def test_extra_sv_next_day_calendar(day, want):
    got = C.next_day(day)
    assert got == want
    assert isinstance(got, int)


# ---------------------------------------------------------------- dl_read._child (mutant 22)
def test_extra_sv_guard_prints_then_exits_nonzero(tmp_path):
    body = ("import atexit\nimport os\nimport sys\n\nFIRST, LAST = 20260103, 20260110\n\n\n"
            "def _bye():\n    sys.stdout.flush()\n    os._exit(1)\n\n\natexit.register(_bye)\n")
    rd = tmp_path / "onefmt_open.py"
    rd.write_text(body)
    with pytest.raises(R.GuardFailed, match="failed"):
        R.guard_bounds(str(rd))


# ---------------------------------------------------------------- dl_read.read_coins (mutant 43)
def test_extra_sv_coins_without_space_after_colon(tmp_path):
    p = tmp_path / "tight.json"
    p.write_text('{"coins":["BTC","ETH"],"readings":{}}')
    assert R.read_coins(str(p), False) == (["BTC", "ETH"], None)


# ---------------------------------------------------------------- dl_write (mutants _cell 4, write_receipt 38)
def test_extra_sv_empty_text_cell_is_missing(tmp_path):
    p = tmp_path / "t.parquet"
    W.write_table(str(p), ["store", "days", "note"], [{"store": "s1", "days": "", "note": ""}])
    rows = pq.ParquetFile(p).read().to_pylist()
    assert rows == [{"store": "s1", "days": None, "note": None}]


def test_extra_sv_receipt_text_value_kept(tmp_path):
    p = tmp_path / "r.parquet"
    W.write_receipt(str(p), {"index_dir": "/some/where", "exit": 0})
    assert pq.ParquetFile(p).read().to_pylist() == [{"exit": 0, "index_dir": "/some/where"}]


# ---------------------------------------------------------------- build: receipt names, no reader (18, 23, 24, 264, 275)
def test_extra_sv_receipt_names_without_reader(tmp_path):
    root = tmp_path / "s"
    plant_days(root, [20260101, 20260102])
    idx = tmp_path / "idx"
    write_index(idx, [("s1", root, "onefmt_open (guarded): OPEN")], NO_READER)
    assert D.main(["build", "--index-dir", str(idx), "--out", str(tmp_path / "out")]) == 0
    rec = pq.ParquetFile(tmp_path / "out" / "receipts" / "run.parquet").read().to_pylist()
    assert len(rec) == 1
    r = rec[0]
    assert sorted(r) == ["day_folders", "days_in_layouts", "exit", "guard_first", "guard_last", "index_dir",
                         "proof_days", "reader_path", "seconds", "stores", "utc"]
    assert r["reader_path"] == ""
    assert r["index_dir"] == str(idx)
    assert r["proof_days"] == "[]"
    assert r["guard_first"] is None and r["guard_last"] is None
    assert len(r["utc"]) == 20 and r["utc"].endswith("Z")


# ---------------------------------------------------------------- build: the extra root's gap note (mutant 95)
def test_extra_sv_extra_root_gap_note(tmp_path):
    root = tmp_path / "s"
    plant_days(root, [20260101])
    other = tmp_path / "other"
    plant_days(other, [20260105, 20260106])
    idx = tmp_path / "idx"
    write_index(idx, [("s1", root, "x_reader.read")], NO_READER)
    argv = ["build", "--index-dir", str(idx), "--out", str(tmp_path / "out"), "--extra-root", f"nar={other}"]
    assert D.main(argv) == 0
    gaps = pq.ParquetFile(tmp_path / "out" / "DATA_GAPS.parquet").read().to_pylist()
    nar = [g for g in gaps if g["store"] == "nar"]
    assert len(nar) == 1
    assert nar[0]["note"] == "root not in DATA_STORES.tsv"
    assert nar[0]["days"] == 2


# ---------------------------------------------------------------- layout verb: known store without rows (7, 30)
def test_extra_sv_layout_known_store_without_rows(tmp_path, capsys):
    good = tmp_path / "good"
    plant_days(good, [20260101])
    idx = tmp_path / "idx"
    write_index(idx, [("s1", good, "x_reader.read"), ("s2", tmp_path / "missing", "x_reader.read")], NO_READER)
    out = tmp_path / "out"
    assert D.main(["build", "--index-dir", str(idx), "--out", str(out)]) == 0
    capsys.readouterr()
    lay = ["--index-dir", str(idx), "--out", str(out)]
    assert D.main(["layout", "s2", *lay]) == 0
    cap = capsys.readouterr()
    assert cap.out.splitlines() == ["\t".join(W.LAYOUTS)]
    assert cap.err == ""
    assert D.layout_rows("s2", out_dir=str(out), index_dir=str(idx)) == []
    assert D.main(["layout", "zz", *lay]) == 2
    cap = capsys.readouterr()
    assert cap.out == "" and "REFUSED" in cap.err and "'zz'" in cap.err


# ---------------------------------------------------------------- parse: --out is required (mutant 33)
def test_extra_sv_build_without_out_refused(tmp_path, capsys):
    idx = tmp_path / "idx"
    write_index(idx, [("s1", tmp_path / "s", "x_reader.read")], NO_READER)
    with pytest.raises(SystemExit) as exc:
        D.main(["build", "--index-dir", str(idx)])
    assert exc.value.code == 2
    cap = capsys.readouterr()
    assert cap.out == "" and "REFUSED" in cap.err and "--out" in cap.err
