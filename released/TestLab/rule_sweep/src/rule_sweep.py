"""rule_sweep V0.1: each trade's path and each rule's result after costs, for a grid of entry signals and exit shapes.

Usage: python -B src/rule_sweep.py --prices PRICES.parquet --rules RULES.parquet --price-col COL
       --guard GUARD_V9G.py --out OUT_DIR [--round-trip FRACTION] [--round-trip-coin COIN=FRACTION ...]
       [--cost-from-table]
A thin wrapper on vectorbt Portfolio.from_signals (tp_stop, sl_stop); the time limit is an exit signal placed at
entry + time_limit_min for each trade that is still open there (decisions D3). Every rule runs long and short (D2).
Writes OUT_DIR/trades.parquet, OUT_DIR/rules.parquet, a draft and one receipt through the lab's receipt tool.
Exit 0 = done; 2 = bad input or a disallowed coin-day (nothing written); 3 = an output name taken or the receipt
tool failed.
"""
import argparse
import datetime
import hashlib
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import vectorbt as vbt

UTC = datetime.timezone.utc
TOOL = "rule_sweep"
TRADES = "trades.parquet"
RULES = "rules.parquet"
DRAFT = "draft_of_receipt.parquet"
PASS_LINE = "n_pass = trades with net_after_cost above 0 (decisions D6)"
GUARD_LIST_NAME = "ALLOWED_DAYS.parquet"  # decisions D8: guard_v9g's own list, in the folder of --guard
CUTOFF_DAY = (datetime.date(2026, 6, 1) - datetime.date(1970, 1, 1)).days  # decisions D7
COST = 0.0017  # decisions D4: measured round trip, the --round-trip default (ruling rule_sweep_1)
COST_BUY, COST_SELL = "cost_buy_10k", "cost_sell_10k"  # decisions D4: the table's per-minute cost of 10k
TEN_K = 10_000.0
RULE_COLS = ("rule_id", "entry_reading", "entry_op", "entry_level", "target_pct", "stop_pct", "time_limit_min")
OPS = (">=", "<=")
SIDES = (("long", 1, "longonly"), ("short", -1, "shortonly"))
RECEIPT_TS = pa.timestamp("s", tz="UTC")
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", RECEIPT_TS), ("started_utc", RECEIPT_TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
RULES_SCHEMA = pa.schema([("rule_id", pa.string()), ("side", pa.string()), ("trades", pa.int64()),
                          ("win_rate", pa.float64()), ("net_per_trade", pa.float64())])


class Refused(Exception):
    """Bad input or a disallowed coin-day: exit 2, nothing written."""


class ToolFailed(Exception):
    """An output name taken or the receipt tool failed: exit 3."""


# ---------- arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog=TOOL)
    p.add_argument("--prices", required=True)
    p.add_argument("--rules", required=True)
    p.add_argument("--price-col", required=True)
    p.add_argument("--guard", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--round-trip", type=float, default=COST)
    p.add_argument("--round-trip-coin", action="append", default=[], type=coin_cost)
    p.add_argument("--cost-from-table", action="store_true")
    return p.parse_args(argv)


def coin_cost(pair: str) -> tuple[str, float]:
    """D4 (ruling rule_sweep_1): one --round-trip-coin COIN=FRACTION; a text with no number after '=' is refused by
    argparse with exit 2."""
    coin, _, frac = pair.partition("=")
    return coin, float(frac)


# ---------- readers ----------

def read_rules(path: Path) -> pd.DataFrame:
    """RULES.parquet with the columns the tool needs, sorted by rule_id; a side column is not used (D2)."""
    try:
        with pq.ParquetFile(str(path)) as pf:
            missing = [c for c in RULE_COLS if c not in pf.schema_arrow.names]
            if missing:
                raise Refused(f"rules table lacks {missing}")
            df = pf.read(columns=list(RULE_COLS)).to_pandas()
    except (OSError, pa.ArrowException) as exc:
        raise Refused(f"cannot read rules: {exc}") from exc
    bad = sorted(set(df["entry_op"].astype(str)) - set(OPS))
    if bad:
        raise Refused(f"entry_op must be one of {OPS}, got {bad}")
    df["rule_id"] = df["rule_id"].astype(str)
    return df.sort_values("rule_id", kind="stable").reset_index(drop=True)


def read_prices(path: Path, price_col: str, readings: list[str], with_cost: bool) -> pa.Table:
    """The needed columns of PRICES.parquet, sorted by coin and t (so input row order changes nothing)."""
    need = ["coin", "t", price_col, *readings, *((COST_BUY, COST_SELL) if with_cost else ())]
    need = list(dict.fromkeys(need))
    try:
        with pq.ParquetFile(str(path)) as pf:
            missing = [c for c in need if c not in pf.schema_arrow.names]
            if missing:
                raise Refused(f"prices table lacks {missing}")
            tab = pf.read(columns=need)
    except (OSError, pa.ArrowException) as exc:
        raise Refused(f"cannot read prices: {exc}") from exc
    return tab.sort_by([("coin", "ascending"), ("t", "ascending")])


def epoch_seconds(col: pd.Series) -> np.ndarray:
    """Minute ends as int64 unix seconds, from a timestamp column or int64 seconds as stored."""
    if pd.api.types.is_integer_dtype(col):
        return col.to_numpy(dtype=np.int64)
    ts = pd.to_datetime(col, utc=True)
    return ((ts - pd.Timestamp(0, tz="UTC")) // pd.Timedelta(seconds=1)).to_numpy(dtype=np.int64)


def read_guard_list(guard: Path) -> set[tuple[str, int]]:
    """(coin, epoch day) pairs of the ALLOWED_DAYS.parquet in the folder of --guard (D8); missing or unreadable is a
    refusal."""
    path = guard.parent / GUARD_LIST_NAME
    try:
        df = pq.ParquetFile(str(path)).read(columns=["coin", "day"]).to_pandas()
    except (OSError, pa.ArrowException, KeyError) as exc:
        raise Refused(f"cannot read the guard's allowed days {path}: {exc}") from exc
    days = pd.to_datetime(df["day"].astype(str), utc=True)
    nums = (days - pd.Timestamp(0, tz="UTC")) // pd.Timedelta(days=1)
    return set(zip(df["coin"].astype(str), nums.astype(int), strict=True))


# ---------- checks ----------

def refuse_days(coins: np.ndarray, secs: np.ndarray, allowed: set[tuple[str, int]]) -> None:
    """Every row's coin-day (day of t - 1 s, D9) must be in the guard's list and before the cutoff (D7)."""
    days = (secs - 1) // 86400
    for coin, day in sorted(set(zip(coins.tolist(), days.tolist(), strict=True))):
        when = datetime.date(1970, 1, 1) + datetime.timedelta(days=int(day))
        if day >= CUTOFF_DAY:
            raise Refused(f"row on {coin} {when}: on or after the cutoff")
        if (coin, day) not in allowed:
            raise Refused(f"row on {coin} {when}: not an allowed coin-day of the guard")


# ---------- compute ----------

def entries(reading: np.ndarray, op: str, level: float) -> np.ndarray:
    """D1: minutes where the reading compared with the level holds; an empty reading never enters."""
    with np.errstate(invalid="ignore"):
        hit = reading >= level if op == ">=" else reading <= level
    return np.asarray(hit & np.isfinite(reading), dtype=bool)


def run_vbt(close: pd.Series, enter: np.ndarray, exits: np.ndarray, rl: dict[str, Any],
            direction: str) -> list[tuple[int, int, float, float, bool]]:
    """One vectorbt run: (entry index, exit index, entry price, exit price, still open) per trade, by entry."""
    idx = close.index
    pf: Any = vbt.Portfolio.from_signals(
        close, pd.Series(enter, index=idx), pd.Series(exits, index=idx), tp_stop=float(rl["target_pct"]),
        sl_stop=float(rl["stop_pct"]), direction=direction, freq="1min", upon_long_conflict="exit",
        upon_short_conflict="exit")
    recs = pf.trades.records_readable
    ent = idx.get_indexer(pd.DatetimeIndex(recs["Entry Timestamp"]))
    ext = idx.get_indexer(pd.DatetimeIndex(recs["Exit Timestamp"]))
    rows = [(int(a), int(b), float(p), float(q), str(s) == "Open") for a, b, p, q, s in
            zip(ent, ext, recs["Avg Entry Price"], recs["Avg Exit Price"], recs["Status"], strict=True)]
    return sorted(rows)


def trades_with_limit(close: pd.Series, enter: np.ndarray, rl: dict[str, Any],
                      direction: str) -> list[tuple[int, int, float, float, bool]]:
    """D3: vectorbt's trades, each ended at entry + time_limit_min when still open there; the earliest trade that
    outlives its limit gets an exit signal at its limit minute and vectorbt runs again."""
    limit = int(rl["time_limit_min"])
    exits = np.zeros(len(close), dtype=bool)
    while True:
        recs = run_vbt(close, enter, exits, rl, direction)
        late = next((r for r in recs if r[1] - r[0] > limit or (r[4] and r[1] - r[0] == limit)), None)
        if late is None:
            return recs
        exits[late[0] + limit] = True


def reached(px: np.ndarray, i: int, k: np.ndarray | int, sign: int, pct: float) -> Any:
    """Whether the price at k is pct or more in the trade's favour from the entry price."""
    if sign > 0:
        return px[k] >= px[i] * (1 + pct)
    return px[k] <= px[i] * (1 - pct)


def first_ended(px: np.ndarray, tr: tuple[int, int, float, float, bool], sign: int, rl: dict[str, Any]) -> str:
    """Which ended the trade: target, stop, time_limit, or open when the data ended first."""
    i, j, _, _, is_open = tr
    if is_open:
        return "open"
    if reached(px, i, j, sign, float(rl["target_pct"])):
        return "target"
    if reached(px, i, j, -sign, float(rl["stop_pct"])):
        return "stop"
    if j - i == int(rl["time_limit_min"]):
        return "time_limit"
    return "target" if sign * (px[j] / px[i] - 1) > 0 else "stop"


def trade_path(px: np.ndarray, i: int, j: int, sign: int, tp: float) -> tuple[float, float, int | None]:
    """D3: worst move against, best move for (fractions of the entry price, minutes i+1..j) and minutes to target."""
    if j <= i:
        return 0.0, 0.0, None
    moves = sign * (px[i + 1:j + 1] / px[i] - 1)
    hit = np.flatnonzero(reached(px, i, np.arange(i + 1, j + 1), sign, tp))
    to_target = int(hit[0]) + 1 if hit.size else None
    return min(0.0, float(moves.min())), max(0.0, float(moves.max())), to_target


def trade_cost(round_trip: float, i: int, j: int, cost_cols: tuple[np.ndarray, np.ndarray] | None) -> float:
    """D4: the coin's round trip, or the table's cost to buy 10k at entry plus to sell 10k at exit, over 10k."""
    if cost_cols is not None:
        return float(cost_cols[0][i] + cost_cols[1][j]) / TEN_K
    return round_trip


def coin_rows(coin: str, sub: pa.Table, start: int, rules: pd.DataFrame, price_col: str,
              with_cost: bool, round_trip: float) -> list[dict[str, Any]]:
    """Every trade of every rule and side on one coin's minutes; 'row' is the index in the sorted prices table."""
    secs = epoch_seconds(sub.column("t").to_pandas())
    idx = pd.DatetimeIndex(pd.to_datetime(secs, unit="s", utc=True))
    px = np.asarray(sub.column(price_col).to_numpy(zero_copy_only=False), dtype=float)
    close = pd.Series(px, index=idx)
    cum = np.concatenate([[0.0], np.cumsum(px[1:] / px[:-1] - 1)])  # one-minute moves, summed (D5)
    cost_cols = None
    if with_cost:
        cost_cols = tuple(np.asarray(sub.column(c).to_numpy(zero_copy_only=False), dtype=float)
                          for c in (COST_BUY, COST_SELL))
    out = []
    for rl in rules.to_dict("records"):
        reading = np.asarray(sub.column(rl["entry_reading"]).to_numpy(zero_copy_only=False), dtype=float)
        enter = entries(reading, str(rl["entry_op"]), float(rl["entry_level"]))
        if not enter.any():
            continue
        for side, sign, direction in SIDES:
            for tr in trades_with_limit(close, enter, rl, direction):
                i, j = tr[0], tr[1]
                worst, best, to_target = trade_path(px, i, j, sign, float(rl["target_pct"]))
                net = sign * (cum[j] - cum[i]) - trade_cost(round_trip, i, j, cost_cols)  # type: ignore[arg-type]
                out.append({"rule_id": rl["rule_id"], "coin": coin, "side": side, "entry_row": start + i,
                            "exit_row": start + j, "entry_price": tr[2], "exit_price": tr[3], "worst_against": worst,
                            "best_for": best, "time_to_target_min": to_target,
                            "first": first_ended(px, tr, sign, rl), "net_after_cost": float(net)})
    return out


def trades_table(rows: list[dict[str, Any]], prices: pa.Table) -> pa.Table:
    """trades.parquet in its column order, entry_t and exit_t in the input t type, sorted by the key."""
    t = prices.column("t")
    tab = pa.table({
        "rule_id": pa.array([r["rule_id"] for r in rows], type=pa.string()),
        "coin": pa.array([r["coin"] for r in rows], type=pa.string()),
        "side": pa.array([r["side"] for r in rows], type=pa.string()),
        "entry_t": t.take(pa.array([r["entry_row"] for r in rows], type=pa.int64())),
        "exit_t": t.take(pa.array([r["exit_row"] for r in rows], type=pa.int64())),
        "entry_price": pa.array([r["entry_price"] for r in rows], type=pa.float64()),
        "exit_price": pa.array([r["exit_price"] for r in rows], type=pa.float64()),
        "worst_against": pa.array([r["worst_against"] for r in rows], type=pa.float64()),
        "best_for": pa.array([r["best_for"] for r in rows], type=pa.float64()),
        "time_to_target_min": pa.array([r["time_to_target_min"] for r in rows], type=pa.int64()),
        "first": pa.array([r["first"] for r in rows], type=pa.string()),
        "net_after_cost": pa.array([r["net_after_cost"] for r in rows], type=pa.float64()),
    })
    keys = ("rule_id", "side", "coin", "entry_t")
    return tab.sort_by([(k, "ascending") for k in keys])


def rule_summary(rules: pd.DataFrame, rows: list[dict[str, Any]]) -> pa.Table:
    """One row per rule and side: trades, win_rate (D6) and net_per_trade; empty, never 0, with no trade."""
    out = []
    for rid in rules["rule_id"].tolist():
        for side, _, _ in SIDES:
            nets = [r["net_after_cost"] for r in rows if r["rule_id"] == rid and r["side"] == side]
            n = len(nets)
            out.append({"rule_id": rid, "side": side, "trades": n,
                        "win_rate": sum(x > 0 for x in nets) / n if n else None,
                        "net_per_trade": sum(nets) / n if n else None})
    return pa.Table.from_pylist(out, schema=RULES_SCHEMA)


# ---------- writers ----------

def write_new(table: pa.Table, path: Path) -> None:
    """Exclusive create: never replaces a file."""
    with path.open("xb") as fh:
        pq.write_table(table, fh)


def fingerprint(path: Path) -> str:
    """sha16: the first 16 hex of the sha256 of a file's bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def find_lab_tool(name: str) -> Path:
    """A sibling lab tool's src/<name>.py, searched above this code and above the working folder, nearest first."""
    starts = (Path(__file__).parent.resolve(), Path.cwd().resolve())
    tried = [base.joinpath(*layout, name, "src", f"{name}.py")
             for start in starts for base in (start, *start.parents) for layout in LAB_LAYOUTS]
    found = next((p for p in tried if p.is_file()), None)
    if found is None:
        raise ToolFailed(f"lab tool {name} not found above {starts[0]} or {starts[1]}")
    return found


def write_receipt(out: Path, counts: tuple[int, int], fps: tuple[str, str], started: datetime.datetime,
                  run_s: float) -> str:
    """The one-row draft in OUT_DIR, then the receipt tool run as its own command (C9)."""
    n_cases, n_pass = counts
    row = {"tool": TOOL, "tool_fp": fps[0], "check": TOOL, "input_fp": fps[1], "pass_line": PASS_LINE,
           "pass_line_utc": started, "started_utc": started, "result": "PASS", "n_cases": n_cases,
           "n_pass": n_pass, "n_fail": n_cases - n_pass, "run_s": run_s}
    write_new(pa.Table.from_pylist([row], schema=DRAFT_SCHEMA), out / DRAFT)
    cmd = [sys.executable, "-B", str(find_lab_tool("receipt")), str(out / DRAFT), str(out)]
    done = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise ToolFailed(f"receipt tool exit {done.returncode}: {done.stderr.strip()}")
    return done.stdout


def refuse(code: int, why: str) -> int:
    sys.stderr.write(f"REFUSED: {why}\n")
    return code


# ---------- entry ----------

def load(args: argparse.Namespace) -> tuple[pd.DataFrame, pa.Table]:
    """Rules and prices read and checked; any refusal comes before a vectorbt run or a write."""
    out = Path(args.out)
    if not out.is_dir():
        raise Refused(f"OUT_DIR is not a folder: {out}")
    rules = read_rules(Path(args.rules))
    readings = sorted(set(rules["entry_reading"].astype(str)))
    prices = read_prices(Path(args.prices), args.price_col, readings, args.cost_from_table)
    coins = np.asarray(prices.column("coin").to_pandas().astype(str))
    refuse_days(coins, epoch_seconds(prices.column("t").to_pandas()), read_guard_list(Path(args.guard)))
    return rules, prices


def main(argv: list[str] | None = None) -> int:
    started = datetime.datetime.now(UTC).replace(microsecond=0)
    clock = time.perf_counter()
    args = parse_args(sys.argv[1:] if argv is None else argv)
    out = Path(args.out)
    try:
        rules, prices = load(args)
    except Refused as exc:
        return refuse(2, str(exc))
    taken = [n for n in (TRADES, RULES, DRAFT) if (out / n).exists()]
    if taken:
        return refuse(3, f"OUT_DIR already holds {taken}")
    coins = prices.column("coin").to_pandas().astype(str).to_numpy()
    costs = dict(args.round_trip_coin)
    rows: list[dict[str, Any]] = []
    start = 0
    for coin in sorted(set(coins.tolist())):
        n = int((coins == coin).sum())
        rows += coin_rows(coin, prices.slice(start, n), start, rules, args.price_col, args.cost_from_table,
                          costs.get(coin, args.round_trip))
        start += n
    trades = trades_table(rows, prices)
    n_pass = sum(1 for r in rows if r["net_after_cost"] > 0)
    try:
        write_new(trades, out / TRADES)
        write_new(rule_summary(rules, rows), out / RULES)
        fps = (fingerprint(Path(__file__)), fingerprint(Path(args.prices)))
        done = write_receipt(out, (len(rows), n_pass), fps, started, time.perf_counter() - clock)
    except (ToolFailed, OSError) as exc:
        return refuse(3, str(exc))
    sys.stdout.write(str(out / TRADES) + "\n" + done)
    return 0


if __name__ == "__main__":
    sys.exit(main())
