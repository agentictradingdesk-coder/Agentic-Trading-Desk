"""compare V0.1: are two parquet tables with the same key columns the same?

Usage: python -B src/compare.py --first A.parquet --second B.parquet --keys K1[,K2] [--tol COL=ABS[,..]] --out OUT_DIR
Writes OUT_DIR/only_first.parquet, only_second.parquet, cells.parquet and one receipt (through the receipt tool).
Exit 0 = done (PASS or FAIL), 2 = bad arguments or input (nothing written), 3 = OUT_DIR missing, a name taken,
or a write failed.
"""
import argparse
import datetime
import hashlib
import math
import os
import subprocess
import sys
import time

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

OUTPUTS = ("only_first.parquet", "only_second.parquet", "cells.parquet")
DRAFT = "draft.parquet"
RECEIPTS = "receipts"
RECEIPT_PARTS = ("receipt", "src", "receipt.py")
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
TS = pa.timestamp("s", tz="UTC")
PASS_LINE = "no row is in one table only and no cell differs"
CHECK = "same_tables"
RECEIPT_LIMIT_S = 60


# ---------- L5 helpers: arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="compare")
    p.add_argument("--first", required=True)
    p.add_argument("--second", required=True)
    p.add_argument("--keys", required=True)
    p.add_argument("--tol", default="")
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


def parse_tol(text: str) -> tuple[dict[str, float], list[str]]:
    """COL=ABS,COL2=ABS -> {col: abs}; a fault for every part that is not a finite tolerance >= 0."""
    tol: dict[str, float] = {}
    faults: list[str] = []
    for part in [p for p in text.split(",") if p.strip()]:
        name, _, value = part.partition("=")
        try:
            number = float(value)
        except ValueError:
            number = float("nan")
        if not math.isfinite(number) or number < 0:
            faults.append(f"tolerance for {name} must be a finite number >= 0, got {value!r}")
        tol[name.strip()] = number
    return tol, faults


# ---------- L2 reader ----------

def load(path: str) -> pa.Table:
    """The whole table: compare is generic, so every column is named and read."""
    with pq.ParquetFile(path) as pf:
        return pf.read(columns=pf.schema_arrow.names)


# ---------- L3 check ----------

def same_type(x: pa.DataType, y: pa.DataType) -> bool:
    """Types are equal; two timestamps need only the same zone (the unit may differ)."""
    if pa.types.is_timestamp(x) and pa.types.is_timestamp(y):
        return x.tz == y.tz
    return x == y


def is_number(t: pa.DataType) -> bool:
    return pa.types.is_integer(t) or pa.types.is_floating(t)


def duplicate_faults(table: pa.Table, keys: list[str], side: str) -> list[str]:
    distinct = table.select(keys).group_by(keys).aggregate([]).num_rows
    return [] if distinct == table.num_rows else [f"{side} table has {table.num_rows - distinct} duplicate keys"]


def check_inputs(a: pa.Table, b: pa.Table, keys: list[str], tol: dict[str, float]) -> list[str]:
    """Every fault of F7 that the two tables, the keys and the tolerances show; no I/O."""
    if set(a.column_names) != set(b.column_names):
        return [f"column names differ: {sorted(a.column_names)} vs {sorted(b.column_names)}"]
    faults = [f"key column {k} not in the tables" for k in keys if k not in a.column_names]
    faults += [f"column {n} is {a.schema.field(n).type} in first, {b.schema.field(n).type} in second"
               for n in a.column_names if not same_type(a.schema.field(n).type, b.schema.field(n).type)]
    faults += [f"--tol column {c} is not a number column of the tables" for c in tol
               if c not in a.column_names or c in keys or not is_number(a.schema.field(c).type)]
    if faults:
        return faults
    return duplicate_faults(a, keys, "first") + duplicate_faults(b, keys, "second")


# ---------- L3 compute ----------

def fn(name: str, *args: pa.ChunkedArray | pa.Scalar) -> pa.ChunkedArray:
    """One pyarrow compute function by its name (the typed stubs do not list the generated ones)."""
    return pc.call_function(name, list(args))


def to_seconds(table: pa.Table) -> pa.Table:
    """Every timestamp column floored to the second and stored in seconds (CL01), its zone kept."""
    for i, f in enumerate(table.schema):
        if pa.types.is_timestamp(f.type):
            floored = pc.call_function("floor_temporal", [table.column(i)], pc.RoundTemporalOptions(unit="second"))
            table = table.set_column(i, f.name, floored.cast(pa.timestamp("s", tz=f.type.tz)))
    return table


def row_name(keys: list[str], names: list[str]) -> str:
    """A column name for the row index that is in neither the keys nor the columns."""
    name = "_row"
    while name in keys or name in names:
        name += "_"
    return name


def only_rows(orig: pa.Table, norm: pa.Table, other: pa.Table, keys: list[str]) -> pa.Table:
    """The rows of orig (as read) whose key is not in other, sorted by the keys."""
    idx = row_name(keys, orig.column_names)
    left = norm.select(keys).append_column(idx, pa.array(range(norm.num_rows), pa.int64()))
    anti = left.join(other.select(keys), keys, join_type="left anti")
    return orig.take(anti.column(idx)).sort_by([(k, "ascending") for k in keys])


def differs(x: pa.ChunkedArray, y: pa.ChunkedArray, tol: float | None) -> pa.ChunkedArray:
    """True where a cell differs: null equals only null, NaN equals NaN, |x - y| <= tol is equal."""
    eq = fn("equal", x, y)
    if pa.types.is_floating(x.type):
        eq = fn("or", eq, fn("and", fn("is_nan", x), fn("is_nan", y)))
    if tol is not None:
        gap = fn("abs", fn("subtract", x.cast(pa.float64()), y.cast(pa.float64())))
        eq = fn("or", eq, fn("less_equal", gap, pa.scalar(tol)))
    both_null = fn("and", fn("is_null", x), fn("is_null", y))
    return fn("invert", fn("or", both_null, fn("coalesce", eq, pa.scalar(False))))


def value_text(values: pa.ChunkedArray) -> pa.ChunkedArray:
    """The one text form of a value in cells.parquet; null stays null."""
    return values.cast(pa.string())


def cells_schema(a: pa.Table, keys: list[str]) -> pa.Schema:
    fields = [a.schema.field(k) for k in keys]
    return pa.schema(fields + [("column", pa.string()), ("first", pa.string()), ("second", pa.string())])


def diff_cells(a: pa.Table, b: pa.Table, keys: list[str], tol: dict[str, float]) -> tuple[pa.Table, int, int]:
    """On the matched keys: the differing cells table, the matched count and the count of matched keys with a cell."""
    cols = [n for n in a.column_names if n not in keys]
    left = a.select(keys + cols).rename_columns(keys + [f"a{i}" for i in range(len(cols))])
    right = b.select(keys + cols).rename_columns(keys + [f"b{i}" for i in range(len(cols))])
    joined = left.join(right, keys, join_type="inner")
    schema = cells_schema(a, keys)
    parts = [schema.empty_table()]
    for i, name in enumerate(cols):
        sel = joined.filter(differs(joined.column(f"a{i}"), joined.column(f"b{i}"), tol.get(name)))
        arrays = [sel.column(k) for k in keys]
        arrays += [pa.repeat(pa.scalar(name), sel.num_rows), value_text(sel.column(f"a{i}")),
                   value_text(sel.column(f"b{i}"))]
        parts.append(pa.Table.from_arrays(arrays, schema=schema))
    cells = pa.concat_tables(parts).sort_by([(k, "ascending") for k in keys] + [("column", "ascending")])
    bad_keys = cells.select(keys).group_by(keys).aggregate([]).num_rows
    return cells, joined.num_rows, bad_keys


# ---------- fingerprints ----------

def file_sha(paths: list[str]) -> str:
    """sha16 of the bytes of the files, in order."""
    h = hashlib.sha256()
    for path in paths:
        with open(path, "rb") as fh:
            for block in iter(lambda: fh.read(1 << 20), b""):
                h.update(block)
    return h.hexdigest()[:16]


# ---------- L4 writers ----------

def taken_names(out: str) -> list[str]:
    return [n for n in OUTPUTS + (DRAFT, RECEIPTS) if os.path.exists(os.path.join(out, n))]


def write_parquet(table: pa.Table, path: str) -> None:
    """Exclusive create; the close is inside the caller's try (a small file shows a full disk only at close)."""
    with open(path, "xb") as fh:
        pq.write_table(table, fh)


def draft_table(counts: dict[str, int], fps: tuple[str, str], started: datetime.datetime, run_s: float) -> pa.Table:
    """The one-row draft in the receipt tool's DRAFT_SCHEMA order."""
    n_cases, n_pass = counts["n_cases"], counts["n_pass"]
    row = {"tool": "compare", "tool_fp": fps[0], "check": CHECK, "input_fp": fps[1], "pass_line": PASS_LINE,
           "pass_line_utc": started, "started_utc": started, "result": "PASS" if counts["clean"] else "FAIL",
           "n_cases": n_cases, "n_pass": n_pass, "n_fail": n_cases - n_pass, "run_s": run_s}
    schema = pa.schema([(k, TS if k.endswith("_utc") else pa.float64() if k == "run_s"
                         else pa.int64() if k.startswith("n_") else pa.string()) for k in row])
    return pa.Table.from_pylist([row], schema=schema)


def ancestors(path: str) -> list[str]:
    """The folder itself and every folder above it, nearest first."""
    found = [os.path.abspath(path)]
    while os.path.dirname(found[-1]) != found[-1]:
        found.append(os.path.dirname(found[-1]))
    return found


def find_receipt_tool(starts: list[str]) -> str:
    """The lab's receipt tool, from the lab's tools folder above any of the start folders, nearest first.

    Searching upward holds when src/ is copied inside the tool's home (the keeper's mutant copy). When none is
    found, the path where it was first looked for (the run then fails with exit 3 and names it).
    """
    tried = [os.path.join(base, *layout, *RECEIPT_PARTS)
             for start in starts for base in ancestors(start) for layout in LAB_LAYOUTS]
    return next((p for p in tried if os.path.isfile(p)), tried[0])


RECEIPT_TOOL = ""  # empty: found at the run (run_receipt), so the search runs inside the run, never at import


def run_receipt(draft: str, folder: str) -> subprocess.CompletedProcess[str]:
    tool = RECEIPT_TOOL or find_receipt_tool([os.path.dirname(os.path.abspath(__file__)), os.getcwd()])
    cmd = [sys.executable, "-B", tool, draft, folder]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=RECEIPT_LIMIT_S, check=False)


def refuse(code: int, faults: list[str]) -> int:
    sys.stderr.write("REFUSED: " + "; ".join(faults) + "\n")
    return code


# ---------- L5 entry ----------

def compare(a: pa.Table, b: pa.Table, keys: list[str], tol: dict[str, float]) -> tuple[list[pa.Table], dict[str, int]]:
    """The three output tables and the counts."""
    na, nb = to_seconds(a), to_seconds(b)
    only_a = only_rows(a, na, nb, keys)
    only_b = only_rows(b, nb, na, keys)
    cells, matched, bad = diff_cells(na, nb, keys, tol)
    counts = {"n_cases": a.num_rows + b.num_rows - matched, "n_pass": matched - bad,
              "clean": int(only_a.num_rows == 0 and only_b.num_rows == 0 and cells.num_rows == 0)}
    return [only_a, only_b, cells], counts


def main(argv: list[str]) -> int:
    started = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    clock = time.monotonic()
    args = parse_args(argv)
    keys = [k.strip() for k in args.keys.split(",") if k.strip()]
    tol, faults = parse_tol(args.tol)
    if faults or not keys:
        return refuse(2, faults or ["--keys names no column"])
    try:
        a, b = load(args.first), load(args.second)
    except (OSError, pa.ArrowException) as exc:
        return refuse(2, [f"cannot read input: {exc}"])
    faults = check_inputs(a, b, keys, tol)
    if faults:
        return refuse(2, faults)
    if not os.path.isdir(args.out) or taken_names(args.out):
        return refuse(3, [f"OUT_DIR missing or names taken: {args.out} {taken_names(args.out)}"])
    tables, counts = compare(a, b, keys, tol)
    fps = (file_sha([os.path.abspath(__file__)]), file_sha([args.first, args.second]))
    draft = os.path.join(args.out, DRAFT)
    try:
        for table, name in zip(tables, OUTPUTS, strict=True):
            write_parquet(table, os.path.join(args.out, name))
        write_parquet(draft_table(counts, fps, started, time.monotonic() - clock), draft)
        os.mkdir(os.path.join(args.out, RECEIPTS))
        done = run_receipt(draft, os.path.join(args.out, RECEIPTS))
    except (OSError, subprocess.TimeoutExpired) as exc:
        return refuse(3, [f"cannot write outputs: {exc}"])
    if done.returncode != 0:
        return refuse(3, [f"receipt tool exit {done.returncode}: {done.stderr.strip()}"])
    sys.stdout.write(done.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
