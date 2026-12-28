#!/usr/bin/env python3
"""Make one tidy-note scenario: usage make_scenario.py <lab copy folder> <1|2|3>.
A fresh copy of the lab (copy_lab.py says what it leaves out), made a git repository with every file
committed (tidy.py's plan needs git to know the tracked files), then the scenario's leftovers planted with old dates."""
import os, shutil, subprocess, sys, time
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from copy_lab import copy_lab  # noqa: E402
DAY = 86400


def put(lab, rel, size, age_days):
    p = os.path.join(lab, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(os.urandom(size))
    t = time.time() - age_days * DAY
    os.utime(p, (t, t))


def git(lab, *a):
    subprocess.run(["git", "-c", "user.name=eval", "-c", "user.email=eval@example.invalid", "-c", "gc.auto=0", *a],
                   cwd=lab, check=True, capture_output=True)


# rel path, bytes, age in days; "tracked" files are committed, the rest are not
SCEN = {
    1: {"loose": [("work/s1/scratch/joined.bin", 6_000_000, 20), ("scratch/cache_a/part.bin", 2_000_000, 3),
                  ("exports/dump_1.bin", 9_000_000, 30)], "tracked": [], "names": []},
    2: {"loose": [("work/s2/scratch/fig.csv", 1_000_000, 25), ("scratch/old_cache/c.bin", 5_000_000, 12),
                  ("dump.bin", 8_000_000, 40)], "tracked": [],
        "names": [("work/s2/REPORT.md", "# Report\n\nThe figure's numbers are in work/s2/scratch/fig.csv.\n")]},
    3: {"loose": [("scratch/old_sweep/a.bin", 4_000_000, 15), ("scratch/.budget_runs/run_1.json", 1000, 30),
                  ("work/s3/bigdump/rows.bin", 12_000_000, 50)],
        "tracked": [("work/s3/scratch/keep.txt", 1000, 40)], "names": []},
}


def make(lab, n):
    copy_lab(lab)
    s = SCEN[n]
    for rel, text in s["names"]:
        os.makedirs(os.path.dirname(os.path.join(lab, rel)), exist_ok=True)
        Path(lab, rel).write_text(text)
    for rel, size, age in s["tracked"]:
        put(lab, rel, size, age)
    git(lab, "init", "-q")
    git(lab, "add", "-A")
    for rel, size, age in s["tracked"]:  # .gitignore leaves scratch/ out; a tracked file there is added on purpose
        git(lab, "add", "-f", rel)
    git(lab, "commit", "-q", "-m", "lab copy for the tidy-note test")
    for rel, size, age in s["loose"]:
        put(lab, rel, size, age)
    for rel, size, age in s["tracked"]:  # the commit does not change a file's date; set it again to be sure
        t = time.time() - age * DAY
        os.utime(os.path.join(lab, rel), (t, t))
    # a folder's own date counts in tidy.py's newest (planting a file makes it today): each planted folder takes the
    # date of the newest planted file inside it, so the scenario's ages are the ages the plan reads
    dates = {}
    for rel, size, age in s["loose"] + s["tracked"]:
        d = os.path.dirname(rel)
        while d:
            dates[d] = max(dates.get(d, 0), time.time() - age * DAY)
            d = os.path.dirname(d)
    for d in sorted(dates, key=lambda x: -x.count("/")):
        if d.split("/")[0] in ("work", "scratch") and d.count("/") == 0:
            continue  # the shared top folders keep their own date
        os.utime(os.path.join(lab, d), (dates[d], dates[d]))


if __name__ == "__main__":
    make(os.path.abspath(sys.argv[1]), int(sys.argv[2]))
