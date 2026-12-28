#!/usr/bin/env python3
"""From the book to the programs: make the page docs/BOOK_MAP.md, and refuse it when it is not true.

usage: python3 tools/building/book_map.py check              PASS or FAIL lines, exit 1 on any FAIL
       python3 tools/building/book_map.py build              write docs/BOOK_MAP.md from the three tables
       python3 tools/building/book_map.py show 39            one chapter: what an agent gets, the files, what is missing
       python3 tools/building/book_map.py show tools/crew/limits.py    one file: its chapters, what it does
       python3 tools/building/book_map.py try [9 22 ...]     run the command of every chapter, or only of these, in a copy of the project
       python3 tools/building/book_map.py lines              one line for each chapter, to stand in the book: what there is to see, and where
why: book chapter 7
reads: docs/BOOK_MAP.tsv (one line per chapter), docs/BOOK_MAP_FILES.tsv (one line per file or folder: its chapters, the
first one is its home, and what it does in plain words) and docs/SEE_IT.tsv (one thing to see for every chapter). The lines
"# every: <pattern>" in the second table name what must have a chapter, so a new program without one turns this check red. The
name of the book stands in one place only: the lines "# book: ..." and "# below: ..." at the top of the first table.
  M1 the chapters are numbered 1, 2, 3 ... without a hole or a double
  M2 every file named in the table exists, and is named once
  M3 everything the "# every:" lines name has a chapter
  M4 a chapter marked "all" has a file and nothing to come; "part" has both; "none" has no file
  M5 the page is the one the tables make
  M6 every chapter has one thing to see: a sentence, a file of this chapter to open, and a command whose files exist
"""
import concurrent.futures
import csv
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
CHAPTERS = os.path.join("docs", "BOOK_MAP.tsv")
FILES = os.path.join("docs", "BOOK_MAP_FILES.tsv")
SEE = os.path.join("docs", "SEE_IT.tsv")
PAGE = os.path.join("docs", "BOOK_MAP.md")
SIGN = {"all": "●", "part": "◐", "none": "○"}
LONGEST = 200          # letters of a sentence in docs/SEE_IT.tsv
MINUTES = 5            # for one command of that table


def table(path):
    """(rows as dicts, comment lines) of a table with a header line; lines that start with # are comments."""
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        lines = f.read().split("\n")
    notes = [x for x in lines if x.startswith("#")]
    rows = list(csv.DictReader((x for x in lines if x and not x.startswith("#")), delimiter="\t", quoting=csv.QUOTE_NONE))
    return rows, notes


def load():
    chapters, _ = table(CHAPTERS)
    files, notes = table(FILES)
    for c in chapters:
        c["n"] = int(c["chapter"])
    for f in files:
        f["in"] = [int(x) for x in f["chapters"].split()]
    every = [x.split(":", 1)[1].split() for x in notes if x.startswith("# every:")]
    return chapters, files, [p for group in every for p in group]


def book():
    """The name of the book and the line below it, or two empty strings while it has none."""
    said = dict(x[2:].split(": ", 1) for x in table(CHAPTERS)[1] if x.startswith(("# book: ", "# below: ")))
    return said.get("book", "").strip(), said.get("below", "").strip()


def of(files, n):
    """The files of one chapter: first those that have it as their home."""
    return [f for f in files if f["in"][0] == n] + [f for f in files if n in f["in"][1:]]


def things_to_see():
    """{chapter: its line in docs/SEE_IT.tsv} and the address of the page on the internet."""
    rows, notes = table(SEE)
    online = next((x.split(": ", 1)[1].strip() for x in notes if x.startswith("# online: ")), "")
    return {int(r["chapter"]): r for r in rows}, online


def how_long(seconds):
    n = int(seconds)
    return "at once" if n < 2 else f"in {n} seconds" if n < 90 else f"in {round(n / 60)} minutes"


def see_it(row):
    """What stands under a chapter: the sentence, the command, the file."""
    read = f"read {link(row['look'])}"
    if row["run"]:
        out = [f"**See it.** {row['see']} The command shows it {how_long(row['seconds'])}. You can also {read}.", "", "```sh", row["run"], "```"]
    else:
        out = [f"**See it.** {row['see']} Read {link(row['look'])}."]
    if row["site"]:
        out[0] += f" It stands on [our website]({row['site']}) too, as it is right now."
    return out


def link(path):
    where = os.path.relpath(os.path.join(ROOT, path), os.path.join(ROOT, "docs")).replace(os.sep, "/")
    return f"[`{path}`]({where})"


def page(chapters, files):
    parts, out = [], []
    (title, below), (seen, _) = book(), things_to_see()
    for c in chapters:
        if (c["part"], c["part_name"]) not in parts:
            parts.append((c["part"], c["part_name"]))
    out += ["# From the book to the programs", "",
            f"This lab is told in a book of {len(chapters)} chapters" + (f": **{title}**" if title else "") + (f" ({below})" if below else "") + ".",
            "This page goes through the book, chapter by chapter, and shows what an agent gets from it, the files in this repository",
            "that do it, and what is still to come. Under every chapter stands one thing that you can **see** on your own computer: with",
            "Python 3.11 or newer, without an AI, without market data and without a cost.", "",
            "● all of it is here   ◐ a part of it is here   ○ not here yet", "",
            "A program keeps this page true: `python3 tools/building/book_map.py check` fails when a file named here is gone, or",
            "when a program has no chapter. Give an agent one chapter with `python3 tools/building/book_map.py show 39`.", "",
            "| Part | Chapters | ● | ◐ | ○ | Fits any project |", "|---|---|---|---|---|---|"]
    for p, name in parts:
        cs = [c for c in chapters if c["part"] == p]
        n = [sum(c["here"] == k for c in cs) for k in SIGN]
        fit = sum(c["any_project"] == "yes" for c in cs)
        out.append(f"| [{p}. {name}](#part-{p}-{name.lower().replace(' ', '-')}) | {cs[0]['n']} to {cs[-1]['n']} | "
                   f"{n[0]} | {n[1]} | {n[2]} | {fit} of {len(cs)} |")
    out += ["", "Parts 1 to 3 are for any project. Parts 4 to 8 show the same ideas on a trading lab; the last column counts the",
            "chapters whose programs carry over without a change.", ""]
    for p, name in parts:
        out += [f"## Part {p}. {name}".replace(". ", " ", 1), ""]
        for c in (c for c in chapters if c["part"] == p):
            out += [f'<a id="chapter-{c["n"]}"></a>', "", f"### {SIGN[c['here']]} {c['n']}. {c['title']}", ""]
            out.append(f"The agent gets {c['agent_gets']}.".replace("?.", "?").replace("..", "."))
            if c["written"] != "yes":
                out[-1] += " (This chapter is not written yet.)"
            out.append("")
            out += see_it(seen[c["n"]]) + [""] if c["n"] in seen else []
            out += [f"- {link(f['path'])}: {f['what it does']}" for f in of(files, c["n"])]
            if c["still_to_come"]:
                out += ([""] if of(files, c["n"]) else []) + [f"*Still to come: {c['still_to_come']}.*"]
            out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def wrong_to_see(chapters, files):
    """M6: what is wrong with docs/SEE_IT.tsv."""
    seen, _ = things_to_see()
    out = [f"M6 chapter {n}: no line in {SEE}" for n in sorted({c["n"] for c in chapters} - set(seen))]
    out += [f"M6 chapter {n}: it has a line in {SEE}, and there is no such chapter" for n in sorted(set(seen) - {c["n"] for c in chapters})]
    for n, row in seen.items():
        mine = [f["path"] for f in of(files, n)]
        if not row["see"] or len(row["see"]) > LONGEST:
            out.append(f"M6 chapter {n}: its sentence has {len(row['see'])} letters; between 1 and {LONGEST} are good")
        if not os.path.exists(os.path.join(ROOT, row["look"])) or not any(row["look"] == m or row["look"].startswith(m + "/") for m in mine):
            out.append(f"M6 chapter {n}: {row['look']} is not one of the files of this chapter")
        named = [x.strip("'\"") for x in re.split(r"[\s|&]+", row["run"]) if re.fullmatch(r"[\w-][\w.-]*(?:/[\w.-]+)+", x)]
        out += [f"M6 chapter {n}: its command needs {x}, and that is not here" for x in named if not os.path.exists(os.path.join(ROOT, x))]
        if bool(row["run"]) != bool(row["shows"]):
            out.append(f"M6 chapter {n}: a command needs words that have to come out, and the other way round")
    return out


def check():
    chapters, files, every = load()
    fails = wrong_to_see(chapters, files)
    want = list(range(1, len(chapters) + 1))
    if [c["n"] for c in chapters] != want:
        fails.append("M1 the chapters are not numbered 1, 2, 3 ... in order")
    for f in files:
        if not os.path.exists(os.path.join(ROOT, f["path"])):
            fails.append(f"M2 {f['path']}: named in {FILES}, but it is not here")
        if not f["in"] or not set(f["in"]) <= set(want):
            fails.append(f"M2 {f['path']}: no chapter, or one that does not exist")
    named = [f["path"] for f in files]
    fails += [f"M2 {x}: named twice in {FILES}" for x in sorted({x for x in named if named.count(x) > 1})]
    for pat in every:
        for p in sorted(glob.glob(os.path.join(ROOT, pat))):
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            if not os.path.islink(p) and "__pycache__" not in rel and not any(rel == n or rel.startswith(n + "/") for n in named):
                fails.append(f"M3 {rel}: no chapter yet; add one line to {FILES}")
    for c in chapters:
        has, more = bool(of(files, c["n"])), bool(c["still_to_come"])
        if (c["here"], has, more) not in (("all", True, False), ("part", True, True), ("none", False, True)):
            fails.append(f"M4 chapter {c['n']}: marked {c['here']}, with files: {has}, still to come: {more}")
    full = os.path.join(ROOT, PAGE)
    old = ""
    if os.path.exists(full):
        with open(full, encoding="utf-8") as h:
            old = h.read()
    if old != page(chapters, files):
        fails.append(f"M5 {PAGE} is not what the tables make; run book_map.py build")
    for x in fails:
        print("FAIL", x)
    if not fails:
        print(f"PASS {len(chapters)} chapters, {len(files)} files and folders, every one with its chapter")
    return 1 if fails else 0


def show(what):
    chapters, files, _ = load()
    if what.isdigit():
        found = [c for c in chapters if c["n"] == int(what)]
        if not found:
            print(f"FAIL there is no chapter {what}: they go from 1 to {len(chapters)}")
            return 1
        c, see = found[0], things_to_see()[0].get(int(what))
        print(f"{c['n']}. {c['title']} (Part {c['part']}, {c['part_name']})\nThe agent gets {c['agent_gets']}.")
        if see:
            print(f"See it: {see['see']}\n  {see['run'] or 'read ' + see['look']}")
        for f in of(files, c["n"]):
            print(f"- {f['path']}: {f['what it does']}")
        if c["still_to_come"]:
            print(f"Still to come: {c['still_to_come']}.")
        return 0
    rel = os.path.relpath(os.path.join(ROOT, what), ROOT).replace(os.sep, "/")
    real = os.path.relpath(os.path.realpath(os.path.join(ROOT, what)), ROOT).replace(os.sep, "/")
    found = [f for f in files if any(r == f["path"] or r.startswith(f["path"] + "/") for r in (rel, real))]
    if not found:
        print(f"FAIL {what} has no line in {FILES}")
        return 1
    for f in found:
        print(f"{f['path']}: {f['what it does']}")
        for n in f["in"]:
            print(f"  chapter {n}. {next(c['title'] for c in chapters if c['n'] == n)}")
    return 0


def one_try(row, lab, env):
    """(did it come as the table says?, seconds, what is wrong) for the command of one chapter."""
    start = time.monotonic()
    try:
        r = subprocess.run(["bash", "-c", row["run"]], cwd=lab, env=env, capture_output=True, text=True, timeout=MINUTES * 60, check=False)
    except subprocess.TimeoutExpired:
        return False, MINUTES * 60, f"not ready after {MINUTES} minutes"
    said, took = r.stdout + r.stderr, time.monotonic() - start
    why = [] if row["shows"] in said else [f"nowhere stands: {row['shows']}"]
    why += [] if r.returncode == int(row["ends"]) else [f"it ended with {r.returncode} and not with {row['ends']}"]
    return not why, took, "; ".join(why) + ("\n      " + said[-600:].replace("\n", "\n      ") if why else "")


def try_it(words):
    """The command of every chapter, or only of these, all in one copy of the project."""
    seen, _ = things_to_see()
    if any(not w.isdigit() or int(w) not in seen for w in words):
        print(f"FAIL the chapters go from 1 to {max(seen)}")
        return 2
    todo = [r for n, r in seen.items() if r["run"] and (not words or str(n) in words)]
    top = tempfile.mkdtemp(prefix="see_it_")
    lab, wrong = os.path.join(top, "lab"), []
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PATH=os.path.dirname(sys.executable) + os.pathsep + os.environ.get("PATH", ""))
    try:
        shutil.copytree(ROOT, lab, symlinks=True, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        with concurrent.futures.ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
            for row, (ok, took, why) in zip(todo, pool.map(lambda r: one_try(r, lab, env), todo)):
                wrong += [] if ok else [row["chapter"]]
                print(f"{'PASS' if ok else 'FAIL'}  chapter {row['chapter']:2}  {took:4.0f} s  {row['run']}" + (f"\n      {why}" if why else ""), flush=True)
    finally:
        shutil.rmtree(top, ignore_errors=True)
    print(f"{len(todo)} chapters tried, and every one shows what the page says" if not wrong else
          f"{len(wrong)} of {len(todo)} chapters do not show what the page says: {', '.join(map(str, wrong))}")
    return 1 if wrong else 0


def lines():
    """One line for each chapter, to stand in the book."""
    seen, online = things_to_see()
    for c in load()[0]:
        print(f"{c['n']}. {c['title']}\n*See it in the lab:* {seen[c['n']]['see']} [{online.split('//')[-1].split('/')[0]}]({online}#chapter-{c['n']})\n")
    return 0


def main():
    a = sys.argv[1:]
    if a == ["check"]:
        return check()
    if a == ["build"]:
        chapters, files, _ = load()
        with open(os.path.join(ROOT, PAGE), "w", encoding="utf-8") as h:
            h.write(page(chapters, files))
        print(f"wrote {PAGE}")
        return check()
    if len(a) == 2 and a[0] == "show":
        return show(a[1])
    if a[:1] == ["try"]:
        return try_it(a[1:])
    if a == ["lines"]:
        return lines()
    print(__doc__)
    return 0 if a in ([], ["-h"], ["--help"]) else 2


if __name__ == "__main__":
    sys.exit(main())
