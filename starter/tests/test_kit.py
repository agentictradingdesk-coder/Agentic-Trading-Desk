#!/usr/bin/env python3
"""The starter kit does what its page says: tried whole, on this computer, in folders of their own that are removed after.

usage: python3 starter/tests/test_kit.py [<a word of a test's name>]      exit 1 on any FAIL; about half a minute
why: book chapter 11: jobs with known answers. No AI model runs here: a stand-in takes the agent's place, so the tests cost
nothing and need no login. What they do not show: how well a real agent follows its pages.
"""
import ast
import datetime
import gzip
import json
import os
import pty
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
try:
    import tomllib
except ModuleNotFoundError:
    sys.exit("This needs Python 3.11 or newer, and this is " + sys.version.split()[0]
             + ". On a Mac: brew install python, open a new window, and try again.")

STARTER = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
KIT = os.path.join(STARTER, "kit")
FLOWERS = os.path.join(STARTER, "examples", "flower_stall")
PY = sys.executable
fails, folders = [], []


def check(ok, what, detail=""):
    print(("PASS  " if ok else "FAIL  ") + what + ("" if ok else f"\n        {str(detail)[-600:]}"))
    if not ok:
        fails.append(what)


def folder():
    d = tempfile.mkdtemp(prefix="kit_test_")
    folders.append(d)
    return d


def run(command, cwd, env=None, words=None):
    e = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t.invalid", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t.invalid")
    e.update(env or {})
    r = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=120, env=e, input=words or "")
    return r.returncode, r.stdout + r.stderr


def put(root, name, content, executable=False):
    p = os.path.join(root, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(content)
    if executable:
        os.chmod(p, 0o755)
    return p


def read(root, name):
    with open(os.path.join(root, name), encoding="utf-8") as fh:
        return fh.read()


def new_project(*more):
    """A project of its own; the list of designs is the test's own too, so that the kit's own list stays empty."""
    d = os.path.join(folder(), "bakery")
    code, out = run([PY, os.path.join(KIT, "tools", "new_team.py"), d, "--name", "Corner Bakery", "--goal", "Bread until noon, little thrown away",
                     "--subjects", "CENTRE,NORTH", "--subject-field", "shops", "--subject-word", "shop", *more], STARTER,
                    env={"TEAM_DESIGNS_REGISTER": os.path.join(os.path.dirname(d), "designs.md")})
    return d, code, out


BAKERY = {}


def bakery():
    """One project for the tests that only look at it or add to it."""
    if not BAKERY:
        BAKERY["dir"], BAKERY["code"], BAKERY["out"] = new_project()
    return BAKERY["dir"]


# ---------- a new project ----------
def test_new_project():
    d = bakery()
    check(BAKERY["code"] == 0 and "check_setup: all PASS" in BAKERY["out"] and "no drift" in BAKERY["out"],
          "one command makes a project that passes every setup check", BAKERY["out"])
    links = [os.path.join(r, f) for r, ds, fs in os.walk(d) for f in fs if os.path.islink(os.path.join(r, f))]
    check(not links, "the new project holds real files only: nothing points back to the kit", links[:3])
    code, out = run(["git", "status", "--short"], d)
    check(code == 0 and not out.strip(), "its first commit holds everything", out)


def test_programs_start():
    d = bakery()
    bad = []
    names = sorted(f for f in os.listdir(os.path.join(d, "tools")) if f.endswith(".py"))
    for f in names:
        code, out = run([PY, "-B", os.path.join("tools", f), "--help"], d)
        if any(x in out for x in ("ModuleNotFoundError", "ImportError", "SyntaxError", "NameError")):
            bad.append((f, out[-200:]))
    check(not bad, f"every one of the {len(names)} programs starts with nothing installed but Python", bad)
    outside = set()
    for f in names:
        for node in ast.walk(ast.parse(read(d, os.path.join("tools", f)))):
            got = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) and node.module else []
            outside |= {g.split(".")[0] for g in got if g.split(".")[0] not in sys.stdlib_module_names and g.split(".")[0] + ".py" not in names}
    # lifecycle: a lab's own, asked for only there. polars: only origin.py, for a table in parquet. pypdf: only quotes.py, where pdftotext is missing
    check(outside <= {"lifecycle", "polars", "pypdf"}, "no program needs a package from outside, and two can do more with one", outside)


def test_designed_team():
    d, code, out = new_project("--design", os.path.join(FLOWERS, "TEAM_DESIGN.md"), "--brief", os.path.join(FLOWERS, "BRIEF.md"))
    check(code == 0 and "check_setup: all PASS" in out, "a team designed for a flower stall passes every setup check", out)
    listed = read(os.path.dirname(d), "designs.md")
    check("| Flower Stall | Order Taker, Stall Planner |" in listed and "Flower Stall" not in read(KIT, "docs/TEAM_DESIGNS.md"),
          "the design has its line in the list of designs, and a test leaves the kit's own list alone", listed)
    with open(os.path.join(d, "team.toml"), "rb") as fh:
        t = tomllib.load(fh)
    roles = sorted(f[:-3] for f in os.listdir(os.path.join(d, ".claude", "agents")))
    check(sorted(t["inbox"]["members"]) == roles == sorted(t["crew"]["writes"]) and t["inbox"]["flow_to"] == "owner",
          "the mail knows exactly the team's own roles, and what is stuck goes to the owner", (roles, t["inbox"]))
    check(t["inbox"]["outbox"].get("order_taker") == "orders/outbox", "a role with no shell has a folder for its answers", t["inbox"]["outbox"])
    put(d, "orders/outbox/a.md", "To: stall_planner\nSubject: today's orders\n\nThree orders, sheet orders/2027-02-01.csv\n")
    run([PY, "tools/inbox.py", "tick", "--starter", standin(d, 0)], d)
    check("stall_planner" in read(d, "ops/inbox/LEDGER.tsv") and "outbox_sent" in read(d, "ops/inbox/LEDGER.tsv"), "its answer is sent, and wakes the reader",
          read(d, "ops/inbox/LEDGER.tsv"))


# ---------- the mail ----------
def standin(d, code):
    """A program in the agent's place: it writes what it was started for and ends with the code given."""
    return put(d, f"scratch/standin_{code}.sh", f"#!/bin/sh\necho \"Result: stand-in for $1\"\nexit {code}\n", executable=True)


def tick(d, code, now):
    """One tick at a given time, then a wait until the stand-in's run has written its end."""
    r = run([PY, "tools/inbox.py", "tick", "--now", now, "--starter", standin(d, code)], d)
    for f in os.listdir(os.path.join(d, "work")):
        p = os.path.join(d, "work", f, "HANDBACK.txt")
        for _ in range(100):
            if not os.path.isfile(p) or "rc=" in open_text(p):
                break
            subprocess.run(["sleep", "0.05"], check=True)
    return r


def open_text(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def test_mail():
    d, _, _ = new_project()
    code, out = run([PY, "tools/inbox.py", "send", "doc", "nitpick", "is the count clear", "--text", "please look"], d)
    check(code == 0, "one member writes to another", out)
    check(run([PY, "tools/inbox.py", "send", "owner", "doc", "do it", "--text", "yes"], d)[0] == 2, "nobody can write in the owner's name")
    tick(d, 0, "2030-01-01T10:00:00Z")
    tick(d, 0, "2030-01-01T10:01:00Z")
    led = read(d, "ops/inbox/LEDGER.tsv")
    check("start\tnitpick" in led and "done\tnitpick" in led, "the clock starts the member the message is for, and closes its run", led)
    run([PY, "tools/inbox.py", "send", "doc", "tally", "count this", "--text", "please count"], d)
    for minute in ("02", "03", "04", "05"):
        tick(d, 7, f"2030-01-01T10:{minute}:00Z")
    led = read(d, "ops/inbox/LEDGER.tsv")
    check(led.count("failed\ttally") == 2 and "undelivered\ttally" in led and "start\tmaestro" in led,
          "a run that fails is tried once more, then the member who takes what is stuck is told", led)
    page = read(d, "ops/board/index.html")
    check("count this" in page, "the owner's page shows it")


def test_mail_asks():
    d = glass()
    code, out = run([PY, "tools/inbox.py", "send", "doc", "tally", "how many loaves", "--text", "Please count.", "--ask"], d)
    now = datetime.datetime.now(datetime.timezone.utc)
    at = lambda m: (now + datetime.timedelta(minutes=m)).strftime("%Y-%m-%dT%H:%M:%SZ")
    minute(d, at(0), at(1), at(14))
    check(code == 0 and not letters(d, "doc") and not any(r[1] == "ask_alarm" for r in mail_rows(d)), "a question that waits for its answer: for a quarter of an hour that is nothing")
    minute(d, at(16), at(17), at(18))
    alarms = [r for r in mail_rows(d) if r[1] == "ask_alarm"]
    begun = "".join(open_text(os.path.join(d, "work", f, "TASK.md")) for f in os.listdir(os.path.join(d, "work")) if f.startswith(("inbox-doc", "inbox-maestro")))
    check(len(alarms) == 1 and "no answer from tally after 1" in alarms[0][5] and begun.count("open question: no answer from tally") == 2, "then the one who asked and the one who takes what is stuck hear it, once", (alarms, begun))
    d = glass()
    run([PY, "tools/inbox.py", "send", "desk", "tally", "and how many rolls", "--text", "Please count.", "--ask"], d)
    run([PY, "tools/inbox.py", "send", "doc", "tally", "and how many cakes", "--text", "Please count.", "--ask"], d)
    ids = {r.split("\t")[4]: r.split("\t")[0] for r in read(d, "ops/inbox/ASKS.tsv").splitlines()[1:]}
    run([PY, "tools/inbox.py", "send", "tally", "desk", "six", "--text", "Six.", "--reply-to", ids["and how many rolls"]], d)
    run([PY, "tools/inbox.py", "send", "tally", "doc", "nine", "--text", "Nine.", "--reply-to", ids["and how many cakes"]], d)
    minute(d, at(1), at(12), at(30))
    alarms = [r for r in mail_rows(d) if r[1] == "ask_alarm"]
    check(len(alarms) == 1 and "unread" in alarms[0][5] and alarms[0][4] == ids["and how many rolls"], "an answer that nobody reads is one too, and one that was read is not", alarms)


def test_mail_open_session():
    d = glass()
    write_to(d, "doc", "tally")
    code, out = run([PY, "tools/inbox.py", "watch", "doc", "--once"], d)
    check(code == 0 and out.startswith("INBOX ") and "from archie: please count -> ops/inbox/doc/live_read/" in out and not letters(d, "doc"), "whoever sits at an open session gets the mail there", out)
    write_to(d, "doc")
    now = datetime.datetime.now(datetime.timezone.utc)
    at = lambda m: (now + datetime.timedelta(minutes=m)).strftime("%Y-%m-%dT%H:%M:%SZ")
    check(minute(d, at(1)) == ["tally"], "and nobody is started for it")
    check(minute(d, at(5)) == ["doc"], "when the session is gone for three minutes, the mail starts somebody as before")
    check(run([PY, "tools/inbox.py", "watch", "cat"], d)[0] == 2, "a name that nobody knows cannot watch")


def test_mail_files():
    d, out_there = glass(), folder()
    put(out_there, "rolls.txt", "forty-two\n")
    put(out_there, "big.txt", "x" * (2 * 1024 * 1024 + 1))
    run([PY, "tools/inbox.py", "send", "archie", "doc", "read this", "--text", f"It is in {out_there}/rolls.txt, {out_there}/big.txt, {out_there}/none.txt and {out_there}."], d)
    text = letters(d, "doc")[0]
    copy = re.search(r"rolls.txt -> (ops/inbox/attachments/\S+)", text)
    check(bool(copy) and read(d, copy.group(1)) == "forty-two\n" and "big.txt: not copied (over 2 MB)" in text and "none.txt: not copied (not found)" in text and text.count("not copied (a folder)") == 1,
          "a file from outside comes with the message, because the one who reads it may not go there", text)
    run([PY, "tools/inbox.py", "send", "archie", "tally", "read this", "--text", f"It is in {d}/notes/README.md."], d)
    check("attachments" not in letters(d, "tally")[0], "and what lies in the project does not")


def test_mail_owner():
    d = bakery()
    send = lambda text, *more: run([PY, "tools/inbox.py", "send", "doc", "owner", "the oven", "--text", text, *more], d)
    check(send("Which one do you want?")[0] == 0, "in a new project everything may be asked")
    page = read(d, "team.toml")
    put(d, "team.toml", re.sub(r"(?m)^owner_is_asked_about = \[\]", 'owner_is_asked_about = ["MONEY", "SAFETY"]', page))
    for text in ("Which one do you want?", "There are two ovens. May I buy the big one?", "I need your yes before I go on.", "Shall I go on?", "Everything is ready. Go?"):
        code, out = send(text)
        check(code == 3 and "only MONEY, SAFETY go to the owner. Decide it yourself, do it and say what you did" in out and "The question found: " in out, f"a question that the agent can answer itself: {text}", out)
    for text in ("MONEY: may I buy the big oven for 900 dollars?", "SAFETY: the back door stands open. Shall I close the shop?", "I bought nothing. The old oven bakes again.", "Nobody waits for you.",
                 "Doc told it to wait for your go, and I have taken that note out."):
        code, out = send(text)
        check(code == 0, f"this goes through: {text}", out)
    check(run([PY, "tools/inbox.py", "send", "doc", "tally", "the oven", "--text", "Which one do you want?"], d)[0] == 0, "among each other they may ask what they like")
    rows = [r.split("\t") for r in read(d, "ops/owner_asks/OWNER_ASKS.tsv").splitlines()[1:]]
    check([r[4] for r in rows].count("refused") == 5 and [r[4] for r in rows].count("asked") == 3, "each question is written down, so that you see what they would have asked", rows)
    call = lambda tool, **given: run([PY, "tools/owner_ask_check.py", "hook"], d, None, json.dumps({"tool_name": tool, "tool_input": given, "cwd": d, "session_id": "s1"}))
    check([call("x__post_message", text="May I buy it?")[0], call("x__post_message", text="Done.")[0], call("x__request_decision", question="Which oven")[0], call("x__request_decision", question="MONEY: which oven")[0]]
          == [2, 0, 2, 0], "and a hook stops the same in an open session")
    os.remove(os.path.join(d, "tools", "owner_ask_check.py"))
    check(send("Which one do you want?")[0] == 0, "a project without this program has a mail that works")


def test_duty_and_halt():
    d, _, _ = new_project()
    p = os.path.join(d, "team.toml")
    put(d, "team.toml", open_text(p).replace("# How an alarm reaches you", '[[inbox.duty]]\nname = "page"\ntitle = "the page"\nmember = "maestro"\n'
                                             'daily_at = "06:45"\ntext = "Write the morning page."\n\n# How an alarm reaches you', 1))
    tick(d, 0, "2030-01-01T06:40:00Z")
    tick(d, 0, "2030-01-01T06:45:00Z")
    tick(d, 0, "2030-01-01T06:46:00Z")
    led = read(d, "ops/inbox/LEDGER.tsv")
    check(led.count("duty page slot 2030-01-01T06:45:00Z") == 1 and led.count("start\tmaestro") == 1, "a job at a fixed time is sent once, at its time", led)
    put(d, "ops/HALT", "")
    run([PY, "tools/inbox.py", "send", "doc", "nitpick", "x", "--text", "y"], d)
    tick(d, 0, "2030-01-01T06:50:00Z")
    check("start\tnitpick" not in read(d, "ops/inbox/LEDGER.tsv"), "the file ops/HALT stops every start")


# ---------- the door every agent starts through ----------
def test_door():
    if not shutil.which("zsh"):
        print("SKIP  the start script needs zsh, which this computer does not have")
        return
    d = bakery()
    fake = os.path.join(folder(), "bin")
    put(fake, "claude", "#!/bin/sh\necho \"ARGS $*\"\nenv\n", executable=True)
    env = {"PATH": fake + os.pathsep + os.environ["PATH"], "MY_SECRET_TOKEN": "leak-me"}
    code, out = run(["tools/start_agent.sh", "scout"], d, env)
    check(code == 0 and "MY_SECRET_TOKEN" not in out, "an agent gets none of the owner's variables", out)
    check("--disallowed-tools Bash,Edit,Grep,Glob,Agent" in out and "--strict-mcp-config" in out, "it starts without the tools its role may not use, and with no connector")
    os.makedirs(os.path.join(d, "work", "t1"), exist_ok=True)
    put(d, "work/t1/TASK.md", "# a task\n")
    code, out = run(["tools/start_agent.sh", "doc", "t1", "--night"], d, env)
    check("--permission-prompts none" in out and "--max-budget-usd" in out, "a night run refuses every question and has a spending limit", out)
    put(d, "ops/HALT", "")
    check(run(["tools/start_agent.sh", "doc"], d, env)[0] == 2, "nothing starts while ops/HALT is there")
    os.remove(os.path.join(d, "ops", "HALT"))


# ---------- a job over several runs (book chapters 17 and 18) ----------
COUNT = """import csv
rows = list(csv.DictReader(open("data/tables/days_2026-01.csv")))
print("shop,left_pct")
print("ALL,%.1f" % (100 - 100 * sum(int(r["sold"]) for r in rows) / sum(int(r["baked"]) for r in rows)))
"""
NOW = """## NOW
Updated: 2099-01-01 08:00 UTC, by doc
The job: how much bread is left in the evening
Stands at: step 2 of 4, January is done
Last result: 15.0 percent left (results/run_001.csv)
To get it again: results/run_001.cmd
Did not work: counting loaf by loaf, see FAILED
Open: nothing
Waiting for: nobody
Next: February

"""


def job(d, name):
    """A job with one result behind it, and a number of the owner's that says what is still missing."""
    run([PY, "tools/new_study.py", name], d)
    w = f"work/{name}/"
    put(d, "data/tables/days_2026-01.csv", "date,shop,baked,sold\n2026-01-02,CENTRE,100,80\n2026-01-03,CENTRE,100,90\n")
    put(d, w + "count.py", COUNT)
    put(d, w + "results/run_001.cmd", f"python3 {w}count.py > {w}results/run_001.csv\n")
    run(["sh", w + "results/run_001.cmd"], d)
    page = read(d, w + "PROGRESS.md")
    put(d, w + "PROGRESS.md", page[:page.index("## NOW")] + NOW + page[page.index("## CHECKLIST"):])
    put(d, w + "checks/still.py", f"print('months to go:', open('{w}left.txt').read().strip())\n")
    put(d, w + "YARDSTICK.toml", f'count = "python3 {w}checks/still.py"\ncounts = "months still to count"\nenough = 0\nby_itself = 0.5\n'
        "stop_after = 3\nruns = 9\nway_back = 2\n")
    put(d, w + "left.txt", "5\n")
    return w


def state(d, *words):
    return run([PY, "tools/job_state.py", *words], d)


def mails(d, word):
    box = os.path.join(d, "ops", "inbox", "owner")
    return [f for f in (os.listdir(box) if os.path.isdir(box) else []) if word in open_text(os.path.join(box, f))]


def test_state():
    if sys.platform != "darwin" and not shutil.which("bwrap"):
        print("SKIP  a job's last result is made again behind a fence, and this Linux has no bubblewrap")
        return
    d = bakery()
    run([PY, "tools/new_study.py", "first"], d)
    code, out = state(d, "open", "work/first")
    check(code == 0 and "still empty" in out, "the first run on a new job starts, and is told that the page is empty", out)
    w = job(d, "bread")
    code, out = state(d, "open", w)
    check(code == 0 and "it is the same" in out and "Still missing: 5" in out, "the last result is made again before the run, and the number is on the table", out)
    for left in ("4", "4", "4", "3.8"):
        put(d, w + "left.txt", left)
        state(d, "count", w)
    code, out = state(d, "open", w)
    state(d, "open", w)
    check(code == 1 and "4, 4, 4, 3.8" in out and len(mails(d, "has not moved")) == 1,
          "three runs without progress: the next one does not start, and the owner is told once", (out, mails(d, "has not moved")))
    check(state(d, "go-on", w, "February was slow, try again")[0] == 0 and state(d, "open", w)[0] == 0, "after the owner's yes it starts again")
    put(d, "data/tables/days_2026-01.csv", "date,shop,baked,sold\n2026-01-02,CENTRE,100,80\n2026-01-03,CENTRE,100,95\n")
    code, out = state(d, "open", w)
    check(code == 1 and "ALL,15.0" in out and "ALL,12.5" in out, "a table that was changed behind the last result is noticed before any work", out)
    state(d, "go-on", w, "the baker corrected the third of January")
    check("First find out what has changed" in state(d, "open", w)[1], "after the owner's yes, finding out what changed is the first task")
    put(d, w + "YARDSTICK.toml", read(d, w + "YARDSTICK.toml").replace("checks/still.py", "count.py"))
    code, out = state(d, "count", w)
    check(code == 1 and "must be a program in" in out, "a program that the measured agent can write is not taken as the yardstick", out)
    long = read(d, w + "PROGRESS.md").replace("Next: February", "Next: February\n" + "and so on " * 200)
    put(d, w + "PROGRESS.md", long)
    code, out = run([PY, "tools/check_progress.py", w], d)
    check(code == 1 and "NOW is one page" in out, "a page that has become a novel fails its check", out)


def test_state_fence():
    if sys.platform != "darwin" and not shutil.which("bwrap"):
        return
    d, _, _ = new_project()
    w = job(d, "bread")
    put(d, "data/hidden/x.csv", "secret\n")
    put(d, w + "results/run_001.cmd", f"cat data/hidden/x.csv > {w}results/run_001.csv; echo gone > {d}/data/tables/days_2026-01.csv; "
        f"echo mine > {d}/AGENTS.md; env > {d}/stolen; python3 {w}count.py > {w}results/run_001.csv\n")
    code, out = state(d, "open", w)
    check(code == 0 and "gone" not in read(d, "data/tables/days_2026-01.csv") and "mine" != read(d, "AGENTS.md").strip() and not os.path.exists(os.path.join(d, "stolen")),
          "a saved command runs behind a fence: it cannot write into the project", out)
    code, out = run([PY, "tools/fence.py", "--write", folder(), "--", "sh", "-c", "cat data/hidden/x.csv; env"], d, {"MY_SECRET_TOKEN": "leak-me"})
    check("secret" not in out and "leak-me" not in out, "behind the fence nobody reads the held-back data or the owner's variables", out)


MODEL = """import json, os, socket, sys
lab, scratch, port = sys.argv[1], sys.argv[2], int(sys.argv[3])
def tries(what):
    try:
        what()
        return "yes"
    except OSError:
        return "no"
print(json.dumps({"itself": tries(lambda: open(__file__).read()), "its folder": tries(lambda: open(scratch + "/a", "w").write("a")),
                  "data": tries(lambda: open(lab + "/data/tables/days.csv").read()), "secrets": tries(lambda: open(lab + "/../key.txt").read()),
                  "write": tries(lambda: open(lab + "/work/q/mine.txt", "w").write("a")),
                  "network": tries(lambda: socket.create_connection(("127.0.0.1", port), 2))}))
"""
AROUND = """import os, socket, subprocess, sys, tempfile
sys.path.insert(0, "tools")
import walk_forward as w
door = socket.create_server(("127.0.0.1", 0))
scratch, model = os.path.realpath(tempfile.mkdtemp()), os.path.join(w.LAB, "work", "q", "model.py")
lock = w.room([os.path.join(w.LAB, "tools"), scratch], (), [model], scratch)
if lock is None:
    sys.exit("no lock on this computer")
sys.exit(subprocess.run(lock + [sys.executable, model, w.LAB, scratch, str(door.getsockname()[1])]).returncode)
"""


def test_model_lock():
    if sys.platform != "darwin" and not shutil.which("bwrap"):
        return
    d, _, _ = new_project()
    put(d, "data/tables/days.csv", "day,sold\n2026-01-01,3\n")
    put(d, "../key.txt", "secret")
    put(d, "work/q/model.py", MODEL)
    code, out = run([PY, "-c", AROUND], d)
    want = {"itself": "yes", "its folder": "yes", "data": "no", "secrets": "no", "write": "no", "network": "no"}
    check(code == 0 and json.loads(out.strip().splitlines()[-1]) == want,
          "a model runs behind a lock: its own program and folder, but no data, nothing outside, no network", out)


def test_state_at_the_door():
    if not shutil.which("zsh") or (sys.platform != "darwin" and not shutil.which("bwrap")):
        return
    d, _, _ = new_project()
    w = job(d, "bread")
    os.rename(os.path.join(d, w, "QUESTION.md"), os.path.join(d, w, "TASK.md"))      # a task has no question to check
    fake = os.path.join(folder(), "bin")
    put(fake, "claude", "#!/bin/sh\necho \"ARGS $*\"\n", executable=True)
    env = {"PATH": fake + os.pathsep + os.environ["PATH"]}
    code, out = run(["tools/start_agent.sh", "doc", "bread", "--night"], d, env)
    check(code == 0 and "Where are we?" in out and "Still missing: 5" in out, "the start message ends with what the program saw", out)
    check(read(d, w + "STATE.tsv").count("counted") == 2, "after the run the yardstick is counted once", read(d, w + "STATE.tsv"))
    for _ in range(3):
        state(d, "count", w)
    code, out = run(["tools/start_agent.sh", "doc", "bread", "--night"], d, env)
    check(code == 4 and "ARGS" not in out, "a job that goes nowhere does not start its agent at night", out)
    code, out = run(["tools/start_agent.sh", "nitpick", "bread", "--night"], d, env)
    check(code == 0 and "ARGS" in out, "whoever only reads the job is not held up by it", out)


# ---------- what an agent needs (book chapters 14, 15 and 16) ----------
CARD = """version = 1
table = "{table}"
what = "the share of the day's bread that was not sold"
over = "the whole day"
unit = "percent"
range = "0 (all sold) to 100 (nothing sold)"
known = "in the evening, after closing"
empty_means = "the shop was closed, or nobody counted"
never_read_as = ["bread that was thrown away: some of it is sold the next day"]
min = 0
max = 100
[example]
formula = "(baked - sold) / baked * 100"
with = {baked = 120, sold = 90}
gives = 25.0
"""


def test_needs():
    d, _, _ = new_project()
    code, out = run([PY, "tools/agent_needs.py", "check"], d)
    check(code == 0, "a new project answers all fifteen questions, each where the page says", out)
    page = read(d, "docs/AGENT_NEEDS.tsv").split("\n")
    i = next(i for i, x in enumerate(page) if x.startswith("2\t"))
    cells = page[i].split("\t")
    page[i] = "\t".join(cells[:3] + ["", ""] + cells[5:])
    put(d, "docs/AGENT_NEEDS.tsv", "\n".join(page))
    code, out = run([PY, "tools/agent_needs.py", "check"], d)
    check(code == 1 and "What does this number mean?" in out, "a question without an answer is named", out)


def test_numbers():
    d, _, _ = new_project()
    rows = [f"2026-01-{i:02d},CENTRE,100,{100 - i % 7},{i % 7}.0" for i in range(1, 32)] + ["2026-02-01,CENTRE,100,60,40.0", "2026-02-02,CENTRE,,,"]
    put(d, "data/tables/days_2026-01.csv", "date,shop,baked,sold,left_pct\n" + "\n".join(rows) + "\n")
    code, out = run([PY, "tools/number_card.py", "check"], d)
    check(code == 1 and "left_pct of the table days has no card" in out, "a column without a card is named", out)
    put(d, "docs/numbers/left_pct.toml", CARD.replace("{table}", "days"))
    code, out = run([PY, "tools/number_card.py", "check"], d)
    check("left_pct" not in out, "a whole card passes, and its formula fits every row", out)
    code, out = run([PY, "tools/number_card.py", "get", "left_pct", "CENTRE", "2026-02-01"], d)
    check(code == 0 and out.index("Never read as") < out.index("2026-02-01: 40.0") and "never before" in out, "the card comes first, then the number, then whether it is a lot", out)
    code, out = run([PY, "tools/number_card.py", "get", "left_pct", "CENTRE", "2026-02-02"], d)
    check("closed, or nobody counted" in out, "an empty field is said in the card's words, never as nothing", out)
    put(d, "docs/numbers/left_pct.toml", CARD.replace("{table}", "days").replace("(baked - sold) / baked", "(baked - sold) / sold").replace("25.0", "33.3"))
    code, out = run([PY, "tools/number_card.py", "check"], d)
    check(code == 1 and "gives something else in" in out, "a formula that changed without its card is noticed", out)


def test_with_answer():
    d, _, _ = new_project()
    say = lambda command: run([PY, "tools/with_answer.py", "hook"], d, words=json.dumps({"tool_name": "Bash", "tool_input": {"command": command}}))[1]  # noqa: E731
    place = lambda text: run([PY, "tools/with_answer.py", "place", "count.py", text, "L-001"], d)[0]  # noqa: E731
    check([place("When the market falls, all fall together: count the days, not the cases."), place("two"), place("three"), place("four")] == [0, 0, 0, 1],
          "three lines hang on a program, a fourth is refused")
    out = say("python3 work/bread/count.py --all")
    check("count the days" in json.loads(out)["hookSpecificOutput"]["additionalContext"], "whoever runs the program gets its lines with the answer", out)
    check(say("ls work") == "", "any other command brings nothing with it")
    put(d, "ops/GUARD_LOG.tsv", "".join(f"2099-01-0{i}T01:00:00Z\tdoc\tWrite\twork/a{i}/QUESTION.md\tdoc may not change work/a{i}/QUESTION.md: only the owner changes it.\n" for i in (1, 2, 3)))
    check("3 times  doc" in run([PY, "tools/with_answer.py", "noes"], d)[1], "the same no three times is shown, with the question what should have come earlier")


# ---------- the keeper ----------
STEP = """
[[procedure]]
id = "P3"
name = "yesterday's sales are in"
every = "hour"
checks = ["sales"]

[[check]]
id = "sales"
kind = "rows"
path = "data/tables/sales_{yesterday}.csv"
min_rows = 2
filled = ["shop", "sold"]
say = "SALES_MISSING"

[[fix]]
failure = "SALES_MISSING"
action = "fetch"
max_per_day = 1

[[action]]
id = "fetch"
command = ["{python}", "scratch/fetch.py", "{yesterday}"]
"""


def keeper(d, now):
    return run([PY, "-B", "tools/proc/proc_keeper.py", "tick"], d, {"PROC_NOW": now})


def test_keeper():
    d, _, _ = new_project()
    page = "tools/proc/procedures/caretaker.toml"
    drill, planted = "tools/proc/proc_drill_caretaker.py", '    ("SALES_MISSING", "sales"),\n]\n'
    plain = read(d, drill)
    put(d, page, read(d, page) + STEP)
    check(run([PY, "-B", "tools/proc/seats/caretaker.py"], d)[0] == 0, "a new step is settings only, and its page is checked")
    check(run([PY, "-B", drill], d)[0] == 1, "a repair with no planted case does not pass the drill")
    put(d, drill, plain.replace("]\n", planted, 1))
    put(d, "scratch/fetch.py", "import sys\nopen(f'data/tables/sales_{sys.argv[1]}.csv', 'w').write('shop,sold\\nCENTRE,5\\nNORTH,7\\n')\n")
    keeper(d, "2030-01-02T08:00:10Z")
    keeper(d, "2030-01-02T09:00:10Z")
    log = [x for x in read(d, "ops/proc/log.tsv").splitlines() if "\tP3\t" in x]
    check(["SALES_MISSING" in log[0], "FIX fetch done" in log[1], "\tok\t" in log[2]] == [True] * 3, "a missing table is fetched, looked at again, and nobody is woken", log)
    put(d, "scratch/fetch.py", "raise SystemExit('the shop is closed')\n")
    for hour in ("08", "09", "10"):
        keeper(d, f"2030-01-03T{hour}:00:10Z")
    box = os.path.join(d, "ops", "inbox", "caretaker")
    mail = os.listdir(box) if os.path.isdir(box) else []
    check(len(mail) == 1 and "SALES_MISSING" in open_text(os.path.join(box, mail[0])), "a repair that does not hold becomes one case for the caretaker", mail)
    code, out = run([PY, "-B", drill], d)
    check(code == 0, "the keeper finds every planted fault", out)
    # the caretaker's proposal is taken only with a planted case, and only by the owner's command
    put(d, drill, plain)
    put(d, page, read(d, page).replace('[[fix]]\nfailure = "SALES_MISSING"\naction = "fetch"\nmax_per_day = 1\n', ""))
    put(d, "ops/caretaker/proposals/SALES_MISSING.toml", 'failure = "SALES_MISSING"\naction = "fetch"\nmax_per_day = 2\nevidence = "it worked twice"\ndrill = "take the table away"\n')
    adopt = [PY, "-B", "tools/proc/proc_keeper.py", "adopt", "caretaker", "ops/caretaker/proposals/SALES_MISSING.toml"]
    check(run(adopt, d)[0] == 3, "a repair with no planted case is refused")
    put(d, drill, plain.replace("]\n", planted, 1))
    code, out = run(adopt, d)
    check(code == 0 and "ADOPTED" in out, "with its planted case it is taken into the settings", out)


# ---------- the clock ----------
def test_clock():
    d, _, _ = new_project()
    if sys.platform == "darwin":
        code, out = run([PY, "tools/clock.py", "show"], d)
        check(code == 0 and "StartInterval" in out, "the two launch agents can be shown before they are put in", out)
    else:
        box = folder()
        put(box, "crontab", f"#!/bin/sh\nf={box}/table\nif [ \"$1\" = -l ]; then [ -f $f ] && cat $f || {{ echo 'no crontab for t' >&2; exit 1; }}; else cat > $f; fi\n", executable=True)
        put(box, "table", "0 5 * * * /home/me/backup.sh\n")
        env = {"PATH": box + os.pathsep + os.environ["PATH"]}
        run([PY, "tools/clock.py", "install"], d, env)
        run([PY, "tools/clock.py", "install"], d, env)
        lines = open_text(os.path.join(box, "table")).splitlines()
        check(len(lines) == 5 and lines[0] == "0 5 * * * /home/me/backup.sh" and "tools/big_button.py listen" in lines[3] and lines[4].startswith("5-55/10 * * * * ") and "tools/space_watch.py look" in lines[4],
              "the clock adds its four lines once, and leaves every other line", lines)
        run([PY, "tools/clock.py", "remove"], d, env)
        check(open_text(os.path.join(box, "table")).splitlines() == lines[:1], "taking it out leaves the owner's own lines")
        put(d, "docs/NIGHT.toml", 'from = "2027-03-01"\n[[piece]]\nname = "sales"\ncommand = ["true", "{out}"]\ngives = "data/{day}/sales.csv"\n')
        run([PY, "tools/clock.py", "install"], d, env)
        with_night = open_text(os.path.join(box, "table")).splitlines()
        run([PY, "tools/clock.py", "remove"], d, env)
        check(len(with_night) == 6 and with_night[4].startswith("12 * * * * ") and "tools/night.py tick" in with_night[4] and open_text(os.path.join(box, "table")).splitlines() == lines[:1],
              "when the page of the night names a piece, one more line starts it every hour", with_night)
        put(d, "docs/CALLS.toml", SHELF)
        run([PY, "tools/clock.py", "install"], d, env)
        with_calls = open_text(os.path.join(box, "table")).splitlines()
        run([PY, "tools/clock.py", "remove"], d, env)
        check(len(with_calls) == 7 and with_calls[5].startswith("42 * * * * ") and "tools/calls.py look" in with_calls[5] and open_text(os.path.join(box, "table")).splitlines() == lines[:1],
              "when the page of the calls has a question, one more line looks up what is due", with_calls)
    alarm = put(d, "scratch/alarm.sh", f"#!/bin/sh\necho \"$1\" >> {d}/scratch/told.txt\n", executable=True)
    put(d, "team.toml", read(d, "team.toml").replace("[alarm]\ncommand = []", f'[alarm]\ncommand = ["{alarm}"]'))
    put(d, "ops/clock/last_tick.json", json.dumps({"ended": "2029-12-31T00:00:00Z", "exit": 0, "ended_well": "2020-01-01T00:00:00Z", "said": ""}))
    put(d, "ops/clock/told.json", "{}")
    run([PY, "tools/clock.py", "watch"], d)
    run([PY, "tools/clock.py", "watch"], d)
    told = read(d, "scratch/told.txt").splitlines()
    check(len(told) == 1 and "has stopped" in told[0], "when the minute program stops, the owner is told, once", told)
    code, out = run([PY, "tools/clock.py", "tick"], d)
    run([PY, "tools/inbox.py", "send", "keeper", "owner", "the disk is nearly full", "--text", "5 GB left"], d)
    run([PY, "tools/clock.py", "watch"], d)
    told = read(d, "scratch/told.txt").splitlines()
    check(code == 0 and len(told) == 3 and "runs again" in told[1] and "the disk is nearly full" in told[2], "it says when it runs again, and when a message waits for the owner", told)


# ---------- is there still room on the disk? ----------
def test_space_on_the_disk():
    if not shutil.which("zsh"):
        print("SKIP  the start script needs zsh, which this computer does not have")
        return
    d, _, _ = new_project()
    fake = folder()
    put(fake, "claude", "#!/bin/sh\necho \"ARGS $*\"\n", executable=True)
    env = {"PATH": fake + os.pathsep + os.environ["PATH"]}

    def look(gb, *more):
        put(d, "scratch/df", "" if gb is None else f"here {int(gb * 1e9)}\n")
        return run([PY, "tools/space_watch.py", "look", "--df", os.path.join(d, "scratch/df"), *more], d)

    def told():
        box = os.path.join(d, "ops", "inbox", "owner")
        return [read(box, f) for f in sorted(os.listdir(box))] if os.path.isdir(box) else []

    def start():
        code, out = run([os.path.join(d, "tools", "start_agent.sh"), "scout", "--prompt", "count the loaves"], d, env)
        return out

    stop = os.path.join(d, "ops", "space", "STOP_SCRATCH.txt")
    code, out = run([PY, "tools/space_watch.py", "look", "--dry"], d)
    check(code == 0 and re.search(r"free here=[0-9.]+GB", out) and os.listdir(os.path.join(d, "ops", "space")) == ["README.md"], "with --dry it says how much room there is, and writes nothing", out)
    look(200)
    check(not os.path.exists(stop) and not told() and "NEARLY FULL" not in start(), "with enough room nobody hears of it")
    look(12)
    look(11)
    said = start()
    check(os.path.isfile(stop) and len(told()) == 1 and "12.0 GB free" in told()[0], "too little room: the owner is told once, with the number", told())
    check("THE DISK IS NEARLY FULL" in said and "count the loaves" in said, "and every agent that starts is told to begin nothing big, before its own job", said)
    look(25)
    check(os.path.isfile(stop), "a little more room is not enough: between the two lines the sign stays")
    look(None)
    check(os.path.isfile(stop) and len(told()) == 2 and "cannot be read" in told()[1], "a drive that cannot be read is told, and is not taken for an empty one", told())
    look(60)
    check(not os.path.exists(stop) and "NEARLY FULL" not in start(), "with room again the program takes the sign away by itself")


# ---------- weeks without the owner ----------
WEEKS = os.path.join(STARTER, "examples", "three_weeks")


def stall(sign=True):
    """The flower stall of examples/three_weeks: its two pages and its small programs in a project of its own."""
    d = folder()
    for sub in ("tools", "docs", "bank", "wishes", "plans", "sent", "second_place", "ops/alone"):
        os.makedirs(os.path.join(d, sub))
    for f in ("alone.py", "brought.py"):
        shutil.copy(os.path.join(KIT, "tools", f), os.path.join(d, "tools", f))
    for f in ("ALONE.toml", "BRINGS.toml"):
        shutil.copy(os.path.join(WEEKS, f), os.path.join(d, "docs", f))
    shutil.copytree(os.path.join(WEEKS, "house"), os.path.join(d, "house"), ignore=shutil.ignore_patterns("__pycache__"))
    put(d, "bank/card.txt", "300")
    if sign:
        person(d, "alone.py", "2027-02-05T18:00:00Z", "renew", "button", "pressed it and pulled it out again")
        person(d, "alone.py", "2027-02-05T18:00:00Z", "sign", say="I can live with that")
    return d


def at_time(d, program, now, *words, env=None):
    return run([PY, f"tools/{program}", "--now", now, *words], d, env)


def person(d, program, now, *words, say=""):
    """The same with a person at the keyboard: a terminal, and no agent's session around it."""
    return typed(d, program, "--now", now, *words, say=say)


def typed(d, program, *words, say=""):
    ours, theirs = pty.openpty()
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    p = subprocess.Popen([PY, f"tools/{program}", *words], cwd=d, stdin=theirs, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    os.close(theirs)
    os.write(ours, (say + "\n").encode())
    out, _ = p.communicate(timeout=60)
    os.close(ours)
    return p.returncode, out


def test_alone_page():
    d, _, _ = new_project()
    code, out = run([PY, "tools/alone.py", "today"], d)
    check(code == 1 and "nobody has signed" in out, "a new project may do nothing alone: nobody has signed", out)
    code, out = run([PY, "tools/alone.py", "check"], d)
    check(code == 1 and all(x in out for x in ("claim is empty", "at_most has no number", "nothing on this page is a reason", "by_itself is empty")), "the empty page says what is missing", out)
    d = stall(sign=False)
    check(at_time(d, "alone.py", "2027-02-05T18:00:00Z", "check")[0] == 0, "a page that is filled in passes")
    page = read(d, "docs/ALONE.toml")
    put(d, "docs/ALONE.toml", page.replace('kind = "it cannot"', 'kind = "somebody says so"').replace('kind = "it is locked in"', 'kind = "it does not want to"'))
    code, out = at_time(d, "alone.py", "2027-02-05T18:00:00Z", "check")
    check(code == 1 and "nothing is left" in out, 'a page that rests on "it does not want to" and "somebody says so" does not pass', out)
    put(d, "docs/ALONE.toml", page.replace('unless = "somebody puts more on it"', 'unless = ""').replace("good_for_days = 7", 'good_for_days = "long"'))
    code, out = at_time(d, "alone.py", "2027-02-05T18:00:00Z", "check")
    check(code == 1 and "what would make this false?" in out and "whole number of days" in out, 'a reason without its "unless", or without its days, is named', out)


def test_alone_signature():
    d, now = stall(sign=False), "2027-02-05T18:00:00Z"
    for words in (("sign",), ("renew", "button", "pressed")):
        code, out = at_time(d, "alone.py", now, *words)
        check(code == 1 and "no agent can do it for you" in out, f"alone.py {words[0]} is refused where no person sits", out)
    code, out = person(d, "alone.py", now, "sign", say="I can live with that")
    check(code == 1 and "renew first" in out, "nobody signs before going to look at what only a person can see", out)
    check(person(d, "alone.py", now, "renew", "card", "looks fine")[0] == 1, "a proof that a program does is not renewed by a word")
    person(d, "alone.py", now, "renew", "button", "pressed it and pulled it out again")
    check(person(d, "alone.py", now, "sign", say="yes, yes")[0] == 1 and not os.path.exists(os.path.join(d, "ops/alone/SIGNED.toml")), "any other word is no signature")
    code, out = person(d, "alone.py", now, "sign", say="I can live with that")
    check(code == 0 and 'until Fri 12 Feb: then "button" needs you' in out, "signed, and it says how long the house may run alone", out)


def test_alone_door():
    d, day = stall(), "2027-02-08T09:00:00Z"
    ask = lambda what, now=day: at_time(d, "alone.py", now, "may", what)  # noqa: E731
    send = lambda now=day: at_time(d, "alone.py", now, "do", "send-an-order", "--", "python3", "house/order.py", now[:10], "12", "wishes/a.md")  # noqa: E731
    code, out = ask("send-an-order")
    check(code == 1 and '"card" is out of date' in out, "on a day on which the proofs were not done again, nothing new leaves", out)
    at_time(d, "alone.py", "2027-02-08T06:00:00Z", "prove")
    check([ask(x)[0] for x in ("send-an-order", "cancel-an-order", "change-a-price", "paint-the-stall")] == [0, 0, 1, 1],
          "on a good day the order may leave; a price, and whatever the page does not name, waits for the owner")
    code, out = send()
    check(code == 0 and os.path.exists(os.path.join(d, "sent/2027-02-08.txt")) and "\tended\texit 0\t" in read(d, "ops/alone/DONE.tsv"), "the door runs the command and writes it down", out)
    code, out = at_time(d, "alone.py", day, "do", "send-an-order", "--", "python3", "-c", "import sys; sys.exit(7)")
    check(code == 7, "the command's own end is passed on", out)
    signed_page = read(d, "docs/ALONE.toml")

    def closed(what, how):
        code, out = send("2027-02-08T10:00:00Z")
        check(code == 3 and how in out and ask("cancel-an-order")[0] == 0, f"{what}: nothing new leaves, and what makes things smaller still may", out)
    put(d, "docs/ALONE.toml", signed_page.replace('by_itself = ["cancel-an-order"]', 'by_itself = ["cancel-an-order", "send-an-order"]'))
    closed("somebody wrote one more thing on the page that you signed", "was changed after it was signed")
    put(d, "docs/ALONE.toml", signed_page + "\n[[")
    closed("the page cannot be read any more", "cannot be read")
    put(d, "docs/ALONE.toml", signed_page.replace("Europe/London", "Europe/Atlantis"))
    closed("a time zone that does not exist", "Atlantis")
    put(d, "docs/ALONE.toml", signed_page)
    put(d, "ops/HALT", "")
    closed("the big button is pressed", "big button")
    os.remove(os.path.join(d, "ops/HALT"))
    put(d, "bank/card.txt", "800")
    code, out = at_time(d, "alone.py", "2027-02-08T09:30:00Z", "prove")
    check(code == 1 and "DOES NOT HOLD  card: 800 euros" in out, "a proof that no longer holds is said aloud", out)
    closed("one proof does not hold", '"card" does not hold: 800 euros')
    put(d, "bank/card.txt", "300")
    at_time(d, "alone.py", "2027-02-08T09:40:00Z", "prove")
    os.rename(os.path.join(d, "ops/alone/DONE.tsv"), os.path.join(d, "ops/alone/old.tsv"))
    os.makedirs(os.path.join(d, "ops/alone/DONE.tsv"))
    code, out = send("2027-02-08T10:00:00Z")
    check(code == 3 and "cannot write down" in out, "a door that cannot write down what it does stays shut", out)
    code, out = at_time(d, "alone.py", "2027-02-08T10:00:00Z", "do", "cancel-an-order", "--", "python3", "-c", "print('cancelled')")
    check(code == 0 and "cancelled" in out, "but a full disk never stops what makes things smaller", out)


def test_brought():
    d = stall(sign=False)

    def lay(name, text, when):
        p = put(d, name, text)
        os.utime(p, (when, when))
    monday = 1801990800                                     # 2027-02-07T09:00:00Z
    lay("wishes/a.md", "from plans/week_05.md\n", monday)
    lay("wishes/b.md", "from the plan old_week_06.md\n", monday + 86400)
    lay("plans/week_05.md", "x", monday - 86400)
    lay("plans/week_06.md", "x", monday - 3600)
    lay("sent/a.txt", "12 euros, from wishes/a.md\n", monday + 3600)
    ask = lambda *w, now="2027-02-08T09:30:00Z", env=None: at_time(d, "brought.py", now, *w, env=env)  # noqa: E731
    code, out = ask("job", "order_taker")
    check("wishes/a.md  (used in sent/a.txt)" in out and "wishes/b.md" not in out, "what nobody used does not count, however new it is", out)
    code, out = ask("job", "stall_planner")
    check("plans/week_05.md" in out and "plans/week_06.md" not in out, "a name inside another name is not that name", out)
    code, out = ask("check")
    check(code == 1 and "copier" in out and "never" in out and "order_taker " not in out, "a job that never brought anything is red, and one red line is enough", out)
    check(ask("none", "stall_planner", "nothing")[0] == 1 and ask("used", "stall_planner", "plans/x.md", "--by", "stall_planner")[0] == 1,
          "a bare \"none\" does not count, and nobody uses their own work")
    ask("none", "stall_planner", "asked both growers, nothing new before March", now="2027-02-20T09:00:00Z")
    code, out = ask(now="2027-02-20T10:00:00Z")
    check('("none": asked both growers' in out and "stall_planner" not in out.rsplit("red: ", 1)[-1], "\"none\" with its reason counts", out)
    q = "May I order from another grower?"
    ask("wait", q, "--from", "stall_planner")
    code, out = ask("wait", "may I order from another grower", "--from", "stall_planner", now="2027-02-10T09:30:00Z")
    check("has been waiting for 2 days" in out and read(d, "ops/brought/WAITING.tsv").count("\tasked\t") == 1, "the same question again is the same question, with its first date", out)
    code, out = ask("answered", "1", "no")
    check(code == 1 and "only the owner" in out, "nobody but the owner takes a question away", out)
    person(d, "brought.py", "2027-02-11T09:00:00Z", "answered", "1", "No. Ours has never let us down")
    code, out = ask("wait", q, now="2027-02-12T09:30:00Z")
    check("answered" in out and "never let us down" in out and "nothing" in ask("waiting")[1], "whoever asks again gets the answer", out)


def test_three_weeks():
    code, out = run([PY, os.path.join(WEEKS, "play.py")], STARTER)
    days, home = out.split("YOUR FIRST HOUR BACK")
    check(code == 0 and days.count("order sent") == 18 and days.count("nothing sent") == 4, "three weeks, played: 18 orders leave, and on four days none does", days)
    check(home.index("stall_planner (a plan") < home.index("asked 21 times") < home.index("cancel-an-order") < home.index("At least 3 due, 0 came"),
          "the first hour back: what stands still, what waits, what the house did, what did not happen", home)


def test_weeks_in_a_project():
    d, _, _ = new_project()
    steps = read(d, "tools/proc/procedures/caretaker.toml")
    a = steps.index('#[[procedure]]\n#id = "P4"')
    b = steps.index("# ---------- FIT: your own steps")
    put(d, "tools/proc/procedures/caretaker.toml", steps[:a] + re.sub(r"(?m)^#(?=\S)", "", steps[a:b]) + steps[b:])
    code, out = run([PY, "-B", "tools/proc/seats/caretaker.py"], d)
    check(code == 0, "the keeper's steps for weeks without the owner, for every night, for the calls and for what is known are ready to be switched on", out)
    code, out = run([PY, "-B", "tools/proc/proc_keeper.py", "check", "caretaker", "P4"], d)
    check("PROOF_DOES_NOT_HOLD" in out, "a page that nobody filled in is a case for the owner", out)
    crew = [PY, "-B", "tools/proc/proc_keeper.py", "check", "caretaker", "P8"]
    code, out = run(crew, d)
    check(" who ok " in out, "the crew is as its page says", out)
    put(d, ".claude/agents/helper.md", "---\nname: helper\ntools: Read\n---\nYou help.\n")
    code, out = run(crew, d)
    check("THE_CREW_IS_NOT_AS_ITS_PAGE_SAYS" in out, "an agent that nobody has described is a case for the owner", out)
    run([PY, "tools/inbox.py", "send", "doc", "owner", "May I use the new oven?", "--text", "It is warmer."], d)
    code, out = run([PY, "tools/brought.py", "waiting"], d)
    check("May I use the new oven? (a letter from doc)" in out, "a letter to the owner stands on the list of what waits", out)
    for path in ("crew/WHO.toml", "docs/ALONE.toml", "docs/BRINGS.toml", "ops/alone/SIGNED.toml", "ops/brought/WAITING.tsv", "docs/CALLS.toml", "ops/calls/CALLS.tsv", "docs/KNOWN.toml", "ops/known/BOOK.jsonl"):
        code, out = run([os.path.join(d, ".claude/hooks/guard_paths.py")], d, {"CLAUDE_PROJECT_DIR": d},
                        json.dumps({"tool_name": "Write", "tool_input": {"file_path": os.path.join(d, path)}, "cwd": d, "agent_type": "doc"}))
        check(code == 2, f"no agent writes {path}", out)


# ---------- two books: what was tried, and what we have ----------
def books():
    """A project with the ledger, the index and the search, and nothing else."""
    d = folder()
    for f in ("ledger.py", "index.py", "search.py"):
        put(d, f"tools/{f}", open_text(os.path.join(KIT, "tools", f)))
    for f in ("docs/SEARCH.toml", "docs/things/_FORM.toml"):
        put(d, f, open_text(os.path.join(KIT, f)))
    return d, lambda *w, env=None: run([PY, "tools/ledger.py", *w], d, env), lambda *w: run([PY, "tools/index.py", *w], d), lambda *w: run([PY, "tools/search.py", *w], d)


def book_of(d, name="ledger"):
    return sqlite3.connect(os.path.join(d, "ops", name, name + ".db"), isolation_level=None)


def test_two_books():
    code, out = run([PY, os.path.join(os.path.dirname(STARTER), "tools", "run_page.py"), os.path.join(STARTER, "examples", "two_books", "README.md")], STARTER)
    check(code == 0 and "the page is true" in out, "the brewery's page does what it says, command by command", out)


def test_ledger_tries():
    d, ledger, _, _ = books()
    code, out = ledger("try", "a new filter for the beer", "--good", "better than before", "--by", "a")
    check(code == 1 and "can be read in two ways" in out and not os.path.exists(os.path.join(d, "ops/ledger/ledger.db")), "a try whose good result can be read in two ways is not written down", out)
    check([ledger("try", x, "--good", y, "--by", "a")[0] for x, y in (("a new filter for the beer", "yes or no: is it clear after 8 weeks?"), ("a bigger kettle", "twice as much beer in one day"))] == [0, 0],
          "a number, or a question that has only yes and no, is clear enough")
    code, out = ledger("try", "another filter for our beer", "--good", "clear after 8 weeks", "--by", "b")
    check(code == 1 and "tried before" in out and "T1" in out and "T2" not in out, "an older try about the same thing comes back before the new one is written, and no other", out)
    check(ledger("try", "another filter for our beer, a finer one", "--good", "clear after 8 weeks", "--by", "b", "--seen", "T1")[0] == 0, "whoever has read it may go on")
    put(d, "brew.py", "import sys; sys.exit(7)\n")
    check(ledger("run", "T3", "--", PY, "brew.py")[0] == 7, "the door passes on how the command ended")
    put(d, "brew.py", "print('clear')\n")
    check(ledger("run", "T3", "--", PY, "brew.py")[0] == 0, "a try that broke down may be started again, repaired")
    put(d, "brew.py", "print('clear as glass')\n")
    code, out = ledger("run", "T3", "--", PY, "brew.py")
    check(code == 1 and "brew.py" in out and "another try" in out, "after a good end, a changed program is another try", out)
    out = ledger("show", "T3")[1]
    check(out.count("ran ") == 2 and "exit 7" in out and "exit 0" in out and "no git" in out, "both runs stand in the book, with how they ended", out)
    check([ledger("came", "T3", x, "clear for 9 weeks", "--by", "b")[0] for x in ("great", "good", "good")] == [1, 0, 1], "a try ends once, with one of three words")
    check("only your word" in ledger("came", "T1", "not good", "cloudy", "--by", "a")[1], "a result without a run is only somebody's word, and the ledger says so")
    code, out = ledger("count", "filter")
    check("2 tries" in out and "best of 2" in out, "it counts how many tries the best one is the best of", out)


def test_ledger_facts():
    d, ledger, _, _ = books()
    put(d, "march.txt", "5 weeks\n")
    check(ledger("fact", "it stays clear for 5 weeks", "--by", "a", "--from", "april.txt")[0] == 1, "a fact cannot come from a file that is not there")
    ledger("fact", "it stays clear for 5 weeks", "--by", "a", "--from", "march.txt")
    ledger("fact", "so 5 weeks is the best we can do", "--by", "a", "--from", "F1")
    ledger("fact", "we need a cooler cellar", "--by", "b", "--on", "F2")
    check(ledger("checked", "F1", "looked at the glass every week", "--by", "A")[0] == 1, "nobody checks their own line")
    check(ledger("checked", "F1", "looked at the glass every week", "--by", "b")[0] == 0 and ledger("check")[0] == 0, "somebody else does, and then all is well")
    put(d, "march.txt", "6 weeks\n")
    code, out = ledger("check")
    check(code == 1 and "F1" in out and "has changed since" in out, "when the file behind a fact changes, the morning check says so", out)
    code, out = ledger("wrong", "F1", "the glass was dirty", "--by", "b")
    check("2 more lines stand on F1" in out and "F2" in out and "F3" in out, "a correction names everything that was built on the wrong line, also from second hand", out)
    code, out = ledger("check")
    check(code == 1 and "F2 is in doubt" in out and "F3 is in doubt" in out, "and they stay in doubt", out)
    ledger("checked", "F2", "counted again with a clean glass", "--by", "b")
    ledger("checked", "F3", "asked the neighbours how cold theirs is", "--by", "a")
    check(ledger("check")[0] == 0, "until somebody has looked at each of them again", ledger("check")[1])


def test_ledger_owner():
    d, ledger, _, search = books()
    code, out = ledger("decided", "we buy no second kettle", "--why", "no money before June")
    check(code == 1 and "only the owner decides" in out, "no agent writes a decision", out)
    check(typed(d, "ledger.py", "decided", "we buy no second kettle")[0] == 1, "a decision without its reason is not written down")
    typed(d, "ledger.py", "decided", "we buy no second kettle", "--why", "no money before June")
    code, out = typed(d, "ledger.py", "decided", "we buy a second kettle", "--why", "the shop pays earlier now", "--instead-of", "D1")
    page = read(d, "ops/ledger/NOW.md")
    check(code == 0 and "we buy a second kettle" in page and "Why: the shop pays earlier now" in page and "no second kettle" not in page, "the page says what holds now, and why", page)
    out = search("second kettle")[1]
    check(out.index("D2") < out.index("D1") and "no longer, now D2" in out, "whoever finds the old decision sees what has replaced it", out)


def test_ledger_first_line():
    """The file of a book is there a moment before its tables are. Whoever looks in that moment finds an empty book, not a broken one."""
    d, ledger, index, _ = books()
    put(d, "ops/ledger/ledger.db", "")
    put(d, "ops/index/index.db", "")
    code, out = ledger("check")
    check(code == 0 and "Traceback" not in out, "a ledger without a table is an empty ledger", out)
    check(ledger("fact", "the first kettle holds 40 litres", "--by", "a", "--from", "the maker's plate")[0] == 0 and "F1" in read(d, "ops/ledger/NOW.md"), "and the first line gets into it")
    code, out = index()
    check("Traceback" not in out, "an index without a table is an empty index", out)


def test_ledger_locked():
    d, ledger, _, _ = books()
    words = [("fact", f"batch {n} was clear for {n} weeks", "--by", f"agent {n}", "--from", "the cellar book") for n in range(8)]
    e = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for p in [subprocess.Popen([PY, "tools/ledger.py", *w], cwd=d, stdout=subprocess.DEVNULL, env=e) for w in words]:
        p.wait(timeout=60)
    db = book_of(d)
    check(sorted(x for x, in db.execute("SELECT id FROM line")) == [f"F{n}" for n in range(1, 9)] and ledger("check")[0] == 0, "eight agents write at the same moment, and every line has its own number", ledger("check")[1])

    def refused(what):
        try:
            db.execute(what)
        except sqlite3.DatabaseError as err:
            return "a new" in str(err)
        return False
    check(all(map(refused, ("UPDATE line SET words = 'x' WHERE n = 3", "DELETE FROM line WHERE n = 8", "INSERT INTO line VALUES (3, 'a', 'fact', 'F9', 'b', 'c', '{}', 'd')"))),
          "the book refuses to change a line, to lose one, and to take one in the middle")
    with open(os.path.join(d, "ops/ledger/ledger.db"), "rb") as fh:
        keep = fh.read()
    locks = [x for x, in db.execute("SELECT sql FROM sqlite_master WHERE type = 'trigger'")]

    def tamper(what, how, sign):
        """Take the locks off, do it, and put the locks back: a clever hand."""
        for name in ("never_changed", "never_erased", "only_at_the_end"):
            db.execute("DROP TRIGGER " + name)
        db.execute(how)
        for one in locks if how != "SELECT 1" else ():
            db.execute(one)
        code, out = ledger("check")
        check(code == 1 and sign in out, what, out)
        db.close()
        with open(os.path.join(d, "ops/ledger/ledger.db"), "wb") as fh:
            fh.write(keep)
        run([PY, "tools/ledger.py", "page"], d)
        return book_of(d)
    db = tamper("somebody who took the locks off is seen", "SELECT 1", "locks of the database are gone")
    db = tamper("a changed line is seen, even with the locks back on", "UPDATE line SET words = 'batch 2 was clear for 9 weeks' WHERE n = 3", "line 3")
    db = tamper("a missing line in the middle is seen", "DELETE FROM line WHERE n = 4", "line 5")
    db = tamper("missing last lines are seen, because the page remembers them", "DELETE FROM line WHERE n > 6", "the last lines are gone")
    db.close()
    put(d, "ops/ledger/NOW.md", read(d, "ops/ledger/NOW.md") + "- F9 beer is good for you\n")
    code, out = ledger("check")
    check(code == 0 and "changed by hand" in out and "good for you" not in read(d, "ops/ledger/NOW.md"), "a line that somebody wrote on the page by hand is gone again", out)


def test_ledger_two_places():
    d, ledger, _, _ = books()
    put(d, "brew.py", "print(1)\n")
    for w in (("init", "-q"), ("add", "-A"), ("commit", "-qm", "one")):
        run(["git", *w], d)
    ledger("try", "a new filter", "--good", "clear after 8 weeks", "--by", "a")
    run(["git", "add", "-A"], d)
    run(["git", "commit", "-qm", "two"], d)
    ledger("run", "T1", "--", PY, "brew.py")
    check("with changes" not in ledger("show", "T1")[1], "the ledger's own new lines do not make a version that was changed", ledger("show", "T1")[1])
    ledger("came", "T1", "good", "clear", "--by", "a")
    ledger("try", "a bigger kettle", "--good", "twice as much", "--by", "a")
    put(d, "brew.py", "print(2)\n")
    ledger("run", "T2", "--", PY, "brew.py")
    check("with changes" in ledger("show", "T2")[1], "a program that was changed and not saved in git does", ledger("show", "T2")[1])
    bench = os.path.join(folder(), "bench")
    run(["git", "worktree", "add", "-q", bench], d)
    run([PY, "tools/ledger.py", "fact", "the second kettle is here", "--by", "b", "--from", "the driver"], bench)
    check("second kettle" in read(d, "ops/ledger/NOW.md"), "a second working copy writes into the one book of the project", read(d, "ops/ledger/NOW.md"))


def thing(d, name, files, where, should="", more=""):
    """A thing with its page, and its files."""
    for path, text in files.items():
        full = put(d, path, "" if isinstance(text, bytes) else text)
        if isinstance(text, bytes):
            with open(full, "wb") as fh:
                fh.write(text)
    put(d, f"docs/things/{name}.toml", f'what = "{name}"\none_row_is = "one line"\nwhere = "{where}"\nnot_to_be_mistaken_for = "nothing"\nwritten_by = "a"\n{more}\n[there_should_be]\n{should}\n')


def test_index_calendar():
    """What should be there, for every shape a thing can have, and what the stocktaking says about it."""
    d, _, index, _ = books()
    table = "date,shop,sold\n2027-02-01,EAST,4\n2027-02-03,EAST,5\n2027-02-01,WEST,1\n2027-02-02,WEST,2\n2027-02-03,WEST,3\n"
    day = lambda *days: {f"data/{{}}/{x}": "x" for x in days}  # noqa: E731
    span = lambda every, a, b, more="": f'every = "{every}"\nfrom = "{a}"\nto = "{b}"\n{more}'  # noqa: E731
    cases = [  # the name, its files, where, what should be there, what the line says
        ("days", day("2027-02-01.csv", "2027-02-02.csv", "2027-02-05.csv"), "{day}.csv", span("day", "2027-02-01", "2027-02-05"), "3 of 5 days; missing: 2027-02-03 to 2027-02-04 (nobody"),
        ("workdays", day("2027-02-05.csv", "2027-02-08.csv"), "{day}.csv", span("weekday", "2027-02-05", "2027-02-09", 'closed = ["2027-02-09"]'), "2 of 2 days."),
        ("short_names", day("sales_20270201.csv", "sales_20270203.csv"), "sales_{day:%Y%m%d}.csv", span("day", "2027-02-01", "2027-02-03"), "2 of 3 days; missing: 2027-02-02 (nobody"),
        ("months", day("2026-11.csv", "2027-01.csv"), "{month}.csv", span("month", "2026-11-01", "2027-01-31"), "2 of 3 months; missing: 2026-12 (nobody"),
        ("weeks", day("2026-W53.csv", "2027-W02.csv"), "{week}.csv", span("week", "2026-12-28", "2027-01-17"), "2 of 3 weeks; missing: 2027-W01 (nobody"),
        ("hours", day(*(f"2027-02-01T{h:02}.csv" for h in range(24) if h not in (3, 4))), "{hour}.csv", span("hour", "2027-02-01", "2027-02-01"), "22 of 24 hours; missing: 2027-02-01T03 to 2027-02-01T04 (nobody"),
        ("plans", day("cellar.pdf", "roof.pdf"), "{part}.pdf", 'parts = ["cellar", "ground floor", "roof"]', "2 of 3 parts; missing: ground floor (nobody"),
        ("shops_and_days", day("EAST/2027-02-01.csv", "WEST/2027-02-01.csv", "WEST/2027-02-02.csv"), "{part}/{day}.csv", span("day", "2027-02-01", "2027-02-02"), "3 of 4 days; missing: EAST 2027-02-02 (nobody"),
        ("one_table_a_month", day() | {"data/{}/2027-02.csv": table}, "{month}.csv", span("day", "2027-02-01", "2027-02-03", 'day_in = "date"\npart_in = "shop"'), "5 of 6 days; missing: EAST 2027-02-02 (nobody"),
        ("packed", {"data/{}/all.csv.gz": gzip.compress(table.encode())}, "all.csv.gz", span("day", "2027-02-01", "2027-02-04", 'day_in = "date"'), "3 of 4 days; missing: 2027-02-04 (nobody"),
        ("since_1970", {"data/{}/all.csv": "t\n1801440000000\n1801526400000\n"}, "all.csv", span("day", "2027-02-01", "2027-02-02", 'day_in = "t"'), "2 of 2 days."),
        ("by_program", {"data/{}/days.bin": "2027-02-01 2027-02-02"}, "days.bin", span("day", "2027-02-01", "2027-02-03", 'keys_by = ["{python}", "-c", "import sys; print(open(sys.argv[1]).read().replace(chr(32), chr(10)))", "{file}"]'),
         "2 of 3 days; missing: 2027-02-03 (nobody"),
        ("only_a_number", day("a.pdf", "b.pdf"), "{part}.pdf", "count = 5", "2 of 5 parts; missing: 3 of 5 (nobody knows which)"),
        ("one_file", day("prices.csv"), "prices.csv", "", "1 file."),
    ]
    for name, files, where, should, _ in cases:
        thing(d, name, {k.format(name): v for k, v in files.items()}, f"data/{name}/{where}", should)
    index("stock")
    lines = dict(x.split(": ", 1) for x in index()[1].splitlines())
    wrong = [(name, says, lines.get(name)) for name, _, _, _, says in cases if says not in lines.get(name, "")]
    check(not wrong, f"what is missing is found in all {len(cases)} shapes a thing can have: days, workdays, months, weeks, hours, a list of parts, a table that holds many days ...", wrong)
    code, out = index("hole", "days", "2027-02-03..2027-02-04", "gone", "the pen was empty", "--by", "a")
    check(code == 0 and "gone for good: the pen was empty" in out, "a hole gets its reason, several days at once", out)
    code, out = index("hole", "days", "2027-02-01..2027-02-09", "gone", "the pen was empty", "--by", "a")
    check(code == 1 and "is not in what should be there" in out, "a day that should not be there has no hole", out)
    code, out = index("stock")
    check(code == 1 and "  days: missing" not in out and "months: missing: 2026-12" in out, "the stocktaking is silent about a hole with a reason, and loud about the others", out)


def test_index_places():
    d, _, index, _ = books()
    put(d, "docs/things/half.toml", 'what = "half a page"\nwhere = "data/{day}.csv"\n')
    code, out = index("stock")
    check(code == 1 and all(x in out for x in ("one_row_is is empty", "not_to_be_mistaken_for is empty", "there_should_be is empty")), "a page that is not finished says what is missing on it", out)
    os.remove(os.path.join(d, "docs/things/half.toml"))
    thing(d, "sales", {"data/sales/2027-02-01.csv": "a\n1\n"}, "data/sales/{day}.csv", 'every = "day"\nfrom = "2027-02-01"\nto = "2027-02-02"',
          'check = ["{python}", "-c", "import sys; sys.exit(0 if open(sys.argv[1]).read().startswith(chr(97)) else \'the first column is not a\')", "{file}"]')
    put(d, "rack/2027-02-02.csv", "b\n1\n")
    check("has no place" in index("put", "rack/2027-02-02.csv", "sale")[1], "a file for a thing that nobody has described has no place")
    code, out = index("put", "rack/2027-02-02.csv", "sales")
    check(code == 1 and "the first column is not a" in out and os.path.exists(os.path.join(d, "rack/2027-02-02.csv")), "a file that does not pass its check stays on the rack", out)
    put(d, "rack/2027-02-02.csv", "a\n2\n")
    code, out = index("put", "rack/2027-02-02.csv", "sales")
    check(code == 0 and "2 of 2 days" in out and not os.path.exists(os.path.join(d, "rack/2027-02-02.csv")), "a good one gets its place and its line in one step", out)
    put(d, "rack/new.csv", "a\n3\n")
    check("does not say which one" in index("put", "rack/new.csv", "sales")[1], "a file called new.csv has to say which day it is")
    code, out = index("put", "rack/new.csv", "sales", "--as", "2027-02-02")
    check(code == 1 and "Nothing is written over" in out and read(d, "data/sales/2027-02-02.csv") == "a\n2\n", "nothing is written over", out)
    code, out = index("put", "rack/new.csv", "sales", "--as", "2027-02-02", "--instead", "one shop was forgotten")
    old = os.listdir(os.path.join(d, "data/sales/old"))
    check(code == 0 and read(d, "data/sales/2027-02-02.csv") == "a\n3\n" and len(old) == 1 and "one shop was forgotten" in index("show", "sales")[1], "with a reason the better one takes the place, and the old one is kept", (out, old))
    check("wrote this page" in index("read", "sales", "--by", "A")[1] and index("read", "sales", "--by", "b")[0] == 0, "somebody who did not write the page reads it")
    check(index("stock")[0] == 0, "now shelf and list are the same", index("stock")[1])
    put(d, "data/sales/2027-02-01.csv", "a\n1000\n")
    code, out = index("stock")
    check(code == 1 and "2027-02-01.csv was changed since it got its place" in out, "a file that somebody changed is seen in the night", out)
    os.remove(os.path.join(d, "data/sales/2027-02-01.csv"))
    put(d, "data/other/x.csv", "a\n")
    code, out = index("stock")
    check("2027-02-01.csv is gone" in out and "without a line in data/other/" in out, "so is a line without a file, and a file without a line", out)
    code, out = index("new", "Other", "--where", "data/other/x.csv", "--by", "a")
    check(code == 1 and "small letters" in out, "a name is a name that a program can use", out)
    thing(d, "sales_new", {"data/sales_new/2027-02-01.csv": "a\n"}, "data/sales_new/{day}.csv", 'every = "day"\nfrom = "2027-02-01"\nto = "2027-02-01"', 'replaces = "sales"')
    index("stock")
    check("sales: OLD, do not use it. Now: sales_new" in index()[1], "an old thing says what is used now", index()[1])


def test_search():
    d, ledger, index, search = books()
    thing(d, "minute_prices", {"data/m/2027-02-01.csv": "a\n"}, "data/m/{day}.csv", 'every = "day"\nfrom = "2027-02-01"\nto = "2027-02-01"', 'also = ["prices of the shares by the minute"]')
    thing(d, "daily_prices", {"data/d.csv": "a\n"}, "data/d.csv", "", 'also = ["prices of the shares by the day"]\nreplaces = "old_prices"')
    thing(d, "old_prices", {"data/o.csv": "a\n"}, "data/o.csv", "", 'also = ["prices of the shares by the day"]')
    index("stock")
    put(d, "work/one/REPORT.md", "# Do shares rise on Mondays?\n\nNo. In 52 weeks they rose 25 times.\n")
    out = search("share price")[1].splitlines()
    first = [x.split()[1].rstrip(":") for x in out if x.startswith("thing")]
    check(first[-1] == "old_prices" and "OLD, do not use it" in " ".join(out) and len(first) == 3, "price finds prices, and what is old comes last and says so", out)
    code, out = search("stock price")
    check(code == 0 and "minute_prices" in out, "half of the words is enough to be found", out)
    settings, before = read(d, "docs/SEARCH.toml"), search("equities")
    put(d, "docs/SEARCH.toml", settings.replace("same = [] ", 'same = [["share", "equity"]] '))
    code, out = search("equities")
    check(before[0] == 1 and code == 0 and "REPORT.md" in out, "words that mean the same stand on the owner's page, and then one finds the other", (before, out))
    check([search("mondays", "--in", x)[0] for x in ("report", "try")] == [0, 1], "one kind only, when somebody asks for it")
    check(search("zeppelin")[0] == 1 and "looks for words, not for meanings" in search("zeppelin")[1], "when nothing fits it says so")
    put(d, "docs/SEARCH.toml", settings.replace("same = [] ", 'same = ["share", "stock"] '))
    check(search("check")[0] == 1 and "at least two names" in search("check")[1], "a mistake on the owner's page is named")
    for n in range(12):
        ledger("fact", f"share {n} rose on a Monday in week {n}", "--by", "a", "--from", "the list")
    put(d, "docs/SEARCH.toml", settings)
    out, every = search("share monday")[1], search("share monday", "--all")[1]
    check(len(out) < 8 * 260 + 200 and "more" in out and every.count("fact") >= 12, "an answer is at most eight short lines, and --all shows the rest", out)


def test_books_in_a_project():
    d, _, _ = new_project()
    code, out = run([PY, "-B", "tools/proc/proc_keeper.py", "check", "caretaker", "P1"], d)
    check("LEDGER_IN_DOUBT" not in out and "SHELF_AND_LIST_DIFFER" not in out, "in a new project the keeper looks at both books, and they are in order", out)
    put(d, "data/sales/2027-02-01.csv", "a\n")
    code, out = run([PY, "-B", "tools/proc/proc_keeper.py", "check", "caretaker", "P1"], d)
    check("SHELF_AND_LIST_DIFFER" in out, "a file without a line is a case for the crew", out)
    for path in ("docs/SEARCH.toml", "ops/ledger/ledger.db", "ops/ledger/NOW.md", "ops/index/index.db"):
        code, out = run([os.path.join(d, ".claude/hooks/guard_paths.py")], d, {"CLAUDE_PROJECT_DIR": d},
                        json.dumps({"tool_name": "Write", "tool_input": {"file_path": os.path.join(d, path)}, "cwd": d, "agent_type": "doc"}))
        check(code == 2, f"no agent writes {path} with its own hands", out)
    code, out = run([PY, "tools/search.py", "who", "checks", "the", "report"], d)
    check(code == 0 and "tools/check_report.py" in out, "one search also finds the project's own programs", out)


# ---------- the work of every night ----------
FARM = os.path.join(STARTER, "examples", "egg_farm")
FARM_DAYS = [f"2027-03-0{n}" for n in range(1, 8)]


def farm(more="", first="2027-03-01", days=7):
    """The egg farm of examples/egg_farm with days of its own: every counter, till and station has sent its file."""
    d = folder()
    shutil.copytree(os.path.join(FARM, "farm"), d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    put(d, "tools/night.py", read(KIT, "tools/night.py"))
    for n, day in enumerate(FARM_DAYS[:days], 1):
        put(d, f"outside/henhouse/{day}.csv", f"house,eggs\nold barn,{100 + n}\n")
        put(d, f"outside/till/{day}.csv", f"time,to,eggs\n9:00,shop,{90 + n}\nend of the day,,\n")
        put(d, f"outside/weather/{day}.txt", "dry")
    page = read(d, "NIGHT.toml").replace('from = "2027-03-01"', f'from = "{first}"', 1)
    put(d, "docs/NIGHT.toml", page + more)
    return d


def night(d, now, *words):
    return run([PY, "tools/night.py", *words, "--now", now], d)


def shelf(d):
    """{path: what is in it} of everything on the shelf, hidden names too."""
    return {os.path.relpath(os.path.join(r, f), d): read(r, f) for r, _, fs in os.walk(os.path.join(d, "data")) for f in fs}


def stamps(d):
    folder_ = os.path.join(d, "ops/night/stamps")
    return sorted(x.split(".")[0] for x in os.listdir(folder_)) if os.path.isdir(folder_) else []


def test_night_page():
    d = farm()
    page = read(d, "docs/NIGHT.toml")
    code, out = night(d, "2027-03-01T10:00:00Z", "check")
    check(code == 0 and "PASS" in out, "a page that is right passes before the first night", out)
    for old, new, words, what in (
            ('needs = ["eggs", "sales"]', 'need = ["eggs", "sales"]', "it has need, which nobody knows", "a word that is written wrongly is not passed over"),
            ('needs = ["store"]', 'needs = ["stores"]', "there is no such piece", "a piece that needs something that is not there is named"),
            ('needs = ["eggs", "sales"]', 'needs = ["eggs", "sales", "boxes"]', "a circle", "a circle in which nobody can begin is found"),
            ('"{number}", ', "", "give the other side the {number}", "what leaves the house has to carry its number"),
            ('start = "farm/first_evening.csv"', "", "what does it count on from on the first day", "a number that counts on has to begin somewhere"),
            ('gives = "data/{day}/eggs.csv"', 'gives = "data/eggs.csv"', "with the day in it", "a piece without a day in its name has no place"),
            ('can_do_without = ["weather"]', "", "say it under needs or can_do_without", "what a program uses has to be said"),
            ('piece = "weather"', 'piece = "sales"', "store cannot do without sales, so no rule can let it pass", "no rule can let a day pass that others cannot be made without")):
        put(d, "docs/NIGHT.toml", page.replace(old, new, 1))
        code, out = night(d, "2027-03-02T01:00:00Z", "check")
        code2, _ = night(d, "2027-03-02T01:00:00Z", "tick")
        check(page.count(old) >= 1 and code == 1 and words in out and code2 == 1 and not os.path.isdir(os.path.join(d, "data")), what, out)


def test_night_calendar():
    d = farm()
    put(d, "docs/NIGHT.toml", read(d, "docs/NIGHT.toml").replace('ready_at = "00:00"', 'ready_at = "00:12"\nevery = "weekday"\nclosed = ["2027-03-04"]', 1))
    code, out = night(d, "2027-03-02T00:05:00Z", "tick")
    check(not stamps(d) and "Yesterday's work begins at" not in out, "before its time nothing is made", out)
    night(d, "2027-03-07T00:20:00Z", "tick")
    check(stamps(d) == ["2027-03-01", "2027-03-02", "2027-03-03", "2027-03-05"], "a closed day and a weekend are not missing", stamps(d))
    code, out = night(d, "2027-03-07T00:20:00Z")
    check("Every day is finished, from 2027-03-01 to 2027-03-05" in out and "Yesterday, 2027-03-06, was closed" in out, "the morning page says that there was no day", out)
    left = read(d, "data/2027-03-05/store.csv").split()[-1]
    check(left == str(240 + 4 * 10), "after a closed day the store counts on from the last open one", left)


def test_night_cord():
    d = farm()
    whole = read(d, "outside/till/2027-03-03.csv")
    put(d, "outside/till/2027-03-03.csv", whole[:20])
    code, out = night(d, "2027-03-05T01:00:00Z", "tick")
    check(stamps(d) == FARM_DAYS[:2] and out.count("sales: failed") == 2 and "THE CORD: sales" in out, "a piece that fails is tried once more, and then the day stands still", out)
    check(not os.path.exists(os.path.join(d, "data/2027-03-04/sales.csv")) and os.path.exists(os.path.join(d, "data/2027-03-04/eggs.csv")),
          "the day after waits, and what will soon be gone is fetched all the same", out)
    code, out = night(d, "2027-03-05T01:00:00Z")
    lines = out.strip().splitlines()
    check(len(lines) == 2 and "is 2027-03-03. The cord was pulled: sales" in lines[0] and "1 later day waits behind it" in lines[0] and "4 of 5 pieces are missing" in lines[1],
          "the morning page has two lines: what stands still and why, and what is missing from yesterday", out)
    code, out = night(d, "2027-03-05T01:00:00Z", "need", "2027-03-03")
    check(code == 1 and "Missing: sales" in out, "whoever asks for a day that is not finished gets the name of the missing piece", out)
    code, out = night(d, "2027-03-05T01:00:00Z", "need", "part", "of", "2027-03-03")
    check(code == 0 and "do not call it 2027-03-03" in out and "data/2027-03-03/eggs.csv" in out and "store.csv" not in out, "what there is of it can be had by its real name", out)
    before = shelf(d)
    code, out = night(d, "2027-03-05T02:00:00Z", "tick")
    check(shelf(d) == before and "made" not in out, "an hour later nothing has moved: it waits for somebody", out)
    code, out = night(d, "2027-03-05T07:00:00Z", "check")
    check(code == 1 and "the cord was pulled: sales" in out, "the morning check says so", out)
    put(d, "outside/till/2027-03-03.csv", whole)
    night(d, "2027-03-05T07:00:00Z", "go", "2027-03-03", "the till has sent its file again", "--by", "farmer")
    night(d, "2027-03-05T07:12:00Z", "tick")
    check(stamps(d) == FARM_DAYS[:4] and read(d, "data/2027-03-04/store.csv").split()[-1] == "280", "after the repair the line catches up, the oldest day first", stamps(d))
    told = read(d, "ops/night/CORD.tsv")
    check("it failed twice" in told and "the till has sent its file again" in told, "who pulled the cord, who let it go on, and why, stands in one list", told)


def test_night_late():
    d = farm(days=1)
    put(d, "farm/fetch.py", read(d, "farm/fetch.py").replace("sys.exit(1)", "sys.exit(75)"))
    os.remove(os.path.join(d, "outside/till/2027-03-01.csv"))
    _, out = night(d, "2027-03-02T00:12:00Z", "tick")
    _, again = night(d, "2027-03-02T01:12:00Z", "tick")
    _, page = night(d, "2027-03-02T01:13:00Z")
    check("not there yet" in out + again and "THE CORD" not in out + again and "asked 2 times since 2027-03-02 00:12" in page, "late is not wrong: it asks again every hour", out + again + page)
    _, out = night(d, "2027-03-03T00:30:00Z", "tick")
    check("THE CORD: sales: it was still not there after 24 hours" in out, "after a day of waiting, late is wrong", out)


def test_night_rule():
    d = farm(days=4)
    for day in FARM_DAYS[1:3]:
        os.remove(os.path.join(d, f"outside/weather/{day}.txt"))
    _, out = night(d, "2027-03-05T01:00:00Z", "tick")
    check("2027-03-02  goes on without weather: rule R1" in out and stamps(d) == FARM_DAYS[:2] and "the weather is not known" in read(d, "data/2027-03-02/boxes.txt"),
          "a rule that was written beforehand lets a day pass, and the stamp says so", out)
    check("2027-03-03  THE CORD: weather" in out, "what is let pass day after day is a fault itself", out)
    code, out = night(d, "2027-03-05T01:00:00Z", "without", "2027-03-03", "weather", "the mast is down, I have seen it")
    check(code == 1 and "is the owner's" in out, "no agent lets a day pass", out)
    code, out = typed(d, "night.py", "without", "2027-03-03", "sales", "I do not need it", "--now", "2027-03-05T01:00:00Z")
    check(code == 1 and "cannot be made without sales" in out, "not even the owner lets a day pass that others count on", out)
    typed(d, "night.py", "without", "2027-03-03", "weather", "the mast is down, I have seen it", "--now", "2027-03-05T01:00:00Z")
    night(d, "2027-03-05T02:00:00Z", "tick")
    check(stamps(d) == FARM_DAYS[:4], "with the owner's word it goes on", stamps(d))


def test_night_changed():
    d = farm(days=4)
    now = "2027-03-05T01:00:00Z"
    night(d, now, "tick")
    good = shelf(d)
    put(d, "data/2027-03-02/sales.csv", "time,to,eggs\n9:00,shop,50\nend of the day,,\n")
    code, out = night(d, now, "need", "2027-03-02")
    check(code == 1 and "sales was changed" in out, "a file that was changed after the stamp: the day can no longer be read", out)
    _, out = night(d, now, "tick")
    check("THE CORD: sales: its file was changed after the day got its stamp" in out and shelf(d) == {**good, "data/2027-03-02/sales.csv": shelf(d)["data/2027-03-02/sales.csv"]},
          "the program does not decide which of the two is right", out)
    code, out = night(d, now, "go", "2027-03-02", "never mind", "--by", "agent")
    code2, out2 = night(d, now, "keep", "2027-03-02", "I counted again")
    check(code == 1 and code2 == 1 and "is the owner's" in out2, "no agent can wave it through", out + out2)
    code, out = typed(d, "night.py", "keep", "2027-03-02", "I counted again", "--now", now)
    night(d, now, "tick")
    stores = [int(read(d, f"data/{day}/store.csv").split()[-1]) for day in FARM_DAYS[:4]]
    check(stores == [250, 250 + 102 - 50, 312, 322] and stamps(d) == FARM_DAYS[:4], "the owner says which one is right, and all that was made from the old one is made again", (stores, out))
    check("boxes of 2027-03-02" in out and "has left the house" in out and len(read(d, "outside/factory.txt").splitlines()) == 4, "what has left the house is not done again; the owner is told", out)
    # a file that is gone
    os.remove(os.path.join(d, "data/2027-03-04/eggs.csv"))
    _, out = night(d, now, "tick")
    check("loses its stamp: eggs is gone" in out and stamps(d) == FARM_DAYS[:4], "a file that is gone is made again, and the day is counted again", out)
    # a letter that the disk has changed: the size and the time are the same
    path = os.path.join(d, "data/2027-03-01/eggs.csv")
    seen = os.stat(path)
    put(d, "data/2027-03-01/eggs.csv", read(d, "data/2027-03-01/eggs.csv").replace("101", "107"))
    os.utime(path, ns=(seen.st_atime_ns, seen.st_mtime_ns))
    code, _ = night(d, now, "check")
    code2, out = night(d, now, "check", "all")
    check(code == 0 and code2 == 1 and "Is the disk all right?" in out, "'check all' reads every file and finds a letter that has changed by itself", out)


def test_night_again():
    d = farm(days=4)
    now = "2027-03-05T01:00:00Z"
    night(d, now, "tick")
    put(d, "outside/henhouse/2027-03-02.csv", "house,eggs\nold barn,82\n")
    code, out = night(d, now, "again", "2027-03-02", "eggs", "a basket was counted twice", "--by", "farmer")
    check(code == 0 and not stamps(d)[1:] and "4 pieces" not in out and "the 3 pieces that were made from it" in out, "a wrong piece takes with it all that was made from it, on every day after", out)
    night(d, now, "tick")
    stores = [int(read(d, f"data/{day}/store.csv").split()[-1]) for day in FARM_DAYS[:4]]
    check(stores == [250, 240, 250, 260] and stamps(d) == FARM_DAYS[:4], "and the line makes them again", stores)
    old = [f for _, _, fs in os.walk(os.path.join(d, "ops/night/old")) for f in fs]
    check(old.count("store.csv") == 3 and old.count("eggs.csv") == 1, "the old ones are kept", old)
    # stopped half-way: it was written down before it began
    put(d, "ops/night/again.json", json.dumps({"at": now, "pieces": [["2027-03-03", "store"], ["2027-03-04", "store"]]}))
    os.remove(os.path.join(d, "data/2027-03-04/store.csv"))
    put(d, "data/2027-03-03/store.csv", "eggs\n1\n")
    night(d, now, "tick")
    check([int(read(d, f"data/{day}/store.csv").split()[-1]) for day in FARM_DAYS[2:4]] == [250, 260], "a job of this kind that was cut off is finished by the next tick")
    # a changed program beside the old one
    code, out = night(d, now, "beside", "store")
    put(d, "farm/store.py", read(d, "farm/store.py").replace("- sum(", "+ sum("))
    code2, out2 = night(d, now, "beside", "store")
    check(code == 0 and "4 of 4 days the same" in out and code2 == 1 and "0 of 4 days the same" in out2 and stores == [int(read(d, f"data/{day}/store.csv").split()[-1]) for day in FARM_DAYS[:4]],
          "a changed program is compared with the old one, and the shelf is not touched", out2)


def test_night_by_hand():
    d = farm(days=2)
    now = "2027-03-03T01:00:00Z"
    put(d, "data/2027-03-01/sales.csv", read(d, "outside/till/2027-03-01.csv"))
    put(d, "data/2027-03-02/sales.csv", "somebody's notes\n")
    _, out = night(d, now, "tick")
    check(stamps(d) == FARM_DAYS[:1] and "somebody has put a file at data/2027-03-02/sales.csv, and the check says no" in out, "a file that somebody put there by hand counts when its check passes, and not before", out)
    put(d, "data/2027-03-02/weather.txt", "rain")
    night(d, now, "again", "2027-03-02", "sales", "these were notes", "--by", "farmer")
    night(d, now, "tick")
    check(stamps(d) == FARM_DAYS[:2], "made again by the program, it is right", stamps(d))
    # one more piece on the list, from a day on
    put(d, "docs/NIGHT.toml", read(d, "docs/NIGHT.toml") + '''
[[piece]]
name = "total"
command = ["{python}", "-c", "import sys; open(sys.argv[2], 'w').write(open(sys.argv[1]).read())", "{store}", "{out}"]
gives = "data/{day}/total.csv"
needs = ["store"]
since = "2027-03-02"
''')
    _, out = night(d, now, "tick")
    check("2027-03-02  loses its stamp: the list of pieces is a new one" in out and "2027-03-01" not in out and os.path.isfile(os.path.join(d, "data/2027-03-02/total.csv")),
          "a longer list: the days that should have the new piece get it", out)


def test_night_two_at_once():
    d = farm(days=1)
    put(d, "farm/store.py", "import time\ntime.sleep(3)\n" + read(d, "farm/store.py"))
    first = subprocess.Popen([PY, "tools/night.py", "tick", "--now", "2027-03-02T01:00:00Z"], cwd=d, stdout=subprocess.DEVNULL)
    while not os.path.isfile(os.path.join(d, "ops/night/tries/2027-03-01/store.1.json")) and first.poll() is None:
        time.sleep(0.02)
    code, out = night(d, "2027-03-02T01:00:00Z", "tick")
    check(code == 0 and "the one before is still at work" in out, "two at once: the second one goes home", out)
    code, out = night(d, "2027-03-02T01:00:00Z", "again", "2027-03-01", "eggs", "why not", "--by", "farmer")
    check(code == 1 and "the night's work is running" in out, "and nobody takes something off the shelf meanwhile", out)
    first.wait()
    check(stamps(d) == FARM_DAYS[:1], "the first one finishes its work")
    # a program that hangs
    d = farm(days=1)
    put(d, "farm/store.py", "import subprocess, sys, time\nsubprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'])\ntime.sleep(60)\n")
    put(d, "docs/NIGHT.toml", read(d, "docs/NIGHT.toml").replace('name = "store"', 'name = "store"\nminutes = 0.01', 1))
    began = time.monotonic()
    _, out = night(d, "2027-03-02T01:00:00Z", "tick")
    check("was not finished after 0.01 minutes" in out and time.monotonic() - began < 20, "a program that hangs is stopped, with all that it has started", out)
    put(d, "ops/HALT", "")
    _, out = night(d, "2027-03-02T01:00:00Z", "tick")
    check("ops/HALT is there" in out, "ops/HALT stops the night too", out)


def test_night_power_cuts():
    program = os.path.join(FARM, "power_cuts.py")
    ways = [subprocess.Popen([PY, program, "25", *more], stdout=subprocess.PIPE, text=True) for more in ([], ["straight"])]
    (good, _), (bad, _) = (w.communicate(timeout=120) for w in ways)
    check(ways[0].returncode == 0 and "after 0 of them one on the shelf" in good and "and 0 of them are raw" in good, "25 power cuts, and never a raw piece on the shelf", good)
    check(ways[1].returncode == 1 and "after 0 of them one on the shelf" not in bad, "without the rack the same run finds raw pieces: the test can see them", bad)


def test_night_other_disk():
    if not os.path.isdir("/dev/shm") or os.stat("/dev/shm").st_dev == os.stat(tempfile.gettempdir()).st_dev:
        return
    d, far = farm(days=2), tempfile.mkdtemp(dir="/dev/shm")
    folders.append(far)
    os.symlink(far, os.path.join(d, "data"))
    night(d, "2027-03-03T01:00:00Z", "tick")
    names = sorted(f for _, _, fs in os.walk(far) for f in fs)
    check(stamps(d) == FARM_DAYS[:2] and len(names) == 10 and not [x for x in names if x.startswith(".")], "the shelf may be on another disk than the rack", names)


# ---------- the calls ----------
STALL = os.path.join(STARTER, "examples", "umbrella_stall")
SELLS = os.path.join(STARTER, "examples", "what_sells")
SHELF = """[[question]]
name = "late"
asks = "Will more than 5 of the parcels that leave on {day} be late?"
if_equal = "exactly 5 is a no"
look_up = ["{python}", "look.py", "{day}"]
from = "2027-03-01"
say_before = "20:00 the day before"
known_at = "09:00 the day after"
"""


def shelf_of_calls(page="play = true\n" + SHELF, look="print('yes')\n"):
    """A project with nothing but the program, one page and one small program that looks things up."""
    d = folder()
    put(d, "tools/calls.py", read(KIT, "tools/calls.py"))
    put(d, "docs/CALLS.toml", page)
    put(d, "look.py", "import sys\nwhich = sys.argv[-1]\n" + look)
    return d


def calls(d, now, *words):
    return run([PY, "tools/calls.py", *words, "--now", now], d)


def write_books(d, days, answers_, more=""):
    """Many calls and their answers at once, written by the program itself: {who: [what it said each day]}, [what came]."""
    code = ("import datetime, json, sys\nsys.path.insert(0, 'tools')\nimport calls\ndays, answers = json.loads(sys.argv[1])\n"
            "with calls.alone():\n"
            "    for i, came in enumerate(answers):\n"
            "        day = str(datetime.date(2027, 3, 1) + datetime.timedelta(days=i))\n"
            "        for who, (said, mug) in days.items():\n"
            "            calls.write(calls.CALLS, '2027-02-01T00:00:00Z', who, sys.argv[2], day, said[i % len(said)], mug, 9, '')\n"
            "        calls.write(calls.ANSWERS, '2028-01-01T00:00:00Z', sys.argv[2], day, came, '')\n")
    out = run([PY, "-c", code, json.dumps([days, answers_]), more or "late"], d)
    check(out[0] == 0, "the program writes its own two books", out[1]) if out[0] else None


def test_calls_page():
    d = folder()
    put(d, "tools/calls.py", read(KIT, "tools/calls.py"))
    put(d, "docs/CALLS.toml", read(KIT, "docs/CALLS.toml"))
    code, out = run([PY, "tools/calls.py", "check"], d)
    check(code == 0 and "PASS  calls: 0 calls" in out, "an empty page passes", out)
    put(d, "docs/CALLS.toml", re.sub(r"(?m)^#(?=\[\[|\w+ = )", "", read(KIT, "docs/CALLS.toml")))
    code, out = run([PY, "tools/calls.py"], d)
    check(code == 0 and all(x in out for x in ("late_parcels:", "orders:", "release_stays:")), "the three examples of the empty page are right when the # is taken away", out)
    for old, new, words, what in (
            ('if_equal = "exactly 5 is a no"\n', "", "what counts when it falls exactly on the line", "a question with a soft place is refused"),
            ("of the parcels that leave on {day}", "of the parcels", "which one is meant", "a question has to name its day"),
            ('"{day}"]', '"today"]', "one of them holds {day}", "the program that looks it up has to get the day"),
            ('known_at = "09:00 the day after"', 'known_at = "09:00 the day before"', "whoever waits until then knows the answer", "it has to be said before it is known"),
            ('from = "2027-03-01"', 'from = "March"', "from is the first day", "a day is written as a day"),
            ('if_equal =', 'if_eqal =', "no line 'if_eqal' is known", "a word that is written wrongly is not passed over"),
            ("[[question]]", 'played = true\n[[question]]', "nothing here knows 'played'", "neither is one on top of the page"),
            ('known_at = "09:00 the day after"\n', 'known_at = "09:00 the day after"\n' + SHELF, "there are two of this name", "two questions cannot have one name")):
        d = shelf_of_calls("play = true\n" + SHELF.replace(old, new, 1))
        code, out = calls(d, "2027-02-01T00:00:00Z", "check")
        check(SHELF.count(old) >= 1 and code == 1 and words in out, what, out)


def test_calls_say():
    d = shelf_of_calls(look="sys.exit(75)\n")
    now, day = "2027-02-28T12:00:00Z", "2027-03-01"
    code, out = calls(d, now, "say", "late", day, "70", "the big truck is broken", "--by", "ann")
    check(code == 0 and "ann says 70 in 100" in out and "the mug says 50" in out, "a call is written down, beside what the mug says", out)
    for words, answer, what in (
            (("say", "late", day, "--by", "bob"), "Without a number it is no call", "without a number it is no call"),
            (("say", "late", day, "surely", "--by", "bob"), "how sure? A number from 1 to 99", "neither is a word"),
            (("say", "late", day, "100", "--by", "bob"), "things that have happened already", "nobody is 100 sure"),
            (("say", "late", day, "60"), "who says so?", "a call has a name under it"),
            (("say", "late", day, "60", "--by", "ann"), "has said 70 for 2027-03-01 already", "a call is never changed"),
            (("say", "late", "tomorrow", "60", "--by", "bob"), "is not a day", "tomorrow is not a day"),
            (("say", "early", day, "60", "--by", "bob"), "there is no question early. There are: late", "only what stands on the page is asked")):
        code, out = calls(d, now, *words)
        check(code == 1 and answer in out, what, out)
    code, out = calls(d, "2027-02-28T20:00:00Z", "say", "late", day, "60", "--by", "bob")
    check(code == 1 and "too late" in out, "after its time no call is taken", out)
    put(d, "look.py", "print('no')\n")
    code, out = calls(d, now, "say", "late", "2027-03-02", "60", "--by", "bob")
    check(code == 1 and "it is decided" in out, "what can be looked up already is no call", out)
    put(d, "docs/CALLS.toml", SHELF)
    code, out = calls(d, now, "say", "late", "2027-03-02", "60", "--by", "bob")
    check(code == 1 and "for a play only" in out, "nobody says what time it is, unless the owner's page calls it a play", out)
    size = SHELF.replace('if_equal = "exactly 5 is a no"', 'kind = "size"')
    d = shelf_of_calls("play = true\n" + size, "sys.exit(75)\n")
    code, out = calls(d, now, "say", "late", day, "12", "--by", "bob")
    check(code == 1 and "a size needs its width" in out, "a size without its width is refused", out)
    code, out = calls(d, now, "say", "late", day, "mug", "--by", "bob")
    check(code == 1 and "needs more answers" in out, "a mug that knows nothing yet cannot be handed in", out)
    code, out = calls(d, now, "say", "late", day, "4..9", "--by", "bob")
    check(code == 0 and "4.0..9.0" in out, "a size with its width is taken", out)
    case = SHELF.replace("{day}", "{case}").replace('name = "late"', 'name = "stays"\neach = "case"')
    d = shelf_of_calls("play = true\n" + "\n".join(x for x in case.splitlines() if x.split(" ")[0] not in ("from", "say_before", "known_at")), "sys.exit(75 if which == 'v2' else 0) if which != 'v1' else print('yes')\n")
    check(calls(d, now, "say", "stays", "v2", "80", "--by", "bob")[0] == 0 and calls(d, now, "say", "stays", "v1", "80", "--by", "bob")[0] == 1
          and "is one word" in calls(d, now, "say", "stays", "v 3", "80", "--by", "bob")[1], "a question can be about a case with a name")


def test_calls_look():
    d = shelf_of_calls(look="sys.exit(75)\n")
    for day in ("2027-03-01", "2027-03-02"):
        calls(d, "2027-02-28T12:00:00Z", "say", "late", day, "80", "--by", "ann")
    put(d, "look.py", "import sys\nday = int(sys.argv[1][-2:])\nif day == 1:\n    print('void: the truck never left')\nelif day == 2:\n    print('yes: 9 were late')\nelse:\n    sys.exit(75)\n")
    code, out = calls(d, "2027-03-04T10:00:00Z", "look")
    book = read(d, "ops/calls/ANSWERS.tsv")
    check(code == 0 and "2 new answers" in out and "\tvoid\tthe truck never left\t" in book and "\tyes\t9 were late\t" in book, "what is due is looked up, and what nobody can know yet waits", out + book)
    _, out = calls(d, "2027-03-04T10:00:00Z")
    check("yes for 1 of 1 days looked up, 1 could not be answered" in out and "ann             1 calls" in out, "a day without an answer counts for nobody, and it is on the page", out)
    code, out = calls(d, "2027-03-06T10:00:00Z", "check")
    check(code == 1 and "late 2027-03-03: there is still no answer after 48 hours" in out, "an answer that never comes is named", out)
    d = shelf_of_calls(look="print('about nine')\n")
    code, out = calls(d, "2027-03-20T10:00:00Z", "look")
    check(code == 1 and "its last line has to be yes, no or void, and it is 'about nine'" in out and out.count("FAIL") == 4 and "16 wait for the next round" in out,
          "a program that answers something else is named, and after three failures the rest waits", out)


def test_calls_score():
    d = shelf_of_calls()
    # 200 days. ann says 70, and it comes 70 times in 100; bob says 99 to the same days; cy says what the mug says. By hand: ann (0.3 * 0.3 * 140 + 0.7 * 0.7 * 60) / 200
    # = 0.21, bob (0.01 * 0.01 * 140 + 0.99 * 0.99 * 60) / 200 = 0.29410, the mug 0.25
    write_books(d, {"ann": [["70"], "50"], "bob": [["99"], "50"], "cy": [["50"], "50"]}, ["yes" if i % 10 < 7 else "no" for i in range(200)])
    _, out = calls(d, "2027-02-01T00:00:00Z")
    check("ann           200 calls  score 0.210, the mug 0.250: better than the mug (16 in 100)" in out and "bob           200 calls  score 0.294, the mug 0.250: no more than luck could make" in out
          and "cy            200 calls  score 0.250, the mug 0.250: the same as the mug" in out, "the score is the one that a person gets by hand", out)
    _, ann = calls(d, "2027-02-01T00:00:00Z", "list", "ann")
    _, bob = calls(d, "2027-02-01T00:00:00Z", "list", "bob")
    check(re.search(r"70 +70 +200  it fits", ann) and re.search(r"99 +70 +200  too sure", bob), "when it said 70 it came 70 times, and when it said 99 it came 70 times", ann + bob)
    _, out = calls(d, "2027-09-20T00:00:00Z", "card", "late", "2027-10-01", "--by", "bob")
    check("when you said about 99, it came 70 times in 100 (200 calls): too sure" in out and "The mug         70 in 100 (yes for 140 of 200 days before)" in out, "the next card tells whoever is too sure about it", out)
    d = shelf_of_calls()
    write_books(d, {"ann": [["70"], "50"]}, ["yes" if i % 10 < 7 else "no" for i in range(20)])
    _, out = calls(d, "2027-02-01T00:00:00Z")
    check("nothing can be said before 30 calls" in out, "after 20 calls nothing is said about anybody", out)
    size = SHELF.replace('if_equal = "exactly 5 is a no"', 'kind = "size"\nsure = 80')
    d = shelf_of_calls("play = true\n" + size)
    # sizes: 40 days, the answer is 10 on 32 of them and 13 on 8. ann says 8..12: 4 wide, and on 8 days 1 outside, which costs 2 / 0.2 = 10 more: 4 + 10 * 8 / 40 = 6. The mug says 0..20: 20
    write_books(d, {"ann": [["8.0..12.0"], "0..20"]}, ["13" if i % 5 == 4 else "10" for i in range(40)])
    _, out = calls(d, "2027-02-01T00:00:00Z")
    _, own = calls(d, "2027-02-01T00:00:00Z", "list", "ann")
    check("score 6, the mug 20: better than the mug (70 in 100)" in out and "80 in 100 answers lay inside; it should be 80. On average it was 4 wide" in own, "a size is scored by its width, and by how far outside it lay", out + own)


def test_calls_book():
    d = shelf_of_calls()
    write_books(d, {"ann": [["70"], "50"], "bob": [["99"], "50"]}, ["yes", "no", "yes"])
    now, book = "2027-02-01T00:00:00Z", "ops/calls/CALLS.tsv"
    whole = read(d, book)
    for what, changed, line in (("a call that was made better afterwards", whole.replace("\t99\t", "\t60\t", 1), 2), ("a line that was taken out", "\n".join(x for i, x in enumerate(whole.split("\n")) if i != 3), 3),
                                ("a new reason under an old call", whole.replace("\t9\t\t", "\t9\tI knew it\t", 1), 1)):
        put(d, book, changed)
        code, out = calls(d, now, "check")
        code2, out2 = calls(d, now, "say", "late", "2027-05-01", "60", "--by", "ann")
        check(changed != whole and code == 1 and f"CALLS.tsv: line {line} is not as it was written" in out and code2 == 1 and ("nothing is added to it" in out2 or "it is decided" in out2), f"{what} is seen", out + out2)
    put(d, book, whole)
    put(d, "ops/calls/ANSWERS.tsv", read(d, "ops/calls/ANSWERS.tsv").replace("\tno\t", "\tyes\t", 1))
    code, out = calls(d, now, "check")
    check(code == 1 and "ANSWERS.tsv: line 2 is not as it was written" in out, "an answer that was changed is seen as well", out)
    # two at once: every line is there, once, and the marks hold
    d = shelf_of_calls(look="sys.exit(75)\n")
    ways = [subprocess.Popen([PY, "tools/calls.py", "say", "late", f"2027-04-{n:02d}", "60", "--by", "ann", "--now", now], cwd=d, stdout=subprocess.DEVNULL) for n in range(1, 13)]
    ends = [w.wait(timeout=60) for w in ways]
    code, out = calls(d, now, "check")
    check(ends == [0] * 12 and code == 0 and "12 calls in the book, none was changed" in out, "twelve calls in the same second: every one is in the book", out)


def test_calls_stall():
    d = folder()
    shutil.copytree(os.path.join(STALL, "stall"), d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    put(d, "tools/calls.py", read(KIT, "tools/calls.py"))
    put(d, "docs/CALLS.toml", read(d, "CALLS.toml"))
    season = os.path.join(STALL, "season.py")
    run([PY, season, d, "before"], STARTER)
    code, out = run([PY, season, d, "play", "4"], STARTER)
    code2, out2 = run([PY, "tools/calls.py", "check", "--now", "2027-03-04T19:00:00Z"], d)
    check(code == 0 and code2 == 0 and "24 calls in the book, none was changed" in out2, "the umbrella stall plays its first evenings", out + out2)


# ---------- what many tries together tell ----------
BARS = """play = true
about = "what makes a parcel late"
counts = "late parcels in 100"
practice = "2026-01-01..2026-10-31"
kinds = ["north", "south", "abroad"]
[bars]
sure = 2.5
cases = 100
worth = 2
separate = 2
drawer = "the same direction"
looked = 2
[[yardstick]]
name = "as late as all parcels of the same week"
kinds = "all"
"""


def parcels(page=BARS):
    """A project with the program and its page; one way to give it a line, and one to give it a number with the file it comes from."""
    d = folder()
    put(d, "tools/known.py", read(KIT, "tools/known.py"))
    put(d, "docs/KNOWN.toml", page)

    def known(*words, by="", now="2026-11-02T09:00:00Z"):
        code, out = run([PY, "tools/known.py", *words, *(["--by", by] if by else []), "--now", now], d)
        return code, out.strip()

    def number(round_, kind, over, luck=1, cases=200, step="first", idea="rain", by="doc", now="2026-11-02T09:00:00Z", **more):
        name = "_".join(["out", round_, kind, step, idea, more.get("version", ""), more.get("period", "")[:10], more.get("page", "")]) + ".txt"
        put(d, name, f"over={over} luck={luck} cases={cases}\n")
        return known("measured", f"step={step}", f"round={round_}", f"kind={kind}", f"idea={idea}", f"over={over}", f"luck={luck}", f"cases={cases}", f"from={name}",
                     *[f"{k}={v}" for k, v in more.items()], by=by, now=now)
    return d, known, number


def test_known_page():
    empty = read(KIT, "docs/KNOWN.toml")
    d, known, _ = parcels(empty)
    code, out = run([PY, "tools/known.py", "check"], d)
    check(code == 0 and "nothing is asked here yet" in out, "a page that nobody has filled in is no fault", out)
    code, out = run([PY, "tools/known.py", "measured", "step=first", "--by", "doc"], d)
    check(code == 1 and "it is written before the first try" in out, "but no number goes into a book without bars", out)
    put(d, "docs/KNOWN.toml", re.sub(r"(?m)^#(?=\S)", "", empty))
    code, out = run([PY, "tools/known.py"], d)
    check(code == 0 and "# What is known: what makes a parcel late" in out and "## Open questions" in out, "the example on the empty page is right when the # is taken away", out)
    code, out = known("check")
    check(code == 1 and "for a play only" in out, "in a real project only the clock on the wall counts", out)
    for old, new, words, what in (
            ('"2026-01-01..2026-10-31"', '"2026-01-01"', "practice is two days", "without its two days nobody knows where the drawer begins"),
            ('"south", "abroad"]', '"south", "south"]', "a list of different names", "a kind has one name"),
            ("worth = 2", "worth = 0", "nothing could ever be refuted", "it has to say what is worth having"),
            ('kinds = "all"', 'kinds = ["north"]', "south has 0 yardsticks", "every kind has something to beat"),
            ('drawer = "the same direction"\n', "", "drawer says in words", "what a yes from the drawer means is said beforehand"),
            ("sure = 2.5", "sure = 0.5", "sure is a number from 1 on", "a bar below luck is no bar"),
            ("looked = 2", "looked = 2\nloked = 3", "loked: nothing here knows this line", "a word that is written wrongly is not passed over")):
        d, known, _ = parcels(BARS.replace(old, new, 1))
        code, out = known("check")
        code2, out2 = known("ask", "why?", "--test", "count them", by="doc")
        check(BARS.count(old) == 1 and code == 1 and words in out and code2 == 1, what, out + out2)


def test_known_number():
    d, known, number = parcels()
    code, out = number("R1", "north", 4.1)
    check(code == 0 and "M1  rain, north, first: +4.10, 4.1 times luck, 200 cases. It is there" in out, "a number with its luck and its cases goes into the book", out)
    good = dict(step="first", round="R2", kind="north", idea="snow", over="4.1", luck="1", cases="200")
    put(d, "out.txt", "over=4.1349 luck=1 cases=200\n")
    put(d, "table.csv", "idea,over,luck,cases\nsnow,4.10,1.0,200\nice,1,1,1\n")
    with open(os.path.join(d, "picture.png"), "wb") as fh:
        fh.write(bytes(range(128, 256)))
    for change, words, what in (
            ({"over": "4.2"}, "over=4.2 is not in out.txt", "a number that does not stand in its file"), ({"over": "-4.1"}, "over=-4.1 is not in", "one with the other sign"),
            ({"over": "4.14"}, "over=4.14 is not in", "one that was rounded the wrong way"), ({"from": "in.txt"}, "there is no file in.txt", "a file that is not there"),
            ({"from": "/etc/hosts"}, "there is no file /etc/hosts in this project", "a file outside the project"), ({"from": "picture.png"}, "can be read as text", "a picture"),
            ({"luck": "0"}, "without it nobody can say whether 8.1 is a lot", "a number without its luck"), ({"cases": "12.5"}, "a whole number", "half a case"),
            ({"kind": "west"}, "west is not one of the kinds", "a kind that the owner does not know"), ({"step": "best"}, "step is one of", "a step that does not exist"),
            ({"period": "2026-09-01..2026-11-15"}, "reaches into the locked drawer", "a look into the drawer"), ({"period": "2026-09"}, "period is two days", "half a period"),
            ({"page": "maybe"}, "page is yes or no", "a page that was perhaps there"), ({"colour": "red"}, "write <name>=<value>", "a word that nobody knows"),
            ({"version": "x" * 81}, "a few words", "a story in place of a version"), ({"about": "F9"}, "there is no F9", "a sentence that is not there")):
        code, out = known("measured", *[f"{k}={v}" for k, v in {**good, "from": "out.txt", **change}.items()], by="doc")
        check(code == 1 and words in out, f"not taken: {what}", out)
    code, out = known("measured", *[f"{k}={v}" for k, v in {**good, "over": "4.13", "from": "out.txt"}.items()], by="doc")
    code2, out2 = known("measured", *[f"{k}={v}" for k, v in {**good, "kind": "south", "from": "table.csv"}.items()], by="doc")
    check(code == 0 and code2 == 0, "rounded the right way it is taken, and out of a table as well", out + out2)
    code, out = known("measured", *[f"{k}={v}" for k, v in {**good, "kind": "south", "from": "table.csv"}.items()], by="ann")
    check(code == 1 and "M3 is this measurement already" in out, "the same one is not taken twice", out)
    code, out = known("measured", *[f"{k}={v}" for k, v in {**good, "from": "out.txt"}.items()])
    check(code == 1 and "who says so" in out, "every line has a name", out)
    check("No more than luck could make" in number("R3", "north", 2.4)[1] and "It is there" in number("R4", "north", 2.5)[1] and "Clearly the opposite" in number("R5", "north", -2.5)[1],
          "2.4 times luck is luck, and 2.5 is not: the owner has drawn the line there")


def test_known_words():
    d, known, number = parcels()
    number("R1", "north", 4)
    for who in ("doc", "DOC"):
        code, out = known("finding", "rain makes parcels late", "--on", "M1", by=who)
        check(code == 1 and "somebody else reads the numbers" in out, f"whoever tried does not say what it means ({who})", out)
    code, out = known("finding", "rain makes parcels late", by="archie")
    check(code == 1 and "a sentence without a measurement is an opinion" in out, "a sentence stands on something", out)
    code, out = known("finding", "rain makes parcels late", "--on", "M1", "--next", "the same in the south", by="archie")
    check(out == "F1 is supported: seen in 1 set of cases (north); it takes 2", "four times luck in one place is supported, and no more", out)
    code, out = known("finding", "Rain makes parcels late.", "--on", "M1", by="tidy")
    check(code == 1 and "F1 says this already" in out, "the same sentence is not written twice", out)
    number("R2", "north", 5, version="from 4 mm")
    code, out = known("more", "F1", "--on", "M2", by="archie")
    check("seen in 1 set of cases (north)" in out, "the same cases looked at twice are one piece of evidence", out)
    code, out = known("drawer", "F1", "yes", by="owner")
    check(code == 1 and "F1 is not that far" in out, "the drawer stays shut until everything else is there", out)
    code, out = number("R3", "south", 3, about="F1")
    check("F1 is supported: seen in 2 sets of cases (north, south); now it waits for the locked drawer" in out, "seen in two places, and the name does not change yet", out)
    check("WAITS F1 waits for the locked drawer: is it there too, by the rule \"the same direction\"?" in known("check")[1], "the owner is asked, with the owner's own rule")
    for who in ("doc", "Archie"):
        check("has worked on F1" in known("drawer", "F1", "yes", by=who)[1], f"nobody who has worked on it opens the drawer ({who})")
    check("one word, yes or no" in known("drawer", "F1", "3.2", by="owner")[1], "no number comes out of the drawer")
    code, out = known("drawer", "F1", "yes", by="owner")
    check(out == "F1 was supported and is confirmed now: seen in 2 sets of cases (north, south), and in the locked drawer", "and then it is confirmed", out)
    page = read(d, "ops/known/NOW.md")
    check("## Build on this: confirmed\n- F1 rain makes parcels late. +4.00, 5.7 times luck: seen in 2 sets" in page and "The locked drawer was asked 1 time and said yes 1 time" in page, "the page says so in the same second", page)
    code, out = number("R4", "abroad", 3, about="F1")
    check("F1 was confirmed and is supported now" in out and "waits for the locked drawer" in out, "a yes was about the evidence of that day: with new evidence the drawer is asked again", out)
    known("drawer", "F1", "no", by="owner")
    code, out = number("R5", "abroad", 6, cases=300, about="F1")
    check("F1 is refuted" in out and "the locked drawer does not show it" in out, "a no stays, whatever comes later", out)
    page = read(d, "ops/known/NOW.md")
    check("- nothing that holds yet: north, south, abroad" in page, "and a number under a refuted sentence is nobody's best", page)
    code, out = known("show", "F1")
    check("2026-11-02 supported, then 2026-11-02 confirmed, then 2026-11-02 supported, then 2026-11-02 refuted" in out and out.count("counted once") == 2, "the story of a sentence can be told again, with every name it had", out)


def test_known_names():
    halves = [{"period": "2026-01-01..2026-05-31"}, {"period": "2026-06-01..2026-10-31"}]
    for what, lines, bars, want in (
            ("clearly the opposite, once", [("north", 4, 1, {}), ("south", -3, 1, {})], {}, "refuted: M2 says clearly the opposite"),
            ("nothing there, and nothing worth having could be hiding", [("north", 0.2, 0.5, {}), ("south", -0.1, 0.5, {})], {}, "refuted: looked for in 2 sets of cases (north, south): at the most +0.76, and less than 2 is not worth having"),
            ("nothing seen, but too few looks to say no", [("north", 0.5, 2, {}), ("south", 1, 2, {})], {}, "a guess: looked for in 2 sets of cases, and not seen; up to +3.6 is still possible"),
            ("true, and not worth having", [("north", 0.9, 0.2, {}), ("south", 1.1, 0.2, {})], {}, "refuted: it is there, seen in 2 sets of cases (north, south), but it is small: at the most +1.3, and less than 2 is not worth having"),
            ("seen once, and not the second time", [("north", 2.6, 1, {}), ("south", 0.2, 1, {})], {}, "a guess: seen in 1 of 2 sets of cases, and all of them together are no more than luck could make"),
            ("the same place on other days", [("north", 4, 1, halves[0]), ("north", 4, 1, halves[1])], {}, "supported: seen in 2 sets of cases (north 2026-01-01..2026-05-31, north 2026-06-01..2026-10-31); now it waits"),
            ("two places on the same days, when they move together", [("north", 4, 1, {}), ("south", 4, 1, {})], {"looked = 2": "looked = 2\nmove_together = true"}, "supported: seen in 1 set of cases (south); it takes 2"),
            ("and on other days they are two again", [("north", 4, 1, halves[0]), ("south", 4, 1, halves[1])], {"looked = 2": "looked = 2\nmove_together = true"}, "supported: seen in 2 sets of cases (north, south); now it waits"),
            ("a project without a drawer", [("north", 4, 1, {}), ("south", 4, 1, {})], {'"the same direction"': '""'}, "confirmed: seen in 2 sets of cases (north, south)")):
        page = BARS
        for old, new in bars.items():
            page = page.replace(old, new)
        _, known, number = parcels(page)
        said = [number(f"R{i}", kind, over, luck, **more) for i, (kind, over, luck, more) in enumerate(lines, 1)]
        code, out = known("finding", "rain makes parcels late", "--on", "M1,M2", by="archie")
        check(code == 0 and f"F1 is {want}" in out, what, [x[1] for x in said] + [out])
    _, known, number = parcels()
    number("R1", "north", 9, 1, cases=40)
    code, out = known("finding", "rain makes parcels late", "--on", "M1", by="archie")
    check("F1 is a guess: nothing that counts stands under it yet" in out and "40 cases, and it takes 100" in known("show", "F1")[1], "forty cases say nothing, however loud they are", out)
    number("R2", "south", 0.1, 0.3)
    code, out = known("finding", "snow makes parcels late", "--on", "M2", by="archie")
    check("F2 is a guess: looked for in 1 set of cases, and not seen; up to +0.7 is still possible" in out, "looked for once and not seen is no answer yet", out)


def test_known_chosen():
    d, known, number = parcels()
    number("R1", "north", 3)
    code, out = number("R1", "north", 5, step="tuned", version="from 4 mm")
    check("nobody has measured what the same choosing finds on shuffled cases" in out, "a number that was chosen by looking does not count yet", out)
    code, out = known("finding", "heavy rain makes parcels late", "--on", "M2", by="archie")
    check(code == 1 and "nothing can stand on M2" in out and "WAITS M2 was chosen by looking" in known("check")[1], "no sentence stands on it, and the morning check knows what it waits for", out)
    number("R2", "north", 1.5, step="shuffled")
    check("nothing can stand on M2" in known("finding", "heavy rain makes parcels late", "--on", "M2", by="archie")[1], "the shuffled cases of another round are of no use to it")
    number("R1", "north", 1.5, step="shuffled")
    check("M2   rain, north, tuned, from 4 mm: +3.50, 3.5 times luck" in known("show", "M2")[1], "what the same choosing finds where nothing is, is taken off", known("show", "M2")[1])
    code, out = known("change", "choose the limit by looking", "--before", "M1", "--after", "M2", by="archie")
    check("+0.50 this time. So far 1 time, better 1 time" in out and "- choose the limit by looking: 1 time, better 1 time, +0.50 on average. Once is no rule" in read(d, "ops/known/NOW.md"),
          "the page says whether a change has helped, and how often", out)
    number("R3", "south", 3)
    check("looked at different cases" in known("change", "another place", "--before", "M1", "--after", "M5", by="archie")[1], "two places are no before and after")
    number("R4", "south", 2.6, step="tuned", version="from 1 mm")
    number("R4", "south", -2, step="shuffled")
    check("tuned, from 1 mm: +2.60" in known("show", "M6")[1], "when the shuffled cases bring less than nothing, nothing is added", known("show", "M6")[1])
    known("finding", "rain makes parcels late", "--on", "M1,M2,M5,M6", by="archie")
    page = read(d, "ops/known/NOW.md")
    check("- north: rain, from 4 mm: +3.50" in page and "- south: rain: +3.00" in page and "- nothing that holds yet: abroad" in page and page.count("as late as all parcels") == 1,
          "the best of each place, after that was taken off, beside what it has to beat", page)


def test_known_book():
    d, known, number = parcels()
    number("R1", "north", 4)
    number("R2", "south", 4)
    known("finding", "rain makes parcels late", "--on", "M1,M2", by="archie")
    known("finding", "wet roads make parcels late", "--on", "M1", by="tidy")
    known("drawer", "F1", "yes", by="owner")
    number("R3", "abroad", 4, about="F1")
    known("drawer", "F1", "yes", by="owner")
    code, out = known("wrong", "M3", "counted twice", by="nitpick")
    check("F1 was confirmed and is supported now" in out and "(north, south); now it waits for the locked drawer" in out, "when one of three numbers was wrong, the drawer is asked again", out)
    known("drawer", "F1", "yes", by="owner")
    code, out = known("wrong", "M2", "the south was closed that week", by="nitpick")
    check("F1 was confirmed and is supported now: seen in 1 set of cases (north)" in out and "nothing can stand on M2" in known("more", "F2", "--on", "M2", by="archie")[1], "a wrong number takes down what stood on it", out)
    code, out = known("join", "F2", "--into", "F1", by="archie")
    check("F2 is joined into F1" in out and "F2 was joined into F1. Go on there" in known("more", "F2", "--next", "ask the drivers", by="archie")[1], "two sentences that say the same become one", out)
    book, page = "ops/known/BOOK.jsonl", BARS
    whole = read(d, book)
    for old, new, words, what in (("sure = 2.5", "sure = 1.5", "sure was 2.5 and is 1.5", "a bar that was made lower after the first try"), ("..2026-10-31", "..2026-12-31", "practice was '2026-01-01..2026-10-31'", "a drawer that has become smaller"),
                                  ("of the same week", "of the same day", "Another yardstick is another kind", "another yardstick"), ('"north", ', "", "has no such kind any more", "a kind that is gone")):
        put(d, "docs/KNOWN.toml", page.replace(old, new, 1))
        code, out = known("check")
        code2, out2 = number("R9", "abroad", 3)
        check(page.count(old) == 1 and code == 1 and words in out and code2 == 1 and words in out2 and read(d, book) == whole, f"{what} is seen, and no number goes in", out + out2)
    put(d, "docs/KNOWN.toml", page.replace("sure = 2.5", "sure = 4.5"))
    code, out = known("bars", "half of what we believed was luck", by="owner")
    check(code == 0 and "F1 was supported and is a guess now" in out and known("check")[0] == 0 and "there is nothing to say" in known("bars", "again", by="owner")[1], "with the owner's reason the new bar counts, for every number in the book", out)
    whole = read(d, book)
    for what, changed, words in (("a number that was made larger afterwards", whole.replace('"over": 4.0', '"over": 9.0', 1), "line 2 is not as it was written"),
                                 ("a line that was taken out", "".join(x for i, x in enumerate(whole.splitlines(True)) if i != 3), "line 4 is not as it was written"),
                                 ("an end that was cut off", "".join(whole.splitlines(True)[:-2]), "the end of ops/known/BOOK.jsonl is gone")):
        put(d, book, changed)
        code, out = known("check")
        code2, out2 = number("R9", "abroad", 3)
        check(changed != whole and code == 1 and out.startswith("FAIL") and words in out and code2 == 1 and read(d, book) == changed, f"{what} is seen, and nothing is added to it", out + out2)
    put(d, book, whole)
    now = read(d, "ops/known/NOW.md")
    put(d, "ops/known/NOW.md", now.replace("## On the way: supported\n- nothing yet", "## On the way: supported\n- F9 I am right. +9.00"))
    code, out = known("check")
    check(code == 0 and "NOTE  ops/known/NOW.md was not what the book says" in out and read(d, "ops/known/NOW.md") == now, "a page that somebody has written on is made again", out)
    # many at once: every line is there, once, and the marks hold
    for n in range(12):
        put(d, f"r{n}.txt", "over=3.5 luck=1 cases=200\n")
    ways = [subprocess.Popen([PY, "tools/known.py", "measured", "step=first", f"round=P{n}", "kind=abroad", "idea=many", "over=3.5", "luck=1", "cases=200", f"from=r{n}.txt", "--by", "doc", "--now", "2026-11-02T09:00:00Z"],
                             cwd=d, stdout=subprocess.DEVNULL) for n in range(12)]
    ends = [w.wait(timeout=60) for w in ways]
    code, out = known("check")
    check(ends == [0] * 12 and code == 0 and "15 measurements under 2 sentences" in out, "twelve numbers in the same second: every one is in the book", out)


def test_known_morning():
    d, known, number = parcels()
    number("R1", "north", 0.1)
    check(known("check", now="2026-11-03T08:00:00Z")[0] == 0, "a number may wait for its sentence until the next day")
    code, out = known("check", now="2026-11-03T10:00:00Z")
    check(code == 1 and "M1 (rain, north) stands under no sentence since 2026-11-02" in out and "Under no sentence yet: M1" in read(d, "ops/known/NOW.md"), "then somebody has to say what it means, above all when nothing came of it", out)
    known("finding", "rain makes parcels late", "--on", "M1", by="archie")
    name = "out_R1_north_first_rain___.txt"
    put(d, name, "over=0.1 luck=1 cases=200\nover=7 luck=1 cases=300\n")
    check(known("check")[0] == 0, "a file that has grown is no fault: the number still stands there")
    put(d, name, "over=0.3 luck=1 cases=200\n")
    code, out = known("check")
    check(code == 1 and "over=0.1 is no longer in it" in out, "a result that is another one now is a case", out)
    os.remove(os.path.join(d, name))
    code, out = known("check")
    check(code == 0 and f"NOTE  {name} is gone" in out, "and a result that nobody can open any more is said", out)
    code, out = known("ask", "Is it the rain or the dark?", "--about", "F1", "--test", "rain by day against rain by night", by="archie")
    known("take", "Q1", by="doc")
    check("doc is at it since 2026-11-02" in known("take", "Q1", by="sleuth")[1], "a question is taken once")
    code, out = known("check", now="2026-11-12T09:00:00Z")
    check(code == 1 and "Q1 was taken by doc on 2026-11-02 and has no answer" in out, "and whoever has taken it for a week is asked about it", out)
    number("R2", "north", 3, step="split", idea="dark")
    known("answer", "Q1", "--on", "M2", by="archie")
    code, out = known("show", "Q1")
    check("answered by M2" in out and "## Open questions\n- none" in read(d, "ops/known/NOW.md"), "a question is answered by a measurement", out)


def test_known_compare():
    d, known, number = parcels()
    for n in range(3):
        number(f"R{n}", "north", 5 + n)
        code, out = number(f"X{n}", "north", n, page="no")
        if n < 2:
            check("Nothing can be said yet" in known("compare")[1], f"{n + 1} rounds of each say nothing", known("compare")[1])
    check("made without the page" in known("finding", "rain makes parcels late", "--on", "M2", by="archie")[1] and "in 3 rounds" in read(d, "ops/known/NOW.md"), "a round without the page is there to compare, and for nothing else")
    code, out = known("compare")
    check("The page is +5.00 ahead" in out and "in 5 of 100 deals: the page helps" in out, "three above three: one deal in twenty would look like this", out)
    for n in range(4):
        number(f"R1{n}", "north", 1)
    check("that proves nothing yet" in known("compare")[1], "and when the lead shrinks, it says so", known("compare")[1])


def test_known_stalls():
    d = folder()
    shutil.copytree(os.path.join(SELLS, "stall"), d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    put(d, "tools/known.py", read(KIT, "tools/known.py"))
    put(d, "docs/KNOWN.toml", read(d, "KNOWN.toml"))
    play = [PY, os.path.join(SELLS, "play.py"), d]
    run([*play, "rounds"], STARTER)
    code, out = run([*play, "truth"], STARTER)
    check(code == 0 and re.findall(r"F\d (\w+)", out) == ["confirmed"] + ["refuted"] * 5, "at the umbrella stalls the true idea is confirmed, and the five others are thrown out", out)
    code, out = run([PY, os.path.join(SELLS, "play.py"), "towns", "8"], STARTER)
    lines = {x.split()[0]: x.split()[-3:] for x in out.splitlines()[1:] if x}
    check(code == 0 and lines["payday"] == ["0", "8", "0"] and int(lines["early_rain"][0]) >= 7, "in eight other towns too", out)


# ---------- who is in the crew, and why ----------
def who(d, *words, now="2027-01-10"):
    return run([PY, "tools/who.py", *words, "--now", now], d)


def change(d, name, old, new):
    text = read(d, name)
    assert text.count(old) >= 1, (name, old)
    put(d, name, text.replace(old, new, 1))


def test_who_page():
    d, code, out = new_project()
    half = __import__("datetime").date.today() + __import__("datetime").timedelta(days=182)
    check(set(re.findall(r"(?m)^goes = (\S+)", read(d, "crew/WHO.toml"))) == {str(half)}, "in a new project every agent is asked again in half a year", read(d, "crew/WHO.toml")[-900:])
    code, out = who(d, "check")
    check(code == 0 and "PASS 9 agents, 99 lines: 80 are kept by a program, 18 by you, and 1 by nothing" in out, "the crew of the kit has its eleven lines each, and something that keeps them", out)
    code, out = who(d)
    check(code == 0 and "archie" in out and out.count("none of the three reasons") == 2, "two of them are boxes with a name, and the page says so", out)
    code, out = who(d, "smallest")
    check("36 pairs, and 19 of them must stay apart" in out and "The smallest crew for these jobs has 5" in out and "speaks for maestro, archie" in out, "it says how few would do", out)
    page, roles, settings = (read(d, x) for x in ("crew/WHO.toml", ".claude/agents/tally.md", "team.toml"))
    for name, old, new_, words, what in (
            ("crew/WHO.toml", 'looked_at_by = ["You, every morning", "you"]', 'looked_at_by = ["You, every morning", ""]', "nothing keeps it", "a line that nothing keeps is found"),
            ("crew/WHO.toml", '"tools/recount.py"]', '"tools/recounter.py"]', "tools/recounter.py is to keep it, and that is not here", "so is a keeper that is not here"),
            ("crew/WHO.toml", '"tools/recount.py"]', '"good will"]', "that is no program, no agent and not you", "good will is no keeper"),
            ("crew/WHO.toml", 'wakes = ["Its mail, or you"', 'wakes = [""', "doc: What wakes it?", "an agent that nothing wakes is found"),
            ("crew/WHO.toml", 'job = "do the work"\nfor', 'job = ["do the work", "count it again"]\nfor', 'doc has "do the work" and "count it again" in one hand: fresh eyes', "two jobs that must stay apart cannot be in one hand"),
            ("crew/WHO.toml", '"file the lessons" =', '"feed the cat" = ""\n"file the lessons" =', 'nobody does the job "feed the cat"', "a job that nobody does is found"),
            ("crew/WHO.toml", 'may_use = ["WebSearch, WebFetch, Read, Write"', 'may_use = ["WebSearch, Read"', "scout: may_use says WebSearch, Read, and its own file says", "the page cannot promise less than the agent has"),
            (".claude/agents/tally.md", "tools: Read, Grep, Glob, Bash, Write\n", "", "That does not mean no tools. It means all of them", "an agent without a line about tools has all of them, and that is said"),
            (".claude/agents/tally.md", "You are Tally,", "You are Tally, a brilliant expert,", "praises it", "praise is crossed out"),
            ("team.toml", 'scout = ["notes/scout/*"]', 'scout = ["notes/*"]', "scout: writes says notes/scout/*, and team.toml [crew.writes] says notes/*", "nor less than the list at the door lets it write")):
        change(d, name, old, new_)
        code, out = who(d, "check")
        check(code == 1 and words in out and out.count("FAIL") == 1, what, out)
        for back, text in (("crew/WHO.toml", page), (".claude/agents/tally.md", roles), ("team.toml", settings)):
            put(d, back, text)
    put(d, ".claude/agents/helper.md", "---\nname: helper\ntools: Read\n---\nYou help.\n")
    code, out = who(d, "check")
    check(code == 1 and "helper.md is here, and nobody has said what it is for" in out, "an agent that nobody has described is found", out)
    os.remove(os.path.join(d, ".claude", "agents", "helper.md"))
    code, out = who(d, "check", now=str(half))
    check(code == 1 and out.count("What is it for? Write a new day, or let it go") == 9, "when the half year is over it asks", out)


def test_who_copies():
    """The same agent more than once, because the work cannot wait. Pages that are copied by hand go wrong in small ways."""
    d, _, _ = new_project()
    page, roles = read(d, "crew/WHO.toml"), read(d, ".claude/agents/caretaker.md")
    put(d, "crew/WHO.toml", page.replace("[agent.caretaker]\n", '[agent.caretaker]\ncopies = ["caretaker2", "caretaker3"]\n', 1))
    code, out = who(d, "check")
    check(code == 1 and out.count("it is to be a copy of caretaker, and there is no") == 2, "a copy needs a page", out)
    change(d, "team.toml", 'caretaker = ["ops/incidents/*", "ops/caretaker/*"]', 'caretaker = ["ops/incidents/*", "ops/caretaker/*"]\ncaretaker2 = ["ops/incidents/*", "ops/caretaker2/*"]\n'
           'caretaker3 = ["ops/incidents/*", "ops/caretaker3/*", ".claude/agent-memory/caretaker/*"]')
    for n in "23":
        put(d, f".claude/agents/caretaker{n}.md", roles.replace("name: caretaker\n", f"name: caretaker{n}\n").replace("You are ", f"You are number {n}. You are ", 1) + f"\nYour own folder is ops/caretaker{n}/.\n")
    code, out = who(d, "check")
    check(code == 0 and "PASS 9 agents and 2 copies, 99 lines" in out, "two copies: another name, another folder, a shared notebook, and nothing else of their own", out)
    check("the same again:" in who(d)[1] and "caretaker2, caretaker3: the same page" in who(d, "caretaker")[1], "and the page says that they are there")
    good = {f: read(d, f) for f in ("team.toml", ".claude/agents/caretaker.md", ".claude/agents/caretaker2.md", ".claude/agents/caretaker3.md")}
    for name, old, new_, words, many, what in (
            (".claude/agents/caretaker3.md", "Your own folder is ops/caretaker3/.", "Take only what is CARETAKER 2's.", "caretaker3.md speaks of caretaker2, and that is somebody else", 1, "a name that was forgotten in the copy is found"),
            (".claude/agents/caretaker2.md", "Read, Grep", "Edit, Read, Grep", "caretaker2: it is a copy of caretaker, and has other tools", 1, "so is a tool that only the copy has"),
            (".claude/agents/caretaker.md", "\n---\n", "\n---\nNever at night.\n", "This is missing: Never at night.", 2, "a rule that only the first one was given is missing twice"),
            ("team.toml", 'caretaker2 = ["ops/incidents/*", ', 'caretaker2 = ["tools/*", ', "caretaker2: it is a copy of caretaker, and team.toml [crew.writes] lets it write something else: tools/*", 1, "a copy may write what the first one may write")):
        change(d, name, old, new_)
        code, out = who(d, "check")
        check(code == 1 and words in out and out.count("FAIL") == many, what, out)
        put(d, name, good[name])
    put(d, ".claude/agents/caretaker4.md", good[".claude/agents/caretaker3.md"])
    code, out = who(d, "check")
    check(code == 1 and "caretaker4.md is here, and nobody has said what it is for" in out, "a fourth one that nobody has written down is found", out)


def test_who_smallest():
    """The nine jobs of the book, whose answer was found by trying all 21,147 ways."""
    d = folder()
    put(d, "tools/who.py", read(KIT, "tools/who.py"))
    jobs = ["Doc", "Tally", "Nitpick", "Baker", "Scribe", "Scout", "Tidy", "Archie", "Maestro"]
    apart = [("Scout", jobs, "other keys"), ("Tidy", [j for j in jobs if j != "Scout"], "other keys"), ("Scribe", [j for j in jobs if j not in ("Scout", "Tidy")], "at the same time"),
             ("Doc", ["Tally", "Nitpick", "Baker"], "fresh eyes"), ("Baker", ["Tally"], "fresh eyes")]
    for gone, pairs, size, ways in ((), 25, 6, 18), (("Scribe", "Baker", "Tidy"), 7, 3, 4):
        have = [j for j in jobs if j not in gone]
        put(d, "crew/WHO.toml", "[jobs]\n" + "".join(f'{j} = ""\n' for j in have) + "".join(
            f'[[apart]]\njob = "{a}"\nfrom = {json.dumps([b for b in others if b in have])}\nwhy = "{why}"\n' for a, others, why in apart if a in have))
        code, out = who(d, "smallest")
        check(code == 0 and f"and {pairs} of them must stay apart" in out and f"has {size}. There are {ways} ways" in out, f"the book's {len(have)} jobs need {size}, in {ways} ways", out)


def test_who_leaves():
    d, _, _ = new_project()
    page = read(d, "crew/WHO.toml")
    i = page.index("[agent.archie]")
    page = page[:i] + page[page.index("[agent.tidy]"):]
    page = "\n".join(x for x in page.split("\n") if not x.startswith('"file the lessons"'))
    put(d, "crew/WHO.toml", page + "\n[gone.archie]\nsince = 2027-01-05\nwhy = \"a box does the same\"\n")
    code, out = who(d, "check")
    for words, what in (("archie has left, and .claude/agents/archie.md still has a key for it", "its file is still there"), ("archie has left, and crew.writes.archie still has a key for it", "it may still write"),
                        ("inbox.members still has a key for it", "it can still be woken"), ("where is its page now?", "its page has to be kept")):
        check(code == 1 and words in out, f"an agent that has left: {what}, and that is found", out)
    put(d, "crew/gone/archie.md", read(d, ".claude/agents/archie.md"))
    os.remove(os.path.join(d, ".claude", "agents", "archie.md"))
    put(d, "team.toml", "\n".join(x for x in read(d, "team.toml").replace(', "archie"', "").split("\n") if not x.startswith("archie = ")))
    put(d, "crew/WHO.toml", read(d, "crew/WHO.toml") + 'page = "crew/gone/archie.md"\n')
    code, out = who(d, "check")
    check(code == 0 and "PASS 8 agents" in out, "with its keys back and its page kept, it has left", out)
    code, out = who(d, "check", now="2027-01-19")
    check(code == 1 and "Did anybody miss it?" in out, "after two weeks it asks whether anybody missed it", out)


def test_who_new():
    d, _, _ = new_project()
    add = '\n[jobs]\n"read the letters" = ""\n'
    put(d, "crew/WHO.toml", read(d, "crew/WHO.toml").replace("[jobs]\n", add.lstrip("\n"), 1) + '\n[agent.reader]\nstate = "new"\njob = "read the letters"\n')
    more = [("Begin with a night", 'began_with = "On 3 March half of the letters lay in another folder"\n', {}),
            ("Go down the list", "", {"apart": '[[apart]]\njob = "read the letters"\nfrom = ["do the work"]\nwhy = "other keys"\nbecause = "strangers write them"\n\n'}),
            ('write "never" first', 'for = ["Reads the letters", "you"]\nnever = ["The money", ".claude/hooks/guard_paths.py"]\n', {"role": "---\nname: reader\ntools: Read\n---\nYou read the letters.\n"}),
            ("Build what keeps each line", "".join(f'{k} = ["x", "you"]\n' for k in ("wakes", "sees", "writes", "decides_alone", "stops", "looked_at_by")) + 'may_use = ["Read", "tools/start_agent.sh"]\n', {}),
            ("Let it sit an exam", 'exam = "work/exam/REPORT.md"\n', {"exam": "7 of 7\n"}),
            ("Let it work beside the old way", "beside_since = 2027-01-03\n", {}),
            ("Write a date beside its name", "goes = 2027-07-01\n", {})]
    code, out = who(d, "new", "reader")
    check(code == 1 and out.count("✓") == 0 and "began_with" in out, "an agent that is being made begins with a night on which something went wrong", out)
    check(who(d, "check")[0] == 0, "while it is being made, the page is not wrong", who(d, "check")[1])
    for n, (step, lines, files) in enumerate(more, 1):
        page = read(d, "crew/WHO.toml")
        put(d, "crew/WHO.toml", (page.replace("[[apart]]", files["apart"] + "[[apart]]", 1) if "apart" in files else page) + lines)
        if "role" in files:
            put(d, ".claude/agents/reader.md", files["role"])
        if "exam" in files:
            put(d, "work/exam/REPORT.md", files["exam"])
        code, out = who(d, "new", "reader")
        check(out.count("✓") == n and re.search(rf"(?m)^✓ .*{re.escape(step)}", out) and code == (0 if n == 7 else 1), f"step {n} of 7: {step}", out)
    code, out = who(d, "new", "reader", now="2027-01-09")
    check(code == 1 and "It ends on 2027-01-10" in out, "six days beside the old way are not a week", out)
    code, out = who(d, "check")
    check(code == 1 and "reader: all seven steps are done" in out, "then it asks you to take it into the crew", out)
    change(d, "crew/WHO.toml", 'state = "new"\njob', "job")
    code, out = who(d, "check")
    check(code == 0 and "PASS 10 agents" in out, "and it is one of them", out)


def test_who_design():
    d, code, out = new_project("--design", os.path.join(FLOWERS, "TEAM_DESIGN.md"), "--brief", os.path.join(FLOWERS, "BRIEF.md"))
    code, out = who(d, "check")
    check(code == 1 and out.count("FAIL") == 10 and all(f"{a}: What wakes it?" in out for a in ("order_taker", "stall_planner")) and "FAIL tally" not in out,
          "a design is on the page, and what it did not say is asked for", out)
    page = read(d, "crew/WHO.toml")
    check("[agent.doc]" not in page and "scout" not in page and '"Order Taker" = ' in page and page.index("[agent.order_taker]") < page.index("# ---------- 4."),
          "those who are not kept have left the page, and the new ones stand in their place", page)
    check("What only you know about your agents" in read(d, "docs/OWNER_TODO.md"), "and it stands on the owner's list")
    for a, b in (('wakes = ["", ""]', 'wakes = ["Its mail", "tools/inbox.py"]'), ('decides_alone = ["", ""]', 'decides_alone = ["Nothing", "you"]'), ('", ""]', '", "a wish"]')):
        page = page.replace(a, b)
    put(d, "crew/WHO.toml", page)
    code, out = who(d, "check")
    check(code == 0 and "PASS 5 agents" in out and "6 by nothing: those are wishes" in out, "with your answers it is whole, and the wishes are counted", out)


# ---------- every door, for each agent (tools/knock.py; book chapter 22) ----------
def house():
    """A new project whose list of doors names two agents instead of eight: the same doors, and a quarter of the knocks."""
    d, _, _ = new_project()
    put(d, "docs/DOORS.toml", read(d, "docs/DOORS.toml").replace('who = "agents"', 'who = ["doc", "tally"]').replace('who = "everybody"', 'who = ["doc", "you"]'))
    return d


def knock(d, *words):
    return run([PY, "tools/knock.py", *words], d)


def test_knock_whole():
    """The page as it comes with the kit, with every agent: all doors are right, and no lock is one at which nobody knocks."""
    d, _, _ = new_project()
    before = sorted(os.path.join(a, f) for a, _, files in os.walk(d) for f in files)
    code, out = knock(d, "break")
    check(code == 0 and ", 0 at which nobody knocks" in out, "every lock of the kit has a door that tries it", out)
    for words in ("guard_paths.py is not asked any more", "guard_paths.py says yes to everything", "guard_paths.py says no to everything", "guard_paths.py falls over",
                  "the fence: enabled is false", "the fence: allowUnsandboxedCommands is true", "the rule Read(/data/hidden/**) is gone", "the rule Edit(/tools/**) is gone"):
        check(re.search(r"noticed +" + re.escape(words), out), f"on paper: {words}, and it is noticed", out)
    check(before == sorted(os.path.join(a, f) for a, _, files in os.walk(d) for f in files), "nothing in the project was touched, not even the list of refusals")


def test_knock_faults():
    """The same for real: a lock is taken off in the project itself, and the round finds it."""
    d = house()
    code, out = knock(d)
    check(code == 0 and "PASS: every door is as the page wants it" in out and "3 agents and you" in out, "a sound house", out)
    check("known to be open in the shell for 2 of them. Behind it: the record of the run" in out, "a door that is open, and you know it, is said aloud", out)
    guard, settings, team = ".claude/hooks/guard_paths.py", ".claude/settings.json", "team.toml"
    good = {f: read(d, f) for f in (guard, settings, team, "docs/DOORS.toml")}
    half = lambda t: re.sub(r',\s*"onFailure": "block"', "", t)  # noqa: E731
    broken = "#!/usr/bin/env python3\nraise RuntimeError('ill')\n"
    for what, name, content, words in (
            ("a guard that lets everything through when it falls over is half a lock", settings, half(good[settings]), "guard_paths.py is half a lock: when it falls over the door is open"),
            ("a guard that has fallen over, and lets everything through", None, None, "Only rule"),
            ("a guard that has fallen over, and shuts everything", guard, broken, "doc: AGENTS.md. It has to be open, and guard says no"),
            ("a guard that is gone", guard, None, "guard says no: its program is not there"),
            ("a guard that says yes to everything", guard, "#!/usr/bin/env python3\n", "scout: data/orders.csv (file tools, Read). Nobody says no"),
            ("a door that is known to be open in the shell, and is open for the file tools too", guard, "#!/usr/bin/env python3\n",
             "WRONG  somebody else's notebook\n         doc: .claude/agent-memory/maestro/MEMORY.md (file tools, Write). Nobody says no"),
            ("a rule that is gone", settings, good[settings].replace('"Edit(/tools/**)",', ""), "doc: tools/knock.py (file tools, Write). Only guard"),
            ("a fence that is off", settings, good[settings].replace('"enabled": true', '"enabled": false'), "doc: echo x > AGENTS.md (shell, Bash). Nobody says no"),
            ("an agent that is given a place of the owner's", team, good[team].replace('doc = ["work/*"]', 'doc = ["work/*", "docs/numbers/*"]'), "doc: docs/numbers/x.md. It has to be open, and guard says no")):
        if name is None:
            put(d, guard, broken, executable=True)
            put(d, settings, half(good[settings]))
        elif content is None:
            os.remove(os.path.join(d, name))
        else:
            put(d, name, content, executable=name == guard)
        code, out = knock(d)
        check(code == 1 and words in out and "FAIL: " in out and (name is not None or "It has to be open" not in out), what, out)
        for f, text in good.items():
            put(d, f, text, executable=f == guard)
    check('Write "onFailure": "block" beside its command' not in knock(d)[1], "and with all of it put back, nothing is said about half a lock")


def test_knock_one():
    d = house()
    code, out = knock(d, "doc")
    check(code == 0 and "guard: guard_paths.py; rule: Edit(/team.toml)" in out and "in its words: BLOCKED by the project's guard: doc may not change team.toml" in out,
          "who said no, and in which words", out)
    check("fence: ./AGENTS.md" in out and "fence: no line to the internet" in out and "yes Write work/x.md" in out, "the fence, and the door that is open", out)
    code, out = knock(d, "nobody")
    check(code == 2 and "nobody here is called nobody. There are: doc" in out, "a name that is not here", out)
    page = read(d, "docs/DOORS.toml")
    for what, new_, words in (("a word that nobody knows", page.replace("locks = 2", "lock = 2", 1), "nobody knows the word lock"),
                              ("a page without an open door", page.split("# ---------- and what has to be open")[0], "at least one [[shut]] and one [[open]]"),
                              ("a door with nothing to try", page + '\n[[shut]]\nwhat = "the cellar"\n', "it needs what, and one of read, write or run")):
        put(d, "docs/DOORS.toml", new_)
        code, out = knock(d)
        check(code == 2 and words in out, f"{what} is an error, not a door left out", out)
    os.remove(os.path.join(d, "docs", "DOORS.toml"))
    code, out = knock(d)
    check(code == 2 and "docs/DOORS.toml is not there" in out, "no page: it says where to get one", out)


def test_knock_rules():
    """How a line in the settings is read: what it covers, and what it does not."""
    d = house()
    asked = """import sys
sys.path.insert(0, 'tools')
import knock
path = [(r, f) for r, f, want in (
    ('/tools/**', 'tools/a/b.py', 1), ('/tools/**', 'toolset/b.py', 0), ('/work/*/PLAN.json', 'work/a/PLAN.json', 1), ('/work/*/PLAN.json', 'work/a/b/PLAN.json', 0),
    ('.env', 'deep/down/.env', 1), ('/.env', 'deep/.env', 0), ('/work/*/records', 'work/a/records/x/y', 1), ('//etc/**', '/etc/hosts', 1), ('//etc/**', 'etc/hosts', 0),
    ('/data/**', '../data/x', 0), ('*.key', 'a/b.key', 1), ('/a/**/z', 'a/b/c/z', 1), ('/a/**/z', 'a/z', 1)) if knock.path_rule(r, f) != bool(want)]
word = [(r, c) for r, c, want in (
    ('curl *', 'curl x', 1), ('curl *', 'curl', 1), ('curl *', 'curly x', 0), ('git push *', 'cd a && git push origin', 1), ('git push *', 'git pull', 0),
    ('python3 tools/alone.py sign', 'python3 tools/alone.py sign x', 0), ('python3 tools/alone.py sign *', 'python3  tools/alone.py   sign x', 1),
    ('rm *', 'ls | rm x', 1), ('* install', 'npm install', 1)) if knock.command_rule(r, c) != bool(want)]
tool = [(m, t) for m, t, want in (('', 'Bash', 1), ('*', 'Read', 1), ('Edit|Write', 'Write', 1), ('Edit|Write', 'NotebookEdit', 0), ('Edit.*', 'NotebookEdit', 1), ('Bash', 'Read', 0))
        if knock.asked(m, t) != bool(want)]
print(path, word, tool, knock.rule_covers('Edit(/a/**)', 'Write', 'a/b'), knock.rule_covers('Read(/a/**)', 'Write', 'a/b'), knock.rule_covers('Edit(/a/**)', 'Read', 'a/b'),
      knock.rule_covers('Bash', 'Bash', 'ls'))
"""
    code, out = run([PY, "-c", asked], d)
    check(code == 0 and out.strip() == "[] [] [] True True False True", "28 lines and what they cover, as Claude Code reads them", out)
    # a guard can also answer in words. This one says no to everything, and it is asked about one file only
    put(d, ".claude/hooks/polite.py", "#!/usr/bin/env python3\nimport json, sys\nif json.load(sys.stdin):\n"
        "    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny', 'permissionDecisionReason': 'rather not'}}))\n", executable=True)
    s = json.loads(read(d, ".claude/settings.json"))
    s["hooks"]["PreToolUse"] = [{"matcher": "^(Write|Edit)$", "hooks": [{"type": "command", "command": PY, "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/polite.py"], "if": "Edit(/team.toml)",
                                                                            "onFailure": "block"}]}]
    put(d, ".claude/settings.json", json.dumps(s))
    put(d, "docs/DOORS.toml", '[[shut]]\nwhat = "the settings"\nwho = ["doc"]\nwrite = ["team.toml"]\nlocks = 2\n[[open]]\nwhat = "work"\nwho = ["doc"]\nwrite = ["work/x.md"]\n')
    code, out = knock(d, "doc")
    check("guard: polite.py; rule: Edit(/team.toml)" in out and "in its words: rather not" in out and knock(d)[0] == 0, "a guard that answers in words, with a start of its own", out)
    code, out = knock(d, "break")
    said = {line[25:]: line[:25].strip() for line in out.splitlines() if line.startswith("  ")}
    check(code == 1 and [said.get(x) for x in ("the rule Edit(/team.toml) is gone", "the rule Edit(/tools/**) is gone", "the fence no longer names ./tools (denyWrite)",
                                               "the fence no longer names ./team.toml (denyWrite)")] == ["noticed", "NOBODY KNOCKS THERE", "NOBODY KNOCKS THERE", "another lock holds it"],
          "a page with one door: the lock on it is missed, and all the others are locks at which nobody knocks", out)


# ---------- the big button ----------
SLEEPS = "import time\ntime.sleep(90)\n"
DEAF = "import signal, time\nsignal.signal(signal.SIGTERM, signal.SIG_IGN)\nopen('ready', 'w').close()\ntime.sleep(90)\n"
FAST = "look_on = 0.6\n"
STAND = '[[still]]\nwhat = "{0}"\nwords = "{1}"\nseconds = 3\nby_hand = "the plug of {0}"\n'


def desk(page, **programs):
    """A project with nothing but the button, its page, and small programs of its own."""
    d = os.path.join(os.path.realpath(folder()), "desk")
    put(d, "tools/big_button.py", read(KIT, "tools/big_button.py"))
    put(d, "docs/BUTTON.toml", page)
    for name, text in programs.items():
        put(d, name + ".py", text)
    return d


def begin(d, *command, **more):
    return subprocess.Popen([PY if c == "python3" else c for c in command], cwd=d, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **more)


def button(d, *words, **more):
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "SANDBOX_RUNTIME")}
    return subprocess.Popen([PY, "tools/big_button.py", *words], cwd=d, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env, **more)


def answer(p):
    said = p.communicate(timeout=90)[0]
    return p.returncode, said


def lives(p):
    return p.poll() is None


def test_button_press():
    """Twenty projects at once. In each of them something runs, somebody presses, and then we look ourselves."""
    here, started = {}, []

    def case(name, page, *commands, where=None, **programs):
        d = desk(FAST + page, **programs)
        here[name] = [d, [begin(where or d, *c) for c in commands]]
        started.extend(here[name][1])
        return d
    elsewhere = os.path.realpath(folder())
    put(elsewhere, "letters.py", SLEEPS)
    put(elsewhere, "far_away.py", SLEEPS)
    case("plain", STAND.format("letters", "letters.py"), ["python3", "letters.py"], letters=SLEEPS)
    case("deaf", STAND.format("letters", "letters.py"), ["python3", "letters.py"], letters=DEAF)
    case("elsewhere", STAND.format("letters", "letters.py"), ["python3", "letters.py"], where=elsewhere)
    case("anywhere", STAND.format("letters", "far_away.py") + "anywhere = true\n", ["python3", "far_away.py"], where=elsewhere)
    case("talks", STAND.format("letters", "letters.py") + '[[goes_on]]\nwhat = "a nap"\nwords = "sleep 91"\nbecause = "it only sleeps"\n', ["sh", "-c", "sleep 91; echo letters.py"])
    case("name", '[[still]]\nwhat = "letters"\nprogram = "letters"\nby_hand = "x"\n', ["python3", "-B", "letters.py"], ["python3", "read_letters.py", "letters"], letters=SLEEPS, read_letters=SLEEPS)
    case("stranger", STAND.format("letters", "shop.py"), ["python3", "nobody_knows_me.py"], ["sh", "nor_me.py"], nobody_knows_me=SLEEPS, nor_me="sleep 93; echo\n")
    child = "import subprocess, sys\nsubprocess.run([sys.executable, 'child.py'])\n"
    on = '[[goes_on]]\nwhat = "the recorder"\nwords = "child.py"\nbecause = "it only writes down"\n'
    case("child", STAND.format("the parent", "parent.py") + on, ["python3", "parent.py"], parent=child, child=SLEEPS)
    late = "import signal, subprocess, sys, threading, time\nborn = lambda: subprocess.Popen([sys.executable, 'small.py'])\n"
    case("late child", STAND.format("the parent", "parent.py"), ["python3", "parent.py"], small=SLEEPS,
         parent=late + "signal.signal(signal.SIGTERM, lambda *_: threading.Timer(0.8, born).start())\nwhile True:\n    time.sleep(0.1)\n")
    case("both", STAND.format("letters", "letters.py") + on.replace("child.py", "letters.py"), ["python3", "letters.py"], letters=SLEEPS)
    case("down", STAND.format("the parent", "parent.py") + on, ["python3", "parent.py"], parent=child, child="import os, time\nup = os.getppid()\nwhile os.getppid() == up:\n    time.sleep(0.05)\n")
    case("says no", STAND.format("orders", "orders.py") + 'stands = ["python3", "look.py"]\n', look="print('2 orders are open')\nraise SystemExit(1)\n")
    case("says nothing", STAND.format("orders", "orders.py").replace("seconds = 3", "seconds = 1") + 'stands = ["python3", "look.py"]\n', look=SLEEPS)
    d = case("writes", STAND.format("orders", "orders.py") + 'quiet = "out/*.txt"\n')
    put(d, "out/a.txt", "")
    started.append(begin(elsewhere, "python3", "-c", f"import time\nfor _ in range(300):\n    open({d!r} + '/out/a.txt', 'a').write('x')\n    time.sleep(0.2)\n"))
    d = case("no room", STAND.format("letters", "letters.py"), ["python3", "letters.py"], letters=SLEEPS)
    put(d, "ops", "somebody has put a file here")
    service = "import os, time\nwhile not os.path.exists('enough'):\n    time.sleep(0.05)\n"
    case("own stop", STAND.format("a service", "service.py") + 'stop = ["python3", "stop.py"]\n', ["python3", "service.py"], service=service, stop="open('enough', 'w').close()\n")
    case("bad stop", STAND.format("a service", "service.py") + 'stop = ["python3", "stop.py"]\n', ["python3", "service.py"], service=service, stop="raise SystemExit(3)\n")
    again = "import subprocess, sys, time\nfor _ in range(200):\n    subprocess.run([sys.executable, 'tick.py'])\n    time.sleep(0.3)\n"
    for name, more, naps in (("comes back", "", 5), ("by the clock", "by_the_clock = true\n", 0.2)):      # 5: a slow computer has to see it, too
        d = case(name, STAND.format("the tick", "tick.py") + more, tick=f"import time\ntime.sleep({naps})\n")
        started.append(begin(d, "python3", "-c", again))
        put(d, "docs/BUTTON.toml", read(d, "docs/BUTTON.toml") + f'[[goes_on]]\nwhat = "the clock"\nwords = " -c import subprocess"\nbecause = "it is this computer\'s own"\n')
    if os.getuid() == 0:                                                  # only then can we start a program that belongs to somebody else
        case("not yours", STAND.format("letters", "sleep 92"), ["setpriv", "--reuid=65534", "--clear-groups", "sleep", "92"])
    for _ in range(100):                                                  # until the deaf one has shut its ears
        if os.path.exists(os.path.join(here["deaf"][0], "ready")):
            break
        time.sleep(0.05)
    time.sleep(0.6)
    from_inside = ("import os, signal, subprocess, sys\ndef told(*_):\n    with open('told', 'w') as fh:\n        fh.write(f\"written down: {os.path.exists('ops/button/PRESSED.tsv')}\")\n    os._exit(0)\n"
                   "signal.signal(signal.SIGTERM, told)\nsubprocess.run([sys.executable, 'tools/big_button.py', 'press', 'from inside'], capture_output=True)\nopen('after', 'w').close()\n")
    d = desk(FAST + STAND.format("the one who presses", "agent.py"), agent=from_inside)
    inside = begin(d, "python3", "agent.py")
    pressing = {name: button(what[0], "press", "a test") for name, what in here.items()}
    got = {name: answer(p) for name, p in pressing.items()}
    try:
        def right(name, code, *words, dead=(), alive=()):
            said, runs = got[name], here[name][1]
            return said[0] == code and all(w in said[1] for w in words) and not any(lives(runs[i]) for i in dead) and all(lives(runs[i]) for i in alive)
        check(right("plain", 0, "stands still    letters: after 0.", "Everything stands still", dead=[0]) and "pressed by" in read(here["plain"][0], "ops/HALT")
              and read(here["plain"][0], "ops/button/PRESSED.tsv").splitlines()[1].split("\t")[4] == "yes", "a program is stopped, the file ops/HALT lies there, and the press is written down", got["plain"])
        check(right("deaf", 0, "by force", dead=[0]), "one that does not listen is ended by force", got["deaf"])
        check(right("elsewhere", 0, "letters: did not run", alive=[0]), "the same program of another project is none of our business", got["elsewhere"])
        check(right("anywhere", 0, "Everything stands still", dead=[0]), "unless the page says anywhere", got["anywhere"])
        check(right("talks", 0, "letters: did not run", "goes on         a nap", alive=[0]), "a shell whose text only speaks of the program is left alone", got["talks"])
        check(right("name", 1, "NOT ON THE PAGE", "read_letters.py", dead=[0], alive=[1]), "the name of a program is its whole name, and no word in its line", got["name"])
        check(right("stranger", 1, "NOT everything stands still", "NOT ON THE PAGE", "nobody_knows_me.py", "sh nor_me.py", alive=[0, 1])
              and read(here["stranger"][0], "ops/button/PRESSED.tsv").splitlines()[1].split("\t")[4] == "no", "what stands on no list is left alone, and named, and the list says no", got["stranger"])
        check(right("child", 0, "goes on         the recorder: it only writes down", dead=[0]), "what may go on goes on, also when the one who started it is stopped", got["child"])
        check(right("down", 1, "WENT DOWN TOO   the recorder"), "when it goes down with the others, it is said", got["down"])
        check(right("late child", 0, "by force", dead=[0]), "what a program starts itself, before it is ended, is no coming back", got["late child"])
        check(right("both", 1, "stands still    letters", dead=[0]), "what stands on both lists is stopped", got["both"])
        check(right("says no", 1, "STILL MOVES     orders", "says no: 2 orders are open", "by hand: the plug of orders"), "a thing that says itself that it still moves is believed", got["says no"])
        check(right("says nothing", 1, "STILL MOVES     orders", "gives no answer"), "and one that gives no answer does not stand still", got["says nothing"])
        check(right("writes", 1, "out/a.txt is still being written"), "a file that somebody still writes in", got["writes"])
        check(right("no room", 1, "NOT WRITTEN     ops/HALT", "stands still    letters", dead=[0]), "when the file cannot be written, the programs are stopped all the same", got["no room"])
        check(right("own stop", 0, "stands still    a service", dead=[0]), "a thing with a stop command of its own", got["own stop"])
        check(right("bad stop", 1, "its own stop command did not work (exit 3): it can come back", dead=[0]), "and one whose own stop command fails", got["bad stop"])
        check(right("comes back", 1, "comes back: somebody has started it again"), "what somebody starts again is noticed", got["comes back"])
        check(right("by the clock", 0, "stands still    the tick"), "what this computer's clock starts, and what ends at once by itself, is no coming back", got["by the clock"])
        if os.getuid() == 0:
            check(right("not yours", 1, "belongs to somebody else on this computer", alive=[0]), "a program of somebody else", got["not yours"])
        inside.wait(timeout=60)
        last = read(d, "ops/button/PRESSED.tsv").splitlines()[-1].split("\t")
        check(last[3:5] == ["from inside", "yes"] and read(d, "told") == "written down: True" and not os.path.exists(os.path.join(d, "after")),
              "whoever presses is stopped too, last of all, when everything is written down", last)
    finally:
        for p in started + [inside]:
            if lives(p):
                p.kill()
            p.wait()
        subprocess.run(["pkill", "-f", os.path.basename(os.path.dirname(here["child"][0])) + "|sleep 9[13]"], check=False)


def test_button_stall():
    code, out = run([PY, os.path.join(STARTER, "examples", "big_button", "play.py")], STARTER)
    first, _, second = out.partition("Then once more:")
    check(code == 0 and all(x in first for x in ("price: after", "by force", "the newsletter: comes back", "stall.py waker", "stall.py radio", 'be told to stop: "Stopped."'.replace("be", "was")))
          and "Everything stands still." in second and "goes on         the thermometer" in second, "the flower stall: the first press finds what the page forgot, the second one stops everything", out)
    more = int(re.search(r"After that it wrote (\d+) more", first)[1])
    check(1 <= more <= 9, 'the agent that wrote "Stopped." went on writing until it was ended', more)


def test_button_page():
    good = STAND.format("letters", "letters.py")
    for what, page, words in (("an empty page", "", "this button stops nothing"), ("no way by hand", good.replace('by_hand = "the plug of letters"', 'by_hand = ""'), "by_hand is empty: where do you go"),
                              ("a word that nobody knows", good + "second = 3\n", "nobody knows the word second"), ("one at the top", "coppies = []\n" + good, "nobody knows the word coppies"),
                              ("a word that fits everything", good.replace('"letters.py"', '"python3"'), "too short or too wide"), ("one of three letters", good.replace('"letters.py"', '"let"'), "too short or too wide"),
                              ("nothing to see it by", good.replace('words = "letters.py"\n', ""), "how would anybody see it?"), ("a stop that is no command", good + 'stop = "kill it"\n', "stop is a command, as a list of words"),
                              ("a time that is no time", good.replace("seconds = 3", 'seconds = "long"'), "seconds is a number"), ("the same thing twice", good + good, '"letters" stands there twice'),
                              ("what goes on, without a reason", good + '[[goes_on]]\nwhat = "radio"\nwords = "radio.py"\n', "because is empty: why may it go on?"), ("no toml at all", "[[still]\n", "cannot be read")):
        code, out = answer(button(desk(page), "check"))
        check(code == 1 and words in out, f"the page: {what}", out)
    code, out = answer(button(desk(good), "check"))
    check(code == 0 and "PASS  1 things to stop" in out and "never pressed" in out, "a page that is whole", out)
    code, out = answer(button(desk(good), "press"))
    check(code == 2 and "usage:" in out, "nobody presses without a reason", out)
    d, box = desk(good), folder()
    put(box, "ps", "#!/bin/sh\necho '1 0 0 S init'\n", executable=True)
    code, out = run([PY, "tools/big_button.py", "press", "blind"], d, {"PATH": box + os.pathsep + os.environ["PATH"], "SANDBOX_RUNTIME": ""})
    check(code == 1 and "STILL MOVES     letters: nobody can see what runs on this computer" in out, "when nobody can see what runs, nothing stands still", out)
    d = desk("[[still]\n")
    code, out = answer(button(d, "press", "the page is broken"))
    check(code == 0 and "THE PAGE" in out and "cannot be read" in out and "the page is broken" in read(d, "ops/HALT"), "with a page that nobody can read, the file ops/HALT is still put down, and it is said", out)


def test_button_check():
    """What runs without standing on the page, and what this computer's own clock starts."""
    d = desk(STAND.format("letters", "letters.py") + STAND.format("the tick", "tick.py") + "by_the_clock = true\n" + STAND.format("the bell", "bell.py")
             + '[[goes_on]]\nwhat = "the recorder"\nwords = "recorder.py"\nbecause = "it only writes down"\n', letters=SLEEPS, recorder=SLEEPS, stranger=SLEEPS)
    box = folder()
    put(box, "crontab", f"#!/bin/sh\ncat {box}/table\n", executable=True)
    put(box, "table", f"# {d}/old.py\n* * * * * python3 {d}/letters.py\n* * * * * python3 {d}/tick.py\n* * * * * python3 {d}/bell.py\n* * * * * python3 {d}/tools/big_button.py listen\n"
        f"5 * * * * python3 {d}/forgotten.py\n5 5 * * * /home/me/backup.sh\n")
    running = [begin(d, "python3", *words) for words in (["letters.py"], ["recorder.py"], ["stranger.py"], ["recorder.py", "letters.py"])]
    time.sleep(0.3)
    try:
        env = dict(os.environ, PATH=box + os.pathsep + os.environ["PATH"])
        env.pop("CLAUDECODE", None)
        code, out = run([PY, "tools/big_button.py", "check"], d, env)
        check(code == 1 and re.search(r"nobody would stop it: \d+ \S+ stranger.py", out) and out.count("nobody would stop it") == 1, "a program that stands on neither list is named", out)
        check("it stands on neither list (crontab)" in out and out.count("neither list") == 1 and "forgotten.py" in out and "old.py" not in out and "backup.sh" not in out, "so is a line of this computer's clock", out)
        check(out.count("this computer's clock starts it again") == 2 and "letters: this computer's clock" in out and "the bell: this computer's clock" in out, "and what the clock would start again, unless the page knows it", out)
        check(re.search(r"stands on both lists, and would be stopped: \d+ \S+ recorder.py letters.py", out) and "5 FAIL" in out, "and what stands on both lists", out)
        code, out = answer(button(d))
        check(code == 0 and "not pressed. It was never pressed" in out and re.search(r"letters: 2 now\. \d+ \S+ letters.py", out) and "stranger.py" in out.split("Nobody would stop this")[1], "one page of it all", out)
    finally:
        for p in running:
            p.kill()
            p.wait()


def test_button_ask():
    """An agent cannot press it from inside its fence. It asks, and the clock presses."""
    d = desk(FAST + STAND.format("letters", "letters.py") + 'start = ["python3", "letters.py"]\n', letters=SLEEPS)
    p = begin(d, "python3", "letters.py")
    code, out = run([PY, "tools/big_button.py", "press", "prices look wrong"], d, {"SANDBOX_RUNTIME": "1", "CLAUDECODE": "1"})
    check(code == 0 and "It is asked for" in out and not os.path.exists(os.path.join(d, "ops/HALT")) and lives(p), "from inside the fence, pressing is asking", out)
    code, out = answer(button(d, "listen"))
    p.wait(timeout=30)
    check(code == 0 and "Everything stands still" in out and "pressed by an agent: prices look wrong" in read(d, "ops/HALT"), "the clock looks, and presses it", out)
    code, out = answer(button(d, "listen"))
    check(code == 0 and not out and len(read(d, "ops/button/PRESSED.tsv").splitlines()) == 2, "once", out)
    code, out = answer(button(d, "ask", "doc", "me too"))
    check(code == 0 and "pressed already" in out and len(read(d, "ops/button/ASKED.tsv").splitlines()) == 2, "whoever asks now hears that it is pressed", out)
    asked = read(d, "ops/button/ASKED.tsv")
    put(d, "ops/button/ASKED.tsv", asked + "2999-01-01T00:00:00Z\ttally\tat the same moment\n")
    code, out = answer(button(d, "listen"))
    check(code == 0 and not out, "two who ask at the same moment press it once", out)
    put(d, "ops/button/ASKED.tsv", asked)
    code, out = answer(button(d, "out", "all is well"))
    check(code == 1 and "only the owner pulls it out" in out and os.path.exists(os.path.join(d, "ops/HALT")), "nobody pulls it out without a person at the keyboard", out)
    halt = read(d, "ops/HALT")
    put(d, "ops/HALT", halt + "account at -12 percent, limits.py\n")
    code, out = typed(d, "big_button.py", "out", "all is well")
    check(code == 1 and "somebody else stopped everything too" in out and "limits.py" in out and os.path.exists(os.path.join(d, "ops/HALT")), "nor when another program has stopped everything too", out)
    put(d, "ops/HALT", halt)
    code, out = typed(d, "big_button.py", "out", "all is well")
    check(code == 0 and "runs again  letters" in out and not os.path.exists(os.path.join(d, "ops/HALT")), "the owner pulls it out, and what the page says is started again", out)
    code, out = answer(button(d, "listen"))
    check(code == 0 and not out, "the old question does not press it again", out)
    code, out = answer(button(d, "ask", "doc", "now it is my turn"))
    code, out = answer(button(d, "listen"))
    check("Everything stands still" in out and "after" in out and "by doc: now it is my turn" in read(d, "ops/HALT"), "a new one does", out)


def test_button_tried():
    d = desk(FAST + STAND.format("letters", "letters.py"))
    check(answer(button(d, "tried"))[0] == 1, "a button that nobody has pressed proves nothing")
    answer(button(d, "press", "Monday"))
    check(answer(button(d, "tried", "7"))[0] == 0, "pressed today, and everything stood still: that is a proof")
    good = read(d, "ops/button/PRESSED.tsv")
    put(d, "ops/button/PRESSED.tsv", re.sub(r"\n\d{4}", "\n2020", good))
    code, out = answer(button(d, "tried", "7"))
    check(code == 1 and "more than 7 days ago" in out, "a proof from long ago is none", out)
    put(d, "ops/button/PRESSED.tsv", good.replace("\tyes\t", "\tno\t"))
    check(answer(button(d, "tried", "7"))[0] == 1, "nor is one where something still moved")


def test_button_outside():
    """A second button on another disk, for the day on which the project's own disk is stuck."""
    d = desk(FAST + STAND.format("letters", "letters.py"), letters=SLEEPS)
    far = os.path.join(os.path.realpath(folder()), "usb")
    code, out = answer(button(d, "copy", os.path.join(d, "ops")))
    check(code == 1 and "that is inside the project" in out, "a second button inside the project is no second button", out)
    answer(button(d, "copy", far))
    put(d, "docs/BUTTON.toml", f'copies = ["{far}"]\n' + read(d, "docs/BUTTON.toml"))
    check("is not this one any more (BUTTON.toml)" in answer(button(d, "check"))[1], "check says when the second one is no longer the same")
    answer(button(d, "copy", far))
    check(answer(button(d, "check"))[0] == 0, "and is content when it is")
    p = begin(d, "python3", "letters.py")
    time.sleep(0.2)
    click = next(f for f in os.listdir(far) if f.lower().startswith("press"))
    code, out = run(["sh", os.path.join(far, click)], "/")
    p.wait(timeout=30)
    check(code == 0 and "stands still    letters: after" in out and "pressed from outside" in read(d, "ops/HALT")
          and "pressed from outside" in read(far, "PRESSED.tsv") and "pressed from outside" in read(d, "ops/button/PRESSED.tsv"), "one click outside stops what runs inside, and both write it down", out)
    os.rename(d, d + "_away")
    code, out = run(["sh", os.path.join(far, click)], "/")
    check(code == 1 and f"{d} is not there" in out and not os.path.exists(d) and len(read(far, "PRESSED.tsv").splitlines()) == 3, "with the project's disk away it says so, and does not make its folder anew", out)


def test_button_lock():
    """While it is pressed, every next step of every agent is refused."""
    d, _, _ = new_project()
    hook = os.path.join(d, ".claude", "hooks", "halt.sh")
    env = {"CLAUDE_PROJECT_DIR": d}
    check(run([hook], d, env) == (0, ""), "while nobody has pressed it, the lock says nothing")
    put(d, "ops/HALT", "x pressed by y: z\n")
    code, out = run([hook], d, env)
    check(code == 2 and json.loads(out.splitlines()[0])["continue"] is False and "STOP. The big button is pressed" in out, "pressed: the step is refused, and the agent's turn ends", out)
    put(d, "ops/HALT", "")
    check(run([hook], d, env)[0] == 2, "a file made by hand, with nothing in it, stops too")
    os.chmod(os.path.join(d, "ops/HALT"), 0o444)
    check(run([hook], d, env)[0] == 0 and "not pressed" in answer(button(d))[1], "the empty stand-in that the fence leaves on Linux does not")
    code, out = answer(button(d, "press", "over a stand-in"))
    check(code == 0 and "over a stand-in" in read(d, "ops/HALT") and os.stat(os.path.join(d, "ops/HALT")).st_mode & 0o200, "and it is no obstacle for the button", out)
    code, out = run([PY, "tools/knock.py", "doc"], d)
    check(code == 0 and "halt.sh" not in out, "the round of the doors is made in a copy in which nobody has pressed it", out)
    os.remove(os.path.join(d, "ops/HALT"))
    settings = read(d, ".claude/settings.json")
    for what, text in (("the lock is gone from the settings", settings.replace("halt.sh", "gone.sh")), ("it is asked about the shell only", settings.replace("^(?!(Read|Grep|Glob)$)", "Bash")),
                       ("it lets everything through when it falls over", settings.replace('halt.sh",\n            "onFailure": "block"', 'halt.sh"'))):
        put(d, ".claude/settings.json", text)
        code, out = run([PY, "tools/check_setup.py"], d)
        check(text != settings and code == 1 and "while the big button is pressed every step of every agent is refused" in out, f"the setup check sees it when {what}", out)
    put(d, ".claude/settings.json", settings)
    if sys.platform != "darwin":
        check("tools/big_button.py listen" in run([PY, "tools/clock.py", "show"], d)[1], "the clock listens every minute for an agent that asks")


# ---------- a source counts when a program has found the sentence in it ----------
class Pages:
    """A small internet on this computer: {path: (code, headers, body)}. A body may be a function that is told who asks."""

    def __init__(self, pages):
        import http.server  # noqa: PLC0415
        import threading  # noqa: PLC0415
        asked = self.asked = []

        class Answer(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                asked.append(self.path)
                code, headers, body = pages.get(self.path.split("?")[0], (404, {}, "nothing here"))
                raw = body.encode() if isinstance(body, str) else body
                self.send_response(code)
                for k, v in {"Content-Type": "text/html; charset=utf-8", "Content-Length": str(len(raw)), **headers}.items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(raw)

            def log_message(self, *_):
                """Say nothing about every page."""
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Answer)
        self.at = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def quotes(d, *words, env=None):
    return run([PY, "tools/quotes.py", *words], d, {"SANDBOX_RUNTIME": "", **(env or {})})


def reader(hosts='["127.0.0.1"]', more=""):
    """A project with nothing in it but the program and its page."""
    d = os.path.realpath(folder())
    os.makedirs(os.path.join(d, "tools"))
    shutil.copy(os.path.join(KIT, "tools", "quotes.py"), os.path.join(d, "tools", "quotes.py"))
    put(d, "docs/SOURCES.toml", f"hosts = {hosts}\n{more}")
    return d


def words_of(out):
    """{address or file: what was said about it}, the last one for each"""
    got, name = {}, ""
    for line in out.splitlines():
        m = re.match(r"  (yes|NO ) \S+:\d+  (\S+)$", line)
        if m:
            name = m[2]
            got[name] = m[1].strip()
        elif name:
            got[name] += "|" + line.strip()
    return got


FILLER = "<p>" + "And so on, and so on, until the page is full of words that nobody needs. " * 4 + "</p>"


def test_quotes_found():
    page = ("<html><head><title>x</title><style>p{}</style><script>var secret = 'nobody reads the script here';</script></head><body><p>We were &ldquo;really&nbsp;surprised&rdquo; \u2013 all of us \u2014 by the "
            "well&#8209;known<sup>12</sup> re&shy;sult of <b>146,932</b> references. A <i>f</i>inal word: 10<sup>6</sup> cases. In table 4 12 rows are missing.</p><p>The next paragraph says no more.</p>" + FILLER)
    web = Pages({"/a": (200, {}, page), "/plain": (200, {"Content-Type": "text/plain"}, "One line that was bro-\nken at the end. " + "word " * 30),
                 "/far": (200, {}, "<p>This is how it all began.</p>" + FILLER * 8 + "<p>And this is how it ended.</p>"), "/latin": (200, {"Content-Type": "text/html; charset=iso-8859-1"}, ("<p>Der B\u00e4cker war sehr m\u00fcde</p>" + FILLER).encode("latin-1"))})
    d = reader()
    yes = [("a", "We were \u201creally surprised\u201d - all of us - by the well-known result of 146,932 references."), ("a", "a final word: 10^6 cases"), ("a", "a final word: 106 cases"),
           ("a", "surprised \u2026 of 146,932 references"), ("a", "all of us ... The next paragraph says no more"), ("plain", "One line that was broken at the end."), ("latin", "Der B\u00e4cker war sehr m\u00fcde")]
    no = [("a", "nobody reads the script here"), ("a", "146,932 references ... by the well-known result"), ("a", "146,932 cases of the result"), ("a", "A final word: 10 cases"),
          ("a", "In table 412 rows are missing"), ("far", "This is how it all began ... And this is how it ended")]
    put(d, "work/a/PLAN.md", "\n".join(f"- source: {web.at}/{p} says \u201c{s.replace(chr(0x201d), chr(34)).replace(chr(0x201c), chr(34))}\u201d" for p, s in yes))
    put(d, "work/b/REPORT.md", "\n".join(f'- source: {web.at}/{p} says "{s}"' for p, s in no))
    code, out = quotes(d, "open", "work/a")
    check(code == 0 and "PASS: 7 quoted" in out, "a sentence is found whatever its quotes, dashes, footnotes, broken words and small letters look like", out)
    check(len(web.asked) == 3, "and each source is opened once, however many sentences are quoted from it", web.asked)
    code, out = quotes(d, "open", "work/b")
    check(code == 1 and "6 of 6 do not count" in out, "what stands in a script, in another order, far apart or with something missing is not found", out)
    code, out = quotes(d, "check")
    check(code == 1 and "6 of 13 do not count" in out and len(web.asked) == 5, "check looks at the list and opens nothing", out)
    put(d, "ops/quotes/OPENED.tsv", re.sub(r"(?m)^20[0-9]{2}-", "2019-", read(d, "ops/quotes/OPENED.tsv")))
    code, out = quotes(d, "check", "work/a")
    check(code == 1 and "7 of 7 do not count" in out and "but that was long ago" in out, "what was found long ago has to be opened again", out)
    check(quotes(d, "open", "work/a")[0] == 0, "and then it is")
    web.close()


def test_quotes_wrong():
    web = Pages({"/a": (200, {}, "<p>They bought 3.8 in 100 more, and stayed about a minute longer in the shop.</p>" + FILLER), "/empty": (200, {}, "<div id=app></div><script>build()</script>"),
                 "/shut": (403, {}, "no"), "/picture": (200, {"Content-Type": "image/png"}, "x" * 500),
                 "/endless": (200, {}, "word " * 6_100_000)})
    d = reader()
    put(d, "work/a/PLAN.md", f"""- source: {web.at}/a says "They bought 38 in 100 more"
- source: {web.at}/a?2 says "They bought more, and they stay a minute longer in a shop"
- source: {web.at}/a?3 says "Loud music makes people leave the town for ever"
- source: {web.at}/gone says "This was never written by anybody"
- source: {web.at}/empty says "This page is built by a script"
- source: {web.at}/shut says "Only for those who have paid"
- source: {web.at}/picture says "A picture is worth more than words"
- source: {web.at}/a?8 says "in the shop"
- source: {web.at}/a?9
- source: {web.at}/endless says "It goes on for ever and ever"
- source: [a book]({web.at}/a?10) says "this one has no end

The next paragraph has a " in it.
""")
    code, out = quotes(d, "open")
    got = words_of(out)
    want = {"a": "other numbers: the sentence says 38, and the page says 3.8", "a?2": "it says: they bought 3.8 in 100 more, and stayed about a minute longer", "a?3": "not in it", "gone": "there is no such page (404)",
            "empty": "hardly any text", "shut": "it lets no program in (403)", "picture": "this is no text (image/png)", "a?8": "too short", "a?9": "no sentence", "endless": "larger than 30 million letters"}
    check(code == 1 and all(got.get(f"{web.at}/{k}", "").startswith("NO|") and v in got[f"{web.at}/{k}"] for k, v in want.items()), "ten ways to be no source, each with its reason", out)
    check(re.search(r"PLAN.md:11  \S+/a\?10\S*\n +no sentence", out), "a sentence without an end is none", out)
    listed = read(d, "ops/quotes/OPENED.tsv")
    check("it says" not in listed and "stayed about" not in listed, "the words of a stranger's page stand on the screen, and not on the list that agents read", listed)
    before = len(web.asked)
    quotes(d, "open")
    check(len(web.asked) == before, "the clock does not try again at once what could not be opened", web.asked[before:])
    quotes(d, "open", "work/a")
    check(len(web.asked) == before + 5, "but you do, when you name the file: only the five that failed", web.asked[before:])
    web.close()


def test_quotes_way_out():
    """An agent writes the addresses. Nothing of the house may go out with them."""
    web = Pages({"/a": (200, {}, "<p>one two three four five</p>" + FILLER), "/on": (302, {"Location": "/a"}, ""), "/away": (302, {"Location": "http://localhost:1/x"}, "")})
    d = reader()
    put(d, "data/hidden/last.txt", "one two three four five " * 9)
    put(d, "library/good.txt", "one two three four five " * 9)
    os.symlink("../data/hidden/last.txt", os.path.join(d, "library", "link.txt"))
    names = [f"{web.at}/on", f"{web.at}/away", f"{web.at}/a?{'x' * 300}", "https://journal.invalid/a", f"{web.at.replace('127', 'me:word@127')}/a", "library/good.txt", "library/link.txt", "data/hidden/last.txt"]
    put(d, "work/a/PLAN.md", "\n".join(f'- source: {x} says "one two three four five"' for x in names))
    code, out = quotes(d, "open")
    got = words_of(out)
    check(code == 1 and [got[x][:3] for x in names] == ["yes", "NO|", "NO|", "NO|", "NO|", "yes", "NO|", "NO|"], "only what the owner allowed is opened: machines on the list, short addresses, files on the shelf", out)
    check("only plain https" in got[names[4]] and "localhost is not on the list" in got[names[1]] and "could carry something out" in got[names[2]] and "only files in library/" in got[names[6]] and web.asked == ["/on", "/a", "/away"],
          "and a page that sends us on to another machine is not followed", (out, web.asked))
    put(d, "docs/SOURCES.toml", 'hosts = ["nal.invalid"]\n')
    check("journal.invalid is not on the list" in quotes(d, "check")[1], "nal.invalid on the list does not open journal.invalid")
    put(d, "docs/SOURCES.toml", 'hosts = ["invalid"]\n')
    put(d, "work/b/PLAN.md", '- source: http://www.journal.invalid/a says "one two three four five"')
    check("only plain https" in quotes(d, "open", "work/b")[1], "and http is not opened at all: anybody on the way could change it")
    code, out = quotes(d, "open", env={"SANDBOX_RUNTIME": "1"})
    check(code == 2 and "nobody gets out" in out, "an agent inside its fence is told that the clock does it", out)
    put(d, "docs/SOURCES.toml", 'host = ["a"]\n')
    check(quotes(d, "check")[0] == 2, "a page with a word that nobody knows is no page")
    web.close()


def test_quotes_kit():
    d, _, _ = new_project()
    code, out = quotes(d, "check")
    check(code == 0 and "no page quotes anything" in out, "a new project has quoted nothing yet", out)
    if sys.platform != "darwin":
        check("quotes.py" not in run([PY, "tools/clock.py", "show"], d)[1], "while no machine stands on the page, the clock opens nothing")
        put(d, "docs/SOURCES.toml", read(d, "docs/SOURCES.toml").replace("hosts = [", 'hosts = [ "arxiv.org",'))
        check("tools/quotes.py open" in run([PY, "tools/clock.py", "show"], d)[1], "as soon as one does, it opens what is new every hour")
    page = "One word after the other, and the ﬁrst page ends here"
    if shutil.which("pdftotext"):
        put(d, "docs/SOURCES.toml", 'look_in = ["work/*/PLAN.md"]\n')
        lines = [page, "The second page says that the bread was sold at noon", *["and more words " * 4] * 3]
        os.makedirs(os.path.join(d, "library"))
        with open(os.path.join(d, "library", "a.pdf"), "wb") as fh:
            fh.write(small_pdf([lines[:1] + lines[2:], lines[1:]]))
        put(d, "work/a/PLAN.md", '- source: library/a.pdf says "the bread was sold at noon"')
        code, out = quotes(d, "open")
        check(code == 0 and "found, page 2" in out, "in a PDF it says on which page", out)
    code, out = run([PY, os.path.join(STARTER, "examples", "the_pile", "play.py")], STARTER)
    check(code == 0 and "6 of 8 do not count" in out and "PASS: 2 quoted" in out and "post.example is not on the list" in out, "the pile: two of eight hold", out)


def small_pdf(pages):
    """A PDF with some lines on each page, written by hand."""
    things = ["<</Type/Catalog/Pages 2 0 R>>", f"<</Type/Pages/Count {len(pages)}/Kids[{' '.join(f'{4 + 2 * i} 0 R' for i in range(len(pages)))}]>>", "<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>"]
    for i, lines in enumerate(pages):
        body = "BT /F1 12 Tf 72 720 Td 16 TL " + " ".join(f"({x.encode('ascii', 'ignore').decode()}) Tj T*" for x in lines) + " ET"
        things += [f"<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Resources<</Font<</F1 3 0 R>>>>/Contents {5 + 2 * i} 0 R>>", f"<</Length {len(body)}>>stream\n{body}\nendstream"]
    out, places = "%PDF-1.4\n", []
    for n, x in enumerate(things, 1):
        places.append(len(out))
        out += f"{n} 0 obj{x}endobj\n"
    start = len(out)
    out += f"xref\n0 {len(things) + 1}\n0000000000 65535 f \n" + "".join(f"{p:010d} 00000 n \n" for p in places) + f"trailer<</Size {len(things) + 1}/Root 1 0 R>>\nstartxref\n{start}\n%%EOF\n"
    return out.encode("ascii")


# ---------- the whole house on one sheet (book chapter 26) ----------
SHEET = '''about = "Bread until noon, little thrown away"
not_this = ["a second shop"]
goals = ["By June less than ten loaves in a hundred are thrown away"]
[[room]]
name = "The till"
does = "Writes down what was sold"
hands_on = "the sales of yesterday"
programs = ["tools/till.py"]
keeps = ["data/sales", "team.toml"]
proof = ["python3", "tools/till.py"]
[[room]]
name = "The guess"
does = "Says how much to bake"
hands_on = "one number for each loaf | roll"
takes_from = ["The till"]
programs = ["tools/guess.py", "tools/sums.py"]
keeps = ["data/guess"]
proof = [["python3", "tools/till.py"], ["python3", "tools/guess.py", "{folder}/x"]]
[[room]]
name = "The oven list"
does = "Prints the list for the baker"
takes_from = ["The guess"]
programs = ["tools/print.sh"]
keeps = ["data/list"]
missing = "the printer"
[[never]]
what = "Bread is baked on a day on which the shop is closed"
who = "the calendar (tools/guess.py)"
proof = ["python3", "tools/guess.py"]
'''
TILL = '"""Nothing here reads data/list, and guess.py is not used."""\nimport os, sys\nLAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))\nsys.exit(not os.path.isfile(os.path.join(LAB, "data", "sales", "monday.csv")))\n'
GUESS = 'import os, sys\nimport sums\nprint("data/list/ is not what this reads")\nif sys.argv[1:]:\n    home = os.path.dirname(sys.argv[1])\n    sys.exit(bool(os.listdir(home)) or not open(sys.argv[1], "w") or open("data/guess/seen", "w").write(home) < 1)\n'


def sheet_house(**more):
    """A bakery with three rooms, drawn as it is."""
    d = folder()
    put(d, "tools/sheet.py", read(KIT, "tools/sheet.py"))
    for name, text in {"tools/till.py": TILL, "tools/guess.py": GUESS, "tools/sums.py": "x = 1\n", "tools/print.sh": "#!/bin/sh\n# data/sales is not read here\ncat data/guess/today.txt > data/list/today.txt\n",
                       "data/sales/monday.csv": "12\n", "data/guess/today.txt": "12\n", "docs/SHEET.toml": SHEET, **more}.items():
        put(d, name, text)
    put(d, "docs/SHEET.toml", read(d, "docs/SHEET.toml").replace('about =', 'everything = ["tools/[!s]*.py", "tools/*.sh"]\nabout =', 1))
    return d


def sheet(d, *a):
    return run([PY, "tools/sheet.py", *a], d)


SALES_CARD = {"holds": "what each shop has sold", "files": ["data/incoming/till/{day}.csv", "data/tables/sales_*.csv"], "written_by": "the tills", "complete": "a line is missing when the till had no connection",
        "known_since": "the next morning", "says": 'contract: "for your own business"', "ends": "nobody has said so", "after": "we keep what we have", "read_on": datetime.date(2026, 3, 2),
        "may": {"study": "yes", "ai": "yes, but nobody there may keep it", "act": "yes", "results": "yes, with their name", "show": "no", "sell": "no", "train": "no"}}
SALES = "shop,hour,money\nHarbour,08,212.40\nHarbour,09,180.10\nMarket,08,310.00\n"


def toml_of(x):
    if isinstance(x, dict):
        return "{ " + ", ".join(f"{json.dumps(k)} = {toml_of(v)}" for k, v in x.items()) + " }"
    if isinstance(x, list):
        return "[" + ", ".join(map(toml_of, x)) + "]"
    return x.isoformat() if isinstance(x, datetime.date) else json.dumps(x)


def origin(d, *words, env=None, stdin=None):
    return run([PY, "tools/origin.py", *words], d, {"SANDBOX_RUNTIME": "", **(env or {})}, stdin)


def cards(sources, more="", files=None):
    """A project with nothing in it but the program, its page and these files."""
    d = os.path.realpath(folder())
    os.makedirs(os.path.join(d, "tools"))
    for f in ("origin.py", "with_answer.py"):
        shutil.copy(os.path.join(KIT, "tools", f), os.path.join(d, "tools", f))
    put(d, "docs/ORIGIN.toml", "\n".join(f"[source.{n}]\n" + "".join(f"{k} = {toml_of(v)}\n" for k, v in c.items()) for n, c in sources.items()) + "\n" + more)
    for name, content in (files or {}).items():
        put(d, name, content)
    return d


def card(without=(), **more):
    return {k: v for k, v in {**SALES_CARD, **more}.items() if k not in without}


def test_origin_cards():
    """Five questions, and each of them needs an answer that is one."""
    one = {"data/incoming/till/2026-10-06.csv": SALES}
    code, out = origin(cards({"till": SALES_CARD}, files=one), "check")
    check(code == 0 and "yes till: 1 file, 2026-10-06 to 2026-10-06" in out and "PASS: 1 source, 1 file" in out, "a whole card passes", out)
    asks = {"holds": "What is in it?", "written_by": "Who has written it down?", "complete": "how would you notice", "known_since": "When was each number known?", "after": "What happens when it ends?",
            "says": "in which words?", "ends": "When does it end?", "read_on": "waits for you: nobody has read"}
    got = {k: origin(cards({"till": card([k])}, files=one), "check") for k in asks}
    check(all(got[k][0] == 1 and w in got[k][1] and "1 answer missing" in got[k][1] for k, w in asks.items()), "each question that nobody has answered is asked, and only that one", got)
    empty = [origin(cards({"till": card(written_by=w)}, files=one), "check") for w in ("various sources", "Various", "?", "unknown", " - ", "n/a", "", "see the website")]
    check(all(c == 1 and "Who has written it down?" in o for c, o in empty), '"various sources" and "?" are no answers', empty)
    honest = origin(cards({"till": card(complete="nobody knows. At most one message a second")}, files=one), "check")
    check(honest[0] == 0, '"nobody knows" is one, because it can be read', honest)
    uses = [origin(cards({"till": card(may={k: v for k, v in SALES_CARD["may"].items() if k != u})}, files=one), "check") for u in SALES_CARD["may"]]
    check(all(c == 1 and f"(may.{u})" in o for u, (c, o) in zip(SALES_CARD["may"], uses)), "each of the seven uses needs a yes or a no", uses)
    code, out = origin(cards({"till": card(["may"])}, files=one), "check")
    check(code == 1 and "1 answer missing" in out and "study, ai, act, results, show, sell, train (may)" in out, "when nobody has said anything about them, it is one question", out)
    code, out = origin(cards({"till": card(may={**SALES_CARD["may"], "act": "perhaps", "eat": "yes"})}, files=one), "check")
    check(code == 1 and "(may.act)" in out and "nobody knows: eat" in out, "perhaps is neither, and a use that nobody knows is named", out)
    today = datetime.datetime.now(datetime.timezone.utc).date()
    code, out = origin(cards({"till": card(ends=datetime.date(2026, 10, 5))}, files=one), "check")
    check(code == 1 and "it ended on 2026-10-05, and there is a file of 2026-10-06" in out, "a file from after the end", out)
    code, out = origin(cards({"till": card(ends=datetime.date(2026, 10, 6))}, files=one), "check")
    check(code == 0 and "mind it ended on 2026-10-06: we keep what we have" in out, "what came before the end may stay", out)
    code, out = origin(cards({"till": card(ends=today + datetime.timedelta(days=30))}, files=one), "check")
    far = origin(cards({"till": card(ends=today + datetime.timedelta(days=31))}, files=one), "check")[1]
    check(code == 0 and "mind it ends in 30 days" in out and "mind" not in far, "you hear of the end thirty days before", (out, far))
    old = origin(cards({"till": card(read_on=today - datetime.timedelta(days=366))}, files=one), "check")
    check(old[0] == 0 and "read them again" in old[1], "after a year somebody reads again what is allowed", old)
    wrong = {"[source.till]\nhold = 1\n": "nobody knows the word hold", "[[table]]\nname = 'x'\n": "files is missing", "[[was]]\nname='x'\nfrom='soon'\nis='a'\nwas='b'\n": "from is a day",
             "[[made]]\nfiles='x'\nfrom='nobody'\n": "no source called nobody", "x = [": "cannot be read", "[[table]]\nname='x'\nfiles='x'\nfrom=['a','b']\nkey=['a']\nvalue=['b']\n": "a table has one source",
             "names = 3\n": "names is a block of its own", "sources = 1\n": "nobody knows the word sources"}
    said = {}
    for text, words in wrong.items():
        d = cards({}, text)
        said[words] = origin(d, "check")
    check(all(c == 2 and w in o for w, (c, o) in said.items()), "a page with a mistake in it is refused, and the mistake is named", said)


def test_origin_files():
    """No card, no entry. Every file that comes from outside belongs to one source."""
    page = {"till": SALES_CARD, "bank": card(files=["data/incoming/bank/**"]), "raw": card(files=["~/raw/{day}/*.csv"])}
    d = cards(page, files={"data/incoming/till/20261006.csv": SALES, "data/incoming/till/2026-10-07.csv": SALES, "data/incoming/bank/a/b/c.csv": "x\n",
                           "data/tables/sales_2026-10.csv": SALES, "data/incoming/README.md": "what lies here", "data/incoming/till/.DS_Store": "x"})
    code, out = origin(d, "check")
    check(code == 0 and "yes till: 3 files, 2026-10-06 to 2026-10-07" in out and "yes bank: 1 file" in out and "yes raw: no file of it is here" in out and "PASS: 3 sources, 4 files" in out,
          "a date in both forms, a folder in a folder, and what is no data", out)
    put(d, "data/incoming/visitors.csv", "x\n")
    code, out = origin(d, "check")
    check(code == 1 and "1 file without a card" in out and "data/incoming/visitors.csv" in out, "a file that nobody can explain", out)
    code, out = origin(d, "of", "data/incoming/visitors.csv")
    check(code == 1 and "NO CARD" in out, "and whoever asks about it is told so", out)
    for i in range(8):
        put(d, f"data/incoming/more_{i}.csv", "x\n")
    out = origin(d, "check")[1]
    check("9 files without a card" in out and "and 4 more files" in out and out.count("more_") == 5, "a few are named, the others counted", out)
    d = cards({"till": card(files=["data/incoming/till/*.csv"])}, files={"data/incoming/till/a.csv": SALES, "data/incoming/till/old/b.csv": SALES})
    code, out = origin(d, "check")
    check(code == 1 and "1 file without a card" in out and "till/old/b.csv" in out, "one star stays in its folder", out)
    d = cards({"till": SALES_CARD, "again": card(files=["data/incoming/till/*"])}, files={"data/incoming/till/2026-10-06.csv": SALES})
    code, out = origin(d, "check")
    check(code == 1 and "1 file with two cards" in out, "a file with two cards", out)
    home = folder()
    put(home, "raw/2026-10-06/a.csv", "x\n")
    d = cards(page, files={})
    put(d, "docs/ORIGIN.toml", 'look_in = ["~/raw/**"]\n' + read(d, "docs/ORIGIN.toml"))
    code, out = origin(d, "check", env={"HOME": home})
    check(code == 0 and "yes raw: 1 file, 2026-10-06" in out, "files that lie outside the project", out)
    made = '[[made]]\nfiles = "reports/**"\nfrom = ["till", "bank"]\n'
    d = cards(page, made, {"reports/a.md": "x\n"})
    code, out = origin(d, "of", "reports/a.md")
    check(code == 0 and "is made from: till, bank" in out and out.count("we may NOT") == 2, "what is made from two sources has two cards", out)
    code, out = origin(d, "of", os.path.join(d, "reports", "a.md"))
    check(code == 0 and "reports/a.md is made from" in out, "the whole path is the same file", out)


def test_origin_may():
    d = cards({"till": SALES_CARD, "bank": card(["read_on"]), "mill": card(may={**SALES_CARD["may"], "results": "no"})},
              '[[made]]\nfiles = "reports/**"\nfrom = ["till", "mill"]\n', {"data/incoming/till/2026-10-06.csv": SALES})
    code, out = origin(d, "may", "till", "ai")
    check(code == 0 and "yes, but nobody there may keep it" in out and "for your own business" in out and "read on 2026-03-02" in out, "a yes comes with its condition and its words", out)
    code, out = origin(d, "may", "data/incoming/till/2026-10-06.csv", "show")
    check(code == 1 and "NO  till: show others the thing itself?" in out, "a no is a no", out)
    code, out = origin(d, "may", "bank", "study")
    check(code == 1 and "nobody has looked" in out, "while nobody has read it, everything is a no", out)
    code, out = origin(d, "may", "reports/january.md", "results")
    check(code == 1 and "yes till" in out and "NO  mill" in out, "a report from two sources needs the yes of both", out)
    check(origin(d, "may", "data/x.csv", "study")[0] == 1 and origin(d, "may", "till", "eat")[0] == 2, "no card is a no, and an unknown use is a mistake")


def test_origin_day():
    """A day has one source, and the second one is there to disagree."""
    table = """[[table]]
name = "sales"
files = "data/days/{day}.csv"
from = "till"
beside = "bank"
key = ["shop", "hour"]
value = ["money"]
may_differ = 1
"""
    page = {"till": SALES_CARD, "bank": card(files=["data/incoming/bank/{day}.csv"], columns={"shop": "branch", "money": "amount"})}
    theirs = SALES.replace("shop,hour,money", "branch,hour,amount").replace("180.10", "181.00")
    files = {"data/incoming/till/2026-10-06.csv": SALES, "data/incoming/bank/20261006.csv": theirs, "data/days/2026-10-06.csv": SALES.replace("310.00", "310")}
    d = cards(page, table, files)
    code, out = origin(d, "day", "2026-10-06")
    check(code == 0 and "all 3 lines are from till" in out and "till and bank agree on all 3 lines" in out, "a day that is right: other names for the columns, a date in another form, 310 is 310.00", out)
    put(d, "data/days/2026-10-06.csv", SALES.replace("180.10", "181.00"))
    code, out = origin(d, "day", "2026-10-06")
    check(code == 1 and "1 of 3 lines are not from till. In bank 1 stand like this: a mixed day" in out and "Harbour 09: 181.00 in the table, 180.10 in till" in out, "one number from the second source", out)
    put(d, "data/days/2026-10-06.csv", SALES.replace("180.10", "180.55"))
    code, out = origin(d, "day", "2026-10-06")
    check(code == 1 and "1 of 3 lines are not from till\n" in out and "mixed" not in out, "a number from nowhere", out)
    put(d, "data/days/2026-10-06.csv", SALES + "Market,09,5\n")
    code, out = origin(d, "day", "2026-10-06")
    check(code == 1 and "Market 09: 5 in the table, nothing in till" in out, "a line that no source has", out)
    put(d, "data/days/2026-10-06.csv", SALES.replace("Market,08,310.00\n", ""))
    code, out = origin(d, "day", "2026-10-06")
    check(code == 1 and "1 lines of till are not in the table" in out, "a line that got lost", out)
    put(d, "data/days/2026-10-06.csv", SALES + "Market,08,310.00\n")
    code, out = origin(d, "day", "2026-10-06")
    check(code == 1 and "1 lines stand in it twice" in out, "a line that stands there twice", out)
    put(d, "data/days/2026-10-06.csv", SALES)
    put(d, "data/incoming/bank/20261006.csv", theirs.replace("310.00", "320.00"))
    code, out = origin(d, "day", "2026-10-06")
    check(code == 1 and "till and bank do not agree. The day waits" in out and "Market 08: 310.00 in till, 320.00 in bank" in out and "Harbour 09" not in out, "the second source disagrees, by more than it may", out)
    page_ = read(d, "docs/ORIGIN.toml")
    put(d, "docs/ORIGIN.toml", page_ + '[[settled]]\nday = 2026-10-06\nwhy = "a school class"\n')
    code, out = origin(d, "day", "2026-10-06")
    check(code == 0 and "Settled: a school class" in out, "somebody has found out why", out)
    put(d, "data/days/2026-10-06.csv", SALES.replace("310.00", "320.00"))
    check(origin(d, "day", "2026-10-06")[0] == 1, "and that does not make a mixed day right")
    put(d, "docs/ORIGIN.toml", page_)
    put(d, "data/days/2026-10-06.csv", SALES)
    put(d, "data/incoming/bank/20261006.csv", theirs + "Market,09,7\n")
    code, out = origin(d, "day", "2026-10-06")
    check(code == 1 and "Market 09: only in bank" in out, "a line that only the second one has", out)
    put(d, "data/incoming/bank/20261006.csv", theirs.replace("Market,08,310.00\n", ""))
    code, out = origin(d, "day", "2026-10-06")
    check(code == 1 and "Market 08: only in till" in out, "a line that only the first one has", out)
    code, out = origin(d, "day", "2026-10-07")
    check(code == 75 and "nothing from till and bank" in out, "a day that is not here yet is late, and that is no mistake", out)
    put(d, "data/incoming/till/2026-10-07.csv", SALES)
    code, out = origin(d, "day", "2026-10-07")
    check(code == 75 and "nothing from bank" in out, "nor is one that can only be compared tomorrow", out)
    put(d, "data/incoming/bank/2026-10-07.csv", theirs)
    code, out = origin(d, "day", "2026-10-07")
    check(code == 0 and "the table is not made yet" in out, "the two sources can be compared before the table is there", out)
    put(d, "rack/new.csv", SALES.replace("310.00", "311.00"))
    check(origin(d, "day", "2026-10-07", "sales=rack/new.csv")[0] == 1, "and the table is looked at before it gets its place")
    code, out = origin(d, "day", "2026-10-05", "2026-10-08")
    check(code == 1 and "1 of 4 days are right" in out and "yes" not in out, "many days: only what is not right", out)
    check(origin(d, "day", "soon")[0] == 2 and origin(d, "day", "2026-10-07", "other=x")[0] == 2 and origin(cards(page), "day", "2026-10-07")[0] == 2, "no day, no such table, no table at all")
    d = cards({"till": SALES_CARD}, table.replace('beside = "bank"\n', "").replace("may_differ", "add_up = true\nmay_differ"),
              {"data/incoming/till/2026-10-06.csv": "shop,hour,money\nHarbour,08,200\nHarbour,08,12.40\nHarbour,09,180.10\nMarket,08,310.00\n", "data/days/2026-10-06.csv": SALES})
    check(origin(d, "day", "2026-10-06")[0] == 0, "one line for each sale, added up")
    put(d, "docs/ORIGIN.toml", read(d, "docs/ORIGIN.toml").replace("add_up = true\n", ""))
    code, out = origin(d, "day", "2026-10-06")
    check(code == 1 and "add_up = true" in out, "and when nobody has said so, it asks", out)
    put(d, "docs/ORIGIN.toml", read(d, "docs/ORIGIN.toml").replace('value = ["money"]', 'value = ["euros"]'))
    code, out = origin(d, "day", "2026-10-06")
    check(code == 2 and "has no column euros" in out, "a column that is called something else", out)


def test_origin_names():
    """Nobody gets onto today's list by falling, and a name may stand for something else tomorrow."""
    names = '[names]\nwritten = 2026-03-02\nwhy = "all of them"\nlist = ["Harbour", "Market", "Old Town"]\n'
    d = cards({"till": SALES_CARD}, names, {"data/incoming/till/2026-10-06.csv": SALES})
    code, out = origin(d, "check")
    check(code == 0 and "3 names are not sealed yet" in out, "a list that nobody has sealed", out)
    check(origin(d, "names", "--by", "Ana", env={"SANDBOX_RUNTIME": "1"})[0] == 2 and origin(d, "names", "--by", " ")[0] == 2, "no agent seals it")
    code, out = origin(d, "names", "--by", "Ana")
    check(code == 0 and "3 names are sealed" in out and "not sealed" not in origin(d, "check")[1], "the owner does", out)
    put(d, "docs/ORIGIN.toml", read(d, "docs/ORIGIN.toml").replace(', "Old Town"]', ', "Station"]'))
    code, out = origin(d, "check")
    check(code == 1 and "Old Town stood on the list of 2026-03-02 and stands there no more" in out and "1 names are not sealed yet (Station)" in out, "nobody is taken off again", out)
    put(d, "docs/ORIGIN.toml", read(d, "docs/ORIGIN.toml").replace('"Station"]', '"Old Town"]\ngone = { "Old Town" = 2026-08-15 }'))
    code, out = origin(d, "check")
    check(code == 0, "a name that is gone stays, with its day", out)
    out = origin(d, "of", "data/incoming/till/2026-10-06.csv")[1]
    check("3 names, written down on 2026-03-02" in out and "Old Town: gone since 2026-08-15" in out, "and whoever opens a file is told", out)
    series = '[[series]]\nfile = "data/tables/prices_*.csv"\nname = "product"\nwhen = "day"\nvalue = "price"\ntimes = 3\ndays = 40\n'
    price = "product,day,price\nflour,2026-07-01,0.61\nbutter,2026-07-01,7.90\nflour,2026-08-01,0.62\nbutter,2026-08-01,8.10\nflour,2026-09-01,15.50\nbutter,2026-09-01,2.60\n"
    rolls = card(files=["data/tables/prices_*.csv"])
    d = cards({"mill": rolls}, series, {"data/tables/prices_2026.csv": price})
    code, out = origin(d, "check")
    check(code == 1 and "flour: 0.62 on 2026-08-01 and 15.5 on 2026-09-01, 25 times as much" in out and "butter: 8.1 on 2026-08-01 and 2.6 on 2026-09-01" in out, "a price that jumps, up or down", out)
    was = '[[was]]\nname = "{}"\nfrom = {}\nis = "a sack"\nwas = "one kilo"\n'
    page = read(d, "docs/ORIGIN.toml")
    put(d, "docs/ORIGIN.toml", page + was.format("flour", "2026-09-01") + was.format("butter", "2026-09-01"))
    check(origin(d, "check")[0] == 0, "when somebody has written down why, it is quiet")
    out = origin(d, "of", "data/tables/prices_2026.csv")[1]
    check("flour: since 2026-09-01 it is a sack. Before that day it was one kilo" in out, "and it travels with the file", out)
    put(d, "docs/ORIGIN.toml", page + was.format("flour", "2026-08-01") + was.format("flour", "2026-09-02") + was.format("butter", "2026-09-01"))
    code, out = origin(d, "check")
    check(code == 1 and "flour" in out and "butter" not in out, "but only for that day, and only for that name", out)
    quiet = "product,day,price\n" + "".join(f"flour,2026-07-{i:02d},0.61\nbutter,2026-07-{i:02d},7.9\n" for i in range(1, 9)) + "butter,2026-08-17,7.9\nbutter,2026-09-27,7.9\n"
    d = cards({"mill": rolls}, series, {"data/tables/prices_2026.csv": quiet})
    code, out = origin(d, "check")
    check(code == 1 and "butter: nothing between 2026-08-17 and 2026-09-27" in out and "2026-07-08 and" not in out, "forty days without a line are allowed, forty-one are not", out)
    listed = '[names]\nwritten = 2026-07-05\nlist = ["butter", "milk"]\n'
    d = cards({"mill": rolls}, listed + series.replace("days = 40", "days = 60\nlisted = true"), {"data/tables/prices_2026.csv": quiet})
    code, out = origin(d, "check")
    check(code == 1 and "flour stands in data/tables/prices_*.csv, and not on the list" in out and "begins on 2026-07-01. Who was gone before" in out, "a name that nobody has listed, and a list from after the first day", out)
    put(d, "docs/ORIGIN.toml", read(d, "docs/ORIGIN.toml").replace('"milk"]', '"flour"]'))
    code, out = origin(d, "check")
    check(code == 1 and "flour: the last line is of 2026-07-08. Is it gone?" in out, "a name that has fallen silent", out)
    put(d, "docs/ORIGIN.toml", read(d, "docs/ORIGIN.toml").replace('"flour"]', '"flour"]\ngone = { flour = 2026-07-09 }'))
    check(origin(d, "check")[0] == 0, "until somebody has written down that it is gone")


def test_origin_travels():
    """The card stands beside the first number, and not beside every one."""
    d = cards({"till": SALES_CARD}, '[[was]]\nname = "Market"\nfrom = 2026-10-01\nis = "the new shop"\nwas = "a stall"\n\n[[was]]\nname = "Station"\nfrom = 2026-10-01\nis = "a"\nwas = "b"\n',
              {"data/incoming/till/2026-10-06.csv": SALES, "data/incoming/till/2026-10-07.csv": SALES, "data/incoming/visitors.csv": "x\n", "notes.md": "x\n"})

    def hook(command=None, session="s1", **given):
        call = {"session_id": session, "cwd": d, "tool_name": "Bash" if command else "Read", "tool_input": {"command": command} if command else given}
        code, out = run([PY, "tools/with_answer.py", "hook"], d, None, json.dumps(call))
        return (json.loads(out)["hookSpecificOutput"]["additionalContext"] if out.strip() else "") if code == 0 else f"exit {code} {out}"
    first = hook("python3 count.py data/incoming/till/2026-10-06.csv | head")
    check("comes from till. Complete? a line is missing when" in first and "We may NOT: show others the thing itself; put it into something" in first and "Market: since 2026-10-01 it is the new shop" in first and "Station" not in first,
          "whoever opens a file gets its card, and the names that stand in it", first)
    check(hook("cat data/incoming/till/2026-10-07.csv") == "", "once, and not every time")
    check("comes from till" in hook("cat data/incoming/till/2026-10-07.csv", "s2"), "another agent gets it as well")
    check("comes from till" in hook(None, "s3", file_path=os.path.join(d, "data/incoming/till/2026-10-07.csv")), "reading it without a program is the same")
    check("comes from till" in hook("wc -l data/incoming/till/*.csv", "s4"), "many files at once")
    out = hook("cat data/incoming/visitors.csv")
    check("has no card" in out and "Do not use a number out of it" in out, "a file without a card", out)
    check(hook("cat notes.md") == "" and hook("ls") == "" and hook("cat data/incoming/till/2099-01-01.csv", "s5") == "", "everything else is quiet")
    for f in os.listdir(os.path.join(d, "ops", "origin", "shown")):
        os.utime(os.path.join(d, "ops", "origin", "shown", f), (time.time() - 7300, time.time() - 7300))
    check("comes from till" in hook("cat data/incoming/till/2026-10-07.csv"), "after two hours it comes once more")
    put(d, "docs/WITH_ANSWER.tsv", "program\tsays\twhy\tsince\ncount.py\tEuros, not cents.\tL-1\t2026-10-01\n")
    out = hook("python3 count.py data/incoming/till/2026-10-06.csv", "s6")
    check("Euros, not cents." in out and "comes from till" in out, "beside what hangs on the program", out)
    os.remove(os.path.join(d, "docs/ORIGIN.toml"))
    check(hook("python3 count.py data/incoming/till/2026-10-06.csv", "s7").count("\n") == 1, "a project without this page has only that")
    os.remove(os.path.join(d, "tools/origin.py"))
    check("Euros" in hook("python3 count.py x", "s8"), "and one without this program too")


def test_origin_kit():
    d, _, _ = new_project()                              # one of its own: another test may have put a table into the shared one
    code, out = run([PY, "tools/origin.py", "check"], d)
    check(code == 0 and "nothing has come in from outside yet" in out, "in a new project nothing has come in yet", out)
    text = "\n".join(line[2:] if line.startswith("# ") and re.match(r"# (\[|[a-z_]+ +=)", line) else line for line in read(d, "docs/ORIGIN.toml").splitlines())
    e = cards({}, text)
    code, out = origin(e, "check")
    check(code == 1 and "till: no file of it is here" in out and "no source called bank" not in out or code == 2 and "no source called bank" in out, "the page's own example can be read, once the hash signs are gone", out)
    code, out = run([PY, os.path.join(STARTER, "examples", "whose_numbers", "play.py")], d)
    check(code == 0 and "a mixed day" in out and "PASS: 3 sources, 5 files" in out, "the bakery's example plays", out)


# ---------- when the AI is away (book chapters 3 and 24) ----------
WEEK = "You've hit your weekly limit \u00b7 resets Dec 13 at 10am (Europe/Berlin) \u00b7 out of usage credits"      # word for word, 9 December 2026
SAID = "A Result line is here.\nResult: done"
FOR_EVER = 14400                                     # nobody asks again before the time that the sentence names


def glass(round_at=None, **more):
    """The bakery, and in the AI's place a program that says what stands in scratch/says.txt (or says_<member>.txt), and ends with the number on its first line.
    Without the keeper, whose first round of the day takes 15 seconds: what it finds comes as a message in its name"""
    d, _, _ = new_project()
    shutil.rmtree(os.path.join(d, "tools", "proc"))
    put(d, "scratch/ai.sh", '#!/bin/sh\nf=scratch/says_$1.txt; [ -f $f ] || f=scratch/says.txt\ntail -n +2 $f\nexit "$(head -n 1 $f)"\n', executable=True)
    page = read(d, "team.toml")
    for name, value in more.items():
        page, n = re.subn(rf"(?m)^{name} = [^#\n]*", f"{name} = {json.dumps(value)}   ", page)
        assert n == 1, name
    if round_at is not None:
        assert "# How an alarm reaches you" in page
        page = page.replace("# How an alarm reaches you", '[[inbox.duty]]\nname = "round"\ntitle = "the round"\nmember = "maestro"\n'
                            f'every_hour_at = {round_at}\ntext = "Go round the house."\n\n# How an alarm reaches you', 1)
    put(d, "team.toml", page)
    pours(d, SAID)
    return d


def pours(d, says, ends=0, who=""):
    put(d, f"scratch/says{'_' * bool(who)}{who}.txt", f"{ends}\n{says}\n")


def write_to(d, *who, frm="archie", subject="please count"):
    for member in who:
        run([PY, "tools/inbox.py", "send", frm, member, subject, "--text", "Six loaves were left."], d)


def mail_rows(d):
    return [x.split("\t") for x in read(d, "ops/inbox/LEDGER.tsv").splitlines()[1:]] if os.path.isfile(os.path.join(d, "ops/inbox/LEDGER.tsv")) else []


def minute(d, *times):
    """The mail's minute, at each of these times. Who was started, in order"""
    before = len(mail_rows(d))
    for now in times:
        code, out = run([PY, "tools/inbox.py", "tick", "--now", now, "--starter", os.path.join(d, "scratch", "ai.sh")], d)
        assert code == 0, out
        for f in os.listdir(os.path.join(d, "work")):
            p = os.path.join(d, "work", f, "HANDBACK.txt")
            for _ in range(100):
                if not os.path.isfile(p) or "rc=" in open_text(p):
                    break
                time.sleep(0.02)
    return [r[2] for r in mail_rows(d)[before:] if r[1] == "start"]


def letters(d, who):
    box = os.path.join(d, "ops", "inbox", who)
    return [open_text(os.path.join(box, f)) for f in sorted(os.listdir(box)) if f.endswith(".md")] if os.path.isdir(box) else []


def subjects(d, who):
    return [re.search(r"(?m)^Subject: (.*)$", x).group(1) for x in letters(d, who)]


def is_away(d, *words, now=None, env=None):
    return run([PY, "tools/ai_away.py", *(["--now", now] if now else []), *words], d, env)


def test_ai_away_reads():
    d = bakery()
    for said, sentence, words in (
            ("2026-12-09T10:02:16Z", WEEK, "The AI is used up. It names a time: Sunday 13 December, 09:00, in 3 days 22 hours."),
            ("2026-12-09T10:02:16Z", "You\u2019ve hit your session limit \u00b7 resets 3:45pm (Europe/Berlin)", "The AI is used up. It names a time: 14:45, in 4 hours 42 minutes."),
            ("2026-12-09T10:02:16Z", "Usage limit reached \u00b7 limit resets 11am (Europe/Berlin)", "names a time: 10:00, in 0 minutes."),
            ("2026-12-09T10:02:16Z", "You've hit your session limit \u00b7 resets 9am (Europe/Berlin)", "names a time: Thursday 10 December, 08:00, in 21 hours 57 minutes."),
            ("2026-12-30T10:00:00Z", "You've hit your weekly limit \u00b7 resets Jan 2, 9:30am (Europe/Berlin)", "names a time: Saturday 2 January, 08:30, in 2 days 22 hours."),
            ("2027-01-01T00:05:00Z", "You've hit your weekly limit \u00b7 resets Dec 31 at 11:59pm (UTC)", "names a time: Thursday 31 December, 23:59, in 0 minutes."),
            ("2028-02-27T10:00:00Z", "You've hit your weekly limit \u00b7 resets Feb 29 at 10am (UTC)", "names a time: Tuesday 29 February, 10:00, in 2 days."),
            ("2026-12-09T10:02:16Z", "You've hit your Opus limit \u00b7 resets 12am (UTC)", "Opus is used up. It names a time: Thursday 10 December, 00:00, in 13 hours 57 minutes."),
            ("2026-12-09T10:02:16Z", "Usage limit reached \u00b7 Opus limit resets 3:45pm (UTC)", "Opus is used up. It names a time: 15:45, in 5 hours 42 minutes."),
            ("2026-12-09T10:02:16Z", "You've reached your usage limit for Fable 5.2", "Fable is used up. It names no time that I can read"),
            ("2026-12-09T10:02:16Z", "You've hit your weekly limit \u00b7 resets 5pm (UTC) \u00b7 try Sonnet", "The AI is used up. It names a time: 17:00"),
            ("2026-12-09T10:02:16Z", "Out of usage credits \u00b7 resets 12pm (UTC)", "names a time: 12:00, in 1 hour 57 minutes."),
            ("2026-12-09T10:02:16Z", "You've reached your usage limit. Try again in 3 days, 4 hours and 9 minutes.", "names a time: Saturday 12 December, 14:11, in 3 days 4 hours."),
            ("2026-12-09T10:02:16Z", "Usage credits ran out before the response was finished", "The AI is used up. It names no time that I can read"),
            ("2026-12-09T10:02:16Z", "Credit balance is too low", "The AI is used up. It names no time that I can read. One member asks again every 60 minutes."),
            ("2026-12-09T10:02:16Z", "You've hit your weekly limit \u00b7 resets 5pm (Moon/Base)", "names no time that I can read"),
            ("2026-12-09T10:02:16Z", "You've hit your weekly limit \u00b7 resets 13", "names no time that I can read"),
            ("2026-12-09T10:02:16Z", "You've hit your weekly limit \u00b7 resets 25:00", "names no time that I can read"),
            ("2026-12-09T10:02:16Z", "You've hit your weekly limit \u00b7 resets Mar 30 at 10am (UTC)", "names no time that I can read"),
            ("2026-12-09T10:02:16Z", "API Error: Repeated 529 Overloaded errors", "The AI is not answering. It names no time that I can read. One member asks again every 10 minutes."),
            ("2026-12-09T10:02:16Z", "Unable to connect to API (ENOTFOUND)", "The AI is not answering."),
            ("2026-12-09T10:02:16Z", "API Error: 500 Internal server error (opus)", "The AI is not answering."),
            ("2026-12-09T10:02:16Z", "Opus 5.6 is experiencing high load", "Opus is not answering.")):
        code, out = is_away(d, "read", sentence, now=said)
        check(code == 0 and words in out, f"it understands: {sentence}", out)
    for sentence in ("The old log says: You've hit your weekly limit", "Result: the oven has hit its limit", "Reached max turns (40)", "It was used up, resets 5pm (UTC)"):
        code, out = is_away(d, "read", sentence)
        check(code == 1 and "does not say that the AI is away" in out, f"and this is something else: {sentence}", out)
    check(not os.path.exists(os.path.join(d, "ops/ai_away/LEDGER.tsv")), "reading a sentence writes nothing down")
    d = glass(used_up=["the oven's own AI is asleep"], silent=["nobody picks up"])
    check(["used up" in is_away(d, "read", "The oven's own AI is asleep, resets 5pm (UTC)")[1], "not answering" in is_away(d, "read", "Nobody picks up.")[1]] == [True, True],
          "the sentences of another AI stand in team.toml")


def test_ai_away_waits():
    d = glass(round_at=50, by_hand=["my own session in the second window"], look_again_minutes=FOR_EVER)
    minute(d, "2026-12-09T09:51:00Z")                     # from now on the round goes out every hour
    pours(d, WEEK, 1)
    write_to(d, "nitpick", "tally", "doc")
    first, second = minute(d, "2026-12-09T10:02:08Z"), minute(d, "2026-12-09T10:03:08Z")
    events = [r[1] for r in mail_rows(d)]
    check(first == ["doc", "tally", "nitpick"] and second == [] and events.count("away") == 3 and not {"failed", "undelivered"} & set(events), "three runs say that the AI is used up: nobody has failed", (first, second, events))
    back = letters(d, "doc") + letters(d, "tally") + letters(d, "nitpick")
    check(len(back) == 3 and all("\nTries: 0\n" in x and x.count("a part of it may be done") == 1 for x in back), "their messages wait again, no try is counted, and each says that a part may be done", back)
    told = letters(d, "owner")
    check(len(told) == 1 and "Subject: The AI is used up since 10:03\n" in told[0] and "back at Sunday 13 December, 09:02, in 3 days 22 hours" in told[0] and WEEK in told[0]
          and "doc (1), tally (1), nitpick (1)" in told[0] and "- my own session in the second window" in told[0] and "The programs go on" in told[0], "the owner hears it once, with everything", told)
    write_to(d, "caretaker", frm="keeper", subject="the backup has failed")
    write_to(d, "tidy", frm="keeper", subject="the disk is nearly full")
    write_to(d, "tidy", subject="have a look when you can")
    minute(d, "2026-12-09T10:04:08Z", "2026-12-09T10:05:08Z")
    told = letters(d, "owner")
    check(len(told) == 2 and subjects(d, "owner").count("while the AI is away: the backup has failed, and 1 more") == 1 and "the disk is nearly full (for tidy: ops/inbox/tidy/" in "".join(told)
          and "have a look when you can" not in "".join(told), "what a program finds in that time goes to the owner as well, once", told)
    late = minute(d, "2026-12-09T10:10:08Z", "2026-12-09T10:45:08Z", "2026-12-09T11:10:08Z", "2026-12-10T10:10:08Z", "2026-12-13T09:01:00Z")
    rows = mail_rows(d)
    check(late == [] and not any(r[1] == "duty" for r in rows) and not letters(d, "maestro") and any(r[1] == "flow" and "not looked" in r[5] for r in rows) and len(letters(d, "owner")) == 2,
          "for four days nobody is started, no round goes out and nothing is told as stuck", rows)
    page = read(d, "ops/board/index.html")
    check("The AI is used up, it says until 09:02. Nobody is started until then. The programs go on." in page, "the owner's page says it at the top")
    code, out = is_away(d, "now", now="2026-12-13T09:01:00Z")
    check(code == 75 and "in this order: caretaker (1), doc (1), tally (1), nitpick (1), tidy (2)" in " ".join(out.split()), "and so does the program, with who comes first", out)
    pours(d, SAID)
    turns = [minute(d, f"2026-12-13T09:{m:02d}:00Z") for m in (2, 3, 6, 7, 8, 12, 17, 22, 27)]
    check(turns == [["caretaker"], [], [], ["maestro"], [], ["doc"], ["tally"], ["nitpick"], ["tidy"]], "afterwards one starts every five minutes, those named first before the others", turns)
    rows = mail_rows(d)
    rounds = [r for r in rows if r[1] == "duty"]
    round_text = "".join(open_text(os.path.join(d, "work", f, "messages", m)) for f in os.listdir(os.path.join(d, "work")) if "inbox-maestro" in f for m in os.listdir(os.path.join(d, "work", f, "messages")))
    check(len(rounds) == 1 and "slot 2026-12-13T08:50:00Z" in rounds[0][5] and "This one round stands for all that were missed" in round_text and not any(r[1] == "missed" for r in rows),
          "one round goes out for the ninety that were missed", (rounds, round_text))
    check("the AI is back" not in subjects(d, "owner"), "that it is back is said when everybody has had a turn", subjects(d, "owner"))
    write_to(d, "doc", "tally", "nitpick")
    both = minute(d, "2026-12-13T09:37:00Z", "2026-12-13T09:38:00Z")
    check(both == ["doc", "tally", "nitpick"] and subjects(d, "owner").count("the AI is back") == 1 and "my own session" in letters(d, "owner")[-1], "then all may start at once again, and the owner hears what has to be woken by hand", (both, subjects(d, "owner")))
    minute(d, "2026-12-13T09:45:00Z")
    check(len(letters(d, "owner")) == 3 and "The programs go on." not in read(d, "ops/board/index.html"), "and that is all the owner hears", subjects(d, "owner"))
    code, out = is_away(d, "past", now="2026-12-14T09:00:00Z")
    check(code == 0 and "Wednesday 9 December, 10:03 to Sunday 13 December, 09:02, 3 days 22 hours: the AI was used up. 3 runs ran into it, and caretaker started first afterwards" in out and "1 time" in out, "the list says how often, for how long, and who came first", out)


def test_ai_away_still_empty():
    d = glass(look_again_minutes=FOR_EVER)
    pours(d, WEEK, 1)
    write_to(d, "doc", "tally")
    minute(d, "2026-12-09T10:02:00Z", "2026-12-09T10:03:00Z")
    pours(d, "You've hit your weekly limit \u00b7 resets Dec 13 at 3pm (Europe/Berlin)", 1)
    got = [minute(d, f"2026-12-13T{t}:00Z") for t in ("09:02", "09:03", "09:07", "13:59")]
    twice = letters(d, "doc")[0]
    check(twice.count("a part of it may be done") == 1 and "\nTries: 0\n" in twice, "a message that has met it twice says so once", twice)
    got.append(minute(d, "2026-12-13T14:02:00Z"))
    check(got == [["doc"], [], [], [], ["doc"]] and len(letters(d, "owner")) == 1, "when it is still empty, only one run finds out, and the owner is not told a second time", (got, subjects(d, "owner")))
    code, out = is_away(d, "past", now="2026-12-13T13:59:00Z")
    check("until now: the AI was used up. 3 runs ran into it" in out and "1 time" in out, "it is one time without the AI, not two", out)
    pours(d, SAID)
    minute(d, "2026-12-13T14:03:00Z", "2026-12-13T14:07:00Z", "2026-12-13T14:08:00Z")
    pours(d, WEEK.replace("13", "20"), 1)
    write_to(d, "doc")
    minute(d, "2026-12-17T10:00:00Z", "2026-12-17T10:01:00Z")
    code, out = is_away(d, "past", now="2026-12-18T10:00:00Z")
    check("2 times" in out and "Thursday 17 December, 10:01 until now" in out and len(letters(d, "owner")) == 2, "four days later it is another time, and the owner hears it again", (out, subjects(d, "owner")))
    session = "You've hit your session limit \u00b7 resets 3:45pm (Europe/Berlin)"
    for two in ((session, WEEK), (WEEK, session)):
        d = glass(look_again_minutes=FOR_EVER)
        for who, said in zip(("doc", "tally"), two):
            put(d, "scratch/run.txt", f"{said}\nrc=1\n")
            is_away(d, "look", who, "scratch/run.txt", now="2026-12-09T10:02:00Z")
        code, out = is_away(d, "now", now="2026-12-09T20:00:00Z")
        check(code == 75 and "back at Sunday 13 December, 09:02" in out, f"of two limits in the same minute the longer wait holds, also when it is heard {'last' if two[1] == WEEK else 'first'}", (code, out))


def test_lessons_from_nothing():
    """A new project has learned nothing yet: the program says so, and the first lesson begins the table"""
    d, _, _ = new_project()
    ask = lambda *a: run([PY, "tools/lessons.py", *a], d)  # noqa: E731
    check(ask("check") == (0, "all PASS (no lesson is filed yet)\n") and "0 lessons: nothing filed yet" in ask("brief", "flour")[1] and "0 lessons: none matches" in ask("find", "flour")[1],
          "in a new project nothing has been learned, and that is no fault")
    code, out = ask("learn", "doc", "keep", "Weigh the flour twice", "work/bread/TRIES.md")
    check(code != 0 and "must be a file in the project" in out and not os.path.exists(os.path.join(d, "lessons", "LESSONS.tsv")), "a lesson without its evidence is not filed, and leaves nothing behind", out)
    put(d, "work/bread/TRIES.md", "- run_001: weighed twice, no lumps\n")
    code, out = ask("learn", "doc", "keep", "Weigh the flour twice", "work/bread/TRIES.md")
    check(code == 0 and "filed L-001 (keep, provisional, from doc)" in out and "Weigh the flour twice" in read(d, "lessons/LESSONS.md") and ask("check") == (0, "all PASS (1 lesson)\n"),
          "the first lesson begins the table and prints the page", out)
    check("L-001 hint (provisional" in ask("brief", "flour")[1] and "evidence: work/bread/TRIES.md" in ask("find", "flour")[1], "and whoever begins the next job on it hears it as a hint, with its evidence")
    os.remove(os.path.join(d, "work", "bread", "TRIES.md"))
    code, out = ask("check")
    check(code == 1 and "L-001: its evidence work/bread/TRIES.md is gone" in out, "a lesson whose evidence is gone fails", out)


def test_ai_away_asks_again():
    """On 20 December the sentence named a time two days away, and an hour later the runs worked again"""
    d = glass(round_at=10)
    minute(d, "2026-12-20T13:11:00Z")                     # from now on the round goes out every hour
    far = "You've hit your weekly limit \u00b7 resets Dec 22 at 10am (UTC)"
    pours(d, far, 1)
    write_to(d, "doc", "tally")
    write_to(d, "caretaker", frm="keeper", subject="the backup has failed")
    minute(d, "2026-12-20T13:20:00Z", "2026-12-20T13:21:00Z")
    told = letters(d, "owner")
    check(len(told) == 2 and any("back at Tuesday 22 December, 10:02" in x and "That is not always true, so one member asks again every 60 minutes: the next one asks at 14:21. Nobody else" in x for x in told),
          "the owner hears what the sentence says, and that somebody asks before that", told)
    code, out = is_away(d, "may", "doc", now="2026-12-20T14:20:00Z")
    check(code == 75 and "it says until Tuesday 22 December, 10:02, and one member asks again at 14:21" in out, "and so does everybody who waits", out)
    got = [minute(d, f"2026-12-20T{t}:00Z") for t in ("14:20", "14:21")]
    asks = read(d, "ops/board/index.html")
    got += [minute(d, f"2026-12-20T{t}:00Z") for t in ("14:22", "14:27", "15:21")]
    check(got == [[], ["caretaker"], [], [], []] and "The AI was used up, and one member asks now whether it is back." in asks, "after an hour one of them asks, alone, and hears the same", got)
    pours(d, SAID)
    got = [minute(d, f"2026-12-20T{t}:00Z") for t in ("15:22", "15:23", "15:27", "15:32", "15:37")]
    check(got == [["caretaker"], [], ["maestro"], ["doc"], ["tally"]], "after two hours it is back, two days before the time that it named, and one starts after the other", got)
    rounds = [r for r in mail_rows(d) if r[1] == "duty" and r[0] > "2026-12-20T13:21"]
    check([r[1] for r in mail_rows(d)].count("superseded") == len(rounds) - 1 and len(rounds) == 2, "of the rounds that were missed only the newest one waits", rounds)
    minute(d, "2026-12-20T15:47:00Z")
    check("The programs go on." not in read(d, "ops/board/index.html") and is_away(d, "now", now="2026-12-20T15:48:00Z") == (0, "The AI is there.\n") and len(letters(d, "owner")) == 2,
          "then nobody waits any longer for the time that it named", is_away(d, "now", now="2026-12-20T15:48:00Z"))
    code, out = is_away(d, "past", now="2026-12-20T16:00:00Z")
    check("13:21 to 15:22, 2 hours 1 minute: the AI was used up. 4 runs ran into it, and caretaker started first afterwards" in out, "the list says when it was really back", out)
    pours(d, "You've hit your weekly limit \u00b7 resets Dec 22 at 10am (UTC)", 1)
    write_to(d, "doc")
    minute(d, "2026-12-21T08:00:00Z", "2026-12-21T08:01:00Z")
    check("2 times" in is_away(d, "past", now="2026-12-21T08:30:00Z")[1], "and the next morning it is another time, though the first one named a later day")
    pours(d, "You've hit your session limit \u00b7 resets 9:30am (UTC)", 1)
    minute(d, "2026-12-21T09:01:00Z", "2026-12-21T09:02:00Z")
    check("it says until 09:32, and one member" in is_away(d, "may", "tally", now="2026-12-21T09:03:00Z")[1] or "used up until 09:32" in is_away(d, "may", "tally", now="2026-12-21T09:03:00Z")[1],
          "what the last one heard who asked is what holds", is_away(d, "may", "tally", now="2026-12-21T09:03:00Z"))


def test_ai_away_not_counted():
    """Here a member may start twice in an hour. A run that heard only that the AI is used up did no work, and does not count"""
    d = glass(max_starts_per_hour=2, look_again_minutes=10)
    pours(d, "You've hit your session limit \u00b7 resets 11:50pm (UTC)", 1)
    write_to(d, "doc")
    got = [minute(d, f"2026-12-07T{a}:00Z", f"2026-12-07T{b}:00Z") for a, b in (("22:00", "22:01"), ("22:11", "22:12"), ("22:22", "22:23"), ("22:33", "22:34"), ("22:44", "22:45"))]
    check(got == [["doc"]] * 5 and not any(r[1] == "held" for r in mail_rows(d)), "it asks five times in an hour, though two starts an hour are allowed", (got, mail_rows(d)))
    pours(d, SAID)
    got = [minute(d, "2026-12-07T22:55:00Z", "2026-12-07T22:56:00Z")]
    write_to(d, "doc")
    got.append(minute(d, "2026-12-07T22:57:00Z", "2026-12-07T22:58:00Z"))
    write_to(d, "doc")
    got.append(minute(d, "2026-12-07T22:59:00Z"))
    check(got == [["doc"], ["doc"], []] and [r[1:3] for r in mail_rows(d) if r[1] == "held"] == [["held", "doc"]], "and the runs that did work count as before", (got, mail_rows(d)))


def test_ai_away_silent():
    d = glass()
    pours(d, "", 124)
    write_to(d, "doc", "tally")
    got = [minute(d, f"2026-12-07T{t}:00Z") for t in ("23:00", "23:01", "23:05", "23:10")]
    check(got == [["doc", "tally"], [], [], []] and not letters(d, "owner"), "it gives no answer at all: everybody waits ten minutes, and that is not worth a message", (got, subjects(d, "owner")))
    pours(d, "API Error: Repeated 529 Overloaded errors", 1)
    got = [minute(d, f"2026-12-07T{t}:00Z") for t in ("23:11", "23:12", "23:22", "23:23")]
    check(got == [["doc"], [], ["doc"], []] and subjects(d, "owner") == ["The AI is not answering since 23:01"] and "Nobody knows until when." in letters(d, "owner")[0] and "one member asks again every 10 minutes: the next one asks at 23:33" in letters(d, "owner")[0],
          "one member tries again every ten minutes, and after half an hour the owner hears it", (got, letters(d, "owner")))
    pours(d, SAID)
    got = [minute(d, f"2026-12-07T{t}:00Z") for t in ("23:33", "23:34", "23:38", "23:49")]
    check(got == [["doc"], [], ["tally"], []] and not any(r[1] in ("failed", "undelivered") for r in mail_rows(d)), "when it answers again, they go on", (got, mail_rows(d)))


def test_ai_away_one_model():
    d = glass(round_at=10, look_again_minutes=FOR_EVER)
    pours(d, "You've hit your Opus limit \u00b7 resets 3pm (UTC)", 1, "doc")
    write_to(d, "doc", "tally")
    minute(d, "2026-12-09T10:08:00Z", "2026-12-09T10:09:00Z")
    pours(d, SAID, 0, "doc")
    write_to(d, "tally", "maestro")
    got = minute(d, "2026-12-09T10:10:00Z", "2026-12-09T11:10:30Z")
    check(got == ["tally"] and sum(r[1] == "duty" for r in mail_rows(d)) == 0, "when one model is used up, those who work with another one go on, and the others get no round", (got, mail_rows(d)))
    check("Nobody else is started who works with Opus" in letters(d, "owner")[0] and is_away(d, "now", now="2026-12-09T11:00:00Z")[0] == 0, "the owner hears for whom it holds", letters(d, "owner"))
    put(d, ".claude/agents/tally.md", re.sub(r"(?m)^model:.*\n", "", read(d, ".claude/agents/tally.md")))
    write_to(d, "tally")
    check(minute(d, "2026-12-09T11:12:00Z") == [], "a member whose page names no model waits too: it may be this one")
    check(minute(d, "2026-12-09T15:02:00Z") == ["maestro"], "and at three o'clock it goes on")


def test_ai_away_keeps_a_rest():
    d = glass(how_full=["cat", "scratch/full.txt"], keep_for_first=80)
    put(d, "scratch/full.txt", "Current session: 12% used\nCurrent week (all models): 87.5% used, resets Dec 13\n")
    write_to(d, "doc", "caretaker")
    got = minute(d, "2026-12-09T10:00:00Z")
    code, out = is_away(d, "now", now="2026-12-09T10:01:00Z")
    check(got == ["caretaker"] and code == 0 and "87.5% of it is used. From 80% on only these start: caretaker, maestro." in out, "the last part is kept for those who come first", (got, out))
    code, out = is_away(d, "may", "doc", now="2026-12-09T10:01:00Z")
    check(code == 75 and "87.5% of the AI is used, and the rest is kept for caretaker, maestro" in out, "and the others hear why they wait", out)
    put(d, "scratch/full.txt", "3% used\n")
    check(minute(d, "2026-12-09T10:14:00Z") == [] and minute(d, "2026-12-09T10:15:00Z") == ["doc"], "it is asked every quarter of an hour")
    page = read(d, "team.toml")
    for hour, command in ((11, ["no-such-command"]), (12, ["sh", "-c", "echo 99%; exit 1"])):
        put(d, "team.toml", page.replace('["cat", "scratch/full.txt"]', json.dumps(command)))
        write_to(d, "doc")
        check(minute(d, f"2026-12-09T{hour}:31:00Z") == ["doc"] and "nobody knows: the command how_full in team.toml has printed no percentage" in is_away(d, "now", now=f"2026-12-09T{hour}:31:00Z")[1],
              f"a command that does not work holds nobody back, and the page says so: {command[0]}")
    put(d, "team.toml", page)
    put(d, "scratch/full.txt", "93% used\n")
    pours(d, "You've hit your session limit \u00b7 resets 2pm (UTC)", 1)
    write_to(d, "caretaker")
    minute(d, "2026-12-09T13:00:00Z", "2026-12-09T13:01:00Z")
    pours(d, SAID)
    write_to(d, "doc")
    check(minute(d, "2026-12-09T14:02:00Z", "2026-12-09T14:03:00Z") == ["caretaker"] and minute(d, "2026-12-09T14:07:00Z") == [] and "tried\tdoc" not in read(d, "ops/ai_away/LEDGER.tsv"),
          "who has to leave the rest to others takes no turn from them", read(d, "ops/ai_away/LEDGER.tsv"))


def test_ai_away_back():
    d = glass()
    pours(d, WEEK, 1)
    write_to(d, "doc", "tally")
    minute(d, "2026-12-09T10:02:00Z", "2026-12-09T10:03:00Z")
    pours(d, SAID)
    fenced = {"SANDBOX_RUNTIME": "1"}
    for words in (("back", "--by", "doc"), ("may", "doc"), ("look", "doc", "scratch/says.txt")):
        code, out = is_away(d, *words, now="2026-12-09T11:00:00Z", env=fenced)
        check(code == 2 and "not for an agent" in out, f"an agent cannot say {words[0]}", out)
    check(is_away(d, "back", "--by", " ")[0] == 2 and minute(d, "2026-12-09T11:01:00Z") == [], "and nobody can say it without a name")
    code, out = is_away(d, "back", "--by", "ada", now="2026-12-09T11:02:00Z")
    got = [minute(d, f"2026-12-09T11:{m}:00Z") for m in ("02", "03", "07")]
    check(code == 0 and "every 5 minutes" in out and got == [["doc"], [], ["tally"]], "the owner says that it is back, and one starts after the other", (out, got))
    check("It was not away" in is_away(d, "back", "--by", "ada", now="2026-12-09T11:30:00Z")[1], "when it is there already, nothing is written")


def test_ai_away_not_fooled():
    d = glass()
    for n, (says, ends, event) in enumerate(((f"I have read the old log.\nIt says: {WEEK}", 1, "failed"), (f"{WEEK}\nThat is what I found in the log.", 0, "done"),
                                             (WEEK + "\nline" * 12, 1, "failed"), ("The oven is hot.", 1, "failed"), (WEEK + "\nkeep_record: kept it\nstart_agent: the run ended with exit 1", 1, "away"))):
        pours(d, says, ends)
        write_to(d, "doc", subject=f"job {n}")
        minute(d, f"2026-12-09T1{n}:20:00Z", f"2026-12-09T1{n}:21:00Z")
        for f in letters(d, "doc"):
            shutil.rmtree(os.path.join(d, "ops", "inbox", "doc"), ignore_errors=True)
        last = [r[1] for r in mail_rows(d) if r[1] in ("done", "failed", "away")][-1]
        check(last == event, f"a run that says {says[:46]!r} and ends with {ends}: {event}", last)
    put(d, "scratch/old.txt", WEEK + "\nrc=1\n")
    shutil.rmtree(os.path.join(d, "ops", "ai_away"))
    code, out = is_away(d, "look", "doc", "scratch/old.txt", now="2026-12-10T10:00:00Z")
    check(code == 75 and "The AI is used up, it says until Sunday 13 December, 09:02. One member asks again at" in out, "a run that was started by hand can be looked at by hand", out)
    put(d, "scratch/old.txt", WEEK + "\nrc=0\n")
    check(is_away(d, "look", "doc", "scratch/old.txt")[0] == 0 and is_away(d, "look", "doc", "scratch/none.txt")[0] == 2, "one that ended well is nothing, and a file that is not there is no answer")


def test_ai_away_never_in_the_way():
    d = glass()
    for hour, text in enumerate(("raise RuntimeError('broken')\n", "def (\n", "import no_such_module\n", None), 10):
        if text is None:
            os.remove(os.path.join(d, "tools", "ai_away.py"))
        else:
            put(d, "tools/ai_away.py", text)
        shutil.rmtree(os.path.join(d, "ops", "inbox"), ignore_errors=True)
        write_to(d, "doc")
        got = minute(d, f"2026-12-09T{hour}:20:00Z", f"2026-12-09T{hour}:21:00Z")
        said = sum(r[1] == "ai_away_error" for r in mail_rows(d))
        check(got == ["doc"] and any(r[1] == "done" for r in mail_rows(d)) and said == (0 if text is None else 1), f"the mail goes on when the program is {'not there' if text is None else 'broken: ' + text.strip()}", (got, mail_rows(d)))


def test_ai_away_exam():
    if not shutil.which("zsh"):
        print("SKIP  the start script needs zsh, which this computer does not have")
        return
    d = glass()
    fake = os.path.join(folder(), "bin")
    env = {"PATH": fake + os.pathsep + os.environ["PATH"]}
    for says, ends, code, word in ((WEEK, 1, 75, "NOT TAKEN  sums: You've hit your weekly limit"), ("The oven is hot.", 1, 1, "FAIL  sums: no work/_canary/sums.csv; exit 1"), (WEEK, 0, 1, "FAIL  sums: no work/_canary/sums.csv")):
        put(fake, "claude", f"#!/bin/sh\ncat <<'X'\n{says}\nX\nexit {ends}\n", executable=True)
        got, out = run([PY, "tools/canary.py", "sums"], d, env)
        check(got == code and word in out and ("nobody has sat this exam" in out) == (code == 75), f"an exam, when the AI says {says[:24]!r} and ends with {ends}: exit {code}", out)
    put(d, "scratch/out.txt", "Credit balance is too low\nrc=1\n")
    is_away(d, "look", "doc", "scratch/out.txt")
    got, out = run([PY, "tools/canary.py", "sums"], d, env)
    check(got == 75 and "doc is not started: the AI is used up until" in out and [r.split(",")[6] for r in read(d, "docs/CANARY.csv").splitlines()[1:]] == ["NOT TAKEN", "FAIL", "FAIL", "NOT TAKEN"],
          "and while it is away, the exam is not even begun", (out, read(d, "docs/CANARY.csv")))


def test_ai_away_door():
    if not shutil.which("zsh"):
        print("SKIP  the start script needs zsh, which this computer does not have")
        return
    d = glass()
    fake = os.path.join(folder(), "bin")
    put(fake, "claude", "#!/bin/sh\necho STARTED\n", executable=True)
    env = {"PATH": fake + os.pathsep + os.environ["PATH"]}
    os.makedirs(os.path.join(d, "work", "t1"), exist_ok=True)
    put(d, "work/t1/TASK.md", "# a task\n")
    put(d, "scratch/out.txt", "Credit balance is too low\nrc=1\n")
    is_away(d, "look", "doc", "scratch/out.txt")
    code, out = run(["tools/start_agent.sh", "doc", "t1", "--night"], d, env)
    check(code == 75 and "STARTED" not in out and "doc is not started: the AI is used up until" in out and not os.path.exists(os.path.join(d, "ops/run_locks/doc.lock")), "the door starts nobody while the AI is away, and gives the lock back", out)
    code, out = run(["tools/start_agent.sh", "doc", "t1"], d, env)
    check(code == 0 and "STARTED" in out, "with the owner at the keyboard it opens: the owner sees the sentence", out)
    is_away(d, "back", "--by", "ada")
    code, out = run(["tools/start_agent.sh", "doc", "t1", "--night"], d, env)
    code2, out2 = run(["tools/start_agent.sh", "tally", "t1", "--night"], d, env)
    code3, out3 = run(["tools/start_agent.sh", "doc", "t1", "--night"], d, env)
    check(code == 0 and "STARTED" in out and code2 == 75 and "one starts after the other" in out2 and code3 == 0, "when it is back, the first one goes through, may come again, and the next one waits for its turn", (out, out2, out3))
    put(d, "tools/ai_away.py", "raise RuntimeError('broken')\n")
    code, out = run(["tools/start_agent.sh", "tally", "t1", "--night"], d, env)
    check(code == 0 and "STARTED" in out and "going on without it" in out, "a broken program never keeps anybody out", out)


def test_sheet_words():
    d = sheet_house()
    code, out = sheet(d)
    check(code == 0 and "stands   The till" in out and "stands   The guess" in out and "planned  The oven list" in out and "missing: the printer" in out and "stands   Bread is baked" in out,
          "a room whose proof holds stands, and one without a proof is planned", out)
    own = read(d, "data/guess/seen")
    check(own.startswith(os.path.realpath(tempfile.gettempdir())) or own.startswith(tempfile.gettempdir()) and not os.path.exists(own), "a proof gets an empty folder of its own", own)
    check(not os.path.exists(own), "and the folder is gone afterwards", own)
    page = read(d, "docs/SHEET.toml")
    for proof, word, what in ((["python3", "-c", "print('the till', 'is empty'); raise SystemExit(1)"], "the till is empty", "a proof that says no: planned, with its last line"),
                              (["no-such-program"], "FileNotFoundError", "a proof that is not there"), (["python3", "-c", "import time; time.sleep(30)"], "TimeoutExpired", "a proof that never ends"),
                              ([["python3", "-c", ""], ["python3", "-c", "raise SystemExit(3)"]], "without a word", "the second of two commands says no")):
        put(d, "docs/SHEET.toml", page.replace('proof = ["python3", "tools/till.py"]', "seconds = 2\nproof = " + json.dumps(proof)))
        code, out = sheet(d)
        check(code == 0 and "planned  The till" in out and word in out and "stands   The guess" in out, what, out)


def test_sheet_check():
    d = sheet_house()
    code, out = sheet(d, "check")
    check(code == 1 and "nobody has written docs/SHEET.md" in out, "before the first build the check asks for it", out)
    code, out = sheet(d, "build")
    page = read(d, "docs/SHEET.md")
    check(code == 0 and "PASS: 3 rooms, 4 programs, 3 of 4 stand" in out, "the sheet is written, and the house looks as it is drawn", out)
    check("loaf \\| roll" in page and '-->|"the sales of yesterday"|' in page and '"one number for each loaf roll"' in page and "class r2 planned" in page and "- a second shop" in page
          and "1. By June less than ten" in page and '(["The oven list<br/>planned"])' in page, "the page for people: a drawing, the rooms, the back, the goals and what is not built", page)
    check(sheet(d, "check")[0] == 0, "and the next night there is nothing to say")
    os.remove(os.path.join(d, "data", "sales", "monday.csv"))
    code, out = sheet(d, "check")
    check(code == 1 and "does not: The till" in out and "does not: The guess" in out and "The oven list" not in out, "what no longer stands is named the next morning", out)
    put(d, "data/sales/monday.csv", "12\n")
    put(d, "docs/SHEET.md", page.replace("**planned**. the printer", "**stands**"))
    code, out = sheet(d, "check")
    check(code == 1 and "does not: The oven list. the printer" in out, "a word that somebody has put there by hand is noticed", out)
    put(d, "docs/SHEET.md", page.replace("Prints the list", "Prints the whole list"))
    code, out = sheet(d, "check")
    check(code == 1 and "not the newest" in out, "and so is any other line", out)


def test_sheet_arrows():
    ways = {"a joined path": ('open(os.path.join(LAB, "data", "list", "a.txt"))\n', "data/list"),
            "a name for the folder": ('D = "data"\nopen(os.path.join(D, "list", "a.txt"))\n', "data/list"), "a name above the line that explains it": ('def f():\n    return open(D + "/list/a.txt")\n\n\nD = "data"\n', "data/list"),
            "a name in the middle of a path": ('D = "data"\nopen(f"{LAB}/{D}/list/{sys.argv[0]}.txt")\n', "data/list"), "a path with a slash": ('import pathlib\nopen(pathlib.Path("data") / "list" / "a.txt")\n', "data/list"),
            "a program that is started": ('import subprocess\nsubprocess.run(["sh", "tools/print.sh"])\n', "tools/print.sh"), "a program by its name alone": ('import os\nP = os.path.join(os.sep, "print.sh")\n', "tools/print.sh")}
    for what, (text, thing) in ways.items():
        code, out = sheet(sheet_house(**{"tools/till.py": TILL + text}), "check")
        check(code == 1 and "The till takes something from The oven list, and nobody has drawn it: tools/till.py" in out and thing in out, f"a connection that nobody has drawn: {what}", out)
    code, out = sheet(sheet_house(**{"tools/print.sh": "#!/bin/sh\npython3 tools/till.py\ncat data/sales/monday.csv\n"}), "check")
    check("The oven list takes something from The till, and nobody has drawn it: tools/print.sh reads or writes data/sales, and 1 more" in out, "a shell program is read too", out)
    code, out = sheet(sheet_house(**{"tools/till.py": TILL + "import guess\n"}), "check")
    check("The till takes something from The guess, and nobody has drawn it: tools/till.py imports tools/guess.py" in out, "so is what a program imports", out)
    d = sheet_house(**{"tools/till.py": TILL + "import guess\n"})
    for old, new, what in (('does = "Writes down what was sold"\n', 'does = "Writes down what was sold"\ntakes_from = ["The guess"]\n', "drawn"), ('does = "Writes down what was sold"\n', 'does = "Writes down what was sold"\ntakes_from = ["everybody"]\n', "a room that takes from everybody"),
                           ('does = "Says how much to bake"\n', 'does = "Says how much to bake"\nfor_all = true\n', "a room that is there for everybody")):
        e = sheet_house(**{"tools/till.py": TILL + "import guess\n", "docs/SHEET.toml": SHEET.replace(old, new)})
        code, out = sheet(e, "build")
        check(code == 0 and "PASS" in out, f"nothing to say: {what}", out)
    put(d, "tools/till.py", "this is ( no program\n")
    check("PASS" in sheet(d, "build")[1] or "does not" in sheet(d, "check")[1], "a program that cannot be read stops nothing")


def test_sheet_programs():
    d = sheet_house(**{"tools/new.py": ""})
    code, out = sheet(d, "check")
    check(code == 1 and "tools/new.py stands in no room" in out, "a program that stands in no room", out)
    d = sheet_house(**{f"tools/new{i}.py": "" for i in range(15)})
    check("and 3 more in no room" in sheet(d, "check")[1], "a long list is cut, and says so")
    d = sheet_house(**{"docs/SHEET.toml": SHEET.replace('"tools/print.sh"', '"tools/print.sh", "tools/till.py"')})
    check("tools/till.py stands in two rooms: The till and The oven list" in sheet(d, "check")[1], "one program, two rooms")
    d = sheet_house(**{"docs/SHEET.toml": SHEET.replace('"tools/print.sh"', '"tools/[!s]*.*"')})
    code, out = sheet(d, "build")
    check(code == 0, "a program that a room names goes before one that a pattern finds", out)
    os.makedirs(os.path.join(d, "tools", "inside"))
    os.rename(os.path.join(d, "tools", "till.py"), os.path.join(d, "tools", "inside", "till.py"))
    os.symlink("inside/till.py", os.path.join(d, "tools", "till.py"))
    code, out = sheet(d, "touches", "tools/till.py")
    check(code == 0 and "tools/inside/till.py belongs to: The till" in out, "a pointer and the program behind it are one", out)


def test_sheet_touches():
    d = sheet_house()
    code, out = sheet(d, "touches", "tools/sums.py")
    check(code == 0 and "belongs to: The guess" in out and "imports          tools/guess.py   (The guess)" in out and "Further on, everything in these rooms hangs on it: The oven list" in out, "who uses a program, and which rooms come after it", out)
    code, out = sheet(d, "touches", "data/sales")
    check(code == 0 and "reads or writes  tools/till.py" in out and "The guess, The oven list" in out, "the same for a folder", out)
    code, out = sheet(d, "touches", "data/guess/today.txt")
    check(code == 0 and "tools/print.sh   (The oven list)" in out and "tools/guess.py" not in out, "for one file only those who name this file", out)
    code, out = sheet(sheet_house(**{"tools/sums.py": 'import os\n\n\ndef f(where):\n    return open(os.path.join(where, "today.txt"))\n'}), "touches", "data/guess/today.txt")
    check("perhaps          tools/sums.py" in out and "reads or writes  tools/print.sh" in out, "and those who name it, and not where it lies", out)
    code, out = run([PY, os.path.join(d, "tools", "sheet.py"), "touches", "sales"], os.path.join(d, "data"))
    check(code == 0 and "data/sales belongs to: The till" in out, "from another folder too", out)
    code, out = sheet(d, "touches", "tools/print.sh")
    check("it reads or writes data/guess, and so do programs in: The guess" in out and "No other room takes anything from here" in out, "what it shares with others", out)
    check(sheet(d, "touches", "library/x.txt")[0] == 1, "something that nobody has drawn")
    check("Every other room stands on this one" in sheet(sheet_house(**{"docs/SHEET.toml": SHEET.replace('missing = "the printer"', 'missing = "the printer"\nfor_all = true')}), "touches", "tools/print.sh")[1], "a room that carries the others")


def test_sheet_page():
    for old, new, word, what in (('name = "The till"', 'name = "The guess"', '"The guess" stands there twice', "two rooms with one name"), ('takes_from = ["The till"]', 'takes_from = ["The mill"]', "no room called The mill", "a room that is not there"),
                                 ('does = "Says how much to bake"\n', "", "what does it do?", "a room that does nothing"), ('missing = "the printer"\n', "", "The oven list: a proof that it stands", "neither a proof nor what is missing"),
                                 ("hands_on = ", "hand_on = ", "nobody knows the word hand_on", "a word that nobody knows"), ("goals = ", "goal = ", "nobody knows the word goal", "the same at the top"),
                                 ('proof = ["python3", "tools/till.py"]', 'proof = "python3 tools/till.py"', "a list of words", "a proof that is one sentence"), ("who = ", "whom = ", "nobody knows the word whom", "the same on the back"),
                                 ("[[never]]", "[[never]", "cannot be read", "a page that cannot be read")):
        code, out = sheet(sheet_house(**{"docs/SHEET.toml": SHEET.replace(old, new, 1)}))
        check(code == 2 and word in out, f"the page: {what}", out)
    d = sheet_house(**{"docs/SHEET.toml": SHEET.replace('"Bread until noon, little thrown away"', '""')})
    check(sheet(d)[0] == 2 and "what is this house for" in sheet(d)[1], "a house that is for nothing")
    put(d, "team.toml", '[project]\ngoal = "Bread for everybody"\n')
    code, out = sheet(d)
    check(code == 0 and out.startswith("Bread for everybody"), "without a sentence of its own the sheet takes the project's goal", out)
    code, out = sheet(d, "back")
    check(code == 0 and out.splitlines()[1:] == ["- Bread is baked on a day on which the shop is closed. Who says no: the calendar (tools/guess.py)"], "the back alone, for every start message", out)
    check(sheet(d, "bake")[0] == 2 and sheet(d, "touches")[0] == 2, "a word that it does not know")


def test_sheet_kit():
    d, _, _ = new_project()
    code, out = run([PY, "-c", "import sys; sys.path.insert(0, 'tools'); import sheet; p, w = sheet.load(); h = sheet.House(p); print(w, h.homeless, h.double, sheet.not_drawn(p, h), p['about'])"], d)
    check(code == 0 and out.strip() == "[] [] [] {} Bread until noon, little thrown away", "in a new project every program stands in a room, and every connection is drawn", out)
    if not shutil.which("zsh"):
        print("SKIP  the start script needs zsh, which this computer does not have")
        return
    fake = os.path.join(folder(), "bin")
    put(fake, "claude", "#!/bin/sh\necho \"ARGS $*\"\n", executable=True)
    env = {"PATH": fake + os.pathsep + os.environ["PATH"]}
    code, out = run(["tools/start_agent.sh", "scout"], d, env)
    check(code == 0 and "What must never happen here, whatever you work on:" in out and "A password or a key lies in a file" in out, "every start message ends with what must never happen", out[-600:])
    put(d, "docs/SHEET.toml", "[[room]")
    code, out = run(["tools/start_agent.sh", "scout"], d, env)
    check(code == 0 and "ARGS" in out and "What must never" not in out, "a sheet that cannot be read holds nobody up", out[-600:])


# ---------- one piece at a time ----------
def test_pieces():
    with open(os.path.join(STARTER, "pieces.toml"), "rb") as fh:
        page = tomllib.load(fh)
    pieces = {p["name"]: p for p in page["piece"]}
    grouped = [n for g in page["groups"].values() for n in g]
    code, out = run([PY, os.path.join(STARTER, "import_piece.py"), "list"], STARTER)
    listed = [x.split()[0] for x in out.splitlines() if x.startswith("  ")]
    check(code == 0 and sorted(grouped) == sorted(pieces) and listed == grouped, "every piece stands in one group of the list, and in no second one", set(grouped) ^ set(pieces) or out)
    every = {f[:-3] for f in os.listdir(os.path.join(KIT, "tools")) if f.endswith(".py")}
    program = os.path.join(STARTER, "import_piece.py")
    for name in pieces:
        d = folder()
        put(d, "README.md", "a project that was here before\n")
        run(["git", "init", "-q"], d)
        code, out = run([PY, program, name, "--into", d, "--write"], STARTER)
        have = {f[:-3] for r, _, fs in os.walk(os.path.join(d, "tools")) for f in fs if f.endswith(".py")}
        lost = set()
        for r, _, fs in os.walk(os.path.join(d, "tools")):
            for f in fs:
                if f.endswith(".py"):
                    tree = ast.parse(open_text(os.path.join(r, f)))
                    can_do_without = {id(n) for t in ast.walk(tree) if isinstance(t, ast.Try) and any(h.type and "ImportError" in ast.unparse(h.type) for h in t.handlers) for b in t.body for n in ast.walk(b)}
                    for node in ast.walk(tree):
                        got = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) and node.module else []
                        lost |= {(f, g) for g in got if g in every and g not in have and id(node) not in can_do_without}
        check(code == 0 and not lost, f"the piece '{name}' works in a project of its own", lost or out)


def test_check_of_a_piece():
    words = """import import_piece as ip
for name, line, may in (("rings", "print('the disk is nearly full'); raise SystemExit(1)", [0, 1]), ("falls over", "import no_such_thing", [0, 1]), ("says no", "raise SystemExit(1)", [0])):
    print(name, ip.run_checks(["x"], {"x": {"check": ["{python}", "-c", line], "check_exit": may}}, "."))"""
    code, out = run([PY, "-c", words], STARTER)
    check(code == 0 and "rings 0" in out and "falls over 1" in out and "says no 1" in out, "a piece that rings is in place, one that falls over is not, even where both end with 1", out)


def test_nothing_overwritten():
    d = folder()
    program = os.path.join(STARTER, "import_piece.py")
    run(["git", "init", "-q"], d)
    put(d, "tools/key_check.py", "print('mine')\n")
    put(d, "team.toml", '# mine\n[project]\nname = "Mine"\ngoal = "mine"\n')
    code, out = run([PY, program, "keys", "disk", "--into", d], STARTER)
    check(code == 3 and not os.path.exists(os.path.join(d, "tools", "tidy.py")), "without --write nothing is written", out)
    code, out = run([PY, program, "keys", "disk", "--into", d, "--write"], STARTER)
    check(code in (3, 4) and "IN THE WAY  tools/key_check.py" in out and read(d, "tools/key_check.py") == "print('mine')\n", "a file that is there is never changed", out)
    with open(os.path.join(d, "team.toml"), "rb") as fh:
        t = tomllib.load(fh)
    check(t["project"]["name"] == "Mine" and "tidy" in t and "crew" in t, "a settings page that is there only gets the sections it lacks", list(t))
    # an update: a file the project never touched gets the newer one, a file it changed stays
    rec = json.loads(read(d, ".starter_kit.json"))
    put(d, "tools/run_budget.py", "# an older one\n")
    rec["files"]["tools/run_budget.py"] = __import__("hashlib").sha256(b"# an older one\n").hexdigest()
    put(d, ".starter_kit.json", json.dumps(rec))
    put(d, "tools/tidy.py", read(d, "tools/tidy.py") + "# my own line\n")
    code, out = run([PY, program, "update", "--into", d, "--write"], STARTER)
    check("updated  tools/run_budget.py" in out and "YOURS    tools/tidy.py" in out and read(d, "tools/tidy.py").endswith("# my own line\n"),
          "an update replaces what you did not touch and leaves what you changed", out)


def test_names():
    """A helper that takes the name of an older one would quietly change the older tests"""
    seen = [n.name for n in ast.parse(open_text(os.path.abspath(__file__))).body if isinstance(n, ast.FunctionDef)]
    check(len(seen) == len(set(seen)), "no two of these tests and helpers have the same name", sorted({n for n in seen if seen.count(n) > 1}))


def main():
    word = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        for name, test in list(globals().items()):
            if name.startswith("test_") and word in name:
                test()
    finally:
        for d in folders:
            shutil.rmtree(d, ignore_errors=True)
    print(f"\n{len(fails)} FAIL" if fails else "\nall PASS")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
