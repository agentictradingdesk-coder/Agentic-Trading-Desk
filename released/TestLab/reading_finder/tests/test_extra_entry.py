"""T3 extra test for reading_finder (tester4, 2026-12-10): the file run as a command ends with main's exit code."""
import importlib
import runpy
import sys

import pytest


def test_extra_entry_run_as_a_command(monkeypatch, capsys):
    path = str(importlib.import_module("reading_finder").__file__)
    monkeypatch.setattr(sys, "argv", [path])
    with pytest.raises(SystemExit) as stop:
        runpy.run_path(path, run_name="__main__")
    assert stop.value.code == 2
    said = capsys.readouterr()
    assert (said.out, said.err) == ("", "REFUSED: the following arguments are required: command\n")
