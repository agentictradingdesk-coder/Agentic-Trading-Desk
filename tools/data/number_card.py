#!/usr/bin/env python3
"""A number and its card, always together: what was counted, over what time, what empty means, and how it must not be read.

usage: python3 tools/number_card.py show <number>                    the card
       python3 tools/number_card.py get <number> <subject> <when>    the card, the number, and whether it is a lot for this subject
       python3 tools/number_card.py check                            is every card whole and true, and has every column of the tables one?
why: book chapter 15. An agent reads a column's name, the name tells it a story, and the story is fluent. So whoever asks for a number
here gets the card first and the number after it, in one answer: a card on a shelf is a request, a card in the answer is a fence.
A card is docs/numbers/<column>.toml, made from docs/numbers/_FORM.toml; only the owner writes one. The tables are the project's
own (data/tables/<table>_YYYY-MM.csv: first the time, then a column with the subject, then one column for each reading).
"Is it a lot?" is answered against this subject's own values before that time, never later ones, in words with a fixed meaning:
normal (eight of ten are like this), high or low (one in ten is beyond it), unusual (one in a hundred), never before.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import ast
import csv
import glob
import operator
import os
import re
import sys
import tomllib

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import team  # noqa: E402

LAB = os.path.dirname(os.path.dirname(_TOOLFILE))
CARDS = os.path.join(LAB, "docs", "numbers")
FIELDS = [("what", "What it is"), ("over", "Over"), ("unit", "Unit"), ("range", "Goes from"), ("known", "Known"),
          ("empty_means", "Empty means")]
FEW = 30          # with fewer earlier values nobody can say what is normal
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.USub: operator.neg}


def cards():
    """{number: card} of docs/numbers, the empty form left out. A card that cannot be read holds only its error."""
    out = {}
    for p in sorted(glob.glob(os.path.join(CARDS, "*.toml"))):
        name = os.path.basename(p)[:-5]
        if name.startswith("_"):
            continue
        try:
            with open(p, "rb") as f:
                out[name] = tomllib.load(f)
        except tomllib.TOMLDecodeError as e:
            out[name] = {"error": str(e)}
    return out


def text(name, c):
    """The card as an agent reads it."""
    lines = [f"{name}, version {c.get('version', '?')}"]
    lines += [f"  {label:<14}{c.get(key, '(missing)')}" for key, label in FIELDS]
    lines += [f"  {w:<14}{m}" for w, m in c.get("words", {}).items()]
    lines += [f"  {'Never read as':<14}{x}" for x in c.get("never_read_as", [])]
    e = c.get("example", {})
    if e:
        lines.append(f"  {'Example':<14}" + ", ".join(f"{k} {v}" for k, v in e.get("with", {}).items()) + f": {e.get('gives')}")
    return "\n".join(lines)


def work_out(formula, values):
    """A formula of names, numbers, + - * / and brackets, worked out; anything else in it is refused."""
    def go(n):
        if isinstance(n, ast.Expression):
            return go(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.Name) and n.id in values:
            return values[n.id]
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](go(n.left), go(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS:
            return OPS[type(n.op)](go(n.operand))
        raise ValueError(f"the formula may hold names with a value, numbers, + - * / and brackets only: {formula!r}")
    return go(ast.parse(formula, mode="eval"))


def table_files(name):
    return sorted(glob.glob(os.path.join(LAB, "data", "tables", f"{name}_????-??.csv")))


def rows_of(name):
    for p in table_files(name):
        with open(p, newline="", encoding="utf-8") as f:
            yield from csv.DictReader(f)


def number(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def same(got, shown):
    """Is a worked-out value the one that is shown, as far as its places after the point go?"""
    return abs(got - float(shown)) <= 0.51 * 10 ** -len(str(shown).partition(".")[2])


def problems(name, c):
    """What is wrong with one card, in words."""
    if "error" in c:
        return [f"it cannot be read: {c['error']}"]
    out = [f"{key} is empty" for key, _ in FIELDS if not str(c.get(key, "")).strip()]
    if not c.get("never_read_as"):
        out.append("never_read_as is empty: how could somebody read this number wrongly?")
    e, table = c.get("example", {}), c.get("table", "")
    if "words" not in c:
        if not e.get("formula"):
            out.append("it has no example with a formula, so no program can check it")
        else:
            try:
                got = work_out(e["formula"], e.get("with", {}))
                if not same(got, e["gives"]):
                    out.append(f"its example gives {got:g}, and the card says {e['gives']}")
            except (ValueError, SyntaxError, ZeroDivisionError, KeyError) as x:
                out.append(f"its example cannot be worked out: {x}")
    if not table_files(table):
        return out + ([f"there is no table {table!r} in data/tables"] if table else ["it names no table"])
    return out + in_the_table(name, c, table)


def in_the_table(name, c, table):
    """Does the column hold what the card says: the words, the range, and the formula on every row that has its parts?"""
    out, strange, outside, wrong, seen = [], set(), 0, 0, 0
    e = c.get("example", {})
    parts = [n.id for n in ast.walk(ast.parse(e["formula"])) if isinstance(n, ast.Name)] if e.get("formula") else []
    for r in rows_of(table):
        if name not in r:
            return [f"the table {table!r} has no column {name}"]
        x = r[name]
        if x in ("", None):
            continue
        if "words" in c:
            strange |= {x} - set(c["words"])
            continue
        v = number(x)
        if v is None or not c.get("min", v) <= v <= c.get("max", v):
            outside += 1
        values = {p: number(r.get(p)) for p in parts}
        if v is not None and parts and None not in values.values():
            seen += 1
            try:
                wrong += not same(work_out(e["formula"], values), x)
            except ZeroDivisionError:
                wrong += 1
    if strange:
        out.append("the table has words that are not on the card: " + ", ".join(sorted(strange)[:5]))
    if outside:
        out.append(f"{outside} values are no number or outside min and max")
    if wrong:
        out.append(f"the card's formula gives something else in {wrong} of {seen} rows: the formula has changed, or the card")
    return out


def check():
    have, bad = cards(), 0
    for name, c in have.items():
        for x in problems(name, c):
            print(f"FAIL  docs/numbers/{name}.toml: {x}")
            bad += 1
    subjects = set(team.load(LAB)["question"]["subjects"])
    without = set()
    for p in glob.glob(os.path.join(LAB, "data", "tables", "*_????-??.csv")):
        with open(p, newline="", encoding="utf-8") as f:
            r = csv.reader(f)
            head, first = next(r, []), next(r, [])
        without |= {(os.path.basename(p)[:-12], h) for h, x in list(zip(head, first))[1:] if h not in have and x not in subjects}
    for table, h in sorted(without):
        print(f"FAIL  the column {h} of the table {table} has no card (docs/numbers/_FORM.toml): an agent will give it a meaning of its own")
        bad += 1
    print(f"\n{bad} FAIL" if bad else f"\nall PASS ({len(have)} cards)")
    return 1 if bad else 0


def lot(v, before):
    """Is it a lot? In one of the fixed words, against the subject's own earlier values."""
    if len(before) < FEW:
        return f"nobody can say yet: only {len(before)} earlier values"
    up, down = sum(x >= v for x in before) / len(before), sum(x <= v for x in before) / len(before)
    share, side = (up, "high") if up <= down else (down, "low")
    word = "never before" if share == 0 else "unusual" if share <= 0.01 else side if share <= 0.1 else "normal"
    return f"{word}: {share * 100:.0f} in 100 of its {len(before)} earlier values were this {side} or beyond"


def get(name, subject, when):
    c = cards().get(name)
    if not c:
        print(f"number_card: {name} has no card, so it is not used. Ask the owner for docs/numbers/{name}.toml", file=sys.stderr)
        return 1
    print(text(name, c) + "\n")
    before, found = [], None
    for r in rows_of(c.get("table", "")):
        t = next(iter(r.values()))
        if subject not in r.values():
            continue
        if t.startswith(when):
            found = (t, r.get(name))
            break
        if t < when and number(r.get(name)) is not None:
            before.append(number(r[name]))
    if not found:
        print(f"{subject}, {when}: there is no such row in the table {c.get('table')}. That means unknown, not zero")
        return 1
    if found[1] in ("", None):
        print(f"{subject}, {found[0]}: empty. {c.get('empty_means', '')}")
        return 0
    v = number(found[1])
    print(f"{subject}, {found[0]}: {found[1]}" + (f"\nIs it a lot? {lot(v, before)}" if v is not None else ""))
    return 0


def main(a):
    if a[:1] == ["check"] and len(a) == 1:
        return check()
    if a[:1] == ["show"] and len(a) == 2 and re.fullmatch(r"\w+", a[1]):
        c = cards().get(a[1])
        print(text(a[1], c) if c else f"{a[1]} has no card, so it is not used")
        return 0 if c else 1
    if a[:1] == ["get"] and len(a) == 4 and re.fullmatch(r"\w+", a[1]):
        return get(*a[1:])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
