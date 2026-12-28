#!/usr/bin/env python3
"""The work of every night: each piece is whole or not there, and a day gets its stamp when all of its pieces are there.

usage: python3 tools/night.py                    the morning page: the oldest day that is not finished, and what is missing from yesterday
       python3 tools/night.py tick               makes what is missing, the oldest day first (a clock starts it every hour)
       python3 tools/night.py need <day> [<piece>]       whoever wants to read a day asks here: its files, or the name of the piece
                                                 that is missing (exit 1). "yesterday" is a day too
       python3 tools/night.py need part of <day>         a day that is not finished, by its real name
       python3 tools/night.py go <day> "<what was put right>" --by <you>      after the cord: try again
       python3 tools/night.py again <day> <piece> "<why>" --by <you>          makes a piece once more, and all that was made from it
       python3 tools/night.py beside <piece> [<how many days>]     a changed program works beside the old one: is the result the same?
       python3 tools/night.py without <day> <piece> "<why>"        the owner: this day may pass without this piece
       python3 tools/night.py keep <day> "<why>"                   the owner: a file was changed after the stamp, and the new one is right
       python3 tools/night.py check [all]        the settings, and the last days against their stamps (exit 1 when something is off);
                                                 all: every day, and every file read from its first to its last byte
why: book chapter 33. A half-finished table looks like a finished one, and what is made from it is half finished too. So a piece is
made on a rack (ops/night/rack/) and gets its place in one step. The program that does it has no memory: it looks at the shelf, finds
the oldest day that is not finished and makes what is missing there, so it can be stopped at any moment. A piece that fails is tried
once more; then the cord is pulled, and the days after it wait, because some numbers count on from the day before. Which pieces, from
which programs, and which faults may pass: docs/NIGHT.toml, the owner's page. A program of yours writes to {out} and ends with exit 0;
with exit 75 it says "not there yet, ask me again later", and anything else is a failure, with its last line as the reason.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
import contextlib
import datetime
import fcntl
import graphlib
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import tomllib

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
PAGE = os.path.join(LAB, "docs", "NIGHT.toml")
HOME = os.path.join(LAB, "ops", "night")
STAMPS, TRIES, RACK, NOTES, OLD = (os.path.join(HOME, x) for x in ("stamps", "tries", "rack", "without", "old"))
CORD, MORNING, LOCK, BOOKED = (os.path.join(HOME, x) for x in ("CORD.tsv", "MORNING.md", "lock", "again.json"))
UTC, DAY = datetime.timezone.utc, datetime.timedelta(days=1)
NOT_YET = 75                       # what a program ends with when the thing it fetches is not there yet
CUTS = 5                           # a piece that was cut off so often is probably what stops the computer
HOLDER = re.compile(r"\{([a-z][a-z0-9_.]*)(?::([^{}]+))?\}")
DEFAULTS = {"what": "", "needs": [], "can_do_without": [], "counts_on_from": [], "start": "", "check": [], "minutes": 10, "since": "",
            "gone_soon": False, "goes_outside": False, "late_hours": 24}
WORDS = {"python", "day", "day_before", "out", "rack", "number", "file"}      # what {...} may hold beside the names of pieces
TOP = {"from", "every", "closed", "ready_at", "done_by", "try_again_after", "look_back", "piece", "may_pass"}
RULE = {"id", "piece", "when_it_says", "why", "days_in_a_row"}


def stop(why):
    sys.exit("night: " + why)


# ---------- time and files ----------
def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def at(text):
    return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


@contextlib.contextmanager
def handle(fd):
    try:
        yield fd
    finally:
        os.close(fd)


def to_disk(path):
    """Wait until it is really on the disk, and not only in the computer's memory: a power cut is no excuse."""
    for one in ([os.path.join(r, f) for r, _, fs in os.walk(path) for f in fs] + [path]) if os.path.isdir(path) else [path]:
        with handle(os.open(one, os.O_RDONLY)) as fd:
            try:
                fcntl.fcntl(fd, fcntl.F_FULLFSYNC)         # a Mac says "written" earlier than it is, unless it is asked like this
            except (AttributeError, OSError):              # every other computer, and disks that do not know the question
                os.fsync(fd)


def write_json(path, d):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=1, ensure_ascii=False)
    to_disk(path + ".new")
    os.replace(path + ".new", path)


def clear(path):
    if os.path.isdir(path) and not os.path.islink(path):
        shutil.rmtree(path)
    elif os.path.lexists(path):
        os.remove(path)


def names_in(folder):
    return sorted(os.listdir(folder)) if os.path.isdir(folder) else []


def looks(path):
    """What can be seen without opening it: how big it is and when it was written; of a folder, the same for all that is in it."""
    if not os.path.isdir(path):
        st = os.stat(path)
        return [st.st_size, st.st_mtime_ns]
    inside = [(os.path.relpath(os.path.join(r, f), path), os.stat(os.path.join(r, f))) for r, _, fs in os.walk(path) for f in fs]
    text = "\n".join(f"{name} {st.st_size} {st.st_mtime_ns}" for name, st in sorted(inside, key=lambda x: x[0]))
    return [sum(st.st_size for _, st in inside), hashlib.sha256(text.encode()).hexdigest()[:16]]


def mark(path):
    """A short sign made from all that is in it: two files with the same sign are the same."""
    h = hashlib.sha256()
    for one in sorted(os.path.join(r, f) for r, _, fs in os.walk(path) for f in fs) if os.path.isdir(path) else [path]:
        if one != path:
            h.update(os.path.relpath(one, path).encode() + b"\0")
        with open(one, "rb") as fh:
            for block in iter(lambda: fh.read(1 << 20), b""):
                h.update(block)
    return h.hexdigest()[:16]


def note(day, piece, what, who, words, now):
    """One line in ops/night/CORD.tsv: when the line stood still, why, and who let it go on."""
    os.makedirs(HOME, exist_ok=True)
    new = not os.path.isfile(CORD)
    with open(CORD, "a", encoding="utf-8") as fh:
        fh.write(("when\tday\tpiece\twhat\twho\twords\n" if new else "")
                 + "\t".join(" ".join(str(x).split()) for x in (iso(now), day, piece, what, who, words)) + "\n")


@contextlib.contextmanager
def at_work():
    """True for the one who may work now, False when somebody is at it. The computer itself gives it back when a program dies."""
    os.makedirs(HOME, exist_ok=True)
    with open(LOCK, "a", encoding="utf-8") as fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            mine = True
        except BlockingIOError:
            mine = False
        yield mine


def somebody_is_at_work():
    if not os.path.isfile(LOCK):
        return False
    with open(LOCK, encoding="utf-8") as fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False


# ---------- the owner's page ----------
def fill(text, values):
    """Put the values into {day}, {day:%Y%m%d}, {out}, {sales}, {before.store} ..."""
    def one(m):
        value = values[m[1]]
        return value.strftime(m[2] or "%Y-%m-%d") if isinstance(value, datetime.date) else str(value)
    return HOLDER.sub(one, text)


def clock_time(text):
    return datetime.datetime.strptime(str(text), "%H:%M").time()


def problems(page):
    """What is wrong with the page, in words."""
    out = [f"it has {k}, which nobody knows" for k in page if k not in TOP]
    try:
        first = str(datetime.date.fromisoformat(str(page.get("from"))))
    except ValueError:
        return out + ['from: the first day that should be there, like "2027-03-01"']
    for k, good in (("ready_at", clock_time), ("done_by", clock_time), ("try_again_after", float), ("look_back", int)):
        try:
            good(page.get(k, "00:12" if good is clock_time else 1))
        except (ValueError, TypeError):
            out.append(f"{k}: " + ('a time like "00:12", in UTC' if good is clock_time else "a number"))
    if page.get("every", "day") not in ("day", "weekday"):
        out.append('every: "day" or "weekday"')
    named = [p.get("name") for p in page.get("piece", [])]
    given = {}
    for p in page.get("piece", []):
        name = str(p.get("name") or "")
        if not re.fullmatch(r"[a-z][a-z0-9_]*", name) or name in WORDS or named.count(name) > 1:
            out.append(f'a piece is called "{name}": small letters, digits and _, each name once, and none of {", ".join(sorted(WORDS))}')
            continue
        wrong = [f"it has {k}, which nobody knows" for k in p if k not in DEFAULTS and k not in ("name", "command", "gives")]
        for k in ("needs", "can_do_without", "counts_on_from"):
            wrong += [f"{k} names {x}, and there is no such piece" for x in p.get(k, []) if x not in named]
        others = p.get("needs", []) + p.get("can_do_without", [])
        said = set(p.get("needs", []) + p.get("can_do_without", [])) | {"before." + x for x in p.get("counts_on_from", [])}
        for key in ("command", "check"):
            used = {m[1] for word in p.get(key, []) for m in HOLDER.finditer(str(word))}
            wrong += [f"{key} has {{{x}}}: " + ("say it under counts_on_from" if x.startswith("before.") else "say it under needs or can_do_without" if x in named else "nobody knows what that is")
                      for x in sorted(used - WORDS - said)]
        text = " ".join(map(str, p.get("command", [])))
        gives = str(p.get("gives") or "")
        if "{out}" not in text and "{rack}" not in text:
            wrong.append("command: the program has to be told where the rack is: {out}, or {rack} for the folder it is in")
        if "{day" not in gives or {m[1] for m in HOLDER.finditer(gives)} - {"day"} or os.path.isabs(gives):
            wrong.append('gives: its place on the shelf, with the day in it: "data/{day}/sales.csv"')
        if gives in given:
            wrong.append(f"gives: {given[gives]} has the same place")
        given[gives] = name
        if p.get("gone_soon") and (p.get("counts_on_from") or any(not q.get("gone_soon") for q in page["piece"] if q.get("name") in others)):
            wrong.append("gone_soon is for a piece that is fetched, and it can only need pieces that are gone soon as well")
        if p.get("goes_outside") and "{number}" not in text:
            wrong.append("goes_outside: give the other side the {number}, so that it sees when the same thing comes twice")
        since = {q["name"]: str(q.get("since") or first) for q in page["piece"] if q.get("name")}
        wrong += [f"it needs {x}, which begins later" for x in others if since.get(x, first) > since[name]]
        wrong += [f"what does it count on from on the first day? {x} needs start = \"<a file>\"" for x in p.get("counts_on_from", [])
                  if x in named and since[name] <= since[x] and not next(q for q in page["piece"] if q.get("name") == x).get("start")]
        out += [f"{name}: {w}" for w in wrong]
    if not out:
        try:
            in_order(page["piece"] if "piece" in page else [])
        except graphlib.CycleError as e:
            out.append("a circle, so nobody can begin: " + " needs ".join(reversed(e.args[1])))
    for r in page.get("may_pass", []):
        out += [f"{r.get('id', 'a rule')}: it has {k}, which nobody knows" for k in r if k not in RULE]
        if not all(str(r.get(k) or "").strip() for k in ("id", "piece", "when_it_says", "why")) or r.get("piece") not in named:
            out.append(f"{r.get('id', 'a rule')}: a rule has an id, a piece, when_it_says (words of the program that failed) and why")
        out += [f"{r.get('id')}: {x} cannot do without {r['piece']}, so no rule can let it pass" for x in cannot_do_without(page, r.get("piece"))]
    return out


def cannot_do_without(page, name):
    return [p["name"] for p in page.get("piece", []) if name in p.get("needs", []) + p.get("counts_on_from", [])]


def in_order(pieces):
    """The pieces in the order in which they can be made, the ones that need nothing first."""
    named = {p["name"]: p for p in pieces}
    graph = {p["name"]: p.get("needs", []) + p.get("can_do_without", []) for p in pieces}
    return [named[x] for x in graphlib.TopologicalSorter(graph).static_order()]


def load():
    if not os.path.isfile(PAGE):
        stop("there is no docs/NIGHT.toml yet: the page on which the owner writes the pieces of a day")
    try:
        page = tomllib.loads(read(PAGE))
    except ValueError as e:
        stop(f"docs/NIGHT.toml cannot be read: {e}")
    wrong = problems(page)
    if wrong:
        stop("docs/NIGHT.toml is not right yet:\n  " + "\n  ".join(wrong))
    page["piece"] = [{**DEFAULTS, **p, "since": str(p.get("since") or page["from"])} for p in in_order(page.get("piece", []))]
    return {"every": "day", "closed": [], "ready_at": "00:12", "done_by": "06:00", "try_again_after": 10, "look_back": 7, "may_pass": [], **page}


# ---------- days and pieces ----------
def is_a_day(page, d):
    return not (page["every"] == "weekday" and d.weekday() > 4) and str(d) not in {str(x) for x in page["closed"]}


def days(page, now):
    """Every day that should be there by now, the oldest first. A day that is closed is not missing."""
    d, last = datetime.date.fromisoformat(str(page["from"])), now.date() - (DAY if now.time() >= clock_time(page["ready_at"]) else 2 * DAY)
    out = []
    while d <= last:
        if is_a_day(page, d):
            out.append(str(d))
        d += DAY
    return out


def day_before(page, day):
    d, first = datetime.date.fromisoformat(day) - DAY, datetime.date.fromisoformat(str(page["from"]))
    while d >= first and not is_a_day(page, d):
        d -= DAY
    return str(d) if d >= first else None


def pieces(page, day):
    return [p for p in page["piece"] if p["since"] <= day]


def piece_named(page, name):
    return next((p for p in page["piece"] if p["name"] == name), None) or stop(f"there is no piece called {name}. There are: " + ", ".join(p["name"] for p in page["piece"]))


def place(p, day):
    return os.path.join(LAB, fill(p["gives"], {"day": datetime.date.fromisoformat(day)}).rstrip("/"))


def short(path):
    return os.path.relpath(path, LAB)


def there(p, day):
    path = place(p, day)
    return os.path.isdir(path) or (os.path.isfile(path) and os.path.getsize(path) > 0)


def list_mark(page, day):
    return hashlib.sha256(json.dumps(sorted([p["name"], p["gives"]] for p in pieces(page, day))).encode()).hexdigest()[:8]


def let_pass(day, name):
    path = os.path.join(NOTES, f"{day}.{name}.json")
    return json.loads(read(path)) if os.path.isfile(path) else None


def stamp_of(day):
    """(the stamp, the mark of the list it was compared with), or (None, "")."""
    name = next((x for x in names_in(STAMPS) if x.startswith(day + ".") and x.endswith(".json")), None)
    return (json.loads(read(os.path.join(STAMPS, name))), name.split(".")[1]) if name else (None, "")


def differs(stamp):
    """[(piece, "is gone" or "was changed")]: what is no longer as it was when the day got its stamp."""
    out = []
    for name, was in stamp["pieces"].items():
        path = os.path.join(LAB, was["path"])
        if not os.path.exists(path):
            out.append((name, "is gone"))
        elif looks(path) != was["looks"] and mark(path) != was["mark"]:
            out.append((name, "was changed"))
    return out


def tries(day, name):
    """What was tried since somebody last said "go on", the first try first."""
    folder = os.path.join(TRIES, day)
    made = json.loads(read(os.path.join(folder, "made.json"))) if os.path.isfile(os.path.join(folder, "made.json")) else {}
    out = {made[name]["n"]: made[name]} if name in made else {}
    for x in names_in(folder):
        m = re.fullmatch(re.escape(name) + r"\.(\d+)\.json", x)
        if m:
            out[int(m[1])] = {"n": int(m[1]), **json.loads(read(os.path.join(folder, x)))}
    return [out[n] for n in sorted(out)]


def tidy_tries(page, day):
    """After the stamp, what went well needs one file for the whole day. What failed stays as it is: it says why."""
    folder, made = os.path.join(TRIES, day), {}
    for p in pieces(page, day):
        good = [t for t in tries(day, p["name"]) if t.get("looks")]
        if good:
            made[p["name"]] = good[-1]
    write_json(os.path.join(folder, "made.json"), made)
    for name in made:
        for t in [t for t in tries(day, name) if t.get("looks")]:
            for x in ("json", "txt"):
                clear(os.path.join(folder, f"{name}.{t['n']}.{x}"))


def pulled(day):
    """[(piece, why)] when the cord was pulled on this day."""
    return [(x[:-5], read(os.path.join(TRIES, day, x)).strip()) for x in names_in(os.path.join(TRIES, day)) if x.endswith(".cord")]


def state(page, p, day, now):
    """How it stands with a piece that is not on the shelf: ("open" | "wait" | "stopped", why)."""
    got = tries(day, p["name"])
    failed, late, cut = ([t for t in got if t.get("result") == r] for r in ("failed", "late", None))
    if len(failed) > 1:
        return "stopped", f"it failed twice: {failed[-1]['why']}"
    if late and now - at(late[0]["began"]) > datetime.timedelta(hours=p["late_hours"]):
        return "stopped", f"it was still not there after {p['late_hours']} hours: {late[-1]['why']}"
    if len(cut) >= CUTS:
        return "stopped", f"it was cut off {len(cut)} times before it was finished. Is it what stops the computer?"
    last = max(failed + late, key=lambda t: t["n"], default=None)
    if last and now < at(last["ended"]) + datetime.timedelta(minutes=max(page["try_again_after"], 5 if last["result"] == "late" else 0)):
        return "wait", last["why"]
    return "open", last["why"] if last else ""


def rule_for(page, p, day, why):
    """The written rule that lets this day pass without this piece, or None. A rule that is needed too often is a fault itself."""
    for r in page["may_pass"]:
        if r["piece"] == p["name"] and r["when_it_says"].lower() in why.lower():
            d, row = day_before(page, day), 0
            while d and (let_pass(d, p["name"]) or {}).get("rule"):
                d, row = day_before(page, d), row + 1
            if row < r.get("days_in_a_row", 1):
                return r
    return None


def ready(page, p, day):
    """Is all there that this piece is made from?"""
    named = {q["name"]: q for q in pieces(page, day)}
    return all(there(named[x], day) for x in p["needs"]) and all(there(named[x], day) or let_pass(day, x) for x in p["can_do_without"])


def next_job(page, now):
    """Look at the shelf and say what comes next: (what, day, piece, words), or None. Nothing is remembered from the time before."""
    due, held = days(page, now), False
    recent, stamped = set(due[-page["look_back"]:]), {x.split(".")[0]: x.split(".")[1] for x in names_in(STAMPS) if x.endswith(".json")}
    for day in due:
        if day in stamped and day not in recent and stamped[day] == list_mark(page, day):
            continue
        cord = dict(pulled(day))
        if day in stamped:
            off = differs(stamp_of(day)[0])
            changed = [name for name, what in off if what == "was changed" and name not in cord]
            if changed:
                return "cord", day, changed[0], "its file was changed after the day got its stamp"
            if not off and stamped[day] == list_mark(page, day):
                continue
            if not cord:
                return "take the stamp off", day, off[0][0] if off else "", f"{off[0][0]} is gone" if off else "the list of pieces is a new one"
        todo = [p for p in pieces(page, day) if not there(p, day) and not let_pass(day, p["name"])]
        how = {p["name"]: state(page, p, day, now) for p in todo}
        for p in todo:
            word, why = how[p["name"]]
            if word == "stopped" and p["name"] not in cord:
                rule = rule_for(page, p, day, why)
                return ("let it pass", day, p["name"], rule) if rule else ("cord", day, p["name"], why)
        for p in todo:
            if how[p["name"]][0] == "open" and ready(page, p, day) and (p["gone_soon"] or not (held or cord)):
                return "make", day, p["name"], ""
        if not todo and not held and not cord:
            stale = made_from_old(page, day)
            return ("make it again", day, *stale) if stale else ("stamp", day, "", "")
        held = True
    return None


# ---------- one piece ----------
def mark_now(p, day):
    """The mark of a piece on the shelf. Its file is read only when nobody has done it since it was written."""
    path = place(p, day)
    seen, stamp = looks(path), stamp_of(day)[0]
    for was in ([stamp["pieces"].get(p["name"])] if stamp else []) + tries(day, p["name"])[::-1]:
        if was and was.get("looks") == seen:
            return was["mark"]
    return mark(path)


def sources(page, p, day):
    """{name: path} of all that this piece is made from; "before.store" is the store of the day before."""
    named, before = {q["name"]: q for q in page["piece"]}, day_before(page, day)
    out = {x: place(named[x], day) for x in p["needs"] + p["can_do_without"]}
    for x in p["counts_on_from"]:
        out["before." + x] = place(named[x], before) if before and before >= named[x]["since"] else os.path.join(LAB, named[x]["start"])
    return out


def marks_of_sources(page, p, day):
    named, before, out = {q["name"]: q for q in page["piece"]}, day_before(page, day), {}
    for name, path in sources(page, p, day).items():
        q, d = named[name.removeprefix("before.")], before if name.startswith("before.") else day
        if os.path.exists(path):
            out[name] = mark_now(q, d) if d and path == place(q, d) else mark(path)
    return out


def made_from_old(page, day):
    """(piece, why) when a piece was made from something that is no longer what is on the shelf. It is not wrong to make it again."""
    for p in pieces(page, day):
        if there(p, day) and not p["goes_outside"]:
            seen = looks(place(p, day))
            was = next((t for t in tries(day, p["name"])[::-1] if t.get("looks") == seen), None)
            now = marks_of_sources(page, p, day) if was and was.get("from") is not None else None
            if now is not None and now != was["from"]:
                return p["name"], "it was made from " + ", ".join(sorted(k for k in set(now) | set(was["from"]) if now.get(k) != was["from"].get(k))) + ", and that has changed since"
    return None


def last_line(log):
    return next((x.strip()[:300] for x in reversed(read(log).splitlines()) if x.strip()), "it said nothing")


def run(command, log, minutes):
    """(how it ended, its last line). Whatever it started is stopped with it."""
    with open(log, "ab") as fh:
        try:
            child = subprocess.Popen(command, cwd=LAB, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT, start_new_session=True)
        except OSError as e:
            return "failed", f"it cannot be started: {e}"
        try:
            code = child.wait(minutes * 60)
        except subprocess.TimeoutExpired:
            return "failed", f"it was not finished after {minutes} minutes"
        finally:
            if child.poll() is None:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()
    if code == NOT_YET:
        return "late", last_line(log)
    return ("made", "") if code == 0 else ("failed", last_line(log) if code > 0 else f"it was stopped from outside (signal {-code})")


def on_the_rack(page, p, day, folder, log):
    """Make a piece on the rack: (how it ended, why, the path of what lies there)."""
    out = os.path.join(folder, os.path.basename(place(p, day)))
    os.makedirs(folder)
    before = day_before(page, day)
    values = {"python": sys.executable, "day": datetime.date.fromisoformat(day), "day_before": datetime.date.fromisoformat(before) if before else "none",
              "rack": folder, "out": out, "file": out, "number": f"{day}.{p['name']}", **sources(page, p, day)}
    how, why = run([fill(str(x), values) for x in p["command"]], log, p["minutes"])
    if how == "made" and not (os.path.isdir(out) and os.listdir(out) or os.path.isfile(out) and os.path.getsize(out)):
        how, why = "failed", f"it ended well, and nothing lies on the rack ({os.path.basename(out)})"
    if how == "made" and p["check"]:
        how, why = run([fill(str(x), values) for x in p["check"]], log, p["minutes"])
        how, why = ("made", "") if how == "made" else ("failed", f"the check says no: {why}")
    return how, why, out


def make(page, p, day, now):
    """One try: on the rack, checked, and then to its place in one step."""
    name, target = p["name"], place(p, day)
    n = max([t["n"] for t in tries(day, name)], default=0) + 1
    book, log = (os.path.join(TRIES, day, f"{name}.{n}.{x}") for x in ("json", "txt"))
    entry, started = {"began": iso(now)}, time.monotonic()
    write_json(book, entry)                                # it is written down before it begins: a try without an end was cut off
    clear(log)
    entry["from"] = marks_of_sources(page, p, day)
    how, why, out = on_the_rack(page, p, day, os.path.join(RACK, f"{day}.{name}.{n}"), log)
    entry.update(ended=iso(now + datetime.timedelta(seconds=round(time.monotonic() - started))), result=how, seconds=round(time.monotonic() - started, 1))
    if how != "made":
        write_json(book, {**entry, "why": why})
    else:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        coming = os.path.join(os.path.dirname(target), ".coming." + os.path.basename(target))
        clear(coming)
        shutil.move(out, coming)                           # the shelf may be another disk: first all of it there, under a name that nobody reads
        to_disk(coming)
        write_json(book, {**entry, "mark": mark(coming), "looks": looks(coming)})
        os.replace(coming, target)                         # this is the one step
        to_disk(os.path.dirname(target))
    clear(os.path.join(RACK, f"{day}.{name}.{n}"))
    print(f"{day}  {name}: " + (f"made in {entry['seconds']} s" if how == "made" else f"not there yet: {why}" if how == "late" else f"failed: {why}"))


# ---------- the stamp, the cord, and what a rule lets pass ----------
def give_stamp(page, day, now):
    """Count: is every piece there? Then the stamp says so, and which list was used. A file that somebody put there by hand is checked."""
    entries, notes = {}, {}
    for p in pieces(page, day):
        name, path = p["name"], place(p, day)
        passed = None if there(p, day) else let_pass(day, name)
        if passed:
            notes[name] = passed
            continue
        seen = looks(path)
        was = next((t for t in tries(day, name)[::-1] if t.get("looks") == seen), None)
        if not was and p["check"]:
            log = os.path.join(TRIES, day, f"{name}.by_hand.txt")
            os.makedirs(os.path.dirname(log), exist_ok=True)
            clear(log)
            how, why = run([fill(str(x), {"python": sys.executable, "day": datetime.date.fromisoformat(day), "out": path, "file": path, **sources(page, p, day)}) for x in p["check"]], log, p["minutes"])
            if how != "made":
                return pull(day, name, f"somebody has put a file at {short(path)}, and the check says no: {why}", now)
        how = f"made {was['began']}, try {was['n']}" if was and was["result"] == "made" else f"kept: {was['why']}" if was else "found on the shelf"
        if p["goes_outside"] and was and was.get("from", {}) != marks_of_sources(page, p, day):
            how += "; it had left the house before what it was made from was made again"
        entries[name] = {"path": short(path), "mark": was["mark"] if was else mark(path), "looks": seen, "how": how}
    write_json(os.path.join(STAMPS, f"{day}.{list_mark(page, day)}.json"), {"day": day, "finished": iso(now), "pieces": entries, "without": notes})
    tidy_tries(page, day)
    print(f"{day}  has its stamp: {len(entries)} of {len(pieces(page, day))} pieces are there" + "".join(f"; without {k} ({v.get('rule') or v['by']}: {v['why']})" for k, v in notes.items()))


def pull(day, name, why, now):
    """The cord: nothing goes on with this day, and the days after it wait."""
    folder = os.path.join(TRIES, day)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + ".cord"), "w", encoding="utf-8") as fh:
        fh.write(why + "\n")
    note(day, name, "the cord", "night", why, now)
    print(f"{day}  THE CORD: {name}: {why}")


def pass_by_rule(day, name, rule, now):
    said = tries(day, name)[-1]["why"]
    write_json(os.path.join(NOTES, f"{day}.{name}.json"), {"rule": rule["id"], "why": rule["why"], "it_said": said, "by": "a rule", "at": iso(now)})
    note(day, name, "let pass", rule["id"], rule["why"], now)
    print(f"{day}  goes on without {name}: rule {rule['id']}, {rule['why']}")


def put_away(paths, day, now):
    """Nothing is thrown away: what leaves the shelf lies in ops/night/old/."""
    for path in paths:
        if os.path.lexists(path):
            kept = os.path.join(OLD, iso(now).replace(":", ""), day, os.path.basename(path))
            os.makedirs(os.path.dirname(kept), exist_ok=True)
            clear(kept)
            shutil.move(path, kept)


def stamps_of(day):
    return [os.path.join(STAMPS, x) for x in names_in(STAMPS) if x.startswith(day + ".")]


def made_from(page, start, now):
    """Everything that was made from these pieces, on the same day and on every day after it: (what can be made again, what has left
    the house already and cannot be taken back)."""
    hit, sent = set(start), []
    for day in days(page, now):
        before = day_before(page, day)
        for p in pieces(page, day):
            if any((day, x) in hit for x in p["needs"] + p["can_do_without"]) or any((before, x) in hit for x in p["counts_on_from"]):
                if p["goes_outside"] and there(p, day):
                    sent.append((day, p["name"]))
                else:
                    hit.add((day, p["name"]))
    return sorted(hit - set(start)), sent


def tell_sent(sent):
    if sent:
        print("Not done again, because it has left the house: " + ", ".join(f"{name} of {day}" for day, name in sent) + ". It was made from the old one. Whoever got it has to hear it from you")


def book_again(page, what, now):
    """Take these pieces off the shelf, and the stamps of their days. It is written down first, so that a power cut cannot stop it half-way."""
    write_json(BOOKED, {"at": iso(now), "pieces": sorted(what)})
    do_booked(page)


def do_booked(page):
    if os.path.isfile(BOOKED):
        job = json.loads(read(BOOKED))
        when = at(job["at"])
        for day in sorted({d for d, _ in job["pieces"]}):
            put_away(stamps_of(day), day, when)
        for day, name in job["pieces"]:
            put_away([place(piece_named(page, name), day)], day, when)
        os.remove(BOOKED)


def tick(page, now, minutes=50):
    """Look at the shelf, do the next thing, look again, until nothing is left that can be done or the hour is nearly over."""
    if os.path.exists(os.path.join(LAB, "ops", "HALT")):
        print("ops/HALT is there: nothing starts until you delete it")
        return 0
    began = time.monotonic()
    with at_work() as mine:
        if not mine:
            print("the one before is still at work")
            return 0
        do_booked(page)
        for raw in names_in(RACK):
            print(f"{raw} was on the rack and not finished. It is thrown away and made again")
            clear(os.path.join(RACK, raw))
        while time.monotonic() - began < minutes * 60:
            moment = now + datetime.timedelta(seconds=int(time.monotonic() - began))
            job = next_job(page, moment)
            if not job:
                break
            what, day, name, words = job
            if what == "make":
                make(page, piece_named(page, name), day, moment)
            elif what == "stamp":
                give_stamp(page, day, moment)
            elif what == "let it pass":
                pass_by_rule(day, name, words, moment)
            elif what == "cord":
                pull(day, name, words, moment)
            elif what == "make it again":
                note(day, name, "made again", "night", words, moment)
                print(f"{day}  {name} is made again: {words}")
                book_again(page, [(day, name)], moment)
            else:
                note(day, name, "stamp taken off", "night", words, moment)
                print(f"{day}  loses its stamp: {words}")
                put_away(stamps_of(day), day, moment)
        text = morning(page, now + datetime.timedelta(seconds=int(time.monotonic() - began)))
        with open(MORNING + ".new", "w", encoding="utf-8") as fh:
            fh.write("\n".join(text) + "\n")
        os.replace(MORNING + ".new", MORNING)
    return 0


# ---------- the morning page, and who may read a day ----------
def finished(page, day, look=True):
    stamp, used = stamp_of(day)
    return bool(stamp) and used == list_mark(page, day) and not (look and differs(stamp))


def missing_from(page, day):
    return [p["name"] for p in pieces(page, day) if not there(p, day) and not let_pass(day, p["name"])]


def waits_for(page, day, now):
    """What a day that is not finished waits for, in words."""
    cord = pulled(day)
    if cord:
        name, why = cord[0]
        if "after the day got its stamp" in why:
            return f"The cord was pulled: {name}: {why}. The owner says keep, or somebody makes it again"
        log = next((f" ({short(os.path.join(TRIES, day, x))})" for x in names_in(os.path.join(TRIES, day))[::-1] if x.startswith(name + ".") and x.endswith(".txt")), "")
        return f"The cord was pulled: {name}: {why}{log}. When it is put right: python3 tools/night.py go {day} \"<what was put right>\" --by <you>"
    lost, stamp = missing_from(page, day), stamp_of(day)[0]
    if stamp and differs(stamp):
        return "It has its stamp, but since then " + ", ".join(f"{name} {what}" for name, what in differs(stamp)) + f". To make a piece again: python3 tools/night.py again {day} <piece> \"<why>\" --by <you>"
    for p in pieces(page, day):
        if p["name"] in lost:
            word, why = state(page, p, day, now)
            got = tries(day, p["name"])
            if word == "wait" or (got and got[-1].get("result") in ("late", "failed")):
                since = f"asked {len(got)} times since {got[0]['began'][:16].replace('T', ' ')}" if got[-1].get("result") == "late" and len(got) > 1 else "it is tried again"
                return f"It waits for {p['name']}: {why} ({since})"
    if somebody_is_at_work():
        return "Somebody is at work on it now"
    return f"Next: {lost[0]}" if lost else "Every piece is there, and the next tick counts them"


def morning(page, now):
    """Two lines. If there is nothing to say, they say so."""
    due = days(page, now)
    if not page["piece"]:
        return ["1. docs/NIGHT.toml names no piece yet."]
    if not due:
        return [f"1. No day should be there yet. The first one is {page['from']}, from {page['ready_at']} UTC on the day after."]
    stamped = {x.split(".")[0]: x.split(".")[1] for x in names_in(STAMPS) if x.endswith(".json")}
    recent = set(due[-page["look_back"]:])
    left = [d for d in due if stamped.get(d) != list_mark(page, d) or pulled(d) or (d in recent and not finished(page, d))]
    if left:
        behind = f" {len(left) - 1} later day{' waits' if len(left) == 2 else 's wait'} behind it." if len(left) > 1 else ""
        one = f"1. The oldest day that is not finished is {left[0]}. {waits_for(page, left[0], now)}.{behind}"
    else:
        one = f"1. Every day is finished, from {due[0]} to {due[-1]}."
    yesterday, last = now.date() - DAY, due[-1]
    if not is_a_day(page, yesterday):
        two = f"2. Yesterday, {yesterday}, was closed: nothing is missing."
    elif str(yesterday) != last:
        two = f"2. Yesterday's work begins at {page['ready_at']} UTC."
    elif last not in left:
        lost = stamp_of(last)[0]["without"]
        two = f"2. From yesterday, {last}, nothing is missing" + (", except what was let pass: " + "; ".join(f"{k} ({v.get('rule') or v['by']}: {v['why']})" for k, v in lost.items()) if lost else "") + "."
    else:
        lost = missing_from(page, last)
        two = f"2. From yesterday, {last}, " + (f"{len(lost)} of {len(pieces(page, last))} pieces are missing: {', '.join(lost)}." if lost else "every piece is there, and it has no stamp yet.")
    return [one, two]


def path_of(day, name=None):
    """For other programs: the path of a piece on a finished day, or {piece: path}. A day without a stamp raises LookupError with the reason."""
    page, now = load(), datetime.datetime.now(UTC)
    if not finished(page, day):
        raise LookupError(not_finished(page, day, now))
    out = {k: os.path.join(LAB, v["path"]) for k, v in stamp_of(day)[0]["pieces"].items()}
    return out[name] if name else out


def no_day(page, day, now):
    """Why this is no day that could be there, or None."""
    try:
        d = datetime.date.fromisoformat(day)
    except ValueError:
        return f"{day} is not a day. A day looks like this: 2027-03-01"
    if day < str(page["from"]):
        return f"{day} is before the first day, {page['from']}"
    if not is_a_day(page, d):
        return f"{day} was closed: there is nothing, and nothing is missing"
    return None if day in days(page, now) else f"{day} is not over yet. Its work begins at {page['ready_at']} UTC of the day after"


def not_finished(page, day, now):
    if no_day(page, day, now):
        return no_day(page, day, now)
    lost, first = missing_from(page, day), next(d for d in days(page, now) if d == day or stamp_of(d)[1] != list_mark(page, d))
    return (f"{day} is not finished. " + (f"Missing: {', '.join(lost)}. " if lost else "")
            + (f"It has to wait for {first}. " + waits_for(page, first, now) if first != day else waits_for(page, day, now)))


def need(page, words, now):
    part, words = words[:2] == ["part", "of"], words[2:] if words[:2] == ["part", "of"] else words
    day = str(now.date() - DAY) if words[0] == "yesterday" else words[0]
    if no_day(page, day, now):
        print(no_day(page, day, now))
        return 1
    if not part and not finished(page, day):
        print(not_finished(page, day, now) + f"\nIf you really need what there is of it, ask for it by its real name: python3 tools/night.py need part of {day}")
        return 1
    got = {p["name"]: short(place(p, day)) for p in pieces(page, day) if there(p, day)}
    if words[1:]:
        if words[1] not in got:
            print(f"{day} has no {words[1]}" + (f": {passed['why']}" if (passed := let_pass(day, words[1])) else ""))
            return 1
        print(got[words[1]])
        return 0
    lost = [x["name"] for x in pieces(page, day) if x["name"] not in got]
    print(f"part of {day}. It has no {', no '.join(lost)}, so do not call it {day}" if part and lost else f"{day} is finished: {len(got)} pieces" + (f", without {', '.join(lost)}" if lost else ""))
    for name, path in got.items():
        print(f"  {name:<20}{path}")
    return 0


# ---------- after the cord, and when something was wrong ----------
def person_only(what):
    if os.environ.get("CLAUDECODE") or not sys.stdin.isatty():
        stop(f"{what} is the owner's. Run it yourself, in a terminal of your own: no agent can do it for you")


@contextlib.contextmanager
def my_turn():
    with at_work() as mine:
        if not mine:
            stop("the night's work is running. Wait until it has ended, and say it again")
        yield


def changed_after(day):
    stamp = stamp_of(day)[0]
    return [name for name, what in differs(stamp) if what == "was changed"] if stamp else []


def go(page, day, words, who, now):
    if changed_after(day):
        stop(f"a file of {day} was changed after its stamp: {', '.join(changed_after(day))}. Which one is right? The owner says keep, or: python3 tools/night.py again {day} <piece> \"<why>\" --by <you>")
    if not pulled(day):
        stop(f"nobody has pulled the cord on {day}")
    aside = os.path.join(TRIES, day, "before_" + iso(now).replace(":", ""))
    os.makedirs(aside, exist_ok=True)
    for x in names_in(os.path.join(TRIES, day)):
        if not x.startswith("before_") and not (x.endswith(".json") and json.loads(read(os.path.join(TRIES, day, x))).get("looks")):
            os.replace(os.path.join(TRIES, day, x), os.path.join(aside, x))
    note(day, "", "go on", who, words, now)
    print(f"{day}: the next tick tries again. What it said before is in {short(aside)}/")
    return 0


def again(page, day, name, words, who, now):
    p = piece_named(page, name)
    if p["goes_outside"]:
        person_only(f"doing {name} once more, which goes outside,")
    if not there(p, day) and not stamps_of(day):
        stop(f"{name} of {day} is not on the shelf, so the next tick makes it anyway")
    more, sent = made_from(page, [(day, name)], now)
    note(day, name, "made again", who, words, now)
    book_again(page, [(day, name), *more], now)
    for d in {day, *(d for d, _ in more)}:
        for x in pulled(d):
            os.remove(os.path.join(TRIES, d, x[0] + ".cord"))
    print(f"The next tick makes {name} of {day} again" + (f", and the {len(more)} piece{'' if len(more) == 1 else 's'} that " + ("was" if len(more) == 1 else "were") + f" made from it, up to {more[-1][0]}" if more else "")
          + f". The old ones are in {short(os.path.join(OLD, iso(now).replace(':', '')))}/")
    tell_sent(sent)
    return 0


def keep(page, day, words, now):
    changed = changed_after(day) or stop(f"no file of {day} was changed after its stamp")
    person_only("saying which file is right")
    for name in changed:
        p = piece_named(page, name)
        n = max([t["n"] for t in tries(day, name)], default=0) + 1
        write_json(os.path.join(TRIES, day, f"{name}.{n}.json"), {"began": iso(now), "ended": iso(now), "result": "kept", "why": words, "mark": mark(place(p, day)), "looks": looks(place(p, day))})
        note(day, name, "kept", "owner", words, now)
        clear(os.path.join(TRIES, day, name + ".cord"))
    more, sent = made_from(page, [(day, name) for name in changed], now)
    put_away(stamps_of(day), day, now)
    book_again(page, more, now)
    print(f"kept: {', '.join(changed)} of {day}. Pieces that were made from the old one, and that the next tick makes again: {len(more)}")
    tell_sent(sent)
    return 0


def without(page, day, name, words, now):
    piece_named(page, name)
    others = cannot_do_without(page, name)
    if others:
        stop(f"{', '.join(others)} cannot be made without {name}, so this day cannot pass without it")
    if there(piece_named(page, name), day):
        stop(f"{name} of {day} is on the shelf")
    person_only("letting a day pass")
    write_json(os.path.join(NOTES, f"{day}.{name}.json"), {"by": "owner", "why": words, "at": iso(now)})
    clear(os.path.join(TRIES, day, name + ".cord"))
    note(day, name, "let pass", "owner", words, now)
    print(f"{day} may pass without {name}. The stamp will say so")
    return 0


def beside(page, name, how_many, now):
    """A changed program makes the finished days once more, on the rack only, and the loaves are compared."""
    p = piece_named(page, name)
    if p["goes_outside"]:
        stop(f"{name} does something outside the house, so it is not done again to compare")
    done = [d for d in days(page, now) if finished(page, d) and there(p, d)][-how_many:]
    other = []
    for day in done:
        folder = os.path.join(RACK, f"beside.{day}.{name}")
        clear(folder)
        log = os.path.join(HOME, "beside.txt")
        clear(log)
        how, why, out = on_the_rack(page, p, day, folder, log)
        same = how == "made" and mark(out) == mark_now(p, day)
        if not same:
            other.append(day)
            kept = os.path.join(OLD, "beside", day)
            clear(kept)
            shutil.move(folder, kept)
        print(f"{day}  " + ("the same" if same else f"it {how}: {why}" if how != "made" else f"DIFFERENT: compare {short(place(p, day))} with {short(os.path.join(kept, os.path.basename(out)))}"))
        clear(folder)
    print(f"{len(done) - len(other)} of {len(done)} days the same. Nothing on the shelf was touched")
    return 1 if other or not done else 0


def check(deep, now):
    if not os.path.isfile(PAGE):
        stop("there is no docs/NIGHT.toml yet")
    try:
        wrong = problems(tomllib.loads(read(PAGE)))
    except ValueError as e:
        wrong = [f"it cannot be read: {e}"]
    if wrong:
        print("\n".join(f"FAIL  docs/NIGHT.toml: {x}" for x in wrong))
        return 1
    page, bad, passed = load(), [], 0
    due = days(page, now)
    for day in due if deep else due[-page["look_back"]:]:
        stamp, _ = stamp_of(day)
        for name, why in pulled(day):
            bad.append(f"{day}: the cord was pulled: {name}: {why}")
        for name, what in differs(stamp) if stamp else []:
            if name not in dict(pulled(day)):
                bad.append(f"{day}: {name} {what} after the day got its stamp")
        if deep and stamp:
            bad += [f"{day}: what is in {v['path']} is no longer what got the stamp, and nobody wrote to it. Is the disk all right?" for v in stamp["pieces"].values()
                    if os.path.exists(os.path.join(LAB, v["path"])) and looks(os.path.join(LAB, v["path"])) == v["looks"] and mark(os.path.join(LAB, v["path"])) != v["mark"]]
        passed += len(stamp["without"]) if stamp else 0
    stamped = {x.split(".")[0] for x in names_in(STAMPS)}
    left = [d for d in due if d not in stamped]
    if left and not bad and (left[0] != str(now.date() - DAY) or now.time() >= clock_time(page["done_by"])):
        bad.append(f"{left[0]} is not finished, and it should be by {page['done_by']} UTC of the day after. {waits_for(page, left[0], now)}")
    print("\n".join("FAIL  " + x for x in bad) if bad else f"PASS  {len(due) - len(left)} finished day{'' if len(due) - len(left) == 1 else 's'}: every stamp agrees with the shelf"
          + (f"; {passed} piece{' was' if passed == 1 else 's were'} let pass" if passed else ""))
    return 1 if bad else 0


def option(a, name):
    """Take "<name> <value>" out of the words of the command; the value, or None."""
    if name not in a[:-1]:
        return None
    i = a.index(name)
    value = a[i + 1]
    del a[i:i + 2]
    return value


def main(a):
    a = list(a)
    moment, who, minutes = option(a, "--now"), option(a, "--by"), option(a, "--minutes")      # --now: for the tests only, the time it is
    now = at(moment) if moment else datetime.datetime.now(UTC).replace(microsecond=0)
    what, n = (a[0] if a else ""), len(a)
    if what in ("go", "again", "keep", "without") and n > 1 and not re.fullmatch(r"\d{4}-\d\d-\d\d", a[1]):
        stop(f"{a[1]} is not a day. A day looks like this: 2027-03-01")
    if (what, n) == ("", 0):
        print("\n".join(morning(load(), now)))
        return 0
    if (what, n) == ("tick", 1):
        return tick(load(), now, float(minutes or 50))
    if what == "need" and (n in (2, 3) and a[1] != "part" or n in (4, 5) and a[1:3] == ["part", "of"]):
        return need(load(), a[1:], now)
    if (what, n) == ("beside", 2) or (what, n) == ("beside", 3) and a[2].isdigit():
        with my_turn():
            return beside(load(), a[1], int(a[2]) if n == 3 else 7, now)
    if what == "check" and a[1:] in ([], ["all"]):
        return check(n == 2, now)
    if (what, n) == ("go", 3) and who:
        with my_turn():
            return go(load(), a[1], a[2], who, now)
    if (what, n) == ("again", 4) and who:
        with my_turn():
            return again(load(), a[1], a[2], a[3], who, now)
    if (what, n) == ("keep", 3):
        with my_turn():
            return keep(load(), a[1], a[2], now)
    if (what, n) == ("without", 4):
        with my_turn():
            return without(load(), a[1], a[2], a[3], now)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
