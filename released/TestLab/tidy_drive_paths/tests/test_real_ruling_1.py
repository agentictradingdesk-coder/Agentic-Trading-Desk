"""Lab owner ruling 1 (testlab/rulings/tidy_drive_paths_1.md): links, another working folder, a backslash (tester, 2026-12-13).

The real test here uses holds_path of test_real_group_a.py, the strict check of "holds that folder's path when its line is
opened" (ASK.md, Accepted when 2; ruling 2), on the crew's own programs.
"""
import os
from unittest import mock

import pytest
from helpers_tdp import R, T, kinds, need, newest, refusal, search, table, write, yes
from test_real_group_a import DRIVE, REAL_ROOT, check_row, folders, holds_path

REAL_SAMPLE = "${HOME_DIR}/dev/AI_Trading_Team/ops/tidy/checks/READERS_20261213T064447Z.tsv"     # the contract's real sample
LAB = "/zz/drive/lab"
LIMIT = 2_000_000                                                      # decisions.toml: one window


# ---------------- point 1: links ----------------

def linked(tmp_path):
    """code/way leads to drive/lab, code/off to drive/els; both hold a folder look, and so does drive itself."""
    for d in ("drive/lab/look", "drive/els/look", "drive/look", "code"):
        os.makedirs(tmp_path / d)
    os.symlink(tmp_path / "drive" / "lab", tmp_path / "code" / "way")
    os.symlink(tmp_path / "drive" / "els", tmp_path / "code" / "off")
    return str(tmp_path / "code"), str(tmp_path / "drive" / "lab" / "look")


def test_known_a_path_through_a_link_to_the_folder_is_a_reader(tmp_path):
    code, look = linked(tmp_path)
    texts = {"full.sh": (f"ls {code}/way/look/x\n", ("READER", 1)), "self.py": (f"P = '{code}/way/look'\n", ("READER", 1)),
             "var.sh": (f"B={code}/way\nls $B/look/x\n", ("READER", 2)), "join.py": (f"B = '{code}/way'\nP = B + '/look'\n", ("READER", 2)),
             "relative.py": ("open('way/look/x')\n", ("READER", 1)),
             "parent.py": (f"D = '{code}/way'\nwords = ['look', 'see']\n", ("UNSURE", 2)),      # step 3d, the parent through the link
             "other.sh": (f"ls {code}/off/look/x\n", None), "othervar.sh": (f"B={code}/off\nls $B/look/x\n", None),
             "gone.sh": (f"ls {code}/no_such/look/x\n", None)}
    want = {(look, write(os.path.join(code, n), t)): k for n, (t, k) in texts.items()}
    assert kinds([look], [code]) == {f: k for f, k in want.items() if k}


def test_known_two_dots_after_a_link_are_resolved_as_written(tmp_path):
    """code/way/../look is drive/look, where the link leads; folded away first it would be code/look."""
    code, look = linked(tmp_path)
    upper = str(tmp_path / "drive" / "look")
    fp = write(os.path.join(code, "x.sh"), f"ls {code}/way/../look/x\n")
    assert kinds([look, upper], [code]) == {(upper, fp): ("READER", 1)}


# ---------------- point 2: a relative path run from another working folder ----------------

@pytest.mark.parametrize("text,kind", [
    (f"cd {LAB}\nls look/x\n", ("UNSURE", 2)), (f"cd {LAB}\nls ./look/x\n", ("UNSURE", 2)), ("cd /zz/drive\nls lab/look/x\n", ("UNSURE", 2)),
    ("ls look/x\n", None), ("ls lab/look/x\n", None), (f"cd {LAB}\nls other/look/x\n", None), ("cd /mnt/else\nls look/x\n", None)])
def test_known_relative_path_from_another_working_folder(tmp_path, text, kind):
    fp = write(tmp_path / "x.sh", text)
    look = LAB + "/look"
    assert kinds([look], [tmp_path]) == ({(look, fp): kind} if kind else {})


# ---------------- point 3: a backslash, read as the shell reads it ----------------

SLASHED = {f"ls {LAB}/My\\ Folder/x": LAB + "/My Folder", "ls /zz/My\\ Drive/look": "/zz/My Drive/look",
           f"ls {LAB}/a\\(1\\)/x": LAB + "/a(1)"}


def test_known_backslash_names_and_the_text_as_written():
    with R.planted() as lab:
        path = R.folder(lab, "My Drive", "My Folder")
        fp = R.program(lab, "x.sh", "ls " + path.replace(" ", "\\ ") + "/x\n")
        R.program(lab, "longer.sh", "ls " + path.replace(" ", "\\ ") + "2/x\n")
        assert R.ask(lab, path).returncode == 1
        assert [(r["reader"], r["kind"], r["line"], r["text"]) for r in table(lab)] == [
            (fp, "READER", "1", "ls " + path.replace(" ", "\\ ") + "/x")]


@pytest.mark.parametrize("text", list(SLASHED))
def test_known_backslash_over_the_real_window_edge(tmp_path, text):
    path, want = SLASHED[text], {}
    for back in (0, 1, len(text) - 8, len(text) - 4, len(text)):
        fill = ("# filler 0123456789\n" * 110_000)[:LIMIT - back - 1] + "\n"
        want[path, write(tmp_path / f"e{back}.sh", fill + text + "\n# end\n")] = ("READER", fill.count("\n") + 1)
    assert kinds([path], [tmp_path]) == want


def test_property_small_windows_change_none_of_the_three_forms(tmp_path):
    need()
    code, look = linked(tmp_path)
    write(os.path.join(code, "link.sh"), f"B={code}/way\n\nls $B/look/x\n")
    write(os.path.join(code, "cd.sh"), f"cd {os.path.dirname(look)}\n\nls look/x\n")
    write(os.path.join(code, "slash.sh"), "\n".join(SLASHED) + "\n")
    paths = [look, *SLASHED.values()]
    whole = kinds(paths, [code])
    assert sorted(k for k, _ in whole.values()) == ["READER"] * 4 + ["UNSURE"]
    for size in range(40, 140):
        with mock.patch.object(T, "CODE_MAX_BYTES", size):
            assert kinds(paths, [code]) == whole, size


# ---------------- hold ----------------

def test_planted_hold_refuses_the_link_reader_and_the_unsettled_cd_form():
    with R.planted() as lab:
        look = R.folder(lab, "lab", "look")
        os.symlink(os.path.dirname(look), os.path.join(lab.code, "way"))
        cd = R.program(lab, "cd.sh", f"cd {os.path.dirname(look)}\nls look/x\n")
        link = R.program(lab, "link.sh", f"ls {lab.code}/way/look/x\n")
        h = lab.run("hold", yes(lab, [(look, "")]))
        assert h.returncode == 1 and lab.holds() == [] and refusal(h, look) == f"code names it ({link})"
        h = lab.run("hold", yes(lab, [(look, newest(lab))]))
        assert h.returncode == 1 and lab.holds() == [] and refusal(h, look) == f"code names it ({link})"
        os.remove(link)
        h = lab.run("hold", yes(lab, [(look, "")]))
        assert h.returncode == 1 and lab.holds() == [] and refusal(h, look) == "UNSURE: " + cd
        assert lab.run("hold", yes(lab, [(look, newest(lab))])).returncode == 0 and len(lab.holds()) == 1


# ---------------- real: each READER's line leads to the folder ----------------

def test_real_every_reader_line_leads_to_its_folder():
    need()
    paths = folders()
    assert len(paths) == 10 and os.path.isfile(REAL_SAMPLE)
    found, unknown, _ = search(paths, [REAL_ROOT], reach=[DRIVE], code_search_seconds=300)
    assert unknown == {}
    for p, readers in found.items():
        for r in readers:
            check_row(p, r)
            assert r.kind == "UNSURE" or holds_path(p, r), (p, r, r.text)
