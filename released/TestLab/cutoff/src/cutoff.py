"""cutoff V0.1: does a tool with one parquet table in and out give the same rows at or before a cut with and without
the later input rows?

Usage: python -B src/cutoff.py --run "TOOL {input} {output}" --input IN.parquet --in-time COL --out-time COL
       --key COLS (--cuts T1,T2 | --random N --seed S) --out OUT_DIR
Writes OUT_DIR/findings.parquet, cuts.parquet, receipt_draft.parquet and one receipt (through the receipt tool).
Each tool run, each comparison (the compare tool) and the receipt are run as their own commands.
Exit 0 = done (PASS or FAIL receipt), 2 = bad arguments or input (nothing written), 3 = an output name already taken
in OUT_DIR, or the compare or receipt tool failed.
"""
import argparse
import datetime
import hashlib
import random
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

import passthrough

UTC = datetime.timezone.utc
CUT_TYPE = pa.timestamp("us", tz="UTC")
RECEIPT_TS = pa.timestamp("s", tz="UTC")
FINDINGS = "findings.parquet"
CUTS = "cuts.parquet"
DRAFT = "receipt_draft.parquet"
PLANT = "planted_next"
CUT_COL = "__cutoff_cut__"
CHECK = "cutoff"
PASS_LINE = "n_fail = 0 and planted caught"
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
FINDINGS_SCHEMA = pa.schema([("cut", CUT_TYPE), ("key", pa.string()), ("column", pa.string()),
                             ("with_later", pa.string()), ("without_later", pa.string()), ("planted", pa.bool_())])
CUTS_SCHEMA = pa.schema([("cut", CUT_TYPE), ("n_rows_full", pa.int64()), ("n_rows_cut", pa.int64()),
                         ("n_findings", pa.int64()), ("planted", pa.bool_())])


class Refused(Exception):
    """A bad argument or input: exit 2, nothing written."""


class ToolFailed(Exception):
    """The compare or the receipt tool failed: exit 3."""


# ---------- L5 helpers: arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="cutoff")
    p.add_argument("--run", required=True)
    p.add_argument("--input", required=True)
    p.add_argument("--in-time", required=True)
    p.add_argument("--out-time", required=True)
    p.add_argument("--key", required=True)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--cuts")
    group.add_argument("--random", type=int)
    p.add_argument("--seed", type=int)
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


def parse_cut(text: str) -> datetime.datetime:
    """One cut time as a UTC datetime; a time with no zone is refused."""
    try:
        value = datetime.datetime.fromisoformat(text.strip())
    except ValueError as exc:
        raise Refused(f"cut time {text!r} is not an ISO time") from exc
    if value.tzinfo is None:
        raise Refused(f"cut time {text!r} has no zone; give UTC")
    return value.astimezone(UTC)


def as_utc(value: datetime.datetime) -> datetime.datetime:
    """A time read from a column as UTC: a time with no zone is taken as UTC."""
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


def random_cuts(table: pa.Table, col: str, count: int, seed: int) -> list[datetime.datetime]:
    """count distinct values of the input time column (all when fewer), drawn with random.Random(seed)."""
    distinct = sorted(as_utc(v) for v in pc.call_function("unique", [table.column(col)]).to_pylist() if v is not None)
    return random.Random(seed).sample(distinct, min(count, len(distinct)))


def load_table(path: Path) -> pa.Table:
    """The whole table: cutoff is generic, so every column is named and read."""
    with pq.ParquetFile(str(path)) as pf:
        return pf.read(columns=pf.schema_arrow.names)


def read_input(args: argparse.Namespace) -> pa.Table:
    """L2: the input table, refused when unreadable or when --in-time is not a time column of it."""
    try:
        table = load_table(Path(args.input))
    except (OSError, pa.ArrowException) as exc:
        raise Refused(f"cannot read input: {exc}") from exc
    if args.in_time not in table.column_names:
        raise Refused(f"--in-time {args.in_time} is not a column of the input")
    if not pa.types.is_timestamp(table.schema.field(args.in_time).type):
        raise Refused(f"--in-time {args.in_time} is not a time column")
    return table


def cut_list(args: argparse.Namespace, table: pa.Table) -> list[datetime.datetime]:
    """The cuts, sorted and distinct, from --cuts or from --random with --seed."""
    if args.cuts is not None:
        found = [parse_cut(t) for t in args.cuts.split(",") if t.strip()]
    elif args.seed is None or args.random < 1:
        raise Refused("--random needs a count of 1 or more and --seed")
    else:
        found = random_cuts(table, args.in_time, args.random, args.seed)
    if not found:
        raise Refused("no cut time given")
    return sorted(set(found))


def check_args(args: argparse.Namespace) -> tuple[pa.Table, list[datetime.datetime]]:
    """Every refusal before any output: the run text, OUT_DIR, the input and the cuts."""
    if "{input}" not in args.run or "{output}" not in args.run:
        raise Refused("--run must hold {input} and {output}")
    if not Path(args.out).is_dir():
        raise Refused(f"OUT_DIR is not a folder: {args.out}")
    if not [k for k in args.key.split(",") if k.strip()]:
        raise Refused("--key names no column")
    table = read_input(args)
    return table, cut_list(args, table)


# ---------- L3 compute ----------

def keep_until(table: pa.Table, col: str, cut: datetime.datetime) -> pa.Table:
    """The rows whose time in col is at or before the cut (a time with no zone is read as UTC)."""
    kind = table.schema.field(col).type
    value = cut if kind.tz else cut.replace(tzinfo=None)
    return table.filter(pc.call_function("less_equal", [table.column(col), pa.scalar(value, type=kind)]))


def plant_next(table: pa.Table, col: str) -> pa.Table:
    """The table sorted by col, with planted_next holding the next row's col value (its last row empty)."""
    ordered = table.sort_by([(col, "ascending")])
    times = ordered.column(col).to_pylist()
    return ordered.append_column(PLANT, pa.array(times[1:] + [None], type=ordered.schema.field(col).type))


def row_text(row: dict[str, Any], names: list[str]) -> str:
    return ", ".join(f"{n}={row[n]}" for n in names)


def to_findings(cut: datetime.datetime, parts: dict[str, pa.Table], keys: list[str], planted: bool) -> list[dict]:
    """One finding per compare output row: a differing cell, or a row in the full run only or the cut run only."""
    found = []
    for row in parts["cells"].to_pylist():
        found.append({"cut": cut, "key": row_text(row, keys), "column": row["column"], "with_later": row["first"],
                      "without_later": row["second"], "planted": planted})
    for side in ("only_first", "only_second"):
        table = parts[side]
        rest = [n for n in table.column_names if n not in keys]
        for row in table.to_pylist():
            text = row_text(row, rest)
            found.append({"cut": cut, "key": row_text(row, keys), "column": "", "planted": planted,
                          "with_later": text if side == "only_first" else None,
                          "without_later": None if side == "only_first" else text})
    return sorted(found, key=lambda r: (r["key"], r["column"]))


def run_failed(cut: datetime.datetime, error: str, planted: bool) -> list[dict]:
    """The one finding of a cut whose tool run failed: column empty, the error text in with_later."""
    return [{"cut": cut, "key": "", "column": "", "with_later": error, "without_later": None, "planted": planted}]


# ---------- L4 runners ----------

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


def run_tool(command: list[str], src: Path, dst: Path, out_time: str) -> tuple[pa.Table | None, str]:
    """Run one tool on src writing dst; the output table, or None and the error text."""
    parts = [p.replace("{input}", str(src)).replace("{output}", str(dst)) for p in command]
    done = subprocess.run(parts, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        return None, f"tool exit {done.returncode}: {done.stderr.strip()}"
    return read_output(dst, out_time)


def read_output(dst: Path, out_time: str) -> tuple[pa.Table | None, str]:
    """A tool's output table, or None and the error text when unreadable or without the time column."""
    try:
        table = load_table(dst)
    except (OSError, pa.ArrowException) as exc:
        return None, f"tool output unreadable: {exc}"
    if out_time not in table.column_names or not pa.types.is_timestamp(table.schema.field(out_time).type):
        return None, f"tool output has no time column {out_time}"
    return table, ""


def run_compare(first: pa.Table, second: pa.Table, keys: str, work: Path) -> dict[str, pa.Table]:
    """The compare tool on the two tables, run as its own command; its three output tables."""
    work.mkdir()
    pq.write_table(first, str(work / "first.parquet"))
    pq.write_table(second, str(work / "second.parquet"))
    out = work / "out"
    out.mkdir()
    cmd = [sys.executable, "-B", str(find_lab_tool("compare")), "--first", str(work / "first.parquet"),
           "--second", str(work / "second.parquet"), "--keys", keys, "--out", str(out)]
    done = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise ToolFailed(f"compare tool exit {done.returncode}: {done.stderr.strip()}")
    return {n: load_table(out / f"{n}.parquet") for n in ("cells", "only_first", "only_second")}


def stack(tagged: list[tuple[int, pa.Table]]) -> pa.Table:
    """The tables in one table, each row tagged with its pair's number in CUT_COL."""
    parts = [table.append_column(CUT_COL, pa.array([number] * table.num_rows, pa.int64()))
             for number, table in tagged]
    try:
        return pa.concat_tables(parts)
    except pa.ArrowException as exc:
        raise ToolFailed(f"tool outputs of the cuts differ in columns or types: {exc}") from exc


def compare_all(pairs: list[tuple[int, pa.Table, pa.Table]], keys: list[str], work: Path) -> dict[int, dict]:
    """The compare tool run once on every cut's pair of tables (keyed by CUT_COL and the keys); its output by cut."""
    if not pairs:
        return {}
    if CUT_COL in pairs[0][1].column_names:
        raise ToolFailed(f"tool output already holds a column named {CUT_COL}")
    firsts, seconds = stack([(i, a) for i, a, _ in pairs]), stack([(i, b) for i, _, b in pairs])
    parts = run_compare(firsts, seconds, ",".join([CUT_COL, *keys]), work)
    found = {}
    for number, _, _ in pairs:
        found[number] = {name: t.filter(pc.call_function("equal", [t.column(CUT_COL), pa.scalar(number, pa.int64())]))
                         .drop_columns([CUT_COL]) for name, t in parts.items()}
    return found


def write_new(table: pa.Table, path: Path) -> None:
    """Exclusive create: never replaces a file."""
    with path.open("xb") as fh:
        pq.write_table(table, fh)


def fingerprint(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


# ---------- the cut-off test ----------

class Lab:
    """One cut-off test: the arguments, the temporary folder and the rows found so far."""

    def __init__(self, args: argparse.Namespace, tmp: Path) -> None:
        self.args = args
        self.tmp = tmp
        self.keys = [k.strip() for k in args.key.split(",") if k.strip()]
        self.count = 0
        self.findings: list[dict] = []
        self.cuts: list[dict] = []

    def place(self, table: pa.Table, name: str) -> Path:
        self.count += 1
        path = self.tmp / f"{self.count:04d}_{name}.parquet"
        pq.write_table(table, str(path))
        return path

    def run(self, command: list[str], table: pa.Table, out_time: str) -> tuple[pa.Table | None, str]:
        src = self.place(table, "in")
        return run_tool(command, src, self.tmp / f"{self.count:04d}_out.parquet", out_time)

    def pass_through(self, table: pa.Table, col: str) -> tuple[pa.Table | None, str]:
        """The pass-through tool (src/passthrough.py, beside this file) run in this process on a written table."""
        src = self.place(table, "in")
        dst = self.tmp / f"{self.count:04d}_out.parquet"
        code = passthrough.main([str(src), str(dst)])
        return read_output(dst, col) if code == 0 else (None, f"pass-through exit {code}")

    def compare_cuts(self, cuts: list[datetime.datetime], full: tuple[pa.Table | None, str],
                     copies: list[tuple[pa.Table | None, str]], spec: tuple[str, list[str], bool]) -> list[list[dict]]:
        """Each cut's findings: its two runs' rows at or before the cut, all cuts in one compare run.
        spec is (time column, compare keys, planted); a cut whose run failed gets its one failure finding."""
        out_time, keys, planted = spec
        pairs = [(i, keep_until(full[0], out_time, cut), keep_until(copy[0], out_time, cut))
                 for i, (cut, copy) in enumerate(zip(cuts, copies, strict=True))
                 if full[0] is not None and copy[0] is not None]
        self.count += 1
        parts = compare_all(pairs, keys, self.tmp / f"{self.count:04d}_compare")
        sizes = {i: (a.num_rows, b.num_rows) for i, a, b in pairs}
        rows = full[0].num_rows if full[0] is not None else 0
        found = []
        for i, (cut, copy) in enumerate(zip(cuts, copies, strict=True)):
            one = (to_findings(cut, parts[i], keys, planted) if i in parts
                   else run_failed(cut, full[1] or copy[1], planted))
            n_full, n_cut = sizes.get(i, (rows, 0))
            self.cuts.append({"cut": cut, "n_rows_full": n_full, "n_rows_cut": n_cut, "n_findings": len(one),
                              "planted": planted})
            found.append(one)
        return found

    def test_tool(self, table: pa.Table, cuts: list[datetime.datetime]) -> None:
        """The tool under test on the full input once and on each cut copy."""
        command = shlex.split(self.args.run)
        full = self.run(command, table, self.args.out_time)
        copies = [self.run(command, keep_until(table, self.args.in_time, cut), self.args.out_time) for cut in cuts]
        for one in self.compare_cuts(cuts, full, copies, (self.args.out_time, self.keys, False)):
            self.findings += one

    def test_plant(self, table: pa.Table, cuts: list[datetime.datetime]) -> int:
        """The planted check: the pass-through tool on each table with planted_next; the count of its findings."""
        col = self.args.in_time
        full = self.pass_through(plant_next(table, col), col)
        copies = [self.pass_through(plant_next(keep_until(table, col, cut), col), col) for cut in cuts]
        found = [r for one in self.compare_cuts(cuts, full, copies, (col, [col], True)) for r in one]
        del self.cuts[-len(cuts):]
        self.findings += found
        totals = [sum(r[n] for r in self.cuts) for n in ("n_rows_full", "n_rows_cut")]
        self.cuts.append({"cut": None, "n_rows_full": totals[0], "n_rows_cut": totals[1], "n_findings": len(found),
                          "planted": True})
        return len(found)


# ---------- L4 writers ----------

def draft_table(cut_rows: list[dict], caught: bool, fps: tuple[str, str], started: datetime.datetime,
                run_s: float) -> pa.Table:
    """The one-row draft in the receipt tool's DRAFT_SCHEMA order: counts per cut (planted row left out)."""
    real = [r for r in cut_rows if not r["planted"]]
    n_fail = sum(1 for r in real if r["n_findings"] > 0)
    row = {"tool": "cutoff", "tool_fp": fps[0], "check": CHECK, "input_fp": fps[1], "pass_line": PASS_LINE,
           "pass_line_utc": started, "started_utc": started, "result": "PASS" if n_fail == 0 and caught else "FAIL",
           "n_cases": len(real), "n_pass": len(real) - n_fail, "n_fail": n_fail, "run_s": run_s}
    schema = pa.schema([(k, RECEIPT_TS if k.endswith("_utc") else pa.float64() if k == "run_s"
                         else pa.int64() if k.startswith("n_") else pa.string()) for k in row])
    return pa.Table.from_pylist([row], schema=schema)


def write_outputs(lab: Lab, out: Path) -> None:
    rows = sorted(lab.findings, key=lambda r: (r["planted"], r["cut"], r["key"], r["column"]))
    write_new(pa.Table.from_pylist(rows, schema=FINDINGS_SCHEMA), out / FINDINGS)
    write_new(pa.Table.from_pylist(lab.cuts, schema=CUTS_SCHEMA), out / CUTS)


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
    clock = time.monotonic()
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        table, cuts = check_args(args)
    except Refused as exc:
        return refuse(2, str(exc))
    out = Path(args.out)
    taken = [n for n in (FINDINGS, CUTS, DRAFT) if (out / n).exists()]
    if taken:
        return refuse(3, f"OUT_DIR already holds {taken}")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            lab = Lab(args, Path(tmp))
            lab.test_tool(table, cuts)
            caught = lab.test_plant(table, cuts) > 0
        write_outputs(lab, out)
        fps = (fingerprint(Path(__file__)), fingerprint(Path(args.input)))
        done = write_receipt(draft_table(lab.cuts, caught, fps, started, time.monotonic() - clock), out)
    except (ToolFailed, OSError) as exc:
        return refuse(3, str(exc))
    sys.stdout.write(done)
    return 0


if __name__ == "__main__":
    sys.exit(main())
