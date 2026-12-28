"""T3 round 2 extra tests: each kills a planted fault that survived (named in its docstring).

SCOPE: "list, now and tools root are all required arguments", so leaving one out is a usage error (exit 2, argparse),
never a run with None. The 'after now' refusal names the item and its own updated text (design step 3).
"""

import importlib
import sys

import pytest

NOW = "2026-12-11T10:15:00Z"


def _plant(tmp_path):
    """A tools root with no STATUS.md and a list with one kept item (id 6, tool omega_tool); return (list, root)."""
    root = tmp_path / "tools"
    root.mkdir()
    lst = tmp_path / "repairs.toml"
    lst.write_text(
        '[[item]]\nid = 6\nstep = "fill"\nwaits_for_tool = "omega_tool"\nupdated = "2026-12-01T00:00:00Z"\n',
        encoding="utf-8",
    )
    return lst, root


def _usage_error(monkeypatch, capsys, argv):
    """main() on argv must stop in argparse with exit 2 and print nothing on stdout."""
    mod = importlib.import_module("repair_wait_met")
    monkeypatch.setattr(sys, "argv", ["repair_wait_met.py", *argv])
    with pytest.raises(SystemExit) as stop:
        mod.main()
    assert stop.value.code == 2
    assert capsys.readouterr().out == ""


def test_extra_sv2_list_is_required(tmp_path, monkeypatch, capsys):
    """x_command_parser__mutmut_28: check without --list is a usage error."""
    _lst, root = _plant(tmp_path)
    _usage_error(monkeypatch, capsys, ["check", "--now", NOW, "--tools-root", str(root)])


def test_extra_sv2_now_is_required(tmp_path, monkeypatch, capsys):
    """x_command_parser__mutmut_42: check without --now is a usage error, not a REFUSED line."""
    lst, root = _plant(tmp_path)
    _usage_error(monkeypatch, capsys, ["check", "--list", str(lst), "--tools-root", str(root)])


def test_extra_sv2_tools_root_is_required(tmp_path, monkeypatch, capsys):
    """x_command_parser__mutmut_44: check without --tools-root is a usage error."""
    lst, _root = _plant(tmp_path)
    _usage_error(monkeypatch, capsys, ["check", "--list", str(lst), "--now", NOW])


def test_extra_sv2_updated_after_now_refusal_text(tmp_path, monkeypatch, capsys):
    """x_kept_items__mutmut_39 and _41: the refusal names the item id and its updated text as written."""
    root = tmp_path / "tools"
    root.mkdir()
    lst = tmp_path / "repairs.toml"
    lst.write_text(
        '[[item]]\nid = 6\nstep = "fill"\nwaits_for_tool = "omega_tool"\nupdated = "2026-12-11T10:15:01Z"\n',
        encoding="utf-8",
    )
    mod = importlib.import_module("repair_wait_met")
    monkeypatch.setattr(
        sys, "argv", ["repair_wait_met.py", "check", "--list", str(lst), "--now", NOW, "--tools-root", str(root)]
    )
    code = mod.main()
    assert code == 2
    assert capsys.readouterr().out == "REFUSED: item 6: updated 2026-12-11T10:15:01Z is after now\n"
