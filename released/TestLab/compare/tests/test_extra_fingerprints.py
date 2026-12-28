"""T3 extra: the draft row names the tool's code by tool_fp and the inputs by input_fp, never one for the other.

Covers survivor compare.x_draft_table__mutmut_13 (input_fp written into tool_fp).
"""
import datetime

import compare


def make_draft(clean: int) -> dict[str, object]:
    started = datetime.datetime(2026, 12, 7, 17, 0, 0, tzinfo=datetime.timezone.utc)
    counts = {"n_cases": 5, "n_pass": 3, "clean": clean}
    table = compare.draft_table(counts, ("toolfp0000000000", "inputfp000000000"), started, 1.5)
    return table.to_pylist()[0]


def test_extra_draft_tool_fp_is_the_code_and_input_fp_the_inputs() -> None:
    row = make_draft(0)
    assert row["tool_fp"] == "toolfp0000000000"
    assert row["input_fp"] == "inputfp000000000"


def test_extra_draft_counts_and_result() -> None:
    row = make_draft(0)
    assert row["tool"] == "compare"
    assert row["result"] == "FAIL"
    assert (row["n_cases"], row["n_pass"], row["n_fail"]) == (5, 3, 2)
    assert make_draft(1)["result"] == "PASS"


def test_extra_receipt_tool_found_in_each_lab_layout(tmp_path) -> None:
    for layout in (("tools",), ("testlab", "tools")):
        root = tmp_path.joinpath("lab_" + "_".join(layout))
        tool = root.joinpath(*layout, "receipt", "src", "receipt.py")
        tool.parent.mkdir(parents=True)
        tool.write_text("")
        start = root.joinpath(*layout, "compare", "src")
        start.mkdir(parents=True)
        assert compare.find_receipt_tool([str(start)]) == str(tool)
