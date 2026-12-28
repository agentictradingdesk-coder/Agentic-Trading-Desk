"""T2 tests for feed_day_move (tester3, 8 Dec 2026), written from answers.toml, decisions.toml, SCOPE.md and
ARCHITECTURE.md only. Every run uses its own settings file, src, dest, union_dir and receipts folder in tmp_path
(answers.toml command). Made-up days copy the real sealer layout (MANIFEST.tsv header and columns, SEALED_YYYYMMDDHH.ok,
STREAM/hour=HH.parquet), read from day=20261123 on the Mac."""
import csv
import datetime
import hashlib
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = Path(__file__).resolve().parent.parent
TOOL = HOME / "src" / "feed_day_move.py"
REAL_SEALED = Path("${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics/_feed_ssd/feed_v2/sealed")
HEADER = ["stream", "hour", "kind", "file", "sha16", "rows", "ids", "late_rows", "code_sha16", "settings_sha16",
          "schema", "source_parts"]
COLUMNS = {"day": pa.string(), "result": pa.string(), "reason": pa.string(), "files": pa.int64(),
           "bytes": pa.int64(), "sha_checked": pa.int64(), "freed_bytes": pa.int64(),
           "mac_free_gb_after": pa.float64(), "dest_free_gb_after": pa.float64()}
NOT_A_DAY = "not a day (YYYYMMDD) in src"


# ---------- helpers (made-up lab, separate recount code) ----------

def make_lab(tmp, min_free=0, need_union=False, extra=""):
    """A feed_v2-like tree in tmp: sealed/ (src), live, spill, health, state, marks, logs and a lock file beside it."""
    feed = tmp / "feed_v2"
    src = feed / "sealed"
    src.mkdir(parents=True)
    for name in ("live", "spill", "health", "state", "marks", "logs"):
        (feed / name).mkdir()
        (feed / name / "keep.bin").write_bytes(name.encode() * 7)
    (feed / "recorder.lock").write_bytes(b"lock")
    dest = tmp / "wd" / "feed_v2_sealed"
    dest.mkdir(parents=True)
    union = tmp / "union"
    union.mkdir()
    receipts = tmp / "receipts"
    receipts.mkdir()
    st_file = tmp / "settings.toml"
    st_file.write_text(
        "[feed_day_move]\n"
        f'src = "{src}"\ndest = "{dest}"\nunion_dir = "{union}"\n'
        f"min_free_gb_dest = {min_free}\nneed_union = {'true' if need_union else 'false'}\n" + extra)
    return {"feed": feed, "src": src, "dest": dest, "union": union, "receipts": receipts, "settings": st_file}


def make_day(src, day, hours=(14, 15), streams=("aggTrade", "trade"), size=3000, ok_hours=None, seed=1):
    """A sealed day folder in the sealer's layout; ok_hours defaults to every manifest hour."""
    d = src / f"day={day}"
    d.mkdir()
    rows = []
    n = 0
    for h in hours:
        for s in streams:
            n += 1
            rel = f"day={day}/{s}/hour={h:02d}.parquet"
            p = src / rel
            p.parent.mkdir(exist_ok=True)
            data = hashlib.sha256(f"{seed}-{day}-{h}-{s}".encode()).digest() * (size // 32 + n)
            p.write_bytes(data[: size + n])
            sha16 = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
            rows.append([s, f"{day}{h:02d}", "main", rel, sha16, "5", "{}", "0", "43c1eaff36a8e39d",
                         "b6dfbd156728f2cc", "2", f"live/hour={day}{h:02d}/{s}.r1.arrow:100"])
    with open(d / "MANIFEST.tsv", "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(HEADER)
        w.writerows(rows)
    for h in (hours if ok_hours is None else ok_hours):
        (d / f"SEALED_{day}{h:02d}.ok").write_text(f"2026-11-24T10:16:52Z\t43c1eaff36a8e39d\tall {len(streams)} streams\n")
    return d


def tree(path):
    """{relative path: bytes} of every file under path, links followed."""
    out = {}
    for root, _dirs, files in os.walk(path, followlinks=True):
        for f in files:
            p = Path(root) / f
            out[str(p.relative_to(path))] = p.read_bytes()
    return out


def recount(day_dir):
    """Separate recount from the day folder: files, bytes, manifest rows, from the manifest and the file sizes."""
    with open(day_dir / "MANIFEST.tsv", newline="") as fh:
        mrows = list(csv.DictReader(fh, delimiter="\t"))
    oks = [p for p in os.listdir(day_dir) if p.startswith("SEALED_") and p.endswith(".ok")]
    base = day_dir.parent
    sizes = [os.path.getsize(base / r["file"]) for r in mrows]
    sizes += [os.path.getsize(day_dir / o) for o in oks] + [os.path.getsize(day_dir / "MANIFEST.tsv")]
    return {"files": len(sizes), "bytes": sum(sizes), "rows": len(mrows), "oks": len(oks), "mrows": mrows}


def sha_matches(dest_root, mrows):
    good = 0
    for r in mrows:
        with open(dest_root / r["file"], "rb") as fh:
            good += hashlib.sha256(fh.read()).hexdigest()[:16] == r["sha16"]
    return good


def run(lab, *args, cmd="move"):
    a = [sys.executable, "-B", str(TOOL), cmd, "--settings", str(lab["settings"]), "--receipts", str(lab["receipts"])]
    a += [str(x) for x in args]
    return subprocess.run(a, capture_output=True, text=True, timeout=600)


def receipt(lab, n=1):
    files = sorted(lab["receipts"].glob("FEEDMOVE_*.parquet"))
    assert len(files) == n, files
    return pq.ParquetFile(files[-1]).read()


def rows_of(lab, n=1):
    return receipt(lab, n).to_pylist()


def assert_moved_state(lab, day, original):
    link = lab["src"] / f"day={day}"
    target = lab["dest"] / f"day={day}"
    assert link.is_symlink()
    assert os.readlink(link) == str(target.resolve()) or os.readlink(link) == str(target)
    assert os.path.isabs(os.readlink(link))
    assert target.is_dir() and not target.is_symlink()
    assert tree(target) == original
    assert tree(link) == original


def outside(lab):
    snap = {}
    for name in ("live", "spill", "health", "state", "marks", "logs"):
        p = lab["feed"] / name / "keep.bin"
        snap[name] = (p.read_bytes(), p.stat().st_mtime_ns)
    lk = lab["feed"] / "recorder.lock"
    snap["lock"] = (lk.read_bytes(), lk.stat().st_mtime_ns)
    return snap


def today():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")


# ---------- known answers ----------

def test_known_move_counts_and_link(tmp_path):
    lab = make_lab(tmp_path)
    d = make_day(lab["src"], "20261120", hours=(10, 11, 12))
    before = tree(d)
    rc = recount(d)
    r = run(lab, "--day", "20261120")
    assert r.returncode == 0, r.stdout + r.stderr
    (row,) = rows_of(lab)
    assert row["day"] == "20261120" and row["result"] == "MOVED" and row["reason"] == ""
    assert row["files"] == 6 + 3 + 1 == rc["files"]
    assert row["sha_checked"] == 6
    assert row["bytes"] == rc["bytes"] == row["freed_bytes"]
    assert_moved_state(lab, "20261120", before)
    assert "moved" in r.stdout.strip().splitlines()[-1].lower()


def test_known_receipt_columns_types(tmp_path):
    lab = make_lab(tmp_path)
    make_day(lab["src"], "20261120")
    run(lab, "--day", "20261120")
    t = receipt(lab)
    assert t.schema.names == list(COLUMNS)
    for name, typ in COLUMNS.items():
        assert t.schema.field(name).type == typ, name
    assert t.num_rows == 1
    assert t.column("mac_free_gb_after")[0].as_py() > 0
    assert t.column("dest_free_gb_after")[0].as_py() > 0


def test_known_second_run_skipped_then_restore(tmp_path):
    lab = make_lab(tmp_path)
    before = tree(make_day(lab["src"], "20261120"))
    assert run(lab, "--day", "20261120").returncode == 0
    time.sleep(1.1)
    r2 = run(lab, "--day", "20261120")
    assert r2.returncode == 0, r2.stdout + r2.stderr
    row = rows_of(lab, 2)[0]
    assert row["result"] == "SKIPPED" and row["freed_bytes"] == 0 and row["files"] == 0 and row["reason"] == ""
    time.sleep(1.1)
    r3 = run(lab, "--day", "20261120", cmd="restore")
    assert r3.returncode == 0, r3.stdout + r3.stderr
    row = rows_of(lab, 3)[0]
    assert row["result"] == "RESTORED" and row["reason"] == ""
    back = lab["src"] / "day=20261120"
    assert back.is_dir() and not back.is_symlink()
    assert tree(back) == before


def test_known_union_wait_then_moved(tmp_path):
    lab = make_lab(tmp_path, need_union=True)
    before = tree(make_day(lab["src"], "20261120"))
    r = run(lab, "--day", "20261120")
    assert r.returncode == 0, r.stdout + r.stderr
    row = rows_of(lab)[0]
    assert row["result"] == "WAIT" and "UNION_20261120_20261120.tsv" in row["reason"]
    assert row["files"] == 0 and row["freed_bytes"] == 0
    assert tree(lab["src"] / "day=20261120") == before and not (lab["dest"] / "day=20261120").exists()
    (lab["union"] / "UNION_20261120_20261120.tsv").write_text("x\n")
    time.sleep(1.1)
    assert run(lab, "--day", "20261120").returncode == 0
    assert rows_of(lab, 2)[0]["result"] == "MOVED"
    assert_moved_state(lab, "20261120", before)


def test_known_unsealed_hour_waits(tmp_path):
    lab = make_lab(tmp_path)
    before = tree(make_day(lab["src"], "20261120", hours=(10, 11, 12), ok_hours=(10, 11)))
    r = run(lab, "--day", "20261120")
    assert r.returncode == 0, r.stdout + r.stderr
    row = rows_of(lab)[0]
    assert row["result"] == "WAIT" and row["reason"] != "" and row["files"] == 0 and row["bytes"] == 0
    assert tree(lab["src"] / "day=20261120") == before and not (lab["dest"] / "day=20261120").exists()


def test_known_several_days_go_on(tmp_path):
    lab = make_lab(tmp_path)
    bad = make_day(lab["src"], "20261119", seed=2)
    (bad / "trade" / "hour=14.parquet").unlink()
    make_day(lab["src"], "20261120", hours=(10,), ok_hours=())
    good = tree(make_day(lab["src"], "20261121", seed=3))
    r = run(lab, "--day", "20261119", "--day", "20261120", "--day", "20261121")
    assert r.returncode == 1, r.stdout + r.stderr
    rows = rows_of(lab)
    assert [x["day"] for x in rows] == ["20261119", "20261120", "20261121"]
    assert [x["result"] for x in rows] == ["REFUSED", "WAIT", "MOVED"]
    assert_moved_state(lab, "20261121", good)


def test_known_dry_changes_nothing(tmp_path):
    lab = make_lab(tmp_path)
    make_day(lab["src"], "20261120")
    src0, dest0 = tree(lab["src"]), tree(lab["dest"])
    r = run(lab, "--day", "20261120", "--dry")
    assert r.returncode == 0, r.stdout + r.stderr
    row = rows_of(lab)[0]
    assert row["result"] == "MOVED"
    assert (row["files"], row["bytes"], row["sha_checked"], row["freed_bytes"]) == (0, 0, 0, 0)
    assert tree(lab["src"]) == src0 and tree(lab["dest"]) == dest0
    assert not (lab["src"] / "day=20261120").is_symlink()


def test_known_auto_finds_finished_days(tmp_path):
    lab = make_lab(tmp_path)
    a = tree(make_day(lab["src"], "20261120"))
    b = tree(make_day(lab["src"], "20261121", seed=5))
    r = run(lab, "--auto")
    assert r.returncode == 0, r.stdout + r.stderr
    rows = {x["day"]: x["result"] for x in rows_of(lab)}
    assert rows["20261120"] == "MOVED" and rows["20261121"] == "MOVED"
    assert_moved_state(lab, "20261120", a)
    assert_moved_state(lab, "20261121", b)


def test_known_bad_call_and_settings_exit_2(tmp_path):
    lab = make_lab(tmp_path)
    before = tree(make_day(lab["src"], "20261120"))
    assert TOOL.is_file()  # a missing script also exits 2
    r = run(lab)
    assert r.returncode == 2 and "can't open file" not in r.stderr
    lab2 = make_lab(tmp_path / "b", extra="surprise = 1\n")
    make_day(lab2["src"], "20261120")
    assert run(lab2, "--day", "20261120").returncode == 2
    lab3 = make_lab(tmp_path / "c")
    lab3["settings"].write_text(f'[feed_day_move]\nsrc = "{lab3["src"]}"\ndest = "{lab3["dest"]}"\n')
    make_day(lab3["src"], "20261120")
    assert run(lab3, "--day", "20261120").returncode == 2
    for lb in (lab, lab2, lab3):
        assert not list(lb["receipts"].glob("FEEDMOVE_*.parquet"))
        assert not (lb["dest"] / "day=20261120").exists()
    assert tree(lab["src"] / "day=20261120") == before


# ---------- planted faults ----------

def _refused_whole(lab, day, before, r):
    assert r.returncode == 1, r.stdout + r.stderr
    row = rows_of(lab)[0]
    assert row["day"] == day and row["result"] == "REFUSED" and row["reason"] != ""
    assert row["freed_bytes"] == 0
    d = lab["src"] / f"day={day}"
    assert d.is_dir() and not d.is_symlink()
    assert tree(d) == before
    assert not (lab["dest"] / f"day={day}").exists()


def test_planted_one_byte_changed(tmp_path):
    lab = make_lab(tmp_path)
    d = make_day(lab["src"], "20261120")
    p = d / "aggTrade" / "hour=15.parquet"
    b = bytearray(p.read_bytes())
    b[len(b) // 2] ^= 0x01
    p.write_bytes(bytes(b))
    before = tree(d)
    _refused_whole(lab, "20261120", before, run(lab, "--day", "20261120"))


def test_planted_manifest_file_missing(tmp_path):
    lab = make_lab(tmp_path)
    d = make_day(lab["src"], "20261120")
    (d / "trade" / "hour=14.parquet").unlink()
    _refused_whole(lab, "20261120", tree(d), run(lab, "--day", "20261120"))


def test_planted_file_not_in_manifest(tmp_path):
    lab = make_lab(tmp_path)
    d = make_day(lab["src"], "20261120")
    (d / "trade" / "hour=16.parquet").write_bytes(b"stray")
    _refused_whole(lab, "20261120", tree(d), run(lab, "--day", "20261120"))


def test_planted_dest_too_full(tmp_path):
    lab = make_lab(tmp_path, min_free=10 ** 9)
    d = make_day(lab["src"], "20261120")
    _refused_whole(lab, "20261120", tree(d), run(lab, "--day", "20261120"))


def test_planted_not_a_day(tmp_path):
    lab = make_lab(tmp_path)
    before = tree(make_day(lab["src"], "20261120"))
    out0 = outside(lab)
    for bad in ("2026120710", "20261199", "2026112"):
        r = run(lab, "--day", bad)
        assert r.returncode == 1, (bad, r.stdout + r.stderr)
        time.sleep(1.1)
    files =sorted(lab["receipts"].glob("FEEDMOVE_*.parquet"))
    rows = [pq.ParquetFile(f).read().to_pylist()[0] for f in files]
    assert [x["result"] for x in rows] == ["REFUSED"] * 3
    assert all(NOT_A_DAY in x["reason"] for x in rows)
    assert tree(lab["src"] / "day=20261120") == before
    assert outside(lab) == out0
    assert sorted(os.listdir(lab["dest"])) == []


def test_planted_link_is_not_a_day(tmp_path):
    lab = make_lab(tmp_path)
    real = make_day(tmp_path, "20261120")
    os.symlink(real, lab["src"] / "day=20261120")
    r = run(lab, "--day", "20261120")
    assert r.returncode in (0, 1)
    assert rows_of(lab)[0]["result"] != "MOVED"
    assert not (lab["dest"] / "day=20261120").exists()


def test_planted_held_open_file_waits(tmp_path):
    lab = make_lab(tmp_path)
    d = make_day(lab["src"], "20261120")
    before = tree(d)
    with open(d / "aggTrade" / "hour=14.parquet", "rb"):
        r = run(lab, "--day", "20261120")
    assert r.returncode == 0, r.stdout + r.stderr
    row = rows_of(lab)[0]
    assert row["result"] == "WAIT" and row["files"] == 0 and row["freed_bytes"] == 0
    assert tree(lab["src"] / "day=20261120") == before and not (lab["dest"] / "day=20261120").exists()


def test_planted_crash_between_each_step(tmp_path, monkeypatch):
    """In process: os.replace, os.rename and os.symlink raise at their k-th call; the Mac day must stay whole or be
    .day=D.moving beside a verified copy, and the next run must finish or undo it."""
    import feed_day_move
    real = {"replace": os.replace, "rename": os.rename, "symlink": os.symlink}
    crashed = 0
    for k in range(1, 12):
        lab = make_lab(tmp_path / f"k{k}")
        day = "20261120"
        before = tree(make_day(lab["src"], day))
        calls = {"n": 0}

        def boom(name, k=k, calls=calls):
            def f(*a, **kw):
                calls["n"] += 1
                if calls["n"] == k:
                    raise OSError(f"planted crash at call {k}")
                return real[name](*a, **kw)
            return f

        for name in real:
            monkeypatch.setattr(os, name, boom(name))
        monkeypatch.setattr(sys, "argv", ["feed_day_move.py", "move", "--settings", str(lab["settings"]),
                                          "--receipts", str(lab["receipts"]), "--day", day])
        seen = []
        try:
            feed_day_move.main()
        except (OSError, SystemExit) as exc:  # the planted crash may surface as OSError or as an exit
            seen.append(exc)
        for name, fn in real.items():
            monkeypatch.setattr(os, name, fn)
        if calls["n"] < k:
            break
        crashed += 1
        mac = lab["src"] / f"day={day}"
        moving = lab["src"] / f".day={day}.moving"
        copy = lab["dest"] / f"day={day}"
        whole = (mac.is_dir() and not mac.is_symlink() and tree(mac) == before)
        kept = moving.is_dir() and tree(moving) == before and copy.is_dir() and tree(copy) == before
        linked = mac.is_symlink() and copy.is_dir() and tree(copy) == before
        assert whole or kept or linked, k
        r = run(lab, "--day", day)
        assert r.returncode == 0, (k, r.stdout + r.stderr)
        assert not moving.exists(), k
        done = mac.is_symlink() and tree(copy) == before and tree(mac) == before
        undone = mac.is_dir() and not mac.is_symlink() and tree(mac) == before
        assert done or undone, k
    assert crashed >= 3


# ---------- cut-off: today UTC ----------

def test_cutoff_today_waits_yesterday_moves(tmp_path):
    lab = make_lab(tmp_path)
    t = today()
    y = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=1)).strftime("%Y%m%d")
    tb = tree(make_day(lab["src"], t))
    yb = tree(make_day(lab["src"], y, seed=4))
    r = run(lab, "--day", t, "--day", y)
    assert r.returncode == 0, r.stdout + r.stderr
    rows = {x["day"]: x for x in rows_of(lab)}
    assert rows[t]["result"] == "WAIT" and rows[t]["files"] == 0
    assert rows[y]["result"] == "MOVED"
    assert tree(lab["src"] / f"day={t}") == tb and not (lab["dest"] / f"day={t}").exists()
    assert_moved_state(lab, y, yb)


# ---------- properties ----------

@settings(max_examples=8, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(hours=st.sets(st.integers(0, 23), min_size=1, max_size=5),
       streams=st.lists(st.sampled_from(["aggTrade", "trade", "depth", "bookTicker", "forceOrder"]),
                        min_size=1, max_size=3, unique=True),
       size=st.integers(0, 70000), seed=st.integers(0, 10 ** 6))
def test_property_moved_day_is_byte_identical(tmp_path_factory, hours, streams, size, seed):
    tmp = tmp_path_factory.mktemp("p")
    lab = make_lab(tmp)
    d = make_day(lab["src"], "20261120", hours=tuple(sorted(hours)), streams=tuple(streams), size=size, seed=seed)
    before = tree(d)
    rc = recount(d)
    r = run(lab, "--day", "20261120")
    assert r.returncode == 0, r.stdout + r.stderr
    row = rows_of(lab)[0]
    assert row["result"] == "MOVED"
    assert row["files"] == len(hours) * len(streams) + len(hours) + 1 == rc["files"]
    assert row["bytes"] == rc["bytes"] == row["freed_bytes"]
    assert row["sha_checked"] == rc["rows"]
    assert_moved_state(lab, "20261120", before)


@settings(max_examples=6, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(missing=st.integers(0, 3), dry=st.booleans())
def test_property_unsealed_or_dry_changes_nothing(tmp_path_factory, missing, dry):
    tmp = tmp_path_factory.mktemp("q")
    lab = make_lab(tmp)
    hours = (8, 9, 10, 11)
    make_day(lab["src"], "20261120", hours=hours, ok_hours=hours[missing:])
    src0, dest0 = tree(lab["src"]), tree(lab["dest"])
    r = run(lab, "--day", "20261120", *(["--dry"] if dry else []))
    assert r.returncode == 0, r.stdout + r.stderr
    row = rows_of(lab)[0]
    assert row["result"] == ("WAIT" if missing else "MOVED")
    if missing or dry:
        assert (row["files"], row["bytes"], row["sha_checked"], row["freed_bytes"]) == (0, 0, 0, 0)
        assert tree(lab["src"]) == src0 and tree(lab["dest"]) == dest0


# ---------- recount by separate code ----------

def test_recount_receipt_equals_dest_recount(tmp_path):
    lab = make_lab(tmp_path)
    make_day(lab["src"], "20261120", hours=(1, 2, 3, 4), streams=("aggTrade", "depth", "trade"), size=9000)
    rc = recount(lab["src"] / "day=20261120")
    assert run(lab, "--day", "20261120").returncode == 0
    row = rows_of(lab)[0]
    again = recount(lab["dest"] / "day=20261120")
    assert row["files"] == again["files"] == rc["files"]
    assert row["bytes"] == again["bytes"] == rc["bytes"]
    assert row["sha_checked"] == sha_matches(lab["dest"], rc["mrows"]) == 12


# ---------- speed: at least 100 MB/s end to end ----------

def test_speed_100_mb_per_s(tmp_path):
    lab = make_lab(tmp_path)
    make_day(lab["src"], "20261120", hours=(0, 1, 2, 3), streams=("aggTrade", "depth"), size=40 * 2 ** 20)
    total = recount(lab["src"] / "day=20261120")["bytes"]
    t0 = time.perf_counter()
    r = run(lab, "--day", "20261120")
    wall = time.perf_counter() - t0
    assert r.returncode == 0, r.stdout + r.stderr
    assert rows_of(lab)[0]["result"] == "MOVED"
    assert wall <= total / 100e6 + 5.0, (wall, total)


# ---------- real days: byte copies of the sealer's own days ----------

def _real_day(lab, day):
    src = REAL_SEALED / f"day={day}"
    assert src.is_dir(), src
    shutil.copytree(src, lab["src"] / f"day={day}")
    return lab["src"] / f"day={day}"


def _real_cycle(tmp_path, day, files, rows, hours):
    lab = make_lab(tmp_path)
    d = _real_day(lab, day)
    rc = recount(d)
    assert (rc["files"], rc["rows"], rc["oks"]) == (files, rows, hours)
    sizes = {k: len(v) for k, v in tree(d).items()}
    # the sealer's own day edge: one hour without its SEALED .ok is not finished
    last_ok = sorted(d.glob("SEALED_*.ok"))[-1]
    ok_bytes = last_ok.read_bytes()
    last_ok.unlink()
    r = run(lab, "--day", day)
    assert r.returncode == 0, r.stdout + r.stderr
    row = rows_of(lab)[0]
    assert row["result"] == "WAIT" and row["files"] == 0 and not (lab["dest"] / f"day={day}").exists()
    last_ok.write_bytes(ok_bytes)
    time.sleep(1.1)
    r = run(lab, "--day", day)
    assert r.returncode == 0, r.stdout + r.stderr
    row = rows_of(lab, 2)[0]
    assert row["result"] == "MOVED"
    assert row["files"] == files and row["sha_checked"] == rows
    assert row["bytes"] == row["freed_bytes"] == rc["bytes"] == sum(sizes.values())
    link = lab["src"] / f"day={day}"
    assert link.is_symlink() and os.path.isabs(os.readlink(link))
    copy = lab["dest"] / f"day={day}"
    assert {k: len(v) for k, v in tree(copy).items()} == sizes
    assert sha_matches(lab["dest"], rc["mrows"]) == rows
    with open(REAL_SEALED / f"day={day}" / "MANIFEST.tsv", "rb") as fh:
        assert (link / "MANIFEST.tsv").read_bytes() == fh.read()
    time.sleep(1.1)
    assert run(lab, "--day", day).returncode == 0
    assert rows_of(lab, 3)[0]["result"] == "SKIPPED"
    time.sleep(1.1)
    assert run(lab, "--day", day, cmd="restore").returncode == 0
    assert rows_of(lab, 4)[0]["result"] == "RESTORED"
    assert link.is_dir() and not link.is_symlink()
    assert sha_matches(lab["src"], rc["mrows"]) == rows


def test_real_short_day_20261123(tmp_path):
    _real_cycle(tmp_path, "20261123", 69, 58, 10)


def test_real_day_edge_sealer_day_20261126(tmp_path):
    _real_cycle(tmp_path, "20261126", 83, 73, 9)


@pytest.mark.parametrize("day", ["20261123"])
def test_real_layout_matches_made_up_days(day):
    with open(REAL_SEALED / f"day={day}" / "MANIFEST.tsv", newline="") as fh:
        head = next(csv.reader(fh, delimiter="\t"))
    assert head == HEADER
    assert TOOL.is_file()
