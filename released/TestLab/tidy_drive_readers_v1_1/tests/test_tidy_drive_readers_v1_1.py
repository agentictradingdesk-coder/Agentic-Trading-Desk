"""T2 tests of tidy_drive_readers_v1_1 (tester7, 2026-12-12), from ASK.md (request and design by the lab owner),
SCOPE.md and answers.toml (contract and judge).

Every test builds the planted lab of the parent's tests (testlab/tools/tidy_drive_notes_only/tests, class Lab: a temp
folder with a drive, a code root, team.toml and yes files), plants DSK's record files and some readers under the code
root, and runs main(argv) of src/tidy_drive.py in this process, its folders pointed at the planted lab and the open-file
view given as empty. The released tidy_drive_readers runs on the same lab to show each example fails before the change.
Nothing here touches a real drive; the real DSK record files (real_sample) are only read and copied into the planted lab.
"""
import contextlib
import importlib.util
import io
import os
import re
import shutil
import subprocess
import time
from types import SimpleNamespace
from unittest import mock

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

try:
    import tidy_drive as T
except ModuleNotFoundError:
    T = None

REAL_DSK = "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK"          # real_sample (B5)
REAL_INV = "${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/DSK/inventory/INV_20261107T16Z.tsv"
DSK = "forensics/team/DSK"                                       # where the record folders sit under a code root
SKIP = ["inventory/INV_*.tsv", "trees_daily", "trees_hourly", "FOLDER_LEDGER_V1.tsv", "notes", "hourly_watch",
        "disk_manager"]                                          # ASK.md Job: the seven DSK record paths
# One record file in each of the seven places; the names are real ones from ops/tidy/checks/HOLD_DRY_LINES_20261212T093538Z.txt
RECORDS = [DSK + "/inventory/INV_20261201.tsv", DSK + "/trees_daily/TREE_wdblack_2026-11-04.tsv",
           DSK + "/trees_hourly/TREE_wdblack_2026-11-04T10.tsv", DSK + "/FOLDER_LEDGER_V1.tsv",
           DSK + "/notes/days_where/DAYS_WHERE_NOW.tsv", DSK + "/hourly_watch/state/SNAP_wdblack.tsv",
           DSK + "/disk_manager/DM_wd_20261031T0256.tsv"]
# Programs that name a path: ASK.md Job (.py, .sh) and Examples 2 and 3 (team/LAYERS, DSK/tools)
PROGRAMS = ["forensics/team/LAYERS/lay.py", DSK + "/tools/scan.py", DSK + "/tools/watch.sh", DSK + "/inventory/make_inv.py"]
# Files beside the record places that are not under any of the seven: only the named record paths are left out (Example 3)
NEAR = [DSK + "/inventory/OTHER_20261201.tsv", DSK + "/inventory_old/INV_20261201.tsv", DSK + "/notes_old/x.tsv",
        DSK + "/FOLDER_LEDGER_V2.tsv", DSK + "/trees_dailyX/TREE_wdblack.tsv", "forensics/team/OTHER/notes/x.tsv"]


def find_tool(name):
    """The home of a sibling lab tool, looked for from this file upwards at run time (a copy of the tests finds it too)."""
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        p = os.path.join(d, "testlab", "tools", name)
        if os.path.isdir(os.path.join(p, "src")):
            return p
        d = os.path.dirname(d)
    raise AssertionError(f"testlab/tools/{name} not found above this file")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P = load(os.path.join(find_tool("tidy_drive_notes_only"), "tests", "test_tidy_drive_notes_only.py"), "v11_parent_tests")
OLD_SRC = os.path.join(find_tool("tidy_drive_readers"), "src", "tidy_drive.py")
OLD = load(OLD_SRC, "v11_released_tidy_drive")                   # the released search: each example fails on it
P.SRC = T.__file__ if T else OLD_SRC


def need():
    if T is None:
        pytest.fail("no tool yet: src/tidy_drive.py cannot be imported")


def run_in(mod, lab, *args):
    """main(args) of mod in this process, its folders pointed at the planted lab."""
    root, own = mod.LAB, mod.settings
    patches = {k: lab.lab + v[len(root):] for k, v in vars(mod).items()
               if k.isupper() and not k.startswith("_") and isinstance(v, str) and (v == root or v.startswith(root + "/"))}
    out, err = io.StringIO(), io.StringIO()
    with contextlib.ExitStack() as stack:
        for k, v in patches.items():
            stack.enter_context(mock.patch.object(mod, k, v))
        stack.enter_context(mock.patch.object(mod, "settings", lambda *_a, **_k: own(lab.lab)))
        stack.enter_context(mock.patch.object(mod, "open_paths", lambda *_a, **_k: []))
        stack.enter_context(mock.patch.object(subprocess, "run", lambda *_a, **_k: SimpleNamespace(
            returncode=0, stdout="", stderr="")))                         # tmutil, the only program main still starts
        stack.enter_context(contextlib.redirect_stdout(out))
        stack.enter_context(contextlib.redirect_stderr(err))
        code = mod.main([str(a) for a in args])
    return SimpleNamespace(returncode=code, stdout=out.getvalue(), stderr=err.getvalue())


def skip_line(code_root, entries=None):
    """team.toml line reader_skip_records: absolute paths under the planted DSK (ASK.md Generic: a list in settings)."""
    entries = SKIP if entries is None else entries
    return "reader_skip_records = [" + ", ".join(f'"{code_root}/{DSK}/{e}"' for e in entries) + "]"


@contextlib.contextmanager
def planted(skip=True, mod_ok=False):
    """A planted lab whose team.toml lists the seven record paths (skip=False: no reader_skip_records line)."""
    if not mod_ok:
        need()
    lab = P.Lab()
    try:
        if skip:
            lab.toml_lines.append(skip_line(lab.code))
            lab.write_toml()
        yield lab
    finally:
        lab.done()


def folder(lab, *parts):
    """A planted folder of the drive with one data file in it."""
    p = os.path.join(lab.drv, *parts)
    P.put(os.path.join(p, "a.npy"), 3000)
    return p


def inv_line(path):
    """A row as a real DSK inventory file holds it (columns kind drive folder KB change_KB rule writers, INV_20261107T16Z.tsv)."""
    return f"size\twdblack\t{path}\t24584076\t10676\tNONE\tagent agent session Claude (58 files)\n"


def put_file(lab, rel, text):
    """A file under the planted code root, its folders made; returns its full path."""
    p = os.path.join(lab.code, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as fh:
        fh.write(text)
    return p


def names(lab, rel, path):
    """A file at rel that names path: a record row for a .tsv, a program line otherwise."""
    if rel.endswith(".tsv"):
        return put_file(lab, rel, "kind\tdrive\tfolder\tKB\tchange_KB\trule\twriters\n" + inv_line(path))
    if rel.endswith(".sh"):
        return put_file(lab, rel, f"du -sk {path}\n")
    return put_file(lab, rel, f"D = '{path}'\n")


def clear_out(lab):
    for sub in ("asks", "checks"):
        shutil.rmtree(os.path.join(lab.lab, "ops", "tidy", sub), ignore_errors=True)


def ask(mod, lab, *paths):
    return run_in(mod, lab, "ask", "labowner", "--why", "w", "--keep", "notes", *paths)


def asked(lab):
    return {r["path"]: r for r in lab.ask_rows("labowner")}


def readers_files(lab):
    d = os.path.join(lab.lab, "ops", "tidy", "checks")
    return sorted(n for n in (os.listdir(d) if os.path.isdir(d) else []) if n.startswith("READERS_"))


def readers_rows(lab):
    """The (path, reader) rows of the newest READERS file, its name and header checked."""
    fs = readers_files(lab)
    assert fs, "no READERS file in ops/tidy/checks"
    assert re.fullmatch(r"READERS_\d{8}T\d{6}Z\.tsv", fs[-1]), fs
    with open(os.path.join(lab.lab, "ops", "tidy", "checks", fs[-1])) as fh:
        rows = [tuple(x.split("\t")) for x in fh.read().splitlines()]
    assert rows[0] == ("path", "reader")
    return rows[1:]


def released_rows(lab, *paths):
    """The released search on the same lab: its READERS rows, then its files cleared so the new run stands alone."""
    ask(OLD, lab, *paths)
    rows = readers_rows(lab)
    clear_out(lab)
    return rows


def yes_notes(lab, *paths):
    return lab.yes("YES_owner_T.tsv", list(paths), keep="notes")


def hold(lab, y, *more):
    return run_in(T, lab, "hold", y, *more)


# ---------------- known answers: ASK.md Examples 1 to 3 (each fails on the released search) ----------------

def test_known_example1_a_path_named_only_in_an_inventory_file_has_no_reader():
    with planted() as lab:
        path = folder(lab, "strategy_test_out", "FUOI")
        inv = names(lab, DSK + "/inventory/INV_20261201.tsv", path)
        assert released_rows(lab, path) == [(path, inv)]                  # fails before: the record was a reader
        a = ask(T, lab, path)
        assert a.returncode == 0, a.stdout
        assert asked(lab)[path]["readers"] == "-"
        assert readers_rows(lab) == [(path, "-")]
        h = hold(lab, yes_notes(lab, path))
        assert h.returncode == 0, h.stdout
        assert len(lab.holds()) == 1 and [r["path"] for r in lab.hold_rows()] == [path]
        assert not os.path.exists(path)


def test_known_example2_inventory_and_a_layers_py_give_one_reader_the_py():
    with planted() as lab:
        path = folder(lab, "strategy_test_out", "STR_BUILD")
        inv = names(lab, DSK + "/inventory/INV_x.tsv", path)
        py = names(lab, "forensics/team/LAYERS/lay.py", path)
        assert released_rows(lab, path) == sorted([(path, inv), (path, py)])   # fails before: two readers
        a = ask(T, lab, path)
        assert a.returncode == 1
        assert asked(lab)[path]["readers"] == py
        assert readers_rows(lab) == [(path, py)]
        h = hold(lab, yes_notes(lab, path))
        assert h.returncode == 1 and lab.holds() == []
        assert len(P.refused_lines(h.stdout, path, "code names it (")) == 1
        assert os.path.isfile(os.path.join(path, "a.npy"))


def test_known_example3_a_dsk_program_is_still_a_reader():
    with planted() as lab:
        path = folder(lab, "strategy_test_out", "lens_any_runs")
        tool = names(lab, DSK + "/tools/scan.py", path)
        a = ask(T, lab, path)
        assert a.returncode == 1
        assert readers_rows(lab) == [(path, tool)]
        h = hold(lab, yes_notes(lab, path))
        assert h.returncode == 1 and lab.holds() == []
        assert len(P.refused_lines(h.stdout, path, "code names it (")) == 1


@pytest.mark.parametrize("rel", RECORDS)
def test_known_each_of_the_seven_record_places_is_no_reader(rel):
    with planted() as lab:
        path = folder(lab, "strategy_test_out", "news_hist_v1")
        rec = names(lab, rel, path)
        assert released_rows(lab, path) == [(path, rec)]
        assert ask(T, lab, path).returncode == 0
        assert readers_rows(lab) == [(path, "-")] and asked(lab)[path]["readers"] == "-"


@pytest.mark.parametrize("rel", PROGRAMS + NEAR)
def test_known_programs_and_files_outside_the_seven_still_count(rel):
    with planted() as lab:
        path = folder(lab, "strategy_test_out", "wide_runs")
        fp = names(lab, rel, path)
        for r in RECORDS:
            names(lab, r, path)
        before = released_rows(lab, path)
        assert ask(T, lab, path).returncode == 1
        assert readers_rows(lab) == [(path, fp)]                          # the one file not under the seven
        assert set(readers_rows(lab)) < set(before)                        # and nothing else changed


def test_known_the_record_list_comes_from_settings_not_code():
    """ASK.md Generic: with no reader_skip_records the records count as today; another list leaves out other files."""
    with planted(skip=False) as lab:
        path = folder(lab, "strategy_test_out", "str_fix")
        recs = sorted(names(lab, r, path) for r in RECORDS)
        assert ask(T, lab, path).returncode == 1
        assert readers_rows(lab) == [(path, r) for r in recs] == released_rows(lab, path)
        clear_out(lab)
        lab.toml_lines.append(skip_line(lab.code, ["notes", "disk_manager"]))
        lab.write_toml()
        kept = [r for r in recs if "/notes/" not in r and "/disk_manager/" not in r]
        assert ask(T, lab, path).returncode == 1
        assert readers_rows(lab) == [(path, r) for r in kept] and len(kept) == 5


def test_known_many_paths_in_one_ask_each_lose_only_their_records():
    with planted() as lab:
        only_rec, rec_and_py, free = (folder(lab, "strategy_test_out", n) for n in ("homeb2_vm", "news_hist_v1b", "a_free"))
        names(lab, RECORDS[0], only_rec)
        names(lab, RECORDS[3], rec_and_py)
        py = names(lab, PROGRAMS[0], rec_and_py)
        a = ask(T, lab, only_rec, rec_and_py, free)
        assert a.returncode == 1
        assert readers_rows(lab) == sorted([(only_rec, "-"), (rec_and_py, py), (free, "-")])
        assert readers_files(lab)[-1] in a.stdout


def test_known_hold_dry_drops_records_too():
    with planted() as lab:
        path = folder(lab, "strategy_test_out", "state_judge_runs")
        names(lab, RECORDS[1], path)
        h = hold(lab, yes_notes(lab, path), "--dry")
        assert h.returncode == 0, h.stdout
        assert readers_rows(lab) == [(path, "-")] and lab.holds() == []
        assert os.path.isfile(os.path.join(path, "a.npy"))


# ---------------- planted: what must still be refused or flagged ----------------

def test_planted_a_record_only_row_is_held_while_a_program_row_is_refused():
    with planted() as lab:
        rec_only, prog = folder(lab, "strategy_test_out", "situations_tables_runs"), folder(lab, "strategy_test_out", "xfer")
        names(lab, RECORDS[4], rec_only)
        names(lab, RECORDS[4], prog)
        names(lab, PROGRAMS[2], prog)
        h = hold(lab, yes_notes(lab, rec_only, prog))
        assert h.returncode == 1
        assert [r["path"] for r in lab.hold_rows()] == [rec_only]
        assert os.path.isdir(prog) and not os.path.exists(rec_only)
        assert len(P.refused_lines(h.stdout, prog, "code names it (")) == 1


def test_planted_cut_search_stays_unknown_even_with_only_records():
    """Every other rule of the search stays: a search stopped by code_search_seconds is UNKNOWN and refused."""
    with planted() as lab:
        lab.toml_lines.append("code_search_seconds = 0")
        lab.write_toml()
        path = folder(lab, "strategy_test_out", "loopv2_repro")
        names(lab, RECORDS[0], path)
        a = ask(T, lab, path)
        assert a.returncode == 1
        assert asked(lab)[path]["readers"].startswith("UNKNOWN: ")
        h = hold(lab, yes_notes(lab, path))
        assert h.returncode == 1 and lab.holds() == []


def test_planted_missing_code_root_stays_unknown():
    with planted() as lab:
        lab.toml_lines = [x for x in lab.toml_lines if not x.startswith("code_roots")]
        lab.toml_lines.append('code_roots = ["/no/such/root"]')
        lab.write_toml()
        path = folder(lab, "strategy_test_out", "wide_inputs")
        assert ask(T, lab, path).returncode == 1
        assert asked(lab)[path]["readers"].startswith("UNKNOWN: ")


# ---------------- property: hypothesis ----------------

QUICK = settings(max_examples=15, deadline=None, suppress_health_check=list(HealthCheck))


@QUICK
@given(recs=st.lists(st.sampled_from(RECORDS), max_size=4, unique=True),
       progs=st.lists(st.sampled_from(PROGRAMS + NEAR), max_size=3, unique=True))
def test_property_readers_are_exactly_the_files_outside_the_records(recs, progs):
    with planted() as lab:
        path = folder(lab, "strategy_test_out", "review_D2_04_qSOU0a")
        for r in recs:
            names(lab, r, path)
        want = sorted(names(lab, p, path) for p in progs)
        a = ask(T, lab, path)
        assert readers_rows(lab) == ([(path, f) for f in want] or [(path, "-")])
        assert a.returncode == (1 if want else 0)


# ---------------- recount: the record rule written again, with no fnmatch ----------------

def recount_is_record(code_root, fp):
    """Is fp one of DSK's records (ASK.md Job and Meanings decided 1), by plain string tests."""
    dsk = code_root + "/" + DSK + "/"
    if not fp.startswith(dsk):
        return False
    rest = fp[len(dsk):]
    first = rest.split("/")[0]
    if rest == "FOLDER_LEDGER_V1.tsv" or (first in ("trees_daily", "trees_hourly", "notes", "hourly_watch", "disk_manager")
                                         and "/" in rest):
        return True
    return rest.startswith("inventory/INV_") and rest.endswith(".tsv") and rest.count("/") == 1


@settings(max_examples=25, deadline=None, suppress_health_check=list(HealthCheck))
@given(places=st.lists(st.tuples(st.sampled_from(RECORDS + PROGRAMS + NEAR), st.integers(0, 2)), min_size=1, max_size=8))
def test_recount_readers_equal_a_second_count(places):
    with planted() as lab:
        paths = [folder(lab, "strategy_test_out", n) for n in ("FUOI", "STR_BUILD", "homeb2_vm")]
        made = {}
        for rel, i in places:
            made.setdefault(rel, set()).add(i)
        pairs = []
        for rel, idx in made.items():
            fp = put_file(lab, rel, "".join(inv_line(paths[i]) if rel.endswith(".tsv") else f"D{i} = '{paths[i]}'\n"
                                            for i in sorted(idx)))
            if not recount_is_record(lab.code, fp):
                pairs += [(paths[i], fp) for i in idx]
        have = {p for p, _ in pairs}
        a = ask(T, lab, *paths)
        assert readers_rows(lab) == sorted(pairs + [(p, "-") for p in paths if p not in have])
        assert a.returncode == (1 if pairs else 0)


def test_recount_everything_else_of_the_ask_is_as_released():
    """With no record file in the lab the new and the released program give the same ASK rows and READERS rows."""
    with planted() as lab:
        paths = [folder(lab, "strategy_test_out", n) for n in ("FUOI", "STR_BUILD", "news_hist_v1c")]
        for rel in PROGRAMS + NEAR:
            names(lab, rel, paths[0])
        names(lab, PROGRAMS[1], paths[1])
        got = []
        for mod in (OLD, T):
            r = ask(mod, lab, *paths)
            got.append((r.returncode, lab.ask_rows("labowner"), readers_rows(lab)))
            clear_out(lab)
        assert got[0] == got[1]


# ---------------- speed: ASK.md Speed budget, as the released version ----------------

def test_speed_search_is_as_fast_as_released():
    with planted() as lab:
        paths = [folder(lab, "strategy_test_out", f"S{i}") for i in range(5)]
        for k in range(120):
            put_file(lab, f"{DSK}/inventory/INV_2026120{k % 10}T{k:03d}.tsv", "".join(inv_line(p) for p in paths) * 20)
            put_file(lab, f"forensics/team/LAYERS/m{k}.py", "x = 1\n" * 200)
        took = {}
        for name, mod in (("old", OLD), ("new", T), ("old", OLD), ("new", T)):
            t0 = time.perf_counter()
            ask(mod, lab, *paths)
            took[name] = min(took.get(name, 1e9), time.perf_counter() - t0)
            clear_out(lab)
        assert took["new"] <= 1.5 * took["old"] + 0.5, took          # as released; 1.5x and 0.5 s are room for clock noise


# ---------------- real: DSK's record files as the lab stores them (real_sample) ----------------

def real_rows(path):
    with open(path) as fh:
        lines = [x.rstrip("\n").split("\t") for x in fh if x.strip() and not x.startswith("#")]
    return [dict(zip(lines[0], x)) for x in lines[1:]]


def test_real_inventory_file_as_stored_is_a_record():
    rows = real_rows(REAL_INV)
    assert list(rows[0])[:3] == ["kind", "drive", "folder"]
    real = "${DATA_DRIVE}/strategy_test_out/FUOI"                   # named in it: HOLD_DRY_LINES_20261212T093538Z.txt line 15
    with planted() as lab:
        path = folder(lab, "strategy_test_out", "FUOI")
        dst = os.path.join(lab.code, DSK, "inventory", os.path.basename(REAL_INV))
        os.makedirs(os.path.dirname(dst))
        shutil.copyfile(REAL_INV, dst)
        with open(dst) as fh:
            assert real in fh.read()
        assert (path, dst) in released_rows(lab, path)                 # the released search counts the real record
        a = ask(T, lab, path)
        assert a.returncode == 0, a.stdout
        assert readers_rows(lab) == [(path, "-")]


def test_real_inventory_file_beside_dsk_and_layers_programs_examples_2_and_3():
    assert os.path.isdir(REAL_DSK)
    with planted() as lab:
        path = folder(lab, "strategy_test_out", "FUOI")
        dst = os.path.join(lab.code, DSK, "inventory", os.path.basename(REAL_INV))
        os.makedirs(os.path.dirname(dst))
        shutil.copyfile(REAL_INV, dst)
        lay = names(lab, "forensics/team/LAYERS/lay.py", path)
        assert ask(T, lab, path).returncode == 1
        assert readers_rows(lab) == [(path, lay)]                        # Example 2 on the real record
        tool = names(lab, DSK + "/tools/scan.py", path)
        h = hold(lab, yes_notes(lab, path))
        assert h.returncode == 1 and lab.holds() == []
        assert readers_rows(lab) == sorted([(path, lay), (path, tool)])  # Example 3: the DSK program still counts
