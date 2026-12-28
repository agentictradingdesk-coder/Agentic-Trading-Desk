"""T2 tests of midnight_gap_check, written from SCOPE.md, ASK.md (design, rulings 1-6) and answers.toml only.

The tool is called in-process: midnight_gap_check.main(argv) -> exit code (0 / 2). Planted inputs copy the real schemas:
gap files as ${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday/20274032/book0/feedbook_20261126_gaps.tsv (tab text,
header symbol kind from_us to_us from_utc to_utc seconds msgs_dropped hours; from_us/to_us int64 microseconds), LOG.txt
lines as build_day_v1/20261206/LOG.txt ("<iso>Z BUILD DAY V1 D: feedday J<n> OK (Q_DL)"), tar members
sealed/day=D-1/{trade,bookTicker}/hour=23.parquet with symbol (string) and recv_wall_ns (int64 ns), known list parquet
day, feed_group, said (strings).
"""
import calendar
import contextlib
import csv
import datetime as dt
import hashlib
import io
import os
import shutil
import tarfile
import tempfile
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import given, settings, HealthCheck
from hypothesis import strategies as st

import midnight_gap_check as M

# Real stores (answers.toml command and real_days; ASK.md "Data it reads").
NOTES = Path("${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes")
FEEDDAY = Path("${DATA_DRIVE}/judge_scratch/work_LAYERS/feedday")
TARS = Path("/Volumes/SEAGATE8/volat_archive/feed_v2")
OLD_OUT = NOTES / "holes_midnight_v1" / "out"
LAB_DAYS = "${HOME_DIR}/volat_store/lab_days"

COLS = ["day", "feed_group", "coin", "from_us", "to_us", "from_utc", "to_utc", "seconds", "rows_missing", "status",
        "source"]
TYPES = {"day": pa.string(), "feed_group": pa.string(), "coin": pa.string(), "from_us": pa.int64(),
         "to_us": pa.int64(), "from_utc": pa.string(), "to_utc": pa.string(), "seconds": pa.float64(),
         "rows_missing": pa.int64(), "status": pa.string(), "source": pa.string()}
HEADER = ["symbol", "kind", "from_us", "to_us", "from_utc", "to_utc", "seconds", "msgs_dropped", "hours"]
# decisions: the known-gaps list seed (ASK.md "Meanings decided": 17, 19-23, 25, 26 Nov, feed_group ALL)
SEED_DAYS = ["20261117", "20261119", "20261120", "20261121", "20261122", "20261123", "20261125", "20261126"]
SEED_SAID = "decision: keep, no rebuild"


def d0_us(day: str) -> int:
    """D 00:00:00Z in microseconds (calendar.timegm of D, as the contract says)."""
    return calendar.timegm(time.strptime(day, "%Y%m%d")) * 1_000_000


def prev_day(day: str) -> str:
    """D-1 as YYYYMMDD."""
    return (dt.datetime.strptime(day, "%Y%m%d") - dt.timedelta(days=1)).strftime("%Y%m%d")


def hms(us: int) -> str:
    """Clock text of a microsecond instant, as the real gap files write it (HH:MM:SS.mmm)."""
    t = dt.datetime.fromtimestamp(us / 1e6, dt.timezone.utc)
    return t.strftime("%H:%M:%S.") + f"{t.microsecond // 1000:03d}"


def gap_row(sym: str, kind: str, f_us: int, t_us: int) -> list:
    """One gap file row in the real column order and text form."""
    return [sym, kind, str(f_us), str(t_us), hms(f_us), hms(t_us), f"{(t_us - f_us) / 1e6:.3f}", "17",
            f"{dt.datetime.fromtimestamp(f_us / 1e6, dt.timezone.utc).hour:02d}"]


def write_gaps(path: Path, rows: list) -> None:
    """Write a tab gap file with the real header."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(HEADER)
        w.writerows(rows)


def write_known(path: Path, rows: list) -> Path:
    """Known-gaps parquet: day, feed_group, said (strings)."""
    tbl = pa.table({"day": pa.array([r[0] for r in rows], pa.string()),
                    "feed_group": pa.array([r[1] for r in rows], pa.string()),
                    "said": pa.array([SEED_SAID] * len(rows), pa.string())})
    pq.write_table(tbl, path)
    return path


def write_tar(tar_root: Path, day: str, trade: list, book: list) -> Path:
    """D-1 day tar with sealed/day=D-1/{trade,bookTicker}/hour=23.parquet (symbol, recv_wall_ns) and a 22h member."""
    p = prev_day(day)
    stage = Path(tempfile.mkdtemp(dir=tar_root.parent))
    members = {f"sealed/day={p}/trade/hour=23.parquet": trade, f"sealed/day={p}/bookTicker/hour=23.parquet": book,
               f"sealed/day={p}/trade/hour=22.parquet": [("BTCUSDT", d0_us(day) * 1000 + 5_000_000)]}
    tar_root.mkdir(parents=True, exist_ok=True)
    tpath = tar_root / f"feed_v2_sealed_day={p}.tar"
    with tarfile.open(tpath, "w") as tf:
        for name, rows in members.items():
            local = stage / name.replace("/", "_")
            pq.write_table(pa.table({"symbol": pa.array([r[0] for r in rows], pa.string()),
                                     "recv_wall_ns": pa.array([r[1] for r in rows], pa.int64()),
                                     "price": pa.array([1.5] * len(rows), pa.float64())}), local)
            tf.add(local, arcname=name)
    shutil.rmtree(stage)
    return tpath


class Lab:
    """A made-up lab tree: notes (LOG.txt, BUILT marker), feed-day job folders, tar folder, known list, out."""

    def __init__(self, root: Path, day: str = "20261126"):
        self.root, self.day = root, day
        self.notes, self.feed, self.tars = root / "notes", root / "feedday", root / "tars"
        self.out = root / "out"
        for p in (self.notes / "built", self.notes / "build_day_v1" / day, self.feed, self.tars):
            p.mkdir(parents=True, exist_ok=True)
        self.known = write_known(root / "known.parquet", [])

    def built(self) -> "Lab":
        (self.notes / "built" / f"BUILT_{self.day}.ok").write_text(f"# BUILT {self.day}\n")
        return self

    def log(self, lines: list) -> "Lab":
        txt = "".join(f"2026-12-07T00:24:39Z BUILD DAY V1 {self.day}: {ln}\n" for ln in lines)
        (self.notes / "build_day_v1" / self.day / "LOG.txt").write_text(txt)
        return self

    def job(self, n: int, books: dict) -> "Lab":
        """books: {0: rows, ...}; every one of book0..book3 is written (empty ones with the header only)."""
        for b in range(4):
            write_gaps(self.feed / str(n) / f"book{b}" / f"feedbook_{self.day}_gaps.tsv", books.get(b, []))
        return self

    def argv(self, **over) -> list:
        a = {"--day": self.day, "--notes-root": str(self.notes), "--feedday-root": str(self.feed),
             "--tar-root": str(self.tars), "--known": str(self.known), "--out": str(self.out)}
        a.update(over)
        return [x for kv in a.items() for x in kv]

    def outfile(self) -> Path:
        return self.out / f"MIDNIGHT_{self.day}.parquet"


def run(argv: list) -> tuple:
    """Call the tool in-process; return (exit code, stdout, stderr)."""
    o, e = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
        try:
            rc = M.main(argv)
        except SystemExit as ex:
            rc = ex.code
    if isinstance(rc, str):
        e.write(rc)
        rc = 1
    return (rc or 0), o.getvalue(), e.getvalue()


def rows_of(path: Path) -> list:
    """The output rows as dicts."""
    return pq.ParquetFile(path).read(columns=COLS).to_pylist()


def by_key(rows: list) -> dict:
    return {(r["feed_group"], r["coin"]): r for r in rows}


def gap_day_lab(root: Path, with_tar: bool = True) -> Lab:
    """26 Nov made-up gap day: ADAUSDT and APTUSDT start rows, BTCUSDT only a break; late receipts in the tar."""
    lab = Lab(root).built().log(["feedday J7 FILED in Q_DL", "feedday J7 OK (Q_DL)"])
    z = d0_us(lab.day)
    lab.job(7, {0: [gap_row("ADAUSDT", "start", z, z + 668_899_000), gap_row("ADAUSDT", "break", z + 3_600_000_000,
                                                                             z + 3_602_596_000)],
                2: [gap_row("APTUSDT", "start", z, z + 831_363_000)],
                3: [gap_row("BTCUSDT", "break", z + 7_200_000_000, z + 7_201_000_000)]})
    if with_tar:
        zn = z * 1000
        write_tar(lab.tars, lab.day,
                  trade=[("ADAUSDT", zn - 1), ("ADAUSDT", zn), ("ADAUSDT", zn + 40_000_000), ("ADAUSDT", zn + 80_000_000),
                         ("ETHUSDT", zn - 5_000_000)],
                  book=[("BTCUSDT", zn + 121_000_000), ("BTCUSDT", zn - 2_000), ("SOLUSDT", zn + 7_000)])
    return lab


# ---------------------------------------------------------------- known answers

def test_known_no_gap_day_one_row(tmp_path):
    """A built day whose four gap files hold no start row: exactly one row ALL/ALL, 0 s, NO_GAP (ASK step 4)."""
    lab = Lab(tmp_path).built().log(["feedday J5 OK (Q_DL)"])
    z = d0_us(lab.day)
    lab.job(5, {0: [gap_row("BTCUSDT", "break", z + 3_000_000_000, z + 3_002_000_000)]})
    rc, _, err = run(lab.argv())
    assert rc == 0, err
    rows = rows_of(lab.outfile())
    assert len(rows) == 1
    r = rows[0]
    assert (r["day"], r["feed_group"], r["coin"], r["seconds"], r["status"]) == (lab.day, "ALL", "ALL", 0.0, "NO_GAP")
    assert r["from_us"] is None and r["to_us"] is None


def test_known_gap_day_depth_rows_as_written(tmp_path):
    """Each coin with a start row gives a book_snapshot_25 and a quotes row equal to the start row as written."""
    lab = gap_day_lab(tmp_path)
    rc, _, err = run(lab.argv())
    assert rc == 0, err
    k = by_key(rows_of(lab.outfile()))
    z = d0_us(lab.day)
    for grp in ("book_snapshot_25", "quotes"):
        assert (k[(grp, "ADAUSDT")]["from_us"], k[(grp, "ADAUSDT")]["to_us"]) == (z, z + 668_899_000)
        assert k[(grp, "ADAUSDT")]["seconds"] == pytest.approx(668.899, abs=1e-9)
        assert k[(grp, "APTUSDT")]["seconds"] == pytest.approx(831.363, abs=1e-9)
        assert k[(grp, "ADAUSDT")]["rows_missing"] is None
        assert (grp, "BTCUSDT") not in k, "a coin with only a break row gets no depth row"
    depth = [r for r in k.values() if r["feed_group"] in ("book_snapshot_25", "quotes")]
    assert len(depth) == 4, "break rows are never midnight gaps"


def test_known_gap_day_late_rows(tmp_path):
    """Trades and book_ticker rows count D-1 hour-23 rows received at or after D 00:00; window D 00:00 to last one."""
    lab = gap_day_lab(tmp_path)
    rc, _, err = run(lab.argv())
    assert rc == 0, err
    k = by_key(rows_of(lab.outfile()))
    z = d0_us(lab.day)
    t = k[("trades", "ADAUSDT")]
    assert t["rows_missing"] == 3
    assert (t["from_us"], t["to_us"]) == (z, z + 80_000)
    assert t["seconds"] == pytest.approx(0.080, abs=1e-9)
    b = k[("book_ticker", "BTCUSDT")]
    assert b["rows_missing"] == 1 and b["to_us"] == z + 121_000
    assert b["seconds"] == pytest.approx(0.121, abs=1e-9)
    assert k[("book_ticker", "SOLUSDT")]["rows_missing"] == 1
    assert ("trades", "ETHUSDT") not in k, "a coin with no late receipt has no trades row"
    assert {g for g, _ in k} == {"book_snapshot_25", "quotes", "trades", "book_ticker"}


def test_known_status_all_and_group(tmp_path):
    """KNOWN when (day, feed_group) or (day, ALL) is on the list, else NEW."""
    lab = gap_day_lab(tmp_path)
    write_known(lab.known, [(lab.day, "trades"), ("20261125", "ALL")])
    rc, _, err = run(lab.argv())
    assert rc == 0, err
    for r in rows_of(lab.outfile()):
        assert r["status"] == ("KNOWN" if r["feed_group"] == "trades" else "NEW"), r
    write_known(lab.known, [(lab.day, "ALL")])
    lab.outfile().unlink()
    assert run(lab.argv())[0] == 0
    assert {r["status"] for r in rows_of(lab.outfile())} == {"KNOWN"}


def test_known_no_gap_stays_no_gap_when_listed(tmp_path):
    """NO_GAP keeps its status even when the day is on the known list."""
    lab = Lab(tmp_path).built().log(["feedday J5 OK (Q_DL)"]).job(5, {})
    write_known(lab.known, [(lab.day, "ALL")])
    assert run(lab.argv())[0] == 0
    assert [r["status"] for r in rows_of(lab.outfile())] == ["NO_GAP"]


def test_known_job_from_folder_when_log_has_no_line(tmp_path):
    """No feedday OK line (the 27 Nov restart): the job folder whose book0 holds feedbook_D_gaps.tsv is used."""
    lab = Lab(tmp_path, "20261127").built().log(["dlinv J1 OK (Q_DL2)", "feedday J9 FILED in Q_DL"])
    z = d0_us(lab.day)
    lab.job(9, {1: [gap_row("BTCUSDT", "start", z, z + 630_195_000)]})
    write_gaps(lab.feed / "8" / "book0" / "feedbook_20261126_gaps.tsv", [gap_row("XRPUSDT", "start", z, z + 1000)])
    rc, _, err = run(lab.argv())
    assert rc == 0, err
    k = by_key(rows_of(lab.outfile()))
    assert k[("book_snapshot_25", "BTCUSDT")]["seconds"] == pytest.approx(630.195, abs=1e-9)
    assert k[("quotes", "BTCUSDT")]["status"] == "NEW"
    assert not any(c == "XRPUSDT" for _, c in k)


def test_known_output_schema_and_one_file(tmp_path):
    """One parquet OUT/MIDNIGHT_D.parquet with the stated columns and types, nothing else in OUT."""
    lab = gap_day_lab(tmp_path)
    assert run(lab.argv())[0] == 0
    assert sorted(p.name for p in lab.out.iterdir()) == [f"MIDNIGHT_{lab.day}.parquet"]
    schema = pq.ParquetFile(lab.outfile()).schema_arrow
    for name, typ in TYPES.items():
        assert schema.field(name).type == typ, name
    for r in rows_of(lab.outfile()):
        assert r["day"] == lab.day and r["source"]
        if r["from_us"] is not None:
            got = dt.datetime.fromisoformat(r["from_utc"].replace("Z", "+00:00"))
            assert abs(got.timestamp() * 1e6 - r["from_us"]) < 1000


def test_known_rerun_same_content_writes_no_new_file(tmp_path):
    """A second run of the same day with the same content writes no new file."""
    lab = gap_day_lab(tmp_path)
    assert run(lab.argv())[0] == 0
    st1 = lab.outfile().stat()
    data1 = lab.outfile().read_bytes()
    time.sleep(0.05)
    assert run(lab.argv())[0] == 0
    st2 = lab.outfile().stat()
    assert (st2.st_ino, st2.st_mtime_ns) == (st1.st_ino, st1.st_mtime_ns)
    assert lab.outfile().read_bytes() == data1
    assert len(list(lab.out.iterdir())) == 1


def test_known_inputs_unchanged_and_scratch_removed(tmp_path, monkeypatch):
    """The input stores are only read, and the scratch tar extraction is removed."""
    lab = gap_day_lab(tmp_path / "lab")
    scratch = tmp_path / "tmp"
    scratch.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(scratch))
    monkeypatch.setenv("TMPDIR", str(scratch))
    inputs = [p for base in (lab.notes, lab.feed, lab.tars) for p in base.rglob("*") if p.is_file()] + [lab.known]

    def sums():
        return {str(p): (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns) for p in inputs}

    before = sums()
    tree = sorted(str(p) for p in (tmp_path / "lab").rglob("*") if lab.out not in p.parents and p != lab.out)
    assert run(lab.argv())[0] == 0
    assert sums() == before
    assert sorted(str(p) for p in (tmp_path / "lab").rglob("*") if lab.out not in p.parents and p != lab.out) == tree
    assert list(scratch.iterdir()) == [], "the hour-23 scratch must be removed"
    assert sorted(p.name for p in lab.out.iterdir()) == [f"MIDNIGHT_{lab.day}.parquet"]


# ---------------------------------------------------------------- planted wrong inputs

def test_planted_not_built_refused(tmp_path):
    """No BUILT_D.ok: refused, a message that D is not built, exit 2, no output."""
    lab = Lab(tmp_path).log(["feedday J5 OK (Q_DL)"]).job(5, {})
    rc, _, err = run(lab.argv())
    assert rc == 2
    assert "not built" in err.lower() and f"BUILT_{lab.day}.ok" in err.replace("BUILT_D.ok", f"BUILT_{lab.day}.ok")
    assert not lab.out.exists() or not any(lab.out.iterdir())


def test_planted_no_job_refused(tmp_path):
    """No feedday OK line and no job folder holding feedbook_D_gaps.tsv: refused, exit 2, no output."""
    lab = Lab(tmp_path).built().log(["dlinv J1 OK (Q_DL2)"])
    write_gaps(lab.feed / "3" / "book0" / "feedbook_20261125_gaps.tsv", [])
    rc, _, err = run(lab.argv())
    assert rc == 2
    assert "no feed-day job" in err.lower()
    assert not lab.out.exists() or not any(lab.out.iterdir())


def test_planted_last_ok_line_wins(tmp_path):
    """The LAST "feedday J<n> OK" line names the job; FILED lines and other jobs' folders are not used."""
    lab = Lab(tmp_path).built().log(["feedday J100 OK (Q_DL)", "feedday J200 OK (Q_DL)", "feedday J300 FILED in Q_DL",
                                     "feedday J400 ended 3: UNKNOWN"])
    z = d0_us(lab.day)
    start = {0: [gap_row("ADAUSDT", "start", z, z + 1_000_000)]}
    lab.job(100, start).job(300, start).job(400, start).job(200, {})
    rc, _, err = run(lab.argv())
    assert rc == 0, err
    assert [r["status"] for r in rows_of(lab.outfile())] == ["NO_GAP"]


def test_planted_log_line_beats_folder(tmp_path):
    """When the log names a job, another job folder with the same day's gap files is not read."""
    lab = Lab(tmp_path).built().log(["feedday J20 OK (Q_DL)"])
    z = d0_us(lab.day)
    lab.job(20, {}).job(10, {0: [gap_row("ADAUSDT", "start", z, z + 1_000_000)]})
    assert run(lab.argv())[0] == 0
    assert [r["status"] for r in rows_of(lab.outfile())] == ["NO_GAP"]


def test_planted_missing_tar_not_checked(tmp_path):
    """Gap day with no D-1 tar: NOT_CHECKED rows for trades and book_ticker with a reason, exit 0, never NO_GAP."""
    lab = gap_day_lab(tmp_path, with_tar=False)
    rc, _, err = run(lab.argv())
    assert rc == 0, err
    rows = rows_of(lab.outfile())
    nc = [r for r in rows if r["status"] == "NOT_CHECKED"]
    assert {r["feed_group"] for r in nc} == {"trades", "book_ticker"}
    assert all(r["source"] and r["from_us"] is None and r["to_us"] is None for r in nc)
    assert all(r["rows_missing"] in (None,) for r in nc), "never a zero rows_missing for an unread tar"
    assert not any(r["status"] == "NO_GAP" for r in rows)
    assert {(r["feed_group"], r["coin"]) for r in rows if r["feed_group"] == "quotes"} == {("quotes", "ADAUSDT"),
                                                                                          ("quotes", "APTUSDT")}


def test_planted_unmounted_drive_not_checked(tmp_path):
    """The tar root itself missing (drive not mounted) gives NOT_CHECKED, exit 0."""
    lab = gap_day_lab(tmp_path, with_tar=False)
    rc, _, err = run(lab.argv(**{"--tar-root": str(tmp_path / "no_such_volume" / "feed_v2")}))
    assert rc == 0, err
    st_by = {r["feed_group"]: r["status"] for r in rows_of(lab.outfile()) if r["feed_group"] in ("trades", "book_ticker")}
    assert st_by == {"trades": "NOT_CHECKED", "book_ticker": "NOT_CHECKED"}


def test_planted_lab_days_root_refused(tmp_path):
    """A root inside the lab days folder is refused (exit 2) and nothing is written."""
    lab = gap_day_lab(tmp_path)
    rc, _, _ = run(lab.argv(**{"--feedday-root": LAB_DAYS}))
    assert rc == 2
    rc2, _, _ = run(lab.argv(**{"--notes-root": LAB_DAYS + "/notes"}))
    assert rc2 == 2
    assert not lab.out.exists() or not any(lab.out.iterdir())


def test_planted_one_start_row_added_to_real_no_gap_files(tmp_path):
    """A copy of the real no-gap 6 Dec gap files with one start row added for one coin gives exactly one NEW coin."""
    day, job = "20261206", "20274312"
    lab = Lab(tmp_path, day).built().log([f"feedday J{job} OK (Q_DL)"])
    for b in range(4):
        src = FEEDDAY / job / f"book{b}" / f"feedbook_{day}_gaps.tsv"
        dst = lab.feed / job / f"book{b}" / src.name
        dst.parent.mkdir(parents=True)
        shutil.copyfile(src, dst)
    z = d0_us(day)
    with (lab.feed / job / "book1" / f"feedbook_{day}_gaps.tsv").open("a", newline="") as fh:
        csv.writer(fh, delimiter="\t", lineterminator="\n").writerow(gap_row("LINKUSDT", "start", z, z + 12_345_000))
    write_known(lab.known, [(d, "ALL") for d in SEED_DAYS])
    rc, _, err = run(lab.argv())
    assert rc == 0, err
    rows = rows_of(lab.outfile())
    depth = [r for r in rows if r["feed_group"] in ("book_snapshot_25", "quotes")]
    assert {r["coin"] for r in depth} == {"LINKUSDT"} and len(depth) == 2
    assert {r["status"] for r in depth} == {"NEW"}
    assert depth[0]["seconds"] == pytest.approx(12.345, abs=1e-9)


# ---------------------------------------------------------------- cut-off (the D 00:00 edge)

def test_cutoff_receipt_at_midnight_counts_one_before_does_not(tmp_path):
    """recv_wall_ns == D 00:00:00Z counts (at or after); one nanosecond before does not."""
    lab = gap_day_lab(tmp_path, with_tar=False)
    zn = d0_us(lab.day) * 1000
    write_tar(lab.tars, lab.day, trade=[("XRPUSDT", zn), ("XRPUSDT", zn - 1), ("DOTUSDT", zn - 1)], book=[])
    assert run(lab.argv())[0] == 0
    k = by_key(rows_of(lab.outfile()))
    assert k[("trades", "XRPUSDT")]["rows_missing"] == 1
    assert k[("trades", "XRPUSDT")]["seconds"] == 0.0
    assert ("trades", "DOTUSDT") not in k
    assert not any(g == "book_ticker" for g, _ in k)


# ---------------------------------------------------------------- properties (hypothesis)

SYMS = ["ADAUSDT", "APTUSDT", "BTCUSDT", "ETHUSDT", "SOLUSDT", "1000PEPEUSDT", "XRPUSDT", "ZECUSDT"]
coin_set = st.sets(st.sampled_from(SYMS), max_size=5)


@settings(max_examples=25, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(starts=st.dictionaries(st.sampled_from(SYMS), st.integers(1, 2_000_000_000), max_size=6),
       breaks=coin_set, book_of=st.integers(0, 3),
       late=st.lists(st.tuples(st.sampled_from(SYMS), st.integers(-3_000_000_000, 3_000_000_000)), max_size=30),
       known=st.sampled_from(["none", "ALL", "quotes", "other_day"]))
def test_property_rows_follow_start_rows_and_receipts(starts, breaks, book_of, late, known):
    """Depth coins == start coins; late counts == receipts at or after D 00:00; status follows the known list."""
    with tempfile.TemporaryDirectory() as td:
        lab = Lab(Path(td)).built().log(["feedday J1 OK (Q_DL)"])
        z = d0_us(lab.day)
        books: dict = {}
        for i, (sym, dur) in enumerate(sorted(starts.items())):
            books.setdefault((i + book_of) % 4, []).append(gap_row(sym, "start", z, z + dur))
        for sym in sorted(breaks):
            books.setdefault(book_of, []).append(gap_row(sym, "break", z + 5_000_000_000, z + 5_001_000_000))
        lab.job(1, books)
        zn = z * 1000
        trade = [(s, zn + off * 1000) for s, off in late]
        write_tar(lab.tars, lab.day, trade=trade, book=trade[: len(trade) // 2])
        kn = {"none": [], "ALL": [(lab.day, "ALL")], "quotes": [(lab.day, "quotes")],
              "other_day": [("20261125", "ALL")]}[known]
        write_known(lab.known, kn)
        rc, _, err = run(lab.argv())
        assert rc == 0, err
        rows = rows_of(lab.outfile())
        if not starts:
            assert [(r["feed_group"], r["coin"], r["status"]) for r in rows] == [("ALL", "ALL", "NO_GAP")]
            return
        for grp in ("book_snapshot_25", "quotes"):
            assert {r["coin"] for r in rows if r["feed_group"] == grp} == set(starts)
        for grp, src in (("trades", trade), ("book_ticker", trade[: len(trade) // 2])):
            want: dict = {}
            for s, ns in src:
                if ns >= zn:
                    want[s] = want.get(s, 0) + 1
            got = {r["coin"]: r["rows_missing"] for r in rows if r["feed_group"] == grp}
            assert got == want
        assert len({(r["feed_group"], r["coin"]) for r in rows}) == len(rows), "one row per (coin, feed_group)"
        for r in rows:
            exp = "KNOWN" if known == "ALL" or (known == "quotes" and r["feed_group"] == "quotes") else "NEW"
            assert r["status"] == exp


# ---------------------------------------------------------------- recount by separate code

def read_tsv(path: Path) -> list:
    with path.open(newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def recount_depth(gap_files: list) -> dict:
    """Separate recount: coin -> (from_us, to_us, seconds) of its start row."""
    out = {}
    for p in gap_files:
        for r in read_tsv(p):
            if r["kind"] == "start":
                out[r["symbol"]] = (int(r["from_us"]), int(r["to_us"]), float(r["seconds"]))
    return out


def iso_us(text: str) -> int:
    t = dt.datetime.strptime(text, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=dt.timezone.utc)
    return calendar.timegm(t.timetuple()) * 1_000_000 + t.microsecond


def test_recount_old_output_20261125_depth(tmp_path):
    """25 Nov (job folder no longer kept): gap files rebuilt from the old tool's depth rows give those rows back."""
    old = [r for r in read_tsv(OLD_OUT / "KNOWN_GAPS_MIDNIGHT_20261125.tsv") if r["feed_group"] == "book_snapshot_25"]
    assert old, "the old 25 Nov output holds depth rows"
    lab = Lab(tmp_path, "20261125").built().log(["feedday J4 OK (Q_DL)"])
    rows = []
    for r in old:
        f, t = iso_us(r["from_utc"]), iso_us(r["to_utc"])
        rows.append([r["coin"], "start", str(f), str(t), hms(f), hms(t), r["seconds"], "1", "00"])
    lab.job(4, {0: rows[::2], 3: rows[1::2]})
    write_known(lab.known, [(d, "ALL") for d in SEED_DAYS])
    assert run(lab.argv())[0] == 0
    got = by_key(rows_of(lab.outfile()))
    for r in old:
        for grp in ("book_snapshot_25", "quotes"):
            g = got[(grp, r["coin"])]
            assert g["seconds"] == pytest.approx(float(r["seconds"]), abs=1e-9)
            assert (g["from_us"], g["to_us"]) == (iso_us(r["from_utc"]), iso_us(r["to_utc"]))
            assert g["status"] == "KNOWN"
    assert len([1 for g, _ in got if g in ("book_snapshot_25", "quotes")]) == 2 * len(old)


def test_recount_planted_tar_counts(tmp_path):
    """Late rows recounted by reading the tar members with separate code give the tool's rows_missing."""
    lab = gap_day_lab(tmp_path)
    assert run(lab.argv())[0] == 0
    p = prev_day(lab.day)
    zn = d0_us(lab.day) * 1000
    want = {}
    with tarfile.open(lab.tars / f"feed_v2_sealed_day={p}.tar") as tf:
        for m in tf.getmembers():
            for stream, grp in (("trade", "trades"), ("bookTicker", "book_ticker")):
                if m.name.startswith(f"sealed/day={p}/{stream}/hour=23"):
                    fh = tf.extractfile(m)
                    assert fh is not None
                    tbl = pq.ParquetFile(io.BytesIO(fh.read())).read(columns=["symbol", "recv_wall_ns"]).to_pylist()
                    for r in tbl:
                        if r["recv_wall_ns"] >= zn:
                            want[(grp, r["symbol"])] = want.get((grp, r["symbol"]), 0) + 1
    got = {(r["feed_group"], r["coin"]): r["rows_missing"] for r in rows_of(lab.outfile())
           if r["feed_group"] in ("trades", "book_ticker")}
    assert got == want


# ---------------------------------------------------------------- speed

def test_speed_planted_gap_day(tmp_path):
    """A gap day with a tar runs well within the design's 300 s limit (ASK Speed budget)."""
    lab = gap_day_lab(tmp_path)
    t0 = time.perf_counter()
    assert run(lab.argv())[0] == 0
    assert time.perf_counter() - t0 < 300


def test_speed_real_no_gap_day_under_1s(tmp_path):
    """The real 6 Dec (no gap) runs under 1 s (ASK Speed budget: no-gap day under 1 s)."""
    known = write_known(tmp_path / "known.parquet", [(d, "ALL") for d in SEED_DAYS])
    t0 = time.perf_counter()
    rc, _, err = run(real_argv("20261206", known, tmp_path / "out", tmp_path / "no_tars"))
    assert rc == 0, err
    assert time.perf_counter() - t0 < 1.0


# ---------------------------------------------------------------- real stores (REAL GATE)

def real_argv(day: str, known: Path, out: Path, tars: Path = TARS) -> list:
    return ["--day", day, "--notes-root", str(NOTES), "--feedday-root", str(FEEDDAY), "--tar-root", str(tars),
            "--known", str(known), "--out", str(out)]


def job_of(day: str) -> Path:
    """Separate lookup of the job folder: last feedday OK line, else the folder whose book0 holds the gap file."""
    log = NOTES / "build_day_v1" / day / "LOG.txt"
    n = None
    for ln in log.read_text().splitlines():
        parts = ln.split()
        for i, w in enumerate(parts[:-2]):
            if w == "feedday" and parts[i + 1].startswith("J") and parts[i + 2] == "OK":
                n = parts[i + 1][1:]
    if n is not None:
        return FEEDDAY / n
    hits = sorted(p for p in FEEDDAY.iterdir() if (p / "book0" / f"feedbook_{day}_gaps.tsv").exists())
    assert hits, day
    return hits[-1]


def test_real_no_gap_days_28nov_to_7dec(tmp_path):
    """Each of 28 Nov to 7 Dec 2026 gives one NO_GAP row (0 start rows in the real gap files, ASK example 1)."""
    known = write_known(tmp_path / "known.parquet", [(d, "ALL") for d in SEED_DAYS])
    day = dt.date(2026, 11, 28)
    while day <= dt.date(2026, 12, 7):
        d = day.strftime("%Y%m%d")
        files = [job_of(d) / f"book{b}" / f"feedbook_{d}_gaps.tsv" for b in range(4)]
        assert recount_depth(files) == {}, d
        rc, _, err = run(real_argv(d, known, tmp_path / "out", tmp_path / "no_tars"))
        assert rc == 0, (d, err)
        rows = rows_of(tmp_path / "out" / f"MIDNIGHT_{d}.parquet")
        assert [(r["day"], r["feed_group"], r["coin"], r["seconds"], r["status"]) for r in rows] == [
            (d, "ALL", "ALL", 0.0, "NO_GAP")], d
        day += dt.timedelta(days=1)


def test_real_day_edge_20261126_known(tmp_path):
    """26 Nov: every start row begins at D 00:00:00Z exactly; depth rows equal the old output row for row, all KNOWN;
    trades and book_ticker equal the old output when the 25 Nov tar is mounted, else NOT_CHECKED."""
    day = "20261126"
    known = write_known(tmp_path / "known.parquet", [(d, "ALL") for d in SEED_DAYS])
    rc, _, err = run(real_argv(day, known, tmp_path / "out"))
    assert rc == 0, err
    rows = rows_of(tmp_path / "out" / f"MIDNIGHT_{day}.parquet")
    got = by_key(rows)
    files = [job_of(day) / f"book{b}" / f"feedbook_{day}_gaps.tsv" for b in range(4)]
    want = recount_depth(files)
    assert len(want) == 85
    old = read_tsv(OLD_OUT / f"KNOWN_GAPS_MIDNIGHT_{day}.tsv")
    old_depth = {(r["feed_group"], r["coin"]): r for r in old if r["feed_group"] in ("book_snapshot_25", "quotes")}
    assert len(old_depth) == 170
    for (grp, coin), r in old_depth.items():
        g = got[(grp, coin)]
        assert (g["from_us"], g["to_us"]) == want[coin][:2] == (iso_us(r["from_utc"]), iso_us(r["to_utc"]))
        assert g["from_us"] == d0_us(day), "the depth gap starts at the day edge"
        assert g["seconds"] == pytest.approx(float(r["seconds"]), abs=1e-9)
        assert g["status"] == "KNOWN"
    assert len([1 for g, _ in got if g in ("book_snapshot_25", "quotes")]) == 170
    assert got[("book_snapshot_25", "BTCUSDT")]["seconds"] == pytest.approx(94.785, abs=1e-9)
    late = [r for r in rows if r["feed_group"] in ("trades", "book_ticker")]
    if (TARS / f"feed_v2_sealed_day={prev_day(day)}.tar").exists():
        old_late = {(r["feed_group"], r["coin"]): r for r in old if r["feed_group"] in ("trades", "book_ticker")}
        assert {(r["feed_group"], r["coin"]) for r in late} == set(old_late)
        for r in late:
            o = old_late[(r["feed_group"], r["coin"])]
            assert r["rows_missing"] == int(o["rows_missing"])
            assert round(r["seconds"], 3) == pytest.approx(float(o["seconds"]), abs=1e-9)
            assert r["status"] == "KNOWN"
        bt = got[("book_ticker", "BTCUSDT")]
        assert (bt["rows_missing"], round(bt["seconds"], 3)) == (24, 0.121)
    else:
        assert {r["feed_group"] for r in late} == {"trades", "book_ticker"}
        assert {r["status"] for r in late} == {"NOT_CHECKED"}


def test_real_20261127_all_new(tmp_path):
    """27 Nov (no feedday line in its LOG): 85 depth coins, all NEW; BTCUSDT 630.195 s, ADAUSDT 669.059 s."""
    day = "20261127"
    known = write_known(tmp_path / "known.parquet", [(d, "ALL") for d in SEED_DAYS])
    rc, _, err = run(real_argv(day, known, tmp_path / "out"))
    assert rc == 0, err
    rows = rows_of(tmp_path / "out" / f"MIDNIGHT_{day}.parquet")
    got = by_key(rows)
    want = recount_depth([FEEDDAY / "20274065" / f"book{b}" / f"feedbook_{day}_gaps.tsv" for b in range(4)])
    assert len(want) == 85
    for grp in ("book_snapshot_25", "quotes"):
        assert {c for g, c in got if g == grp} == set(want)
        for coin, (f, t, s) in want.items():
            assert (got[(grp, coin)]["from_us"], got[(grp, coin)]["to_us"]) == (f, t)
            assert got[(grp, coin)]["seconds"] == pytest.approx(s, abs=1e-9)
    assert got[("book_snapshot_25", "BTCUSDT")]["seconds"] == pytest.approx(630.195, abs=1e-9)
    assert got[("quotes", "ADAUSDT")]["seconds"] == pytest.approx(669.059, abs=1e-9)
    assert {r["status"] for r in rows if r["feed_group"] in ("book_snapshot_25", "quotes")} == {"NEW"}
    assert {r["status"] for r in rows} <= {"NEW", "NOT_CHECKED"}


def test_real_not_built_day_refused(tmp_path):
    """A day with no BUILT marker in the real notes (2 Jan 2026, before the build existed) is refused, exit 2."""
    day = "20260102"
    assert not (NOTES / "built" / f"BUILT_{day}.ok").exists()
    known = write_known(tmp_path / "known.parquet", [(d, "ALL") for d in SEED_DAYS])
    rc, _, err = run(real_argv(day, known, tmp_path / "out"))
    assert rc == 2 and "not built" in err.lower()
    assert not (tmp_path / "out").exists() or not any((tmp_path / "out").iterdir())
    assert os.path.isdir(NOTES)
