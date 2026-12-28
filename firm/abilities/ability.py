#!/usr/bin/env python3
"""Abilities for your AI agent: something it can do, and that you can rely on.

An ability is a folder with three things: the programs that count and compare, a page of settings that says the steps and when each one is
right, and cases whose answer is known. One keeper, the same for all of them, leads the agent through the steps and lets it jump over none.

  python3 ability.py list                          every ability there is, and whether it may be used
  python3 ability.py new <name>                    a new one, small and complete, to change into yours   (--like <name>: begin with a copy of that one)
  python3 ability.py check <name>                  is the page of settings right?
  python3 ability.py try <name>                    tries it on its cases. Only after that it can be used
  python3 ability.py sentences                     the sentences that say when a step is right

  python3 ability.py start <name> report=... day=...    begins a piece of work
  python3 ability.py next <work>                   what is to do now
  python3 ability.py done <work> [--as <name>]     my step is done, look at it
  python3 ability.py drop <work> "why"             it was begun with the wrong files. Nothing of it may be used
  python3 ability.py story <work>                  what happened so far
  python3 ability.py many <name> report="reports/*.txt" day=... --ask claude    a whole pile of files in one night. More: python3 ability.py help many

  python3 ability.py yes <work>                    a person says yes, in a terminal of their own
  python3 ability.py again <work> 2 "what else"    ... or wants it once more, from step 2 on
  python3 ability.py no <work> "why"               ... or stops it
  python3 ability.py serve [--as <name>]           the same for agents that speak MCP

Your abilities lie in ./abilities, the work in ./runs. Nothing to install, no internet, no AI in here.
"""
import argparse
import os
import re
import shutil
import sys

if sys.version_info < (3, 9):
    sys.exit("This needs Python 3.9 or newer.")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from keeper import many, sentences, tries  # noqa: E402
from keeper.settings import PAGE, Ability, NotRight  # noqa: E402
from keeper.work import Refused, Work, is_ready  # noqa: E402


def places():
    return [os.path.abspath(p) for p in (os.environ.get("ABILITIES") or "abilities").split(os.pathsep)] + [os.path.join(HERE, "ready")]


def runs():
    return os.path.abspath(os.environ.get("ABILITY_RUNS") or "runs")


def all_folders():
    out = {}
    for place in places():
        for name in sorted(os.listdir(place)) if os.path.isdir(place) else []:
            if os.path.isfile(os.path.join(place, name, PAGE)):
                out.setdefault(name, os.path.join(place, name))
    return out


def find(name):
    if os.path.isfile(os.path.join(name, PAGE)):
        return os.path.abspath(name)
    have = all_folders()
    if name not in have:
        raise Refused(f"There is no ability {name!r}. There is: {', '.join(have) or 'none yet'}")
    return have[name]


def work(name):
    for path in (name, os.path.join(runs(), name)):
        if os.path.isdir(path):
            w = Work(path)
            w.called = os.path.relpath(w.folder, os.path.realpath(runs())).replace(os.sep, "/") if inside(w.folder, runs()) else ""
            return w
    raise Refused(f"There is no work {name!r} in {runs()}.")


def inside(folder, top):
    folder, top = os.path.realpath(folder), os.path.realpath(top)
    return folder.startswith(top + os.sep)


def listed():
    out = []
    for name, folder in all_folders().items():
        try:
            a = Ability(folder)
            out.append((name, "ready" if is_ready(a) else "not tried since the last change", a))
        except NotRight:
            out.append((name, "its page is not right yet", None))
    return out


def new(name, like):
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,40}", name):
        raise Refused("A name has small letters and dashes, like check-prices.")
    target = os.path.join(places()[0], name)
    if os.path.exists(target):
        raise Refused(f"{target} is there already.")
    source = find(like) if like else os.path.join(HERE, "blank")
    old = os.path.basename(source)
    shutil.copytree(source, target, ignore=shutil.ignore_patterns("READY.json", "__pycache__", ".*"))
    page = os.path.join(target, PAGE)
    with open(page, encoding="utf-8") as fh:
        text = fh.read()
    with open(page, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(re.sub(rf'(?m)^(name\s*=\s*)"{re.escape(old)}"', rf'\1"{name}"', text, count=1))
    return (f"{target}\n\nIt works already: python3 ability.py try {name}\nNow make it yours, in this order:\n   1. {PAGE}: what it does, the steps, and when each step is right\n"
            f"   2. the program beside it\n   3. tests/cases.toml: a case whose answer you know, and a fault on purpose for every step an agent does")


def by_a_person():
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        raise Refused("Only a person can say this, in a terminal of their own.")
    return os.environ.get("USER") or os.environ.get("USERNAME") or "a person"


def main(words):
    p = argparse.ArgumentParser(usage=__doc__, add_help=False)
    p.add_argument("what", nargs="?", default="help")
    p.add_argument("rest", nargs="*")
    p.add_argument("--as", dest="who", default="")
    p.add_argument("--like")
    p.add_argument("--ask", default="")
    p.add_argument("--second", default="")
    p.add_argument("--at-once", type=int, default=4)
    p.add_argument("--until", default="")
    p.add_argument("--most", type=int, default=0)
    p.add_argument("--prints", action="store_true")
    p.add_argument("-h", "--help", action="store_true")
    a = p.parse_args(words)
    first, rest, who = (a.rest[0] if a.rest else ""), a.rest[1:], a.who or "agent"
    if a.help or a.what == "help":
        print(many.__doc__ if first == "many" else __doc__)
    elif a.what == "list":
        for name, state, x in listed():
            print(f"{name}  ({state})\n   {x.does if x else ''}\n   {x.use_when if x else ''}\n   begin: python3 ability.py start {name} " + (" ".join(f"[{k}=...]" if k in x.maybe else f"{k}=..." for k in [*x.given, *x.words]) if x else "") + "\n")
    elif a.what == "sentences":
        for says, more, _, _ in sentences.SENTENCES:
            print(f"   {says}" + (f"\n        {more}" if more else ""))
        print("\n   Leave rows out with: ... unless value is not found\n   Anything else: a program of your own, check = \"python3 {here}/look.py numbers.csv\". It says what is wrong and ends with 1, or with 0 when all is right.")
    elif a.what == "serve":
        from keeper import door
        door.abilities(who, sys.modules[__name__])
    elif not first:
        raise Refused(f"python3 ability.py {a.what} what? See: python3 ability.py help")
    elif a.what == "new":
        print(new(first, a.like))
    elif a.what == "check":
        x = Ability(find(first))
        print(f"The page of {x.name} is right: {len(x.steps)} steps. Now try it: python3 ability.py try {x.name}")
    elif a.what == "try":
        return 0 if tries.attempt(Ability(find(first))) else 1
    elif a.what == "start":
        given = dict(w.split("=", 1) if "=" in w else (w, "") for w in rest)
        print(Work.begin(Ability(find(first)), given, who, runs()).next())
    elif a.what == "many":
        m = many.Many(Ability(find(first)), rest, runs(), a.ask, a.second, a.at_once, a.until, a.most, a.prints, a.who)
        print(m.go())
    elif a.what == "next":
        print(work(first).next())
    elif a.what == "done":
        w = work(first)
        print(w.done(who))
        return 0 if w.lines[-1]["what"] != "wrong" else 1
    elif a.what == "drop":
        print(work(first).drop(who, " ".join(rest)))
    elif a.what == "story":
        print(work(first).story())
    elif a.what in ("yes", "no", "again"):
        step = int(rest.pop(0)) if a.what == "again" and rest and rest[0].isdigit() else None
        print(work(first).person(a.what, by_a_person(), " ".join(rest), step))
    else:
        raise Refused(f"I do not know {a.what!r}. See: python3 ability.py help")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except NotRight as e:
        sys.exit(f"The page is not right yet:\n{e}")
    except Refused as e:
        sys.exit(f"NO. {e}")
