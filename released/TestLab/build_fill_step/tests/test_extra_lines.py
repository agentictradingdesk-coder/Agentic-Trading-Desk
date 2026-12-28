"""T3 extra tests: lines the T2 suite left unrun (parse_day on an impossible date, the __main__ exit line).

Claims: a day must be a real calendar day YYYYMMDD (usage error, exit 2, CONTRACT/ASK usage); the tool run as a
program exits with the code main() returns (covers D with no union: NOT COVERED, exit 3, DESIGN step 2).
"""
import argparse
import runpy
import sys

import pytest

import build_fill_step


@pytest.mark.parametrize("text", ["20261332", "20260230", "20261200"])
def test_parse_day_refuses_impossible_date(text):
    with pytest.raises(argparse.ArgumentTypeError) as e:
        build_fill_step.parse_day(text)
    assert f"day must be YYYYMMDD, got {text!r}" in str(e.value)


def test_parse_day_keeps_a_real_date():
    assert build_fill_step.parse_day("20240229") == "20240229"


@pytest.mark.parametrize("text", ["20261332", "2026121", "2026121x"])
def test_main_impossible_day_is_usage_error(text, tmp_path, capsys):
    with pytest.raises(SystemExit) as e:
        build_fill_step.main(["covers", text, "--fu", str(tmp_path), "--out-root", str(tmp_path)])
    assert e.value.code == 2
    out = capsys.readouterr()
    assert out.out == ""
    assert "day must be YYYYMMDD" in out.err


def test_run_as_program_exits_with_main_code(tmp_path, monkeypatch, capsys):
    argv = ["build_fill_step.py", "covers", "20261210", "--fu", str(tmp_path), "--out-root", str(tmp_path)]
    monkeypatch.setattr(sys, "argv", argv)
    with pytest.raises(SystemExit) as e:
        runpy.run_path(build_fill_step.__file__, run_name="__main__")
    assert e.value.code == 3
    assert capsys.readouterr().out == "NOT COVERED 20261210: no union of 20261210\n"
