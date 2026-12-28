"""predict_check V0.1: does one reading rank the next move?

Usage: python -B src/predict_check.py --input IN.parquet --reading R --move COL --horizons 1,5,15 --grid 1
       --coin COL --time COL --guard GUARD.py --out OUT_DIR [--quantiles Q] [--cost none|fixed|table]
       [--round-trip FRACTION] [--round-trip-coin COIN=FRACTION ...] [--cost-buy COL --cost-sell COL]
A thin wrap of alphalens-reloaded: the coins are the cross-section, the dates are the grid minutes (1 or 5).
Writes OUT_DIR/by_quantile.parquet, OUT_DIR/by_coin.parquet and one receipt through the receipt tool, run as
its own command. Every coin-day of the input is given to the guard, run as its own command, before any value
is used. Exit 0 = written, 2 = bad argument or input, 3 = a disallowed day, a time past the cut-off, or the
guard or receipt tool failed, 4 = alphalens refused. A refused run writes no result file, only a FAIL receipt.
"""
import argparse
import datetime
import hashlib
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, cast

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from alphalens import performance, utils
from scipy.stats import spearmanr

CHECK = "predict_check"
PASS_LINE = "PASS when every coin-day was allowed and both files were written"
CUTOFF_S = 1780272000  # the ask's cut-off as unix seconds: a time at or after it is refused
DAY_S = 86400
MIN_S = 60
DEFAULT_ROUND_TRIP = 0.0017  # the ask's measured round trip, for every coin --round-trip-coin does not name
PER_DOLLARS = 10000.0  # the table's cost columns are dollars to buy or sell 10k dollars
GRIDS = (1, 5)
Q_FILE = "by_quantile.parquet"
C_FILE = "by_coin.parquet"
DRAFT = "predict_check_draft.parquet"
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
RECEIPT_TS = pa.timestamp("s", tz="UTC")
UTC = datetime.timezone.utc
Q_SCHEMA = pa.schema([("horizon", pa.int64()), ("quantile", pa.int64()), ("mean_return", pa.float64()),
                      ("turnover", pa.float64()), ("ic_mean", pa.float64()), ("ic_std", pa.float64()),
                      ("spread", pa.float64()), ("rank_autocorr", pa.float64()), ("n_dates", pa.int64())])
C_SCHEMA = pa.schema([("coin", pa.string()), ("horizon", pa.int64()), ("rho", pa.float64()), ("n", pa.int64())])
GUARD_CHILD = """
import importlib.util, sys
spec = importlib.util.spec_from_file_location("guard_v9g", sys.argv[1])
guard = importlib.util.module_from_spec(spec)
sys.modules["guard_v9g"] = guard
spec.loader.exec_module(guard)
allowed = {(str(c), str(d)) for c, d in guard.ALLOWED_CD}
bad = [cd for cd in sys.argv[2:] if tuple(cd.split("|", 1)) not in allowed]
sys.stdout.write("\\n".join("coin-day not allowed by the guard: " + b for b in bad))
sys.exit(3 if bad else 0)
"""


def num(x: Any) -> float:
    """A pandas or scipy scalar as a float (their stubs type it as object)."""
    return float(x)


def whole(x: Any) -> int:
    return int(x)


class Refused(Exception):
    """A run that stops: its exit code and its error text."""

    def __init__(self, code: int, why: str) -> None:
        super().__init__(why)
        self.code = code


# ---------- L5 helpers: arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog=CHECK)
    for name in ("--input", "--reading", "--move", "--horizons", "--grid", "--coin", "--time", "--guard", "--out"):
        p.add_argument(name, required=True)
    p.add_argument("--quantiles", default="5")
    p.add_argument("--cost", default="none")
    p.add_argument("--round-trip", default=str(DEFAULT_ROUND_TRIP))
    p.add_argument("--round-trip-coin", action="append", default=[])
    p.add_argument("--cost-buy")
    p.add_argument("--cost-sell")
    return p.parse_args(argv)


def horizons_of(text: str) -> list[int]:
    try:
        hs = [int(x) for x in text.split(",") if x.strip()]
    except ValueError as exc:
        raise Refused(2, f"--horizons must be whole minutes: {text!r}") from exc
    if not hs or min(hs) < 1:
        raise Refused(2, f"--horizons needs one or more horizons of 1 minute or more: {text!r}")
    return list(dict.fromkeys(hs))


def settings(args: argparse.Namespace) -> tuple[int, int, dict[str, float], float]:
    """grid, quantiles, the named round trips and the round trip of every other coin."""
    try:
        grid, quantiles, default_rt = int(args.grid), int(args.quantiles), float(args.round_trip)
    except ValueError as exc:
        raise Refused(2, f"--grid and --quantiles must be whole numbers, --round-trip a fraction: {exc}") from exc
    if grid not in GRIDS:
        raise Refused(2, f"--grid must be 1 or 5 minutes, not {grid}")
    if quantiles < 1:
        raise Refused(2, "--quantiles must be 1 or more")
    if args.cost not in ("none", "fixed", "table"):
        raise Refused(2, f"--cost must be none, fixed or table, not {args.cost!r}")
    if args.cost == "table" and not (args.cost_buy and args.cost_sell):
        raise Refused(2, "--cost table needs --cost-buy and --cost-sell")
    named: dict[str, float] = {}
    for item in args.round_trip_coin:
        coin, _, frac = item.partition("=")
        try:
            named[coin.strip()] = float(frac)
        except ValueError as exc:
            raise Refused(2, f"--round-trip-coin must be COIN=FRACTION: {item!r}") from exc
        if not coin.strip():
            raise Refused(2, f"--round-trip-coin must be COIN=FRACTION: {item!r}")
    return grid, quantiles, named, default_rt


# ---------- L2 readers ----------

def numeric(t: pa.DataType) -> bool:
    return pa.types.is_integer(t) or pa.types.is_floating(t)


def read_input(args: argparse.Namespace) -> pd.DataFrame:
    """coin (text), t (int64 unix seconds of the minute end), reading, move and the cost columns asked for."""
    named = {"coin": args.coin, "t": args.time, "reading": args.reading, "move": args.move}
    if args.cost == "table":
        named |= {"buy": args.cost_buy, "sell": args.cost_sell}
    with pq.ParquetFile(args.input) as pf:
        schema = pf.schema_arrow
        faults = [f"column {c} is not in the input" for c in dict.fromkeys(named.values()) if c not in schema.names]
        if faults:
            raise Refused(2, "; ".join(faults))
        faults = [f"column {named[k]} is not numeric" for k in named if k not in ("coin", "t")
                  and not numeric(schema.field(named[k]).type)]
        tt = schema.field(args.time).type
        if not (pa.types.is_integer(tt) or pa.types.is_timestamp(tt)):
            faults.append(f"--time {args.time} is neither unix seconds nor a time column")
        if faults:
            raise Refused(2, "; ".join(faults))
        table = pf.read(columns=list(dict.fromkeys(named.values())))
    tcol = table.column(args.time)
    if pa.types.is_timestamp(tt):
        tcol = tcol.cast(pa.timestamp("s", tz=cast(pa.TimestampType, tt).tz), safe=False)
    out = {"coin": table.column(args.coin).to_pandas().astype(str).to_numpy(),
           "t": tcol.cast(pa.int64()).to_numpy()}
    for k in named:
        if k not in out:
            out[k] = table.column(named[k]).cast(pa.float64()).to_numpy(zero_copy_only=False)
    return pd.DataFrame(out)


def check_days(df: pd.DataFrame, guard: str) -> None:
    """The cut-off, then every coin-day (the guard's day edges (d0, d0 + 1 day]) given to the guard as its own command."""
    if len(df) and whole(df["t"].max()) >= CUTOFF_S:
        raise Refused(3, "a time on or after the cut-off of the ask is in the input")
    day = pd.to_datetime((df["t"] - 1) // DAY_S * DAY_S, unit="s", utc=True).dt.strftime("%Y-%m-%d")
    asks = sorted(set(df["coin"] + "|" + day))
    done = subprocess.run([sys.executable, "-B", "-c", GUARD_CHILD, guard, *asks],
                          capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise Refused(3, f"the guard refused the input (exit {done.returncode}): "
                         f"{(done.stdout + done.stderr).strip()[-2000:]}")


# ---------- L3 compute ----------

def wide(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """minute t by coin, every minute from the first to the last, a missing minute empty."""
    w = df.pivot(index="t", columns="coin", values=col)
    return w.reindex(np.arange(whole(w.index.min()), whole(w.index.max()) + MIN_S, MIN_S))


def forward_returns(df: pd.DataFrame, h: int, cost: tuple[str, dict[str, float], float]) -> pd.DataFrame:
    """The sum of the moves of minutes t + 1 .. t + h minutes, empty when one is missing, less the cost asked for."""
    mv = wide(df, "move")
    fwd = mv.shift(-1)
    for j in range(2, h + 1):
        fwd = fwd + mv.shift(-j)
    kind, named, default_rt = cost
    if kind == "fixed":
        fwd = fwd.sub(pd.Series({c: named.get(str(c), default_rt) for c in fwd.columns}), axis=1)
    elif kind == "table":
        fwd = fwd - (wide(df, "buy") + wide(df, "sell").shift(-h)) / PER_DOLLARS
    return fwd


def grid_rows(df: pd.DataFrame, fwd: pd.DataFrame, grid: int) -> pd.DataFrame:
    """The grid minutes with a finite reading, each with its forward return (empty past the coin's last move)."""
    sub: Any = df[((df["t"] // MIN_S) % 60 % grid == 0) & np.isfinite(df["reading"])]
    pos_t = fwd.index.get_indexer(sub["t"])
    pos_c = fwd.columns.get_indexer(sub["coin"])
    vals = np.where(pos_t >= 0, fwd.to_numpy()[pos_t, pos_c], np.nan)
    return pd.DataFrame({"coin": sub["coin"].to_numpy(), "t": sub["t"].to_numpy(),
                         "reading": sub["reading"].to_numpy(), "fwd": vals})


def run_alphalens(rows: pd.DataFrame, h: int, grid: int, quantiles: int) -> list[dict]:
    """One row per quantile at horizon h, every number from alphalens-reloaded itself."""
    col = f"{h}m"
    idx = pd.MultiIndex.from_arrays([pd.to_datetime(rows["t"], unit="s", utc=True), rows["coin"]],
                                    names=["date", "asset"])
    factor = pd.Series(rows["reading"].to_numpy(), index=idx)
    fr = pd.DataFrame({col: rows["fwd"].to_numpy()}, index=idx)
    # max_loss 1: a row with no forward return (past the coin's last move) is dropped, never a refusal
    fd = utils.get_clean_factor(factor, fr, quantiles=quantiles, max_loss=1.0)
    if fd.empty:
        return []
    ic = performance.factor_information_coefficient(fd)[col].dropna()
    mean_ret, _ = performance.mean_return_by_quantile(fd)
    qs = sorted(whole(q) for q in mean_ret.index)
    span = pd.concat({col: mean_ret}, names=["horizon"])
    half, _ = performance.compute_mean_returns_spread(span, qs[-1], qs[0])
    spread = 2.0 * num(half.loc[col, col])  # this alphalens halves the spread (50/50 book); the ask's is top minus bottom
    period = max(1, h // grid)
    autocorr = num(performance.factor_rank_autocorrelation(fd, period).mean())
    return [{"horizon": h, "quantile": q, "mean_return": num(mean_ret.loc[q, col]),
             "turnover": num(performance.quantile_turnover(fd["factor_quantile"], q, period).mean()),
             "ic_mean": num(ic.mean()), "ic_std": num(ic.std()), "spread": spread,
             "rank_autocorr": autocorr, "n_dates": len(ic)} for q in qs]


def per_coin_rho(rows: pd.DataFrame, h: int, coins: list[str]) -> list[dict]:
    """scipy.stats.spearmanr of each coin's grid readings against its forward returns, over its time."""
    ok: Any = rows[np.isfinite(rows["fwd"])]
    out = []
    for c in coins:
        mine = ok[ok["coin"] == c]
        rho = spearmanr(mine["reading"], mine["fwd"])[0] if len(mine) > 1 else np.nan
        out.append({"coin": c, "horizon": h, "rho": num(rho), "n": len(mine)})
    return out


def analyse(df: pd.DataFrame, hs: list[int], spec: tuple[int, int, tuple[str, dict[str, float], float]]
            ) -> tuple[pa.Table, pa.Table, int]:
    grid, quantiles, cost = spec
    coins = sorted({str(c) for c in df["coin"]})
    q_rows: list[dict] = []
    c_rows: list[dict] = []
    n_pass = 0
    for h in hs:
        rows = grid_rows(df, forward_returns(df, h, cost), grid)
        got = run_alphalens(rows, h, grid, quantiles)
        n_pass += int(bool(got) and np.isfinite(got[0]["ic_mean"]))
        q_rows += got
        c_rows += per_coin_rho(rows, h, coins)
    q_rows.sort(key=lambda r: (r["horizon"], r["quantile"]))
    c_rows.sort(key=lambda r: (r["coin"], r["horizon"]))
    return pa.Table.from_pylist(q_rows, schema=Q_SCHEMA), pa.Table.from_pylist(c_rows, schema=C_SCHEMA), n_pass


# ---------- L4 writers ----------

def fingerprint(path: Path) -> str:
    try:
        data = path.read_bytes()
    except OSError:
        data = str(path).encode("utf-8")
    return hashlib.sha256(data).hexdigest()[:16]


def find_lab_tool(name: str) -> Path:
    """A sibling lab tool's src/<name>.py, searched above this code and above the working folder, nearest first."""
    tried = [base.joinpath(*layout, name, "src", f"{name}.py") for start in (Path(__file__).parent, Path.cwd())
             for base in [start.resolve(), *start.resolve().parents] for layout in LAB_LAYOUTS]
    found = next((p for p in tried if p.is_file()), None)
    if found is None:
        raise Refused(3, f"lab tool {name} not found above {Path(__file__).parent} or {Path.cwd()}")
    return found


def write_receipt(args: argparse.Namespace, counts: tuple[int, int], result: str, started: datetime.datetime,
                  clock: float) -> str:
    """The one-row draft in OUT_DIR, the receipt tool run as its own command, then the draft removed."""
    n_cases, n_pass = counts
    row = {"tool": CHECK, "tool_fp": fingerprint(Path(__file__)), "check": CHECK,
           "input_fp": fingerprint(Path(args.input)), "pass_line": PASS_LINE, "pass_line_utc": started,
           "started_utc": started, "result": result, "n_cases": n_cases, "n_pass": n_pass,
           "n_fail": n_cases - n_pass, "run_s": time.monotonic() - clock}
    schema = pa.schema([(k, RECEIPT_TS if k.endswith("_utc") else pa.float64() if k == "run_s"
                         else pa.int64() if k.startswith("n_") else pa.string()) for k in row])
    draft = Path(args.out) / DRAFT
    with draft.open("xb") as fh:
        pq.write_table(pa.Table.from_pylist([row], schema=schema), fh)
    try:
        done = subprocess.run([sys.executable, "-B", str(find_lab_tool("receipt")), str(draft), args.out],
                              capture_output=True, text=True, check=False)
    finally:
        draft.unlink()
    if done.returncode != 0:
        raise Refused(3, f"receipt tool exit {done.returncode}: {done.stderr.strip()}")
    return done.stdout


# ---------- L5 entry ----------

def run(args: argparse.Namespace, hs: list[int]) -> int:
    """Every refusal before any output, then alphalens and the two files; the horizons given an IC."""
    grid, quantiles, named, default_rt = settings(args)
    out = Path(args.out)
    taken = [n for n in (Q_FILE, C_FILE) if (out / n).exists()]
    if taken:
        raise Refused(3, f"OUT_DIR already holds {taken}; never overwritten")
    df = read_input(args)
    if df.empty:
        raise Refused(2, "the input has no rows")
    check_days(df, args.guard)
    try:
        by_q, by_c, n_pass = analyse(df, hs, (grid, quantiles, (args.cost, named, default_rt)))
    except (ValueError, KeyError, IndexError, utils.MaxLossExceededError) as exc:
        raise Refused(4, f"alphalens refused: {type(exc).__name__}: {exc}") from exc
    pq.write_table(by_q, out / Q_FILE)
    pq.write_table(by_c, out / C_FILE)
    return n_pass


def main(argv: list[str] | None = None) -> int:
    started = datetime.datetime.now(UTC).replace(microsecond=0)
    clock = time.monotonic()
    args = parse_args(sys.argv[1:] if argv is None else argv)
    Path(args.out).mkdir(parents=True, exist_ok=True)
    hs: list[int] = []
    try:
        hs = horizons_of(args.horizons)
        n_pass = run(args, hs)
        sys.stdout.write(write_receipt(args, (len(hs), n_pass), "PASS", started, clock))
        sys.stdout.write(f"{Path(args.out) / Q_FILE}\n{Path(args.out) / C_FILE}\n")
        return 0
    except Refused as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
        code = exc.code
    try:
        write_receipt(args, (len(hs), 0), "FAIL", started, clock)
    except Refused as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
