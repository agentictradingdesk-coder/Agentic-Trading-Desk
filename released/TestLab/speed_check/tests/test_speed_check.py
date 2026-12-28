"""Tests for speed_check, written from SCOPE.md, the card (answers.toml), decisions.toml and ARCHITECTURE.md only,
before the code. Claims C1-C12 are in answers.toml; each test names the claims it proves.

The tool is driven through its one command (answers.toml command):
  python -B src/speed_check.py --run "CMD {input} {output} {steps}" --inputs A,B,C --sizes 1,2,4
                               --full-size N --limit-s S --out OUT_DIR
The commands it times are planted here: a small Python program of known growth, written into the test's own temporary
folder. Each call of the planted program leaves one marker file, so the tests can see exactly which inputs were run.
"""
import math
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

import pyarrow.parquet as pq
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

HOME = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = HOME / "src" / "speed_check.py"
SPEED_COLUMNS = {"kind", "size", "wall_s", "peak_mem_bytes", "output_bytes", "exit_code", "time_exponent",
                 "mem_exponent", "limit_s", "over_limit", "fastest_step"}
RUN_ONLY = ("exit_code", "output_bytes")
ESTIMATE_ONLY = ("time_exponent", "mem_exponent", "limit_s", "over_limit", "fastest_step")
R11_LIMIT_S = 300.0  # testlab/keeper/RULES.md R11: seconds; over 5 minutes means redesign
BIG_LIMIT = 1e9
UNIT = 1000  # a planted input of size n holds n * UNIT bytes

PLANTED = '''
import os
import sys
import time


def size_of(path):
    if os.path.isdir(path):
        path = os.path.join(path, "part.bin")
    return os.path.getsize(path) / UNIT


def write_bytes(path, n):
    with open(path, "wb") as f:
        f.write(bytes(n))


def main():
    mode, calls, inp, out = sys.argv[1:5]
    steps = sys.argv[5] if len(sys.argv) > 5 else None
    n = size_of(inp)
    with open(os.path.join(calls, str(time.time_ns()) + "_" + str(os.getpid())), "wb") as f:
        f.write((inp + "\\n" + out + "\\n" + str(steps)).encode())
    if mode == "fail" and n == 2:
        sys.exit(3)
    grow = {"line": 0.05 * n, "square": 0.02 * n * n, "steps": 0.0}.get(mode, 0.0)
    blob = bytearray(b"\\x01") * int(n * 20_000_000) if mode == "mem" else b""
    time.sleep(grow)
    if mode == "folder":
        os.makedirs(out)
        write_bytes(os.path.join(out, "a.bin"), int(n * 1000))
        write_bytes(os.path.join(out, "b.bin"), 500)
    else:
        write_bytes(out, int(n * 1000))
    del blob
    if steps is not None:
        import pyarrow as pa
        import pyarrow.parquet as pq
        pq.write_table(pa.table({"step": ["flat", "grow"], "seconds": [0.01, 0.01 * n ** 3]}), steps)


UNIT = %d
main()
''' % UNIT


def lab_root():
    """The first folder above the tests that holds the lab's receipt tool (never a fixed depth: the notebook)."""
    for p in HOME.parents:
        if (p / "testlab" / "tools" / "receipt" / "src" / "receipt.py").exists():
            return p
    return HOME.parents[2]


LAB = lab_root()


class Bench:
    """A temporary folder with the planted program, its inputs and a marker folder for its calls."""

    def __init__(self, root):
        self.root = pathlib.Path(root)
        self.prog = self.root / "planted.py"
        self.prog.write_text(PLANTED)
        self.calls = self.root / "calls"
        self.calls.mkdir()
        self.n = 0

    def inputs(self, sizes, folder=False):
        paths = []
        for s in sizes:
            self.n += 1
            p = self.root / f"in_{self.n}"
            if folder:
                p.mkdir()
                (p / "part.bin").write_bytes(bytes(int(s * UNIT)))
            else:
                p = p.with_suffix(".bin")
                p.write_bytes(bytes(int(s * UNIT)))
            paths.append(p)
        return paths

    def command(self, mode, steps=False):
        tail = " {steps}" if steps else ""
        return f"{sys.executable} -B {self.prog} {mode} {self.calls} {{input}} {{output}}{tail}"

    def run(self, mode, sizes, full, limit=BIG_LIMIT, steps=False, folder=False, paths=None):
        paths = paths if paths is not None else self.inputs(sizes, folder=folder)
        self.n += 1
        out = self.root / f"out_{self.n}"
        p = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--run", self.command(mode, steps),
             "--inputs", ",".join(str(x) for x in paths), "--sizes", ",".join(str(s) for s in sizes),
             "--full-size", str(full), "--limit-s", str(limit), "--out", str(out)],
            capture_output=True, text=True, timeout=600, cwd=str(LAB))
        return p, out, paths

    def called(self):
        """(input, output, steps) of every call of the planted program, in call order."""
        marks = sorted(self.calls.iterdir(), key=lambda f: int(f.name.split("_")[0]))
        return [tuple(f.read_bytes().decode().split("\n")) for f in marks]


def table(out):
    rows = []
    for batch in pq.ParquetFile(out / "speed.parquet").iter_batches():
        rows.extend(batch.to_pylist())
    runs = [r for r in rows if r["kind"] == "run"]
    est = [r for r in rows if r["kind"] == "estimate"]
    assert len(est) == 1, rows
    return rows, runs, est[0]


def receipt_of(out):
    found = sorted(out.rglob("receipt_*.parquet"))
    assert len(found) == 1, found
    rows = pq.ParquetFile(found[0]).read().to_pylist()
    assert len(rows) == 1
    return rows[0]


def slope_intercept(xs, ys):
    """Separate recount: least squares of y on x by the closed form, no numpy."""
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    a = sxy / sxx
    return a, my - a * mx


def recount(runs, column, full):
    good = [r for r in runs if r["exit_code"] == 0]
    a, b = slope_intercept([math.log(r["size"]) for r in good], [math.log(r[column]) for r in good])
    return a, math.exp(b + a * math.log(full))


def close(x, y):
    return math.isclose(x, y, rel_tol=1e-6)


def ok(p):
    assert p.returncode == 0, p.stderr
    return p


def empty(v):
    return v is None or v == ""


# ---------- known answers ----------

def test_known_one_run_per_input_in_order_never_the_full_size_C1_C2(tmp_path):
    b = Bench(tmp_path)
    p, out, paths = b.run("line", [1, 2, 4], 1000)
    ok(p)
    calls = b.called()
    assert [c[0] for c in calls] == [str(x) for x in paths]
    outs = [c[1] for c in calls]
    assert len(set(outs)) == 3 and not any(o in (str(x) for x in paths) for o in outs)
    rows, runs, est = table(out)
    assert len(rows) == 4 and len(runs) == 3
    assert set(rows[0].keys()) == SPEED_COLUMNS
    assert [r["size"] for r in runs] == [1, 2, 4]
    assert all(r["exit_code"] == 0 for r in runs)
    assert est["size"] == 1000
    assert est["limit_s"] == BIG_LIMIT


def test_known_wall_time_and_output_bytes_C3(tmp_path):
    b = Bench(tmp_path)
    p, out, _ = b.run("line", [1, 2, 4], 100)
    ok(p)
    _, runs, _ = table(out)
    for r in runs:
        assert r["wall_s"] >= 0.05 * r["size"]
        assert r["output_bytes"] == 1000 * r["size"]


def test_known_output_folder_bytes_summed_and_folder_inputs_work_C3_C11(tmp_path):
    b = Bench(tmp_path)
    p, out, paths = b.run("folder", [1, 2, 4], 100, folder=True)
    ok(p)
    _, runs, _ = table(out)
    assert [r["output_bytes"] for r in runs] == [1500, 2500, 4500]
    assert [c[0] for c in b.called()] == [str(x) for x in paths]


def test_known_memory_grows_with_input_C2(tmp_path):
    b = Bench(tmp_path)
    p, out, _ = b.run("mem", [1, 2, 4], 100)
    ok(p)
    _, runs, est = table(out)
    assert runs[2]["peak_mem_bytes"] >= 80_000_000
    assert runs[0]["peak_mem_bytes"] < runs[2]["peak_mem_bytes"]
    assert est["mem_exponent"] > 0


def test_known_square_grows_faster_than_line_C5(tmp_path):
    b = Bench(tmp_path)
    p1, out1, _ = b.run("line", [1, 2, 4], 100)
    p2, out2, _ = b.run("square", [1, 2, 4], 100)
    ok(p1)
    ok(p2)
    assert table(out2)[2]["time_exponent"] > table(out1)[2]["time_exponent"]


def test_known_under_limit_passes_C6_C10(tmp_path):
    b = Bench(tmp_path)
    p, out, _ = b.run("line", [1, 2, 4], 100, limit=BIG_LIMIT)
    ok(p)
    _, _, est = table(out)
    assert est["over_limit"] is False
    rc = receipt_of(out)
    assert rc["check"] == "speed_check" and rc["result"] == "PASS"
    assert (rc["n_cases"], rc["n_pass"], rc["n_fail"]) == (3, 3, 0)


def test_known_step_times_name_the_fastest_growing_step_C8(tmp_path):
    b = Bench(tmp_path)
    p, out, _ = b.run("steps", [1, 2, 4], 100, steps=True)
    ok(p)
    assert table(out)[2]["fastest_step"] == "grow"
    steps_paths = [c[2] for c in b.called()]
    assert len(set(steps_paths)) == 3 and "None" not in steps_paths


def test_known_no_step_times_leaves_fastest_step_empty_C8(tmp_path):
    b = Bench(tmp_path)
    p, out, _ = b.run("flat", [1, 2, 4], 100)
    ok(p)
    assert empty(table(out)[2]["fastest_step"])


def test_known_unused_columns_are_empty_C12(tmp_path):
    b = Bench(tmp_path)
    p, out, _ = b.run("line", [1, 2, 4], 100)
    ok(p)
    _, runs, est = table(out)
    for r in runs:
        assert all(empty(r[c]) for c in ESTIMATE_ONLY), r
    assert all(empty(est[c]) for c in RUN_ONLY), est


def test_known_inputs_never_changed_C9(tmp_path):
    b = Bench(tmp_path)
    files = b.inputs([1, 2, 4])
    folders = b.inputs([1, 2, 4], folder=True)
    before = [f.read_bytes() for f in files] + [(f / "part.bin").read_bytes() for f in folders]
    ok(b.run("line", [1, 2, 4], 100, paths=files)[0])
    ok(b.run("line", [1, 2, 4], 100, paths=folders)[0])
    after = [f.read_bytes() for f in files] + [(f / "part.bin").read_bytes() for f in folders]
    assert before == after
    assert [sorted(os.listdir(f)) for f in folders] == [["part.bin"]] * 3


# ---------- planted wrong inputs ----------

def test_planted_estimate_over_limit_fails_C6(tmp_path):
    b = Bench(tmp_path)
    p, out, _ = b.run("line", [1, 2, 4], 1000, limit=0.001)
    assert p.returncode != 0
    _, _, est = table(out)
    assert est["over_limit"] is True and est["wall_s"] > 0.001
    assert receipt_of(out)["result"] == "FAIL"


def test_planted_failing_run_gives_empty_estimate_and_fail_C7(tmp_path):
    b = Bench(tmp_path)
    p, out, _ = b.run("fail", [1, 2, 4], 100)
    assert p.returncode != 0
    _, runs, est = table(out)
    assert [r["size"] for r in runs] == [1, 2, 4]
    assert [r["exit_code"] != 0 for r in runs] == [False, True, False]
    assert empty(est["wall_s"]) and empty(est["peak_mem_bytes"]) and empty(est["over_limit"])
    assert empty(est["time_exponent"]) and empty(est["mem_exponent"])
    rc = receipt_of(out)
    assert rc["result"] == "FAIL" and (rc["n_cases"], rc["n_pass"], rc["n_fail"]) == (3, 2, 1)


def test_planted_fewer_than_two_good_runs_gives_empty_estimate_C7(tmp_path):
    b = Bench(tmp_path)
    p, out, _ = b.run("fail", [1, 2], 100)
    assert p.returncode != 0
    _, runs, est = table(out)
    assert len(runs) == 2
    assert empty(est["wall_s"]) and empty(est["over_limit"])
    assert receipt_of(out)["result"] == "FAIL"


def test_planted_sizes_not_growing_refused_before_any_run_C1(tmp_path):
    """decisions.toml: --sizes must grow, else the command is refused before any output."""
    b = Bench(tmp_path)
    ok(b.run("flat", [1, 2, 4], 100)[0])
    assert len(b.called()) == 3
    p, out, _ = b.run("line", [4, 2, 1], 100)
    assert p.returncode != 0
    assert len(b.called()) == 3
    assert not (out / "speed.parquet").exists()


# ---------- recount by separate code ----------

def test_recount_exponents_and_estimates_C4(tmp_path):
    b = Bench(tmp_path)
    p, out, _ = b.run("mem", [1, 2, 4], 1000)
    ok(p)
    _, runs, est = table(out)
    a_t, wall = recount(runs, "wall_s", 1000)
    a_m, mem = recount(runs, "peak_mem_bytes", 1000)
    assert close(est["time_exponent"], a_t) and close(est["wall_s"], wall)
    assert close(est["mem_exponent"], a_m) and close(est["peak_mem_bytes"], mem)


def test_recount_fit_uses_only_successful_runs_C4_C7(tmp_path):
    b = Bench(tmp_path)
    p, out, _ = b.run("line", [1, 2, 4, 8], 1000)
    ok(p)
    _, runs, est = table(out)
    assert len(runs) == 4
    a_t, wall = recount(runs, "wall_s", 1000)
    assert close(est["time_exponent"], a_t) and close(est["wall_s"], wall)


# ---------- random inputs (hypothesis) ----------

SIZES = st.lists(st.integers(1, 50), min_size=2, max_size=4, unique=True).map(sorted)


@settings(max_examples=3, deadline=None, suppress_health_check=[HealthCheck.too_slow])
@given(SIZES, st.integers(51, 10_000_000))
def test_property_rows_order_and_estimate_hold_for_any_sizes_C1_C2_C4(sizes, full):
    root = tempfile.mkdtemp()
    try:
        b = Bench(root)
        p, out, paths = b.run("flat", sizes, full)
        ok(p)
        rows, runs, est = table(out)
        assert len(rows) == len(sizes) + 1
        assert [r["size"] for r in runs] == sizes
        assert [c[0] for c in b.called()] == [str(x) for x in paths]
        assert est["size"] == full
        a_t, wall = recount(runs, "wall_s", full)
        assert close(est["time_exponent"], a_t) and close(est["wall_s"], wall)
        assert est["over_limit"] == (est["wall_s"] > BIG_LIMIT)
    finally:
        shutil.rmtree(root, ignore_errors=True)


# ---------- speed ----------

def test_speed_check_ends_within_R11(tmp_path):
    """R11 (testlab/keeper/RULES.md): over 5 minutes means redesign; the check's own work beside the timed runs too."""
    b = Bench(tmp_path)
    t0 = time.monotonic()
    p, out, _ = b.run("flat", [1, 2, 4], 1_000_000)
    took = time.monotonic() - t0
    ok(p)
    _, runs, _ = table(out)
    assert took < R11_LIMIT_S
    assert took - sum(r["wall_s"] for r in runs) < R11_LIMIT_S
