"""T3 REAL GATE tests of passline_ledger (keeper ruling 21:37Z, message 20261207T213415Z_keeper_155f55).

The real input of a bookkeeping tool is a receipt a real check wrote on real data: released row_count run on the real
big table (SOL 2025-09-11, column minute_t), receipt written by the receipt tool. Each test stamps, then tries with that
real receipt, then counts, in a temp ledger; the real receipt file is only read, never written.
"""
import datetime

import pyarrow.parquet as pq

import passline_ledger as pl

UTC = datetime.timezone.utc
REAL_RECEIPT = ("${HOME_DIR}/dev/AI_Trading_Team/testlab/real_cases/passline_ledger/"
                "receipt_20261207T213352Z_70055_879412cd.parquet")


def read(path):
    with pq.ParquetFile(path) as pf:
        return pf.read()


def real_started():
    """The real receipt's own start time, as the receipt tool wrote it (one row)."""
    row = read(REAL_RECEIPT).to_pylist()[0]
    return row["started_utc"].astimezone(UTC)


def stamp(ledger, out):
    return pl.main(["stamp", "--ledger", str(ledger), "--out", str(out), "--check", "row_count",
                    "--tool", "row_count", "--question", "sol_20250911_minute_t", "--line", "rows match",
                    "--numbers", "0", "--who", "tester"])


def try_(ledger, out, started):
    return pl.main(["try", "--ledger", str(ledger), "--out", str(out), "--check", "row_count",
                    "--tool", "row_count", "--question", "sol_20250911_minute_t",
                    "--started", started.isoformat(), "--receipt", REAL_RECEIPT])


def count(ledger, out):
    return pl.main(["count", "--ledger", str(ledger), "--out", str(out)])


def test_real_receipt_try_after_stamp_is_kept_and_counted(tmp_path, monkeypatch):
    """C1, C3, C6 on the real receipt: a try started after the stamp is kept with the real path and counted once."""
    monkeypatch.chdir(tmp_path)
    ledger = tmp_path / "ledger.parquet"
    for name in ("s", "t", "c"):
        (tmp_path / name).mkdir()
    before = read(REAL_RECEIPT)
    assert stamp(ledger, tmp_path / "s") == 0
    assert try_(ledger, tmp_path / "t", datetime.datetime.now(UTC) + datetime.timedelta(seconds=1)) == 0
    assert count(ledger, tmp_path / "c") == 0
    rows = read(ledger).to_pylist()
    assert [r["kind"] for r in rows] == ["stamp", "try"]
    assert rows[1]["receipt"] == REAL_RECEIPT
    assert read(tmp_path / "c" / "count.parquet").to_pylist() == [
        {"check": "row_count", "question": "sol_20250911_minute_t", "n_tries": 1}]
    assert read(REAL_RECEIPT).equals(before)


def test_real_receipt_started_before_the_stamp_is_refused(tmp_path, monkeypatch):
    """C3, C4: the real receipt's run started before a stamp made now, so its try is refused and not counted."""
    monkeypatch.chdir(tmp_path)
    ledger = tmp_path / "ledger.parquet"
    for name in ("s", "t", "c"):
        (tmp_path / name).mkdir()
    assert stamp(ledger, tmp_path / "s") == 0
    assert try_(ledger, tmp_path / "t", real_started()) == 1
    assert count(ledger, tmp_path / "c") == 0
    assert [r["kind"] for r in read(ledger).to_pylist()] == ["stamp"]
    assert read(tmp_path / "c" / "count.parquet").num_rows == 0
