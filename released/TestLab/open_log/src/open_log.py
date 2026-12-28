"""open_log V0.1: the open log and day check for the test lab.

Usage:
  python -B src/open_log.py run --run-id ID --log-dir LOG_DIR -- PROGRAM ARGS
  python -B src/open_log.py check --run-id ID --log-dir LOG_DIR
         (--allowed-days DAYS.parquet --day-column COL | --first-day DAY --last-day DAY)
         --day-pattern REGEX --day-format FORMAT --code PATH --out OUT_DIR
run: runs PROGRAM in a child process under open_log_hook; exit code = the child's, 2 = bad arguments (no log).
check: reads LOG_DIR/ID.parquet (rows of run ID only, never a time window), writes OUT_DIR/outside.parquet,
OUT_DIR/unlogged.parquet and one receipt through the receipt tool. Exit 0 = PASS, 1 = FAIL, 2 = bad arguments (nothing
written), 3 = an output name already taken or the receipt tool failed.
"""
import argparse
import ast
import datetime
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

UTC = datetime.timezone.utc
TS = pa.timestamp("us", tz="UTC")
RECEIPT_TS = pa.timestamp("s", tz="UTC")
CHECK = "open_log"
PASS_LINE = "every open of the run is of an allowed day or holds no day, and no unlogged open in the code"
OUTSIDE = "outside.parquet"
UNLOGGED = "unlogged.parquet"
HOOK_ENV = ("OPEN_LOG_RUN_ID", "OPEN_LOG_DIR")
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
LOG_COLUMNS = ["run_id", "opened_utc", "path", "mode"]
OUTSIDE_SCHEMA = pa.schema([("run_id", pa.string()), ("opened_utc", TS), ("path", pa.string()),
                            ("mode", pa.string()), ("day", pa.date32())])
UNLOGGED_SCHEMA = pa.schema([("code_file", pa.string()), ("line", pa.int64()), ("call", pa.string())])
# decisions.toml "which calls in the code are unlogged opens"
ARROW_IO = {"read_table", "ParquetFile", "write_table", "ParquetDataset", "ParquetWriter", "read_schema",
            "read_metadata", "dataset", "write_dataset", "read_csv", "open_csv", "write_csv", "read_feather",
            "write_feather", "read_json", "memory_map", "OSFile", "input_stream", "output_stream"}
OS_RUNS = ("system", "popen", "exec", "spawn", "posix_spawn")
LOGGED = "logged"

Allowed = Callable[[datetime.date], bool]


class Refused(Exception):
    """A bad argument: exit 2, nothing written."""


class ToolFailed(Exception):
    """An output name taken or the receipt tool failed: exit 3."""


def refuse(code: int, why: str) -> int:
    sys.stderr.write(f"REFUSED: {why}\n")
    return code


def fingerprint(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


# ---------- part 1: run ----------

def run(argv: list[str]) -> int:
    """Run PROGRAM ARGS (after --) in a child under the hook; the child's exit code, 2 on bad arguments."""
    if "--" in argv:
        cut = argv.index("--")
        mine, program = argv[:cut], argv[cut + 1:]
    else:
        mine, program = argv, []
    p = argparse.ArgumentParser(prog="open_log run")
    p.add_argument("--run-id", required=True)
    p.add_argument("--log-dir", required=True)
    args = p.parse_args(mine)
    if not args.run_id.strip():
        return refuse(2, "--run-id is empty")
    if not Path(args.log_dir).is_dir():
        return refuse(2, f"--log-dir is not a folder: {args.log_dir}")
    if not program:
        return refuse(2, "no PROGRAM after --")
    hook = Path(__file__).with_name("open_log_hook.py")
    env = {k: v for k, v in os.environ.items() if k not in HOOK_ENV}
    cmd = [sys.executable, "-B", str(hook), args.run_id, str(Path(args.log_dir).resolve()), *program]
    return subprocess.run(cmd, env=env, check=False).returncode


# ---------- part 2: check, L5 arguments ----------

def check_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="open_log check")
    p.add_argument("--run-id", required=True)
    p.add_argument("--log-dir", required=True)
    p.add_argument("--allowed-days")
    p.add_argument("--day-column")
    p.add_argument("--first-day")
    p.add_argument("--last-day")
    p.add_argument("--day-pattern", required=True)
    p.add_argument("--day-format", required=True)
    p.add_argument("--code", required=True)
    p.add_argument("--out", required=True)
    return p


def read_day(text: str, what: str) -> datetime.date:
    try:
        return datetime.date.fromisoformat(text)
    except ValueError as exc:
        raise Refused(f"{what} {text!r} is not YYYY-MM-DD") from exc


def table_day(value: object, fmt: str) -> datetime.date:
    """One value of the allowed-day column as a date: a date, a time, or text in --day-format."""
    if isinstance(value, datetime.datetime):
        return value.date()
    if isinstance(value, datetime.date):
        return value
    if isinstance(value, str):
        try:
            return datetime.datetime.strptime(value, fmt).date()
        except ValueError as exc:
            raise Refused(f"allowed day {value!r} does not read with --day-format") from exc
    raise Refused(f"allowed day {value!r} is not a date")


def read_allowed(args: argparse.Namespace) -> Allowed:
    """L2: the allowed days, from exactly one of the two forms; first and last day both kept."""
    table_form = args.allowed_days is not None or args.day_column is not None
    range_form = args.first_day is not None or args.last_day is not None
    if table_form == range_form:
        raise Refused("give exactly one of --allowed-days with --day-column, or --first-day with --last-day")
    if range_form:
        if args.first_day is None or args.last_day is None:
            raise Refused("--first-day and --last-day go together")
        first, last = read_day(args.first_day, "--first-day"), read_day(args.last_day, "--last-day")
        if last < first:
            raise Refused("--last-day is before --first-day")
        return lambda d: first <= d <= last
    if args.allowed_days is None or args.day_column is None:
        raise Refused("--allowed-days and --day-column go together")
    try:
        with pq.ParquetFile(args.allowed_days) as pf:
            if args.day_column not in pf.schema_arrow.names:
                raise Refused(f"--day-column {args.day_column} is not in {args.allowed_days}")
            values = pf.read(columns=[args.day_column]).column(0).to_pylist()
    except (OSError, pa.ArrowException) as exc:
        raise Refused(f"cannot read --allowed-days: {exc}") from exc
    days = {table_day(v, args.day_format) for v in values if v is not None}
    return lambda d: d in days


def check_args(args: argparse.Namespace) -> tuple[Allowed, re.Pattern[str], list[Path]]:
    """Every refusal before any output."""
    if not args.run_id.strip():
        raise Refused("--run-id is empty")
    if not Path(args.out).is_dir():
        raise Refused(f"--out is not a folder: {args.out}")
    try:
        pattern = re.compile(args.day_pattern)
    except re.error as exc:
        raise Refused(f"--day-pattern does not compile: {exc}") from exc
    code = Path(args.code)
    if not code.exists():
        raise Refused(f"--code does not exist: {args.code}")
    allowed = read_allowed(args)
    files = [code] if code.is_file() else sorted(p for p in code.rglob("*.py") if p.is_file())
    return allowed, pattern, files


# ---------- L2 the log ----------

def read_log(log_dir: str, run_id: str) -> tuple[list[dict] | None, str, str]:
    """The rows of run_id in LOG_DIR/run_id.parquet, or None with the reason; and the log's fingerprint."""
    path = Path(log_dir) / f"{run_id}.parquet"
    if not path.is_file():
        return None, f"no log for run id {run_id}", fingerprint(run_id.encode("utf-8"))
    fp = fingerprint(path.read_bytes())
    try:
        with pq.ParquetFile(str(path)) as pf:
            missing = [c for c in LOG_COLUMNS if c not in pf.schema_arrow.names]
            if missing:
                return None, f"log lacks columns {missing}", fp
            rows = pf.read(columns=LOG_COLUMNS).to_pylist()
    except (OSError, pa.ArrowException) as exc:
        return None, f"log unreadable: {exc}", fp
    return [r for r in rows if r["run_id"] == run_id], "", fp


# ---------- L3 compute ----------

def days_in_path(path: str, pattern: re.Pattern[str], fmt: str) -> list[datetime.date | None]:
    """Every match of the pattern in the path read with the format; a match that is no day is None."""
    found: list[datetime.date | None] = []
    for m in pattern.finditer(path):
        try:
            found.append(datetime.datetime.strptime(m.group(0), fmt).date())
        except ValueError:
            found.append(None)
    return found


def outside_opens(rows: list[dict], allowed: Allowed, pattern: re.Pattern[str], fmt: str) -> list[dict]:
    """One row per open with a day not allowed (a match that is no day counts as not allowed), by time then path."""
    found = []
    for r in rows:
        bad = [d for d in days_in_path(r["path"] or "", pattern, fmt) if d is None or not allowed(d)]
        if bad:
            found.append({**r, "day": bad[0]})
    return sorted(found, key=lambda r: (r["opened_utc"], r["path"]))


def dotted(node: ast.expr) -> str | None:
    """The called name as written (a, a.b.c), or None when the call is not on a name."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = dotted(node.value)
        return None if base is None else f"{base}.{node.attr}"
    return None


def import_names(tree: ast.Module) -> dict[str, str]:
    """Each name bound by an import in the file and the full name it stands for."""
    names: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.asname:
                    names[a.asname] = a.name
                else:
                    top = a.name.split(".")[0]
                    names[top] = top
        elif isinstance(node, ast.ImportFrom) and node.module:
            for a in node.names:
                names[a.asname or a.name] = f"{node.module}.{a.name}"
    return names


def full_name(written: str, names: dict[str, str]) -> str:
    head, _, rest = written.partition(".")
    base = names.get(head, head)
    return f"{base}.{rest}" if rest else base


def opens_unlogged(name: str) -> bool:
    """decisions.toml: readers and writers the audit hook cannot see, and calls that leave the run."""
    parts = name.split(".")
    top, last = parts[0], parts[-1]
    if top == "pyarrow":
        return last in ARROW_IO
    if top in ("pandas", "polars"):
        return last.startswith(("read_", "scan_"))
    if top in ("subprocess", "ctypes"):
        return len(parts) > 1
    if top == "os" and len(parts) == 2:
        return last.startswith(OS_RUNS)
    return False


def through_logged(call: ast.Call, names: dict[str, str]) -> bool:
    """True when a path argument of the call is a logged(...) call."""
    for arg in [*call.args, *(k.value for k in call.keywords)]:
        if isinstance(arg, ast.Call):
            written = dotted(arg.func)
            if written is not None and full_name(written, names).split(".")[-1] == LOGGED:
                return True
    return False


def unlogged_calls(files: list[Path]) -> list[dict]:
    """One row per call that opens a file without the logged route; a file that does not parse is one row."""
    found = []
    for f in files:
        try:
            tree = ast.parse(f.read_bytes(), filename=str(f))
        except (SyntaxError, ValueError) as exc:
            line = exc.lineno if isinstance(exc, SyntaxError) and exc.lineno else 0
            found.append({"code_file": str(f), "line": line, "call": "unparsed"})
            continue
        names = import_names(tree)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            written = dotted(node.func)
            if written is None or not opens_unlogged(full_name(written, names)) or through_logged(node, names):
                continue
            found.append({"code_file": str(f), "line": node.lineno, "call": written})
    return sorted(found, key=lambda r: (r["code_file"], r["line"], r["call"]))


# ---------- L4 writers ----------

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


def draft_table(counts: tuple[int, int], passed: bool, input_fp: str, started: datetime.datetime,
                run_s: float) -> pa.Table:
    """The one-row draft in the receipt tool's column order."""
    n_cases, n_fail = counts
    row = {"tool": "open_log", "tool_fp": fingerprint(Path(__file__).read_bytes()), "check": CHECK,
           "input_fp": input_fp, "pass_line": PASS_LINE, "pass_line_utc": started, "started_utc": started,
           "result": "PASS" if passed else "FAIL", "n_cases": n_cases, "n_pass": n_cases - n_fail,
           "n_fail": n_fail, "run_s": run_s}
    schema = pa.schema([(k, RECEIPT_TS if k.endswith("_utc") else pa.float64() if k == "run_s"
                         else pa.int64() if k.startswith("n_") else pa.string()) for k in row])
    return pa.Table.from_pylist([row], schema=schema)


def write_receipt(draft: pa.Table, out: Path) -> None:
    """The draft in a temporary folder, then the receipt tool run as its own command, writing into OUT_DIR."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "draft.parquet"
        pq.write_table(draft, str(path))
        cmd = [sys.executable, "-B", str(find_lab_tool("receipt")), str(path), str(out)]
        done = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise ToolFailed(f"receipt tool exit {done.returncode}: {done.stderr.strip()}")


def check(argv: list[str]) -> int:
    started = datetime.datetime.now(UTC).replace(microsecond=0)
    clock = time.monotonic()
    args = check_parser().parse_args(argv)
    try:
        allowed, pattern, files = check_args(args)
    except Refused as exc:
        return refuse(2, str(exc))
    out = Path(args.out)
    taken = [n for n in (OUTSIDE, UNLOGGED) if (out / n).exists()]
    if taken:
        return refuse(3, f"--out already holds {taken}")
    rows, why, input_fp = read_log(args.log_dir, args.run_id)
    found = [] if rows is None else outside_opens(rows, allowed, pattern, args.day_format)
    calls = unlogged_calls(files)
    passed = rows is not None and not found and not calls
    if why:
        sys.stderr.write(f"FAIL: {why}\n")
    try:
        write_new(pa.Table.from_pylist(found, schema=OUTSIDE_SCHEMA), out / OUTSIDE)
        write_new(pa.Table.from_pylist(calls, schema=UNLOGGED_SCHEMA), out / UNLOGGED)
        counts = (0 if rows is None else len(rows), len(found))
        write_receipt(draft_table(counts, passed, input_fp, started, time.monotonic() - clock), out)
    except (ToolFailed, OSError) as exc:
        return refuse(3, str(exc))
    return 0 if passed else 1


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] not in ("run", "check"):
        return refuse(2, "first word must be run or check")
    return run(argv[1:]) if argv[0] == "run" else check(argv[1:])


if __name__ == "__main__":  # pragma: no cover - the tests call main() in-process
    sys.exit(main())
