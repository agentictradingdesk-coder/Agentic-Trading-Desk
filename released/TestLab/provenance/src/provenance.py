"""provenance V0.1: stamp what an output was built from, and trace every edge down or up a file.

Usage:
  python -B src/provenance.py stamp --ledger LEDGER_DIR --output PATH --program PATH --version TEXT --run-id TEXT
         [--input PATH ...]
  python -B src/provenance.py trace --ledger LEDGER_DIR --file PATH --direction down|up --out OUT_DIR
A Python tool calls stamp(ledger, output, program, version, run_id, inputs) in this file.
Exit 0 = written (paths on stdout), 2 = bad arguments or a file to stamp missing (nothing written),
3 = ledger unreadable, edges.parquet already there, or a write or the receipt tool failed.
"""
import argparse
import datetime
import hashlib
import subprocess
import sys
from collections import deque
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

TS = pa.timestamp("s", tz="UTC")
LEDGER_SCHEMA = pa.schema([
    ("output_path", pa.string()), ("output_fp", pa.string()), ("program_path", pa.string()),
    ("program_fp", pa.string()), ("version", pa.string()), ("run_id", pa.string()), ("time_utc", TS),
    ("input_path", pa.string()), ("input_fp", pa.string()),
])
EDGE_SCHEMA = pa.schema([("from", pa.string()), ("to", pa.string()), ("depth", pa.int64()), ("stale", pa.bool_())])
EDGES = "edges.parquet"
DRAFT = "draft.parquet"
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
PASS_LINE = "no edge found is stale"
CHECK = "trace"
RECEIPT_PARTS = ("receipt", "src", "receipt.py")
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
RECEIPT_LIMIT_S = 60
RECEIPT_TOOL = ""  # empty: found at the run (run_receipt), never at import

Edge = tuple[str, str]


# ---------- L2 readers ----------

def fingerprint(path: Path) -> str:
    """First 16 lowercase hex of the sha256 of the file bytes (decisions.toml fingerprint)."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()[:16]


def read_ledger(ledger: Path) -> list[dict]:
    """Every row of every parquet file in the ledger folder; any unreadable file raises."""
    if not ledger.is_dir():
        raise OSError(f"ledger folder missing: {ledger}")
    found: list[dict] = []
    for path in sorted(ledger.glob("*.parquet")):
        with pq.ParquetFile(path) as pf:
            found.extend(pf.read(columns=LEDGER_SCHEMA.names).to_pylist())
    return found


# ---------- L3 compute ----------

def edges_from_ledger(rows: list[dict]) -> dict[Edge, str | None]:
    """The latest stamp of each output gives its edges (D1, D3): edge -> recorded input_fp, None for the program."""
    latest: dict[str, datetime.datetime] = {}
    for r in rows:
        k = r["output_path"]
        if k not in latest or r["time_utc"] > latest[k]:
            latest[k] = r["time_utc"]
    found: dict[Edge, str | None] = {}
    current = [r for r in rows if r["time_utc"] == latest[r["output_path"]]]
    for r in current:
        found.setdefault((r["program_path"], r["output_path"]), None)
    for r in current:
        if r["input_path"]:
            found[(r["input_path"], r["output_path"])] = r["input_fp"]
    return found


def walk(edges: list[Edge], start: str, down: bool) -> dict[Edge, int]:
    """Breadth-first from start (D2): every edge on a path, at the depth of the node it is reached from plus one."""
    nxt: dict[str, list[Edge]] = {}
    for e in edges:
        nxt.setdefault(e[0] if down else e[1], []).append(e)
    found: dict[Edge, int] = {}
    seen = {start}
    queue = deque([(start, 0)])
    while queue:
        node, depth = queue.popleft()
        for e in nxt.get(node, []):
            found.setdefault(e, depth + 1)
            other = e[1] if down else e[0]
            if other not in seen:
                seen.add(other)
                queue.append((other, depth + 1))
    return found


def mark_stale(found: dict[Edge, int], recorded: dict[Edge, str | None]) -> pa.Table:
    """D4: an input edge is stale when its from file is gone or its fingerprint today differs; a program edge never."""
    today: dict[str, str | None] = {}
    rows = []
    for e, depth in sorted(found.items(), key=lambda x: (x[1], x[0])):
        want = recorded[e]
        if want is None:
            stale = False
        else:
            if e[0] not in today:
                p = Path(e[0])
                today[e[0]] = fingerprint(p) if p.is_file() else None
            stale = today[e[0]] != want
        rows.append({"from": e[0], "to": e[1], "depth": depth, "stale": stale})
    return pa.Table.from_pylist(rows, schema=EDGE_SCHEMA)


def given_fp(path: Path, rows: list[dict]) -> str | None:
    """The given file's fingerprint today, or when it is gone the latest one the ledger recorded for it."""
    if path.is_file():
        return fingerprint(path)
    name = str(path)
    known = [(r["time_utc"], r["output_fp"]) for r in rows if r["output_path"] == name]
    known += [(r["time_utc"], r["input_fp"]) for r in rows if r["input_path"] == name]
    return max(known)[1] if known else None


# ---------- L4 writers ----------

def write_new(table: pa.Table, path: Path) -> None:
    """Exclusive create: never overwrite."""
    with open(path, "xb") as fh:
        pq.write_table(table, fh)


def stamp(ledger: str | Path, output: str | Path, program: str | Path, version: str, run_id: str,
          inputs: list) -> Path:
    """Part 1: one new ledger file, one row per input read (one row with empty input when none). Returns its path."""
    if not str(version).strip() or not str(run_id).strip():
        raise ValueError("version and run id must not be empty")
    folder = Path(ledger)
    if not folder.is_dir():
        raise OSError(f"ledger folder missing: {folder}")
    out, prog = Path(output).resolve(), Path(program).resolve()
    ins = [Path(i).resolve() for i in inputs]
    missing = [str(p) for p in [out, prog, *ins] if not p.is_file()]
    if missing:
        raise FileNotFoundError(f"files to stamp missing: {missing}")
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    head = {"output_path": str(out), "output_fp": fingerprint(out), "program_path": str(prog),
            "program_fp": fingerprint(prog), "version": str(version), "run_id": str(run_id), "time_utc": now}
    pairs: list[tuple[str | None, str | None]] = [(str(p), fingerprint(p)) for p in ins] or [(None, None)]
    rows = [{**head, "input_path": p, "input_fp": f} for p, f in pairs]
    table = pa.Table.from_pylist(rows, schema=LEDGER_SCHEMA)
    count = 0
    while True:
        path = folder / f"stamp_{now.strftime('%Y%m%dT%H%M%SZ')}_{head['output_fp']}_{count}.parquet"
        try:
            write_new(table, path)
            return path
        except FileExistsError:
            count += 1


def draft_table(table: pa.Table, fps: tuple[str, str], started: datetime.datetime, run_s: float) -> pa.Table:
    """The one-row receipt draft (answers.toml receipt_fields): cases = edges, fail = stale edges."""
    n_cases = table.num_rows
    n_fail = sum(1 for s in table.column("stale").to_pylist() if s)
    row = {"tool": "provenance", "tool_fp": fps[0], "check": CHECK, "input_fp": fps[1], "pass_line": PASS_LINE,
           "pass_line_utc": started, "started_utc": started, "result": "PASS" if n_fail == 0 else "FAIL",
           "n_cases": n_cases, "n_pass": n_cases - n_fail, "n_fail": n_fail, "run_s": run_s}
    return pa.Table.from_pylist([row], schema=DRAFT_SCHEMA)


def find_receipt_tool(starts: list[Path]) -> Path:
    """The lab's receipt tool above any start folder, nearest first; the first place tried when none is found."""
    tried = [base.joinpath(*layout, *RECEIPT_PARTS)
             for start in starts for base in [start, *start.parents] for layout in LAB_LAYOUTS]
    return next((p for p in tried if p.is_file()), tried[0])


def run_receipt(draft: Path, folder: Path) -> subprocess.CompletedProcess[str]:
    tool = RECEIPT_TOOL or str(find_receipt_tool([Path(__file__).resolve().parent, Path.cwd()]))
    cmd = [sys.executable, "-B", tool, str(draft), str(folder)]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=RECEIPT_LIMIT_S, check=False)


def refuse(code: int, why: str) -> int:
    sys.stderr.write("REFUSED: " + why + "\n")
    return code


# ---------- L5 entry ----------

def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="provenance")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("stamp")
    s.add_argument("--ledger", required=True)
    s.add_argument("--output", required=True)
    s.add_argument("--program", required=True)
    s.add_argument("--version", required=True)
    s.add_argument("--run-id", required=True)
    s.add_argument("--input", action="append", default=[])
    t = sub.add_parser("trace")
    t.add_argument("--ledger", required=True)
    t.add_argument("--file", required=True)
    t.add_argument("--direction", required=True, choices=("down", "up"))
    t.add_argument("--out", required=True)
    return p.parse_args(argv)


def run_stamp(args: argparse.Namespace) -> int:
    try:
        path = stamp(args.ledger, args.output, args.program, args.version, args.run_id, args.input)
    except (OSError, ValueError) as exc:
        return refuse(2, str(exc))
    sys.stdout.write(f"{path}\n")
    return 0


def run_trace(args: argparse.Namespace) -> int:
    clock = datetime.datetime.now(datetime.timezone.utc)
    started = clock.replace(microsecond=0)
    try:
        rows = read_ledger(Path(args.ledger))
    except (OSError, pa.ArrowException) as exc:
        return refuse(3, f"cannot read the ledger: {exc}")
    start = Path(args.file).resolve()
    out = Path(args.out)
    edges_path, draft = out / EDGES, out / DRAFT
    if edges_path.exists() or draft.exists():
        return refuse(3, f"{edges_path} or {draft} already there")
    start_fp = given_fp(start, rows)
    if start_fp is None:
        return refuse(2, f"file gone and never stamped: {start}")
    recorded = edges_from_ledger(rows)
    table = mark_stale(walk(list(recorded), str(start), args.direction == "down"), recorded)
    fps = (fingerprint(Path(__file__).resolve()), start_fp)
    try:
        out.mkdir(parents=True, exist_ok=True)
        write_new(table, edges_path)
        run_s = (datetime.datetime.now(datetime.timezone.utc) - clock).total_seconds()
        write_new(draft_table(table, fps, started, run_s), draft)
        done = run_receipt(draft, out)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return refuse(3, f"cannot write outputs: {exc}")
    finally:
        if draft.is_file():
            draft.unlink()
    if done.returncode != 0:
        return refuse(3, f"receipt tool exit {done.returncode}: {done.stderr.strip()}")
    sys.stdout.write(f"{edges_path}\n{done.stdout}")
    return 0


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    return run_stamp(args) if args.cmd == "stamp" else run_trace(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
