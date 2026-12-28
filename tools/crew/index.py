#!/usr/bin/env python3
"""The index: one line for everything this project has. What is it, where is it, and what is missing?

usage: python3 tools/index.py                             one line for each thing
       python3 tools/index.py show <name>                 all about one thing: its page, what was counted, its holes, what happened to it
       python3 tools/index.py new <name> --where "data/prices/{day}.csv"    looks at what is there and begins the page of a new thing
       python3 tools/index.py read <name> --by <you>      somebody who did not write the page has read it, and it can be understood
       python3 tools/index.py put <file> <name> [--as <day or part>] [--instead "<why>"]
                                                          from the rack to its place, and its line in the same step. No line, no file
       python3 tools/index.py stock                       the stocktaking, every night: files without a line, lines without a file, holes,
                                                          and files that somebody changed (exit 1 when something is off)
       python3 tools/index.py hole <name> <day, part or first..last> <fetch | closed | gone> "<why>" --by <you>
                                                          fetch: somebody can still get it. closed: nothing is missing. gone: for good
to find something: python3 tools/search.py <words>. Ask first, then open.
why: book chapter 7. Three files with good names in three folders, and the wrong one looks like the right one. And a file does not show
what is missing from it: there is no hole in the file, the hole is in the calendar. So the page of a thing says what should be there,
and a program crosses out what is. What can be counted, the program writes (ops/index/). What has to be understood is one sentence
from whoever made the thing (docs/things/<name>.toml, from _FORM.toml), and somebody else reads it before it counts.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import contextlib
import csv
import datetime
import fnmatch
import glob
import gzip
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tomllib

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
PAGES, SETTINGS = os.path.join(LAB, "docs", "things"), os.path.join(LAB, "docs", "SEARCH.toml")
HOME = os.path.join(LAB, "ops", "index")
BOOK, LIST = os.path.join(HOME, "index.db"), os.path.join(HOME, "INDEX.md")
UTC = datetime.timezone.utc
FORMS = {"day": "%Y-%m-%d", "week": "%G-W%V", "month": "%Y-%m", "hour": "%Y-%m-%dT%H"}
STEPS = {**FORMS, "weekday": "%Y-%m-%d"}
FINE = {"hour": 0, "day": 1, "weekday": 1, "week": 2, "month": 3}
DIGITS = {"%Y": 4, "%G": 4, "%m": 2, "%d": 2, "%H": 2, "%V": 2, "%y": 2, "%j": 3}
HOLDER = re.compile(r"\{(day|week|month|hour|part)(?::([^}]+))?\}")
MUST = {"what": "what is it, in a few words?", "one_row_is": "what is one row, one file, one sheet of it?", "where": "where is it?",
        "not_to_be_mistaken_for": "what looks the same, and is not? Write \"nothing\" when you have looked and there is nothing"}
WHY = {"fetch": "can still be fetched", "closed": "nothing is missing", "gone": "gone for good"}
TABLES = """CREATE TABLE IF NOT EXISTS file (thing TEXT, path TEXT PRIMARY KEY, size INTEGER, changed INTEGER, mark TEXT, keys TEXT);
CREATE TABLE IF NOT EXISTS thing (name TEXT PRIMARY KEY, at TEXT, counted TEXT);
CREATE TABLE IF NOT EXISTS hole (thing TEXT, part TEXT, kind TEXT, why TEXT, by TEXT, at TEXT, PRIMARY KEY (thing, part));
CREATE TABLE IF NOT EXISTS reading (thing TEXT PRIMARY KEY, by TEXT, at TEXT, mark TEXT);
CREATE TABLE IF NOT EXISTS event (at TEXT, thing TEXT, words TEXT);"""


def stop(why):
    sys.exit("index: " + why)


def now():
    return datetime.datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


@contextlib.contextmanager
def shelf(write=False):
    """The small database with what was counted. Everything in it but the reasons and the readings can be counted again."""
    if write:
        os.makedirs(HOME, exist_ok=True)
    elif not os.path.isfile(BOOK):
        yield None
        return
    db = sqlite3.connect(BOOK if write else f"file:{BOOK}?mode=ro", timeout=30, isolation_level=None, uri=not write)
    try:
        if write:
            db.executescript(TABLES)
        elif not db.execute("SELECT 1 FROM sqlite_master WHERE name = 'event'").fetchone():
            yield None                                      # the file is there, and somebody is just making its tables: nothing is counted yet
            return
        yield db
    finally:
        db.close()


def ask(db, question, *values):
    return db.execute(question, values).fetchall() if db else []


# ---------- the pages of the things ----------
def cards():
    """{name: page}. A page that cannot be read holds only its error; the empty form is no thing."""
    out = {}
    for p in sorted(glob.glob(os.path.join(PAGES, "*.toml"))):
        name = os.path.basename(p)[:-5]
        if not name.startswith("_"):
            try:
                out[name] = tomllib.loads(read(p))
            except ValueError as e:
                out[name] = {"error": str(e)}
    for name, c in list(out.items()):
        for old in [c["replaces"]] if isinstance(c.get("replaces"), str) and c["replaces"] else c.get("replaces") or []:
            if old in out:
                out[old]["now"] = name
    return out


def problems(c):
    """What is missing on a page, in words."""
    if "error" in c:
        return [f"it cannot be read: {c['error']}"]
    out = [f"{k} is empty: {why}" for k, why in MUST.items() if not str(c.get(k) or "").strip()]
    should, holders = c.get("there_should_be", {}), {m[1]: m[2] for m in HOLDER.finditer(c.get("where") or "")}
    every = should.get("every") or None
    if holders and not (every or should.get("parts") or should.get("count")):
        out.append("there_should_be is empty: without it nobody can see that something is missing")
    if every and every not in STEPS:
        out.append(f'every = "{every}": it is one of {", ".join(STEPS)}')
    elif every:
        if not should.get("from"):
            out.append("there_should_be has no from: the first day that should be there")
        finest = min((FINE[k] for k in holders if k != "part"), default=9)
        if finest > FINE[every] and not (should.get("day_in") or should.get("keys_by")):
            out.append(f"the names of the files do not say the {every}. Which column does? there_should_be needs day_in")
    return out


def said_by(c):
    return str(c.get("written_by") or "")


def page_mark(name):
    return hashlib.sha256(read(os.path.join(PAGES, name + ".toml")).encode()).hexdigest()[:16]


# ---------- names, days and parts ----------
def pattern(where):
    """The files a page means: (the glob that finds them, the expression that reads the day and the part out of a path)."""
    star, rx, end, seen = "", "", 0, set()
    for m in HOLDER.finditer(where):
        plain, kind = where[end:m.start()], m[1]
        star, rx, end = star + glob.escape(plain) + "*", rx + re.escape(plain), m.end()
        if kind in seen:
            rx += f"(?P={kind})"
        elif kind == "part":
            rx += r"(?P<part>[^/]+?)"
        else:
            form = m[2] or FORMS[kind]
            rx += f"(?P<{kind}>" + "".join(rf"\d{{{DIGITS[t]}}}" if t in DIGITS else re.escape(t) for t in re.findall(r"%.|.", form)) + ")"
        seen.add(kind)
    return star + glob.escape(where[end:]), re.compile(rx + re.escape(where[end:]) + r"\Z")


def step(moment, every):
    return moment.strftime(STEPS[every])


def moment_in(text):
    """The time a table's cell says: 2026-03-14, 2026-03-14T07:00Z, or the seconds, milliseconds ... since 1970."""
    text = str(text).strip()
    if re.fullmatch(r"\d{10,19}", text):
        return datetime.datetime.fromtimestamp(int(text) / 10 ** (3 * ((len(text) - 10) // 3)), UTC)
    return datetime.datetime.fromisoformat(text)


def key_of(path, c, rx):
    """What this file is, from its name: "2026-03-14", "cellar", "BTC 2026-03-14"; None when the name does not fit."""
    m = rx.match(path)
    if not m:
        return None
    every, got = c.get("there_should_be", {}).get("every"), m.groupdict()
    when = next((k for k in ("hour", "day", "week", "month") if got.get(k)), None)
    out = [got["part"]] if got.get("part") else []
    if when:
        form = next(h[2] for h in HOLDER.finditer(c["where"]) if h[1] == when) or FORMS[when]
        try:
            moment = datetime.datetime.strptime(got[when] + ("-1" if "%V" in form else ""), form + ("-%u" if "%V" in form else ""))
        except ValueError:
            return None
        out.append(step(moment, every if every in STEPS and FINE[every] >= FINE[when] else when))
    return " ".join(out)


def keys_inside(path, should):
    """The days (and the parts) that the rows of a table hold, or what a command of yours prints, one on a line."""
    if should.get("keys_by"):
        command = [sys.executable if x == "{python}" else x.replace("{file}", path) for x in should["keys_by"]]
        got = subprocess.run(command, cwd=LAB, capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL)
        if got.returncode:
            raise ValueError(f"{' '.join(should['keys_by'])} failed on {os.path.relpath(path, LAB)}: {got.stderr.strip()[-200:]}")
        return sorted({x.strip() for x in got.stdout.splitlines() if x.strip()})
    out, day_in, part_in = set(), should.get("day_in"), should.get("part_in")
    with (gzip.open if path.endswith(".gz") else open)(path, "rt", newline="", encoding="utf-8", errors="replace") as fh:
        for r in csv.DictReader(fh):
            if day_in not in r or (part_in and part_in not in r):
                raise ValueError(f"{os.path.relpath(path, LAB)} has no column {day_in if day_in not in r else part_in}")
            out.add((r[part_in] + " " if part_in else "") + step(moment_in(r[day_in]), should["every"]))
    return sorted(out)


def calendar(should, today):
    """Every day, week, month or hour that should be there, in order; the closed ones left out."""
    every, day = should["every"], datetime.timedelta(days=1)
    first = datetime.date.fromisoformat(str(should["from"]))
    to = str(should.get("to") or "yesterday")
    last = {"today": today, "yesterday": today - day}.get(to) or datetime.date.fromisoformat(to)
    closed, out = {str(x) for x in should.get("closed", [])}, []
    while first <= last:
        if not (every == "weekday" and first.weekday() > 4) and str(first) not in closed:
            base = datetime.datetime.combine(first, datetime.time())
            out += [step(base + datetime.timedelta(hours=h), every) for h in (range(24) if every == "hour" else (0,))]
        first += day
    return [x for x in dict.fromkeys(out) if x not in closed]


def expected(should, seen, today):
    """(what should be there, in order, or None when only a number is known). Parts and days together: every part on every day."""
    days = calendar(should, today) if should.get("every") else []
    parts = [str(x) for x in should.get("parts", [])]
    if days and not parts and (should.get("part_in") or any(" " in k for k in seen)):
        parts = sorted({k.rpartition(" ")[0] for k in seen})
    if parts and days:
        return [f"{p} {d}" for p in parts for d in days]
    return parts or days or None


def spans(keys, order):
    """2026-03-14, 2026-03-15 and 2026-03-16 are "2026-03-14 to 2026-03-16": what stands next to each other in the calendar is one hole."""
    place, out = {k: n for n, k in enumerate(order)}, []
    for k in keys:
        if out and place[k] == place[out[-1][1]] + 1 and k.rpartition(" ")[0] == out[-1][1].rpartition(" ")[0]:
            out[-1][1] = k
        else:
            out.append([k, k])
    return [a if a == b else f"{a} to {b.rpartition(' ')[2]}" for a, b in out]


# ---------- the stocktaking ----------
def mark_file(path):
    size = os.path.getsize(path)
    if size > 300_000_000:
        return f"{size} bytes"
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()[:16]


def files_of(c):
    star, rx = pattern(c["where"])
    old = os.sep + "old" + os.sep
    return [(os.path.relpath(p, LAB), rx) for p in sorted(glob.glob(os.path.join(LAB, star))) if os.path.isfile(p) and old not in p[len(LAB):]]


def look(name, c, db):
    """Go along the shelf with the page in the hand: every file of this thing, what is in it, and whether it is still the same."""
    known = {r[0]: r[1:] for r in ask(db, "SELECT path, size, changed, mark, keys FROM file WHERE thing = ?", name)}
    should, inside = c.get("there_should_be", {}), None
    inside = bool(should.get("day_in") or should.get("keys_by"))
    found, out = [], {"files": 0, "bytes": 0, "changed": [], "strange": [], "gone": []}
    for path, rx in files_of(c):
        full = os.path.join(LAB, path)
        st, was = os.stat(full), known.pop(path, None)
        key = key_of(path, c, rx)
        if key is None:
            out["strange"].append(path)
            continue
        out["files"], out["bytes"] = out["files"] + 1, out["bytes"] + st.st_size
        if was and was[:2] == (st.st_size, st.st_mtime_ns):
            found += json.loads(was[3])
            continue
        mark = mark_file(full)
        if was and was[2] != mark and not c.get("grows"):
            out["changed"].append(path)
        keys = keys_inside(full, should) if inside else [key] if key else []
        found += keys
        db.execute("INSERT OR REPLACE INTO file VALUES (?, ?, ?, ?, ?, ?)", (name, path, st.st_size, st.st_mtime_ns, mark, json.dumps(keys)))
    for path in known:
        out["gone"].append(path)
        db.execute("DELETE FROM file WHERE path = ?", (path,))
    return out, found


def count(name, c, db, today):
    """What the program writes on the line: how many there are of how many, from when to when, and each hole with its reason."""
    out, found = look(name, c, db)
    should, reasons = c.get("there_should_be", {}), {r[0]: r[1:] for r in ask(db, "SELECT part, kind, why FROM hole WHERE thing = ?", name)}
    seen, order = set(found), expected(should, found, today)
    if order is None:
        n = should.get("count")
        out.update(there=len(seen) if n and seen else out["files"], should=n or None, missing=[], open=[])
        if n and out["there"] < n:
            out["open"] = [f"{n - out['there']} of {n} (nobody knows which)"]
    else:
        order = [k for k in order if reasons.get(k, ("",))[0] != "closed"]
        gaps = [k for k in order if k not in seen]
        why = {}
        for k in gaps:
            why.setdefault(reasons.get(k, ("", "")), []).append(k)
        out.update(there=len(order) - len(gaps), should=len(order), first=min(seen, default=""), last=max(seen, default=""),
                   missing=[[*reason, spans(keys, order)] for reason, keys in why.items()],
                   open=[x for reason, keys in why.items() if reason[0] != "gone" for x in spans(keys, order)],
                   extra=len(seen - set(order)))
    db.execute("INSERT OR REPLACE INTO thing VALUES (?, ?, ?)", (name, now(), json.dumps(out, ensure_ascii=False)))
    return out


def without_a_line(things):
    """Files in the folders you watch (docs/SEARCH.toml, watch) that no page names, the ones of one folder together."""
    page = tomllib.loads(read(SETTINGS)) if os.path.isfile(SETTINGS) else {}
    named = {path for c in things.values() if c.get("where") for path, _ in files_of(c)}
    out = {}
    for one in page.get("watch", []):
        for p in sorted(glob.glob(os.path.join(LAB, one), recursive=True)):
            rel = os.path.relpath(p, LAB)
            if (os.path.isfile(p) and rel not in named and "old" not in rel.split(os.sep)
                    and not any(fnmatch.fnmatch(rel, x) for x in page.get("no_line_needed", []))):
                out.setdefault(os.path.dirname(rel), []).append(rel)
    return out


def stock():
    """Is there a file without a line? A line without a file? Are there fewer days than the line says?"""
    things, today = cards(), datetime.datetime.now(UTC).date()
    bad, notes = [], []
    with shelf(write=True) as db:
        for name, c in things.items():
            wrong = problems(c)
            bad += [f"docs/things/{name}.toml: {x}" for x in wrong]
            if wrong or c.get("now"):
                continue
            db.execute("BEGIN IMMEDIATE")
            try:
                got = count(name, c, db, today)
            except (OSError, ValueError, KeyError) as e:
                db.execute("ROLLBACK")
                bad.append(f"{name}: it could not be counted: {e}")
                continue
            for what, paths in (("was changed since it got its place", got["changed"]), ("is gone", got["gone"])):
                for p in paths:
                    db.execute("INSERT INTO event VALUES (?, ?, ?)", (now(), name, f"{p} {what}"))
                if paths:
                    bad.append(f"{name}: {paths[0]} {what}" + (f", and {len(paths) - 1} more" if len(paths) > 1 else ""))
            db.execute("COMMIT")
            if not got["files"]:
                bad.append(f"{name}: a line without a file. Nothing is at {c['where']}")
            elif got["open"]:
                bad.append(f"{name}: missing: {', '.join(got['open'][:4])}{' ...' if len(got['open']) > 4 else ''}. Get it, or say why: python3 tools/index.py hole {name} <which> <fetch | closed | gone> \"<why>\" --by <you>")
            if got["strange"]:
                bad.append(f"{name}: the name of {got['strange'][0]} says no day or part" + (f", and {len(got['strange']) - 1} more" if len(got["strange"]) > 1 else ""))
            who = ask(db, "SELECT by, mark FROM reading WHERE thing = ?", name)
            if not who or who[0][1] != page_mark(name):
                notes.append(f"{name}: nobody but {said_by(c) or 'its writer'} has read its page yet, or it was changed since: python3 tools/index.py read {name} --by <you>")
    for folder, paths in sorted(without_a_line(things).items()):
        bad.append(f"{len(paths)} file(s) without a line in {folder or 'the project'}/, for example {os.path.basename(paths[0])}: python3 tools/index.py new <name> --where \"{guess(paths)}\"")
    make_list()
    for x in bad:
        print("FAIL  " + x)
    for x in notes:
        print("note  " + x)
    if not bad:
        print(f"PASS  {len(things)} thing{'' if len(things) == 1 else 's'}: every file has its line, and nothing is missing that has no reason")
    return 1 if bad else 0


# ---------- how a line reads ----------
def last_count(db, name):
    got = ask(db, "SELECT at, counted FROM thing WHERE name = ?", name)
    return (got[0][0], json.loads(got[0][1])) if got else (None, None)


def there_is(c, got):
    """"252 of 252 days", and what is missing, with its reason."""
    if not got:
        return "not counted yet"
    unit = {"weekday": "day"}.get(e := c.get("there_should_be", {}).get("every"), e) or "part"
    out = f"{got['there']} of {got['should']} {unit}s" if got["should"] else f"{got['files']} file" + ("" if got["files"] == 1 else "s")
    gaps = [", ".join(keys[:3]) + (" ..." if len(keys) > 3 else "") + f" ({WHY[kind] + ': ' + why if kind else 'nobody has said why'})" for kind, why, keys in got["missing"]]
    return out + (f"; missing: {', '.join(gaps or got['open'][:1])}" if gaps or got["open"] else "")


def line(name, c, db, where=True):
    if c.get("now"):
        return f"{name}: OLD, do not use it. Now: {c['now']}"
    if problems(c):
        return f"{name}: its page is not finished: {problems(c)[0]}"
    at, got = last_count(db, name)
    return f"{name}: {c['what']}. One row is {c['one_row_is']}. {there_is(c, got)}" + (f". Counted {at[:10]}" if at else "") + (f". {c['where']}" if where else "")


def lines_to_find():
    """For tools/search.py."""
    with shelf() as db:
        for name, c in cards().items():
            text = " ".join(str(v) for v in c.values())
            other = c.get("not_to_be_mistaken_for", "")
            yield {"kind": "thing", "name": " ".join([name.replace("_", " "), *map(str, c.get("also", []))]), "text": text, "say": line(name, c, db, where=False), "where": c.get("where", ""),
                   "old": bool(c.get("now")), "then": f"not to be mistaken for: {other}" if other and other.lower() != "nothing" and not c.get("now") else ""}


def make_list():
    """ops/index/INDEX.md: the whole index on one page, for people. A program makes it, nobody writes on it."""
    things = cards()
    with shelf() as db:
        text = ["# What we have", "", f"Made by tools/index.py, {now()}. One line for each thing; its page is docs/things/<name>.toml.", ""]
        text += ["- " + line(name, c, db) for name, c in things.items()] or ["- nothing yet"]
    os.makedirs(HOME, exist_ok=True)
    with open(LIST + ".new", "w", encoding="utf-8") as fh:
        fh.write("\n".join(text) + "\n")
    os.replace(LIST + ".new", LIST)


def show(name):
    things = cards()
    c = things.get(name) or stop(f"there is no thing called {name}. Look for it: python3 tools/search.py <words>")
    with shelf() as db:
        print(line(name, c, db))
        for k, v in c.items():
            if v and k not in ("what", "one_row_is", "where", "now", "there_should_be"):
                print(f"  {k.replace('_', ' '):<24}{', '.join(map(str, v)) if isinstance(v, list) else v}")
        who = ask(db, "SELECT by, at, mark FROM reading WHERE thing = ?", name)
        print(f"  {'read by':<24}" + (f"{who[0][0]}, {who[0][1][:10]}" + ("" if who[0][2] == page_mark(name) else ", but the page was changed since") if who else "nobody but its writer"))
        for kind, why, by, at, n, a, b in ask(db, "SELECT kind, why, by, at, COUNT(*), MIN(part), MAX(part) FROM hole WHERE thing = ? GROUP BY kind, why, by ORDER BY MIN(part)", name):
            print(f"  {'hole':<24}{a}{'' if a == b else f' to {b} ({n})'}: {WHY[kind]}. {why} ({by}, {at[:10]})")
        for at, words in ask(db, "SELECT at, words FROM event WHERE thing = ? ORDER BY at DESC LIMIT 8", name):
            print(f"  {at[:10]:<24}{words}")
    return 0


# ---------- a new thing, a new file, a hole ----------
def guess(paths):
    """The pattern behind the names of some files: 2026-03-14.csv is {day}.csv."""
    name = os.path.basename(paths[0])
    for kind, rx, form in (("hour", r"\d{4}-\d\d-\d\dT\d\d", ""), ("day", r"\d{4}-\d\d-\d\d", ""), ("day", r"(?<!\d)20\d{6}(?!\d)", ":%Y%m%d"),
                           ("day", r"\d{4}_\d\d_\d\d", ":%Y_%m_%d"), ("week", r"\d{4}-W\d\d", ""), ("month", r"\d{4}-\d\d(?!\d)", "")):
        if re.search(rx, name):
            return os.path.join(os.path.dirname(paths[0]), re.sub(rx, "{" + kind + form + "}", name, count=1))
    return os.path.join(os.path.dirname(paths[0]), "{part}" + os.path.splitext(name)[1]) if len(paths) > 1 else paths[0]


def new(name, where, by):
    """Begin the page of a thing with what a program can see: the columns, the first and the last day, how many files."""
    target, form = os.path.join(PAGES, name + ".toml"), os.path.join(PAGES, "_FORM.toml")
    if not re.fullmatch(r"[a-z0-9_]+", name):
        stop("a name has small letters, digits and _ only: prices_by_minute")
    if os.path.exists(target):
        stop(f"docs/things/{name}.toml is there already")
    c = {"where": where}
    paths = files_of(c)
    if not paths:
        stop(f"nothing is at {where}. In the path, {{day}} stands for 2026-03-14, {{month}} for 2026-03, {{day:%Y%m%d}} for 20260314, {{part}} for any name")
    keys = sorted(filter(None, (key_of(p, c, rx) for p, rx in paths)))
    first = os.path.join(LAB, paths[0][0])
    columns = []
    if re.search(r"\.csv(\.gz)?$", first):
        with (gzip.open if first.endswith(".gz") else open)(first, "rt", newline="", encoding="utf-8", errors="replace") as fh:
            columns = next(csv.reader(fh), [])
    kind = next((m[1] for m in HOLDER.finditer(where) if m[1] != "part"), None)
    days = {k.rpartition(" ")[2] for k in keys} if kind == "day" else set()
    fill = {"where": where, "written_by": by}
    if kind and kind != "week":
        workdays = len(days) > 9 and not any(datetime.date.fromisoformat(d).weekday() > 4 for d in days)
        fill.update({"every": "weekday" if workdays else kind, "from": min(k.rpartition(" ")[2] for k in keys)[:10] + ("-01" if kind == "month" else "")})
    text = re.sub(r"\A(#.*\n)+", "", read(form))         # what the form says about itself is not about this thing
    for key, value in fill.items():
        text = re.sub(rf'(?m)^({key}) = "" *', lambda m, v=value: f"{m[1]} = {json.dumps(v)}".ljust(31) + " ", text, count=1)
    seen = [f"# What a program sees: {len(paths)} file(s)" + (f", {keys[0]} to {keys[-1]}" if keys and kind else ""), *([f"# The columns of the first one: {', '.join(columns)}"] if columns else [])]
    with open(target, "w", encoding="utf-8") as fh:
        fh.write("\n".join(seen) + "\n" + text)
    print(f"docs/things/{name}.toml is begun. {seen[0][2:]}. Now write what a program cannot see: " + "; ".join(MUST[k] for k in MUST if k != "where"))
    return 0


def in_place(path, name, key, why):
    """From the rack to the shelf: checked, moved, and its line written, or none of it."""
    c = cards().get(name) or stop(f"there is no thing called {name}, so this file has no place. First its page: python3 tools/index.py new {name} --where ...")
    if problems(c) or c.get("now"):
        stop(f"docs/things/{name}.toml: {(problems(c) or ['it is old, now ' + str(c.get('now'))])[0]}")
    if not os.path.isfile(path):
        stop(f"there is no file {path}")
    holders = [m[0] for m in HOLDER.finditer(c["where"])]
    folder, base = os.path.split(c["where"])
    if key is None and holders:
        m = pattern(base)[1].match(os.path.basename(path)) if not HOLDER.search(folder) else None
        key = m.group(1) if m else stop(f"the name {os.path.basename(path)} does not say which one it is. Say it: --as <day or part>")
    target = c["where"]
    for h, value in zip(holders, (key or "").split()):
        target = target.replace(h, value)
    if HOLDER.search(target) or (holders and key_of(target, c, pattern(c["where"])[1]) is None):
        stop(f'"{key}" does not fit {c["where"]}')
    for command in [c["check"]] if c.get("check") else []:
        got = subprocess.run([sys.executable if x == "{python}" else x.replace("{file}", os.path.abspath(path)) for x in command], cwd=LAB, capture_output=True, text=True)
        if got.returncode:
            stop(f"the check says no, and the file stays on the rack: {(got.stdout + got.stderr).strip()[-400:]}")
    full = os.path.join(LAB, target)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    words = f"{target} came from {os.path.relpath(path, LAB)}"
    if os.path.exists(full):
        if mark_file(full) == mark_file(path):
            stop(f"the same file is at {target} already")
        if not why:
            stop(f'there is another file at {target}. Nothing is written over: if the new one is better, say --instead "<why>", and the old one is kept')
        words += f", instead of the one that was there: {why}"
    with shelf(write=True) as db:
        db.execute("BEGIN IMMEDIATE")
        if os.path.exists(full):
            kept = os.path.join(os.path.dirname(full), "old", f"{os.path.basename(full)}.until_{now().replace(':', '')}")
            os.makedirs(os.path.dirname(kept), exist_ok=True)
            os.replace(full, kept)
        shutil.copy2(path, full + ".coming")            # the rack may be on another disk: first whole, then in its place
        if mark_file(full + ".coming") != mark_file(path):
            stop("the copy is not the same as the file on the rack. Nothing has got its place")
        os.replace(full + ".coming", full)
        should = c.get("there_should_be", {})
        inside = should.get("day_in") or should.get("keys_by")
        keys, st = keys_inside(full, should) if inside else [key_of(target, c, pattern(c["where"])[1])] if holders else [], os.stat(full)
        db.execute("INSERT OR REPLACE INTO file VALUES (?, ?, ?, ?, ?, ?)", (name, target, st.st_size, st.st_mtime_ns, mark_file(full), json.dumps(keys)))
        db.execute("INSERT INTO event VALUES (?, ?, ?)", (now(), name, words))
        got = count(name, c, db, datetime.datetime.now(UTC).date())
        db.execute("COMMIT")
    os.remove(path)
    make_list()
    print(f"{target} has its place and its line. {name}: {there_is(c, got)}")
    return 0


def hole(name, which, kind, why, by):
    c = cards().get(name) or stop(f"there is no thing called {name}")
    if kind not in WHY or len(why.split()) < 2:
        stop("fetch (somebody can still get it), closed (nothing is missing) or gone (for good), and then the reason in a few words")
    with shelf(write=True) as db:
        seen = [k for r in ask(db, "SELECT keys FROM file WHERE thing = ?", name) for k in json.loads(r[0])]
        order = expected(c.get("there_should_be", {}), seen, datetime.datetime.now(UTC).date()) or []
        first, _, last = which.partition("..")
        if first not in order or (last and last not in order):
            stop(f"{which} is not in what should be there (python3 tools/index.py show {name})")
        found = order[order.index(first):order.index(last or first) + 1]
        for part in found:
            db.execute("INSERT OR REPLACE INTO hole VALUES (?, ?, ?, ?, ?, ?)", (name, part, kind, " ".join(why.split()), by, now()))
        got = count(name, c, db, datetime.datetime.now(UTC).date())
    make_list()
    print(f"{len(found)} of {name}: {WHY[kind]}. Now it reads: {there_is(c, got)}")
    return 0


def has_read(name, by):
    c = cards().get(name) or stop(f"there is no thing called {name}")
    if problems(c):
        stop(f"docs/things/{name}.toml: {problems(c)[0]}")
    if by.lower() == said_by(c).lower():
        stop(f"{by} wrote this page. Whoever has made a thing is the only one who would never mix it up: somebody else reads it")
    with shelf(write=True) as db:
        db.execute("INSERT OR REPLACE INTO reading VALUES (?, ?, ?, ?)", (name, by, now(), page_mark(name)))
    print("written down")
    return 0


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
    by, where, key, why = option(a, "--by"), option(a, "--where"), option(a, "--as"), option(a, "--instead")
    what, n = (a[0] if a else ""), len(a)
    if (what, n) == ("", 0):
        things = cards()
        with shelf() as db:
            print("\n".join(line(name, c, db) for name, c in things.items()) or
                  'The index is empty. Begin with the folder that everybody uses: python3 tools/index.py new <name> --where "<folder>/{day}.csv"')
        return 0
    if (what, n) == ("stock", 1):
        return stock()
    if (what, n) == ("show", 2):
        return show(a[1])
    if (what, n) == ("new", 2) and where:
        return new(a[1], where, by or "")
    if (what, n) == ("put", 3):
        return in_place(a[1], a[2], key, why)
    if (what, n) == ("hole", 5) and by:
        return hole(*a[1:], by)
    if (what, n) == ("read", 2) and by:
        return has_read(a[1], by)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
