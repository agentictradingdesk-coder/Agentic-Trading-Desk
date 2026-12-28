"""Fixed cases for the planted faults that the other tests let through (T3)."""
import os
import types

import pytest
import tidy_drive as td
from helpers_tdr import Lab, put, read_rows


@pytest.fixture
def lab(tmp_path):
    return Lab(tmp_path / "x")


def test_extra_ask_looks_at_the_open_files_once(lab, monkeypatch):
    """One look at the open files serves the whole ask, with the settings' age of a snapshot."""
    put(lab.drive / "a" / "f", 10)
    put(lab.drive / "b", 10)
    asked = []

    def open_paths(*args):
        asked.append(args)
        return [f"{lab.drive}/a/f"]

    monkeypatch.setattr(td, "open_paths", open_paths)
    assert lab.run("ask", "seat", "--why", "x", f"{lab.drive}/a", f"{lab.drive}/b")[0] == 0
    assert asked == [(lab.settings,)]
    (out,) = (lab.ops / "asks").iterdir()
    assert [r[6] for r in read_rows(out)[1]] == [f"a running program has a file open in it ({lab.drive}/a/f)", "-"]


def test_extra_ask_takes_its_paths_from_a_file(lab):
    put(lab.drive / "a", 10)
    put(lab.drive / "b", 10)
    lst = lab.root / "list"
    lst.write_text(f"{lab.drive}/a\n{lab.drive}/b\n")
    code, out = lab.run("ask", "seat", "--why", "x", "--paths-from", str(lst))
    assert code == 0 and out.startswith("ask: 2 paths, ")
    (made,) = (lab.ops / "asks").iterdir()
    assert [r[0] for r in read_rows(made)[1]] == [f"{lab.drive}/a", f"{lab.drive}/b"]


def test_extra_report_without_lines_in_the_settings(lab):
    """A drive without a line of its own, and no lines_gb in team.toml at all."""
    lab.settings.update(trees={"D": "/none"}, tree_roots={"D": str(lab.drive)})
    assert "lines_gb" not in lab.settings
    code, out = lab.run("report")
    (head,) = [x for x in out.splitlines() if x.startswith("## ")]
    assert code == 0 and head.startswith(f"## D ({lab.drive}): ") and "line" not in head.split("): ")[1]


def test_extra_read_tsv_keeps_every_kind_of_line_break(tmp_path):
    p = tmp_path / "t.tsv"
    p.write_bytes(b'path\towner\n"/a\rb"\tme\n"/c\r\nd"\tme\n"/e\nf"\tme\n')
    assert [r["path"] for r in td.read_tsv(p, ["path", "owner"])] == ["/a\rb", "/c\r\nd", "/e\nf"]


def test_extra_names_need_the_parent_of_the_path():
    """The last two names tell a path, however deep it lies; the last name below another folder does not."""
    deep, flat = "/top/one/two/par/alpha", "/top/b"
    finder = td.NameFinder([deep, flat])
    assert finder.named_in("par/alpha ") == {deep}
    assert finder.named_in("two/alpha ") == set()
    assert finder.named_in("see top/b ") == {flat}
    assert finder.named_in("see /other/b ") == set()


def test_extra_purge_view_counts_a_folder_link(tmp_path, monkeypatch):
    """A link to a folder goes back as a small file. This disk gives a link no blocks, so its size is planted."""
    (tmp_path / "v").mkdir()
    (tmp_path / "w").mkdir()
    link = tmp_path / "v" / "link"
    link.symlink_to(tmp_path / "w")
    real = os.lstat

    def lstat(p, *args, **kwargs):
        st = real(p, *args, **kwargs)
        if str(p) != str(link):
            return st
        return types.SimpleNamespace(st_mode=st.st_mode, st_dev=st.st_dev, st_ino=st.st_ino, st_nlink=1, st_size=st.st_size, st_blocks=8)

    view = td.PurgeView({})
    with monkeypatch.context() as mp:
        mp.setattr(td.os, "lstat", lstat)
        view.add(0, str(tmp_path / "v"))
    assert (view.back, view.inodes) == (4096, {})
