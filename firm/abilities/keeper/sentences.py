"""The sentences with which a settings page says when a step is right.

    right_if = ["every quote in numbers.csv stands in report.txt", "every value in numbers.csv stands in its quote"]

Each sentence is checked by a program, so nobody has to believe an agent that says "done". `python3 ability.py sentences` shows them all.
A sentence that is not in the list is refused when the page is read, never skipped. For everything else a step can name a program of its own
(`check = "..."`).
"""
import csv
import datetime
import difflib
import os
import re
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal, InvalidOperation

SHOW = 5                                                                     # so many faults are shown one by one
FILE, COL, NUM = r"([\w.-]+\.\w+)", r"([\w-]+)", r"([-+]?\d[\d,]*(?:\.\d+)?)"
SCALE = {"thousand": 3, "k": 3, "million": 6, "mn": 6, "m": 6, "billion": 9, "bn": 9, "trillion": 12, "tn": 12}


class Wrong(Exception):
    """A result that cannot be checked at all: a file is missing, a column is not there."""


# ---------------------------------------------------------------- numbers
IN_TEXT = re.compile(r"(?<![\w.])(?<!\d,)(?:(?<=\s)|(?<=^)|(?<=[^\w.]))(?P<sign>[-+−–](?=[€$£¥\d]))?(?:[€$£¥]\s?)?"
                     r"(?P<n>\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?P<d>\.\d+)?(?:\s?(?P<w>thousand|million|billion|trillion)\b|(?P<s>k|mn|bn|tn|m)\b)?", re.I | re.M)
CODES = re.compile(r"\b(EUR|USD|GBP|CHF|JPY|SEK|NOK|DKK)(?=\d)")
UNCLEAR = re.compile(r"(?<![\w.,])\d+,\d{1,2}(?![\d,])|(?<![\w.,])\d+,\d{4,}")


class Number:
    """A number as somebody wrote it: its value, how many digits stand behind the point, and whether 'million' follows"""

    def __init__(self, text, digits, sign, word=None, where=""):
        self.text, self.where, self.sign = text.strip(), where, "+" if sign == "+" else "-" if sign else ""
        self.value = Decimal(digits.replace(",", ""))
        self.after = len(digits.split(".")[1]) if "." in digits else 0
        self.scale = SCALE.get((word or "").lower(), 0)

    def exact(self):
        """how many digits it really says: 0.05 says one, 3.40 says three, 1200 says four"""
        return len(str(self.value).replace(".", "").lstrip("0")) or 1

    def is_(self, other):
        """the same number, with or without its 'million'. fell 4.6 is -4.6, but +4.6 is not"""
        a, b = self.value, other.value
        return {self.sign, other.sign} != {"+", "-"} and bool({a, a.scaleb(self.scale)} & {b, b.scaleb(other.scale)})

    def rounds(self, other):
        """is this number the other one, rounded as it is written here? 3.4 is 3.41, and 3 is not: one digit says too little"""
        if self.is_(other):
            return True
        if self.exact() < 2 or {self.sign, other.sign} == {"+", "-"}:
            return False
        full, mine = other.value.scaleb(other.scale), self.value
        for scale in {0, self.scale}:
            for how in (ROUND_HALF_UP, ROUND_HALF_EVEN):
                try:
                    if full.scaleb(-scale).quantize(Decimal(1).scaleb(-self.after), how) == mine:
                        return True
                except InvalidOperation:
                    pass
        return False


ONES = dict(zip("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(), range(1, 20)))
TENS = dict(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(), range(20, 100, 10)))
AS_WORDS = re.compile(rf"\b(?:(?P<h>{'|'.join(ONES)}|a) hundred|(?P<t>{'|'.join(TENS)})(?:[- ](?P<u>{'|'.join(list(ONES)[:9])}))?|(?P<o>{'|'.join(list(ONES)[1:])}))\b"
                      r"(?:\s(?P<w>thousand|million|billion|trillion)\b)?", re.I)


def numbers_in(text, where=""):
    text = CODES.sub(lambda m: m[1] + " ", text)
    return [Number(m[0], m["n"] + (m["d"] or ""), m["sign"], m["w"] or m["s"], where) for m in IN_TEXT.finditer(text)]


def numbers_as_words(text):
    """two, eleven, twenty-five, three hundred, forty million. Not 'one': it is hardly ever meant as a number"""
    out = []
    for m in AS_WORDS.finditer(text):
        n = 100 * ONES.get((m["h"] or "").lower(), 1) if m["h"] else ONES[m["o"].lower()] if m["o"] else TENS[m["t"].lower()] + ONES.get((m["u"] or "").lower(), 0)
        out.append(Number(m[0], str(n), False, m["w"]))
    return out


def number(cell):
    """the number in a cell of a table, or None: 1,234.5 and (12) and 3.4% and EUR 12"""
    t = re.sub(r"^(EUR|USD|GBP|CHF|[€$£¥])\s*|\s*(%|percent|EUR|USD|GBP|CHF|[€$£¥])$", "", cell.strip(), flags=re.I).replace("−", "-").strip()
    if re.fullmatch(r"\(.*\)", t):
        t = "-" + t[1:-1].strip()
    if not re.fullmatch(r"[-+]?(\d{1,3}(,\d{3})+|\d+)?(\.\d+)?([eE][-+]?\d+)?", t) or not re.search(r"\d", t):
        return None
    try:
        return Decimal(t.replace(",", ""))
    except InvalidOperation:
        return None


# ---------------------------------------------------------------- files
def flat(text):
    """a text without line ends and without the many kinds of quotation marks and dashes"""
    for a, b in (("“”„«»", '"'), ("‘’‚`´", "'"), ("–—−‑‐", "-"), ("\u00a0\u202f\u2009", " ")):
        for c in a:
            text = text.replace(c, b)
    return re.sub(r"\s+", " ", text.replace("\u00ad", "")).strip().lower()


class Folder:
    """The folder of one run: reads its files once, and says it in words when that does not work"""

    def __init__(self, path):
        self.path, self.kept = path, {}

    def text(self, name):
        if ("t", name) not in self.kept:
            path = os.path.join(self.path, name)
            if not os.path.isfile(path):
                raise Wrong(f"{name} is not there")
            try:
                with open(path, encoding="utf-8-sig") as fh:
                    self.kept["t", name] = fh.read()
            except UnicodeDecodeError:
                raise Wrong(f"{name} is not a text in UTF-8") from None
        return self.kept["t", name]

    def table(self, name):
        """(the names of the columns, the rows as {column: words})"""
        if ("c", name) not in self.kept:
            text = self.text(name)
            head = text.split("\n", 1)[0]
            cut = max(",;\t|", key=head.count)
            rows = [r for r in csv.reader(text.splitlines(), delimiter=cut) if any(c.strip() for c in r)]
            if not rows:
                raise Wrong(f"{name} is empty")
            cols = [c.strip() for c in rows[0]]
            for k, r in enumerate(rows[1:], 2):
                if len(r) != len(cols):
                    raise Wrong(f"{name}, line {k}: {len(r)} cells, and the first line has {len(cols)}. A cell with a comma in it stands between \"quotation marks\"")
            self.kept["c", name] = cols, [dict(zip(cols, (c.strip() for c in r))) for r in rows[1:]]
        return self.kept["c", name]

    def column(self, name, col, but=None):
        """[(row number, the row)] of the rows that count, after making sure that the column is there"""
        cols, rows = self.table(name)
        for c in [col] + ([but[0]] if but else []):
            if c not in cols:
                raise Wrong(f"{name} has no column {c}. It has: {', '.join(cols)}")
        return [(k, r) for k, r in enumerate(rows, 1) if not but or flat(r[but[0]]) != flat(but[1])]


def few(faults):
    return faults[:SHOW] + ([f"and {len(faults) - SHOW} more like that"] if len(faults) > SHOW else [])


def called(cols, row):
    """the first cell of a row, to find it again"""
    return f" ({row[cols[0]]})" if row.get(cols[0]) else ""


# ---------------------------------------------------------------- the sentences: each gives back what is wrong, nothing means right
def there(f, a):
    return [] if f.text(a).strip() else [f"{a} is empty"]


def rows_n(f, a, how, n):
    have, n = len(f.table(a)[1]), int(n)
    good = have >= n if how == "at least " else have <= n if how == "at most " else have == n
    return [] if good else [f"{a} has {have} row{'s' * (have != 1)}, it should be {how or ''}{n}"]


def rows_as(f, a, b):
    x, y = len(f.table(a)[1]), len(f.table(b)[1])
    return [] if x == y else [f"{a} has {x} rows, and {b} has {y}"]


def columns(f, a, names):
    have = f.table(a)[0]
    miss = [c for c in listed(names) if c not in have]
    return [f"{a} has no column {', '.join(miss)}. It has: {', '.join(have)}"] if miss else []


def by_row(test):
    """turns a test of one cell into a test of a column: the test gives back words when the cell is wrong"""
    def run(f, col, a, *rest):
        *rest, but = rest
        cols = f.table(a)[0]
        return few([f"row {k}{called(cols, r) if col != cols[0] and r[cols[0]] != str(k) else ''}: {w}" for k, r in f.column(a, col, but) for w in [test(f, r, col, *rest)] if w])
    return run


def filled(f, r, col):
    return "" if r[col] else f"{col} is empty"


def is_number(f, r, col):
    return "" if number(r[col]) is not None else f"{col} is {r[col]!r}, not a number"


def with_a_number(f, r, col):
    return "" if numbers_in(r[col]) or numbers_as_words(r[col]) else f"{col} has no number in it: {r[col][:60]!r}"


def is_link(f, r, col):
    return "" if re.fullmatch(r"https?://[^\s/]+\.[^\s]+", r[col]) else f"{col} is {r[col]!r}, not a link"


def in_range(f, r, col, a, b):
    n, a, b = number(r[col]), number(a), number(b)
    return f"{col} is {r[col]!r}, not a number" if n is None else "" if min(a, b) <= n <= max(a, b) else f"{col} is {r[col]}, not between {a} and {b}"


def one_of(f, r, col, names):
    return "" if flat(r[col]) in [flat(n) for n in listed(names)] else f"{col} is {r[col]!r}. It can be: {', '.join(listed(names))}"


def in_text(f, r, col, b):
    words = flat(r[col])
    if not words:
        return f"{col} is empty"
    if len(words) < 12 and len(words.split()) < 3:
        return f"{col} is only {r[col]!r}: too short to prove anything, take the whole sentence"
    if ("f", b) not in f.kept:
        f.kept["f", b] = flat(f.text(b)), flat(re.sub(r"(\w)-[ \t]*\n\s*(\w)", r"\1\2", f.text(b)))
    return "" if any(words in t for t in f.kept["f", b]) else f"{b} does not say {r[col][:90]!r}"


def in_its(f, r, col, other):
    n = number(r[col])
    if not r[col]:
        return f"{col} is empty"
    if n is None:
        return "" if flat(r[col]) in flat(r[other]) else f"{r[col]!r} is not in {r[other][:90]!r}"
    me = Number(r[col], f"{abs(n):f}", n < 0)
    return "" if any(x.is_(me) for x in numbers_in(r[other])) else f"{r[col]} is not in {r[other][:90]!r}"


def moment(text):
    n = number(text)
    if n is not None and not re.fullmatch(r"\d{8}", text):
        return n
    try:
        t = datetime.datetime.fromisoformat(re.sub(r"[zZ]$", "+00:00", text.strip()) if len(text) > 8 else f"{text[:4]}-{text[4:6]}-{text[6:]}")
        return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)
    except ValueError:
        return None


def before(f, r, col, how, other):
    a, b = moment(r[col]), moment(r[other])
    if a is None or b is None or isinstance(a, Decimal) != isinstance(b, Decimal):
        return f"I cannot compare {col} {r[col]!r} with {other} {r[other]!r}"
    return "" if (a < b if how == "before" else a <= b) else f"{col} is {r[col]}, and {other} is {r[other]}"


def never_twice(f, col, a, but):
    seen, out = {}, []
    for k, r in f.column(a, col, but):
        if flat(r[col]) in seen:
            out.append(f"row {k}: {col} is {r[col]!r}, as in row {seen[flat(r[col])]}")
        seen.setdefault(flat(r[col]), k)
    return few(out)


def adds_up(f, col, a, n, but):
    all_ = [(k, r[col], number(r[col])) for k, r in f.column(a, col, but)]
    bad = [f"row {k}: {col} is {w!r}, not a number" for k, w, x in all_ if x is None]
    total = sum((x for _, _, x in all_ if x is not None), Decimal(0))
    after = max([-x.as_tuple().exponent for _, _, x in all_ if x is not None] + [0])
    return few(bad) or ([] if abs(total - number(n)) <= Decimal(len(all_)) / 2 * Decimal(1).scaleb(-after) * (after > 0) else [f"{col} adds up to {total}, not to {n}"])


def all_of(f, col, b, a):
    have = {flat(r[col]) for _, r in f.column(a, col)}
    return few([f"{r[col]} is missing in {a}" for _, r in f.column(b, col) if flat(r[col]) not in have])


def known(f, col, a, other, b, but):
    have = {flat(r[other]) for _, r in f.column(b, other)}
    return few([f"row {k}: {b} does not know {r[col]!r}" for k, r in f.column(a, col, but) if flat(r[col]) not in have])


MONTHS = "January February March April May June July August September October November December".split()
MONTH = "|".join(f"{m}|{m[:3]}" for m in MONTHS)
DAY = re.compile(r"(?<![\w-])(\d{4})-(\d\d)-(\d\d)(?!\d)")
DAY_AS_WORDS = re.compile(rf"\b(?:(?P<d>\d{{1,2}})(?:st|nd|rd|th)?(?: of)? (?P<m>{MONTH})\b|(?P<m2>{MONTH})\.? (?P<d2>\d{{1,2}})(?:st|nd|rd|th)?\b)(?:,? (?P<y>\d{{4}})\b)?")


def days_in(text):
    """(every day that a text names, as (year or nothing, month, day) with its words, the text without them)"""
    out = [((int(m[1]), int(m[2]), int(m[3])), m[0]) for m in DAY.finditer(text)]
    text = DAY.sub(" ", text)
    for m in DAY_AS_WORDS.finditer(text):
        out.append(((int(m["y"]) if m["y"] else None, 1 + [x[:3] for x in MONTHS].index((m["m"] or m["m2"])[:3]), int(m["d"] or m["d2"])), m[0]))
    return out, DAY_AS_WORDS.sub(" ", text)


def numbers_from(f, col, a, b, also):
    text = "\n".join(r[col] for _, r in f.column(a, col)) if col else re.sub(r"^\s*\d+[.)]\s", " ", f.text(a), flags=re.M)     # without the 1. 2. 3. of a list
    out = [f"{m[0]} can be read in two ways. Write 1.5 or 1,500" for m in UNCLEAR.finditer(text)]
    days, text = days_in(UNCLEAR.sub(" ", text))
    have, seen = [], set()
    for x in [b, also] if also else [b]:                                       # a day is a day: its 08 does not prove an 8 somewhere else
        for words, where in [(w, f"row {k}, {c}") for k, r in enumerate(f.table(x)[1], 1) for c, w in r.items()] if x.endswith((".csv", ".tsv")) else [(f.text(x), "")]:
            found, rest = days_in(words)
            seen |= {d for d, _ in found}
            have += numbers_in(rest, where)
    have += [Number(str(y), str(y), False) for y in {y for y, _, _ in seen if y}]
    b += f" or {also}" if also else ""
    out += [f"{a} speaks of {words}, and this day is not in {b}" for (y, m, d), words in days if not any((m, d) == x[1:] and (y == x[0] or None in (y, x[0])) for x in seen)]
    for n in numbers_in(text) + numbers_as_words(text):
        if not any(n.rounds(h) for h in have):
            near = min(have, key=lambda h: (abs(h.value - n.value), h.sign != n.sign), default=None)
            say = "" if near is None else f". The closest there is {near.text}{f' ({near.where})' if near.where else ''}"
            say += ". One digit says too little, write one more" if n.exact() < 2 and near is not None and round(near.value) == n.value else ""
            out.append(f"{a} says {n.text}, and there is no such number in {b}{say}")
    return few(list(dict.fromkeys(out)))


def speaks_of(f, a, col, b):
    text = flat(f.text(a))
    return few([f"{a} does not speak of {r[col]}" for _, r in f.column(b, col) if not re.search(rf"(?<!\w){re.escape(flat(r[col]))}(?!\w)", text)])


def words_n(f, a, n):
    have = len(f.text(a).split())
    return [] if have <= int(n) else [f"{a} has {have} words, it should be at most {n}"]


def never_says(f, a, names):
    text = flat(f.text(a))
    return [f"{a} says {n!r}" for n in listed(names) if re.search(rf"(?<!\w){re.escape(flat(n))}(?!\w)", text)]


def same_as(f, a, b, col):
    (ca, ra), (cb, rb) = f.table(a), f.table(b)
    for name, cols in ((a, ca), (b, cb)):
        if col not in cols:
            raise Wrong(f"{name} has no column {col}. It has: {', '.join(cols)}")
    other, out = {flat(r[cb[0]]): r for r in rb}, []
    for r in ra:
        o = other.pop(flat(r[ca[0]]), None)
        if o is None:
            out.append(f"{r[ca[0]]} is missing in {b}")
        else:
            x, y = number(r[col]), number(o[col])
            if not (x == y if x is not None and y is not None else flat(r[col]) == flat(o[col])):
                out.append(f"{r[ca[0]]}: {a} says {r[col] or 'nothing'}, {b} says {o[col] or 'nothing'}")
    return few(out + [f"{r[cb[0]]} is only in {b}" for r in other.values()])


def listed(text):
    return [w.strip().strip("\"'") for w in re.split(r",| or | and ", text) if w.strip()]


UNLESS = r"(?: unless ([\w-]+) is (.+))?"
SENTENCES = [                                                                # (how it is written, what it means, the pattern, the program)
    ("page.md is there", "the file exists and is not empty", rf"{FILE} is there", there),
    ("prices.csv has at least 1 row", "also: at most 40 rows, or: has 12 rows", rf"{FILE} has (at least |at most )?(\d+) rows?", rows_n),
    ("reasons.csv has as many rows as odd.csv", "", rf"{FILE} has as many rows as {FILE}", rows_as),
    ("reasons.csv has the columns name, reason", "more columns are fine", rf"{FILE} has the columns? (.+)", columns),
    ("reason in reasons.csv is never empty", "", rf"{COL} in {FILE} is never empty{UNLESS}", by_row(filled)),
    ("price in prices.csv is always a number", "", rf"{COL} in {FILE} is always a number{UNLESS}", by_row(is_number)),
    ("why in reasons.csv always has a number in it", "a reason without one is a feeling", rf"{COL} in {FILE} always has a number in it{UNLESS}", by_row(with_a_number)),
    ("source in reasons.csv is always a link", "it begins with https://", rf"{COL} in {FILE} is always a link{UNLESS}", by_row(is_link)),
    ("weight in book.csv is between 0 and 5", "both ends count", rf"{COL} in {FILE} is between {NUM} and {NUM}{UNLESS}", by_row(in_range)),
    ("use in reasons.csv is one of yes, no", "", rf"{COL} in {FILE} is one of (.+?){UNLESS}", by_row(one_of)),
    ("name in book.csv is never twice the same", "", rf"{COL} in {FILE} is never twice the same{UNLESS}", never_twice),
    ("weight in book.csv adds up to 100", "", rf"{COL} in {FILE} adds up to {NUM}{UNLESS}", adds_up),
    ("every name of odd.csv is in reasons.csv", "nothing was left out: both files have that column", rf"every {COL} of {FILE} is in {FILE}", all_of),
    ("every name in orders.csv is a name in allowed.csv", "nothing unknown came in", rf"every {COL} in {FILE} is an? {COL} in {FILE}{UNLESS}", known),
    ("page.md speaks of every name in movers.csv", "each of them stands somewhere in the text", rf"{FILE} speaks of every {COL} in {FILE}", speaks_of),
    ("every number in page.md stands in facts.csv", "rounded is fine: 3.4 for 3.41. Numbers written as words count too. Also: stands in facts.csv or report.txt. For one column: every number in the reason of odd.csv stands in facts.csv",
     rf"every number in (?:the {COL} of )?{FILE} stands in {FILE}(?: or {FILE})?", numbers_from),
    ("every quote in numbers.csv stands in report.txt", "word for word; line ends do not matter", rf"every {COL} in {FILE} stands in {FILE}{UNLESS}", by_row(in_text)),
    ("every value in numbers.csv stands in its quote", "412 stands in \"rose to 412 million\"", rf"every {COL} in {FILE} stands in its {COL}{UNLESS}", by_row(in_its)),
    ("every known in calls.csv is before its decided", "also: is not after its. Nothing from the future was used", rf"every {COL} in {FILE} is (before|not after) its {COL}{UNLESS}", by_row(before)),
    ("page.md has at most 200 words", "", rf"{FILE} has at most (\d+) words", words_n),
    ("page.md never says guaranteed, risk-free", "", rf"{FILE} never says (.+)", never_says),
    ("second.csv says the same as numbers.csv in value", "the rows are matched by their first column", rf"{FILE} says the same as {FILE} in {COL}", same_as),
]


class NotKnown(Exception):
    pass


def understand(sentence):
    """(the program, what it is given) for a sentence, or NotKnown with the closest sentence there is"""
    text = " ".join(sentence.split()).rstrip(".") if not re.search(r"\.\w+$", sentence.strip()) else " ".join(sentence.split())
    for _, _, pattern, run in SENTENCES:
        m = re.fullmatch(pattern, text)
        if m:
            got = list(m.groups())
            if pattern.endswith(UNLESS):
                got[-2:] = [(got[-2], got[-1]) if got[-2] else None]
            return run, got
    near = difflib.get_close_matches(text, [s[0] for s in SENTENCES], 1, 0.3)
    raise NotKnown(f"I do not know the sentence {sentence!r}." + (f" Did you mean one like {near[0]!r}?" if near else "") + " All sentences: python3 ability.py sentences")


def files_of(sentence):
    """the files that a sentence looks at"""
    understand(sentence)
    return re.findall(r"(?<![\w.-])[\w.-]+\.(?:csv|tsv|txt|md|json|html|toml)\b", sentence)


def faults(folder, sentence):
    """what is wrong, as a list of words. An empty list means: right"""
    run, got = understand(sentence)
    try:
        return run(folder, *got)
    except Wrong as e:
        return [str(e)]
