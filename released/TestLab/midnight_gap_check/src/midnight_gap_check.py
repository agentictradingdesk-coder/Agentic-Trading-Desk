"""midnight_gap_check: does a built day D start with a midnight gap, and is each gap KNOWN or NEW.

Reads (only reads) D's built marker, D's build LOG.txt, the four feed-day gap files of D's job and, on a day with
start rows, the D-1 hour-23 trade and bookTicker members of D-1's sealed day tar. Writes one parquet
OUT/MIDNIGHT_D.parquet. Exit 0 when written, 2 when refused (nothing written).
Method of the two measures: holes_midnight_v1/known_midnight_gaps_v1.py lines 23-27 and 36-50, re-written here.
"""
import argparse
import csv
import datetime as dt
import re
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

DEPTH_GROUPS = ("book_snapshot_25", "quotes")
LATE_STREAMS = (("trade", "trades"), ("bookTicker", "book_ticker"))
GROUP_ORDER = {"book_snapshot_25": 0, "quotes": 1, "trades": 2, "book_ticker": 3, "ALL": 4}
BOOKS = ("book0", "book1", "book2", "book3")
LAB_DAYS_NAME = "lab_days"
JOB_LINE = re.compile(r"\bfeedday J(\d+) OK\b")
EPOCH = dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)
SCHEMA = pa.schema([("day", pa.string()), ("feed_group", pa.string()), ("coin", pa.string()),
                    ("from_us", pa.int64()), ("to_us", pa.int64()), ("from_utc", pa.string()),
                    ("to_utc", pa.string()), ("seconds", pa.float64()), ("rows_missing", pa.int64()),
                    ("status", pa.string()), ("source", pa.string())])


class Refused(Exception):
    """A refusal: the message goes to stderr and the exit code is 2; nothing is written."""


# ---------------------------------------------------------------- L1 settings

def parse_args(argv: list) -> argparse.Namespace:
    """The command line: day and the five roots (none typed in the code, R13)."""
    ap = argparse.ArgumentParser(prog="midnight_gap_check")
    ap.add_argument("--day", required=True, help="the built day D, YYYYMMDD")
    ap.add_argument("--notes-root", required=True, type=Path, help="holds build_day_v1 and built")
    ap.add_argument("--feedday-root", required=True, type=Path, help="the feed-day job folders")
    ap.add_argument("--tar-root", required=True, type=Path, help="the feed_v2 sealed day tars")
    ap.add_argument("--known", required=True, type=Path, help="the known-gaps parquet")
    ap.add_argument("--out", required=True, type=Path, help="the output folder")
    return ap.parse_args(argv)


def check_roots(args: argparse.Namespace) -> None:
    """Refuse any root inside the lab days folder: the tool never lists or reads it."""
    for p in (args.notes_root, args.feedday_root, args.tar_root, args.known, args.out):
        if LAB_DAYS_NAME in Path(p).absolute().parts:
            raise Refused(f"refused: {p} is inside the lab days folder, which this tool never lists or reads")


def day_start(day: str) -> tuple:
    """D 00:00:00Z in microseconds and nanoseconds, and D-1 as YYYYMMDD."""
    try:
        d = dt.datetime.strptime(day, "%Y%m%d").replace(tzinfo=dt.timezone.utc)
    except ValueError as exc:
        raise Refused(f"refused: --day {day!r} is not a day YYYYMMDD") from exc
    secs = int((d - EPOCH).total_seconds())
    return secs * 1_000_000, secs * 1_000_000_000, (d - dt.timedelta(days=1)).strftime("%Y%m%d")


def iso_utc(us: int) -> str:
    """ISO UTC text of a microsecond instant."""
    return (EPOCH + dt.timedelta(microseconds=us)).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


# ---------------------------------------------------------------- L2 readers

def is_built(notes: Path, day: str) -> None:
    """Refuse a day with no NOTES_ROOT/built/BUILT_D.ok."""
    if not (notes / "built" / f"BUILT_{day}.ok").is_file():
        raise Refused(f"D not built: no BUILT_{day}.ok; its midnight gaps are not checked yet ({day})")


def find_feedday_job(notes: Path, feed: Path, day: str) -> Path:
    """The job folder: last 'feedday J<n> OK' line of D's LOG.txt, else the folder whose book0 holds the gap file."""
    log = notes / "build_day_v1" / day / "LOG.txt"
    job = None
    if log.is_file():
        for line in log.read_text(errors="replace").splitlines():
            for m in JOB_LINE.finditer(line):
                job = m.group(1)
    if job is not None:
        return feed / job
    name = f"feedbook_{day}_gaps.tsv"
    hits = []
    if feed.is_dir():
        hits = [p for p in feed.iterdir() if (p / "book0" / name).is_file()]
    if not hits:
        raise Refused(f"no feed-day job found for {day}: no feedday OK line in {log} and no job folder in {feed} "
                      f"holds book0/{name}")
    return max(hits, key=lambda p: (len(p.name), p.name))


def read_start_rows(job: Path, day: str) -> tuple:
    """The four gap files read once: coin -> (from_us, to_us, seconds, file) of its start row, and the files."""
    files = [job / b / f"feedbook_{day}_gaps.tsv" for b in BOOKS]
    for f in files:
        if not f.is_file():
            raise Refused(f"refused: gap file missing: {f}")
    starts: dict = {}
    for f in files:
        with f.open(newline="") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r.get("kind") == "start":
                    starts[r["symbol"]] = (int(r["from_us"]), int(r["to_us"]), float(r["seconds"]), str(f))
    return starts, files


def read_hour23_receipts(tar_root: Path, prev: str, d0_ns: int) -> dict:
    """Per stream: {coin: (rows at or after D 00:00, last receipt ns)} and its source; or a reason when not read."""
    tpath = tar_root / f"feed_v2_sealed_day={prev}.tar"
    try:
        present = tpath.is_file()
    except OSError as exc:
        return {"reason": f"not checked: {tpath} cannot be reached: {exc}"}
    if not present:
        return {"reason": f"not checked: {tpath} not found (tar missing or drive not mounted)"}
    scratch = Path(tempfile.mkdtemp(prefix="midnight_h23_"))
    try:
        return extract_and_count(tpath, prev, d0_ns, scratch)
    except (OSError, tarfile.TarError, pa.ArrowException) as exc:
        return {"reason": f"not checked: {tpath} could not be read: {exc}"}
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def extract_and_count(tpath: Path, prev: str, d0_ns: int, scratch: Path) -> dict:
    """Extract only the hour-23 members of the two streams into scratch, read symbol and recv_wall_ns, count."""
    found: dict = {stream: [] for stream, _ in LATE_STREAMS}
    with tarfile.open(tpath) as tf:
        for i, m in enumerate(tf):
            for stream, _ in LATE_STREAMS:
                if m.isfile() and m.name.startswith(f"sealed/day={prev}/{stream}/hour=23"):
                    src = tf.extractfile(m)
                    if src is None:
                        continue
                    local = scratch / f"{i}_{Path(m.name).name}"
                    with src, local.open("wb") as dst:
                        shutil.copyfileobj(src, dst)
                    found[stream].append((local, Path(m.name).name))
    out: dict = {}
    for stream, grp in LATE_STREAMS:
        if not found[stream]:
            out[grp] = {"reason": f"not checked: no {stream} hour 23 of {prev} in {tpath.name}"}
            continue
        per: dict = {}
        for local, _ in found[stream]:
            tbl = read_late_columns(local, d0_ns)
            for s, r in zip(tbl["symbol"], tbl["recv_wall_ns"], strict=True):
                if s is not None and r is not None and r >= d0_ns:
                    n, last = per.get(s, (0, r))
                    per[s] = (n + 1, max(last, r))
        names = ", ".join(n for _, n in found[stream])
        out[grp] = {"coins": per, "source": f"{stream} hour 23 of {prev} ({names}) in {tpath}"}
    return out


def read_late_columns(local: Path, d0_ns: int) -> dict:
    """symbol and recv_wall_ns of the row groups that can hold a receipt at or after D 00:00 (stats skip the rest)."""
    pf = pq.ParquetFile(local)
    md = pf.metadata
    col = pf.schema_arrow.get_field_index("recv_wall_ns")
    keep = []
    for g in range(md.num_row_groups):
        stats = md.row_group(g).column(col).statistics
        if stats is None or not stats.has_min_max or stats.max >= d0_ns:
            keep.append(g)
    return pf.read_row_groups(keep, columns=["symbol", "recv_wall_ns"]).to_pydict()


def read_known(path: Path) -> set:
    """The known-gaps list: set of (day, feed_group)."""
    if not path.is_file():
        raise Refused(f"refused: known-gaps list not found: {path}")
    try:
        t = pq.ParquetFile(path).read(columns=["day", "feed_group", "said"]).to_pydict()
    except (OSError, KeyError, pa.ArrowException) as exc:
        raise Refused(f"refused: known-gaps list {path} lacks day, feed_group, said: {exc}") from exc
    missing = [c for c in ("day", "feed_group", "said") if c not in t]
    if missing:
        raise Refused(f"refused: known-gaps list {path} lacks {', '.join(missing)}")
    return {(str(d), str(g)) for d, g in zip(t["day"], t["feed_group"], strict=True)}


# ---------------------------------------------------------------- L3 compute

def row(day: str, grp: str, coin: str, window: tuple, seconds, rows_missing, status: str, source: str) -> dict:
    """One output row; window is (from_us, to_us) or (None, None)."""
    f, t = window
    return {"day": day, "feed_group": grp, "coin": coin, "from_us": f, "to_us": t,
            "from_utc": iso_utc(f) if f is not None else None, "to_utc": iso_utc(t) if t is not None else None,
            "seconds": seconds, "rows_missing": rows_missing, "status": status, "source": source}


def depth_rows(day: str, starts: dict) -> list:
    """Per coin with a start row: a book_snapshot_25 and a quotes row, the window and seconds as written."""
    return [row(day, grp, coin, (f, t), secs, None, "", src)
            for coin, (f, t, secs, src) in starts.items() for grp in DEPTH_GROUPS]


def late_rows(day: str, d0_us: int, late: dict) -> list:
    """Trades and book_ticker rows: per coin the late count, window D 00:00 to the last late receipt."""
    out = []
    for _, grp in LATE_STREAMS:
        g = late.get(grp, late)
        if "reason" in g:
            out.append(row(day, grp, "ALL", (None, None), None, None, "NOT_CHECKED", g["reason"]))
            continue
        for coin, (n, last_ns) in g["coins"].items():
            to_us = last_ns // 1000
            out.append(row(day, grp, coin, (d0_us, to_us), (to_us - d0_us) / 1e6, n, "", g["source"]))
    return out


def mark_status(rows: list, known: set) -> list:
    """KNOWN when (day, feed_group) or (day, ALL) is on the list, else NEW; NO_GAP and NOT_CHECKED kept."""
    for r in rows:
        if not r["status"]:
            hit = (r["day"], r["feed_group"]) in known or (r["day"], "ALL") in known
            r["status"] = "KNOWN" if hit else "NEW"
    rows.sort(key=lambda r: (GROUP_ORDER[r["feed_group"]], r["coin"]))
    return rows


# ---------------------------------------------------------------- L4 writers

def write_table(rows: list, out_dir: Path, day: str) -> tuple:
    """One parquet OUT/MIDNIGHT_D.parquet; a re-run with the same content writes nothing. Returns (path, written)."""
    sink = pa.BufferOutputStream()
    pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), sink)
    data = sink.getvalue().to_pybytes()
    path = out_dir / f"MIDNIGHT_{day}.parquet"
    if path.is_file() and path.read_bytes() == data:
        return path, False
    out_dir.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path, True


def print_summary(rows: list, path: Path, written: bool) -> None:
    """One line per group (coins, longest window), then the status counts."""
    groups: dict = {}
    for r in rows:
        groups.setdefault(r["feed_group"], []).append(r["seconds"] or 0.0)
    for grp in sorted(groups, key=GROUP_ORDER.__getitem__):
        print(f"{grp}: {len(groups[grp])} rows, longest {max(groups[grp]):.3f} s")
    counts = {s: sum(r["status"] == s for r in rows) for s in ("NO_GAP", "KNOWN", "NEW", "NOT_CHECKED")}
    print(" ".join(f"{k}={v}" for k, v in counts.items()) + f" -> {path}" + ("" if written else " (unchanged)"))


# ---------------------------------------------------------------- L5 entry

def run(args: argparse.Namespace) -> int:
    """Refuse before any output, else build the rows and write them."""
    check_roots(args)
    d0_us, d0_ns, prev = day_start(args.day)
    is_built(args.notes_root, args.day)
    job = find_feedday_job(args.notes_root, args.feedday_root, args.day)
    starts, files = read_start_rows(job, args.day)
    known = read_known(args.known)
    if not starts:
        rows = [row(args.day, "ALL", "ALL", (None, None), 0.0, None, "NO_GAP", "; ".join(str(f) for f in files))]
    else:
        late = read_hour23_receipts(args.tar_root, prev, d0_ns)
        rows = depth_rows(args.day, starts) + late_rows(args.day, d0_us, late)
    rows = mark_status(rows, known)
    path, written = write_table(rows, args.out, args.day)
    print_summary(rows, path, written)
    return 0


def main(argv: list | None = None) -> int:
    """Entry: exit 0 when the parquet is written (or unchanged), 2 when refused."""
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        return run(args)
    except Refused as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
