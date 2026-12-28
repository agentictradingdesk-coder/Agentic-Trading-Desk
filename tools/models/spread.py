#!/usr/bin/env python3
"""Many analysts, one question: read the answers of K Docs who studied the same world without seeing each other's work.

usage: python3 tools/spread.py <run folder>          a run made by tools/simulator.py setup ... --copies K
why: book chapter 5
When 164 teams of researchers were given the same market data and the same questions, their answers spread far more
than any one team's reported uncertainty, and teams guessed the spread too small; when 150 coding agents were given the
same, so did theirs. One analyst's answer is one draw from that spread. So the owner can put one question to K Docs in
K copies of the same world and read their answers side by side. For every world (seed) this prints each Doc's claim and
kind, how many said yes, and the desk's rule: a kind is the desk's majority proposal only when most of the Docs given the
world (more than half of all K, a Doc with no answer included) name the same kind; anything less is a question, not a
finding. A majority proposal still goes to the referee: only the referee's PASS makes a finding. At the end: in how
many worlds all Docs agreed.
"""
import json
import os
import re
import sys


def proposal(proj):
    p = os.path.join(proj, "work", "world-question", "PROPOSAL.md")
    got = {}
    if os.path.isfile(p):
        with open(p) as f:
            lines = f.read().splitlines()
        for line in lines:
            m = re.fullmatch(r"- (claim|kind|try|tries): (.+)", line.strip())
            if m:
                got[m.group(1)] = m.group(2).strip()
    if got.get("claim") not in ("yes", "no"):
        return "missing", ""
    kind = " & ".join(sorted(x.strip().replace(":", "=") for x in got.get("kind", "none").split("&")))
    return got["claim"], (kind if got["claim"] == "yes" else "")


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    run = os.path.realpath(sys.argv[1])
    with open(os.path.join(run, "SIMULATOR.json")) as f:
        info = json.load(f)
    by_seed = {}
    for w in info["worlds"]:
        by_seed.setdefault(w["seed"], []).append((w["world"], *proposal(w["project"])))
    agree, out = 0, []
    print("| seed | Docs | answers | yes | most-named kind | the desk's answer |")
    print("|---|---|---|---|---|---|")
    for seed, rows in sorted(by_seed.items()):
        answered = [r for r in rows if r[1] != "missing"]
        kinds = [r[2] for r in answered if r[1] == "yes"]
        top = max(set(kinds), key=kinds.count) if kinds else ""
        need = len(rows) // 2 + 1          # most of the Docs given the world, not of those that answered
        verdict = (f"majority proposal: {top}" if kinds and kinds.count(top) >= need else
                   ("no" if not kinds else "a question, not a finding"))
        same = len({(r[1], r[2]) for r in answered}) == 1 and len(answered) == len(rows)
        agree += same
        ans = "; ".join(f"{w} {c}{' ' + k if k else ''}" for w, c, k in rows)
        print(f"| {seed} | {len(rows)} | {ans} | {len(kinds)} of {len(answered)} | {top or '-'} ({kinds.count(top) if kinds else 0}) | {verdict} |")
        out.append({"seed": seed, "answers": rows, "verdict": verdict, "all_agree": same})
    print(f"\nall Docs gave the same answer in {agree} of {len(by_seed)} worlds")
    with open(os.path.join(run, "SPREAD.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
