"""planted_errors V0.1: does a check catch wrong input it was not told about?

Usage: python -B src/planted_errors.py --check "CMD {input} {output}" --input IN.parquet --plants PLANTS.parquet
       --seed S --key COLS [--time COL] --out OUT_DIR
Plants errors in a copy of the table, runs the check on the copy, matches its keyed findings to the plants.
Writes OUT_DIR/results.parquet, kinds.parquet, plants.parquet (after the check ended), receipt_draft.parquet and one
receipt (through the receipt tool, run as its own command).
Exit 0 = done (PASS or FAIL receipt), 2 = bad arguments or input, or an output already in OUT_DIR (nothing written),
3 = the receipt tool failed (outputs kept).
"""
import argparse
import datetime
import hashlib
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

UTC = datetime.timezone.utc
RECEIPT_TS = pa.timestamp("s", tz="UTC")
VALUE_KINDS = ("wrong_value", "missing_value", "jump")
TIME_KINDS = ("time_out_of_order", "extra_event")
KINDS = ("wrong_value", "missing_value", "duplicated_row", "removed_row", "time_out_of_order", "jump", "extra_event")
RESULTS = "results.parquet"
KINDS_FILE = "kinds.parquet"
PLANTS = "plants.parquet"
DRAFT = "receipt_draft.parquet"
CHECK = "planted_errors"
PASS_LINE = "every plant caught and no false alarm"
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))


class Refused(Exception):
    """A bad argument or input: exit 2, nothing written."""


class ToolFailed(Exception):
    """The receipt tool failed: exit 3."""


# ---------- L5 helpers: arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="planted_errors")
    p.add_argument("--check", required=True)
    p.add_argument("--input", required=True)
    p.add_argument("--plants", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--key", required=True)
    p.add_argument("--time")
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


def names(text: str | None) -> list[str]:
    return [n.strip() for n in (text or "").split(",") if n.strip()]


# ---------- L2 readers ----------

def load_table(path: Path) -> pa.Table:
    """The whole table: the tool is generic, so every column is named and read."""
    with pq.ParquetFile(str(path)) as pf:
        return pf.read(columns=pf.schema_arrow.names)


def read_or_refuse(path: str, what: str) -> pa.Table:
    try:
        return load_table(Path(path))
    except (OSError, pa.ArrowException) as exc:
        raise Refused(f"cannot read {what}: {exc}") from exc


def read_findings(path: Path, key_schema: pa.Schema) -> set[tuple] | None:
    """The finding keys, cast to the copy's key types; None when the findings are missing or unreadable."""
    try:
        found = load_table(path).select(key_schema.names).cast(key_schema)
    except (OSError, pa.ArrowException, KeyError) as exc:
        sys.stderr.write(f"findings unreadable: {exc}\n")
        return None
    cols = [found.column(n).to_pylist() for n in key_schema.names]
    return set(zip(*cols, strict=True))


# ---------- L3 compute: refusals ----------

def is_numeric(kind: pa.DataType) -> bool:
    return pa.types.is_integer(kind) or pa.types.is_floating(kind)


def entry_faults(entry: dict[str, Any], table: pa.Table, keys: list[str], time_col: str | None) -> list[str]:
    """Every F1 fault of one plant list entry."""
    kind, n = entry["kind"], entry["n"]
    if kind not in KINDS:
        return [f"unknown plant kind {kind!r}"]
    faults = [] if isinstance(n, int) and n >= 1 else [f"{kind}: n must be 1 or more, got {n}"]
    if kind in TIME_KINDS and time_col is None:
        faults.append(f"{kind} needs --time")
    if kind not in VALUE_KINDS:
        return faults
    cols = names(entry["columns"])
    if not cols:
        faults.append(f"{kind}: no column listed")
    faults += [f"{kind}: column {c} is not in the table" for c in cols if c not in table.column_names]
    faults += [f"{kind}: column {c} is a --key column" for c in cols if c in keys]
    if kind == "jump":
        if entry["size"] is None:
            faults.append("jump: no size given")
        faults += [f"jump: column {c} is not numeric" for c in cols
                   if c in table.column_names and not is_numeric(table.schema.field(c).type)]
    return faults


def plant_faults(table: pa.Table, entries: list[dict], keys: list[str], args: argparse.Namespace) -> list[str]:
    """Every F1 fault, before any output."""
    faults = [] if "{input}" in args.check and "{output}" in args.check else ["--check must hold {input} and {output}"]
    if not keys:
        faults.append("--key names no column")
    faults += [f"--key column {k} is not in the table" for k in keys if k not in table.column_names]
    if not entries:
        faults.append("the plant list is empty")
    for entry in entries:
        faults += entry_faults(entry, table, keys, args.time)
    timed = any(e["kind"] in TIME_KINDS for e in entries)
    if timed and args.time is not None and args.time not in table.column_names:
        faults.append(f"--time column {args.time} is not in the table")
    if not faults:
        need = sum(e["n"] * (2 if e["kind"] in TIME_KINDS else 1) for e in entries)
        if need > table.num_rows:
            faults.append(f"too few rows: the plants need {need}, the table has {table.num_rows}")
    return faults


# ---------- L3 compute: plants ----------

def time_numbers(column: pa.ChunkedArray) -> list[Any]:
    """The --time values as numbers to compare and halve: times as their stored integer, numbers as they are."""
    if is_numeric(column.type):
        return column.to_pylist()
    try:
        return column.cast(pa.int64()).to_pylist()
    except pa.ArrowException as exc:
        raise Refused(f"--time column of type {column.type} is not a time or a number") from exc


def midpoint(a: Any, b: Any, kind: pa.DataType) -> Any:
    """The time halfway from a to b, as a value of the column's type."""
    if pa.types.is_floating(kind):
        return (a + b) / 2
    return pa.array([a + (b - a) // 2], pa.int64()).cast(kind)[0].as_py()


class Planter:
    """Draws the plants with one default_rng(seed) and records them on the original row numbers."""

    def __init__(self, table: pa.Table, keys: list[str], time_col: str | None, seed: int) -> None:
        self.table = table
        self.keys = keys
        self.time_col = time_col
        self.rng = np.random.default_rng(seed)
        self.used = np.zeros(table.num_rows, dtype=bool)
        self.later = np.zeros(table.num_rows, dtype=bool)
        self.times: list[Any] = []
        if time_col is not None and time_col in table.column_names:
            t = time_numbers(table.column(time_col))
            self.times = t
            self.later[:-1] = [x is not None and y is not None and y > x for x, y in zip(t[:-1], t[1:], strict=True)]
        self.edits: dict[str, dict[int, Any]] = {}
        self.removed: set[int] = set()
        self.doubled: set[int] = set()
        self.swapped: set[int] = set()
        self.extra: dict[int, Any] = {}
        self.records: list[dict] = []

    def pick(self, ok: np.ndarray, kind: str, pair: bool) -> int:
        """One row drawn without repeat among the rows ok allows; with pair, the next row is taken too."""
        free = ~self.used
        if pair:
            free[:-1] &= ~self.used[1:]
            free[-1] = False
        rows = np.flatnonzero(ok & free)
        if rows.size == 0:
            raise Refused(f"too few rows left for a {kind} plant")
        row = int(rows[self.rng.integers(rows.size)])
        self.used[row] = True
        if pair:
            self.used[row + 1] = True
        return row

    def key_of(self, row: int) -> dict[str, Any]:
        return {k: self.table.column(k)[row].as_py() for k in self.keys}

    def record(self, kind: str, column: str, key: dict[str, Any], old: Any, new: Any) -> None:
        text = ["" if v is None else str(v) for v in (old, new)]
        self.records.append({"kind": kind, "column": column, **key, "old": text[0], "new": text[1]})

    def value_plant(self, entry: dict[str, Any]) -> None:
        kind = entry["kind"]
        cols = names(entry["columns"])
        col = cols[int(self.rng.integers(len(cols)))]
        values = self.table.column(col).to_pylist()
        row = self.pick(np.array([v is not None for v in values], dtype=bool), kind, False)
        old = values[row]
        if kind == "missing_value":
            new = None
        elif kind == "jump":
            new = old + entry["size"]
            if pa.types.is_integer(self.table.schema.field(col).type):
                new = int(new)
        else:
            others = list(dict.fromkeys(v for v in values if v is not None and v != old))
            if not others:
                raise Refused(f"wrong_value: column {col} has no other value")
            new = others[int(self.rng.integers(len(others)))]
        self.edits.setdefault(col, {})[row] = new
        self.record(kind, col, self.key_of(row), old, new)

    def row_plant(self, kind: str) -> None:
        anywhere = np.ones(self.table.num_rows, dtype=bool)
        if kind in TIME_KINDS:
            row = self.pick(self.later, kind, True)
        else:
            row = self.pick(anywhere, kind, False)
        key = self.key_of(row)
        if kind == "removed_row":
            self.removed.add(row)
        elif kind == "duplicated_row":
            self.doubled.add(row)
        elif kind == "time_out_of_order":
            self.swapped.add(row)
        else:
            self.extra_event(row, key)
            return
        self.record(kind, "", key, None, None)

    def extra_event(self, row: int, key: dict[str, Any]) -> None:
        col = str(self.time_col)
        kind = self.table.schema.field(col).type
        old = self.table.column(col)[row].as_py()
        new = midpoint(self.times[row], self.times[row + 1], kind)
        self.extra[row] = new
        if col in key:
            key[col] = new
        self.record("extra_event", "", key, old, new)

    def plant(self, entries: list[dict]) -> None:
        for entry in entries:
            for _ in range(entry["n"]):
                if entry["kind"] in VALUE_KINDS:
                    self.value_plant(entry)
                else:
                    self.row_plant(entry["kind"])

    def copy(self) -> pa.Table:
        """The planted copy: value edits in place, then the rows in file order with the row plants made."""
        table = self.table
        for col, edits in self.edits.items():
            values = table.column(col).to_pylist()
            for row, value in edits.items():
                values[row] = value
            i = table.column_names.index(col)
            table = table.set_column(i, col, pa.array(values, type=table.schema.field(col).type))
        extras = sorted(self.extra)
        parts = [table]
        if extras:
            new_rows = table.take(extras)
            col = str(self.time_col)
            i = table.column_names.index(col)
            times = pa.array([self.extra[r] for r in extras], type=table.schema.field(col).type)
            parts.append(new_rows.set_column(i, col, times))
        extra_at = {r: table.num_rows + j for j, r in enumerate(extras)}
        order: list[int] = []
        row = 0
        while row < table.num_rows:
            if row in self.swapped:
                order += [row + 1, row]
                row += 2
                continue
            if row not in self.removed:
                order.append(row)
            if row in self.doubled:
                order.append(row)
            if row in extra_at:
                order.append(extra_at[row])
            row += 1
        return pa.concat_tables(parts).take(order)


# ---------- L3 compute: matching and counts ----------

def sort_key(key: tuple) -> tuple:
    return tuple((v is None, v) for v in key)


def match(records: list[dict], keys: list[str], found: set[tuple] | None) -> list[dict]:
    """One row per plant (caught or missed), then one per finding key that matches no plant (false_alarm)."""
    seen = found or set()
    plant_keys = {tuple(r[k] for k in keys) for r in records}
    rows = [{"kind": r["kind"], "column": r["column"], **{k: r[k] for k in keys},
             "outcome": "caught" if tuple(r[k] for k in keys) in seen else "missed"} for r in records]
    for key in sorted(seen - plant_keys, key=sort_key):
        rows.append({"kind": "", "column": "", **dict(zip(keys, key, strict=True)), "outcome": "false_alarm"})
    return rows


def per_kind(entries: list[dict], rows: list[dict]) -> list[dict]:
    """caught, missed and false alarms per kind of the plant list, the false alarm row (kind empty) last."""
    kinds = [*dict.fromkeys(e["kind"] for e in entries), ""]
    counts = [{"kind": k, "caught": 0, "missed": 0, "false_alarms": 0} for k in kinds]
    at = {k: c for k, c in zip(kinds, counts, strict=True)}
    for r in rows:
        at[r["kind"]]["false_alarms" if r["outcome"] == "false_alarm" else r["outcome"]] += 1
    return counts


# ---------- L4 runners and writers ----------

def run_check(command: str, src: Path, dst: Path) -> None:
    """The check under test, once, on the planted copy; its failure is only reported."""
    parts = [p.replace("{input}", str(src)).replace("{output}", str(dst)) for p in shlex.split(command)]
    done = subprocess.run(parts, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        sys.stderr.write(f"check exit {done.returncode}: {done.stderr.strip()}\n")
        dst.unlink(missing_ok=True)


def ancestors(path: Path) -> list[Path]:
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


def write_new(table: pa.Table, path: Path) -> None:
    """Exclusive create: never replaces a file."""
    with path.open("xb") as fh:
        pq.write_table(table, fh)


def fingerprint(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def write_outputs(out: Path, key_schema: pa.Schema, rows: list[dict], counts: list[dict],
                  records: list[dict]) -> None:
    text = pa.string()
    res_schema = pa.schema([("kind", text), ("column", text), *key_schema, ("outcome", text)])
    kinds_schema = pa.schema([("kind", text), ("caught", pa.int64()), ("missed", pa.int64()),
                              ("false_alarms", pa.int64())])
    plants_schema = pa.schema([("kind", text), ("column", text), *key_schema, ("old", text), ("new", text)])
    write_new(pa.Table.from_pylist(rows, schema=res_schema), out / RESULTS)
    write_new(pa.Table.from_pylist(counts, schema=kinds_schema), out / KINDS_FILE)
    write_new(pa.Table.from_pylist(records, schema=plants_schema), out / PLANTS)


def draft_table(rows: list[dict], fps: tuple[str, str], started: datetime.datetime, run_s: float) -> pa.Table:
    """The one-row draft in the receipt tool's DRAFT_SCHEMA order."""
    n_pass = sum(1 for r in rows if r["outcome"] == "caught")
    n_fail = len(rows) - n_pass
    row = {"tool": CHECK, "tool_fp": fps[0], "check": CHECK, "input_fp": fps[1], "pass_line": PASS_LINE,
           "pass_line_utc": started, "started_utc": started, "result": "PASS" if n_fail == 0 else "FAIL",
           "n_cases": len(rows), "n_pass": n_pass, "n_fail": n_fail, "run_s": run_s}
    schema = pa.schema([(k, RECEIPT_TS if k.endswith("_utc") else pa.float64() if k == "run_s"
                         else pa.int64() if k.startswith("n_") else pa.string()) for k in row])
    return pa.Table.from_pylist([row], schema=schema)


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

def prepare(args: argparse.Namespace) -> tuple[pa.Table, list[dict], list[str], Planter]:
    """Read, refuse and draw: everything before any output."""
    table = read_or_refuse(args.input, "input")
    entries = read_or_refuse(args.plants, "plant list").to_pylist()
    for entry in entries:
        for field in ("kind", "n", "columns", "size"):
            entry.setdefault(field, None)
    keys = names(args.key)
    faults = plant_faults(table, entries, keys, args)
    if faults:
        raise Refused("\n".join(faults))
    planter = Planter(table, keys, args.time, args.seed)
    planter.plant(entries)
    return table, entries, keys, planter


def main(argv: list[str] | None = None) -> int:
    started = datetime.datetime.now(UTC).replace(microsecond=0)
    clock = time.monotonic()
    args = parse_args(sys.argv[1:] if argv is None else argv)
    out = Path(args.out)
    try:
        if not out.is_dir():
            raise Refused(f"OUT_DIR is not a folder: {args.out}")
        taken = [n for n in (RESULTS, KINDS_FILE, PLANTS, DRAFT) if (out / n).exists()]
        if taken:
            raise Refused(f"OUT_DIR already holds {taken}")
        table, entries, keys, planter = prepare(args)
    except Refused as exc:
        return refuse(2, str(exc))
    key_schema = pa.schema([table.schema.field(k) for k in keys])
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp) / "copy.parquet", Path(tmp) / "findings.parquet"
        pq.write_table(planter.copy(), str(src))
        run_check(args.check, src, dst)
        found = read_findings(dst, key_schema) if dst.exists() else None
    rows = match(planter.records, keys, found)
    try:
        write_outputs(out, key_schema, rows, per_kind(entries, rows), planter.records)
        fps = (fingerprint(Path(__file__)), fingerprint(Path(args.input)))
        done = write_receipt(draft_table(rows, fps, started, time.monotonic() - clock), out)
    except (ToolFailed, OSError) as exc:
        return refuse(3, str(exc))
    sys.stdout.write(done)
    return 0


if __name__ == "__main__":
    sys.exit(main())
