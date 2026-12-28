#!/usr/bin/env python3
"""The lab's own big test, as far as it runs on a fresh download.

usage: python3 tools/tests/run_here.py               every part that runs on any computer, four side by side: about half an hour
       python3 tools/tests/run_here.py quick         only the parts that need 20 seconds or less: a few minutes
       python3 tools/tests/run_here.py KG1 IB1       only the parts whose name begins so
       python3 tools/tests/run_here.py list          every part in one line: how many checks run here, what they are about, and what the rest waits for
       python3 tools/tests/run_here.py renew [<part> ...]   for whoever changes the big test: try every part, or only these,
                                                     and write what came out into tools/tests/HERE.tsv
why: book chapter 11 (a test that only its maker can run proves nothing to anybody else)

tools/tests/run_tests.py is the test of the whole lab at home: one long file, more than a hundred parts. Some of them read
files that stay at home (the crew's notebooks, the examples of real studies), and on a download the file would stop at the
first of them. This program cuts it at its headings and runs every part by itself, in its own process, on a copy of the
lab, so nothing in your folder changes, and at the end nothing is left behind (it needs about two gigabytes while it runs).
tools/tests/HERE.tsv says what has to come out. A check that waits for something is counted as waiting, never as right.
The copy gets an empty store in place of the lab's data.
Needs git, zsh (some of the start programs are written for it) and lsof (which files are open); on Linux also bubblewrap,
the lock around a model.
exit: 0 everything that should run here is right, 1 something is wrong, 2 the call was wrong
"""
import ast
import builtins
import concurrent.futures
import csv
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import traceback

_REAL = os.path.realpath(__file__)
LAB = os.path.dirname(os.path.dirname(os.path.dirname(_REAL)))
TESTS = os.path.join("tools", "tests", "run_tests.py")
TABLE = os.path.join(LAB, "tools", "tests", "HERE.tsv")
HEAD = ["part", "right", "waiting", "seconds", "after", "waits_for", "about"]
QUICK = 20
HEADING = re.compile(r"(?m)^# -{10} (.*?) ?-*$")
SIDE_BY_SIDE = 4
SECONDS = 1800           # no part may take longer; the slowest ones make many practice markets and need some minutes
COMPANY = 30             # so many programs a person's own computer runs at the very least
MARK = "RESULT OF THIS PART "
HERE_IT_STARTS = "THIS PART STARTS HERE"
BRINGS = (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef)      # bringing a name into reach does nothing by itself


class WrongCall(Exception):
    """Something in the call or in the table that the caller has to change."""


# ---------- cutting the big test into its parts ----------
def parts(lab):
    """[(name, about, first line, line after the last)]: one part per heading. A name that comes twice gets a number."""
    with open(os.path.join(lab, TESTS), encoding="utf-8") as f:
        text = f.read()
    found = [(text[:m.start()].count("\n") + 1, m.group(1)) for m in HEADING.finditer(text)]
    seen, out = {}, []
    for (line, title), after in zip(found, [x[0] for x in found[1:]] + [None]):
        if after is None or title.startswith("Known gaps"):
            continue
        short, _, about = title.partition(": ")
        if len(short) > 40:
            short, about = title[:40], title
        short = short.strip()
        seen[short] = seen.get(short, 0) + 1
        name = short if seen[short] == 1 else f"{short} ({seen[short]})"
        out.append((name, re.sub(r"\s+", " ", re.sub(r"\(.*", "", about)).strip(" .,:"), line, after))
    return out


def names_in(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}


def bound_by(node):
    """The names that one statement at the left margin gives a value."""
    if isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        return {n.id for t in targets for n in ast.walk(t) if isinstance(n, ast.Name)}
    return set()


def is_plain(node):
    try:
        ast.literal_eval(node.value)
        return True
    except (ValueError, TypeError, SyntaxError):
        return False


def loose(before):
    """The statements above a part that it can lean on. Out of a block (if, with, try, for) only the imports, the functions and the plain texts
    and numbers: the rest of a block is somebody else's test."""
    for n in before:
        if not isinstance(n, (ast.If, ast.With, ast.Try, ast.For, ast.While)):
            yield n
            continue
        todo = list(ast.iter_child_nodes(n))
        inside = []
        while todo:
            x = todo.pop()
            if isinstance(x, BRINGS) or isinstance(x, ast.Assign) and is_plain(x):
                inside.append(x)
            elif not isinstance(x, ast.Lambda):
                todo += ast.iter_child_nodes(x)
        yield from sorted(inside, key=lambda x: x.lineno)


def leans_on(before, body):
    """The plain values that a part reads from further up, and those that these lean on, found by going back name by name."""
    functions = {n.name: n for n in before if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    values = {}
    for n in before:
        for name in bound_by(n):
            values.setdefault(name, []).append(n)
    own = set().union(set(), *(bound_by(n) for n in body))
    todo, seen, take = set().union(set(), *(names_in(n) for n in body)) - own, set(), set()
    while todo:
        name = todo.pop()
        seen.add(name)
        if name in functions:
            todo |= names_in(functions[name]) - seen
        if name in values:
            last = max(i for i, n in enumerate(values[name]) if i == 0 or not isinstance(n, ast.AugAssign))
            for n in values[name][last:]:
                take.add(id(n))
                todo |= names_in(n) - seen
    return take


# ---------- one part, in its own process ----------
def play(lab, name, after):
    """Run one part inside this process and say at the end what came out. `lab` is a copy. The parts in `after` go first, because this one
    reads something that they make; only what this one says is counted."""
    path = os.path.join(lab, TESTS)
    every = {p[0]: p for p in parts(lab)}
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    sys.path[:0] = [os.path.join(lab, "tools"), os.path.join(lab, "tools", "tests")]
    start = min(p[2] for p in every.values())
    space = {"__name__": "one part of the big test", "__file__": path, "__builtins__": builtins}
    missing, done = {}, set()

    def do(node):
        exec(compile(ast.Module([node], []), path, "exec"), space)

    def run_part(which):
        """(why it stopped, the part that has to go first), both empty when it came to its end."""
        first, end = every[which][2:]
        above = [n for n in tree.body if n.lineno < first]
        before = list(loose(above))
        body = [n for n in tree.body if first <= n.lineno < end]
        take = leans_on(before, body)
        for n in before:
            if id(n) in done or n.lineno >= start and not isinstance(n, BRINGS) and id(n) not in take:
                continue
            done.add(id(n))
            try:
                do(n)
            except Exception as e:                          # told later, by the part that needs it
                for x in bound_by(n) or {getattr(n, "name", "")} | {a.asname or a.name for a in getattr(n, "names", [])}:
                    missing[x] = reason(lab, e, missing, above)
        space["results"].clear()
        print(HERE_IT_STARTS, flush=True)
        try:
            for n in body:
                do(n)
        except (Exception, SystemExit) as e:
            traceback.print_exc()
            return reason(lab, e, missing, above), made_by(lab, e, missing, above)
        return "", ""

    # Tidy holds nothing when it sees fewer than thirty programs: it could be looking out of a locked room. A bare computer runs a handful,
    # so thirty that only sleep keep the part company. They sit outside the lab's folder and end with the part.
    sleepers = [subprocess.Popen(["sleep", str(SECONDS)], cwd="/", stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL) for _ in range(COMPANY)]
    try:
        for other in after:
            run_part(other)
        stopped, maker = run_part(name)
    finally:
        for p in sleepers:
            p.kill()
    print(MARK + json.dumps({"right": sum(1 for r in space["results"] if r), "all": len(space["results"]), "stopped": stopped, "needs": maker}))


def unknown_name(e):
    return getattr(e, "name", None) or re.search(r"'(\w+)'", str(e)).group(1)


def made_by(lab, e, missing, before):
    """The part further up that gives a value to the name that is not known here, or nothing."""
    if not isinstance(e, NameError) or unknown_name(e) in missing:
        return ""
    lines = [n.lineno for n in before if any(isinstance(x, ast.Name) and x.id == unknown_name(e) and isinstance(x.ctx, ast.Store) for x in ast.walk(n))]
    return next((p[0] for p in parts(lab) if lines and p[2] <= lines[-1] < p[3]), "")


def reason(lab, e, missing, before):
    """Why a part stopped, in words: the file that is not here, or the part that makes what it needs."""
    if isinstance(e, NameError):
        name, maker = unknown_name(e), made_by(lab, e, missing, before)
        return missing.get(name) or (f"something that the part {maker} makes ({name})" if maker else f"the name {name}")
    cannot_open = re.search(r"can't open file '([^']+)'", str(e))
    if isinstance(e, FileNotFoundError) and e.filename or cannot_open:
        path = cannot_open.group(1) if cannot_open else str(e.filename)
        if os.path.basename(path) == "SIMULATOR.json":           # the practice market was not set up: it asks for its question first
            path = "/lab/docs/simulator/QUESTION.md"
        return path.split("/lab/", 1)[1] if "/lab/" in path else os.path.basename(path)
    if isinstance(e, ModuleNotFoundError):
        return f"the package {e.name}"
    if isinstance(e, AttributeError) and "chflags" in str(e):
        return "a Mac (os.chflags)"
    return f"{type(e).__name__}: {str(e)[:120]}"


# ---------- all parts, side by side ----------
def copy_of_the_lab(where):
    to = os.path.join(where, "lab")

    def leave_out(folder, names):
        return [n for n in names if n in (".git", "__pycache__") or os.path.exists(os.path.join(folder, n, "pyvenv.cfg"))]

    shutil.copytree(LAB, to, symlinks=True, ignore=leave_out)
    for folder in ("tables", "hidden"):                    # the lab's store is not in the repository: an empty one stands in its place
        os.makedirs(os.path.join(to, "data", folder), exist_ok=True)
    with open(os.path.join(to, "data", "tables", "EMPTY.csv"), "a", encoding="utf-8") as f:
        f.write("time,coin,price\n")
    return to


def one(lab, name, after):
    """(name, seconds, what came out, everything it printed). When the part turns out to need another one first, it starts again after that one."""
    while True:
        began = time.time()
        # a place of its own for what it writes on the side: the parts leave gigabytes behind, and this way they go with it
        with tempfile.TemporaryDirectory(prefix="side_", dir=os.path.dirname(lab), ignore_cleanup_errors=True) as side:
            p = subprocess.Popen([sys.executable, "-B", os.path.join(lab, "tools", "tests", "run_here.py"), "--part", lab, name, *after], cwd=lab,
                                 text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True,
                                 env={**os.environ, "TMPDIR": side})
            try:
                said, _ = p.communicate(timeout=SECONDS)
                last = [x for x in said.splitlines() if x.startswith(MARK)]
                came = json.loads(last[-1][len(MARK):]) if last else {"right": 0, "all": 0, "stopped": "it ended without a word", "needs": ""}
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                said, _ = p.communicate()
                came = {"right": 0, "all": 0, "stopped": f"it took longer than {SECONDS} seconds", "needs": ""}
        came["after"] = after
        if came["needs"] and came["needs"] not in after and len(after) < 3:
            after = [*after, came["needs"]]
            continue
        return name, time.time() - began, came, said.rsplit(HERE_IT_STARTS, 1)[-1]


def play_all(names, tell):
    """Run the parts, a few at a time, each worker with its own copy of the lab."""
    out = {}
    with tempfile.TemporaryDirectory(prefix="run_here_") as tmp:
        workers = max(1, min(SIDE_BY_SIDE, os.cpu_count() or 1, len(names)))
        os.makedirs(os.path.join(tmp, "0"))
        first = copy_of_the_lab(os.path.join(tmp, "0"))
        free = [first]
        for i in range(1, workers):
            os.makedirs(os.path.join(tmp, str(i)))
            free.append(shutil.copytree(first, os.path.join(tmp, str(i), "lab"), symlinks=True))

        known = table() if os.path.exists(TABLE) else {}

        def turn(name):
            lab = free.pop()
            try:
                return one(lab, name, [x for x in known.get(name, {"after": ""})["after"].split("; ") if x])
            finally:
                free.append(lab)

        in_turn = sorted(names, key=lambda n: -int(known.get(n, {"seconds": 0})["seconds"]))     # the slowest first: nobody waits for it at the end
        with concurrent.futures.ThreadPoolExecutor(workers) as pool:
            for done in concurrent.futures.as_completed([pool.submit(turn, n) for n in in_turn]):
                name, seconds, came, said = done.result()
                out[name] = (came, said)
                tell(name, seconds, came, said)
    return out


def table():
    if not os.path.isfile(TABLE):
        raise WrongCall("tools/tests/HERE.tsv, the table with what every part gives on a fresh download, is not there. "
                        "It is written by: python3 tools/tests/run_here.py renew")
    with open(TABLE, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader((x for x in f if not x.startswith("#")), delimiter="\t"))
    return {r["part"]: r for r in rows}


def expected():
    """The table, after a look whether it fits the big test of today."""
    want, now = table(), [p[0] for p in parts(LAB)]
    strange = [n for n in now if n not in want] + [n for n in want if n not in now]
    if strange:
        raise WrongCall(f"tools/tests/HERE.tsv does not fit tools/tests/run_tests.py any more: {', '.join(strange[:5])}. "
                        "After looking at the change: python3 tools/tests/run_here.py renew")
    return want


# ---------- what the caller asks for ----------
def show_list():
    want = expected()
    for name, r in want.items():
        print(f"{name[:26]:28}{int(r['right']):4} checks  {r['about']}" + (f" (waits for {r['waits_for']})" if r["waits_for"] else ""))
    sums(want)
    return 0


def sums(want):
    run = [r for r in want.values() if int(r["right"])]
    wait = [r for r in want.values() if r["waits_for"]]
    print(f"{len(run)} of {len(want)} parts run on any computer, with {sum(int(r['right']) for r in run)} checks. "
          f"{len(wait)} parts wait, in full or in part, for something that is only at home.")


def show_run(words):
    want = expected()
    quick = words == ["quick"]
    words = [] if quick else words
    names = [n for n, r in want.items() if int(r["right"]) and (not words or any(n.startswith(w) for w in words))
             and (not quick or int(r["seconds"]) <= QUICK)]
    for w in words:
        if not any(n.startswith(w) for n in want):
            raise WrongCall(f"no part begins with {w!r}; the parts: python3 tools/tests/run_here.py list")
    if not names:
        raise WrongCall("these parts wait for something that is only at home: python3 tools/tests/run_here.py list")
    look_around()
    wrong = []

    def tell(name, seconds, came, said):
        ok = came["right"] >= int(want[name]["right"])
        print(f"{'right' if ok else 'WRONG'}  {name[:26]:28}{came['right']:4} checks {seconds:5.0f} s", flush=True)
        if not ok:
            wrong.append(name)
            for line in [x for x in said.splitlines() if x.startswith("FAIL  ")][:6] + ([f"stopped: {came['stopped']}"] if came["stopped"] else []):
                print("       " + line[:300], flush=True)

    came = play_all(names, tell)
    print(f"{len(names) - len(wrong)} of {len(names)} parts right, {sum(c['right'] for c, _ in came.values())} checks." if wrong else
          f"All right: {len(names)} parts, {sum(c['right'] for c, _ in came.values())} checks.")
    if not words and not quick:
        sums(want)
    return 1 if wrong else 0


def look_around():
    """What this computer must have, and what makes some checks come out wrong although nothing is wrong with the lab."""
    if not shutil.which("git"):
        raise WrongCall("this needs git: many parts make a small project with a history")
    for tool, why in [("zsh", "some of the lab's start programs are written for it"), ("lsof", "it says which files are open, and Tidy asks it before every delete"),
                      ("bwrap", "the package bubblewrap, the lock around a model")]:
        if not shutil.which(tool) and not (tool == "bwrap" and sys.platform == "darwin"):
            print(f"note   {tool} is not on this computer ({why}): the checks that need it will come out wrong", flush=True)
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        print("note   you are root, and no folder is closed for root: two checks about closed folders will come out wrong", flush=True)


def renew(names):
    """Try these parts, or every part, and write the table. A part that was right before and is not now stops this: that is a fault, not a new
    expectation."""
    old = table() if os.path.exists(TABLE) else {}
    about = {p[0]: p[1] for p in parts(LAB)}
    strange = [n for n in names if n not in about]
    if strange:
        raise WrongCall(f"no part has the name {strange[0]!r}; the names stand in tools/tests/run_tests.py, in the headings")
    look_around()
    took = {}

    def tell(name, seconds, c, _):
        took[name] = seconds
        print(f"{name[:32]:34}{c['right']:4} of {c['all']:3} {seconds:5.0f} s  {c['stopped'][:90]}", flush=True)

    came = play_all(names or list(about), tell)
    worse = [n for n, (c, _) in came.items() if n in old and c["right"] < int(old[n]["right"])]
    if worse:
        print(f"Not written: right before and not now: {', '.join(worse)}. Repair it, or take its row out of the table by hand and say why in the commit.")
        return 1
    rows = {n: old[n] for n in about if n in old}
    for n, (c, said) in came.items():
        bad = [re.sub(r"\s+", " ", x[6:]).split(" ")[0] for x in said.splitlines() if re.match(r"FAIL  [A-Z]{1,4}\d", x)]
        waits = c["stopped"] or ("the lab at home: " + ", ".join(dict.fromkeys(bad)) if c["all"] > c["right"] else "")
        rows[n] = {"part": n, "right": c["right"], "waiting": c["all"] - c["right"], "seconds": round(took[n]), "after": "; ".join(c["after"]),
                   "waits_for": waits, "about": about[n][:110]}
    with open(TABLE, "w", encoding="utf-8", newline="") as f:
        f.write("# What comes out when each part of tools/tests/run_tests.py runs by itself on a fresh download. "
                "Written by: python3 tools/tests/run_here.py renew\n")
        w = csv.DictWriter(f, HEAD, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows[n] for n in about if n in rows)
    not_yet = [n for n in about if n not in rows]
    if not_yet:
        print(f"{len(not_yet)} parts have no line yet: {', '.join(not_yet[:8])}{' ...' if len(not_yet) > 8 else ''}")
    else:
        sums(table())
    return 0


def main(args):
    if args and args[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    if args and args[0] == "--part":
        play(os.path.realpath(args[1]), args[2], args[3:])
        return 0
    if args == ["list"]:
        return show_list()
    if args and args[0] == "renew":
        return renew(args[1:])
    if any(a.startswith("-") for a in args):
        raise WrongCall(f"I do not know {args[0]!r}. The usage: python3 tools/tests/run_here.py --help")
    return show_run(args)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except WrongCall as e:
        print(f"run_here: {e}", file=sys.stderr)
        sys.exit(2)
