"""cost_model V0.1: per trade each cost part and the total, one summary row per coin, on request the return after costs.

Usage: python -B src/cost_model.py --trades TRADES.parquet --cuts CUT_1.parquet [CUT_2.parquet ...] --taker-fee-pct F
       [--maker COL] [--horizon N [--net-cost fixed|book]] [--fixed-pct PCT] [--fixed-pct-coin COIN=PCT ...]
       --out OUT_DIR
Writes OUT_DIR/trades_cost.parquet, OUT_DIR/coin_summary.parquet and one receipt through the lab's receipt tool, run as
its own command. Exit 0 = done, 2 = a missing column or a wrong stored type, 3 = a minute_t at or after 1 Jun 2026
00:00Z (rule R12) or the receipt tool failed. A refused run writes no table, only a FAIL receipt.
Built to testlab/rulings/cost_model_1.md, cost_model_2.md and cost_model_5.md (no coin name in code); every number's source is in decisions.toml.
"""
import argparse
import datetime
import hashlib
import os
import subprocess
import sys
import time
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

UTC = datetime.timezone.utc
TS = pa.timestamp("s", tz="UTC")
CUTOFF_T = 1780272000  # 1 Jun 2026 00:00Z as unix seconds: nothing at or after it is read (ruling 1 point 2, R12)
FIXED_PCT = 0.17  # --fixed-pct default: measured taker round trip, percent of notional, once in full (owner choice 1)
MAKER_LEG_PCT = 0.015  # ask line 1: "maker legs at 0.015%", per leg (ruling 2 point 2)
LEGS = 2  # one trade row is a round trip, two legs (owner choice 1)
TOOL = "cost_model"
TRADES_OUT = "trades_cost.parquet"
SUMMARY_OUT = "coin_summary.parquet"
DRAFT = "draft_cost_model.parquet"
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
TRADE_TYPES = {"minute_t": pa.int64(), "side": pa.int8(), "size_usd": pa.float64()}
CUT_TYPES = {"minute_t": pa.int64(), "move_1m_pct": pa.float64(), "cost_buy_10k": pa.float64(),
             "cost_sell_10k": pa.float64()}
PARTS = ("fee_pct", "book_buy_bp", "book_sell_bp", "book_pct", "fixed_pct", "total_pct", "total_usd")
SUMMARY_SCHEMA = pa.schema([("coin", pa.string()), ("n_trades", pa.int64()), ("total_usd", pa.float64()),
                            ("total_net_pct", pa.float64()), ("mean_net_pct", pa.float64()),
                            ("n_net_above_0", pa.int64())])
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
PASS_LINE = f"every trade given a total_pct and no minute_t at or after {CUTOFF_T}"


class Refused(Exception):
    """A refused run: no table, a FAIL receipt, the exit code it carries."""

    def __init__(self, code: int, why: str) -> None:
        super().__init__(why)
        self.code = code


# ---------- L1 arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog=TOOL)
    p.add_argument("--trades", required=True)
    p.add_argument("--cuts", required=True, nargs="+")
    p.add_argument("--taker-fee-pct", type=float, required=True)
    p.add_argument("--maker", default=None)
    p.add_argument("--horizon", type=int, default=None, choices=range(1, 100000), metavar="N")
    p.add_argument("--net-cost", choices=("fixed", "book"), default="fixed")
    p.add_argument("--fixed-pct", type=float, default=FIXED_PCT)
    p.add_argument("--fixed-pct-coin", action="append", default=[], type=coin_pct, metavar="COIN=PCT")
    p.add_argument("--out", required=True)
    args = p.parse_args(argv)
    args.fixed_own = dict(args.fixed_pct_coin)
    return args


def coin_pct(text: str) -> tuple[str, float]:
    """COIN=PCT, one coin's own measured round trip in percent (ruling cost_model_5 point 1)."""
    coin, sep, pct = text.partition("=")
    if not sep or not coin:
        raise argparse.ArgumentTypeError(f"{text!r} is not COIN=PCT")
    try:
        return coin, float(pct)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"{text!r}: {pct!r} is not a number") from exc


def fixed_of(coin: str, args: argparse.Namespace) -> float:
    """The coin's --fixed-pct-coin value, else --fixed-pct."""
    return args.fixed_own.get(coin, args.fixed_pct)


# ---------- L2 readers ----------

def type_faults(schema: pa.Schema, want: dict, what: str) -> list[str]:
    """Each wanted column present with its stored type (never cast); coin any text type."""
    faults = [f"{what} has no column {c}" for c in [*want, "coin"] if c not in schema.names]
    faults += [f"{what} column {c} is {schema.field(c).type}, must be {t}"
               for c, t in want.items() if c in schema.names and schema.field(c).type != t]
    return faults


def load_columns(path: str, want: dict, what: str) -> tuple[pa.Table | None, list[str]]:
    """The named columns of one parquet, or the faults that refuse it."""
    with pq.ParquetFile(path) as pf:
        faults = type_faults(pf.schema_arrow, want, what)
        return (None if faults else pf.read(columns=["coin", *want])), faults


def file_fp(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


# ---------- L3 the cut-off ----------

def late_minutes(table: pa.Table | None) -> list[int]:
    return [] if table is None else [m for m in table.column("minute_t").to_pylist() if m >= CUTOFF_T]


# ---------- L4 compute ----------

def empty(v: float | None) -> bool:
    return v is None or v != v


def index_cuts(cuts: list[pa.Table]) -> tuple[dict, dict]:
    """(coin, minute_t) -> (cost_buy_10k, cost_sell_10k), and -> move_1m_pct; exact minutes only."""
    book: dict[tuple[str, int], tuple] = {}
    move: dict[tuple[str, int], float | None] = {}
    for cut in cuts:
        cols = [cut.column(c).to_pylist() for c in ("coin", "minute_t", "cost_buy_10k", "cost_sell_10k", "move_1m_pct")]
        for coin, m, b, s, mv in zip(*cols, strict=True):
            book[(str(coin), m)] = (b, s)
            move[(str(coin), m)] = mv
    return book, move


def trade_costs(coin: str, m: int, maker: bool, args: argparse.Namespace, book: dict) -> dict:
    """The cost parts of one round trip, percent of notional; a part that does not apply is None."""
    b, s = book.get((coin, m), (None, None))
    row: dict[str, Any] = dict.fromkeys(PARTS)
    if maker:
        row.update(leg="maker", source="maker", fee_pct=MAKER_LEG_PCT * LEGS)
    elif empty(b) or empty(s):
        row.update(leg="taker", source="fixed", fixed_pct=fixed_of(coin, args))
    else:
        row.update(leg="taker", source="book", fee_pct=args.taker_fee_pct, book_buy_bp=b, book_sell_bp=s, book_pct=(b + s) / 100)
    parts: list[float] = [v for v in (row["fee_pct"], row["book_pct"], row["fixed_pct"]) if v is not None]
    row["total_pct"] = sum(parts)
    return row


def forward_gross(coin: str, m: int, side: int, horizon: int, move: dict) -> float | None:
    """side x the sum of move_1m_pct over minute_t + 60 .. minute_t + 60N; None when any is missing or empty."""
    vals = [move.get((coin, m + 60 * k)) for k in range(1, horizon + 1)]
    known: list[float] = [v for v in vals if v is not None and v == v]
    return side * sum(known) if len(known) == horizon else None


def net_of(gross: float | None, coin: str, row: dict, args: argparse.Namespace) -> float | None:
    if gross is None or (args.net_cost == "book" and row["source"] == "fixed"):
        return None
    cost = row["total_pct"] if args.net_cost == "book" else fixed_of(coin, args)
    return gross - cost


def cost_rows(trades: pa.Table, args: argparse.Namespace, cuts: list[pa.Table]) -> list[dict]:
    book, move = index_cuts(cuts)
    coins = [str(c) for c in trades.column("coin").to_pylist()]
    mins = trades.column("minute_t").to_pylist()
    sides = trades.column("side").to_pylist()
    sizes = trades.column("size_usd").to_pylist()
    makers = trades.column(args.maker).to_pylist() if args.maker else [0] * trades.num_rows
    rows = []
    for coin, m, side, size, mk in zip(coins, mins, sides, sizes, makers, strict=True):
        row = trade_costs(coin, m, mk == 1, args, book)
        row["total_usd"] = row["total_pct"] / 100 * size
        if args.horizon:
            row["gross_pct"] = forward_gross(coin, m, side, args.horizon, move)
            row["net_pct"] = net_of(row["gross_pct"], coin, row, args)
        rows.append(row)
    return rows


def coin_summary(coins: list[str], rows: list[dict]) -> pa.Table:
    """One row per coin, sorted: n_trades, the sum of total_usd, and the nets of its rows (null when none)."""
    out = []
    for coin in sorted(set(coins)):
        mine = [r for c, r in zip(coins, rows, strict=True) if c == coin]
        nets: list[float] = [r["net_pct"] for r in mine if r.get("net_pct") is not None]
        total_net = sum(nets)
        out.append({"coin": coin, "n_trades": len(mine), "total_usd": sum(r["total_usd"] for r in mine),
                    "total_net_pct": total_net if nets else None,
                    "mean_net_pct": total_net / len(nets) if nets else None,
                    "n_net_above_0": sum(1 for v in nets if v > 0)})
    return pa.Table.from_pylist(out, schema=SUMMARY_SCHEMA)


def trades_table(trades: pa.Table, rows: list[dict], horizon: int | None) -> pa.Table:
    """row, the input columns as stored, leg, source, the parts (and gross_pct, net_pct with --horizon)."""
    cols: dict[str, pa.Array | pa.ChunkedArray] = {"row": pa.array(range(trades.num_rows), type=pa.int64())}
    for c in ("minute_t", "coin", "side", "size_usd"):
        cols[c] = trades.column(c)
    for c in ("leg", "source"):
        cols[c] = pa.array([r[c] for r in rows], type=pa.string())
    for c in [*PARTS, *(("gross_pct", "net_pct") if horizon else ())]:
        cols[c] = pa.array([r[c] for r in rows], type=pa.float64())
    return pa.table(cols)


# ---------- L5 writers ----------

def find_lab_tool(name: str) -> str:
    """A sibling lab tool's src/<name>.py, searched above this code and above the working folder, nearest first."""
    for start in (os.path.dirname(os.path.abspath(__file__)), os.getcwd()):
        base = start
        while os.path.dirname(base) != base:
            for layout in LAB_LAYOUTS:
                path = os.path.join(base, *layout, name, "src", f"{name}.py")
                if os.path.isfile(path):
                    return path
            base = os.path.dirname(base)
    raise Refused(3, f"lab tool {name} not found")  # pragma: no cover: the lab always holds the receipt tool


def write_receipt(row: dict, out: str) -> str:
    """The one-row draft, the receipt tool run as its own command, the draft removed; the receipt path."""
    draft = os.path.join(out, DRAFT)
    pq.write_table(pa.Table.from_pylist([row], schema=DRAFT_SCHEMA), draft)
    cmd = [sys.executable, "-B", find_lab_tool("receipt"), draft, out]
    done = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=120)
    os.remove(draft)
    if done.returncode != 0:  # pragma: no cover: the receipt tool refuses only a bad draft, which this code never makes
        raise Refused(3, f"receipt tool exit {done.returncode}: {done.stderr.strip()}")
    return done.stdout


# ---------- L6 entry ----------

def run(args: argparse.Namespace) -> tuple[int, int]:
    """Read, check, compute, write both tables; (n_cases, n_pass). Raises Refused before any table is written."""
    trades, faults = load_columns(args.trades, {**TRADE_TYPES, **({args.maker: pa.int8()} if args.maker else {})},
                                  "the trades")
    loaded = [load_columns(p, CUT_TYPES, f"cut {p}") for p in args.cuts]
    faults += [f for _, fs in loaded for f in fs]
    late = late_minutes(trades) + [m for t, _ in loaded for m in late_minutes(t)]
    if late:
        faults.append(f"minute_t {min(late)} is at or after {CUTOFF_T} (1 Jun 2026 00:00Z): nothing from then is read")
    n = 0 if trades is None else trades.num_rows
    if faults or trades is None:
        raise Refused(3 if late else 2, "; ".join(faults))
    rows = cost_rows(trades, args, [t for t, _ in loaded if t is not None])
    pq.write_table(trades_table(trades, rows, args.horizon), os.path.join(args.out, TRADES_OUT))
    pq.write_table(coin_summary([str(c) for c in trades.column("coin").to_pylist()], rows),
                   os.path.join(args.out, SUMMARY_OUT))
    return n, sum(1 for r in rows if r["total_pct"] is not None)


def count_trades(path: str) -> int:
    with pq.ParquetFile(path) as pf:
        return pf.metadata.num_rows


def main(argv: list[str] | None = None) -> int:
    started = datetime.datetime.now(UTC).replace(microsecond=0)
    clock = time.monotonic()
    args = parse_args(sys.argv[1:] if argv is None else argv)
    code = 0
    try:
        n_cases, n_pass = run(args)
    except Refused as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
        code, n_cases, n_pass = exc.code, count_trades(args.trades), 0
    result = "PASS" if code == 0 and n_pass == n_cases else "FAIL"
    row = {"tool": TOOL, "tool_fp": file_fp(os.path.abspath(__file__)), "check": TOOL,
           "input_fp": file_fp(args.trades), "pass_line": PASS_LINE, "pass_line_utc": started,
           "started_utc": started, "result": result, "n_cases": n_cases, "n_pass": n_pass,
           "n_fail": n_cases - n_pass, "run_s": time.monotonic() - clock}
    try:
        sys.stdout.write(write_receipt(row, args.out))
    except Refused as exc:  # pragma: no cover: see write_receipt, the receipt tool takes every draft this code makes
        sys.stderr.write(f"REFUSED: {exc}\n")
        return exc.code
    return code


if __name__ == "__main__":  # pragma: no cover: the tests call main in-process, so this guard is never run by them
    sys.exit(main())
