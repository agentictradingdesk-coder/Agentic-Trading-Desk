#!/usr/bin/env python3
"""The program of read-the-market. The questions stand in questions.csv, beside this file. Write your own there.

  python3 words.py look    prices.csv OAK [--history 250]                  writes readings.csv, and puts questions.csv beside it
  python3 words.py fits    questions.csv readings.csv answers.csv          is every answer allowed, and are the readings copied right?
  python3 words.py picture questions.csv answers.csv second.csv            writes picture.csv: where do both readers say the same?

No fixed limits: 3 percent is a big day for one name and nothing for another. So each reading gets a word by its place among its own past days.
"""
import argparse
import csv
import os
import re
import shutil
import sys
from statistics import mean, median

WORDS = ((5, "very low"), (20, "low"), (80, "usual"), (95, "high"), (101, "very high"))    # lower on so many percent of its days


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        head = fh.readline()
        fh.seek(0)
        return [{k.strip().lower(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(fh, delimiter=max(",;\t|", key=head.count))]


def write(path, head, lines):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(lines)


def look(a):
    close, volume = {}, {}
    for r in rows(a.prices):
        close.setdefault(r["name"], {})[r["date"]] = float(r["close"])
        if r.get("volume"):
            volume.setdefault(r["name"], {})[r["date"]] = float(r["volume"])
    if a.name not in close:
        sys.exit(f"There is no {a.name} in the prices. There is: {', '.join(sorted(close))}")
    days = sorted(close[a.name])[-a.history - 81:]
    c = [close[a.name][d] for d in days]
    move = [None] + [(y / x - 1) * 100 for x, y in zip(c, c[1:])]
    others = [None]
    for x, y in zip(days, days[1:]):
        m = [(p[y] / p[x] - 1) * 100 for n, p in close.items() if n != a.name and x in p and y in p]
        others.append(median(m) if m else None)
    v = [volume.get(a.name, {}).get(d) for d in days]
    n = len(days)
    what = {
        "move today": (move, "%"),
        "others today": (others, "%"),
        "against the others": ([m - o if m is not None and o is not None else None for m, o in zip(move, others)], "%"),
        "move in 20 days": ([(c[k] / c[k - 20] - 1) * 100 if k >= 20 else None for k in range(n)], "%"),
        "swings": ([mean(abs(m) for m in move[k - 9:k + 1]) if k >= 10 else None for k in range(n)], "% a day"),
        "traded": ([v[k] / median(v[k - 20:k]) if k >= 20 and all(v[k - 20:k + 1]) else None for k in range(n)], " times its last 20 days"),
        "under its high": ([(c[k] / max(c[max(0, k - 60):k + 1]) - 1) * 100 if k >= 60 else None for k in range(n)], "%"),
    }
    out = []
    for name, (values, unit) in what.items():
        past = [x for x in values[:-1] if x is not None][-a.history:]
        if values[-1] is None or len(past) < 60:
            continue                                                           # too little past to say what is usual
        lower = 100 * (sum(x < values[-1] for x in past) + sum(x == values[-1] for x in past) / 2) / len(past)
        out.append((name, f"{values[-1]:+.1f}{unit}" if unit.startswith("%") and name != "swings" else f"{values[-1]:.1f}{unit}", f"{lower:.0f}%", next(w for top, w in WORDS if lower < top)))
    if len(out) < 3:
        sys.exit(f"{a.name} has only {n} days. To say what is usual it needs at least 80.")
    write("readings.csv", ("reading", "value", "lower_on", "word"), out)
    shutil.copyfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "questions.csv"), "questions.csv")


def fits(a):
    word, bad = {r["reading"]: r["word"] for r in rows(a.readings)}, []
    may = {r["nr"]: [x.strip().lower() for x in r["answers"].split(";")] for r in rows(a.questions)}
    for r in rows(a.answers):
        if r["nr"] not in may:
            bad.append(f"there is no question {r['nr']}")
            continue
        if r["answer"].lower() not in may[r["nr"]]:
            bad.append(f"question {r['nr']}: {r['answer']!r} is not an answer to it. It can be: {', '.join(may[r['nr']])}")
        said = [x.strip() for x in r.get("because", "").split(";") if x.strip()]
        if not said:
            bad.append(f"question {r['nr']}: because is empty. Copy the readings you go by, like traded: very high")
        for s in said:
            m = re.fullmatch(r"(.+?)\s*:\s*(.+)", s)
            if not m or m[1] not in word:
                bad.append(f"question {r['nr']}: {s!r} is not a reading. There is: {', '.join(word)}")
            elif m[2].lower() != word[m[1]]:
                bad.append(f"question {r['nr']}: you say {m[1]} is {m[2]}, and it is {word[m[1]]}")
    print("\n".join(bad))
    sys.exit(1 if bad else 0)


def picture(a):
    one, two = ({r["nr"]: r for r in rows(p)} for p in (a.answers, a.second))
    out = []
    for q in rows(a.questions):
        x, y = one[q["nr"]], two[q["nr"]]
        same = x["answer"].lower() == y["answer"].lower()
        out.append((q["nr"], q["question"], x["answer"] if same else "not clear", "yes" if same else "no", x["because"] if same else f"{x['answer']}, because {x['because']} / {y['answer']}, because {y['because']}"))
    write("picture.csv", ("nr", "question", "answer", "agree", "because"), out)
    print(f"both say the same on {sum(o[3] == 'yes' for o in out)} of {len(out)} questions")


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(required=True)
for do, words in ((look, ("prices", "name")), (fits, ("questions", "readings", "answers")), (picture, ("questions", "answers", "second"))):
    q = sub.add_parser(do.__name__)
    for w in words:
        q.add_argument(w)
    if do is look:
        q.add_argument("--history", type=int, default=250)
    q.set_defaults(do=do)
a = p.parse_args()
a.do(a)
