"""receipt V0.1: write one fixed-shape receipt parquet from a one-row draft parquet.

Usage: python -B src/receipt.py DRAFT_PARQUET RECEIPTS_DIR
Exit 0 = written (path on stdout), 2 = bad arguments or bad draft, 3 = folder missing or name taken.
"""
import datetime
import hashlib
import io
import math
import os
import re
import sys
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

TS = pa.timestamp("s", tz="UTC")
DRAFT_SCHEMA = pa.schema([
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
])
RECEIPT_SCHEMA = DRAFT_SCHEMA.append(pa.field("written_utc", TS))

FP = re.compile(r"[0-9a-f]{16}")
TEXT = ("tool", "check", "pass_line")
COUNTS = ("n_cases", "n_pass", "n_fail")
RESULTS = ("PASS", "FAIL")


def read_draft(path: str) -> pa.Table:
    """L2: read the draft parquet, nothing else."""
    return pq.read_table(path)


def to_seconds(table: pa.Table) -> pa.Table:
    """Parquet has no second unit: bring UTC timestamps of any unit back to seconds; a lost fraction raises."""
    for i, f in enumerate(table.schema):
        if pa.types.is_timestamp(f.type) and f.type.tz == "UTC" and f.type != TS:
            table = table.set_column(i, f.name, table.column(i).cast(TS, safe=True))
    return table


def schema_faults(table: pa.Table) -> list[str]:
    """Columns must be exactly DRAFT_SCHEMA: names, order and types."""
    want = {f.name: f.type for f in DRAFT_SCHEMA}
    have = {f.name: f.type for f in table.schema}
    faults = [f"missing column {n}" for n in want if n not in have]
    faults += [f"extra column {n}" for n in have if n not in want]
    faults += [f"column {n} is {have[n]}, must be {t}" for n, t in want.items() if n in have and have[n] != t]
    if not faults and table.schema.names != DRAFT_SCHEMA.names:
        faults.append("columns out of order")
    return faults


def value_faults(row: dict[str, Any]) -> list[str]:
    """Rules F4-F5 on the one row."""
    faults = [f"{n} is null" for n, v in row.items() if v is None]
    if faults:
        return faults
    faults += [f"{n} is empty" for n in TEXT if not row[n].strip()]
    faults += [f"{n} is not 16 lowercase hex" for n in ("tool_fp", "input_fp") if not FP.fullmatch(row[n])]
    if row["result"] not in RESULTS:
        faults.append("result must be PASS or FAIL")
    faults += [f"{n} is negative" for n in COUNTS if row[n] < 0]
    if row["n_pass"] + row["n_fail"] != row["n_cases"]:
        faults.append("n_pass + n_fail != n_cases")
    if not math.isfinite(row["run_s"]) or row["run_s"] < 0:
        faults.append("run_s must be finite and >= 0")
    return faults


def validate_draft(table: pa.Table) -> list[str]:
    """L3: every fault of F2-F5, no I/O."""
    faults = schema_faults(table)
    if faults:
        return faults
    if table.num_rows != 1:
        return [f"draft has {table.num_rows} rows, must be 1"]
    return value_faults(table.to_pylist()[0])


def receipt_name(row: dict[str, Any]) -> str:
    """receipt_<started>_<pid>_<key8>.parquet."""
    key = "\x1f".join(str(row[n]) for n in ("tool", "tool_fp", "check", "input_fp", "started_utc"))
    key8 = hashlib.sha256(key.encode("utf-8")).hexdigest()[:8]
    started = row["started_utc"].strftime("%Y%m%dT%H%M%SZ")
    return f"receipt_{started}_{os.getpid()}_{key8}.parquet"


def receipt_bytes(table: pa.Table, written: datetime.datetime) -> bytes:
    """The receipt table as parquet bytes: draft columns plus written_utc."""
    cols = [table.column(n) for n in DRAFT_SCHEMA.names] + [pa.array([written], type=TS)]
    buf = io.BytesIO()
    pq.write_table(pa.Table.from_arrays(cols, schema=RECEIPT_SCHEMA), buf)
    return buf.getvalue()


def write_receipt(table: pa.Table, folder: str) -> str:
    """L4: exclusive create, never overwrite; a failed write keeps no partial file."""
    written = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    data = receipt_bytes(table, written)
    path = os.path.join(folder, receipt_name(table.to_pylist()[0]))
    created = False
    try:
        # The close is inside the try: a receipt is smaller than the write buffer, so a full disk shows at close.
        with open(path, "xb") as fh:
            created = True
            fh.write(data)
    except OSError:
        if created:  # a name taken or a folder refused never removes a file this run did not make
            os.remove(path)
        raise
    return path


def refuse(code: int, faults: list[str]) -> int:
    sys.stderr.write("REFUSED: " + "; ".join(faults) + "\n")
    return code


def main(argv: list[str]) -> int:
    """L5: argv -> exit code; refuses before any output."""
    if len(argv) != 2:
        sys.stderr.write("usage: python -B src/receipt.py DRAFT_PARQUET RECEIPTS_DIR\n")
        return 2
    draft, folder = argv
    try:
        table = to_seconds(read_draft(draft))
    except (OSError, pa.ArrowException) as exc:
        return refuse(2, [f"cannot read draft: {exc}"])
    faults = validate_draft(table)
    if faults:
        return refuse(2, faults)
    if not os.path.isdir(folder):
        return refuse(3, [f"receipts folder missing: {folder}"])
    try:
        path = write_receipt(table, folder)
    except OSError as exc:
        return refuse(3, [f"cannot write receipt: {exc}"])
    sys.stdout.write(path + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
