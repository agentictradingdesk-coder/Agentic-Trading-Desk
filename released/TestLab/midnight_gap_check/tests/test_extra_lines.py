"""T3 extra tests of midnight_gap_check: the refusals and the not-checked paths no T2 test runs.

Reuses the T2 helpers (Lab, gap_day_lab, run, rows_of) from test_midnight_gap_check. Each test states what the
tool must do on that path (ASK.md: refuse with exit 2 and write nothing; a tar that cannot be read gives
NOT_CHECKED rows for trades and book_ticker while the depth rows stay).
"""
import pathlib
import runpy
import sys
import tarfile
import tempfile
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

import midnight_gap_check as M
import test_midnight_gap_check as T


def late_not_checked(lab: "T.Lab", groups: tuple, words: str) -> None:
    """The output holds one NOT_CHECKED ALL row per late group named, with words in its source; depth rows stay."""
    rows = T.rows_of(lab.outfile())
    k = T.by_key(rows)
    for grp in groups:
        r = k[(grp, "ALL")]
        assert r["status"] == "NOT_CHECKED", r
        assert r["from_us"] is None and r["to_us"] is None and r["seconds"] is None, r
        assert r["rows_missing"] is None, r
        assert words in r["source"], r["source"]
        assert [c for g, c in k if g == grp] == ["ALL"], "a not-checked group has only its ALL row"
    for grp in ("book_snapshot_25", "quotes"):
        assert k[(grp, "ADAUSDT")]["status"] == "NEW"
        assert k[(grp, "APTUSDT")]["status"] == "NEW"


def test_refuse_bad_day_text(tmp_path):
    """A --day that is not YYYYMMDD is refused (exit 2), named in the message, and nothing is written."""
    lab = T.gap_day_lab(tmp_path)
    rc, out, err = T.run(lab.argv(**{"--day": "2026-11-26"}))
    assert rc == 2
    assert "not a day YYYYMMDD" in err and "2026-11-26" in err
    assert not lab.out.exists()
    assert out == ""


def test_refuse_one_gap_file_missing(tmp_path):
    """One of the four gap files missing: refused, the missing file named, nothing written."""
    lab = T.gap_day_lab(tmp_path)
    gone = lab.feed / "7" / "book2" / f"feedbook_{lab.day}_gaps.tsv"
    gone.unlink()
    rc, _, err = T.run(lab.argv())
    assert rc == 2
    assert "gap file missing" in err and str(gone) in err
    assert not lab.out.exists()


def test_refuse_known_list_missing(tmp_path):
    """The known-gaps list not found: refused, its path named, nothing written."""
    lab = T.gap_day_lab(tmp_path)
    lab.known.unlink()
    rc, _, err = T.run(lab.argv())
    assert rc == 2
    assert "known-gaps list not found" in err and str(lab.known) in err
    assert not lab.out.exists()


def test_refuse_known_list_not_parquet(tmp_path):
    """A known-gaps list that is not a parquet file: refused (exit 2), its path named, nothing written."""
    lab = T.gap_day_lab(tmp_path)
    lab.known.write_bytes(b"day\tfeed_group\tsaid\n20261126\tALL\tx\n")
    rc, _, err = T.run(lab.argv())
    assert rc == 2
    assert "lacks day, feed_group, said" in err and str(lab.known) in err
    assert not lab.out.exists()


def test_refuse_known_list_without_feed_group(tmp_path):
    """A known-gaps list with no feed_group column (ASK.md Meanings: columns day, feed_group, said): refused with
    exit 2 and nothing written; the tool's exits are 0 and 2 only, never a crash."""
    lab = T.gap_day_lab(tmp_path)
    pq.write_table(pa.table({"day": pa.array([lab.day], pa.string()),
                             "said": pa.array([T.SEED_SAID], pa.string())}), lab.known)
    try:
        rc, _, err = T.run(lab.argv())
    except KeyError as exc:
        raise AssertionError(f"the tool crashed instead of refusing: KeyError {exc}") from exc
    assert rc == 2
    assert str(lab.known) in err
    assert not lab.out.exists()


def test_tar_cannot_be_reached(tmp_path, monkeypatch):
    """A tar path whose look-up fails (a drive error): both late groups NOT_CHECKED, 'cannot be reached'."""
    lab = T.gap_day_lab(tmp_path)
    real_is_file = pathlib.Path.is_file

    def broken(self, *a, **kw):
        if self.name.startswith("feed_v2_sealed_day="):
            raise OSError(5, "Input/output error")
        return real_is_file(self, *a, **kw)

    monkeypatch.setattr(pathlib.Path, "is_file", broken)
    rc, _, err = T.run(lab.argv())
    monkeypatch.setattr(pathlib.Path, "is_file", real_is_file)
    assert rc == 0, err
    late_not_checked(lab, ("trades", "book_ticker"), "cannot be reached")


def test_tar_not_a_tar(tmp_path):
    """A D-1 tar that is not a tar: both late groups NOT_CHECKED, 'could not be read', and no scratch left."""
    lab = T.gap_day_lab(tmp_path, with_tar=False)
    tpath = lab.tars / f"feed_v2_sealed_day={T.prev_day(lab.day)}.tar"
    tpath.write_bytes(b"this is not a tar file at all" * 40)
    before = set(Path(tempfile.gettempdir()).glob("midnight_h23_*"))
    rc, _, err = T.run(lab.argv())
    assert rc == 0, err
    late_not_checked(lab, ("trades", "book_ticker"), "could not be read")
    assert set(Path(tempfile.gettempdir()).glob("midnight_h23_*")) <= before, "scratch folder left behind"


def test_tar_without_trade_hour23(tmp_path):
    """A tar holding only the bookTicker hour 23: trades NOT_CHECKED naming the missing stream, book_ticker counted."""
    lab = T.gap_day_lab(tmp_path, with_tar=False)
    prev = T.prev_day(lab.day)
    zn = T.d0_us(lab.day) * 1000
    local = tmp_path / "bt.parquet"
    pq.write_table(pa.table({"symbol": pa.array(["BTCUSDT", "BTCUSDT"], pa.string()),
                             "recv_wall_ns": pa.array([zn + 9_000_000, zn - 1], pa.int64())}), local)
    with tarfile.open(lab.tars / f"feed_v2_sealed_day={prev}.tar", "w") as tf:
        tf.add(local, arcname=f"sealed/day={prev}/bookTicker/hour=23.parquet")
    rc, _, err = T.run(lab.argv())
    assert rc == 0, err
    late_not_checked(lab, ("trades",), f"no trade hour 23 of {prev}")
    b = T.by_key(T.rows_of(lab.outfile()))[("book_ticker", "BTCUSDT")]
    assert b["rows_missing"] == 1 and b["to_us"] == T.d0_us(lab.day) + 9_000


def test_member_that_cannot_be_extracted(tmp_path, monkeypatch):
    """A member the tar cannot hand out is skipped: with none left, both late groups NOT_CHECKED."""
    lab = T.gap_day_lab(tmp_path)
    monkeypatch.setattr(tarfile.TarFile, "extractfile", lambda self, m: None)
    rc, _, err = T.run(lab.argv())
    assert rc == 0, err
    late_not_checked(lab, ("trades", "book_ticker"), "hour 23 of")


def test_run_as_script(tmp_path, monkeypatch, capsys):
    """Run as a script (python midnight_gap_check.py ...): exit 0 and the parquet written."""
    lab = T.gap_day_lab(tmp_path)
    monkeypatch.setattr(sys, "argv", ["midnight_gap_check.py", *lab.argv()])
    try:
        runpy.run_path(M.__file__, run_name="__main__")
        code = 0
    except SystemExit as ex:
        code = ex.code
    assert code == 0, capsys.readouterr().err
    assert lab.outfile().is_file()
    assert "NEW=" in capsys.readouterr().out
