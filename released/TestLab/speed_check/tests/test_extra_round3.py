"""T3 extra tests, round 3: the 28 planted faults that survived round 2 (7 Dec 2026), and the REAL GATE
(): speed_check run on the lab's own stores as they are.
speed_check is called in this process; the keeper puts src/ on the path.
"""
import hashlib
import os
import pathlib
import subprocess
import sys

import pyarrow.parquet as pq
import pytest

import speed_check as sc

HOME = pathlib.Path(__file__).resolve().parent.parent

STEPS_PROG = '''
import sys
import pyarrow as pa
import pyarrow.parquet as pq
mode, inp, out = sys.argv[1:4]
with open(out, "wb") as f:
    f.write(b"x")
side = out.replace("_output", "_steps.parquet")
pq.write_table(pa.table({"step": ["s"], "seconds": [1.0]}), side)
if mode == "fail":
    sys.exit(4)
'''

READER = '''
import sys
import pyarrow.parquet as pq
inp, out = sys.argv[1:3]
n = pq.ParquetFile(inp).read().num_rows
with open(out, "w") as f:
    f.write(str(n))
'''


def lab_root():
    for p in HOME.parents:
        if (p / "testlab" / "tools" / "receipt" / "src" / "receipt.py").exists():
            return p
    return HOME.parents[2]


LAB = lab_root()
REAL = [LAB / "work" / "strategy_handoff" / "flush10_20261207" / "EVENTCLOCK_MAG.parquet",
        LAB / "testlab" / "TOOLS_INDEX.parquet"]


def two_inputs(tmp_path):
    paths = []
    for s in (1, 2):
        p = tmp_path / f"in_{s}.bin"
        p.write_bytes(bytes(s))
        paths.append(str(p))
    return paths


# ---------- compute ----------

def test_extra_fastest_step_skips_a_thin_first_step():
    assert sc.fastest_step([1.0, 2.0, 4.0], [{"a": 1.0, "b": 1.0}, {"b": 2.0}, {"b": 4.0}]) == "b"


def test_extra_fastest_step_refuses_unequal_lengths():
    with pytest.raises(ValueError):
        sc.fastest_step([1.0, 2.0], [{"a": 1.0}])


def test_extra_estimate_row_at_the_limit_is_not_over():
    runs = [sc.run_row(s, 3.0 * s, 1.0, 1, 0) for s in (1.0, 2.0, 4.0)]
    wall = sc.fit_power([1.0, 2.0, 4.0], [3.0, 6.0, 12.0], 8.0)[1]
    assert sc.estimate_row(runs, [{}] * 3, 8.0, wall)["over_limit"] is False


# ---------- runner ----------

def test_extra_rss_bytes_on_another_system(monkeypatch):
    class Usage:
        ru_maxrss = 10

    class Linux:
        sysname = "Linux"

    class Mac:
        sysname = "Darwin"
    monkeypatch.setattr(sc.os, "uname", lambda: Linux)
    assert sc.rss_bytes(Usage()) == 10240.0
    monkeypatch.setattr(sc.os, "uname", lambda: Mac)
    assert sc.rss_bytes(Usage()) == 10.0


def test_extra_run_once_gives_the_child_no_stdin_of_ours():
    r, w = os.pipe()
    os.write(w, b"abc")
    os.close(w)
    saved = os.dup(0)
    try:
        os.dup2(r, 0)
        _, _, code = sc.run_once([sys.executable, "-c", "import sys; sys.exit(len(sys.stdin.buffer.read()) + 10)"])
    finally:
        os.dup2(saved, 0)
        os.close(saved)
        os.close(r)
    assert code == 10


def test_extra_run_once_wall_is_the_child_time():
    wall, _, _ = sc.run_once([sys.executable, "-c", "pass"])
    assert 0 < wall < 60


def test_extra_time_runs_refuses_unequal_lengths(tmp_path):
    folder = tmp_path / "runs"
    folder.mkdir()
    with pytest.raises(ValueError):
        sc.time_runs(f"{sys.executable} -c pass {{input}}", two_inputs(tmp_path), [1.0], str(folder))


def test_extra_time_runs_reads_steps_only_when_asked_and_the_run_passed(tmp_path):
    prog = tmp_path / "steps_prog.py"
    prog.write_text(STEPS_PROG)
    paths = two_inputs(tmp_path)
    folder = tmp_path / "a"
    folder.mkdir()
    _, steps = sc.time_runs(f"{sys.executable} -B {prog} ok {{input}} {{output}}", paths, [1.0, 2.0], str(folder))
    assert steps == [{}, {}]
    assert os.path.isfile(folder / "01_steps.parquet")
    folder2 = tmp_path / "b"
    folder2.mkdir()
    rows, steps2 = sc.time_runs(f"{sys.executable} -B {prog} fail {{input}} {{output}} {{steps}}", paths, [1.0, 2.0],
                                str(folder2))
    assert [r["exit_code"] for r in rows] == [4, 4] and steps2 == [{}, {}]


# ---------- receipt ----------

def test_extra_run_receipt_has_a_time_limit(tmp_path, monkeypatch):
    slow = tmp_path / "slow_receipt.py"
    slow.write_text("import time\ntime.sleep(5)\n")
    monkeypatch.setattr(sc, "RECEIPT_TOOL", str(slow))
    monkeypatch.setattr(sc, "RECEIPT_LIMIT_S", 0.5)
    with pytest.raises(subprocess.TimeoutExpired):
        sc.run_receipt("d", "f")


def test_extra_run_receipt_runs_python_with_no_bytecode_flags(tmp_path, monkeypatch):
    tool = tmp_path / "flags_receipt.py"
    tool.write_text("import sys\nsys.stdout.write(str(sys.flags.bytes_warning) + str(sys.flags.dont_write_bytecode))\n")
    monkeypatch.setattr(sc, "RECEIPT_TOOL", str(tool))
    assert sc.run_receipt("d", "f").stdout == "01"


def test_extra_main_run_s_is_this_run(tmp_path):
    prog = tmp_path / "reader.py"
    prog.write_text("import sys\nopen(sys.argv[2], 'w').write('1')\n")
    out = tmp_path / "o"
    args = ["--run", f"{sys.executable} -B {prog} {{input}} {{output}}", "--inputs", ",".join(two_inputs(tmp_path)),
            "--sizes", "1,2", "--full-size", "4", "--limit-s", "1e9", "--out", str(out)]
    assert sc.main(args) == 0
    found = sorted(out.rglob("receipt_*.parquet"))
    rc = pq.ParquetFile(found[0]).read().to_pylist()[0]
    assert 0 <= rc["run_s"] < 600


# ---------- REAL GATE: the lab's own stores, as they are ----------

def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def test_real_speed_check_on_the_labs_own_parquet_stores(tmp_path):
    stores = sorted(REAL, key=os.path.getsize)
    for p in stores:
        assert p.is_file(), p
    sizes = [os.path.getsize(p) for p in stores]
    assert sizes[0] < sizes[1]
    before = [sha(p) for p in stores]
    rows_real = [pq.ParquetFile(p).metadata.num_rows for p in stores]
    prog = tmp_path / "reader.py"
    prog.write_text(READER)
    out = tmp_path / "out"
    args = ["--run", f"{sys.executable} -B {prog} {{input}} {{output}}", "--inputs", ",".join(str(p) for p in stores),
            "--sizes", ",".join(str(s) for s in sizes), "--full-size", str(sizes[1] * 100), "--limit-s", "1e9",
            "--out", str(out)]
    assert sc.main(args) == 0
    got = pq.ParquetFile(out / "speed.parquet").read().to_pylist()
    runs = [r for r in got if r["kind"] == "run"]
    assert [r["exit_code"] for r in runs] == [0, 0]
    assert [r["size"] for r in runs] == [float(s) for s in sizes]
    assert [r["output_bytes"] for r in runs] == [len(str(n)) for n in rows_real]
    assert [(out / "runs" / f"0{i}_output").read_text() for i in (1, 2)] == [str(n) for n in rows_real]
    est = got[-1]
    assert est["kind"] == "estimate" and est["wall_s"] is not None and est["over_limit"] is False
    assert [sha(p) for p in stores] == before
