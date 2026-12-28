#!/usr/bin/env python3
"""A night in which the AI is used up, played twice with the same mail: in a house that has never heard of such a thing, and in one with tools/ai_away.py.

usage: python3 starter/examples/empty_glass/play.py        a few seconds, in two new folders that are thrown away afterwards
No AI runs. In its place stands a small program with a glass: while the glass is empty, it says the sentence of the real one and ends with an error. The mail,
the clock and everything else are the programs of the kit, called for each minute of the night from two o'clock to eight. The keeper's own round is left out.
"""
import datetime
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.realpath(os.path.join(HERE, "..", "..", "kit"))
SENTENCE = "You've hit your session limit \u00b7 resets 6:50am (UTC)"
EMPTY, FULL_AGAIN = "02:15", "04:50"         # the sentence says ten to seven, and that is not true
MAIL = {"02:20": ("archie", "doc", "count the rolls of December"), "02:30": ("keeper", "caretaker", "the copy of last night is not there"),
        "03:40": ("tally", "nitpick", "read my count once more")}
ROUND = '[[inbox.duty]]\nname = "round"\ntitle = "the round"\nmember = "maestro"\nevery_hour_at = 10\ntext = "Go round the house."\n\n# How an alarm'
AI = '#!/bin/sh\n[ -f scratch/empty ] || { echo "Result: done"; exit 0; }\ncat scratch/empty\nexit 1\n'


def change(path, old, new):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if text.count(old) != 1:
        raise ValueError(f"{path}: {old!r} stands there {text.count(old)} times")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text.replace(old, new))


def build(folder, knows):
    house = os.path.join(folder, "bakery")
    subprocess.run([sys.executable, os.path.join(KIT, "tools", "new_team.py"), house, "--name", "Corner Bakery", "--goal", "Bread until noon",
                    "--subjects", "CENTRE", "--subject-field", "shops", "--subject-word", "shop"], check=True, capture_output=True,
                   env=dict(os.environ, TEAM_DESIGNS_REGISTER=os.path.join(folder, "designs.md")))
    change(os.path.join(house, "team.toml"), "# How an alarm", ROUND)
    shutil.rmtree(os.path.join(house, "tools", "proc"))
    os.makedirs(os.path.join(house, "scratch"), exist_ok=True)
    with open(os.path.join(house, "scratch", "ai.sh"), "w", encoding="utf-8") as fh:
        fh.write(AI)
    os.chmod(os.path.join(house, "scratch", "ai.sh"), 0o755)
    if not knows:
        os.remove(os.path.join(house, "tools", "ai_away.py"))
    return house


def night(house):
    """Every minute from two o'clock to eight, and then what the mail has written down"""
    sys.path.insert(0, os.path.join(house, "tools"))
    import inbox  # noqa: PLC0415  (the mail of this house)
    inbox.draw_board = lambda now: None                  # the owner sleeps
    empty, now = os.path.join(house, "scratch", "empty"), datetime.datetime(2027, 2, 6, 2, 0, tzinfo=datetime.timezone.utc)
    seen, begun, jobs, done = 0, {}, [], set()
    counts = {"start": 0, "for nothing": 0, "given up": 0}
    while now.hour < 8:
        clock = f"{now:%H:%M}"
        if clock == EMPTY:
            with open(empty, "w", encoding="utf-8") as fh:
                fh.write(SENTENCE + "\n")
            print(f"{clock}  the glass is empty")
        if clock == FULL_AGAIN:
            os.remove(empty)
            print(f"{clock}  the glass is full again")
        if clock in MAIL:
            who, to, what = MAIL[clock]
            jobs.append(inbox.post(who, to, what, "Please look at it.", now))
            print(f"{clock}  mail for {to}: {what}")
        out = sys.stdout
        with open(os.devnull, "w", encoding="utf-8") as sys.stdout:
            inbox.tick(now, os.path.join(house, "scratch", "ai.sh"))
        sys.stdout = out
        rows = inbox.ledger_rows()
        for r in rows[seen:]:
            if r["event"] == "start":
                counts["start"] += 1
                back = os.path.join(house, "work", r["task"], "HANDBACK.txt")
                while not re.search(r"(?m)^rc=\d+$", inbox._text(back)):
                    time.sleep(0.005)
                begun[r["task"]] = clock
            elif r["event"] in ("done", "failed", "away"):
                counts["for nothing"] += r["event"] != "done"
                done |= set(r["ids"].split(",")) if r["event"] == "done" else set()
                print(f"{begun[r['task']]}  {r['member']} started: "
                      + {"done": "done", "failed": "ended at once, a failure", "away": "ended at once, and nobody calls it a failure"}[r["event"]])
            elif r["event"] == "undelivered":
                counts["given up"] += 1
                print(f"{clock}  given up, and passed on {r['detail'].partition(' after')[0]}")
            elif r["event"] in ("held", "missed"):
                print(f"{clock}  {r['member']}: {r['event']}, {r['detail']}")
        seen = len(rows)
        now += datetime.timedelta(minutes=1)
    print(f"\nStarted {counts['start']} times, {counts['for nothing']} of them for nothing. Given up: {counts['given up']} times. Jobs done at eight: "
          f"{sum(j in done for j in jobs)} of {len(jobs)}. Your mail:")
    for who in ("owner", "desk"):
        folder = os.path.join(inbox.BOX, who)
        for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            head, _ = inbox.read_msg(os.path.join(folder, f))
            print(f"  {head['Sent'][11:16]}  {head['Subject']}")


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "night":
        return night(sys.argv[2])
    folders = [tempfile.mkdtemp(prefix="empty_glass_") for _ in range(2)]
    try:
        for folder, knows, title in zip(folders, (False, True), ("A house that has never heard of it", "The same night, with tools/ai_away.py")):
            print(f"\n{title}\n", flush=True)
            subprocess.run([sys.executable, os.path.abspath(__file__), "night", build(folder, knows)], check=True)
    finally:
        for folder in folders:
            shutil.rmtree(folder)
    return 0


if __name__ == "__main__":
    sys.exit(main())
