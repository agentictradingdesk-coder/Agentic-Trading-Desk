"""passline_ledger V0.1: the test lab's append-only pass-line ledger (one parquet file).

Usage: python -B src/passline_ledger.py stamp|try|count --ledger LEDGER.parquet --out OUT_DIR [...]
  stamp --check C --tool T --question Q --line TEXT --numbers V1,V2 --who W   adds one stamp row
  try   --check C --tool T --question Q --started UTC_ISO --receipt PATH      adds one try row, or refuses it
  count                                                                      writes count.parquet (n_tries)
Every command checks every row's fingerprint first and writes one receipt through the lab's receipt tool.
Exit 0 = done, 1 = try refused, 2 = bad arguments, 3 = a changed row (STOPPED) or a write failed.
"""
import argparse
import datetime
import hashlib
import os
import subprocess
import sys

import pyarrow as pa
import pyarrow.parquet as pq

UTC = datetime.timezone.utc
TS_US = pa.timestamp("us", tz="UTC")
TS_S = pa.timestamp("s", tz="UTC")
TOOL = "passline_ledger"
SCHEMA = pa.schema([
    ("kind", pa.string()), ("check", pa.string()), ("tool", pa.string()), ("question", pa.string()),
    ("line", pa.string()), ("numbers", pa.list_(pa.float64())), ("who", pa.string()), ("at_utc", TS_US),
    ("started_utc", TS_US), ("receipt", pa.string()), ("fp", pa.string()),
])
COUNT_SCHEMA = pa.schema([("check", pa.string()), ("question", pa.string()), ("n_tries", pa.int64())])
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS_S), ("started_utc", TS_S), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
# Ruling 1 (testlab/rulings/passline_ledger_1.md): a receipt with no stamp of its own names the contract line the
# command applied, fixed when B5 passed its review (decisions.toml).
CONTRACT_UTC = datetime.datetime.fromisoformat("2026-12-07T16:04:45+00:00")
CONTRACT_LINE = {
    "stamp": "C1/C2: a stamp adds one row and keeps every earlier row",
    "try": "C3/C4: a try with no stamp, or before the newest stamp of its pair, is refused",
    "count": "C6: n_tries is the number of try rows per check and question",
    "stopped": "C8: a row whose fields no longer match its fp stops the command",
}
RECEIPT_PARTS = ("receipt", "src", "receipt.py")
LAB_LAYOUTS = ((), ("tools",), ("testlab", "tools"))
RECEIPT_LIMIT_S = 60
RECEIPT_TOOL = ""  # empty: found at the run, never at import


# ---------- L5 helpers: arguments ----------

def utc_time(text: str) -> datetime.datetime:
    """A UTC ISO time with its offset; a time with no offset is refused by argparse (ValueError)."""
    t = datetime.datetime.fromisoformat(text)
    if t.tzinfo is None:
        raise ValueError(f"time has no UTC offset: {text}")
    return t.astimezone(UTC)


def float_list(text: str) -> list[float]:
    return [float(x) for x in text.split(",") if x.strip()]


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog=TOOL)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("stamp", "try", "count"):
        s = sub.add_parser(name)
        s.add_argument("--ledger", required=True)
        s.add_argument("--out", required=True)
        if name != "count":
            s.add_argument("--check", required=True)
            s.add_argument("--tool", required=True)
            s.add_argument("--question", required=True)
    stamp = sub.choices["stamp"]
    stamp.add_argument("--line", required=True)
    stamp.add_argument("--numbers", required=True, type=float_list)
    stamp.add_argument("--who", required=True)
    try_ = sub.choices["try"]
    try_.add_argument("--started", required=True, type=utc_time)
    try_.add_argument("--receipt", required=True)
    return p.parse_args(argv)


# ---------- L2 reader ----------

def read_ledger(path: str) -> pa.Table:
    """The whole ledger as read; an empty table with the contract columns when the file does not exist."""
    if not os.path.exists(path):
        return SCHEMA.empty_table()
    with pq.ParquetFile(path) as pf:
        return pf.read()


def file_bytes(path: str) -> bytes:
    if not os.path.exists(path):
        return b""
    with open(path, "rb") as fh:
        return fh.read()


# ---------- L3 check and compute ----------

def time_text(t: datetime.datetime | None) -> str | None:
    return None if t is None else t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.%f")


def row_fp(row: dict[str, object]) -> str:
    """sha256 hex of every field but fp, in column order, one text form per type (decisions.toml)."""
    nums = row["numbers"]
    fields = (row["kind"], row["check"], row["tool"], row["question"], row["line"],
              [repr(float(x)) for x in nums] if isinstance(nums, list) else nums, row["who"],
              time_text(row["at_utc"]), time_text(row["started_utc"]),  # type: ignore[arg-type]
              row["receipt"])
    return hashlib.sha256(repr(fields).encode("utf-8")).hexdigest()


def bad_rows(rows: list[dict[str, object]]) -> list[int]:
    """Row numbers whose fp does not match their fields."""
    return [i for i, r in enumerate(rows) if r["fp"] != row_fp(r)]


def with_fp(row: dict[str, object]) -> dict[str, object]:
    row["fp"] = row_fp(row)
    return row


def new_stamp(args: argparse.Namespace, now: datetime.datetime) -> dict[str, object]:
    return with_fp({"kind": "stamp", "check": args.check, "tool": args.tool, "question": args.question,
                    "line": args.line, "numbers": args.numbers, "who": args.who, "at_utc": now,
                    "started_utc": None, "receipt": "", "fp": ""})


def new_try(args: argparse.Namespace, now: datetime.datetime) -> dict[str, object]:
    return with_fp({"kind": "try", "check": args.check, "tool": args.tool, "question": args.question,
                    "line": "", "numbers": [], "who": "", "at_utc": now, "started_utc": args.started,
                    "receipt": args.receipt, "fp": ""})


def newest_stamp(rows: list[dict[str, object]], check: str, question: str) -> dict[str, object] | None:
    """The stamp row with the largest at_utc for this check and question (decisions.toml)."""
    stamps = [r for r in rows if r["kind"] == "stamp" and r["check"] == check and r["question"] == question]
    return max(stamps, key=lambda r: r["at_utc"]) if stamps else None  # type: ignore[arg-type,return-value]


def tries_per_pair(rows: list[dict[str, object]]) -> pa.Table:
    n: dict[tuple[str, str], int] = {}
    for r in rows:
        if r["kind"] == "try":
            key = (str(r["check"]), str(r["question"]))
            n[key] = n.get(key, 0) + 1
    out = [{"check": c, "question": q, "n_tries": k} for (c, q), k in sorted(n.items())]
    return pa.Table.from_pylist(out, schema=COUNT_SCHEMA)


# ---------- fingerprints of files ----------

def sha16(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


# ---------- L4 writers ----------

def append_row(path: str, ledger: pa.Table, row: dict[str, object]) -> pa.Table:
    """Old rows as read plus the new row, written beside the ledger and moved over it whole (decisions.toml)."""
    new = pa.Table.from_pylist([row], schema=SCHEMA)
    table = pa.concat_tables([ledger, new]) if ledger.num_rows else new
    part = path + ".part"
    pq.write_table(table, part)
    os.replace(part, path)
    return new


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


def write_receipt(out: str, draft: dict[str, object]) -> subprocess.CompletedProcess[str]:
    """The one-row draft, then the receipt tool run as its own command into OUT_DIR/receipts."""
    folder = os.path.join(out, "receipts")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(out, "draft.parquet")
    pq.write_table(pa.Table.from_pylist([draft], schema=DRAFT_SCHEMA), path)
    tool = RECEIPT_TOOL or find_receipt_tool([os.path.dirname(os.path.abspath(__file__)), os.getcwd()])
    return subprocess.run([sys.executable, "-B", tool, path, folder], capture_output=True, text=True,
                          timeout=RECEIPT_LIMIT_S, check=False)


# ---------- L5 entry ----------

def to_second(t: datetime.datetime) -> datetime.datetime:
    return t.astimezone(UTC).replace(microsecond=0)


def run_command(args: argparse.Namespace, ledger: pa.Table, rows: list[dict[str, object]],
                now: datetime.datetime) -> tuple[str, str, datetime.datetime]:
    """Does the command; returns (word, pass_line, pass_line_utc). word is done or refused."""
    out = args.out
    if args.cmd == "count":
        pq.write_table(tries_per_pair(rows), os.path.join(out, "count.parquet"))
        return "done", CONTRACT_LINE["count"], CONTRACT_UTC
    if args.cmd == "stamp":
        pq.write_table(append_row(args.ledger, ledger, new_stamp(args, now)), os.path.join(out, "row.parquet"))
        return "done", CONTRACT_LINE["stamp"], CONTRACT_UTC
    stamp = newest_stamp(rows, args.check, args.question)
    if stamp is None or args.started < stamp["at_utc"]:  # type: ignore[operator]
        pq.write_table(SCHEMA.empty_table(), os.path.join(out, "row.parquet"))
        return "refused", CONTRACT_LINE["try"], CONTRACT_UTC
    pq.write_table(append_row(args.ledger, ledger, new_try(args, now)), os.path.join(out, "row.parquet"))
    return "done", str(stamp["line"]), stamp["at_utc"]  # type: ignore[return-value]


def main(argv: list[str]) -> int:
    started = datetime.datetime.now(UTC)
    args = parse_args(argv)
    before = file_bytes(args.ledger)
    ledger = read_ledger(args.ledger)
    rows = ledger.to_pylist()
    bad = bad_rows(rows)
    try:
        if bad:
            word, line, line_utc = "stopped", CONTRACT_LINE["stopped"], CONTRACT_UTC
        else:
            word, line, line_utc = run_command(args, ledger, rows, datetime.datetime.now(UTC))
        draft = {"tool": TOOL, "tool_fp": sha16(file_bytes(os.path.abspath(__file__))),
                 "check": f"{TOOL} {args.cmd}", "input_fp": sha16(before), "pass_line": line,
                 "pass_line_utc": to_second(line_utc), "started_utc": to_second(started),
                 "result": "PASS" if word == "done" else "FAIL", "n_cases": len(rows),
                 "n_pass": len(rows) - len(bad), "n_fail": len(bad),
                 "run_s": (datetime.datetime.now(UTC) - started).total_seconds()}
        done = write_receipt(args.out, draft)
    except (OSError, pa.ArrowException, subprocess.TimeoutExpired) as exc:
        sys.stderr.write(f"FAILED: cannot write: {exc}\n")
        return 3
    if done.returncode != 0:
        sys.stderr.write(f"FAILED: receipt tool exit {done.returncode}: {done.stderr.strip()}\n")
        return 3
    sys.stdout.write(done.stdout)
    if word == "stopped":
        sys.stderr.write(f"STOPPED: rows whose fp does not match: {bad}\n")
        return 3
    if word == "refused":
        sys.stderr.write("REFUSED: no stamp for this check and question, or started before its newest stamp\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
