"""T3 extra tests of tidy_drive_holes (tester, 2026-12-11): one per planted fault that survived. No real drive is touched."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_extra_holes as E  # noqa: E402

mod, lab = E.mod, E.lab


def test_extra_long_check_names_its_lines_file(mod, capsys):  # noqa: F811
    paths = [f"/elsewhere/{i}" for i in range(mod.SCREEN_LINES + 1)]
    assert mod.cmd_check(paths, mod.settings()) == 1
    names = [n for n in os.listdir(os.path.join(mod.OPS, "checks")) if "LINES" in n or "None" in n]
    assert len(names) == 1 and re.fullmatch(r"CHECK_LINES_\d{8}T\d{6}Z\.txt", names[0])
    assert f"ops/tidy/checks/{names[0]})" in capsys.readouterr().out


def test_extra_hold_reads_the_watched_texts_once(mod, lab, monkeypatch):  # noqa: F811
    """One reading of the jobs, keep lists and registers serves every row of a hold."""
    rows = [E.X.row(E.X.R.folder(lab, "base", n)) for n in ("ABC", "DEF", "GHI")]
    own, calls = mod.watched_texts, []
    monkeypatch.setattr(mod, "watched_texts", lambda s: calls.append(1) or own(s))
    assert mod.hold_core(rows, mod.settings(), True, "hold") == 0
    assert len(calls) == 1


def test_extra_watched_texts_stops_two_folders_down(mod, tmp_path):  # noqa: F811
    root = tmp_path / "LaunchAgents"
    for p, text in ((root / "one" / "a.plist", "read"), (root / "one" / "two" / "b.plist", "too deep")):
        E.H.write(p, text)
    assert mod.watched_texts({"watch_files": [str(root)]}) == [(str(root / "one" / "a.plist"), "read")]
