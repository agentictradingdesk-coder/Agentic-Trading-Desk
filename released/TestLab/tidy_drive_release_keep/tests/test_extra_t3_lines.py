"""T3 extra tests of tidy_drive_release_keep (tester2, 2026-12-15): the 28 lines the keeper's run of 15 Dec ~15:00Z
named as run by no test (src/tidy_drive.py 276, 299-306, 311-319, 335, 344-349, 374, 441, 445, 447).

All are in the code search of card R16 (the live base): the windowed read of a long code file, the $WORD look-back, the
crew keep list, a code file that could not be read, a file inside a checked path, and a search cut short inside one
file. Each test runs the module's functions in this process on temp folders or in-memory text; nothing touches a drive.
"""
import io
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_tidy_drive_release_keep as K  # noqa: E402

T = K.T


def filler(n, seed):
    """n signs of code-like text that names no path."""
    words = ["x = 1", "y_2 = 'a b'", "# note", "z=[3, 4]", "print(q)"]
    out = []
    i = seed
    while sum(len(w) + 1 for w in out) < n:
        out.append(words[i % len(words)])
        i += 7
    return "\n".join(out)[:n]


def windowed(text, paths, size, monkeypatch, late=lambda: False):
    monkeypatch.setattr(T, "CODE_MAX_BYTES", size)
    got = set()
    whole = T.NameFinder(paths).named_in_file(io.StringIO(text), got, late)
    return whole, got


def test_extra_windowed_read_finds_the_same_paths_as_the_whole_text(monkeypatch):
    """Lines 276, 299-306: a file read in windows names exactly what its whole text names, wherever a window cuts."""
    paths = ["/Volumes/D/data/foo.csv", "/Volumes/D/data/bar_long_name"]
    text = (filler(57, 1) + ' open("/Volumes/D/data/foo.csv")\n' + filler(83, 2)
            + " p = f'$HOMEDIRVARIABLE/bar_long_name'\n" + filler(61, 3) + ' "/Volumes/D/data/foo.csv.bak"\n'
            + filler(40, 4))
    want = T.NameFinder(paths).named_in(text)
    assert want == set(paths), want          # both named once each; foo.csv.bak is another file
    for size in range(40, 140):
        whole, got = windowed(text, paths, size, monkeypatch)
        assert whole is True
        assert got == want, (size, got)


def test_extra_windowed_read_stops_when_late(monkeypatch):
    """Lines 301-302: late() True between two windows stops the read and says not all was searched."""
    paths = ["/Volumes/D/data/foo.csv"]
    text = filler(300, 5) + ' "/Volumes/D/data/foo.csv"\n'
    whole, got = windowed(text, paths, 50, monkeypatch, late=lambda: True)
    assert whole is False
    assert got == set()                      # the name lies past the first window


def test_extra_in_variable_cases():
    """Lines 311-319: the text before cut is $WORD (or its tail from $), or not."""
    assert T.NameFinder.in_variable("a $ABC_d", 8) is True
    assert T.NameFinder.in_variable("a $AB-C", 7) is False          # a sign that is not a WORD sign after $
    assert T.NameFinder.in_variable("abc", 3) is False              # no $ back to the start
    assert T.NameFinder.in_variable("a b", 3) is False              # not a WORD before cut
    long_word = "$" + "W" * 700
    assert T.NameFinder.in_variable("x " + long_word, 2 + len(long_word)) is True    # looks back past 256 and 512
    assert T.NameFinder.in_variable("W" * 700, 700) is False        # a WORD from the start with no $


def test_extra_keep_row_and_use_reason_from_a_crew_keep_list(tmp_path):
    """Lines 335, 344-349: a crew KEEP_*.tsv row that holds the path (or lies inside it) is the reason it is in use."""
    lst = "/Users/x/lab/ops/tidy/KEEP_BAKER.tsv"
    text = "# path\tnote\n/Volumes/D/keepme/\tkept by baker\nrelative/row\tno\n"
    assert T.keep_row("/Volumes/D/keepme/sub/file.bin", lst, text) == "/Volumes/D/keepme"
    assert T.keep_row("/Volumes/D", lst, text) == "/Volumes/D/keepme"
    assert T.keep_row("/Volumes/D/other", lst, text) == ""
    assert T.keep_row("/Volumes/D/keepme", "/Users/x/lab/ops/KEEP_BAKER.tsv", text) == ""   # not under /tidy/
    reason = T.use_reason("/Volumes/D/keepme/sub", {}, opened=[], texts=[(lst, text)])
    assert reason == f"a keep list keeps /Volumes/D/keepme ({lst})"


def test_extra_why_unknown_unread_file():
    """Line 374: no reader, no time limit passed, a code file not read: that file and the count of unread files."""
    got = T.why_unknown(False, True, [], "", {"/c/a.py": "Permission denied", "/c/b.py": "x"})
    assert got == "cannot read /c/a.py: Permission denied (2 not searched)"


def test_extra_code_search_file_inside_a_path_is_not_its_reader(tmp_path, capsys):
    """Line 441: a code file inside a checked path is read but counts as searched outside only for the other paths."""
    root = tmp_path / "code"
    (root / "sub").mkdir(parents=True)
    (root / "sub" / "a.py").write_text("X = 1\n")
    p1, p2 = str(root / "sub"), str(root / "other")
    found, unknown, last = T.code_search([p1, p2], {"code_roots": [str(root)]})
    assert found == {}
    assert unknown == {p1: "no code searched for this path"}
    assert last == ""
    assert "1 files read" in capsys.readouterr().out


def test_extra_code_search_cut_short_inside_a_file(tmp_path, monkeypatch, capsys):
    """Lines 445, 447: the time limit passes between two windows of one file: the walk stops, nothing counts as read,
    and every path with no reader so far is UNKNOWN with the limit's words."""
    root = tmp_path / "code"
    root.mkdir()
    (root / "big.py").write_text(filler(400, 6) + ' "/Volumes/D/data/foo.csv"\n')
    (root / "zz.py").write_text("Y = 2\n")
    clock = iter([0.0, 0.0, 100.0, 100.0, 100.0, 100.0])
    monkeypatch.setattr(T, "time", types.SimpleNamespace(monotonic=lambda: next(clock)))
    monkeypatch.setattr(T, "CODE_MAX_BYTES", 50)
    monkeypatch.setattr(os, "walk", lambda *a, **k: iter([(str(root), [], ["big.py", "zz.py"])]))
    path = "/Volumes/D/data/foo.csv"
    found, unknown, last = T.code_search([path], {"code_roots": [str(root)], "code_search_seconds": 5})
    assert found == {}
    assert unknown == {path: "search passed 5 s"}
    assert last.startswith("code search CUT SHORT after 100.0 s, 0 files read"), last
    assert "0 files read" in capsys.readouterr().out
