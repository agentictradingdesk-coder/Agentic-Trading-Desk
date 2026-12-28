#!/usr/bin/env python3
"""Make a small lab with a made-up market in it and one finished study, to count again on your own computer.

usage: python3 tools/try_market.py <new folder>
why: docs/TRY_IT.md, part 2 (book chapters 35 to 42)
What it does, in order:
  1. starts a new team in the folder (tools/new_team.py): five coins, the working months September 2025 to May 2026;
  2. makes the same made-up market the study had (tools/make_world.py: the same number always gives the same bytes). One
     kind of sharp drop comes back more often than the others, and which one it is stands in <folder>_answer.json;
  3. copies the finished study into it (work/world-question): the question, four tries, the report, the proposal.
Nothing in it is a real price. Exit 0 when the lab is ready.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
import os
import shutil
import subprocess
import sys

DESK = os.path.dirname(os.path.dirname(os.path.dirname(_REAL)))
STUDY = os.path.join("work", "world-question")
SEED, EFFECT = "505", "20"          # the study's own market: this number, and drops that come back 20 points more often


def run(words, cwd):
    r = subprocess.run([sys.executable] + words, cwd=cwd, capture_output=True, text=True, check=False)
    if r.returncode:
        sys.exit(f"{words[0]} stopped:\n{(r.stdout + r.stderr)[-800:]}")
    return r.stdout


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__.split("\n\n")[1])
    lab = os.path.realpath(sys.argv[1])
    answer = lab + "_answer.json"
    if os.path.exists(answer):
        sys.exit(f"there is an answer from an earlier try: {answer}. Move it away, or take another folder name")
    run([os.path.join(DESK, "tools", "new_team.py"), lab, "--name", "Market Lab", "--goal", "Find out which sharp drops come back",
         "--subjects", "BTC,ETH,SOL,HYPE,ZEC", "--subject-field", "coins", "--subject-word", "coin",
         "--working-first", "2025-09", "--working-last", "2026-05"], DESK)
    settings = os.path.join(lab, "team.toml")
    with open(settings) as fh:
        text = fh.read()
    if text.count('\nkind = "shop"') != 1:
        sys.exit('team.toml has no line kind = "shop" to change into a market')
    with open(settings, "w") as fh:
        fh.write(text.replace('\nkind = "shop"', '\nkind = "market"'))
    run([os.path.join("tools", "make_world.py"), "data", "--seed", SEED, "--effect", EFFECT, "--key", answer], lab)
    shutil.copytree(os.path.join(DESK, STUDY), os.path.join(lab, STUDY))
    print(f"the lab is ready: {lab}\nthe answer is in {answer}: read the study first")
    return 0


if __name__ == "__main__":
    sys.exit(main())
