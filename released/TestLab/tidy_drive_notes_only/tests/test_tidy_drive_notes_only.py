"""T2 tests of tidy_drive_notes_only (tester5, 2026-12-10), from SCOPE.md, ASK.md (request, design, ruling 1) and answers.toml.

The tool is an edition of tools/disk/tidy_drive.py: it finds its lab from its own place (LAB/tools/tidy_drive.py), as the
lab's planted tests TD1-TD24 run it (tools/tests/run_tests.py _td_lab). So every test builds a planted lab in a temp folder:
lab/tools/tidy_drive.py (a copy of src/tidy_drive.py), lab/team.toml [tidy_drive], lab/approved/tidy/YES_*.tsv, a planted
drive and a planted code root. Nothing here touches ${DATA_DRIVE} (card R6).
Real formats copied from the lab's own receipts: ops/tidy/receipts/HOLD_20261209T174835Z.tsv (path, hold_path, bytes, files,
newest_utc, owner, said_utc, said_by, yes_file, status) and PURGE_20261209T174835Z.tsv (hold_file, original, bytes, status).
The two example files are the request's: INPUT_RUNS_ETH_SEP_MAY.parquet (9,952 bytes) and
editions/PRICE_WORDS_V1_3_PQRUN_AM/ARCHITECTURE.md (6,537 bytes).
"""
import ast
import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st


def find_home():
    """The tool's home: the first parent of this file that holds ASK.md and answers.toml (works from mutmut copies too)."""
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        if os.path.isfile(os.path.join(d, "answers.toml")) and os.path.isdir(os.path.join(d, "tests")):
            return d
        d = os.path.dirname(d)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


HOME = find_home()
SRC = os.path.join(HOME, "src", "tidy_drive.py")
def read_note_ext():
    """NOTE_EXT as the tool's src assigns it at module level (ruling 2), read by ast with no import; () with no src yet."""
    if not os.path.isfile(SRC):
        return ()
    with open(SRC, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "NOTE_EXT" for t in node.targets):
            return tuple(ast.literal_eval(node.value))
    raise AssertionError(f"no module-level NOTE_EXT in {SRC}")


NOTE_EXT = read_note_ext()   # ruling 2: what a note is comes from the tool's NOTE_EXT as it stands
PARQ = "INPUT_RUNS_ETH_SEP_MAY.parquet"
ARCH = os.path.join("editions", "PRICE_WORDS_V1_3_PQRUN_AM", "ARCHITECTURE.md")
OLD = "20261201T000000Z"
SEARCH_LINE = re.compile(r"code search: (\d+) roots, (\d+) files read in ([\d.]+) s, (\d+) skipped")


class Lab:
    """A planted lab: drive with the am3 folder, a code root, team.toml and the tool copy."""

    def __init__(self, keep_small_mb=5, code=True, code_roots=None, extra_toml=""):
        if not os.path.isfile(SRC):
            pytest.fail(f"no tool yet: {SRC} does not exist")
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="tidy_notes_"))
        self.lab = os.path.join(self.tmp, "lab")
        self.drv = os.path.join(self.tmp, "drive")
        self.code = os.path.join(self.tmp, "code")
        self.am3 = os.path.join(self.drv, "LAB_DATA", "ONE_PLACE", "am3")
        os.makedirs(os.path.join(self.lab, "tools"))
        os.makedirs(os.path.join(self.lab, "approved", "tidy"))
        os.makedirs(os.path.join(self.tmp, "jobs"))
        os.makedirs(os.path.join(self.tmp, "hist"))
        os.makedirs(self.code)
        os.makedirs(os.path.join(self.drv, "other"))
        shutil.copy(SRC, os.path.join(self.lab, "tools", "tidy_drive.py"))
        self.small = keep_small_mb
        roots = [self.code] if code_roots is None else code_roots
        lines = [
            "[tidy_drive]",
            f'reach = ["{self.drv}"]',
            "hold_hours = 24",
            f"keep_small_mb = {keep_small_mb}",
            f'never = ["{self.drv}/other/never_here"]',
            'never_words = ["lab_days"]',
            f'watch_files = ["{self.tmp}/jobs"]',
            f'trees = {{ d = "{self.tmp}/TREE_NOW_d.tsv" }}',
            f'tree_history = "{self.tmp}/hist"',
            f'tree_roots = {{ d = "{self.drv}" }}',
            f'ledger = "{self.tmp}/LEDGER.tsv"',
        ]
        if code:
            lines.append("code_roots = [" + ", ".join(f'"{r}"' for r in roots) + "]")
        self.toml_lines = lines
        self.write_toml(extra_toml)

    def write_toml(self, extra=""):
        with open(os.path.join(self.lab, "team.toml"), "w") as f:
            f.write("\n".join(self.toml_lines) + "\n" + extra)

    def plant_examples(self, link=True):
        """The request's two files (exact sizes) and a folder link, inside the am3 folder."""
        put(os.path.join(self.am3, PARQ), 9_952)
        put(os.path.join(self.am3, ARCH), 6_537, text=True)
        if link:
            os.symlink(os.path.join(self.drv, "other"), os.path.join(self.am3, "to_other"))

    def run(self, *args):
        return subprocess.run([sys.executable, os.path.join(self.lab, "tools", "tidy_drive.py"), *args],
                              capture_output=True, text=True, timeout=600)

    def yes(self, name, paths, keep=None):
        p = os.path.join(self.lab, "approved", "tidy", name)
        with open(p, "w") as f:
            head = "path\towner\tsaid_utc\tsaid_by\tsource" + ("\tkeep" if keep is not None else "")
            f.write(head + "\n")
            for x in paths:
                f.write(f"{x}\towner\t2026-12-10T17:00Z\towner\tthread" + (f"\t{keep}" if keep is not None else "") + "\n")
        return p

    def receipts(self):
        return os.path.join(self.lab, "ops", "tidy", "receipts")

    def holds(self):
        return sorted(d for d in os.listdir(self.drv) if d.startswith("_HOLD_TIDY_"))

    def age_holds(self):
        """Make every hold older than hold_hours, as TD6 does: rename the hold folder and its receipt to an old stamp."""
        rp = self.receipts()
        for i, d in enumerate(self.holds()):
            stamp = d[len("_HOLD_TIDY_"):]
            old = OLD[:-3] + f"{i:02d}Z"
            os.rename(os.path.join(self.drv, d), os.path.join(self.drv, "_HOLD_TIDY_" + old))
            src = os.path.join(rp, f"HOLD_{stamp}.tsv")
            with open(src) as f:
                txt = f.read().replace(stamp, old)
            os.remove(src)
            with open(os.path.join(rp, f"HOLD_{old}.tsv"), "w") as f:
                f.write(txt)

    def purge_rows(self):
        rows = []
        for n in sorted(os.listdir(self.receipts())):
            if n.startswith("PURGE_") and n.endswith(".tsv"):
                rows += read_tsv(os.path.join(self.receipts(), n))
        return rows

    def ask_rows(self, owner="owner"):
        d = os.path.join(self.lab, "ops", "tidy", "asks")
        fs = sorted(n for n in os.listdir(d) if n.startswith(f"ASK_{owner}_")) if os.path.isdir(d) else []
        assert fs, f"no ask file in {d}"
        return read_tsv(os.path.join(d, fs[-1]))

    def hold_rows(self):
        rows = []
        for n in sorted(os.listdir(self.receipts())):
            if n.startswith("HOLD_") and n.endswith(".tsv"):
                rows += read_tsv(os.path.join(self.receipts(), n))
        return rows

    def done(self):
        for root, dirs, _ in os.walk(self.tmp):
            for d in dirs:
                p = os.path.join(root, d)
                if not os.path.islink(p):
                    os.chmod(p, 0o755)
        shutil.rmtree(self.tmp, ignore_errors=True)


def put(path, size, text=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write((b"# note line\n" * (size // 12 + 1))[:size] if text else b"\x01" * size)


def read_tsv(path):
    with open(path, newline="") as f:
        lines = [x for x in f.read().splitlines() if x and not x.startswith("#")]
    if not lines:
        return []
    head = lines[0].split("\t")
    return [dict(zip(head, x.split("\t"))) for x in lines[1:] if len(x.split("\t")) >= len(head) - 2]


def status_of(rows, original):
    got = [r.get("status", "") for r in rows if r.get("original") == original]
    assert len(got) == 1, f"{original}: {len(got)} purge rows: {rows[:5]}"
    return got[0]


def hold_and_purge(lab, paths, keep=None, name="YES_owner_T.tsv"):
    y = lab.yes(name, paths, keep=keep)
    h = lab.run("hold", y)
    assert h.returncode == 0, h.stdout[-800:] + h.stderr[-800:]
    lab.age_holds()
    p = lab.run("purge")
    assert p.returncode == 0, p.stdout[-800:] + p.stderr[-800:]
    return h, p


def refused_lines(out, path, words):
    return [x for x in out.splitlines() if "REFUSED" in x and path in x and words in x]


@pytest.fixture
def lab():
    lab = Lab()
    yield lab
    lab.done()


# ---------------- known answers: the request's Examples 1 and 2, the design's steps 2, 4, 6, 7 ----------------

def test_known_example1_keep_notes_deletes_data_puts_back_note_and_link(lab):
    lab.plant_examples()
    _, p = hold_and_purge(lab, [lab.am3], keep="notes")
    rows = lab.purge_rows()
    parq, arch, link = os.path.join(lab.am3, PARQ), os.path.join(lab.am3, ARCH), os.path.join(lab.am3, "to_other")
    assert status_of(rows, parq).startswith("DELETED")
    assert status_of(rows, arch) == "PUT_BACK"
    assert status_of(rows, link) == "PUT_BACK"
    assert not os.path.exists(parq)
    assert os.path.isfile(arch) and os.path.getsize(arch) == 6_537
    assert os.path.islink(link)
    assert "keep = notes rows: 1 small files deleted" in p.stdout
    assert p.stdout.strip().splitlines()[-1].startswith("purge:")


def test_known_example2_no_keep_puts_back_both_as_today(lab):
    lab.plant_examples()
    _, p = hold_and_purge(lab, [lab.am3], keep=None)
    rows = lab.purge_rows()
    assert status_of(rows, os.path.join(lab.am3, PARQ)) == "PUT_BACK"
    assert status_of(rows, os.path.join(lab.am3, ARCH)) == "PUT_BACK"
    assert os.path.getsize(os.path.join(lab.am3, PARQ)) == 9_952
    assert "keep = notes rows" not in p.stdout


def test_known_empty_keep_column_works_as_today(lab):
    lab.plant_examples()
    hold_and_purge(lab, [lab.am3], keep="")
    rows = lab.purge_rows()
    assert status_of(rows, os.path.join(lab.am3, PARQ)) == "PUT_BACK"
    assert os.path.isfile(os.path.join(lab.am3, PARQ))


def test_known_hold_receipt_carries_keep_last(lab):
    lab.plant_examples()
    y = lab.yes("YES_owner_K.tsv", [lab.am3], keep="notes")
    h = lab.run("hold", y)
    assert h.returncode == 0, h.stdout[-800:]
    rp = lab.receipts()
    rec = [n for n in os.listdir(rp) if n.startswith("HOLD_")]
    with open(os.path.join(rp, rec[0])) as f:
        head = f.readline().rstrip("\n").split("\t")
    assert head[-1] == "keep"
    assert head[:10] == ["path", "hold_path", "bytes", "files", "newest_utc", "owner", "said_utc", "said_by", "yes_file", "status"]
    row = [r for r in lab.hold_rows() if r["path"] == lab.am3]
    assert len(row) == 1 and row[0]["keep"] == "notes" and row[0]["status"] == "HELD"


def test_known_old_hold_receipt_without_keep_puts_back_as_today(lab):
    lab.plant_examples()
    y = lab.yes("YES_owner_O.tsv", [lab.am3], keep="notes")
    assert lab.run("hold", y).returncode == 0
    rp = lab.receipts()
    for n in os.listdir(rp):   # turn the receipt into an old one: drop the keep column
        if n.startswith("HOLD_"):
            with open(os.path.join(rp, n)) as f:
                lines = f.read().splitlines()
            head = lines[0].split("\t")
            k = head.index("keep")
            with open(os.path.join(rp, n), "w") as f:
                for x in lines:
                    c = x.split("\t")
                    f.write("\t".join(c[:k] + c[k + 1:]) + "\n")
    lab.age_holds()
    p = lab.run("purge")
    assert p.returncode == 0, p.stdout[-800:] + p.stderr[-800:]
    rows = lab.purge_rows()
    assert status_of(rows, os.path.join(lab.am3, PARQ)) == "PUT_BACK"
    assert status_of(rows, os.path.join(lab.am3, ARCH)) == "PUT_BACK"


def test_known_keep_value_is_stripped_and_lowered(lab):
    lab.plant_examples(link=False)
    hold_and_purge(lab, [lab.am3], keep=" Notes ")
    rows = lab.purge_rows()
    assert status_of(rows, os.path.join(lab.am3, PARQ)).startswith("DELETED")
    assert status_of(rows, os.path.join(lab.am3, ARCH)) == "PUT_BACK"


def test_known_big_note_is_deleted_as_today(lab):
    lab.plant_examples(link=False)
    big = os.path.join(lab.am3, "BIG_NOTES.md")
    put(big, 6 * 1024 * 1024, text=True)
    hold_and_purge(lab, [lab.am3], keep="notes")
    rows = lab.purge_rows()
    assert status_of(rows, big).startswith("DELETED")
    assert not os.path.exists(big)


def test_known_note_ext_is_case_insensitive(lab):
    lab.plant_examples(link=False)
    up = os.path.join(lab.am3, "README.MD")
    put(up, 100, text=True)
    hold_and_purge(lab, [lab.am3], keep="notes")
    assert status_of(lab.purge_rows(), up) == "PUT_BACK"
    assert os.path.isfile(up)


def test_known_ask_keep_notes_writes_keep_readers_and_frees_more():
    lab = Lab(keep_small_mb=100)
    try:
        lab.plant_examples(link=False)
        put(os.path.join(lab.am3, "DATA_90MB.bin"), 90_000_000)
        a0 = lab.run("ask", "owner", "--why", "test runs, nothing reads them", lab.am3)
        assert a0.returncode == 0, a0.stdout[-800:] + a0.stderr[-800:]
        r0 = [r for r in lab.ask_rows() if r.get("path") == lab.am3]
        time.sleep(1.1)
        a1 = lab.run("ask", "owner", "--why", "test runs, nothing reads them", "--keep", "notes", lab.am3)
        assert a1.returncode == 0, a1.stdout[-800:] + a1.stderr[-800:]
        r1 = [r for r in lab.ask_rows() if r.get("path") == lab.am3]
        assert len(r0) == 1 and len(r1) == 1
        assert r0[0]["keep"] == "" and r0[0]["readers"] == "-"
        assert r1[0]["keep"] == "notes" and r1[0]["readers"] == "-"
        assert float(r0[0]["frees_gb"]) < 0.01
        assert 0.08 <= float(r1[0]["frees_gb"]) <= 0.1
        assert "keep = notes: only notes go back" in a1.stdout
        assert a1.stdout.strip().splitlines()[-1].startswith("ask:")
        assert SEARCH_LINE.search(a1.stdout)
        assert not SEARCH_LINE.search(a0.stdout)
    finally:
        lab.done()


def test_known_ask_file_columns_new_last(lab):
    lab.plant_examples()
    a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
    assert a.returncode == 0, a.stdout[-800:]
    d = os.path.join(lab.lab, "ops", "tidy", "asks")
    f = sorted(os.listdir(d))[-1]
    with open(os.path.join(d, f)) as fh:
        head = [x for x in fh.read().splitlines() if x and not x.startswith("#")][0].split("\t")
    assert head == ["path", "gb", "frees_gb", "newest_utc", "files", "why", "in_use", "keep", "readers"]


# ---------------- planted: wrong inputs the tool must refuse (request Example 3, design steps 1-5, ruling 1) ----------------

def plant_reader(lab, name="x.py", text="DATA = 'ONE_PLACE/am3'\n", sub=""):
    p = os.path.join(lab.code, sub, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(text)
    return p


def test_planted_example3_reader_named_by_ask_and_refused_by_hold(lab):
    lab.plant_examples()
    plant_reader(lab)
    a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
    assert a.returncode == 1
    row = [r for r in lab.ask_rows() if r.get("path") == lab.am3]
    assert len(row) == 1 and "x.py" in row[0]["readers"] and row[0]["keep"] == "notes"
    assert "1 paths have readers or UNKNOWN (hold will refuse them)" in a.stdout
    y = lab.yes("YES_owner_R.tsv", [lab.am3], keep="notes")
    h = lab.run("hold", y)
    assert h.returncode == 1
    lines = refused_lines(h.stdout, lab.am3, "code names it (")
    assert len(lines) == 1 and "x.py" in lines[0]
    assert os.path.isfile(os.path.join(lab.am3, PARQ)) and lab.holds() == []


def test_planted_dry_hold_prints_same_refusal(lab):
    lab.plant_examples()
    plant_reader(lab)
    y = lab.yes("YES_owner_D.tsv", [lab.am3], keep="notes")
    h = lab.run("hold", y, "--dry")
    assert h.returncode == 1 and len(refused_lines(h.stdout, lab.am3, "code names it (")) == 1


def test_planted_full_path_is_a_reader(lab):
    lab.plant_examples()
    plant_reader(lab, "y.sh", f"ls {lab.am3}\n")
    a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
    assert a.returncode == 1 and "y.sh" in lab.ask_rows()[0]["readers"]


def test_planted_longer_name_is_not_a_reader(lab):
    lab.plant_examples()
    plant_reader(lab, "x.py", "DATA = 'ONE_PLACE/am3_old'\n")
    a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
    assert a.returncode == 0, a.stdout[-800:]
    assert lab.ask_rows()[0]["readers"] == "-"
    y = lab.yes("YES_owner_L.tsv", [lab.am3], keep="notes")
    assert lab.run("hold", y).returncode == 0
    assert len(lab.holds()) == 1


def test_planted_file_inside_path_is_not_a_reader():
    lab = Lab(code_roots=None)
    try:
        lab.toml_lines[-1] = f'code_roots = ["{lab.code}", "{lab.drv}"]'   # the drive is a root too, so am3's own file is seen
        lab.write_toml()
        lab.plant_examples(link=False)
        with open(os.path.join(lab.am3, "run_am3.py"), "w") as f:
            f.write("OUT = 'ONE_PLACE/am3'\n")
        a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
        assert a.returncode == 0, a.stdout[-800:]
        assert lab.ask_rows()[0]["readers"] == "-"
    finally:
        lab.done()


def test_planted_reader_added_after_ask_caught_at_hold(lab):
    lab.plant_examples()
    a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
    assert a.returncode == 0 and lab.ask_rows()[0]["readers"] == "-"
    plant_reader(lab, "late.py")
    y = lab.yes("YES_owner_A.tsv", [lab.am3], keep="notes")
    h = lab.run("hold", y)
    assert h.returncode == 1
    lines = refused_lines(h.stdout, lab.am3, "code names it (")
    assert len(lines) == 1 and "late.py" in lines[0]
    assert lab.holds() == []


@pytest.mark.parametrize("case", ["missing_root", "no_code_roots", "zero_seconds", "empty_roots"])
def test_planted_unknown_readers_refused_by_hold(case):
    lab = Lab(code=case != "no_code_roots",
              code_roots={"missing_root": None, "zero_seconds": None, "empty_roots": [], "no_code_roots": None}[case])
    try:
        if case == "missing_root":
            lab.toml_lines[-1] = f'code_roots = ["{lab.tmp}/no_such_root"]'
        if case == "zero_seconds":
            lab.toml_lines.append("code_search_seconds = 0")
            for i in range(50):
                plant_reader(lab, f"f{i}.py", "x = 1\n")
        lab.write_toml()
        lab.plant_examples()
        a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
        assert a.returncode == 1
        row = lab.ask_rows()[0]
        assert row["readers"].startswith("UNKNOWN: ")
        assert "1 paths have readers or UNKNOWN" in a.stdout
        y = lab.yes("YES_owner_U.tsv", [lab.am3], keep="notes")
        h = lab.run("hold", y)
        assert h.returncode == 1
        assert len(refused_lines(h.stdout, lab.am3, "readers UNKNOWN (")) == 1
        assert lab.holds() == [] and os.path.isfile(os.path.join(lab.am3, PARQ))
    finally:
        lab.done()


def test_planted_unreadable_root_is_unknown():
    lab = Lab()
    try:
        lab.plant_examples()
        locked = os.path.join(lab.code, "locked")
        os.makedirs(locked)
        plant_reader(lab, "x.py", "x = 1\n", sub="locked")
        os.chmod(locked, 0)
        a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
        assert a.returncode == 1
        assert lab.ask_rows()[0]["readers"].startswith("UNKNOWN: ")
        y = lab.yes("YES_owner_V.tsv", [lab.am3], keep="notes")
        h = lab.run("hold", y)
        assert h.returncode == 1 and len(refused_lines(h.stdout, lab.am3, "readers UNKNOWN (")) == 1
        assert lab.holds() == []
    finally:
        lab.done()


def test_planted_keep_all_refused_at_hold(lab):
    lab.plant_examples()
    y = lab.yes("YES_owner_B.tsv", [lab.am3], keep="all")
    h = lab.run("hold", y)
    assert h.returncode == 1
    assert len(refused_lines(h.stdout, lab.am3, "keep = all is not empty or notes")) == 1
    assert lab.holds() == [] and os.path.isfile(os.path.join(lab.am3, PARQ))


def test_planted_ask_keep_other_than_notes_refused(lab):
    lab.plant_examples()
    a = lab.run("ask", "owner", "--why", "w", "--keep", "all", lab.am3)
    assert a.returncode != 0
    d = os.path.join(lab.lab, "ops", "tidy", "asks")
    assert not os.path.isdir(d) or os.listdir(d) == []


def test_planted_code_skip_folder_is_never_read():
    lab = Lab(extra_toml='code_skip = ["skipme", "_old_*"]\n')
    try:
        lab.plant_examples()
        plant_reader(lab, "x.py", sub="skipme")
        plant_reader(lab, "y.py", sub="_old_2026")
        plant_reader(lab, "z.py", "x = 1\n")
        a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
        assert a.returncode == 0, a.stdout[-800:]
        assert lab.ask_rows()[0]["readers"] == "-"
    finally:
        lab.done()


def test_planted_non_code_ext_and_big_file_are_not_read(lab):
    lab.plant_examples()
    plant_reader(lab, "x.bin")
    put(os.path.join(lab.code, "big.py"), 2_100_000, text=True)
    with open(os.path.join(lab.code, "big.py"), "a") as f:
        f.write("\nP = 'ONE_PLACE/am3'\n")
    a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
    assert a.returncode == 0, a.stdout[-800:]
    assert lab.ask_rows()[0]["readers"] == "-"


def test_planted_unopenable_code_file_is_skipped_not_unknown(lab):
    lab.plant_examples()
    p = plant_reader(lab, "shut.py", "x = 1\n")
    os.chmod(p, 0)
    a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
    assert a.returncode == 0, a.stdout[-800:]
    assert lab.ask_rows()[0]["readers"] == "-"
    m = SEARCH_LINE.search(a.stdout)
    assert m and int(m.group(4)) >= 1


def test_planted_readers_sorted_and_cut_at_five(lab):
    lab.plant_examples()
    for n in ["g", "c", "a", "f", "b", "e", "d"]:
        plant_reader(lab, f"{n}.py")
    a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
    assert a.returncode == 1
    rd = lab.ask_rows()[0]["readers"]
    parts = rd.split("; ")
    assert len(parts) == 6 and parts[-1] == "+2 more"
    names = [os.path.basename(x) for x in parts[:5]]
    assert names == ["a.py", "b.py", "c.py", "d.py", "e.py"]


# ---------------- property: hypothesis, rules that always hold ----------------

NAME = st.text(alphabet="abcdefghijklmnopqrstuvwxyz0123456789_", min_size=1, max_size=10)
EXT = st.sampled_from(list(NOTE_EXT) + [".parquet", ".bin", ".npy", ".pkl", ".log", ".MD", ".Txt"])


@settings(max_examples=6, deadline=None, suppress_health_check=list(HealthCheck))
@given(files=st.dictionaries(st.tuples(NAME, EXT), st.integers(min_value=1, max_value=200_000), min_size=1, max_size=8))
def test_property_notes_purge_puts_back_exactly_small_notes(files):
    lab = Lab()
    try:
        made = {}
        for (n, e), size in files.items():
            p = os.path.join(lab.am3, n + e)
            if p.lower() in {x.lower() for x in made}:
                continue
            put(p, size)
            made[p] = size
        hold_and_purge(lab, [lab.am3], keep="notes")
        rows = lab.purge_rows()
        for p in made:
            want_back = p.lower().endswith(NOTE_EXT)
            got = status_of(rows, p)
            assert (got == "PUT_BACK") == want_back, (p, got)
            assert got == "PUT_BACK" or got.startswith("DELETED")
            assert os.path.exists(p) == want_back
    finally:
        lab.done()


@settings(max_examples=6, deadline=None, suppress_health_check=list(HealthCheck))
@given(keep=st.sampled_from(["notes", "NOTES", " notes", "Notes ", "\tnoTes"]))
def test_property_keep_notes_any_case_and_space(keep):
    lab = Lab()
    try:
        lab.plant_examples(link=False)
        hold_and_purge(lab, [lab.am3], keep=keep.replace("\t", " "))
        assert status_of(lab.purge_rows(), os.path.join(lab.am3, PARQ)).startswith("DELETED")
    finally:
        lab.done()


@settings(max_examples=6, deadline=None, suppress_health_check=list(HealthCheck))
@given(keep=st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=8).filter(lambda k: k != "notes"))
def test_property_other_keep_values_always_refused(keep):
    lab = Lab()
    try:
        lab.plant_examples(link=False)
        y = lab.yes("YES_owner_P.tsv", [lab.am3], keep=keep)
        h = lab.run("hold", y)
        assert h.returncode == 1
        assert len(refused_lines(h.stdout, lab.am3, f"keep = {keep} is not empty or notes")) == 1
        assert lab.holds() == []
    finally:
        lab.done()


# ---------------- recount: separate code recounts what the purge must do ----------------

def recount_statuses(root, small_bytes):
    """Expected PURGE status per file, by plain walking: a link or a NOTE_EXT name under the small size goes back."""
    want = {}
    for d, dirs, files in os.walk(root, followlinks=False):
        for n in dirs + files:
            p = os.path.join(d, n)
            if os.path.islink(p):
                want[p] = "PUT_BACK"
            elif os.path.isfile(p):
                back = os.path.getsize(p) < small_bytes and n.lower().endswith(NOTE_EXT)
                want[p] = "PUT_BACK" if back else "DELETED"
    return want


def test_recount_purge_statuses_and_counts(lab):
    lab.plant_examples()
    put(os.path.join(lab.am3, "runs", "a.npy"), 3000)
    put(os.path.join(lab.am3, "runs", "notes.txt"), 300, text=True)
    put(os.path.join(lab.am3, "runs", "cfg.json"), 200, text=True)
    put(os.path.join(lab.am3, "runs", "huge.bin"), 6 * 1024 * 1024)
    put(os.path.join(lab.am3, "deep", "x", "y.pkl"), 5000)
    put(os.path.join(lab.am3, "deep", "x", "plan.toml"), 50, text=True)
    want = recount_statuses(lab.am3, lab.small * 1024 * 1024)
    _, p = hold_and_purge(lab, [lab.am3], keep="notes")
    rows = lab.purge_rows()
    got = {}
    for r in rows:
        s = r["status"]
        got[r["original"]] = "DELETED" if s.startswith("DELETED") else s
    wrong = {k: (want[k], got.get(k)) for k in want if got.get(k) != want[k]}
    assert not wrong, wrong
    small_del = [k for k, v in want.items() if v == "DELETED" and not k.endswith("huge.bin")]
    assert len(small_del) == 3
    assert f"keep = notes rows: {len(small_del)} small files deleted" in p.stdout
    for k, v in want.items():
        assert os.path.lexists(k) == (v == "PUT_BACK"), k


def test_recount_ask_frees_by_hard_link_rule():
    lab = Lab(keep_small_mb=100)
    try:
        lab.plant_examples(link=False)
        inside = os.path.join(lab.am3, "DATA_60MB.bin")
        linked = os.path.join(lab.am3, "LINKED_40MB.bin")
        put(inside, 60_000_000)
        put(linked, 40_000_000)
        os.link(linked, os.path.join(lab.drv, "other", "kept_name.bin"))
        a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
        assert a.returncode == 0, a.stdout[-800:]
        frees = float(lab.ask_rows()[0]["frees_gb"])
        blocks = os.stat(inside).st_blocks * 512 + os.stat(os.path.join(lab.am3, PARQ)).st_blocks * 512
        assert abs(frees - blocks / 1e9) < 0.011 or abs(frees - blocks / 2**30) < 0.011
        assert frees < 0.08   # the 40 MB file hard-linked from outside is not counted
    finally:
        lab.done()


# ---------------- speed: the code search line and its limit (design Speed budget, N1, N7) ----------------

def test_speed_code_search_of_3000_files_under_limit(lab):
    lab.plant_examples()
    for i in range(3000):
        sub = os.path.join(lab.code, f"pkg{i // 100}")
        os.makedirs(sub, exist_ok=True)
        with open(os.path.join(sub, f"m{i}.py"), "w") as f:
            f.write(f"X{i} = 'ONE_PLACE/other{i}'\n" * 20)
    t0 = time.monotonic()
    a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3)
    secs = time.monotonic() - t0
    assert a.returncode == 0, a.stdout[-800:]
    m = SEARCH_LINE.search(a.stdout)
    assert m and int(m.group(1)) == 1 and int(m.group(2)) >= 3000
    assert float(m.group(3)) < 90 and secs < 90
    assert lab.ask_rows()[0]["readers"] == "-"


def test_speed_one_walk_for_many_paths(lab):
    lab.plant_examples()
    others = []
    for i in range(20):
        p = os.path.join(lab.drv, "LAB_DATA", "ONE_PLACE", f"set{i:02d}")
        put(os.path.join(p, "a.bin"), 100)
        others.append(p)
    for i in range(500):
        plant_reader(lab, f"m{i}.py", "x = 1\n")
    a = lab.run("ask", "owner", "--why", "w", "--keep", "notes", lab.am3, *others)
    assert a.returncode == 0, a.stdout[-800:]
    found = SEARCH_LINE.findall(a.stdout)
    assert len(found) == 1 and int(found[0][1]) >= 500
