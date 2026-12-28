#!/usr/bin/env python3
"""The whole house on one sheet: which rooms there are, what each of them hands on, and what must never happen. A program sets the two words
"stands" and "planned", because people draw the house that they want.

usage: python3 tools/sheet.py                     the sheet as it stands now
       python3 tools/sheet.py check               for the night: does everything stand that is said to, and is something connected that nobody has drawn?
       python3 tools/sheet.py touches <file>      for whoever repairs something: what uses this file, and what hangs on it further on
       python3 tools/sheet.py back                what must never happen, a few lines: tools/start_agent.sh puts them into every start message
       python3 tools/sheet.py build               write docs/SHEET.md anew: the sheet with its picture, for people and for agents
why: book chapter 26. In 3,346 projects researchers read the pages that people had written for their agents. Where something lies was right 98 times in 100.
Which part uses which other part was wrong in 33 of 184 sentences, from the first day on. A person who works there knows it. An agent believes it.
The page is docs/SHEET.toml, and only the owner draws. "Stands" is a word that has to be earned: a room has a proof, a command that ends well when the room does
what the sheet says. How the rooms are connected is read out of the programs themselves: what they import, what they start, and which files they name.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
import ast
import concurrent.futures
import fnmatch
import glob
import os
import re
import shlex
import subprocess
import sys
import tempfile
import tomllib

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
PAGE, SHEET = "docs/SHEET.toml", "docs/SHEET.md"
TOP = {"about", "goals", "odds", "not_this", "everything", "room", "never"}
ROOM = {"name", "does", "hands_on", "takes_from", "thinks", "programs", "keeps", "proof", "seconds", "missing", "for_all"}
NEVER = {"what", "who", "proof", "seconds", "missing"}
SECONDS = 120
ALL = "everybody"


# ---------- the page ----------
def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def many(x):
    return [x] if isinstance(x, str) else list(x or [])


def commands(x):
    """One command (a list of words) or a list of them."""
    return [] if not x else [x] if all(isinstance(w, str) for w in x) else list(x)


def load():
    """(the page, what is wrong with it)"""
    try:
        page = tomllib.loads(read(os.path.join(LAB, PAGE)))
    except (OSError, ValueError) as e:
        return {}, [f"{PAGE} cannot be read: {e}"]
    rooms, names = page.get("room", []), [r.get("name") for r in page.get("room", [])]
    wrong = [f"nobody knows the word {k}" for k in sorted(set(page) - TOP)] + ([] if rooms else ["not one [[room]] on the sheet"])
    for block, known, title in [(r, ROOM, r.get("name") or "a room without a name") for r in rooms] + [(n, NEVER, n.get("what") or "a [[never]] without a what") for n in page.get("never", [])]:
        wrong += [f"{title}: nobody knows the word {k}" for k in sorted(set(block) - known)]
        wrong += [f"{title}: a proof is a command, as a list of words" for c in commands(block.get("proof")) if not isinstance(c, list) or not c or not all(isinstance(w, str) for w in c)]
        wrong += [] if block.get("proof") or block.get("missing") else [f'{title}: a proof that it stands, or, while it is planned, what is "missing"']
    wrong += [f"{r.get('name')}: there is no room called {x}" for r in rooms for x in many(r.get("takes_from")) if x != ALL and x not in names]
    wrong += [f"{r.get('name')}: what does it do? (does)" for r in rooms if not r.get("does")] + [f'"{n}" stands there twice' for n in sorted({n for n in names if n and names.count(n) > 1})]
    page["about"] = page.get("about") or goal()
    return page, wrong + ([] if page["about"] else ["about is empty: what is this house for, in one sentence?"])


def goal():
    """What the project's settings call its goal."""
    try:
        return str(tomllib.loads(read(os.path.join(LAB, "team.toml"))).get("project", {}).get("goal", ""))
    except (OSError, ValueError):
        return ""


# ---------- what is there ----------
def files(patterns):
    out = []
    for p in many(patterns):
        out += [os.path.relpath(x, LAB) for x in sorted(glob.glob(os.path.join(LAB, p), recursive=True)) if os.path.isfile(x)]
    return [x for x in dict.fromkeys(out) if "__pycache__" not in x]


def home(path):
    """The one file behind a pointer, so that tools/x.py and tools/crew/x.py are the same program. A pointer that leads out of the project is the program itself."""
    real = os.path.realpath(os.path.join(LAB, path))
    return os.path.relpath(real, LAB) if real.startswith(LAB + os.sep) else path


class House:
    """Which program belongs to which room, and what each program uses."""

    def __init__(self, page):
        self.rooms = page.get("room", [])
        self.owner, self.double = {}, []             # {program: room}; the first room that names a program by its own name wins over a pattern
        for exact in (True, False):
            for r in self.rooms:
                for pattern in many(r.get("programs")):
                    if exact == (not glob.has_magic(pattern)):
                        for f in map(home, files(pattern)):
                            if self.owner.setdefault(f, r["name"]) != r["name"] and exact:
                                self.double.append((f, self.owner[f], r["name"]))
        self.by_name = {}
        for f in self.owner:
            self.by_name.setdefault(os.path.basename(f), f)
        self.homeless = [f for f in dict.fromkeys(map(home, files(page.get("everything", ["tools/*.py", "tools/*.sh"])))) if f not in self.owner]
        self.names = {}                              # {program: the paths that it names}
        self.uses = {f: self.look(f) for f in self.owner}

    def look(self, path):
        """{another program, or a thing that a room keeps: how it is used}"""
        text, out = read(os.path.join(LAB, path)), {}
        if path.endswith(".py"):
            try:
                named, imported = paths_in(ast.parse(text))
            except (SyntaxError, ValueError):
                named, imported = set(), set()
        else:
            named, imported = set(re.findall(r"[\w.*<>{}$-]+(?:/[\w.*<>{}$-]+)+|[\w-]+\.(?:py|sh)\b", re.sub(r"(?m)(^|\s)#.*$", "", text))), set()
        for m in imported:
            beside = os.path.join(os.path.dirname(path), m + ".py")            # a program finds its neighbour first
            other = beside if beside in self.owner else self.by_name.get(m + ".py")
            if other and other != path:
                out[other] = "imports"
        self.names[path] = named = {re.sub(r"^(?:\*?/|\./)+", "", p) for p in named}       # a folder that only the running program knows is this project's
        for p in sorted(named):
            other = self.program(p)
            if other and other != path:
                out.setdefault(other, "starts or names")
            thing = self.kept(p)
            if thing:
                out.setdefault(thing, "reads or writes")
        return out

    def program(self, word):
        """tools/x.py, {TOOLS}/x.py and x.py alone are the same program."""
        real = home(word)
        return real if real in self.owner else self.by_name.get(word)

    def kept(self, word):
        """The thing of a room that this path leads to: the longest one that fits."""
        have, best = [x for x in word.split("/") if x not in ("", ".")], ""
        for r in self.rooms:
            for k in many(r.get("keeps")):
                want = [x for x in k.split("/") if x]
                if len(have) >= len(want) and all(fnmatch.fnmatch(h, w) for h, w in zip(have, want)) and len(want) > len([x for x in best.split("/") if x]):
                    best = k
        return best or None

    def room_of(self, thing):
        return self.owner.get(thing) or next((r["name"] for r in self.rooms if thing in many(r.get("keeps"))), None)

    def arrows(self):
        """{(who takes, from whom): [(program, how, what)]}"""
        out = {}
        for f, uses in self.uses.items():
            for thing, how in uses.items():
                a, b = self.owner[f], self.room_of(thing)
                if b and a != b:
                    out.setdefault((a, b), []).append((f, how, thing))
        return out


def leads_to(named, path):
    """Does this name in a program mean this file, or something in this folder? A star stands for what only the running program knows."""
    a, b = [x for x in named.split("/") if x], [x for x in path.split("/") if x]
    return len(a) >= len(b) and a[len(b) - 1].strip("*") != "" and all(fnmatch.fnmatch(y, x) for x, y in zip(a, b))


def paths_in(tree):
    """(the paths that a program names, the modules that it imports). Its explanations do not count, and neither does a sentence that it prints."""
    known, named, imported = {}, set(), set()

    def text(x):
        if isinstance(x, ast.Constant):
            return x.value if isinstance(x.value, str) else None
        if isinstance(x, ast.Name):
            return known.get(x.id)
        if isinstance(x, ast.JoinedStr):
            return "".join(v.value if isinstance(v, ast.Constant) else text(v.value) or "*" for v in x.values)
        if isinstance(x, ast.BinOp) and isinstance(x.op, (ast.Add, ast.Div)):
            left, right = text(x.left), text(x.right)
            return None if right is None else ((left or "") + ("/" if isinstance(x.op, ast.Div) else "") + right)
        if isinstance(x, ast.Call) and getattr(x.func, "attr", getattr(x.func, "id", "")) in ("join", "Path", "PurePath") and not isinstance(getattr(x.func, "value", None), ast.Constant):
            parts = [text(a) for a in x.args]
            return "/".join("*" if p is None and i else p or "" for i, p in enumerate(parts)) if any(parts) else None
        return None
    for x in ast.walk(tree):
        if isinstance(x, ast.Assign) and len(x.targets) == 1 and isinstance(x.targets[0], ast.Name):
            got = text(x.value)
            if got is not None:
                known[x.targets[0].id] = got
    for x in ast.walk(tree):
        if isinstance(x, ast.Import):
            imported |= {a.name.split(".")[0] for a in x.names}
        elif isinstance(x, ast.ImportFrom) and x.module:
            imported.add(x.module.split(".")[0])
        elif isinstance(x, (ast.Constant, ast.Call, ast.JoinedStr, ast.BinOp)):
            got = text(x)
            if got and "/" in got + ("/" if got.endswith((".py", ".sh")) else "") and not re.search(r"\s", got):
                named.add(got)
    return named, imported


# ---------- the two words ----------
def prove(block):
    """('stands' or 'planned', why). {folder} in a proof is an empty folder of its own, which is removed afterwards."""
    if not block.get("proof"):
        return "planned", block.get("missing", "")
    with tempfile.TemporaryDirectory(prefix="sheet_", ignore_cleanup_errors=True) as own:
        for c in commands(block["proof"]):
            try:
                r = subprocess.run([sys.executable if w in ("python3", "{python}") else w.replace("{folder}", own) for w in c], cwd=LAB, capture_output=True, text=True,
                                   timeout=block.get("seconds", SECONDS), stdin=subprocess.DEVNULL, check=False)
            except (OSError, subprocess.TimeoutExpired) as e:
                return "planned", f"its proof gives no answer ({shlex.join(c)}: {type(e).__name__})"
            if r.returncode:
                said = (r.stdout + r.stderr).strip().splitlines()
                return "planned", f"its proof says no ({shlex.join(c)}: {said[-1][:160] if said else 'without a word'})"
    return "stands", block.get("missing", "")


def words(page):
    """[(the block, 'stands' or 'planned', why)], first the rooms and then the back of the sheet, all at the same time"""
    blocks = page.get("room", []) + page.get("never", [])
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        return [(b, *w) for b, w in zip(blocks, pool.map(prove, blocks))]


def takes(room):
    return many(room.get("takes_from"))


def not_drawn(page, house):
    rooms = {r["name"]: r for r in page.get("room", [])}
    return {k: v for k, v in sorted(house.arrows().items()) if k[1] not in takes(rooms[k[0]]) and ALL not in takes(rooms[k[0]]) and not rooms[k[1]].get("for_all")}


# ---------- the sheet ----------
def picture(page, said):
    """The front of the sheet as a drawing that GitHub shows by itself."""
    rooms = [(b, w) for b, w, _ in said if "name" in b]
    number = {b["name"]: f"r{i}" for i, (b, _) in enumerate(rooms)}
    out = ["```mermaid", "flowchart LR"]
    for b, w in rooms:
        words = f'{plain(b["name"])}<br/>{w}' + ("<br/>all the others use it" if b.get("for_all") else "")
        out.append(f'  {number[b["name"]]}{"[" if w == "stands" else "(["}"{words}"{"]" if w == "stands" else "])"}')
    given = {b["name"]: plain(b.get("hands_on", "")) for b, _ in rooms}
    for b, _ in rooms:                                   # what a room hands on is written on its first arrow only
        for x in takes(b):
            if x in number:
                out.append(f"  {number[x]} -->" + (f'|"{given[x]}"|' if given[x] else "") + f' {number[b["name"]]}')
                given[x] = ""
    planned = [number[b["name"]] for b, w in rooms if w != "stands"]
    return out + ([f"  classDef planned stroke-dasharray: 5 5", f"  class {','.join(planned)} planned"] if planned else []) + ["```"]


def plain(x):
    """Words that may stand in a drawing."""
    return " ".join(re.sub(r'["<>|]', " ", str(x)).split())


def cell(x):
    return " ".join(str(x).split()).replace("|", "\\|")


def sheet(page, said):
    rooms, never = [x for x in said if "name" in x[0]], [x for x in said if "name" not in x[0]]
    out = [f"# {page.get('about', '')}", "", f"<!-- made by tools/sheet.py from {PAGE}: change that page, and then: python3 tools/sheet.py build -->", "",
           'The whole house on one sheet. A person has drawn it. A program has set the two words: "stands" means that a command has just shown it, and "planned" means that nothing has.', ""]
    out += picture(page, said) + ["", "## The rooms", "", "| Room | What it does | What it hands on | Who thinks there | |", "|---|---|---|---|---|"]
    out += [f"| {cell(b['name'])} | {cell(b['does'])} | {cell(b.get('hands_on', ''))} | {cell(b.get('thinks', 'nobody'))} | **{w}**{'. ' + cell(why) if why else ''} |" for b, w, why in rooms]
    if never:
        out += ["", "## The back of the sheet: what must never happen", "", "| What must never happen | Who says no | |", "|---|---|---|"]
        out += [f"| {cell(b['what'])} | {cell(b.get('who', ''))} | **{w}**{'. ' + cell(why) if why else ''} |" for b, w, why in never]
    if page.get("goals"):
        out += ["", "## What we want, in sentences that can turn out to be wrong", ""] + [f"{i}. {x}" for i, x in enumerate(page["goals"], 1)]
    if page.get("odds"):
        out += ["", "## How others have done", "", page["odds"]]
    if page.get("not_this"):
        out += ["", "## What we are not building", ""] + [f"- {x}" for x in page["not_this"]]
    return "\n".join(out) + "\n"


def show(page, said):
    print(page.get("about", ""))
    for b, w, why in said:
        if "name" in b:
            print(f"\n  {w:<8} {b['name']}: {b['does']}" + (f"\n           hands on: {b['hands_on']}" if b.get("hands_on") else "") + (f"\n           takes from: {', '.join(takes(b))}" if takes(b) else "")
                  + (f"\n           missing: {why}" if why else ""))
    if page.get("never"):
        print("\nWhat must never happen")
    for b, w, why in said:
        if "name" not in b:
            print(f"  {w:<8} {b['what']}\n           who says no: {b.get('who', 'nobody')}" + (f"\n           missing: {why}" if why else ""))
    return 0


def check(page, house, said):
    """What the owner reads first in the morning."""
    bad, old = [], read(os.path.join(LAB, SHEET)) if os.path.isfile(os.path.join(LAB, SHEET)) else ""
    for b, w, why in said:
        name = b.get("name") or b["what"]
        line = next((x for x in old.splitlines() if x.startswith(f"| {cell(name)} |")), "")
        if "**stands**" in line and w != "stands":
            bad.append(f"the sheet says that this stands, and it does not: {name}. {why}")
    for (a, b), ways in not_drawn(page, house).items():
        f, how, thing = ways[0]
        bad.append(f"{a} takes something from {b}, and nobody has drawn it: {f} {how} {thing}" + (f", and {len(ways) - 1} more" if len(ways) > 1 else ""))
    bad += [f"{f} stands in no room" for f in house.homeless[:12]] + ([f"and {len(house.homeless) - 12} more in no room"] if len(house.homeless) > 12 else [])
    bad += [f"{f} stands in two rooms: {a} and {b}" for f, a, b in house.double]
    if not bad and old != sheet(page, said):
        bad.append(f"{SHEET} is not the newest: python3 tools/sheet.py build" if old else f"nobody has written {SHEET} yet: python3 tools/sheet.py build")
    drawn, there = [(r["name"], x) for r in page.get("room", []) for x in takes(r) if x != ALL], house.arrows()
    for a, b in drawn:
        if (a, b) not in there and all(w == "stands" for k, w, _ in said if k.get("name") in (a, b)):
            print(f"  drawn, but no program shows it: {a} takes from {b}")
    print("\n".join(f"  NO  {x}" for x in bad) or f"PASS: {len(house.rooms)} rooms, {len(house.owner)} programs, {sum(w == 'stands' for _, w, _ in said)} of {len(said)} stand, and the house looks as it is drawn")
    return 1 if bad else 0


def touches(page, house, word):
    """What uses this file, and which rooms hang on it further on."""
    f = home(os.path.relpath(os.path.abspath(word), LAB) if os.path.exists(word) else word)
    thing = house.program(f) or house.kept(f)
    if not thing:
        print(f"{word} stands in no room of {PAGE}")
        return 1
    print(f"{thing if thing in house.owner else f} belongs to: {house.room_of(thing)}")
    if thing in house.owner:
        users = [(g, uses[thing]) for g, uses in house.uses.items() if thing in uses]
    else:                                            # the programs that name this very file, or a pattern that finds it, or its name in a folder that they get told
        users = [(g, "reads or writes" if any(leads_to(p, f) for p in paths) else "perhaps") for g, paths in house.names.items()
                 if os.path.basename(f) in paths or any(leads_to(p, f) for p in paths)]
    print("\n".join(f"  {how:<16} {g}   ({house.owner[g]})" for g, how in sorted(users, key=lambda x: (house.owner[x[0]], x[0]))) or "  no program here names it")
    given = {k: how for k, how in house.uses.get(thing, {}).items() if how == "reads or writes"}
    for k in given:
        others = sorted({house.owner[g] for g, uses in house.uses.items() if k in uses and house.owner[g] != house.room_of(thing)})
        print(f"  it reads or writes {k}" + (f", and so do programs in: {', '.join(others)}" if others else ""))
    rooms, seen, todo = {r["name"]: r for r in page.get("room", [])}, [], [house.room_of(thing)]
    if rooms[todo[0]].get("for_all"):
        print("Every other room stands on this one")
        return 0
    while todo:
        here = todo.pop(0)
        for name, r in rooms.items():
            if name not in seen + [house.room_of(thing)] and (here in takes(r)):
                seen.append(name)
                todo.append(name)
    print("Further on, everything in these rooms hangs on it: " + ", ".join(seen) if seen else "No other room takes anything from here")
    return 0


def main(a):
    page, wrong = load()
    if wrong:
        print("\n".join(f"sheet: {w}" for w in wrong), file=sys.stderr)
        return 2
    if a[:1] == ["touches"] and len(a) == 2:
        return touches(page, House(page), a[1])
    if a == ["back"]:
        if page.get("never"):
            print("\n".join(["What must never happen here, whatever you work on:"] + [f"- {n['what']}. Who says no: {n.get('who', 'nobody yet')}" for n in page["never"]]))
        return 0
    if a == [] or a == ["check"] or a == ["build"]:
        said = words(page)
        if a == ["build"]:
            with open(os.path.join(LAB, SHEET), "w", encoding="utf-8") as fh:
                fh.write(sheet(page, said))
            print(f"wrote {SHEET}")
        return show(page, said) if not a else check(page, House(page), said)
    print(__doc__.split("why:")[0].strip())
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
