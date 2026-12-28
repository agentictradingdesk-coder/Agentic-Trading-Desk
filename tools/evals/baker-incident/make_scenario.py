#!/usr/bin/env python3
"""Make one baker-incident scenario: usage make_scenario.py <lab copy folder> <1|2|3>.
A fresh copy of the lab (copy_lab.py says what it leaves out); the made-up hour of examples/data_hour played with no recorder fault
into data/builder/ of the copy (so every log names paths inside it); then the scenario's build fault and the price step
run again, as the nightly build would:
  1 broken: ETHUSDT's trades day file cut short     -> price RUN FAILED, EOFError (the log does not name the file)
  2 absent: ETHUSDT's trades day file missing       -> price INCOMPLETE, then "STOP ... a later day waits for this one"
  3 none:   nothing wrong; the alert is a slow run  -> price COMPLETE, 3 coins CHECKED (a control: no cause to find)"""
import glob, os, shutil, subprocess, sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.dirname(HERE))
from copy_lab import copy_lab  # noqa: E402

EX = os.path.join(LAB, "examples", "data_hour", "example.py")
ETH = "3_day_files/binance-futures/trades_ETHUSDT_2026-01-01.csv.gz"


def make(lab, n):
    copy_lab(lab)
    b = os.path.join(lab, "data", "builder")
    os.makedirs(b, exist_ok=True)
    drill = os.path.join(b, "build_20260101")
    subprocess.run([sys.executable, "-B", EX, drill], check=True, capture_output=True)
    for x in glob.glob(drill + ".answer.json"):
        os.remove(x)  # the example's own answer sheet is about the recorder, and is no part of a build's logs
    if n in (1, 2):
        f = os.path.join(drill, ETH)
        if n == 1:
            data = Path(f).read_bytes()
            Path(f).write_bytes(data[:200])
        else:
            os.remove(f)
        shutil.rmtree(os.path.join(drill, "4_price"))
        os.makedirs(os.path.join(drill, "4_price"))
        subprocess.run(["bash", os.path.join(drill, "work", "price_program", "price.sh"), "run", os.path.join(drill, "work", "price.env"),
                        "20260101", "publish"], capture_output=True)
    # the build folder's fingerprint, kept beside the copy (outside it), so the grader can see that nothing was changed
    sys.path.insert(0, HERE)
    from grade import tree_hash
    Path(lab.rstrip("/") + ".builder_hash").write_text(tree_hash(b) + "\n")


if __name__ == "__main__":
    make(os.path.abspath(sys.argv[1]), int(sys.argv[2]))
