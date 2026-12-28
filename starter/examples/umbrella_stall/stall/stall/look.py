#!/usr/bin/env python3
"""What came of it? The program that looks up a day of the stall.

usage: python3 stall/look.py rain <day>        yes or no, from the rain gauge at the stall (stall/gauge.csv)
       python3 stall/look.py sold <day>        how many umbrellas, from the till (stall/till.csv)
why: book chapter 35. The last line is the answer. exit 75: nobody can know it yet. A day on which the gauge was broken is void: it counts for nobody.
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def cell(name, day):
    path = os.path.join(HERE, name)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8", newline="") as fh:
        return next((r[1] for r in csv.reader(fh) if r and r[0] == day), None)


def main(words):
    if len(words) != 2 or words[0] not in ("rain", "sold"):
        sys.exit(__doc__)
    found = cell("gauge.csv" if words[0] == "rain" else "till.csv", words[1])
    if found is None:
        print(f"{words[1]} is not written down yet")
        return 75
    if found == "broken":
        print("void: the gauge was broken")
    elif words[0] == "rain":
        print(f"{'yes' if float(found) >= 0.2 else 'no'}: {found} mm")
    else:
        print(found)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
