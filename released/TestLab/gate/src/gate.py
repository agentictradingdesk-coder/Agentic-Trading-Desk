"""gate V0.1: may a tool version run on real days? Reads the checks table and receipt files only.

Usage: python -B src/gate.py --tool NAME --tool-fp FP --checks CHECKS.parquet --receipts DIR --out OUT_DIR
       --receipt-dir OWN_RECEIPT_DIR
Exit 0 = verdict pass, 1 = verdict fail, 2 = cannot judge (REFUSED on stderr, nothing written).
"""
import argparse
import datetime
import hashlib
import os
import re
import subprocess
import sys
import time
from typing import Any

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

FP = re.compile(r"[0-9a-f]{16}")
CHECK_COLS = ("tool", "check", "required")
RECEIPT_COLS = ("tool", "tool_fp", "check", "result", "pass_line_utc", "started_utc", "written_utc")
TIME_COLS = ("pass_line_utc", "started_utc", "written_utc")
TS = pa.timestamp("s", tz="UTC")
GATE_SCHEMA = pa.schema([("check", pa.string()), ("found", pa.bool_()), ("passed", pa.bool_()), ("why", pa.string())])
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
GATE_FILE = "gate.parquet"
DRAFT_FILE = "gate_receipt_draft.parquet"
PASS_LINE = ("every needed check has a newest receipt for this tool version that passed "
             "with its pass line before its run")
RECEIPT_TOOL = os.path.join("testlab", "tools", "receipt", "src", "receipt.py")


class Refused(Exception):
    """The gate cannot judge: exit 2, nothing written."""


# ------------------------------------------------------------------ L2 readers
def load_checks(path: str) -> pa.Table:
    """The checks table: tool and check as text, required as bool; refuse anything else."""
    try:
        pf = pq.ParquetFile(path)
        schema = pf.schema_arrow
        missing = [c for c in CHECK_COLS if c not in schema.names]
        if missing:
            raise Refused(f"checks table {path} has no column {', '.join(missing)}")
        table = pf.read(columns=list(CHECK_COLS))
    except (OSError, pa.ArrowException) as exc:
        raise Refused(f"cannot read checks table {path}: {exc}") from exc
    # A column with no values at all (an empty table) is typed null: it holds no needed check, so it is not refused.
    types = {f.name: f.type for f in table.schema if not pa.types.is_null(f.type)}
    text_ok = all(pa.types.is_string(types[c]) or pa.types.is_large_string(types[c])
                  for c in ("tool", "check") if c in types)
    if not text_ok or not pa.types.is_boolean(types.get("required", pa.bool_())):
        raise Refused(f"checks table {path}: tool and check must be text, required must be boolean")
    want = {"tool": pa.string(), "check": pa.string(), "required": pa.bool_()}
    return pa.table({c: table.column(c).cast(want[c]) for c in CHECK_COLS})


def load_receipt(path: str) -> dict[str, Any]:
    """One receipt file's needed fields (one row in the lab shape)."""
    try:
        pf = pq.ParquetFile(path)
        missing = [c for c in RECEIPT_COLS if c not in pf.schema_arrow.names]
        if missing:
            raise Refused(f"receipt {path} has no column {', '.join(missing)}")
        table = pf.read(columns=list(RECEIPT_COLS))
    except (OSError, pa.ArrowException) as exc:
        raise Refused(f"cannot read receipt {path}: {exc}") from exc
    if table.num_rows != 1:
        raise Refused(f"receipt {path} has {table.num_rows} rows, must be 1")
    row = table.to_pylist()[0]
    row["file"] = os.path.basename(path)
    return row


def load_receipts(folder: str) -> list[dict[str, Any]]:
    """Every receipt_*.parquet in the folder."""
    if not os.path.isdir(folder):
        raise Refused(f"receipts folder missing: {folder}")
    names = sorted(n for n in os.listdir(folder) if n.startswith("receipt_") and n.endswith(".parquet"))
    return [load_receipt(os.path.join(folder, n)) for n in names]


# ------------------------------------------------------------------ L3 compute
def needed_checks(table: pa.Table, tool: str) -> list[str]:
    """The distinct check names of rows with tool = --tool and required true, in name order."""
    same_tool = pc.call_function("equal", [table.column("tool"), pa.scalar(tool, pa.string())])
    mask = pc.call_function("and_kleene", [same_tool, table.column("required")])
    picked = pc.call_function("filter", [table.column("check"), mask])
    return sorted({c for c in picked.to_pylist() if c is not None})


def order_key(rec: dict[str, Any]) -> tuple[int, int, int]:
    """Newest = latest written_utc, then started_utc (ruling 1.1); a null time sorts newest so it is never hidden."""
    if rec["written_utc"] is None or rec["started_utc"] is None:
        return (1, 0, 0)
    return (0, int(rec["written_utc"].timestamp()), int(rec["started_utc"].timestamp()))


def newest(recs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """All receipts tied for newest."""
    top = max(order_key(r) for r in recs)
    return [r for r in recs if order_key(r) == top]


def receipt_fault(rec: dict[str, Any]) -> str:
    """Why one receipt is not a pass, or '' when it passes."""
    empty = [c for c in ("result", *TIME_COLS) if rec[c] is None]
    if empty:
        return f"the newest receipt {rec['file']} has an empty {', '.join(empty)}"
    if rec["result"] != "PASS":
        return f"the newest receipt {rec['file']} failed"
    if not rec["pass_line_utc"] < rec["started_utc"]:
        return (f"the pass line was written at {rec['pass_line_utc'].isoformat()}, not before the run at "
                f"{rec['started_utc'].isoformat()} ({rec['file']})")
    return ""


def judge_check(check: str, recs: list[dict[str, Any]], tool: str, tool_fp: str) -> dict[str, Any]:
    """One gate row for one needed check."""
    mine = [r for r in recs if r["tool"] == tool and r["check"] == check]
    same = [r for r in mine if r["tool_fp"] == tool_fp]
    if not mine:
        return {"check": check, "found": False, "passed": False, "why": "no receipt for this tool and check"}
    if not same:
        return {"check": check, "found": False, "passed": False,
                "why": "no receipt for this version fingerprint (receipts exist for other fingerprints)"}
    tied = sorted(newest(same), key=lambda r: r["file"])
    faults = [f for f in (receipt_fault(r) for r in tied) if f]
    if faults:
        return {"check": check, "found": True, "passed": False, "why": faults[0]}
    return {"check": check, "found": True, "passed": True,
            "why": "pass: " + ", ".join(r["file"] for r in tied)}


def verdict_row(rows: list[dict[str, Any]], tool: str) -> dict[str, Any]:
    """Pass only when at least one check is needed and every needed check passed (ruling 1.3)."""
    if not rows:
        return {"check": None, "found": None, "passed": False, "why": f"no needed check is listed for tool {tool}"}
    n_pass = sum(1 for r in rows if r["passed"])
    return {"check": None, "found": None, "passed": n_pass == len(rows),
            "why": f"{n_pass} of {len(rows)} needed checks passed"}


# ------------------------------------------------------------------ L4 writers
def fingerprint(parts: list[bytes]) -> str:
    return hashlib.sha256(b"\x1f".join(parts)).hexdigest()[:16]


def find_receipt_tool() -> str:
    """Search the folders above the code and the working folder (the keeper may move src/)."""
    starts = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
    for start in starts:
        d = start
        while True:
            cand = os.path.join(d, RECEIPT_TOOL)
            if os.path.isfile(cand):
                return cand
            up = os.path.dirname(d)
            if up == d:
                break
            d = up
    raise Refused("the receipt tool was not found above the code or the working folder")  # pragma: no cover: lab has it


def write_gate(rows: list[dict[str, Any]], out: str) -> str:
    path = os.path.join(out, GATE_FILE)
    with open(path, "xb") as fh:
        pq.write_table(pa.Table.from_pylist(rows, schema=GATE_SCHEMA), fh)
    return path


def write_own_receipt(draft: dict[str, Any], out: str, receipt_dir: str) -> str:
    """Write the draft and run the receipt tool as its own command."""
    path = os.path.join(out, DRAFT_FILE)
    with open(path, "xb") as fh:
        pq.write_table(pa.Table.from_pylist([draft], schema=DRAFT_SCHEMA), fh)
    r = subprocess.run([sys.executable, "-B", find_receipt_tool(), path, receipt_dir],
                       capture_output=True, text=True, check=False)
    if r.returncode != 0:
        raise Refused(f"the receipt tool refused: {r.stderr.strip()}")
    return r.stdout.strip()


# ------------------------------------------------------------------ L5 entry
def parse(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="gate")
    for name in ("--tool", "--tool-fp", "--checks", "--receipts", "--out", "--receipt-dir"):
        p.add_argument(name, required=True)
    return p.parse_args(argv)


def check_args(a: argparse.Namespace) -> None:
    if not a.tool.strip():
        raise Refused("--tool is empty")
    if not FP.fullmatch(a.tool_fp):
        raise Refused(f"--tool-fp {a.tool_fp!r} is not 16 lowercase hex")
    for name, folder in (("--out", a.out), ("--receipt-dir", a.receipt_dir)):
        if not os.path.isdir(folder):
            raise Refused(f"{name} folder missing: {folder}")
    for name in (GATE_FILE, DRAFT_FILE):
        if os.path.exists(os.path.join(a.out, name)):
            raise Refused(f"{name} already in {a.out}; never overwritten")


def run(a: argparse.Namespace) -> int:
    began = time.monotonic()
    started = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    check_args(a)
    needed = needed_checks(load_checks(a.checks), a.tool)
    recs = load_receipts(a.receipts)
    rows = [judge_check(c, recs, a.tool, a.tool_fp) for c in needed]
    verdict = verdict_row(rows, a.tool)
    gate_path = write_gate([*rows, verdict], a.out)
    src = os.path.abspath(__file__)
    with open(src, "rb") as fh:
        src_bytes = fh.read()
    with open(a.checks, "rb") as fh:
        checks_bytes = fh.read()
    n_pass = sum(1 for r in rows if r["passed"])
    draft = {
        "tool": "gate", "tool_fp": fingerprint([src_bytes]), "check": "gate",
        "input_fp": fingerprint([a.tool.encode("utf-8"), a.tool_fp.encode("utf-8"), checks_bytes]),
        "pass_line": PASS_LINE,
        "pass_line_utc": datetime.datetime.fromtimestamp(int(os.stat(src).st_mtime), datetime.timezone.utc),
        "started_utc": started, "result": "PASS" if verdict["passed"] else "FAIL",
        "n_cases": len(rows), "n_pass": n_pass, "n_fail": len(rows) - n_pass,
        "run_s": time.monotonic() - began,
    }
    receipt_path = write_own_receipt(draft, a.out, a.receipt_dir)
    sys.stdout.write(f"{gate_path}\n{receipt_path}\n")
    return 0 if verdict["passed"] else 1


def main(argv: list[str]) -> int:
    a = parse(argv)
    try:
        return run(a)
    except Refused as exc:
        sys.stderr.write(f"REFUSED: {exc}\n")
        return 2


if __name__ == "__main__":  # pragma: no cover: the tests run the command as its own process
    sys.exit(main(sys.argv[1:]))
