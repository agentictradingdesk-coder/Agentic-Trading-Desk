#!/usr/bin/env python3
"""The small experiments behind the numbers of the book: which there are, run them again, and see whether the same comes out.

usage: python3 book_runs/run.py                    every experiment: its chapter, its question, and which prices it needs
       python3 book_runs/run.py 39                 runs those of chapter 39 and compares what they print with what is stored beside them
       python3 book_runs/run.py best_of            only this one
       python3 book_runs/run.py nothing            all that need no prices at all (also: shares, index, bitcoin, coins, all_coins, seconds, quotes, all)
       python3 book_runs/run.py show best_of       what is stored: the numbers the book uses
       python3 book_runs/run.py page               is the table on the page README.md the one that the programs themselves tell? with --write: make it again
first: python3 -m pip install -r book_runs/requirements.txt           (better in an environment of its own: python3 -m venv)
why: book chapter 10: a number that nobody can make again is a story.
Each experiment is one small program, chNN/<name>.py, and beside it lies what it printed: chNN/<name>.txt. Its first lines say what it asks, what it needs, how long it
takes and what came out. Every number in "came out" has to stand in what it printed. Another computer may round the last place of a number the other way: that is
said and does not count. exit 1 when anything else comes out than what is stored, or when nothing could be run because a package is missing.
"""
import ast
import concurrent.futures
import glob
import importlib.util
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.realpath(__file__))
PAGE = os.path.join(HERE, "README.md")
KINDS = ["nothing", "shares", "index", "bitcoin", "coins", "all_coins", "seconds", "quotes"]
WORDS = {"bitcoin": "Bitcoin", "coins": "three more coins", "all_coins": "every coin", "seconds": "Bitcoin by the second", "quotes": "Bitcoin's two best prices", "index": "who left the index"}
NUMBER = r"\d+(?:,\d{3})*(?:\.\d+)?"
BEGIN, END = "<!-- the table: python3 book_runs/run.py page --write -->\n", "<!-- end of the table -->\n"
MINUTES = 20


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def one(path):
    """What a program says about itself in its first lines."""
    text = ast.get_docstring(ast.parse(read(path))) or ""
    lines = text.splitlines()
    said = {m[1]: m[2].strip() for m in (re.match(r"(needs|takes|came out|varies): (.*)", x) for x in lines) if m}
    out = {"name": os.path.basename(path)[:-3], "path": path, "chapter": int(re.search(r"ch(\d+)", path)[1]), "asks": lines[0] if lines else "", "stored": path[:-3] + ".txt",
           "needs": [w for w in re.split(r"[ ,]+(?:and )?", said.get("needs", "")) if w], "takes": said.get("takes", ""), "came": said.get("came out", ""), "varies": said.get("varies", "")}
    out["wrong"] = [f"no line {k!r} in its first lines" for k in ("needs", "takes", "came out") if not said.get(k)] + [f"nobody knows prices called {w}" for w in out["needs"] if w not in KINDS]
    return out


def every():
    paths = [p for p in sorted(glob.glob(os.path.join(HERE, "ch*", "*.py"))) if not os.path.basename(p).startswith("_")]
    return sorted(map(one, paths), key=lambda e: (e["chapter"], e["name"]))


def numbers(text):
    return re.findall(NUMBER, text)


def not_printed(e):
    """The numbers in "came out" that do not stand in what the program printed, rounded as the sentence rounds them."""
    printed = [float(x.replace(",", "").rstrip(".")) for x in numbers(read(e["stored"]))]
    out = []
    for x in numbers(re.sub(r"\[[^]]*\]", "", e["came"])):          # [in brackets]: what is known without the program
        places = len(x.partition(".")[2])
        if not any(abs(round(p, places) - float(x.replace(",", ""))) < 1e-9 or abs(abs(p - float(x.replace(",", ""))) - 0.5 * 10 ** -places) < 1e-9 for p in printed):
            out.append(x)
    return out


def missing(path):
    """The packages that a program imports and this Python does not have."""
    words = {a.name.split(".")[0] for n in ast.walk(ast.parse(read(path))) if isinstance(n, ast.Import) for a in n.names}
    words |= {n.module.split(".")[0] for n in ast.walk(ast.parse(read(path))) if isinstance(n, ast.ImportFrom) and n.module and not n.level}
    return sorted(w for w in words - set(sys.stdlib_module_names) - {"prices"} if importlib.util.find_spec(w) is None)


def run(e):
    begin = time.monotonic()
    try:
        r = subprocess.run([sys.executable, e["path"]], cwd=os.path.dirname(e["path"]), capture_output=True, text=True, timeout=MINUTES * 60, check=False)
        said, code = r.stdout + r.stderr, r.returncode
    except subprocess.TimeoutExpired:
        said, code = f"it was not finished after {MINUTES} minutes", 1
    return e, said, code, time.monotonic() - begin


def nearly(a, b):
    """Do two lines differ only in the last place of their numbers, by one?"""
    if re.split(NUMBER, a) != re.split(NUMBER, b):
        return False
    pairs = [(x.replace(",", ""), y.replace(",", "")) for x, y in zip(numbers(a), numbers(b))]
    return all(len(x.partition(".")[2]) == len(y.partition(".")[2]) and abs(float(x) - float(y)) < 1.5 * 10 ** -len(x.partition(".")[2]) for x, y in pairs)


def compare(e, said, code, seconds):
    """One line, and what differs."""
    head = f"{e['chapter']:>2}  {e['name']:<28}"
    if code:
        return False, f"FAIL  {head} it ended with {code}\n      " + "\n      ".join(said.strip().splitlines()[-8:])
    if e["varies"]:
        return True, f"PASS  {head} ({seconds:.0f} s) it is different on every computer, so nothing is compared:\n      " + "\n      ".join(said.strip().splitlines())
    now, then = said.splitlines(), read(e["stored"]).splitlines() if os.path.isfile(e["stored"]) else []
    near = 0
    for i in range(max(len(now), len(then))):
        a, b = (then[i] if i < len(then) else "(nothing)"), (now[i] if i < len(now) else "(nothing)")
        if a != b and not nearly(a, b):
            return False, f"FAIL  {head} line {i + 1} is different\n      stored: {a}\n      now:    {b}"
        near += a != b
    return True, f"PASS  {head} {len(now)} lines, {f'{near} of them differ in the last place of a number' if near else 'all the same'} ({seconds:.0f} s)"


def chosen(words, all_):
    out = []
    for w in words:
        if w == "all":
            got = all_
        elif w in KINDS:
            got = [e for e in all_ if set(e["needs"]) == {w}] if w == "nothing" else [e for e in all_ if w in e["needs"] and max(map(KINDS.index, e["needs"])) == KINDS.index(w)]
        elif w.isdigit():
            got = [e for e in all_ if e["chapter"] == int(w)]
        else:
            got = [e for e in all_ if e["name"] == w]
        if not got:
            sys.exit(f"there is no experiment {w!r}. python3 book_runs/run.py lists them")
        out += [e for e in got if e not in out]
    return out


def table(all_):
    out = ["| Chapter | The question | What came out | Program | Prices | Time |", "|---|---|---|---|---|---|"]
    for e in all_:
        rel = os.path.relpath(e["path"], HERE)
        out.append(f"| {e['chapter']} | {e['asks']} | {re.sub(r'[][]', '', e['came'])} | [{e['name']}]({rel}) ([what it printed]({rel[:-3]}.txt)) | {', '.join(WORDS.get(w, w) for w in e['needs'])} | {e['takes']} |")
    return "\n".join(out) + "\n"


def page(all_, write):
    bad = [f"{e['name']}: {w}" for e in all_ for w in e["wrong"]]
    bad += [f"{e['name']}: {os.path.basename(e['stored'])} is missing" for e in all_ if not os.path.isfile(e["stored"])]
    bad += [f"{e['name']}: 'came out' says {x}, and the program has not printed it" for e in all_ if os.path.isfile(e["stored"]) and not e["varies"] for x in not_printed(e)]
    twice = {e["name"] for e in all_ if sum(x["name"] == e["name"] for x in all_) > 1}
    bad += [f"two experiments are called {name}" for name in sorted(twice)]
    text = read(PAGE)
    head, _, rest = text.partition(BEGIN)
    new = head + BEGIN + table(all_) + END + rest.partition(END)[2]
    if write and not bad:
        with open(PAGE, "w", encoding="utf-8") as fh:
            fh.write(new)
        text = new
    if text != new:
        bad.append("the table on README.md is not the one that the programs tell: python3 book_runs/run.py page --write")
    print("\n".join("FAIL  " + b for b in bad) if bad else f"PASS  {len(all_)} experiments, and the page tells the same as they do")
    return 1 if bad else 0


def main(words):
    all_ = every()
    if not words:
        for e in all_:
            print(f"{e['chapter']:>2}  {e['name']:<28} {e['asks']}  ({', '.join(e['needs'])}; {e['takes']})")
        return 0
    if words[0] == "page" and words[1:] in ([], ["--write"]):
        return page(all_, len(words) == 2)
    if words[0] == "show" and len(words) == 2:
        for e in chosen(words[1:], all_):
            print(f"chapter {e['chapter']}, {e['name']}: {e['asks']}\n{read(e['stored'])}", end="")
        return 0
    some = chosen(words, all_)
    lack = {e["path"]: missing(e["path"]) for e in some}
    for e in some:
        if lack[e["path"]]:
            print(f"LEFT OUT  {e['chapter']:>2}  {e['name']:<28} it needs {' and '.join(lack[e['path']])}, and this Python has none")
    some = [e for e in some if not lack[e["path"]]]
    if any(lack.values()):
        print(f"first: {sys.executable} -m pip install -r book_runs/requirements.txt" + ("" if (3, 11) <= sys.version_info[:2] <= (3, 14) else
              f"\n       (this is Python {sys.version.split()[0]}; for 3.11 to 3.14 there is everything)"))
    if not some:
        return 1
    good = 0
    at_once = 1 if any(k != "nothing" for e in some for k in e["needs"]) else max(1, min(4, os.cpu_count() or 1))       # prices take a lot of memory: one after the other
    with concurrent.futures.ThreadPoolExecutor(at_once) as pool:
        for result in pool.map(run, some):
            ok, line = compare(*result)
            good += ok
            print(line, flush=True)
    out = sum(map(bool, lack.values()))
    print((f"all PASS: {len(some)} experiments" if good == len(some) else f"{len(some) - good} of {len(some)} experiments FAIL") + (f", {out} left out" if out else ""))
    return 0 if good == len(some) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
