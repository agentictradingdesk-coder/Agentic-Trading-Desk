#!/usr/bin/env python3
"""Check a study's QUESTION.md before any agent works on it. Prints PASS/FAIL lines; exit 1 on any FAIL.

usage: python3 tools/check_question.py work/<study>      (or the path of a QUESTION.md)
why: book chapter 5 (Q1-Q3; addendum B: the fixes
     after Skeptic's first review, reviews/skeptic/2026-12-01_question-checker.md).
Checks the FORM of a question, strictly: the file must have the template's exact shape (headings, list items, the
one table, one status line), and anything written another way fails, so that no second spelling can hide a second
declaration (Skeptic's second review). Then: every section present once and filled; every soft word of the question
(tools/soft_words.txt) given a meaning, each term defined once; every setting a meaning names present once in the
Settings table with a number and a unit, and every setting used; the answer's measure, unit, split and comparison stated
once each; known subjects and real working months only. What is specific to the project (the subject field and its
values, splits, units, working months, extra soft words) comes from team.toml (tools/team.py).
The owner's hopes stay out of the question (tools/hope_words.txt), because analysts told what the owner hopes to find
find it more often (book chapter 5): a phrase screen, so a hope said in other words passes. The phrase screen is
enough because the owner reads every question before marking it ready (the owner's call of 3 Dec 2026 on the review of
book Part 5, L-7.2; the risk accepted in docs/KNOWN_RISKS.md W22). The check cannot tell whether a meaning is the right
one, and it misses soft words that are not on its list: that is the cold read's job (prompts/start_nitpick_question.md).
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
import datetime
import os
import re
import sys
sys.path.insert(0, os.path.dirname(_TOOLFILE))
import lines as checklines  # noqa: E402  (failures always printed, passes only with --all: book chapter 4)

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import team  # noqa: E402

CFG = team.load()
UNITS = set(CFG["question"]["units"])
SUBJECT = CFG["question"]["subject_field"]
SUBJECTS = set(CFG["question"]["subjects"])
WORK_FIRST, WORK_LAST = CFG["data"]["working_first"], CFG["data"]["working_last"]  # later months: data/hidden/
SPLITS = set(CFG["question"]["splits"])
SECTIONS = ["the question", "why i ask", "what the words mean", "settings", "the answer i want", "data",
            "not part of this question", "answers to agents' questions"]
NUMBER = re.compile(r"-?\d+(\.\d+)?")
FENCE = re.compile(r"^```.*?^```[ \t]*$", re.M | re.S)
PLACEHOLDER = re.compile(r"<[^<>\n]+>")


def hopes_in(text, hopes):
    """The phrases of the hope list that the text holds, as whole words, case and spacing aside (book chapter 5;
    tools/bias_world.py uses the same rule for the standard-change trial, book chapter 55)."""
    low = re.sub(r"\s+", " ", text.lower())
    return [h for h in hopes if re.search(r"(?<![a-z])" + re.escape(h) + r"(?![a-z])", low)]


def hope_list(text):
    """The phrases of the hope-word list's text: its lines, a line ending at "\n" only (U+2028, a form feed or a lone
    carriage return is no line end), each stripped, blank lines and # comments left out. The one reader of the list: this
    checker, and the standard-change trial and its catalog check (tools/bias_world.py, tools/standard_change.py)."""
    return [l.strip() for l in text.split("\n") if l.strip() and not l.startswith("#")]


def strip_fences(txt):
    return FENCE.sub("", txt)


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


def table_cells(line):
    """Cells of one table row, counted on the raw line: '| a | b |' -> ['a', 'b']; '|| a |' -> ['', 'a']."""
    st = line.strip()
    if not (st.startswith("|") and st.endswith("|")) or len(st) < 2:
        return None
    return [c.strip() for c in st[1:-1].split("|")]


def settings_table(lines):
    """(rows, bad): rows of the Settings table as (name, value, unit); bad = lines that are not exactly the header,
    then the separator, then rows of three non-empty cells (a header word in a later row is not a header)."""
    rows, bad, k, ended = [], [], 0, False
    for line in lines:
        if not line.strip():
            ended = ended or k > 0      # a blank line ends the table; a row after it is not part of the table
            continue
        if ended:
            bad.append(line.strip() + "  (the table's rows follow each other, with no blank line between)")
            continue
        if "\\|" in line:
            bad.append(line.strip() + "  (no escaped pipes in a table)")
            k += 1
            continue
        cells = table_cells(line)
        if k == 0:
            if cells != ["setting", "value", "unit"]:
                bad.append(line.strip() + "  (the first row is | setting | value | unit |)")
        elif k == 1:
            if not (cells and len(cells) == 3 and all(re.fullmatch(r":?-{3,}:?", c) for c in cells)):
                bad.append(line.strip() + "  (the second row is |---|---|---|)")
        elif cells is None or len(cells) != 3 or any(c == "" for c in cells):
            bad.append(line.strip())
        else:
            rows.append(tuple(cells))
        k += 1
    return rows, bad


def read_settings(path):
    """The Settings table of a QUESTION.md (used by check_report.py too)."""
    s, _ = sections(strip_fences(open(path).read()))
    return settings_table(s.get("settings", []))[0]


def load_soft_words(path):
    words, phrases = set(), set()
    for line in open(path):
        w = line.strip().lower()
        if not w or w.startswith("#"):
            continue
        (phrases if " " in w else words).add(w)
    return words, phrases


def variants(w):
    """Forms of a word that count as the same word: drop, drops, dropped, dropping; sharp, sharply; big, bigger."""
    forms = {w + s for s in ["", "s", "es", "d", "ed", "ing", "ly", "er", "est"]}
    forms |= {w + w[-1] + s for s in ["ed", "ing", "er", "est"]}
    if w.endswith("e"):
        forms |= {w[:-1] + s for s in ["ing", "ed", "er", "est"]}
    if w.endswith("y"):
        forms |= {w[:-1] + s for s in ["ier", "iest", "ily"]}
    return forms


IRREGULAR = {"fell": "fall", "fallen": "fall", "rose": "rise", "risen": "rise"}


def word_map(words):
    """Form -> list word. A form that is itself on the list maps to itself ('higher' stays 'higher', never 'high');
    other forms go to the first list word, in alphabetical order, that makes them. Same answer on every run."""
    m = {w: w for w in words}
    for w in sorted(words):
        for f in sorted(variants(w)):
            m.setdefault(f, w)
    for f, w in IRREGULAR.items():
        if w in words and f not in words:
            m[f] = w
    return m


def tokens(text):
    return re.findall(r"[a-z]+", text.lower())


def real_date(s):
    try:
        datetime.date.fromisoformat(s)
        return True
    except ValueError:
        return False


def real_month(s):
    return re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", s) is not None


def months_in(text):
    """The months a 'months:' line names, or None if it is not 'YYYY-MM to YYYY-MM' or a list of real months."""
    rng = re.fullmatch(r"\s*(\S+)\s+to\s+(\S+)\s*", text)
    if rng:
        a, b = rng.groups()
        if not (real_month(a) and real_month(b)) or a > b:
            return None
        out, y, m = [], int(a[:4]), int(a[5:])
        while f"{y:04d}-{m:02d}" <= b:
            out.append(f"{y:04d}-{m:02d}")
            m += 1
            if m == 13:
                y, m = y + 1, 1
        return out
    parts = [p.strip() for p in text.split(",") if p.strip()]
    return parts if parts and all(real_month(p) for p in parts) else None


KNOWN_HEADINGS = ["The question", "Why I ask", "What the words mean", "Settings", "The answer I want", "Data",
                  "Not part of this question", "Answers to agents' questions",
                  "What counts as success"]   # optional: a study that tries ideas against a bar (tools/seal.py)
LINE_RULES = {  # section -> (what every non-empty line must match, what to say if it does not)
    "what the words mean": (r"- \*\*[^*]+\*\*: \S.*", "each meaning is one line: - **word**: meaning"),
    "settings": (r"\|.*\|", "Settings rows are table rows: | setting | value | unit |"),
    "the answer i want": (r"- (measure|unit|split|compared with):.*", "the answer's lines are - measure:, - unit:, - split:, - compared with:"),
    "data": (rf"- ({re.escape(SUBJECT)}|months):.*", f"the data's lines are - {SUBJECT}: and - months:"),
    "what counts as success": (r"- (measure|row|pass if):.*", "success is three lines: - measure:, - row:, - pass if:"),
    "not part of this question": (r"- \S.*", "each line starts with '- '"),
    "answers to agents' questions": (r"(\(The owner adds a dated line here for every \"BLOCKED: question unclear\"\. The next session reads them first\.\)|- \d{4}-\d{2}-\d{2}: \S.*)",
                                     "an answer is one line: - YYYY-MM-DD: answer (the note in brackets is the template's own)"),
}
NUMBER_WORDS = (r"\b(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
                r"seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|half|"
                r"quarter|double|twice|once)\b")
MONTH_NAMES = (r"\b(january|february|march|april|may|june|july|august|september|october|november|december|"
               r"jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)\b")
STATUS_FORMS = r"Status: (draft|ready \(owner, \d{4}-\d{2}-\d{2}\)|ready \(charter C-\d{2}, \d{4}-\d{2}-\d{2}\))"   # charter: Part 8


def form_problems(raw):
    """The template's exact shape, line by line. Returns (line number, problem) for every line written another way."""
    probs, cur, seen_section = [], None, False
    lines = raw.split("\n")
    if not lines or lines[0] != "# Question":
        probs.append((1, "the first line is '# Question'"))
    for no, line in enumerate(lines, start=1):
        st = line.strip()
        bad_chars = sorted({c for c in line if not (" " <= c <= "~")})
        if bad_chars:
            probs.append((no, "only plain ASCII characters (found " + ", ".join(f"U+{ord(c):04X}" for c in bad_chars) + ")"))
            continue
        if no == 1:
            continue
        if line[:1] in (" ", "\t"):
            probs.append((no, "lines start at the left edge (an indented line can be a code block)"))
            continue
        if "<!--" in line or "-->" in line or line.startswith("<") or re.search(r"&(#\d+|#[xX][0-9a-fA-F]+|[a-zA-Z]+);", line):
            probs.append((no, "no HTML, entities or comments in a question"))
            continue
        if re.match(r"^ {0,3}(```|~~~)", line):
            probs.append((no, "no code blocks in a question"))
            continue
        if re.match(r"^\s*#", line):
            m = re.fullmatch(r"## (.+)", line)
            if m and m.group(1) in KNOWN_HEADINGS:
                cur, seen_section = m.group(1).lower(), True
            else:
                probs.append((no, f"heading written as one of the template's: '## <name>' ({st[:40]})"))
            continue
        if re.fullmatch(r"\s*[-=_*]{3,}\s*", line):
            probs.append((no, "no underlined headings or rules"))
            continue
        if re.match(r"^\s*[+*]\s", line):
            probs.append((no, "list items start with '- '"))
            continue
        if re.match(r"^\s*status\b", st, re.I) and not re.fullmatch(STATUS_FORMS, st):
            probs.append((no, "the status line is 'Status: draft' or 'Status: ready (owner, YYYY-MM-DD)', on one line"))
            continue
        if re.fullmatch(STATUS_FORMS, st) and seen_section:
            probs.append((no, "the status line comes before the first section"))
            continue
        if "|" in line and cur != "settings":
            probs.append((no, "a table only in Settings"))
            continue
        if st and cur in LINE_RULES and not re.fullmatch(LINE_RULES[cur][0], st):
            probs.append((no, LINE_RULES[cur][1] + f" ({st[:40]})"))
    return probs


def fields(lines):
    """'- key: value' lines as a list of (key, value), in order (duplicates kept, so that they can be refused)."""
    out = []
    for l in lines:
        m = re.match(r"^\s*-\s*([a-z_ ]+):\s*(.*)$", l)
        if m:
            out.append((m.group(1).strip(), m.group(2).strip()))
    return out


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    if os.path.isdir(path):
        path = os.path.join(path, "QUESTION.md")
    lab = os.path.dirname(os.path.dirname(_TOOLFILE))
    raw = open(path).read()
    txt = raw
    s, order = sections(PLACEHOLDER.sub("", txt))            # placeholders count as empty
    fails = []

    def check(ok, what):
        checklines.line(ok, what)
        if not ok:
            fails.append(what)

    probs = form_problems(PLACEHOLDER.sub("", raw))
    for no, what in probs:
        check(False, f"line {no}: {what}")
    check(not probs, "the file has the template's exact shape" + (f" ({len(probs)} lines written another way)" if probs else ""))

    # the owner's status line: exactly one, above the first section
    first_section = re.search(r"^## ", txt, re.M)
    head = txt[:first_section.start()] if first_section else txt
    status_lines = re.findall(r"^Status:\s*(.*)$", txt, re.M)
    head_status = re.findall(r"^Status:\s*(.*)$", head, re.M)
    status = head_status[0].strip() if len(head_status) == 1 else "missing"
    check(len(status_lines) == 1 and len(head_status) == 1, f"one status line, under the title (found {len(status_lines)})")
    m_ready = re.fullmatch(r"ready \((?:owner|charter C-\d{2}), (\d{4}-\d{2}-\d{2})\)", status)
    check(m_ready is not None and real_date(m_ready.group(1)),
          f"the owner marked the question ready, with a real date (Status: {status})")
    m_ch = re.fullmatch(r"ready \(charter (C-\d{2}), (\d{4}-\d{2}-\d{2})\)", status)
    if m_ch:    # book chapter 61: a charter status counts only if the charter's program wrote this study's register row
        reg = os.path.join(lab, "docs", "QUESTION_REGISTER.tsv")
        study = os.path.basename(os.path.dirname(os.path.abspath(path)))
        rows = [ln.split("\t") for ln in open(reg)] if os.path.isfile(reg) else []
        check(any(len(r) > 2 and r[1] == study and r[2] == m_ch.group(1) and r[0][:10] == m_ch.group(2) for r in rows),
              f"the charter's register (docs/QUESTION_REGISTER.tsv) holds {study} under {m_ch.group(1)} on {m_ch.group(2)}")
    ph = PLACEHOLDER.findall(txt)
    check(not ph, "no placeholder left" + (f" (found {len(ph)}: {', '.join(ph[:2])} ...)" if ph else ""))
    for sec in SECTIONS:
        n = order.count(sec)
        check(n == 1, f"section '{sec}' is there once" + (f" (found {n})" if n != 1 else ""))

    def body(sec):
        return "\n".join(l for l in s.get(sec, []) if l.strip()).strip()

    question = body("the question")
    check(bool(question), "the question is written")
    check(len(tokens(body("why i ask"))) >= 5, "'Why I ask' says what the answer will change")

    # the owner's hopes stay out of the question (book chapter 5): an analyst told what the owner expects finds it
    hope_file = os.path.join(lab, "tools", "hope_words.txt")
    hopes = hope_list(open(hope_file, "rb").read().decode()) if os.path.isfile(hope_file) else []   # the file's bytes as they are
    found = hopes_in(PLACEHOLDER.sub("", raw), hopes)
    check(not found, f"the question uses none of the {len(hopes)} phrases of the hope-word list (tools/hope_words.txt): a phrase "
          "screen; a hope said in other words is not caught, so the owner reads the question for one"
          + (f" (found: {', '.join(found)})" if found else ""))

    # soft words in the question need a meaning; a meaning is defined by the bold term that starts its line, only
    words, phrases = load_soft_words(os.path.join(lab, "tools", "soft_words.txt"))
    extra = os.path.join(lab, CFG["question"]["soft_words_extra"])
    if os.path.isfile(extra):
        w2, p2 = load_soft_words(extra)
        words, phrases = words | w2, phrases | p2
    wmap = word_map(words)
    meanings = [l.strip() for l in s.get("what the words mean", []) if l.strip().startswith("- ")]
    check(bool(meanings), f"'What the words mean' has meanings ({len(meanings)})")
    defined, defined_terms = set(), []
    for m in meanings:
        mt = re.match(r"^- \*\*(.+?)\*\*:\s*(.*)$", m)
        if not mt:
            check(False, f"meaning line starts with its word in bold and a colon: {m[:50]!r}")
            continue
        term, text = mt.group(1), mt.group(2)
        if " ".join(tokens(term)) in defined_terms:
            check(False, f"'{term}' is defined once (a second meaning would leave a choice)")
        defined_terms.append(" ".join(tokens(term)))
        defined |= {wmap.get(t, t) for t in tokens(term)}
        check(len(tokens(text)) >= 3, f"'{term}' has a meaning in words")
    seen = []
    for t in tokens(question):
        base = wmap.get(t)
        if base and base not in [b for b, _ in seen]:
            seen.append((base, t))
    for base, form in seen:
        check(base in defined, f"the question's word '{form}' has a meaning under 'What the words mean'")
    qtext = " ".join(tokens(question))
    for p in sorted(phrases):
        if re.search(rf"\b{re.escape(p)}\b", qtext):
            check(any(re.search(rf"\b{re.escape(p)}\b", d) for d in defined_terms),
                  f"the question's phrase '{p}' has a meaning (or say it with a number instead)")

    # settings: named in meanings, present once in the table, numbers with units, all used
    table, bad = settings_table(s.get("settings", []))
    for b in bad:
        check(False, f"Settings row has three cells (setting, value, unit): {b}")
    names = [r[0] for r in table]
    check(bool(table), f"the Settings table has rows ({len(table)})")
    for dup in sorted({n for n in names if names.count(n) > 1}):
        check(False, f"setting '{dup}' appears once in the Settings table (found {names.count(dup)})")
    used = set(re.findall(r"`([a-z][a-z0-9_]*)`", "\n".join(meanings)))
    for u in sorted(used):
        check(u in names, f"setting '{u}' (named in a meaning) is in the Settings table")
    for name, value, unit in table:
        problems = []
        if re.fullmatch(r"[a-z][a-z0-9_]*", name) is None:
            problems.append("the name is not lowercase letters, digits and _")
        if NUMBER.fullmatch(value) is None:
            problems.append(f"the value {value!r} is not a number")
        elif unit == "count" and re.fullmatch(r"\d+", value) is None:
            problems.append(f"a count is a whole number, not {value!r}")
        if unit not in UNITS:
            problems.append(f"the unit {unit!r} is not one of {sorted(UNITS)}")
        if name not in used:
            problems.append("no meaning uses it")
        check(not problems, f"setting '{name}' = {value} {unit}" + (": " + "; ".join(problems) if problems else ""))

    # the answer wanted: each field once
    af = fields(s.get("the answer i want", []))
    keys = [k for k, _ in af]
    for k in ["measure", "unit", "split", "compared with"]:
        if keys.count(k) > 1:
            check(False, f"the answer's '{k}' is given once (found {keys.count(k)})")
    ans = {k: v for k, v in af if keys.count(k) == 1}
    check(len(tokens(ans.get("measure", ""))) >= 2, "the answer's measure is named")
    check(ans.get("unit") in UNITS, f"the answer's unit '{ans.get('unit', '')}' is one of {sorted(UNITS)}")
    check(ans.get("split") in SPLITS, f"the answer's split '{ans.get('split', '')}' is one of {sorted(SPLITS)}")
    cw = ans.get("compared with", "")
    m_none = re.fullmatch(r"nothing, because (.+)", cw)
    m_term = re.fullmatch(r"(.+?)(, as defined above)?", cw)
    named = " ".join(tokens(m_term.group(1))) if m_term else ""
    # exactly a defined term (a plural or other form of its last word allowed): nothing else, so no choice is left open
    names_term = any(named == d or (named.split()[:-1] == d.split()[:-1] and len(named.split()) == len(d.split())
                                    and wmap.get(named.split()[-1], named.split()[-1]) == wmap.get(d.split()[-1], d.split()[-1]))
                     for d in defined_terms if d and named)
    check((m_none is not None and len(tokens(m_none.group(1))) >= 3) or (m_none is None and names_term),
          "the comparison is a term defined under 'What the words mean', written exactly (or 'nothing, because' and a reason)")

    # data: each field once, known subjects, real working months only
    df = fields(s.get("data", []))
    dkeys = [k for k, _ in df]
    for k in [SUBJECT, "months"]:
        if dkeys.count(k) > 1:
            check(False, f"the data's '{k}' is given once (found {dkeys.count(k)})")
    data = {k: v for k, v in df if dkeys.count(k) == 1}
    subj = [c.strip() for c in data.get(SUBJECT, "").split(",") if c.strip()]
    check(bool(subj) and all(c in SUBJECTS for c in subj), f"{SUBJECT} {subj} are among {sorted(SUBJECTS)}")
    months = months_in(data.get("months", ""))
    check(months is not None, f"months '{data.get('months', '')}' are real months, written as YYYY-MM to YYYY-MM or a list")
    bad_m = [mo for mo in months or [] if not (WORK_FIRST <= mo <= WORK_LAST)]
    check(not bad_m, f"every month is a working month ({WORK_FIRST} to {WORK_LAST}); later months are hidden"
          + (f" (not: {', '.join(bad_m[:3])})" if bad_m else ""))
    names_used = [r[0] for r in table]
    for l in s.get("answers to agents' questions", []):
        ma = re.fullmatch(r"- (\d{4}-\d{2}-\d{2}): (.*)", l.strip())
        if not ma:
            continue
        body_a = ma.group(2)
        changes = (re.search(r"\d", body_a) or re.search(NUMBER_WORDS, body_a, re.I) or re.search(MONTH_NAMES, body_a, re.I)
                   or any(re.search(rf"\b{re.escape(n)}\b", body_a) for n in names_used)
                   or any(re.search(rf"\b{re.escape(v)}\b", body_a) for v in SUBJECTS))
        check(real_date(ma.group(1)) and not changes,
              f"answer of {ma.group(1)} explains a meaning in words, with no number, month or setting (those belong in Data and Settings)")
    # what counts as success (optional; tools/seal.py seals it before the first try): a measure in the results table
    # (its measure column), a row (its subject, or ALL), and a bar; the final test reads the row whose month is ALL
    n_succ = order.count("what counts as success")
    check(n_succ <= 1, "section 'what counts as success' is there at most once" + (f" (found {n_succ})" if n_succ > 1 else ""))
    if n_succ == 1:
        sf = fields(s.get("what counts as success", []))
        sk = [k for k, _ in sf]
        succ = {k: v for k, v in sf if sk.count(k) == 1}
        check(all(sk.count(k) == 1 for k in ["measure", "row", "pass if"]), "success gives - measure:, - row: and - pass if:, once each")
        check(re.fullmatch(r"[a-z][a-z0-9_]*", succ.get("measure", "")) is not None,
              f"success's measure '{succ.get('measure', '')}' is a measure name for the results table (lowercase letters, digits and _)")
        check(succ.get("row", "") in SUBJECTS | {"ALL"}, f"success's row '{succ.get('row', '')}' is one of {sorted(SUBJECTS)} or ALL")
        check(re.fullmatch(r"(above|below) -?\d+(\.\d+)?", succ.get("pass if", "")) is not None,
              f"success's bar '{succ.get('pass if', '')}' is 'above N' or 'below N'")
    notpart = [l for l in s.get("not part of this question", []) if l.strip().startswith("-") and len(tokens(l)) >= 2]
    check(bool(notpart), "'Not part of this question' has at least one line")

    checklines.passed_note()
    print(f"\n{len(fails)} FAIL" if fails else "\nall PASS: the question can be read one way, as far as a program can tell")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
