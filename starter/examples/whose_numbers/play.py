#!/usr/bin/env python3
"""A small bakery, and what came into the house from outside. A program asks each file where it is from. No AI.

usage: python3 starter/examples/whose_numbers/play.py        a second, in a new folder that is thrown away afterwards
The program is tools/origin.py of the kit. First the house as it is, then what somebody has put right, and then the same questions once more.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIGIN = os.path.realpath(os.path.join(HERE, "..", "..", "kit", "tools", "origin.py"))


def change(path, old, new):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if text.count(old) != 1:
        raise ValueError(f"{path}: {old!r} stands there {text.count(old)} times")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text.replace(old, new))


def main():
    lab = os.path.join(os.path.realpath(tempfile.mkdtemp(prefix="whose_numbers_")), "bakery")
    for d in ("docs", "data", "ops"):
        shutil.copytree(os.path.join(HERE, d), os.path.join(lab, d))
    os.makedirs(os.path.join(lab, "tools"))
    shutil.copy(ORIGIN, os.path.join(lab, "tools", "origin.py"))

    def origin(*words):
        print(f"\n$ python3 tools/origin.py {' '.join(words)}", flush=True)
        return subprocess.run([sys.executable, "tools/origin.py", *words], cwd=lab, check=False).returncode
    try:
        print("The house as it is.")
        origin("check")
        origin("day", "2026-10-07")
        origin("may", "mill", "results")
        page = os.path.join(lab, "docs", "ORIGIN.toml")
        change(page, 'list    = ["Harbour", "Market", "Station"]', 'list    = ["Harbour", "Market", "Old Town", "Station"]\ngone    = { "Old Town" = 2026-08-15 }')
        with open(page, "a", encoding="utf-8") as fh:
            fh.write('\n[[was]]\nname = "flour"\nfrom = 2026-10-01\nis   = "a sack of 25 kilos"\nwas  = "one kilo"\n'
                     '\n[[settled]]\nday = 2026-10-07\nwhy = "a school class paid at one minute to ten, and the bank counted it after ten"\n')
        shutil.rmtree(os.path.join(lab, "data", "in", "free_download"))
        till = os.path.join(lab, "data", "in", "till", "2026-10-07.csv")
        with open(till, "a", encoding="utf-8") as fh:
            fh.write("Station,09,388.20\nStation,10,133.30\n")
        shutil.copy(till, os.path.join(lab, "data", "days", "2026-10-07.csv"))
        print("\nSomebody has put it right. The same questions once more.")
        first = origin("check")
        origin("day", "2026-10-07")
        origin("of", "data/in/mill/prices.csv")
        return first
    finally:
        shutil.rmtree(os.path.dirname(lab))


if __name__ == "__main__":
    sys.exit(main())
