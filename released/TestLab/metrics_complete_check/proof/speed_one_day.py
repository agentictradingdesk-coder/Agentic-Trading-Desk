"""Does the priority call help the 1-worker run? (lab owner ruling 12 point 3): one row per run.

Modes (first argument):
  probe              the nice value and thread class this session really has, and whether nice 0 and nice 15 can be set
  all ROUNDS         ROUNDS runs of each of the ruling's four forms (nice 0 or 15, with or without the call), a new process
                     each time, the forms taking turns: proof/speed_one_day.parquet. Needs a session at nice 0: a lower
                     priority cannot be raised again, and a run that does not get the nice value it asked for stops here.
  session ROUNDS     the two forms that any session can run (its own nice value, with or without the call):
                     proof/speed_one_day_session.parquet. Not the ruling's measurement.
  show all|session   median and range of each form, from the saved rows
  child NICE CALL    one run: the tool's own main() on the one coin-day of the locked speed test, 1 worker; NICE keep
                     leaves the session's own value
CALL is with or without batch_priority() in the main thread, made inside the timed part, before main().
"""
from __future__ import annotations

import contextlib
import ctypes
import io
import json
import os
import resource
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

import metrics_complete_check as mcc  # noqa: E402

LIST = "${HOME_DIR}/volat_lab/SEATS/TESTLAB/data_index/FULL_BUILD_LIST_V1.parquet"
ROOT = "${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE"
DAY = "20251015"
SETS = {
    "all": (HERE / "speed_one_day.parquet", [("0", "without"), ("0", "with"), ("15", "without"), ("15", "with")]),
    "session": (HERE / "speed_one_day_session.parquet", [("keep", "without"), ("keep", "with")]),
}


def qos_now() -> tuple[int, int]:
    """The calling thread's class and offset, read back from macOS."""
    lib = ctypes.CDLL(mcc.SYSTEM_LIB)
    lib.pthread_self.restype = ctypes.c_void_p
    cls, rel = ctypes.c_uint(0), ctypes.c_int(0)
    lib.pthread_get_qos_class_np(ctypes.c_void_p(lib.pthread_self()), ctypes.byref(cls), ctypes.byref(rel))
    return cls.value, rel.value


def disk_bytes() -> int:
    """Bytes this process has read from disk so far (proc_pid_rusage); -1 when refused. Beside ru_inblock, which can stay 0."""
    info = (ctypes.c_uint64 * 64)()
    lib = ctypes.CDLL(None, use_errno=True)
    if lib.proc_pid_rusage(os.getpid(), 2, ctypes.byref(info)) != 0:
        return -1
    return int(info[2 + 16])


def child(nice: str, call: str) -> None:
    """One run of the tool's main() as the locked speed test calls it; its figures as one JSON line."""
    if nice != "keep":
        os.setpriority(os.PRIO_PROCESS, 0, int(nice))  # a refusal ends the run: no row with a nice value it did not have
    with tempfile.TemporaryDirectory() as td:
        argv = ["--kind", "table", "--root", ROOT, "--coins", "BTC", "--days", f"{DAY}-{DAY}", "--list", LIST, "--out", td, "--workers", "1"]
        use0, disk0, load0 = resource.getrusage(resource.RUSAGE_SELF), disk_bytes(), os.getloadavg()[0]
        t0 = time.perf_counter()
        if call == "with":
            mcc.batch_priority()
        with contextlib.redirect_stdout(io.StringIO()):
            code = mcc.main(argv)
        wall = time.perf_counter() - t0
        use1, disk1, load1 = resource.getrusage(resource.RUSAGE_SELF), disk_bytes(), os.getloadavg()[0]
    cls, rel = qos_now()
    print(json.dumps({
        "wall_s": wall, "cpu_user_s": use1.ru_utime - use0.ru_utime, "cpu_sys_s": use1.ru_stime - use0.ru_stime,
        "inblock": use1.ru_inblock - use0.ru_inblock, "disk_bytes_read": disk1 - disk0 if disk0 >= 0 else -1,
        "load1_start": load0, "load1_end": load1, "nice_real": os.getpriority(os.PRIO_PROCESS, 0),
        "qos_class": cls, "qos_offset": rel, "tool_exit": code,
    }))


def run_set(name: str, rounds: int) -> None:
    """Every form once per round, the first form moving on by one each round; rows are saved at the end of each round."""
    path, forms = SETS[name]
    rows = pq.ParquetFile(path).read().to_pylist() if path.is_file() else []
    for r in range(rounds):
        for k in range(len(forms)):
            nice, call = forms[(r + k) % len(forms)]
            at = int(time.time())
            got = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), "child", nice, call], check=False, capture_output=True, text=True)
            if got.returncode != 0:
                raise SystemExit(f"run {len(rows)} (nice {nice}, {call} the call) ended with {got.returncode}: {got.stderr[-600:]}")
            row: dict[str, object] = {"run_order": len(rows), "at_utc_s": at, "form": f"nice {nice}, {call} the call"}
            rows.append(row | json.loads(got.stdout.strip().splitlines()[-1]))
        pq.write_table(pa.Table.from_pylist(rows), path)
    show(name)


def show(name: str) -> None:
    """Median and range of wall and processor seconds of each form, then the runs in order."""
    path, forms = SETS[name]
    rows = pq.ParquetFile(path).read().to_pylist()
    for nice, call in forms:
        form = f"nice {nice}, {call} the call"
        mine = [r for r in rows if r["form"] == form]
        wall = [r["wall_s"] for r in mine]
        cpu = [r["cpu_user_s"] + r["cpu_sys_s"] for r in mine]
        print(f"{form}: n {len(mine)}, wall median {statistics.median(wall):.3f} range {min(wall):.3f}-{max(wall):.3f}, "
              f"cpu median {statistics.median(cpu):.3f} range {min(cpu):.3f}-{max(cpu):.3f}, real nice {sorted({r['nice_real'] for r in mine})}, "
              f"class {sorted({(r['qos_class'], r['qos_offset']) for r in mine})}")
    for r in rows:
        print(r["run_order"], r["form"], f"wall {r['wall_s']:.3f} cpu {r['cpu_user_s'] + r['cpu_sys_s']:.3f} inblock {r['inblock']} "
              f"disk {r['disk_bytes_read']} load {r['load1_start']:.1f}-{r['load1_end']:.1f} exit {r['tool_exit']}")


def probe() -> None:
    """What this session can give: its own nice and class, then each nice value tried from a fresh process."""
    print("session nice", os.getpriority(os.PRIO_PROCESS, 0), "class", qos_now())
    words = "import os,sys; os.setpriority(os.PRIO_PROCESS, 0, int(sys.argv[1])); print('nice now', os.getpriority(os.PRIO_PROCESS, 0))"
    for want in ("0", "15"):
        got = subprocess.run([sys.executable, "-c", words, want], check=False, capture_output=True, text=True)
        print("ask", want, "exit", got.returncode, got.stdout.strip(), got.stderr.strip()[-120:])


if __name__ == "__main__":
    mode, *rest = sys.argv[1:]
    if mode == "child":
        child(rest[0], rest[1])
    elif mode in SETS:
        run_set(mode, int(rest[0]))
    elif mode == "show":
        show(rest[0])
    else:
        probe()
