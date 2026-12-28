"""T3 extra tests for luck_fdr: the error paths of run() and main() (ARCHITECTURE.md 6.5: exit 3 when statsmodels
refuses, a write fails or the receipt tool fails) and the script entry, in-process so lines are counted.
"""
import runpy
import sys

import pytest

import luck_fdr
from test_extra_inprocess import Box


def test_extra_statsmodels_refusal_exit3_c7(capsys, monkeypatch):
    """C7: a ValueError from multipletests is a refusal: exit 3, no results file, receipt FAIL."""
    def bad(*_a, **_k):
        raise ValueError("planted refusal")
    monkeypatch.setattr(luck_fdr, "multipletests", bad)
    b = Box(n_rows=3)
    code, _, err = b.run(capsys)
    assert code == 3
    assert "statsmodels refused: planted refusal" in err
    assert not (b.out / "results.parquet").exists()
    assert b.receipt()["result"] == "FAIL"
    b.done()


def test_extra_write_failure_exit3(capsys, monkeypatch):
    """6.5: an OSError while writing gives exit 3 and FAILED: cannot write on stderr."""
    def bad(*_a, **_k):
        raise OSError("planted disk error")
    monkeypatch.setattr(luck_fdr, "write_receipt", bad)
    b = Box(n_rows=3)
    code, out, err = b.run(capsys)
    assert code == 3
    assert err == "FAILED: cannot write: planted disk error\n"
    assert out == ""
    b.done()


def test_extra_receipt_tool_failure_exit3(capsys, monkeypatch):
    """C8 6.5: when the receipt tool fails, exit 3 and its exit code on stderr."""
    monkeypatch.setattr(luck_fdr, "RECEIPT_PARTS", ("no_such_receipt_tool", "receipt.py"))
    b = Box(n_rows=3)
    code, out, err = b.run(capsys)
    assert code == 3
    assert err.startswith("FAILED: receipt tool exit 2")
    assert out == ""
    b.done()


def test_extra_script_entry_exit_code(capsys, monkeypatch):
    """The script entry passes main's exit code to sys.exit."""
    b = Box(n_rows=3)
    monkeypatch.setattr(sys, "argv", ["luck_fdr.py", *b.argv(rate="2")])
    with pytest.raises(SystemExit) as ex:
        runpy.run_path(luck_fdr.__file__, run_name="__main__")
    assert ex.value.code == 2
    assert "not strictly between 0 and 1" in capsys.readouterr().err
    b.done()
