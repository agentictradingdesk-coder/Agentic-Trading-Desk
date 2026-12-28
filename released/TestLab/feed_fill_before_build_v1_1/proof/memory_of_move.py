"""Ruling 8 point 7: what the largest worker of late holds. One child process per stream: measure, then move, of its largest file hour.

Usage: memory_of_move.py OUT_ROOT FEED_ROOT DAY. Prints per stream, in GB: the process's largest memory after measure and after move, the
most Arrow held at once, the largest table of one coin, the tables a Reader keeps for files whose coins share row groups, and the arrays
of the new arrivals. Reads the real files; the hour written anew goes to the temp folder and is removed. Writes memory_of_move.parquet."""
import json
import os
import resource
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))

import ffb_late  # noqa: E402
import ffb_store  # noqa: E402
import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

GB = 1e9


def peak():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / GB


def child(out_root, feed, day, stream):
    day_ms, lines, sources = ffb_store.day_ms(day), ffb_store.read_manifest(feed, day)[1], []
    folder = ffb_store.day_folder(os.path.join(out_root, "fill_" + day, "feed"), day)
    for hour in range(24):
        parts = [os.path.join(feed, "sealed", x["file"]) for x in lines
                 if (x["stream"], x["kind"], x["hour"]) == (stream, "late", "%s%02d" % (day, hour))]
        main_file = os.path.join(folder, ffb_store.hour_name(stream, hour))
        sources.append(ffb_store.Source(stream, hour, ffb_store.layout_of(main_file), [ffb_store.layout_of(p) for p in parts]))
    normal, late_coins, big = {}, {}, {"coin": 0, "kept": 0, "new": 0, "rows": 0, "after_arrivals": 0, "before_prove": 0}
    by_size = sorted(range(1, 22), key=lambda h: -os.path.getsize(sources[h].main.path))
    hour = None
    for h in by_size:
        _, late_coins[h] = ffb_late.measure((ffb_late.near(sources, h), h, day_ms, ffb_late.NS_PER_S))
        if late_coins[h]:
            hour = h
            break
    if hour is None:
        print(json.dumps({"stream": stream, "hour": -9}))
        return
    for h in (hour - 1, hour, hour + 1):
        rows, _ = ffb_late.measure((ffb_late.near(sources, h), h, day_ms, ffb_late.NS_PER_S))
        normal.update({(h, coin): row["normal_ns"] for coin, row in rows.items()})
    after_measure, old_coin, old_new = peak(), ffb_store.Reader.coin, ffb_late.new_arrivals

    def coin(self, layout, symbol, columns=None):
        tab = old_coin(self, layout, symbol, columns)
        big["coin"], big["rows"] = max(big["coin"], tab.nbytes), max(big["rows"], tab.num_rows)
        big["kept"] = max(big["kept"], sum(held.nbytes for held, _ in self.split.values()))
        return tab

    def new_arrivals(*args):
        got = old_new(*args)
        big["new"] += 0 if got is None else got[0].nbytes + got[1].nbytes
        big["after_arrivals"] = peak()
        return got

    old_prove = ffb_late.prove

    def prove(*args):
        big["before_prove"] = peak()
        return old_prove(*args)

    vars(ffb_late)["prove"] = prove
    vars(ffb_store)["Reader"] = type("Reader", (ffb_store.Reader,), {"coin": coin})
    vars(ffb_late)["new_arrivals"] = new_arrivals
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as out:
        ffb_late.move((sources, hour, late_coins[hour], normal, day_ms, ffb_late.NS_PER_S, os.path.join(out, "a", "x"),
                       os.path.join(out, "b", "y")))
    print(json.dumps({"stream": stream, "hour": hour, "file_gb": os.path.getsize(sources[hour].main.path) / GB,
                      "seconds": time.monotonic() - start, "after_measure_gb": after_measure, "after_move_gb": peak(),
                      "arrow_most_gb": pa.default_memory_pool().max_memory() / GB, "pool": pa.default_memory_pool().backend_name,
                      "after_arrivals_gb": big["after_arrivals"], "after_writing_gb": big["before_prove"], "largest_coin_rows": big["rows"],
                      "largest_coin_gb":big["coin"] / GB, "kept_tables_gb": big["kept"] / GB, "new_arrivals_gb": big["new"] / GB}))


def main():
    if len(sys.argv) == 5:
        child(*sys.argv[1:5])
        return
    rows = []
    for stream, cache in [(s, "1") for s in ffb_store.STREAM_ID] + [("bookTicker", "0")]:
        said = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), *sys.argv[1:4], stream], capture_output=True, text=True,
                              check=True, env=dict(os.environ, MallocLargeCache=cache)).stdout
        rows.append(dict(json.loads(said), keeps_freed_blocks=cache))
        print(rows[-1], flush=True)
    pq.write_table(pa.Table.from_pylist(rows), os.path.join(HERE, "memory_of_move.parquet"))


if __name__ == "__main__":
    main()
