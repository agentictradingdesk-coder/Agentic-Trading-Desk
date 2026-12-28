"""lead_lag V0.1: does one series move before another, by how much, and is it stable across months?

Usage: python -B src/lead_lag.py --input IN.parquet --coin COL --time COL --pairs A,B[;A,B...] --lags L1,L2,...
       --step SECONDS --move pct|diff --guard GUARD.py --out OUT_DIR
A series is coin:column; a pair is leader series then follower series (decisions.toml).
Writes OUT_DIR/lags.parquet, OUT_DIR/peaks.parquet and one receipt through the receipt tool, run as its own command.
Every coin-day of the input is given to the guard, run as its own command, before any move is worked out.
Exit 0 = written, 2 = bad argument or input, 3 = a disallowed day, a time past the cut-off, an output name taken,
or the guard or receipt tool failed. A refused run writes no lags or peaks file, only a FAIL receipt.
"""
import argparse
import datetime
import hashlib
import subprocess
import sys
import time
from pathlib import Path

import polars as pl
import pyarrow as pa
import pyarrow.parquet as pq

CHECK = "lead_lag"
PASS_LINE = "PASS when every coin-day was allowed and both files were written"
CUTOFF_S = 1780272000  # the ask's cut-off as unix seconds: a time at or after it is refused
DAY_S = 86400
LAGS_FILE = "lags.parquet"
PEAKS_FILE = "peaks.parquet"
DRAFT = "lead_lag_draft.parquet"
SEC = "__lead_lag_sec__"
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
RECEIPT_TS = pa.timestamp("s", tz="UTC")
UTC = datetime.timezone.utc
LAGS_SCHEMA = {"leader": pl.String, "follower": pl.String, "lag": pl.Int64, "period_kind": pl.String,
               "period": pl.String, "n": pl.Int64, "corr": pl.Float64}
PEAKS_SCHEMA = {"leader": pl.String, "follower": pl.String, "peak_lag": pl.Int64, "peak_corr": pl.Float64,
                "n_months": pl.Int64, "months_at_peak": pl.Int64, "stability": pl.Float64,
                "first_half_peak_lag": pl.Int64, "second_half_peak_lag": pl.Int64}
GUARD_CHILD = """
import importlib.util, sys
spec = importlib.util.spec_from_file_location("guard_v9g", sys.argv[1])
guard = importlib.util.module_from_spec(spec)
sys.modules["guard_v9g"] = guard
spec.loader.exec_module(guard)
bad = []
for cd in sys.argv[2:]:
    coin, day = cd.split("|", 1)
    try:
        guard.check(day, "lead_lag", coin)
    except Exception as exc:
        bad.append(coin + ": " + type(exc).__name__ + ": " + str(exc))
sys.stdout.write("\\n".join(bad))
sys.exit(3 if bad else 0)
"""


class Refused(Exception):
    """A run that stops: its exit code and its error text."""

    def __init__(self, code: int, why: str) -> None:
        super().__init__(why)
        self.code = code


# ---------- L5 helpers: arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="lead_lag")
    for name in ("--input", "--coin", "--time", "--pairs", "--guard", "--out"):
        p.add_argument(name, required=True)
    for name in ("--lags", "--step", "--move"):
        p.add_argument(name)
    return p.parse_args(argv)


def parse_pairs(text: str) -> list[tuple[str, str]]:
    """'coin:col,coin:col;...' -> [(leader, follower)]; each series must be coin:column."""
    pairs = [tuple(x.strip() for x in part.split(",")) for part in text.split(";") if part.strip()]
    bad = [p for p in pairs if len(p) != 2 or not all(":" in s for s in p)]
    if bad or not pairs:
        raise Refused(2, f"--pairs must be leader,follower with each series coin:column: {text!r}")
    return [(a, b) for a, b in pairs]


def settings(args: argparse.Namespace) -> tuple[list[int], int, str]:
    """The lags, the step in seconds and the move kind: the caller gives each, no default."""
    missing = [f"--{n}" for n in ("lags", "step", "move") if getattr(args, n) is None]
    if missing:
        raise Refused(2, f"not given: {', '.join(missing)}")
    try:
        lags = [int(x) for x in args.lags.split(",") if x.strip()]
        step = int(args.step)
    except ValueError as exc:
        raise Refused(2, f"--lags and --step must be whole numbers: {exc}") from exc
    if not lags or step <= 0 or args.move not in ("pct", "diff"):
        raise Refused(2, "--lags needs a lag, --step must be above 0, --move must be pct or diff")
    return lags, step, args.move


# ---------- L2 readers ----------

def read_input(args: argparse.Namespace, pairs: list[tuple[str, str]]) -> pl.DataFrame:
    """The coin, time and series columns only; time as int64 unix seconds in SEC."""
    cols = [s.split(":", 1)[1] for pair in pairs for s in pair]
    with pq.ParquetFile(args.input) as pf:
        schema = pf.schema_arrow
        names = list(dict.fromkeys([args.coin, args.time, *cols]))
        faults = [f"column {c} is not in the input" for c in names if c not in schema.names]
        if faults:
            raise Refused(2, "; ".join(faults))
        faults = [f"--time {args.time} is not a time column"] * (not pa.types.is_timestamp(schema.field(args.time).type))
        faults += [f"series column {c} is not numeric" for c in dict.fromkeys(cols)
                   if not (pa.types.is_floating(schema.field(c).type) or pa.types.is_integer(schema.field(c).type))]
        if faults:
            raise Refused(2, "; ".join(faults))
        table = pf.read(columns=names)
    df = pl.from_arrow(table)
    assert isinstance(df, pl.DataFrame)
    df = df.with_columns(pl.col(args.time).dt.epoch("s").alias(SEC))
    coins = set(df.get_column(args.coin).unique().to_list())
    faults = [f"series coin {s.split(':', 1)[0]} is not in the input" for pair in pairs for s in pair
              if s.split(":", 1)[0] not in coins]
    if faults:
        raise Refused(2, "; ".join(dict.fromkeys(faults)))
    return df


def check_days(df: pl.DataFrame, coin_col: str, guard: str) -> None:
    """The cut-off, then every coin-day (the guard's day edges (d0, d0 + 1 day]) given to the guard as its own command."""
    if df.get_column(SEC).max() >= CUTOFF_S:  # type: ignore[operator]
        raise Refused(3, "a time on or after the cut-off of the ask is in the input")
    days = (df.select(pl.col(coin_col).cast(pl.String).alias("c"),
                      pl.from_epoch((pl.col(SEC) - 1) // DAY_S * DAY_S, time_unit="s").dt.strftime("%Y-%m-%d").alias("d"))
            .unique().sort(["c", "d"]))
    asks = [f"{c}|{d}" for c, d in days.iter_rows()]
    done = subprocess.run([sys.executable, "-B", "-c", GUARD_CHILD, guard, *asks],
                          capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise Refused(3, f"the guard refused the input (exit {done.returncode}): "
                         f"{(done.stdout + done.stderr).strip()[-2000:]}")


# ---------- L3 compute ----------

def moves(df: pl.DataFrame, coin_col: str, series: str, step: int, kind: str) -> pl.DataFrame:
    """sec, m: the change of the reading from the row one step earlier; no row there, or an empty reading, no move."""
    coin, col = series.split(":", 1)
    s = df.filter(pl.col(coin_col) == coin).select(pl.col(SEC), pl.col(col).cast(pl.Float64).alias("v"))
    prev = s.select((pl.col(SEC) + step).alias(SEC), pl.col("v").alias("p"))
    keep = pl.col("v").is_not_null() & pl.col("p").is_not_null()
    keep = keep & (pl.col("p") != 0) if kind == "pct" else keep
    move = pl.col("v") / pl.col("p") - 1.0 if kind == "pct" else pl.col("v") - pl.col("p")
    return s.join(prev, on=SEC, how="inner").filter(keep).select(pl.col(SEC), move.alias("m"))


def points(lead: pl.DataFrame, foll: pl.DataFrame, lags: list[int], step: int, mid: float) -> pl.DataFrame:
    """lag, month, half, x, y: the leader move at t (x) beside the follower move at t + lag * step (y)."""
    lead = lead.select(pl.col(SEC), pl.col("m").alias("x"),
                       pl.from_epoch(SEC, time_unit="s").dt.strftime("%Y-%m").alias("month"),
                       pl.when(pl.col(SEC) < mid).then(pl.lit("first")).otherwise(pl.lit("second")).alias("half"))
    parts = [lead.join(foll.select((pl.col(SEC) - k * step).alias(SEC), pl.col("m").alias("y")), on=SEC, how="inner")
             .select(pl.lit(k, dtype=pl.Int64).alias("lag"), "month", "half", "x", "y") for k in lags]
    return pl.concat(parts)


def corr_stats(pts: pl.DataFrame, keys: list[str]) -> pl.DataFrame:
    """n and Pearson corr (polars pl.corr) per group; corr empty when n is below 2."""
    return pts.group_by(keys).agg(pl.len().cast(pl.Int64).alias("n"), pl.corr("x", "y").alias("corr")).with_columns(
        pl.when(pl.col("n") >= 2).then(pl.col("corr")).otherwise(None).alias("corr"))


def peak(stats: pl.DataFrame) -> tuple[int | None, float | None]:
    """decisions.toml the lag of the peak: the lag with the largest non-empty corr (a tie: the larger lag)."""
    ok = stats.filter(pl.col("corr").is_not_null() & pl.col("corr").is_not_nan()).sort(["corr", "lag"], descending=True)
    return (ok.item(0, "lag"), ok.item(0, "corr")) if ok.height else (None, None)


def scan_pair(df: pl.DataFrame, coin_col: str, pair: tuple[str, str], spec: tuple[list[int], int, str, float]
              ) -> tuple[pl.DataFrame, dict]:
    """One pair's lags rows (every lag x every leader month and both halves) and its peaks row."""
    lags, step, kind, mid = spec
    lead, foll = (moves(df, coin_col, s, step, kind) for s in pair)
    pts = points(lead, foll, lags, step, mid)
    months = sorted(set(pts.get_column("month").to_list()) | set(
        lead.select(pl.from_epoch(SEC, time_unit="s").dt.strftime("%Y-%m")).to_series().to_list()))
    grid = pl.DataFrame([(k, pk, per) for k in lags for pk, per in
                         [("month", m) for m in months] + [("half", "first"), ("half", "second")]],
                        schema={"lag": pl.Int64, "period_kind": pl.String, "period": pl.String}, orient="row")
    long = pl.concat([pts.select("lag", pl.lit("month").alias("period_kind"), pl.col("month").alias("period"), "x", "y"),
                      pts.select("lag", pl.lit("half").alias("period_kind"), pl.col("half").alias("period"), "x", "y")])
    rows = grid.join(corr_stats(long, ["lag", "period_kind", "period"]), on=["lag", "period_kind", "period"],
                     how="left").with_columns(pl.col("n").fill_null(0))
    peak_lag, peak_corr = peak(corr_stats(pts, ["lag"]))
    month_peaks = [peak(rows.filter((pl.col("period_kind") == "month") & (pl.col("period") == m)))[0] for m in months]
    month_peaks = [p for p in month_peaks if p is not None]
    at = sum(1 for p in month_peaks if p == peak_lag) if peak_lag is not None else 0
    halves = [peak(rows.filter((pl.col("period_kind") == "half") & (pl.col("period") == h)))[0]
              for h in ("first", "second")]
    row = {"leader": pair[0], "follower": pair[1], "peak_lag": peak_lag, "peak_corr": peak_corr,
           "n_months": len(month_peaks), "months_at_peak": at,
           "stability": at / len(month_peaks) if month_peaks and peak_lag is not None else None,
           "first_half_peak_lag": halves[0], "second_half_peak_lag": halves[1]}
    return rows.with_columns(pl.lit(pair[0]).alias("leader"), pl.lit(pair[1]).alias("follower")), row


def scan(df: pl.DataFrame, coin_col: str, pairs: list[tuple[str, str]], spec: tuple[list[int], int, str]
         ) -> tuple[pl.DataFrame, pl.DataFrame]:
    secs = df.get_column(SEC)
    mid = (float(secs.min()) + float(secs.max())) / 2.0  # type: ignore[arg-type]
    done = [scan_pair(df, coin_col, pair, (*spec, mid)) for pair in pairs]
    lags = pl.concat([d[0] for d in done]).select(list(LAGS_SCHEMA)).cast(LAGS_SCHEMA)  # type: ignore[arg-type]
    peaks = pl.DataFrame([d[1] for d in done], schema=PEAKS_SCHEMA)
    return lags.sort(["leader", "follower", "lag", "period_kind", "period"]), peaks.sort(["leader", "follower"])


# ---------- L4 writers ----------

def write_new(df: pl.DataFrame, path: Path) -> None:
    """Exclusive create: never replaces a file."""
    with path.open("xb") as fh:
        pq.write_table(df.to_arrow(), fh)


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

def run(args: argparse.Namespace, pairs: list[tuple[str, str]]) -> tuple[int, int]:
    """Every refusal before any output, then the scan and the two files; (n_cases, n_pass)."""
    spec = settings(args)
    out = Path(args.out)
    taken = [n for n in (LAGS_FILE, PEAKS_FILE, DRAFT) if (out / n).exists()]
    if taken:
        raise Refused(3, f"OUT_DIR already holds {taken}; never overwritten")
    df = read_input(args, pairs)
    check_days(df, args.coin, args.guard)
    lags, peaks = scan(df, args.coin, pairs, spec)
    write_new(lags, out / LAGS_FILE)
    write_new(peaks, out / PEAKS_FILE)
    return len(pairs), peaks.filter(pl.col("peak_lag").is_not_null()).height


def main(argv: list[str] | None = None) -> int:
    started = datetime.datetime.now(UTC).replace(microsecond=0)
    clock = time.monotonic()
    args = parse_args(sys.argv[1:] if argv is None else argv)
    pairs: list[tuple[str, str]] = []
    try:
        pairs = parse_pairs(args.pairs)
        counts = run(args, pairs)
        sys.stdout.write(write_receipt(args, counts, "PASS", started, clock))
        sys.stdout.write(f"{Path(args.out) / LAGS_FILE}\n{Path(args.out) / PEAKS_FILE}\n")
        return 0
    except Refused as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
        code = exc.code
    try:
        write_receipt(args, (len(pairs), 0), "FAIL", started, clock)
    except Refused as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
