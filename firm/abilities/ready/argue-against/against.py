#!/usr/bin/env python3
"""The program of argue-against.

  python3 against.py days  reasons.csv                   is every "until" a day?
  python3 against.py order reasons.csv weights.csv       writes against.csv: all reasons, the strong ones first
"""
import csv
import datetime
import sys


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        head = fh.readline()
        fh.seek(0)
        return [{k.strip().lower(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(fh, delimiter=max(",;\t|", key=head.count))]


def days(reasons):
    bad = []
    for r in rows(reasons):
        try:
            datetime.date.fromisoformat(r.get("until", ""))
        except ValueError:
            bad.append(f"reason {r['nr']}: until is {r.get('until') or 'empty'}. It has to be a day, like 2027-03-31. A doubt without an end is only a mood")
    print("\n".join(bad))
    sys.exit(1 if bad else 0)


def order(reasons, weights):
    w = {r["nr"]: r for r in rows(weights)}
    all_ = sorted(rows(reasons), key=lambda r: ("strong", "some", "weak").index(w[r["nr"]]["weight"].lower()))
    with open("against.csv", "w", encoding="utf-8", newline="") as fh:
        out = csv.writer(fh, lineterminator="\n")
        out.writerow(("nr", "weight", "reason", "would_show", "until", "because", "quote"))
        out.writerows((r["nr"], w[r["nr"]]["weight"].lower(), r["reason"], r["would_show"], r["until"], w[r["nr"]]["because"], r.get("quote", "")) for r in all_)


if len(sys.argv) == 3 and sys.argv[1] == "days":
    days(sys.argv[2])
elif len(sys.argv) == 4 and sys.argv[1] == "order":
    order(*sys.argv[2:])
else:
    sys.exit(__doc__)
