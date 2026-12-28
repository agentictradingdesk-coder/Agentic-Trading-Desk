"""T3 extra tests (tester, 2026-12-13): one case for each of the six planted faults that no test caught in the T3 run that
started at 12:53:52Z. Nothing here touches a real drive.
"""
import os
import sys

import pytest
from helpers_tdp import T, find_tools, need, write

sys.path.append(os.path.join(find_tools(), "tidy_drive_holes", "tests"))
import test_extra_holes as E  # noqa: E402

mod, lab = E.mod, E.lab
LOOK = "/zz/drive/lab/look"


@pytest.mark.parametrize(("dry", "word"), [(False, "HELD"), (True, "WOULD HOLD")])
def test_extra_hold_line_gb_is_bytes_over_a_billion(mod, lab, monkeypatch, capsys, dry, word):
    p = os.path.join(lab.drv, "five_mb")
    E.X.put(os.path.join(p, "x.bin"), 10)
    asked = E.X.row(p)
    monkeypatch.setattr(mod, "size_newest", lambda _path: (5_000_000, 1, "-"))      # 0.005 GB: the edge between 0.00 and 0.01
    assert mod.hold_core([asked], mod.settings(), dry, "hold") == 0
    assert f"{word} {p} (0.01 GB, owner {asked['owner']})" in capsys.readouterr().out.splitlines()
    assert os.path.isdir(p) is dry


@pytest.mark.parametrize("argv", [[], ["-h"], ["--help"]])
def test_extra_help_reads_no_settings(monkeypatch, capsys, argv):
    need()

    def no_settings():
        raise AssertionError("team.toml was read")

    monkeypatch.setattr(T, "settings", no_settings)
    assert T.main(argv) == 2
    assert capsys.readouterr().out == f"{T.__doc__}\n"


def test_extra_purge_makes_no_folder_of_another_hold_writable(mod, lab):
    """The row's files stand in another hold of the same drive: its read-only folder stays as it is."""
    other = os.path.join(lab.drv, "_HOLD_TIDY_20200101T000000Z")
    assert not other.endswith(E.X.AGES_AGO)
    g = os.path.join(lab.drv, "g")
    shut = other + g + "/ro"
    E.X.put(shut + "/big.bin", 200)
    os.chmod(shut, 0o555)
    out = []
    try:
        mod.purge_row({"path": g, "hold_path": other + g}, E.X.AGES_AGO, mod.settings(), 100, False, out, mod.Tally())
        assert out == [[shut + "/big.bin", g + "/ro/big.bin", 200, "FAILED (Permission denied; the file stays in the hold)"]]
        assert os.stat(shut).st_mode & 0o777 == 0o555
    finally:
        os.chmod(shut, 0o755)


def test_extra_a_command_in_back_quotes_is_no_shell_word():
    need()
    assert T.right_side("`pwd`/x", False, False) == ([T.MISSING], -1)


def test_extra_a_quoted_path_after_a_command_or_a_bracket(tmp_path):
    need()
    # $(pwd)"/lab/: what the command gives stands before the string
    assert T.written_paths('ls $(pwd)"/lab/', '"', []) == (["/lab/", T.MISSING + "/lab/"], False)
    # a bracket alone before the string, as the text's first sign
    assert T.written_paths('("/p/', '"', []) == (["/p/", "/p/"], False)
    fp = write(tmp_path / "a.py", f'("{LOOK}/x")\n')
    rows, _sha, error, stopped = T.search_file(T.PathFinder([LOOK], []), str(tmp_path), fp, T.CODE_MAX_BYTES, lambda: False)
    assert (error, stopped) == ("", False)
    assert [tuple(r) for r in rows] == [(LOOK, "READER", 1, f'("{LOOK}/x")')]


def test_extra_written_words_miss_none_between_two():
    need()
    buf = b"a/b c/d e/f g/h"
    assert list(T.written_words(T.Window(buf, 0, len(buf), 0, b"", True))) == [b"a/b", b"c/d", b"e/f", b"g/h"]
