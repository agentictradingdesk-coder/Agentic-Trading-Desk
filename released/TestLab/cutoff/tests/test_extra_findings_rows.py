"""T3 extra (tester5, 7 Dec 2026): each finding row holds the value with and without later rows on the right side.

Claim (card, claims): every difference is one row in findings.parquet with the cut, the key, the column and the value
with and without later rows. A cell that differs keeps the full run's value in with_later and the cut run's value in
without_later; a row in the full run only has its values as text in with_later and nothing in without_later, and the
other way round for a row in the cut run only (ARCHITECTURE 5.4). The exact key text is not in the contract, so rows
are found by the key value they hold. Fast: to_findings is called on hand-made compare outputs, no subprocess.
"""
import datetime

import pyarrow as pa

import cutoff

CUT = datetime.datetime(2026, 5, 1, 0, 1, tzinfo=datetime.timezone.utc)


def compare_parts() -> dict[str, pa.Table]:
    """Compare's three outputs for key k: one differing cell, one row in the full run only, one in the cut run only."""
    cells = pa.table({"k": ["alpha"], "column": ["v"], "first": ["10"], "second": ["11"]})
    only_first = pa.table({"k": ["bravo"], "v": [2020]})
    only_second = pa.table({"k": ["charlie"], "v": [3030]})
    return {"cells": cells, "only_first": only_first, "only_second": only_second}


def find(name: str) -> dict:
    rows = cutoff.to_findings(CUT, compare_parts(), ["k"], False)
    assert len(rows) == 3
    hits = [r for r in rows if name in r["key"]]
    assert len(hits) == 1
    return hits[0]


def test_cell_finding_keeps_both_values() -> None:
    row = find("alpha")
    assert row["column"] == "v"
    assert row["with_later"] == "10"
    assert row["without_later"] == "11"


def test_full_only_row_has_its_values_with_later_and_none_without() -> None:
    row = find("bravo")
    assert row["column"] == ""
    assert "2020" in row["with_later"]
    assert "bravo" not in row["with_later"]
    assert row["without_later"] is None


def test_cut_only_row_has_its_values_without_later_and_none_with() -> None:
    row = find("charlie")
    assert row["column"] == ""
    assert row["with_later"] is None
    assert "3030" in row["without_later"]
    assert "charlie" not in row["without_later"]
