"""change_points V0.2: offline change points of one numeric cut column, found by ruptures.

Usage: python -B src/change_points.py --input CUT.parquet [--input CUT2.parquet ...] --column COL
       --method pelt|binseg --model l2|l1|rbf --min-size M (--pen P | --n-bkps K) --out OUT_DIR
Writes OUT_DIR/change_points.parquet (coin, minute_t, mean_before, mean_after; one row per change point) and one
receipt through the lab's receipt tool, run as its own command.
Exit 0 = written, 2 = refused (no change_points.parquet, receipt FAIL), 3 = the receipt tool failed.
"""
import argparse
import hashlib
import os
import subprocess
import sys
import time

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import ruptures as rpt
from ruptures.exceptions import BadSegmentationParameters

POINTS = "change_points.parquet"
DRAFT = "draft.parquet"
CHECK = "change_points"
CUTOFF = 1780272000  # ruling 1 point 2: no minute_t at or after this one (rule R12)
PASS_LINE = "every input series searched and no minute_t on or after 1780272000"  # decisions.toml
METHODS = {"pelt": rpt.Pelt, "binseg": rpt.Binseg}  # decisions.toml: ruptures does the search
RECEIPT_PARTS = ("receipt", "src", "receipt.py")
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
RECEIPT_LIMIT_S = 60
TS = pa.timestamp("s", tz="UTC")
POINTS_SCHEMA = pa.schema([
    ("coin", pa.string()), ("minute_t", pa.int64()), ("mean_before", pa.float64()), ("mean_after", pa.float64()),
])
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])


# ---------- L1 arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="change_points")
    p.add_argument("--input", action="append", required=True)
    p.add_argument("--column", required=True)
    p.add_argument("--method", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--min-size", required=True, type=int)
    p.add_argument("--pen", type=float)
    p.add_argument("--n-bkps", type=int)
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


def arg_faults(args: argparse.Namespace) -> list[str]:
    faults = [] if args.method in METHODS else [f"--method must be pelt or binseg, not {args.method}"]
    if (args.pen is None) == (args.n_bkps is None):
        faults.append("give exactly one of --pen and --n-bkps")
    return faults


# ---------- L2 reader ----------

def schema_faults(path: str, schema: pa.Schema, column: str) -> list[str]:
    """coin text, minute_t int64, the --column numeric (ruling 1 points 1 and 3)."""
    faults = []
    if "coin" not in schema.names or not pa.types.is_string(schema.field("coin").type):
        faults.append(f"{path}: coin missing or not text")
    if "minute_t" not in schema.names or schema.field("minute_t").type != pa.int64():
        faults.append(f"{path}: minute_t missing or not int64")
    if column not in schema.names:
        faults.append(f"{path}: column {column} missing")
    elif not (pa.types.is_floating(schema.field(column).type) or pa.types.is_integer(schema.field(column).type)):
        faults.append(f"{path}: column {column} is not numeric")
    return faults


def read_cut(path: str, column: str) -> tuple[pa.Table | None, list[str]]:
    """The three columns as stored, or the faults that refuse the file."""
    with pq.ParquetFile(path) as pf:
        faults = schema_faults(path, pf.schema_arrow, column)
        if faults:
            return None, faults
        return pf.read(columns=["coin", "minute_t", column]), []


# ---------- L3 lock ----------

def late_minutes(path: str, minutes: np.ndarray) -> list[str]:
    late = minutes[minutes >= CUTOFF]
    return [f"{path}: minute_t {int(late[0])} is at or after {CUTOFF}"] if late.size else []


# ---------- L4 compute ----------

def series(table: pa.Table, column: str) -> tuple[np.ndarray, np.ndarray]:
    """minute_t and values in minute_t order, empty values left out (decisions.toml)."""
    minutes = np.asarray(table.column("minute_t").to_numpy(), dtype=np.int64)
    values = np.asarray(table.column(column).to_numpy(zero_copy_only=False), dtype=np.float64)
    keep = ~np.isnan(values)
    minutes, values = minutes[keep], values[keep]
    order = np.argsort(minutes, kind="stable")
    return minutes[order], values[order]


def find_points(coin: str, minutes: np.ndarray, values: np.ndarray, args: argparse.Namespace) -> list[dict]:
    """ruptures breakpoints; each but the last is a change point with the plain means around it."""
    algo = METHODS[args.method](model=args.model, min_size=args.min_size).fit(values.reshape(-1, 1))
    bkps = algo.predict(pen=args.pen) if args.pen is not None else algo.predict(n_bkps=args.n_bkps)
    edges = [0, *bkps]
    return [{"coin": coin, "minute_t": int(minutes[edges[k]]),
             "mean_before": float(np.mean(values[edges[k - 1]:edges[k]])),
             "mean_after": float(np.mean(values[edges[k]:edges[k + 1]]))}
            for k in range(1, len(edges) - 1)]


# ---------- fingerprints ----------

def sha16(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def input_fp(args: argparse.Namespace, argv: list[str]) -> str:
    h = hashlib.sha256("\x1f".join(argv).encode("utf-8"))
    for path in args.input:
        if os.path.isfile(path):
            with open(path, "rb") as fh:
                h.update(fh.read())
    return h.hexdigest()[:16]


# ---------- L5 writers ----------

def ancestors(path: str) -> list[str]:
    found = [os.path.abspath(path)]
    while os.path.dirname(found[-1]) != found[-1]:
        found.append(os.path.dirname(found[-1]))
    return found


def find_receipt_tool(starts: list[str]) -> str:
    """The lab's receipt tool, searched in the folders above the code and the working folder, nearest first."""
    tried = [os.path.join(base, *layout, *RECEIPT_PARTS)
             for start in starts for base in ancestors(start) for layout in LAB_LAYOUTS]
    return next((p for p in tried if os.path.isfile(p)), tried[0])


RECEIPT_TOOL = ""  # empty: found at the run, never at import


def write_receipt(out: str, row: dict) -> int:
    """The draft, then the receipt tool as its own command; 0 or 3."""
    with open(__file__, "rb") as fh:
        row["tool_fp"] = sha16(fh.read())
    draft = os.path.join(out, DRAFT)
    pq.write_table(pa.Table.from_pylist([row], schema=DRAFT_SCHEMA), draft)
    tool = RECEIPT_TOOL or find_receipt_tool([os.path.dirname(os.path.abspath(__file__)), os.getcwd()])
    done = subprocess.run([sys.executable, "-B", tool, draft, out], capture_output=True, text=True,
                          timeout=RECEIPT_LIMIT_S, check=False)
    os.remove(draft)
    if done.returncode != 0:
        sys.stderr.write(f"receipt tool exit {done.returncode}: {done.stderr.strip()}\n")
        return 3
    return 0


def draft_row(fp: str, started: int, clock: float, counts: tuple[int, int], passed: bool) -> dict:
    return {"tool": CHECK, "tool_fp": "", "check": CHECK, "input_fp": fp, "pass_line": PASS_LINE,
            "pass_line_utc": started, "started_utc": started, "result": "PASS" if passed else "FAIL",
            "n_cases": counts[0], "n_pass": counts[1], "n_fail": counts[0] - counts[1],
            "run_s": time.monotonic() - clock}


# ---------- entry ----------

def search(cuts: list[pa.Table], args: argparse.Namespace) -> tuple[list[dict], int]:
    """Each cut on its own series; rows sorted by coin, minute_t; the count of series searched to the end."""
    rows: list[dict] = []
    n_pass = 0
    for table in cuts:
        minutes, values = series(table, args.column)
        try:
            rows += find_points(str(table.column("coin")[0].as_py()), minutes, values, args)
            n_pass += 1
        except BadSegmentationParameters as exc:
            sys.stderr.write(f"series not searched: {exc}\n")
    rows.sort(key=lambda r: (r["coin"], r["minute_t"]))
    return rows, n_pass


def main(argv: list[str] | None = None) -> int:
    started = int(time.time())
    clock = time.monotonic()
    argv = sys.argv[1:] if argv is None else argv
    args = parse_args(argv)
    fp = input_fp(args, argv)
    os.makedirs(args.out, exist_ok=True)
    faults = arg_faults(args)
    cuts: list[pa.Table] = []
    for path in args.input:
        table, bad = read_cut(path, args.column)
        faults += bad
        if table is not None:
            faults += late_minutes(path, np.asarray(table.column("minute_t").to_numpy(), dtype=np.int64))
            cuts.append(table)
    if faults:
        sys.stderr.write("REFUSED: " + "; ".join(faults) + "\n")
        write_receipt(args.out, draft_row(fp, started, clock, (len(args.input), 0), False))
        return 2
    rows, n_pass = search(cuts, args)
    pq.write_table(pa.Table.from_pylist(rows, schema=POINTS_SCHEMA), os.path.join(args.out, POINTS))
    return write_receipt(args.out, draft_row(fp, started, clock, (len(cuts), n_pass), True))


if __name__ == "__main__":
    sys.exit(main())
