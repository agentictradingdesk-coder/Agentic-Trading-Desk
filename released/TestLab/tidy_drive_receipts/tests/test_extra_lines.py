"""Fixed cases for every part of tidy_drive.py, called in this process, with exact answers (T3: lines run, planted faults).

The clock stands at NOW. Files are planted below pytest's tmp_path; lsof, ps, tmutil and the drives' free space are given."""
import datetime
import gzip
import io
import itertools
import json
import os
import runpy
import sys
import types

import pytest
import tidy_drive as td
from helpers_tdr import HOLD_COLS, OLD_COLS, PREFIX, ST, ST2, Lab, put, read_packed, read_rows, write_rows

REAL_LSOF, REAL_SETTINGS = td.lsof_view, td.settings
NOW = datetime.datetime(2026, 12, 10, 12, 0, tzinfo=datetime.timezone.utc)
SN = "20261210T120000Z"
YES = "YES_owner_20261130T120000Z.tsv"


@pytest.fixture
def lab(tmp_path, monkeypatch):
    monkeypatch.setattr(td, "now", lambda: NOW)
    one = Lab(tmp_path / "x")
    with one.patched():
        yield one


def refusal(call, *args, **kwargs):
    with pytest.raises(td.Refused) as e:
        call(*args, **kwargs)
    return str(e.value)


def old_time(path, text="2026-12-01T00:00"):
    t = datetime.datetime.strptime(text + "+0000", "%Y-%m-%dT%H:%M%z").timestamp()
    os.utime(path, (t, t))


# ---------- the start of the file ----------

def test_extra_entry_through_two_links(tmp_path, monkeypatch, capsys):
    """tools/tidy_drive.py points to tools/disk/tidy_drive.py: the lab is the folder above tools/."""
    tools = tmp_path / "tools"
    (tools / "disk").mkdir(parents=True)
    (tools / "disk" / "tidy_drive.py").symlink_to(os.path.realpath(td.__file__))
    (tools / "tidy_drive.py").symlink_to("disk/tidy_drive.py")
    (tmp_path / "team.toml").write_text("[tidy_drive]\nreach = []\n")
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(sys, "argv", ["tidy_drive.py", "report"])
    with pytest.raises(SystemExit) as e:
        runpy.run_path(str(tools / "tidy_drive.py"), run_name="__main__")
    assert e.value.code == 0
    (report,) = (tmp_path / "ops" / "tidy" / "drives").iterdir()
    assert capsys.readouterr().out.splitlines()[-1] == f"report: ops/tidy/drives/{report.name}"
    assert str(tools) in sys.path


def test_extra_settings(tmp_path):
    (tmp_path / "team.toml").write_text("[tidy_drive]\nhold_hours = 7\n")
    assert REAL_SETTINGS(str(tmp_path)) == {"hold_hours": 7}
    (tmp_path / "team.toml").write_text("[other]\na = 1\n")
    with pytest.raises(SystemExit) as e:
        REAL_SETTINGS(str(tmp_path))
    assert e.value.code == "tidy_drive: team.toml has no [tidy_drive] section"


def test_extra_main_usage_and_refusal(lab):
    for argv in ([], ["-h"], ["--help"], ["nonsense"], ["check"], ["hold"], ["hold", "a", "b"], ["restore"], ["sandbox"],
                 ["openfiles", "x"], ["purge", "x"], ["pack-receipts", "x"], ["release", "x"], ["ask", "owner"]):
        assert lab.run(*argv) == (2, td.__doc__ + "\n"), argv
    assert lab.run("restore", "bad") == (1, "REFUSED: a hold's stamp looks like YYYYMMDDTHHMMSSZ\n"
                                            "tidy_drive restore: refused, nothing changed\n")


# ---------- what may go ----------

def test_extra_never_reason():
    s = {"never": ["/d/keep/", "/d/deep/in/side"], "never_words": ["Zebra", "ab-c"]}
    assert td.never_reason("/d/keep", s) == "on the never list (/d/keep)"
    assert td.never_reason("/d/keep/x", s) == "on the never list (/d/keep)"
    assert td.never_reason("/d/deep", s) == "holds a never path (/d/deep/in/side)"
    assert td.never_reason("/d/my_ZEBRAS", s) == "its name holds the never word 'Zebra'"
    assert td.never_reason("/d/xAB-Cx", s) == "its name holds the never word 'ab-c'"
    for path in ("/d/keeper", "/d/my_azebra", "/d/ab_c", "/d/dee"):
        assert td.never_reason(path, s) is None
    assert td.never_reason("/d/zebra", {}) is None
    assert td.tokens("/A-b//C9.d") == ["a", "b", "c9", "d"]


def test_extra_reach_reason(lab):
    d, s = lab.drive, lab.settings
    put(d / "real" / "f", 1)
    (d / "link").symlink_to("real")
    root = "a drive's root or a home folder itself"
    home = os.path.expanduser("~")
    cases = {"rel/x": "not a plain absolute path", f"{d}/a/../b": "not a plain absolute path", str(d): root, "/": root, home: root,
             "/Volumes/Any": root, "/Volumes/Any/x": "outside the reach", f"{d}x/f": "outside the reach",
             f"{d}/{PREFIX}1/x": "inside a hold (purge or restore handle holds)", f"{d}/none": "does not exist",
             f"{d}/link": "a link (a link is never followed or removed)", f"{d}/link/f": "a folder above it is a link",
             f"{d}/real/f": None}
    for path, why in cases.items():
        assert td.reach_reason(path, s) == why, path
    assert td.reach_reason(f"{d}/none", s, must_exist=False) is None
    assert td.reach_reason(f"{d}/link/f", s, must_exist=False) is None
    assert td.reach_reason("/q/w", {}) == "outside the reach"
    assert [td.is_drive_root(x) for x in ("/Volumes/a", "x/Volumes/a", "/Other/a", "/Volumes", "/Volumes/a/b")] == [True] + [False] * 4


def fake_run(monkeypatch, **answers):
    """subprocess.run of the tool: each command's answer by its name; an OSError is raised. The calls are returned."""
    calls = []

    def run(cmd, **kwargs):
        calls.append((cmd, kwargs))
        got = answers[cmd[0]]
        if isinstance(got, OSError):
            raise got
        return types.SimpleNamespace(returncode=got[0], stdout=got[1])

    monkeypatch.setattr(td, "subprocess", types.SimpleNamespace(run=run))
    return calls


def test_extra_lsof_view(monkeypatch):
    def seen(n, names="n/a\nnpipe\nn/b\n"):
        return 0, "".join(f"p{i}\n" for i in range(n)) + names

    def pids(n, code=0):
        return code, " 12\n" * n

    plain = {"capture_output": True, "text": True, "check": False}
    calls = fake_run(monkeypatch, lsof=seen(15), ps=pids(30))
    assert REAL_LSOF() == (["/a", "/b"], True, 15, 30)
    assert calls == [(["lsof", "-n", "-w", "-F", "pn"], plain), (["ps", "-x", "-U", str(os.getuid()), "-o", "pid="], plain)]
    for a, b, want in ((14, pids(30), (False, 14, 30)), (29, pids(29), (False, 29, 29)), (40, pids(30, 1), (False, 40, 0)),
                       (40, OSError(1, "no"), (False, 40, 0))):
        fake_run(monkeypatch, lsof=seen(a), ps=b)
        assert REAL_LSOF()[1:] == want
    fake_run(monkeypatch, lsof=FileNotFoundError(2, "gone"))
    assert refusal(REAL_LSOF) == "cannot see which files are open (lsof: [Errno 2] gone), so nothing is held"


def blind(mine, ages):
    return (f"cannot see other programs' open files from here (lsof sees 3 programs of {mine}): run python3 tools/tidy_drive.py "
            f"openfiles first (it runs outside the sandbox); a snapshot counts for {ages} s, so nothing is held")


def test_extra_open_paths(lab, monkeypatch):
    view = [["/a"], True, 3, 50]
    monkeypatch.setattr(td, "lsof_view", lambda: tuple(view))
    assert td.open_paths() == ["/a"]
    view[0] = []
    assert refusal(td.open_paths) == "cannot see which files are open (lsof gave no file), so nothing is held"
    view[1] = False
    assert refusal(td.open_paths) == blind(50, 120)
    view[3] = 0
    folder = lab.ops / "open"
    put(folder / "OPEN_20261210T115800Z.txt", b"# head\n/one\n/two words\n")          # 120 s old
    put(folder / "OPEN_20261210T115800Z.txt.old", b"/wrong\n")
    put(folder / "OPEN_20261210T115759Z.txt", b"/older\n")
    assert td.open_paths() == ["/one", "/two words"]
    assert refusal(td.open_paths, {"open_snapshot_seconds": 119}) == blind("an unknown number", 119)
    put(folder / "OPEN_20261210T120000Z.txt", b"/now\n")
    assert td.open_paths({}) == ["/now"]
    put(folder / "OPEN_20261210T120000Z.txt", b"# nothing\n")
    assert refusal(td.open_paths) == blind("an unknown number", 120)
    put(folder / "OPEN_20261210T120001Z.txt", b"/from later\n")
    assert refusal(td.open_paths) == blind("an unknown number", 120)
    monkeypatch.setattr(td, "OPEN_DIR", str(lab.root / "none"))
    assert refusal(td.open_paths) == blind("an unknown number", 120)


def test_extra_openfiles(lab, monkeypatch, capsys):
    view = [["/a", "/b"], True, 30, 50]
    monkeypatch.setattr(td, "lsof_view", lambda: tuple(view))
    monkeypatch.setattr(td, "OPEN_DIR", str(lab.ops / "new" / "open"))
    for s, seconds in (({}, 120), ({"open_snapshot_seconds": 9}, 9)):
        assert td.cmd_openfiles(s) == 0
        assert capsys.readouterr().out == (f"openfiles: 2 open files of 30 programs in ops/tidy/new/open/OPEN_{SN}.txt; a hold may "
                                           f"use it for {seconds} s\n")
    assert (lab.ops / "new" / "open" / f"OPEN_{SN}.txt").read_text() == (
        f"# lsof at {SN}: 30 programs of this user's 50, 2 open files\n/a\n/b\n")
    for names, whole, mine, said in (([], True, 50, "50"), (["/a"], False, 0, "an unknown number")):
        view[:] = [names, whole, 30, mine]
        assert refusal(td.cmd_openfiles, {}) == (f"lsof sees 30 programs of {said}: not the whole machine, so no snapshot (this command "
                                                 "must run outside the sandbox: team.toml's sandbox excludes it)")
    view[:] = [["/a", "/b"], True, 30, 50]
    with monkeypatch.context() as mp:
        mp.setattr(Lab, "patched", lambda _self: _same(mp, lab, view))
        assert lab.run("openfiles")[0] == 0


class _same:
    """Lab.patched with the given lsof view."""

    def __init__(self, mp, lab, view):
        self.mp, self.lab, self.view = mp, lab, view

    def __enter__(self):
        self.mp.setattr(td, "lsof_view", lambda: tuple(self.view))
        return self.mp

    def __exit__(self, *_):
        return False


def test_extra_watched_texts(lab, monkeypatch):
    monkeypatch.setattr(td, "CODE_MAX_BYTES", 10)
    r = lab.root
    put(r / "lists" / "b.tsv", b"bb \xff")
    put(r / "lists" / "a.tsv", b"aa" * 10)
    put(r / "lists" / "c_dir.tsv" / "x", b"never read")
    put(r / "lists" / "d_big.tsv", 20_000_001)
    put(r / "LaunchAgents" / "one.plist", b"123456789012345")
    put(r / "LaunchAgents" / "sub" / "two.plist", b"two")
    runner = r / "runner"
    put(runner / "top.job.sh", b"not a queue")
    put(runner / "IN" / "a.job.sh", b"in")
    put(runner / "IN" / "a.job.held", b"held")
    (runner / "IN" / "gone.job.sh").symlink_to("nowhere")
    put(runner / "lane" / "RUN" / "b.job.sh", b"run")
    put(runner / "lane" / "OLD" / "c.job.sh", b"old")
    put(runner / "lane" / "RUN" / "IN" / "d.job.sh", b"too deep")
    got = td.watched_texts({"named_in": [str(r / "lists" / "*.tsv"), str(r / "none*")],
                            "watch_files": [str(r / "missing"), str(r / "LaunchAgents"), str(runner)]})
    assert got[:2] == [(str(r / "lists" / "a.tsv"), "aa" * 10), (str(r / "lists" / "b.tsv"), "bb \ufffd")]
    assert sorted(got[2:]) == sorted([(str(r / "LaunchAgents" / "one.plist"), "1234567890"), (str(runner / "IN" / "a.job.sh"), "in"),
                                      (str(r / "LaunchAgents" / "sub" / "two.plist"), "two"),
                                      (str(runner / "lane" / "RUN" / "b.job.sh"), "run")])
    assert td.watched_texts({}) == []


def test_extra_use_reason_and_keep_row(lab):
    keep = "/lab/tidy/KEEP_x.tsv"
    texts = [("/jobs/a.job.sh", "run /d/top/one now"), (keep, "# c\n/d/kept/\tuntil May\n")]
    assert td.use_reason("/d/o", {}, ["/d/ok", "/d/o/f"], []) == "a running program has a file open in it (/d/o/f)"
    assert td.use_reason("/d/o", {}, ["/d/o"], []) == "a running program has a file open in it (/d/o)"
    assert td.use_reason("/d/top/one", {}, [], texts) == (
        "a scheduled job, a runner job, a keep list or a register names it (/jobs/a.job.sh)")
    assert td.use_reason("/d/kept/a/b", {}, [], texts) == f"a keep list keeps /d/kept ({keep})"
    assert td.use_reason("/d/free", {}, [], texts) is None
    assert td.use_reason("/nowhere", {}) == "a running program has a file open in it (/nowhere/open)"
    assert td.keep_row("/d/kept/", keep, "/d/kept/a/b\tx") == "/d/kept/a/b"
    assert td.keep_row("/d/k", keep, "d/k\n/d/kept\n") == ""
    for other in ("/lab/tidy/OTHER_x.tsv", "/lab/tidy/KEEP_x.txt", "/lab/else/KEEP_x.tsv"):
        assert td.keep_row("/d/kept", other, "/d/kept\n") == ""
    s = {**lab.settings, "never_words": ["zebra"]}
    put(lab.drive / "fine" / "f", 1)
    put(lab.drive / "zebra" / "f", 1)
    assert td.all_reasons(f"{lab.drive}/none", s) == "does not exist"
    assert td.all_reasons(f"{lab.drive}/zebra", s, [], []) == "its name holds the never word 'zebra'"
    assert td.all_reasons(f"{lab.drive}/fine", s, [f"{lab.drive}/fine/f"], []).startswith("a running program")
    assert td.all_reasons(f"{lab.drive}/fine", s, [], [("/j", f"{lab.drive}/fine")]).startswith("a scheduled job")
    assert td.all_reasons(f"{lab.drive}/fine", s) is None


# ---------- the code search ----------

A, B, AB = "/top/par/alpha", "/top/b", "/top/par/alpha two"


@pytest.mark.parametrize(("text", "want"), [
    ("see /top/par/alpha.", set()), ("see /top/par/alpha ", {A}), ("par/alpha", {A}), ("xpar/alpha", {A}), ("rap/alpha", set()),
    ("BASE + '/alpha'", {A}), ('BASE + "/alpha"', {A}), ("'alpha'", {A}), ('"alpha"', {A}), ("{BASE}/alpha", {A}), ("../alpha", {A}),
    ("$BASE_1/alpha", {A}), ("$/alpha", set()), ("BASE/alpha", set()), ("x$É/alpha", set()), ("alpha", set()), ("'alphabet'", set()),
    ("'alpha two'", {A, AB}), ("'/b' '/alpha'", {A, B}), ("/top/b/c", {B}), ("-$B/b", {B})])
def test_extra_names_found(monkeypatch, text, want):
    finder = td.NameFinder([A, B, AB])
    assert finder.named_in(text) == want
    long = text + " " * 40 + text + "\n"
    for size in range(1, 60):
        monkeypatch.setattr(td, "CODE_MAX_BYTES", size)
        out = set()
        assert finder.named_in_file(io.StringIO(long), out, lambda: False) is True
        assert out == want, size


def test_extra_names_in_windows(monkeypatch):
    finder = td.NameFinder([A])
    monkeypatch.setattr(td, "CODE_MAX_BYTES", 50)
    for text, want in (("$" + "W" * 700 + "/alpha", {A}), ("W" * 700 + "/alpha", set()), ("$a-" + "W" * 700 + "/alpha", set())):
        out = set()
        assert finder.named_in_file(io.StringIO(text), out, lambda: False) is True
        assert out == want
    out, asked = set(), []
    assert finder.named_in_file(io.StringIO("par/alpha" + " " * 100 + "par/alpha"), out, lambda: asked.append(1) or True) is False
    assert out == {A} and asked == [1]
    assert (finder.behind, finder.before) == (6, 6)
    assert td.NameFinder([]).named_in("'x' /y") == set()
    cases = {("$ABC", 3): True, ("ABC", 2): False, ("$" + "A" * 600, 500): True, ("$A-B", 4): False, (" " * 1000, 900): False,
             ("$", 1): True, ("$AB", 0): False, ("x" * 900, 800): False}
    for (text, cut), want in cases.items():
        assert finder.in_variable(text, cut) is want, (text[:9], cut)


def test_extra_why_unknown():
    unread = {"/c/a.py": "Permission denied", "/c/b.py": "other"}
    assert td.why_unknown(True, True, ["w1", "w2"], "late", unread) == "w1"
    assert td.why_unknown(True, False, [], "late", unread) == ""
    assert td.why_unknown(False, True, [], "late", unread) == "late"
    assert td.why_unknown(False, True, [], "", unread) == "cannot read /c/a.py: Permission denied (2 not searched)"
    assert td.why_unknown(False, True, [], "", {}) == ""
    assert td.why_unknown(False, False, [], "", {}) == "no code searched for this path"


def still_clock(monkeypatch, *ticks):
    """The tool's monotonic clock gives these readings (the last one for ever); sleeps are noted."""
    left, slept = list(ticks), []
    monkeypatch.setattr(td, "time", types.SimpleNamespace(monotonic=lambda: left.pop(0) if len(left) > 1 else left[0],
                                                          sleep=slept.append))
    return slept


@pytest.fixture
def code(lab, monkeypatch, capsys):
    """A planted code root with files that name four paths."""
    still_clock(monkeypatch, 0.0)
    root = lab.root / "code"
    p1, p2 = f"{lab.drive}/first", f"{lab.drive}/second"
    p3, p4 = f"{root}/p3", f"{root}/f.py"
    for name in ("a.py", "sub/b.txt", "c.bin", "data/d.py", "_HOLD_TIDY_x/e.py", "events.tsv"):
        put(root / name, f"x {p1} y".encode())
    put(root / "UP.PY", f"{p2} \n".encode())
    put(root / "p3" / "own.py", f"{p3} \n".encode())
    put(root / "f.py", f"{p4} \n".encode())
    (root / "link.py").symlink_to("a.py")
    monkeypatch.setattr(td, "CODE_SKIP_FILES", (f"{root}/events.tsv",))
    return types.SimpleNamespace(root=root, paths=[p1, p2, p3, p4], s={"code_roots": [f"{root}/"]}, out=lambda: capsys.readouterr().out)


def test_extra_code_search_whole(code):
    p1, p2, p3, _ = code.paths
    found = {p1: [f"{code.root}/a.py", f"{code.root}/sub/b.txt"], p2: [f"{code.root}/UP.PY"]}
    assert td.code_search(code.paths, code.s) == (found, {}, "")
    assert code.out() == "code search: 1 roots, 5 files read in 0.0 s, 0 skipped\n"
    assert td.code_readers(code.paths, code.s) == (found, {})
    s = {**code.s, "code_ext": [".BIN"], "code_skip": ["su*"]}
    assert td.code_search([p1], s) == ({p1: [f"{code.root}/c.bin"]}, {}, "")
    code.out()
    td.code_search([p3], code.s)
    assert code.out() == "code search: 1 roots, 4 files read in 0.0 s, 0 skipped\n"


def test_extra_code_search_roots(code):
    p1 = code.paths[0]
    assert td.code_search([p1, "/q"], {}) == ({}, {p1: "code_roots not set", "/q": "code_roots not set"}, "")
    assert code.out() == ""
    assert td.code_search([str(code.root)], code.s) == ({}, {str(code.root): "no code searched for this path"}, "")
    s = {"code_roots": [str(code.root / "none"), str(code.root)]}
    assert td.code_search([p1], s) == ({}, {p1: f"cannot read {code.root}/none: no such folder"}, "")
    code.out()
    locked = code.root / "locked"
    locked.mkdir()
    os.chmod(locked, 0)
    try:
        why = {p1: f"cannot read {locked}: Permission denied"}
        assert td.code_search([p1], {"code_roots": [str(locked)]}) == ({}, why, "")
        assert td.code_search([p1], {"code_roots": [str(code.root), str(code.root / "none")]}) == ({}, why, "")
    finally:
        os.chmod(locked, 0o755)


def test_extra_code_search_file_not_read(code):
    p1, p2, p3, p4 = code.paths
    bad = code.root / "a.py"
    os.chmod(bad, 0)
    found, unknown, last = td.code_search(code.paths, code.s)
    why = f"cannot read {bad}: Permission denied (1 not searched)"
    assert found == {p1: [f"{code.root}/sub/b.txt"], p2: [f"{code.root}/UP.PY"]}
    assert unknown == {p3: why, p4: why}
    assert last == f"code search NOT WHOLE: 1 files not searched, first {bad}: every path with no reader is UNKNOWN"
    assert code.out() == "code search: 1 roots, 4 files read in 0.0 s, 1 skipped\n"


def test_extra_code_search_cut_short(code, monkeypatch):
    p1, p2 = code.paths[:2]
    still_clock(monkeypatch, 10.0, 15.0, 17.0)
    s = {**code.s, "code_search_seconds": 5}
    last = "code search CUT SHORT after 7.0 s, 0 files read: every path with no reader so far is UNKNOWN"
    assert td.code_search([p1], s) == ({}, {p1: "search passed 5 s"}, last)
    one = code.root.parent / "code2"
    put(one / "sub" / "long.py", (p1 + " " * 5000).encode())
    monkeypatch.setattr(td, "CODE_MAX_BYTES", 2000)
    still_clock(monkeypatch, 10.0, 11.0, 12.0, 15.0, 16.0)            # the limit passes inside the one file
    last = "code search CUT SHORT after 6.0 s, 0 files read: every path with no reader so far is UNKNOWN"
    assert td.code_search([p1, p2], {"code_roots": [str(one), str(code.root)], "code_search_seconds": 5}) == (
        {p1: [f"{one}/sub/long.py"]}, {p2: "search passed 5 s"}, last)


def test_extra_readers_text_and_file(lab, monkeypatch, capsys):
    found = {"/p": [f"/r{i}" for i in range(7)], "/q": [f"/r{i}" for i in range(5)]}
    assert td.readers_text("/p", found, {}) == "/r0; /r1; /r2; /r3; /r4; +2 more"
    assert td.readers_text("/q", found, {}) == "/r0; /r1; /r2; /r3; /r4"
    assert td.readers_text("/z", found, {}) == "-"
    assert td.readers_text("/p", found, {"/p": "why"}) == "UNKNOWN: why"
    slept = still_clock(monkeypatch, 0.0)
    put(lab.ops / "checks" / f"READERS_{ST}.tsv", b"taken")
    stamps = [ST, ST2]
    monkeypatch.setattr(td, "stamp", lambda: stamps.pop(0))
    td.write_readers(["/z", "/u", "/q", "/q"], {"/q": ["/r0", "/r1"]}, {"/u": "why"})
    assert slept == [0.2]
    assert read_rows(lab.ops / "checks" / f"READERS_{ST2}.tsv") == (
        ["path", "reader"], [["/q", "/r0"], ["/q", "/r1"], ["/u", "UNKNOWN: why"], ["/z", "-"]])
    assert capsys.readouterr().out == (f"readers: 2 found for 1 of 3 paths, 1 UNKNOWN: every one in ops/tidy/checks/READERS_{ST2}.tsv\n")


# ---------- sizes ----------

def test_extra_size_newest(lab, monkeypatch):
    d = lab.drive / "s"
    put(d / "a", b"a" * 5000)
    put(d / "sub" / "b", b"b" * 9000)
    put(d / "gone", b"g")
    old_time(d / "a", "2026-12-03T04:05")
    old_time(d / "sub" / "b")
    real = os.lstat
    blocks = [real(x).st_blocks * 512 for x in (d / "a", d / "sub" / "b")]
    assert min(blocks) > 0

    def lstat(p, *a, **k):
        if str(p).endswith("/gone"):
            raise FileNotFoundError(2, "gone")
        return real(p, *a, **k)

    with monkeypatch.context() as mp:
        mp.setattr(td.os, "lstat", lstat)
        assert td.size_newest(str(d)) == (sum(blocks), 2, "2026-12-03T04:05Z")
    assert td.size_newest(str(d / "a")) == (blocks[0], 1, "2026-12-03T04:05Z")
    (lab.drive / "none").mkdir()
    assert td.size_newest(str(lab.drive / "none")) == (0, 0, "-")


def test_extra_purge_view(lab):
    d, other = lab.drive / "v", lab.drive / "w"
    put(d / "big.bin", b"1" * 9000)
    put(d / "sub" / "note.MD", b"2" * 5000)
    put(d / "edge", b"3" * 4096)
    put(d / "under", b"4" * 4095)
    put(d / "linked_out", b"5" * 12288)
    os.link(d / "linked_out", lab.root / "outside")
    put(other / "x", b"6" * 16384)
    os.link(other / "x", d / "x2")
    (d / "folder_link").symlink_to(other)
    size = {n: os.lstat(d / n).st_blocks * 512 for n in ("big.bin", "sub/note.MD", "edge", "under", "linked_out", "x2", "folder_link")}
    view = td.PurgeView({"keep_small_mb": 0.004096})
    view.add(0, str(d))
    view.add(1, str(other))
    view.add(1, str(d / "missing"))
    per = [size["big.bin"] + size["sub/note.MD"] + size["edge"] + size["x2"], 0]
    assert view.frees(2) == (per, per[0], size["linked_out"], size["under"] + size["folder_link"])
    notes = td.PurgeView({})
    assert (notes.small, notes.notes) == (5e6, False)
    notes.add(0, str(d), True)
    notes.add(1, str(other / "x"))
    assert notes.notes is True
    assert notes.back == size["sub/note.MD"] + size["folder_link"] + size["x2"]
    view.inodes, view.back = {1: [1, 1, 5_000_000, 0], 2: [1, 2, 5_000_000, 0]}, 5_000_000
    assert view.line(1) == ("a purge would free 0.01 GB (0.01 GB stay under another name, 0.01 GB go back as small files)")
    view.notes = True
    assert view.line(1).endswith("0.01 GB go back as notes)")


# ---------- lists ----------

def test_extra_read_tsv_and_yes_rows(lab, monkeypatch):
    p = lab.root / "t.tsv"
    p.write_text("# c\npath\towner\n /a \tme\n/b\n")
    assert td.read_tsv(p, ["path", "owner"], ("keep",)) == [{"path": "/a", "owner": "me", "keep": ""}, {"path": "/b", "owner": "", "keep": ""}]
    assert refusal(td.read_tsv, p, ["path", "said", "by"]) == f"{p} lacks the columns ['said', 'by']"
    lab.yes(["/a", ""], keep="notes")
    put(lab.approved / "YES_note.txt", b"x")
    put(lab.approved / "NO_x.tsv", b"x")
    assert td.yes_rows() == {"/a": {"path": "/a", "owner": "owner", "said_utc": "2026-11-30T12:00Z", "said_by": "owner", "source": "test",
                                    "keep": "notes", "file": YES}}
    monkeypatch.setattr(td, "APPROVED", str(lab.root / "none"))
    assert td.yes_rows() == {}


def test_extra_paths_from(tmp_path):
    f = tmp_path / "list"
    f.write_text("# c\n\n  # d\n/a b\n/c\n/a b\n/x\n", encoding="utf-8")
    assert td.paths_from(["o", "--paths-from", str(f), "/x"]) == ["o", "/x", "/a b", "/c"]
    for rest in (["--paths-from"], ["--paths-from", "--why"]):
        assert refusal(td.paths_from, rest) == "--paths-from needs a file"
    for line in (" /a", "rel", "/a\tb"):
        f.write_text("/ok\n" + line + "\n")
        assert refusal(td.paths_from, ["--paths-from", str(f)]) == f"--paths-from {f} line 2: not one absolute path ({line!r})"
    f.write_text("# only\n")
    assert refusal(td.paths_from, ["--paths-from", str(f)]) == f"--paths-from {f}: no paths in it"
    f.write_bytes(b"/\xff\n")
    assert refusal(td.paths_from, ["--paths-from", str(f)]).startswith(f"--paths-from {f}: cannot read it ('utf-8' codec")
    none = tmp_path / "none"
    assert refusal(td.paths_from, ["--paths-from", str(none)]) == (
        f"--paths-from {none}: cannot read it ([Errno 2] No such file or directory: '{none}')")


def test_extra_screen(lab, capsys):
    few = td.Screen(20)
    few.add("OK a")
    few.close("X")
    assert capsys.readouterr().out == "OK a\n"
    td.Screen(21).close("X")
    assert not (lab.ops / "checks").exists()
    for bad, tail in ((20, ""), (22, ", 2 of them not shown")):
        many = td.Screen(30)
        kinds = itertools.cycle(("REFUSED", "FAILED", "SKIPPED"))
        lines = [f"{next(kinds)} {i}" for i in range(bad)] + ["OK é", "REFUSEDLY x"]
        for x in lines:
            many.add(x)
        assert capsys.readouterr().out == ""
        many.close("NAME")
        assert capsys.readouterr().out.splitlines() == [*lines[:20], f"({bad + 2} lines in all, {bad} refused, failed or skipped{tail}: "
                                                                     f"ops/tidy/checks/NAME_{SN}.txt)"]
        assert (lab.ops / "checks" / f"NAME_{SN}.txt").read_text(encoding="utf-8") == "\n".join(lines) + "\n"


# ---------- check and ask ----------

def test_extra_check(lab):
    d = lab.drive
    put(d / "a", 1)
    f = lab.root / "list"
    f.write_text(f"{d}/a\n{d}/none\n")
    code, out = lab.run("check", "--paths-from", str(f))
    where = f"every answer in ops/tidy/checks/CHECK_{SN}.tsv, the ones it lets go in ops/tidy/checks/CHECK_{SN}_OK.txt"
    assert (code, out.splitlines()) == (1, [f"OK      {d}/a", f"REFUSED {d}/none: does not exist",
                                            f"check: 1 of 2 paths the rules would let go once their owner says yes; {where}"])
    assert read_rows(lab.ops / "checks" / f"CHECK_{SN}.tsv") == (
        ["path", "verdict", "reason"], [[f"{d}/a", "OK", "-"], [f"{d}/none", "REFUSED", "does not exist"]])
    assert (lab.ops / "checks" / f"CHECK_{SN}_OK.txt").read_text() == f"{d}/a\n"
    assert lab.run("check", f"{d}/a")[0] == 0
    code, out = lab.run("check", *[f"{d}/none{i}" for i in range(21)])
    assert code == 1 and f"ops/tidy/checks/CHECK_LINES_{SN}.txt)" in out and len(out.splitlines()) == 22


ASK_COLS = ["path", "gb", "frees_gb", "newest_utc", "files", "why", "in_use", "keep", "readers"]


def test_extra_ask(lab, monkeypatch):
    d = lab.drive
    put(d / "a", 6_000_000)
    put(d / "b" / "open", 10)
    monkeypatch.setattr(td, "size_newest", lambda _p: (5_000_000, 3, "2026-12-01T00:00Z"))
    frees = "a purge would free 0.00 GB (0.00 GB stay under another name, 0.00 GB go back as small files)"
    asked = f"ops/tidy/asks/ASK_seat_{SN}.tsv"
    code, out = lab.run("ask", "seat", "--why", " old work ", f"{d}/a", f"{d}/b")
    assert (code, out) == (0, f"ask: 2 paths, 0.02 GB on disk, {frees}, for seat -> {asked}\n")
    row = [f"{d}/a", "0.01", "0.00", "2026-12-01T00:00Z", "3", "old work", "-", "", "-"]
    assert read_rows(lab.home / asked) == (ASK_COLS, [row, [f"{d}/b", *row[1:]]])
    code, out = lab.run("ask", "seat", "--why", "x", f"{d}/none", f"{d}/a")
    assert (code, out.splitlines()) == (1, [f"REFUSED {d}/none: does not exist (an owner is never asked about it)",
                                            f"ask: 1 paths, 0.01 GB on disk, {frees}, for seat -> {asked}; 1 refused"])
    assert lab.run("ask", "seat", "--why", "x", f"{d}/none")[1].splitlines()[1:] == ["ask: nothing to ask"]
    assert lab.run("ask", "seat", "--why", "x", f"{d}/none")[0] == 1
    for argv, said in ((["a b", "--why", "x"], "the owner is a seat or role name (letters, digits, _)"),
                       (["seat", "--why", " "], "--why says why Tidy thinks these can go"),
                       (["seat", "--keep", "small", "--why", "x"], "--keep takes only notes"),
                       (["seat", f"{d}/a", "--why", "x", "--keep"], "--keep takes only notes")):
        assert lab.run("ask", *argv, f"{d}/a" if argv[-1] != "--keep" else "--dry") == (
            1, f"REFUSED: {said}\ntidy_drive ask: refused, nothing changed\n")


def test_extra_ask_frees_and_in_use(lab, monkeypatch):
    d = lab.drive
    put(d / "a", 10)

    def add(self, i, path, notes):
        self.inodes[path] = [1, 1, 5_000_000, i]
        assert notes is False

    monkeypatch.setattr(td.PurgeView, "add", add)
    lab.settings["named_in"] = [str(lab.root / "reg*")]
    put(lab.root / "reg.md", f"{d}/a \n".encode())
    assert lab.run("ask", "seat", "--why", "x", f"{d}/a")[0] == 0
    (row,) = read_rows(lab.ops / "asks" / f"ASK_seat_{SN}.tsv")[1]
    assert row[2] == "0.01"
    assert row[6] == f"a scheduled job, a runner job, a keep list or a register names it ({lab.root}/reg.md)"


def test_extra_ask_notes(lab, monkeypatch):
    d, root = lab.drive, lab.root / "code"
    still_clock(monkeypatch, 0.0)
    put(d / "a", 10)
    put(d / "b", 10)
    put(root / "r.py", f"{d}/a \n".encode())
    put(root / "locked.py", b"")
    lab.settings["code_roots"] = [str(root)]
    code, out = lab.run("ask", "seat", "--keep", "notes", "--why", "x", f"{d}/a", f"{d}/b")
    assert code == 1 and out.splitlines()[-1].endswith(
        f"go back as notes), for seat -> ops/tidy/asks/ASK_seat_{SN}.tsv; keep = notes: only notes go back; 1 paths have readers or UNKNOWN "
        "(hold will refuse them)")
    rows = read_rows(lab.ops / "asks" / f"ASK_seat_{SN}.tsv")[1]
    assert [r[7:] for r in rows] == [["notes", f"{root}/r.py"], ["notes", "-"]]
    assert read_rows(lab.ops / "checks" / f"READERS_{SN}.tsv")[1] == [[f"{d}/a", f"{root}/r.py"], [f"{d}/b", "-"]]
    (lab.ops / "checks" / f"READERS_{SN}.tsv").unlink()
    assert lab.run("ask", "seat", "--keep", "notes", "--why", "x", f"{d}/b")[0] == 0
    (lab.ops / "checks" / f"READERS_{SN}.tsv").unlink()
    os.chmod(root / "locked.py", 0)
    code, out = lab.run("ask", "seat", "--keep", "notes", "--why", "x", f"{d}/b")
    assert code == 1 and out.splitlines()[-1].startswith("code search NOT WHOLE: 1 files")
    assert td.ask_args(["o", "--why", "t"]) is None
    assert td.ask_args(["o", "/a", "/b", "/c"]) is None
    assert td.ask_args(["o", "/a", "--why", "t", "/b"]) == ("o", "t", ["/a", "/b"], "")
    assert td.ask_args(["o", "/a", "--why", "t", "--keep", "notes", "/b"]) == ("o", "t", ["/a", "/b"], "notes")


# ---------- hold ----------

def test_extra_hold_lines(lab, monkeypatch):
    d = lab.drive
    paths = [d / f"p{i}" for i in range(10)]
    for p in paths:
        put(p, 10)
    monkeypatch.setattr(td, "size_newest", lambda _p: (5_000_000, 3, "2026-12-01T00:00Z"))
    frees = "a purge would free 0.00 GB (0.00 GB stay under another name, 0.00 GB go back as small files)"
    yes = lab.yes(paths)
    assert lab.run("hold", yes, "--dry") == (0, "".join(f"WOULD HOLD {p} (0.01 GB, owner owner)\n" for p in paths)
                                             + f"hold --dry: 10 paths, 0.1 GB would go to {PREFIX}{SN}; {frees}; 0 refused\n")
    lab.settings["hold_hours"] = 7
    assert lab.run("hold", yes) == (0, "".join(f"HELD {p} (0.01 GB, owner owner)\n" for p in paths)
                                    + f"hold: 10 paths, 0.1 GB in {PREFIX}{SN} (restore: tools/tidy_drive.py restore {SN}; purge after 7 h); "
                                      f"{frees}; receipt ops/tidy/receipts/HOLD_{SN}.tsv\n")
    header, rows = read_rows(lab.receipts / f"HOLD_{SN}.tsv")
    assert header == HOLD_COLS
    assert rows == [[str(p), str(lab.held(p, SN)), "5000000", "3", "2026-12-01T00:00Z", "owner", "2026-11-30T12:00Z", "owner", YES, "HELD", ""]
                    for p in paths]
    assert td.held_above("a/b", {"a"}) == "a"
    assert td.held_above("a/b", set()) == td.held_above("/", set()) == ""


def test_extra_hold_refusals(lab, monkeypatch):
    d, root = lab.drive, lab.root / "code"
    still_clock(monkeypatch, 0.0)
    names = ("badkeep", "dev", "good", "noowner", "notes_blind", "notes_read")
    for n in names:
        put(d / n, 10)
    put(root / "r.py", f"{d}/notes_read \n".encode())
    put(root / "shut.py", b"")
    os.chmod(root / "shut.py", 0)
    lab.settings["code_roots"] = [str(root)]
    keep = {"badkeep": "all", "notes_blind": "Notes", "notes_read": "notes", "good": "small"}
    yes = lab.approved / YES
    write_rows(yes, ["path", "owner", "said_utc", "said_by", "source", "keep"],
               [[f"{d}/{n}", "" if n == "noowner" else "owner", "2026-11-30T12:00Z", "owner", "t", keep.get(n, "")] for n in names]
               + [[f"{d}/gone", "owner", "2026-11-30T12:00Z", "owner", "t", ""]])
    real = os.stat

    def stat(p, *a, **k):
        st = real(p, *a, **k)
        return os.stat_result([*st[:2], st[2] + 1, *st[3:]]) if p == f"{d}/dev" else st

    blind_why = f"readers UNKNOWN (cannot read {root}/shut.py: Permission denied (1 not searched))"
    why = {"badkeep": "keep = all is not empty or notes", "dev": f"not on the same drive as {d}", "gone": "does not exist",
           "noowner": "the yes names no owner, time or who said it", "notes_blind": blind_why, "notes_read": f"code names it ({root}/r.py)"}
    tail = " (a hold is a rename, never a copy)"
    lines = [f"REFUSED {d}/{n}: {w}{tail if n == 'dev' else ''}" for n, w in sorted(why.items())]
    cut = f"code search NOT WHOLE: 1 files not searched, first {root}/shut.py: every path with no reader is UNKNOWN"
    with monkeypatch.context() as mp:
        mp.setattr(td.os, "stat", stat)
        code, out = lab.run("hold", str(yes), "--dry")
        assert code == 1 and out.splitlines()[-1] == cut and out.splitlines()[-2].endswith("; 6 refused")
        assert [x for x in out.splitlines() if x.startswith("REFUSED")] == lines
        assert f"WOULD HOLD {d}/good (0.00 GB, owner owner)" in out
        (lab.ops / "checks" / f"READERS_{SN}.tsv").unlink()
        code, out = lab.run("hold", str(yes))
        assert code == 1 and out.splitlines()[-1] == cut and out.splitlines()[-2].endswith(f"receipt ops/tidy/receipts/HOLD_{SN}.tsv; 6 refused")
        assert "go back as notes)" in out
        assert not (lab.receipts / f"REFUSED_{SN}.tsv").exists()
        (lab.receipts / f"HOLD_{SN}.tsv").unlink()
        (lab.ops / "checks" / f"READERS_{SN}.tsv").unlink()
        code, out = lab.run("hold", str(yes))                     # good is gone now: nothing is left to hold
    assert code == 1
    assert out.splitlines()[-2:] == [f"hold: nothing held; 7 refused; the refusals are kept in ops/tidy/receipts/REFUSED_{SN}.tsv", cut]
    why["good"] = "does not exist"
    assert read_rows(lab.receipts / f"REFUSED_{SN}.tsv") == (["path", "reason", "yes_file"], [[f"{d}/{n}", w, YES] for n, w in sorted(why.items())])


def test_extra_hold_takes_only_a_yes_file(lab):
    said = "a hold takes a yes file from approved/tidy/ (YES_*.tsv), written on the owner's side"
    put(lab.root / YES, b"x")
    put(lab.approved / "NO.tsv", b"x")
    for p in (lab.root / YES, lab.approved / "NO.tsv"):
        assert refusal(td.cmd_hold, str(p), lab.settings) == said
    assert refusal(td.drive_hold_root, "/q/x", {"reach": ["/d"]}) == "/q/x: outside the reach"
    assert td.drive_hold_root("/d/in/x", {"reach": ["/d", "/d/in/"]}) == "/d/in"


def test_extra_hold_failed_line(lab, monkeypatch):
    put(lab.drive / "a", 10)

    def rename(*_a, **_k):
        raise PermissionError(1, "Operation not permitted")

    yes = lab.yes([lab.drive / "a"])
    with monkeypatch.context() as mp:
        mp.setattr(td.os, "rename", rename)
        code, out = lab.run("hold", yes)
    assert code == 1 and out.splitlines()[0] == f"FAILED {lab.drive}/a: Operation not permitted" and out.endswith("; 1 refused\n")
    assert out.splitlines()[1].startswith(f"hold: 0 paths, 0.0 GB in {PREFIX}{SN} ")
    (row,) = read_rows(lab.receipts / f"HOLD_{SN}.tsv")[1]
    assert row[9] == "FAILED (Operation not permitted; ls -lOe@ shows the flags and ACLs; nothing changed for this path)"


def test_extra_hold_rows(lab):
    assert refusal(td.hold_rows, ST, lab.settings) == f"no hold receipt ops/tidy/receipts/HOLD_{ST}.tsv"
    d = lab.drive
    lab.plant_hold({d / n: 5 for n in "abcde"})
    p = lab.receipts / f"HOLD_{ST}.tsv"
    header, rows = read_rows(p)
    for r in rows:
        r[9] = "PLANNED"
    write_rows(p, header, rows)
    put(d / "d", 5)                                                  # both are there: not moved
    lab.held(d / "e").unlink()                                       # neither is there
    log = f"path\tstatus\tutc\n{d}/a\tFAILED (x)\t{ST}\n{d}/b\tHELD\tno time\n{d}/c\tHELD\t{ST}\textra\n{d}/d\tHE"
    put(lab.receipts / f"HOLDLOG_{ST}.tsv", log.encode())
    assert td.hold_log(ST) == {f"{d}/a": "FAILED (x)"}
    assert td.hold_log(ST2) == {}
    where, got = td.hold_rows(ST, lab.settings)
    assert where == str(p)
    assert [r["status"] for r in got] == ["FAILED (x)", "HELD", "HELD", "PLANNED", "PLANNED"]
    rows[1][1] = f"{d}/elsewhere"
    rows[1][9] = "HELD"
    write_rows(p, header, rows)
    assert refusal(td.hold_rows, ST, lab.settings) == (
        f"the receipt's row for {d}/b names {d}/elsewhere, which is not where hold puts it: the receipt was changed, so nothing is done")


def test_extra_restore_lines(lab):
    d = lab.drive
    lab.plant_hold({d / "a" / "x": 5, d / "b": 5})
    header, rows = read_rows(lab.receipts / f"HOLD_{ST}.tsv")
    write_rows(lab.receipts / f"HOLD_{ST}.tsv", header, [[str(d / "0"), "", 0, 0, "", "", "", "", "", "FAILED (x)", ""], *rows])
    put(d / "b", 1)
    assert lab.run("restore", ST) == (1, f"REFUSED {d}/b: something is there already\nrestore: 1 paths back from {PREFIX}{ST}; 1 refused\n")
    assert read_rows(lab.receipts / f"RESTORE_{ST}.tsv")[1] == [[f"{d}/a/x", "RESTORED"], [f"{d}/b", "REFUSED"]]
    assert lab.held(d / "b").exists() and not lab.held(d / "a").exists()
    lab.plain_file().write_bytes(b"")
    assert lab.run("restore", ST)[1].splitlines()[0] == (
        f"REFUSED: hold {ST} was purged; only its small files and notes are back in place")


# ---------- release ----------

def test_extra_release(lab, monkeypatch):
    assert lab.run("release") == (0, "release: no release list registered in team.toml [[tidy_drive.release]]\n")
    good = {"seat": "doc", "list": "/l", "roots": ["/r"], "said": "yes"}
    for key, bad in (("seat", "a b"), ("list", "l"), ("roots", []), ("roots", ["r"]), ("said", " ")):
        entry = {**good, key: bad}
        assert refusal(td.release_regs, {"release": [entry]}) == f"a release entry in team.toml needs seat, list, roots and said: {entry}"
    assert td.release_regs({"release": [good]}) == [good]

    d = lab.drive / "rel"
    for n in ("ok/big", "ok/n.md", "late", "before"):
        put(d / n, 6_000_000 if n == "ok/big" else 10)
        old_time(d / n, "2026-12-06T00:00" if n == "late" else "2026-12-05T00:00")
    put(lab.drive / "out", 10)
    lst = d / "list.tsv"
    t = "2026-12-05T00:00Z"
    write_rows(lst, ["path", "time_utc"], [["rel", t], [f"{d}/ok", "5 Dec"], [f"{d}/before", t], [f"{d}/gone", t], [f"{lab.drive}/out", t],
                                           [f"{lst}", t], [f"{d}/late", t], [f"{d}/ok/", t]])
    write_rows(lab.receipts / f"HOLD_{ST}.tsv", HOLD_COLS, [[f"{d}/before", "", 0, 0, "", "", t, "", "", "FAILED (x)", ""]])
    lab.plain_file().write_bytes(b"")
    lab.settings["release"] = [{"seat": "baker", "list": f"{d}/none", "roots": [str(d)], "said": "y"},
                               {"seat": "doc", "list": str(lst), "roots": [str(d)], "said": "y"}]
    said = "a row needs one plain absolute path and its time (YYYY-MM-DDTHH:MM:SSZ)"
    outside = "not inside doc's release roots, or it is or holds the list itself"
    notes = [f"REFUSED rel: {said}", f"REFUSED {d}/ok: {said}", f"SKIPPED {d}/before: already held once for this row ({t})",
             f"SKIPPED {d}/gone: gone", f"REFUSED {lab.drive}/out: {outside}", f"REFUSED {lst}: {outside}",
             f"REFUSED {d}/late: a file in it (2026-12-06T00:00Z) is newer than the row ({t}): changed after doc released it"]
    top = [f"release: baker: no list at {d}/none", *notes,
           f"release: 7 rows refused or skipped, all of them in ops/tidy/checks/RELEASE_ROWS_{SN}.txt"]
    code, out = lab.run("release", "--dry")
    assert code == 1 and out.splitlines()[:9] == top and out.splitlines()[9].startswith(f"WOULD HOLD {d}/ok (")
    assert out.splitlines()[10].startswith("release --dry: 1 paths, ") and out.endswith("; 5 refused\n")
    assert (lab.ops / "checks" / f"RELEASE_ROWS_{SN}.txt").read_text() == "\n".join(notes) + "\n"
    code, out = lab.run("release")
    assert code == 1 and f"restore {SN}; purged without the wait: the owner registered the list); " in out and out.endswith("; 5 refused\n")
    (row,) = read_rows(lab.receipts / f"HOLD_{SN}.tsv")[1]
    assert row[5:] == ["doc", t, f"doc's release list {lst}", "RELEASE_doc.tsv", "HELD", ""]

    fake_run(monkeypatch, tmutil=(0, ""))
    code, out = lab.run("purge")
    assert code == 0 and out.splitlines()[0] == (f"NOW {SN}: 0.0 h old; the owner's word to purge without the wait is on file "
                                                 "(approved/tidy/PURGE_NOW_*.txt, or a release list the owner registered)")
    assert os.listdir(d / "ok") == ["n.md"]
    write_rows(lst, ["path", "time_utc"], [[f"{d}/ok", t]])
    code, out = lab.run("release")
    assert code == 0 and out.splitlines()[-1] == "release: nothing to hold; 0 refused"
    write_rows(lst, ["path", "time_utc"], [["rel", t]])
    code, out = lab.run("release")
    assert code == 1 and out.splitlines()[-1] == "release: nothing to hold; 1 refused"
    write_rows(lst, ["path", "time_utc"], [[f"{d}/late", "2026-12-06T00:00:00Z"]])
    lab.settings["never"] = [f"{d}/late"]
    (lab.receipts / f"HOLD_{SN}.tsv").unlink()
    (lab.receipts / f"PURGE_{SN}.tsv.gz").unlink()
    code, out = lab.run("release")
    assert code == 1 and out.splitlines()[-1] == "release: nothing held; 1 refused"
    assert not list(lab.receipts.glob("REFUSED_*"))


def test_extra_release_folder_with_the_list_and_no_receipts(lab, monkeypatch):
    d = lab.drive / "rel"
    lst = d / "sub" / "list.tsv"
    put(lst, b"")
    write_rows(lst, ["path", "time_utc"], [[f"{d}/sub", "2026-12-05T00:00Z"]])
    lab.settings["release"] = [{"seat": "doc", "list": str(lst), "roots": [str(d)], "said": "y"}]
    monkeypatch.setattr(td, "OPS", str(lab.root / "none"))
    assert td.done_before() == set()
    code, out = lab.run("release")
    assert code == 1 and out.startswith(f"REFUSED {d}/sub: not inside doc's release roots")


# ---------- purge ----------

def test_extra_purge_wait_and_word(lab, monkeypatch):
    calls = fake_run(monkeypatch, tmutil=(0, "com.apple.a\nother\ncom.apple.b\n"))
    monkeypatch.setattr(td, "shutil", types.SimpleNamespace(disk_usage=lambda _p: types.SimpleNamespace(free=50_000_000)))
    young = "20261209T120001Z"
    lab.plant_hold({lab.drive / "a": 6_000_000}, st=young)
    lab.settings["reach"].append("/nowhere/at/all")
    free = f"free on {lab.drive}: 0.1 GB; 2 local Time Machine snapshots may still hold deleted bytes"
    assert lab.run("purge", "--dry") == (0, f"WAIT {young}: 24.0 h old, purge after 24 h\n{free}\npurge --dry: 0.0 GB would be freed\n")
    assert calls == [(["tmutil", "listlocalsnapshots", str(lab.drive)], {"capture_output": True, "text": True, "check": False})]
    put(lab.approved / f"PURGE_NOW_{YES[:-4]}.txt", b"")
    assert td.purge_now(young, {}) is True
    fake_run(monkeypatch, tmutil=(0, ""))
    code, out = lab.run("purge")
    assert code == 0 and out.splitlines()[0].startswith(f"NOW {young}: 24.0 h old; ")
    assert out.splitlines()[-2:] == [f"free on {lab.drive}: 0.1 GB", "purge: 0.0 GB freed"]
    write_rows(lab.receipts / f"HOLD_{ST}.tsv", HOLD_COLS, [["/a", "", 0, 0, "", "", "", "", "", "HELD", ""]])
    assert td.purge_now(ST, {}) is False                              # no yes file named: no word
    put(lab.receipts / f"RESTORE_{ST}.tsv", b"")
    lab.plant_hold({lab.drive / "e": 6_000_000}, st="20261209T120000Z")      # 24 h old to the second
    out = lab.run("purge", "--dry")[1]
    assert ST not in out and "WOULD PURGE 20261209T120000Z: " in out


def test_extra_tally_and_purge_line():
    t = td.Tally()
    assert td.purge_line("S", t, True) == ("WOULD PURGE S: 0.0 GB freed: 0 files deleted, 0 deleted as hard links (0.00 GB stay under their "
                                           "other names), 0 small files and notes put back (0.00 GB), 0 folders made writable, 0 failed")
    for size, status in ((7, "DELETED"), (4_999_993, "PUT_BACK"), (7, "KEPT_IN_HOLD (x)"), (-1, "PUT_BACK"), (-1, "FAILED (x)"),
                         (7, "DELETED (a hard link: x)"), (0, "MADE_WRITABLE (x)"), (0, "MADE_WRITABLE (x)")):
        t.count(size, status)
        t.count(0, status)
    t.freed, t.small_del, t.notes_rows = 50_000_000, 4, 1
    t.linked, t.inodes = {1: 5_000_000, 2: 5_000_000_000}, {2}
    assert td.purge_line("S", t, False) == (
        "PURGED S: 0.1 GB freed: 2 files deleted, 2 deleted as hard links (0.01 GB stay under their other names), 6 small files and notes put "
        "back (0.01 GB), 4 folders made writable, 2 failed; 2 files could not be deleted (see the receipt); keep = notes rows: 4 small files "
        "deleted")


def test_extra_purge_counts(lab):
    """A real purge's own sums: bytes freed, a linked file, small files gone under keep = small, a link that goes back."""
    d = lab.drive / "old"
    lab.plant_hold({d: {"a.bin": b"a" * 9000, "b.bin": b"b" * 5000, "n.MD": b"n", "l.bin": b"l" * 8192}}, keep="small")
    held = lab.held(d)
    os.link(held / "l.bin", lab.root / "other")
    (held / "to_folder").symlink_to(lab.root)
    freed = sum(os.lstat(held / n).st_blocks * 512 for n in ("a.bin", "b.bin"))
    size_l = os.lstat(held / "l.bin").st_blocks * 512
    lab.settings["keep_small_mb"] = 0.005
    s, tally, out = lab.settings, td.Tally(), []
    (row,) = td.hold_rows(ST, s)[1]
    td.purge_row(row, ST, s, 5000.0, True, out, tally)
    key = os.lstat(held / "l.bin")
    assert (tally.freed, tally.small_del, tally.notes_rows) == (freed, 0, 1)
    assert tally.linked == {(key.st_dev, key.st_ino): size_l} and len(tally.inodes) == 2
    assert sorted(out)[0] == [f"{held}/a.bin", f"{d}/a.bin", 9000, "DELETED"] and len(out) == 5
    td.purge_row({**row, "keep": ""}, ST, s, 5001.0, True, [], plain := td.Tally())
    assert (plain.small_del, plain.notes_rows, len(plain.inodes)) == (0, 0, 1)
    td.purge_row(row, ST, s, 5001.0, True, [], small := td.Tally())
    assert small.small_del == 1
    assert lab.run("purge")[0] == 0
    assert sorted(os.listdir(d)) == ["n.MD", "to_folder"] and not lab.hold_dir().exists()


def test_extra_read_only_folders(lab, monkeypatch):
    d = lab.drive / "old"
    lab.plant_hold({d: {"ro/f.bin": 6_000_000}, lab.drive / "two": {}})
    empty = lab.held(lab.drive / "two") / "ro2" / "empty"
    empty.mkdir(parents=True)
    os.chmod(empty.parent, 0o555)
    os.chmod(lab.held(d) / "ro", 0o555)

    def chmod(*_a, **_k):
        raise PermissionError(1, "Operation not permitted")

    with monkeypatch.context() as mp:
        mp.setattr(td.os, "chmod", chmod)
        assert lab.run("purge")[0] == 0
    rows = read_packed(lab.purge_file())[2]
    assert rows == [[f"{d}/ro", "0", "FAILED (could not make it writable: Operation not permitted)"],
                    [f"{d}/ro/f.bin", "6000000", "FAILED (Permission denied; the file stays in the hold)"]]
    assert empty.exists()
    lab.purge_file().unlink()
    assert lab.run("purge")[0] == 0
    assert [r[2] for r in read_packed(lab.purge_file())[2]] == ["MADE_WRITABLE (a read-only folder inside the hold)", "DELETED"]
    assert not lab.hold_dir().exists()


def test_extra_receipt_cannot_be_written(lab, monkeypatch):
    lab.plant_hold({lab.drive / "old": {"a.bin": 6_000_000, "b.bin": 6_000_000}})
    real = td.RowWriter.write

    def write(self, row):
        if row[-1] == "DELETED":
            raise OSError(28, "No space left on device")
        real(self, row)

    with monkeypatch.context() as mp:
        mp.setattr(td.RowWriter, "write", write)
        code, out = lab.run("purge")
    (left,) = os.listdir(lab.held(lab.drive / "old"))
    gone = "a.bin" if left == "b.bin" else "b.bin"
    assert (code, out.splitlines()) == (1, [
        f"RECEIPT NOT WHOLE {ST}: 0 rows read back of 1 written; it stays ops/tidy/receipts/PURGE_{ST}.tsv.gz.part and the hold does not "
        "count as purged",
        f"STOPPED: the purge receipt cannot be written ([Errno 28] No space left on device) at {lab.drive}/old/{gone}: DELETED"])


class Raw(io.BytesIO):
    full = False

    def flush(self):
        if self.full:
            raise OSError(28, "No space left on device")


def test_extra_receipt_end_and_read_back(lab, monkeypatch, capsys):
    raw = Raw()
    receipt = td.PurgeReceipt(raw, ["/h"], td.Tally())
    receipt.append(["/h/x", "/x", 1, "DELETED"])
    raw.full = True
    assert receipt.end() == "cannot write it to its end: [Errno 28] No space left on device"
    raw.full = False
    counted = td.PurgeReceipt(None, [], td.Tally())
    counted.append(["/h/x", "/x", 1, "DELETED"])
    assert (counted.end(), counted.n_rows, counted.tally.deleted) == ("", 0, 1)

    part = lab.part_file()
    stays = f"; it stays ops/tidy/receipts/PURGE_{ST}.tsv.gz.part and the hold does not count as purged\n"
    part.write_bytes(gzip.compress(b"# hold /h\n"))
    assert td.finish_receipt(ST, 0, "") is False
    assert capsys.readouterr().out == f"RECEIPT NOT WHOLE {ST}: cannot read it back: it has no header{stays}"
    assert td.finish_receipt(ST, 0, "why") is False
    assert capsys.readouterr().out == f"RECEIPT NOT WHOLE {ST}: why{stays}"
    part.write_bytes(gzip.compress(b"# hold /h\noriginal\tbytes\tstatus\n#a\t1\tDELETED\n"))
    assert list(td.read_purge_rows(part)) == [["#a", "1", "DELETED"]]
    assert td.finish_receipt(ST, 1, "") is True and lab.purge_file().exists() and not part.exists()

    td.set_aside_killed(ST)
    assert capsys.readouterr().out == ""
    part.write_bytes(b"half")
    put(lab.receipts / f"PURGE_{ST}_KILLED_{ST}.tsv.gz", b"first")
    slept, stamps = still_clock(monkeypatch, 0.0), [ST, ST2]
    monkeypatch.setattr(td, "stamp", lambda: stamps.pop(0))
    td.set_aside_killed(ST)
    assert slept == [0.2] and (lab.receipts / f"PURGE_{ST}_KILLED_{ST2}.tsv.gz").read_bytes() == b"half"
    assert capsys.readouterr().out == (f"KILLED {ST}: an earlier purge was stopped; what it had written is in "
                                       f"ops/tidy/receipts/PURGE_{ST}_KILLED_{ST2}.tsv.gz\n")


def test_extra_receipt_bytes_are_the_same_every_time(lab):
    """The design, 6.7: no time and no name in the gzip header; level 6."""
    raw = io.BytesIO()
    receipt = td.PurgeReceipt(raw, ["/h1", "/h2"], td.Tally())
    receipt.append(["/h1/a\rb", "/a\rb", 1, "DELETED"])
    receipt.append(["/h1/x", "/x", -1, "FAILED"])
    assert receipt.end() == ""
    got = raw.getvalue()
    assert got[:10] == b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\xff" and receipt.n_rows == 2
    assert gzip.decompress(got) == b'# hold /h1\n# hold /h2\noriginal\tbytes\tstatus\n"/a\rb"\t"1"\t"DELETED"\n/x\t-1\tFAILED\n'
    lab.plain_file().write_bytes(b"abc" * 1000)
    assert lab.run("pack-receipts")[0] == 0
    assert lab.purge_file().read_bytes()[:10] == got[:10]


def test_extra_not_whole_in_the_last_line(lab, monkeypatch):
    for st in (ST, ST2):
        lab.plant_hold({lab.drive / st: 6_000_000}, st=st)
    monkeypatch.setattr(td, "finish_receipt", lambda *_a: False)
    code, out = lab.run("purge")
    assert code == 1 and out.splitlines()[-1] == "purge: 0.0 GB freed; 2 receipts not whole"
    monkeypatch.setattr(td, "OPS", str(lab.root / "none"))
    assert td.cmd_purge({}) == 0


# ---------- pack-receipts ----------

def test_extra_pack_lines(lab, monkeypatch):
    def plain(st, n=4):
        write_rows(lab.plain_file(st), OLD_COLS, [["/h/x", "/x", i, "DELETED"] for i in range(n)])
        return lab.plain_file(st).read_bytes()

    none = "0 files packed, 0 bytes before, 0 bytes after; 0 plain files removed beside the same bytes packed"
    raw = plain(ST)
    n = len(raw)
    lab.purge_file().write_bytes(gzip.compress(raw))
    raw2 = plain(ST2, 50)
    assert lab.run("pack-receipts", "--dry") == (0, f"WOULD PACK {ST}: {n} bytes; a .tsv.gz stands beside it, so the two would be compared\n"
                                                    f"WOULD PACK {ST2}: {len(raw2)} bytes\npack-receipts --dry: 2 files, {n + len(raw2)} bytes; "
                                                    "nothing compared, nothing changed\n")
    code, out = lab.run("pack-receipts")
    small = lab.purge_file(ST2).stat().st_size
    assert (code, out.splitlines()) == (0, [
        f"SAME {ST}: its .tsv.gz holds the same bytes, the plain receipt of {n} bytes is gone", f"PACKED {ST2}: {len(raw2)} bytes before, {small} after",
        f"pack-receipts: 1 files packed, {len(raw2)} bytes before, {small} bytes after; 1 plain files removed beside the same bytes packed; "
        "0 refused, 0 failed"])

    def refused(why, st=ST):
        kept = plain(st)
        code, out = lab.run("pack-receipts")
        assert (code, out) == (1, f"REFUSED {st}: {why}; nothing changed for this stamp\npack-receipts: {none}; 1 refused, 0 failed\n")
        assert lab.plain_file(st).read_bytes() == kept and not lab.part_file(st).exists()

    lab.purge_file().write_bytes(gzip.compress(b"other"))
    refused("its .tsv.gz holds other content")
    lab.purge_file().write_bytes(b"none at all")
    refused("its .tsv.gz cannot be unpacked (Not a gzipped file (b'no'))")
    lab.purge_file().unlink()
    with monkeypatch.context() as mp:
        mp.setattr(td, "sha_of", lambda _fh: "x")
        refused("the packed copy does not unpack to the same bytes")

    def broken(_fh):
        raise EOFError("cut")

    with monkeypatch.context() as mp:
        mp.setattr(td, "sha_of", broken)
        refused("the packed copy cannot be unpacked (cut)")

    def fsync(_n):
        raise OSError(28, "No space left on device")

    with monkeypatch.context() as mp:
        mp.setattr(td.os, "fsync", fsync)
        assert lab.run("pack-receipts") == (1, f"FAILED {ST}: [Errno 28] No space left on device; the plain receipt stays\n"
                                               f"pack-receipts: {none}; 0 refused, 1 failed\n")
    assert lab.plain_file().exists() and not lab.part_file().exists()
    monkeypatch.setattr(td, "OPS", str(lab.root / "none"))
    assert td.cmd_pack_receipts() == 0


def test_extra_pieces(monkeypatch):
    monkeypatch.setattr(td, "PIECE_BYTES", 4)
    assert list(td.pieces(io.BytesIO(b"123456789"))) == [b"1234", b"5678", b"9"]


# ---------- report and sandbox ----------

def test_extra_owner_of(lab):
    led = lab.root / "ledger.tsv"
    led.write_text("# c\npath\twriter\n/d/a\tdoc\n/d/a/in\tjob 12\n/d/u\tUNKNOWN\n/d/e\t\n")
    owners = td.ledger_owners({"ledger": str(led)})
    assert owners == {"/d/a": "doc", "/d/a/in": "job 12"}
    assert td.ledger_owners({}) == td.ledger_owners({"ledger": "/none/at/all"}) == {}
    pages = [("/x/SEATS/tidy/p.md", "see a/in here"), ("/x/SEATS/baker/p.md", "/d/a/in"), ("/x/other/p.md", "/d/a/in"),
             ("/x/SEATS/doc/p.md", "a/inner")]
    assert td.owner_of("/d/a", owners, pages) == td.owner_of("/d/a/b", owners) == "doc"
    assert td.owner_of("/d/a/in", owners, pages) == "baker, tidy (its page names it)"
    assert td.owner_of("/d/a/in/x", owners) == "UNKNOWN (ledger: job job 12)"
    assert td.owner_of("/d/ab", owners) == "UNKNOWN"
    assert td.name_pattern("/d/a.b/c/") == (r"/d/a\.b/c/", r"a\.b/c")


def test_extra_report(lab, monkeypatch):
    cols, hist = ["path", "bytes", "level", "newest_utc"], lab.root / "hist"
    hist.mkdir()
    tree = lab.root / "tree.tsv"
    g = 1_000_000_000
    write_rows(tree, cols, [["a/b", 5 * g, 2, "n1"], ["a/c/d", 7 * g, 3, "n2"], ["a", 90 * g, 1, "n"], ["a/b/c/d", 90 * g, 4, "n"],
                            ["a/small", g - 1, 2, "n"], ["a/new", g, 2, "n3"], ["bad", "x", 2, "n"]])
    write_rows(hist / "TREE_D_2026-12-08T0100Z.tsv", cols, [])
    write_rows(hist / "TREE_D_2026-12-09T1200Z.tsv", cols, [["a/b", 2 * g, 2, "o"], ["a/c/d", 6 * g, 3, "o"]])
    write_rows(hist / "TREE_D_2026-12-09T1201Z.tsv", cols, [["a/b", 5 * g, 2, "o"]])
    free = {"/rd": 95 * g, "/re": 100 * g, "/rf": 50_000_000}
    monkeypatch.setattr(td, "shutil", types.SimpleNamespace(
        disk_usage=lambda p: types.SimpleNamespace(free=free[p], total=2000 * g)))
    put(lab.root / "SEATS" / "tidy" / "p.md", b"a/new \n")
    lab.settings.update(trees={"D": str(tree), "E": str(tree), "F": "/none"}, tree_roots={"D": "/rd", "E": "/re", "F": "/rf"},
                        lines_gb={"D": 100, "E": 100}, tree_history=str(hist), named_in=[str(lab.root / "SEATS" / "*" / "*.md")])
    want = ["# Drives, 2026-12-10 12:00Z", "", "## D (/rd): 95.0 GB free of 2000 BELOW ITS LINE of 100 GB", "",
            "Growth since 2026-12-09T1200Z (folders two and three levels down; bytes on disk):", "",
            "| grew GB | now GB | folder | newest file | owner (folder ledger) |", "|---|---|---|---|---|",
            "| 3.0 | 5.0 | /rd/a/b | n1 | UNKNOWN |", "| 1.0 | 7.0 | /rd/a/c/d | n2 | UNKNOWN |",
            "| 1.0 | 1.0 | /rd/a/new | n3 | tidy (its page names it) |", "",
            "## E (/re): 100.0 GB free of 2000 (line 100 GB)", "", f"- no tree to compare (newest {tree}, older than 1 day: 0)", "",
            "## F (/rf): 0.1 GB free of 2000", "", "- no tree to compare (newest /none, older than 1 day: 0)", ""]
    code, out = lab.run("report")
    assert code == 0 and out == "\n".join(want) + f"\nreport: ops/tidy/drives/REPORT_{SN}.md; below the line: D\n"
    assert (lab.ops / "drives" / f"REPORT_{SN}.md").read_text() == "\n".join(want) + "\n"
    assert td.tree_rows(tree)["a/b"] == (5 * g, 2, "n1") and "bad" not in td.tree_rows(tree)
    write_rows(tree, cols, [[f"t/{i:02d}", (i + 2) * g, 2, ""] for i in range(25)])
    lab.settings["lines_gb"] = {}
    out = lab.run("report")[1]
    assert sum(x.startswith("| ") and "/rd/" in x for x in out.splitlines()) == 20
    assert out.endswith(f"report: ops/tidy/drives/REPORT_{SN}.md\n")


def test_extra_sandbox(lab):
    link = lab.drive / "link"
    link.symlink_to("x")
    lab.settings["never"] = [str(lab.home) + "/", str(lab.root), f"{link}/", "/never/a/"]
    lab.settings["reach"].append("/nowhere/at/all")
    out = lab.root / "conf.json"
    assert lab.run("sandbox", str(out)) == (0, f"{lab.drive}\n")
    home = os.path.expanduser("~")
    secrets = [".ssh", ".aws", "Library/Keychains", ".claude", ".claude-b", ".codex", ".config/gh", ".gnupg", ".netrc", "Library/Messages",
               "Library/Mail", "Pictures/Photos Library.photoslibrary"]
    cmd = "python3 tools/tidy_drive.py openfiles"
    assert json.loads(out.read_text()) == {
        "sandbox": {"filesystem": {"denyWrite": ["/never/a/", str(lab.ops / "open")], "denyRead": [f"{home}/{x}" for x in secrets]},
                    "excludedCommands": [cmd]},
        "permissions": {"allow": [f"Bash({cmd})"]}}
