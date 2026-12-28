"""Proof for a dispute on tests/test_flush_list_check.py l.757-758 (flush_list_check B7, builder2, 8 Dec 2026).

The test asserts abs(stored - 2.0877) < 1e-3, where stored is the HYPE_321 room_before that the test's own helper
room_words() reads from the sha16-pinned FLUSHALL_ROOM2.parquet (114867ebfe0a8d9d), last row per flush_id winning.
The keeper's real run (.keeper/real_run.log l.24-25) got stored = 2.0626198980540362. The tool's code is not called
on this line, so no code can make it pass. This script reads the stored file and prints every HYPE_321 row.
"""
import hashlib
import sys

import pyarrow.parquet as pq

ROOM = "${HOME_DIR}/dev/AI_Trading_Team/work/strategy_handoff/flush10_20261207/FLUSHALL_ROOM2.parquet"
TEST_VALUE = 2.0877
TEST_TOL = 1e-3
WANT_SHA16 = "114867ebfe0a8d9d"


def main() -> int:
    with open(ROOM, "rb") as fh:
        got = hashlib.sha256(fh.read()).hexdigest()[:16]
    print(f"FLUSHALL_ROOM2 sha16 {got} (stamped {WANT_SHA16}, same: {got == WANT_SHA16})")
    with pq.ParquetFile(ROOM) as pf:
        names = pf.schema_arrow.names
        cols = [c for c in ("flush_id", "coin", "minute_t", "cost", "usual_1m_pct", "room_before") if c in names]
        rows = pf.read(columns=cols).to_pylist()
    hype = [r for r in rows if str(r["flush_id"]) == "HYPE_321"]
    print(f"rows in file: {len(rows)}; rows with flush_id HYPE_321: {len(hype)}")
    for r in hype:
        print("  ", r)
    last = {str(r["flush_id"]): r for r in rows}["HYPE_321"]
    stored = float(last["room_before"])
    print(f"room_words() picks the last row: room_before = {stored!r}")
    print(f"test line 758 wants |stored - {TEST_VALUE}| < {TEST_TOL}; it is {abs(stored - TEST_VALUE)!r}")
    if abs(stored - TEST_VALUE) < TEST_TOL:
        print("the stored value agrees with the test: no dispute")
        return 1
    print("WHY: the stored file does not hold 2.0877 for HYPE_321, and line 758 reads only that file through the "
          "test's own helper, before any output of the tool is looked at. No code can change it. The constant "
          "2.0877 comes from the rulings' text (0.27140 / 0.13), not from this file.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
