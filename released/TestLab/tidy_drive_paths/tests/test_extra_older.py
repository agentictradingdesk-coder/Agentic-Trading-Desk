"""T3 extra tests (tester, 2026-12-13): the extra tests of the two editions before (tidy_drive_holes, tidy_drive_readers), run on
this edition's module for the branches it keeps.

One change: a planted reader written '/ABC' is written '/zz/base/ABC', because the last name alone is no reader any more
(ASK.md, Meaning 1). Four tests ask for what came later and are tested anew: the READERS file's columns (in
test_extra_workers.py), and below a folder inside every asked path and the two whose last line now names the REFUSED
receipt (tidy_refused_receipt, live before this edition). Nothing here touches a real drive.
"""
import os
import re
import sys
from types import SimpleNamespace

import pytest
from helpers_tdp import find_tools, kinds, write

sys.path.append(os.path.join(find_tools(), "tidy_drive_holes", "tests"))
import test_extra_holes as E  # noqa: E402
import test_extra_holes_survivors as V  # noqa: E402

CHANGED = {"test_extra_readers_text_and_file", "test_extra_search_never_enters_a_folder_inside_every_path",
           "test_extra_hold_core_other_drive", "test_extra_ask_prints_the_line_last_and_counts"}
globals().update({n: f for m in (E, V) for n, f in vars(m).items() if n.startswith("test_") and n not in CHANGED})
mod, lab = E.mod, E.lab
OWN_WRITE = E.H.write
NOTHING_HELD = r"hold: nothing held; %d refused; the refusals are kept in (ops/tidy/receipts/REFUSED_\d{8}T\d{6}Z\.tsv)"


@pytest.fixture(autouse=True)
def full_paths(monkeypatch, request):
    """The planted reader in this edition's words, in text and in bytes; NameFinder itself keeps the older words."""
    def plant(path, text):
        old, new = ("'/ABC'", "'/zz/base/ABC'") if isinstance(text, str) else (b"'/ABC'", b"'/zz/base/ABC'")
        return OWN_WRITE(path, text.replace(old, new))
    if request.node.name != "test_extra_named_in_file_asks_late_only_between_pieces":
        monkeypatch.setattr(E.H, "write", plant)


def test_extra_a_folder_inside_every_asked_path_is_never_entered(tmp_path, capsys):
    a = str(tmp_path / "AAA")
    write(tmp_path / "AAA" / "a.py", f"P = '{a}'\n")
    b = write(tmp_path / "AAB" / "b.py", f"P = '{a}'\n")
    got, out = E.run(capsys, [a], [tmp_path])
    assert got == ({a: [b]}, {}, "") and "1 files read" in out
    got, out = E.run(capsys, [a, "/zz/base/ABC"], [tmp_path])
    assert got == ({a: [b]}, {}, "") and "2 files read" in out
    assert kinds([a], [tmp_path]) == {(a, b): ("READER", 1)}


def test_extra_hold_on_another_drive_is_refused_and_kept(mod, lab, monkeypatch, capsys):
    s, real = mod.settings(), os.stat
    ps = [os.path.join(lab.drv, n) for n in ("od1", "od2")]
    for p in ps:
        E.X.put(os.path.join(p, "x.bin"), 10)
    monkeypatch.setattr(os, "stat", lambda q, *a, **k: SimpleNamespace(st_dev=-5) if q == lab.drv else real(q, *a, **k))
    rc = mod.hold_core([E.X.row(p) for p in ps], s, False, "hold")
    monkeypatch.setattr(os, "stat", real)
    out = capsys.readouterr().out.splitlines()
    assert rc == 1 and out[:-1] == [f"REFUSED {p}: not on the same drive as {lab.drv} (a hold is a rename, never a copy)" for p in ps]
    m = re.fullmatch(NOTHING_HELD % 2, out[-1])
    assert m and os.path.isfile(os.path.join(lab.lab, m.group(1))) and lab.holds() == []


def test_extra_ask_and_hold_print_the_not_whole_line_last(mod, lab, capsys):
    p = E.X.R.folder(lab, "base", "ABC")
    shut = E.X.R.program(lab, "shut.py", "x")
    os.chmod(shut, 0)
    assert mod.cmd_ask("owner", "w", [p], mod.settings(), "notes") == 1
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("code search: 1 roots, 1 files read in ") and out[0].endswith(" s, 1 skipped")
    assert out[1].startswith("readers: 0 found for 0 of 1 paths, 1 UNKNOWN: every one in ops/tidy/checks/READERS_")
    assert re.search(r"; keep = notes: only notes go back; 1 paths have readers or UNKNOWN \(hold will refuse them\)$", out[2])
    assert out[3:] == [E.H.not_whole(shut)]
    assert mod.hold_core([E.X.row(p, keep=" Notes ")], mod.settings(), False, "hold") == 1
    out = capsys.readouterr().out.splitlines()
    assert out[2] == f"REFUSED {p}: readers UNKNOWN (cannot read {shut}: Permission denied (1 not searched))"
    assert re.fullmatch(NOTHING_HELD % 1, out[3]) and out[4:] == [E.H.not_whole(shut)]
