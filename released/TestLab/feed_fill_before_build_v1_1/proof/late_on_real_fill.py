"""late on a whole real day with its real fill, four stand-in worker processes (time_four_processes.py), and its counts held against the fill.

Usage: late_on_real_fill.py OUT_ROOT FEED_ROOT DAY. fill_(DAY) is linked into a new folder in the temp folder, where late_(DAY) is made
and removed at the end. Prints the stages, seconds, largest worker, and the filled trades per coin and hour against CAUGHT_(DAY).tsv;
also the rows of LATE_(DAY).parquet, all streams and hours, against the rows of the files late made. Exit 1 when not equal."""
import os
import resource
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))
sys.path.insert(0, HERE)

import ffb_late  # noqa: E402
import ffb_store  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
from filled_hours import caught_of  # noqa: E402
from time_four_processes import FourProcesses  # noqa: E402


def main():
    out_root, feed, day = sys.argv[1:4]
    fill = os.path.join(os.path.abspath(out_root), "fill_" + day)
    size = sum(os.path.getsize(os.path.join(top, n)) for top, _, names in os.walk(fill) for n in names
               if not os.path.islink(os.path.join(top, n)))
    vars(ffb_late)["Crew"] = FourProcesses
    with tempfile.TemporaryDirectory() as out:
        print("fill %.2f GB; free in the temp folder %.0f GB" % (size / 1e9, shutil.disk_usage(out).free / 1e9), flush=True)
        os.symlink(fill, os.path.join(out, "fill_" + day))
        start = time.monotonic()
        ffb_late.run_late(day, out, feed, 1.0)
        print("whole run %.0f s; largest worker %.1f GB" % (
            time.monotonic() - start, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1e9))
        home = os.path.join(out, "late_" + day)
        cells = pq.ParquetFile(os.path.join(home, "LATE_%s.parquet" % day)).read().to_pylist()
        rows = sum(pq.ParquetFile(os.path.join(ffb_store.day_folder(os.path.join(home, "feed"), d), ffb_store.hour_name(s, h))).metadata.num_rows
                   for s in ffb_store.STREAM_ID for d, h in [(ffb_store.shift(day, -1), 23)] + [(day, h) for h in range(24)])
    caught = caught_of(os.path.join(fill, "CAUGHT_%s.tsv" % day))
    got = {(c["symbol"], c["hour"]): c["filled"] for c in cells if c["stream"] == "trade" and c["hour"] >= 0}
    wrong = [(k, caught.get(k, 0), got.get(k, 0)) for k in sorted(set(caught) | set(got)) if caught.get(k, 0) != got.get(k, 0)]
    counted = sum(c["rows"] for c in cells)
    print("filled: caught %d, late %d, %d cells differ; rows: in the files %d, counted %d" % (
        sum(caught.values()), sum(got.values()), len(wrong), rows, counted))
    for one in wrong[:5]:
        print("differs: %s, CAUGHT %d, late %d" % one)
    return 1 if wrong or rows != counted else 0


if __name__ == "__main__":
    sys.exit(main())
