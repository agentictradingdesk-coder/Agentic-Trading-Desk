#!/usr/bin/env python3
"""A call: something that is still to come, written down beforehand with a number that says how sure, and looked up by a program.

usage: python3 tools/calls.py                          every question: who has made calls, and are they better than the mug?
       python3 tools/calls.py card <question> <day> [--by <you>]        the card before you fill it in: the question without a soft
                                                       place, what the mug says, and how often it came true when you were this sure
       python3 tools/calls.py say <question> <day> <1 to 99> ["<why>"] --by <you>      how sure you are that the answer is yes
       python3 tools/calls.py say <question> <day> <low>..<high> ["<why>"] --by <you>  where the question asks for a size
       python3 tools/calls.py say <question> <day> mug --by <you>       "I know no more than the mug": a full answer
       python3 tools/calls.py look                     looks up everything whose time has come (a clock starts it every hour)
       python3 tools/calls.py list <who>               when it said 70, how often did it come? And the score beside the mug's
       python3 tools/calls.py check                    looks up what is due as well; exit 1 when an old line was changed, or when an answer
                                                       cannot be found
why: book chapter 35. After the fact everybody has a reason why the call was good. So the owner says beforehand what is asked, what
counts when it is equal, and which program looks it up (docs/CALLS.toml); the call is written down before it is decided and is never
changed; and every single one is looked up, not only those that somebody would hang on the wall. The mug says how often a thing like
this usually happens, from all the days before; who makes a call has to beat it. The score is the distance between what was said and
what came, multiplied by itself: 0 is perfect, 0.25 is what "50" gets every day, and nobody can gain anything by boasting or by being modest.
A question may be about a day, or about a case of any name (each = "case"): a parcel, a release, a patient. Whoever makes no call on a
day is counted too: nobody can pick the easy days and keep quiet about it.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
import collections
import contextlib
import csv
import datetime
import fcntl
import hashlib
import math
import os
import re
import subprocess
import sys
import tomllib

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
PAGE = os.path.join(LAB, "docs", "CALLS.toml")
HOME = os.path.join(LAB, "ops", "calls")
CALLS, ANSWERS, LOCK = (os.path.join(HOME, x) for x in ("CALLS.tsv", "ANSWERS.tsv", "lock"))
HEAD = {CALLS: ["n", "when", "by", "question", "case", "said", "mug", "mug_from", "why", "mark"],
        ANSWERS: ["n", "when", "question", "case", "answer", "note", "mark"]}
UTC, DAY = datetime.timezone.utc, datetime.timedelta(days=1)
NOT_YET = 75                       # what a look-up program ends with when nobody can know it yet
ENOUGH = 30                        # with fewer calls than this, nothing is said about anybody
WIDE_ENOUGH = 10                   # so many answers the mug needs before it can say how far a size usually goes
MINUTES = 5                        # so long a look-up program may take
IN_A_ROW = 3                       # after so many failures one after the other, the rest of a question waits for the next round
WHEN = re.compile(r"([01]\d|2[0-3]):([0-5]\d)( the day before| the day after)?")
CASE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
DEFAULTS = {"each": "day", "kind": "yes or no", "if_equal": "", "from": "", "say_before": "", "known_at": "", "earlier": "", "sure": 80, "patience_hours": 48}
KNOWN = {"name", "asks", "look_up", *DEFAULTS}


def stop(why):
    sys.exit("calls: " + why)


# ---------- small things ----------
def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def at(text):
    return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def is_day(text):
    try:
        return datetime.date.fromisoformat(text).isoformat() == text
    except ValueError:
        return False


def moment(q, key, day):
    """The moment of a day that a line like "22:00 the day before" means, in UTC."""
    m = WHEN.fullmatch(q[key])
    d = datetime.datetime.fromisoformat(day).replace(tzinfo=UTC) + {" the day before": -DAY, " the day after": DAY}.get(m[3], 0 * DAY)
    return d.replace(hour=int(m[1]), minute=int(m[2]))


def neat(x):
    return f"{x:,.4g}" if abs(x) < 10000 else f"{x:,.0f}"


def number(text):
    try:
        x = float(text)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def mean(xs):
    return sum(xs) / len(xs)


# ---------- the owner's page ----------
def problems(q):
    """What is wrong with one question of the page; an empty list when it can be asked."""
    out = [f"no line {k!r} is known here" for k in q if k not in KNOWN] + [f"{k!r} is missing" for k in ("name", "asks", "look_up") if not q.get(k)]
    if out:
        return out
    c = {**DEFAULTS, **q}
    if not re.fullmatch(r"[a-z][a-z0-9_]*", str(c["name"])):
        out.append("a name is written in small letters, digits and _")
    if c["each"] not in ("day", "case"):
        out.append('each is "day" or "case"')
    if c["kind"] not in ("yes or no", "size"):
        out.append('kind is "yes or no" or "size"')
    if c["kind"] == "yes or no" and not c["if_equal"]:
        out.append("if_equal is missing: what counts when it falls exactly on the line? Without it the answer can be argued about")
    if not (isinstance(c["look_up"], list) and all(isinstance(x, str) for x in c["look_up"])) or not any("{" + c["each"] + "}" in x for x in c["look_up"]):
        out.append("look_up is a list of words, and one of them holds {" + str(c["each"]) + "}")
    if "{" + str(c["each"]) + "}" not in c["asks"]:
        out.append("asks has to hold {" + str(c["each"]) + "}: which one is meant?")
    if not (isinstance(c["sure"], int) and 50 <= c["sure"] <= 99):
        out.append("sure is a number from 50 to 99")
    if c["each"] == "day":
        out += [f"{k} is a time like \"22:00\", \"22:00 the day before\" or \"00:10 the day after\", in UTC" for k in ("say_before", "known_at") if not WHEN.fullmatch(str(c[k]))]
        if not is_day(str(c["from"])):
            out.append('from is the first day that is looked up, like "2027-03-01"')
        if not out and moment(c, "known_at", "2027-01-01") < moment(c, "say_before", "2027-01-01"):
            out.append("known_at comes before say_before: whoever waits until then knows the answer")
    return out


def page():
    if not os.path.isfile(PAGE):
        stop("docs/CALLS.toml is not there. It names the questions, and only the owner writes it")
    try:
        with open(PAGE, "rb") as fh:
            return tomllib.load(fh)
    except ValueError as e:
        stop(f"docs/CALLS.toml cannot be read: {e}")


def questions():
    out, told = {}, page()
    odd = [k for k in told if k not in ("question", "play")]
    if odd:
        stop(f"docs/CALLS.toml: nothing here knows {odd[0]!r}. Each question begins with a line [[question]]")
    for q in told.get("question", []):
        wrong = problems(q) + (["there are two of this name"] if q.get("name") in out else [])
        if wrong:
            stop(f"docs/CALLS.toml, question {q.get('name', '?')}: " + "; ".join(wrong))
        out[q["name"]] = {**DEFAULTS, **q}
    return out


def the_question(name, every):
    return every.get(name) or stop(f"there is no question {name}. " + (f"There are: {', '.join(every)}" if every else "docs/CALLS.toml has none yet"))


# ---------- the two books: only new lines, and each one carries a mark made from the one before ----------
def sign(before, cells):
    return hashlib.sha256((before + "\t" + "\t".join(cells)).encode()).hexdigest()[:16]


def lines(book):
    if not os.path.isfile(book):
        return []
    with open(book, encoding="utf-8", errors="replace", newline="") as fh:
        return [x.split("\t") for x in fh.read().split("\n")[1:] if x]


def rows(book):
    return [dict(zip(HEAD[book], cells)) for cells in lines(book) if len(cells) == len(HEAD[book])]


def broken(book):
    """The number of the first line that is not as it was written, or ""."""
    before = ""
    for i, cells in enumerate(lines(book), 1):
        if len(cells) != len(HEAD[book]) or cells[0] != str(i) or cells[-1] != sign(before, cells[:-1]):
            return str(i)
        before = cells[-1]
    return ""


@contextlib.contextmanager
def alone():
    os.makedirs(HOME, exist_ok=True)
    with open(LOCK, "a", encoding="utf-8") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        yield


def write(book, *cells):
    """One new line at the end of a book. Call it only inside alone()."""
    if broken(book):
        stop(f"{os.path.relpath(book, LAB)}: line {broken(book)} is not as it was written, so nothing is added to it. Get the file back from git")
    old = lines(book)
    cells = [str(len(old) + 1)] + [" ".join(str(c).encode("utf-8", "replace").decode().split()) for c in cells]
    with open(book, "a", encoding="utf-8") as fh:
        fh.write(("" if os.path.getsize(book) else "\t".join(HEAD[book]) + "\n") + "\t".join(cells + [sign(old[-1][-1] if old else "", cells)]) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


# ---------- what came ----------
def look_up(q, case):
    """(the answer, a note): yes, no, a number or void; "" when nobody can know it yet; None when the program failed."""
    values = {"{python}": sys.executable, "{" + q["each"] + "}": case}
    words = []
    for w in q["look_up"]:
        for k, v in values.items():
            w = w.replace(k, v)
        words.append(w)
    try:
        r = subprocess.run(words, cwd=LAB, capture_output=True, text=True, errors="replace", timeout=MINUTES * 60, stdin=subprocess.DEVNULL, check=False)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, str(e)
    said = [x.strip() for x in (r.stdout if r.returncode == 0 else r.stdout + r.stderr).splitlines() if x.strip()]
    last = said[-1] if said else ""
    if r.returncode == NOT_YET:
        return "", last
    if r.returncode:
        return None, last or f"it ended with {r.returncode}"
    word, _, note = last.partition(":")
    if word.lower() in ("yes", "no") and q["kind"] == "yes or no" or word.lower() == "void":
        return word.lower(), note.strip()
    x = number(word)
    if q["kind"] == "size" and x is not None:
        return repr(x), note.strip()
    return None, f"its last line has to be {'yes, no' if q['kind'] == 'yes or no' else 'a number'} or void, and it is {last[:80]!r}"


def due(q, now, calls, answered):
    """The cases whose time has come and that have no answer yet."""
    if q["each"] == "case":
        return sorted({c["case"] for c in calls if c["question"] == q["name"]} - set(answered))
    out, d = [], datetime.date.fromisoformat(q["from"])
    while moment(q, "known_at", d.isoformat()) <= now:
        if d.isoformat() not in answered:
            out.append(d.isoformat())
        d += DAY
    return out


def answers():
    out = collections.defaultdict(dict)
    for r in rows(ANSWERS):
        out[r["question"]][r["case"]] = r["answer"]
    return out


def look(now, quiet=False):
    """Look up everything whose time has come. The answers that cannot be found: [(question, case, why, late?)]"""
    calls, found, new, open_ = rows(CALLS), answers(), 0, []
    for q in questions().values():
        waiting, in_a_row = due(q, now, calls, found[q["name"]]), 0
        for i, case in enumerate(waiting):
            if in_a_row == IN_A_ROW:
                open_.append((q["name"], case, f"not tried, because {IN_A_ROW} before it failed; {len(waiting) - i} wait for the next round"))
                break
            answer, note = look_up(q, case)
            in_a_row = in_a_row + 1 if answer is None else 0
            if answer:
                with alone():
                    if case not in answers()[q["name"]]:          # another one may have been quicker
                        write(ANSWERS, iso(now), q["name"], case, answer, note)
                        new += 1
                continue
            since = moment(q, "known_at", case) if q["each"] == "day" else min(at(c["when"]) for c in calls if (c["question"], c["case"]) == (q["name"], case))
            late = q["each"] == "day" and now - since > datetime.timedelta(hours=q["patience_hours"])
            if answer is None or late:
                open_.append((q["name"], case, note if answer is None else f"there is still no answer after {q['patience_hours']} hours" + (f": {note}" if note else "")))
    if not quiet:
        print(f"looked up: {new} new answer{'' if new == 1 else 's'}" + "".join(f"\nFAIL  {name} {case}: {why}" for name, case, why in open_))
    return open_


# ---------- the mug ----------
def before(q, case, found):
    """Every answer that was there before this one, oldest first; what the mug is made of."""
    old = {}
    if q["earlier"]:
        path = os.path.join(LAB, q["earlier"])
        if not os.path.isfile(path):
            stop(f"{q['name']}: {q['earlier']} is not there")
        with open(path, encoding="utf-8", newline="") as fh:
            old = {r[0].strip(): r[1].strip().lower() for r in csv.reader(fh) if len(r) > 1}
    old.update(found.get(q["name"], {}))
    keep = [a for c, a in sorted(old.items()) if c != case and (q["each"] == "case" or is_day(c) and c < case)]
    return [a for a in keep if a in ("yes", "no")] if q["kind"] == "yes or no" else [number(a) for a in keep if number(a) is not None]


def cut(xs, share):
    """The number below which this share of them lies."""
    xs, place = sorted(xs), share * (len(xs) - 1)
    low = math.floor(place)
    return xs[low] + (xs[min(low + 1, len(xs) - 1)] - xs[low]) * (place - low)


def mug(q, case, found):
    """(what the mug says, how many answers it knows, in words). One is added on each side, so it never says 0 or 100 after three days."""
    old = before(q, case, found)
    each = q["each"]
    if q["kind"] == "yes or no":
        yes = old.count("yes")
        says = max(1, min(99, round(100 * (yes + 1) / (len(old) + 2))))
        return str(says), len(old), f"{says} in 100 (yes for {yes:,} of {len(old):,} {each}s before)" if old else f"50 in 100 (nothing is known yet: this would be the first {each})"
    if len(old) < WIDE_ENOUGH:
        return "", len(old), f"nothing yet: it needs {WIDE_ENOUGH} answers, and there are {len(old)}"
    a = (100 - q["sure"]) / 200
    low, high = cut(old, a), cut(old, 1 - a)
    return f"{low:.6g}..{high:.6g}", len(old), f"{neat(low)} to {neat(high)} (between these lay {q['sure']} in 100 of the {len(old):,} {each}s before)"


# ---------- the score ----------
def loss(q, said, answer):
    """How far away it was: 0 is perfect. For a size: the width, and a lot more for every step that the answer lies outside."""
    if q["kind"] == "yes or no":
        return (int(said) / 100 - (answer == "yes")) ** 2
    low, high = map(float, said.split(".."))
    x, a = float(answer), (100 - q["sure"]) / 100
    return high - low + 2 / a * (max(0.0, low - x) + max(0.0, x - high))


def settled(q, calls, found):
    """[(the call, its answer)] of every call that has been looked up."""
    return [(c, found[q["name"]][c["case"]]) for c in calls if c["question"] == q["name"] and found[q["name"]].get(c["case"], "void") != "void"]


def against_the_mug(q, pairs):
    """(own score, the mug's on the same cases, how much of 100 it is better, what may be said about it)"""
    both = [(loss(q, c["said"], a), loss(q, c["mug"], a)) for c, a in pairs if c["mug"]]
    if not both:
        return (mean([loss(q, c["said"], a) for c, a in pairs]) if pairs else 0.0), None, 0.0, "there was no mug to beat yet"
    own, its = mean([x for x, _ in both]), mean([y for _, y in both])
    gain = [y - x for x, y in both]
    by = 100 * (its - own) / its if its else 0.0
    if len(both) < ENOUGH:
        return own, its, by, f"nothing can be said before {ENOUGH} calls"
    g = mean(gain)
    luck = math.sqrt(sum((x - g) ** 2 for x in gain) / (len(gain) - 1) / len(gain))
    if abs(g) <= 2 * luck:
        return own, its, by, "no more than luck could make" if any(gain) else "the same as the mug"
    return own, its, by, "better than the mug" if g > 0 else "worse than the mug"


def by_luck(came, n, said):
    """How often would it come so seldom, or so often, if what was said were true? Counted, not estimated: with ten calls no rule of thumb holds."""
    def one(k):
        return math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * math.log(said) + (n - k) * math.log(1 - said))
    return min(1.0, 2 * min(sum(one(k) for k in range(came + 1)), sum(one(k) for k in range(came, n + 1))))


def when_it_said(q, pairs):
    """[(what was said, on average), how often it came, how many times, what that means]: the monthly list."""
    bins = collections.defaultdict(list)
    for c, a in pairs:
        said = int(c["said"])
        bins[min(9, max(1, round(said / 10)))].append((said / 100, a == "yes"))
    out = []
    for _, xs in sorted(bins.items()):
        said, came = mean([s for s, _ in xs]), mean([y for _, y in xs])
        word = "too few to say" if len(xs) < 10 else "it fits" if by_luck(sum(y for _, y in xs), len(xs), said) > 0.05 else ("too sure" if abs(came - 0.5) < abs(said - 0.5) or (came - 0.5) * (said - 0.5) < 0 else "not sure enough")
        out.append((100 * said, 100 * came, len(xs), word))
    return out


# ---------- the commands ----------
def named(q, case):
    """Is this the name of a day, or of a case?"""
    if q["each"] == "day" and not is_day(case):
        stop(f"{case} is not a day. A day looks like this: 2027-03-01")
    if q["each"] == "case" and not CASE.fullmatch(case):
        stop("the name of a case is one word: letters, digits, - _ .")


def silent(q, own, found):
    """On how many days that were looked up, since the first call of this one, did it say nothing? (how many, of how many)"""
    if q["each"] != "day" or not own:
        return 0, 0
    said = {c["case"] for c in own}
    since = [d for d in found[q["name"]] if d >= min(said)]
    return sum(d not in said for d in since), len(since)


def card(name, case, by, now):
    q = the_question(name, questions())
    named(q, case)
    found = answers()
    out = [("Question", q["asks"].replace("{" + q["each"] + "}", case))]
    out += [("If it is equal", q["if_equal"])] if q["if_equal"] else []
    out += [("The mug", mug(q, case, found)[2])]
    if q["each"] == "day":
        out += [("Say it before", moment(q, "say_before", case).strftime("%Y-%m-%d %H:%M UTC")), ("Looked up by", "a program, after " + moment(q, "known_at", case).strftime("%Y-%m-%d %H:%M UTC"))]
    else:
        out += [("Looked up by", "a program, as soon as it can be known")]
    if by:
        pairs = settled(q, [c for c in rows(CALLS) if c["by"] == by], found)
        if q["kind"] == "size":
            inside = [loss(q, c["said"], a) <= float(c["said"].split("..")[1]) - float(c["said"].split("..")[0]) for c, a in pairs]
            own = [f"{sum(inside)} of your {len(inside)} answers lay inside; {q['sure']} in 100 should"] if inside else []
        else:
            own = [f"when you said about {s:.0f}, it came {c:.0f} times in 100 ({n} calls): {w}" for s, c, n, w in when_it_said(q, pairs)]
        out += [("Your own list" if i == 0 else "", x) for i, x in enumerate(own or ["empty: none of your calls has been looked up yet"])]
    form = "<1 to 99>" if q["kind"] == "yes or no" else f"<low>..<high>, so that it lies inside {q['sure']} times in 100"
    out += [("To hand it in", f"python3 tools/calls.py say {name} {case} {form} --by {by or '<you>'}"), ("", 'or the word mug in place of the number: "I know no more than the mug"')]
    print("\n".join(f"{a:<16}{b}" for a, b in out))
    return 0


def say(name, case, said, why, by, now):
    q = the_question(name, questions())
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", by or ""):
        stop("who says so? --by <you>, one word")
    named(q, case)
    if q["each"] == "day" and now >= moment(q, "say_before", case):
        stop(f"too late: a call for {case} had to be there before {moment(q, 'say_before', case):%Y-%m-%d %H:%M} UTC")
    found = answers()
    already = found[name].get(case) or look_up(q, case)[0]
    if already:
        stop(f"it is decided: the answer for {case} can be looked up already, so this would not be a call")
    its, known, _ = mug(q, case, found)
    if said == "mug":
        if not its:
            stop("the mug has nothing to say yet: it needs more answers")
        value, why = its, "the mug"
    elif q["kind"] == "yes or no":
        m = re.fullmatch(r"(\d{1,3})%?", said)
        if not m:
            stop(f"how sure? A number from 1 to 99, and not {said!r}: how many times in 100 would the answer be yes?")
        if not 1 <= int(m[1]) <= 99:
            stop("0 and 100 are for things that have happened already. The surest call is 1 or 99")
        value = str(int(m[1]))
    else:
        ends = [number(x) for x in said.split("..")]
        if len(ends) != 2 or None in ends or ends[0] > ends[1]:
            stop(f"a size needs its width: <low>..<high>, and not {said!r}. It should lie inside {q['sure']} times in 100")
        value = f"{ends[0]!r}..{ends[1]!r}"
    with alone():
        mine = [c for c in rows(CALLS) if (c["by"], c["question"], c["case"]) == (by, name, case)]
        if mine:
            stop(f"{by} has said {mine[0]['said']} for {case} already. A call is never changed")
        write(CALLS, iso(now), by, name, case, value, its, known, why)
    print(f"written down: {by} says {value + (' in 100' if q['kind'] == 'yes or no' else '')} for {name} {case}" + (f"; the mug says {its}" if its else ""))
    return 0


def overview(now):
    every, calls, found = questions(), rows(CALLS), answers()
    if not every:
        print("docs/CALLS.toml has no question yet. Begin with one that somebody asks every day")
    for name, q in every.items():
        known = [a for a in found[name].values() if a != "void"]
        print(f"{name}: {q['asks']}")
        print("  " + (f"yes for {known.count('yes')} of {len(known)} {q['each']}s looked up" if q["kind"] == "yes or no" else f"{len(known)} {q['each']}s looked up")
              + (f", {len(found[name]) - len(known)} could not be answered" if len(found[name]) > len(known) else ""))
        for who in sorted({c["by"] for c in calls if c["question"] == name}):
            own = [c for c in calls if (c["question"], c["by"]) == (name, who)]
            pairs = settled(q, own, found)
            open_ = sum(c["case"] not in found[name] for c in own)
            quiet, since = silent(q, own, found)
            more = (f"; it said nothing on {quiet} of {since} days" if quiet else "") + (f"; {open_} open" if open_ else "")
            if pairs:
                mine, its, by, word = against_the_mug(q, pairs)
                score = f"score {mine:.3f}" + (f", the mug {its:.3f}" if its is not None else "") if q["kind"] == "yes or no" else f"score {neat(mine)}" + (f", the mug {neat(its)}" if its is not None else "")
                print(f"  {who:<12} {len(pairs):>4} calls  {score}: {word}" + (f" ({abs(by):.0f} in 100)" if word.endswith("than the mug") else "") + more)
            else:
                print(f"  {who:<12}    0 calls looked up{more}")
    return 0


def the_list(who):
    every, calls, found = questions(), [c for c in rows(CALLS) if c["by"] == who], answers()
    if not calls:
        stop(f"{who} has made no call yet")
    for name, q in every.items():
        own = [c for c in calls if c["question"] == name]
        pairs = settled(q, own, found)
        if not own:
            continue
        print(f"{name}: {len(own)} calls by {who}, {len(pairs)} of them looked up" + (f", {sum(c['why'] == 'the mug' for c in own)} times it knew no more than the mug" if any(c["why"] == "the mug" for c in own) else "")
              + (". It said nothing on {} of {} days".format(*silent(q, own, found)) if silent(q, own, found)[0] else ""))
        if not pairs:
            continue
        if q["kind"] == "yes or no":
            print("  it said    it came    how often")
            for said, came, n, word in when_it_said(q, pairs):
                print(f"  {said:>4.0f}       {came:>4.0f}       {n:>4}  {word}")
        else:
            inside = sum(float(c["said"].split("..")[0]) <= float(a) <= float(c["said"].split("..")[1]) for c, a in pairs)
            print(f"  {100 * inside / len(pairs):.0f} in 100 answers lay inside; it should be {q['sure']}. On average it was {neat(mean([float(c['said'].split('..')[1]) - float(c['said'].split('..')[0]) for c, _ in pairs]))} wide")
        own_score, its, by, word = against_the_mug(q, pairs)
        print(f"  score {own_score:.3f}" + (f", the mug on the same {q['each']}s {its:.3f}" if its is not None else "") + f": {word}")
    return 0


def check(now):
    """Nothing was changed, and everything whose time has come has its answer."""
    bad = []
    for book in (CALLS, ANSWERS):
        n = broken(book)
        if n:
            bad.append(f"{os.path.relpath(book, LAB)}: line {n} is not as it was written. Get the file back from git")
    every = questions()
    bad += [f"{name} {case}: {why}" for name, case, why in look(now, quiet=True)]
    bad += [f"call {c['n']} is about {c['question']}, and docs/CALLS.toml has no such question any more" for c in rows(CALLS) if c["question"] not in every][:3]
    for b in bad:
        print("FAIL  " + b)
    if not bad:
        n = len(rows(CALLS))
        print(f"PASS  calls: {n} call{'' if n == 1 else 's'} in the book, none was changed, and every answer that can be known is there")
    return 1 if bad else 0


def option(a, name):
    if name in a[:-1]:
        i = a.index(name)
        value = a[i + 1]
        del a[i:i + 2]
        return value
    return ""


def main(argv):
    a = list(argv)
    by, now = option(a, "--by"), option(a, "--now")
    if now and not page().get("play"):
        stop("--now is for a play only: the owner's page has to say play = true. In a real project the clock on the wall counts")
    now = at(now) if now else datetime.datetime.now(UTC).replace(microsecond=0)
    what, n = (a[0] if a else ""), len(a)
    if n == 0:
        return overview(now)
    if (what, n) == ("card", 3):
        return card(a[1], a[2], by, now)
    if (what, n) == ("say", 3):
        stop("how sure? Without a number it is no call, and it cannot be handed in")
    if what == "say" and n in (4, 5):
        return say(a[1], a[2], a[3], a[4] if n == 5 else "", by, now)
    if (what, n) == ("look", 1):
        return 1 if look(now) else 0
    if (what, n) == ("list", 2):
        return the_list(a[1])
    if (what, n) == ("check", 1):
        return check(now)
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
