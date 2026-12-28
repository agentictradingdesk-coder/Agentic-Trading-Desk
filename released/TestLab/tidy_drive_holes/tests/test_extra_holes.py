"""T3 extra tests of tidy_drive_holes (tester, 2026-12-11): the lines no locked test ran (68 %).

The branches kept from tidy_drive_readers are run by that edition's own extra tests (tests/test_extra_t3*.py there), on this
edition's module as the tests import it, with one quiet code file in the planted code root (ruling 1). Below them: the new
search, line by line. Nothing here touches a real drive.
"""
import os
import re
import sys
from types import SimpleNamespace
from unittest import mock

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_tidy_drive_holes as H  # noqa: E402

sys.path.append(os.path.join(H.find_readers(), "tests"))
import test_extra_t3 as X  # noqa: E402
import test_extra_t3_last7 as L  # noqa: E402
import test_extra_t3_survivors as S  # noqa: E402

T, P = X.T, "/zz/base/ABC"
globals().update({n: f for m in (X, S, L) for n, f in vars(m).items() if n.startswith("test_")})
mod = X.mod


@pytest.fixture
def lab():
    with X.R.planted() as planted_lab:
        X.R.program(planted_lab, "quiet_code.py", "x = 1\n")
        yield planted_lab


def sorted_walk(top, real=os.walk, **kw):
    """os.walk, each folder's folders and files in name order."""
    for d, dirs, fs in real(top, **kw):
        dirs.sort()
        yield d, dirs, sorted(fs)


def run(capsys, paths, roots, times=(), **more):
    """code_search's answers and its printed line, the clock giving times and then 0 for ever."""
    left = list(times)
    clock = SimpleNamespace(monotonic=lambda: left.pop(0) if left else 0.0)
    with mock.patch.object(T, "time", clock), mock.patch.object(os, "walk", sorted_walk):
        got = T.code_search(list(paths), dict({"code_roots": [str(r) for r in roots]}, **more))
    return got, capsys.readouterr().out


# ---------------- a place cut by the edge of a piece ----------------

def test_extra_in_variable():
    f = T.NameFinder.in_variable
    for n in (0, 1, 255, 256, 257, 511, 512, 513, 2000):
        assert f("x $" + "V" * n, 3 + n) is True, n
        assert f("$" + "V" * n, 1 + n) is True, n
        assert f("x " + "V" * n, 2 + n) is False, n
        assert f("V" * n, n) is False, n
        assert f("$-" + "V" * n, 2 + n) is False, n
        assert f("$B " + "V" * n, 3 + n) is False, n
    assert f("$VV/x$", 4) is False and f("$VV/x", 2) is True
    assert f("$V" + " " * 600, 602) is False


def test_extra_window_sizes():
    f = T.NameFinder(["/zz/base/ABC", "/zz/longer/AB"])
    assert (f.behind, f.before) == (4, 9)
    assert (T.NameFinder([]).behind, T.NameFinder([]).before) == (1, 2)


def test_extra_named_in_file_asks_late_only_between_pieces(tmp_path):
    fp = H.write(tmp_path / "a.py", "x" * 30 + "\n'/ABC'\n")
    f = T.NameFinder([P])
    for size, calls, whole in ((1000, 0, True), (20, 1, True), (20, 0, False)):
        asked, out = [], set()
        with mock.patch.object(T, "CODE_MAX_BYTES", size), open(fp) as fh:
            assert f.named_in_file(fh, out, lambda: asked.append(1) or not whole) is whole   # noqa: B023
        assert len(asked) == (calls if whole else 1)
        assert out == ({P} if whole else set())


# ---------------- why a path is unknown ----------------

def test_extra_why_unknown_first_reason_that_fits():
    why = T.why_unknown
    shut = {"/a.py": "no", "/b.py": "bad"}
    assert why(True, True, ["e1", "e2"], "late", shut) == "e1"
    assert why(True, False, [], "late", shut) == ""
    assert why(False, False, [], "late", shut) == "late"
    assert why(False, False, [], "", shut) == "cannot read /a.py: no (2 not searched)"
    assert why(False, False, [], "", {}) == "no code searched for this path"
    assert why(False, True, [], "", {}) == ""


def test_extra_inside():
    assert T.inside("/a", ["/a"]) and T.inside("/a/b", ["/q", "/a/"]) and T.inside("/a/b/c", ["/a"])
    assert not T.inside("/ab", ["/a"]) and not T.inside("/a", ["/a/b"]) and not T.inside("/a", [])


# ---------------- the one walk ----------------

def test_extra_search_lines_and_default_limit(capsys, tmp_path):
    H.write(tmp_path / "a.py", "'/ABC'\n")
    got, out = run(capsys, [P], [tmp_path])
    assert got == ({P: [str(tmp_path / "a.py")]}, {}, "") and out == "code search: 1 roots, 1 files read in 0.0 s, 0 skipped\n"
    cut = "code search CUT SHORT after 0.0 s, 0 files read: every path with no reader so far is UNKNOWN"
    for limit in (0.5, 90):
        more = {} if limit == 90 else {"code_search_seconds": limit}
        got, out = run(capsys, [P], [tmp_path], (7, 7 + limit, 7), **more)      # exactly at the limit: it is passed
        assert got == ({}, {P: f"search passed {limit} s"}, cut)
        assert out == "code search: 1 roots, 0 files read in 0.0 s, 0 skipped\n"
        got, _ = run(capsys, [P], [tmp_path], (7, 7 + limit - 0.1, 9), **more)
        assert got == ({P: [str(tmp_path / "a.py")]}, {}, "")
    _, out = run(capsys, [P], [tmp_path], (7, 7, 9.5))
    assert out == "code search: 1 roots, 1 files read in 2.5 s, 0 skipped\n"


def test_extra_search_of_the_whole_disk_root(capsys):
    got, _ = run(capsys, [P], ["/"], (0, 1), code_search_seconds=1)             # passed before the first folder
    assert got[1] == {P: "search passed 1 s"}
    assert run(capsys, [P], []) == (({}, {P: "code_roots not set"}, ""), "")
    with mock.patch.object(T, "CODE_MAX_BYTES", 5):
        assert T.code_search([P], {}) == ({}, {P: "code_roots not set"}, "")


def test_extra_search_stops_for_good_inside_a_file(capsys, tmp_path):
    """The clock passes the limit once, between two pieces of a file: nothing after it is read, in any folder or root."""
    one, two = tmp_path / "one", tmp_path / "two"
    H.write(one / "a.py", "x" * 60)
    for p in (one / "b.py", one / "sub" / "c.py", two / "d.py"):
        H.write(p, "'/ABC'\n")
    with mock.patch.object(T, "CODE_MAX_BYTES", 50):
        got, out = run(capsys, [P], [one, two], (0, 0, 100))
    assert got == ({}, {P: "search passed 90 s"},
                   "code search CUT SHORT after 0.0 s, 0 files read: every path with no reader so far is UNKNOWN")
    assert out == "code search: 2 roots, 0 files read in 0.0 s, 0 skipped\n"


def test_extra_search_stops_at_the_folder_that_is_late(capsys, tmp_path):
    H.write(tmp_path / "one" / "a.py", "x\n")
    H.write(tmp_path / "one" / "sub" / "b.py", "'/ABC'\n")
    H.write(tmp_path / "two" / "c.py", "'/ABC'\n")
    got, out = run(capsys, [P], [tmp_path / "one", tmp_path / "two"], (0, 0, 100))
    assert got[0] == {} and got[2].startswith("code search CUT SHORT after 0.0 s, 1 files read: ") and "1 files read" in out


def test_extra_search_reads_on_after_what_it_passes_over(capsys, tmp_path):
    """A link, a file with another ending and an unreadable file come first in the folder; the reader after them is found."""
    away = H.write(tmp_path / "away" / "away.py", "'/ABC'\n")
    root = tmp_path / "root"
    H.write(root / "b.bin", "'/ABC'\n")
    os.symlink(away, root / "a.py")
    os.chmod(H.write(root / "c.py", "x"), 0)
    H.write(root / "z.PY", "'/ABC'\n")
    got, out = run(capsys, [P, "/zz/REST"], [root])
    assert got[0] == {P: [str(root / "z.PY")]} and out == "code search: 1 roots, 1 files read in 0.0 s, 1 skipped\n"
    assert got[1] == {"/zz/REST": f"cannot read {root}/c.py: Permission denied (1 not searched)"}
    assert got[2] == H.not_whole(str(root / "c.py"))


@pytest.mark.parametrize("bad", ["missing", "shut"])
def test_extra_search_a_bad_root_ends_it(capsys, tmp_path, bad):
    good = tmp_path / "good"
    H.write(good / "a.py", "'/ABC'\n")
    root = tmp_path / bad
    if bad == "shut":
        os.makedirs(root)
        os.chmod(root, 0)
    try:
        got, out = run(capsys, [P], [root, good])
    finally:
        if bad == "shut":
            os.chmod(root, 0o755)
    why = "no such folder" if bad == "missing" else "Permission denied"
    assert got == ({}, {P: f"cannot read {root}: {why}"}, "")
    assert out == "code search: 2 roots, 0 files read in 0.0 s, 0 skipped\n"


def test_extra_search_a_bad_folder_ends_it_after_its_root(capsys, tmp_path):
    one, two = tmp_path / "one", tmp_path / "two"
    for p in (one / "a.py", two / "b.py"):
        H.write(p, "'/ABC'\n")
    os.makedirs(one / "shut")
    os.chmod(one / "shut", 0)
    try:
        got, out = run(capsys, [P], [one, two])
    finally:
        os.chmod(one / "shut", 0o755)
    assert got == ({}, {P: f"cannot read {one}/shut: Permission denied"}, "")
    assert out == "code search: 2 roots, 1 files read in 0.0 s, 0 skipped\n"


def test_extra_search_the_same_unread_file_counts_once(capsys, tmp_path):
    shut = H.write(tmp_path / "a.py", "x")
    os.chmod(shut, 0)
    got, out = run(capsys, [P], [str(tmp_path) + "/", tmp_path])
    assert got[1] == {P: f"cannot read {shut}: Permission denied (1 not searched)"} and got[2] == H.not_whole(shut)
    assert out == "code search: 2 roots, 0 files read in 0.0 s, 1 skipped\n"


def test_extra_search_an_error_with_no_system_words(capsys, tmp_path):
    fp = H.write(tmp_path / "a.py", "x")

    def odd(*_a, **_k):
        raise OSError("odd words")
    with mock.patch.object(T, "open", odd, create=True):
        got, _ = run(capsys, [P], [tmp_path])
    assert got[1] == {P: f"cannot read {fp}: odd words (1 not searched)"}


def test_extra_search_default_and_own_endings_and_skips(capsys, tmp_path):
    for n in ("a.py", "b.ipynb", "c.CFG", "sub/d.sh", "OPENLOG_V9/e.py", ".venv3/f.py"):
        H.write(tmp_path / n, "'/ABC'\n")
    got, _ = run(capsys, [P], [tmp_path])
    assert got[0] == {P: [str(tmp_path / n) for n in ("a.py", "b.ipynb", "sub/d.sh")]}
    got, _ = run(capsys, [P], [tmp_path], code_ext=[".Cfg"], code_skip=["sub"])
    assert got[0] == {P: [str(tmp_path / "c.CFG")]}
    got, _ = run(capsys, [P], [tmp_path], code_ext=[".py"], code_skip=[])
    assert got[0] == {P: sorted(str(tmp_path / n) for n in ("a.py", "OPENLOG_V9/e.py", ".venv3/f.py"))}


def test_extra_search_never_enters_a_folder_inside_every_path(capsys, tmp_path):
    H.write(tmp_path / "AAA" / "a.py", "'AAA'\n")
    b = H.write(tmp_path / "AAB" / "b.py", "'AAA'\n")
    a = str(tmp_path / "AAA")
    got, out = run(capsys, [a], [tmp_path])
    assert got == ({a: [b]}, {}, "") and "1 files read" in out
    got, out = run(capsys, [a, P], [tmp_path])
    assert got == ({a: [b]}, {}, "") and "2 files read" in out
    assert T.code_readers([a, P], {"code_roots": [str(tmp_path)]}) == ({a: [b]}, {})


def test_extra_search_a_file_that_is_not_utf8_is_read(capsys, tmp_path):
    fp = H.write(tmp_path / "a.py", b"\xff\xfe\x80 '/ABC' \xc3")
    got, _ = run(capsys, [P], [tmp_path])
    assert got == ({P: [fp]}, {}, "")


# ---------------- what is written and printed ----------------

def test_extra_readers_text_and_file(mod, capsys, monkeypatch):  # noqa: F811
    r = [f"/r/{i}" for i in range(7)]
    assert T.readers_text("/p", {"/p": r[:5]}, {}) == "; ".join(r[:5])
    assert T.readers_text("/p", {"/p": r}, {}) == "; ".join(r[:5]) + "; +2 more"
    assert T.readers_text("/p", {"/p": r[:6]}, {}) == "; ".join(r[:5]) + "; +1 more"
    assert T.readers_text("/p", {}, {"/p": "w"}) == "UNKNOWN: w" and T.readers_text("/p", {}, {}) == "-"
    got, slept = iter(["S1", "S1", "S2"]), []
    monkeypatch.setattr(T, "stamp", lambda t=None: next(got))
    monkeypatch.setattr(T, "time", SimpleNamespace(sleep=slept.append))
    T.write_readers(["/q", "/p", "/u", "/p"], {"/p": ["/r/1", "/r/2"]}, {"/u": "w"})
    out = capsys.readouterr().out
    assert out == "readers: 2 found for 1 of 3 paths, 1 UNKNOWN: every one in ops/tidy/checks/READERS_S1.tsv\n"
    with open(os.path.join(T.OPS, "checks", "READERS_S1.tsv")) as fh:
        assert fh.read() == "path\treader\n/p\t/r/1\n/p\t/r/2\n/q\t-\n/u\tUNKNOWN: w\n"
    T.write_readers(["/q"], {}, {})
    assert slept == [0.2] and os.path.isfile(os.path.join(T.OPS, "checks", "READERS_S2.tsv"))


def test_extra_ask_prints_the_line_last_and_counts(mod, lab, capsys):  # noqa: F811
    p = X.R.folder(lab, "base", "ABC")
    shut = X.R.program(lab, "shut.py", "x")
    os.chmod(shut, 0)
    assert mod.cmd_ask("owner", "w", [p], mod.settings(), "notes") == 1
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("code search: 1 roots, 1 files read in ") and out[0].endswith(" s, 1 skipped")
    assert out[1].startswith("readers: 0 found for 0 of 1 paths, 1 UNKNOWN: every one in ops/tidy/checks/READERS_")
    assert re.search(r"; keep = notes: only notes go back; 1 paths have readers or UNKNOWN \(hold will refuse them\)$", out[2])
    assert out[3:] == [H.not_whole(shut)]
    assert mod.hold_core([X.row(p, keep=" Notes ")], mod.settings(), False, "hold") == 1
    out = capsys.readouterr().out.splitlines()
    assert out[2:] == [f"REFUSED {p}: readers UNKNOWN (cannot read {shut}: Permission denied (1 not searched))",
                       "hold: nothing held; 1 refused", H.not_whole(shut)]
