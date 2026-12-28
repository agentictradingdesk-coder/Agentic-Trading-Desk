#!/usr/bin/env python3
"""What many tries together tell: a guess, supported, confirmed or refuted. A program counts it, by bars written before the first try.

usage: python3 tools/known.py                          the page that the next one reads before it begins: what holds, what is refuted, the best
                                                       so far, what to expect, which changes helped, what is open
       python3 tools/known.py measured step=first round=R4 kind=north idea=early over=8.1 luck=0.9 cases=131 from=work/r4/out.txt --by <you>
                                                       one number of a round. step: first (the idea as it was thought), tuned (a number in it was
                                                       chosen by looking), shuffled (the same choosing on shuffled cases), split (one part of the
                                                       cases against the other), yardstick. over: how much more than the yardstick, in the direction
                                                       of the idea. luck: how far that moves when nothing is the matter (its standard error)
                                                       more: about=F2 (what it tests)  version="from 4 mm"  period=<from>..<to>  page=no (made without the page)
       python3 tools/known.py finding "<one sentence>" --on M3,M5 [--next "<the test that would decide it>"] --by <somebody else>
       python3 tools/known.py more F2 [--on M9] [--next "<test>"] --by <you>      what speaks against it belongs there just as much
       python3 tools/known.py join F3 --into F1 --by <you>        two sentences that say the same
       python3 tools/known.py wrong M3 "<what is wrong with it>" --by <who found it>      it stays in the book and counts no longer
       python3 tools/known.py change "<a kind of change>" --before M4 --after M5 --by <you>      did it help? For the list of what usually does
       python3 tools/known.py ask "<question>" [--about F2] --test "<what would decide it>" --by <you>
       python3 tools/known.py take Q3 --by <you>       and later: answer Q3 --on M9 --by <you>
       python3 tools/known.py show F2                  all about one: what stands under it, what each of them says, and when it changed its name
       python3 tools/known.py list <guess | supported | confirmed | refuted | joined>
       python3 tools/known.py compare                  the rounds that had the page beside those that had none: is the page of any use?
       python3 tools/known.py drawer F2 <yes | no> --by <who has the key>     is it there too where nobody else may look? One word, never a number
       python3 tools/known.py bars "<why>" --by <the owner>     the bars in docs/KNOWN.toml were changed: from now on the new ones count
       python3 tools/known.py check                    for the clock; exit 1
why: book chapters 12, 18 and 41. One try says what happened that night. An agent that finds twenty of them on its table takes the best one for the
truth. So the owner writes down beforehand what counts (docs/KNOWN.toml), and from then on nobody says "confirmed": it comes out of the numbers.
Two rounds that looked at the same cases are one piece of evidence, not two. A number that was chosen by looking counts only for what it is
better than the same choosing on shuffled cases. "Nothing there" is an answer too, but only when something worth having would have been seen.
The one who tried does not say what it means, and the one who opens the locked drawer has done neither. The page it makes is ops/known/NOW.md.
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
import hashlib
import itertools
import json
import math
import os
import random
import re
import sys
import tomllib
import types

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
PAGE = os.path.join(LAB, "docs", "KNOWN.toml")
HOME = os.path.join(LAB, "ops", "known")
BOOK, NOW, LOCK = (os.path.join(HOME, x) for x in ("BOOK.jsonl", "NOW.md", "lock"))
UTC = datetime.timezone.utc
STEPS = ("first", "tuned", "shuffled", "split", "yardstick")
COUNTS = ("first", "tuned", "split")         # a finding stands on these; the other two are what they are held against
WORDS = ("confirmed", "supported", "guess", "refuted", "joined")
A = {w: "a guess" if w == "guess" else w for w in WORDS}
FIELDS = ("step", "round", "kind", "idea", "over", "luck", "cases", "from", "about", "version", "period", "page")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
FIGURE = re.compile(r"(?<![\w.])[-+]?\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?")
LINE_OF = re.compile(r"\(line (\d+) of the book\)")
A_DAY, A_WEEK = 1, 7                         # so many days may a measurement lie under no sentence, and a taken question wait
LONG = 20                                    # so many lines of one sort go on the page; list shows the others
DEALS = 200000                               # up to so many ways to deal the rounds are counted one by one


def stop(why):
    sys.exit("known: " + why)


# ---------- the owner's page ----------
def ends(text):
    """("2026-01-01", "2026-06-30") from "2026-01-01..2026-06-30", or None when these are not two days in the right order."""
    days = str(text).split("..")
    try:
        fine = len(days) == 2 and all(datetime.date.fromisoformat(d).isoformat() == d for d in days) and days[0] <= days[1]
    except ValueError:
        fine = False
    return tuple(days) if fine else None


def is_number(x, low=None):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and (low is None or x >= low)


def problems(p):
    """What is wrong with the page; an empty list when it can be used."""
    out = [f"{k!r} is missing" for k in ("about", "counts", "practice", "kinds", "bars", "yardstick") if not p.get(k)]
    if out:
        return out
    if not ends(p["practice"]):
        out.append('practice is two days: "2026-01-01..2026-06-30". What lies outside is the locked drawer')
    if not (isinstance(p["kinds"], list) and all(isinstance(k, str) and NAME.fullmatch(k) for k in p["kinds"]) and len(set(p["kinds"])) == len(p["kinds"])):
        out.append("kinds is a list of different names, each one word")
        return out
    b = p["bars"]
    for k, low, what in (("sure", 1, "so many times as large as what luck moves"), ("cases", 1, "on so many cases"), ("worth", 0, "less than this is not worth having"),
                         ("separate", 1, "in so many sets of cases"), ("looked", 1, "refuted after so many sets of cases")):
        if not is_number(b.get(k), low):
            out.append(f"[bars] {k} is a number from {low} on: {what}")
    if not isinstance(b.get("drawer"), str):
        out.append('[bars] drawer says in words when the answer from the locked drawer is a yes; "" when there is no drawer')
    if not isinstance(b.get("move_together", False), bool):
        out.append("[bars] move_together is true or false: does what happens to one kind on a day happen to the others too?")
    out += [f"[bars] {k}: nothing here knows this line" for k in b if k not in ("sure", "cases", "worth", "separate", "looked", "drawer", "move_together")]
    if not out and b["worth"] == 0:
        out.append("[bars] worth is 0: then nothing could ever be refuted, because a little is always possible. What is the least that would be worth having?")
    named = [k for y in p["yardstick"] for k in (p["kinds"] if y.get("kinds") == "all" else y.get("kinds") or [])]
    out += [f"[[yardstick]]: {k} is not one of the kinds" for k in named if k not in p["kinds"]]
    out += [f"{k} has {named.count(k)} yardsticks, and it needs one" for k in p["kinds"] if named.count(k) != 1]
    if not all(isinstance(y.get("name"), str) and y["name"] for y in p["yardstick"]):
        out.append("[[yardstick]] name says in words what everything has to beat")
    return out


def page(empty=False):
    """The owner's page. With empty=True a page that nobody has filled in is {} and no fault."""
    if not os.path.isfile(PAGE):
        stop("docs/KNOWN.toml is not there. It says what counts, and only the owner writes it")
    try:
        with open(PAGE, "rb") as fh:
            p = tomllib.load(fh)
    except ValueError as e:
        stop(f"docs/KNOWN.toml cannot be read: {e}")
    if not p:
        if empty:
            return p
        stop("nobody has filled in docs/KNOWN.toml yet. It says what counts, and it is written before the first try")
    wrong = problems(p)
    if wrong:
        stop("docs/KNOWN.toml: " + "; ".join(wrong))
    return p


def yardstick(p, kind):
    return next(y["name"] for y in p["yardstick"] if y["kinds"] == "all" or kind in y["kinds"])


def sealed(p):
    """What is written down before the first number: the bars, and where the drawer begins."""
    return {**p["bars"], "practice": p["practice"]}


# ---------- the book: only new lines, and each one carries a mark made from the one before ----------
def mark_of(before, row):
    return hashlib.sha256((before + json.dumps(row, ensure_ascii=False, sort_keys=True)).encode()).hexdigest()[:16]


def rows():
    """Every line of the book; it stops when one of them is not as it was written."""
    out, before = [], ""
    with open(BOOK if os.path.isfile(BOOK) else os.devnull, encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh, 1):
            try:
                row = json.loads(line)
                fine = row.pop("mark") == mark_of(before, row) and row["n"] == i
            except (ValueError, KeyError, TypeError, AttributeError):
                fine = False
            if not fine:
                stop(f"ops/known/BOOK.jsonl: line {i} is not as it was written. Get the file back from git")
            before = mark_of(before, row)
            out.append(row)
    made_from = made_of()
    if made_from > len(out):
        stop(f"the end of ops/known/BOOK.jsonl is gone: ops/known/NOW.md was made when it had {made_from} lines, and it has {len(out)}. Get the file back from git")
    return out


def made_of():
    """The number of lines the book had when the page was last made; 0 when there is no page."""
    if not os.path.isfile(NOW):
        return 0
    with open(NOW, encoding="utf-8", errors="replace") as fh:
        found = LINE_OF.search(fh.read())
    return int(found[1]) if found else 0


@contextlib.contextmanager
def alone():
    os.makedirs(HOME, exist_ok=True)
    with open(LOCK, "a", encoding="utf-8") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        yield


def write(now, by, what, **more):
    """One new line at the end of the book, and the page made again. Call it only inside alone(). k.news holds the findings that have another name now."""
    old = rows()
    before = ""
    for r in old:
        before = mark_of(before, r)
    row = {"n": len(old) + 1, "at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "by": by, "what": what, **more}
    with open(BOOK, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({**row, "mark": mark_of(before, row)}, ensure_ascii=False, sort_keys=False) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    was, k = story(old), story(old + [row])
    lay_out(k)
    k.news = {f["id"]: state(was.findings[f["id"]], was)[0] for f in k.findings.values() if f["id"] in was.findings and state(was.findings[f["id"]], was)[0] != state(f, k)[0]}
    return k


def lay_out(k):
    """The page that is read before the next round, whole or not at all."""
    with open(NOW + ".new", "w", encoding="utf-8") as fh:
        fh.write(the_page(k))
    os.replace(NOW + ".new", NOW)


def news(k, name=""):
    """What the finding is called now, and every other one that has changed its name with it."""
    for x in ([name] if name else []) + [x for x in k.news if x != name]:
        word, why = state(k.findings[x], k)[:2]
        print(f"{x} " + (f"was {A[k.news[x]]} and is {A[word]} now" if x in k.news else f"is {A[word]}") + f": {why}")
    return 0


def story(lines):
    """What all the lines say together."""
    k = types.SimpleNamespace(m={}, findings={}, questions={}, changes=[], bars=None, drawer=0, yes=0, lines=len(lines), last=lines[-1]["at"] if lines else "")
    for r in lines:
        if r["what"] == "bars":
            k.bars = r["bars"]
        elif r["what"] == "measured":
            k.m[r["id"]] = {**r, "wrong": ""}
            if r["about"]:
                k.findings[r["about"]]["on"].append(r["id"])
                k.findings[r["about"]]["word"] = "no" if k.findings[r["about"]]["word"] == "no" else ""
        elif r["what"] == "finding":
            k.findings[r["id"]] = {**r, "on": list(r["on"]), "into": "", "word": ""}
        elif r["what"] == "more":
            f = k.findings[r["id"]]
            new = [m for m in r["on"] if m not in f["on"]]
            f["on"] += new
            f["next"] = r["next"] or f["next"]
            f["word"] = "" if new and f["word"] != "no" else f["word"]      # a yes was about the evidence of that day; a no stays
        elif r["what"] == "join":
            f, g = k.findings[r["id"]], k.findings[r["into"]]
            new = [m for m in f["on"] if m not in g["on"]]
            f["into"] = r["into"]
            g["on"] += new
            g["word"] = "no" if "no" in (f["word"], g["word"]) else "" if new else g["word"]
        elif r["what"] == "wrong":
            k.m[r["id"]]["wrong"] = f"{r['words']} ({r['by']}, {r['at'][:10]})"
            for f in k.findings.values():
                if r["id"] in f["on"] and f["word"] == "yes":
                    f["word"] = ""
        elif r["what"] == "drawer":
            k.findings[r["id"]]["word"] = r["word"]
            k.drawer += 1
            k.yes += r["word"] == "yes"
        elif r["what"] == "change":
            k.changes.append(r)
        elif r["what"] == "ask":
            k.questions[r["id"]] = {**r, "state": "open", "taken_by": "", "since": "", "answer": ""}
        elif r["what"] == "take":
            k.questions[r["id"]].update(state="taken", taken_by=r["by"], since=r["at"])
        elif r["what"] == "answer":
            k.questions[r["id"]].update(state="answered", answer=r["on"])
    return k


# ---------- what one measurement says ----------
def net(m, k):
    """How much more than the yardstick, with the luck of choosing taken off; None when nobody has measured that luck."""
    if m["step"] != "tuned":
        return m["over"]
    shuffled = [s for s in k.m.values() if s["step"] == "shuffled" and not s["wrong"] and all(s[x] == m[x] for x in ("round", "kind", "idea", "period"))]
    return m["over"] - max(0.0, shuffled[-1]["over"]) if shuffled else None


def says(m, k):
    """(for, against, silent, few or out; and why), judged by the bars that were written first."""
    over = net(m, k)
    if m["wrong"]:
        return "out", "taken out: " + m["wrong"]
    if m["step"] not in COUNTS:
        return "out", "what the others are held against"
    if m["page"] == "no":
        return "out", "made without the page: it is only there to compare"
    if over is None:
        return "out", "a number in it was chosen by looking, and nobody has measured what the same choosing finds on shuffled cases"
    if m["cases"] < k.bars["cases"]:
        return "few", f"{m['cases']} cases, and it takes {k.bars['cases']} to say anything"
    if abs(over) < k.bars["sure"] * m["luck"]:
        return "silent", "no more than luck could make"
    return ("for", "it is there") if over > 0 else ("against", "clearly the opposite")


def apart(a, b, bars_=None):
    """Have these two looked at different cases: another kind, or other days? Kinds that move together are two witnesses only on other days."""
    (a1, a2), (b1, b2) = ends(a["period"]), ends(b["period"])
    return a2 < b1 or b2 < a1 or a["kind"] != b["kind"] and not (bars_ or {}).get("move_together")


def voices(f, k):
    """One measurement for each set of cases: the one with the most cases, and of two the later one. The same cases measured twice are one piece of evidence."""
    able = [k.m[x] for x in f["on"] if says(k.m[x], k)[0] in ("for", "against", "silent")]
    out = []
    for m in sorted(able, key=lambda m: (-m["cases"], -m["n"])):
        if all(apart(m, o, k.bars) for o in out):
            out.append(m)
    return sorted(out, key=lambda m: m["n"])


def together(some, k):
    """(how much more, how far luck moves it): all of them, and a sure one counts more than an unsure one."""
    weight = [1 / m["luck"] ** 2 for m in some]
    return sum(w * net(m, k) for w, m in zip(weight, some)) / sum(weight), 1 / math.sqrt(sum(weight))


# ---------- what they say together ----------
def state(f, k):
    """(its name, the reason, how much, how far luck moves it). Nobody can write this down; it is counted every time."""
    b = k.bars
    if f["into"]:
        return "joined", f"it says the same as {f['into']}", None, None
    some = voices(f, k)
    if not some:
        return "guess", "nothing that counts stands under it yet", None, None
    over, luck = together(some, k)
    against = [m["id"] for m in (k.m[x] for x in f["on"]) if says(m, k)[0] == "against"]
    if against:
        return "refuted", f"{', '.join(against)} {'says' if len(against) == 1 else 'say'} clearly the opposite", over, luck
    seen = [m for m in some if says(m, k)[0] == "for"]
    sets = f"{many(len(seen), 'set')} of cases ({', '.join(where(m, some) for m in seen)})"
    if len(some) >= b["looked"] and over + 2 * luck < b["worth"]:
        return "refuted", (f"looked for in {len(some)} sets of cases ({', '.join(where(m, some) for m in some)})" if over < b["sure"] * luck else f"it is there, seen in {sets}, but it is small")\
            + f": at the most {over + 2 * luck:+.2g}, and less than {b['worth']:g} is not worth having", over, luck
    if seen and over >= b["sure"] * luck:
        if len(seen) < b["separate"]:
            return "supported", f"seen in {sets}; it takes {b['separate']}", over, luck
        if not b["drawer"]:
            return "confirmed", f"seen in {sets}", over, luck
        if f["word"] == "yes":
            return "confirmed", f"seen in {sets}, and in the locked drawer", over, luck
        if f["word"] == "no":
            return "refuted", f"seen in {sets}, and the locked drawer does not show it", over, luck
        return "supported", f"seen in {sets}; now it waits for the locked drawer", over, luck
    if seen:
        return "guess", f"seen in {len(seen)} of {len(some)} sets of cases, and all of them together are no more than luck could make", over, luck
    return "guess", f"looked for in {many(len(some), 'set')} of cases, and not seen; up to {over + 2 * luck:+.2g} is still possible", over, luck


def waiting(f, k):
    """Is everything there but the word from the locked drawer?"""
    return state(f, k)[1].endswith("waits for the locked drawer")


def where(m, some):
    """The name of a set of cases: its kind, and its days too when the same kind is there twice."""
    return m["kind"] + (f" {m['period']}" if sum(o["kind"] == m["kind"] for o in some) > 1 else "")


def size(over, luck):
    return "" if over is None else f"{over:+.2f}, {abs(over) / luck:.1f} times luck"


def cut(text, n=230):
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + " ..."


# ---------- the page that is read before the next round ----------
def some_of(lines, word, none="- nothing yet"):
    return (lines[:LONG] + ([f"- and {len(lines) - LONG} more: python3 tools/known.py list {word}"] if len(lines) > LONG else [])) or [none]


def line_of(f, k):
    word, why, over, luck = state(f, k)
    more = f" Next: {f['next']}" if f["next"] and word in ("guess", "supported") else ""
    return f"- {f['id']} {cut(f['words'].rstrip('.'))}. " + (f"{size(over, luck)}: " if over is not None else "") + why + "." + cut(more, 200)


def best(k, p):
    """The best number of each kind, among those that do not stand under a refuted sentence, and what it has to beat."""
    called = [(state(f, k)[0], x) for f in k.findings.values() for x in f["on"]]
    fallen = {x for w, x in called if w == "refuted"} - {x for w, x in called if w in ("confirmed", "supported", "guess")}
    out, none, one = [], [], len({yardstick(p, kind) for kind in p["kinds"]}) == 1
    for kind in p["kinds"]:
        some = [m for m in k.m.values() if m["kind"] == kind and m["step"] in ("first", "tuned") and says(m, k)[0] == "for" and m["id"] not in fallen]
        m = max(some, key=lambda m: (net(m, k), -m["n"]), default=None)
        beat = "" if one else f". To beat: {yardstick(p, kind)}"
        if m:
            out.append(f"- {kind}: {m['idea']}{', ' + m['version'] if m['version'] else ''}: {size(net(m, k), m['luck'])} ({m['id']}){beat}")
        else:
            none.append(kind + beat)
    return ([f"To beat: {yardstick(p, p['kinds'][0])}"] if one else []) + out + ([f"- nothing that holds yet: {(', ' if one else '; ').join(none)}"] if none else [])


def expect(k):
    """Where the next one begins with its own guess: how it usually went."""
    judged = [(m, says(m, k)[0]) for m in k.m.values()]
    first = [(net(m, k), w) for m, w in judged if m["step"] == "first" and w in ("for", "against", "silent")]
    out = []
    if first:
        xs = [x for x, _ in first]
        out.append(f"- One idea has been tried as it was first thought, and brought {xs[0]:+.2f}" if len(xs) == 1 else f"- A new idea, as it was first thought, brought {sum(xs) / len(xs):+.2f} on average, between {min(xs):+.2f} and {max(xs):+.2f}. {sum(w == 'for' for _, w in first)} of {len(xs)} went that way by more than luck")
    gain = [net(m, k) - o["over"] for m, w in judged if m["step"] == "tuned" and w not in ("out", "few")
            for o in k.m.values() if o["step"] == "first" and not o["wrong"] and all(o[x] == m[x] for x in ("round", "kind", "idea", "period"))]
    if gain:
        out.append(f"- Choosing a number in it by looking added {sum(gain) / len(gain):+.2f} on average ({many(len(gain), 'time')}), after taking off what the same choosing finds in shuffled cases")
    if k.drawer:
        out.append(f"- The locked drawer was asked {many(k.drawer, 'time')} and said yes {many(k.yes, 'time')}")
    tries = sum(w in ("for", "against", "silent") for _, w in judged)
    if tries:
        one = 0.5 * math.erfc(k.bars["sure"] / math.sqrt(2))
        out.append(f"- {many(tries, 'number')} so far. If there were nothing at all to find, luck would still have lifted one of them over the bar in {100 * (1 - (1 - one) ** tries):.0f} of 100 projects like this one")
    return out


def helped(k):
    """Kinds of changes, and what they did: [(name, how often, how often it was better, the mean gain)]"""
    by = {}
    for c in k.changes:
        a, b = k.m[c["before"]], k.m[c["after"]]
        if "out" not in (says(a, k)[0], says(b, k)[0]):
            by.setdefault(c["name"], []).append(net(b, k) - net(a, k))
    return sorted((name, len(g), sum(x > 0 for x in g), sum(g) / len(g)) for name, g in by.items())


def the_page(k):
    p = page()
    group = {w: [f for f in k.findings.values() if state(f, k)[0] == w] for w in WORDS} if k.bars else {w: [] for w in WORDS}
    open_ = sorted((q for q in k.questions.values() if q["state"] != "answered"), key=lambda q: (q["state"] == "taken", q["n"]))
    seen = {m["round"] for m in k.m.values() if m["page"] == "yes"}
    counted = sum(m["page"] == "yes" for m in k.m.values())
    out = [f"# What is known: {p['about']}", "",
           f"Made by tools/known.py from {many(counted, 'measurement')} in {many(len(seen), 'round')}" + (f", the last one on {k.last[:10]} (line {k.lines} of the book)" if k.last else "")
           + ". Nobody writes here by hand.", f"Every number is how much more than the yardstick, in {p['counts']}. Read all of it before you choose what to try next.", "",
           "## Build on this: confirmed"] + some_of([line_of(f, k) for f in group["confirmed"]], "confirmed")
    out += ["", "## On the way: supported"] + some_of([line_of(f, k) for f in group["supported"]], "supported")
    out += ["", "## Guesses, each with the test that would decide it"] + some_of([line_of(f, k) for f in group["guess"]], "guess")
    out += ["", "## Not again, unless you can say what is new: refuted"] + some_of([line_of(f, k) for f in group["refuted"]], "refuted")
    if k.bars:
        out += ["", "## The best so far"] + best(k, p)
        out += ["", "## What to expect, before you say how sure you are"] + (expect(k) or ["- nobody can know yet: say so"])
        moves = helped(k)
        out += ["", "## Changes, and whether they helped"] + ([f"- {name}: {many(n, 'time')}, better {many(b, 'time')}, {g:+.2f} on average"
                                                             + (". Once is no rule" if n == 1 else "") for name, n, b, g in moves] or ["- none yet"])
    out += ["", "## Open questions"] + ([f"- {q['id']} {cut(q['words'])}" + (f" (about {q['about']})" if q["about"] else "") + f" What would decide it: {cut(q['test'], 200)}"
                                         + (f". {q['taken_by']} is at it since {q['since'][:10]}" if q["state"] == "taken" else "") for q in open_[:LONG]] or ["- none"])
    lost = homeless(k)
    if lost:
        out += ["", f"Under no sentence yet: {', '.join(m['id'] for m in lost)}. What came to nothing belongs into the book as well."]
    return "\n".join(out) + "\n"


def homeless(k):
    """Measurements that no finding stands on: the ones that somebody might have liked to forget."""
    used = {x for f in k.findings.values() for x in f["on"]}
    return [m for m in k.m.values() if m["id"] not in used and says(m, k)[0] != "out"]


# ---------- the commands ----------
def who(by):
    if not NAME.fullmatch(by or ""):
        stop("who says so? --by <you>, one word")
    return by


def told(text, what, longest=400):
    text = " ".join((text or "").split())
    if not text:
        stop(f"{what} is missing")
    if len(text) > longest:
        stop(f"{what} is {len(text)} letters long. More than {longest} is more than one sentence")
    return text


def ids(text, k, must=True):
    """The measurements named in "M3,M5", each one there and able to count."""
    out = [x for x in re.split(r"[ ,]+", text or "") if x]
    if must and not out:
        stop("on what does it stand? --on M3,M5: a sentence without a measurement is an opinion")
    for x in out:
        if x not in k.m:
            stop(f"there is no measurement {x}")
        word, why = says(k.m[x], k)
        if word == "out":
            stop(f"nothing can stand on {x}: {why}")
    return list(dict.fromkeys(out))


def the(k, name, kind="findings"):
    out = getattr(k, kind).get(name)
    if not out:
        stop(f"there is no {name}")
    if kind == "findings" and out["into"]:
        stop(f"{name} was joined into {out['into']}. Go on there")
    return out


def not_by_the_same(by, some, k, what):
    own = [x for x in some if k.m[x]["by"].lower() == by.lower()]
    if own:
        stop(f"{by} has measured {', '.join(own)}. {what}")


def figures(path):
    """Every number that stands in a file."""
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read(20_000_000)
    except UnicodeDecodeError:
        stop("from has to be a file that can be read as text: a printed result, a table with commas")
    return [float(x.replace(",", "")) for x in FIGURE.findall(text)] + [float(y) for x in FIGURE.findall(text) if "," in x for y in re.findall(r"[-+]?\d+(?:\.\d+)?", x)]


def lost(m, there):
    """Those of the three numbers of a measurement that do not stand in its file as they stand in the book."""
    return [f"{x}={m[x]}" for x in ("over", "luck", "cases") if not any(abs(y - float(m[x])) <= 0.5 / 10 ** len(str(m[x]).partition(".")[2]) + 1e-9 for y in there)]


def stamp(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def bars_as_written(k, p):
    """What stands on the owner's page now, and was something else when it was written into the book; "" when nothing is."""
    now, then = sealed(p), k.bars or sealed(p)
    if now != then:
        what = "; ".join(f"{x} was {then.get(x)!r} and is {now.get(x)!r}" for x in now if now.get(x) != then.get(x))
        return f"the bars in docs/KNOWN.toml were changed after the first try ({what}). Put them back, or the owner says why: python3 tools/known.py bars \"<why>\" --by <owner>"
    for m in k.m.values():
        if m["kind"] not in p["kinds"]:
            return f"{m['id']} is about {m['kind']}, and docs/KNOWN.toml has no such kind any more"
        if m["against"] != yardstick(p, m["kind"]):
            return f"{m['id']} was held against \"{m['against']}\", and docs/KNOWN.toml says \"{yardstick(p, m['kind'])}\" for {m['kind']} now. Another yardstick is another kind"
    return ""


def measured(words, by, now):
    p, got = page(), {}
    for w in words:
        key, eq, value = w.partition("=")
        if key not in FIELDS or not eq or key in got:
            stop(f"{w!r}: write <name>=<value>, each name once. The names are {', '.join(FIELDS)}")
        got[key] = " ".join(value.split())
    step = got.get("step", "")
    if step not in STEPS:
        stop(f"step is one of {', '.join(STEPS)}")
    if step == "yardstick":
        got.setdefault("idea", "yardstick")
    missing = [x for x in ("round", "kind", "idea", "over", "luck", "cases", "from") if not got.get(x)]
    if missing:
        stop(f"{', '.join(missing)} {'is' if len(missing) == 1 else 'are'} missing")
    if got["kind"] not in p["kinds"]:
        stop(f"{got['kind']} is not one of the kinds on the owner's page: {', '.join(p['kinds'])}. A new kind is a line there, not a word here")
    for x in ("round", "idea"):
        if not NAME.fullmatch(got[x]):
            stop(f"{x} is a name of one word")
    if not re.fullmatch(r"[-+]?\d+(\.\d+)?", got["over"]) or not re.fullmatch(r"\d+(\.\d+)?", got["luck"]) or not float(got["luck"]):
        stop("over is a number like 8.1 or -0.4. luck is a number above 0: without it nobody can say whether 8.1 is a lot")
    if not re.fullmatch(r"\d+", got["cases"]) or not int(got["cases"]):
        stop("cases is a whole number")
    period, practice = got.get("period") or p["practice"], ends(p["practice"])
    if not ends(period):
        stop("period is two days: 2026-01-01..2026-03-31")
    if ends(period)[0] < practice[0] or ends(period)[1] > practice[1]:
        stop(f"{period} reaches into the locked drawer. Everybody may look at {p['practice']}. What lies outside is asked once, for a word and not for a number: python3 tools/known.py drawer")
    if got.get("page", "yes") not in ("yes", "no"):
        stop("page is yes or no: did the one who tried have ops/known/NOW.md on the table?")
    source = os.path.realpath(os.path.join(LAB, got["from"]))
    if not source.startswith(LAB + os.sep) or not os.path.isfile(source):
        stop(f"there is no file {got['from']} in this project. A number comes from a file that others can open")
    if len(got.get("version", "")) > 80:
        stop("version is a few words: from 4 mm on")
    gone = lost(got, figures(source))
    if gone:
        stop(f"{gone[0]} is not in {got['from']}. The number has to stand there as it stands here")
    with alone():
        k = story(rows())
        wrong = bars_as_written(k, p)
        if wrong:
            stop(wrong)
        row = {"id": f"M{len(k.m) + 1}", **{x: got.get(x, "") for x in ("step", "round", "kind", "idea", "version")}, "over": float(got["over"]), "luck": float(got["luck"]),
               "cases": int(got["cases"]), "period": period, "page": got.get("page", "yes"), "from": os.path.relpath(source, LAB), "stamp": stamp(source), "against": yardstick(p, got["kind"]), "about": ""}
        same = [m["id"] for m in k.m.values() if not m["wrong"] and all(m[x] == row[x] for x in ("step", "round", "kind", "idea", "version", "period", "page"))]
        if same:
            stop(f"{same[0]} is this measurement already. If it was wrong: python3 tools/known.py wrong {same[0]} \"<why>\" --by {by}")
        if got.get("about"):
            f = the(k, got["about"])
            if step not in COUNTS or row["page"] == "no":
                stop(f"a finding does not stand on this: {'the page was not there' if row['page'] == 'no' else step + ' is what the others are held against'}")
            row["about"] = f["id"]
        if not k.bars:
            write(now, by, "bars", bars=sealed(p), words="before the first number")
        k = write(now, by, "measured", **row)
    m = k.m[row["id"]]
    word, why = says(m, k)
    print(f"{m['id']}  {m['idea']}, {m['kind']}, {step}: {size(net(m, k) if net(m, k) is not None else m['over'], m['luck'])}, {m['cases']} cases. {why[0].upper() + why[1:]}")
    return news(k, row["about"])


def finding(words, on, next_, by, now):
    with alone():
        k = story(rows())
        some = ids(on, k)
        not_by_the_same(by, some, k, "Whoever tried does not say what it means: somebody else reads the numbers and writes the sentence")
        words = told(words, "the sentence")
        same = [f["id"] for f in k.findings.values() if f["words"].lower().strip(" .") == words.lower().strip(" .")]
        if same:
            stop(f"{same[0]} says this already. Put the new number there: python3 tools/known.py more {same[0]} --on {','.join(some)} --by {by}")
        k = write(now, by, "finding", id=f"F{len(k.findings) + 1}", words=words, on=some, next=told(next_, "--next") if next_ else "")
    return news(k, list(k.findings)[-1])


def more(name, on, next_, by, now):
    with alone():
        k = story(rows())
        f, some = the(k, name), ids(on, k, must=not next_)
        not_by_the_same(by, some, k, "Whoever tried does not say what it means")
        k = write(now, by, "more", id=f["id"], on=some, next=told(next_, "--next") if next_ else "")
    return news(k, name)


def join(name, into, by, now):
    with alone():
        k = story(rows())
        if name == into:
            stop("these are the same one")
        the(k, name), the(k, into)
        k = write(now, by, "join", id=name, into=into)
    del k.news[name]
    print(f"{name} is joined into {into}")
    return news(k, into)


def is_wrong(name, words, by, now):
    with alone():
        k = story(rows())
        if the(k, name, "m")["wrong"]:
            stop(f"{name} is out already")
        k = write(now, by, "wrong", id=name, words=told(words, "what is wrong with it"))
    print(f"{name} counts no longer. It stays in the book, with the reason")
    return news(k)


def change(name, before, after, by, now):
    with alone():
        k = story(rows())
        a, b = ids(before, k), ids(after, k)
        if len(a) != 1 or len(b) != 1 or a == b:
            stop("--before M4 --after M5: one measurement each")
        m, n = k.m[a[0]], k.m[b[0]]
        if apart(m, n):
            stop(f"{a[0]} and {b[0]} looked at different cases, so the difference is not the change")
        name = told(name, "the kind of change", 60)
        if any((c["name"], c["after"]) == (name, b[0]) for c in k.changes):
            stop(f"{name} with {b[0]} is in the book already")
        k = write(now, by, "change", name=name, before=a[0], after=b[0])
    _, times, better, gain = next(x for x in helped(k) if x[0] == name)
    print(f"{name}: {net(n, k) - net(m, k):+.2f} this time. So far {many(times, 'time')}, better {many(better, 'time')}, {gain:+.2f} on average")
    return 0


def question(what, name, by, now, **more_):
    with alone():
        k = story(rows())
        if what == "ask":
            if more_["about"]:
                the(k, more_["about"])
            name = f"Q{len(k.questions) + 1}"
            write(now, by, "ask", id=name, words=told(more_["words"], "the question"), about=more_["about"], test=told(more_["test"], "--test \"<what would decide it>\""))
            print(f"{name} is open")
            return 0
        q = the(k, name, "questions")
        if q["state"] == "answered":
            stop(f"{name} has its answer: {q['answer']}")
        if what == "take":
            if q["state"] == "taken":
                stop(f"{q['taken_by']} is at it since {q['since'][:10]}")
            write(now, by, "take", id=name)
            print(f"{name} is yours: {q['test']}")
        else:
            on = ids(more_["on"], k)
            write(now, by, "answer", id=name, on=",".join(on))
            print(f"{name} is answered by {', '.join(on)}")
    return 0


def drawer(name, word, by, now):
    with alone():
        k = story(rows())
        f = the(k, name)
        if word not in ("yes", "no"):
            stop("one word, yes or no. A number from the drawer would be in everybody's head the next time")
        if not k.bars["drawer"]:
            stop("the owner's page has no drawer")
        if not waiting(f, k):
            stop(f"{name} is not that far: {state(f, k)[1]}. The drawer is opened when everything else is there, because every look uses it up")
        if by.lower() in {k.m[x]["by"].lower() for x in f["on"]} | {f["by"].lower()}:
            stop(f"{by} has worked on {name}. Somebody who has not opens the drawer")
        k = write(now, by, "drawer", id=name, word=word)
    return news(k, name)


def bars(words, by, now):
    p = page()
    with alone():
        k = story(rows())
        if not k.bars or k.bars == sealed(p):
            stop("the bars are as they were written: there is nothing to say")
        k = write(now, by, "bars", bars=sealed(p), words=told(words, "why"))
    print("From now on the new bars count. The old ones stay in the book, with your reason")
    return news(k)


def one_line(m, k):
    x = net(m, k)
    return f"{m['id']:<5}{m['idea']}, {m['kind']}, {m['step']}{', ' + m['version'] if m['version'] else ''}: {size(m['over'] if x is None else x, m['luck'])}, {m['cases']} cases, {m['round']}, by {m['by']}, from {m['from']}"


def show(name):
    lines = rows()
    k = story(lines)
    if name in k.m:
        m = k.m[name]
        print(one_line(m, k) + f"\n     {says(m, k)[0]}: {says(m, k)[1]}\n     days {m['period']}. Under: {', '.join(f['id'] for f in k.findings.values() if name in f['on']) or 'no sentence'}")
        return 0
    if name in k.questions:
        q = k.questions[name]
        print(f"{name} {q['words']}\n     what would decide it: {q['test']}\n     {q['state']}" + (f" by {q['answer']}" if q["answer"] else "") + (f", {q['taken_by']} since {q['since'][:10]}" if q["state"] == "taken" else ""))
        return 0
    f = k.findings.get(name) or stop(f"there is no {name}")
    word, why, over, luck = state(f, k)
    print(f"{name} {f['words']}\n     {word}: {why}" + (f"\n     all together {size(over, luck)}" if over is not None else "") + (f"\n     next: {f['next']}" if f["next"] else ""))
    counted = {m["id"] for m in voices(f, k)}
    for x in f["on"]:
        w, reason = says(k.m[x], k)
        same = "" if x in counted or w in ("few", "out") else (". The same days as " if k.bars.get("move_together") else ". The same cases as ") + next(o for o in counted if not apart(k.m[o], k.m[x], k.bars)) + ", so it is counted once"
        print("  " + one_line(k.m[x], k) + f"\n       {w}: {reason}{same}")
    last, told_ = "", []
    for i, r in enumerate(lines, 1):                                   # the same story again, line by line: when did it get another name?
        then = story(lines[:i])
        if name in then.findings:
            s = state(then.findings[name], then)[0]
            if s != last:
                told_.append(f"{r['at'][:10]} {s}")
            last = s
    print("  " + ", then ".join(told_))
    return 0


def listed(word):
    k = story(rows())
    if word not in WORDS:
        stop(f"list what? One of {', '.join(WORDS)}")
    some = [line_of(f, k) for f in k.findings.values() if state(f, k)[0] == word]
    print("\n".join(some) or f"nothing is {word}")
    return 0


def compare():
    """Is the page of any use? The best number of each round, with the page and without, and how often luck alone deals it out like this."""
    k, best_of = story(rows()), {}
    for m in k.m.values():
        x = net(m, k)
        if m["step"] in ("first", "tuned") and not m["wrong"] and x is not None and m["cases"] >= k.bars["cases"]:
            best_of[(m["round"], m["page"])] = max(x, best_of.get((m["round"], m["page"]), -math.inf))
    had, had_not = ([x for (_, page_), x in best_of.items() if page_ == w] for w in ("yes", "no"))
    print(f"with the page:    {len(had)} rounds, the best number of a round is {sum(had) / len(had):+.2f} on average" if had else "with the page:    no round yet")
    print(f"without the page: {len(had_not)} rounds, {sum(had_not) / len(had_not):+.2f}" if had_not else "without the page: no round yet")
    if len(had) < 3 or len(had_not) < 3:
        print("Nothing can be said yet: it takes three rounds of each, and better ten")
        return 0
    every, n, gap = had + had_not, len(had), sum(had) / len(had) - sum(had_not) / len(had_not)

    def as_large(chosen):
        a = sum(every[i] for i in chosen)
        return a / n - (sum(every) - a) / (len(every) - n) >= gap - 1e-12
    if math.comb(len(every), n) <= DEALS:
        hits = [as_large(c) for c in itertools.combinations(range(len(every)), n)]
    else:
        dice = random.Random(1)
        hits = [as_large(dice.sample(range(len(every)), n)) for _ in range(20000)]
    share = 100 * sum(hits) / len(hits)
    print(f"The page is {gap:+.2f} ahead. Dealt out by luck, the rounds would fall like this or better in {share:.0f} of 100 deals: " + ("the page helps" if share <= 5 else "that proves nothing yet" if gap > 0 else "nobody has shown that it helps"))
    return 0


def check(now):
    """What the clock asks every morning. FAIL is a case for somebody, WAITS and NOTE are not."""
    p = page(empty=not os.path.isfile(BOOK))
    if not p:
        print("PASS  known: nothing is asked here yet (docs/KNOWN.toml), and nothing is in the book")
        return 0
    with alone():
        k = story(rows())
        again = os.path.isfile(NOW) and read(NOW) != the_page(k)
        if again:
            lay_out(k)
    bad = [bars_as_written(k, p)] if bars_as_written(k, p) else []
    bad += [f"{m['id']} ({m['idea']}, {m['kind']}) stands under no sentence since {m['at'][:10]}. What came to nothing is an answer too: finding, more or join"
            for m in homeless(k) if (now - at(m["at"])).total_seconds() > A_DAY * 86400]
    notes = ["NOTE  ops/known/NOW.md was not what the book says, or docs/KNOWN.toml has new words. The page has been made again"] if again else []
    for m in k.m.values():
        path = os.path.join(LAB, m["from"])
        if not m["wrong"] and not os.path.isfile(path):
            notes.append(f"NOTE  {m['from']} is gone, so nobody can look at {m['id']} again")
        elif not m["wrong"] and stamp(path) != m["stamp"] and lost(m, figures(path)):
            bad.append(f"{m['id']} stands on {m['from']}. That file was changed afterwards, and {lost(m, figures(path))[0]} is no longer in it. Measure it again, or: python3 tools/known.py wrong {m['id']} \"<why>\"")
    bad += [f"{q['id']} was taken by {q['taken_by']} on {q['since'][:10]} and has no answer" for q in k.questions.values() if q["state"] == "taken" and (now - at(q["since"])).total_seconds() > A_WEEK * 86400]
    waits = [f"{f['id']} waits for the locked drawer: is it there too, by the rule \"{k.bars['drawer']}\"?" for f in k.findings.values() if waiting(f, k)]
    waits += [f"{m['id']} was chosen by looking. It counts when the same choosing is measured on shuffled cases" for m in k.m.values() if m["step"] == "tuned" and not m["wrong"] and net(m, k) is None]
    print("\n".join(["FAIL  " + b for b in bad] + ["WAITS " + w for w in waits] + notes
                    + ([] if bad else [f"PASS  known: {many(len(k.m), 'measurement')} under {many(len(k.findings), 'sentence')}, none was changed, and none was left out"])))
    return 1 if bad else 0


def many(n, what):
    return f"{n} {what}{'' if n == 1 else 's'}"


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def at(text):
    return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def option(a, name):
    if name in a[:-1]:
        i = a.index(name)
        value = a[i + 1]
        del a[i:i + 2]
        return value
    return ""


def main(argv):
    a = list(argv)
    by, now, on, next_, into, before, after, about, test = (option(a, x) for x in ("--by", "--now", "--on", "--next", "--into", "--before", "--after", "--about", "--test"))
    if now and not page(empty=True).get("play"):
        stop("--now is for a play only: the owner's page has to say play = true. In a real project the clock on the wall counts")
    now = at(now) if now else datetime.datetime.now(UTC).replace(microsecond=0)
    what, rest = (a[0] if a else ""), a[1:]
    n = len(rest)
    if not a:
        print(the_page(story(rows())), end="")
        return 0
    if what == "measured" and n:
        return measured(rest, who(by), now)
    if (what, n) == ("finding", 1):
        return finding(rest[0], on, next_, who(by), now)
    if (what, n) == ("more", 1):
        return more(rest[0], on, next_, who(by), now)
    if (what, n) == ("join", 1) and into:
        return join(rest[0], into, who(by), now)
    if (what, n) == ("wrong", 2):
        return is_wrong(rest[0], rest[1], who(by), now)
    if (what, n) == ("change", 1):
        return change(rest[0], before, after, who(by), now)
    if (what, n) == ("ask", 1):
        return question("ask", "", who(by), now, words=rest[0], about=about, test=test)
    if what in ("take", "answer") and n == 1:
        return question(what, rest[0], who(by), now, on=on)
    if (what, n) == ("show", 1):
        return show(rest[0])
    if (what, n) == ("list", 1):
        return listed(rest[0])
    if (what, n) == ("compare", 0):
        return compare()
    if (what, n) == ("drawer", 2):
        return drawer(rest[0], rest[1], who(by), now)
    if (what, n) == ("bars", 1):
        return bars(rest[0], who(by), now)
    if (what, n) == ("check", 0):
        try:
            return check(now)
        except SystemExit as e:                                      # the book or the owner's page cannot be read: a case for somebody, like the others
            print("FAIL  " + str(e.code).removeprefix("known: "))
            return 1
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
