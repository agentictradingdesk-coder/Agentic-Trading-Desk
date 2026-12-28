"""T2 tests of tidy_drive_holes (tester, 2026-12-11), from ASK.md (request, design, ruling 1), SCOPE.md, answers.toml,
decisions.toml and ARCHITECTURE.md sections 3, 5.4 and 7.2.

The planted lab and the in-process runner are those of the edition before (testlab/tools/tidy_drive_readers/tests, loaded
here as R; the lab itself is R.P.Lab). Nothing here touches a real drive: every folder is a planted copy, and the real
files (a yes file, a hold receipt, the lab's own tools folder) are only read.
"""
import contextlib
import errno
import importlib.util
import inspect
import io
import itertools
import os
import re
import tempfile
import time
import tracemalloc
from unittest import mock

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

try:
    import tidy_drive as T
except ModuleNotFoundError:
    T = None

REAL_YES = "${HOME_DIR}/dev/AI_Trading_Team/approved/tidy/YES_owner_20261209T174835Z.tsv"
REAL_HOLD = "${HOME_DIR}/dev/AI_Trading_Team/ops/tidy/receipts/HOLD_20261209T174835Z.tsv"
REAL_TOOLS = "${HOME_DIR}/dev/AI_Trading_Team/tools"
LIMIT = 2_000_000                     # ASK.md, Job: a code file larger than this was passed over
NAME = "ABC_CACHE"
NO_CODE = "UNKNOWN: no code searched for this path"      # ruling 1


def find_readers():
    """The home of tidy_drive_readers, looked for from this file upwards (a copy of the tests finds it too)."""
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        p = os.path.join(d, "testlab", "tools", "tidy_drive_readers")
        if os.path.isdir(p):
            return p
        d = os.path.dirname(d)
    raise AssertionError("testlab/tools/tidy_drive_readers not found above this file")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R = load(os.path.join(find_readers(), "tests", "test_tidy_drive_readers.py"), "readers_edition_tests")
OLD = load(os.path.join(find_readers(), "src", "tidy_drive.py"), "readers_edition_tidy_drive")
P = R.P


# ---------------- helpers ----------------

def set_roots(lab, *roots):
    lab.toml_lines = [x for x in lab.toml_lines if not x.startswith("code_roots")]
    lab.toml_lines.append("code_roots = [" + ", ".join(f'"{r}"' for r in roots) + "]")
    lab.write_toml()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(text if isinstance(text, bytes) else text.encode("utf-8", "surrogateescape"))
    return str(path)


def quiet(lab):
    """A code file outside every asked path that names none of them."""
    return R.program(lab, "quiet_code.py", "x = 1\n")


def search(paths, roots, **more):
    """code_search's three answers, called as ARCHITECTURE.md 7.2 says."""
    R.need()
    with contextlib.redirect_stdout(io.StringIO()):
        return T.code_search(list(paths), dict({"code_roots": [str(r) for r in roots]}, **more))


def whole_text_readers(paths, file):
    """The paths the file names when its whole text is searched at once, by the edition before."""
    with open(file, errors="replace") as fh:
        return OLD.NameFinder(list(paths)).named_in(fh.read())


def cannot_read(file, n=1, error="Permission denied"):
    """The pattern of the first new reason (answers.toml output_row)."""
    return re.escape(f"cannot read {file}: ") + ".*" + re.escape(error) + ".*" + re.escape(f" ({n} not searched)")


def not_whole(file, n=1):
    return f"code search NOT WHOLE: {n} files not searched, first {file}: every path with no reader is UNKNOWN"


def check_cell(lab, path, pattern):
    """The same UNKNOWN answer in the newest ASK file and the newest READERS file."""
    cell = R.asked(lab)[path]["readers"]
    assert re.fullmatch("UNKNOWN: " + pattern, cell), cell
    assert [r for p, r in R.readers_rows(lab) if p == path] == [cell]
    return cell


def check_refused_unknown(lab, run, path, reason):
    """hold's refusal of the path and its READERS row hold the same reason; the folder is where it was."""
    got = P.refused_lines(run.stdout, path + ":", "readers UNKNOWN (")
    assert len(got) == 1 and f"readers UNKNOWN ({reason})" in got[0], run.stdout
    assert (path, "UNKNOWN: " + reason) in R.readers_rows(lab)
    assert run.returncode == 1 and os.path.isdir(path)


def big_text(body, size, at):
    """A text of exactly size characters (all one byte) with body at place at."""
    assert at + len(body) <= size
    line = "# filler line of a large program, no name here 0123456789\n"
    fill = line * (size // len(line) + 2)
    return fill[:max(at - 1, 0)] + "\n" * (at > 0) + body + fill[:size - at - len(body)]


# ---------------- known answers: example 1, a large code file ----------------

@pytest.mark.parametrize("where", ["start", "middle", "end"])
def test_known_example1_large_program_is_the_one_reader(where):
    with R.planted() as lab:
        path = R.folder(lab, "base", NAME)
        size = LIMIT + 1                                                    # example 1: 2,000,001 bytes
        at = {"start": 0, "middle": 1_000_000, "end": size - len(path)}[where]
        fp = write(os.path.join(lab.code, "large.py"), big_text(path, size, at))
        assert os.path.getsize(fp) == 2_000_001
        a = R.ask(lab, path)
        assert a.returncode == 1 and "NOT WHOLE" not in a.stdout
        assert R.asked(lab)[path]["readers"] == fp
        assert R.readers_rows(lab) == [(path, fp)]
        m = P.SEARCH_LINE.search(a.stdout)
        assert m and m.group(2) == "1" and m.group(4) == "0"
        h = lab.run("hold", R.yes_notes(lab, path))
        assert h.returncode == 1 and lab.holds() == [] and os.path.isdir(path)
        got = P.refused_lines(h.stdout, path, "code names it (")
        assert len(got) == 1 and fp in got[0]


def test_known_large_program_that_names_nothing_keeps_the_dash():
    with R.planted() as lab:
        path = R.folder(lab, "base", NAME)
        write(os.path.join(lab.code, "large.py"), big_text("'/ABC_CACHE2'", LIMIT + 1, 1_999_985))
        assert R.ask(lab, path).returncode == 0
        assert R.readers_rows(lab) == [(path, "-")] and R.asked(lab)[path]["readers"] == "-"
        h = lab.run("hold", R.yes_notes(lab, path))
        assert h.returncode == 0 and len(lab.holds()) == 1


def test_known_a_name_across_the_real_piece_edge(tmp_path):
    """The 2,000,000 edge falls before, inside and right after the name: a reader; a longer name never is one."""
    path = "/zz/base/ABC_CACHE"
    want = set()
    for back in (0, 1, 9, len(path) - 1, len(path), len(path) + 1):
        want.add(write(tmp_path / f"hit{back}.py", big_text(path + "\n", LIMIT + 200, LIMIT - back)))
        write(tmp_path / f"miss{back}.py", big_text(path + "2\n", LIMIT + 200, LIMIT - back))
    found, unknown, last = search([path], [tmp_path])
    assert found == {path: sorted(want)} and unknown == {} and last == ""


def test_known_third_piece_is_read_too(tmp_path):
    path = "/zz/base/ABC_CACHE"
    fp = write(tmp_path / "three.py", big_text("'/ABC_CACHE'", 2 * LIMIT + 100, 2 * LIMIT - 5))
    assert search([path], [tmp_path])[0] == {path: [fp]}


@pytest.mark.parametrize("size", [300, LIMIT + 500])
def test_known_binary_file_with_a_code_ending_is_searched(tmp_path, size):
    """Meanings decided 2: searched as any other, small or large."""
    path = "/zz/base/ABC_CACHE"
    body = b"\x00\xff\xfe\x80'/ABC_CACHE'\x00"
    fp = write(tmp_path / "pickle.json", (b"\x00\x81\xfe\xff\n" * size)[:size - len(body)] + body)
    write(tmp_path / "other.bin", body)                                      # not a code ending: not searched
    assert search([path], [tmp_path]) == ({path: [fp]}, {}, "")


# every form the edition before calls a reader or not, with the cut at every place of it
LONG = "W" * 200
HIT = ["/zz/base/ABC_CACHE", "base/ABC_CACHE/f.npy", "'ABC_CACHE'", '"/ABC_CACHE"', "}/ABC_CACHE", "$B/ABC_CACHE", "../ABC_CACHE",
       "$" + LONG + "/ABC_CACHE", "$b_2/ABC_CACHE:", "'ABC_CACHEé"]
MISS = ["/zz/base/ABC_CACHE2", "base/ABC_CACHE_OLD", "'ABC_CACHE.txt'", "'ABC_CACHE-x'", "ABC_CACHE", "$/ABC_CACHE", "'x/ABC_CACHE",
        LONG + "/ABC_CACHE", "$é" + LONG + "/ABC_CACHE", "$-" + LONG + "/ABC_CACHE", "base/ABC_CACHEé", "'MY_ABC_CACHE'"]


@pytest.mark.parametrize("tail", ["", "\n" + "z" * 150])
def test_known_every_cut_place_gives_the_whole_texts_answer(tmp_path, tail):
    """Any size limit (design, Generic): with a limit of 60 the edge falls at every place of every form."""
    R.need()
    path = "/zz/base/ABC_CACHE"
    want = set()
    for (i, form), k in itertools.product(enumerate(HIT + MISS), range(0, 121, 1)):
        fp = write(tmp_path / f"d{i}" / f"k{k}.py", "z" * k + " " + form + tail)
        if form in HIT:
            want.add(fp)
        assert (whole_text_readers([path], fp) == {path}) == (form in HIT), form     # the two lists are right
    with mock.patch.object(T, "CODE_MAX_BYTES", 60):
        found, unknown, _ = search([path], [tmp_path])
    got = set(found.get(path, []))
    assert (sorted(want - got)[:5], sorted(got - want)[:5]) == ([], [])
    assert unknown == {}


# ---------------- known answers: example 2, whose files are left out for whom ----------------

def plant_example2(lab, *inside):
    """The only code root's parent (a yes row), ABC_CACHE (a yes row; inside the parent with inside) and its reader."""
    parent = os.path.join(lab.drv, "progs")
    path = R.folder(lab, *inside, "base", NAME)
    fp = write(os.path.join(parent, "code", "p.py"), "C = BASE + '/ABC_CACHE'\n")
    set_roots(lab, os.path.join(parent, "code"))
    return parent, path, fp


@pytest.mark.parametrize("inside", [(), ("progs",)])
@pytest.mark.parametrize("dry", [(), ("--dry",)])
def test_known_example2_hold_refuses_both_rows(inside, dry):
    with R.planted() as lab:
        parent, path, fp = plant_example2(lab, *inside)
        h = lab.run("hold", R.yes_notes(lab, parent, path), *dry)
        assert h.returncode == 1 and lab.holds() == []
        check_refused_unknown(lab, h, parent, "no code searched for this path")
        got = P.refused_lines(h.stdout, path + ":", "code names it (")
        assert len(got) == 1 and fp in got[0]
        assert R.readers_rows(lab) == sorted([(parent, NO_CODE), (path, fp)])
        assert P.SEARCH_LINE.search(h.stdout).group(2) == "1"              # never 0 files read


def test_known_example2_ask_says_the_same():
    with R.planted() as lab:
        parent, path, fp = plant_example2(lab)
        a = R.ask(lab, parent, path)
        assert a.returncode == 1
        assert R.asked(lab)[parent]["readers"] == NO_CODE and R.asked(lab)[path]["readers"] == fp
        assert R.readers_rows(lab) == sorted([(parent, NO_CODE), (path, fp)])
        assert "2 paths have readers or UNKNOWN (hold will refuse them)" in a.stdout


@pytest.mark.parametrize("which", ["parent", "root"])
def test_known_path_that_holds_every_code_root_alone_is_unknown(which):
    with R.planted() as lab:
        parent, _, _ = plant_example2(lab)
        p = parent if which == "parent" else os.path.join(parent, "code")
        assert R.ask(lab, p).returncode == 1
        assert R.readers_rows(lab) == [(p, NO_CODE)] and R.asked(lab)[p]["readers"] == NO_CODE
        check_refused_unknown(lab, lab.run("hold", R.yes_notes(lab, p)), p, "no code searched for this path")
        assert lab.holds() == []


def test_known_one_code_file_outside_keeps_the_dash():
    """Ruling 1: at least 1 code file outside the path was read and none names it."""
    with R.planted() as lab:
        parent, path, fp = plant_example2(lab)
        quiet(lab)
        set_roots(lab, os.path.join(parent, "code"), lab.code)
        a = R.ask(lab, parent, path)
        assert a.returncode == 1
        assert R.readers_rows(lab) == sorted([(parent, "-"), (path, fp)])
        h = lab.run("hold", R.yes_notes(lab, parent, path))
        assert [r["path"] for r in lab.hold_rows()] == [parent]
        assert len(P.refused_lines(h.stdout, path + ":", "code names it (")) == 1


def test_known_own_file_is_left_out_for_its_path_alone(tmp_path):
    a, b, c = (str(tmp_path / x) for x in ("AAA", "BBB", "BBB2"))
    fa = write(os.path.join(a, "in_a.py"), "'AAA' 'BBB' 'BBB2'\n")
    fb = write(os.path.join(b, "sub", "in_b.py"), "'AAA' 'BBB' 'BBB2'\n")
    fc = write(os.path.join(c, "in_c.py"), "'AAA' 'BBB' 'BBB2'\n")
    found, unknown, last = search([a, b, c], [tmp_path])
    assert found == {a: sorted([fb, fc]), b: sorted([fa, fc]), c: sorted([fa, fb])} and unknown == {} and last == ""


def test_known_nested_paths_each_leave_out_their_own(tmp_path):
    outer, inner = str(tmp_path / "AAA"), str(tmp_path / "AAA" / "BBB")
    between = write(os.path.join(outer, "between.py"), "'AAA' 'BBB'\n")       # own of outer, a reader of inner
    write(os.path.join(inner, "deep.py"), "'AAA' 'BBB'\n")                    # own of both
    assert search([outer, inner], [tmp_path]) == ({inner: [between]}, {outer: NO_CODE[9:]}, "")


def test_known_a_path_that_is_a_code_file_is_not_its_own_reader(tmp_path):
    me, other = str(tmp_path / "tool_x.py"), str(tmp_path / "tool_y.py")
    write(me, "'tool_x.py' 'tool_y.py'\n")
    assert search([me], [tmp_path]) == ({}, {me: NO_CODE[9:]}, "")
    write(other, "x = 1\n")
    assert search([me], [tmp_path]) == ({}, {}, "")
    assert search([me, other], [tmp_path]) == ({other: [me]}, {}, "")


@pytest.mark.parametrize("what", ["empty", "no_code_ending", "only_skipped", "only_a_link"])
def test_known_a_root_with_no_code_file_read_is_unknown(tmp_path, what):
    path, root = "/zz/base/ABC_CACHE", tmp_path / "root"
    os.makedirs(root)
    if what == "no_code_ending":
        write(root / "x.bin", "'ABC_CACHE'")
    if what == "only_skipped":
        write(root / "node_modules" / "x.py", "'ABC_CACHE'")
    if what == "only_a_link":
        os.symlink(write(tmp_path / "away.py", "'ABC_CACHE'"), root / "x.py")
    assert search([path], [root]) == ({}, {path: NO_CODE[9:]}, "")


# ---------------- planted: a file that cannot be read ----------------

@pytest.mark.parametrize("size", [0, LIMIT + 1])
def test_planted_example3_unreadable_reader_is_unknown_and_refused(size):
    with R.planted() as lab:
        path = R.folder(lab, "base", NAME)
        fp = R.program(lab, "shut.py", big_text(path, size, 5) if size else path + "\n")
        os.chmod(fp, 0)
        a = R.ask(lab, path)
        assert a.returncode == 1 and P.SEARCH_LINE.search(a.stdout).group(4) == "1"
        cell = check_cell(lab, path, cannot_read(fp))
        assert R.last_line(a) == not_whole(fp)
        for dry in ((), ("--dry",)):
            h = lab.run("hold", R.yes_notes(lab, path), *dry)
            check_refused_unknown(lab, h, path, cell[len("UNKNOWN: "):])
            assert lab.holds() == [] and R.last_line(h) == not_whole(fp)


def test_planted_unread_file_beside_a_reader_and_a_free_row():
    """Design step 2: every path with no reader is UNKNOWN; a path with a reader keeps it; rows with no keep go as today."""
    with R.planted() as lab:
        path, rest, free = (R.folder(lab, "base", n) for n in (NAME, "REST", "FREE"))
        fp = R.program(lab, "a.py", "'/ABC_CACHE'\n")
        shut = R.program(lab, "shut.py", "x = 1\n")
        os.chmod(shut, 0)
        a = R.ask(lab, path, rest)
        assert a.returncode == 1 and R.last_line(a) == not_whole(shut)
        assert R.asked(lab)[path]["readers"] == fp
        cell = check_cell(lab, rest, cannot_read(shut))
        y = R.yes_notes(lab, path, rest)
        with open(y, "a") as fh:
            fh.write(f"{free}\towner\t2026-12-10T17:00Z\towner\tthread\t\n")
        h = lab.run("hold", y)
        assert len(P.refused_lines(h.stdout, path + ":", "code names it (")) == 1
        check_refused_unknown(lab, h, rest, cell[len("UNKNOWN: "):])
        assert [r["path"] for r in lab.hold_rows()] == [free] and R.last_line(h) == not_whole(shut)


def test_planted_two_unread_files_give_the_first_and_the_count(tmp_path):
    one, two = write(tmp_path / "one.py", "x"), write(tmp_path / "sub" / "two.py", "x")
    write(tmp_path / "good.py", "x = 1\n")
    for f in (one, two):
        os.chmod(f, 0)
    found, unknown, last = search(["/zz/base/ABC_CACHE", "/zz/base/REST"], [tmp_path])
    assert found == {} and set(unknown) == {"/zz/base/ABC_CACHE", "/zz/base/REST"}
    assert all(re.fullmatch(cannot_read(one, 2), x) for x in unknown.values()), unknown
    assert last == not_whole(one, 2)


def test_planted_unread_file_outranks_no_code_searched(tmp_path):
    one = write(tmp_path / "one.py", "x")
    os.chmod(one, 0)
    _, unknown, last = search(["/zz/ABC"], [tmp_path])
    assert re.fullmatch(cannot_read(one), unknown["/zz/ABC"]) and last == not_whole(one)


def test_planted_unread_file_inside_one_of_two_paths_counts_for_both(tmp_path):
    """Decision 3: also the path the unread file lies inside; decision 9: inside every path it is never met."""
    a, b = str(tmp_path / "AAA"), str(tmp_path / "BBB")
    shut = write(os.path.join(a, "shut.py"), "x")
    write(os.path.join(b, "b.py"), "x")
    write(tmp_path / "good.py", "x = 1\n")
    os.chmod(shut, 0)
    _, unknown, last = search([a, b], [tmp_path])
    assert set(unknown) == {a, b} and all(re.fullmatch(cannot_read(shut), x) for x in unknown.values())
    assert last == not_whole(shut)
    assert search([a], [tmp_path]) == ({}, {}, "")


@pytest.mark.parametrize("kind", ["not_a_code_ending", "in_a_skipped_folder", "dangling_link"])
def test_planted_what_is_not_searched_today_is_not_an_unread_file(tmp_path, kind):
    write(tmp_path / "good.py", "x = 1\n")
    if kind == "dangling_link":
        os.symlink(tmp_path / "nowhere.py", tmp_path / "link.py")
    else:
        sub = "x.bin" if kind == "not_a_code_ending" else os.path.join("scratch", "x.py")
        os.chmod(write(tmp_path / sub, "x"), 0)
    assert search(["/zz/ABC"], [tmp_path]) == ({}, {}, "")


class Breaks:
    """An open file whose second read fails with an input/output error."""

    def __init__(self, fh):
        self.fh, self.n = fh, 0

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        self.fh.close()

    def __getattr__(self, name):
        return getattr(self.fh, name)

    def read(self, *a):
        self.n += 1
        if self.n > 1:
            raise OSError(errno.EIO, "Input/output error")
        return self.fh.read(*a)


def test_planted_error_after_some_pieces_keeps_what_was_found(tmp_path):
    """Decision 7: an error that comes after some pieces were read counts; readers found before it stay."""
    R.need()
    fp = write(tmp_path / "bad.py", big_text("'/ABC'\n", 400, 20) + "'/REST'\n")

    real_open = open                                                         # the tool's own with-statement closes it

    def opening(f, *a, **k):
        fh = real_open(f, *a, **k)
        return Breaks(fh) if str(f) == fp else fh
    with mock.patch.object(T, "CODE_MAX_BYTES", 100), mock.patch.object(T, "open", opening, create=True):
        found, unknown, last = search(["/zz/ABC", "/zz/REST"], [tmp_path])
    assert found == {"/zz/ABC": [fp]} and list(unknown) == ["/zz/REST"]
    assert re.fullmatch(cannot_read(fp, 1, "Input/output error"), unknown["/zz/REST"])
    assert last == not_whole(fp)


def test_planted_file_that_goes_away_during_the_walk_is_unread(tmp_path):
    R.need()
    write(tmp_path / "good.py", "x = 1\n")
    real = os.walk

    def walk(top, *a, **k):
        for d, dirs, fs in real(top, *a, **k):
            yield d, dirs, fs + ["gone.py"]
    with mock.patch.object(os, "walk", walk):
        found, unknown, last = search(["/zz/ABC"], [tmp_path])
    gone = str(tmp_path / "gone.py")
    assert found == {} and re.fullmatch(cannot_read(gone, 1, "No such file"), unknown["/zz/ABC"]), unknown
    assert last == not_whole(gone)


def test_planted_unreadable_folder_outranks_readers_and_files(tmp_path):
    """A folder that cannot be read is UNKNOWN for every path, those with readers too, as today."""
    write(tmp_path / "a.py", "'/ABC'\n")
    os.chmod(write(tmp_path / "shut.py", "x"), 0)
    locked = tmp_path / "locked"
    os.makedirs(locked)
    os.chmod(locked, 0)
    try:
        found, unknown, _ = search(["/zz/ABC", "/zz/REST"], [tmp_path])
    finally:
        os.chmod(locked, 0o755)
    assert found == {} and set(unknown) == {"/zz/ABC", "/zz/REST"}
    assert all(x.startswith(f"cannot read {locked}: ") and "not searched" not in x for x in unknown.values())


def test_planted_time_limit_passed_inside_a_large_file():
    """Decision 8: the limit is tested between two pieces; the cut line stays the last one, unread files or not."""
    with R.planted() as lab:
        path = R.folder(lab, "base", NAME)
        os.chmod(R.program(lab, "shut.py", "x"), 0)
        P.plant_reader(lab, "late.py", big_text("'/ABC_CACHE'", 2 * LIMIT, 2 * LIMIT - 50), sub="sub")
        with R.clock_jumps_after("late.py"):
            a = R.ask(lab, path)
        assert a.returncode == 1 and R.CUT_LINE.fullmatch(R.last_line(a)), a.stdout
        check_cell(lab, path, "search passed .* s")
        with R.clock_jumps_after("late.py"):
            h = lab.run("hold", R.yes_notes(lab, path))
        assert h.returncode == 1 and lab.holds() == [] and R.CUT_LINE.fullmatch(R.last_line(h))
        assert len(P.refused_lines(h.stdout, path, "readers UNKNOWN (search passed")) == 1


def test_planted_no_code_roots_comes_first():
    R.need()
    assert search(["/zz/ABC"], []) == ({}, {"/zz/ABC": "code_roots not set"}, "")


# ---------------- property and recount: pieces against the whole text ----------------

PATHS = ["/zz/base/ABC_CACHE", "/zz/base/ABC", "/zz/alt/ABC", "/zz/base/ABC D", "/zz/ABC/B.C"]
PART = st.sampled_from(["ABC", "ABC_CACHE", "ABC D", "B.C", "_CACHE", "/", "'", '"', "'/", "}/", "./", "../", "$", "$B/", "${B}/",
                        "$" + "V" * 70 + "/", "V" * 70, "base/", "alt/", "/zz/base/", "ABC/", "x", "2", ".", "-", " ", "\r\n",
                        "\n", "é", "€", "\udcff", "\x00"])
FEW = settings(max_examples=150, deadline=None, suppress_health_check=list(HealthCheck))


@FEW
@given(parts=st.lists(PART, min_size=1, max_size=70), piece=st.integers(40, 110))
def test_property_pieces_find_what_the_whole_text_finds(parts, piece):
    R.need()
    with tempfile.TemporaryDirectory() as d:
        root = os.path.realpath(d)
        fp = write(os.path.join(root, "p.py"), "".join(parts))
        want = {p: [fp] for p in whole_text_readers(PATHS, fp)}
        with mock.patch.object(T, "CODE_MAX_BYTES", piece):
            found, unknown, last = search(PATHS, [root])
        assert (found, unknown, last) == (want, {}, "")


@FEW
@given(parts=st.lists(PART.filter(str.isascii), min_size=1, max_size=70), piece=st.integers(40, 110))
def test_recount_pieces_equal_a_second_count(parts, piece):
    """The reader rule written again with no regex (the edition before's recount_reads), on the whole text."""
    R.need()
    with tempfile.TemporaryDirectory() as d:
        root = os.path.realpath(d)
        text = "".join(parts)
        fp = write(os.path.join(root, "p.py"), text)
        with mock.patch.object(T, "CODE_MAX_BYTES", piece):
            found = search(PATHS, [root])[0]
        assert found == {p: [fp] for p in PATHS if R.recount_reads(text, p)}


@settings(max_examples=40, deadline=None, suppress_health_check=list(HealthCheck))
@given(files=st.lists(st.tuples(st.sampled_from(["", "AAA", "AAA/BBB", "AAA/CCC", "DDD"]),
                                st.sets(st.sampled_from(["AAA", "BBB", "DDD"])), st.booleans()), max_size=6),
       asked=st.sets(st.sampled_from(["AAA", "AAA/BBB", "DDD"]), min_size=1))
def test_recount_whose_files_count_for_whom(files, asked):
    """Every path's answer worked out file by file: own files left out for it alone, unread files, files read outside."""
    R.need()
    with tempfile.TemporaryDirectory() as d:
        root = os.path.realpath(d)
        paths = [os.path.join(root, *x.split("/")) for x in sorted(asked)]
        made = []
        for i, (sub, names, shut) in enumerate(files):
            fp = write(os.path.join(root, sub, f"f{i}.py"), " ".join(f"'{n}'" for n in sorted(names)) + "\n")
            if shut:
                os.chmod(fp, 0)
            made.append((fp, names, shut))
        found, unknown, last = search(paths, [root])
    # a file inside every path is never met (decision 9); the others are read, or unread
    met = [(fp, names, shut) for fp, names, shut in made if not all(fp.startswith(p + "/") for p in paths)]
    unread = [fp for fp, _, shut in met if shut]
    for p in paths:
        out = [(fp, names) for fp, names, shut in met if not shut and not fp.startswith(p + "/")]
        want = sorted(fp for fp, names in out if os.path.basename(p) in names)
        assert found.get(p, []) == want
        why = unknown.get(p, "")
        if want:
            assert why == ""
        elif unread:
            assert any(re.fullmatch(cannot_read(f, len(unread)), why) for f in unread), why
        else:
            assert why == ("" if out else "no code searched for this path")
    assert (last in [not_whole(f, len(unread)) for f in unread]) if unread else last == ""


def test_recount_everything_else_of_the_ask_is_as_today():
    """The edition before and this one on the same planted files: the same ASK rows, READERS rows and last line."""
    with R.planted() as lab:
        lab.plant_examples()
        path = R.folder(lab, "base", NAME)
        P.put(os.path.join(path, "big.bin"), 12_000_000)
        os.link(os.path.join(path, "big.bin"), os.path.join(lab.drv, "other", "linked.bin"))
        for i in range(7):
            R.program(lab, f"r{i}.py", "D = 'ONE_PLACE/am3'\n")
        got = []
        for mod in (OLD, T):
            r = R.run_in(mod, lab, "ask", "labowner", "--why", "w", "--keep", "notes", path, lab.am3)
            assert r.returncode == 1
            got.append((lab.ask_rows("labowner")[-2:], R.readers_rows(lab), R.last_line(r).split(" -> ")[0]))
        assert got[0] == got[1] and list(got[1][0][0]) == R.ASK_COLUMNS


# ---------------- the tests of the edition before stay green (ASK.md, Accepted when) ----------------

# Two tests of the oldest edition ask the opposite of this request, so they are left out: a large file that names the path
# gives "-" (now example 1), and a file that cannot be opened gives "-" (now example 3).
TURNED = ("test_planted_non_code_ext_and_big_file_are_not_read", "test_planted_unopenable_code_file_is_skipped_not_unknown")
# These ask for "-" or a hold with no code file at all under the code root, which ruling 1 now calls UNKNOWN: they run
# with one quiet code file in the planted code root. All the oldest edition's tests do; of the last edition's, these two.
QUIET = ("test_planted_whole_search_prints_no_cut_line", "test_planted_refused_path_is_not_asked_or_searched")


def cases(mod):
    """(test name, its parametrize values) for every test of the module, as pytest would run it."""
    out = []
    for n, f in sorted(vars(mod).items()):
        if not n.startswith("test_") or n in TURNED or "_parent_test_stays_green" in n:
            continue
        sets = [{}]
        for m in getattr(f, "pytestmark", []):
            names = [x.strip() for x in m.args[0].split(",")]
            values = [v if len(names) > 1 else (v,) for v in m.args[1]]
            sets = [dict(s, **dict(zip(names, v))) for s in sets for v in values]
        out += [(n, s) for s in sets]
    return out


EDITIONS = [("readers", n, s) for n, s in cases(R)] + [("notes_only", n, s) for n, s in cases(P)]


def edition_cases(kind):
    got = [c for c in EDITIONS if ("speed" if c[1].startswith("test_speed_") else "real" if c[1].startswith("test_real_")
                                   else "known") == kind]
    assert got
    return pytest.mark.parametrize("edition,name,values", got, ids=[f"{e}-{n[5:]}-{i}" for i, (e, n, _) in enumerate(got)])


def run_edition(edition, name, values):
    R.need()
    f = getattr(R if edition == "readers" else P, name)
    own = P.Lab.__init__

    def with_quiet_file(self, *a, **k):
        own(self, *a, **k)
        quiet(self)
    patch = (mock.patch.object(P.Lab, "__init__", with_quiet_file) if edition == "notes_only" or name in QUIET
             else contextlib.nullcontext())
    with patch:
        if "lab" in inspect.signature(f).parameters:
            with R.planted() as lab:
                f(lab, **values)
        else:
            f(**values)


@edition_cases("known")
def test_known_edition_before_stays_green(edition, name, values):
    run_edition(edition, name, values)


@edition_cases("speed")
def test_speed_edition_before_stays_green(edition, name, values):
    run_edition(edition, name, values)


# ---------------- real: files as the lab stores them, only read ----------------

@edition_cases("real")
def test_real_edition_before_stays_green(edition, name, values):
    assert (R.REAL_YES, R.REAL_HOLD) == (REAL_YES, REAL_HOLD)
    run_edition(edition, name, values)


def test_real_yes_rows_on_planted_copies_with_an_unread_file():
    """The owner's real yes paths, planted: with one program unreadable none of them is held."""
    with R.planted() as lab:
        paths = sorted(R.folder(lab, *r["path"].strip("/").split("/")) for r in R.real_rows(REAL_YES))
        shut = R.program(lab, "shut.py", "x = 1\n")
        os.chmod(shut, 0)
        h = lab.run("hold", R.yes_notes(lab, *paths))
        assert h.returncode == 1 and lab.holds() == [] and R.last_line(h) == not_whole(shut)
        rows = R.readers_rows(lab)
        assert paths and [p for p, _ in rows] == paths
        assert all(re.fullmatch("UNKNOWN: " + cannot_read(shut), x) for _, x in rows)


def test_real_lab_tools_folder_gives_todays_readers_and_no_hole():
    """The lab's own programs (tools/, as stored): every reader of today's search is found, the disk folder's own too."""
    R.need()
    paths = [os.path.join(REAL_TOOLS, "disk"), os.path.join(REAL_TOOLS, "cards"), "/zz/base/NO_SUCH_NAME_ANYWHERE"]
    s = {"code_roots": [REAL_TOOLS], "code_search_seconds": 300}
    with contextlib.redirect_stdout(io.StringIO()):
        old = OLD.code_search(paths, s)[0]
    found, unknown, last = search(paths, **{"roots": [REAL_TOOLS], "code_search_seconds": 300})
    assert old and unknown == {} and last == ""
    for p, files in old.items():
        assert set(files) <= set(found[p])
    for p, files in found.items():
        assert not [f for f in files if f.startswith(p + "/")]
    assert paths[2] not in found


# ---------------- speed: one walk, pieces under 10 %, one window in memory ----------------

def code_lines(size):
    line = "".join(f"V{j} = os.path.join(BASE, 'dir{j}/file.parquet')  # from /a/b{j}, see LAB_DATA/ONE_PLACE/x{j}\n"
                   for j in range(100))
    return (line * (size // len(line) + 1))[:size]


def test_speed_pieces_add_less_than_ten_per_cent(tmp_path):
    """ASK.md, Speed budget: a large file in pieces against the same file in one read, processor seconds."""
    R.need()
    write(tmp_path / "large.py", code_lines(12_000_000))
    paths = [f"/zz/ONE_PLACE/CACHE_{i:02d}" for i in range(20)]

    def seconds(size):
        with mock.patch.object(T, "CODE_MAX_BYTES", size):
            t0 = time.process_time()
            search(paths, [tmp_path], code_search_seconds=300)
            return time.process_time() - t0
    ratio = 9.0
    for _ in range(3):                                                      # the best of 4 each; a busy machine gets 3 goes
        times = [(seconds(10**9), seconds(LIMIT)) for _ in range(4)]
        ratio = min(ratio, min(n for _, n in times) / min(o for o, _ in times))
        if ratio < 1.10:
            break
    assert ratio < 1.10, f"in pieces the search takes {ratio:.2f} times one read"


def test_speed_one_walk_reads_each_file_once(tmp_path):
    R.need()
    big = write(tmp_path / "AAA" / "big.py", big_text("'/BBB'", LIMIT + 10, 5))
    small = [write(tmp_path / "AAA" / f"s{i}.py", "x = 1\n") for i in range(50)]
    write(tmp_path / "BBB" / "b.py", "x = 1\n")
    paths = [str(tmp_path / "AAA"), str(tmp_path / "BBB")] + [f"/zz/base/SET{i:02d}" for i in range(18)]
    opened, real_open = [], open

    def opening(f, *a, **k):
        opened.append(str(f))
        return real_open(f, *a, **k)
    t0 = time.monotonic()
    with mock.patch.object(T, "open", opening, create=True):
        found = search(paths, [tmp_path])[0]
    assert time.monotonic() - t0 < 10
    assert found == {paths[1]: [big]}
    assert sorted(opened) == sorted([big, str(tmp_path / "BBB" / "b.py")] + small)


def test_speed_memory_holds_one_window_not_the_file(tmp_path):
    """ARCHITECTURE.md N2: one window (2,000,000 characters and the overlap), so far under the file's 24,000,000."""
    R.need()
    write(tmp_path / "huge.txt", code_lines(24_000_000))
    tracemalloc.start()
    try:
        search(["/zz/base/ABC_CACHE"], [tmp_path], code_search_seconds=300)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert peak < 16_000_000
