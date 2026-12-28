#!/usr/bin/env python3
"""Where does it come from? One card for every source, and no file without a card.

usage: python3 tools/origin.py check                          has every file from outside a card, is every card whole, and does every name still mean the same?
       python3 tools/origin.py of <file>                      the card of a file, and of the names in it
       python3 tools/origin.py may <file or source> <what>    may we do that with it? study, ai, act, results, show, sell, train. exit 0: yes
       python3 tools/origin.py day <day> [<table>=<file>]     is this day from one source, and does the second source agree? exit 75: one is not here yet
       python3 tools/origin.py day <first day> <last day>     the same for many days: only what is not right
       python3 tools/origin.py names --by <you>               the owner: this is the list of names. From now on nobody is taken off it
why: book chapter 27. An agent sees only what somebody has written down, and it believes what it is handed. So five questions are answered before a file
gets in: who has written it down, is it complete, when was each number known, what are you allowed to do with it, what happens when it ends. The page is
docs/ORIGIN.toml, and only the owner changes it: an agent proposes a card, a person has read what is allowed.
The card travels with the file: whoever opens it gets the card beside the first number (tools/with_answer.py does that after every command).
A day has one source. The second one is there to disagree, never to fill a hole: "day" names each line that is not from the first.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
import csv
import datetime
import functools
import glob
import gzip
import os
import re
import sys
import time
import tomllib

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
PAGE = "docs/ORIGIN.toml"
SEALED = "ops/origin/NAMES.tsv"           # only this program writes there
SHOWN = "ops/origin/shown"
LOOK_IN = ["data/incoming/**", "data/tables/**"]
USES = {"study": "look at it and calculate with it", "ai": "let an AI read it", "act": "let a program act on it, with a trade or an order",
        "results": "show others what we have worked out from it", "show": "show others the thing itself", "sell": "put it into something that costs money",
        "train": "train a model with it"}
ASKS = {"holds": "What is in it?", "written_by": "Who has written it down?", "complete": "Is it complete, and how would you notice if it were not?",
        "known_since": "When was each number known?", "after": "What happens when it ends?"}
NOTHING = re.compile(r"(?i)\W*(unknown|various|various sources|several sources|none|n/?a|tbd|todo|see (the )?website)?\W*")
WORDS = {"": {"look_in", "tell_me", "read_again", "source", "table", "made", "names", "was", "series", "settled"},
         "source": {*ASKS, "files", "ends", "may", "says", "read_on", "columns"}, "table": {"name", "files", "from", "beside", "key", "value", "add_up", "may_differ"},
         "made": {"files", "from"}, "names": {"written", "why", "list", "gone"}, "was": {"name", "from", "is", "was"},
         "series": {"file", "name", "when", "value", "times", "days", "listed"}, "settled": {"day", "why"}}
MUST = {"table": ("name", "files", "from", "key", "value"), "made": ("files", "from"), "was": ("name", "from", "is", "was"), "series": ("file", "name", "when", "value"),
        "settled": ("day", "why"), "names": ("written", "list")}
DAY = r"\d{4}-?\d\d-?\d\d"
NOT_YET = 75
SAME = 1e-6                               # a number that was written with fewer digits is still the same number
FEW = 5                                   # so many examples are shown
LARGE = 20_000_000                        # letters: a longer file is not looked through for names
AGAIN = 2 * 3600                          # seconds after which a card is shown once more in the same session: the pile has grown since


# ---------- the page ----------
def many(n, what):
    return f"{n} {what}" + ("" if n == 1 else "s")


def as_list(x):
    return x if isinstance(x, list) else [x]


def as_day(x):
    """A day from the page, from a file's name or from a table; None when it is none."""
    if isinstance(x, datetime.date):
        return x.date() if isinstance(x, datetime.datetime) else x
    m = re.match(r"\s*(\d{4})-?(\d\d)-?(\d\d)", str(x))
    try:
        return datetime.date(*map(int, m.groups())) if m else None
    except ValueError:
        return None


def load():
    """(the page, what is wrong with it)"""
    path = os.path.join(LAB, PAGE)
    page = {}
    if os.path.isfile(path):
        with open(path, "rb") as fh:
            try:
                page = tomllib.load(fh)
            except ValueError as e:
                return {}, [f"{PAGE} cannot be read: {e}"]
    wrong = [f"nobody knows the word {k}" for k in sorted(set(page) - WORDS[""])]
    parts = [("source", f"source.{n}", c) for n, c in page.get("source", {}).items()] + ([("names", "names", page["names"])] if "names" in page else [])
    parts += [(kind, f"{kind} {i}", c) for kind in ("table", "made", "was", "series", "settled") for i, c in enumerate(as_list(page.get(kind, [])), 1)]
    for kind, where, c in parts:
        if not isinstance(c, dict):
            wrong.append(f"{where} is a block of its own")
            continue
        wrong += [f"{where}: nobody knows the word {k}" for k in sorted(set(c) - WORDS[kind])]
        wrong += [f"{where}: {k} is missing" for k in MUST.get(kind, ()) if k not in c]
        wrong += [f"{where}: there is no source called {s}" for k in ("from", "beside") if kind in ("table", "made") for s in as_list(c.get(k, [])) if s not in page.get("source", {})]
        wrong += [f"{where}: {k} is a day, such as 2027-01-31" for k in ("written", "read_on", "day", *(["from"] if kind == "was" else [])) if k in c and not as_day(c[k])]
        wrong += [f"{where}: a table has one source. Put the second one under beside"] if kind == "table" and isinstance(c.get("from"), list) else []
        wrong += [f"{where}: may is one line for each use: " + ", ".join(USES)] if kind == "source" and not isinstance(c.get("may", {}), dict) else []
    return page, wrong


@functools.lru_cache(maxsize=None)
def shape(pattern):
    """A pattern of the page as a regular expression: {day} is a date, * stays inside a folder, ** goes through all of them."""
    out, days = "", 0
    for part in re.split(r"(\{day\}|\*\*/|\*\*|\*)", os.path.normpath(os.path.expanduser(pattern))):
        if part == "{day}":
            out += f"(?P<day>{DAY})" if not days else DAY
            days += 1
        else:
            out += {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*"}.get(part, re.escape(part))
    return re.compile(out)


def inside(path):
    """The path as the page writes it: from the project's folder, or whole when it lies outside."""
    whole = os.path.normpath(os.path.join(LAB, os.path.expanduser(path)))
    return os.path.relpath(whole, LAB) if whole.startswith(LAB + os.sep) else whole


def belongs(path, patterns):
    """The match of the first pattern that this path fits, or None."""
    return next((m for p in as_list(patterns) if (m := shape(p).fullmatch(path))), None)


def sources_of(page, path):
    """Whose is it? The sources of a file: one when it came from outside, those it was made from otherwise, none when nobody has said so."""
    direct = [n for n, c in page.get("source", {}).items() if belongs(path, c.get("files", []))]
    made = [s for c in as_list(page.get("table", [])) + as_list(page.get("made", [])) if belongs(path, c["files"]) for s in as_list(c["from"])]
    return direct or list(dict.fromkeys(made))


def from_outside(page):
    """Every file in the places where things come in."""
    out = set()
    for pattern in page.get("look_in", LOOK_IN):
        for p in glob.iglob(os.path.join(LAB, os.path.expanduser(pattern)), recursive=True):
            if os.path.isfile(p) and os.path.basename(p) != "README.md":
                out.add(inside(p))
    return sorted(out)


# ---------- the cards ----------
def refused(answer):
    """Is this answer to "may we?" a no? Everything is one that does not begin with yes: nobody has looked."""
    return not re.match(r"(?i)yes\b", str(answer))


def gaps(name, c, today, tell_me, read_again, newest):
    """[(NO or mind, what is wrong with this card)]"""
    out = [("NO", f"{ask} ({k})") for k, ask in ASKS.items() if NOTHING.fullmatch(str(c.get(k, "")))]
    out += [("NO", "Which files are from here? (files)")] if not c.get("files") else []
    if not c.get("may"):
        out.append(("NO", f"What may we do with it? Nobody has said yes or no to anything yet: {', '.join(USES)} (may)"))
    else:
        out += [("NO", f"May we {USES[u]}? Yes or no, and then the condition, if there is one (may.{u})") for u in USES if not re.match(r"(?i)(yes|no)\b", str(c["may"].get(u, "")))]
    out += [("NO", f"may has a word that nobody knows: {u}") for u in sorted(set(c.get("may", {})) - set(USES))]
    if NOTHING.fullmatch(str(c.get("says", ""))):
        out.append(("NO", "Where does it say what we may do, and in which words? (says)"))
    if "read_on" not in c:
        out.append(("NO", "waits for you: nobody has read what we may do with it (read_on)"))
    elif (today - as_day(c["read_on"])).days > read_again:
        out.append(("mind", f"you read what we may do with it on {as_day(c['read_on'])}. Such words change: read them again"))
    if NOTHING.fullmatch(str(c.get("ends", ""))):
        out.append(("NO", "When does it end? A day, or in words who says that it does not (ends)"))
    ends = as_day(c.get("ends", ""))
    if ends and newest and newest > ends:
        out.append(("NO", f"it ended on {ends}, and there is a file of {newest}"))
    elif ends and today > ends:
        out.append(("mind", f"it ended on {ends}: {c.get('after', '')}"))
    elif ends and (ends - today).days <= tell_me:
        out.append(("mind", f"it ends in {(ends - today).days} days, on {ends}: {c.get('after', '')}"))
    return out


def allowed(c):
    """What we may do and what we may not, in one line each."""
    said = {u: str(c.get("may", {}).get(u, "?")) for u in USES}
    yes = [USES[u] + (f" ({more})" if (more := re.sub(r"(?i)^yes\W*", "", a)) else "") for u, a in said.items() if not refused(a)]
    no = [USES[u] for u, a in said.items() if refused(a)]
    return "; ".join(yes) or "nothing", "; ".join(no) or "nothing is forbidden"


def stands_in(path):
    """A question that can be asked of a file: does this name stand in it? Yes to everything when it is packed, or too large to look."""
    whole = os.path.join(LAB, path)
    if not os.path.isfile(whole) or os.path.getsize(whole) > LARGE or path.endswith((".gz", ".parquet", ".zip", ".zst")):
        return lambda name: True
    with open(whole, "rb") as fh:
        text = fh.read()
    return lambda name: name.encode() in text


def about_names(page, path):
    """What an agent has to know about the names in this file."""
    names, out, there = page.get("names"), [], stands_in(path)
    if names and any(there(n) for n in names["list"]):
        out.append(f"{len(names['list'])} names, written down on {as_day(names['written'])}. Who was gone before that day is not among them, so the time before looks better than it was")
        out += [f"{n}: gone since {as_day(d) or d}. It stays on the list" for n, d in names.get("gone", {}).items()]
    return out + [f"{w['name']}: since {as_day(w['from'])} it is {w['is']}. Before that day it was {w['was']}" for w in as_list(page.get("was", [])) if there(w["name"])]


def of(page, path):
    path = inside(path)
    found = sources_of(page, path)
    if not found:
        print(f"NO CARD: nobody has said where {path} comes from. Do not use it. A card is a block in {PAGE}, and the owner writes it")
        return 1
    direct = any(belongs(path, page["source"][s].get("files", [])) for s in found)
    print(f"{path} {'comes from' if direct else 'is made from'}: {', '.join(found)}")
    for s in found:
        c = page["source"][s]
        yes, no = allowed(c)
        print(f"  {s}")
        for label, words in (("holds", c.get("holds", "?")), ("written by", c.get("written_by", "?")), ("complete?", c.get("complete", "?")),
                             ("known since", c.get("known_since", "?")), ("we may", yes), ("we may NOT", no), ("it ends", f"{c.get('ends', '?')}: {c.get('after', '?')}")):
            print(f"    {label:<13}{words}")
    for line in about_names(page, path):
        print(f"  the names      {line}")
    return 0


def may(page, what, use):
    if use not in USES:
        print("origin: may we ... " + ", ".join(f"{u} ({w})" for u, w in USES.items()), file=sys.stderr)
        return 2
    found = [what] if what in page.get("source", {}) else sources_of(page, inside(what))
    if not found:
        print(f"NO: nobody has said where {what} comes from")
        return 1
    bad = 0
    for s in found:
        c = page["source"][s]
        answer = c.get("may", {}).get(use, "?") if "read_on" in c else "?"
        bad += refused(answer)
        why = str(answer) if answer != "?" else "nobody has looked. The owner has to read it first"
        print(f"{'NO ' if refused(answer) else 'yes'} {s}: {USES[use]}? {why}")
        if "read_on" in c and c.get("says"):
            print(f"      {c['says']}  (read on {as_day(c['read_on'])})")
    return 1 if bad else 0


# ---------- tables ----------
def rows(path, wanted):
    """The lines of a table as dictionaries: csv, tsv, both also packed, and parquet when polars is installed, of which only the wanted columns are read."""
    if path.endswith(".parquet"):
        try:
            import polars  # noqa: PLC0415
        except ImportError:
            raise ValueError("a parquet file, and polars is not installed") from None
        return polars.read_parquet(path, columns=[n for n in dict.fromkeys(wanted) if n in polars.read_parquet_schema(path)]).to_dicts()
    with (gzip.open if path.endswith(".gz") else open)(path, "rt", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t" if ".tsv" in os.path.basename(path) else ","))


def number(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def equal(a, b, within=SAME):
    x, y = number(a), number(b)
    return str(a).strip() == str(b).strip() if x is None or y is None else abs(x - y) <= within * max(abs(x), abs(y))


def lines(paths, t, columns, add_up):
    """{key: values} of one day of one source or table, and the keys that stand there twice."""
    out, twice = {}, []
    names = {k: columns.get(k, k) for k in [*t["key"], *t["value"]]}
    for path in paths:
        for r in rows(path, names.values()):
            lost = [n for n in names.values() if n not in r]
            if lost:
                raise ValueError(f"{inside(path)} has no column {', '.join(lost)}. Is it called something else there? Say so under columns, on the source's card")
            key, value = tuple(str(r[names[k]]).strip() for k in t["key"]), [r[names[v]] for v in t["value"]]
            if key in out and add_up:
                value = [(number(a) or 0) + (number(b) or 0) for a, b in zip(out[key], value)]
            elif key in out:
                twice.append(key)
            out[key] = value
    return out, twice


def files_of(pattern, day):
    """The files of one day, however the date is written in their names."""
    found = {p for p in as_list(pattern) for form in (day.isoformat(), day.strftime("%Y%m%d")) for p in glob.glob(os.path.join(LAB, os.path.expanduser(p.replace("{day}", form))), recursive=True)}
    return sorted(p for p in found if os.path.isfile(p))


def tell(lines_, label):
    """A few of them, and how many more there are."""
    for line in lines_[:FEW]:
        print(f"        {line}")
    if len(lines_) > FEW:
        print(f"        and {len(lines_) - FEW} more {label}")


def one_day(page, day, instead, say=print):
    """0 when every table of this day is from its one source and the second one agrees. say(): where the lines go on which everything is right."""
    tables = [t for t in as_list(page.get("table", [])) if not instead or t["name"] in instead]
    if not tables:
        print(f"origin: {PAGE} has no [[table]] " + (f"called {', '.join(instead)}" if instead else "yet: nobody has said what a day is made of"), file=sys.stderr)
        return 2
    bad, late = 0, 0
    settled = {as_day(s["day"]): s["why"] for s in as_list(page.get("settled", []))}
    for t in tables:
        cards, first, second = page["source"], t["from"], t.get("beside")
        got, missing = {}, []
        for s in filter(None, (first, second)):
            here = files_of(cards[s].get("files", []), day)
            missing += [] if here else [s]
            got[s], twice = lines(here, t, cards[s].get("columns", {}), t.get("add_up", False))
            if twice:
                bad += 1
                print(f"  NO  {t['name']}, {day}: {len(twice)} lines of {s} have the same {' and '.join(t['key'])} as another one. Are they to be added up? add_up = true")
        if missing:
            late += 1
            print(f"  not yet  {t['name']}, {day}: nothing from {' and '.join(missing)}")
            continue
        made = [instead[t["name"]]] if instead else files_of(t["files"], day)
        if made:
            mine, twice = lines(made, t, {}, False)
            other = got.get(second, {})
            strange = [k for k, v in mine.items() if k not in got[first] or not all(equal(a, b) for a, b in zip(v, got[first][k]))]
            theirs = [k for k in strange if k in other and all(equal(a, b) for a, b in zip(mine[k], other[k]))]
            left = [k for k in got[first] if k not in mine]
            bad += bool(strange or left or twice)
            if strange:
                print(f"  NO  {t['name']}, {day}: {len(strange)} of {len(mine)} lines are not from {first}" + (f". In {second} {len(theirs)} stand like this: a mixed day" if theirs else ""))
                tell([f"{' '.join(k)}: {' '.join(map(str, mine[k]))} in the table, {' '.join(map(str, got[first].get(k, ['nothing'])))} in {first}" for k in strange], "of them")
            if left or twice:
                print(f"  NO  {t['name']}, {day}: " + " and ".join(x for x in (f"{len(left)} lines of {first} are not in the table" if left else "", f"{len(twice)} lines stand in it twice" if twice else "") if x))
            if not (strange or left or twice):
                say(f"  yes {t['name']}, {day}: all {len(mine)} lines are from {first}")
        else:
            say(f"  -   {t['name']}, {day}: the table is not made yet")
        if second:
            both = [k for k in got[first] if k in got[second]]
            apart = [k for k in both if not all(equal(a, b, t.get("may_differ", 0) / 100 + SAME) for a, b in zip(got[first][k], got[second][k]))]
            alone = [(k, first) for k in got[first] if k not in got[second]] + [(k, second) for k in got[second] if k not in got[first]]
            if not apart and not alone:
                say(f"  yes {t['name']}, {day}: {first} and {second} agree on all {len(both)} lines")
                continue
            bad += day not in settled
            print(f"  {'yes' if day in settled else 'NO '} {t['name']}, {day}: {first} and {second} do not agree" + (f". Settled: {settled[day]}" if day in settled else ". The day waits until somebody has found out why. Nobody takes the average"))
            tell([f"{' '.join(k)}: {' '.join(map(str, got[first][k]))} in {first}, {' '.join(map(str, got[second][k]))} in {second}" for k in apart]
                 + [f"{' '.join(k)}: only in {s}" for k, s in alone], "lines")
    return 1 if bad else NOT_YET if late else 0


def days(page, a):
    """One day, or every day from the first to the last."""
    first, last = as_day(a[0]), as_day(a[1]) if len(a) == 2 and "=" not in a[1] else None
    if not first or (len(a) > 1 and not last and not all("=" in x for x in a[1:])):
        print(f"origin: {a[0] if not first else a[1]} is no day. Write it like this: 2027-01-31", file=sys.stderr)
        return 2
    if not last:
        return one_day(page, first, dict(x.split("=", 1) for x in a[1:]))
    codes = [one_day(page, first + datetime.timedelta(days=i), {}, lambda _: None) for i in range((last - first).days + 1)]
    print(f"{codes.count(0)} of {len(codes)} days are right")
    return max(codes, key=(0, NOT_YET, 1, 2).index, default=2)


# ---------- the names ----------
def sealed():
    """[(name, the day on which its list was written)] of everybody who has ever stood on the list."""
    path = os.path.join(LAB, SEALED)
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return {r["name"]: r["written"] for r in csv.DictReader(fh, delimiter="\t")}


def seal(page, by):
    if os.environ.get("SANDBOX_RUNTIME") or not by.strip():
        print("origin: the owner seals the list of names, and nobody else", file=sys.stderr)
        return 2
    if "names" not in page:
        print(f"origin: {PAGE} has no [names] yet", file=sys.stderr)
        return 2
    new = [n for n in page["names"]["list"] if n not in sealed()]
    path = os.path.join(LAB, SEALED)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    first = not os.path.isfile(path)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(("utc\tname\twritten\tby\n" if first else "") + "".join(
            f"{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%dT%H:%M:%SZ}\t{n}\t{as_day(page['names']['written'])}\t{' '.join(by.split())}\n" for n in new))
    print(f"{len(new)} names are sealed, {len(sealed())} in all. Nobody is taken off again: a name that is gone gets its day under gone")
    return 0


def look_at_names(page):
    """[(NO or mind, what)] about the list of names and about names that may stand for something else now."""
    out, names = [], page.get("names")
    if names:
        old = sealed()
        out += [("NO", f"{n} stood on the list of {day} and stands there no more. Nobody is taken off: write the day on which it ended under gone") for n, day in old.items() if n not in names["list"]]
        new = [n for n in names["list"] if n not in old]
        out += [("mind", f"{len(new)} names are not sealed yet ({', '.join(new[:FEW])}{' ...' if len(new) > FEW else ''}): python3 tools/origin.py names --by <you>")] if new else []
        out += [("NO", f"gone names somebody who never stood on the list: {n}") for n in names.get("gone", {}) if n not in names["list"]]
    was = [(w["name"], as_day(w["from"])) for w in as_list(page.get("was", []))]
    for s in as_list(page.get("series", [])):
        by_name, begins, listed = {}, None, names if s.get("listed") else None
        for path in sorted(glob.glob(os.path.join(LAB, os.path.expanduser(s["file"])), recursive=True)):
            for r in rows(path, (s["name"], s["when"], s["value"])):
                day, value = as_day(r.get(s["when"], "")), number(r.get(s["value"]))
                if s["name"] not in r or day is None:
                    raise ValueError(f"{inside(path)}: the columns {s['name']}, {s['when']} and {s['value']} are not all there")
                begins = min(filter(None, (begins, day)))
                if value is not None:
                    by_name.setdefault(r[s["name"]], []).append((day, value))
        last = max((d for lines_ in by_name.values() for d, _ in lines_), default=None)
        for n, lines_ in by_name.items():
            lines_.sort(key=lambda x: x[0])
            for (d0, v0), (d1, v1) in zip(lines_, lines_[1:]):
                told = any(n == name and d0 < day <= d1 for name, day in was)
                much = v1 / v0 if v0 and v1 and v0 * v1 > 0 else 1
                if not told and max(much, 1 / much) >= s.get("times", 3):
                    out.append(("NO", f"{n}: {v0:g} on {d0} and {v1:g} on {d1}, {much:.3g} times as much. Does the name still mean the same? No [[was]] says so"))
                elif not told and (d1 - d0).days > s.get("days", 10):
                    out.append(("NO", f"{n}: nothing between {d0} and {d1}. Is it still the same one? No [[was]] says so"))
            if listed and n not in listed["list"]:
                out.append(("NO", f"{n} stands in {s['file']}, and not on the list of names"))
            elif listed and n not in listed.get("gone", {}) and (last - lines_[-1][0]).days > s.get("days", 10):
                out.append(("NO", f"{n}: the last line is of {lines_[-1][0]}. Is it gone? Then it stays on the list, with its day under gone"))
        if listed and begins and as_day(listed["written"]) > begins:
            out.append(("mind", f"the list of names is of {as_day(listed['written'])}, and {s['file']} begins on {begins}. Who was gone before the list was written is not in it"))
    return out


# ---------- the whole house ----------
def check(page):
    today, bad, per = datetime.datetime.now(datetime.timezone.utc).date(), 0, {}
    outside = from_outside(page)
    for p in outside:
        for s in sources_of(page, p) or [None]:
            per.setdefault(s, []).append(p)
    nobody = per.pop(None, [])
    for s, c in page.get("source", {}).items():
        dates = sorted(filter(None, (as_day(m["day"]) if (m := belongs(p, c.get("files", []))) and "day" in m.groupdict() and m["day"] else None for p in per.get(s, []))))
        found = gaps(s, c, today, page.get("tell_me", 30), page.get("read_again", 365), dates[-1] if dates else None)
        no = sum(kind == "NO" for kind, _ in found)
        bad += no
        have = many(len(per[s]), "file") + (f", {dates[0]} to {dates[-1]}" if dates else "") if s in per else "no file of it is here"
        print(f"  {'NO ' if no else 'yes'} {s}: {have}")
        for kind, words in found:
            print(f"        {kind if kind == 'mind' else '-'} {words}")
    two = [p for p in outside if sum(belongs(p, c.get("files", [])) is not None for c in page.get("source", {}).values()) > 1]
    if nobody:
        bad += len(nobody)
        print(f"  NO  {many(len(nobody), 'file')} without a card: nobody has said where it comes from")
        tell(nobody, "files")
    if two:
        bad += len(two)
        print(f"  NO  {many(len(two), 'file')} with two cards")
        tell(two, "files")
    for kind, words in look_at_names(page):
        bad += kind == "NO"
        print(f"  {'NO ' if kind == 'NO' else 'mind'} {words}")
    if not page.get("source") and not outside:
        print(f"nothing has come in from outside yet. The first thing that does needs a card: {PAGE}")
        return 0
    print(f"PASS: {many(len(page['source']), 'source')}, {many(len(outside), 'file')}, and every one has its card" if not bad else f"{many(bad, 'answer')} missing")
    return 1 if bad else 0


# ---------- beside the first number ----------
def travels(call):
    """For the hook after an agent's command (tools/with_answer.py): the card of every source whose file it has just opened, once in a session."""
    page, wrong = load()
    if wrong or not page.get("source"):
        return []
    given, here = call.get("tool_input") or {}, call.get("cwd") or LAB
    words = [str(given.get(k) or "") for k in ("file_path", "path")] + re.findall(r"[\w.~*/-]*[./][\w.~*/-]*", str(given.get("command") or ""))
    out, seen = [], set()
    path = os.path.join(LAB, SHOWN, re.sub(r"\W", "_", f"{call.get('session_id', 'x')}_{call.get('agent_id') or ''}") + ".txt")
    if os.path.isfile(path) and time.time() - os.path.getmtime(path) < AGAIN:
        with open(path, encoding="utf-8") as fh:
            seen = set(fh.read().split("\n"))
    old = set(seen)
    for w in filter(None, words):
        whole = os.path.join(here, os.path.expanduser(w))
        file = inside(next(iter(sorted(glob.glob(whole))), whole) if "*" in w else whole)
        found = sources_of(page, file) if os.path.isfile(os.path.join(LAB, file)) else []
        for s in found:
            if s not in seen:
                c = page["source"][s]
                out.append(f"- {file} comes from {s}. Complete? {c.get('complete', '?')}. Known since: {c.get('known_since', '?')}. We may NOT: {allowed(c)[1]}. "
                           f"The whole card: python3 tools/origin.py of {file}")
                seen.add(s)
        for line in about_names(page, file) if found else []:
            if line not in seen:
                out.append(f"- {line}")
                seen.add(line)
        if not found and os.path.isfile(os.path.join(LAB, file)) and belongs(file, page.get("look_in", LOOK_IN)) and file not in seen:
            out.append(f"- {file} has no card: nobody has said where it comes from. Do not use a number out of it, and say so in your report")
            seen.add(file)
    if seen != old:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(sorted(seen)))
    return out


def main(a):
    page, wrong = load()
    if wrong:
        print("\n".join(f"origin: {w}" for w in wrong), file=sys.stderr)
        return 2
    try:
        if a == ["check"]:
            return check(page)
        if a[:1] == ["of"] and len(a) == 2:
            return of(page, a[1])
        if a[:1] == ["may"] and len(a) == 3:
            return may(page, a[1], a[2])
        if a[:1] == ["day"] and len(a) > 1:
            return days(page, a[1:])
        if a[:2] == ["names", "--by"] and len(a) == 3:
            return seal(page, a[2])
    except (ValueError, OSError) as e:
        print(f"origin: {e}", file=sys.stderr)
        return 2
    print(__doc__.split("why:")[0].strip())
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
