"""late on one whole real day with four real worker processes, where the sandbox lets no process pool start.

Usage: time_four_processes.py FEED_ROOT DAY. Everything is the tool's own code; only the pool is another one: each stage's tasks are
shared out by file size over four child processes of this script, which get their jobs and give their results through pickle files in
the temp folder. The fill's out-root is planted as in time_whole_day.py. Prints, and writes time_four_processes.parquet beside this file."""
import os
import pickle
import resource
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
sys.path.insert(0, HERE)

import ffb_late  # noqa: E402
import ffb_store  # noqa: E402
import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
from time_whole_day import plant_fill  # noqa: E402

TASKS = {"layout_of": ffb_store.layout_of, "measure": ffb_late.measure, "move": ffb_late.move, "look_again": ffb_late.look_again}
stages = []


class FourProcesses:
    def __enter__(self):
        return self

    def __exit__(self, *_):
        return None

    def run(self, task, jobs, weights):
        start, shares, filled = time.monotonic(), [[] for _ in range(4)], [0] * 4
        for key in sorted(jobs, key=lambda k: -weights[k]):
            k = filled.index(min(filled))
            shares[k].append((key, jobs[key]))
            filled[k] += weights[key]
        out = {}
        with tempfile.TemporaryDirectory() as folder:
            children = []
            for k, share in enumerate(shares):
                path = os.path.join(folder, str(k))
                with open(path, "wb") as f:
                    pickle.dump((task.__name__, share), f)
                children.append((path, subprocess.Popen([sys.executable, "-B", os.path.abspath(__file__), "child", path])))
            for path, child in children:
                if child.wait():
                    raise SystemExit("a worker ended with %d in %s" % (child.returncode, task.__name__))
                with open(path + ".done", "rb") as f:
                    out.update(pickle.load(f))
        seconds = time.monotonic() - start
        stages.append({"stage": task.__name__, "tasks": len(jobs), "seconds": seconds})
        print("%s: %d tasks, %.0f s, load %.0f" % (task.__name__, len(jobs), seconds, os.getloadavg()[0]), flush=True)
        return out


def child(path):
    with open(path, "rb") as f:
        name, share = pickle.load(f)
    with open(path + ".done", "wb") as f:
        pickle.dump({key: TASKS[name](job) for key, job in share}, f)


def main():
    if sys.argv[1] == "child":
        child(sys.argv[2])
        return
    feed, day = sys.argv[1], sys.argv[2]
    vars(ffb_late)["Crew"] = FourProcesses
    with tempfile.TemporaryDirectory() as out:
        plant_fill(feed, day, out)
        start = time.monotonic()
        ffb_late.run_late(day, out, feed, 1.0)
        stages.append({"stage": "whole run", "tasks": 0, "seconds": time.monotonic() - start})
    print("whole run %.0f s; largest worker %.1f GB" % (stages[-1]["seconds"],
                                                      resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1e9))
    pq.write_table(pa.Table.from_pylist(stages), os.path.join(HERE, "time_four_processes.parquet"))


if __name__ == "__main__":
    main()
