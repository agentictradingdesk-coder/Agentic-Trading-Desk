"""T3 extra tests of tidy_drive_notes_only (tester5, 2026-12-10): the lines no test ran (outside record 18:08:37Z, 72 %).

Each test calls the tool's functions in-process, loaded as test_extra_srcname.py loads them (compiled under src/./
tidy_drive.py, the name the line count now traces), on a planted lab in a temp folder. The branches are the tool's
refusals and corners: the never list and the reach, lsof and the open-file snapshot, the watched files, the code search's
unreadable roots, the purge view, the yes files, --paths-from, the long screen, ask, hold, release, restore, purge,
the report and the __main__ start. Nothing touches ${DATA_DRIVE} (card R6).
"""
import datetime
import os
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_extra_direct as D  # noqa: E402
import test_extra_srcname as N  # noqa: E402
from test_tidy_drive_notes_only import SRC, Lab, put  # noqa: E402

OLD = "20261201T000000Z"
_LISTDIR = os.listdir


@pytest.fixture
def lab():
    lab = Lab()
    yield lab
    lab.done()


@pytest.fixture
def mod(lab, monkeypatch):
    m = N.load(lab)
    monkeypatch.setattr(m, "open_paths", lambda s=None: [])
    return m


def refused(fn, *args, **kw):
    with pytest.raises(Exception) as e:
        fn(*args, **kw)
    assert type(e.value).__name__ == "Refused", repr(e.value)
    return str(e.value)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    return path


def test_extra_lines_main_start_through_a_link(tmp_path, monkeypatch, capsys):
    link = tmp_path / "tidy_drive.py"
    os.symlink(SRC, link)
    srcdir = os.path.realpath(os.path.dirname(SRC))
    monkeypatch.setattr(sys, "path", [p for p in sys.path if os.path.realpath(p or ".") != srcdir])
    monkeypatch.setattr(sys, "argv", ["tidy_drive.py"])
    m = types.ModuleType("__main__")
    m.__file__ = str(link)
    with open(SRC, encoding="utf-8") as f:
        code = compile(f.read(), N.CODE_NAME, "exec")
    with pytest.raises(SystemExit) as e:
        exec(code, m.__dict__)
    assert e.value.code == 2
    assert m._REAL == os.path.normpath(SRC)
    assert os.path.dirname(SRC) in sys.path
    assert "usage:" in capsys.readouterr().out


def test_extra_lines_settings_without_section(mod, tmp_path):
    write(str(tmp_path / "team.toml"), "[other]\nx = 1\n")
    with pytest.raises(SystemExit) as e:
        mod.settings(lab=str(tmp_path))
    assert "no [tidy_drive] section" in str(e.value)


def test_extra_lines_never_reason_every_branch(mod):
    s = {"never": ["/a/b/"], "never_words": ["lab_days", "secret"]}
    assert mod.never_reason("/a/b/c", s) == "on the never list (/a/b)"
    assert mod.never_reason("/a", s) == "holds a never path (/a/b)"
    assert mod.never_reason("/q/x_lab_days_y", s) == "its name holds the never word 'lab_days'"
    assert mod.never_reason("/q/SecretStuff", s) == "its name holds the never word 'secret'"
    assert mod.never_reason("/q/plain", s) is None


def test_extra_lines_reach_reason_every_branch(mod, lab):
    root = lab.drv
    s = {"reach": [root + "/"]}
    assert mod.reach_reason("rel/path", s) == "not a plain absolute path"
    assert mod.reach_reason(root, s) == "a drive's root or a home folder itself"
    assert mod.reach_reason("/Volumes/Some", s) == "a drive's root or a home folder itself"
    assert mod.reach_reason("/elsewhere/x", s) == "outside the reach"
    assert mod.reach_reason(root + "/_HOLD_TIDY_x/a", s) == "inside a hold (purge or restore handle holds)"
    assert mod.reach_reason(root + "/missing", s) == "does not exist"
    os.symlink(os.path.join(root, "other"), os.path.join(root, "lnk"))
    assert mod.reach_reason(root + "/lnk", s) == "a link (a link is never followed or removed)"
    put(os.path.join(root, "other", "f.bin"), 10)
    assert mod.reach_reason(root + "/lnk/f.bin", s) == "a folder above it is a link"
    assert mod.reach_reason(root + "/other/f.bin", s) is None


def test_extra_lines_lsof_view_without_lsof_or_ps(mod, monkeypatch):
    def no_lsof(*a, **k):
        raise OSError("no lsof")
    monkeypatch.setattr(mod, "subprocess", types.SimpleNamespace(run=no_lsof))
    assert "cannot see which files are open" in refused(mod.lsof_view)

    def only_lsof(cmd, **k):
        if cmd[0] == "ps":
            raise OSError("refused")
        return types.SimpleNamespace(stdout="p1\nn/x/a\np2\nn/x/b\n", returncode=0)
    monkeypatch.setattr(mod, "subprocess", types.SimpleNamespace(run=only_lsof))
    names, whole, seen, mine = mod.lsof_view()
    assert (names, whole, seen, mine) == (["/x/a", "/x/b"], False, 2, 0)


def test_extra_lines_open_paths_snapshot(lab, tmp_path, monkeypatch):
    m = N.load(lab)
    od = str(tmp_path / "open")
    monkeypatch.setattr(m, "OPEN_DIR", od)
    monkeypatch.setattr(m, "lsof_view", lambda: ([], True, 40, 40))
    assert "lsof gave no file" in refused(m.open_paths)
    monkeypatch.setattr(m, "lsof_view", lambda: (["/a"], True, 40, 40))
    assert m.open_paths() == ["/a"]
    monkeypatch.setattr(m, "lsof_view", lambda: ([], False, 1, 40))
    assert "run python3 tools/tidy_drive.py openfiles first" in refused(m.open_paths)
    fresh = m.stamp()
    write(os.path.join(od, f"OPEN_{fresh}.txt"), "# header\n/x/one\n/x/two\n")
    assert m.open_paths({"open_snapshot_seconds": 600}) == ["/x/one", "/x/two"]
    write(os.path.join(od, f"OPEN_{fresh}.txt"), "# header only\n")
    assert "cannot see other programs" in refused(m.open_paths)
    os.remove(os.path.join(od, f"OPEN_{fresh}.txt"))
    write(os.path.join(od, f"OPEN_{OLD}.txt"), "/x/old\n")
    assert "a snapshot counts for 120 s" in refused(m.open_paths)
    assert "not the whole machine" in refused(m.cmd_openfiles, {})


def test_extra_lines_watched_texts(mod, tmp_path):
    named = tmp_path / "named"
    write(str(named / "a.md"), "names /d/x")
    os.symlink(str(tmp_path / "gone.md"), str(named / "b.md"))
    agents = tmp_path / "LaunchAgents"
    write(str(agents / "job.plist"), "runs /d/y")
    os.symlink(str(tmp_path / "gone.plist"), str(agents / "bad.plist"))
    jobs = tmp_path / "jobs"
    write(str(jobs / "q" / "IN" / "a.job.sh"), "reads /d/z")
    write(str(jobs / "q" / "IN" / "b.txt"), "withdrawn /d/w")
    os.symlink(str(tmp_path / "gone.sh"), str(jobs / "q" / "IN" / "c.job.sh"))
    s = {"named_in": [str(named / "*.md")], "watch_files": [str(agents), str(jobs), str(tmp_path / "nofolder")]}
    got = dict(mod.watched_texts(s))
    assert got == {str(named / "a.md"): "names /d/x", str(agents / "job.plist"): "runs /d/y",
                   str(jobs / "q" / "IN" / "a.job.sh"): "reads /d/z"}


def test_extra_lines_use_reason_and_skip_dir(mod):
    assert mod.use_reason("/d/x", {}, opened=["/d/x/f"], texts=[]) == "a running program has a file open in it (/d/x/f)"
    assert mod.use_reason("/d/x", {}, opened=[], texts=[("J", "cp /d/x here")]) == (
        "a scheduled job, a runner job, a keep list or a register names it (J)")
    assert mod.use_reason("/d/x", {}, opened=[], texts=[("J", "cp /d/xy here")]) is None
    assert mod.skip_dir("keep", ["a*", "b"]) is False
    assert mod.skip_dir("abc", ["a*"]) is True


def test_extra_lines_code_readers_unreadable(mod, tmp_path, capsys):
    locked = tmp_path / "locked"
    locked.mkdir()
    os.chmod(locked, 0)
    try:
        found, unknown = mod.code_readers(["/d/x"], {"code_roots": [str(locked)]})
        assert found == {} and unknown["/d/x"].startswith(f"cannot read {locked}: ")
    finally:
        os.chmod(locked, 0o755)
    inner = tmp_path / "r1" / "sub"
    inner.mkdir(parents=True)
    os.chmod(inner, 0)
    try:
        found, unknown = mod.code_readers(["/d/x"], {"code_roots": [str(tmp_path / "r1")]})
        assert unknown["/d/x"].startswith(f"cannot read {inner}")
    finally:
        os.chmod(inner, 0o755)
    r2 = tmp_path / "r2"
    write(str(r2 / "real.py"), "open('/d/x')")
    os.symlink(str(r2 / "real.py"), str(r2 / "a.py"))
    write(str(r2 / "b.py"), "open('/d/x')")
    os.chmod(r2 / "b.py", 0)
    try:
        found, unknown = mod.code_readers(["/d/x"], {"code_roots": [str(r2)]})
    finally:
        os.chmod(r2 / "b.py", 0o644)
    assert unknown == {} and found == {"/d/x": [str(r2 / "real.py")]}
    assert "1 files read" in capsys.readouterr().out and True
    found, unknown = mod.code_readers([str(tmp_path)], {"code_roots": [str(r2)]})
    assert (found, unknown) == ({}, {})


def test_extra_lines_code_readers_skipped_count(mod, tmp_path, capsys):
    r = tmp_path / "r"
    write(str(r / "b.py"), "x")
    os.chmod(r / "b.py", 0)
    try:
        mod.code_readers(["/d/x"], {"code_roots": [str(r)]})
    finally:
        os.chmod(r / "b.py", 0o644)
    assert "0 files read" in capsys.readouterr().out
    capsys.readouterr()
    mod.code_readers(["/d/x"], {"code_roots": [str(r)]})
    assert ", 0 skipped" in capsys.readouterr().out


def test_extra_lines_size_newest_and_goes_back(mod, tmp_path, monkeypatch):
    f = tmp_path / "one.bin"
    put(str(f), 200)
    b, n, newest = mod.size_newest(str(f))
    assert n == 1 and b == os.lstat(f).st_blocks * 512 and newest != "-"
    d = tmp_path / "dir"
    put(str(d / "ok.bin"), 10)
    put(str(d / "bad.bin"), 10)
    real = os.lstat

    def lstat(p, *a, **k):
        if str(p).endswith("bad.bin"):
            raise OSError("gone")
        return real(p, *a, **k)
    monkeypatch.setattr(os, "lstat", lstat)
    assert mod.size_newest(str(d))[1] == 1
    monkeypatch.setattr(os, "lstat", real)
    assert mod.goes_back("x.md", os.lstat(f), 100, True) is False
    assert mod.goes_back("x.md", os.lstat(f), 1000, True) is True
    assert mod.goes_back("x.bin", os.lstat(f), 1000, True) is False


def test_extra_lines_purge_view_file_missing_and_stays(mod, tmp_path):
    v = mod.PurgeView({"keep_small_mb": 0.0001})
    big = tmp_path / "big.bin"
    put(str(big), 300)
    linked = tmp_path / "linked.bin"
    put(str(linked), 300)
    os.link(linked, tmp_path / "other_name.bin")
    v.add(0, str(big))
    v.add(1, str(tmp_path / "missing.bin"))
    v.add(1, str(linked))
    per, freed, stays, back = v.frees(2)
    assert per == [os.lstat(big).st_blocks * 512, 0]
    assert stays == os.lstat(linked).st_blocks * 512 and back == 0
    assert "small files" in v.line(2)


def test_extra_lines_read_tsv_yes_rows_paths_from(mod, lab, tmp_path):
    p = write(str(tmp_path / "t.tsv"), "path\towner\n/a\tx\n")
    assert "lacks the columns ['said_utc']" in refused(mod.read_tsv, p, ["path", "said_utc"])
    write(os.path.join(mod.APPROVED, "YES_a.tsv"), "path\towner\tsaid_utc\tsaid_by\tsource\n/d/1\to\tt\tb\ts\n\to\tt\tb\ts\n")
    write(os.path.join(mod.APPROVED, "YES_b.tsv"), "path\towner\tsaid_utc\tsaid_by\tsource\tkeep\n/d/2\to\tt\tb\ts\tnotes\n")
    write(os.path.join(mod.APPROVED, "NOTE.txt"), "x\n")
    rows = mod.yes_rows()
    assert sorted(rows) == ["/d/1", "/d/2"]
    assert rows["/d/1"]["keep"] == "" and rows["/d/2"]["keep"] == "notes" and rows["/d/2"]["file"] == "YES_b.tsv"
    assert refused(mod.paths_from, ["--paths-from"]) == "--paths-from needs a file"
    assert "cannot read it" in refused(mod.paths_from, ["--paths-from", str(tmp_path / "none.txt")])
    bad = write(str(tmp_path / "bad.txt"), "# c\nrel/x\n")
    assert refused(mod.paths_from, ["--paths-from", bad]) == f"--paths-from {bad} line 2: not one absolute path ('rel/x')"
    empty = write(str(tmp_path / "empty.txt"), "# only\n\n")
    assert refused(mod.paths_from, ["--paths-from", empty]) == f"--paths-from {empty}: no paths in it"


def test_extra_lines_long_screen_goes_to_a_file(mod, capsys):
    sc = mod.Screen(25)
    for i in range(23):
        sc.add(f"REFUSED /d/{i}: x")
    sc.add("OK      /d/ok")
    sc.add("FAILED /d/f: y")
    assert capsys.readouterr().out == ""
    sc.close("TEST_LINES")
    out = capsys.readouterr().out
    assert "(25 lines in all, 24 refused, failed or skipped, 4 of them not shown: ops/tidy/checks/TEST_LINES_" in out
    assert out.count("REFUSED") == 20
    files = os.listdir(os.path.join(mod.OPS, "checks"))
    assert len(files) == 1 and files[0].startswith("TEST_LINES_")


def test_extra_lines_ask_refusals(mod, lab, capsys):
    s = mod.settings()
    assert "seat or role name" in refused(mod.cmd_ask, "bad owner", "w", ["/x"], s)
    assert "--why says why" in refused(mod.cmd_ask, "owner", "  ", ["/x"], s)
    assert mod.cmd_ask("owner", "why", ["/elsewhere/x"], s) == 1
    out = capsys.readouterr().out
    assert "REFUSED /elsewhere/x: outside the reach (an owner is never asked about it)" in out
    assert "ask: nothing to ask" in out
    assert mod.ask_args(["owner", "--why"]) is None
    assert mod.drive_hold_root(lab.drv + "/a", s) == lab.drv
    assert refused(mod.drive_hold_root, "/elsewhere/a", s) == "/elsewhere/a: outside the reach"
    assert "a hold takes a yes file from approved/tidy/" in refused(mod.cmd_hold, "/elsewhere/YES_x.tsv", s)


def test_extra_lines_free_stamp_skips_a_taken_stamp(mod, monkeypatch):
    write(os.path.join(mod.OPS, "receipts", "RESTORE_S1.tsv"), "path\tstatus\n")
    got = iter(["S1", "S2"])
    monkeypatch.setattr(mod, "stamp", lambda t=None: next(got))
    monkeypatch.setattr(mod.time, "sleep", lambda x: None)
    assert mod.free_stamp() == "S2"


def row(p, owner="o", keep=""):
    return {"path": p, "owner": owner, "said_utc": "2026-12-10T17:00Z", "said_by": "o", "yes_file": "YES_t.tsv", "keep": keep}


def test_extra_lines_hold_core_skips_refusals_and_failures(mod, lab, capsys):
    s = mod.settings()
    a = os.path.join(lab.drv, "h", "a")
    put(os.path.join(a, "x.bin"), 100)
    ro = os.path.join(lab.drv, "h", "ro")
    put(os.path.join(ro, "d", "y.bin"), 100)
    put(os.path.join(lab.drv, "h", "b.bin"), 10)
    os.chmod(ro, 0o555)
    try:
        rc = mod.hold_core([row(a), row(a), row(a + "/x.bin"), row(lab.drv + "/h/b.bin", owner=""),
                            row("/elsewhere/c"), row(ro + "/d")], s, False, "hold")
    finally:
        os.chmod(ro, 0o755)
    out = capsys.readouterr().out
    assert rc == 1
    assert f"SKIPPED {a}: already held with {a}" in out
    assert f"SKIPPED {a}/x.bin: already held with a folder above it" in out
    assert f"REFUSED {lab.drv}/h/b.bin: the yes names no owner, time or who said it" in out
    assert "REFUSED /elsewhere/c: outside the reach" in out
    assert f"FAILED {ro}/d: Permission denied" in out
    assert f"HELD {a}" in out and "; 3 refused" in out, out
    statuses = [r["status"] for r in lab.hold_rows()]
    assert statuses[0] == "HELD" and statuses[1].startswith("FAILED (Permission denied; ls -lOe@")


def test_extra_lines_hold_core_other_drive(mod, lab, monkeypatch, capsys):
    s = mod.settings()
    p = os.path.join(lab.drv, "h2")
    put(os.path.join(p, "x.bin"), 10)
    real = os.stat

    def stat_(q, *a, **k):
        if q == lab.drv:
            return types.SimpleNamespace(st_dev=-5)
        return real(q, *a, **k)
    monkeypatch.setattr(os, "stat", stat_)
    rc = mod.hold_core([row(p)], s, False, "hold")
    monkeypatch.setattr(os, "stat", real)
    out = capsys.readouterr().out
    assert rc == 1
    assert f"REFUSED {p}: not on the same drive as {lab.drv} (a hold is a rename, never a copy)" in out
    assert "hold: nothing held; 1 refused" in out


def test_extra_lines_release(mod, lab, capsys):
    base = mod.settings()
    rel = os.path.join(lab.drv, "rel")
    lst = write(os.path.join(lab.tmp, "lists", "REL.tsv"), "")
    good = os.path.join(rel, "good")
    put(os.path.join(good, "a.bin"), 10)
    os.utime(os.path.join(good, "a.bin"), (1_577_836_800, 1_577_836_800))
    newer = os.path.join(rel, "newer")
    put(os.path.join(newer, "b.bin"), 10)
    done = os.path.join(rel, "done")
    put(os.path.join(done, "c.bin"), 10)
    outside = os.path.join(lab.drv, "outside")
    put(os.path.join(outside, "d.bin"), 10)
    write(os.path.join(mod.OPS, "receipts", "HOLD_20261101T000000Z.tsv"), f"path\tsaid_utc\n{done}\t2026-12-01T00:00Z\n")
    write(lst, "path\ttime_utc\n"
          "rel/x\t2026-12-10T00:00Z\n"
          f"{done}\t2026-12-01T00:00Z\n"
          f"{rel}/gone\t2026-12-10T00:00Z\n"
          f"{outside}\t2026-12-10T00:00Z\n"
          f"{newer}\t2020-01-01T00:00:00Z\n"
          f"{good}/\t2026-12-10T00:00:00Z\n")
    assert mod.cmd_release(dict(base)) == 0
    assert "no release list registered" in capsys.readouterr().out
    bad = dict(base, release=[{"seat": "bad seat", "list": lst, "roots": [rel], "said": "x"}])
    assert "needs seat, list, roots and said" in refused(mod.cmd_release, bad)
    s = dict(base, release=[{"seat": "doc", "list": lst, "roots": [rel], "said": "owner, once"},
                            {"seat": "pix", "list": os.path.join(lab.tmp, "lists", "NONE.tsv"), "roots": [rel], "said": "x"}])
    rc = mod.cmd_release(s, dry=True)
    out = capsys.readouterr().out
    assert rc == 1
    assert "REFUSED rel/x: a row needs one plain absolute path and its time" in out
    assert f"SKIPPED {done}: already held once for this row (2026-12-01T00:00Z)" in out
    assert f"SKIPPED {rel}/gone: gone" in out
    assert f"REFUSED {outside}: not inside doc's release roots" in out
    assert f"REFUSED {newer}: a file in it" in out and "changed after doc released it" in out
    assert "release: pix: no list at" in out
    assert "release: 5 rows refused or skipped, all of them in ops/tidy/checks/RELEASE_ROWS_" in out
    assert f"WOULD HOLD {good}" in out and "release --dry: 1 paths" in out and "; 3 refused" in out
    write(lst, "path\ttime_utc\nrel/x\t2026-12-10T00:00Z\n")
    assert mod.cmd_release(s, dry=True) == 1
    assert "release: nothing to hold; 1 refused" in capsys.readouterr().out


def receipt(mod, st, rows, cols=("path", "hold_path", "bytes", "status", "yes_file")):
    lines = ["\t".join(cols)] + ["\t".join(r) for r in rows]
    return write(os.path.join(mod.OPS, "receipts", f"HOLD_{st}.tsv"), "\n".join(lines) + "\n")


def test_extra_lines_hold_rows_and_restore(mod, lab, capsys):
    s = mod.settings()
    assert "looks like YYYYMMDDTHHMMSSZ" in refused(mod.hold_rows, "bad", s)
    assert "no hold receipt ops/tidy/receipts/HOLD_20261102T000000Z.tsv" == refused(mod.hold_rows, "20261102T000000Z", s)
    p = os.path.join(lab.drv, "r", "x")
    receipt(mod, "20261103T000000Z", [[p, "/elsewhere/x", "1", "HELD", "YES_t.tsv"]])
    assert "the receipt was changed" in refused(mod.hold_rows, "20261103T000000Z", s)
    st = "20261104T000000Z"
    hp = os.path.join(lab.drv, "_HOLD_TIDY_" + st) + p
    receipt(mod, st, [[p, hp, "1", "HELD", "YES_t.tsv"], [p + "2", "-", "0", "PLANNED", "YES_t.tsv"]])
    put(p, 5)
    put(hp, 5)
    deep = os.path.join(lab.drv, "_HOLD_TIDY_" + st, "ro", "empty")
    os.makedirs(deep)
    os.chmod(os.path.dirname(deep), 0o555)
    assert mod.cmd_restore(st, s) == 1
    out = capsys.readouterr().out
    assert f"REFUSED {p}: something is there already" in out and "restore: 0 paths back" in out
    assert not os.path.exists(deep)
    write(os.path.join(mod.OPS, "receipts", f"PURGE_{st}.tsv"), "x\n")
    assert f"hold {st} was purged" in refused(mod.cmd_restore, st, s)


def test_extra_lines_remove_empty_unlistable(mod, lab, monkeypatch):
    s = mod.settings()
    st = "20261105T000000Z"
    p = os.path.join(lab.drv, "q")
    empty = os.path.join(lab.drv, "_HOLD_TIDY_" + st, "empty")
    os.makedirs(empty)

    def no_list(*a, **k):
        raise OSError(13, "Permission denied")
    monkeypatch.setattr(os, "listdir", no_list)
    mod.remove_empty(st, [{"path": p}], s)
    monkeypatch.setattr(os, "listdir", _LISTDIR)
    assert os.path.isdir(empty)
    mod.remove_empty(st, [{"path": p}], s)
    assert not os.path.exists(os.path.join(lab.drv, "_HOLD_TIDY_" + st))


def test_extra_lines_purge_row_corners(mod, lab, monkeypatch):
    s = mod.settings()
    st = OLD
    hold = os.path.join(lab.drv, "_HOLD_TIDY_" + st)
    f1 = os.path.join(lab.drv, "f", "big.bin")
    put(hold + f1, 200)
    out, tally = [], mod.Tally()
    mod.purge_row({"path": f1, "hold_path": hold + f1}, st, s, 100, False, out, tally)
    assert out == [[hold + f1, f1, 200, "DELETED"]]
    g = os.path.join(lab.drv, "g")
    put(hold + g + "/ro/big.bin", 200)
    put(hold + g + "/note.md", 50)
    put(g + "/note.md", 1)
    put(hold + g + "/linked.bin", 200)
    os.link(hold + g + "/linked.bin", os.path.join(lab.tmp, "other_name.bin"))
    os.chmod(hold + g + "/ro", 0o555)
    out, tally = [], mod.Tally()
    mod.purge_row({"path": g, "hold_path": hold + g, "keep": "notes"}, st, s, 100, False, out, tally)
    got = {o[1]: o[3] for o in out}
    assert got[g + "/ro"] == "MADE_WRITABLE (a read-only folder inside the hold)"
    assert got[g + "/ro/big.bin"] == "DELETED"
    assert got[g + "/note.md"] == "KEPT_IN_HOLD (something is at the original path)"
    assert got[g + "/linked.bin"] == "DELETED (a hard link: the bytes stay under its other name)"
    assert tally.notes_rows == 1 and len(tally.linked) == 1
    line = mod.purge_line(st, out, tally, False)
    assert "1 deleted as hard links" in line and "1 folders made writable" in line
    h = os.path.join(lab.drv, "h")
    put(hold + h + "/ro2/big.bin", 200)
    os.chmod(hold + h + "/ro2", 0o555)

    def no_chmod(*a, **k):
        raise OSError(1, "Operation not permitted")
    monkeypatch.setattr(os, "chmod", no_chmod)
    out, tally = [], mod.Tally()
    mod.purge_row({"path": h, "hold_path": hold + h}, st, s, 100, False, out, tally)
    monkeypatch.undo()
    os.chmod(hold + h + "/ro2", 0o755)
    got = {o[1]: o[3] for o in out}
    assert got[h + "/ro2"] == "FAILED (could not make it writable: Operation not permitted)"
    assert got[h + "/ro2/big.bin"].startswith("FAILED (") and got[h + "/ro2/big.bin"].endswith("; the file stays in the hold)")
    assert "2 failed; 2 files could not be deleted" in mod.purge_line(st, out, tally, False)


def test_extra_lines_purge_wait_now_and_done(mod, lab, monkeypatch, capsys):
    s = dict(mod.settings(), reach=[lab.drv])
    monkeypatch.setattr(mod, "subprocess", types.SimpleNamespace(
        run=lambda *a, **k: types.SimpleNamespace(stdout="com.apple.TimeMachine.1\n", returncode=0)))
    p = os.path.join(lab.drv, "w")
    receipt(mod, OLD, [[p, "-", "0", "PLANNED", "YES_a.tsv"]])
    write(os.path.join(mod.OPS, "receipts", f"PURGE_{OLD}.tsv"), "x\n")
    wait = mod.stamp()
    now_st = mod.stamp(mod.now() - datetime.timedelta(minutes=2))
    receipt(mod, wait, [[p, "-", "0", "PLANNED", "YES_w.tsv"]])
    receipt(mod, now_st, [[p, "-", "0", "PLANNED", "YES_n.tsv"]])
    write(os.path.join(mod.APPROVED, "PURGE_NOW_YES_n.txt"), "yes\n")
    assert mod.purge_now(now_st, s) is True and mod.purge_now(wait, s) is False
    assert mod.cmd_purge(s) == 0
    out = capsys.readouterr().out
    assert f"WAIT {wait}:" in out and f"NOW {now_st}:" in out and f"PURGED {now_st}:" in out
    assert f"PURGED {OLD}" not in out
    assert "1 local Time Machine snapshots may still hold deleted bytes" in out
    assert os.path.isfile(os.path.join(mod.OPS, "receipts", f"PURGE_{now_st}.tsv"))


def test_extra_lines_report_growth_and_owners(mod, lab, tmp_path, capsys):
    root = lab.drv
    hist = tmp_path / "hist"
    tree = tmp_path / "TREE_NOW_d.tsv"
    head = "path\tbytes\tlevel\tnewest_utc\n"
    write(str(hist / "TREE_d_2026-11-01T0000Z.tsv"), head + "a/b\t1000000000\t2\t-\na/c\t0\t3\t-\na/d\t9000000000\t2\t-\n")
    write(str(tree), head + "a\t99000000000\t1\t-\na/b\t5000000000\t2\t2026-12-10T10:00Z\na/c\t3000000000\t3\t-\n"
          "a/d\t9000000000\t2\t-\nbad\tx\t2\t-\n")
    ledger = write(str(tmp_path / "LEDGER.tsv"), f"# ledger\npath\twriter\n{root}/a/b\tdoc\n{root}/a/c\tjob 12\n{root}/a/d\tUNKNOWN\n")
    write(str(tmp_path / "SEATS" / "maestro" / "page.md"), f"keeps {root}/a/c in use")
    s = {"trees": {"d": str(tree)}, "tree_roots": {"d": root}, "lines_gb": {"d": 1e9}, "tree_history": str(hist),
         "ledger": ledger, "named_in": [str(tmp_path / "SEATS" / "*" / "*.md")]}
    assert mod.cmd_report(s) == 0
    out = capsys.readouterr().out
    assert "BELOW ITS LINE of 1e+09 GB" in out and "Growth since 2026-11-01T0000Z" in out
    assert f"| 4.0 | 5.0 | {root}/a/b | 2026-12-10T10:00Z | doc |" in out
    assert f"| 3.0 | 3.0 | {root}/a/c | - | maestro (its page names it) |" in out
    assert f"{root}/a/d" not in out and "; below the line: d" in out
    owners = mod.ledger_owners(s)
    assert mod.owner_of(f"{root}/a/c/z", owners) == "UNKNOWN (ledger: job job 12)"
    assert mod.owner_of("/nowhere", owners) == "UNKNOWN"


def test_extra_lines_call_still_refuses_in_main(mod, lab):
    rc, out = D.call(mod, "check", "--paths-from")
    assert rc == 1 and "REFUSED: --paths-from needs a file" in out
