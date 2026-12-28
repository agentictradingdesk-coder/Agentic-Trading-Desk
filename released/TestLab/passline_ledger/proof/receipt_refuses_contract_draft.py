"""Proof: the receipt a stamp or count must write by the contract is refused by the lab's receipt tool.

answers.toml receipt_fields: pass_line is "the newest stamp line for a try, empty otherwise", pass_line_utc "that
stamp at_utc". So a stamp or count receipt draft has pass_line "" and pass_line_utc null. The receipt tool
(testlab/tools/receipt/src/receipt.py value_faults) refuses both, yet tests/test_passline_ledger.py
test_known_receipt_of_stamp_and_count_C10 needs a PASS receipt from stamp and count. No code meets all three.
Run: testlab/.venv/bin/python -B testlab/tools/passline_ledger/proof/receipt_refuses_contract_draft.py
"""
import datetime
import os
import subprocess
import sys
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq

TS = pa.timestamp("s", tz="UTC")
RECEIPT_PARTS = ("testlab", "tools", "receipt", "src", "receipt.py")


def receipt_tool() -> str:
    """The receipt tool, from the working folder or a folder above this file."""
    starts = [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]
    for start in starts:
        folder = start
        while True:
            path = os.path.join(folder, *RECEIPT_PARTS)
            if os.path.isfile(path):
                return path
            if os.path.dirname(folder) == folder:
                break
            folder = os.path.dirname(folder)
    return os.path.join(os.getcwd(), *RECEIPT_PARTS)


def contract_draft() -> pa.Table:
    """A stamp receipt draft exactly as answers.toml receipt_fields says: pass_line empty, pass_line_utc empty."""
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    row = {"tool": "passline_ledger", "tool_fp": "0" * 16, "check": "passline_ledger stamp", "input_fp": "0" * 16,
           "pass_line": "", "pass_line_utc": None, "started_utc": now, "result": "PASS",
           "n_cases": 0, "n_pass": 0, "n_fail": 0, "run_s": 0.1}
    schema = pa.schema([(k, TS if k.endswith("_utc") else pa.float64() if k == "run_s"
                         else pa.int64() if k.startswith("n_") else pa.string()) for k in row])
    return pa.Table.from_pylist([row], schema=schema)


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        draft = os.path.join(tmp, "draft.parquet")
        pq.write_table(contract_draft(), draft)
        done = subprocess.run([sys.executable, "-B", receipt_tool(), draft, tmp], capture_output=True, text=True,
                              timeout=60, check=False)
    sys.stdout.write(f"receipt tool exit {done.returncode}: {done.stderr.strip()}\n")
    if done.returncode != 0:
        sys.stdout.write("so the PASS receipt the test wants for stamp and count cannot be written under the contract\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
