"""Where the CPU seconds go inside one worker (lab owner ruling 8 d): a profile by CPU time, proof/speed_cpu.parquet.

Every 33rd run of days, all layers, one thread, so the figures hold whatever else the Mac is doing.
"""
from __future__ import annotations

import cProfile
import pstats
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

import pyarrow as pa  # noqa: E402

import metrics_complete_check as mcc  # noqa: E402
import speed_parts as sp  # noqa: E402

TOP = 28


def main() -> None:
    """Profile the tool's own layer_counts over every 9th job and print the costliest calls."""
    pa.set_cpu_count(1)
    jobs, _ = sp.all_jobs(sp.mcc.mcc_args.DEFAULT_WORKERS)
    some = jobs[::9]
    c0 = sp.cpu_seconds()
    prof = cProfile.Profile(time.process_time)
    prof.enable()
    for job in some:
        mcc.layer_counts(job)
    prof.disable()
    total = sp.cpu_seconds() - c0
    files = sum(len(p) for p, _ in some)
    stats = pstats.Stats(prof).stats  # pyright: ignore[reportAttributeAccessIssue]
    rows: list[dict[str, object]] = [
        {"call": f"{Path(k[0]).name}:{k[1]} {k[2]}", "calls": v[1], "own_cpu_s": v[2], "with_calls_cpu_s": v[3], "files": files, "total_cpu_s": total}
        for k, v in stats.items()
    ]
    rows.sort(key=lambda r: -float(str(r["own_cpu_s"])))
    (HERE / "speed_cpu.parquet").unlink(missing_ok=True)
    sp.save(HERE / "speed_cpu.parquet", rows[:TOP])
    print(f"{files} files, {total:.2f} CPU s")
    for r in rows[:TOP]:
        print(f"{r['own_cpu_s']:.3f} {r['with_calls_cpu_s']:.3f} {r['calls']} {r['call']}")


if __name__ == "__main__":
    main()
