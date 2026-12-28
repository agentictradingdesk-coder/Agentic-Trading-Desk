"""live_inputs_backlog_jump V0.1: behind by more than N minutes, the runner jumps to the newest ended minute.

The rule (pick_minute, may_publish, read_is_whole, first_due) and the SKIPPED writer are called by the runner of the next
live_inputs edition (build_runner.py makes it) and by the one command here, which replays recorded turns through them:
python -B live_inputs_backlog_jump.py --process P --ticks-day DAY_FOLDER --from MINUTE --to MINUTE --settings S --out OUT
Clocks are int64 microseconds UTC; a minute is named by its END and sits in the folder of the day it names.
Exit 0 = the replay equals the recount, 1 = it differs, 2 = refused and nothing written, 3 = an output failed.
"""
import argparse
import calendar
import datetime
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import time
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

MINUTE_US = 60_000_000
DAY_US = 1440 * MINUTE_US
LIVE, OFF = "built_live", "not_built_live"
FINE = "C1_fine"  # the 5 s ticks: no minute
OLD = "an old minute is never published as now"
DAY_FOLDER = re.compile(r"day=(\d{8})")
TICKS_FILE = re.compile(r"TICKS_\d\d\.parquet")
SKIPPED_FILE = re.compile(r"SKIPPED_\d\d\.parquet")
JUMP_SCHEMA = pa.schema([("minute", pa.string()), ("status", pa.string()), ("publish_delay_s", pa.float64())])
SKIPPED_SCHEMA = pa.schema([("minute", pa.string()), ("status", pa.string()), ("skipped_at_us", pa.int64()),
                            ("why", pa.string())])
SETTINGS_SCHEMA = pa.schema([("process", pa.string()), ("n_minutes", pa.int64()), ("slot_max_age_s", pa.int64()),
                             ("short_stop_s", pa.int64()), ("read_parts", pa.string())])
PASS_LINE = "every minute's status and publish delay equal a separate recount from the same TICKS rows"
RECEIPT_PARTS = ("receipt", "src", "receipt.py")
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
RECEIPT_TOOL = ""  # empty: found at the run, never at import
RECEIPT_LIMIT_S = 60
SECOND = pa.timestamp("s", tz="UTC")

Turn = tuple[int, int, int]  # publish time, minute, time its waiting rows were all read
Row = dict[str, Any]


# ---------- L3 the rule: integers in, no clock read, no I/O ----------

def pick_minute(next_due_us: int, now_us: int, n_minutes: int) -> tuple[int, list[int]]:
    """The minute to tick now and the minutes skipped: more than N x 60 s after the next due END, the newest ended one."""
    if now_us - next_due_us <= n_minutes * MINUTE_US:
        return next_due_us, []
    newest = now_us // MINUTE_US * MINUTE_US
    return newest, list(range(next_due_us, newest, MINUTE_US))


def may_publish(minute_us: int, now_us: int, n_minutes: int) -> bool:
    """Asked once more just before publishing: exactly N x 60 s after the END is still in time."""
    return now_us - minute_us <= n_minutes * MINUTE_US


def read_is_whole(read_start_us: int, minute_us: int, wait_us: int) -> bool:
    """A read pass holds all rows of a minute only when it started at or after the minute's END plus the runner's wait."""
    return read_start_us >= minute_us + wait_us


def first_due(newest_published_us: int | None, newest_skipped_us: int | None) -> int:
    """At a start: one minute after the later of the two, so no minute ever has two statuses."""
    return max(u for u in (newest_published_us, newest_skipped_us) if u is not None) + MINUTE_US


# ---------- names of minutes and log lines ----------

def stamp(us: int, form: str) -> str:
    return time.strftime(form, time.gmtime(us // 1_000_000))


def minute_text(us: int) -> str:
    return stamp(us, "%Y-%m-%dT%H:%M")


def minute_us(text: str) -> int | None:
    """The minute a text names, None when it is not exactly YYYY-MM-DDTHH:MM."""
    try:
        us = calendar.timegm(time.strptime(text, "%Y-%m-%dT%H:%M")) * 1_000_000
    except ValueError:
        return None
    return us if minute_text(us) == text else None


def jump_line(process: str, minutes_us: list[int]) -> str:
    first, last = stamp(minutes_us[0], "%H:%M"), stamp(minutes_us[-1], "%H:%M")
    return f"JUMP {process}: {first} to {last} not built live, newest minute ticked"


def late_line(process: str, minute: int, now_us: int) -> str:
    return f"LATE {process}: {minute_text(minute)} refused, {(now_us - minute) / 1e6:.2f} s after its end: {OLD}"


# ---------- L1 settings ----------

def read_settings(path: str, process: str) -> Row:
    """The one settings row of the process; ValueError when there is not exactly one whole row."""
    with pq.ParquetFile(path) as pf:
        if not pf.schema_arrow.equals(SETTINGS_SCHEMA):
            raise ValueError(f"settings columns must be {SETTINGS_SCHEMA.names} with their types")
        rows = [r for r in pf.read(columns=SETTINGS_SCHEMA.names).to_pylist() if r["process"] == process]
    if len(rows) != 1:
        raise ValueError(f"process {process} has {len(rows)} settings rows, must be 1")
    if None in rows[0].values() or min(rows[0][k] for k in ("n_minutes", "slot_max_age_s", "short_stop_s")) < 1:
        raise ValueError(f"process {process} has an empty setting or a limit under 1")
    return rows[0]


# ---------- L2 readers ----------

def file_names(folder: str, form: re.Pattern[str]) -> list[str]:
    """The files of a folder whose whole name has the form, sorted; none when the folder is not there."""
    return sorted(n for n in os.listdir(folder) if form.fullmatch(n)) if os.path.isdir(folder) else []


def read_turns(blobs: list[bytes], read_parts: str, first: int) -> list[Turn]:
    """The recorded turns of the minutes from first on, by publish time. c4 minus the work after the reads (the sum of c3
    of the parts that are no reads) is when the waiting rows were all read."""
    reads = {p.strip() for p in read_parts.split(",")}
    work: dict[tuple[int, int], int] = {}
    for blob in blobs:
        with pq.ParquetFile(pa.BufferReader(blob)) as pf:
            cols = pf.read(columns=["c0", "c1", "c3", "c4"]).to_pydict()
        for c0, part, ms, c4 in zip(cols["c0"], cols["c1"], cols["c3"], cols["c4"], strict=True):
            if part != FINE and int(c0) >= first:
                key = (int(c4), int(c0))
                work[key] = work.get(key, 0) + (0 if part in reads else round(float(ms) * 1000))
    return sorted((pub, minute, pub - us) for (pub, minute), us in work.items())


def day_names(now_us: int) -> list[str]:
    """Yesterday and today: where a start looks for its newest minute."""
    return [stamp(now_us - DAY_US, "%Y%m%d"), stamp(now_us, "%Y%m%d")]


def newest_published(export_root: str, now_us: int) -> int | None:
    """The newest minute the runner published yesterday or today, by the edition's own self-fill reader."""
    # The edition's own file, beside this one once installed; imported here because the replay does not need it.
    import ll_selffill_v2 as selffill  # pyright: ignore[reportMissingImports]
    found = [selffill.last_published(export_root, day) for day in day_names(now_us)]
    return max((u for u in found if u is not None), default=None)


def newest_skipped(export_root: str, now_us: int) -> int | None:
    """The newest minute already marked not_built_live, yesterday or today."""
    found: list[str] = []
    for day in day_names(now_us):
        folder = os.path.join(export_root, f"day={day}")
        for name in file_names(folder, SKIPPED_FILE)[-1:]:
            found += [r["minute"] for r in read_skipped(os.path.join(folder, name))]
    return minute_us(max(found)) if found else None


def read_skipped(path: str) -> list[Row]:
    with pq.ParquetFile(path) as pf:
        return pf.read(columns=SKIPPED_SCHEMA.names).to_pylist()


# ---------- L3 the replay and its separate recount ----------

def off_row(minute: int) -> Row:
    return {"minute": minute_text(minute), "status": OFF, "publish_delay_s": None}


def replay(turns: list[Turn], first: int, last: int, n_minutes: int) -> tuple[list[Row], list[tuple[int, int]]]:
    """One row per minute decided, and the (minute, publish time) of each minute refused at the publish check."""
    rows: list[Row] = []
    late: list[tuple[int, int]] = []
    due = first
    for pub, _, read_end in turns:
        if due > last:
            break
        if read_end < due:  # the next minute due has not ended: the turn publishes nothing
            continue
        due, gone = pick_minute(due, read_end, n_minutes)
        rows += [off_row(m) for m in gone if m <= last]
        if due > last:
            break
        if may_publish(due, pub, n_minutes):
            rows.append({"minute": minute_text(due), "status": LIVE, "publish_delay_s": (pub - due) / 1e6})
        else:
            rows.append(off_row(due))
            late.append((due, pub))
        due += MINUTE_US
    return rows, late


def recount(turns: list[Turn], first: int, last: int, n_minutes: int) -> list[Row]:
    """The same rows counted minute by minute, calling none of the rule functions."""
    limit, at, jumped_to = n_minutes * MINUTE_US, 0, first
    rows: list[Row] = []
    for minute in range(first, last + 1, MINUTE_US):
        while at < len(turns) and turns[at][2] < minute:
            at += 1
        if at == len(turns):
            break
        pub, _, read_end = turns[at]
        if read_end > minute + limit:
            jumped_to = read_end - read_end % MINUTE_US
        delay = None
        if minute >= jumped_to:
            at += 1
            delay = (pub - minute) / 1e6 if pub <= minute + limit else None
        rows.append({"minute": minute_text(minute), "status": OFF if delay is None else LIVE, "publish_delay_s": delay})
    return rows


# ---------- L4 writers ----------

def write_whole(rows: list[Row], schema: pa.Schema, path: str) -> None:
    """Written under a temporary name, then renamed: a reader never sees half a file."""
    part = path + ".part"
    try:
        with open(part, "wb") as fh:
            pq.write_table(pa.Table.from_pylist(rows, schema=schema), fh, compression="zstd")
        os.replace(part, path)
    finally:
        if os.path.isfile(part):
            os.remove(part)


def write_skipped(export_root: str | os.PathLike[str], minutes_us: list[int], skipped_at_us: int, why: str) -> None:
    """One row per skipped minute in SKIPPED_HH.parquet beside its export file; a minute already there keeps its row."""
    files: dict[str, list[int]] = {}
    for minute in minutes_us:
        name = stamp(minute, "day=%Y%m%d/SKIPPED_%H.parquet")
        files.setdefault(os.path.join(export_root, name), []).append(minute)
    for path, minutes in files.items():
        rows = read_skipped(path) if os.path.isfile(path) else []
        there = {r["minute"] for r in rows}
        new = [m for m in minutes if minute_text(m) not in there]
        rows += [{"minute": minute_text(m), "status": OFF, "skipped_at_us": skipped_at_us, "why": why} for m in new]
        if new:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            write_whole(sorted(rows, key=lambda r: r["minute"]), SKIPPED_SCHEMA, path)


def ancestors(path: str) -> list[str]:
    """The folder itself and every folder above it, nearest first."""
    found = [os.path.abspath(path)]
    while os.path.dirname(found[-1]) != found[-1]:
        found.append(os.path.dirname(found[-1]))
    return found


def find_receipt_tool(starts: list[str]) -> str:
    """The lab's receipt tool above a start folder, nearest first; the first place looked at when there is none."""
    tried = [os.path.join(base, *layout, *RECEIPT_PARTS)
             for start in starts for base in ancestors(start) for layout in LAB_LAYOUTS]
    return next((p for p in tried if os.path.isfile(p)), tried[0])


def run_receipt(row: Row, folder: str) -> str:
    """The receipt written by the lab's receipt tool, run as its own command; its path."""
    schema = pa.schema([(k, SECOND if k.endswith("_utc") else pa.float64() if k == "run_s"
                         else pa.int64() if k.startswith("n_") else pa.string()) for k in row])
    tool = RECEIPT_TOOL or find_receipt_tool([os.path.dirname(os.path.abspath(__file__)), os.getcwd()])
    with tempfile.TemporaryDirectory() as scratch:
        draft = os.path.join(scratch, "draft.parquet")
        write_whole([row], schema, draft)
        done = subprocess.run([sys.executable, "-B", tool, draft, folder], capture_output=True, text=True,
                              timeout=RECEIPT_LIMIT_S, check=False)
    if done.returncode != 0:
        raise OSError(f"receipt tool exit {done.returncode}: {done.stderr}")
    return done.stdout.strip()


# ---------- L5 entry ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="live_inputs_backlog_jump", allow_abbrev=False)
    p.add_argument("--process", required=True)
    p.add_argument("--ticks-day", required=True)
    p.add_argument("--from", dest="first", required=True)
    p.add_argument("--to", dest="last", required=True)
    p.add_argument("--settings", required=True)
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


def refuse(code: int, why: object) -> int:
    sys.stderr.write("REFUSED: " + " ".join(str(why).split()) + "\n")
    return code


def read_bytes(path: str) -> bytes:
    with open(path, "rb") as fh:
        return fh.read()


def sha16(blobs: list[bytes]) -> str:
    return hashlib.sha256(b"".join(hashlib.sha256(b).digest() for b in blobs)).hexdigest()[:16]


def window(args: argparse.Namespace, day: str) -> tuple[int, int]:
    """--from and --to as minutes of the day folder's day, in order; ValueError names the wrong one."""
    ends: list[int] = []
    for flag, text in (("--from", args.first), ("--to", args.last)):
        us = minute_us(text)
        if us is None or stamp(us, "%Y%m%d") != day:
            raise ValueError(f"{flag} {text} is no minute (YYYY-MM-DDTHH:MM) of day {day}")
        ends.append(us)
    if ends[0] > ends[1]:
        raise ValueError(f"--from {args.first} is after --to {args.last}")
    return ends[0], ends[1]


def checked_day(args: argparse.Namespace) -> tuple[str, list[str]]:
    """The day and its sealed TICKS files; ValueError for a folder that is no day, has none, or an --out in the store."""
    folder = os.path.realpath(args.ticks_day)
    named = DAY_FOLDER.fullmatch(os.path.basename(folder))
    if named is None or not os.path.isdir(folder):
        raise ValueError(f"--ticks-day {args.ticks_day} is no day=YYYYMMDD folder")
    names = file_names(folder, TICKS_FILE)
    if not names:
        raise ValueError(f"no sealed TICKS file in {folder}")
    store = os.path.dirname(os.path.dirname(folder))  # the store holds the export folder, which holds the day folders
    if store in ancestors(os.path.realpath(args.out)):
        raise ValueError(f"--out {args.out} is inside the live store {store}")
    return named.group(1), [os.path.join(folder, n) for n in names]


def main(argv: list[str]) -> int:
    started, clock = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0), time.perf_counter()
    args = parse_args(argv)
    try:
        conf = read_settings(args.settings, args.process)
        day, paths = checked_day(args)
        first, last = window(args, day)
        blobs = [read_bytes(p) for p in paths]
        turns = read_turns(blobs, conf["read_parts"], first)
    except (OSError, ValueError, pa.ArrowException) as exc:
        return refuse(2, exc)
    rows, late = replay(turns, first, last, conf["n_minutes"])
    want = recount(turns, first, last, conf["n_minutes"])
    got_of, want_of = ({r["minute"]: r for r in table} for table in (rows, want))
    cases = got_of.keys() | want_of.keys()
    good = sum(got_of.get(m) == want_of.get(m) for m in cases)
    clean = rows == want
    receipt = {"tool": "live_inputs_backlog_jump", "tool_fp": sha16([read_bytes(os.path.abspath(__file__))]),
               "check": "replay_equals_recount",
               "input_fp": sha16([*blobs, read_bytes(args.settings), " ".join(argv[:-1]).encode()]),
               "pass_line": PASS_LINE, "pass_line_utc": started, "started_utc": started,
               "result": "PASS" if clean else "FAIL", "n_cases": len(cases), "n_pass": good, "n_fail": len(cases) - good,
               "run_s": time.perf_counter() - clock}
    path = os.path.join(args.out, f"JUMP_{args.process}_{day}.parquet")
    try:
        os.makedirs(args.out, exist_ok=True)
        write_whole(rows, JUMP_SCHEMA, path)
        written = run_receipt(receipt, args.out)
    except (OSError, pa.ArrowException, subprocess.TimeoutExpired) as exc:
        return refuse(3, f"cannot write the outputs: {exc}")
    lines = [late_line(args.process, minute, pub) for minute, pub in late]
    unreached = (last - first) // MINUTE_US + 1 - len(rows)
    sys.stdout.write("\n".join([*lines, path, written, f"unreached minutes: {unreached}"]) + "\n")
    return 0 if clean else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
