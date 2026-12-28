"""Plays an AI that reads reports, and makes mistakes as often as the best ones do: python3 play.py truth.json [how often the second falls for the same trap]

It is started the way the keeper starts an AI: the question comes in, the files lie in the folder, the answer is a file. It knows the truth and errs on purpose:

  3.6 of 100 numbers are wrong at the first look, and the kinds of mistakes are those of a public test of eight AIs on real company reports, 2026
  (983 of 27,472 numbers: https://daloopa.com/benchmark/benchmarking-ai-agents-complex-financial-retrieval)
  where the first one fell for a trap, the second one falls for the same trap every other time. That is our guess, so change it and see
  whoever hears that something does not fit looks again, and finds the own mistake in 7 of 10 looks. Our guess too

What it answered at every look is written down beside truth.json, in looks/. So one can see what the same AI would have done alone.
"""
import csv
import hashlib
import json
import os
import re
import sys

OFTEN, FINDS = 0.036, 0.7
KINDS = [(0.46, "another line"), (0.16, "no answer"), (0.14, "an earlier number"), (0.10, "another year"), (0.14, "something else")]
QUARTERS = ("another unit", "one quarter")                                   # what stands under "something else"


def dice(*what):
    """always the same number for the same question, between 0 and 1"""
    return int(hashlib.sha256("|".join(map(str, what)).encode()).hexdigest()[:12], 16) / 16 ** 12


def mistake(company, item, facts, who):
    """what this one takes by mistake at the first look, or None. (value, unit, quote, kind)"""
    if dice(company, item, who, "errs") >= OFTEN:
        return None
    x, kind = dice(company, item, who, "kind"), "something else"
    for share, k in KINDS:
        x -= share
        if x < 0:
            kind = k
            break
    if kind == "no answer" and facts["value"] != "not found":
        return "not found", "", "", kind
    traps = [t for t in facts["traps"] if t[0] == kind] or [t for t in facts["traps"] if t[0] in QUARTERS] or facts["traps"]
    if not traps:
        return None
    k, value, unit, quote = traps[int(dice(company, item, who, "which") * len(traps))]
    return ("not found", "", "", "no answer") if value == "not found" else (value, f"EUR {unit}", quote, k)


def first_look(company, facts, who, same):
    out = {}
    for item, f in facts.items():
        m = mistake(company, item, f, "first")
        if who == "second" and not (m and dice(company, item, "same trap") < same):
            m = mistake(company, item, f, "second")
        out[item] = (*m[:3], m[3]) if m else (f["value"], f["unit"], f["quote"], "")
    return out


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def main(truth, same=0.5):
    asked = sys.stdin.read()
    with open("report.txt", encoding="utf-8") as fh:
        company = fh.readline().strip()
    with open(truth, encoding="utf-8") as fh:
        facts = json.load(fh)[company]["items"]
    facts = {r["item"]: facts[r["item"]] for r in rows("wanted.csv")}
    second = "second.csv" in asked
    file, who = ("second.csv", "second") if second else ("numbers.csv", "first")
    look = first_look(company, facts, who, same)
    notes = os.path.join(os.path.dirname(os.path.abspath(truth)), "looks", f"{company}.jsonl")
    os.makedirs(os.path.dirname(notes), exist_ok=True)
    with open(notes, "a+", encoding="utf-8") as fh:
        fh.seek(0)
        n = len(fh.readlines())
    if os.path.exists(file):                                                 # not the first time: what was there stays, but for the items that are spoken of
        old = {r["item"]: r for r in rows(file)}
        told = " ".join([*asked.partition("The last try was not right:")[2].split("Everything you need")[0].split(), *re.findall(r"do not agree about: (.*?)\. One of you", asked)])
        person = " ".join(re.findall(r"wants it once more: (.*)", asked))    # what a person says is right, is right
        for item, f in facts.items():
            r, right = old[item], (f["value"], f["unit"], f["quote"])
            mine = (r["value"], r["unit"], r.get("quote", ""))
            spoken = re.search(rf"\b{re.escape(item)}\b", told, re.I)
            look[item] = (*(right if f"{item} is" in person or spoken and dice(company, item, who, "again", n) < FINDS else mine), "")
    with open(notes, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"who": who, "look": n + 1, "answers": {i: v[:2] for i, v in look.items()}, "kinds": {i: v[3] for i, v in look.items() if v[3]}}) + "\n")
    with open(file, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(("item", "value", "unit") if second else ("item", "value", "unit", "quote"))
        w.writerows((i, *v[:2]) if second else (i, *v[:3]) for i, v in look.items())


if __name__ == "__main__":
    main(sys.argv[1], *map(float, sys.argv[2:3]))
