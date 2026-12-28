#!/usr/bin/env python3
"""Check a study's REPORT.md. Prints PASS/FAIL lines; exit 1 on any FAIL.

usage: python3 tools/check_report.py work/<study>
why: book chapter 42 (S2).
Checks the FORM of a report: an answer; a numbers table whose every row has a known unit, a source file that exists and
the command that made it; every percentage in the answer present in the table with the same value; a "not checked"
section; and every row taken from QUESTION.md named exactly as one of its settings, with that setting's value and unit
(chapter 7: book chapter 5, Q4 and addendum E).
Strict about form: each required section once, headings as '## Name', table rows starting with '|', percentages read
whole and compared as exact decimals (Skeptic's second review).
What it does NOT prove: that the answer's numbers are attached to the right rows (two shares can be swapped), or that
the program a command names exists and made the file. That is Tally's recount (docs/KNOWN_RISKS.md).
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
import os
import re
import sys
sys.path.insert(0, os.path.dirname(_TOOLFILE))
import lines as checklines  # noqa: E402  (failures always printed, passes only with --all: book chapter 4)
from decimal import Decimal, InvalidOperation

sys.path.insert(0, os.path.dirname(_TOOLFILE))
from check_question import read_settings, table_cells  # noqa: E402
import team  # noqa: E402

UNITS = set(team.load()["question"]["units"])


REQUIRED = ["answer", "numbers and where each came from", "what was not checked"]


def sections(txt):
    """Lines of each '## ' section (a repeated heading adds to the first), and the headings in their order."""
    out, order, cur = {}, [], None
    for line in txt.split("\n"):
        m = re.match(r"^## (.+?)\s*$", line)
        if m:
            cur = m.group(1).strip().lower()
            order.append(cur)
            out.setdefault(cur, [])
        elif cur:
            out[cur].append(line)
    return out, order


def dec(x):
    try:
        return Decimal(x.replace(",", ""))
    except InvalidOperation:
        return None


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    study = sys.argv[1]
    path = os.path.join(study, "REPORT.md") if os.path.isdir(study) else study
    study = os.path.dirname(os.path.abspath(path))
    raw = open(path).read()
    s, order = sections(raw)
    fails = []

    def check(ok, what):
        checklines.line(ok, what)
        if not ok:
            fails.append(what)

    # the report's exact shape: plain ASCII, line 1 '# <title>', only the three sections, nothing hidden or indented
    lines = raw.split("\n")   # newline only: other line-separator characters are refused below, never used as breaks
    check(bool(lines) and re.fullmatch(r"# \S.*", lines[0]) is not None, "line 1 is the title, '# <study>: report'")
    check([o for o in order if o in REQUIRED] == REQUIRED,
          "the sections come in this order: Answer, Numbers and where each came from, What was not checked")
    first = next((i for i, l in enumerate(lines) if l.startswith("## ")), len(lines))
    check(all(not l.strip() for l in lines[1:first]), "nothing between the title and the first section")
    for sec in REQUIRED:
        n = order.count(sec)
        check(n == 1, f"section '{sec}' is there once" + (f" (found {n})" if n != 1 else ""))
    for extra in sorted(set(order) - set(REQUIRED)):
        check(False, f"only the sections Answer, Numbers and where each came from, What was not checked (found '{extra}')")
    for no, line in enumerate(lines, start=1):
        bad_chars = sorted({c for c in line if not (" " <= c <= "~")})
        if bad_chars:
            check(False, f"line {no}: only plain ASCII characters (found " + ", ".join(f"U+{ord(c):04X}" for c in bad_chars) + ")")
        elif no > 1 and re.match(r"^\s*#", line) and not re.fullmatch(r"## \S.*[^#\s]", line):
            check(False, f"line {no}: after the title, headings are written '## Name' ({line.strip()[:40]})")
        elif line[:1] in (" ", "\t") and line.strip():
            check(False, f"line {no}: lines start at the left edge (an indented line can be a code block)")
        elif re.match(r"^(```|~~~)", line.strip()):
            check(False, f"line {no}: no code blocks in a report")
        elif "<!--" in line or "-->" in line or line.startswith("<") or re.search(r"&(#\d+|#[xX][0-9a-fA-F]+|[a-zA-Z]+);", line):
            check(False, f"line {no}: no HTML, entities or comments in a report")
        elif re.fullmatch(r"\s*[-=_*]{3,}\s*", line):
            check(False, f"line {no}: no underlined headings or rules")

    answer = "\n".join(s.get("answer", [])).strip()
    check(bool(answer), "the report starts with an answer")
    table = s.get("numbers and where each came from")
    check(table is not None, "the report has the table 'Numbers and where each came from'")
    rows, k, ended = [], 0, False
    for line in table or []:
        if not line.strip():
            ended = ended or k > 0      # a blank line ends the table
            continue
        if ended:
            check(False, f"the table's rows follow each other, with no blank line between: {line.strip()[:50]}")
            continue
        if "\\|" in line:
            check(False, f"no escaped pipes in the table: {line.strip()[:50]}")
            k += 1
            continue
        cells = table_cells(line)
        if k == 0:
            check(cells == ["name", "value", "unit", "file", "how"], "the table's first row is | name | value | unit | file | how |")
        elif k == 1:
            check(bool(cells) and len(cells) == 5 and all(re.fullmatch(r":?-{3,}:?", c) for c in cells), "the table's second row is |---|---|---|---|---|")
        elif cells is None:
            check(False, f"table rows start and end with '|': {line.strip()[:50]}")
        elif len(cells) != 5 or any(c == "" for c in cells):
            check(False, f"table row has five cells, none empty (name, value, unit, file, how): {line.strip()}")
        else:
            rows.append(cells)
        k += 1
    check(bool(rows), f"the table has number rows ({len(rows)})")
    for name, value, unit, f, how in rows:
        check(unit in UNITS, f"'{name}': unit '{unit}' is one of {sorted(UNITS)}")
        ok_value = re.fullmatch(r"unknown \(\S.*\)", value) is not None or re.fullmatch(r"-?\d+(\.\d+)?", value) is not None
        if unit == "count" and re.fullmatch(r"-?\d+(\.\d+)?", value) and not re.fullmatch(r"\d+", value):
            check(False, f"'{name}': a count is a whole number, not {value!r}")
        check(ok_value, f"'{name}': value '{value}' is a number or 'unknown (...)'")
        real_study = os.path.realpath(study)
        real_f = os.path.realpath(os.path.join(study, f))
        inside = (not os.path.isabs(f) and not f.startswith("~") and not os.path.normpath(f).startswith("..")
                  and real_f.startswith(real_study + os.sep))
        check(bool(f) and inside and os.path.isfile(os.path.join(study, f)),
              f"'{name}': source file '{f}' is a file inside the study folder, written relative to it")
        owner = how == "set by the owner"
        command = re.fullmatch(r"(python3?|bash|sh|Rscript|julia|node)\s+\S+.*|(\./|tools/)\S+.*", how) is not None
        check((owner and f == "QUESTION.md") or (command and f != "QUESTION.md"),
              f"'{name}': how is the command that made the file, or 'set by the owner' for a setting from QUESTION.md ({how!r})")
        mrun = re.fullmatch(r"(results/run_\d{3})\.csv", f)
        if mrun and command:
            cmdf = os.path.join(study, mrun.group(1) + ".cmd")
            saved = open(cmdf).read().strip() if os.path.isfile(cmdf) else None
            check(saved == how, f"'{name}': the command is the one saved in {mrun.group(1)}.cmd"
                  + ("" if saved is not None else " (no .cmd file next to the results)"))
    qpath = os.path.join(study, "QUESTION.md")
    qset = read_settings(qpath) if os.path.isfile(qpath) else []
    for name, value, unit, f, how in rows:
        if os.path.basename(f) != "QUESTION.md":
            continue
        check(f == "QUESTION.md", f"'{name}': a setting cites the study's own QUESTION.md, written exactly so (not {f!r})")
        # A row taken from the question carries the setting's own name, so it cannot carry another setting's value
        # (Skeptic, 1 Dec 2026; known risk 1, closed after the skills' paired test S4 showed the checks, not the
        # write-report skill, carry the report's form).
        named = [(n, v, u) for n, v, u in qset if n == name]
        if not named:
            check(False, f"'{name}': a row from QUESTION.md is named exactly as one of its settings ("
                  + (", ".join(n for n, v, u in qset) or "the question has no Settings table") + ")")
            continue
        n, v, u = named[0]
        check(u == unit and dec(v) is not None and dec(value) is not None and dec(v) == dec(value),
              f"'{name}': {value} {unit} is the setting's value and unit in QUESTION.md ({v} {u})")
    # percentages in the answer: written one way only (a plain number right before '%'), compared as exact decimals
    pct_rows = [dec(v) for n, v, u, f, h in rows if u == "pct" and re.fullmatch(r"-?\d+(\.\d+)?", v)]
    for m in re.finditer(r"%|\bper ?cent\b|\bpct\b", answer, re.I):
        pre = re.search(r"(?:^|[\s(])(-?(?:0|[1-9]\d*)(?:\.\d+)?) ?$", answer[:m.start()])
        # '1 100%', '1,100%', '1' and a line break before '100%': a digit group (three digits after a short group standing
        # alone, and separators), not one plain number.
        # '2025-09, 57.5%' is a month and a share (an agent's finding in the skills' paired test, 1 Dec 2026)
        if pre is not None and re.fullmatch(r"\d{3}(\.\d+)?", pre.group(1)) and re.search(r"(?:^|[\s(])\d{1,3}[\s,.]+$", answer[:pre.start(1)]):
            pre = None
        shown = answer[max(0, m.start() - 12):m.end()].replace("\n", " ")
        if pre is None:
            check(False, f"the answer writes percentages as plain numbers, like 58.0% (not '...{shown}')")
            continue
        val = dec(pre.group(1))
        check(any(val == p for p in pct_rows), f"the answer's {pre.group(1)}% is in the table as pct with the same value")
    notchecked = [l for l in s.get("what was not checked", []) if l.strip().startswith("-") and len(l.strip()) > 2]
    check(bool(notchecked), "'What was not checked' has at least one line")
    checklines.passed_note()
    print(f"\n{len(fails)} FAIL" if fails else "\nall PASS")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
