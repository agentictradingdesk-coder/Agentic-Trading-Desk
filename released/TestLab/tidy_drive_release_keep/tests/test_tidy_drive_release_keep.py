"""T2 tests of tidy_drive_release_keep (tester2, 2026-12-15), from ASK.md (job, examples 1-3, accepted when), SCOPE.md and
answers.toml (contract and judge).

Every test builds the planted lab of the parent editions' tests (class Lab of tidy_drive_notes_only, driven in this process
by run_in of tidy_drive_readers' tests): a temp folder with a drive, a code root and team.toml, here with one seat's release
list registered in [[tidy_drive.release]]. Nothing touches a real drive: the two real release lists (card real_sample) are
only read, and released with --dry against planted roots that hold none of their paths.
"""
import contextlib
import importlib.util
import os
import re
import time

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

REAL_LISTS = [
    "${DATA_DRIVE}/LAB_DATA/ONE_PLACE/checks/story_states_v0_1/picture_v1/cont_model_v1/plan_ab/MODEL1/RELEASE_SCRATCH.tsv",
    "${HOME_DIR}/dev/AI_Bakery/ops/tidy_release/BAKERY.tsv",
]
SEAT = "BAKER"
SAID = "2026-12-10T00:00:00Z"            # every planted file is older (OLD_MTIME), so no row is "changed after released"
OLD_MTIME = 1796083200                   # 2026-12-01T00:00:00Z = 1767225600 + 334 * 86400


def find_home(name):
    """The home of a sibling lab tool, looked for from this file upwards (CA014)."""
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        p = os.path.join(d, "testlab", "tools", name)
        if os.path.isdir(p):
            return p
        d = os.path.dirname(d)
    raise AssertionError(f"testlab/tools/{name} not found above this file")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def find_live():
    """The live tools/disk/tidy_drive.py, the edition's base (ARCHITECTURE 1 and 8.3), looked for from this file upwards."""
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        p = os.path.join(d, "tools", "disk", "tidy_drive.py")
        if os.path.isfile(p) and os.path.isdir(os.path.join(d, "testlab")):
            return p
        d = os.path.dirname(d)
    raise AssertionError("tools/disk/tidy_drive.py not found above this file")


R = load(os.path.join(find_home("tidy_drive_readers"), "tests", "test_tidy_drive_readers.py"), "parent_readers_tests")
P = R.P                                  # the notes_only tests: Lab, put, status_of, refused_lines
T = R.T                                  # this tool (src/tidy_drive.py), None before the code
TODAY = load(find_live(), "today_tidy_drive")   # builder dispute 15 Dec 14:47Z: today is the live file, not readers src

HARMLESS = "zz_planted_harmless.py"      # names no path: the live base's R16 says UNKNOWN when no code file was searched


def one_code_file(lab):
    """Builder dispute 15 Dec 14:47Z: a planted lab whose code root holds no file at all gets one harmless code file
    before the tool runs. Only an empty root: the parents' tests that plant code files count the files read."""
    if os.path.isdir(lab.code) and not any(files for _, _, files in os.walk(lab.code)):
        with open(os.path.join(lab.code, HARMLESS), "w") as fh:
            fh.write("X = 1\n")


def with_one_code_file(run, method):
    def wrapped(*a, **kw):
        one_code_file(a[0] if method else a[1])
        return run(*a, **kw)
    wrapped.one_code_file = True
    return wrapped


if not getattr(P.Lab.run, "one_code_file", False):
    P.Lab.run = with_one_code_file(P.Lab.run, True)          # the parents' tests that start the tool as a program
if not getattr(R.run_in, "one_code_file", False):
    vars(R)["run_in"] = with_one_code_file(R.run_in, False)   # the readers' tests and this file's, in this process


@contextlib.contextmanager
def planted(**kw):
    R.need()
    lab = P.Lab(**kw)
    one_code_file(lab)
    try:
        yield lab
    finally:
        lab.done()


def age(p):
    """Every file, folder and link under p gets the old time, so the release row is newer than all of them."""
    for root, dirs, files in os.walk(p):
        for n in dirs + files:
            os.utime(os.path.join(root, n), (OLD_MTIME, OLD_MTIME), follow_symlinks=False)
    os.utime(p, (OLD_MTIME, OLD_MTIME), follow_symlinks=False)


def example_folder(lab, name):
    """Example 1's folder: a 1 KB .parquet, a README.md and a folder link."""
    p = os.path.join(lab.drv, "rel", name)
    P.put(os.path.join(p, "a.parquet"), 1000)
    P.put(os.path.join(p, "README.md"), 300, text=True)
    os.symlink(os.path.join(lab.drv, "other"), os.path.join(p, "to_other"))
    age(p)
    return p


def register(lab, rows, keep_column=True, head=("path", "time_utc"), roots=None):
    """Write the seat's release list (rows: (path, keep) pairs) and register it in team.toml [[tidy_drive.release]]."""
    lst = os.path.join(lab.tmp, "lists", "RELEASE_BAKER.tsv")
    os.makedirs(os.path.dirname(lst), exist_ok=True)
    cols = list(head) + (["keep"] if keep_column else [])
    with open(lst, "w") as fh:
        fh.write("\t".join(cols) + "\n")
        for path, keep in rows:
            vals = {"path": path, "time_utc": SAID, "keep": keep}
            fh.write("\t".join(vals.get(c, "x") for c in cols) + "\n")
    roots = roots or [os.path.join(lab.drv, "rel")]
    lab.write_toml("\n[[tidy_drive.release]]\n" f'seat = "{SEAT}"\n' f'list = "{lst}"\n'
                   "roots = [" + ", ".join(f'"{r}"' for r in roots) + "]\n" 'said = "the lab owner, test"\n')
    return lst


def release(lab, *args, mod=None):
    return R.run_in(mod or T, lab, "release", *args)


def purge(lab, mod=None):
    lab.age_holds()
    p = R.run_in(mod or T, lab, "purge")
    assert p.returncode == 0, p.stdout[-800:] + p.stderr[-800:]
    return lab.purge_rows()


def release_rows_lines(lab):
    d = os.path.join(lab.lab, "ops", "tidy", "checks")
    fs = sorted(n for n in (os.listdir(d) if os.path.isdir(d) else []) if n.startswith("RELEASE_ROWS_"))
    assert fs, "no RELEASE_ROWS file in ops/tidy/checks"
    assert re.fullmatch(r"RELEASE_ROWS_\d{8}T\d{6}Z\.txt", fs[-1]), fs
    with open(os.path.join(d, fs[-1])) as fh:
        return fh.read().splitlines()


def statuses(lab, p):
    rows = lab.purge_rows()
    return {n: P.status_of(rows, os.path.join(p, n)) for n in ("a.parquet", "README.md", "to_other")}


def receipts_of(lab, kind):
    d = lab.receipts()
    return sorted(n for n in (os.listdir(d) if os.path.isdir(d) else []) if n.startswith(kind))


# ---------------- known answers: the request's examples 1 and 2 ----------------

def test_known_example1_keep_notes_deletes_data_puts_back_note_and_link():
    with planted() as lab:
        p = example_folder(lab, "F1")
        register(lab, [(p, "notes")])
        r = release(lab)
        assert r.returncode == 0, r.stdout + r.stderr
        assert [(x["path"], x["keep"], x["owner"]) for x in lab.hold_rows()] == [(p, "notes", SEAT)]
        purge(lab)
        st_ = statuses(lab, p)
        assert st_["a.parquet"].startswith("DELETED"), st_
        assert st_["README.md"] == "PUT_BACK" and st_["to_other"] == "PUT_BACK", st_
        assert not os.path.exists(os.path.join(p, "a.parquet"))
        assert os.path.isfile(os.path.join(p, "README.md")) and os.path.islink(os.path.join(p, "to_other"))


@pytest.mark.parametrize("how", ["no_column", "empty"])
def test_known_example2_no_keep_puts_every_small_file_back(how):
    with planted() as lab:
        p = example_folder(lab, "F2")
        register(lab, [(p, "")], keep_column=(how == "empty"))
        r = release(lab)
        assert r.returncode == 0, r.stdout + r.stderr
        assert [(x["path"], x["keep"]) for x in lab.hold_rows()] == [(p, "")]
        purge(lab)
        assert set(statuses(lab, p).values()) == {"PUT_BACK"}
        assert os.path.isfile(os.path.join(p, "a.parquet")) and os.path.isfile(os.path.join(p, "README.md"))


@pytest.mark.parametrize("value", ["notes", "NOTES", " Notes ", "nOtEs  "])
def test_known_keep_is_read_case_blind_after_strip(value):
    with planted() as lab:
        p = example_folder(lab, "F3")
        register(lab, [(p, value)])
        assert release(lab).returncode == 0
        assert [x["keep"] for x in lab.hold_rows()] == ["notes"]
        purge(lab)
        assert statuses(lab, p)["a.parquet"].startswith("DELETED")


def test_known_mixed_list_holds_good_rows_with_their_keep_and_refuses_the_bad_one():
    with planted() as lab:
        a, b, c = example_folder(lab, "A"), example_folder(lab, "B"), example_folder(lab, "C")
        register(lab, [(a, "notes"), (b, ""), (c, "none")])
        r = release(lab)
        assert r.returncode == 1
        assert sorted((x["path"], x["keep"]) for x in lab.hold_rows()) == [(a, "notes"), (b, "")]
        assert f"REFUSED {c}: keep = none is not empty or notes" in release_rows_lines(lab)
        assert os.path.isdir(c)
        purge(lab)
        assert statuses(lab, a)["a.parquet"].startswith("DELETED") and statuses(lab, b)["a.parquet"] == "PUT_BACK"


def test_known_dry_writes_and_moves_nothing():
    with planted() as lab:
        p = example_folder(lab, "D")
        register(lab, [(p, "notes")])
        before = sorted(os.listdir(p))
        r = release(lab, "--dry")
        assert r.returncode == 0, r.stdout + r.stderr
        assert lab.holds() == [] and receipts_of(lab, "HOLD_") == [] and sorted(os.listdir(p)) == before


def test_known_today_fails_the_examples():
    """Accepted when 1: today's edition puts the .parquet back on a keep = notes row and holds a keep = none row."""
    with planted() as lab:
        p, q = example_folder(lab, "N"), example_folder(lab, "Q")
        register(lab, [(p, "notes"), (q, "none")])
        release(lab, mod=TODAY)
        assert sorted((x["path"], x["keep"]) for x in lab.hold_rows()) == [(p, ""), (q, "")]
        purge(lab, mod=TODAY)
        assert statuses(lab, p)["a.parquet"] == "PUT_BACK"


# ---------------- planted: example 3 and the rows that must be refused ----------------

@pytest.mark.parametrize("value", ["none", "all", "yes", "notes2", "note", "-", "0"])
def test_planted_example3_other_keep_values_refused_nothing_held(value):
    with planted() as lab:
        p = example_folder(lab, "X")
        register(lab, [(p, value)])
        r = release(lab)
        assert r.returncode == 1
        assert f"REFUSED {p}: keep = {value} is not empty or notes" in release_rows_lines(lab)
        assert lab.holds() == [] and receipts_of(lab, "HOLD_") == [] and os.path.isdir(p)


@pytest.mark.parametrize("text", ["full", "join"])
def test_planted_example3_code_named_notes_row_refused_by_r16(text):
    with planted() as lab:
        p = example_folder(lab, "CACHED_X")
        P.plant_reader(lab, "reader.py", f"D = '{p}'\n" if text == "full" else "D = BASE + '/CACHED_X'\n")
        register(lab, [(p, "notes")])
        r = release(lab)
        assert r.returncode == 1
        assert len(P.refused_lines(r.stdout, p, "code names it (")) == 1, r.stdout
        assert lab.holds() == [] and os.path.isdir(p)


def test_planted_code_named_path_with_empty_keep_is_held_as_today():
    """R16 runs only for keep = notes rows, as for yes rows."""
    with planted() as lab:
        p = example_folder(lab, "CACHED_Y")
        P.plant_reader(lab, "reader.py", f"D = '{p}'\n")
        register(lab, [(p, "")])
        assert release(lab).returncode == 0
        assert [x["path"] for x in lab.hold_rows()] == [p]


def test_planted_never_list_path_still_refused_with_keep_notes():
    with planted() as lab:
        never = os.path.join(lab.drv, "other", "never_here")
        P.put(os.path.join(never, "a.parquet"), 1000)
        age(never)
        register(lab, [(never, "notes")], roots=[lab.drv])
        r = release(lab)
        assert r.returncode == 1
        assert len(P.refused_lines(r.stdout, never, "never")) == 1, r.stdout
        assert lab.holds() == [] and os.path.isdir(never)


def test_planted_row_outside_roots_still_refused_with_keep_notes():
    with planted() as lab:
        p = os.path.join(lab.drv, "elsewhere", "E")
        P.put(os.path.join(p, "a.parquet"), 1000)
        age(p)
        register(lab, [(p, "notes")])
        assert release(lab).returncode == 1
        assert any(x.startswith(f"REFUSED {p}: not inside") for x in release_rows_lines(lab))
        assert lab.holds() == []


# ---------------- property: hypothesis ----------------

QUICK = settings(max_examples=10, deadline=None, suppress_health_check=list(HealthCheck))
SPACE = st.sampled_from(["", " ", "  "])


@QUICK
@given(word=st.sampled_from(["notes", ""]), flips=st.lists(st.booleans(), min_size=5, max_size=5), left=SPACE, right=SPACE)
def test_property_notes_or_empty_in_any_case_is_kept_normalised(word, flips, left, right):
    value = left + "".join(ch.upper() if f else ch for ch, f in zip(word, flips)) + right
    with planted() as lab:
        p = example_folder(lab, "H")
        register(lab, [(p, value)])
        assert release(lab).returncode == 0
        assert [x["keep"] for x in lab.hold_rows()] == [word]


@QUICK
@given(value=st.text(alphabet="abcdefnotsNOTES0123_-.", min_size=1, max_size=8))
def test_property_any_other_value_is_refused(value):
    if value.strip().lower() in ("", "notes"):
        return
    with planted() as lab:
        p = example_folder(lab, "V")
        register(lab, [(p, value)])
        assert release(lab).returncode == 1
        assert f"REFUSED {p}: keep = {value} is not empty or notes" in release_rows_lines(lab)
        assert lab.holds() == []


# ---------------- recount: the purge result written again from the ask's rules ----------------

def recount(keep):
    """R7 as the ask states it: keep = notes puts back only notes and links; empty puts back every small file."""
    if keep == "notes":
        return {"a.parquet": "DELETED", "README.md": "PUT_BACK", "to_other": "PUT_BACK"}
    return {"a.parquet": "PUT_BACK", "README.md": "PUT_BACK", "to_other": "PUT_BACK"}


@settings(max_examples=6, deadline=None, suppress_health_check=list(HealthCheck))
@given(keeps=st.lists(st.sampled_from(["notes", "", "NOTES", "none"]), min_size=1, max_size=4))
def test_recount_purge_statuses_equal_a_second_count(keeps):
    with planted() as lab:
        paths = [example_folder(lab, f"R{i}") for i in range(len(keeps))]
        register(lab, list(zip(paths, keeps)))
        r = release(lab)
        good = [(p, k.lower()) for p, k in zip(paths, keeps) if k.lower() in ("", "notes")]
        assert r.returncode == (0 if len(good) == len(keeps) else 1)
        held = lab.hold_rows() if os.path.isdir(lab.receipts()) else []   # nothing held: no receipts folder at all
        assert sorted((x["path"], x["keep"]) for x in held) == sorted(good)
        if good:
            purge(lab)
            for p, k in good:
                got = {n: s.split(" ")[0] for n, s in statuses(lab, p).items()}
                assert got == recount(k), (p, k, got)


# ---------------- the existing tidy_drive tests stay green (accepted when 2) ----------------

SUPERSEDED = {   # builder dispute 15 Dec 14:47Z: the base is the live file, whose holes-edition rules replaced these two
    "test_planted_unopenable_code_file_is_skipped_not_unknown":
        "live base: an unopened code file makes the search NOT WHOLE, every path with no reader UNKNOWN",
    "test_planted_non_code_ext_and_big_file_are_not_read":
        "live base: a big .py is read, so its path text makes a reader",
}


def parent_calls(speed):
    """Every test of the readers edition (and through it the notes_only edition's), each parameter case its own call."""
    kinds = ("test_speed_",) if speed else ("test_known_", "test_planted_", "test_property_", "test_recount_", "test_real_")
    out = [("P", n, c) for n, c in R.parent_cases(speed) if n not in SUPERSEDED]
    for n in sorted(vars(R)):
        if not n.startswith(kinds) or n.endswith("_parent_test_stays_green"):
            continue
        combos = [{}]
        for m in getattr(getattr(R, n), "pytestmark", []):
            if m.name == "parametrize":
                names = [x.strip() for x in m.args[0].split(",")]
                combos = [dict(c, **dict(zip(names, v if len(names) > 1 else (v,)))) for c in combos for v in m.args[1]]
        out += [("R", n, c or None) for c in combos]
    assert out
    return out


def run_parent_call(where, name, case):
    R.need()
    if where == "P":
        R.run_parent(name, case)
        return
    f = getattr(R, name)
    if case is None:
        f()
    else:
        f(**case)


@pytest.mark.parametrize("where,name,case", parent_calls(False))
def test_known_existing_test_stays_green(where, name, case):
    run_parent_call(where, name, case)


@pytest.mark.parametrize("where,name,case", parent_calls(True))
def test_speed_existing_test_stays_green(where, name, case):
    run_parent_call(where, name, case)


# ---------------- real: the two release lists of card real_sample, as the lab stores them ----------------

def real_rows(path):
    with open(path) as fh:
        lines = [x.rstrip("\n").split("\t") for x in fh if x.strip() and not x.startswith("#")]
    return lines[0], [dict(zip(lines[0], x)) for x in lines[1:]]


@pytest.mark.parametrize("lst", REAL_LISTS)
def test_real_list_without_keep_column_is_released_as_today(lst):
    """A real list (no keep column) registered against a planted root: every row refused or skipped as today, nothing held."""
    head, rows = real_rows(lst)
    assert rows and "path" in head and "time_utc" in head and "keep" not in head
    got = []
    for mod in (TODAY, T):
        with planted() as lab:
            root = os.path.join(lab.drv, "rel")
            os.makedirs(root)
            lab.write_toml("\n[[tidy_drive.release]]\n" f'seat = "{SEAT}"\n' f'list = "{lst}"\n'
                           f'roots = ["{root}"]\n' 'said = "the lab owner, test"\n')
            r = release(lab, "--dry", mod=mod)
            got.append((r.returncode, release_rows_lines(lab)))
            assert lab.holds() == [] and receipts_of(lab, "HOLD_") == []
    assert got[0] == got[1]
    assert len(got[1][1]) == len(rows)
    for x in rows:
        assert any(line.startswith((f"REFUSED {x['path'].rstrip('/')}:", f"SKIPPED {x['path'].rstrip('/')}:"))
                   for line in got[1][1]), x["path"]


@pytest.mark.parametrize("lst", REAL_LISTS)
@pytest.mark.parametrize("keep", ["notes", None])
def test_real_rows_on_planted_copies_carry_their_keep(lst, keep):
    """The real list's own columns and paths, planted under the drive; with a keep column added each hold carries it."""
    head, rows = real_rows(lst)
    with planted() as lab:
        paths = []
        for x in rows[:3]:
            p = lab.drv + "/rel" + x["path"].rstrip("/")
            P.put(os.path.join(p, "a.parquet"), 1000)
            P.put(os.path.join(p, "README.md"), 300, text=True)
            age(p)
            paths.append(p)
        lst2 = os.path.join(lab.tmp, "lists", os.path.basename(lst))
        os.makedirs(os.path.dirname(lst2))
        cols = head + (["keep"] if keep is not None else [])
        with open(lst2, "w") as fh:
            fh.write("\t".join(cols) + "\n")
            for x, p in zip(rows[:3], paths):
                vals = dict(x, path=p, keep=keep or "")
                fh.write("\t".join(vals[c] for c in cols) + "\n")
        lab.write_toml("\n[[tidy_drive.release]]\n" f'seat = "{SEAT}"\n' f'list = "{lst2}"\n'
                       f'roots = ["{lab.drv}/rel"]\n' 'said = "the lab owner, test"\n')
        r = release(lab)
        assert r.returncode == 0, r.stdout + r.stderr
        assert sorted((x["path"], x["keep"]) for x in lab.hold_rows()) == sorted((p, keep or "") for p in paths)
        purge(lab)
        for p in paths:
            s = P.status_of(lab.purge_rows(), os.path.join(p, "a.parquet"))
            assert s.startswith("DELETED") if keep else s == "PUT_BACK", (p, s)


# ---------------- speed ----------------

def test_speed_release_of_200_notes_rows_with_300_code_files():
    with planted() as lab:
        paths = [example_folder(lab, f"S{i:03d}") for i in range(200)]
        for i in range(300):
            P.plant_reader(lab, f"m{i}.py", "".join(f"x{j} = BASE + '/other_{i}_{j}'\n" for j in range(50)))
        register(lab, [(p, "notes") for p in paths])
        t0 = time.monotonic()
        r = release(lab)
        took = time.monotonic() - t0
        print(f"release of 200 keep = notes rows, 300 code files: {took:.2f} s")
        assert r.returncode == 0, r.stdout[-800:]
        assert len(lab.hold_rows()) == 200
        assert took < 60, f"release took {took:.1f} s"


def test_speed_the_release_command_runs_as_a_program():
    """The command itself, as a program of the planted lab (Lab.run of the notes_only tests starts the tool's copy)."""
    with planted() as lab:
        p = example_folder(lab, "PROG")
        register(lab, [(p, "notes")])
        d = os.path.join(lab.lab, "ops", "tidy", "open")
        os.makedirs(d)
        with open(os.path.join(d, time.strftime("OPEN_%Y%m%dT%H%M%SZ.txt", time.gmtime())), "w") as fh:
            fh.write("/no/such/open/file\n")
        t0 = time.monotonic()
        out =R.subprocess.run([R.sys.executable, os.path.join(lab.lab, "tools", "tidy_drive.py"), "release"],
                               capture_output=True, text=True, timeout=120, check=False)
        assert time.monotonic() - t0 < 60
        assert out.returncode == 0, out.stdout + out.stderr
        assert [(x["path"], x["keep"]) for x in lab.hold_rows()] == [(p, "notes")]
