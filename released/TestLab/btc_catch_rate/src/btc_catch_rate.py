"""btc_catch_rate: trades made (aggTrade) and caught (trade) in one sealed recorder hour, as one printed line.

Inputs (answers.toml input): ROOT/day=DAY/aggTrade/hour=HH.parquet (symbol, a, f, l), ROOT/day=DAY/trade/hour=HH.parquet
(symbol, t), the seal mark ROOT/day=DAY/SEALED_DAYHH.ok (existence only), and with --late the hour's
hour=HH.late_by_STAMP.parquet files on both sides. Nothing else is read and no file is written.
Output (answers.toml output_row): one line on stdout,
    DAY HOUR made=N caught=N missed=N pct=X.X late=yes|no late_files=K   (exit 0)
or one "unknown: ..." line with no number: exit 2 for a bad argument, an unsealed hour, a missing file or no aggregates of
the symbol; exit 3 for an aggregate id repeated with a different f or l (design steps 2, 3, 5; ruling btc_catch_rate_2).
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

AGG_COLUMNS = ["symbol", "a", "f", "l"]
TRADE_COLUMNS = ["symbol", "t"]
AGG_DIR = "aggTrade"
TRADE_DIR = "trade"


class Unknown(Exception):
    """A refusal: the line to print (it starts with 'unknown: ') and the exit code."""

    def __init__(self, line: str, code: int) -> None:
        super().__init__(line)
        self.line = line
        self.code = code


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """Read --root, --symbol, DAY, HOUR and --late from argv (answers.toml command). Day and hour stay text here."""
    parser = argparse.ArgumentParser(description="Trades made and caught in one sealed recorder hour.")
    parser.add_argument("--root", required=True, help="the recorder's sealed folder")
    parser.add_argument("--symbol", required=True, help="the symbol, as stored in the files")
    parser.add_argument("--late", action="store_true", help="also read the hour's late files, on both sides")
    parser.add_argument("day", help="UTC day, YYYYMMDD")
    parser.add_argument("hour", help="UTC hour, 0-23")
    return parser.parse_args(argv)


def check_day(day: str) -> str:
    """Return the day when it is a real calendar day written YYYYMMDD; else refuse with exit 2 (ask Input)."""
    if len(day) != 8 or not day.isdigit():
        raise Unknown(f"unknown: bad argument day {day}", 2)
    text = f"{day[:4]}-{day[4:6]}-{day[6:]}"
    try:
        parsed = np.datetime64(text, "D")
    except ValueError:
        raise Unknown(f"unknown: bad argument day {day}", 2) from None
    if str(parsed) != text:
        raise Unknown(f"unknown: bad argument day {day}", 2)
    return day


def check_hour(hour: str) -> int:
    """Return the hour as int when it is 0-23 written in digits; else refuse with exit 2 (ask Input)."""
    if not hour.isdigit() or int(hour) > 23:
        raise Unknown(f"unknown: bad argument hour {hour}", 2)
    return int(hour)


def late_paths(folder: Path, hour: int) -> list[Path]:
    """The hour's late files in one stream folder (hour=HH.late_by_STAMP.parquet), sorted; never opened here."""
    return sorted(folder.glob(f"hour={hour:02d}.late_by_*.parquet"))


def read_symbol_rows(path: Path, columns: list[str], symbol: str) -> pa.Table:
    """Read only the needed columns of one parquet file and keep the rows of one symbol (R15b)."""
    table = pq.ParquetFile(str(path)).read(columns=columns)
    keep = pc.call_function("equal", [table.column("symbol").cast(pa.string()), pa.scalar(symbol, pa.string())])
    return table.filter(keep)


def ids(tables: list[pa.Table], column: str) -> np.ndarray:
    """One id column of several tables, as one int64 numpy array."""
    parts = [t.column(column).to_numpy().astype(np.int64) for t in tables]
    return np.concatenate(parts) if parts else np.array([], dtype=np.int64)


def unique_aggregates(a: np.ndarray, f: np.ndarray, last: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Keep each aggregate id once; return its (f, l) sorted by f. A repeated id with a different f or l: exit 3."""
    order = np.lexsort((last, f, a))
    a, f, last = a[order], f[order], last[order]
    repeat = np.zeros(len(a), dtype=bool)
    repeat[1:] = a[1:] == a[:-1]
    differs = repeat.copy()
    differs[1:] &= (f[1:] != f[:-1]) | (last[1:] != last[:-1])
    if differs.any():
        raise Unknown(f"unknown: aggregate {int(a[np.argmax(differs)])} differs between rows", 3)
    f, last = f[~repeat], last[~repeat]
    by_f = np.argsort(f, kind="stable")
    return f[by_f], last[by_f]


def made_count(f: np.ndarray, last: np.ndarray) -> int:
    """Trades made: the sum of l - f + 1 over the kept aggregates."""
    return int((last - f + 1).sum())


def caught_count(t: np.ndarray, f: np.ndarray, last: np.ndarray) -> int:
    """Unique trade ids inside some kept [f, l] (meaning 2). f sorted; the running max of l makes overlaps exact."""
    unique_t = np.unique(t)
    if len(f) == 0 or len(unique_t) == 0:
        return 0
    reach = np.maximum.accumulate(last)
    pos = np.searchsorted(f, unique_t, side="right") - 1
    inside = (pos >= 0) & (unique_t <= reach[np.clip(pos, 0, None)])
    return int(inside.sum())


def pct_of(made: int, caught: int) -> str:
    """100 * caught / made with one decimal (meaning 4)."""
    return f"{100 * caught / made:.1f}"


def format_line(day: str, hour: int, made: int, caught: int, late: bool, late_files: int) -> str:
    """The one output line (design step 6)."""
    return (
        f"{day} {hour} made={made} caught={caught} missed={made - caught} pct={pct_of(made, caught)} "
        f"late={'yes' if late else 'no'} late_files={late_files}"
    )


def count_hour(args: argparse.Namespace) -> str:
    """Gate, read and count one sealed hour; return the line or raise Unknown."""
    day = check_day(args.day)
    hour = check_hour(args.hour)
    folder = Path(args.root) / f"day={day}"
    if not (folder / f"SEALED_{day}{hour:02d}.ok").exists():
        raise Unknown("unknown: hour not sealed", 2)
    agg_path = folder / AGG_DIR / f"hour={hour:02d}.parquet"
    trade_path = folder / TRADE_DIR / f"hour={hour:02d}.parquet"
    for path in (agg_path, trade_path):
        if not path.exists():
            raise Unknown(f"unknown: missing {path}", 2)
    agg_late = late_paths(folder / AGG_DIR, hour)
    agg_files = [agg_path, *agg_late] if args.late else [agg_path]
    trade_files = [trade_path, *late_paths(folder / TRADE_DIR, hour)] if args.late else [trade_path]
    aggs = [read_symbol_rows(p, AGG_COLUMNS, args.symbol) for p in agg_files]
    f, last = unique_aggregates(ids(aggs, "a"), ids(aggs, "f"), ids(aggs, "l"))
    made = made_count(f, last)
    if made == 0:
        raise Unknown(f"unknown: no {args.symbol} aggregates in the hour", 2)
    trades = [read_symbol_rows(p, TRADE_COLUMNS, args.symbol) for p in trade_files]
    caught = caught_count(ids(trades, "t"), f, last)
    return format_line(day, hour, made, caught, args.late, len(agg_late))


def main(argv: list[str] | None = None) -> int:
    """Print one line for one sealed hour; return 0, or 2 or 3 with an unknown line (design steps 2-6)."""
    args = parse_args(argv)
    try:
        line = count_hour(args)
    except Unknown as stop:
        print(stop.line)
        return stop.code
    print(line)
    return 0


if __name__ == "__main__":  # pragma: no cover: the tests call main in-process; the speed test runs this as a command
    sys.exit(main())
