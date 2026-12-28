"""row_count V0.1: how many rows of one parquet table hold each distinct value of one column.

Usage: python -B src/row_count.py --table TABLE.parquet --column NAME --out OUT_DIR
Writes OUT_DIR/counts.parquet (the value column, then n_rows; sorted by the value, the null group last),
receipt_draft.parquet and one receipt (through the lab's receipt tool, run as its own command).
Exit 0 = done, 2 = bad arguments, table unreadable or column missing (nothing written),
3 = an output name already taken in OUT_DIR, or the receipt tool refused.
"""
import argparse
import datetime
import hashlib
import subprocess
import sys
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

UTC = datetime.timezone.utc
RECEIPT_TS = pa.timestamp("s", tz="UTC")
COUNTS = "counts.parquet"
DRAFT = "receipt_draft.parquet"
TOOL = "row_count"
PASS_LINE = "n_pass = n_cases"
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", RECEIPT_TS), ("started_utc", RECEIPT_TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])


class Refused(Exception):
    """A bad argument or input: exit 2, nothing written."""


class ToolFailed(Exception):
    """An output name taken or the receipt tool failed: exit 3."""


# ---------- L5 helpers: arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog=TOOL)
    p.add_argument("--table", required=True)
    p.add_argument("--column", required=True)
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


# ---------- L2 reader ----------

def load_column(path: Path, column: str) -> pa.Table:
    """The one named column of the table, read only; refused when unreadable or when the column is missing."""
    try:
        with pq.ParquetFile(str(path)) as pf:
            if column not in pf.schema_arrow.names:
                raise Refused(f"--column {column} is not a column of the table")
            return pf.read(columns=[column])
    except (OSError, pa.ArrowException) as exc:
        raise Refused(f"cannot read table: {exc}") from exc


# ---------- L3 compute ----------

def count_values(table: pa.Table, column: str) -> pa.Table:
    """One row per distinct value (null one group) with n_rows, sorted ascending by the value, the null row last."""
    grouped = table.group_by(column).aggregate([([], "count_all")])
    counted = pa.table({column: grouped.column(column), "n_rows": grouped.column("count_all")},
                       schema=pa.schema([table.schema.field(column), pa.field("n_rows", pa.int64())]))
    return counted.sort_by([(column, "ascending")])  # pyarrow's default places nulls at the end


# ---------- L4 writers ----------

def write_new(table: pa.Table, path: Path) -> None:
    """Exclusive create: never replaces a file."""
    with path.open("xb") as fh:
        pq.write_table(table, fh)


def fingerprint(path: Path) -> str:
    """sha16: the first 16 hex of the sha256 of a file's bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def ancestors(path: Path) -> list[Path]:
    """The folder itself and every folder above it, nearest first."""
    start = path.resolve()
    return [start, *start.parents]


def find_lab_tool(name: str) -> Path:
    """A sibling lab tool's src/<name>.py, searched above this code and above the working folder, nearest first."""
    tried = [base.joinpath(*layout, name, "src", f"{name}.py")
             for start in (Path(__file__).parent, Path.cwd()) for base in ancestors(start) for layout in LAB_LAYOUTS]
    found = next((p for p in tried if p.is_file()), None)
    if found is None:
        raise ToolFailed(f"lab tool {name} not found above {Path(__file__).parent} or {Path.cwd()}")
    return found


def draft_table(n_cases: int, n_pass: int, fps: tuple[str, str], started: datetime.datetime,
                run_s: float) -> pa.Table:
    """The one-row draft: n_cases = input rows, n_pass = sum of n_rows, PASS when they are equal."""
    n_fail = n_cases - n_pass
    row = {"tool": TOOL, "tool_fp": fps[0], "check": TOOL, "input_fp": fps[1], "pass_line": PASS_LINE,
           "pass_line_utc": started, "started_utc": started, "result": "PASS" if n_fail == 0 else "FAIL",
           "n_cases": n_cases, "n_pass": n_pass, "n_fail": n_fail, "run_s": run_s}
    return pa.Table.from_pylist([row], schema=DRAFT_SCHEMA)


def write_receipt(draft: pa.Table, out: Path) -> str:
    """The draft in OUT_DIR, then the receipt tool run as its own command; its stdout."""
    write_new(draft, out / DRAFT)
    cmd = [sys.executable, "-B", str(find_lab_tool("receipt")), str(out / DRAFT), str(out)]
    done = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise ToolFailed(f"receipt tool exit {done.returncode}: {done.stderr.strip()}")
    return done.stdout


def refuse(code: int, why: str) -> int:
    sys.stderr.write(f"REFUSED: {why}\n")
    return code


# ---------- L5 entry ----------

def main(argv: list[str] | None = None) -> int:
    started = datetime.datetime.now(UTC).replace(microsecond=0)
    clock = time.perf_counter()
    args = parse_args(sys.argv[1:] if argv is None else argv)
    table_path, out = Path(args.table), Path(args.out)
    try:
        if not out.is_dir():
            raise Refused(f"OUT_DIR is not a folder: {out}")
        table = load_column(table_path, args.column)
    except Refused as exc:
        return refuse(2, str(exc))
    taken = [n for n in (COUNTS, DRAFT) if (out / n).exists()]
    if taken:
        return refuse(3, f"OUT_DIR already holds {taken}")
    counts = count_values(table, args.column)
    n_pass = sum(counts.column("n_rows").to_pylist())
    try:
        write_new(counts, out / COUNTS)
        fps = (fingerprint(Path(__file__)), fingerprint(table_path))
        draft = draft_table(table.num_rows, n_pass, fps, started, time.perf_counter() - clock)
        done = write_receipt(draft, out)
    except (ToolFailed, OSError) as exc:
        return refuse(3, str(exc))
    sys.stdout.write(str(out / COUNTS) + "\n" + done)
    return 0


if __name__ == "__main__":
    sys.exit(main())
