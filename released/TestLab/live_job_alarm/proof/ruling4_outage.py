"""Builder's own run of ruling 4: the loop's checks with a planted clock while no file can be opened, then released.

Prints one line per claim, and stops at the first that does not hold. Writes only in a temporary folder.
"""

import argparse
import errno
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import live_job_alarm as tool
import lja_judge
import lja_send
import lja_write

NIGHT = 1797120000  # 2026-12-13T00:00:00Z
EVERYONE = {"a inbox", "b inbox", tool.TOP_LINE, tool.NOTIFICATION}
REAL = {"table": lja_write.pq.write_table, "text": Path.write_text, "popen": subprocess.Popen, "open": Path.open}


def full(*_args, **_options):
    raise OSError(errno.ENFILE, os.strerror(errno.ENFILE))


def plant(reads, writes, sends):
    """Makes each of the three fail, or work again."""
    Path.open = full if reads else REAL["open"]
    lja_write.pq.write_table = full if writes else REAL["table"]
    Path.write_text = full if writes else REAL["text"]
    lja_send.subprocess.Popen = full if sends else REAL["popen"]


def claim(text, true):
    print("ok  " if true else "BAD ", text, flush=True)
    if not true:
        sys.exit(1)


def rows_of(out, name):
    return [r for p in sorted(out.glob(name)) for r in pq.ParquetFile(p).read().to_pylist()]


def settings(root, out):
    """A world with two jobs; returns the command's settings."""
    out.mkdir(parents=True)
    names = ["stays", "comes_back"]
    cols = {"job": names, "kind": ["file_mtime"] * 2, "path": [str(root / n) for n in names]}
    table = pa.table({**cols, "cadence_s": [60, 60], "usual_publish_s": [60, 60], "warmup_s": [0, 0]})
    REAL["table"](table, root / "JOBS.parquet")
    return argparse.Namespace(
        jobs=str(root / "JOBS.parquet"), out=str(out), to="a,b", inbox="/usr/bin/true", sender="s", notify="/usr/bin/true"
    )


def touch(path, t):
    REAL["text"](path, "x\n")
    os.utime(path, (t, t))


def outage(root, start, reads, writes, sends):
    """One good check, five bad ones, then three good: comes_back is on time again, stays is old."""
    args = settings(root, root / "out")
    out = root / "out"
    label = f"start {start - NIGHT:+d} reads {reads} writes {writes} sends {sends}:"
    for name in ("stays", "comes_back"):
        touch(root / name, start)
    alarm = tool._begin(args, start)
    alarm.check(start)
    plant(reads, writes, sends)
    first = start + 140
    if not reads:
        touch(root / "comes_back", start - 1000)
        touch(root / "stays", start - 1000)
    for t in range(first, first + 100, 20):
        alarm.check(t)
    plant(False, False, False)
    touch(root / "comes_back", first + 100)
    touch(root / "stays", start - 1000)
    for t in range(first + 100, first + 160, 20):
        alarm.check(t)
    alarm.close()
    ages, sent = rows_of(out, "AGES_*.parquet"), rows_of(out, "SENT.parquet")
    claim(f"{label} nothing fails at the end", not alarm.trouble.now)
    claim(f"{label} 9 checks of 2 jobs on disk, none twice", len({(r["check_t"], r["job"]) for r in ages}) == len(ages) == 18)
    keys = [(r["check_t"], r["job"], r["receiver"], r["event"]) for r in sent]
    claim(f"{label} no SENT row twice", len(set(keys)) == len(keys))
    good = [r for r in sent if r["result"] == "ok"]
    late = [r["receiver"] for r in good if r["job"] == "stays" and r["event"] == "late"]
    claim(f"{label} one late message per receiver for the job still late", sorted(late) == sorted(EVERYONE))
    said = all(r["message"].endswith(f"; first late {lja_judge.iso(first)}") for r in sent if r["event"] == "late")
    claim(f"{label} late messages end with the first late check", said)
    back = [r["receiver"] for r in good if r["job"] == "comes_back" and r["event"] == "back"]
    claim(f"{label} one back message per receiver", sorted(back) == sorted(EVERYONE))
    joint = [r for r in good if r["event"] == "back" and lja_judge.iso(first) in r["message"]]
    untold = EVERYONE - {r["receiver"] for r in good if r["job"] == "comes_back" and r["event"] == "late"}
    claim(f"{label} who was never told late gets first late and back times", {r["receiver"] for r in joint} == untold)


def restart(root):
    """A missed run whose joint message fails too is told after a restart, and then no more."""
    args = settings(root, root / "out")
    start = NIGHT + 5000
    touch(root / "stays", start)
    touch(root / "comes_back", start - 1000)
    plant(False, False, True)
    tool._begin(args, start).check(start)
    touch(root / "comes_back", start + 20)
    tool._begin(args, start + 20).check(start + 20)
    plant(False, False, False)
    for t in (start + 40, start + 60):
        tool._begin(args, t).check(t)
    good = [(r["check_t"] - start, r["receiver"]) for r in rows_of(root / "out", "SENT.parquet") if r["result"] == "ok"]
    inboxes = [g for g in good if g[1] != tool.TOP_LINE]
    claim("restart: the joint message goes out once, at the first check that can", sorted(inboxes) == sorted(
        (40, r) for r in EVERYONE - {tool.TOP_LINE}))


def main():
    with tempfile.TemporaryDirectory() as folder:
        cases = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 1)]
        for i, case in enumerate(cases):
            for j, start in enumerate((NIGHT + 5000, NIGHT - 200)):
                root = Path(folder) / f"{i}{j}"
                root.mkdir()
                outage(root, start, *map(bool, case))
        root = Path(folder) / "restart"
        root.mkdir()
        restart(root)


if __name__ == "__main__":
    main()
