"""Builder's own run of ruling 4 point 5: the real loop begins while this process really has no open file left (errno 24).

The limit is lowered for real, nothing in the tool is replaced but the wait, which lifts the limit again at the second mark.
"""

import os
import resource
import signal
import sys
import tempfile
import threading
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import live_job_alarm as tool

OLD = resource.getrlimit(resource.RLIMIT_NOFILE)


class Stop(threading.Event):
    """Counts the waits: the limit is lifted at the second, and again set from the fourth to the sixth, then SIGTERM."""

    marks = 0

    def wait(self, timeout=None):
        del timeout
        Stop.marks += 1
        if Stop.marks in (2, 6):
            resource.setrlimit(resource.RLIMIT_NOFILE, OLD)
        if Stop.marks == 4:
            no_file_left()
        if Stop.marks == 8:
            os.kill(os.getpid(), signal.SIGTERM)
        time.sleep(1.01)
        return self.is_set()


def no_file_left():
    """Lowers the limit to the files open now."""
    with Path(os.devnull).open("rb") as f:
        fd = f.fileno()
    resource.setrlimit(resource.RLIMIT_NOFILE, (fd, OLD[1]))


def main():
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "x").write_text("x\n")
        cols = {"job": ["x"], "kind": ["file_mtime"], "path": [str(root / "x")], "cadence_s": [60]}
        pq.write_table(pa.table({**cols, "usual_publish_s": [60], "warmup_s": [0]}), root / "JOBS.parquet")
        tool.threading.Event = Stop
        names = {"--jobs": root / "JOBS.parquet", "--out": root / "out", "--inbox": "/usr/bin/true", "--sender": "s"}
        names |= {"--to": "a,b", "--notify": "/usr/bin/true", "--check-every": 1}
        sys.argv = ["live_job_alarm.py", *(str(w) for pair in names.items() for w in pair)]
        no_file_left()
        code = tool.main()
        print("exit code", code)
        for name in ("AGES_*.parquet", "SENT.parquet"):
            for p in (root / "out").glob(name):
                for r in pq.ParquetFile(p).read().to_pylist():
                    print(p.name, {k: r[k] for k in r if k not in ("limit_s", "seconds", "sent_t", "newest_output_time")})


if __name__ == "__main__":
    main()
