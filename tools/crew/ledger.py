#!/usr/bin/env python3
"""The ledger: one line for every try, every fact and every decision. New lines go at the end, and no old line is ever changed.

usage: python3 tools/ledger.py                          what is open, what nobody has checked, what is in doubt, and the newest lines
       python3 tools/ledger.py try "<what will be tried>" --good "<which result counts as good>" --by <you> [--on T4,F2] [--seen T3]
       python3 tools/ledger.py run T12 -- <command>     starts the try, and writes down when, with which version, and how it ended
       python3 tools/ledger.py came T12 <good | "not good" | "not finished"> "<what came out>" --by <you> [--from <file>]
       python3 tools/ledger.py fact "<what we know>" --by <you> --from <a file, a line or a link> [--on F3]
       python3 tools/ledger.py checked F4 "<how you checked it>" --by <somebody else>
       python3 tools/ledger.py wrong F4 "<what is wrong with it>" --by <who found it>     and it shows everything that stands on it
       python3 tools/ledger.py decided "<the choice>" --why "<the reason>" [--instead-of D2]      the owner, in a terminal of their own
       python3 tools/ledger.py show T12                 all about one line: its runs, its corrections, what it stands on, what stands on it
       python3 tools/ledger.py count <words>            how many tries there were about this: "the best one" is the best of how many?
       python3 tools/ledger.py page                     makes ops/ledger/NOW.md again: what is true now, on one page
       python3 tools/ledger.py check                    was an old line changed? Is something in doubt? (for the clock; exit 1)
why: book chapter 6. An agent forgets everything when the night is over, and has the same idea again on Monday. So a try is written
down before it starts, with the result that would count as good, and the older lines about the same thing come back at that moment,
whether somebody asked for them or not. A mistake is corrected with a new line; the old one stays, crossed out.
The lines are in ops/ledger/ledger.db, a small database that refuses every change; each line also carries a mark made from all the
lines before it. Two pieces of a line come from the program and never from an agent: when it was, and what was run.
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
import datetime
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys

import search  # noqa: E402  the words of a line, and which older lines are about the same thing

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
UTC = datetime.timezone.utc
ALIKE = 0.45                         # an older try is about the same thing when it has this share of the new one's words
OLD_DAYS = 7                         # so long may a try be open, or a fact be a rumour, before the check says so
VERDICTS = ("good", "not good", "not finished")
KINDS = {"try": "T", "fact": "F", "decided": "D"}
NUMBERS = "one two three four five six seven eight nine ten eleven twelve twenty fifty half third quarter twice hundred thousand none nobody nothing never every all".split()
FIELDS = ("n", "at", "kind", "id", "by", "words", "more")
SHELF = """
CREATE TABLE line (n INTEGER PRIMARY KEY, at TEXT NOT NULL, kind TEXT NOT NULL, id TEXT NOT NULL, by TEXT NOT NULL, words TEXT NOT NULL,
                   more TEXT NOT NULL, mark TEXT NOT NULL);
CREATE TRIGGER never_changed BEFORE UPDATE ON line BEGIN SELECT RAISE(ABORT, 'a line of the ledger is never changed: write a new one'); END;
CREATE TRIGGER never_erased BEFORE DELETE ON line BEGIN SELECT RAISE(ABORT, 'a line of the ledger is never erased: write a new one'); END;
CREATE TRIGGER only_at_the_end BEFORE INSERT ON line WHEN NEW.n != (SELECT COALESCE(MAX(n), 0) + 1 FROM line)
    BEGIN SELECT RAISE(ABORT, 'a new line goes at the end'); END;"""


def home():
    """One ledger for the whole project: a second working copy (a git worktree, tools/new_bench.py) uses the one of the first."""
    pointer = os.path.join(LAB, ".git")
    if os.path.isfile(pointer):
        main, found, _ = search.read(pointer).partition(":")[2].strip().partition(os.sep + ".git" + os.sep)
        if found and os.path.isdir(main):
            return os.path.join(main, "ops", "ledger")
    return os.path.join(LAB, "ops", "ledger")


HOME = home()
BOOK, NOW = os.path.join(HOME, "ledger.db"), os.path.join(HOME, "NOW.md")


# ---------- the book ----------
@contextlib.contextmanager
def shelf(write=False):
    if write:
        os.makedirs(HOME, exist_ok=True)
    db = sqlite3.connect(BOOK if write else f"file:{BOOK}?mode=ro", timeout=30, isolation_level=None, uri=not write)
    try:
        yield db
    finally:
        db.close()


def mark_of(before, row):
    return hashlib.sha256((before + json.dumps(row, ensure_ascii=False)).encode()).hexdigest()[:16]


def rows():
    """Every line of the book, the first one first."""
    if not os.path.isfile(BOOK):
        return []
    with shelf() as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name = 'line'").fetchone():
            return []                                       # the file is there, and somebody is just writing the very first line
        return [dict(zip(FIELDS + ("mark",), r)) for r in db.execute("SELECT n, at, kind, id, by, words, more, mark FROM line ORDER BY n")]


def write(kind, about, by, words, more, now=None):
    """Put one line at the end of the book, and make the page again; returns the number the line is known by."""
    with shelf(write=True) as db:
        db.execute("BEGIN IMMEDIATE")                       # two agents never get the same number
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name = 'line'").fetchone():
            for one in re.split(r"(?<=;)\n(?=CREATE)", SHELF.strip()):
                db.execute(one)
        n, before = db.execute("SELECT n, mark FROM line ORDER BY n DESC LIMIT 1").fetchone() or (0, "")
        if kind in KINDS:
            about = KINDS[kind] + str(1 + db.execute("SELECT COUNT(*) FROM line WHERE kind = ?", (kind,)).fetchone()[0])
        at = (now or datetime.datetime.now(UTC)).strftime("%Y-%m-%dT%H:%M:%SZ")
        row = [n + 1, at, kind, about, " ".join(by.split()), " ".join(words.split()), json.dumps(more, ensure_ascii=False, sort_keys=True)]
        db.execute("INSERT INTO line VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (*row, mark_of(before, row)))
        db.execute("COMMIT")
    page()
    return about


def entries(all_rows=None):
    """{"T12": everything the book says about it}, made from the lines, the last one last."""
    out = {}
    for r in rows() if all_rows is None else all_rows:
        more = json.loads(r["more"])
        if r["kind"] in KINDS:
            out[r["id"]] = {**r, **more, "on": list(more.get("on", [])), "runs": [], "came": None, "checked": None, "wrong": None, "replaced": None}
            old = out.get(more.get("instead_of"))
            if old:
                old["replaced"] = r["id"]
            continue
        e = out[r["id"]]
        if r["kind"] == "run":
            e["runs"].append({**r, **more, "ended": None})
        elif r["kind"] == "ended":
            next(x for x in e["runs"] if x["n"] == more["run"])["ended"] = more
        elif r["kind"] in ("came", "checked", "wrong"):
            e[r["kind"]] = {**r, **more}
            if r["kind"] == "checked":
                e["wrong"] = None                       # somebody looked again, after the correction
            if more.get("file"):
                e["file"] = more["file"]
    return out


def doubt(e, book, way=()):
    """The correction that puts this line in doubt: something it stands on is wrong, and nobody has looked at this one since."""
    for one in e["on"]:
        x = book.get(one)
        if x and one not in way:
            cause = x["wrong"] or doubt(x, book, (*way, e["id"]))
            if cause and cause["n"] > (e["checked"] or {"n": 0})["n"]:
                return cause
    return None


def stands_on(name, book):
    """Everything that was built on this line, in the order in which it was built."""
    found = {name}
    for e in book.values():                             # a line can only stand on earlier ones, so once is enough
        if found & set(e["on"]):
            found.add(e["id"])
    return [x for x in book if x in found and x != name]


# ---------- files and versions ----------
def mark_file(path):
    """What a file is right now: a mark of what is in it; for a very big one its size and its time."""
    size = os.path.getsize(path)
    if size > 300_000_000:
        return f"{size} bytes, {int(os.path.getmtime(path))}"
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()[:16]


def version():
    """The commit the project stands at, and whether something was changed since."""
    def git(*words):
        try:
            r = subprocess.run(["git", "-C", LAB, *words], capture_output=True, text=True, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            return None
        return r.stdout.strip() if r.returncode == 0 else None
    commit = git("rev-parse", "--short", "HEAD")
    others = ("--", ".", ":(exclude)ops/ledger", ":(exclude)ops/index")      # the two books grow all the time; that changes no result
    return (commit + (" with changes" if git("status", "--porcelain", "--untracked-files=no", *others) else "")) if commit else "no git"


def files_of(command):
    """The files a command names, each with its mark: the program, its settings, its data."""
    out = {}
    for word in command[1:]:
        for one in (word, word.partition("=")[2]):
            if one and os.path.isfile(one):
                out[os.path.relpath(one, LAB)] = mark_file(one)
    return out


def source(text, book):
    """Where a line comes from: a file with its mark, an earlier line, a link, or only words."""
    if not text:
        return {}
    ids = [x for x in re.split(r"[,\s]+", text) if x]
    if all(x in book for x in ids):
        return {"from": text, "stands": ids}
    path = text if os.path.isabs(text) else os.path.join(LAB, text)
    if os.path.isfile(path):
        return {"from": os.path.relpath(path, LAB), "file": {"path": os.path.relpath(path, LAB), "mark": mark_file(path)}}
    if re.match(r"https?://\S+$", text):
        return {"from": text}
    if not re.search(r"\s", text) and re.search(r"[/.]", text):
        stop(f"there is no file {text}. Name a file that is there, an earlier line (T3, F4), or a link")
    return {"from": text, "only_words": True}


# ---------- how a line reads ----------
def state(e, book):
    if e["wrong"]:
        return "WRONG"
    if e["replaced"]:
        return f"no longer, now {e['replaced']}"
    if doubt(e, book):
        return "IN DOUBT"
    if e["kind"] == "try":
        return e["came"]["verdict"] if e["came"] else "open"
    return "" if e["kind"] == "decided" else f"checked by {e['checked']['by']}" if e["checked"] else "not checked: a rumour"


def day(r):
    return r["at"][:10]


def brief(e, book, long=110):
    said = e["words"] + (f" -> {e['came']['words']}" if e["came"] else "")
    said = said if len(said) <= long else said[:long - 3].rstrip() + "..."
    how = state(e, book)
    return f"{e['id']} ({day(e)}) {said}" + (f"  [{how}]" if how else "")


def because(e, book):
    """The line that belongs under this one: its correction, or why it is in doubt."""
    w = e["wrong"] or doubt(e, book)
    return f"{w['id']} is wrong: {w['words']} (found by {w['by']}, {day(w)})" if w else ""


def lines_to_find():
    """For tools/search.py."""
    book = entries()
    for e in book.values():
        text = " ".join([e["words"], e.get("good", ""), e.get("why", ""), (e["came"] or {}).get("words", "")])
        yield {"kind": {"decided": "decision"}.get(e["kind"], e["kind"]), "name": e["id"], "text": text, "say": brief(e, book, 100), "where": "",
               "old": bool(e["wrong"] or e["replaced"]), "then": because(e, book)}


def page():
    """ops/ledger/NOW.md: what is true now, on one page. Made from the book, again and again; nobody writes on it by hand."""
    all_rows = rows()
    book = entries(all_rows)

    def part(title, chosen, most=12, under=lambda e: ""):
        chosen = list(chosen)[::-1]
        out = [f"\n## {title}\n"] + [f"- {brief(e, book, 230)}" + (f"\n  {under(e)}" if under(e) else "") for e in chosen[:most]]
        return out + ([f"- and {len(chosen) - most} more: python3 tools/search.py <words>"] if len(chosen) > most else []) + ([] if chosen else ["- nothing"])
    holds = [e for e in book.values() if not e["wrong"] and not e["replaced"]]
    sure = [e for e in holds if not doubt(e, book)]
    tries = [e for e in holds if e["kind"] == "try"]
    ended = [sum((e["came"] or {}).get("verdict") == v for e in tries) for v in VERDICTS]
    text = ["# What is true now", "",
            f"Made by tools/ledger.py from {len(all_rows)} lines, the last one from {all_rows[-1]['at']} ({all_rows[-1]['mark']})." if all_rows else "The ledger is empty.",
            "Nobody writes on this page: whoever wants to change something writes a new line in the ledger."]
    text += part("Decided", (e for e in holds if e["kind"] == "decided"), 20, lambda e: "Why: " + e["why"])
    text += part("We know, and somebody else has checked it", (e for e in sure if e["kind"] == "fact" and e["checked"]))
    text += part("Rumours: nobody else has checked them yet", (e for e in sure if e["kind"] == "fact" and not e["checked"]))
    text += part("In doubt: something they stand on is wrong", (e for e in holds if doubt(e, book)), under=lambda e: because(e, book))
    text += part("Tries that are open now (ended so far: " + ", ".join(f"{n} {v}" for n, v in zip(ended, VERDICTS)) + ")",
                 (e for e in tries if not e["came"]), under=lambda e: "Good if: " + e["good"])
    text += part("The newest tries that have ended", (e for e in tries if e["came"]), 8)
    os.makedirs(HOME, exist_ok=True)
    with open(NOW + ".new", "w", encoding="utf-8") as fh:
        fh.write("\n".join(text) + "\n")
    os.replace(NOW + ".new", NOW)
    return 0


# ---------- the commands ----------
def stop(why):
    sys.exit("ledger: " + why)


def known(name, book):
    if name not in book:
        stop(f"there is no line {name}")
    return book[name]


def option(a, name, need=None):
    """Take "<name> <value>" out of the words of the command; the value, or None."""
    if name in a[:-1]:
        i = a.index(name)
        value = a[i + 1]
        del a[i:i + 2]
        return value
    return stop(f"{name} is missing: {need}") if need else None


def clear_enough(good, book):
    """Would two people give the same answer? A number, an earlier line, or a question that only has yes and no."""
    said = re.findall(r"\w+", good.lower())
    return (any(re.search(r"\d", w) or w in NUMBERS for w in said) or any(x in good for x in book) or good.lower().startswith("yes or no:")) and len(said) > 2


def older(words, book):
    """The older tries about the same thing, from the ledger and from the owner's other lists of tries: [(its name, how it reads)]."""
    page, wrong = search.load()
    for x in wrong:
        print("FAIL  " + x)
    items = [{**x, "long": brief(e, book, 400)} for x, e in zip(lines_to_find(), book.values()) if e["kind"] == "try"]
    items += [{**x, "long": f"{x['where']}  {x['say']}"} for x in search.from_pages(page["also"]) if x["kind"] == "try"]
    want = search.words(words, page["same"])
    found = [x for score, x in search.rank(words, items, page["same"])
             if score >= ALIKE and len(want & search.words(x["text"], page["same"])) >= min(2, len(want))]
    return [(x["name"] or x["where"], x["long"] + (f"\n     {x['then']}" if x.get("then") else "")) for x in found[:5]]


def new_try(a, book):
    good = option(a, "--good", "which result counts as good? Afterwards it is too easy to find something good to say")
    by, on, seen = option(a, "--by", "who tries it?"), option(a, "--on"), option(a, "--seen") or ""
    words = one_text(a, "what will be tried")
    if not clear_enough(good, book):
        stop(f'"{good}" can be read in two ways. Say it with a number ("still clear after 8 weeks"), with an earlier line ("the same as in T3"), '
             'or as a question that only has two answers ("yes or no: does the door open?")')
    on = [known(x, book)["id"] for x in re.split(r"[,\s]+", on or "") if x]
    before = older(words, book)
    unread = [x for x in before if x[0] not in re.split(r"[,\s]+", seen)]
    if unread:
        print("Not written down yet. This has been tried before, or something like it:\n")
        print("\n".join("  " + said for _, said in before))
        print(f"\nRead them (show {before[0][0]}). If yours is still a new try, say in it what is different, and add: --seen {','.join(x for x, _ in before)}")
        return 1
    name = write("try", None, by, words, {"good": " ".join(good.split()), "on": on, "seen": [x for x, _ in before]})
    print(f"{name} is written down. Start it with: python3 tools/ledger.py run {name} -- <your command>")
    return warn_of_doubt(on, book)


def warn_of_doubt(on, book):
    for x in on:
        if book[x]["wrong"] or doubt(book[x], book):
            print(f"Careful: {because(book[x], book)}" + ("" if book[x]["wrong"] else f", and {x} stands on it"))
    return 0


def run(name, command, book):
    """No try without a line: this door starts the command, and writes down what a person would forget."""
    e = known(name, book)
    if e["kind"] != "try" or e["came"] or e["wrong"]:
        stop(f"{name} is not an open try. A new try gets a new line")
    marks, last = files_of(command), e["runs"][-1] if e["runs"] else None
    if last and last["ended"] and last["ended"]["exit"] == 0:
        changed = ["the command"] * (last["command"] != command) + [p for p in marks if last["files"].get(p, marks[p]) != marks[p]]
        if changed:
            stop(f"{name} has run already, and since then this has changed: {', '.join(changed)}. That is another try: end this one (came), and write a new line that says what is different (--seen {name})")
    write("run", name, "the program", " ".join(command), {"command": command, "files": marks, "version": version(), "where": os.path.relpath(os.getcwd(), LAB)})
    number, began = rows()[-1]["n"], datetime.datetime.now(UTC)
    try:
        code = subprocess.run(command).returncode
    except OSError as err:
        print(f"ledger: it could not be started: {err}", file=sys.stderr)
        code = 127
    except KeyboardInterrupt:
        code = 130
    seconds = round((datetime.datetime.now(UTC) - began).total_seconds(), 1)
    write("ended", name, "the program", f"ended with {code} after {seconds} seconds", {"run": number, "exit": code, "seconds": seconds})
    print(f"\n{name} ended with {code} after {seconds} seconds. Now write down what came out, also when it is nothing: "
          f'python3 tools/ledger.py came {name} <good | "not good" | "not finished"> "<what came out>" --by <you> --from <file>')
    return code


def came(a, book):
    by, origin = option(a, "--by", "who says so?"), source(option(a, "--from"), book)
    if len(a) != 3 or a[1] not in VERDICTS:
        stop('came T12 <good | "not good" | "not finished"> "<what came out>" --by <you> --from <file>')
    e = known(a[0], book)
    if e["kind"] != "try" or e["came"]:
        stop(f"{a[0]} is not an open try. If its result is wrong: python3 tools/ledger.py wrong {a[0]} \"<why>\" --by <you>")
    write("came", a[0], by, a[2], {"verdict": a[1], **origin})
    print(f"{a[0]}: {a[1]}. It said beforehand, good if: {e['good']}")
    if not e["runs"]:
        print("No run of it is in the book, so the numbers in it are only your word")
    return 0


def fact(a, book):
    by, origin, on = option(a, "--by", "who says so?"), source(option(a, "--from"), book), option(a, "--on")
    words = one_text(a, "what do we know")
    on = [known(x, book)["id"] for x in re.split(r"[,\s]+", on or "") if x] + origin.pop("stands", [])
    name = write("fact", None, by, words, {"on": sorted(set(on)), **origin})
    print(f"{name} is written down, not checked. Until somebody else has checked it, it is a rumour"
          + ("" if origin.get("from") and not origin.get("only_words") else ". Nothing is behind it that a checker could look up: --from <file>"))
    return warn_of_doubt(on, book)


def checked(a, book):
    by = option(a, "--by", "who has checked it?")
    if len(a) != 2 or len(a[1].split()) < 3:
        stop('checked F4 "<how you checked it, so that somebody could do it again>" --by <you>')
    e = known(a[0], book)
    if by.lower() == e["by"].lower():
        stop(f"{by} wrote {a[0]}. Somebody else checks it: whoever has made something reads what it should say, not what it says")
    again = {}
    if e.get("file"):
        path = os.path.join(LAB, e["file"]["path"])
        if not os.path.isfile(path):
            stop(f"the file it comes from is gone: {e['file']['path']}. Then it cannot be checked: write what is wrong with it, or a new line")
        again = {"file": {"path": e["file"]["path"], "mark": mark_file(path)}}
    write("checked", a[0], by, a[1], again)
    print(f"{a[0]} is checked")
    return 0


def wrong(a, book):
    by = option(a, "--by", "who has found it?")
    if len(a) != 2 or len(a[1].split()) < 2:
        stop('wrong F4 "<what is wrong with it>" --by <who found it>')
    known(a[0], book)
    write("wrong", a[0], by, a[1], {})
    print(f"{a[0]} stays where it is, crossed out, and whoever asks for it gets this correction with it")
    book = entries()
    follow = [book[x] for x in stands_on(a[0], book)]
    if follow:
        print(f"\nIt is not over. {len(follow)} more {'line stands' if len(follow) == 1 else 'lines stand'} on {a[0]}, and every one is in doubt until somebody looks at it again:")
        print("\n".join("  " + brief(e, book) for e in follow))
        print('\nFor each: checked <line> "<how>" --by <somebody>, or wrong <line> "<why>" --by <somebody>')
    return 0


def decided(a, book):
    if os.environ.get("CLAUDECODE") or not sys.stdin.isatty():
        stop("only the owner decides. Run it yourself, in a terminal of your own")
    why, old = option(a, "--why", "without the reason, the next one thinks that you have not thought about it"), option(a, "--instead-of")
    words = one_text(a, "what have you decided")
    if old and (known(old, book)["kind"] != "decided" or book[old]["replaced"]):
        stop(f"{old} is not a decision that holds now")
    name = write("decided", None, "the owner", words, {"why": " ".join(why.split()), **({"instead_of": old} if old else {})})
    print(f"{name} is written down" + (f". {old} stays in the book, and says that {name} has replaced it" if old else ""))
    return 0


def one_text(a, what):
    if len(a) != 1 or a[0].startswith("--") or len(a[0].split()) < 2:
        stop(f'{what}? One sentence in quotes, after the command: see python3 tools/ledger.py --help')
    return a[0]


def show(name, book):
    e = known(name, book)
    print(brief(e, book, 1000))
    said = [("good if", e.get("good")), ("why", e.get("why")), ("written by", e["by"]), ("read before it", ", ".join(e.get("seen", []))),
            ("comes from", (e["came"] or e).get("from")), ("instead of", e.get("instead_of")), ("because", because(e, book))]
    said += [("ran", f"{r['at']}, version {r['version']}, " + (f"exit {r['ended']['exit']} after {r['ended']['seconds']} seconds" if r["ended"] else "no end is written: killed, or still running")
              + f": {r['words']}") for r in e["runs"]]
    said += [("checked", f"{e['checked']['at']} by {e['checked']['by']}: {e['checked']['words']}")] if e["checked"] else []
    said += [("stands on", brief(book[x], book)) for x in e["on"] if x in book] + [("under", brief(book[x], book)) for x in stands_on(name, book)]
    for what, words in said:
        if words:
            print(f"  {what:<15}{words}")
    return 0


def count(asked):
    page, _ = search.load()
    items = [{**x, "e": e} for x, e in zip(lines_to_find(), entries().values()) if e["kind"] == "try"]
    found = [x["e"] for score, x in search.rank(asked, items, page["same"]) if score >= ALIKE]
    ends = ["wrong" if e["wrong"] else e["came"]["verdict"] if e["came"] else "open" for e in found]
    each = ", ".join(f"{ends.count(v)} {v}" for v in (*VERDICTS, "wrong", "open") if v in ends)
    print(f'{len(found)} tries about "{asked}"' + (f": {each}" if found else ""))
    if len(found) > 1:
        print(f"So the best of them is the best of {len(found)}, and a report says so")
    return 0


def overview(book):
    if not book:
        print("The ledger is empty. The first line: python3 tools/ledger.py try \"<what will be tried>\" --good \"<which result counts as good>\" --by <you>")
        return 0
    holds = [e for e in book.values() if not e["wrong"] and not e["replaced"]]
    for title, chosen in (("Open tries", [e for e in holds if e["kind"] == "try" and not e["came"]]),
                          ("Rumours, not checked by anybody else", [e for e in holds if e["kind"] == "fact" and not e["checked"]]),
                          ("In doubt", [e for e in holds if doubt(e, book)]), ("The newest", list(book.values())[-5:])):
        if chosen:
            print(f"{title} ({len(chosen)})" if title != "The newest" else title)
            print("\n".join("  " + brief(e, book) for e in chosen[-6:]))
    return 0


def check():
    """What a program can see: an old line that was changed, a page that was written by hand, a line that stands on nothing any more."""
    bad, notes = [], []
    if not os.path.isfile(BOOK):
        print("PASS  the ledger is empty")
        return 0
    before, all_rows = "", rows()
    for r in all_rows:
        if mark_of(before, [r[f] for f in FIELDS]) != r["mark"]:
            bad.append(f"line {r['n']} ({r['id']}, {day(r)}) is not the line that was written: an old line was changed, or one before it is gone. Compare with an older copy")
            break
        before = r["mark"]
    with shelf() as db:
        if db.execute("SELECT COUNT(*) FROM sqlite_master WHERE type IN ('trigger', 'table') AND tbl_name = 'line'").fetchone()[0] not in (0, 4):
            bad.append("the locks of the database are gone: somebody took them off")
    old_page = search.read(NOW) if os.path.isfile(NOW) else ""
    m = re.search(r"from (\d+) lines, the last one from \S+ \((\w+)\)", old_page)
    if m and int(m[1]) > len(all_rows):
        bad.append(f"the page was made from {m[1]} lines, and the book has {len(all_rows)}: the last lines are gone")
    page()
    if old_page and not bad and search.read(NOW) != old_page:
        notes.append("ops/ledger/NOW.md was changed by hand, or is older than the book. It is made again")
    book, today = entries(all_rows), datetime.datetime.now(UTC)
    for e in book.values():
        if e["wrong"] or e["replaced"]:
            continue
        if doubt(e, book):
            bad.append(f"{e['id']} is in doubt. {because(e, book)}")
        path = os.path.join(LAB, e["file"]["path"]) if e.get("file") else None
        if path and not os.path.isfile(path):
            bad.append(f"{e['id']}: the file it comes from is gone: {e['file']['path']}")
        elif path and mark_file(path) != e["file"]["mark"]:
            bad.append(f"{e['id']}: the file it comes from has changed since: {e['file']['path']}. Is the line still true? (checked or wrong)")
        age = (today - datetime.datetime.fromisoformat(e["at"].replace("Z", "+00:00"))).days
        waiting = "open" if e["kind"] == "try" and not e["came"] else "a rumour" if e["kind"] == "fact" and not e["checked"] else ""
        if waiting and age >= OLD_DAYS:
            notes.append(f"{e['id']} has been {waiting} for {age} days: {e['words'][:80]}")
    for x in bad:
        print("FAIL  " + x)
    for x in notes:
        print("note  " + x)
    if not bad:
        print(f"PASS  {len(all_rows)} lines, none was changed, and nothing is in doubt")
    return 1 if bad else 0


def main(a):
    a = list(a)
    what = a.pop(0) if a else ""
    if what == "run" and len(a) > 2 and a[1] == "--":
        return run(a[0], a[2:], entries())
    if what in ("", "page", "check") and not a:
        return {"": lambda: overview(entries()), "page": page, "check": check}[what]()
    if what == "show" and len(a) == 1:
        return show(a[0], entries())
    if what == "count" and a:
        return count(" ".join(a))
    writes = {"try": new_try, "came": came, "fact": fact, "checked": checked, "wrong": wrong, "decided": decided}
    if what in writes and a:
        return writes[what](a, entries())
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
