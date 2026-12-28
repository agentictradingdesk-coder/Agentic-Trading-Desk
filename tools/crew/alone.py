#!/usr/bin/env python3
"""Why may it run alone? One page that the owner signs, and a door that looks at the page before anything leaves the house.

usage: python3 tools/alone.py                  the page in plain words: what is claimed, why, what is still open, until when
       python3 tools/alone.py check            is the page whole? exit 1 names what is missing
       python3 tools/alone.py prove            every proof a program can do, done again now (the clock does it every morning)
       python3 tools/alone.py today            exit 0 "6 of 6", or exit 1 "nobody is at home", with the reason
       python3 tools/alone.py may <what>       exit 0 yes, exit 1 no. What the page does not name waits for the owner
       python3 tools/alone.py do <what> -- <command ...>     the door: the command runs only after a yes; exit 3 after a no
       python3 tools/alone.py renew <id> "<what you saw>"    the owner: a proof that only a person can renew
       python3 tools/alone.py sign             the owner: every proof once more, and then your word
why: book chapter 62. "It has always gone well" is not a reason. So the reasons stand on one page, docs/ALONE.toml: a sentence on
top that says what can go wrong at worst and what it costs; a "because" for each thing that makes it true, with a proof behind it
and an "unless" beside it; and first of all what nobody can answer. A day is good when the page is signed and was not changed
since, when today lies between its two days, and when every proof was done again in time and held. If one of them is missing,
nobody is at home: nothing new begins, and no answer is a no. What makes things smaller (stop, sell, go back) may happen on every
day, also when the page is no longer good.
A proof is any command of yours that ends with exit 0 when the thing is true. ops/alone/ keeps what happened: PROOFS.tsv, DONE.tsv
(the door's own list), and SIGNED.toml, the page as it was signed. Agents can read all of it and write none of it.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
import datetime
import os
import re
import subprocess
import sys
import textwrap
import tomllib
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
PAGE = os.path.join(LAB, "docs", "ALONE.toml")
HOME = os.path.join(LAB, "ops", "alone")
PROOFS, DONE, SIGNED = (os.path.join(HOME, name) for name in ("PROOFS.tsv", "DONE.tsv", "SIGNED.toml"))
HALT = os.path.join(LAB, "ops", "HALT")
KINDS = ("it cannot", "it is locked in", "it does not want to", "somebody says so")
COUNT = KINDS[:2]                    # the page has to stand on these two alone
LISTS = ("by_itself", "on_a_good_day", "only_you")
WORD = "I can live with that"


# ---------- time and files ----------
def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def at(text):
    return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)


def day_of(page, t):
    """The day it is where the owner lives (time_zone on the page)."""
    return t.astimezone(ZoneInfo(page.get("time_zone") or "UTC")).date()


def nice(d):
    return f"{d:%a} {d.day} {d:%b}"


def days(n):
    return "1 day" if n == 1 else f"{n} days"


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def add_line(path, head, *cells):
    """One line at the end of a list that is never changed. It fails aloud when it cannot write."""
    os.makedirs(HOME, exist_ok=True)
    new = not os.path.isfile(path)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(("\t".join(head) + "\n" if new else "") + "\t".join(" ".join(str(c).split()) for c in cells) + "\n")


def shape(page):
    """What keeps a program from reading this page at all, or None."""
    because, may = page.get("because", []), page.get("may", {})
    if not isinstance(because, list) or not all(isinstance(r, dict) for r in because):
        return "every reason is a block that begins with [[because]]"
    if not isinstance(may, dict) or not all(isinstance(may.get(k, []), list) for k in LISTS) or not isinstance(page.get("open", []), list):
        return "open and the three lines under [may] are lists: [\"one\", \"two\"]"
    try:
        ZoneInfo(page.get("time_zone") or "UTC")
    except (ZoneInfoNotFoundError, ValueError, TypeError, OSError):
        return f'time_zone: there is no "{page.get("time_zone")}". Write it like "Europe/London"'
    return None


def load(text=None):
    """(the page, what is wrong with the file itself, or None)"""
    try:
        page = tomllib.loads(read(PAGE) if text is None else text)
    except (OSError, ValueError) as e:
        return {}, f"docs/ALONE.toml cannot be read: {e}"
    wrong = shape(page)
    return ({}, f"docs/ALONE.toml cannot be read: {wrong}") if wrong else (page, None)


def signed():
    """(when, the page's text as it was signed), or None."""
    if not os.path.isfile(SIGNED):
        return None
    first, _, text = read(SIGNED).partition("\n")
    return at(first.removeprefix("# signed ").strip()), text


# ---------- the page ----------
def said(d, key):
    return str(d.get(key) or "").strip()


def dates(page):
    """(first day, last day), or None when one of them is no date."""
    try:
        return tuple(datetime.date.fromisoformat(str(page.get(k))) for k in ("first_day", "last_day"))
    except ValueError:
        return None


def reasons(page, counting=True):
    return [r for r in page.get("because", []) if not counting or r.get("kind") in COUNT]


def by_program(r):
    return bool(r.get("proof"))


def open_ends(page):
    """What nobody can answer: the owner's own list, and every "unless" that has no answer."""
    return [str(x) for x in page.get("open", [])] + [f'{r["unless"]} ({r["id"]})' for r in reasons(page) if said(r, "answer").lower() == "open"]


def reason_problems(r):
    name = said(r, "id") or "a [[because]] with no id"
    ask = {"id": "give it a short name", "because": "why is the sentence on top true?", "unless": "what would make this false?",
           "answer": 'what did you do about that? If there is no answer, write "open", and it goes on the list that you sign',
           "looked": "who went there and looked, when, and what did they see?"}
    if r.get("kind") in KINDS[2:]:                       # crossed out, so nothing rests on it: its name and its words are enough
        ask = {k: ask[k] for k in ("id", "because")}
    out = [f'{name}: "{k}" is empty: {q}' for k, q in ask.items() if not said(r, k)]
    if r.get("kind") not in KINDS:
        return out + [f'{name}: kind is one of: {", ".join(KINDS)}']
    if r["kind"] not in COUNT:
        return out
    proof = r.get("proof")
    if not isinstance(proof, list) or not all(isinstance(x, str) for x in proof):
        out.append(f'{name}: proof is a command, as a list of words; [] when only you can renew it')
    n = r.get("good_for_days")
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        out.append(f"{name}: good_for_days is a whole number of days, 1 or more")
    return out


def problems(page):
    out = []
    if not said(page, "claim"):
        out.append("claim is empty: whatever goes wrong, what is the worst of it? One sentence, and everything below has to prove it")
    if not re.search(r"\d", said(page, "at_most")):
        out.append("at_most has no number: what may it cost at worst? You sign that you can live with that")
    span = dates(page)
    if not span or span[0] > span[1]:
        out.append("first_day and last_day are two dates in this order, written 2027-02-06")
    if not page.get("because"):
        out.append("not one [[because]]: nothing on this page is a reason")
    elif not reasons(page):
        out.append(f'cross out what rests on "{KINDS[2]}" or on "{KINDS[3]}", and nothing is left: the sentence on top needs a reason that holds without them')
    for r in page.get("because", []):
        out += reason_problems(r)
    ids = [said(r, "id") for r in page.get("because", [])]
    out += [f'two reasons are called "{x}"' for x in sorted({x for x in ids if x and ids.count(x) > 1})]
    may = page.get("may", {})
    named = [x for k in LISTS for x in may.get(k, [])]
    out += [f'[may]: "{x}" stands on two lists' for x in sorted({x for x in named if named.count(x) > 1})]
    if not may.get("by_itself"):
        out.append("[may] by_itself is empty: name what makes things smaller (stop, sell, go back). It may always happen")
    return out


# ---------- the proofs ----------
def newest():
    """{id: (when, did it hold?, its words)}: the last line of each proof."""
    out = {}
    if os.path.isfile(PROOFS):
        for line in read(PROOFS).splitlines()[1:]:
            when, name, held, _, words = (line.split("\t") + [""] * 5)[:5]
            out[name] = (at(when), held == "yes", words)
    return out


def stands(page, r, last, today):
    """(is it good today?, in words, the first day on which it is not)"""
    if not last:
        return False, "was never done", today
    when, held, words = last
    done = day_of(page, when)
    end = done + datetime.timedelta(days=r["good_for_days"])
    if not held:
        return False, f"does not hold: {words}", today
    if done > today:
        return False, f"has the date {nice(done)}, and that is not yet", today
    if today >= end:
        return False, f"is out of date: done on {nice(done)}, good for {days(r['good_for_days'])}", end
    return True, f"holds, done {nice(done)}", end


def try_proof(r, page):
    """(does it hold?, its last words) of a proof that is a command."""
    command = [sys.executable if x in ("python3", "{python}") else x for x in r["proof"]]
    minutes = float(page.get("minutes", 10))
    try:
        got = subprocess.run(command, cwd=LAB, capture_output=True, text=True, timeout=minutes * 60, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return False, f"no answer after {minutes:g} minutes"
    except OSError as e:
        return False, f"could not start: {e}"
    lines = (got.stdout + "\n" + got.stderr).strip().splitlines()
    return got.returncode == 0, (lines[-1][:200] if lines else f"exit {got.returncode}")


def prove(page, now):
    """Do every proof again that a program can do. Returns how many do not hold."""
    bad = 0
    for r in reasons(page):
        if by_program(r):
            held, words = try_proof(r, page)
            add_line(PROOFS, ("when", "id", "held", "by", "words"), iso(now), r["id"], "yes" if held else "no", "program", words)
            print(f"{'holds         ' if held else 'DOES NOT HOLD '} {r['id']}: {words}")
            bad += not held
    return bad


# ---------- is today a good day? ----------
def trouble(page, broken, now):
    """Everything that makes this a day on which nobody is at home."""
    out = []
    if os.path.exists(HALT):
        out.append("the big button is pressed (ops/HALT), and only you pull it out again")
    mark = signed()
    if broken:
        return out + [broken]
    if not mark:
        return out + ["nobody has signed docs/ALONE.toml"]
    if read(PAGE) != mark[1]:
        out.append(f"the page was changed after it was signed on {nice(day_of(page, mark[0]))}: read it again, and sign again")
    today, span, last = day_of(page, now), dates(page), newest()
    if not span or not reasons(page):
        return out + ["the page is not whole: python3 tools/alone.py check"]
    if today < span[0]:
        out.append(f"the first day is {nice(span[0])}")
    if today > span[1]:
        out.append(f"the last day was {nice(span[1])}")
    for r in reasons(page):
        good, words, _ = stands(page, r, last.get(r["id"]), today)
        if not good:
            out.append(f'"{r["id"]}" {words}')
    return out


def needs_you(page, now):
    """The first proof that runs out and that only the owner can renew: (the day, its id), or None."""
    last, today = newest(), day_of(page, now)
    ends = sorted((stands(page, r, last.get(r["id"]), today)[2], r["id"]) for r in reasons(page) if not by_program(r))
    return ends[0] if ends else None


def how_long(page, now):
    span, first = dates(page), needs_you(page, now)
    if first and first[0] <= span[1]:
        return f'It may run alone until {nice(first[0])}: then "{first[1]}" needs you.'
    return f"It may run alone until its last day, {nice(span[1])}."


def may(what, page, broken, now):
    """("always", "today" or "no", why). Only the page as it was signed counts."""
    mark = signed()
    if not mark:
        return "no", "nobody has signed docs/ALONE.toml"
    lists = load(mark[1])[0].get("may", {})
    if what in lists.get("by_itself", []):
        return "always", "it makes things smaller, so it may always happen"
    if what in lists.get("only_you", []):
        return "no", "it waits for the owner, always"
    if what not in lists.get("on_a_good_day", []):
        return "no", "the page does not name it, so it waits for the owner"
    bad = trouble(page, broken, now)
    if bad:
        return "no", "nobody is at home: " + "; ".join(bad)
    n = len(reasons(page))
    return "today", f"{n} of {n} proofs hold today"


def written(now, what, *cells):
    """Put one line on the door's list. Returns what kept it from writing, or None."""
    try:
        add_line(DONE, ("when", "what", "answer", "why", "command"), iso(now), what, *cells)
    except OSError as e:
        print(f"alone: the door's list cannot be written: {e}", file=sys.stderr)
        return e
    return None


def door(what, command, page, broken, now):
    answer, why = may(what, page, broken, now)
    failed = written(now, what, "no" if answer == "no" else "yes", why, " ".join(command))
    if failed and answer == "today":                     # a full disk never stops what makes things smaller, and it stops everything else
        answer, why = "no", "this door cannot write down what it does, so it stays shut"
    if answer == "no":
        print(f"no: {why}")
        return 3
    try:
        code = subprocess.run(command, cwd=LAB).returncode
    except OSError as e:
        print(f"alone: could not start: {e}", file=sys.stderr)
        code = 127
    written(now, what, "ended", f"exit {code}", " ".join(command))
    return code


# ---------- the owner's two steps ----------
def person_only(what):
    if os.environ.get("CLAUDECODE") or not sys.stdin.isatty():
        sys.exit(f"alone: {what} is the owner's. Run it yourself, in a terminal of your own: no agent can do it for you")


def renew(page, name, saw, now):
    person_only("renewing a proof")
    r = next((r for r in page.get("because", []) if r.get("id") == name and not by_program(r)), None)
    if not r:
        mine = ", ".join(r["id"] for r in page.get("because", []) if not by_program(r)) or "none"
        sys.exit(f'alone: "{name}" is not a proof that only you can renew. Yours are: {mine}')
    add_line(PROOFS, ("when", "id", "held", "by", "words"), iso(now), name, "yes", "owner", saw)
    print(f"{name}: good until {nice(day_of(page, now) + datetime.timedelta(days=r['good_for_days']))}")
    return 0


def keep_signed(now):
    """The page as it is now, kept word for word: from here on a changed letter on the page means that it is not signed."""
    os.makedirs(HOME, exist_ok=True)
    with open(SIGNED + ".tmp", "w", encoding="utf-8") as fh:
        fh.write(f"# signed {iso(now)}\n" + read(PAGE))
    os.replace(SIGNED + ".tmp", SIGNED)


def sign(page, now):
    person_only("signing")
    show(page, None, now)
    print("\nEvery proof once more, from the beginning:")
    bad = prove(page, now)
    last, today = newest(), day_of(page, now)
    late = [r["id"] for r in reasons(page) if not by_program(r) and not stands(page, r, last.get(r["id"]), today)[0]]
    if late:
        print("renew first, by going there and looking: " + "; ".join(f'python3 tools/alone.py renew {x} "what you saw"' for x in late))
    if bad or late:
        print("not signed")
        return 1
    print(f"\nYou do not sign that it is safe. You sign that you can live with this: {said(page, 'at_most')}")
    if input(f'If you can, write "{WORD}": ').strip(' ".').lower() != WORD.lower():
        print("not signed")
        return 1
    keep_signed(now)
    print("signed. " + how_long(page, now))
    return 0


# ---------- what a person reads ----------
def wrap(text, first="  ", rest="  "):
    return textwrap.fill(" ".join(text.split()), 110, initial_indent=first, subsequent_indent=rest)


def show(page, broken, now):
    if broken:
        print(broken)
        return
    today, span, last = day_of(page, now), dates(page), newest()
    print("WHY MAY IT RUN ALONE?" + (f"     {nice(span[0])} to {nice(span[1])} {span[1].year}" if span else ""))
    print("\n" + wrap(said(page, "claim") or "(no sentence on top)"))
    print(wrap("At most: " + (said(page, "at_most") or "(no number)")))
    print("\nWhat nobody can answer. It is said first:")
    for x in open_ends(page) + ["(this line is for what nobody has thought of)"]:
        print(wrap(x, "  - ", "    "))
    print("\nBecause")
    for r in reasons(page, False):
        if r.get("kind") not in COUNT:
            print(wrap(f'{said(r, "because")}. Crossed out: "{r.get("kind")}" is not a reason', "  x ", "    "))
            continue
        words = stands(page, r, last.get(r.get("id")), today)[1] if isinstance(r.get("good_for_days"), int) else "is not whole"
        print(wrap(said(r, "because"), "  + ", "    "))
        print(wrap(f'proof "{said(r, "id")}" {words}. Done again ' + ("by a program" if by_program(r) else "by you"), "      ", "      "))
        print(wrap(f"unless {said(r, 'unless')}: {said(r, 'answer')} ({said(r, 'looked')})", "      ", "      "))
    names = {"by_itself": "By itself, on every day", "on_a_good_day": "On a good day", "only_you": "Waits for you, always"}
    print()
    for k in LISTS:
        print(wrap(f"{names[k]}: {', '.join(page.get('may', {}).get(k, [])) or 'nothing'}", "  ", "    "))


def today_line(page, broken, now):
    bad = trouble(page, broken, now)
    if bad:
        print("nobody is at home: " + "; ".join(bad))
        return 1
    n = len(reasons(page))
    print(f"{n} of {n}. {how_long(page, now)}")
    return 0


def main(a):
    now = datetime.datetime.now(datetime.timezone.utc)
    if a[:1] == ["--now"] and len(a) > 1:              # for the tests only: the time it is
        now, a = at(a[1]), a[2:]
    page, broken = load()
    what = a[0] if a else ""
    if not a:
        show(page, broken, now)
        print()
        today_line(page, broken, now)
        return 0
    if what == "today" and len(a) == 1:
        return today_line(page, broken, now)
    if what == "may" and len(a) == 2:
        answer, why = may(a[1], page, broken, now)
        print(("no: " if answer == "no" else "yes: ") + why)
        return 1 if answer == "no" else 0
    if what == "do" and len(a) > 3 and a[2] == "--":
        return door(a[1], a[3:], page, broken, now)
    if (what, len(a)) not in {("check", 1), ("prove", 1), ("sign", 1), ("renew", 3)}:
        print(__doc__)
        return 2
    wrong = [broken] if broken else problems(page)
    if wrong or what == "check":
        for x in wrong:
            print("FAIL  " + x)
        print(f"{len(wrong)} FAIL" if wrong else "all PASS: the page is whole. Now somebody else reads it, with a red pencil")
        return 1 if wrong else 0
    if what == "prove":
        return 1 if prove(page, now) else 0
    return sign(page, now) if what == "sign" else renew(page, a[1], a[2], now)


if __name__ == "__main__":
    try:
        code = main(sys.argv[1:])
        sys.stdout.flush()
    except BrokenPipeError:                              # somebody has read enough of it: python3 tools/alone.py | head
        with open(os.devnull, "w", encoding="utf-8") as nowhere:
            os.dup2(nowhere.fileno(), sys.stdout.fileno())
        code = 1
    sys.exit(code)
