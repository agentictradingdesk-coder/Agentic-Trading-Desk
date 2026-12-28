"""line_census V0.1: for each source file a reader read, how many lines it holds, how many output rows name it, and
which of its lines are missing or kept twice, plus which output rows come from no source line.

Usage: python -B src/line_census.py --sources SOURCES.parquet --output OUTPUT.parquet --file-col COL --row-col COL
       --out OUT_DIR
Writes OUT_DIR/files.parquet, lines.parquet, receipt_draft.parquet and one receipt (through the receipt tool, run as
its own command).
Exit 0 = done (PASS or FAIL receipt), 2 = bad arguments or input (nothing written), 3 = an output name already taken
in OUT_DIR, or the receipt tool failed.
"""
import argparse
import datetime
import hashlib
import subprocess
import sys
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pcsv
import pyarrow.parquet as pq

UTC = datetime.timezone.utc
RECEIPT_TS = pa.timestamp("s", tz="UTC")
FILES = "files.parquet"
LINES = "lines.parquet"
DRAFT = "receipt_draft.parquet"
CHECK = "line_census"
PASS_LINE = "missing, doubled and no_source are 0"
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
BLOCK = 1 << 20
SOURCES_COLS = ("name", "path", "row_col", "first_row")
KEY_SCHEMA = pa.schema([("file", pa.string()), ("row", pa.int64())])
FILES_SCHEMA = pa.schema([("file", pa.string()), ("lines_in", pa.int64()), ("lines_out", pa.int64()),
                          ("missing", pa.int64()), ("doubled", pa.int64())])
LINES_SCHEMA = pa.schema([("file", pa.string()), ("row", pa.int64()), ("kind", pa.string()), ("n_out", pa.int64())])


class Refused(Exception):
    """A bad argument or input: exit 2, nothing written."""


class ToolFailed(Exception):
    """The receipt tool failed: exit 3."""


# ---------- L5 helpers: arguments ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="line_census")
    p.add_argument("--sources", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--file-col", required=True)
    p.add_argument("--row-col", required=True)
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


# ---------- L2 readers ----------

def load_table(path: str, columns: list[str] | None = None) -> pa.Table:
    """The named columns of a parquet table (all when None)."""
    with pq.ParquetFile(path) as pf:
        return pf.read(columns=pf.schema_arrow.names if columns is None else columns)


def read_sources(path: str) -> list[dict]:
    """SOURCES.parquet as rows; refused when unreadable, a column is missing, or a name is empty or repeated."""
    try:
        table = load_table(path)
    except (OSError, pa.ArrowException) as exc:
        raise Refused(f"cannot read sources: {exc}") from exc
    lost = [c for c in SOURCES_COLS if c not in table.column_names]
    if lost:
        raise Refused(f"sources lack columns {lost}")
    rows = table.select(list(SOURCES_COLS)).to_pylist()
    names = [r["name"] for r in rows]
    if None in names or len(set(names)) != len(names):
        raise Refused("source names must be given and distinct")
    return rows


def count_text(path: str) -> int:
    """Lines of a text file: newlines, plus a last line with no newline."""
    count, last = 0, b"\n"
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(BLOCK), b""):
            count += block.count(b"\n")
            last = block[-1:]
    return count + (last != b"\n")


def count_csv(path: str) -> int:
    """Data rows of a csv file under its header row."""
    with pcsv.open_csv(path) as reader:
        return sum(batch.num_rows for batch in reader)


def row_column(path: str, row_col: str) -> pa.Array:
    """The distinct values of a source's row-number column, as int64."""
    if path.endswith(".parquet"):
        with pq.ParquetFile(path) as pf:
            if row_col not in pf.schema_arrow.names:
                raise Refused(f"{path} has no column {row_col}")
            col = pf.read(columns=[row_col]).column(0)
    else:
        with pcsv.open_csv(path, convert_options=pcsv.ConvertOptions(include_columns=[row_col])) as reader:
            col = reader.read_all().column(0)
    return pc.call_function("unique", [pc.call_function("drop_null", [col.cast(pa.int64())])])


def count_rows(path: str) -> int:
    """A source's own row count, by its kind."""
    if path.endswith(".parquet"):
        with pq.ParquetFile(path) as pf:
            return pf.metadata.num_rows
    return count_csv(path) if path.endswith(".csv") else count_text(path)


def source_lines(src: dict) -> tuple[int, pa.Table]:
    """lines_in and the (file, row) table of one source's line numbers."""
    path, row_col = str(src["path"]), src["row_col"] or None
    if row_col is not None and not path.endswith((".parquet", ".csv")):
        raise Refused(f"text source {src['name']} cannot have a row_col")
    try:
        if row_col is None:
            n = count_rows(path)
            first = src["first_row"] or 0
            rows = pa.array(range(first, first + n), pa.int64())
        else:
            rows = row_column(path, row_col)
    except (OSError, pa.ArrowException) as exc:
        raise Refused(f"cannot read source {src['name']}: {exc}") from exc
    names = pa.array([src["name"]] * len(rows), pa.string())
    return len(rows), pa.Table.from_arrays([names, rows], schema=KEY_SCHEMA)


def read_output(args: argparse.Namespace) -> pa.Table:
    """The output's two named columns as (file string, row int64); refused when unreadable or a column is missing."""
    try:
        with pq.ParquetFile(args.output) as pf:
            names = pf.schema_arrow.names
            lost = [c for c in (args.file_col, args.row_col) if c not in names]
            if lost:
                raise Refused(f"the output has no column {lost}")
            table = pf.read(columns=[args.file_col, args.row_col])
        file_col = table.column(args.file_col).cast(pa.string())
        row_col = table.column(args.row_col).cast(pa.int64())
    except (OSError, pa.ArrowException) as exc:
        raise Refused(f"cannot read the output: {exc}") from exc
    return pa.Table.from_arrays([file_col, row_col], schema=KEY_SCHEMA)


# ---------- L3 compute ----------

def kind_rows(table: pa.Table, kind: str) -> pa.Table:
    """(file, row, n_out) rows as lines.parquet rows of one kind."""
    kinds = pa.array([kind] * table.num_rows, pa.string())
    return pa.Table.from_arrays([table.column("file"), table.column("row"), kinds, table.column("n_out")],
                                schema=LINES_SCHEMA)


def per_file(table: pa.Table, column: str) -> dict:
    """The sum of a column per file."""
    sums = table.group_by("file").aggregate([(column, "sum")])
    return dict(zip(sums.column("file").to_pylist(), sums.column(f"{column}_sum").to_pylist(), strict=True))


def census(lines_in: dict, src: pa.Table, output: pa.Table) -> tuple[pa.Table, pa.Table]:
    """The files table and the lines table from the source lines and the output keys."""
    counts = output.group_by(["file", "row"]).aggregate([([], "count_all")]).rename_columns(["file", "row", "n_out"])
    joined = src.join(counts, keys=["file", "row"], join_type="left outer")
    n_out = pc.call_function("coalesce", [joined.column("n_out"), pa.scalar(0, pa.int64())])
    joined = joined.set_column(2, "n_out", n_out)
    is_missing = pc.call_function("equal", [n_out, pa.scalar(0, pa.int64())])
    is_doubled = pc.call_function("greater_equal", [n_out, pa.scalar(2, pa.int64())])
    flags = pa.table({"file": joined.column("file"), "missing": is_missing.cast(pa.int64()),
                      "doubled": is_doubled.cast(pa.int64())})
    missing, doubled = per_file(flags, "missing"), per_file(flags, "doubled")
    lines_out = per_file(counts, "n_out")
    files = pa.Table.from_pylist([{"file": name, "lines_in": lines_in[name], "lines_out": lines_out.get(name, 0),
                                   "missing": missing.get(name, 0), "doubled": doubled.get(name, 0)}
                                  for name in sorted(lines_in)], schema=FILES_SCHEMA)
    no_source = counts.join(src, keys=["file", "row"], join_type="left anti")
    listed = pa.concat_tables([kind_rows(joined.filter(is_missing), "missing"),
                               kind_rows(joined.filter(is_doubled), "doubled"),
                               kind_rows(no_source.select(["file", "row", "n_out"]), "no_source")])
    listed = listed.sort_by([("file", "ascending"), ("row", "ascending")])
    return files, listed.combine_chunks()


# ---------- L4 writers ----------

def write_new(table: pa.Table, path: Path) -> None:
    """Exclusive create: never replaces a file."""
    with path.open("xb") as fh:
        pq.write_table(table, fh)


def fingerprint(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(BLOCK), b""):
            digest.update(block)
    return digest.hexdigest()[:16]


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


def draft_table(files: pa.Table, listed: pa.Table, fps: tuple[str, str], started: datetime.datetime,
                run_s: float) -> pa.Table:
    """The one-row draft in the receipt tool's DRAFT_SCHEMA order (decisions.toml receipt counts)."""
    kinds = listed.column("kind").to_pylist()
    n_cases = sum(files.column("lines_in").to_pylist()) + kinds.count("no_source")
    n_fail = len(kinds)
    row = {"tool": CHECK, "tool_fp": fps[0], "check": CHECK, "input_fp": fps[1], "pass_line": PASS_LINE,
           "pass_line_utc": started, "started_utc": started, "result": "PASS" if n_fail == 0 else "FAIL",
           "n_cases": n_cases, "n_pass": n_cases - n_fail, "n_fail": n_fail, "run_s": run_s}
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

def read_inputs(args: argparse.Namespace) -> tuple[dict, pa.Table, pa.Table]:
    """Every input read, and every refusal made, before any output."""
    if not Path(args.out).is_dir():
        raise Refused(f"OUT_DIR is not a folder: {args.out}")
    lines_in, parts = {}, [KEY_SCHEMA.empty_table()]
    for src in read_sources(args.sources):
        lines_in[src["name"]], part = source_lines(src)
        parts.append(part)
    return lines_in, pa.concat_tables(parts), read_output(args)


def main(argv: list[str] | None = None) -> int:
    started = datetime.datetime.now(UTC).replace(microsecond=0)
    clock = time.monotonic()
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        lines_in, src, output = read_inputs(args)
    except Refused as exc:
        return refuse(2, str(exc))
    out = Path(args.out)
    taken = [n for n in (FILES, LINES, DRAFT) if (out / n).exists()]
    if taken:
        return refuse(3, f"OUT_DIR already holds {taken}")
    files, listed = census(lines_in, src, output)
    try:
        write_new(files, out / FILES)
        write_new(listed, out / LINES)
        fps = (fingerprint(Path(__file__)), fingerprint(Path(args.output)))
        done = write_receipt(draft_table(files, listed, fps, started, time.monotonic() - clock), out)
    except (ToolFailed, OSError) as exc:
        return refuse(3, str(exc))
    sys.stdout.write(done)
    return 0


if __name__ == "__main__":  # pragma: no cover - run only as a child process (test_extra_F8)
    sys.exit(main())
