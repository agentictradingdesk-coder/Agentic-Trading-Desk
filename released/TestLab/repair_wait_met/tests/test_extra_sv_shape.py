"""T3 extra tests: a time of the right length but the wrong shape is never a time (src line 60 was run by no test).

They run the tool in-process (import repair_wait_met) on a planted tools root in tmp_path.
"""

import importlib
import sys

import pytest

NOW = "2026-12-11T10:15:00Z"


def _run(monkeypatch, capsys, argv):
    """Run main() with argv; return (exit code, stdout)."""
    mod = importlib.import_module("repair_wait_met")
    monkeypatch.setattr(sys, "argv", ["repair_wait_met.py", *argv])
    code = mod.main()
    return code, capsys.readouterr().out


@pytest.mark.parametrize(
    "updated",
    ["2026-12-10 09:00:00Z", "2026-12-10T09:00:00+", "2026/12/10T09:00:00Z", "2026-12-1aT09:00:00Z"],
)
def test_extra_sv_shape_updated_of_twenty_chars_refused(tmp_path, monkeypatch, capsys, updated):
    """An updated text with ISO's length but a wrong character is REFUSED (exit 2), naming the item and 'updated'."""
    assert len(updated) == len(NOW)
    root = tmp_path / "tools"
    (root / "kiln_sorter").mkdir(parents=True)
    (root / "kiln_sorter" / "STATUS.md").write_text("Step list: flow_two.toml.\n", encoding="utf-8")
    lst = tmp_path / "repairs.toml"
    lst.write_text(
        f'[[item]]\nid = 41\nstep = "fill"\nwaits_for_tool = "kiln_sorter"\nupdated = "{updated}"\n',
        encoding="utf-8",
    )
    code, out = _run(monkeypatch, capsys, ["check", "--list", str(lst), "--now", NOW, "--tools-root", str(root)])
    assert code == 2
    assert "REFUSED" in out
    assert "41" in out
    assert "updated" in out


def test_extra_sv_shape_parse_iso_wrong_shape_is_none():
    """parse_iso gives None for a 20-character text with a wrong separator or a letter in a digit place."""
    mod = importlib.import_module("repair_wait_met")
    assert mod.parse_iso("2026-12-10T09:00:00Z") is not None
    assert mod.parse_iso("2026-12-10 09:00:00Z") is None
    assert mod.parse_iso("2026-12-10T09:00:0aZ") is None
    assert mod.parse_iso("2026-12-10T09-00:00Z") is None
