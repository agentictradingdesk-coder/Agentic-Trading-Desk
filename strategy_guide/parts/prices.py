"""Reads prices from a file or a folder, whatever the columns are called, and keeps them in one simple shape.

One row is one step (a day, an hour) of one name (a share, a coin). The file needs a time and a closing price. Open, high,
low and volume are used when they are there, and every other column of numbers comes along under its own name.
Nothing is repaired in silence: a row that cannot be read is left out and counted.
"""
import contextlib
import csv
import datetime as dt
import glob
import gzip
import itertools
import json
import math
import os
import re
import sys
import unicodedata
from array import array

NAN = float("nan")
MOST_ROWS = 3_000_000
KNOWN = {
    "time": ("date", "time", "timestamp", "datetime", "day", "open_time", "ts", "t", "period", "trading_day", "formatted_date", "datum", "fecha", "zeit"),
    "name": ("symbol", "ticker", "name", "coin", "instrument", "asset", "code", "isin", "permno", "pair", "sym", "simbolo", "wkn"),
    "open": ("open", "o", "open_price", "px_open", "eroffnung", "eroffnungskurs", "erster", "apertura"),
    "high": ("high", "h", "max", "high_price", "px_high", "hoch", "tageshoch", "maximo"),
    "low": ("low", "l", "min", "low_price", "px_low", "tief", "tagestief", "minimo"),
    "close": ("close", "c", "last", "price", "close_price", "px_last", "close_last", "adj_close", "adjusted_close", "schlusskurs", "schluss", "zuletzt", "cierre", "ultimo"),
    "volume": ("volume", "v", "vol", "base_volume", "px_volume", "shares_traded", "stucke", "stuecke", "volumen"),
}
NOTHING = {"", "-", "--", "n/a", "na", "nan", "null", "none"}
BIG = {"K": 1e3, "M": 1e6, "B": 1e9}
WITH_MONTH = ("%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%d-%b-%Y", "%d %B %Y")   # Jan 31, 2024 and its cousins
ADJUSTED = ("adj_close", "adjusted_close", "close_adj", "adjclose")


class CannotRead(Exception):
    """The file cannot be used as it is; the message says what to do."""


class Rows:
    """All steps of one name, oldest first. at[i] is the place of row i in the list of all steps."""

    def __init__(self):
        self.at = array("q")
        self.col = {}

    def __len__(self):
        return len(self.at)


class Prices:
    def __init__(self):
        self.times, self.rows, self.notes = [], {}, []
        self.columns, self.unread, self.unread_examples, self.twice, self.fixed_order = [], 0, [], 0, 0

    @property
    def names(self):
        return list(self.rows)

    def count(self):
        return sum(len(r) for r in self.rows.values())

    def gap(self):
        """The usual time between two steps, in seconds."""
        gaps = sorted(b - a for a, b in zip(self.times, self.times[1:]))
        return gaps[len(gaps) // 2] if gaps else 0

    def step(self):
        """What one step is, in a word."""
        g = self.gap()
        for word, seconds in (("minute", 60), ("hour", 3600), ("day", 86400), ("week", 7 * 86400)):
            if abs(g - seconds) <= seconds * 0.05:
                return word
        if 27 * 86400 < g < 32 * 86400:
            return "month"
        return f"step of {g // 60} minutes" if 60 <= g < 86400 else f"step of {g / 86400:.0f} days" if g else "step"

    def when(self, k):
        """The time of step k, the way a person writes it."""
        return written(self.times[k], self.gap() >= 86400 * 0.95)

    def years(self):
        return (self.times[-1] - self.times[0]) / (365.25 * 86400) if len(self.times) > 1 else 0.0


def written(seconds, whole_days):
    t = dt.datetime(1970, 1, 1) + dt.timedelta(seconds=seconds)
    return t.strftime("%Y-%m-%d" if whole_days else "%Y-%m-%d %H:%M")


def seconds_of(text):
    """2025-07-01 or 2025-07-01 14:30 as seconds."""
    return int((dt.datetime.fromisoformat(text.strip().replace("Z", "")) - dt.datetime(1970, 1, 1)).total_seconds())


def plain(word):
    without_accents = "".join(c for c in unicodedata.normalize("NFKD", word) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "_", without_accents.strip().lower()).strip("_")


def find_time(samples):
    """How the times in this file are written. Gives a function that turns one of them into seconds."""
    s = [x.strip() for x in samples if x.strip()][:4000]
    if not s:
        raise CannotRead("The column with the time is empty.")
    if all(re.fullmatch(r"\d{8}", x) for x in s):
        return lambda x: seconds_of(f"{x[:4]}-{x[4:6]}-{x[6:8]}")
    if all(re.fullmatch(r"\d{9,19}(\.0*)?", x) for x in s):
        digits = max(len(x.split(".")[0]) for x in s)
        part = 1 if digits <= 10 else 10 ** 3 if digits <= 13 else 10 ** 6 if digits <= 16 else 10 ** 9
        return lambda x: int(x.split(".")[0]) // part
    if all(re.match(r"\d{4}[-/.]\d{1,2}[-/.]\d{1,2}", x) for x in s):
        def iso(x):
            m = re.match(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?:[T ](\d{1,2}):(\d{2})(?::(\d{2}))?(?:\.\d+)?)?\s*(Z|[+-]\d{2}:?\d{2})?", x.strip())
            t = dt.datetime(int(m[1]), int(m[2]), int(m[3]), int(m[4] or 0), int(m[5] or 0), int(m[6] or 0))
            away = 0
            if m[7] and m[7] != "Z" and m[4]:
                hh, mm = m[7][1:3], m[7][-2:]
                away = (int(hh) * 3600 + int(mm) * 60) * (1 if m[7][0] == "+" else -1)
            return int((t - dt.datetime(1970, 1, 1)).total_seconds()) - away
        return iso
    parts = [re.match(r"(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})(?:[T ](\d{1,2}):(\d{2}))?", x) for x in s]
    if all(parts):
        first, second = max(int(m[1]) for m in parts), max(int(m[2]) for m in parts)
        if first <= 12 and second <= 12:
            raise CannotRead(f"The dates look like {s[0]}. I cannot tell the day from the month. Write them as 2025-07-31.")
        day_first = first > 12

        def other(x):
            m = re.match(r"(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})(?:[T ](\d{1,2}):(\d{2}))?", x.strip())
            d, mo = (m[1], m[2]) if day_first else (m[2], m[1])
            return int((dt.datetime(int(m[3]), int(mo), int(d), int(m[4] or 0), int(m[5] or 0)) - dt.datetime(1970, 1, 1)).total_seconds())
        return other
    for way in WITH_MONTH:
        try:
            return [dt.datetime.strptime(x, way) for x in s] and (lambda x, way=way: int((dt.datetime.strptime(x.strip(), way) - dt.datetime(1970, 1, 1)).total_seconds()))
        except ValueError:
            continue
    raise CannotRead(f"I cannot read the times: the first one is {s[0]!r}. Write them as 2025-07-31 or 2025-07-31 14:30.")


@contextlib.contextmanager
def open_text(path):
    kind = gzip.open if path.endswith(".gz") else open
    with kind(path, "rt", encoding="utf-8-sig", newline="") as fh:
        yield fh


def files_of(place):
    if os.path.isdir(place):
        found = sorted(f for ending in ("csv", "tsv", "txt", "csv.gz", "tsv.gz") for f in glob.glob(os.path.join(place, "*." + ending)))
        if not found:
            raise CannotRead(f"There is no .csv file in {place}.")
        return found
    if not os.path.exists(place):
        raise CannotRead(f"There is no file {place}.")
    if place.endswith((".parquet", ".xlsx", ".xls", ".feather")):
        raise CannotRead(f"{os.path.basename(place)} is not a text table. Save it as .csv first (your agent can do that) and give me that file.")
    return [place]


def stem(path):
    return re.sub(r"\.(csv|tsv|txt)(\.gz)?$", "", os.path.basename(path))


def read(place):
    """Reads one file, or a folder with one file per name."""
    out, raw, seen_columns = Prices(), {}, None
    files = files_of(place)
    for path in files:
        with open_text(path) as fh:
            first = fh.readline()
        cut = max((first.count(c), c) for c in (",", ";", "\t", "|"))[1]
        with open_text(path) as fh:
            table = csv.reader(fh, delimiter=cut)
            head = [plain(h) for h in next(table, [])]
            where = columns_of(head, path)
            seen_columns = seen_columns or [h for h in head]
            read_rows(table, head, where, cut, path, raw, out, len(files) > 1)
    if not raw:
        raise CannotRead("Not one row could be read.")
    every = sorted({t for rows in raw.values() for t in rows["time"]})
    place_of = {t: k for k, t in enumerate(every)}
    out.times = every
    extras = sorted({c for rows in raw.values() for c in rows if c not in ("time", "open", "high", "low", "close", "volume")})
    out.columns = [c for c in ("open", "high", "low", "close", "volume") if any(c in rows for rows in raw.values())] + extras
    for name in sorted(raw):
        out.rows[name] = tidy(raw[name], place_of, out)
    return out


def columns_of(head, path):
    where = {}
    for what, words in KNOWN.items():
        for w in words:
            if w in head:
                where[what] = head.index(w)
                break
    adjusted = next((a for a in ADJUSTED if a in head), None)
    if adjusted and head[where["close"]] != adjusted:
        where["adjusted"] = head.index(adjusted)
    missing = [w for w in ("time", "close") if w not in where]
    if missing:
        raise CannotRead(f"{os.path.basename(path)}: I find no column for the {' and the '.join('closing price' if m == 'close' else m for m in missing)}. "
                         f"The columns are: {', '.join(head) or 'none'}. Rename them to date, name, open, high, low, close, volume.")
    return where


def decimal_comma(samples, cut):
    """Is 12,5 twelve and a half in this file? 1,191.73 says no, 1.191,73 and 12,5 say yes. A lone 1,191 is only clear from the rest of the file."""
    if any(re.search(r",\d{3}\.\d", x) for x in samples):
        return False
    if any(re.search(r"\.\d{3},\d|,(?:\d{1,2}|\d{4,})$", x.strip()) for x in samples):
        return True
    return cut != "," and any("," in x for x in samples)


def number(text, comma):
    if not comma:
        try:
            return float(text)
        except ValueError:
            pass
    text = re.sub(r"[\s$€£%]", "", text)
    if text.lower() in NOTHING:
        return NAN
    times = BIG.get(text[-1].upper(), 1)
    if times > 1:
        text = text[:-1]
    return times * float(text.replace(".", "").replace(",", ".") if comma else text.replace(",", ""))


def read_rows(table, head, where, cut, path, raw, out, many_files):
    """Puts the rows of one file into raw[name][column]."""
    first = [r for r in itertools.islice(table, 4000) if any(x.strip() for x in r)]
    clock = find_time([r[where["time"]] for r in first if len(r) > where["time"]])
    comma = decimal_comma([r[where["close"]] for r in first if len(r) > where["close"]], cut)
    used = set(where.values())
    more = [(i, h) for i, h in enumerate(head) if h and i not in used and h not in KNOWN["name"] and is_number_column(first, i, comma)]
    fixed_name, known_times = None if "name" in where else stem(path), {}
    order = [w for w in ("open", "high", "low", "close", "volume") if w in where]

    def rows():
        yield from first
        yield from table
    for r in rows():
        if not r or not any(x.strip() for x in r):
            continue
        try:
            t_text = r[where["time"]]
            t = known_times.get(t_text)
            if t is None:
                t = known_times[t_text] = clock(t_text)
            values = {w: number(r[where[w]], comma) for w in order}
            if not values["close"] > 0 or math.isinf(values["close"]):
                raise ValueError("no price")
            if "adjusted" in where:
                share = number(r[where["adjusted"]], comma) / values["close"]
                for w in ("open", "high", "low", "close"):
                    if w in values:
                        values[w] *= share
            name = fixed_name or r[where["name"]].strip()
            if not name:
                raise ValueError("no name")
        except (ValueError, IndexError, TypeError, KeyError, OverflowError):
            out.unread += 1
            if len(out.unread_examples) < 3:
                out.unread_examples.append(cut.join(r)[:120])
            continue
        keep = raw.setdefault(name, {"time": array("q"), **{w: array("d") for w in order}, **{h: array("d") for _, h in more}})
        keep["time"].append(t)
        for w in order:
            keep[w].append(values[w])
        for i, h in more:
            try:
                keep[h].append(number(r[i], comma))
            except (ValueError, IndexError):
                keep[h].append(NAN)
        out.count_read = getattr(out, "count_read", 0) + 1
        if out.count_read > MOST_ROWS:
            raise CannotRead(f"This is more than {MOST_ROWS:,} rows. Take fewer names or a longer step (hours in place of minutes).")
    if "adjusted" in where and "adjusted" not in out.notes:
        out.notes.append("adjusted")


def is_number_column(rows, i, comma):
    seen = [r[i] for r in rows[:400] if len(r) > i and r[i].strip()]
    good = 0
    for x in seen:
        try:
            number(x, comma)
            good += 1
        except ValueError:
            pass
    return bool(seen) and good >= 0.9 * len(seen)


def tidy(raw, place_of, out):
    """One name: oldest first, each step once (the last one written counts)."""
    order = sorted(range(len(raw["time"])), key=raw["time"].__getitem__)
    if order != list(range(len(order))):
        out.fixed_order += 1
    keep = []
    for i in order:
        if keep and raw["time"][keep[-1]] == raw["time"][i]:
            out.twice += 1
            keep[-1] = i
        else:
            keep.append(i)
    rows = Rows()
    rows.at = array("q", (place_of[raw["time"][i]] for i in keep))
    for c, values in raw.items():
        if c != "time":
            rows.col[c] = array("d", (values[i] for i in keep))
    for c in ("open", "high", "low", "volume"):
        if c in out.columns and c not in rows.col:
            rows.col[c] = array("d", [NAN]) * len(keep)
    return rows


def keep_fast(prices, path, belongs_to):
    """The same prices once more, as plain numbers one after the other: read in a moment, while a large text table takes a minute."""
    names = list(prices.rows)
    head = {"belongs_to": belongs_to, "order": sys.byteorder, "times": len(prices.times), "columns": prices.columns, "names": names, "rows": [len(prices.rows[n]) for n in names]}
    with open(path, "wb") as fh:
        fh.write((json.dumps(head) + "\n").encode())
        array("q", prices.times).tofile(fh)
        for n in names:
            array("q", prices.rows[n].at).tofile(fh)
            for c in prices.columns:
                prices.rows[n].col[c].tofile(fh)


def read_fast(path, belongs_to):
    """What keep_fast wrote, when it still belongs to the text table. Otherwise nothing, and the text table is read."""
    try:
        with open(path, "rb") as fh:
            head = json.loads(fh.readline())
            if head["belongs_to"] != belongs_to or head["order"] != sys.byteorder:
                return None
            out, times = Prices(), array("q")
            times.fromfile(fh, head["times"])
            out.times, out.columns = times.tolist(), head["columns"]
            for n, many in zip(head["names"], head["rows"]):
                rows = out.rows[n] = Rows()
                rows.at.fromfile(fh, many)
                for c in out.columns:
                    rows.col[c] = array("d")
                    rows.col[c].fromfile(fh, many)
            return out
    except (OSError, ValueError, KeyError, EOFError):
        return None


def write(prices, path, first=None, last=None):
    """Writes the steps first..last (places in the list of all steps) as one plain table."""
    days = prices.gap() >= 86400 * 0.95
    first, last = 0 if first is None else first, len(prices.times) - 1 if last is None else last
    with (gzip.open(path, "wt", newline="") if path.endswith(".gz") else open(path, "w", newline="")) as fh:
        w = csv.writer(fh)
        w.writerow(["date", "name"] + prices.columns)
        for name, rows in prices.rows.items():
            for i, k in enumerate(rows.at):
                if first <= k <= last:
                    w.writerow([written(prices.times[k], days), name] + ["" if (v := rows.col[c][i]) != v else repr(v) for c in prices.columns])
