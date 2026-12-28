#!/usr/bin/env python3
"""How long does it take to write one slip so that it is really on the disk, and not only in memory?

needs: nothing
takes: 1 s
varies: yes, with the disk of your computer
came out: far less than a hundredth of a second for each slip. So a slip for every decision costs nothing
2,000 slips of the diary, each with the fingerprint of the one before it, each pushed to the disk before the next one is begun.
"""
import hashlib
import json
import os
import statistics
import tempfile
import time

SLIP = {"saw": "Ether 2382, 4 s old", "doc": 62, "rule": "yes v3", "doors": ["yes", "yes"], "who": "you", "why": "Pressed the wrong one."}


def main():
    before, took = "0" * 64, []
    with tempfile.NamedTemporaryFile(dir=os.path.expanduser("~")) as diary:           # /tmp may be in memory
        for number in range(2000):
            start = time.perf_counter()
            line = json.dumps({"no": number, **SLIP, "before": before}).encode()
            before = hashlib.sha256(line).hexdigest()
            diary.write(line + b"\n")
            diary.flush()
            os.fsync(diary.fileno())
            took.append(1000 * (time.perf_counter() - start))
    took.sort()
    print(f"2,000 slips, in thousandths of a second: middle {statistics.median(took):.2f}, 99 of 100 under {took[1979]:.2f}, the slowest {took[-1]:.1f}")


if __name__ == "__main__":
    main()
