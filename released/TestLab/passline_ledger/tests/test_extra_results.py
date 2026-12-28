"""T3 extra tests of passline_ledger, second round (testlab/k check, 2026-12-07 19:5xZ survivors).

C5: an accepted try row has at_utc from the clock. C10: the receipt result is PASS for a done stamp, an accepted try
and a count, FAIL for a refused try, and an accepted try names its newest stamp line. Run in this process.
"""
import datetime
import os

import pyarrow.parquet as pq

import passline_ledger as pl

UTC = datetime.timezone.utc
PAIR = ["--check", "chk", "--tool", "toolA", "--question", "q1"]


def new_dir(root, name):
    d = root / name
    d.mkdir()
    return d


def read_rows(path):
    with pq.ParquetFile(path) as pf:
        return pf.read().to_pylist()


def receipt_row(out):
    found = os.listdir(out / "receipts")
    assert len(found) == 1, found
    return read_rows(out / "receipts" / found[0])[0]


def test_extra_receipt_result_and_try_clock(tmp_path, monkeypatch):
    """C5, C10: PASS when done, FAIL when refused; the try row's at_utc lies between the run's start and end."""
    monkeypatch.chdir(tmp_path)
    ledger = str(tmp_path / "ledger.parquet")
    s, r, t, c = (new_dir(tmp_path, n) for n in ("s", "r", "t", "c"))
    stamp = ["stamp", "--ledger", ledger, "--out", str(s), *PAIR, "--line", "all pass", "--numbers", "1", "--who", "w"]
    assert pl.main(stamp) == 0
    refused = ["try", "--ledger", ledger, "--out", str(r), *PAIR, "--started", "2020-01-01T00:00:00+00:00",
               "--receipt", "x.parquet"]
    assert pl.main(refused) == 1
    later = (datetime.datetime.now(UTC) + datetime.timedelta(hours=1)).isoformat()
    before = datetime.datetime.now(UTC)
    accepted = ["try", "--ledger", ledger, "--out", str(t), *PAIR, "--started", later, "--receipt", "x.parquet"]
    assert pl.main(accepted) == 0
    after = datetime.datetime.now(UTC)
    assert pl.main(["count", "--ledger", ledger, "--out", str(c)]) == 0
    assert [receipt_row(o)["result"] for o in (s, r, t, c)] == ["PASS", "FAIL", "PASS", "PASS"]
    assert receipt_row(t)["pass_line"] == "all pass"
    row = read_rows(t / "row.parquet")[0]
    assert row["at_utc"] is not None and before <= row["at_utc"] <= after
    assert read_rows(tmp_path / "ledger.parquet")[-1]["at_utc"] == row["at_utc"]
