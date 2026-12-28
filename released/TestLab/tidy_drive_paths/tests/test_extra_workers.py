"""T3 extra tests (tester, 2026-12-13): the workers, the shared walk and the errors of one file, run inside this process so that
their lines are counted (ARCHITECTURE.md 6.2 to 6.5). Planted files only."""
import errno
import io
import json
import os
import re
import subprocess
import sys
import threading
import time
from types import SimpleNamespace
from unittest import mock

import pytest
from helpers_tdp import T, kinds, need, search, sha16, write

LOOK = "/zz/drive/lab/look"
NAMES_IT = f"P = '{LOOK}'\n"


def flat(tmp_path, n):
    """n files in one folder, so that the workers are given files and no folder."""
    for i in range(n):
        write(tmp_path / f"m{i:04d}.py", "x = 1\n")


def program(tmp_path, body):
    """A program that stands in for python3, as the worker."""
    fp = write(tmp_path / "bin" / "stand_in", "#!/bin/sh\n" + body)
    os.chmod(fp, 0o755)
    return fp


def walk_of(roots=(), late=lambda: False, **more):
    need()
    return T.CodeWalk([str(r) for r in roots], more, [LOOK], late)


# ---------------- a worker, in this process ----------------

def ask_worker(monkeypatch, capsys, *lines):
    monkeypatch.setattr(sys, "stdin", io.StringIO("".join(json.dumps(x) + "\n" for x in lines)))
    assert T.cmd_search_worker() == 0
    return [json.loads(x) for x in capsys.readouterr().out.splitlines()]


def test_extra_worker_answers_one_line_a_part(tmp_path, monkeypatch, capsys):
    root = str(tmp_path)
    a, _ = write(tmp_path / "a.py", NAMES_IT), write(tmp_path / "sub" / "b.py", "x\n")
    write(tmp_path / "rec.tsv", NAMES_IT)
    write(tmp_path / "out" / "c.py", NAMES_IT)
    write(tmp_path / "n.bin", NAMES_IT)
    os.symlink(tmp_path / "sub", tmp_path / "link")
    facts = {"paths": [LOOK], "reach": [], "size": 2_000_000,
             "walk": walk_of(reader_skip_records=[root + "/rec.tsv"], code_skip_paths=[root + "/out"]).facts()}
    folders, files = ask_worker(monkeypatch, capsys, facts, {"folders": [[root, root]]}, [[root, a], [root, root + "/sub"]])
    assert folders == {"folders": [[root, root + "/sub"]], "files": [[root, a]], "records": 1, "errors": []}
    assert files == [[[[LOOK, "READER", 1, NAMES_IT.strip()]], sha16(a), "", False], None]
    assert ask_worker(monkeypatch, capsys) == []


def test_extra_worker_lists_a_shut_and_a_gone_folder_as_errors(tmp_path):
    shut, gone = str(tmp_path / "shut"), str(tmp_path / "gone")
    os.makedirs(shut)
    os.chmod(shut, 0)
    try:
        got = T.list_part([[str(tmp_path), shut], [str(tmp_path), gone]], {"walk": walk_of().facts(), "paths": [LOOK]})
    finally:
        os.chmod(shut, 0o755)
    assert got == {"folders": [], "files": [], "records": 0,
                   "errors": [f"cannot read {shut}: Permission denied", f"cannot read {gone}: No such file or directory"]}


# ---------------- the shared walk ----------------

def test_extra_share_gives_files_then_folders_and_takes_folders_back():
    files, folders = [("/r", f"/r/{i}.py") for i in range(T.PART_FILES + 1)], [("/r", f"/r/d{i}") for i in range(6)]
    share = T.WalkShare(walk_of(), list(files), list(folders), 3)
    assert share.take() == files[1:]
    part = share.take()                                                # one file left: it waits for more while folders are left
    assert part == {"folders": folders[4:]}
    share.give_back(part)
    assert sorted(share.folders) == folders and share.listing == 0
    while share.folders:
        share.take()
    given = share.listing
    for _ in range(given):
        share.listed({"files": [["/r", "/r/new.py"]], "folders": [], "records": 2, "errors": []})
    assert share.listing == 0 and share.walk.records == 2 * given
    assert share.take() == [files[0]] + [("/r", "/r/new.py")] * given
    assert share.take() is None


def test_extra_share_waits_for_a_folder_still_being_listed():
    share = T.WalkShare(walk_of(), [], [("/r", "/r/d")], 2)
    assert share.take() == {"folders": [("/r", "/r/d")]}
    got = []
    t = threading.Thread(target=lambda: got.append(share.take()), daemon=True)
    t.start()
    t.join(0.3)
    assert t.is_alive() and got == []                                  # nothing to give yet, and the walk is not at its end
    share.listed({"files": [["/r", "/r/d/a.py"]], "folders": [], "records": 0, "errors": []})
    t.join(10)
    assert got == [[("/r", "/r/d/a.py")]]


@pytest.mark.parametrize("how", ["stop", "error"])
def test_extra_share_gives_nothing_after_a_stop_or_an_error(how):
    share = T.WalkShare(walk_of(), [("/r", "/r/a.py")], [("/r", "/r/d")], 2)
    if how == "stop":
        share.stop()
    else:
        share.listed({"files": [], "folders": [], "records": 0, "errors": ["cannot read /r/e: no"]})
    assert share.take() is None


def test_extra_rest_lists_what_no_worker_took(tmp_path):
    root = str(tmp_path)
    a, b = write(tmp_path / "d" / "a.py", "x"), write(tmp_path / "d" / "e" / "b.py", "x")
    share = T.WalkShare(walk_of(), [], [(root, root + "/d")], 2)
    assert sorted(share.rest()) == [(root, a), (root, b)] and share.folders == []
    share = T.WalkShare(walk_of(late=lambda: True), [(root, a)], [(root, root + "/d")], 2)
    assert share.rest() == [(root, a)] and share.walk.stopped is True


# ---------------- workers that fail: UNKNOWN, never NONE ----------------

def test_extra_no_worker_can_start(tmp_path):
    flat(tmp_path, 250)
    for i in range(30):
        write(tmp_path / "sub" / f"s{i}.py", "x = 1\n")
    need()
    with mock.patch.object(sys, "executable", str(tmp_path / "no_such_program")):
        found, unknown, last = search([LOOK], [tmp_path], code_search_workers=2)
    assert found == {} and re.fullmatch(r"cannot read .*/(m|s)\d+\.py: no search worker left \(80 not searched\)", unknown[LOOK])
    assert last.startswith("code search NOT WHOLE: 80 files not searched, first ")


@pytest.mark.parametrize("body,why", [("read a; while read b; do echo '[]'; done\n", "worker ended, exit 0"),
                                      ("read a; read b; echo 'no json'; exit 3\n", "worker ended, exit 3")])
def test_extra_a_wrong_answer_makes_its_files_unread(tmp_path, body, why):
    flat(tmp_path / "code", 300)
    need()
    with mock.patch.object(sys, "executable", program(tmp_path, body)):
        found, unknown, _ = search([LOOK], [tmp_path / "code"], code_search_workers=2)
    assert found == {} and why in unknown[LOOK] and unknown[LOOK].endswith("(100 not searched)")


def test_extra_the_time_limit_ends_workers_that_hang(tmp_path):
    flat(tmp_path / "code", 300)
    fp = write(tmp_path / "code" / "a_reader.py", NAMES_IT)
    need()
    t0 = time.monotonic()
    with mock.patch.object(sys, "executable", program(tmp_path, "exec sleep 60\n")):
        found, unknown, last = search([LOOK, "/zz/other/REST"], [tmp_path / "code"], code_search_workers=2, code_search_seconds=3)
    assert time.monotonic() - t0 < 20
    assert unknown["/zz/other/REST"] == "search passed 3 s" and last.startswith("code search CUT SHORT after ")
    assert found.get(LOOK, [fp]) == [fp]                               # read before the workers started, or not read at all


def test_extra_a_shut_folder_met_by_a_worker_makes_every_path_unknown(tmp_path):
    flat(tmp_path / "a", 220)
    write(tmp_path / "a" / "m0000.py", NAMES_IT)
    shut = tmp_path / "a" / "in" / "shut"
    for i in range(5):
        write(tmp_path / "a" / "in" / f"d{i}" / "x.py", "x\n")
    os.makedirs(shut)
    os.chmod(shut, 0)
    try:
        found, unknown, _ = search([LOOK], [tmp_path / "a"], code_search_workers=2)
    finally:
        os.chmod(shut, 0o755)
    assert (found, unknown) == ({}, {LOOK: f"cannot read {shut}: Permission denied"})


def test_extra_many_roots_are_handed_to_the_workers(tmp_path):
    flat(tmp_path / "a", 220)
    b = write(tmp_path / "b" / "deep" / "b.py", NAMES_IT)
    c = write(tmp_path / "c" / "c.py", NAMES_IT)
    write(tmp_path / "out" / "d.py", NAMES_IT)
    roots = [tmp_path / x for x in ("a", "b", "out", "c")]
    assert kinds([LOOK], roots, code_skip_paths=[str(tmp_path / "out")]) == {(LOOK, b): ("READER", 1), (LOOK, c): ("READER", 1)}
    _, unknown, _ = search([LOOK], [tmp_path / "a", tmp_path / "gone", tmp_path / "c"])
    assert unknown == {LOOK: f"cannot read {tmp_path}/gone: no such folder"}


def test_extra_end_worker_kills_one_that_stays():
    need()
    calls = []

    def wait(timeout=None):
        calls.append(timeout)
        if timeout:
            raise subprocess.TimeoutExpired("w", timeout)

    def broken():
        raise BrokenPipeError
    proc = SimpleNamespace(stdin=SimpleNamespace(close=broken), wait=wait, kill=lambda: calls.append("kill"),
                           stdout=SimpleNamespace(close=lambda: calls.append("closed")), returncode=-9)
    assert T.end_worker(proc) == -9 and calls == [5, "kill", None, "closed"]


def test_extra_a_worker_without_pipes_takes_no_file():
    need()
    proc = mock.MagicMock(returncode=0)
    proc.stdin.__bool__.return_value = False
    share, answers = T.WalkShare(walk_of(), [("/r", "/r/a.py")], [], 1), T.SearchAnswers([LOOK])
    with mock.patch.object(T.subprocess, "Popen", return_value=proc):
        T.run_worker({}, share, answers, [])
    assert share.files == [("/r", "/r/a.py")] and answers.unread == {}


# ---------------- the errors of one file ----------------

def one_file(fp, size=2_000_000, late=lambda: False):
    need()
    return T.search_file(T.PathFinder([LOOK], []), os.path.dirname(fp), fp, size, late)


def test_extra_a_file_that_changes_while_it_is_read(tmp_path):
    fp = write(tmp_path / "a.py", NAMES_IT + "F = BASE + '/look'\n")
    row, real, seen = [LOOK, "READER", 1, NAMES_IT.strip()], os.fstat, []
    assert one_file(fp) == [[row], sha16(fp), "", False]

    def fstat(fd):
        st = real(fd)
        seen.append(1)
        return SimpleNamespace(st_size=st.st_size + len(seen), st_mtime_ns=st.st_mtime_ns, st_ctime_ns=st.st_ctime_ns)
    with mock.patch.object(os, "fstat", fstat):
        assert one_file(fp) == [[row], "", "changed while it was read", False]


def test_extra_the_limit_or_an_error_between_two_windows_keeps_the_reader(tmp_path):
    fp = write(tmp_path / "a.py", NAMES_IT + "# filler\n" * 3000)
    row = [LOOK, "READER", 1, NAMES_IT.strip()]
    assert one_file(fp, 5000, lambda: True) == [[row], "", "", True]
    real_open = open

    class Breaks:
        """An open file whose second piece cannot be read."""

        def __init__(self, *a):
            self.fh, self.n = real_open(*a), 0

        def __enter__(self):
            return self

        def __exit__(self, *_a):
            self.fh.close()

        def fileno(self):
            return self.fh.fileno()

        def read(self, n):
            self.n += 1
            if self.n == 2:
                raise OSError(errno.EIO, "Input/output error")
            return self.fh.read(n)
    with mock.patch.object(T, "open", Breaks, create=True):
        assert one_file(fp, 5000) == [[row], "", "Input/output error", False]


# ---------------- the READERS file and the settled rows ----------------

def named(kind, line, sha):
    r = T.Named("/r/d.py")
    r.kind, r.line, r.text, r.sha16 = kind, line, "t", sha
    return r


def test_extra_readers_file_of_plain_and_named_readers(tmp_path, monkeypatch, capsys):
    need()
    monkeypatch.setattr(T, "OPS", str(tmp_path / "ops" / "tidy"))
    monkeypatch.setattr(T, "LAB", str(tmp_path))
    os.makedirs(tmp_path / "ops" / "tidy" / "checks")
    stamps, slept = iter(["S1", "S1", "S2"]), []
    monkeypatch.setattr(T, "stamp", lambda t=None: next(stamps))
    monkeypatch.setattr(T, "time", SimpleNamespace(sleep=slept.append))
    T.write_readers(["/q", "/p", "/u", "/p"], {"/p": [named("UNSURE", 3, "ab"), "/r/a.py"]}, {"/u": "w"})
    assert capsys.readouterr().out == "readers: 2 found for 1 of 3 paths, 1 UNKNOWN: every one in ops/tidy/checks/READERS_S1.tsv\n"
    with open(tmp_path / "ops" / "tidy" / "checks" / "READERS_S1.tsv", encoding="utf-8") as fh:
        assert fh.read() == ("path\treader\tkind\tline\ttext\tsha16\n/p\t/r/a.py\tREADER\t\t\t\n/p\t/r/d.py\tUNSURE\t3\tt\tab\n"
                             "/q\t-\tNONE\t\t\t\n/u\tUNKNOWN: w\tUNKNOWN\t\t\t\n")
    T.write_readers(["/q"], {}, {})
    assert slept == [0.2] and sorted(os.listdir(tmp_path / "ops" / "tidy" / "checks")) == ["READERS_S1.tsv", "READERS_S2.tsv"]


def test_extra_unsettled_words(tmp_path, monkeypatch):
    need()
    monkeypatch.setattr(T, "OPS", str(tmp_path))
    seen, r = "READERS_20261213T064447Z.tsv", named("UNSURE", 3, "ab")
    fp = write(tmp_path / "checks" / seen, "path\treader\tkind\tline\ttext\tsha16\n/p\t/r/d.py\tUNSURE\t3\tt\tab\n")
    assert T.unsettled("/p", [r], seen) == "" and T.unsettled("/p", [r], "") == "UNSURE: /r/d.py"
    assert T.unsettled("/p", [named("UNSURE", 3, "")], seen) == "/r/d.py changed after it was settled"
    assert T.unsettled("/q", [r], seen) == "UNSURE: /r/d.py"
    write(fp, b"path\treader\n\xff\xfe\n")
    assert T.unsettled("/p", [r], seen).startswith(f"UNSURE: /r/d.py (unsure_seen {seen} cannot be read: ")
