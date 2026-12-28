#!/usr/bin/env python3
"""Who is in the crew, and why? Eleven lines for each agent, what keeps each line, and the smallest crew that would do.

usage: python3 tools/who.py                   everybody: what for, why nobody else, what wakes it, who looks at its work
       python3 tools/who.py <name>            one agent: its eleven lines, and what keeps each of them
       python3 tools/who.py check             exit 1 names what is wrong: an agent that nobody has described, a line that nothing keeps,
                                              two jobs that must not be in one hand, a copy that has fallen behind, a day that is over, a key
                                              of somebody who has left
       python3 tools/who.py smallest          the jobs, the pairs that must stay apart, and the smallest crews that break nothing
       python3 tools/who.py new <name>        an agent that is being made: which of the seven steps are done, and what comes next
why: book chapter 20. An agent is not its name, its character or its model. It is a page, and something that keeps each line of it: a
sentence on a page is a request, and a line that nothing keeps is a wish. The page is crew/WHO.toml. Only the owner changes it. In a
new project tools/team_design.py makes it for the crew of the design, and the check names what the design did not know.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
import datetime
import itertools
import os
import re
import sys
import textwrap
import tomllib

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
PAGE = os.path.join("crew", "WHO.toml")
LINES = (("for", "What is it for?"), ("why", "Why can nobody else do it?"), ("wakes", "What wakes it?"), ("sees", "What does it see?"),
         ("may_use", "What may it use?"), ("writes", "What does it write?"), ("never", "What does it never touch?"),
         ("decides_alone", "What may it decide alone?"), ("stops", "When does it stop?"), ("looked_at_by", "Who looks at its work?"),
         ("goes", "When do we ask again what it is for?"))
BY_HAND = [k for k, _ in LINES if k not in ("why", "goes")]      # why comes from the pairs, goes is a date
REASONS = ("other keys", "fresh eyes", "at the same time")
WEEK, FORTNIGHT = datetime.timedelta(days=7), datetime.timedelta(days=14)
MANY = 500                                                        # ways to share out the jobs: nobody reads more


# ---------- reading ----------
def read(path):
    with open(os.path.join(LAB, path), encoding="utf-8") as fh:
        return fh.read()


def load():
    """(the page, what is wrong with the file itself, or None)"""
    try:
        page = tomllib.loads(read(PAGE))
    except FileNotFoundError:
        return {}, f"{PAGE} is not here yet. One to begin with comes with the starter kit (starter/kit/{PAGE})"
    except (OSError, ValueError) as e:
        return {}, f"{PAGE} cannot be read: {e}"
    blocks = [page.get(k, {}) for k in ("jobs", "programs", "agent", "gone")]
    if not all(isinstance(b, dict) for b in blocks) or not all(isinstance(x, dict) for b in blocks[2:] for x in b.values()):
        return {}, f"{PAGE} cannot be read: [jobs] and [programs] are lists of name = text, and every agent is a block [agent.<name>]"
    if not all(isinstance(p, dict) for p in page.get("apart", [])):
        return {}, f"{PAGE} cannot be read: every pair is a block that begins with [[apart]]"
    return page, None


def team():
    try:
        return tomllib.loads(read("team.toml"))
    except (OSError, ValueError):
        return {}


def listed(text):
    """The names of a list such as "Agent(doc, tally), Read": what stands in brackets belongs to the name before it."""
    return [x.strip() for x in re.findall(r"[^,(]+(?:\([^)]*\))?", text) if x.strip()]


def role(name, a):
    """(the path of the file that the agent itself reads, its first lines as a dict or None)"""
    path = a.get("file") or f".claude/agents/{name}.md"
    if not os.path.isfile(os.path.join(LAB, path)):
        return path, None
    parts = read(path).split("---\n", 2)
    return path, dict(re.findall(r"^(\w+): *(.*)$", parts[1], re.M)) if len(parts) == 3 else {}


def jobs_of(a):
    job = a.get("job", [])
    return [job] if isinstance(job, str) else list(job)


def copies_of(a):
    """The same agent once more, because the work cannot wait: another name, another folder, and nothing else of its own."""
    copies = a.get("copies", [])
    return [copies] if isinstance(copies, str) else list(copies)


# ---------- which two must never be in one hand ----------
def pairs(page):
    """{two jobs: (why, because)}: every pair that the page keeps apart. from = "all" means every other job."""
    out = {}
    for p in page.get("apart", []):
        others = page.get("jobs", {}) if p.get("from") == "all" else p.get("from", [])
        for other in [others] if isinstance(others, str) else others:
            if other != p.get("job"):
                out.setdefault(frozenset((p.get("job"), other)), (p.get("why", ""), p.get("because", "")))
    return out


def in_one_hand(jobs, apart):
    return [(a, b, apart[frozenset((a, b))]) for a, b in itertools.combinations(jobs, 2) if frozenset((a, b)) in apart]


def crews(jobs, apart, size):
    """Every way to give the jobs to exactly so many agents without breaking a pair."""
    jobs = sorted(jobs, key=lambda j: -sum(j in two for two in apart))          # the difficult ones first: then a dead end shows early

    def share(i, hands):
        if len(hands) + len(jobs) - i < size:
            return
        if i == len(jobs):
            yield [list(h) for h in hands]
            return
        for h in hands:
            if not any(frozenset((jobs[i], other)) in apart for other in h):
                h.append(jobs[i])
                yield from share(i + 1, hands)
                h.pop()
        if len(hands) < size:
            yield from share(i + 1, hands + [[jobs[i]]])
    yield from share(0, [])


def smallest(jobs, apart):
    """(how many agents, the ways as far as MANY)"""
    for size in range(1, len(jobs) + 1):
        ways = list(itertools.islice(crews(jobs, apart, size), MANY))
        if ways:
            return size, ways
    return 0, []


def reasons(page, name):
    """Why nobody else can do it: {(why, because): the others}. A key belongs to the one who has it, so it is a reason for that one only."""
    mine, out = set(jobs_of(page["agent"][name])), {}
    who = {j: n for n, a in page["agent"].items() for j in jobs_of(a)}
    for p in page.get("apart", []):
        others = p.get("from", [])
        others = [j for j in page.get("jobs", {}) if j != p.get("job")] if others == "all" else [others] if isinstance(others, str) else others
        if p.get("job") in mine:
            out.setdefault((p.get("why", ""), p.get("because", "")), []).extend(who.get(j, j) for j in others if j not in mine)
        elif p.get("why") != REASONS[0] and mine & set(others):
            out.setdefault((p.get("why", ""), p.get("because", "")), []).append(who.get(p.get("job"), p.get("job")))
    return out


# ---------- what keeps a line ----------
def keeper(text, names):
    """("program" | "agent" | "you" | "wish" | None, what is wrong)"""
    text = str(text or "").strip()
    if not text:
        return None, 'nothing keeps it. Build something that does, name yourself ("you"), or write the honest word: "a wish"'
    if re.match(r"you\b", text, re.I):
        return "you", None
    if text.lower() == "a wish":
        return "wish", None
    paths = [w.lstrip("(").rstrip(",.;)") for w in text.split() if "/" in w or re.search(r"\.(py|sh|toml|json|md|tsv)\b", w)]
    gone = [p for p in paths if not os.path.exists(os.path.join(LAB, p))]
    if gone:
        return None, f"{gone[0]} is to keep it, and that is not here"
    if paths:
        return "program", None
    known = [n for n in names if re.search(rf"\b{re.escape(n)}\b", text, re.I)]
    return ("agent", None) if known else (None, f'"{text}" is to keep it, and that is no program, no agent and not you')


def two(a, key):
    v = a.get(key)
    return [str(x).strip() for x in v] if isinstance(v, list) and len(v) == 2 else ["", ""]


def date(d):
    return d if isinstance(d, datetime.date) and not isinstance(d, datetime.datetime) else None


def line_problems(name, a, names):
    """What is wrong with the lines that somebody writes by hand, and who keeps the others."""
    out, kept = [], []
    for key, question in LINES:
        if key not in BY_HAND:
            continue
        says, by = two(a, key)
        if not says:
            out.append(f"{name}: {question} ({key} is empty; it is [\"what it says\", \"what keeps it\"])")
            continue
        who, wrong = keeper(by, [n for n in names if n != name])
        if wrong:
            out.append(f"{name}: {question} {says[:60]}: {wrong}")
        kept.append((key, who))
    return out, kept


def file_problems(name, a, writes):
    """Does the page say the same as the file that the agent reads, and as the list at the door?"""
    path, head = role(name, a)
    if head is None:
        return [f"{name}: there is no {path}. If it has left, write [gone.{name}]"]
    out, by_kit = [], path.startswith(".claude/agents/")
    if by_kit and not head.get("tools"):
        out.append(f"{name}: {path} has no line \"tools:\". That does not mean no tools. It means all of them")
    elif by_kit and sorted(listed(head["tools"])) != sorted(listed(two(a, "may_use")[0])):
        out.append(f"{name}: may_use says {two(a, 'may_use')[0]}, and its own file says {head['tools']}")
    if by_kit and name in writes and sorted(writes[name]) != sorted(listed(two(a, "writes")[0])):
        out.append(f"{name}: writes says {two(a, 'writes')[0]}, and team.toml [crew.writes] says {', '.join(writes[name])}")
    if re.search(r"\b(expert|senior|world-class|brilliant|years of experience|specialist)\b", read(path), re.I):
        out.append(f"{name}: {path} praises it. That makes no agent better, and some keep strict instructions less well afterwards: cross it out")
    return out


def called(name):
    """How a page may speak of builder2: builder2, Builder 2, BUILDER2's."""
    word, number = re.fullmatch(r"(.*?)(\d*)", name).groups()
    return re.compile(rf"\b{re.escape(word)}{'[ _-]?' + number if number else ''}(?![A-Za-z0-9])", re.I)


def copy_problems(name, a, writes):
    """Is every copy still the same agent? A page that somebody copies by hand keeps an old name, or misses what was changed later."""
    path, head = role(name, a)
    twins = copies_of(a) if head else []
    lines = [x for x in read(path).split("---\n", 2)[-1].splitlines() if x.strip() and not x.startswith("You are ")] if twins else []
    out, own = [], f".claude/agent-memory/{name}/*"
    for c in twins:
        cpath, chead = role(c, {})
        if chead is None:
            out.append(f"{c}: it is to be a copy of {name}, and there is no {cpath}")
            continue
        text = read(cpath)
        behind = [x.strip() for x in lines if x not in text.splitlines()]
        if sorted(listed(chead.get("tools", ""))) != sorted(listed(head.get("tools", ""))):
            out.append(f"{c}: it is a copy of {name}, and has other tools: {chead.get('tools') or 'no line about them, and that means all'}")
        if behind:
            out.append(f"{c}: {cpath} is not what {path} is now. This is missing: {behind[0][:90]}" + (f" (and {len(behind) - 1} more)" if len(behind) > 1 else ""))
        out += [f"{c}: {cpath} speaks of {other}, and that is somebody else" for other in twins if other != c and called(other).search(text)]
        may = {w.replace(f"/{c}/", f"/{name}/") for w in writes.get(c, [])} - {own}
        if may != set(writes.get(name, [])) - {own}:
            out.append(f"{c}: it is a copy of {name}, and team.toml [crew.writes] lets it write something else: {', '.join(writes.get(c, [])) or 'nothing'}")
    return out


# ---------- those who have left, and those who are coming ----------
def places(tree, name, where=""):
    """Every place in the settings that still names somebody."""
    if isinstance(tree, dict):
        for k, v in tree.items():
            here = f"{where}.{k}" if where else k
            yield from ([here] if k == name else []) + list(places(v, name, here))
    elif isinstance(tree, list):
        for v in tree:
            yield from [where] if v == name else places(v, name, where)
    elif tree == name:
        yield where


def gone_problems(page, settings, today):
    out = []
    for name, g in page.get("gone", {}).items():
        still = list(places(settings, name))
        if os.path.isfile(os.path.join(LAB, ".claude", "agents", f"{name}.md")):
            still.append(f".claude/agents/{name}.md")
        out += [f"{name} has left, and {where} still has a key for it" for where in still]
        since = date(g.get("since"))
        if not since:
            out.append(f"{name} has left: since when? (since = 2027-03-01)")
        elif today >= since + FORTNIGHT and not str(g.get("missed") or "").strip():
            out.append(f'{name} left {(today - since).days} days ago. Did anybody miss it? (missed = "no", or who did)')
        if not str(g.get("page") or "").strip() or not os.path.isfile(os.path.join(LAB, g["page"])):
            out.append(f"{name} has left: where is its page now? Keep it, because one day somebody will ask what it did (page = \"crew/gone/{name}.md\")")
    return out


def steps(page, name, today):
    """[(done?, the step, what is still missing)]: how an agent is made."""
    a, names = page["agent"][name], list(page["agent"])
    began, exam, beside = (a.get(k) for k in ("began_with", "exam", "beside_since"))
    why = reasons(page, name)
    path, head = role(name, a)
    lines, _ = line_problems(name, a, names)
    empty = [x for x in lines if "is empty" in x]
    page_ok = head is not None and bool(head.get("tools")) and all(two(a, k)[0] for k in ("never", "for"))
    day = date(beside)
    return [(bool(str(began or "").strip()), "Begin with a night on which something went wrong", "began_with: what went wrong, and when? If you cannot name the night, you need nobody"),
            (bool(why), "Go down the list: a program, a box, a helper for an hour, an agent of its own", "[[apart]]: its job needs one of the three reasons. Without one it is a box, and somebody who is here opens it"),
            (page_ok, 'Write the page, and write "never" first', f"never and for on this page, and {path} with its line \"tools:\""),
            (page_ok and not lines, "Build what keeps each line", (empty or lines or ["first the page"])[0]),
            (bool(exam) and os.path.exists(os.path.join(LAB, str(exam))), "Let it sit an exam, with planted mistakes and with work in which everything is right", "exam: the file with the result"),
            (bool(day) and today >= day + WEEK, "Let it work beside the old way for a week, and only the old way counts",
             f"beside_since: the day on which that week begins{f'. It ends on {day + WEEK}' if day else ''}"),
            (bool(date(a.get("goes"))), "Write a date beside its name", "goes: the day on which you ask once more what it is for")]


# ---------- the whole page ----------
def problems(page, today):
    settings = team()
    writes = settings.get("crew", {}).get("writes", {})
    agents, apart, out, kept = page.get("agent", {}), pairs(page), [], []
    here = os.path.join(LAB, ".claude", "agents")
    files = sorted(f[:-3] for f in os.listdir(here) if f.endswith(".md")) if os.path.isdir(here) else []
    known = {*agents, *page.get("gone", {}), *(c for a in agents.values() for c in copies_of(a))}
    out += [f"{f}: .claude/agents/{f}.md is here, and nobody has said what it is for ([agent.{f}])" for f in files if f not in known]
    jobs, by_program = page.get("jobs", {}), page.get("programs", {})
    done = [j for a in agents.values() for j in jobs_of(a)]
    out += [f'nobody does the job "{j}"' for j in jobs if j not in done]
    out += [f"the program {p} is to do \"{j}\", and it is not here" for j, p in by_program.items() if not os.path.exists(os.path.join(LAB, str(p)))]
    named = {j for two_ in apart for j in two_}
    out += [f'[[apart]] speaks of a job "{j}" that is not under [jobs]' for j in sorted(named - set(jobs), key=str)]
    for name, a in agents.items():
        if a.get("state") == "new":
            ready = sum(ok for ok, _, _ in steps(page, name, today))
            out += [f"{name}: all seven steps are done. Take away the line state = \"new\""] if ready == 7 else []
            continue
        out += [f'{name}: its job "{j}" is not under [jobs]' for j in jobs_of(a) if j not in jobs] + ([] if jobs_of(a) else [f"{name}: it has no job (job = ...)"])
        out += [f'{name} has "{x}" and "{y}" in one hand: {why}. {because}' for x, y, (why, because) in in_one_hand(jobs_of(a), apart)]
        wrong, by = line_problems(name, a, list(agents))
        out += wrong + file_problems(name, a, writes) + copy_problems(name, a, writes)
        kept += [(name, *k) for k in by] + [(name, "why", "program")]
        day = date(a.get("goes"))
        if not day:
            out.append(f"{name}: {LINES[-1][1]} (goes = 2027-06-24)")
        elif today >= day:
            out.append(f"{name}: its day was {day}. What is it for? Write a new day, or let it go")
        kept += [(name, "goes", "program")] if day else []
    return out + gone_problems(page, settings, today), kept


def heads(agents):
    """9 agents, or: 14 agents and 15 copies"""
    copies = sum(len(copies_of(a)) for a in agents.values())
    return f"{len(agents)} agents" + (f" and {copies} cop{'y' if copies == 1 else 'ies'}" if copies else "")


def count(kept):
    n = {k: sum(who == k for *_, who in kept) for k in ("program", "agent", "you", "wish")}
    text = f"{len(kept)} lines: {n['program']} are kept by a program" + (f", {n['agent']} by another agent" if n["agent"] else "") + f", {n['you']} by you"
    return text + (f", and {n['wish']} by nothing: those are wishes" if n["wish"] else "")


def wrap(text, first="", then=None, width=150):
    return textwrap.fill(text, width, initial_indent=first, subsequent_indent=" " * len(first) if then is None else then)


def everybody(page, today):
    for name, a in page.get("agent", {}).items():
        print(wrap(two(a, "for")[0] or "(nobody has said what it is for)", f"{name:<12}"))
        if a.get("state") == "new":
            s = steps(page, name, today)
            print(f"{'':12}is being made: {sum(ok for ok, _, _ in s)} of 7 steps are done (python3 tools/who.py new {name})\n")
            continue
        why = reasons(page, name)
        print(wrap("; ".join(f"{w} than {', '.join(o)}" if w == REASONS[0] else f"{w}, beside {', '.join(o)}" for (w, _), o in why.items())
                   or "none of the three reasons: a box would do the same, and somebody who is here would open it", f"{'':12}why nobody else: ", " " * 29))
        print(wrap(two(a, "wakes")[0], f"{'':12}what wakes it:   "))
        print(wrap(two(a, "looked_at_by")[0], f"{'':12}who looks at it: ") + ("" if copies_of(a) else "\n"))
        if copies_of(a):
            print(wrap(", ".join(copies_of(a)), f"{'':12}the same again:  ") + "\n")
    wrong, kept = problems(page, today)
    print(f"{heads(page.get('agent', {}))}, {count(kept)}.")
    print(f"{len(wrong)} things are wrong: python3 tools/who.py check" if wrong else "Nothing is wrong with the page.")


def one(page, name):
    a = page["agent"][name]
    print(f"{name}: {', '.join(jobs_of(a))}\n")
    for key, question in LINES:
        says, by = two(a, key)
        if key == "why":
            why = reasons(page, name)
            says, by = "; ".join(f"{w}: {b} ({', '.join(o)})" for (w, b), o in why.items()) or "Somebody else could: a box would do the same", "the pairs on this page"
        elif key == "goes":
            says, by = str(a.get("goes", "")), "this program, every time it looks"
        print(wrap(says or "(nobody has said)", f"  {question:<37}"))
        print(f"  {'':<37}kept by: {by or 'nothing'}")
    if copies_of(a):
        print(wrap(", ".join(copies_of(a)) + ": the same page, for work at the same time", f"  {'The same again':<37}"))


def say_smallest(page):
    jobs, apart = list(page.get("jobs", {})), pairs(page)
    total = len(jobs) * (len(jobs) - 1) // 2
    print(f"{len(jobs)} jobs, {total} pairs, and {len(apart)} of them must stay apart:")
    for p in page.get("apart", []):
        others = p.get("from")
        print(wrap(f"{p.get('job')} | {'every other job' if others == 'all' else ', '.join([others] if isinstance(others, str) else others or [])}: {p.get('why')}. {p.get('because', '')}", "  ", "      "))
    size, ways = smallest(jobs, apart)
    have = [n for n, a in page.get("agent", {}).items() if a.get("state") != "new"]
    print(f"\nThe smallest crew for these jobs has {size}. " + (f"There are {len(ways)} ways to share them out" if len(ways) < MANY else f"There are {MANY} ways or more") + ", for example:")
    for way in ways[:3]:
        print("  " + " | ".join(" and ".join(h) for h in way))
    print(f"\nYou have {len(have)}." + (" An agent that is not working costs nothing, but every one of them needs its keys and its page." if len(have) > size else ""))
    alone = [n for n in have if not reasons(page, n)]
    if alone:
        print(wrap(f"None of the three reasons speaks for {', '.join(alone)}: a box would do the same, and somebody who is here would open it."))
    for j, p in page.get("programs", {}).items():
        print(f"  done by a program: {j} ({p})")


def main(argv):
    today = datetime.datetime.now(datetime.timezone.utc).date()
    if "--now" in argv:                                           # for the tests only
        i = argv.index("--now")
        today = datetime.date.fromisoformat(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    page, wrong = load()
    if wrong:
        sys.exit(wrong)
    agents = page.get("agent", {})
    if not argv:
        everybody(page, today)
    elif argv == ["check"]:
        bad, kept = problems(page, today)
        for x in bad:
            print("FAIL", x)
        if bad:
            sys.exit(1)
        print(f"PASS {heads(agents)}, {count(kept)}")
    elif argv == ["smallest"]:
        say_smallest(page)
    elif len(argv) == 2 and argv[0] == "new" and argv[1] in agents:
        s = steps(page, argv[1], today)
        for ok, step, _ in s:
            print("✓" if ok else "○", step)
        todo = next((missing for ok, _, missing in s if not ok), None)
        print(wrap(f"Next: {todo}") if todo else f"All seven are done. Take away the line state = \"new\", and {argv[1]} is one of the crew.")
        sys.exit(1 if todo else 0)
    elif len(argv) == 1 and argv[0] in agents:
        one(page, argv[0])
    else:
        sys.exit(__doc__.split("\nwhy:")[0] + (f"\nthere is no [agent.{argv[1]}] in {PAGE}" if argv[0] == "new" and len(argv) == 2 else ""))


if __name__ == "__main__":
    try:
        code = main(sys.argv[1:])
        sys.stdout.flush()
    except BrokenPipeError:                              # somebody has read enough of it: python3 tools/who.py | head
        with open(os.devnull, "w", encoding="utf-8") as nowhere:
            os.dup2(nowhere.fileno(), sys.stdout.fileno())
        code = 1
    sys.exit(code)
