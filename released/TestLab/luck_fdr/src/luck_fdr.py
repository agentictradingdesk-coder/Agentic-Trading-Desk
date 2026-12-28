"""luck_fdr V0.1: which of N results survive once every try is counted (Benjamini-Yekutieli and Benjamini-Hochberg).

Usage: python -B src/luck_fdr.py --input RESULTS.parquet --id COL [--p COL] [--t COL] --rate ALPHA
                                 --ledger LEDGER.parquet --check NAME --question ID --out OUT_DIR
N is n_tries of the passline_ledger count row for --check and --question, run as its own command: no argument for N.
The corrections are statsmodels multipletests (fdr_by, fdr_bh) at --rate; the tries the ledger counts beyond the table's
rows enter as p = 1, as R p.adjust's n argument does (ARCHITECTURE.md section 19, research row outside).
Writes OUT_DIR/results.parquet and one receipt through the lab's receipt tool (OUT_DIR/receipts).
Exit 0 = written, 2 = bad or missing input, 3 = no ledger row, N under rows, statsmodels refused, or a write failed.
"""
import argparse
import datetime
import hashlib
import json
import os
import subprocess
import sys

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from statsmodels.stats.multitest import multipletests

UTC = datetime.timezone.utc
TOOL = "luck_fdr"
TS_S = pa.timestamp("s", tz="UTC")
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS_S), ("started_utc", TS_S), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
RECEIPT_PARTS = ("receipt", "src", "receipt.py")
LEDGER_PARTS = ("passline_ledger", "src", "passline_ledger.py")
CHILD_LIMIT_S = 120
COUNT_DIR = "ledger_count"  # passline_ledger count's own OUT_DIR inside --out, removed once N is read
T_BAR = 3.0  # ask: marks the t > 3 bar (Harvey, Liu, Zhu 2016)


# ---------- L5 helpers: arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog=TOOL, allow_abbrev=False)
    for name in ("--input", "--id", "--ledger", "--check", "--question", "--out"):
        p.add_argument(name, required=True)
    p.add_argument("--p", default=None)
    p.add_argument("--t", default=None)
    p.add_argument("--rate", required=True, type=float)
    return p.parse_args(argv)


# ---------- L2 readers ----------

def file_bytes(path: str) -> bytes:
    if not os.path.isfile(path):
        return b""
    with open(path, "rb") as fh:
        return fh.read()


def read_results(args: argparse.Namespace) -> tuple[pa.Table, list[str]]:
    """The named columns only; faults for a missing file or column, a p outside 0 to 1, a rate outside 0 to 1."""
    if not os.path.isfile(args.input):
        return pa.table({}), [f"input missing: {args.input}"]
    with pq.ParquetFile(args.input) as pf:
        have = pf.schema_arrow.names
        cols = [c for c in (args.id, args.p, args.t) if c is not None]
        faults = [f"column missing: {c}" for c in cols if c not in have]
        table = pa.table({}) if faults else pf.read(columns=list(dict.fromkeys(cols)))
    p = column_floats(table, args.p) if not faults and args.p else np.zeros(0)
    checks = (
        (not 0 < args.rate < 1, f"rate {args.rate} is not strictly between 0 and 1"),
        (not np.all((p >= 0) & (p <= 1)), f"p outside 0 to 1 in column {args.p}"),
        (args.p is None, "raw p from --t alone is open for the judge (ARCHITECTURE.md section 19): give --p"),
    )
    return table, faults + [text for bad, text in checks if bad]


def column_floats(table: pa.Table, name: str | None) -> np.ndarray:
    """A column as float64; a null becomes NaN, which every range check refuses."""
    return np.asarray(table.column(name).to_numpy(), dtype=float)


def ancestors(path: str) -> list[str]:
    found = [os.path.abspath(path)]
    while os.path.dirname(found[-1]) != found[-1]:
        found.append(os.path.dirname(found[-1]))
    return found


def find_tool(parts: tuple[str, ...]) -> str:
    """A lab tool, searched in the folders above the code and the working folder, nearest first (never ../..)."""
    starts = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
    tried = [os.path.join(base, *layout, *parts) for s in starts for base in ancestors(s) for layout in LAB_LAYOUTS]
    return next((p for p in tried if os.path.isfile(p)), tried[0])


def remove_tree(folder: str) -> None:
    for root, dirs, files in os.walk(folder, topdown=False):
        for f in files:
            os.remove(os.path.join(root, f))
        for d in dirs:
            os.rmdir(os.path.join(root, d))
    os.rmdir(folder)


def read_n(args: argparse.Namespace) -> tuple[int, list[str]]:
    """N = n_tries of the ledger's count row for --check and --question, from passline_ledger count run as a command."""
    folder = os.path.join(args.out, COUNT_DIR)
    os.makedirs(folder)
    done = subprocess.run([sys.executable, "-B", find_tool(LEDGER_PARTS), "count", "--ledger", args.ledger,
                           "--out", folder], capture_output=True, text=True, timeout=CHILD_LIMIT_S, check=False)
    count = os.path.join(folder, "count.parquet")
    rows = []
    if done.returncode == 0:
        with pq.ParquetFile(count) as pf:
            rows = [r for r in pf.read().to_pylist() if r["check"] == args.check and r["question"] == args.question]
    remove_tree(folder)
    if done.returncode != 0:
        return 0, [f"passline_ledger count exit {done.returncode}: {done.stderr.strip()}"]
    if not rows:
        return 0, [f"no ledger row for check {args.check} and question {args.question}"]
    return int(rows[0]["n_tries"]), []


# ---------- L3 compute ----------

def correct(p: np.ndarray, n: int, rate: float) -> dict[str, np.ndarray]:
    """multipletests fdr_by and fdr_bh over N tries: the table's p, then N - rows tries at p = 1; the table's rows out."""
    full = np.concatenate([p, np.ones(n - len(p))])
    out = {}
    for rule in ("by", "bh"):
        reject, adjusted, _, _ = multipletests(full, alpha=rate, method=f"fdr_{rule}")
        out[f"p_{rule}"] = np.asarray(adjusted, dtype=float)[: len(p)]
        out[f"kept_{rule}"] = np.asarray(reject, dtype=bool)[: len(p)]
    return out


def result_table(table: pa.Table, args: argparse.Namespace, n: int) -> pa.Table:
    p = column_floats(table, args.p)
    fixed = correct(p, n, args.rate)
    if args.t:
        tv = column_floats(table, args.t)
        t, kept_t3 = pa.array(tv, type=pa.float64()), pa.array(tv > T_BAR, type=pa.bool_())
    else:
        t, kept_t3 = pa.nulls(len(p), pa.float64()), pa.nulls(len(p), pa.bool_())
    return pa.table({
        "id": table.column(args.id), "raw_p": pa.array(p, type=pa.float64()), "t": t,
        "p_by": pa.array(fixed["p_by"]), "kept_by": pa.array(fixed["kept_by"]),
        "p_bh": pa.array(fixed["p_bh"]), "kept_bh": pa.array(fixed["kept_bh"]),
        "kept_t3": kept_t3, "n_tries": pa.array([n] * len(p), type=pa.int64()),
    })


# ---------- L4 writers ----------

def sha16(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def write_receipt(out: str, draft: dict[str, object]) -> subprocess.CompletedProcess[str]:
    """The one-row draft, then the receipt tool run as its own command into OUT_DIR/receipts."""
    folder = os.path.join(out, "receipts")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(out, "draft.parquet")
    pq.write_table(pa.Table.from_pylist([draft], schema=DRAFT_SCHEMA), path)
    return subprocess.run([sys.executable, "-B", find_tool(RECEIPT_PARTS), path, folder], capture_output=True,
                          text=True, timeout=CHILD_LIMIT_S, check=False)


# ---------- L5 entry ----------

def to_second(t: datetime.datetime) -> datetime.datetime:
    return t.replace(microsecond=0)


def run(args: argparse.Namespace) -> tuple[int, int, int, list[str], str]:
    """Reads, counts, corrects and writes; returns (exit, n_cases, n_pass, faults, results path)."""
    table, faults = read_results(args)
    if faults:
        return 2, table.num_rows, 0, faults, ""
    n, faults = read_n(args)
    path = os.path.join(args.out, "results.parquet")
    checks = (
        (n < table.num_rows, f"N {n} from the ledger is smaller than the {table.num_rows} rows"),
        (os.path.exists(path), f"output exists: {path}"),
    )
    faults = faults or [text for bad, text in checks if bad]
    if faults:
        return 3, table.num_rows, 0, faults, ""
    try:
        rows = result_table(table, args, n)
    except (ValueError, ZeroDivisionError) as exc:
        return 3, table.num_rows, 0, [f"statsmodels refused: {exc}"], ""
    pq.write_table(rows, path)
    return 0, table.num_rows, int(np.sum(rows.column("kept_by").to_numpy())), [], path


def main(argv: list[str]) -> int:
    started = datetime.datetime.now(UTC)
    args = parse_args(argv)
    os.makedirs(args.out, exist_ok=True)
    try:
        code, n_cases, n_pass, faults, path = run(args)
        draft = {"tool": TOOL, "tool_fp": sha16(file_bytes(os.path.abspath(__file__))), "check": TOOL,
                 "input_fp": sha16(file_bytes(args.input)),
                 "pass_line": f"kept by Benjamini-Yekutieli at rate {args.rate} over the ledger's N tries",
                 "pass_line_utc": to_second(started), "started_utc": to_second(started),
                 "result": "PASS" if code == 0 else "FAIL", "n_cases": n_cases, "n_pass": n_pass,
                 "n_fail": n_cases - n_pass, "run_s": (datetime.datetime.now(UTC) - started).total_seconds()}
        done = write_receipt(args.out, draft)
    except (OSError, pa.ArrowException, subprocess.TimeoutExpired) as exc:
        sys.stderr.write(f"FAILED: cannot write: {exc}\n")
        return 3
    if done.returncode != 0:
        sys.stderr.write(f"FAILED: receipt tool exit {done.returncode}: {done.stderr.strip()}\n")
        return 3
    sys.stdout.write(json.dumps({"results": path, "receipt": done.stdout.strip(), "faults": faults}) + "\n")
    if faults:
        sys.stderr.write("REFUSED: " + "; ".join(faults) + "\n")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
