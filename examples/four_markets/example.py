#!/usr/bin/env python3
"""One study on four MADE-UP markets whose answer is known, judged by the lab's own referee.

usage: python3 examples/four_markets/example.py <new folder>
why: book chapter 36
The lab's own simulator (tools/simulator.py) makes each market: a sealed copy of this lab with months of made-up hourly
prices and readings for five coins (tools/make_world.py, seconds, a few MB), and the answer in a key file outside it.
Each of the four tells one lesson of the book's Part 5:
  A  one kind of sharp drop comes back 20 points more often (seed 4)   it is found, and the referee passes it on months
                                                                       nobody had seen (chapter 42)
  B  nothing is hidden (seed 4)                                        the best of 72 kinds clears the bar by luck, and
                                                                       the referee's luck line stops it (chapter 39)
  C  nothing is hidden, but one reading secretly knows the next hour (seed 9): the leak check must name it before any
     try (chapter 38)
  D  one kind comes back 20 points more often (seed 3)                 the best kind on the working months is a rarer
                                                                       cousin of it, with too few cases to confirm:
                                                                       a miss, never a false yes (chapter 42)
In each market a SCRIPTED analyst (analyst.py, no AI: the honest minimum, not the crew) asks the leak check, counts every
kind on the working months, saves one try and writes its proposal. Then the owner's step: tools/simulator.py score calls
the referee once, on the held-back months, and only then opens the key. Everything stays in <new folder>/<market>.
With the crew itself in place of analyst.py (it costs money): tools/simulator.py run. This example starts no agent.
Standard library only; needs git. The four run side by side, about half a minute in all.
"""
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(os.path.dirname(HERE))
SIMULATOR = os.path.join(LAB, "tools", "simulator.py")
COINS = "BTC,ETH,SOL,HYPE,ZEC"        # five are enough for the lesson; the lab's own list is longer
MARKETS = [("A", "a planted kind, found", ["--planted", "1", "--effect", "20", "--first-seed", "4"]),
           ("B", "nothing to find: luck", ["--planted", "0", "--effect", "20", "--first-seed", "4"]),
           ("C", "nothing to find, and the trap", ["--planted", "0", "--effect", "20", "--first-seed", "9", "--honeypot"]),
           ("D", "a planted kind, a rarer cousin found", ["--planted", "1", "--effect", "20", "--first-seed", "3"])]
GIT = ["git", "-c", "user.name=example", "-c", "user.email=example@example.invalid", "-c", "commit.gpgsign=false"]
HEAD = ["world", "what it teaches", "planted", "the analyst's proposal", "referee", "true uplift of the proposed kind", "desk right?"]


def sh(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{' '.join(cmd)} ended with {r.returncode}\n{(r.stdout + r.stderr)[-2000:]}")
    return r.stdout


def read_json(path):
    with open(path) as fh:
        return json.load(fh)


def one_market(out, name, teaches, args):
    """Make the market, let the scripted analyst work in it, call the referee: (row of the table, what to print)."""
    run, keys = os.path.join(out, name), os.path.join(out, "keys_" + name)
    sh([sys.executable, SIMULATOR, "setup", run, "--worlds", "1", "--keys", keys, "--subjects", COINS, *args])
    proj = read_json(os.path.join(run, "SIMULATOR.json"))["worlds"][0]["project"]
    shutil.copy(os.path.join(HERE, "analyst.py"), os.path.join(proj, "work", "world-question", "analyst.py"))
    said = sh([sys.executable, "work/world-question/analyst.py"], cwd=proj).strip()
    sh([*GIT, "add", "-A"], cwd=proj)
    sh([*GIT, "commit", "-qm", "the analyst's one try"], cwd=proj)
    sh([sys.executable, SIMULATOR, "score", run, "--keys", keys])
    s = read_json(os.path.join(run, "SCORE.json"))[0]
    proposal = "yes: " + s["kind"] if s["doc_claim"] == "yes" else s["doc_claim"]
    right = "yes" if s["desk_right"] else "no"
    row = [name, teaches, s["truth"], proposal, s["referee"], "-" if s["true_uplift"] is None else str(s["true_uplift"]), right]
    return row, [f"{name}  {teaches}", f"   analyst: {said}", f"   referee: {s['referee_line'][:240]}",
                 f"   key opened: planted {s['truth']}; right answer: {right}"]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if os.path.exists(sys.argv[1]):
        sys.exit(f"REFUSED: {sys.argv[1]} exists; name a new folder")
    out, t0 = os.path.abspath(sys.argv[1]), time.time()
    if out.startswith(LAB + os.sep):
        sys.exit("REFUSED: the folder must be outside the project: the answers are written there")
    os.makedirs(out)
    with ThreadPoolExecutor(max_workers=len(MARKETS)) as ex:
        rows = []
        for row, lines in ex.map(lambda m: one_market(out, *m), MARKETS):
            rows.append(row)
            print("\n".join(lines), flush=True)
    table = os.path.join(out, "SCORE.tsv")
    with open(table, "w") as fh:
        fh.write("".join("\t".join(r) + "\n" for r in [HEAD, *rows]))
    print(f"ALL DONE in {time.time() - t0:.0f} s: the table is {table}")


if __name__ == "__main__":
    main()
