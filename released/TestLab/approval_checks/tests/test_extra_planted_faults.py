"""approval_checks T3: the planted faults that no other test caught.

The child process is stood in for here, so these tests also run in the keeper's copy with planted faults, where a real
child cannot start. The real child is covered by test_later.py and test_extra_child.py.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import approval_checks
import helpers_ac as H
import later
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import test_extra_child
from approval_parts import CANNOT, FAIL, Line, Outcome, Settings

site, cut = test_extra_child.site, test_extra_child.cut

NOON = H.day_s("2026-03-10") + 43200
KNOWN = Settings("2026-02-02", 7, 5.0, 0.75, 9.0, 0.5, 0.75, 0.05, 4, Path("/r/onefmt_open.py"), Path("/p"))


# ---------- the child, stood in for ----------

class Child:
    """In place of subprocess.run: keeps the call, writes what a child writes, and ends as told."""

    def __init__(self, row, code=0, late=False):
        self.row, self.code, self.late = row, code, late

    def __call__(self, call, **more):
        self.call, self.more, self.folder = call, more, Path(more["cwd"])
        self.there = self.folder.is_dir()
        self.bases = {}
        for path in (self.folder / "bases").iterdir():
            names = ["t", "known_t"] if path.name == "b.parquet" else ["t"]
            with pq.ParquetFile(path) as f:
                self.bases[path.name] = f.read(columns=names).to_pylist()
        notes = [["mark", ""], ["open", "/x"]]
        (self.folder / "opened").write_text("".join(json.dumps(x) + "\n" for x in notes), encoding="utf-8")
        if self.row is not None:
            pq.write_table(pa.Table.from_pylist([self.row]), self.folder / "answer.parquet")
        if self.late:
            raise subprocess.TimeoutExpired(call, more["timeout"])
        return subprocess.CompletedProcess(call, self.code)


def run(monkeypatch, tmp_path, child):
    """One moment at noon, with two bases, through the stand-in."""
    monkeypatch.setattr(later.subprocess, "run", child)
    rule = H.put(tmp_path / "rules" / "pick.py", "x = 1\n")
    times = [NOON - 2, NOON - 1, NOON, NOON + 1]
    bases = [later.Base("a.parquet", pa.table({"t": times}), "t"),
             later.Base("b.parquet", pa.table({"t": [1, 1, 1, 1], "known_t": times}), "known_t")]
    moment = later.Moment("AAA", NOON, {"coin": "AAA", "t": NOON, "picked": True})
    return rule, moment, later.run_child(rule, moment, bases, Path("/reader/onefmt_open.py"))


def test_extra_stand_in_child_call(monkeypatch, tmp_path):
    """The whole call of a child: the program, the folder, the environment, the limit, and no channel to the outside."""
    child = Child({"picked": True, "n": 1.5})
    rule, _, _ = run(monkeypatch, tmp_path, child)
    folder = child.folder
    assert child.there and folder.name.startswith("approval_") and folder == Path(os.path.realpath(folder))
    assert child.call == [sys.executable, "-B", str(rule), "--coin", "AAA", "--t", str(NOON), "--bases",
                          str(folder / "bases"), "--out", str(folder / "answer.parquet")]
    assert set(child.more) == {"cwd", "env", "timeout", "stdin", "stdout", "stderr", "check"}
    assert child.more["cwd"] == folder and child.more["timeout"] == 600 and child.more["check"] is False
    assert [child.more[x] for x in ("stdin", "stdout", "stderr")] == [subprocess.DEVNULL] * 3
    env = child.more["env"]
    assert env["LAB_RULE_FOLDER"] == os.path.realpath(tmp_path / "rules")
    assert (env["LAB_CUT_S"], env["LAB_READER_PATH"]) == (str(NOON), "/reader/onefmt_open.py")
    assert (env["LAB_OPENED_LIST"], env["TMPDIR"]) == (str(folder / "opened"), str(folder))
    assert env["PYTHONPATH"].split(os.pathsep)[0] == str(later.CHILD)


def test_extra_stand_in_child_bases(monkeypatch, tmp_path):
    """Only the rows known before the moment: known_t where there is one, else t; the moment's own second is later."""
    child = Child({"picked": True})
    run(monkeypatch, tmp_path, child)
    assert child.bases == {"a.parquet": [{"t": NOON - 2}, {"t": NOON - 1}],
                           "b.parquet": [{"t": 1, "known_t": NOON - 2}, {"t": 1, "known_t": NOON - 1}]}


def test_extra_stand_in_child_answer(monkeypatch, tmp_path):
    child = Child({"picked": True, "n": 1.5})
    _, moment, got = run(monkeypatch, tmp_path, child)
    assert (got.moment, got.row, got.folder) == (moment, {"picked": True, "n": 1.5}, child.folder)
    assert got.notes == [["mark", ""], ["open", "/x"]]
    assert not child.folder.exists()


@pytest.mark.parametrize(("child", "why"), [
    (Child({"picked": True}, code=4), "exit 4"), (Child({"picked": True}, code=-9), "exit -9"), (Child(None), "exit 0"),
    (Child({"n": 1.0}), "no picked in its row"), (Child({"picked": True}, late=True), "over 600 s")])
def test_extra_stand_in_child_with_no_answer(monkeypatch, tmp_path, child, why):
    _, _, got = run(monkeypatch, tmp_path, child)
    assert (got.row, got.why) == (None, why)


# ---------- the lines ----------

def test_extra_same_line_counts_the_moments_that_agree(tmp_path):
    """1 of 4 moments differs: 75 %; 3 of 4: 25 %; all: 0 %."""
    for odd, want in ((1, 75.0), (3, 25.0), (4, 0.0)):
        answers = [later.Answer(later.Moment("AAA", i, {"n": 1.0}), {"n": 2.0 if i < odd else 1.0}, "", [], tmp_path)
                   for i in range(4)]
        assert later.same_line(answers, []) == Line(
            "same", want, 100.0, FAIL, f"{odd} of 4 moments differ, the first AAA 0 in n")


@pytest.mark.parametrize("concept", [False, True])
def test_extra_clocks_that_cannot_be_told_keep_their_limits(tmp_path, concept):
    """Each line of the receipt holds the limit of the settings, though it is not judged."""
    row = {"clock": 0, "coin": "AAA", "t": NOON, "day": "2026-03-10", "r": 1.0, "oldest_reading_s": 1.0,
           "oldest_reading": "x", **({"third": 1} if concept else {})}
    found = approval_checks.check_clocks(H.plant(tmp_path / "clocks.parquet", [row]), KNOWN)
    want = ({"third first half": 0.0, "third second half": 0.0} if concept else
            {"a first half": 0.0, "a second half": 0.0, "b": 9.0, "c": 0.75})
    assert found.lines == [Line(n, None, x, CANNOT) for n, x in want.items()] and found.why


def test_extra_printed_lines_show_value_and_limit():
    found = Outcome([Line("b", 8.0, 9.0, FAIL, "too few"), Line("c", 0.8, 0.75, "PASS", "kept quiet"),
                     Line("d", None, 0.5, FAIL)], [], ["said"])
    assert approval_checks.printed(found) == ["b: 8 (limit 9) FAIL: too few", "c: 0.8 (limit 0.75) PASS",
                                              "d: none (limit 0.5) FAIL", "said", "FAIL (b, d)"]


# ---------- the cut reader ----------

def test_extra_a_folder_with_a_name_of_one_letter_is_the_readers(monkeypatch, cut, site):
    """Only the root itself is never taken as a folder of the reader."""
    real = os.path.isdir
    monkeypatch.setattr(os.path, "isdir", lambda p: p in ("/q", "/") or real(p))
    cut(text=H.READER + '\nSHORT = "/q"\nTOP = "/"\n')
    folders = {text for kind, text in site.lines() if kind == "folder"}
    assert "/q" in folders and "/" not in folders
