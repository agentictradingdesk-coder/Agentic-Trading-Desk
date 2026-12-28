#!/usr/bin/env python3
"""When did each job last bring something that somebody has used? One line for each job, and one page for your first hour back.

usage: python3 tools/brought.py                       one line for each job. One red line is enough, and there is no total
       python3 tools/brought.py check                 exit 1 when a line is red, and only the red lines (for the clock)
       python3 tools/brought.py job <who>             the last ten things this job brought, and who used them
       python3 tools/brought.py used <who> <what> --by <name>      somebody has used what this job brought
       python3 tools/brought.py none <who> "<why>"    it has looked and there was nothing. That counts too, with its reason
       python3 tools/brought.py wait "<question>" --from <name>    a question that only the owner can answer
       python3 tools/brought.py waiting               what waits for the owner, the oldest first
       python3 tools/brought.py answered <n> "<answer>"            the owner: nobody else takes a question away
       python3 tools/brought.py home [--since <day>]  the first hour back: what stands still, what waits for you and since when, what
                                                      the house did by itself, and what should have happened and did not
why: book chapter 63. A house can run perfectly and get nowhere, and no report says so, because a report tells what has happened. "Is
it running?" is the wrong question: ask each job when it last brought something that somebody has used. And never add different jobs
up: in a house that ran for 13 weeks, 98.8 of 100 starts had worked, and the three jobs that think had not started once.
The jobs are in docs/BRINGS.toml, the owner's page. A program can see that something was used in three ways: another file names it
(made and used_in), a command of yours says so (last), or somebody says so (used). ops/brought/ keeps the lists: BROUGHT.tsv, WAITING.tsv.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
import datetime
import glob
import os
import re
import subprocess
import sys
import tomllib
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
PAGE = os.path.join(LAB, "docs", "BRINGS.toml")
HOME = os.path.join(LAB, "ops", "brought")
BROUGHT, WAITING = os.path.join(HOME, "BROUGHT.tsv"), os.path.join(HOME, "WAITING.tsv")
DOOR = os.path.join(LAB, "ops", "alone", "DONE.tsv")         # what tools/alone.py let out, and what it did not
MAIL = os.path.join(LAB, "ops", "inbox", "owner")            # letters to the owner, where the project has the mail of tools/inbox.py
UTC = datetime.timezone.utc


# ---------- time and files ----------
def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def at(text):
    t = datetime.datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=UTC)


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def rows(path):
    """The lines of a list, each as its cells, without the first line."""
    return [x.split("\t") for x in read(path).splitlines()[1:] if x.strip()] if os.path.isfile(path) else []


def add_line(path, head, *cells):
    os.makedirs(HOME, exist_ok=True)
    new = not os.path.isfile(path)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(("\t".join(head) + "\n" if new else "") + "\t".join(" ".join(str(c).split()) for c in cells) + "\n")


def ago(t, now):
    hours = (now - t).total_seconds() / 3600
    if hours < 0:
        return "in the future?"
    if hours < 1:
        return f"{int(hours * 60)} minutes ago"
    if hours < 36:
        return "an hour ago" if hours < 2 else f"{int(hours)} hours ago"
    return f"{round(hours / 24)} days ago"


def every(hours):
    if hours <= 1.5:
        return "every hour"
    if hours < 20:
        return f"every {hours:g} hours"
    if hours <= 30:
        return "every day"
    days = round(hours / 24)
    return "every week" if days == 7 else f"every {days} days"


# ---------- the owner's page ----------
def load():
    """(the page, its jobs, what is wrong with it)"""
    try:
        page = tomllib.loads(read(PAGE))
    except (OSError, ValueError) as e:
        return {}, [], [f"docs/BRINGS.toml cannot be read: {e}"]
    jobs, did, wrong = page.get("job", []), page.get("did", []), []
    if not all(isinstance(x, list) and all(isinstance(y, dict) for y in x) for x in (jobs, did)):
        return {}, [], ["every job is a block that begins with [[job]], and every list of what the house did begins with [[did]]"]
    try:
        ZoneInfo(page.get("time_zone") or "UTC")
    except (ZoneInfoNotFoundError, ValueError, TypeError, OSError):
        wrong.append(f'time_zone: there is no "{page.get("time_zone")}". Write it like "Europe/London"')
    wrong += ["a [[did]] with no file" for d in did if not d.get("file")]
    for j in jobs:
        name = j.get("who") or "a [[job]] with no who"
        wrong += [f"{name}: {k} is empty" for k in ("who", "brings") if not str(j.get(k) or "").strip()]
        n = j.get("every_hours")
        if not isinstance(n, (int, float)) or isinstance(n, bool) or n <= 0:
            wrong.append(f"{name}: every_hours is a number of hours: 1, 25 (a day and an hour of room), 170 (a week)")
        if j.get("used_in") and not j.get("made"):
            wrong.append(f"{name}: used_in needs made: what is it that those files name?")
    names = [j.get("who") for j in jobs]
    return page, jobs, wrong + [f"two lines for {x}: one job, one line" for x in sorted({x for x in names if x and names.count(x) > 1})]


# ---------- what a job brought ----------
def files(pattern):
    """The files that fit one pattern or a list of them, the newest first: [(when, path)]."""
    found = {p for one in ([pattern] if isinstance(pattern, str) else pattern or [])
             for p in glob.glob(os.path.join(LAB, one), recursive=True) if os.path.isfile(p)}
    return sorted(((datetime.datetime.fromtimestamp(os.path.getmtime(p), UTC), p) for p in found), reverse=True)


def names_of(path, alone):
    """The ways in which another file can name this one: its path, its last folder and name, and the name alone when only one file has it."""
    rel = os.path.relpath(path, LAB)
    out = {rel, os.path.join(*rel.split(os.sep)[-2:])}
    return out | {os.path.basename(path)} if alone else out


def names(text, way):
    """Does this text name it? A name inside a longer name is another name."""
    return way in text and re.search(r"(?<![\w.-])" + re.escape(way) + r"(?![\w-])", text)


def from_files(job):
    """The newest first: (when it was made, what, how a program knows that it was used), from made and used_in."""
    made = files(job.get("made"))
    readers = [(t, p, read(p)) for t, p in files(job.get("used_in"))]
    base = [os.path.basename(p) for _, p in made]
    for t, p in made:
        if not job.get("used_in"):
            yield t, os.path.relpath(p, LAB), "made; whether somebody used it is not known"
            continue
        ways = names_of(p, base.count(os.path.basename(p)) == 1)
        reader = next((q for when, q, text in readers if when >= t and q != p and any(names(text, w) for w in ways)), None)
        if reader:
            yield t, os.path.relpath(p, LAB), "used in " + os.path.relpath(reader, LAB)


def from_command(job):
    """One line from a command of the owner's: the time of the last thing that was used, then what it was."""
    command = [sys.executable if x in ("python3", "{python}") else x for x in job["last"]]
    try:
        got = subprocess.run(command, cwd=LAB, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        when, _, what = got.stdout.strip().partition(" ")
        return [(at(when), what or "(no word on what it was)", "says " + " ".join(job["last"]))] if got.returncode == 0 else []
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        print(f"{job['who']}: {' '.join(job['last'])} gives no time: {e}", file=sys.stderr)
        return []


def said_so(job):
    """What a program cannot find by itself: the lines of "used" and "none", and the owner's own command."""
    out = [(at(r[0]), r[3], "none, and it counts" if r[2] == "none" else f"used by {r[4]}") for r in rows(BROUGHT) if r[1] == job["who"]]
    return out + (from_command(job) if job.get("last") else [])


def things(job):
    """Everything this job is known to have brought, the newest first."""
    return sorted(said_so(job) + list(from_files(job)), reverse=True)


def line(job, now):
    """(the last thing it brought or None, is it red?)"""
    newest_file = next((x for x in from_files(job) if x[0] <= now), None)
    last = max([x for x in said_so(job) if x[0] <= now] + ([newest_file] if newest_file else []), default=None)
    return last, not last or (now - last[0]).total_seconds() > job["every_hours"] * 3600


def table(jobs, now, only_red=False):
    """Print one line for each job; returns the names of the red ones."""
    found = [(j, *line(j, now)) for j in jobs]
    shown = [("Who", "brings", "at least", "last one", "")] + [
        (j["who"], j["brings"], every(j["every_hours"]), (ago(last[0], now) + (f' ("none": {last[1]})' if last[2].startswith("none") else "")) if last else "never", "RED" if red else "")
        for j, last, red in found if red or not only_red]
    wide = [max(len(r[i]) for r in shown) for i in range(4)]
    if len(shown) > 1:
        for r in shown:
            print("  ".join(c.ljust(w) for c, w in zip(r, wide)).rstrip() + ("  " + r[4] if r[4] else ""))
    return [j["who"] for j, _, red in found if red]


# ---------- what waits for the owner ----------
def waits():
    """[{n, asked, who, words, times, answer}], the oldest first; a question that was asked again keeps its first date."""
    out = {}
    for when, event, n, who, words in (r[:5] for r in rows(WAITING)):
        if event == "asked":
            out[n] = {"n": n, "asked": at(when), "who": who, "words": words, "times": 1, "answer": None}
        elif event == "again":
            out[n]["times"] += 1
        elif event == "answered":
            out[n]["answer"] = (at(when), words)
    return sorted(out.values(), key=lambda q: q["asked"])


def letters():
    """The letters in the owner's own box: [(when, from, subject)]."""
    out = []
    for _, p in files(os.path.join(os.path.relpath(MAIL, LAB), "*.md")):
        head = dict(x.split(": ", 1) for x in read(p).partition("\n\n")[0].splitlines() if ": " in x)
        out.append((at(head.get("Sent", iso(datetime.datetime.fromtimestamp(os.path.getmtime(p), UTC)))), head.get("From", "?"), head.get("Subject", os.path.basename(p))))
    return out


def same(words):
    return re.sub(r"\W+", " ", words.lower()).strip()


def wait(words, who, now):
    head, all_of_them = ("when", "event", "n", "who", "words"), waits()
    old = next((q for q in all_of_them if same(q["words"]) == same(words)), None)
    if old and old["answer"]:
        print(f"This was asked before, and answered {ago(old['answer'][0], now)}: {old['answer'][1]}")
        return 0
    if old:
        add_line(WAITING, head, iso(now), "again", old["n"], who, words)
        print(f"This has been waiting for {ago(old['asked'], now).removesuffix(' ago')}. Do not ask again: write down what you would do, and go on with something else")
        return 0
    add_line(WAITING, head, iso(now), "asked", len(all_of_them) + 1, who, words)
    print(f"It waits for the owner now, as number {len(all_of_them) + 1}")
    return 0


def print_waiting(now):
    found = [(q["asked"], q["words"], f"{q['who']}, number {q['n']}" + (f", asked {q['times']} times" if q["times"] > 1 else "")) for q in waits() if not q["answer"]]
    found += [(t, subject, f"a letter from {who}") for t, who, subject in letters()]
    for t, words, who in sorted(found):
        print(f"   {ago(t, now).replace(' ago', ''):>11}  {words} ({who})")
    if not found:
        print("   nothing")


# ---------- the first hour back ----------
def by_itself(page, since, now):
    """What the house did by itself, from the door's list and the lists the owner named: [(when, what)]."""
    out = [(at(r[0]), r[1]) for r in rows(DOOR) if r[2] == "yes"]
    for d in page.get("did", []):
        for r in rows(os.path.join(LAB, d["file"])):
            text = " ".join(r[1:])
            if re.search(d.get("only", "."), text):
                out.append((at(r[0]), text[:150]))
    return sorted(x for x in out if since <= x[0] <= now)


def missing(jobs, since, now):
    """Each job that brought less than it should have: (who, what, how many were due, how many came)."""
    out = []
    for j in jobs:
        due = int((now - since).total_seconds() // (j["every_hours"] * 3600))
        came = len([x for x in things(j) if since <= x[0] <= now])
        if j.get("last") and not j.get("made"):
            came = due if not line(j, now)[1] else came         # such a command knows only the last one
        if came < due:
            out.append(f"{j['who']}: {j['brings']}. At least {due} due, {came} came")
    return out


def shut(since, now):
    """What the door refused, and why: [(when, what it was)]."""
    return [(at(r[0]), f"{r[1]} was refused, because {r[3]}") for r in rows(DOOR) if r[2] == "no" and since <= at(r[0]) <= now]


def grouped(found):
    """The same thing many times is one line: [(first, last, how often, what)]."""
    out = {}
    for t, what in found:
        first, _, n = out.get(what, (t, t, 0))
        out[what] = (first, t, n + 1)
    return sorted((a, b, n, what) for what, (a, b, n) in out.items())


def home(page, jobs, since, now):
    zone = ZoneInfo(page.get("time_zone") or "UTC")

    def day(t):
        return f"{t.astimezone(zone):%a %d %b %H:%M}"

    def said(first, last, n, what):
        return f"   {day(first)}  {what}" + (f" ({n} times, the last one {day(last)})" if n > 1 else "")
    print(f"YOUR FIRST HOUR BACK     away since {day(since)}, {round((now - since).total_seconds() / 86400)} days\n\n1. What stands still?")
    still = [(j, last) for j, last, red in ((j, *line(j, now)) for j in jobs) if red]
    for j, last in still:
        print(f"   {j['who']} ({j['brings']}): " + (f"nothing since {day(last[0])}" if last else "never brought anything"))
    print("   nothing" if not still else "", end="\n" if not still else "")
    print("\n2. What waits for you, and since when?")
    print_waiting(now)
    print("\n3. What has the house done by itself?")
    did = grouped(by_itself(page, since, now))
    for x in did[:25]:
        print(said(*x))
    print("   nothing" if not did else f"   and {len(did) - 25} more" if len(did) > 25 else "", end="\n" if not did or len(did) > 25 else "")
    print("\n4. What should have happened, and did not?")
    gone = ["   " + x for x in missing(jobs, since, now)] + [said(*x) for x in grouped(shut(since, now))]
    print("\n".join(gone) or "   nothing")
    return 0


# ---------- the commands ----------
def option(a, name):
    """Take "<name> <value>" out of the words of the command; the value, or None."""
    if name not in a[:-1]:
        return None
    i = a.index(name)
    value = a[i + 1]
    del a[i:i + 2]
    return value


def record(jobs, event, who, words, by, now):
    if who not in [j["who"] for j in jobs]:
        sys.exit(f"brought: docs/BRINGS.toml has no job called {who}")
    if event == "none" and len(words.split()) < 3:
        sys.exit("brought: \"none\" counts only with its reason: where did you look, and why is there nothing?")
    if event == "used" and (not by or by == who):
        sys.exit("brought: --by <name>: who used it? Nobody is the one who uses their own work")
    add_line(BROUGHT, ("when", "who", "event", "what", "by"), iso(now), who, event, words, by or who)
    print("written down")
    return 0


def answered(n, words, now):
    if os.environ.get("CLAUDECODE") or not sys.stdin.isatty():
        sys.exit("brought: only the owner takes away what waits for the owner. Run it yourself, in a terminal of your own")
    if n not in [q["n"] for q in waits() if not q["answer"]]:
        sys.exit(f"brought: no question number {n} is waiting")
    add_line(WAITING, ("when", "event", "n", "who", "words"), iso(now), "answered", n, "owner", words)
    print("written down. Whoever asks the same again gets this answer")
    return 0


def main(a):
    a = list(a)
    now = option(a, "--now")                      # for the tests only: the time it is
    now = at(now) if now else datetime.datetime.now(UTC)
    by, asker, since = option(a, "--by"), option(a, "--from"), option(a, "--since")
    what, n = (a[0] if a else "page"), len(a)
    if (what, n) not in {("page", 0), ("check", 1), ("job", 2), ("used", 3), ("none", 3), ("wait", 2), ("waiting", 1), ("answered", 3), ("home", 1)}:
        print(__doc__)
        return 2
    if what == "wait":
        return wait(a[1], asker or "somebody", now)
    if what == "waiting":
        return print_waiting(now) or 0
    if what == "answered":
        return answered(a[1], a[2], now)
    page, jobs, wrong = load()
    if wrong:
        print("\n".join("FAIL  " + x for x in wrong))
        return 1
    if what in ("used", "none"):
        return record(jobs, what, a[1], a[2], by, now)
    if what == "job":
        job = next((j for j in jobs if j["who"] == a[1]), None)
        for t, item, how in things(job)[:10] if job else []:
            print(f"{iso(t)}  {item}  ({how})")
        return 0 if job else record(jobs, "job", a[1], "", None, now)
    if what == "home":
        return home(page, jobs, at(since) if since else now - datetime.timedelta(days=21), now)
    if not jobs:
        print("docs/BRINGS.toml names no job yet, so nobody would notice if one of them had stopped")
        return 0
    red = table(jobs, now, only_red=what == "check")
    print(f"\nThe page is red: {', '.join(red)}." if red else "\nThe page is good: every job has brought something in its time.")
    return 1 if red and what == "check" else 0


if __name__ == "__main__":
    try:
        code = main(sys.argv[1:])
        sys.stdout.flush()
    except BrokenPipeError:                              # somebody has read enough of it: python3 tools/brought.py | head
        with open(os.devnull, "w", encoding="utf-8") as nowhere:
            os.dup2(nowhere.fileno(), sys.stdout.fileno())
        code = 1
    sys.exit(code)
