"""reading_lookup: find a reading of the lab by words or code, read its value as known at a minute, or census them all.

find WORD...           every register row that holds all the words, the exact code first, and where the reading lives
read CODE COIN WHEN    its value at a minute (the step at or before it), or its whole day
census --day D         find and read every row of the register, and count found, read, refused and missing

Exit 0 done, 1 census only: a BUILT reading was not read, 2 refused and no value printed, 3 failed.
"""
import argparse
import datetime
import importlib.machinery
import pathlib
import re
import sys
import time
import types

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

SETTINGS = ["register", "reader", "census_coin"]
NEEDED = ["code", "card_name", "short", "meaning", "unit", "scope", "step", "build", "register_status", "first", "last"]
FIND_COLUMNS = ["code", "name", "meaning", "unit", "scope", "step", "build", "status", "first", "last", "where"]
PERCENT_KEYS = ["metric", "side", "window"]
STORE_REFUSALS = ["NotBuilt", "Duplicate", "StaleInput", "BlockChanged", "WrongKind", "Refused"]
COUNTS = ["found", "read", "refused", "missing"]
DAY_FORM = "[0-9]{4}-[0-9]{2}-[0-9]{2}"
WHEN_FORM = DAY_FORM + "(T[0-9]{2}:[0-9]{2})?"
DAY_S = 86400
MARKET = "MARKET"
MARKET_WHY = "a market reading: ask for MARKET"
NO_VALUE = "the reader holds no value"
UTC = datetime.timezone.utc


class Refusal(Exception):
    """what the tool will not answer: one line, exit 2"""


# ---- settings and sources ----

def load_settings(folder):
    path = pathlib.Path(folder) / "settings.parquet"
    if not path.is_file():
        raise Refusal(f"no settings file {path}")
    with pq.ParquetFile(path) as f:
        if not set(SETTINGS) <= set(f.schema_arrow.names) or f.metadata.num_rows != 1:
            raise Refusal(f"{path} must hold one row with the keys {', '.join(SETTINGS)}")
        return f.read(columns=SETTINGS).to_pylist()[0]


def load_register(path):
    lines = [x for x in pathlib.Path(path).read_text(encoding="utf-8").split("\n") if x and not x.startswith("#")]
    head = lines[0].split("\t")
    lacking = [c for c in NEEDED if c not in head]
    if lacking:
        raise Refusal(f"the register has no column {', '.join(lacking)}")
    return [dict(zip(head, x.split("\t"), strict=True)) for x in lines[1:]]


def load_reader(path):
    module = types.ModuleType("lab_open_reader")
    module.__file__ = path
    importlib.machinery.SourceFileLoader(module.__name__, path).exec_module(module)
    return module


class Lab:
    """the register's rows and the lab's reader, each loaded once per run"""

    def __init__(self, folder):
        settings = load_settings(folder)
        self.rows = load_register(settings["register"])
        self.by_code = {r["code"]: r for r in self.rows}
        self.reader = load_reader(settings["reader"])
        self.census_coin = settings["census_coin"]                 # census reads it, or MARKET for a market reading
        self.refusals = (Refusal, self.reader.Refused, *(getattr(self.reader.DY, n) for n in STORE_REFUSALS))
        self.days = {}
        self.texts = []

    def codes(self, day):
        """{code: part} of the day's store, asked once per day in a run"""
        if day not in self.days:
            self.days[day] = self.reader.codes(day)
        return self.days[day]

    def search_texts(self):
        """each row's four searched cells as one plain text, made once per run"""
        if not self.texts:
            self.texts = [plain(" ".join(r[c] for c in ("code", "card_name", "short", "meaning"))) for r in self.rows]
        return self.texts


# ---- find ----

def plain(text):
    return re.sub("[^0-9a-z]+", " ", text.lower())


def name_of(row):
    return row["card_name"] or row["short"]


def mark_of(row):
    return " | CANDIDATE" if row["build"] == "CANDIDATE" else ""


def percent_code(code):
    return code.startswith("PCT") and "." in code


def find_rows(lab, typed):
    """the positions of the register rows that hold every typed word, the exact code first"""
    texts = lab.search_texts()
    hits = list(range(len(texts)))
    for word in sorted(plain(typed).split(), key=len, reverse=True):
        hits = [i for i in hits if word in texts[i]]
    return sorted(hits, key=lambda i: lab.rows[i]["code"] != typed)


def where_of(lab, row):
    held = lab.codes(lab.reader.LAST)
    if row["code"] in held:
        return f"part {held[row['code']]}"
    if percent_code(row["code"]):
        return "percent table"
    return {"BUILT": "not in the store that day", "CANDIDATE": "candidate"}.get(row["build"], "not built")


def find_cells(lab, row):
    cells = [row["code"], name_of(row), *(row[c] for c in ("meaning", "unit", "scope", "step", "build", "register_status",
                                                         "first", "last")), where_of(lab, row)]
    return {c: x or None for c, x in zip(FIND_COLUMNS, cells, strict=True)}


# ---- read ----

def parse_time(text, form):
    """(the day as a number yyyymmdd, the unix second of its 00:00, the seconds into it)"""
    try:
        if not re.fullmatch(form, text):
            raise ValueError
        at = datetime.datetime.fromisoformat(text).replace(tzinfo=UTC)
    except ValueError:
        raise Refusal(f"not a day or a minute in UTC: {text}") from None
    into = at.hour * 3600 + at.minute * 60
    return int(at.strftime("%Y%m%d")), int(at.timestamp()) - into, into


def make_answer(values, words, reasons):
    """the steps of a reading: value (NaN when none), word (None when none), why (the reason of an EMPTY step, else None)"""
    value = np.asarray(values, float)
    word = [w if w and np.isnan(v) else None for v, w in zip(value, words, strict=True)]
    why = [(r or NO_VALUE) if w is None and np.isnan(v) else None for v, w, r in zip(value, word, reasons, strict=True)]
    return {"value": value, "word": word, "why": why}


def array_answer(steps):
    """an answer from one line of the reader's array, numbers or words"""
    blank = [None] * len(steps)
    if steps.dtype == object:
        return make_answer(np.full(len(steps), np.nan), steps, blank)
    return make_answer(steps, blank, blank)


def percent_answer(lab, code, coin, day):
    table, column = code.split(".", 1)
    tab = lab.reader.pct(table, day)
    if column not in tab.column_names:
        raise Refusal(f"the percent table has no such column: {code}")
    tab = tab.filter(pa.array([o == coin for o in tab.column("owner").to_pylist()], pa.bool_()))
    cells = np.empty(tab.num_rows, object)
    cells[:] = tab.column(column).to_pylist()
    if not pa.types.is_string(tab.schema.field(column).type):
        cells = cells.astype(float)
    keys = {k: [None if x is None else str(x) for x in tab.column(k).to_pylist()] for k in PERCENT_KEYS}
    return {**array_answer(cells), "keys": keys}


def store_answer(lab, code, coin, day):
    """a code of the day's store: a ROWS code, a number, or a word"""
    reader = lab.reader
    if reader.kind(code, day) == "ROWS":
        got = reader.at(code, day, [coin])
        return make_answer(got["v"][0], got["text"][0], got["reason"][0])
    try:
        return array_answer(reader.read(code, "v", day, [coin])[0])
    except reader.DY.NotBuilt:                                     # it has no field v: a word reading
        return array_answer(reader.text(code, day, [coin])[0])


def read_day(lab, row, coin, day):
    """every step of the reading's day, as the reader gives it"""
    code = row["code"]
    if row["build"] == "NOT_BUILT":
        raise Refusal(f"not built: {code}, {name_of(row)}")
    held = lab.codes(day)
    if row["scope"] == "market" and coin != MARKET:
        n = len(read_day(lab, row, MARKET, day)["value"])
        return make_answer(np.full(n, np.nan), [None] * n, [MARKET_WHY] * n)
    if percent_code(code):
        return percent_answer(lab, code, coin, day)
    if code in held:
        return store_answer(lab, code, coin, day)
    return array_answer(lab.reader.candidate(code, "v", day, [coin])[0])


def add_times(answer, day_start):
    """known_at of each step; a percent table carries no time of its own"""
    n = len(answer["value"])
    if "keys" in answer:
        return {**answer, "known": [None] * n}
    gap = DAY_S // n
    return {**answer, "known": [day_start + gap * k for k in range(n)]}


def cut_minute(answer, into):
    """only the last step at or before the second `into` of the day"""
    k = into // (DAY_S // len(answer["value"]))
    return {name: steps[k:k + 1] for name, steps in answer.items()}


# ---- what is printed and written ----

def utc(second):
    return datetime.datetime.fromtimestamp(second, UTC).strftime("%Y-%m-%dT%H:%M:%S UTC")


def step_table(row, coin, answer):
    n = len(answer["value"])
    text = {"code": [row["code"]] * n, "coin": [coin] * n, "word": answer["word"], "unit": [row["unit"] or None] * n,
            "build": [row["build"]] * n, "empty_reason": answer["why"], **answer.get("keys", {})}
    cols = {c: pa.array(x, pa.string()) for c, x in text.items()}
    cols["known_at"] = pa.array(answer["known"], pa.int64())
    cols["value"] = pa.array(answer["value"], pa.float64(), from_pandas=True)
    order = ["code", "coin", "known_at", "value", "word", "unit", "build", "empty_reason", *answer.get("keys", {})]
    return pa.table({c: cols[c] for c in order})


def shown(answer, k):
    """the value, the word, or EMPTY and why, of one step"""
    if answer["why"][k] is not None:
        return f"EMPTY: {answer['why'][k]}"
    return answer["word"][k] if answer["word"][k] is not None else repr(float(answer["value"][k]))


def percent_lines(answer):
    keys = answer["keys"]
    n = len(answer["value"])
    lines = [f"{n} rows" if n else f"0 rows, EMPTY: {NO_VALUE}"]
    return lines + ["  " + ", ".join(f"{k} {keys[k][i]}" for k in PERCENT_KEYS) + f": {shown(answer, i)}" for i in range(n)]


def ends_line(answer, at):
    first, last = at[0], at[-1]
    return (f"first {shown(answer, first)} at {utc(answer['known'][first])}, "
            f"last {shown(answer, last)} at {utc(answer['known'][last])}")


def day_lines(answer):
    value, word, why = answer["value"], answer["word"], answer["why"]
    lines = []
    numbers = np.flatnonzero(~np.isnan(value))
    if numbers.size:
        lines.append(f"{ends_line(answer, numbers)}, smallest {float(np.nanmin(value))!r}, largest {float(np.nanmax(value))!r}")
    worded = [k for k, w in enumerate(word) if w is not None]
    if worded:
        names, counts = np.unique([word[k] for k in worded], return_counts=True)
        lines.append(f"{ends_line(answer, worded)}, steps of each word: "
                     + ", ".join(f"{w} {c}" for w, c in zip(names, counts, strict=True)))
    reasons, counts = np.unique([w for w in why if w is not None], return_counts=True)
    lines.append(f"{len(value)} steps, {counts.sum()} EMPTY"
                 + "".join(f"; {w}: {c}" for w, c in zip(reasons, counts, strict=True)))
    return lines


def read_lines(row, coin, when, answer):
    head = f"{row['code']} {coin} {when} | {name_of(row)} | unit {row['unit'] or '-'}{mark_of(row)}"
    if "keys" in answer:
        return [head, *percent_lines(answer)]
    if "T" in when:
        return [head, f"{shown(answer, 0)}, known at {utc(answer['known'][0])}"]
    return [head, *day_lines(answer)]


# ---- the three verbs ----

def do_find(lab, args):
    rows = [find_cells(lab, lab.rows[i]) for i in find_rows(lab, " ".join(args.words))]
    if args.out:
        pq.write_table(pa.table({c: pa.array([r[c] for r in rows], pa.string()) for c in FIND_COLUMNS}), args.out)
    print(f"{len(rows)} readings")
    if rows:
        print(" | ".join(FIND_COLUMNS))
    for r in rows:
        print(" | ".join(x or "-" for x in r.values()))
    return 0


def do_read(lab, args):
    day, day_start, into = parse_time(args.when, WHEN_FORM)
    row = lab.by_code.get(args.code)
    if row is None:
        raise Refusal(f"no reading of that code: {args.code}")
    try:
        answer = add_times(read_day(lab, row, args.coin, day), day_start)
    except lab.refusals as e:
        raise Refusal(f"{e} (the register's build word: {row['build']})") from e
    if "T" in args.when and "keys" not in answer:
        answer = cut_minute(answer, into)
    if args.out:
        pq.write_table(step_table(row, args.coin, answer), args.out)
    print("\n".join(read_lines(row, args.coin, args.when, answer)))
    return 0


def find_all(lab):
    """for each row, is it found by its code and by its name; and the slowest find as (seconds, code)"""
    found, slowest = [], (0.0, "")
    for i, row in enumerate(lab.rows):
        hit = True
        for typed in (row["code"], name_of(row)):
            t0 = time.perf_counter()
            hit = i in find_rows(lab, typed) and hit
            slowest = max(slowest, (time.perf_counter() - t0, row["code"]))
        found.append(hit)
    return found, slowest


def census_read(lab, row, day):
    """(read, refused or missing; the reason of a refusal or of a day with no value, else '')"""
    try:
        answer = read_day(lab, row, MARKET if row["scope"] == "market" else lab.census_coin, day)
    except lab.refusals as e:
        return ("missing" if row["build"] == "BUILT" else "refused"), str(e)
    if None in answer["why"]:
        return "read", ""
    return "read", ", ".join(sorted(set(answer["why"]))) or NO_VALUE


def census_day(lab, day, found):
    """({build word: {count: n}}, [(outcome, reason)] of each row, the slowest read as (seconds, code))"""
    counts, ends, slowest = {}, [], (0.0, "")
    for row, hit in zip(lab.rows, found, strict=True):
        t0 = time.perf_counter()
        ends.append(census_read(lab, row, day))
        slowest = max(slowest, (time.perf_counter() - t0, row["code"]))
        c = counts.setdefault(row["build"], dict.fromkeys(COUNTS, 0))
        c["found"] += hit
        c[ends[-1][0]] += 1
    return counts, ends, slowest


def census_lines(lab, counts, ends, slowest_find, slowest_read):
    lines = [f"{build}: " + ", ".join(f"{k} {n}" for k, n in c.items()) for build, c in counts.items()]
    for what, (secs, code) in (("find", slowest_find), ("read", slowest_read)):
        lines.append(f"slowest {what} {secs:.4f} s, by \"{code}\"")
    named = {"missing": [], "refused": [], "empty": []}
    for row, (outcome, why) in zip(lab.rows, ends, strict=True):
        if why:
            named["empty" if outcome == "read" else outcome].append(f"{row['code']} ({name_of(row)}): {why} | {row['build']}")
    lines.append(f"empty {len(named['empty'])} (a part of read: the reader answered, with no value at any step)")
    return lines + [f"{what} {x}" for what, xs in named.items() for x in xs]


def do_census(lab, args):
    days = [parse_time(d, DAY_FORM)[0] for d in args.day]
    for day in days:
        try:
            lab.codes(day)
        except lab.refusals as e:
            raise Refusal(str(e)) from e
    found, slowest_find = find_all(lab)
    missing = 0
    for text, day in zip(args.day, days, strict=True):
        t0 = time.perf_counter()
        counts, ends, slowest_read = census_day(lab, day, found)
        print(f"{text}: {len(lab.rows)} readings, {time.perf_counter() - t0:.2f} seconds")
        print("\n".join(census_lines(lab, counts, ends, slowest_find, slowest_read)))
        missing += sum(c["missing"] for c in counts.values())
    return 1 if missing else 0


# ---- entry ----

def parse_args(argv):
    top = argparse.ArgumentParser(prog="reading_lookup", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    verbs = top.add_subparsers(required=True)
    find, read, census = (verbs.add_parser(v) for v in ("find", "read", "census"))
    find.add_argument("words", nargs="+", metavar="WORD")
    for name in ("code", "coin", "when"):
        read.add_argument(name)
    census.add_argument("--day", action="append", required=True)
    for p, job in ((find, do_find), (read, do_read), (census, do_census)):
        p.add_argument("--settings", default=pathlib.Path(__file__).resolve().parent.parent / "settings")
        p.set_defaults(job=job)
    for p in (find, read):
        p.add_argument("--out", metavar="FILE.parquet")
    return top.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        return args.job(Lab(args.settings), args)
    except Refusal as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"failed: {type(e).__name__}: {e}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
