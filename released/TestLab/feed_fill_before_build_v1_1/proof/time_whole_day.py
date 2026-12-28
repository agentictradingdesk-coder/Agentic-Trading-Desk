"""late on one whole real day, all coins, six streams, as its own command: seconds, GB and memory (limit 300 s, ruling 1 point 5).

Usage: time_whole_day.py FEED_ROOT DAY. The fill's out-root is planted: the recorder's trade hours as links, nothing filled. It and the
late day go to the temp folder and are removed. Prints, and writes time_whole_day.parquet beside this file."""
import hashlib
import os
import resource
import subprocess
import sys
import tempfile
import time

import pyarrow as pa
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(os.path.dirname(HERE), "src", "feed_fill_before_build_v1_1.py")


def sha16(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()[:16]


def plant_fill(feed, day, out):
    root, marks = os.path.join(out, "fill_" + day), []
    for top, _, names in os.walk(os.path.join(feed, "sealed", "day=" + day)):
        for name in names:
            rel = os.path.join("feed", os.path.relpath(os.path.join(top, name), feed))
            os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
            os.symlink(os.path.join(top, name), os.path.join(root, rel))
            if os.path.basename(top) == "trade":
                marks.append("%s  %s\n" % (sha16(os.path.join(top, name)), rel))
    with open(os.path.join(root, "FILLED_%s.ok" % day), "w") as f:
        f.writelines(marks)


def main():
    feed, day = sys.argv[1], sys.argv[2]
    with tempfile.TemporaryDirectory() as out:
        plant_fill(feed, day, out)
        load, start = os.getloadavg()[0], time.monotonic()
        log = os.path.join(out, "said.txt")
        with open(log, "w") as f:
            child = subprocess.Popen([sys.executable, "-B", TOOL, "late", day, "--out-root", out, "--feed", feed], stdout=f, stderr=f)
            try:
                code = child.wait(timeout=540)
            except subprocess.TimeoutExpired:
                child.terminate()
                code = child.wait()
        seconds = time.monotonic() - start
        with open(log) as f:
            said = f.read()
        print(said[-3500:])
    used = resource.getrusage(resource.RUSAGE_CHILDREN)
    row = {"day": day, "exit": code, "seconds": seconds, "cpu_seconds": used.ru_utime + used.ru_stime,
           "largest_process_gb": used.ru_maxrss / 1e9, "load_before": load, "load_after": os.getloadavg()[0],
           "threads_only": "going on in threads" in said}
    print(row)
    pq.write_table(pa.Table.from_pylist([row]), os.path.join(HERE, "time_whole_day.parquet"))


if __name__ == "__main__":
    main()
