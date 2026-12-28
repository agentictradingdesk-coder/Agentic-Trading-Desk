"""T3 extra tests of tidy_drive_readers_v1_1 (tester7, 2026-12-12): the planted faults the first outside run left alive.

Each test calls one function of src/tidy_drive.py in this process, its folders (OPS, LAB, APPROVED) pointed at a temp
folder, and checks what the released tool says and does (SCOPE.md: with reader_skip_records unset every rule, file, line
and exit code stays as released). Nothing here touches a real drive.
"""
import os

import tidy_drive as T

YES = {"owner": "owner", "said_utc": "2026-12-10T17:00Z", "said_by": "owner", "yes_file": "YES_x.tsv", "keep": ""}


def plant(path, size=4096):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(b"x" * size)
    return path


def point(monkeypatch, tmp):
    monkeypatch.setattr(T, "OPS", os.path.join(tmp, "ops", "tidy"))
    monkeypatch.setattr(T, "LAB", tmp)
    monkeypatch.setattr(T, "APPROVED", os.path.join(tmp, "approved", "tidy"))


def test_x_reach_root_ending_in_x(tmp_path):
    """A reach root whose name ends in X still holds its paths: only the trailing slash is cut."""
    root = os.path.join(os.path.realpath(tmp_path), "BOX")
    assert T.reach_reason(root + "/a", {"reach": [root + "/"]}, must_exist=False) is None
    assert T.reach_reason(root + "/a", {"reach": [root]}, must_exist=False) is None


def test_x_yes_rows_only_yes_tsv(tmp_path, monkeypatch):
    """Only approved/tidy/YES_*.tsv files are yeses: a YES_ file of another kind or another .tsv is never read."""
    tmp = os.path.realpath(tmp_path)
    point(monkeypatch, tmp)
    head = "path\towner\tsaid_utc\tsaid_by\tsource\n"
    for name, path in (("YES_a.tsv", "/d/a"), ("YES_b.txt", "/d/b"), ("other.tsv", "/d/c")):
        p = os.path.join(T.APPROVED, name)
        os.makedirs(T.APPROVED, exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(head + f"{path}\towner\t2026-12-10T17:00Z\towner\tthread\n")
    got = T.yes_rows()
    assert sorted(got) == ["/d/a"]
    assert got["/d/a"]["file"] == "YES_a.tsv"


def test_x_purge_view_gb_is_1e9_bytes():
    """The purge line's GB are 1e9 bytes: 5,000,000 bytes going back print as 0.01 GB."""
    v = T.PurgeView({})
    v.back = 5_000_000
    assert "0.01 GB go back as small files" in v.line(0)


def run_screen(monkeypatch, tmp, capsys, n_bad):
    point(monkeypatch, tmp)
    sc = T.Screen(T.SCREEN_LINES + 1 + max(0, n_bad - T.SCREEN_LINES))
    for i in range(n_bad):
        sc.add(f"REFUSED /d/{i}: no")
    for i in range(sc.total - n_bad):
        sc.add(f"OK      /d/ok{i}")
    capsys.readouterr()
    sc.close("X_LINES")
    return capsys.readouterr().out.splitlines()[-1]


def test_x_screen_exactly_screen_lines_refused(tmp_path, monkeypatch, capsys):
    """With exactly SCREEN_LINES refused lines, all are shown, so the last line says none are hidden."""
    last = run_screen(monkeypatch, os.path.realpath(tmp_path), capsys, T.SCREEN_LINES)
    assert f"{T.SCREEN_LINES} refused, failed or skipped:" in last
    assert "not shown" not in last


def test_x_screen_one_more_refused(tmp_path, monkeypatch, capsys):
    last = run_screen(monkeypatch, os.path.realpath(tmp_path), capsys, T.SCREEN_LINES + 1)
    assert ", 1 of them not shown:" in last


def test_x_purge_dry_last_line(tmp_path, monkeypatch, capsys):
    """purge --dry says so on its last line; a purge without --dry does not."""
    point(monkeypatch, os.path.realpath(tmp_path))
    assert T.cmd_purge({"reach": []}, dry=True) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "purge --dry: 0.0 GB would be freed"
    assert T.cmd_purge({"reach": []}, dry=False) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "purge: 0.0 GB freed"


def test_x_purge_hard_link_frees_nothing(tmp_path):
    """A deleted file with another name frees no bytes (card R14); a file with one name frees its blocks."""
    tmp = os.path.realpath(tmp_path)
    drv = os.path.join(tmp, "drv")
    hold = os.path.join(drv, T.HOLD_PREFIX + "20261201T000000Z")
    linked = plant(os.path.join(hold, "l.npy"))
    os.link(linked, os.path.join(tmp, "other_name.npy"))
    alone = plant(os.path.join(hold, "a.npy"))
    s, out, tally = {"reach": [drv]}, [], T.Tally()
    T.purge_row({"hold_path": linked, "path": drv + "/l.npy", "keep": ""}, "20261201T000000Z", s, 0, True, out, tally)
    assert tally.freed == 0
    assert out[-1][3].startswith("DELETED (a hard link")
    T.purge_row({"hold_path": alone, "path": drv + "/a.npy", "keep": ""}, "20261201T000000Z", s, 0, True, out, tally)
    assert tally.freed == os.lstat(alone).st_blocks * 512 > 0
    assert out[-1][3] == "DELETED"


def test_x_hold_two_paths_one_folder(tmp_path, monkeypatch, capsys):
    """Two yes paths in the same folder are both held: the hold's folder made for the first is used by the second."""
    tmp = os.path.realpath(tmp_path)
    point(monkeypatch, tmp)
    monkeypatch.setattr(T, "open_paths", lambda *_a, **_k: [])
    monkeypatch.setattr(T, "all_reasons", lambda *_a, **_k: None)
    drv = os.path.join(tmp, "drv")
    a, b = os.path.join(drv, "t", "a"), os.path.join(drv, "t", "b")
    plant(os.path.join(a, "f.npy"))
    plant(os.path.join(b, "f.npy"))
    rows = [dict(YES, path=a), dict(YES, path=b)]
    code, cut = T.hold_rows_now(rows, {"reach": [drv]}, False, "hold", 0)
    assert (code, cut) == (0, "")
    assert not os.path.exists(a) and not os.path.exists(b)
    held = [d for d in os.listdir(drv) if d.startswith(T.HOLD_PREFIX)]
    assert len(held) == 1
    assert sorted(os.listdir(os.path.join(drv, held[0]) + os.path.join(drv, "t"))) == ["a", "b"]
    assert "FAILED" not in capsys.readouterr().out
