"""perf_report V0.1: quantstats metrics and the monthly table of a trade table or a daily return series.

Usage: python -B src/perf_report.py --input TABLE.parquet --kind trades|daily --time COL --ret COL [--coin COL]
       --guard GUARD_V9G.py [--gross [--round-trip FRACTION] [--round-trip-coin COIN=FRACTION ...]]
       [--cost-buy COL --cost-sell COL] --out OUT_DIR
Writes OUT_DIR/metrics.parquet, OUT_DIR/monthly.parquet and one receipt through the lab's receipt tool.
Exit 0 = written; 2 = refused (bad column, empty table, a day the guard disallows, a row from the cut-off on,
several trades on one day, quantstats refused); the refused run writes only a FAIL receipt.
"""
import argparse
import datetime
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import quantstats as qs

CHECK = "perf_report"
METRICS_FILE = "metrics.parquet"
MONTHLY_FILE = "monthly.parquet"
# guard_v9g takes ALLOWED_CD and check() from guard_v8 unchanged; importing guard_v9g itself writes an open log
# beside the guard, which the test sandbox refuses, so the check is run from guard_v8 found in the folder of the
# --guard path (lab ruling perf_report_1, item 1); with no guard_v8 there, the given module itself is run.
GUARD_V8 = "guard_v8"
CUTOFF_S = 1_780_272_000  # R12: unix seconds of the cut-off day's first second, UTC
ROUND_TRIP = 0.0017  # decisions.toml: measured round trip of every coin not named (--round-trip default)
COST_PER_10K = 10_000.0  # decisions.toml: (cost to buy + cost to sell) / 10000
PERIODS = 365  # decisions.toml quantstats settings
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
RECEIPT_PARTS = ("testlab", "tools", "receipt", "src", "receipt.py")
TS = pa.timestamp("s", tz="UTC")
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
PASS_LINE = "PASS when both parquet files are written (answers.toml receipt_fields)"
GUARD_CODE = (
    "import json, sys\n"
    "sys.path.insert(0, sys.argv[1])\n"
    "g = __import__(sys.argv[2])\n"
    "for coin, day in json.loads(sys.argv[3]):\n"
    "    g.check(day, 'perf_report', coin)\n"
)


class Refused(Exception):
    """A run the contract refuses: exit 2, no data file, a FAIL receipt."""


def parse(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog=CHECK)
    p.add_argument("--input", required=True)
    p.add_argument("--kind", required=True, choices=["trades", "daily"])
    p.add_argument("--time", required=True)
    p.add_argument("--ret", required=True)
    p.add_argument("--coin")
    p.add_argument("--guard", required=True)
    p.add_argument("--gross", action="store_true")
    p.add_argument("--round-trip", type=float, default=ROUND_TRIP)
    p.add_argument("--round-trip-coin", action="append", default=[])
    p.add_argument("--cost-buy")
    p.add_argument("--cost-sell")
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    if (a.cost_buy is None) != (a.cost_sell is None):
        p.error("--cost-buy and --cost-sell go together")
    a.per_coin = {}
    for item in a.round_trip_coin:
        coin, sep, frac = item.partition("=")
        try:
            a.per_coin[coin.strip()] = float(frac)
        except ValueError:
            p.error(f"--round-trip-coin wants COIN=FRACTION, got {item!r}")
        if not sep or not coin.strip():
            p.error(f"--round-trip-coin wants COIN=FRACTION, got {item!r}")
    return a


def wanted_columns(a: argparse.Namespace) -> list[str]:
    cols = [a.time, a.ret]
    for c in (a.coin, a.cost_buy, a.cost_sell):
        if c is not None:
            cols.append(c)
    return list(dict.fromkeys(cols))


def load_named(a: argparse.Namespace) -> pa.Table:
    pf = pq.ParquetFile(a.input)
    have = set(pf.schema_arrow.names)
    cols = wanted_columns(a)
    missing = [c for c in cols if c not in have]
    if missing:
        raise Refused(f"named column(s) not in the table: {missing}")
    tab = pf.read(columns=cols)
    if tab.num_rows == 0:
        raise Refused("the table has no row")
    return tab


def utc_day(v: object) -> datetime.date:
    """The UTC calendar day of a date, a timestamp or int unix seconds."""
    if isinstance(v, datetime.datetime):
        if v.tzinfo is not None:
            v = v.astimezone(datetime.timezone.utc)
        return v.date()
    if isinstance(v, datetime.date):
        return v
    if isinstance(v, int):
        return datetime.datetime.fromtimestamp(v, tz=datetime.timezone.utc).date()
    raise Refused(f"time value {v!r} is not a date, a timestamp or unix seconds")


def numbers(tab: pa.Table, col: str) -> list[float]:
    vals = tab.column(col).to_pylist()
    if any(not isinstance(x, (int, float)) or isinstance(x, bool) for x in vals):
        raise Refused(f"column {col} holds an empty or non-numeric value")
    return [float(x) for x in vals]


def cost_of(a: argparse.Namespace, tab: pa.Table, coins: list[str]) -> list[float]:
    """decisions.toml: a cost only when the caller asks."""
    n = tab.num_rows
    if a.cost_buy is not None and a.cost_sell is not None:
        buy, sell = numbers(tab, a.cost_buy), numbers(tab, a.cost_sell)
        return [(b + s) / COST_PER_10K for b, s in zip(buy, sell, strict=True)]
    if a.gross:
        if not coins:
            raise Refused("--gross needs --coin: the round trip depends on the coin")
        return [a.per_coin.get(c, a.round_trip) for c in coins]
    return [0.0] * n


def rows_of(a: argparse.Namespace, tab: pa.Table) -> tuple[list[datetime.date], list[float], list[str]]:
    days = [utc_day(v) for v in tab.column(a.time).to_pylist()]
    rets = numbers(tab, a.ret)
    coins = [str(c) for c in tab.column(a.coin).to_pylist()] if a.coin is not None else []
    cost = cost_of(a, tab, coins)
    net = [r - c for r, c in zip(rets, cost, strict=True)]
    return days, net, coins


def check_cutoff(days: list[datetime.date]) -> None:
    cut = datetime.datetime.fromtimestamp(CUTOFF_S, tz=datetime.timezone.utc).date()
    late = sorted({d for d in days if d >= cut})
    if late:
        raise Refused(f"{len(late)} day(s) on or after the cut-off: nothing from that day on is read (R12)")


def guard_module(guard: str) -> tuple[Path, str]:
    """The folder and module name of the guard given by --guard (guard_v8 beside it when there)."""
    p = Path(guard)
    if not p.is_file():
        raise Refused(f"--guard {guard} is not a file")
    folder = p.resolve().parent
    if (folder / f"{GUARD_V8}.py").is_file():
        return folder, GUARD_V8
    return folder, p.stem


def run_guard(guard: str, days: list[datetime.date], coins: list[str]) -> None:
    """Hand every coin-day (or day, with no coin) to the guard at --guard, run as its own command."""
    folder, module = guard_module(guard)
    if coins:
        pairs = sorted({(c, d.isoformat()) for c, d in zip(coins, days, strict=True)})
    else:
        pairs = sorted({(None, d.isoformat()) for d in days}, key=lambda x: x[1])
    r = subprocess.run([sys.executable, "-B", "-c", GUARD_CODE, str(folder), module, json.dumps(pairs)],
                       capture_output=True, text=True, timeout=120, check=False)
    if r.returncode != 0:
        tail = (r.stderr.strip().splitlines() or ["no message"])[-1]
        raise Refused(f"the guard refused a day: {tail}")


def daily_series(days: list[datetime.date], rets: list[float], kind: str) -> pd.Series:
    """decisions.toml: a trade counts on the UTC day of its entry; no zero days are added."""
    if len(set(days)) != len(days):
        what = "trades" if kind == "trades" else "rows"
        raise Refused(f"several {what} on one UTC day: how they combine is open for the judge (ARCHITECTURE.md 19)")
    order = sorted(range(len(days)), key=lambda i: days[i])
    idx = pd.DatetimeIndex([pd.Timestamp(days[i]) for i in order])
    return pd.Series([rets[i] for i in order], index=idx, dtype=float)


def metrics_table(s: pd.Series) -> pa.Table:
    vals = [
        ("sharpe", qs.stats.sharpe(s, rf=0.0, periods=PERIODS, annualize=True)),
        ("max_drawdown", qs.stats.max_drawdown(s)),
        ("win_rate", qs.stats.win_rate(s)),
        ("worst_day", qs.stats.worst(s)),
        ("worst_week", qs.stats.worst(s, aggregate="week")),
    ]
    return pa.table({"metric": pa.array([k for k, _ in vals], type=pa.string()),
                     "value": pa.array([float(v) for _, v in vals], type=pa.float64()),
                     "n_days": pa.array([len(s)] * len(vals), type=pa.int64())})


def month_cell(mr: pd.DataFrame, year: int, month: int) -> float:
    row = next(ix for ix in mr.index if str(ix)[:4] == str(year))
    col = next(cx for cx in mr.columns if str(cx).upper()[:3] == MONTHS[month - 1])
    return float(mr.loc[row, col])


def monthly_table(s: pd.Series) -> pa.Table:
    mr = qs.stats.monthly_returns(s)
    idx = pd.DatetimeIndex(s.index)
    covered = sorted({(int(y), int(m)) for y, m in zip(idx.year.tolist(), idx.month.tolist(), strict=True)})
    return pa.table({"year": pa.array([y for y, _ in covered], type=pa.int64()),
                     "month": pa.array([m for _, m in covered], type=pa.int64()),
                     "ret": pa.array([month_cell(mr, y, m) for y, m in covered], type=pa.float64())})


def sha16_file(p: Path) -> str:
    try:
        return hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    except OSError:
        return hashlib.sha256(str(p).encode()).hexdigest()[:16]


def receipt_tool() -> Path:
    """The lab's receipt tool: searched in the folders above this code and the working folder (never a fixed depth)."""
    here = Path(__file__).resolve()
    for base in [*here.parents, Path.cwd(), *Path.cwd().parents]:
        cand = base.joinpath(*RECEIPT_PARTS)
        if cand.is_file():
            return cand
    raise FileNotFoundError("the receipt tool testlab/tools/receipt was not found")


def write_receipt(out: Path, inp: Path, started: float, result: str, counts: tuple[int, int, int]) -> None:
    start = datetime.datetime.fromtimestamp(int(started), tz=datetime.timezone.utc)
    row = {"tool": [CHECK], "tool_fp": [sha16_file(Path(__file__))], "check": [CHECK], "input_fp": [sha16_file(inp)],
           "pass_line": [PASS_LINE], "pass_line_utc": [start], "started_utc": [start], "result": [result],
           "n_cases": [counts[0]], "n_pass": [counts[1]], "n_fail": [counts[2]],
           "run_s": [round(time.time() - started, 3)]}
    tmp = Path(tempfile.mkdtemp(prefix="perf_report_draft_"))
    try:
        draft = tmp / "draft.parquet"
        pq.write_table(pa.table(row, schema=DRAFT_SCHEMA), draft)
        r = subprocess.run([sys.executable, "-B", str(receipt_tool()), str(draft), str(out)],
                           capture_output=True, text=True, timeout=120, check=False)
        if r.returncode != 0:
            raise RuntimeError(f"the receipt tool failed: {r.stderr.strip()}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def compute(a: argparse.Namespace) -> tuple[pa.Table, pa.Table, tuple[int, int, int]]:
    tab = load_named(a)
    days, rets, coins = rows_of(a, tab)
    check_cutoff(days)
    run_guard(a.guard, days, coins)
    s = daily_series(days, rets, a.kind)
    try:
        met, mon = metrics_table(s), monthly_table(s)
    except (ValueError, ZeroDivisionError, KeyError, StopIteration) as e:
        raise Refused(f"quantstats refused the series: {e}") from e
    n = len(s)
    n_pass = int((s > 0).sum())
    return met, mon, (n, n_pass, n - n_pass)


def main(argv: list[str]) -> int:
    started = time.time()
    a = parse(argv)
    out, inp = Path(a.out), Path(a.input)
    try:
        met, mon, counts = compute(a)
    except (Refused, OSError, pa.ArrowException) as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        write_receipt(out, inp, started, "FAIL", (0, 0, 0))
        return 2
    pq.write_table(met, out / METRICS_FILE)
    pq.write_table(mon, out / MONTHLY_FILE)
    write_receipt(out, inp, started, "PASS", counts)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
