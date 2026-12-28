#!/usr/bin/env python3
"""The big button: stop everything at the same moment, and then look whether it really stands still.

usage: python3 tools/big_button.py                    what it stops, what goes on, what of it runs now, and who pressed it last
       python3 tools/big_button.py check              is the page whole, and does anything of this project run that the page does not name?
       python3 tools/big_button.py press "<why>"      stop it all. exit 0 when everything stands still, 1 when something does not
       python3 tools/big_button.py ask <who> "<why>"  for an agent: its fence keeps the button shut, and the clock presses it within a minute
       python3 tools/big_button.py listen             for the clock, every minute: has an agent asked?
       python3 tools/big_button.py out "<why>"        the owner: pull it out again, and start what the page says
       python3 tools/big_button.py tried [days]       exit 0 when it was pressed in the last 7 days and everything stood still (a proof for docs/ALONE.toml)
       python3 tools/big_button.py copy <folder>      the button for outside the project: this file, the page, and a file to click on
why: book chapters 23, 25 and 62. "Stopped," writes an agent, and goes on. So nobody here is believed, and the program looks for itself. A button that
works only where somebody asks for it is not a big one. This one does two things, and neither waits for the other: it puts down the file ops/HALT, for
which the mail, the clock and every agent's next step ask (.claude/hooks/halt.sh), and it ends what is running already: first politely, then by force.
Then it goes on looking for three seconds, because some things are started again by somebody. Anybody may press it. Only the owner pulls it out.
The page is docs/BUTTON.toml. It also says what goes on and why, and where you go with your own hand when this program is broken too.
Whatever belongs to this project, and stands on neither list, is named: nobody would have stopped it.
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
import plistlib
import re
import shlex
import shutil
import signal
import subprocess
import sys
import threading
import time
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
OUTSIDE = os.path.isfile(os.path.join(HERE, "BUTTON.toml"))       # a copy outside the project, with its own page beside it
LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
UTC = datetime.timezone.utc
ME = os.path.basename(_REAL)
FLAG = "ops/HALT"
TOP = {"house", "flag", "places", "copies", "look_on", "still", "goes_on"}
STILL = {"what", "words", "program", "anywhere", "stop", "stands", "quiet", "seconds", "by_the_clock", "start", "by_hand"}
GOES_ON = {"what", "words", "program", "anywhere", "because"}
SHELLS = {"sh", "bash", "zsh", "fish", "dash", "ksh"}
RUNNER = re.compile(r"(?i)(python|node|bun|java|ruby|perl|php|sh|bash|zsh|fish|dash|ksh|env)[\d.]*")       # it runs what stands behind it
ROOM = {"tmux", "screen", "login", "ps", "lsof"}         # the terminal around it
QUIET = 2.0                  # a file that has not changed for so many seconds is quiet
CLICK = {"darwin": "PRESS THE BIG BUTTON.command"}.get(sys.platform, "press_the_big_button.sh")
BLIND = "nobody can see what runs on this computer (ps gives no answer)"


# ---------- small things ----------
def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def now_():
    return datetime.datetime.now(UTC)


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def stand_in(path):
    """Is this only the empty file which the fence around an agent's command leaves on Linux, in the place of a locked file that does not exist?
    Nobody may write it, and it says nothing."""
    return os.path.isfile(path) and not os.path.getsize(path) and not os.stat(path).st_mode & 0o222


def add_line(house, name, line, head=()):
    path = os.path.join(house, name)
    if not os.path.isdir(house):                         # never make the project's folder anew: its disk may only be away
        raise FileNotFoundError(f"{house} is not there")
    for p in (os.path.dirname(path), path):
        if stand_in(p):
            os.remove(p)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new = not os.path.isfile(path) or not os.path.getsize(path)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(("\t".join(head) + "\n" if new and head else "") + line + "\n")


def cells(*words):
    return "\t".join(" ".join(str(w).split()) for w in words)


def rows(path):
    return [x.split("\t") for x in read(path).splitlines()[1:] if x.strip()] if os.path.isfile(path) else []


def many(x):
    return [x] if isinstance(x, str) else list(x or [])


def commands(x):
    """One command (a list of words) or a list of them."""
    return [] if not x else [x] if all(isinstance(w, str) for w in x) else list(x)


def own(command):
    return [sys.executable if x in ("python3", "{python}") else x for x in command]


def in_time(do, seconds):
    """Do it in a thread of its own: a disk that does not answer must hold up nobody. True when it was done, or the error in words."""
    said = []

    def work():
        try:
            do()
            said.append(True)
        except OSError as e:
            said.append(str(e))
    t = threading.Thread(target=work, daemon=True)
    t.start()
    t.join(seconds)
    return said[0] if said else f"no answer after {seconds:g} seconds"


# ---------- the page ----------
def load():
    """(the page, the project's folder, what is wrong with the page)"""
    path = os.path.join(HERE, "BUTTON.toml") if OUTSIDE else os.path.join(LAB, "docs", "BUTTON.toml")
    try:
        page = tomllib.loads(read(path))
    except (OSError, ValueError) as e:
        return {}, LAB, [f"{path} cannot be read: {e}"]
    return page, os.path.realpath(os.path.expanduser(str(page.get("house") or HERE))) if OUTSIDE else LAB, problems(page)


def problems(page):
    out = [f"nobody knows the word {k}" for k in sorted(set(page) - TOP)] + ([] if page.get("still") else ["not one [[still]]: this button stops nothing"])
    for kind, known in (("still", STILL), ("goes_on", GOES_ON)):
        for b in page.get(kind, []):
            name = b.get("what") or f"a [[{kind}]] without a what"
            out += [f"{name}: nobody knows the word {k}" for k in sorted(set(b) - known)]
            out += [f"{name}: {k} is empty" + why for k, why in (("what", ""), ("by_hand", ": where do you go when this program is broken too?") if kind == "still" else
                                                                 ("because", ": why may it go on?")) if not b.get(k)]
            if not any(b.get(k) for k in (("words", "program", "stands", "quiet") if kind == "still" else ("words", "program"))):
                out.append(f"{name}: how would anybody see it? It needs words or program" + (", or else stands or quiet" if kind == "still" else ""))
            out += [f'{name}: "{w}" is too short or too wide: it would fit programs that are none of your business' for w in many(b.get("words")) + many(b.get("program"))
                    if len(w.strip()) < 4 or RUNNER.fullmatch(w.strip())]
            out += [f"{name}: {k} is a command, as a list of words" for k in ("stop", "start", "stands")
                    if b.get(k) and not all(isinstance(c, list) and c and all(isinstance(w, str) for w in c) for c in commands(b[k]))]
            n = b.get("seconds", 10)
            if not isinstance(n, (int, float)) or isinstance(n, bool) or n <= 0:
                out.append(f"{name}: seconds is a number")
    names = [b.get("what") for k in ("still", "goes_on") for b in page.get(k, [])]
    return out + [f'"{x}" stands there twice' for x in sorted({x for x in names if x and names.count(x) > 1})]


def pressed(flag):
    return os.path.lexists(flag) and not stand_in(flag)


# ---------- what runs on this computer ----------
def processes():
    """[(number, its parent, whose it is, its command)] of everything that runs. What has ended, and only waits for its parent to notice, does not
    run. When not even this program is on the list, the list is worth nothing, and it is empty."""
    try:
        out = subprocess.run(["ps", "-axww", "-o", "pid=,ppid=,uid=,stat=,command="], capture_output=True, text=True, errors="replace", timeout=10, check=False).stdout
    except (OSError, subprocess.TimeoutExpired):
        out = ""
    lines = [p for p in (line.split(None, 4) for line in out.splitlines()) if len(p) == 5 and all(x.lstrip("-").isdigit() for x in p[:3])]
    found = [(n, up, whose, command) for n, up, whose, state, command in lines if not state.startswith("Z")]
    if not lines:                                        # a small Linux without ps
        for d in glob.glob("/proc/[0-9]*"):
            try:
                command, status = read(d + "/cmdline").replace("\0", " ").strip(), dict(x.split(":", 1) for x in read(d + "/status").splitlines() if ":" in x)
            except OSError:
                continue
            if command:
                found.append((os.path.basename(d), status["PPid"], status["Uid"].split()[0], command))
    found = [(int(n), int(up), int(whose), command) for n, up, whose, command in found]
    return found if any(p[0] == os.getpid() for p in found) else []


def folders(numbers):
    """{number: the folder a program works in}, as far as this computer tells us. It may not take long: the button waits for it."""
    out = {}
    for n in numbers if os.path.isdir("/proc/self") else []:
        try:
            out[n] = os.readlink(f"/proc/{n}/cwd")
        except FileNotFoundError:
            out[n] = ""                                  # it has just ended
        except OSError:
            pass
    if numbers and not os.path.isdir("/proc/self") and shutil.which("lsof"):     # macOS
        try:
            said = subprocess.run(["lsof", "-b", "-w", "-a", "-d", "cwd", "-Fpn", "-p", ",".join(map(str, numbers))], capture_output=True, text=True, errors="replace",
                                  timeout=3, check=False).stdout
        except (OSError, subprocess.TimeoutExpired):
            said = ""
        n = None
        for line in said.splitlines():
            if line[:1] == "p":
                n = int(line[1:])
            elif line[:1] == "n" and n:
                out[n] = line[1:]
        out.update({n: "" for n in ended([n for n in numbers if n not in out])})
    return out


def ended(numbers):
    """Which of these programs do not run any more? lsof says nothing about them, and nobody has to be in doubt about a program that has ended.
    This program asks about itself too: a list that does not even know the one who asks says nothing."""
    if not numbers:
        return []
    try:
        said = subprocess.run(["ps", "-o", "pid=,stat=", "-p", ",".join(map(str, [os.getpid(), *numbers]))], capture_output=True, text=True, timeout=3, check=False).stdout
    except (OSError, subprocess.TimeoutExpired):
        return []
    runs = {int(x[0]) for x in map(str.split, said.splitlines()) if len(x) == 2 and x[0].isdigit() and not x[1].startswith("Z")}
    return [n for n in numbers if n not in runs] if os.getpid() in runs else []


def family(numbers, procs):
    """These programs, and everything that they have started."""
    out, grew = set(numbers), True
    while grew:
        new = {p[0] for p in procs if p[1] in out} - out
        out, grew = out | new, bool(new)
    return out


def ancestors(procs):
    """The program itself, and whoever started it: they go last, or nobody would be left to look."""
    up, n, out = {p[0]: p[1] for p in procs}, os.getpid(), []
    while n > 1 and n not in out:
        out.append(n)
        n = up.get(n, 0)
    return out


def places(page, house):
    return [house] + [os.path.realpath(os.path.expanduser(p)) for p in many(page.get("places"))]


def ours(page, house, procs, in_doubt=False):
    """The numbers of the programs that belong to this project: they work in one of its folders, or they name one."""
    where, homes = folders([p[0] for p in procs]), places(page, house)

    def inside(n):
        return in_doubt if n not in where else any(where[n] == h or where[n].startswith(h.rstrip(os.sep) + os.sep) for h in homes)
    return {p[0] for p in procs if any(h in p[3] for h in homes) or inside(p[0])}


def what_runs(command):
    """(the name of the program, the name of the script when it only runs one, was it handed a text to do: sh -c "...")"""
    first, *rest = command.split(None, 8) or [""]
    name = os.path.basename(first).lstrip("-")
    for w in rest if RUNNER.fullmatch(name) else []:
        if not w.startswith("-"):
            return name, os.path.basename(w).split(".")[0], False
        if w[1] != "-" and ("c" in w if name in SHELLS else w[-1] in "ce"):
            return name, "", True
    return name, "", False


def short(command, wide=110):
    """The command as a person reads it: without the folders in front of the program. A Mac writes 110 letters there before anything is said."""
    first, space, rest = command.partition(" ")
    return (os.path.basename(first) + space + rest)[:wide]


def fits(block, command):
    """Is this the program that the block speaks of? A shell that was handed a text (sh -c "...") may only talk about it. So it counts only for
    words that say so themselves: "sh -c while true"."""
    name, script, text = what_runs(command)
    return any(w in command and (not text or " -" in w) for w in many(block.get("words"))) or bool({name, script} & set(many(block.get("program"))))


def named(blocks, command):
    return any(fits(b, command) for b in blocks)


def those(block, page, house, procs):
    """The programs that the block speaks of, as they run now. Of this project only, unless the block says anywhere."""
    found = [p for p in procs if fits(block, p[3])]
    near = {p[0] for p in found} if block.get("anywhere") or not found else ours(page, house, found, in_doubt=True)
    return [p for p in found if p[0] in near]


def free(page, procs):
    """What goes on, and what it has started. For each program the nearest one above it decides that stands on a list; one that stands on both is stopped."""
    up, out = {p[0]: p[1] for p in procs}, set()
    says = {p[0]: "stop" if named(page.get("still", []), p[3]) else "on" for p in procs if named(page.get("still", []) + page.get("goes_on", []), p[3])}
    for n in up:
        above, steps = n, 0
        while above in up and above not in says and steps < 100:
            above, steps = up[above], steps + 1
        out |= {n} if says.get(above) == "on" else set()
    return out


def strangers(page, house, procs):
    """What belongs to this project, runs now, and stands on no list: [(number, command)]"""
    known = family([p[0] for p in procs if named(page.get("still", []) + page.get("goes_on", []), p[3])], procs)
    known |= family([p[0] for p in procs if fits({"program": ME.split(".")[0]}, p[3])], procs) | set(ancestors(procs))      # this button, pressed twice
    idle = {p[0] for p in procs for name, script, _ in [what_runs(p[3])] if name in ROOM or name in SHELLS and not script}       # what a shell starts is on the list itself
    rest = [p for p in procs if p[2] == os.getuid() and p[0] not in known | idle]
    mine = ours(page, house, rest)
    return [(p[0], p[3]) for p in rest if p[0] in mine]


def timetable(page, house):
    """What this computer's own clock starts for this project: [(where it stands, the command)]. cron, and the launch agents of a Mac."""
    out, homes = [], places(page, house)
    if shutil.which("crontab"):
        said = subprocess.run(["crontab", "-l"], capture_output=True, text=True, timeout=10, check=False).stdout
        out += [("crontab", x) for x in said.splitlines() if x.strip() and not x.startswith("#") and any(h in x for h in homes)]
    for path in sorted(glob.glob(os.path.expanduser("~/Library/LaunchAgents/*.plist"))):
        try:
            with open(path, "rb") as fh:
                p = plistlib.load(fh)
        except (OSError, ValueError):
            continue
        text = " ".join([p.get("Program", ""), *map(str, p.get("ProgramArguments", [])), str(p.get("WorkingDirectory", ""))])
        if any(h in text for h in homes):
            out.append((os.path.basename(path), text))
    return out


# ---------- press ----------
class Thing:
    """One thing that has to stand still: what was done to it, and since when it stands."""

    def __init__(self, block, house, page):
        self.block, self.house, self.what, self.page, self.elsewhere = block, house, block.get("what", "?"), page, {}
        self.limit = float(block.get("seconds", 10))
        self.first, self.asked, self.forced, self.foreign, self.back = {}, set(), set(), set(), set()       # its programs, by their numbers
        self.since, self.wrong, self.says = None, "", None if block.get("stands") or block.get("quiet") else ""
        self.moved, self.over = "", threading.Event()
        self.orders = [self.begin(c) for c in commands(block.get("stop"))]
        if self.says is None:
            threading.Thread(target=self.look, daemon=True).start()

    def begin(self, command):
        try:
            return subprocess.Popen(own(command), cwd=self.house if os.path.isdir(self.house) else None, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError as e:
            return str(e)

    def look(self):
        """Its own way to see that it stands still, in a thread of its own, again and again."""
        last, changed = None, time.monotonic()
        while not self.over.wait(0.2):
            said = []
            for command in commands(self.block.get("stands")):
                try:
                    r = subprocess.run(own(command), cwd=self.house, capture_output=True, text=True, timeout=self.limit, stdin=subprocess.DEVNULL, check=False)
                    lines = (r.stdout + "\n" + r.stderr).strip().splitlines()
                    said += [] if r.returncode == 0 else [f"{shlex.join(command)} says no" + (f": {lines[-1][:120]}" if lines else "")]
                except (OSError, subprocess.TimeoutExpired) as e:
                    said.append(f"{shlex.join(command)} gives no answer ({type(e).__name__})")
            if self.block.get("quiet"):
                seen = {}
                for p in (p for one in many(self.block["quiet"]) for p in glob.glob(os.path.join(self.house, one), recursive=True)):
                    try:
                        seen[p] = (os.stat(p).st_size, os.stat(p).st_mtime_ns)
                    except OSError:
                        seen[p] = None
                if last is not None and seen != last:
                    changed = time.monotonic()
                    self.moved = os.path.relpath(next(p for p in {**seen, **last} if seen.get(p) != last.get(p)), self.house)
                last = seen
                if time.monotonic() - changed < QUIET:
                    said.append(f"{self.moved} is still being written" if self.moved else "nobody knows yet whether its files are quiet")
            self.says = "; ".join(said)

    def step(self, procs, t, spare):
        """One look, t seconds after the press. Whatever of it runs is asked to end, and after half of its time it is ended."""
        mine = [p for p in procs if p[0] not in spare and fits(self.block, p[3])]
        new = [p for p in mine if p[0] not in self.elsewhere]
        here = {p[0] for p in new} if self.block.get("anywhere") else ours(self.page, self.house, new, in_doubt=True) if new else set()
        self.elsewhere.update({p[0]: p[0] not in here for p in new})      # the same program for another project is none of our business
        whole = family([p[0] for p in mine if not self.elsewhere[p[0]]], procs) | set(self.first)
        alive = []
        for n, up, whose, command in (p for p in procs if p[0] in whole - spare):
            if n not in self.first and t > 0.5 and up not in self.first and not self.block.get("by_the_clock"):
                self.back.add(n)                                          # nobody of its own family has started it
            begun = self.first.setdefault(n, t)
            if whose != os.getuid():
                self.foreign.add(n)
            elif n not in self.asked:
                self.asked.add(n)
                end(n, signal.SIGTERM)
            elif n not in self.forced and t - begun > self.limit / 2:
                self.forced.add(n)
                end(n, signal.SIGKILL)
            if begun <= 0.5 or t - begun >= 1.5 or n in self.back:        # what the clock starts, and what ends by itself at once, does not count
                alive.append(f"{n} {short(command, 90)}")
        seen = self.block.get("words") or self.block.get("program")
        self.wrong = (BLIND if seen and not procs else ("belongs to somebody else on this computer: " if self.foreign else "still runs: ") + "; ".join(alive[:3]) if alive
                      else self.says if self.says is not None else "nobody has seen yet whether it stands")
        self.since = None if self.wrong else t if self.since is None else self.since

    def result(self):
        """(does it stand still?, in words)"""
        failed = [o if isinstance(o, str) else "it has not ended yet" if o.poll() is None else f"exit {o.poll()}" for o in self.orders if isinstance(o, str) or o.poll() != 0]
        if self.back and not self.foreign:
            return False, f"comes back: somebody has started it again while I looked, {len(self.back)} times. Stop that one too"
        if self.wrong:
            return False, self.wrong
        if failed:
            return False, f"nothing of it runs now, but its own stop command did not work ({failed[0]}): it can come back"
        if not self.first and not self.orders and self.says == "" and not (self.block.get("stands") or self.block.get("quiet")):
            return True, "did not run"
        return True, f"after {self.since:.1f} seconds" + (", by force" if self.forced else "")


def end(number, how):
    try:
        os.kill(number, how)
    except (ProcessLookupError, PermissionError):
        pass


def press(page, house, why, who, wrong):
    for s in (signal.SIGTERM, signal.SIGHUP):            # whoever started this may be one of those that have to go
        signal.signal(s, signal.SIG_IGN)
    begun, stamp = time.monotonic(), iso(now_())
    flag, paper = page.get("flag", FLAG), []
    threading.Thread(target=lambda: paper.append(in_time(lambda: add_line(house, flag, f"{stamp} pressed by {who}: {why}"), 5)), daemon=True).start()
    procs = processes()
    kin = set(ancestors(procs))
    ran = {b.get("what"): bool(those(b, page, house, procs)) for b in page.get("goes_on", [])}
    things = [Thing(b, house, page) for b in page.get("still", [])]
    longest, look_on = max([x.limit for x in things], default=0), float(page.get("look_on", 3))
    while True:
        t = time.monotonic() - begun
        spare = kin | family([os.getpid()], procs) | free(page, procs)
        for x in things:
            x.step(procs, t, spare)
        rested = [x.since for x in things]
        if t > longest + look_on or (all(s is not None for s in rested) and t - max(rested, default=0) >= look_on):
            break
        time.sleep(0.2)
        procs = processes()
    for x in things:
        x.over.set()
    said = paper[0] if paper else "no answer yet"
    lines, bad = table(page, house, things, ran, procs)
    if said is not True:
        lines, bad = [f"  NOT WRITTEN     {flag}: {said}", *lines], [f"{flag} could not be written ({said})", *bad]
    last = {p[0] for b in page.get("still", []) for p in those(b, page, house, procs) if p[0] in kin and p[0] != os.getpid()}
    took = time.monotonic() - begun
    record(house, stamp, "pressed", who, why, "no" if bad else "yes", f"{took:.1f}", "; ".join(bad) or f"{sum(bool(x.first) for x in things)} of {len(things)} ran before")
    try:
        print("\n".join(lines + [f"  THE PAGE        {p}" for p in wrong]))
        print(f"\n{'Everything stands still' if not bad else 'NOT everything stands still: ' + '; '.join(bad)}. {took:.1f} seconds." + (" The one who pressed goes last." if last else "")
              + '\nOnly the owner pulls it out: python3 tools/big_button.py out "<why>"', flush=True)
    finally:
        for n in last:
            end(n, signal.SIGTERM)
    return 1 if bad else 0


def table(page, house, things, ran, procs):
    """(what there is to say, line by line; what does not stand still)"""
    lines, bad = [], []
    for x in things:
        good, words = x.result()
        lines.append(f"  {'stands still' if good else 'STILL MOVES':<14}  {x.what}: {words}" + ("" if good else f"\n{'':18}by hand: {x.block.get('by_hand') or 'the page does not say how'}"))
        bad += [] if good else [x.what]
    for b in page.get("goes_on", []):
        what, before, runs = b.get("what"), ran.get(b.get("what")), those(b, page, house, procs)
        lines.append(f"  {'WENT DOWN TOO' if before and not runs else 'goes on':<14}  {what}: " + ("" if before else "it did not run before either. ") + str(b.get("because")))
        bad += [f"{what} went down too"] if before and not runs else []
    for n, command in strangers(page, house, procs):
        lines.append(f"  NOT ON THE PAGE {n} {short(command)}")
        bad.append(f"not on the page: {short(command, 60)}")
    return lines, bad


def record(house, *words):
    head = ("when", "event", "who", "why", "everything_still", "seconds", "words")
    for top, name in [(house, "ops/button/PRESSED.tsv")] + ([(HERE, "PRESSED.tsv")] if OUTSIDE else []):
        said = in_time(lambda top=top, name=name: add_line(top, name, cells(*words), head), 5)
        if said is not True:
            print(f"big_button: {os.path.join(top, name)} could not be written: {said}", file=sys.stderr)


# ---------- the other commands ----------
def past(house):
    return rows(os.path.join(house, "ops", "button", "PRESSED.tsv"))


def last_words(house):
    done = [r for r in past(house) if r[1] == "pressed"]
    return f"Last pressed {done[-1][0]} by {done[-1][2]} ({done[-1][3]}): " + ("everything stood still" if done[-1][4] == "yes" else f"NOT everything stood still: {done[-1][6]}") if done else "It was never pressed"


def show(page, house, wrong):
    flag, procs = os.path.join(house, page.get("flag", FLAG)), processes()
    mine = family([os.getpid()], procs)
    print("THE BIG BUTTON IS PRESSED     " + (read(flag).strip().replace("\n", "\n" + " " * 30) or "nobody has written down why") if pressed(flag)
          else "THE BIG BUTTON     not pressed. " + last_words(house))
    for kind, title in (("still", "It stops"), ("goes_on", "It lets go on")):
        print(f"\n{title}")
        for b in page.get(kind, []):
            now = [f"{p[0]} {short(p[3], 80)}" for p in those(b, page, house, procs) if p[0] not in mine]
            print(f"  {b.get('what')}: " + (f"{len(now)} now. " + "; ".join(now[:3]) if now else "does not run now" if b.get("words") or b.get("program") else
                                            "seen by " + "; ".join([shlex.join(c) for c in commands(b.get("stands"))] + many(b.get("quiet")))))
            print(f"      {'by hand' if kind == 'still' else 'because'}: {b.get('by_hand' if kind == 'still' else 'because')}")
    rest = strangers(page, house, procs)
    print("\nNobody would stop this" + ("" if rest else f": {'nothing' if procs else BLIND}"))
    for n, command in rest:
        print(f"  {n} {short(command)}")
    for p in wrong:
        print(f"THE PAGE: {p}")
    return 0


def check(page, house, wrong):
    bad, procs = list(wrong), processes()
    still, on = page.get("still", []), page.get("goes_on", [])
    bad += [] if procs else [BLIND]
    bad += [f"runs now, and nobody would stop it: {n} {short(command)}" for n, command in strangers(page, house, procs)]
    for where, line in timetable(page, house):
        if not named(still + on, line) and ME not in line:
            bad.append(f"this computer's clock starts it, and it stands on neither list ({where}): {line[:110]}")
        bad += [f"{b['what']}: this computer's clock starts it again ({where}). Give it a stop command, or write by_the_clock = true if it asks for {page.get('flag', FLAG)} by itself"
                for b in still if fits(b, line) and not b.get("stop") and not b.get("by_the_clock")]
    both = {p[0]: p[3] for b in on for p in those(b, page, house, procs) if named(still, p[3])}
    bad += [f"stands on both lists, and would be stopped: {n} {short(command, 100)}" for n, command in both.items()]
    for folder in [] if OUTSIDE else many(page.get("copies")):
        for name, text in outside(house).items():
            path = os.path.join(os.path.expanduser(folder), name)
            if not os.path.isfile(path) or read(path) != text:
                bad.append(f"the button in {folder} is not this one any more ({name}): python3 tools/big_button.py copy {shlex.quote(folder)}")
                break
    for b in bad:
        print(f"FAIL  {b}")
    print(f"{len(bad)} FAIL" if bad else f"PASS  {len(still)} things to stop, {len(on)} that go on, and nothing of this project runs that the page does not name. {last_words(house)}")
    return 1 if bad else 0


def ask(page, house, who, why):
    if pressed(os.path.join(house, page.get("flag", FLAG))):
        print("It is pressed already. Do nothing more")
        return 0
    add_line(house, "ops/button/ASKED.tsv", cells(iso(now_()), who, why), ("when", "who", "why"))
    print("It is asked for. The clock presses it within a minute (python3 tools/clock.py status: does it run?). Do nothing more")
    return 0


def listen(page, house, wrong):
    """Press it when an agent has asked since it was last pressed or pulled out."""
    since, event = (past(house) or [("", "")])[-1][:2]
    new = [r for r in rows(os.path.join(house, "ops", "button", "ASKED.tsv")) if len(r) == 3 and (r[0] > since or (r[0] == since and event == "out"))]
    if not new or pressed(os.path.join(house, page.get("flag", FLAG))):
        return 0
    return press(page, house, new[0][2], new[0][1], wrong)


def out(page, house, why):
    if os.environ.get("CLAUDECODE") or not sys.stdin.isatty():
        sys.exit("big_button: only the owner pulls it out. Do it yourself, in a terminal of your own: no agent can do it for you")
    flag = os.path.join(house, page.get("flag", FLAG))
    if os.path.lexists(flag):
        lines = [x for x in read(flag).splitlines() if x.strip()]
        others = [x for x in lines if " pressed by " not in x]
        if others:
            sys.exit(f"big_button: somebody else stopped everything too, and wrote: {others[0]}\nLook at that first. Then take the file away with your own hand: rm {flag}")
        print("\n".join(lines))
        os.remove(flag)
    todo = [b for b in page.get("still", []) if b.get("start")]
    for b in todo:
        for c in commands(b["start"]):
            subprocess.Popen(own(c), cwd=house, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    time.sleep(2 if todo else 0)
    procs, bad = processes(), 0
    for b in todo:
        runs = not (b.get("words") or b.get("program")) or those(b, page, house, procs)
        bad += not runs
        print(f"  {'runs again' if runs else 'DOES NOT RUN'}  {b['what']}")
    print("The button is out. What asks for it goes on by itself. What was stopped in the middle of something does not: look at that yourself")
    record(house, iso(now_()), "out", "the owner", why, "", "", "")
    return 1 if bad else 0


def tried(house, days):
    done = [r for r in past(house) if r[1] == "pressed"]
    fresh = done and now_() - datetime.datetime.fromisoformat(done[-1][0].replace("Z", "+00:00")) <= datetime.timedelta(days=days)
    print(last_words(house) + ("" if fresh or not done else f". That is more than {days:g} days ago"))
    return 0 if fresh and done[-1][4] == "yes" else 1


def outside(house):
    """{name: text}: what lies in the folder outside."""
    press_it = f'#!/bin/sh\n# Click on it, or press it from another computer: ssh <this computer> \'sh "<this file>"\'\ncd "$(dirname "$0")" && exec "{sys.executable}" {ME} press "pressed from outside"\n'
    return {ME: read(_REAL), "BUTTON.toml": f'house = "{house}"\n' + read(os.path.join(LAB, "docs", "BUTTON.toml")), CLICK: press_it}


def copy(house, folder):
    if OUTSIDE:
        sys.exit("big_button: this is a copy already. Make a new one inside the project")
    folder = os.path.realpath(os.path.expanduser(folder))
    if folder == house or folder.startswith(house + os.sep):
        sys.exit("big_button: that is inside the project. Take a place that is still there when the project's own disk is not")
    os.makedirs(folder, exist_ok=True)
    for name, text in outside(house).items():
        with open(os.path.join(folder, name), "w", encoding="utf-8") as fh:
            fh.write(text)
    os.chmod(os.path.join(folder, CLICK), 0o755)
    print(f'The button lies in {folder}. Press it there once, now. Write copies = ["{folder}"] at the top of docs/BUTTON.toml, and check says when it is no longer the same')
    return 0


def main(a):
    page, house, wrong = load()
    if a[:1] == ["press"] and len(a) == 2 and a[1].strip():
        if os.environ.get("SANDBOX_RUNTIME"):            # from inside Claude Code's fence nobody sees the other programs, let alone ends them
            return ask(page, house, "an agent", a[1])
        print(f"The big button: {a[1]}", flush=True)
        return press(page, house, a[1], "an agent" if os.environ.get("CLAUDECODE") else os.environ.get("USER") or "somebody", wrong)
    if a[:1] == ["ask"] and len(a) == 3:
        return ask(page, house, a[1], a[2])
    if a[:1] == ["tried"] and len(a) <= 2 and all(x.isdigit() for x in a[1:]):
        return tried(house, float(a[1]) if a[1:] else 7)
    if a == ["listen"]:
        return listen(page, house, wrong)
    if a in ([], ["check"]):
        return check(page, house, wrong) if a or not page else show(page, house, wrong)
    if a[:1] == ["out"] and len(a) == 2:
        return out(page, house, a[1])
    if a[:1] == ["copy"] and len(a) == 2:
        return copy(house, a[1])
    print(__doc__.split("why:")[0].strip())
    return 2


if __name__ == "__main__":
    try:
        code = main(sys.argv[1:])
        sys.stdout.flush()
    except BrokenPipeError:             # | head: whoever reads has seen enough
        with open(os.devnull, "w", encoding="utf-8") as nobody:
            os.dup2(nobody.fileno(), sys.stdout.fileno())
        code = 1
    sys.exit(code)
