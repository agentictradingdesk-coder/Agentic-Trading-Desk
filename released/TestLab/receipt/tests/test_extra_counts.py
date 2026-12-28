"""T3 extra tests: decision D4 (n_pass + n_fail = n_cases) when some cases failed, checked in-process.

Every other in-process valid draft had n_fail = 0, so a fault that subtracts n_fail went unseen.
"""
import datetime

import pyarrow as pa
import pytest

import receipt

UTC = datetime.timezone.utc
TS = pa.timestamp("s", tz="UTC")
DRAFT_TYPES = [
    ("tool", pa.string()), ("tool_fp", pa.string()), ("check", pa.string()), ("input_fp", pa.string()),
    ("pass_line", pa.string()), ("pass_line_utc", TS), ("started_utc", TS), ("result", pa.string()),
    ("n_cases", pa.int64()), ("n_pass", pa.int64()), ("n_fail", pa.int64()), ("run_s", pa.float64()),
]


def row_with(n_pass, n_fail, n_cases):
    return {
        "tool": "where_v2", "tool_fp": "0123456789abcdef", "check": "unit_tests", "input_fp": "fedcba9876543210",
        "pass_line": "all cases pass", "pass_line_utc": datetime.datetime(2026, 12, 1, 8, 0, 0, tzinfo=UTC),
        "started_utc": datetime.datetime(2026, 12, 7, 9, 30, 15, tzinfo=UTC), "result": "FAIL",
        "n_cases": n_cases, "n_pass": n_pass, "n_fail": n_fail, "run_s": 1.25,
    }


def table(row):
    return pa.table({n: [row[n]] for n, _ in DRAFT_TYPES}, schema=pa.schema(DRAFT_TYPES))


@pytest.mark.parametrize("n_pass,n_fail", [(4, 3), (0, 5), (1, 1)])
def test_extra_counts_that_add_with_failures_are_valid(n_pass, n_fail):
    assert receipt.validate_draft(table(row_with(n_pass, n_fail, n_pass + n_fail))) == []


@pytest.mark.parametrize("n_pass,n_fail,n_cases", [(4, 3, 1), (5, 0, 4), (2, 2, 0)])
def test_extra_counts_that_do_not_add_refused(n_pass, n_fail, n_cases):
    faults = receipt.validate_draft(table(row_with(n_pass, n_fail, n_cases)))
    assert len(faults) == 1 and "n_cases" in faults[0], faults
