#!/usr/bin/env python3
"""Check a report's facts table: every number its answer states is a row, and every row rechecks against its record.

usage: python3 tools/check_facts.py <report folder>          (the folder holds REPORT.md and FACTS.csv)
why: book chapter 51. The pattern is the check that the book's own team uses on its pages, with one kind of row added:
     a count of record lines.
FACTS.csv has one row per fact, with the columns
  id             F1, F2, ... (unique)
  fact           what it is, in a few words
  value          the number as the report prints it
  unit           count, usd, pct, ratio ... or - for a fact without a number
  source         the record it comes from, relative to the project (a ledger, a feed table)
  quote          for "quote": the words of the record that state it, copied exactly
  how            "quote": the value is in the quote, and the quote is in the source;
                 "= expression" over other rows' ids, recomputed here (+ - * / and brackets) and rounded as the value is
                 written (half up);
                 "count <regex>": the number of lines of the source that the regular expression finds
  does_not_show  what the fact does not show: the limit a sentence must not cross (never empty)
Checks: the columns; unique ids; the source is a file inside the project; each row as its "how" says; the limit is
written; and every number in the report's answer (dates, times, weeks and names with digits excepted) is the value of a
row. Prints FAIL lines (each names the row or the number), then the last line; exit 1 on any FAIL.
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
import csv
import os
import re
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import lines as checklines  # noqa: E402
import team  # noqa: E402

LAB = os.path.realpath(team.ROOT)
COLUMNS = ["id", "fact", "value", "unit", "source", "quote", "how", "does_not_show"]
line = checklines.line


def norm(num):
    s = str(num).replace(",", "").replace(" ", "").rstrip("%")
    try:
        return Decimal(s).normalize()
    except InvalidOperation:
        return None


def squash(s):
    return re.sub(r"\s+", " ", s).strip()


def compute(expr, values):
    if not re.fullmatch(r"[F\d\s.+\-*/()]+", expr):
        raise ValueError("only row ids, numbers and + - * / ( ) are allowed")
    env = {}
    for n in set(re.findall(r"\bF\d+\b", expr)):
        if n not in values or norm(values[n]) is None:
            raise ValueError(f"unknown or empty row {n}")
        env[n] = Decimal(str(values[n]))
    return eval(expr, {"__builtins__": {}}, env)  # noqa: S307  (checked above: ids, digits and arithmetic only)


def answer_numbers(report):
    txt = open(report).read()
    m = re.search(r"(?ms)^## Answer\s*$(.*?)(?=^## |\Z)", txt)
    body = m.group(1) if m else ""
    body = re.sub(r"\b\d{4}-\d{2}-\d{2}(T\d\d:\d\d(:\d\d)?)?\b|\b\d{4}-W\d{2}\b", " ", body)
    body = re.sub(r"\b[\w.-]*[A-Za-z_][\w.-]*\d[\w.-]*\b", " ", body)
    return [mm.group(0) for mm in re.finditer(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w])", body)]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = sys.argv[1].rstrip("/")
    path = os.path.join(folder, "FACTS.csv")
    if not os.path.isfile(path):
        line(False, f"{path} exists")
        print("1 FAIL")
        sys.exit(1)
    rows = list(csv.DictReader(open(path, newline="")))
    cols = list(rows[0].keys()) if rows else []
    line(cols == COLUMNS, f"FACTS.csv has the columns {', '.join(COLUMNS)}")
    ids = [r["id"] for r in rows]
    line(len(ids) == len(set(ids)), "every id is unique")
    values = {r["id"]: r["value"] for r in rows}
    texts = {}
    for r in rows:
        rid, src, val = r["id"], (r["source"] or "").strip(), (r["value"] or "").strip()
        full = os.path.realpath(os.path.join(LAB, src))
        ok_src = bool(src) and full.startswith(LAB + os.sep) and os.path.isfile(full)
        line(ok_src, f"{rid}: source {src!r} is a file inside the project")
        if not ok_src:
            continue
        how = (r["how"] or "quote").strip()
        if how.startswith("="):
            try:
                got = Decimal(str(compute(how[1:], values)))
                places = len(val.split(".")[1]) if "." in val else 0
                rounded = got.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
                line(norm(val) is not None and rounded == Decimal(val), f"{rid} ({r['fact']}): {how[:60]}... gives {rounded}, the row says {val}")
            except Exception as e:  # noqa: BLE001
                line(False, f"{rid} ({r['fact']}): {how[:60]} cannot be computed ({e})")
        elif how.startswith("count "):
            try:
                rx = re.compile(how[6:])
            except re.error as e:
                line(False, f"{rid}: the count's pattern is not a regular expression ({e})")
                continue
            n = sum(1 for l in open(full, errors="replace") if rx.search(l))
            line(str(n) == val, f"{rid} ({r['fact']}): the source has {n} such lines, the row says {val}")
        else:
            if full not in texts:
                texts[full] = squash(open(full, errors="replace").read())
            quote = squash(r["quote"] or "")
            line(bool(quote) and quote in texts[full], f"{rid} ({r['fact']}): the quote occurs word for word in {src}")
            if val and val != "-":
                inq = [norm(x) for x in re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?", quote)]
                line(norm(val) in inq, f"{rid} ({r['fact']}): the value {val} is in its quote")
        line(bool((r["does_not_show"] or "").strip()), f"{rid}: says what it does not show")
    report = os.path.join(folder, "REPORT.md")
    if os.path.isfile(report):
        known = {norm(v) for v in values.values() if norm(v) is not None}
        for n in answer_numbers(report):
            line(norm(n) in known, f"the answer's number {n} is the value of a row of FACTS.csv (a number nobody can trace)")
    checklines.passed_note()
    fails = checklines.counts["fail"]
    print("all PASS" if not fails else f"{fails} FAIL")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
