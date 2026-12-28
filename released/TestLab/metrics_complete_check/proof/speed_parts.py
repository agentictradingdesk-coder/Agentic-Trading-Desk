"""Where the time of a full-coin check goes (lab owner ruling 8): one row per run in proof/speed_parts.parquet.

Modes (first argument):
  priority                     how this macOS answers each form of the priority command: proof/priority_check.parquet
  clamp                        does the clamp take hold by pid as it does at launch: proof/clamp_effect.parquet
  run PATH WORKERS PRIORITY ARROW   one timed run over all stored days; PATH thread or process; PRIORITY (process
                               path only) none, qos (the tool's batch_priority, ruling 9) or clamp (the old utility
                               clamp and nice 20); rows before ruling 9 say with (clamp) or without (none);
                               ARROW own (pyarrow's own pool, one thread per CPU) or one (one thread)
  child I N ARROW PRIORITY     one worker of the process path: its share (every N-th job from I), printed as one JSON line
The process path starts WORKERS copies of this file, since a process pool cannot start in the builder's sandbox.
Jobs are the tool's own (layer, run of days), read and counted by the tool's own functions.
"""
from __future__ import annotations

import ctypes
import json
import os
import resource
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

T_START = time.perf_counter()
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

import mcc_args  # noqa: E402
import mcc_count  # noqa: E402
import mcc_read  # noqa: E402
import metrics_complete_check as mcc  # noqa: E402

LIST = Path("${HOME_DIR}/volat_lab/SEATS/TESTLAB/data_index/FULL_BUILD_LIST_V1.parquet")
COIN_DIR = Path("${DATA_DRIVE}/LAB_DATA/ONE_PLACE/TABLE/coin=BTC")
LAST_DAY = 20260531  # the locked speed test's last day; nothing from 1 Jun 2026 on is read
LOW = ["taskpolicy", "-c", "utility", "nice", "-n", "20"]
ROWS = HERE / "speed_parts.parquet"
PRIORITY_ROWS = HERE / "priority_check.parquet"


def disk_bytes() -> int:
    """Bytes this process has read from disk so far, as macOS counts them (proc_pid_rusage, ri_diskio_bytesread);
    -1 when the system refuses. ru_inblock was used in the first row only: it can stay 0 on macOS."""
    info = (ctypes.c_uint64 * 64)()
    lib = ctypes.CDLL(None, use_errno=True)
    if lib.proc_pid_rusage(os.getpid(), 2, ctypes.byref(info)) != 0:
        return -1
    return int(info[2 + 16])  # after the 16-byte uuid, the 17th field of rusage_info_v2


def cpu_seconds() -> float:
    """CPU seconds of this process so far, all its threads, user and system."""
    u = resource.getrusage(resource.RUSAGE_SELF)
    return u.ru_utime + u.ru_stime


def set_arrow(arrow: str) -> None:
    """Give pyarrow one thread when asked; otherwise leave its own pool (one thread per CPU)."""
    if arrow == "one":
        pa.set_cpu_count(1)


def all_jobs(workers: int) -> tuple[list[mcc.Job], int]:
    """The tool's own jobs for every stored day of the speed test, and the number of stored days."""
    found = sorted(int(p.name[4:]) for p in COIN_DIR.iterdir() if p.name.startswith("day=") and p.name[4:].isdigit())
    stored_days = [d for d in found if d <= LAST_DAY]
    days = mcc_args.parse_days(f"{stored_days[0]}-{stored_days[-1]}")
    lst = mcc_read.read_list(LIST)
    kinds, names = lst.column("kind").to_pylist(), lst.column("layer").to_pylist()
    layers = sorted({str(y) for k, y in zip(kinds, names, strict=True) if k == mcc.TABLE_KIND})
    stored: set[Path] = set().union(*(mcc.stored_files(COIN_DIR, d) for d in days))
    jobs = [(mcc.layer_paths(COIN_DIR, y, c, stored), c) for y in layers for c in mcc.chunks_of(days, workers)]
    return jobs, len(stored_days)


def timed_job(job: mcc.Job) -> tuple[float, float, int]:
    """Read seconds, count seconds and files of one job."""
    paths, days = job
    if not paths:
        return 0.0, 0.0, 0
    read = count = 0.0
    for p in paths:
        t0 = time.perf_counter()
        table = mcc_read.read_layer_days([p])
        t1 = time.perf_counter()
        if table is None:
            raise SystemExit(f"unreadable file {p}")
        mcc_count.count_day(table, mcc_read.day_of(p), dict(days)[mcc_read.day_of(p)])
        read += t1 - t0
        count += time.perf_counter() - t1
    return read, count, len(paths)


def qos_now() -> tuple[int, int]:
    """The calling thread's class and offset, read back from macOS."""
    lib = ctypes.CDLL(mcc.SYSTEM_LIB)
    lib.pthread_self.restype = ctypes.c_void_p
    cls, rel = ctypes.c_uint(0), ctypes.c_int(0)
    lib.pthread_get_qos_class_np(ctypes.c_void_p(lib.pthread_self()), ctypes.byref(cls), ctypes.byref(rel))
    return cls.value, rel.value


def child(i: int, n: int, arrow: str, priority: str) -> None:
    """One worker's share, its seconds by part on stdout; PRIORITY qos makes the tool's own call first."""
    if priority == "qos":
        mcc.batch_priority()
    set_arrow(arrow)
    jobs, _ = all_jobs(n)
    setup = time.perf_counter() - T_START
    got = [timed_job(j) for j in jobs[i::n]]
    cls, rel = qos_now()
    print(json.dumps({"setup": setup, "read": sum(g[0] for g in got), "count": sum(g[1] for g in got), "qos_class": cls, "qos_offset": rel,
                      "files": sum(g[2] for g in got), "disk": disk_bytes(), "cpu": cpu_seconds(), "nice": os.getpriority(os.PRIO_PROCESS, 0)}))


def by_processes(workers: int, priority: str, arrow: str) -> list[dict[str, float]]:
    """Start every worker at once, wait for all, return their parts."""
    cmd = [*(LOW if priority == "clamp" else []), sys.executable, "-B", str(Path(__file__).resolve()), "child"]
    procs = [subprocess.Popen([*cmd, str(i), str(workers), arrow, priority], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for i in range(workers)]
    outs = [p.communicate() for p in procs]
    for p, (_, err) in zip(procs, outs, strict=True):
        if p.returncode != 0:
            raise SystemExit(f"a worker ended with {p.returncode}: {err[-600:]}")
    return [json.loads(out.strip().splitlines()[-1]) for out, _ in outs]


def by_threads(workers: int) -> list[dict[str, float]]:
    """The tool's thread path: every job over one pool of threads."""
    disk0, cpu0 = disk_bytes(), cpu_seconds()
    t0 = time.perf_counter()
    jobs, _ = all_jobs(workers)
    setup = time.perf_counter() - t0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        got = list(pool.map(timed_job, jobs))
    return [{"setup": setup, "read": sum(g[0] for g in got), "count": sum(g[1] for g in got),
             "files": sum(g[2] for g in got), "disk": disk_bytes() - disk0, "cpu": cpu_seconds() - cpu0, "nice": os.getpriority(os.PRIO_PROCESS, 0)}]


def save(path: Path, rows: list[dict[str, object]]) -> None:
    """Add rows to a proof table, keeping the rows already there."""
    old = pq.ParquetFile(path).read().to_pylist() if path.is_file() else []
    every = [*old, *rows]
    names = list(dict.fromkeys(k for r in every for k in r))
    pq.write_table(pa.Table.from_pylist([{n: r.get(n) for n in names} for r in every]), path)


def run(path: str, workers: int, priority: str, arrow: str) -> None:
    """One timed run, one row."""
    if path == "thread":
        set_arrow(arrow)
    _, days = all_jobs(workers)
    load0 = os.getloadavg()
    at = int(time.time())
    t0 = time.perf_counter()
    parts = by_processes(workers, priority, arrow) if path == "process" else by_threads(workers)
    secs = time.perf_counter() - t0
    load1 = os.getloadavg()
    disk = int(sum(p["disk"] for p in parts))
    row: dict[str, object] = {
        "at_utc_s": at, "part": "all days: read and count", "seconds": secs, "days": days, "workers": workers,
        "path": path, "priority": priority, "files": int(sum(p["files"] for p in parts)),
        "setup_s_max": max(p["setup"] for p in parts), "read_s_sum": sum(p["read"] for p in parts),
        "count_s_sum": sum(p["count"] for p in parts), "nice": int(parts[0]["nice"]),
        "code": "ruling 9 (reads in the calling thread only)",
        "qos_class": parts[0].get("qos_class"), "qos_offset": parts[0].get("qos_offset"),
        "arrow_threads": arrow, "cpu_s_sum": sum(p["cpu"] for p in parts), "disk_bytes_read": disk,
        "cache": "unknown" if disk < 0 else "warm" if disk < 50_000_000 else "cold or partly cold",
        "cache_how": "bytes the workers read from disk (proc_pid_rusage): under 50 MB of the whole run means warm",
        "load1_start": load0[0], "load5_start": load0[1], "load1_end": load1[0], "load5_end": load1[1],
        "cpus": os.cpu_count(),
    }
    save(ROWS, [row])
    print(json.dumps(row))


def priority_check() -> None:
    """Exit code and error text of each form of the priority command on this macOS."""
    sleeper = subprocess.Popen(["sleep", "30"])
    pid = str(sleeper.pid)
    show = [sys.executable, "-c", "import os; print('nice', os.getpriority(os.PRIO_PROCESS, 0))"]
    forms = [
        ["taskpolicy", "-c", "utility", "-p", pid], ["taskpolicy", "-b", "-p", pid],
        ["taskpolicy", "-c", "utility", *show], [*LOW, *show],
    ]
    rows: list[dict[str, object]] = []
    try:
        for f in forms:
            r = subprocess.run(f, check=False, capture_output=True, text=True)
            words = " ".join(f).replace(pid, "PID").replace(sys.executable, "python")
            rows.append({"command": words, "exit_code": r.returncode, "stdout": r.stdout.strip(), "stderr": r.stderr.strip()})
    finally:
        sleeper.kill()
        sleeper.wait()
    save(PRIORITY_ROWS, rows)
    for row in rows:
        print(json.dumps(row))


def spin(level: str) -> None:
    """Seconds of one fixed piece of CPU work, after clamping this process by its pid when a level is given."""
    code = 0
    if level != "none":
        code = subprocess.run(["taskpolicy", "-c", level, "-p", str(os.getpid())], check=False, capture_output=True).returncode
    t0, c0 = time.perf_counter(), time.process_time()
    total = 0
    for i in range(20_000_000):
        total += i
    print(json.dumps({"seconds": time.perf_counter() - t0, "cpu_s": time.process_time() - c0, "exit_code": code}))


def clamp_effect() -> None:
    """Does a clamp take hold by pid as it does at launch? The same CPU work, three rounds of each form, in turn."""
    me = [sys.executable, "-B", str(Path(__file__).resolve()), "spin"]
    rows: list[dict[str, object]] = []
    for _ in range(8):
        for level in ("utility", "background"):
            forms = {"no clamp": [*me, "none"], "by pid, -c with -p": [*me, level], "at launch, -c program": ["taskpolicy", "-c", level, *me, "none"]}
            for form, cmd in forms.items():
                load = os.getloadavg()[0]
                r = json.loads(subprocess.run(cmd, check=True, capture_output=True, text=True).stdout)
                rows.append({"level": level, "form": form, "seconds": r["seconds"], "cpu_s": r["cpu_s"], "exit_code": r["exit_code"], "load1": load})
    save(HERE / "clamp_effect.parquet", rows)
    for level in ("utility", "background"):
        for form in forms:
            cpu = sorted(float(str(r["cpu_s"])) for r in rows if r["level"] == level and r["form"] == form)
            print(level, form, "cpu_s, low to high:", [round(c, 3) for c in cpu])


if __name__ == "__main__":
    mode, *rest = sys.argv[1:]
    if mode == "priority":
        priority_check()
    elif mode == "spin":
        spin(rest[0])
    elif mode == "clamp":
        clamp_effect()
    elif mode == "child":
        child(int(rest[0]), int(rest[1]), rest[2], rest[3])
    else:
        run(rest[0], int(rest[1]), rest[2], rest[3])
