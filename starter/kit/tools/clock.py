#!/usr/bin/env python3
"""The project's minute clock: this computer's own scheduler runs the mail and the keeper every minute, and a second line
watches that it does. When docs/BUTTON.toml says what has to stop, one more line looks every minute whether an agent has asked for the big
button (tools/big_button.py); when docs/NIGHT.toml names a piece, another one starts the work of the night every hour (tools/night.py); when
docs/CALLS.toml has a question, another one looks up the calls whose time has come (tools/calls.py); when docs/SOURCES.toml names a machine that may be
asked, another one opens the sources that the agents have quoted since (tools/quotes.py); and when docs/SPACE.toml names a drive, a last one looks every
ten minutes whether there is still room on it (tools/space_watch.py).

usage: python3 tools/clock.py show       what install would add to this computer's scheduler (changes nothing)
       python3 tools/clock.py install    add it: the tick every minute, the watch every ten minutes (the owner)
       python3 tools/clock.py remove     take the lines out again (the owner)
       python3 tools/clock.py status     is it in the scheduler, when did the last tick end well, what waits for you
       python3 tools/clock.py tick       what the scheduler runs every minute: tools/inbox.py tick, then one note that it ran
       python3 tools/clock.py watch      what it runs every ten minutes: tells you when the tick has stopped, and when a
                                         message for you is waiting
why: book chapters 29 and 54: a lab that runs by itself needs a clock, and something else must notice when the clock stops.
macOS: launch agents in ~/Library/LaunchAgents. Linux: lines in your crontab, marked with this project's folder; every
other line stays as it is. The computer must be on and you logged in (macOS). To stop everything without removing the clock, press the big
button (tools/big_button.py). It puts down the file ops/HALT: nothing starts while that is there.
How you are told: [alarm] command in team.toml, with the text added as its last word. The same trouble is told once, then
every six hours while it lasts. Every alarm is also a line in ops/clock/ALARMS.tsv.
"""
import datetime
import glob
import hashlib
import json
import os
import plistlib
import re
import shlex
import subprocess
import sys
import tomllib

TOOLS = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.realpath(os.path.dirname(TOOLS))
sys.path.insert(0, TOOLS)
import team  # noqa: E402

HOME = os.path.join(LAB, "ops", "clock")
LAST = os.path.join(HOME, "last_tick.json")
TOLD = os.path.join(HOME, "told.json")
ALARMS = os.path.join(HOME, "ALARMS.tsv")
AGAIN = datetime.timedelta(hours=6)
JOBS = {"tick": 60, "watch": 600, "button": 60, "night": 3600, "calls": 3600, "quotes": 3600, "space": 600}          # seconds between two runs
WHEN = {"tick": "* * * * *", "watch": "*/10 * * * *", "button": "* * * * *", "night": "12 * * * *", "calls": "42 * * * *", "quotes": "27 * * * *",
        "space": "5-55/10 * * * *"}
PAGES = {"button": ("BUTTON.toml", "still", ["big_button.py", "listen"]), "night": ("NIGHT.toml", "piece", ["night.py", "tick"]),
         "calls": ("CALLS.toml", "question", ["calls.py", "look"]), "quotes": ("SOURCES.toml", "hosts", ["quotes.py", "open"]),
         "space": ("SPACE.toml", "drives", ["space_watch.py", "look"])}     # only when the page names one


def utc():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def at(text):
    return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)


def read_json(path):
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path, d):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=1)
    os.replace(path + ".tmp", path)


# ---------- the scheduler ----------
def label(job):
    """A name no other project has: the folder's name and a short mark of its full path."""
    name = re.sub(r"[^a-z0-9]+", "-", os.path.basename(LAB).lower()).strip("-") or "team"
    return f"ai-team.{name}.{hashlib.sha256(LAB.encode()).hexdigest()[:6]}.{job}"


def command(job):
    program, word = PAGES[job][2] if job in PAGES else ("clock.py", job)
    return [sys.executable, os.path.join(TOOLS, program), word]


def wanted():
    """The lines this project needs: those of PAGES only when their page names something."""
    out = [job for job in JOBS if job not in PAGES]
    for job, (name, what, _) in PAGES.items():
        page = os.path.join(LAB, "docs", name)
        if os.path.isfile(page):
            with open(page, "rb") as fh:
                out += [job] if tomllib.load(fh).get(what) else []
    return out


def plist_path(job):
    return os.path.join(os.path.expanduser("~"), "Library", "LaunchAgents", label(job) + ".plist")


def plist(job):
    return plistlib.dumps({"Label": label(job), "ProgramArguments": command(job), "StartInterval": JOBS[job],
                           "WorkingDirectory": LAB, "RunAtLoad": True, "StandardOutPath": "/dev/null",
                           "StandardErrorPath": os.path.join(HOME, f"{job}_error.txt")})


def cron_line(job):
    quoted = " ".join(shlex.quote(x) for x in command(job)).replace("%", r"\%")      # a bare % ends a crontab command
    return f"{WHEN[job]} {quoted} >/dev/null 2>&1 # {label(job)}"


def crontab():
    r = subprocess.run(["crontab", "-l"], capture_output=True, text=True, timeout=30)
    if r.returncode and "no crontab" not in r.stderr.lower():
        raise OSError(f"crontab cannot be read: {r.stderr.strip()[:200]}")
    return r.stdout.splitlines() if r.returncode == 0 else []


def save_crontab(lines):
    r = subprocess.run(["crontab", "-"], input="\n".join(lines) + "\n" if lines else "", capture_output=True, text=True, timeout=30)
    if r.returncode:
        raise OSError(f"crontab was not saved: {r.stderr.strip()[:200]}")


def without_ours(lines):
    ours = tuple("# " + label(job) for job in JOBS)
    return [x for x in lines if not x.endswith(ours)]


def installed():
    if sys.platform == "darwin":
        return [job for job in JOBS if os.path.isfile(plist_path(job))]
    try:
        lines = crontab()
    except OSError:
        return []
    return [job for job in JOBS if any(x.endswith("# " + label(job)) for x in lines)]


def launchctl(*args):
    return subprocess.run(["launchctl", *args], capture_output=True, text=True, timeout=30)


def install():
    write_json(TOLD, dict(read_json(TOLD), installed=iso(utc())))
    if sys.platform == "darwin":
        for job in wanted():
            launchctl("bootout", f"gui/{os.getuid()}/{label(job)}")          # an older one, if there is one
            os.makedirs(os.path.dirname(plist_path(job)), exist_ok=True)
            with open(plist_path(job), "wb") as fh:
                fh.write(plist(job))
            r = launchctl("bootstrap", f"gui/{os.getuid()}", plist_path(job))
            if r.returncode:
                raise OSError(f"launchctl did not take {label(job)}: {r.stderr.strip()[:200]}")
    else:
        save_crontab(without_ours(crontab()) + [cron_line(job) for job in wanted()])
    print("installed: " + ", ".join(label(job) for job in installed()))
    print("the first tick runs within a minute; python3 tools/clock.py status shows it")
    return 0


def remove():
    if sys.platform == "darwin":
        for job in JOBS:
            launchctl("bootout", f"gui/{os.getuid()}/{label(job)}")
            if os.path.isfile(plist_path(job)):
                os.remove(plist_path(job))
    else:
        save_crontab(without_ours(crontab()))
    print("removed" if not installed() else "still there: " + ", ".join(installed()))
    return 1 if installed() else 0


def show():
    for job in wanted():
        if sys.platform == "darwin":
            print(plist_path(job))
            print(plist(job).decode())
        else:
            print(cron_line(job))
    return 0


# ---------- what the scheduler runs ----------
def tick():
    try:
        r = subprocess.run([sys.executable, os.path.join(TOOLS, "inbox.py"), "tick"], cwd=LAB, capture_output=True, text=True,
                           timeout=600, stdin=subprocess.DEVNULL)
        code, words = r.returncode, (r.stdout + r.stderr).strip()[-2000:]
    except subprocess.TimeoutExpired:
        code, words = 124, "the tick was stopped after 10 minutes"
    if code == 3:                       # the tick before this one is still at work: it writes its own note
        return 0
    last = read_json(LAST)
    now = iso(utc())
    write_json(LAST, {"ended": now, "exit": code, "ended_well": now if code == 0 else last.get("ended_well"), "said": words})
    return code


def tell(text):
    """Say it the owner's way (team.toml [alarm] command) and write it down. Never raises: the line stays in ALARMS.tsv."""
    os.makedirs(HOME, exist_ok=True)
    how, said = [str(x) for x in team.load(LAB).get("alarm", {}).get("command", [])], "no [alarm] command in team.toml"
    if how:
        try:
            r = subprocess.run(how + [text], capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
            said = f"exit {r.returncode}"
        except (OSError, subprocess.TimeoutExpired) as e:
            said = f"not told: {type(e).__name__}"
    new = not os.path.isfile(ALARMS)
    with open(ALARMS, "a", encoding="utf-8") as fh:
        if new:
            fh.write("utc\ttext\ttold\n")
        fh.write(f"{iso(utc())}\t{' '.join(text.split())}\t{said}\n")
    print(text)


def silent_since():
    """(the trouble in words, or None) from the note the tick leaves."""
    minutes = float(team.load(LAB).get("alarm", {}).get("silent_minutes", 10))
    last = read_json(LAST)
    well = last.get("ended_well") or read_json(TOLD).get("installed")
    if well and utc() - at(well) <= datetime.timedelta(minutes=minutes):
        return None
    if not last:
        return "the clock has never run"
    if last["exit"] == 0:
        return f"the clock has stopped: the last tick was at {last['ended']}"
    return f"the clock runs and fails since {well or 'the start'} (exit {last['exit']}): {last['said'][-300:]}"


def for_owner():
    out = {}
    for p in sorted(glob.glob(os.path.join(LAB, "ops", "inbox", "owner", "*.md"))):
        with open(p, encoding="utf-8", errors="replace") as fh:
            head = fh.read().partition("\n\n")[0]
        out[os.path.basename(p)] = next((x[9:] for x in head.splitlines() if x.startswith("Subject: ")), "(no subject)")
    return out


def watch():
    told = read_json(TOLD)
    name, now = os.path.basename(LAB), utc()
    trouble = silent_since()
    since = told.get("trouble_told")
    if trouble:
        if not since or now - at(since) >= AGAIN:
            tell(f"{name}: {trouble}")
            told["trouble_told"] = iso(now)
    elif since:
        tell(f"{name}: the clock runs again")
        told["trouble_told"] = None
    waiting = for_owner()
    new = [s for p, s in waiting.items() if p not in told.get("messages", [])]
    if new:
        tell(f"{name}: {len(new)} new message(s) for you: " + "; ".join(new[:3]) + (" ..." if len(new) > 3 else ""))
    told["messages"] = sorted(waiting)
    write_json(TOLD, told)
    return 0


def status():
    on, last = installed(), read_json(LAST)
    print("in the scheduler: " + (", ".join(on) if on else "no (python3 tools/clock.py install)"))
    print("last tick: " + (f"{last['ended']}, exit {last['exit']}; last one that ended well: {last.get('ended_well') or 'none'}" if last else "never"))
    if os.path.exists(os.path.join(LAB, "ops", "HALT")):
        print("ops/HALT is there: nothing starts until you take it away (python3 tools/big_button.py out)")
    waiting = for_owner()
    print(f"messages for you (ops/inbox/owner/): {len(waiting)}" + "".join(f"\n  {s}" for s in waiting.values()))
    trouble = silent_since()
    if trouble:
        print("TROUBLE: " + trouble)
    return 1 if trouble else 0


def main(a):
    do = {"show": show, "install": install, "remove": remove, "status": status, "tick": tick, "watch": watch}
    if len(a) != 1 or a[0] not in do:
        print(__doc__)
        return 2
    try:
        return do[a[0]]()
    except OSError as e:
        print(f"clock: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
