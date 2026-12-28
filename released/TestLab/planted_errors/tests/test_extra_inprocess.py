"""T3 extra tests: the T2 tests again, with the tool imported and main() called in this process.

The T2 tests run src/planted_errors.py through runpy as __main__; planted faults (mutmut 3) switch only under the
module name planted_errors, so they never reach those runs. Here the same tests run with run_tool calling
planted_errors.main(argv), plus checks of the receipt fingerprints and the lab-tool search.
"""
import hashlib
import importlib
import sys
from pathlib import Path

import pytest

import test_planted_errors as base

EXCLUDE = ("test_real_",)
for _name in dir(base):
    if _name.startswith("test_") and not _name.startswith(EXCLUDE):
        globals()[f"{_name}_inproc"] = getattr(base, _name)


def call_main(argv):
    """The tool's main(argv) in this process, by its module name; returns its exit code."""
    tool = importlib.import_module("planted_errors")
    old = sys.argv
    sys.argv = ["planted_errors.py", *argv]
    try:
        return int(tool.main(argv))
    except SystemExit as stop:
        return 0 if stop.code is None else int(stop.code)
    finally:
        sys.argv = old


@pytest.fixture(autouse=True)
def inprocess(monkeypatch):
    monkeypatch.setattr(base, "run_tool", call_main)


def sha16(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


# ask: one receipt in the lab's receipt shape; tool_fp is the tool's code, input_fp the input table
def test_extra_receipt_fingerprints_name_tool_and_input(tmp_path):
    tool = importlib.import_module("planted_errors")
    lab = base.Lab(tmp_path)
    assert lab.run([("removed_row", 1, "", None)]) == 0
    rec = lab.receipt()
    assert rec["tool_fp"] == sha16(tool.__file__)
    assert rec["input_fp"] == sha16(lab.input)
    assert rec["tool_fp"] != rec["input_fp"]
    assert rec["n_cases"] == 1 and rec["n_pass"] == 0 and rec["n_fail"] == 1


def test_extra_find_lab_tool_finds_receipt_and_refuses_unknown():
    tool = importlib.import_module("planted_errors")
    found = tool.find_lab_tool("receipt")
    assert found.is_file()
    assert found.name == "receipt.py" and found.parent.name == "src" and found.parent.parent.name == "receipt"
    with pytest.raises(tool.ToolFailed):
        tool.find_lab_tool("no_such_tool_zz")


def test_extra_draft_table_types_and_values():
    tool = importlib.import_module("planted_errors")
    import datetime
    started = datetime.datetime(2026, 1, 5, 1, 2, 3, tzinfo=datetime.timezone.utc)
    rows = [{"outcome": "caught"}, {"outcome": "missed"}, {"outcome": "false_alarm"}]
    draft = tool.draft_table(rows, ("aaaa", "bbbb"), started, 1.5)
    row = draft.to_pylist()[0]
    assert row["tool_fp"] == "aaaa" and row["input_fp"] == "bbbb"
    assert (row["n_cases"], row["n_pass"], row["n_fail"], row["result"]) == (3, 1, 2, "FAIL")
    assert row["started_utc"] == started and row["pass_line_utc"] == started
    assert str(draft.schema.field("started_utc").type) == "timestamp[s, tz=UTC]"
    assert str(draft.schema.field("n_cases").type) == "int64"
    assert str(draft.schema.field("run_s").type) == "double"
    assert str(draft.schema.field("tool").type) == "string"
    assert row["tool"] == "planted_errors" and row["check"] == "planted_errors"
    assert row["pass_line"] == "every plant caught and no false alarm" and row["run_s"] == 1.5
    passed = tool.draft_table([{"outcome": "caught"}], ("a", "b"), started, 0.0).to_pylist()[0]
    assert passed["result"] == "PASS" and passed["n_fail"] == 0
