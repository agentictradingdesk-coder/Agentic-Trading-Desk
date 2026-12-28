#!/usr/bin/env python3
"""One search through everything this project has: the list of things, the ledger, the reports, the lessons, the cards, the programs.

usage: python3 tools/search.py <words>                  the lines that fit best, at most eight, one short line each
       python3 tools/search.py <words> --all            every line that fits
       python3 tools/search.py <words> --in <kind>      one kind only: thing, try, fact, decision, or a kind of docs/SEARCH.toml
       python3 tools/search.py check                    is docs/SEARCH.toml whole, and does every place it names exist?
why: book chapter 7. Ask first, then open: an agent that opens files to find out what they are carries every one of them along, and
nothing in a folder says that the file in it is an old one. A line about a mistake comes with its correction, a line about an old
thing with what has replaced it.
It searches by word, so you can always see why a line was found. Somebody who looks for "BTC" does not find a line that only says
"Bitcoin": such pairs stand in docs/SEARCH.toml (same), the owner's page, next to the places it looks through ([[also]]).
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import ast
import glob
import importlib.util
import math
import os
import re
import sys
import tomllib

LAB = os.path.realpath(os.path.dirname(os.path.dirname(_TOOLFILE)))
PAGE = os.path.join(LAB, "docs", "SEARCH.toml")
SHORT, FEW = 230, 8                  # letters in one line, lines in one answer
ENOUGH = 0.3                         # a line fits when it has at least this share of what was asked, rare words counting for more
SMALL = frozenset("""a about after all an and any are as at be been before but by can did do does each every for from had has have how if in
into is it its just may more most much must no not now of on one only or other our out over so some such than that the their them then there
these they this those to too under until up very was we were what when where which who why will with would you your""".split())


# ---------- words ----------
def stem(w):
    """The part of a word that stays the same: price, prices and priced are one word here."""
    if w.isdigit() or len(w) < 4 or w in ("news", "series"):
        return w
    for end, new in (("ies", "y"), ("ing", ""), ("ed", ""), ("es", "e"), ("s", "")):
        if w.endswith(end) and len(w) - len(end) >= 3 and not w.endswith("ss"):
            w = w[:-len(end)] + new
            break
    w = w[:-1] if w.endswith("e") else w
    return w[:-1] if len(w) > 3 and w[-1] == w[-2] else w


def in_short(text):
    return " ".join(stem(w) for w in re.sub(r"[\W_]+", " ", text.lower()).split() if w not in SMALL)


def words(text, same=()):
    """The words of a text that say something, each in its short form; words that mean the same become one."""
    text = f" {in_short(text)} "
    for first, *others in ([in_short(x) for x in group] for group in same):
        for other in filter(None, others):
            text = re.sub(f" {re.escape(other)}(?= )", " " + first, text)
    return set(text.split())


def rank(asked, items, same=()):
    """[(how well it fits, 0 to 1 and a little over, item)], the best first. A rare word counts for more than one that is everywhere;
    a word in the name counts for more than one in the text, and one somewhere in a long page for less: long pages hold every word."""
    want = words(asked, same)
    known = [(x, words(x["text"], same), words(x["name"], same), words(x["say"], same)) for x in items]
    weight = {w: math.log(1 + (1 + len(known)) / (1 + sum(w in have for _, have, _, _ in known))) for w in want}
    whole = sum(weight.values()) or 1
    found = [(sum(weight[w] * (1.2 if w in name else 1 if w in said else 0.5 + 0.5 / (1 + len(have) / 150)) for w in want & (have | name | said)) / whole, x)
             for x, have, name, said in known]
    return sorted((y for y in found if y[0] > 0), key=lambda y: (bool(y[1].get("old")), -y[0], y[1].get("place", 0)))


# ---------- the owner's page ----------
def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read(400_000)


def load():
    """(the page, what is wrong with it). A project without the page searches its things and its ledger."""
    if not os.path.isfile(PAGE):
        return {"same": [], "also": []}, []
    try:
        page = tomllib.loads(read(PAGE))
    except ValueError as e:
        return {"same": [], "also": []}, [f"docs/SEARCH.toml cannot be read: {e}"]
    same, also = page.get("same", []), page.get("also", [])
    wrong = [] if all(isinstance(g, list) and len(g) > 1 and all(isinstance(x, str) and x.strip() for x in g) for g in same) else [
        'same: write each group like ["Bitcoin", "BTC"], with at least two names']
    for a in also:
        if not a.get("kind") or not isinstance(a.get("files"), list) or a.get("one_line_is") not in ("a file", "a line"):
            wrong.append(f'[[also]] {a.get("kind", "without a kind")}: it needs kind, files = ["..."] and one_line_is = "a file" or "a line"')
    return {"same": [] if wrong else same, "also": [] if wrong else also}, wrong


# ---------- what there is ----------
def first_words(text):
    """What a page says it is: its heading and the first sentence under it, or the description that a role and an ability begin with."""
    head = re.match(r"---\n(.*?)\n---", text, re.S)
    said = dict(re.findall(r"^(name|description):\s*(.+)$", head[1], re.M)) if head else {}
    if said:
        return ": ".join(said[k].strip("\"' ") for k in ("name", "description") if k in said)
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    head = next((x.lstrip("# ") for x in lines if x.startswith("#")), "")
    said = next((x for x in lines if not x.startswith(("#", "|", "-", "`", ">", "<"))), "")
    return ". ".join(x.rstrip(".") for x in (head, said) if x)


def of_a_file(path, text):
    """(what is searched, what is shown) for one file: a program is what it says in its first lines."""
    if path.endswith(".py"):
        try:
            text = ast.get_docstring(ast.parse(text)) or ""
        except (SyntaxError, ValueError):
            text = ""
        return text, text.partition("\n")[0]
    if path.endswith(".toml"):
        try:
            card = tomllib.loads(text)
        except ValueError:
            card = {}
        return text, str(card.get("what") or first_words(text))
    if path.endswith(".sh"):
        said = [x.lstrip("# ") for x in text.splitlines()[1:12] if x.startswith("#")]
        return "\n".join(said), said[0] if said else ""
    return text, first_words(text)


def from_pages(also):
    """The files and lines that docs/SEARCH.toml names. A form (its name begins with _) is not a thing."""
    for a in also:
        for path in sorted({p for one in a["files"] for p in glob.glob(os.path.join(LAB, one), recursive=True) if os.path.isfile(p)}):
            rel, text = os.path.relpath(path, LAB), read(path)
            if os.path.basename(path).startswith("_") or "/_template/" in path:
                continue
            if a["one_line_is"] == "a file":
                text, said = of_a_file(path, text)
                yield {"kind": a["kind"], "name": rel, "text": text, "say": said, "where": rel}
                continue
            for n, line in enumerate(text.splitlines(), 1):
                said = line.strip().lstrip("-*| ").strip()
                if len(said) > 12 and not line.startswith("#") and not re.fullmatch(r"[\s|:-]+", line):
                    yield {"kind": a["kind"], "name": "", "text": said, "say": said, "where": f"{rel}:{n}"}


def everything(page):
    """Every line there is to find: the things of tools/index.py, the ledger of tools/ledger.py, and the owner's other pages."""
    out = []
    for sibling in ("index", "ledger"):
        if importlib.util.find_spec(sibling):          # a project may have taken only one of the two
            out += list(importlib.import_module(sibling).lines_to_find())
    out += list(from_pages(page["also"]))
    for n, x in enumerate(out):
        x["place"] = n
    return out


# ---------- the answer ----------
def show(x):
    line = f"{x['kind']:<9} {x['say']}"
    where = f"  [{x['where']}]" if x.get("where") and x["where"] not in x["say"] else ""
    return (line if len(line) + len(where) <= SHORT else line[:SHORT - len(where) - 3].rstrip() + "...") + where


def find(asked, page, kind=None, every=False):
    items = [x for x in everything(page) if kind in (None, x["kind"])]
    found = [x for score, x in rank(asked, items, page["same"]) if score >= ENOUGH]
    for x in found if every else found[:FEW]:
        print(show(x))
        if x.get("then"):
            print(" " * 10 + x["then"])
    if len(found) > FEW and not every:
        print(f"... and {len(found) - FEW} more. One more word makes the list shorter; --all shows every line")
    if not found:
        print(f'Nothing here about "{asked}", in {len(items)} lines. Try another name for it: this looks for words, not for meanings')
    return 0 if found else 1


def check():
    page, wrong = load()
    for x in wrong:
        print("FAIL  " + x)
    for a in page["also"]:
        missing = [one for one in a["files"] if not os.path.isdir(os.path.join(LAB, re.split(r"[*?\[]", one)[0].rpartition("/")[0]))]
        for one in missing:
            print(f"note  {a['kind']}: there is no folder for {one} yet")
    if not wrong:
        items = everything(page)
        kinds = sorted({x["kind"] for x in items})
        print(f"PASS  {len(items)} lines to find: " + ", ".join(f"{sum(x['kind'] == k for x in items)} {k}" for k in kinds))
    return 1 if wrong else 0


def main(a):
    a = list(a)
    if a == ["check"]:
        return check()
    every = "--all" in a
    kind = a[a.index("--in") + 1] if "--in" in a[:-1] else None
    if kind:
        del a[a.index("--in"):a.index("--in") + 2]
    asked = " ".join(x for x in a if x != "--all")
    if not words(asked) or any(x.startswith("--") for x in a if x != "--all"):
        print(__doc__)
        return 2
    page, wrong = load()
    for x in wrong:
        print("FAIL  " + x)
    return 1 if wrong else find(asked, page, kind, every)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
