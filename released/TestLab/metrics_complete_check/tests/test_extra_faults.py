"""T3 extra tests of metrics_complete_check (tester3, 2026-12-12): the planted faults the T3 run of 20:42:56Z left alive.

- mcc_count._flags: a null text counts as an empty text, so without a reason it is a no-reason row.
- metrics_complete_check.chunks_of: the run length is rounded up to a whole number of days.
- metrics_complete_check.report: lists of unequal length stop the run, no row is dropped in silence.
"""
from __future__ import annotations

import pyarrow as pa
import pytest

import mcc_count
import metrics_complete_check as mcc

DAYS = [(20251015, 1_760_486_400), (20251016, 1_760_572_800), (20251017, 1_760_659_200)]


@pytest.mark.parametrize("kind", [pa.string(), pa.dictionary(pa.int32(), pa.string())])
def test_extra_null_text_is_empty(kind: pa.DataType) -> None:
    """Rows: a value, a null text with no reason, a null text with an EMPTY: label, a null text of class empty."""
    t = pa.table(
        {
            "text": pa.array(["5", None, None, None], pa.string()),
            "label": pa.array([None, None, "EMPTY: no trade", None], pa.string()),
            "class": pa.array([None, None, None, "empty"], pa.string()),
        }
    )
    t = t.cast(pa.schema([(name, kind) for name in t.column_names]))
    assert mcc_count.no_reason_rows(t).tolist() == [1]


def test_extra_chunks_round_up_to_whole_days() -> None:
    """Three days for two workers: 1.5 days each is rounded up to 2, so the runs are 2 days and 1 day."""
    assert mcc.chunks_of(DAYS, 2) == [DAYS[:2], DAYS[2:]]


@pytest.mark.parametrize(
    ("ids", "states", "minutes"),
    [
        (["a", "b"], ["PRESENT"], [1440, 1440]),
        (["a", "b"], ["PRESENT", "PRESENT"], [1440]),
        (["a"], ["PRESENT", "MISSING"], [1440, 0]),
    ],
)
def test_extra_report_refuses_unequal_lists(ids: list[object], states: list[str], minutes: list[int]) -> None:
    """A list shorter than the others would hide a row from the verdict: it raises."""
    with pytest.raises(ValueError, match=r"zip\(\)"):
        mcc.report("BTC", 20251015, ids, states, minutes)
