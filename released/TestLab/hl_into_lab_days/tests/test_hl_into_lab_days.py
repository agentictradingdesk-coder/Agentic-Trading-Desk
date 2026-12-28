"""Tests of hl_into_lab_days, written before the code (T2, tester8, 2026-12-12).

Sources: answers.toml (claims, output_row, command), decisions.toml, ARCHITECTURE.md, rulings 1, 2 and 4.
Planted stores copy the real layout read on 12 Dec: RESULT_D.tsv "J20274467 rc 0 2026-12-11T12:51:06Z BUILT",
BUILT_D.ok line 1 "# BUILT 20261210 (...): 131 parts, ...", live_hl part folders holding index.json
(part, day int, readings, format.edition 3, format.rule "C1 as-of (lab3/asof.py)") and block files named by
16 hex characters. The tool is called in-process with sys.argv set, so planted faults count.
"""
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from collections import namedtuple
from pathlib import Path

import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

import hl_into_lab_days

PARTS = ["X1.HLFLOWX", "X1.HLLIQX", "X1.HLPOSM", "X1.HLPOSX", "X1.HLPX"]
# ask, Example 1 and Output: codes per part on day 20261210, sum 64
CODES = {"X1.HLFLOWX": 16, "X1.HLLIQX": 15, "X1.HLPOSM": 12, "X1.HLPOSX": 14, "X1.HLPX": 7}
OTHER = ["BASE.A2", "X1.BOOKX", "PCT"]          # planted non-HL parts of a lab day
RULE = "C1 as-of (lab3/asof.py)"
RULES_VERSION = "3 " + RULE                       # answers.toml output_row: edition and rule as stored
WRITE_26OCT = "4b7329b4ffebfe0e"                  # ask, Example 3; decisions.toml, the first day
CAP = 500000000                                   # decisions.toml, the cap
FLOOR = 150000000000                              # decisions.toml, the floor
COLUMNS = ["day", "part", "verdict", "bytes", "index_json", "codes", "other_parts_same", "hl_job",
           "sha16", "rules_version"]
TOOL = Path(hl_into_lab_days.__file__).resolve()

REAL_RESULTS = Path("${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/hl")
REAL_BUILT = Path("${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics/team/LAYERS/notes/built")
REAL_LIVE = Path("${HOME_DIR}/volat_store/live_hl/days")
REAL_LAB = Path("${HOME_DIR}/volat_store/lab_days")

Usage = namedtuple("Usage", "total used free")


# ---------- planted stores ----------

def index_doc(part, day, n_codes, edition=3):
    readings = {f"{part}.Q{i:02d}": {"kind": "CLOCK", "files": {"v": f"{i:016x}"}, "step": 5}
                for i in range(1, n_codes + 1)}
    return {"built_utc": "2026-12-11T12:50:43Z", "code_sha16": {"lab3/write.py": "99e43dc0bc01f55a"},
            "day": int(day), "format": {"edition": edition, "rule": RULE, "store": "lab_days"},
            "part": part, "readings": readings}


def plant_part(folder, part, day, n_codes, seed, n_files=3, size=2000):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.json").write_text(json.dumps(index_doc(part, day, n_codes)))
    rng = random.Random(seed)
    for _ in range(n_files):
        name = "%016x" % rng.getrandbits(64)
        (folder / name).write_bytes(rng.randbytes(size))


class World:
    """Planted RESULT, BUILT, live_hl and lab_days roots under one tmp folder."""

    def __init__(self, root):
        self.root = Path(root)
        self.results = self.root / "notes" / "hl"
        self.built = self.root / "notes" / "built"
        self.live = self.root / "live_hl" / "days"
        self.lab = self.root / "lab_days"
        self.out = self.root / "out"
        for p in (self.results, self.built, self.live, self.lab):
            p.mkdir(parents=True, exist_ok=True)

    def day(self, day, result="rc 0 2026-12-11T12:51:06Z BUILT", job="J20274467", built=True, live=True,
            parts=PARTS, seed=1):
        if result is not None:
            (self.results / f"RESULT_{day}.tsv").write_text(f"{job} {result}\n")
        if built:
            (self.built / f"BUILT_{day}.ok").write_text(
                f"# BUILT {day} (built_marker_v2 8a0e58b51320d23f): 131 parts, every one with its index.json\n"
                "BASE.A2\t0642e45a86a5dbdd\n")
        if live:
            for i, part in enumerate(parts):
                plant_part(self.live / f"day={day}" / part, part, day, CODES.get(part, 3), seed * 100 + i)
        for i, part in enumerate(OTHER):
            f = self.lab / f"day={day}" / part
            f.mkdir(parents=True, exist_ok=True)
            (f / "index.json").write_text(json.dumps(index_doc(part, day, 2)))
            (f / ("%016x" % (i + 7))).write_bytes(b"other part block %d" % i)

    def argv(self, days, parts=PARTS, cap=CAP, floor=0, out=None):
        a = []
        for d in days:
            a += ["--day", str(d)]
        return a + ["--results-dir", str(self.results), "--built-dir", str(self.built), "--live-hl", str(self.live),
                    "--lab-days", str(self.lab), "--parts", ",".join(parts), "--cap-bytes", str(cap),
                    "--floor-bytes", str(floor), "--out", str(out or self.out)]


def run_tool(monkeypatch, argv):
    """The tool's main in-process, with sys.argv set; returns the exit code."""
    monkeypatch.setattr(sys, "argv", [str(TOOL)] + [str(x) for x in argv])
    try:
        rc = hl_into_lab_days.main()
    except SystemExit as e:
        rc = e.code
    return 0 if rc is None else rc


def receipt(out, day):
    p = Path(out) / f"hl_into_lab_days_{day}.parquet"
    assert p.is_file(), f"no receipt {p}"
    return {r["part"]: r for r in pq.ParquetFile(p).read().to_pylist()}


def tree(root):
    """Every file under root with its sha256, and every folder."""
    root = Path(root)
    files, dirs = {}, set()
    for dp, dn, fn in os.walk(root):
        for d in dn:
            dirs.add(os.path.relpath(os.path.join(dp, d), root))
        for f in fn:
            p = os.path.join(dp, f)
            files[os.path.relpath(p, root)] = hashlib.sha256(Path(p).read_bytes()).hexdigest()
    return files, dirs


def part_files(folder):
    folder = Path(folder)
    return sorted(str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file())


def recount_sha16(folder):
    """sha256 over the part files in name order, first 16 hex (answers.toml output_row, Design step 4)."""
    h = hashlib.sha256()
    for name in part_files(folder):
        with open(Path(folder) / name, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
    return h.hexdigest()[:16]


def recount_bytes(folder):
    return sum((Path(folder) / n).stat().st_size for n in part_files(folder))


def same_files(src, dst):
    assert part_files(src) == part_files(dst), f"file names differ: {src} {dst}"
    for n in part_files(src):
        a = hashlib.sha256((Path(src) / n).read_bytes()).hexdigest()
        b = hashlib.sha256((Path(dst) / n).read_bytes()).hexdigest()
        assert a == b, f"{n} differs between {src} and {dst}"


def day_sum(w, day, parts=PARTS):
    return sum(recount_bytes(w.live / f"day={day}" / p) for p in parts)


@pytest.fixture
def w(tmp_path):
    return World(tmp_path)


# ---------- known answers ----------

def test_known_example1_planted_day(w, monkeypatch):
    """Claims 1, 2: a BUILT day is copied part by part, five rows COPIED, hl_job, codes, index_json."""
    w.day(20261210)
    assert run_tool(monkeypatch, w.argv([20261210])) == 0
    rows = receipt(w.out, 20261210)
    assert sorted(rows) == sorted(PARTS)
    for part in PARTS:
        r = rows[part]
        assert r["day"] == "20261210"
        assert r["verdict"] == "COPIED", r
        assert r["hl_job"] == "J20274467"
        assert r["index_json"] == "yes"
        assert r["codes"] == CODES[part]
        assert r["rules_version"] == RULES_VERSION
        assert r["other_parts_same"] == len(OTHER)
        same_files(w.live / "day=20261210" / part, w.lab / "day=20261210" / part)
    assert sum(r["codes"] for r in rows.values()) == 64


def test_known_receipt_columns(w, monkeypatch):
    """Claim 9 and output_row: the receipt columns and their types."""
    w.day(20261210)
    assert run_tool(monkeypatch, w.argv([20261210])) == 0
    schema = pq.ParquetFile(w.out / "hl_into_lab_days_20261210.parquet").schema_arrow
    assert set(COLUMNS) <= set(schema.names)
    for c in ("day", "part", "verdict", "index_json", "hl_job", "sha16", "rules_version"):
        assert str(schema.field(c).type) in ("string", "large_string"), c
    for c in ("bytes", "codes", "other_parts_same"):
        assert str(schema.field(c).type) == "int64", c


def test_known_first_allowed_day_20261025(w, monkeypatch):
    """Claim 8 and the first day: 25 Oct with its BUILT RESULT is copied like any built day."""
    w.day(20261025)
    assert run_tool(monkeypatch, w.argv([20261025])) == 0
    rows = receipt(w.out, 20261025)
    assert all(r["verdict"] == "COPIED" for r in rows.values())


def test_known_equal_part_skipped(w, monkeypatch):
    """Claim 4 (decisions.toml, a part already in lab_days): an equal part is not written, row REFUSED equal, exit 0."""
    w.day(20261120)
    shutil.copytree(w.live / "day=20261120" / "X1.HLPX", w.lab / "day=20261120" / "X1.HLPX")
    before = os.stat(w.lab / "day=20261120" / "X1.HLPX" / "index.json").st_mtime_ns
    assert run_tool(monkeypatch, w.argv([20261120])) == 0
    rows = receipt(w.out, 20261120)
    v = rows["X1.HLPX"]["verdict"]
    assert v.startswith("REFUSED") and "equal" in v, v
    assert os.stat(w.lab / "day=20261120" / "X1.HLPX" / "index.json").st_mtime_ns == before
    for part in PARTS[:-1]:
        assert rows[part]["verdict"] == "COPIED"
        same_files(w.live / "day=20261120" / part, w.lab / "day=20261120" / part)


def test_known_second_run_changes_nothing(w, monkeypatch):
    """A second call on a copied day: every part equal, exit 0, lab_days unchanged."""
    w.day(20261120)
    assert run_tool(monkeypatch, w.argv([20261120])) == 0
    snap = tree(w.lab)
    assert run_tool(monkeypatch, w.argv([20261120], out=w.root / "out2")) == 0
    assert tree(w.lab) == snap
    rows = receipt(w.root / "out2", 20261120)
    assert all(r["verdict"].startswith("REFUSED") and "equal" in r["verdict"] for r in rows.values())


def test_known_cap_edge(w, monkeypatch):
    """Claim 5: a day summing exactly the cap is copied; one byte over is refused, exit 2, nothing written."""
    w.day(20261121)
    total = day_sum(w, 20261121)
    snap = tree(w.lab)
    assert run_tool(monkeypatch, w.argv([20261121], cap=total - 1)) == 2
    assert tree(w.lab) == snap
    rows = receipt(w.out, 20261121)
    assert all(r["verdict"].startswith("REFUSED") and r["bytes"] == 0 for r in rows.values())
    assert run_tool(monkeypatch, w.argv([20261121], cap=total, out=w.root / "out2")) == 0
    assert all(r["verdict"] == "COPIED" for r in receipt(w.root / "out2", 20261121).values())


def test_known_floor_edge(w, monkeypatch):
    """Claim 5: free space after the copy equal to the floor is allowed; one byte under is refused, exit 2."""
    w.day(20261122)
    total = day_sum(w, 20261122)
    floor = 10 ** 9
    monkeypatch.setattr(shutil, "disk_usage", lambda p: Usage(10 ** 12, 0, floor + total - 1))
    snap = tree(w.lab)
    assert run_tool(monkeypatch, w.argv([20261122], floor=floor)) == 2
    assert tree(w.lab) == snap
    assert all(r["verdict"].startswith("REFUSED") for r in receipt(w.out, 20261122).values())
    monkeypatch.setattr(shutil, "disk_usage", lambda p: Usage(10 ** 12, 0, floor + total))
    assert run_tool(monkeypatch, w.argv([20261122], floor=floor, out=w.root / "out2")) == 0


def test_known_list_0_3_2_stops(w, monkeypatch):
    """Claim 7 (ruling 4): 0, 3, 2, then a day not run; the 3 day goes on, the 2 day stops, run exit 2."""
    w.day(20261110, seed=1)
    w.day(20261111, result="rc 3 2026-11-12T11:52:42Z STOPPED", job="J20262979", seed=2)
    w.day(20261112, seed=3)
    plant_part(w.lab / "day=20261112" / "X1.HLPX", "X1.HLPX", 20261112, 7, seed=999)   # different part
    w.day(20261113, seed=4)
    rc = run_tool(monkeypatch, w.argv([20261110, 20261111, 20261112, 20261113]))
    assert rc == 2
    assert all(r["verdict"] == "COPIED" for r in receipt(w.out, 20261110).values())
    assert all(r["verdict"].startswith("WAIT") for r in receipt(w.out, 20261111).values())
    assert all(r["verdict"].startswith("REFUSED") for r in receipt(w.out, 20261112).values())
    later = receipt(w.out, 20261113)
    assert all(r["verdict"].startswith("REFUSED") and "not run" in r["verdict"] for r in later.values())
    for part in PARTS:
        assert not (w.lab / "day=20261113" / part).exists()
        assert not (w.lab / "day=20261111" / part).exists()


def test_known_list_0_and_3_exit_3(w, monkeypatch):
    """Claim 7: a WAIT day does not stop the list; only 0 and 3 days exit 3."""
    w.day(20261111, result="rc 3 2026-11-12T11:52:42Z STOPPED", seed=2)
    w.day(20261114, seed=5)
    assert run_tool(monkeypatch, w.argv([20261111, 20261114])) == 3
    assert all(r["verdict"] == "COPIED" for r in receipt(w.out, 20261114).values())


def test_known_list_all_0(w, monkeypatch):
    w.day(20261115, seed=6)
    w.day(20261116, seed=7)
    assert run_tool(monkeypatch, w.argv([20261115, 20261116])) == 0
    for d in (20261115, 20261116):
        for part in PARTS:
            same_files(w.live / f"day={d}" / part, w.lab / f"day={d}" / part)


def test_known_parts_setting(w, monkeypatch):
    """Design, Generic: the parts are a caller setting; only the named parts are written, one row each."""
    w.day(20261117)
    assert run_tool(monkeypatch, w.argv([20261117], parts=PARTS[:2])) == 0
    assert sorted(receipt(w.out, 20261117)) == sorted(PARTS[:2])
    for part in PARTS[2:]:
        assert not (w.lab / "day=20261117" / part).exists()


def test_known_last_result_line_counts(w, monkeypatch):
    """input: one line per HL job, the last line counts."""
    w.day(20261118, job="J20270001")
    with open(w.results / "RESULT_20261118.tsv", "w") as fh:
        fh.write("J20270000 rc 3 2026-11-19T11:00:00Z STOPPED\nJ20270001 rc 0 2026-11-19T13:00:00Z BUILT\n")
    assert run_tool(monkeypatch, w.argv([20261118])) == 0
    assert all(r["hl_job"] == "J20270001" for r in receipt(w.out, 20261118).values())


# ---------- planted wrong inputs ----------

def wait_case(w, monkeypatch, day):
    snap = tree(w.lab)
    assert run_tool(monkeypatch, w.argv([day])) == 3
    assert tree(w.lab) == snap
    rows = receipt(w.out, day)
    assert len(rows) == 5
    for r in rows.values():
        assert r["verdict"].startswith("WAIT"), r
        assert r["bytes"] == 0 and r["codes"] == 0 and r["hl_job"] == ""
        assert r["day"] == str(day)


def test_planted_stopped_result(w, monkeypatch):
    """Claim 3: last line rc 3 STOPPED (Example 2's line) is a WAIT, exit 3, nothing written."""
    w.day(20261105, result="rc 3 2026-11-06T11:52:42Z STOPPED", job="J20262979")
    wait_case(w, monkeypatch, 20261105)


def test_planted_last_line_stopped_after_built(w, monkeypatch):
    w.day(20261106)
    with open(w.results / "RESULT_20261106.tsv", "w") as fh:
        fh.write("J1 rc 0 2026-11-07T10:00:00Z BUILT\nJ2 rc 3 2026-11-07T12:00:00Z STOPPED\n")
    wait_case(w, monkeypatch, 20261106)


def test_planted_rc_not_zero(w, monkeypatch):
    w.day(20261107, result="rc 1 2026-11-08T11:00:00Z BUILT")
    wait_case(w, monkeypatch, 20261107)


def test_planted_result_missing(w, monkeypatch):
    w.day(20261108, result=None)
    wait_case(w, monkeypatch, 20261108)


def test_planted_built_ok_missing(w, monkeypatch):
    w.day(20261109, built=False)
    wait_case(w, monkeypatch, 20261109)


def test_planted_live_day_missing(w, monkeypatch):
    w.day(20261119, live=False)
    wait_case(w, monkeypatch, 20261119)


def test_planted_one_live_part_missing(w, monkeypatch):
    w.day(20261123, parts=PARTS[:4])
    wait_case(w, monkeypatch, 20261123)


def test_planted_different_part(w, monkeypatch):
    """Claim 4: a different part already there: exit 2, the whole day writes nothing."""
    w.day(20261124)
    plant_part(w.lab / "day=20261124" / "X1.HLPX", "X1.HLPX", 20261124, 7, seed=4242)
    snap = tree(w.lab)
    assert run_tool(monkeypatch, w.argv([20261124])) == 2
    assert tree(w.lab) == snap
    assert all(r["verdict"].startswith("REFUSED") for r in receipt(w.out, 20261124).values())


def test_planted_one_byte_differs(w, monkeypatch):
    w.day(20261125)
    dst = w.lab / "day=20261125" / "X1.HLLIQX"
    shutil.copytree(w.live / "day=20261125" / "X1.HLLIQX", dst)
    block = [n for n in part_files(dst) if n != "index.json"][0]
    data = bytearray((dst / block).read_bytes())
    data[0] ^= 1
    (dst / block).write_bytes(bytes(data))
    snap = tree(w.lab)
    assert run_tool(monkeypatch, w.argv([20261125])) == 2
    assert tree(w.lab) == snap


def test_planted_day_before_first(w, monkeypatch):
    """Claim (Example 3, decisions.toml the first day): 20261024 is refused, exit 2, the reason names the 26 Oct write."""
    w.day(20261024)
    snap = tree(w.lab)
    assert run_tool(monkeypatch, w.argv([20261024])) == 2
    assert tree(w.lab) == snap
    rows = receipt(w.out, 20261024)
    assert all(r["verdict"].startswith("REFUSED") and WRITE_26OCT in r["verdict"] for r in rows.values())


def test_planted_receipt_already_there(w, monkeypatch):
    """command: an OUT_DIR receipt already there for a day exits 2 and writes nothing."""
    w.day(20261126)
    w.out.mkdir()
    old = w.out / "hl_into_lab_days_20261126.parquet"
    old.write_bytes(b"old receipt")
    snap = tree(w.lab)
    assert run_tool(monkeypatch, w.argv([20261126])) == 2
    assert tree(w.lab) == snap
    assert old.read_bytes() == b"old receipt"


@pytest.mark.parametrize("bad", ["2026-11-27", "2026112", "20261327", "abc"])
def test_planted_bad_day(w, monkeypatch, bad):
    w.day(20261127)
    snap = tree(w.lab)
    assert run_tool(monkeypatch, w.argv([20261127, bad])) == 2
    assert tree(w.lab) == snap
    assert not (w.out / "hl_into_lab_days_20261127.parquet").exists()


def test_planted_bad_path(w, monkeypatch):
    """Claim 7: an argument fault exits 2 before any day runs."""
    w.day(20261128)
    argv = w.argv([20261128])
    argv[argv.index("--live-hl") + 1] = str(w.root / "no_such_folder")
    snap = tree(w.lab)
    assert run_tool(monkeypatch, argv) == 2
    assert tree(w.lab) == snap
    assert not (w.out / "hl_into_lab_days_20261128.parquet").exists()


def test_planted_only_hl_folders_written(w, monkeypatch):
    """Claim 6: only the HL part folders appear; every other file of lab_days is the same; no tmp left."""
    w.day(20261129)
    w.day(20261130, seed=9)
    files0, dirs0 = tree(w.lab)
    assert run_tool(monkeypatch, w.argv([20261129])) == 0
    files1, dirs1 = tree(w.lab)
    for k, v in files0.items():
        assert files1[k] == v
    new_dirs = dirs1 - dirs0
    assert new_dirs == {f"day=20261129/{p}" for p in PARTS}
    new_files = set(files1) - set(files0)
    expect = {f"day=20261129/{p}/{n}" for p in PARTS for n in part_files(w.live / "day=20261129" / p)}
    assert new_files == expect
    assert all(r["other_parts_same"] == len(OTHER) for r in receipt(w.out, 20261129).values())


def test_planted_live_hl_not_changed(w, monkeypatch):
    w.day(20261201)
    snap = tree(w.live)
    assert run_tool(monkeypatch, w.argv([20261201])) == 0
    assert tree(w.live) == snap


# ---------- properties ----------

@settings(max_examples=20, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(n_files=st.lists(st.integers(min_value=0, max_value=6), min_size=5, max_size=5),
       size=st.integers(min_value=0, max_value=5000), seed=st.integers(min_value=0, max_value=10 ** 6))
def test_property_copy_is_byte_equal(monkeypatch, n_files, size, seed):
    """Any file count and size: every file equal, bytes = summed sizes, sha16 recount equal."""
    with tempfile.TemporaryDirectory() as td:
        w = World(td)
        w.day(20261202, live=False)
        for i, part in enumerate(PARTS):
            plant_part(w.live / "day=20261202" / part, part, 20261202, CODES[part], seed + i,
                       n_files=n_files[i], size=size)
        assert run_tool(monkeypatch, w.argv([20261202])) == 0
        rows = receipt(w.out, 20261202)
        for part in PARTS:
            src = w.live / "day=20261202" / part
            same_files(src, w.lab / "day=20261202" / part)
            assert rows[part]["bytes"] == recount_bytes(src)
            assert rows[part]["sha16"] == recount_sha16(src)


@settings(max_examples=15, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(codes=st.lists(st.sampled_from([0, 2, 3]), min_size=1, max_size=5))
def test_property_list_exit_and_stop(monkeypatch, codes):
    """Any list of 0, 3 and 2 days (ruling 4): run exit 2 over 3 over 0, nothing written after the first 2 day."""
    with tempfile.TemporaryDirectory() as td:
        w = World(td)
        days = [20261101 + i for i in range(len(codes))]
        for i, (d, c) in enumerate(zip(days, codes)):
            if c == 3:
                w.day(d, result="rc 3 2026-11-12T11:52:42Z STOPPED", seed=i + 1)
            else:
                w.day(d, seed=i + 1)
            if c == 2:
                plant_part(w.lab / f"day={d}" / "X1.HLPX", "X1.HLPX", d, 7, seed=5000 + i)
        rc = run_tool(monkeypatch, w.argv(days))
        assert rc == (2 if 2 in codes else 3 if 3 in codes else 0)
        stop = codes.index(2) if 2 in codes else len(codes)
        for i, d in enumerate(days):
            written = (w.lab / f"day={d}" / "X1.HLFLOWX").exists()
            assert written == (i < stop and codes[i] == 0), (codes, i)


# ---------- recount by separate code ----------

def test_recount_receipt_against_stores(w, monkeypatch):
    """bytes, sha16, codes and rules_version recounted from the copied folders by this file's own code."""
    w.day(20261203)
    assert run_tool(monkeypatch, w.argv([20261203])) == 0
    rows = receipt(w.out, 20261203)
    for part in PARTS:
        dst = w.lab / "day=20261203" / part
        doc = json.loads((dst / "index.json").read_text())
        assert rows[part]["bytes"] == recount_bytes(w.live / "day=20261203" / part)
        assert rows[part]["sha16"] == recount_sha16(dst) == recount_sha16(w.live / "day=20261203" / part)
        assert rows[part]["codes"] == len(doc["readings"])
        assert rows[part]["rules_version"] == f"{doc['format']['edition']} {doc['format']['rule']}"


def test_recount_command_as_child(w):
    """The card's command run as a child process gives the same receipt as the recount."""
    w.day(20261204)
    r = subprocess.run([sys.executable, "-B", str(TOOL)] + w.argv([20261204]), capture_output=True, text=True,
                       timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    rows = receipt(w.out, 20261204)
    for part in PARTS:
        assert rows[part]["sha16"] == recount_sha16(w.live / "day=20261204" / part)


# ---------- speed ----------

def test_speed_planted_day(w, monkeypatch):
    """Design, Speed budget: a day in under 30 s (planted day of about 50 MB)."""
    w.day(20261205, live=False)
    for i, part in enumerate(PARTS):
        plant_part(w.live / "day=20261205" / part, part, 20261205, CODES[part], i, n_files=5, size=2_000_000)
    t0 = time.monotonic()
    assert run_tool(monkeypatch, w.argv([20261205])) == 0
    assert time.monotonic() - t0 < 30


# ---------- real stores ----------

def real_lab_copy(tmp_path, day):
    """A scratch lab_days whose day folder holds the real non-HL parts' index.json (never the real store)."""
    lab = tmp_path / "lab_days"
    src = REAL_LAB / f"day={day}"
    n = 0
    for name in sorted(os.listdir(src)):
        if name in PARTS or not (src / name / "index.json").is_file():
            continue
        (lab / f"day={day}" / name).mkdir(parents=True)
        shutil.copy2(src / name / "index.json", lab / f"day={day}" / name / "index.json")
        n += 1
    return lab, n


def real_argv(lab, out, days):
    a = []
    for d in days:
        a += ["--day", str(d)]
    return a + ["--results-dir", str(REAL_RESULTS), "--built-dir", str(REAL_BUILT), "--live-hl", str(REAL_LIVE),
                "--lab-days", str(lab), "--parts", ",".join(PARTS), "--cap-bytes", str(CAP),
                "--floor-bytes", str(FLOOR), "--out", str(out)]


def test_real_example1_20261210(tmp_path, monkeypatch):
    """Example 1 on the real stores: five COPIED, J20274467, codes 16 15 12 14 7, equal files, under 30 s."""
    lab, n_other = real_lab_copy(tmp_path, 20261210)
    t0 = time.monotonic()
    rc = run_tool(monkeypatch, real_argv(lab, tmp_path / "out", [20261210]))
    took = time.monotonic() - t0
    assert rc == 0
    rows = receipt(tmp_path / "out", 20261210)
    for part in PARTS:
        r = rows[part]
        assert r["verdict"] == "COPIED" and r["hl_job"] == "J20274467" and r["index_json"] == "yes"
        assert r["codes"] == CODES[part]
        assert r["other_parts_same"] == n_other
        src = REAL_LIVE / "day=20261210" / part
        same_files(src, lab / "day=20261210" / part)
        assert r["sha16"] == recount_sha16(src)
        assert r["bytes"] == recount_bytes(src)
    assert took < 30


def test_real_day_edge_20261210(tmp_path, monkeypatch):
    """The day is the folder name: RESULT_20261210's job ended 2026-12-11T12:51:06Z (next UTC day), yet the
    copy goes into day=20261210 only; the neighbour days 20261209 and 20261211 are not touched."""
    lab, _ = real_lab_copy(tmp_path, 20261210)
    for d in (20261209, 20261211):
        (lab / f"day={d}" / "BASE.A2").mkdir(parents=True)
        (lab / f"day={d}" / "BASE.A2" / "index.json").write_text("{}")
    snap = {d: tree(lab / f"day={d}") for d in (20261209, 20261211)}
    assert run_tool(monkeypatch, real_argv(lab, tmp_path / "out", [20261210])) == 0
    for d in (20261209, 20261211):
        assert tree(lab / f"day={d}") == snap[d]
        assert not (tmp_path / "out" / f"hl_into_lab_days_{d}.parquet").exists()
    rows = receipt(tmp_path / "out", 20261210)
    assert all(r["day"] == "20261210" for r in rows.values())
    for part in PARTS:
        assert (lab / "day=20261210" / part / "index.json").is_file()


def test_real_example2_20261105(tmp_path, monkeypatch):
    """Example 2 on the real stores: RESULT_20261105 says J20262979 rc 3 STOPPED, so WAIT, exit 3, nothing written."""
    lab = tmp_path / "lab_days"
    (lab / "day=20261105").mkdir(parents=True)
    snap = tree(lab)
    assert run_tool(monkeypatch, real_argv(lab, tmp_path / "out", [20261105])) == 3
    assert tree(lab) == snap
    assert all(r["verdict"].startswith("WAIT") for r in receipt(tmp_path / "out", 20261105).values())


def test_real_example3_20261024(tmp_path, monkeypatch):
    """Example 3 on the real stores: 20261024 is refused, exit 2, reason names write.py 4b7329b4ffebfe0e."""
    lab = tmp_path / "lab_days"
    (lab / "day=20261024").mkdir(parents=True)
    snap = tree(lab)
    assert run_tool(monkeypatch, real_argv(lab, tmp_path / "out", [20261024])) == 2
    assert tree(lab) == snap
    rows = receipt(tmp_path / "out", 20261024)
    assert all(WRITE_26OCT in r["verdict"] for r in rows.values())
