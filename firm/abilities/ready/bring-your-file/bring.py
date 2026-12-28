#!/usr/bin/env python3
"""The program of bring-your-file. It turns the export of your own system into the table that an ability needs. Nothing is dropped in silence, nothing is guessed.

  python3 bring.py join  all.csv prices/*.csv                                   one file for each name? This makes one of them, with the name of each file in front
  python3 bring.py look  export.csv what-orders-cost.orders                     what is needed, and what is in your file? Writes needs.csv, first_rows.csv, your_file.txt and how.txt
  python3 bring.py check export.csv what-orders-cost.orders map.csv             can every row be read like this?
  python3 bring.py same  export.csv what-orders-cost.orders map.csv second.csv  do two maps give the same table?
  python3 bring.py write export.csv what-orders-cost.orders map.csv             writes ready.csv and facts.csv. Next month the same map does it again, without any AI
"""
HOW = """map.csv has three columns: column, theirs, how. One row for every column in needs.csv.

theirs   the title in the file, or a small sum of titles, worked out from left to right: Commission / Qty / Price

how      one of these, or several with a comma in between
  as it is                             words, names and numbers of an order
  day month year                       the order in which the days are written. Also: month day year, or: year month day
  1,234.56                             how the numbers are written. Or: 1.234,56
  times 100                            the unit is another one. Also: divided by 100
  percent of all                       each number as a share of the whole column
  without minus                        the sign goes away
  the other sign                       minus becomes plus, and plus becomes minus
  minus for a buy                      the sign comes from the side
  B = buy, S = sell                    what the words of the file mean
  minus is sell                        for the side: the sign of a number says it
  first word                           ABC US Equity becomes ABC
  row number                           the file has no numbers of its own
  always 0.01                          the same in every row. theirs stays empty
  not there                            the file does not have it. Only for a column that does not have to be there

Rows that do not count, like a line with the total: one more row with the column (leave out). theirs is a title, and how is: empty, or: is Total
One column for each name, with the prices below? Then theirs is (the titles) for the name, and (the cells) for the price. Days without a price: (leave out), (the cells), empty
"""
import csv
import datetime
import functools
import io
import os
import re
import sys
import zipfile
from collections import Counter
from xml.etree import ElementTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
OUT, TITLES, CELLS = "(leave out)", "(the titles)", "(the cells)"
FORMS = ("1,234.56", "1.234,56")
TODAY = datetime.date.today()


def needs(need):
    """the columns that an ability wants: [(column, kind, may it be missing, may a cell be empty, what)]"""
    from keeper.settings import Ability
    name, _, given = need.partition(".")
    places = [os.path.join(HERE, ".."), *(os.environ.get("ABILITIES") or "").split(os.pathsep), os.path.join("..", "..", "abilities"), os.path.join("..", "..", "..", "abilities")]
    folder = next((os.path.join(p, name) for p in places if p and os.path.isfile(os.path.join(p, name, "ability.toml"))), None)
    if not folder:
        sys.exit(f"There is no ability {name!r}. need looks like: what-orders-cost.orders")
    a = Ability(folder)
    if given not in a.columns:
        sys.exit(f"{name} has no table {given!r}. It has: {', '.join(f'{name}.{k}' for k in a.columns) or 'none'}")
    return a.columns[given]


# ---------------------------------------------------------------- your file
def excel(path):
    """the first sheet with a table in an Excel file. An .xlsx is a zip with XML in it, so nothing has to be installed. A day is only a number in there, and its style says that it is one"""
    end = lambda node, tag: [n for n in node.iter() if n.tag.rsplit("}", 1)[-1] == tag]                                           # noqa: E731
    with zipfile.ZipFile(path) as z:
        page = lambda name: ElementTree.fromstring(z.read(name)) if name in z.namelist() else ElementTree.Element("nothing")     # noqa: E731
        strings = ["".join(t.text or "" for t in end(s, "t")) for s in end(page("xl/sharedStrings.xml"), "si")]
        style, book = page("xl/styles.xml"), page("xl/workbook.xml")
        own = {f.get("numFmtId"): re.sub(r'"[^"]*"|\[[^\]]*\]|\\.', "", f.get("formatCode", "")) for f in end(style, "numFmt")}
        kinds = [x.get("numFmtId", "0") for part in end(style, "cellXfs") for x in end(part, "xf")]
        is_day = lambda k: re.search("[ymdhs]", own[k], re.I) if k in own else int(k) in {*range(14, 23), *range(27, 37), *range(45, 48), *range(50, 59)}     # noqa: E731
        days = {str(i) for i, k in enumerate(kinds) if is_day(k)}
        zero = datetime.datetime(1904, 1, 1) if any(p.get("date1904") in ("1", "true") for p in end(book, "workbookPr")) else datetime.datetime(1899, 12, 30)
        where = {r.get("Id"): r.get("Target").lstrip("/") for r in end(page("xl/_rels/workbook.xml.rels"), "Relationship")}
        sheets = [(s.get("name"), next((v for k, v in s.attrib.items() if k.endswith("}id")), "")) for s in end(book, "sheet")]
        for name, key in sheets:
            target, rows = where.get(key, ""), []
            for r in end(page(target if target.startswith("xl/") else "xl/" + target), "row"):
                cells = {}
                for n, c in enumerate(end(r, "c")):
                    letters = re.match("[A-Z]+", c.get("r", ""))
                    at = functools.reduce(lambda a, b: a * 26 + ord(b) - 64, letters[0], 0) - 1 if letters else n
                    value, kind = "".join(v.text or "" for v in end(c, "v")), c.get("t", "n")
                    if kind == "s" and value:
                        value = strings[int(value)]
                    elif kind == "inlineStr":
                        value = "".join(t.text or "" for t in end(c, "t"))
                    elif kind == "n" and value and c.get("s") in days:
                        value = (zero + datetime.timedelta(seconds=round(float(value) * 86400))).isoformat(" ").replace(" 00:00:00", "")
                    cells[at] = value.strip()
                if any(cells.values()):
                    rows.append((int(r.get("r", len(rows) + 1)), [cells.get(i, "") for i in range(max(cells) + 1)]))
            if sum(sum(bool(c) for c in r) > 1 for _, r in rows) > 1:
                wide = max(len(r) for _, r in rows)
                return [(k, r + [""] * (wide - len(r))) for k, r in rows], f"An Excel file. This is its sheet {name!r}" + (f". It also has: {', '.join(repr(s) for s, _ in sheets if s != name)}" if len(sheets) > 1 else "")
    sys.exit("There is no table in this Excel file.")


class Table:
    """your export, as it is: titles, and rows = [(number of the row in the file, cells)]"""

    def __init__(self, path):
        with open(path, "rb") as fh:
            raw = fh.read()
        if raw[:4] == b"PK\x03\x04":
            rows, self.kind = excel(path)
            wide = len(rows[0][1])
        elif raw[:4] == b"\xd0\xcf\x11\xe0":
            sys.exit("This is an old Excel file (.xls). Save it as .xlsx or as .csv first.")
        else:
            rows, wide, self.kind = self.text(raw)
        clean = [(k, r) for k, r in rows if len(r) == wide]
        at = next((i for i, (_, r) in enumerate(clean) if sum(bool(c) for c in r) > wide * 0.7 and not any(re.search(r"\d", c) and re.fullmatch(r"[\d\s.,:/%€$£+-]+", c) for c in r)), None)
        if at is None:
            sys.exit("No row looks like titles. The first row of the table has to say what each column is.")
        first, seen, use = clean[at][0], Counter(), []
        body = [(k, r + [""] * (wide - len(r))) for k, r in rows if k > first]
        self.titles = []
        for i, c in enumerate(clean[at][1]):
            if c or any(r[i] for _, r in body):
                c = c or f"(no title {i + 1})"
                seen[c] += 1
                self.titles.append(c if seen[c] == 1 else f"{c} ({seen[c]})")
                use.append(i)
        self.above = [" ".join(c for c in r if c) for k, r in rows if k < first]
        self.rows = [(k, [r[i] for i in use]) for k, r in body] if len(use) < wide else body

    @staticmethod
    def text(raw):
        text = ""
        for code in ("utf-16",) if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8-sig", "cp1252", "latin-1"):
            try:
                text = raw.decode(code)
                break
            except UnicodeDecodeError:
                continue
        cut = lambda text, sep: [(k, [c.strip() for c in r]) for k, r in enumerate(csv.reader(io.StringIO(text, newline=""), delimiter=sep), 1) if any(map(str.strip, r))]      # noqa: E731
        begin, best = "".join(text.splitlines(True)[:2000]), (0,)
        for sep in ",;\t|":                                                  # the one that cuts most rows into the same number of cells
            sizes = Counter(len(r) for _, r in cut(begin, sep) if len(r) > 1)
            wide, many = sizes.most_common(1)[0] if sizes else (0, 0)
            best = max(best, (many * wide, sep, wide), key=lambda x: x[0])
        if not best[0]:
            sys.exit("This is not a table: no row can be cut into columns.")
        _, sep, wide = best
        return cut(text, sep), wide, f"A text file with {({',': 'commas', ';': 'semicolons', '|': 'lines'}).get(sep, 'tabs')} between the cells"


# ---------------------------------------------------------------- one cell
@functools.lru_cache(maxsize=300000)
def number(text, form):
    """86,66 is a number when numbers are written like 1.234,56, and none when they are written like 1,234.56"""
    t = re.sub(r"[\s'€$£%]|\b(EUR|USD|GBP|CHF)\b", "", text.replace("\u2212", "-").replace("\u00a0", ""))
    t = "-" + t[1:-1] if re.fullmatch(r"\(.+\)", t) else "-" + t[:-1] if t.endswith("-") else t
    big, small = (".", ",") if form == FORMS[1] else (",", ".")
    if not re.search(r"\d", t) or not re.fullmatch(rf"[+-]?(\d+|\d{{1,3}}(\{big}\d{{3}})+)?(\{small}\d*)?([eE][+-]?\d+)?", t):
        raise ValueError(f"{text!r} is no number" + (f" that is written like {form}" if re.search(r"\d", text) else ""))
    return float(t.replace(big, "").replace(small, "."))


def both_ways(text):
    """how this number can be written: only like 1,234.56, only like 1.234,56, or both ('1.200' is 1.2 or 1200)"""
    can = {}
    for form in FORMS:
        try:
            can[form] = number(text, form)
        except ValueError:
            pass
    return can


@functools.lru_cache(maxsize=100000)
def day(text, order):
    parts = [p for p in re.findall(r"\d+|[A-Za-z]{3,}", text) if p.isdigit() or p[:3].lower() in MONTHS]
    if re.fullmatch(r"\d{8}", text):
        parts = [text[:4], text[4:6], text[6:8]] if order.startswith("year") else [text[:2], text[2:4], text[4:8]]
    got = {what: int(p) if p.isdigit() else MONTHS.index(p[:3].lower()) + 1 if what == "month" else 0 for what, p in zip(order.split(), parts)}
    try:
        return datetime.date(got["year"] + (2000 if got["year"] < 100 else 0), got["month"], got["day"])
    except (KeyError, ValueError):
        raise ValueError(f"{text!r} is no day that is written {order}") from None


def plain(x):
    return (f"{x:.10f}".rstrip("0").rstrip(".") if "." in f"{x:.10f}" else str(x)) if x == x else ""


def short(x):
    return f"{x:,.2f}" if abs(x) >= 1000 else f"{x:.4f}".rstrip("0").rstrip(".") if abs(x) >= 1 or not x else f"{x:.4g}"


class Rule:
    """one row of map.csv: how one column is made"""

    def __init__(self, r, titles, want, wide):
        _, self.kind, _, self.empty, self.what = want
        self.column, theirs, plain_ = r["column"], r["theirs"], ("as it is", "without minus", "the other sign", "minus is sell", "minus for a buy", "first word", "row number", "percent of all")
        self.how, self.words, self.always, self.factor, self.order, self.form, self.at, self.ops, self.zero, self.known = set(), {}, None, 1.0, None, None, [], [], 0, {}
        for h in filter(None, (h.strip() for h in re.split(r",\s+|;\s*", r["how"]))):
            low = h.lower()
            m = re.fullmatch(r"(times|divided by) ([\d.]+)", low)
            if sorted(low.split()) == ["day", "month", "year"]:
                self.order = " ".join(low.split())
            elif h in FORMS:
                self.form = h
            elif m and float(m[2]):
                self.factor *= float(m[2]) if m[1] == "times" else 1 / float(m[2])
            elif low.startswith("always "):
                self.always = h[7:].strip()
            elif re.fullmatch(r"[^=]+ = [^=]+", h):
                a, b = h.split(" = ")
                self.words[a.strip().lower()] = b.strip()
            elif low in plain_:
                self.how.add(low)
            else:
                raise ValueError(f"{self.column}: I do not know how = {h!r}. how.txt says what it can be")
        if self.always is not None or "row number" in self.how:
            return
        parts = [theirs] if theirs in titles else re.split(r" ([*/+-]) ", theirs)
        for t in parts[0::2]:
            if t not in titles and not (wide and t in (TITLES, CELLS)):
                raise ValueError(f"{self.column}: there is no title {t!r} in the file. There is: {', '.join(titles[:40])}")
            self.at.append(titles.index(t) if t in titles else len(titles) + (t == CELLS))
        self.ops = parts[1::2]
        self.counts = self.kind in ("number", "price", "percent") or "minus is sell" in self.how
        if self.kind == "day" and not self.order:
            raise ValueError(f"{self.column}: how are the days written? how = day month year, or month day year, or year month day")
        if self.counts and not self.form:
            raise ValueError(f"{self.column}: how are the numbers written? how = 1,234.56 or 1.234,56")

    def make(self, cells, k):
        """the cell of the new table"""
        if self.always is not None:
            return self.always
        if "row number" in self.how:
            return str(k)
        texts = [cells[i] for i in self.at]
        if not any(texts):
            return ""
        if self.kind == "day":
            return day(texts[0], self.order).isoformat()
        if self.counts:
            got = [number(t, self.form) if t else 0.0 for t in texts]
            self.zero += not all(texts)
            x = got[0]
            for op, y in zip(self.ops, got[1:]):
                x = x * y if op == "*" else x + y if op == "+" else x - y if op == "-" else x / y if y else 0.0 if not x else float("nan")
            if "minus is sell" in self.how:
                return "sell" if x < 0 else "buy"
            return plain((abs(x) if "without minus" in self.how else -x if "the other sign" in self.how else x) * self.factor + 0.0)
        text = " ".join(filter(None, texts))
        if self.words:
            if text.lower() not in self.words:
                raise ValueError(f"{text!r}: what does it mean? how says it only for {', '.join(self.words)}")
            text = self.words[text.lower()]
        return text.split()[0] if "first word" in self.how else text

    def right(self, v):
        """what this column can never be"""
        if not v:
            if not self.empty:
                raise ValueError("it is empty")
        elif self.kind == "side":
            may = re.findall(r"\b(buy|sell|long|short)\b", self.what) or ["buy", "sell"]
            if v not in may:
                raise ValueError(f"{v!r} is not {' or '.join(may)}. Say what the words of the file mean: B = {may[0]}, S = {may[1]}")
        elif self.kind == "day" and v > (TODAY + datetime.timedelta(7)).isoformat():
            raise ValueError(f"{v} has not come yet. Are day and month the right way round?")
        elif self.kind in ("number", "price", "percent"):
            x = float(v)
            if self.kind == "price" and x <= 0:
                raise ValueError(f"{v} is no price")
            if x < 0 and "without a minus" in self.what:
                raise ValueError(f"{v} has a minus, and there has to be none: how = without minus")


# ---------------------------------------------------------------- the whole table
def convert(path, need, map_):
    """(the titles, the rows that are ready, what was left out, what a person should look at). Stops when something is not right"""
    want, table = needs(need), Table(path)
    with open(map_, encoding="utf-8-sig", newline="") as fh:
        given = [{k: (r.get(k) or "").strip() for k in ("column", "theirs", "how")} for r in csv.DictReader(fh)]
    know, bad, rules, leave = {w[0]: w for w in want}, [], {}, []
    wide = any(TITLES in r["theirs"] or CELLS in r["theirs"] for r in given)
    for r in given:
        if r["column"] == OUT:
            if (r["theirs"] in table.titles or wide and r["theirs"] == CELLS) and re.fullmatch(r"(?i)empty|is .+", r["how"]):
                at = table.titles.index(r["theirs"]) if r["theirs"] in table.titles else len(table.titles) + 1
                leave.append((at, "" if r["how"].lower() == "empty" else r["how"][3:].strip().lower()))
            else:
                bad.append(f"{OUT}: theirs is a title of the file, and how is: empty, or: is Total")
        elif r["column"] not in know:
            bad.append(f"{r['column']} is not needed. There is: {', '.join(know)}")
        elif r["column"] in rules:
            bad.append(f"{r['column']} stands there twice")
        elif r["how"].lower() != "not there":
            try:
                rules[r["column"]] = Rule(r, table.titles, know[r["column"]], wide)
            except ValueError as e:
                bad.append(str(e))
    bad += [f"{c} is missing: {what or kind}. Without it {need.split('.')[0]} cannot work" for c, kind, gone, _, what in want if c not in rules and not gone and not any(b.startswith((c + ":", c + " ")) for b in bad)]
    if bad:
        sys.exit("\n".join(bad))
    rows = table.rows
    if wide:                                                                 # one column for each name: every cell becomes a row of its own
        used = {i for r in rules.values() for i in r.at} | {i for i, _ in leave}
        names = [i for i in range(len(table.titles)) if i not in used]
        rows = [(f"{k}, {table.titles[i]}", cells + [table.titles[i], cells[i]]) for k, cells in rows for i in names]
    out, gone, first = [], [], {}
    for k, cells in rows:
        if any(cells[i].lower() == what for i, what in leave):
            gone.append((k, " ".join(filter(None, cells)) if not wide else ""))
            continue
        made = []
        for c, rule in rules.items():
            same_ = cells[rule.at[0]] if len(rule.at) == 1 else None         # the same day or name stands in many rows: once is enough
            v = rule.known.get(same_, "")
            try:
                if same_ is None or same_ not in rule.known:
                    v = rule.make(cells, k)
                    rule.right(v)
                    if same_ is not None:
                        rule.known[same_] = v
            except ValueError as e:
                first.setdefault((c, re.sub(r"'.*?'|[\d.,-]+", "", str(e))), []).append(f"row {k}, {c}: {e}")
            made.append(v)
        out.append(made)
    bad = [told[0] + (f" ({len(told) - 1} more like this)" if len(told) > 1 else "") for told in first.values()]
    if not out and not bad:
        bad = ["no row is left"]
    cols, look_at = list(rules), []
    if not bad:
        for n, (c, rule) in enumerate(rules.items()):
            said, seen = whole(rule, [r[n] for r in out], rows, cols, out, table)
            if "percent of all" in rule.how or "minus for a buy" in rule.how:
                for r, v in zip(out, said):
                    r[n] = v
                said = []
            bad += said
            look_at += seen
    if bad:
        sys.exit("\n".join(bad[:6]))
    order = [c for c in know if c in rules]
    return order, [[r[cols.index(c)] for c in order] for r in out], gone, look_at


def whole(rule, column, rows, cols, out, table):
    """what only the whole column can tell. ([what is wrong] or the column anew, [what a person should look at])"""
    c, seen, got = rule.column, [], [v for v in column if v]
    if "percent of all" in rule.how:
        all_ = sum(abs(float(v)) for v in got)
        return [plain(100 * float(v) / all_) if v and all_ else v for v in column], seen
    if "minus for a buy" in rule.how:
        if "side" not in cols:
            sys.exit(f"{c}: minus for a buy needs the column side")
        side = [r[cols.index("side")] for r in out]
        return [plain((-1 if s in ("buy", "long") else 1) * abs(float(v))) if v else v for v, s in zip(column, side)], seen
    if rule.zero:
        seen.append((f"{c}: an empty cell counted as 0", rule.zero))
    if "minus is sell" in rule.how and "sell" not in got:
        return [f"{c}: no number in the file has a minus, so everything would be a buy"], seen
    if rule.kind == "percent" and "of all your money" in rule.what and 0 < sum(abs(float(v)) for v in got) < 3:
        return [f"{c}: all together they make {sum(abs(float(v)) for v in got):.2f}, not about 100. how = times 100"], seen
    if "with a minus for a buy" in rule.what and "side" in cols and any(r[cols.index("side")] == "buy" and v and float(v) > 0 for r, v in zip(out, column)):
        return [f"{c}: a buy has no minus. how = minus for a buy"], seen
    minus = sum(v.startswith("-") for v in got)
    if "minus only" in rule.what.lower() and minus > len(got) / 4:
        return [f"{c}: {minus} of {len(got)} rows have a minus. This column is: {rule.what}. So how = without minus, or: the other sign"], seen
    if "never twice" in rule.what:
        v, n = Counter(got).most_common(1)[0]
        if n > 1:
            return [f"{c}: {v} stands there {n} times, and each one has to have a number of its own"], seen
    if rule.kind == "day" and rule.at:
        texts, turned = [cells[rule.at[0]] for _, cells in rows if cells[rule.at[0]]], " ".join({"day": "month", "month": "day"}.get(w, w) for w in rule.order.split())
        jumps = []
        for order in (rule.order, turned):
            try:
                days = [day(t, order) for t in texts]
                jumps.append(min(sum(a > b for a, b in zip(days, days[1:])), sum(a < b for a, b in zip(days, days[1:]))))
            except ValueError:
                jumps.append(None)
        if jumps[0] is not None and jumps[1] is not None and set(texts) - {t for t in texts if day(t, rule.order) == day(t, turned)}:       # 05/01 and 01/05 are both days
            if len(texts) > 4 and jumps[0] > (2 * jumps[1] + 2 if jumps[1] else 0):
                return [f"{c}: read as {rule.order} the days jump back and forth {jumps[0]} times, as {turned} only {jumps[1]} times"], seen
            t = next(t for t in texts if day(t, rule.order) != day(t, turned))
            if jumps[0] or not jumps[1] or len(texts) < 5:
                seen.append((f"{c}: can be read two ways", f"{t} is taken as {day(t, rule.order).isoformat()}, and could be {day(t, turned).isoformat()}"))
    if rule.at and rule.counts and rule.kind != "side":
        texts = {cells[i] for _, cells in rows for i in rule.at if cells[i]}
        two = sorted(t for t in texts if len(set(both_ways(t).values())) > 1)
        if two:                                                              # 1.200 is 1.2 or 1200. Other numbers in the file may tell
            only = Counter(next(iter(can)) for _, cells in rows[:5000] for can in (both_ways(t) for t in cells if t) if len(can) == 1)
            other = FORMS[rule.form == FORMS[0]]
            if only[other] and not only[rule.form]:
                return [f"{c}: other numbers in this file can only be read like {other}. So {two[0]} is {plain(number(two[0], other))}, not {plain(number(two[0], rule.form))}"], seen
            if not only[rule.form]:
                seen.append((f"{c}: can be read two ways", f"{two[0]} is taken as {plain(number(two[0], rule.form))}, and could be {plain(number(two[0], other))}"))
    return [], seen


# ---------------------------------------------------------------- what can be done
def write(path, head, lines):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(lines)


def look(path, need):
    want, t = needs(need), Table(path)
    write("needs.csv", ("column", "kind", "must be there", "what"), [(c, kind, "no" if gone else "yes, but a cell can be empty" if empty else "yes", what) for c, kind, gone, empty, what in want])
    n, some = len(t.rows), t.titles[:40]
    show = sorted({*range(min(n, 12)), *range(n // 2, min(n, n // 2 + 4)), *range(max(0, n - 4), n)})
    write("first_rows.csv", ("row", *some), [(t.rows[i][0], *t.rows[i][1][:40]) for i in show])
    with open("your_file.txt", "w", encoding="utf-8") as fh:
        fh.write(f"{t.kind}.\n{n} rows below the titles, {len(t.titles)} columns" + (f". first_rows.csv shows the first 40, the others are: {', '.join(t.titles[40:200])}" if len(t.titles) > 40 else "")
                 + f".\nAbove the titles stands: {' | '.join(t.above) or 'nothing'}\n")
    with open("how.txt", "w", encoding="utf-8") as fh:
        fh.write(HOW)


def same(path, need, first, second):
    one, two, said = convert(path, need, first), convert(path, need, second), []
    for m in (first, second):
        with open(m, encoding="utf-8-sig", newline="") as fh:
            said.append({(r["column"] or "").strip(): ", ".join(filter(None, ((r["theirs"] or "").strip(), (r["how"] or "").strip()))) for r in csv.DictReader(fh)})
    if [k for k, _ in one[2]] != [k for k, _ in two[2]]:
        sys.exit(f"Which rows do not count: {len(one[2])} of them, or {len(two[2])}?")
    bad = []
    for c in dict.fromkeys(one[0] + two[0]):
        a, b = ([r[cols.index(c)] for r in rows] if c in cols else None for cols, rows, _, _ in (one, two))
        if a != b:
            bad.append(f"{c}: is it {said[0].get(c, 'not there')}, or {said[1].get(c, 'not there')}?")
    if bad:
        sys.exit("\n".join(bad))


def ready(path, need, map_):
    cols, rows, gone, look_at = convert(path, need, map_)
    write("ready.csv", cols, rows)
    kinds, empty = {w[0]: w[1] for w in needs(need)}, sum(not text for _, text in gone)
    facts = [("rows in your file", len(rows) + len(gone)), ("rows in ready.csv", len(rows)), ("left out", len(gone))] + [(f"left out, row {k}", text[:90]) for k, text in gone if text][:20] + [("left out, cells without a number", empty)] * bool(empty) + look_at
    for i, c in enumerate(cols):
        got = [r[i] for r in rows if r[i]]
        if kinds[c] == "day" and got:
            facts.append((f"{c}: from, to", f"{min(got)}  {max(got)}"))
        elif kinds[c] in ("number", "price", "percent") and got:
            xs = sorted(map(float, got))
            facts.append((f"{c}: smallest, middle, largest", "  ".join(short(x) for x in (xs[0], xs[len(xs) // 2], xs[-1]))))
            if kinds[c] == "number":
                facts.append((f"{c}: all together", short(sum(xs))))
        elif kinds[c] == "side":
            facts.append((f"{c}: how many", ", ".join(f"{n} {v}" for v, n in Counter(got).most_common())))
        elif got:
            facts.append((f"{c}: different ones", len(set(got))))
        if len(got) < len(rows):
            facts.append((f"{c}: empty", len(rows) - len(got)))
    write("facts.csv", ("what", "value"), facts)


def join(target, *files):
    """one file for each name, like AAPL.csv: puts them below each other, with the name of the file in front"""
    if os.path.exists(target):
        sys.exit(f"{target} is there already. The first word is the new file, then come yours: python3 bring.py join all.csv prices/*.csv")
    titles, rows = None, []
    for f in sorted(files):
        t = Table(f)
        titles = titles or t.titles
        if sorted(t.titles) != sorted(titles):
            sys.exit(f"{os.path.basename(f)} has other titles than {os.path.basename(sorted(files)[0])}: {', '.join(t.titles)}")
        at = [t.titles.index(c) for c in titles]
        rows += [(os.path.splitext(os.path.basename(f))[0], *(r[i] for i in at)) for _, r in t.rows]
    write(target, ("file", *titles), rows)
    print(f"{len(files)} files, {len(rows)} rows, now in {target}")


RUN = {"join": (join, 2, 10 ** 6), "look": (look, 2, 2), "check": (lambda *w: convert(*w) and None, 3, 3), "same": (same, 4, 4), "write": (ready, 3, 3)}
if len(sys.argv) < 2 or sys.argv[1] not in RUN or not RUN[sys.argv[1]][1] <= len(sys.argv) - 2 <= RUN[sys.argv[1]][2]:
    sys.exit(__doc__ + "\n" + HOW)
try:
    RUN[sys.argv[1]][0](*sys.argv[2:])
except FileNotFoundError as e:
    sys.exit(f"There is no file {e.filename}")
