"""A proof: every list that is there has a copy with the same words in it."""
import os
import sys

bad = []
for name in sorted(os.listdir("wishes")):
    there = os.path.join("second_place", name)
    with open(os.path.join("wishes", name), encoding="utf-8") as fh:
        now = fh.read()
    copied = None
    if os.path.exists(there):
        with open(there, encoding="utf-8") as fh:
            copied = fh.read()
    if copied != now:
        bad.append(name)
many = len(os.listdir("wishes"))
print(f"no good copy of {bad[-1]} ({len(bad)} of {many} lists)" if bad else f"{many} lists, every copy read and the same")
sys.exit(1 if bad else 0)
