"""What do the workers wait for? (lab owner ruling 8 d): proof/speed_io.parquet.

The same stored files, 12 threads, three ways in turn, each way on its own days and the days swapped round by round:
  open     only the footer is read
  keys     the tool's own reader (footer, then the key columns it needs)
  whole    every byte of the file in one read call, nothing parsed
  spin     no disk at all: a fixed piece of numpy work of about 10 ms, to see the wait for a processor alone
Beside each: CPU seconds, disk bytes, load, and this process's disk policy (getiopolicy_np: 0 default, 1 important,
2 passive, 3 throttle, 4 utility, 5 standard) and nice value.
"""
from __future__ import annotations

import ctypes
import json
import os
import sys
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

import numpy as np  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

import mcc_read  # noqa: E402
import speed_parts as sp  # noqa: E402

WORKERS = 12
ROUNDS = 4


def footer(p: Path) -> None:
    """Open and close one file."""
    with pq.ParquetFile(p):
        pass


def spin(_: Path) -> None:
    """Fixed numpy work, no disk."""
    np.sort(np.arange(1_000_000, dtype=np.int64)[::-1] % 9973)


def timed(way: Callable[[Path], object], p: Path) -> float:
    """Wall seconds of one file."""
    t0 = time.perf_counter()
    way(p)
    return time.perf_counter() - t0


def main() -> None:
    """One row per way and round."""
    lib = ctypes.CDLL(None)
    policy = [lib.getiopolicy_np(0, scope) for scope in (0, 1)]
    jobs, _ = sp.all_jobs(WORKERS)
    files = sorted((p for paths, _ in jobs for p in paths), key=lambda p: (p.parent.name, p.name))
    ways: dict[str, Callable[[Path], object]] = {
        "open": footer, "keys": lambda p: mcc_read.read_layer_days([p]), "whole": lambda p: len(p.read_bytes()), "spin": spin,
    }
    n = len(ways)
    rows: list[dict[str, object]] = []
    for r in range(ROUNDS):
        for w, (name, way) in enumerate(ways.items()):
            share = files[(w + r) % n :: n * 2]
            load, c0, d0, t0 = os.getloadavg()[0], sp.cpu_seconds(), sp.disk_bytes(), time.perf_counter()
            with ThreadPoolExecutor(max_workers=WORKERS) as pool:
                each = np.array(list(pool.map(lambda p, f=way: timed(f, p), share)))
            rows.append({"way": name, "round": r, "files": len(share), "wall_s": time.perf_counter() - t0, "cpu_s": sp.cpu_seconds() - c0,
                         "median_ms": float(np.median(each) * 1000), "p90_ms": float(np.quantile(each, 0.9) * 1000),
                         "disk_mb": (sp.disk_bytes() - d0) / 1e6, "load1": load, "io_policy_process": policy[0],
                         "io_policy_thread": policy[1], "nice": os.getpriority(os.PRIO_PROCESS, 0)})
            print(json.dumps(rows[-1]))
    sp.save(HERE / "speed_io.parquet", rows)


if __name__ == "__main__":
    main()
