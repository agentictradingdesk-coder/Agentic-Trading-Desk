"""Reads what people really have: a CSV in any dress, Excel, the HTML statement of a broker, or a zip full of them. Nothing has to be installed.

read(path) gives back tables. A table knows its titles, its rows with their number in the file, and what stood above the titles.
"""
import csv
import functools
import gzip
import io
import os
import re
import zipfile
from collections import Counter
from datetime import datetime, timedelta
from html.parser import HTMLParser
from xml.etree import ElementTree

from .names import known


class CannotRead(Exception):
    pass


class Table:
    def __init__(self, name, titles, rows, kind="", above=(), sep=","):
        seen, use, self.titles = Counter(), [], []
        for i, t in enumerate(titles):
            if t or any(r[i] for _, r in rows):                              # a column without a title and without a cell is no column
                t = t or f"(no title {i + 1})"
                seen[t] += 1
                self.titles.append(t if seen[t] == 1 else f"{t} ({seen[t]})")
                use.append(i)
        self.name, self.kind, self.above, self.sep = name, kind, list(above), sep
        self.rows = rows if len(use) == len(titles) else [(k, [r[i] for i in use]) for k, r in rows]

    def column(self, title):
        i = self.titles.index(title)
        return [r[i] for _, r in self.rows]

    def show(self, n=5):
        """the titles and the first rows, for somebody who has to say what they are"""
        return "\n".join(" | ".join(r) for r in [self.titles] + [r for _, r in self.rows[:n]])


# ---------------------------------------------------------------- which row has the titles
NUMBERLIKE = re.compile(r"[\d\s.,:/%€$£+\-()]+")


def is_number(c):
    return bool(re.search(r"\d", c)) and NUMBERLIKE.fullmatch(c) is not None


def like_titles(cells):
    full = [c for c in cells if c]
    return len(full) > 1 and len(full) >= 0.6 * len(cells) and not any(is_number(c) for c in full) and len(set(full)) > len(full) / 2 and max(map(len, full)) < 60


def cut_up(name, rows, kind, sep=","):
    """rows of one sheet or file: [(number, cells)]. One table begins at every row that looks like titles, and what is shorter than its titles is not a row of it"""
    tables, above, titles, body, begin = [], [], None, [], 0
    good = [i for i, (_, r) in enumerate(rows) if like_titles(r)]
    sure = [i for i in good if sum(known(c) for c in rows[i][1]) >= 2]
    starts = set(sure or good[:1])

    def done():
        if titles and body:
            wide = len(titles)
            tables.append(Table(name, titles, [(k, (r + [""] * wide)[:wide]) for k, r in body], kind, above, sep))
    if not starts:                                                           # no titles at all, like the price files of some exchanges
        wide = Counter(len(r) for _, r in rows if len(r) > 1).most_common(1)
        if not wide:
            raise CannotRead(f"{name}: this is not a table")
        wide = wide[0][0]
        return [Table(name, [f"(column {i + 1})" for i in range(wide)], [(k, r) for k, r in rows if len(r) == wide], kind, (), sep)]
    for i, (k, r) in enumerate(rows):
        if i in starts:
            if titles == r:                                                  # the same titles once more, on the next page
                continue
            done()
            above, titles, body, begin = [" ".join(filter(None, x)) for _, x in rows[begin:i]][-4:], r, [], i + 1
        elif titles and sum(map(bool, r)) > max(1, 0.34 * sum(map(bool, titles))):
            body.append((k, r))
            begin = i + 1
    done()
    if not tables:
        raise CannotRead(f"{name}: there are titles, and no rows below them")
    return tables


# ---------------------------------------------------------------- text
def text_of(raw):
    for code in ("utf-16",) if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return raw.decode(code)
        except UnicodeDecodeError:
            continue
    raise CannotRead("this is no text")


def cut(text, sep):
    return [(k, [c.strip() for c in r]) for k, r in enumerate(csv.reader(io.StringIO(text, newline=""), delimiter=sep), 1) if any(map(str.strip, r))]


def from_text(name, raw):
    text = text_of(raw).replace("\x00", "")
    if re.match(r"\s*(<!doctype|<html|<table)", text, re.I):
        return from_html(name, text)
    begin, best = "".join(text.splitlines(True)[:2000]), (0, "", 0)
    for sep in ",;\t|":                                                      # the one that cuts most rows into the same number of cells
        sizes = Counter(len(r) for _, r in cut(begin, sep) if len(r) > 1)
        wide, many = sizes.most_common(1)[0] if sizes else (0, 0)
        best = max(best, (many * wide, sep, wide), key=lambda x: x[0])
    if not best[0]:
        raise CannotRead(f"{name}: no row can be cut into columns")
    sep, rows = best[1], cut(text, best[1])
    kind = f"text with {({',': 'commas', ';': 'semicolons', '|': 'lines'}).get(sep, 'tabs')} between the cells"
    marks = Counter(r[1] for _, r in rows if len(r) > 2)
    if marks["Header"] and marks["Header"] + marks["Data"] > len(rows) / 2:  # a statement in chapters: the name of the chapter, Header or Data, and then the cells
        out, parts = [], {}
        for k, r in rows:
            if len(r) > 2 and r[1] == "Header":
                parts[r[0]] = part = [r[2:], []]
                out.append((r[0], part))
            elif len(r) > 2 and r[1] == "Data" and r[0] in parts:
                parts[r[0]][1].append((k, r[2:]))
        return [Table(f"{name}: {chapter}", t, [(k, (r + [""] * len(t))[:len(t)]) for k, r in body], kind, (), sep) for chapter, (t, body) in out if body]
    return cut_up(name, rows, kind, sep)


class Cells(HTMLParser):
    """the cells of all tables of a page. A cell that spans three columns counts as three"""

    def __init__(self):
        super().__init__()
        self.rows, self.cell, self.span = [], None, 1

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.rows.append([])
        elif tag in ("td", "th") and self.rows:
            self.cell, self.span = [], int(re.sub(r"\D", "", dict(attrs).get("colspan") or "1") or 1)
        elif tag == "br" and self.cell is not None:
            self.cell.append(" ")

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.rows[-1] += [" ".join("".join(self.cell).split())] + [""] * (min(self.span, 60) - 1)
            self.cell = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)


def from_html(name, text):
    p = Cells()
    p.feed(text)
    return cut_up(name, [(k, r) for k, r in enumerate(p.rows, 1) if any(r)], "a web page with a table")


# ---------------------------------------------------------------- Excel: a zip with XML in it, so nothing has to be installed
def from_excel(name, raw):
    def end(node, tag):
        return [n for n in node.iter() if n.tag.rsplit("}", 1)[-1] == tag]
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        def page(p):
            return ElementTree.fromstring(z.read(p)) if p in z.namelist() else ElementTree.Element("nothing")
        strings = ["".join(t.text or "" for t in end(s, "t")) for s in end(page("xl/sharedStrings.xml"), "si")]
        style, book = page("xl/styles.xml"), page("xl/workbook.xml")
        own = {f.get("numFmtId"): re.sub(r'"[^"]*"|\[[^\]]*\]|\\.', "", f.get("formatCode", "")) for f in end(style, "numFmt")}
        kinds = [x.get("numFmtId", "0") for part in end(style, "cellXfs") for x in end(part, "xf")]
        days = {str(i) for i, k in enumerate(kinds) if (re.search("[ymdhs]", own[k], re.I) if k in own else int(k) in {*range(14, 23), *range(27, 37), *range(45, 48), *range(50, 59)})}
        zero = datetime(1904, 1, 1) if any(p.get("date1904") in ("1", "true") for p in end(book, "workbookPr")) else datetime(1899, 12, 30)
        where = {r.get("Id"): r.get("Target").lstrip("/") for r in end(page("xl/_rels/workbook.xml.rels"), "Relationship")}
        tables = []
        for sheet in end(book, "sheet"):
            target, rows = where.get(next((v for k, v in sheet.attrib.items() if k.endswith("}id")), ""), ""), []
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
                    elif kind == "n" and value and c.get("s") in days:       # a day is only a number in there, and its style says that it is one
                        value = (zero + timedelta(seconds=round(float(value) * 86400))).isoformat(" ").replace(" 00:00:00", "")
                    elif kind == "n" and re.fullmatch(r"-?\d+\.\d{12,}(E-?\d+)?", value):
                        value = repr(round(float(value), 10))                # 0.1 stands in there as 0.10000000000000001
                    cells[at] = value.strip()
                if any(cells.values()):
                    rows.append((int(r.get("r", len(rows) + 1)), [cells.get(i, "") for i in range(max(cells) + 1)]))
            if len(rows) > 1:
                wide = max(len(r) for _, r in rows)
                try:
                    tables += cut_up(f"{name}, sheet {sheet.get('name')}", [(k, r + [""] * (wide - len(r))) for k, r in rows], "Excel")
                except CannotRead:
                    pass                                                     # a sheet with a picture or a sentence in it
    if not tables:
        raise CannotRead(f"{name}: there is no table in this Excel file")
    return tables


# ---------------------------------------------------------------- the door
def read(path, name=None, raw=None):
    """every table in a file"""
    name = name or os.path.basename(path)
    if raw is None:
        with open(path, "rb") as fh:
            raw = fh.read()
    if raw[:2] == b"\x1f\x8b":
        return read(path, re.sub(r"\.gz$", "", name), gzip.decompress(raw))
    if raw[:4] == b"PK\x03\x04":
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            inside = [n for n in z.namelist() if not n.endswith("/") and "__MACOSX" not in n]
            if "xl/workbook.xml" not in inside:
                out = []
                for n in inside:
                    if re.search(r"\.(csv|tsv|txt|xlsx|html?|gz)$", n, re.I):
                        out += read(path, os.path.basename(n), z.read(n))
                if not out:
                    raise CannotRead(f"{name}: there is no table in this zip")
                return out
        return from_excel(name, raw)
    if raw[:4] == b"\xd0\xcf\x11\xe0":
        raise CannotRead(f"{name} is an old Excel file (.xls). Save it as .xlsx or .csv first")
    if raw[:5] == b"%PDF-":
        raise CannotRead(f"{name} is a PDF")
    if not raw.strip():
        raise CannotRead(f"{name} is empty")
    return from_text(name, raw)
