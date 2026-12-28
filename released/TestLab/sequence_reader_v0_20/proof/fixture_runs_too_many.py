"""Proof: the module fixture `runs` starts about 68 tool calls (v0_20 and the released v0_19) before any test_real_* can
finish, while the three test_real_* need only ex1, ex2, ex4. One call of each tool is timed on ex1 (side by side) and the
fixture's time is projected on its 5 threads; it cannot fit the keeper's 900 s limit."""
import importlib.util
import os
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST = os.path.join(HOME, "tests", "test_sequence_reader_v0_20.py")
LIMIT = 900.0
THREADS = 5
CAP = 100.0


def load_test():
    spec = importlib.util.spec_from_file_location("t_seq20", TEST)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def one(T, script, out):
    coin, day, hhmm, lo, hi = T.EX["ex1"]
    t = time.perf_counter()
    try:
        p = subprocess.run([T.PY, "-I", script, "read", coin, day, hhmm, str(lo), str(hi), "--out", out],
                           capture_output=True, text=True, timeout=CAP)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        rc = "timeout"
    return rc, time.perf_counter() - t


def main():
    T = load_test()
    n_days = T.draw_days.__defaults__[0]
    n20 = len(T.EX) + 1 + n_days          # EX + ex3 + the drawn days (fixture lines 185-191)
    n19 = n20                              # every key starts with "day" or "ex" (fixture line 195)
    print(f"fixture calls: v0_20 {n20}, v0_19 {n19}, total {n20 + n19}, on {THREADS} threads")
    print("test_real_* use only runs ex1, ex2, ex4 (3 calls), but the module fixture makes all of them first")
    base = tempfile.mkdtemp()
    with ThreadPoolExecutor(2) as ex:
        a = ex.submit(one, T, T.SRC, os.path.join(base, "v20"))
        b = ex.submit(one, T, T.V19, os.path.join(base, "v19"))
        (rc20, s20), (rc19, s19) = a.result(), b.result()
    print(f"one ex1 call: v0_20 rc {rc20} {s20:.1f} s, released v0_19 rc {rc19} {s19:.1f} s (cap {CAP:.0f} s)")
    proj = (n20 * s20 + n19 * s19) / THREADS
    proj19 = n19 * s19 / THREADS
    print(f"projected fixture time: {proj:.0f} s (released v0_19 calls alone: {proj19:.0f} s), limit {LIMIT:.0f} s")
    print("WRONG TEST" if proj > LIMIT else "fits the limit")


if __name__ == "__main__":
    main()
