"""L1 of metrics_complete_check: the one command's arguments and every refusal (exit 2, nothing read or written)."""
from __future__ import annotations

import argparse
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc

DAY_SECS = 86400
KINDS = ("table", "wparts")
READERS = ("table",)
DAY_FORMAT = "%Y%m%d"
DEFAULT_WORKERS = 8


class Refused(Exception):
    """Input refused before any day is read: exit 2 and no table."""


def build_parser() -> argparse.ArgumentParser:
    """The one command: --kind, --root, --coins, --days, --list, --out."""
    p = argparse.ArgumentParser(prog="metrics_complete_check", description="Is every item of the build list there for every minute?")
    p.add_argument("--kind", required=True, choices=KINDS, help="store kind: table now, wparts when its reader exists")
    p.add_argument("--root", required=True, type=Path, help="store root (holds coin=COIN folders)")
    p.add_argument("--coins", required=True, help="coins, comma separated")
    p.add_argument("--days", required=True, help="YYYYMMDD or FIRST-LAST")
    p.add_argument("--list", required=True, type=Path, dest="list_path", help="the build list parquet")
    p.add_argument("--out", required=True, type=Path, help="output folder")
    p.add_argument("--workers", type=int, default=DEFAULT_WORKERS, help="parallel readers (default 8, ruling 10); below 1 counts as 1")
    return p


def day_start(text: str) -> int:
    """Unix seconds of day YYYYMMDD at 00:00 UTC; Refused when the text is not a real date."""
    if len(text) != 8 or not text.isdigit():
        raise Refused(f"day {text!r} is not YYYYMMDD")
    ts = pc.call_function("strptime", [pa.array([text], pa.string())], pc.StrptimeOptions(DAY_FORMAT, "s", error_is_null=True))
    utc = ts.cast(pa.timestamp("s", tz="UTC"))
    if pc.call_function("strftime", [utc], pc.StrftimeOptions(DAY_FORMAT)).to_pylist() != [text]:
        raise Refused(f"day {text!r} is not a date")
    return int(ts.cast(pa.int64()).to_pylist()[0])


def day_names(first: int, last: int) -> list[int]:
    """Every day from d0 first to d0 last as YYYYMMDD ints, ascending."""
    utc = pa.array(list(range(first, last + 1, DAY_SECS)), pa.int64()).cast(pa.timestamp("s", tz="UTC"))
    return [int(s) for s in pc.call_function("strftime", [utc], pc.StrftimeOptions(DAY_FORMAT)).to_pylist()]


def parse_days(text: str) -> list[tuple[int, int]]:
    """(YYYYMMDD, d0 seconds) of each day of 'D' or 'FIRST-LAST'; Refused for a bad range."""
    parts = text.split("-")
    if len(parts) > 2:
        raise Refused(f"days {text!r} is not YYYYMMDD or FIRST-LAST")
    first, last = day_start(parts[0]), day_start(parts[-1])
    if first > last:
        raise Refused(f"days {text!r}: first day after last")
    return list(zip(day_names(first, last), range(first, last + 1, DAY_SECS), strict=True))


def check_inputs(args: argparse.Namespace) -> tuple[Path, list[str], list[tuple[int, int]]]:
    """Refuse a kind without reader, a missing root, an unknown coin or bad days; return root, coins, days."""
    if args.kind not in READERS:
        raise Refused(f"--kind {args.kind}: its reader is not built yet")
    root: Path = args.root
    if not root.is_dir():
        raise Refused(f"root {root} missing")
    coins = [c.strip() for c in str(args.coins).split(",") if c.strip()]
    unknown = [c for c in coins if not (root / f"coin={c}").is_dir()]
    if unknown or not coins:
        raise Refused(f"unknown coin(s) {unknown or args.coins!r} under {root}")
    return root, coins, parse_days(str(args.days))
