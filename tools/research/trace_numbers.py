#!/usr/bin/env python3
"""The number tracer: every number on a page or in an answer traced to one cell of a table, with its label and unit.

usage: python3 tools/trace_numbers.py page   <page.html | http://127.0.0.1:PORT/route> --tables <dir>[,<dir>...] --dictionary <tsv> [--json <out>]
       python3 tools/trace_numbers.py answer <answer.txt | -> --tables <dir>[,<dir>...] --dictionary <tsv> [--json <out>]
why: book chapter 48;
     NumTrace (arXiv 2610.34887): most wrong numbers of analyst agents had the right value bound to the wrong thing.
Standalone: Python's standard library only; read tools/trace_numbers_README.md. Each number gets three verdicts:
  support  the cited table, row and column exist and the cell is not empty;
  value    the number shown equals the cell at the shown rounding (a percent shown as a fraction is named as a unit slip;
           a value that is another row's cell in the same column, such as yesterday's, names that row);
  binding  what the reader sees beside the number names the cell's row (each key part: a coin, a day), its column (the
           dictionary's name or one of its words) and its unit.
A number with no citation is UNTRACED. Dates, clock times and file names are not quantities, and are not traced.
Where the citation is: on a page, a span with data-src="<table file>|<key>|<column>" (data-kind="age" for an age in
seconds, worked out from the page's data-now and the cited time); in an answer, "[<table file> | <key> | <column>]"
right after the number. The key is the row's key columns (kind key in the dictionary) joined by spaces, in order.
The dictionary is a TSV: table (a file name pattern), column, kind (key, value, time, text), name, unit
(price, pct, bp, usd, count, s, date, time or empty), words (comma separated words that may name the column).
Prints one line per number and a count; exit 0 only when every number is TRACED, 1 otherwise, 2 on bad use.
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
import datetime as dt
import fnmatch
import html.parser
import json
import os
import re
import sys
import urllib.request

_MON = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
PERIOD = re.compile(r"[\w.-]*\.(?:csv|tsv|json|jsonl|parquet|md|txt|html|py)\b|\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?(?:\.\d+)?Z?)?"
                    r"|\b\d{4}-\d{2}\b|\b\d{1,2}:\d{2}(?::\d{2})?Z?\b"
                    r"|\b\d{1,2}(?:st|nd|rd|th)? " + _MON + r"(?: \d{4})?\b|\b" + _MON + r" \d{1,2}(?:st|nd|rd|th)?(?:,? \d{4})?\b"
                    r"|\b" + _MON + r" \d{4}\b")
# a number with letters right after it (50bp, 5s, 24h) is a number too (round 3 of the book's review: "Fee: 50bp" got no
# verdict); a run of letters and digits mixed (a hash, 3a2a102c) is not
NUMBER = re.compile(r"(?<![\w.])[-−]?\d[\d,]*(?:\.\d+)?(?=[A-Za-z]*(?!\w))")
CITE = re.compile(r"\[\s*([^\[\]|]+?)\s*\|\s*([^\[\]|]+?)\s*\|\s*([^\[\]|]+?)\s*\]")
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
UNIT_AFTER = {"pct": r"\s?(%|percent|per cent)", "bp": r"\s?(bp|basis points?)", "s": r"\s?(s|sec|secs|seconds?)\b"}
UNIT_HEADER = {"pct": "%", "bp": "bp", "usd": "usd", "s": "s"}


# ---------- the dictionary and the tables ----------
def read_dictionary(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for r in rows:
        r["words"] = [w.strip().lower() for w in (r.get("words") or "").split(",") if w.strip()]
    return rows


def columns_of(dictionary, table):
    return [r for r in dictionary if fnmatch.fnmatch(table, r["table"])]


class Tables:
    def __init__(self, dirs, dictionary):
        self.dirs, self.dictionary, self.cache = [d for d in dirs if d], dictionary, {}

    def path(self, table):
        if os.sep in table or table.startswith("."):
            return None
        for d in self.dirs:
            p = os.path.join(d, table)
            if os.path.isfile(p):
                return p
        return None

    def rows(self, table):
        if table not in self.cache:
            p = self.path(table)
            keys = [r["column"] for r in columns_of(self.dictionary, table) if r["kind"] == "key"]
            idx = {}
            if p and keys:
                with open(p, newline="") as f:
                    for row in csv.DictReader(f):
                        idx[" ".join((row.get(k) or "").strip() for k in keys)] = row
            self.cache[table] = (p, keys, idx)
        return self.cache[table]

    def subjects(self, table, i):
        """every value the i-th key column takes: the coins, for instance, so a clause naming another one is seen."""
        _, _, idx = self.rows(table)
        return {k.split(" ")[i] for k in idx if len(k.split(" ")) > i}


# ---------- small helpers ----------
def parse_num(s):
    s = s.replace("−", "-").replace(",", "")
    d = len(s.split(".", 1)[1]) if "." in s else 0
    return float(s), d


def parse_time(s):
    return dt.datetime.fromisoformat(s.strip().replace("Z", "+00:00"))


def is_date(s):
    return re.fullmatch(r"\d{4}-\d{2}-\d{2}", s) is not None


def is_time(s):
    return re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?Z?", s) is not None


def date_forms(day):
    y, m, d = int(day[:4]), int(day[5:7]), int(day[8:10])
    mon = MONTHS[m - 1]
    return [day, f"{d} {mon} {y}", f"{mon} {d}, {y}", f"{mon} {d} {y}", f"{d} {mon[:3]} {y}", f"{mon[:3]} {d}, {y}", f"{d} {mon}",
            f"{mon} {d}"]


def names_date(text, day):
    """a yearless form ('14 May', 'May 14') counts only when no year follows it: '14 May 2025' does not name 2026-05-14
    (round 3 of the book's review: a heading of 14 May 2025 passed a 2026 cell)."""
    low = text.lower()
    forms = date_forms(day)
    return any(re.search(r"(?<![\w-])" + re.escape(f.lower()) + r"(?![\w-])" + (r"(?!,?\s*\d{4})" if k >= len(forms) - 2 else ""), low)
               for k, f in enumerate(forms))


def _month_no(name):
    return [m[:3].lower() for m in MONTHS].index(name[:3].lower()) + 1


def dates_in(text):
    """every full date written: 2026-05-14, 14 May 2026, 14th May 2026, May 14, 2026, May 14 2026 (months long or short)."""
    found = set(re.findall(r"\d{4}-\d{2}-\d{2}", text))
    for m in re.finditer(r"\b(\d{1,2})(?:st|nd|rd|th)? (" + _MON + r")\.? (\d{4})\b", text, re.I):
        found.add(f"{m.group(3)}-{_month_no(m.group(2)):02d}-{int(m.group(1)):02d}")
    for m in re.finditer(r"\b(" + _MON + r")\.? (\d{1,2})(?:st|nd|rd|th)?,? (\d{4})\b", text, re.I):
        found.add(f"{m.group(3)}-{_month_no(m.group(1)):02d}-{int(m.group(2)):02d}")
    return found


def numbers(text):
    """(position, string) of each quantity in text: dates and clock times are left out."""
    masked = PERIOD.sub(lambda m: " " * len(m.group(0)), text)
    return [(m.start(), m.group(0).rstrip(",")) for m in NUMBER.finditer(masked)]


def has_word(text, words):
    low = text.lower()
    return any(re.search(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", low) for w in words)


# ---------- the three verdicts ----------
def support(tables, table, key, column):
    """(row, column entry, why)"""
    p, keys, idx = tables.rows(table)
    if not p:
        return None, None, f"support: no table {table}"
    entry = next((r for r in columns_of(tables.dictionary, table) if r["column"] == column), None)
    if not entry:
        return None, None, f"support: {table} has no column {column} in the dictionary"
    row = idx.get(" ".join(key.split()))
    if row is None:
        return None, None, f"support: {table} has no row {key}"
    if column not in row:
        return None, None, f"support: {table} has no column {column}"
    if (row.get(column) or "").strip() == "":
        return None, None, f"support: the cell {table} | {key} | {column} is empty"
    return row, entry, ""


def value_check(shown, cell, kind=None, now=None):
    try:
        v, d = parse_num(shown)
    except ValueError:
        return f"value: {shown!r} is not a number"
    if kind == "age":
        if not now:
            return "value: an age needs the page's time (data-now)"
        want = (now - parse_time(cell)).total_seconds()
        return "" if abs(v - want) <= 1.0 else f"value: the age shown is {shown} s, the cited time gives {want:.0f} s"
    try:
        c = float(cell)
    except ValueError:
        return f"value: the cell {cell!r} is not a number"
    tol = 0.5 * 10 ** -d + 1e-9
    if abs(v - c) <= tol:
        return ""
    if abs(v - c / 100) <= tol:
        return f"unit: {shown} is the cell {cell} divided by 100 (a percent shown as a fraction)"
    if abs(v - c * 100) <= tol:
        return f"unit: {shown} is the cell {cell} times 100 (a fraction shown as a percent)"
    return f"value: shown {shown}, the cell holds {cell}"


def found_elsewhere(tables, table, column, shown, key):
    """the other rows of the cited table whose cell in the cited column equals the number shown, at its rounding: when a
    value is wrong, where it most likely came from (yesterday's row, the next coin's row)."""
    try:
        v, d = parse_num(shown)
    except ValueError:
        return ""
    _, _, idx = tables.rows(table)
    tol = 0.5 * 10 ** -d + 1e-9
    hits = []
    for k, row in idx.items():
        try:
            if k != " ".join(key.split()) and abs(float(row.get(column) or "nan") - v) <= tol:
                hits.append(k)
        except ValueError:
            continue
    if not hits:
        return ""
    more = f" and {len(hits) - 3} more" if len(hits) > 3 else ""
    return f"; {shown} is the {column} of {', '.join(hits[:3])}{more} in {table}"


def binding(tables, table, key, entry, label, period_text, unit_text, clause=None):
    """'' when what the reader sees names the cell's row, column and unit; else why not. label: the row's label (page)
    or the sentence (answer); period_text: where the page or sentence names its day; clause: the words since the last
    citation (answer only)."""
    parts = key.split()
    _, keys, _ = tables.rows(table)
    for i, part in enumerate(parts):
        if is_date(part):
            if clause is not None:
                other = dates_in(clause) - {part}
                if other:
                    return f"binding: the words name {sorted(other)[0]}, the cell is {part}"
            if not (names_date(label, part) or names_date(period_text, part)):
                return f"binding: nothing beside the number names the day {part}"
        elif is_time(part):
            if part not in label and part not in period_text:
                return f"binding: nothing beside the number names the time {part}"
        else:
            if clause is not None:
                named = {s for s in tables.subjects(table, i) if re.search(r"(?<!\w)" + re.escape(s) + r"(?!\w)", clause)}
                if named and part not in named:
                    return f"binding: the words name {sorted(named)[0]}, the cell is {part}"
            if not re.search(r"(?<!\w)" + re.escape(part) + r"(?!\w)", label, re.I):
                return f"binding: the label {label.strip()[:40]!r} does not name {part}"
    col = entry["column"]
    base = col[:-len("_known_at")] if col.endswith("_known_at") else col
    centry = next((r for r in columns_of(tables.dictionary, table) if r["column"] == base), entry)
    words = [centry["name"].lower()] + centry["words"]
    where = clause if clause is not None else unit_text
    if not has_word(where, words):
        return f"binding: the words beside the number do not name the column {base} ({centry['name']})"
    return ""


SHOWN_UNIT = {"pct": r"%|\bper ?cent\b", "bp": r"\bbp\b|\bbasis points?\b", "s": r"\bs\b|\bsecs?\b|\bseconds?\b",
              "usd": r"\busd\b|\$", "eur": r"\beur\b|€", "gbp": r"\bgbp\b|£", "jpy": r"\bjpy\b|¥", "chf": r"\bchf\b",
              "cny": r"\bcny\b"}
SIGN_BEFORE = {"usd": "$", "eur": "€", "gbp": "£", "jpy": "¥"}   # a currency sign right before the number (€489.66)
SAME_UNIT = {"price": {"usd"}, "usd": {"usd"}}         # a price may be shown in usd or $; any other unit is its own


def shown_units(after, header, before=""):
    """the units the page shows for a number: right after it, as the whole of a bracket in its header ('Close (%)'), or as
    a currency sign right before it ('€489.66'). Units known: %, bp, s, usd or $, and EUR, GBP, JPY, CHF, CNY (round 3 of
    the book's review: a price under 'Close (EUR)' passed)."""
    found = {u for u, rx in SHOWN_UNIT.items() if re.match(r"\s?(" + rx + ")", after or "", re.I)}
    found |= {u for u, sign in SIGN_BEFORE.items() if re.search(re.escape(sign) + r"\s?[-−]?$", before or "")}
    for inner in re.findall(r"\(([^)]*)\)", header or ""):
        found |= {u for u, rx in SHOWN_UNIT.items() if re.fullmatch(r"\s*(" + rx + r")\s*", inner, re.I)}
    return found


def unit_check(unit, after, header, before=""):
    # a unit shown that is not the cell's own: a price under 'Close (%)' is a wrong binding even when its value is right
    # (round 2 of the book's review: the tracer passed 489.66 under 'Close (%)')
    wrong = shown_units(after, header, before) - SAME_UNIT.get(unit, {unit})
    if wrong:
        return f"binding: shown as {'/'.join(sorted(wrong))}, the cell's unit is {unit or 'none'}"
    if unit in UNIT_AFTER and re.match(UNIT_AFTER[unit], after or "", re.I):
        return ""
    if unit in UNIT_HEADER and re.search(r"\(\s*" + re.escape(UNIT_HEADER[unit]) + r"\s*\)", header or "", re.I):
        return ""
    if unit in ("pct", "bp", "s") or (unit == "usd" and False):
        return f"binding: the unit ({unit}) is not shown beside the number or in its header"
    return ""


def verdict(shown, cite, where, why):
    return {"shown": shown, "cite": cite, "where": where, "verdict": "FAIL" if why else "TRACED", "why": why or "value, binding, support"}


# ---------- pages ----------
class Page(html.parser.HTMLParser):
    VOID = {"meta", "link", "br", "img", "input", "hr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.texts, self.now = [], [], None
        self.nodes = []        # every element: dict(tag, attrs, text, parent index)
        self.cur = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "body" and a.get("data-now"):
            self.now = parse_time(a["data-now"])
        if tag in self.VOID:
            return
        node = {"tag": tag, "attrs": a, "text": [], "parent": self.cur[-1] if self.cur else None, "i": len(self.nodes)}
        self.nodes.append(node)
        self.cur.append(node["i"])

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        for k in range(len(self.cur) - 1, -1, -1):
            if self.nodes[self.cur[k]]["tag"] == tag:
                del self.cur[k:]
                return

    def handle_data(self, data):
        if any(self.nodes[i]["tag"] in ("script", "style", "title", "head") for i in self.cur):
            return
        for i in self.cur:
            self.nodes[i]["text"].append(data)
        self.texts.append((tuple(self.cur), data))


def _text(node):
    return " ".join("".join(node["text"]).split())


def _up(p, node, tag):
    while node is not None:
        if node["tag"] == tag:
            return node
        node = p.nodes[node["parent"]] if node["parent"] is not None else None
    return None


def _context(p, node):
    """(row label, column header, period text, nearby text) a reader sees for a number on a page."""
    td = _up(p, node, "td")
    table = _up(p, node, "table")
    heads = []
    if table is not None:
        cap = [n for n in p.nodes if n["tag"] == "caption" and _up(p, n, "table") is table]
        heads += [_text(c) for c in cap]
    h = [n for n in p.nodes if n["tag"] in ("h1", "h2") and n["i"] < node["i"]]
    if h:
        heads.append(_text(h[-1]))
    h1 = [n for n in p.nodes if n["tag"] == "h1"]
    period = " ".join(heads + [_text(x) for x in h1])
    if td is not None and table is not None:
        tr = _up(p, td, "tr")
        cells = [n for n in p.nodes if n["parent"] == tr["i"] and n["tag"] in ("td", "th")]
        col = cells.index(td) if td in cells else -1
        row_label = _text(cells[0]) if cells else ""
        head_rows = [n for n in p.nodes if n["tag"] == "tr" and _up(p, n, "thead") is not None and _up(p, n, "table") is table]
        header = ""
        if head_rows and col >= 0:
            hcells = [n for n in p.nodes if n["parent"] == head_rows[0]["i"] and n["tag"] in ("td", "th")]
            header = _text(hcells[col]) if col < len(hcells) else ""
        return row_label, header, period, header
    li = _up(p, node, "li") or _up(p, node, "p") or _up(p, node, "dd")
    near = _text(li) if li is not None else _text(node)
    if li is not None and li["tag"] == "dd":
        dts = [n for n in p.nodes if n["tag"] == "dt" and n["i"] < li["i"]]
        near = (_text(dts[-1]) + " " + near) if dts else near
    return near, "", period, near + " " + period


def _before(p, node):
    """the visible text right before an element, its last 3 characters (a currency sign)."""
    out = ""
    for path, data in p.texts:
        if node["i"] in path:
            break
        out = (out + data)[-3:]
    return out


def _after(p, node):
    """the visible text right after an element, up to 20 characters."""
    seen, out = False, ""
    for path, data in p.texts:
        if node["i"] in path:
            seen = True
            continue
        if seen:
            out += data
            if len(out) >= 20:
                break
    return out[:20]


def trace_page(page, table_dirs, dictionary, now=None):
    p = Page()
    p.feed(page)
    now = now or p.now
    tables = Tables(table_dirs, dictionary)
    out = []
    cited_nodes = set()
    for node in p.nodes:
        src = node["attrs"].get("data-src")
        if not src:
            continue
        cited_nodes.add(node["i"])
        shown = _text(node)
        parts = [x.strip() for x in src.split("|")]
        if len(parts) != 3:
            out.append(verdict(shown, src, "", "support: data-src is not <table>|<key>|<column>"))
            continue
        table, key, column = parts
        label, header, period, near = _context(p, node)
        where = f"row {label!r}, column {header!r}" if header else f"beside {label[:50]!r}"
        row, entry, why = support(tables, table, key, column)
        if not why:
            kind = node["attrs"].get("data-kind")
            why = value_check(shown, row[column], kind, now)
            if why.startswith("value: shown"):
                why += found_elsewhere(tables, table, column, shown, key)
            if not why:
                unit = "s" if kind == "age" else entry["unit"]
                # an age's unit is the s after it: the header's bracket names the unit of the column's value ('Volume (usd)')
                why = (binding(tables, table, key, entry, label, period, (header + " " + near))
                       or unit_check(unit, _after(p, node), "" if kind == "age" else header, _before(p, node)))
        out.append(verdict(shown, src, where, why))
    for path, data in p.texts:
        if any(i in cited_nodes for i in path):
            continue
        for _, n in numbers(data):
            node = p.nodes[path[-1]] if path else None
            out.append(verdict(n, "", f"in <{node['tag'] if node else '?'}> {' '.join(data.split())[:50]!r}", "untraced: a number with no source"))
    return out


# ---------- answers ----------
def sentences(text):
    """(start, end) of each sentence: a full stop, question or exclamation mark before a space and a capital, or a line end."""
    out, start = [], 0
    for m in re.finditer(r"(?<=[.!?])\s+(?=[A-Z(\"'])|\n+", text):
        out.append((start, m.start()))
        start = m.end()
    out.append((start, len(text)))
    return [(a, b) for a, b in out if text[a:b].strip()]


def trace_answer(text, table_dirs, dictionary):
    tables = Tables(table_dirs, dictionary)
    out = []
    for a, b in sentences(text):
        s = text[a:b]
        cites = list(CITE.finditer(s))
        plain = CITE.sub(lambda m: " " * len(m.group(0)), s)
        last_end = 0
        nums = numbers(plain)
        for pos, n in nums:
            nxt = next((c for c in cites if c.start() >= pos + len(n)), None)
            between = [x for x in nums if pos < x[0] and nxt is not None and x[0] < nxt.start()]
            if nxt is None or between:
                out.append(verdict(n, "", s.strip()[:80], "untraced: no citation right after the number"))
                continue
            table, key, column = (x.strip() for x in nxt.groups())
            prev = max([c.end() for c in cites if c.end() <= pos] or [0])
            clause = plain[prev:nxt.start()]
            row, entry, why = support(tables, table, key, column)
            if not why:
                why = value_check(n, row[column])
                if why.startswith("value: shown"):
                    why += found_elsewhere(tables, table, column, n, key)
                if not why:
                    after = plain[pos + len(n):nxt.start()]
                    why = binding(tables, table, key, entry, plain, plain, plain, clause) or unit_check(entry["unit"], after, "", plain[max(0, pos - 3):pos])
            out.append(verdict(n, f"{table}|{key}|{column}", s.strip()[:80], why))
            last_end = nxt.end()
        del last_end
    return out


# ---------- the command ----------
def summary(results):
    n = len(results)
    ok = sum(r["verdict"] == "TRACED" for r in results)
    return n, ok


def main(argv):
    if len(argv) < 2 or argv[0] not in ("page", "answer") or "--tables" not in argv or "--dictionary" not in argv:
        print(__doc__, file=sys.stderr)
        return 2
    mode, src = argv[0], argv[1]
    dirs = argv[argv.index("--tables") + 1].split(",")
    dictionary = read_dictionary(argv[argv.index("--dictionary") + 1])
    if src.startswith("http://127.0.0.1:") or src.startswith("http://localhost:"):
        with urllib.request.urlopen(src, timeout=30) as r:
            text = r.read().decode("utf-8", "replace")
    elif src == "-":
        text = sys.stdin.read()
    else:
        with open(src) as f:
            text = f.read()
    res = trace_page(text, dirs, dictionary) if mode == "page" else trace_answer(text, dirs, dictionary)
    for r in res:
        print(f"{r['verdict']:7s} {r['shown']:>12s}  {r['cite'] or '-'}  ({r['why']})  {r['where']}")
    n, ok = summary(res)
    print(f"trace_numbers: {ok} of {n} numbers traced" + (f" ({100 * ok / n:.1f}%)" if n else ""))
    if "--json" in argv:
        with open(argv[argv.index("--json") + 1], "w") as f:
            json.dump({"mode": mode, "source": src, "numbers": n, "traced": ok, "results": res}, f, indent=1)
    return 0 if ok == n else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
