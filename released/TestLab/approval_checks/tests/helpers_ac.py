"""approval_checks, what the tests share: planted settings, a planted reader, rules, calls, and a recount by separate code.

Sources: ASK.md and its rulings 1 to 4, the B5 contract (answers.toml) and ARCHITECTURE.md; no code read.
The tests call main(argv) of src/approval_checks.py in this process (argv without the program's name; it returns the exit
code or raises SystemExit), or run the program itself as the contract's command does.
"""
import contextlib
import datetime as dt
import hashlib
import importlib
import io
import re
import subprocess
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

MODULE = "approval_checks"
PROGRAM = Path(__file__).resolve().parent.parent / "src" / "approval_checks.py"
PROVENANCE = "${HOME_DIR}/volat_release/TestLab/provenance/PROVENANCE_V1_0/src"
REAL_READER = "${DATA_DRIVE}/LAB_DATA/ONE_PLACE/CANDIDATES_ONEFMT_20261210/onefmt_open.py"
JUNE = int(dt.datetime(2026, 6, 1, tzinfo=dt.UTC).timestamp())
CLOCKS = list(range(0, 60, 5))
OTHERS = CLOCKS[1:]
DELAYS = [0, 3, 9, 30, 60]
D1, D2 = "2026-01-10", "2026-03-10"
RECEIPT_TYPES = {"check": pa.string(), "line": pa.string(), "value": pa.float64(), "limit": pa.float64(),
                 "result": pa.string()}
KEYS = {"HALF_DAY": "2026-02-02", "SEED": "7", "AGE_MAX_S": "5", "SHARE_CLOCKS": "0.6666666667", "CLOCKS_OVER_ZERO": "9",
        "SHARE_LATE": "0.5", "SHARE_CLIFF": "0.6666666667", "CLIFF_STEP": "0.05", "CHILDREN": "4",
        "PROVENANCE_PATH": PROVENANCE}
KEY_SCHEMA = pa.schema([("key", pa.string()), ("value", pa.string())])
BODY = [("coin", pa.string()), ("t", pa.int64()), ("day", pa.string()), ("r", pa.float64())]
CLOCK_SCHEMA = pa.schema([("clock", pa.int64()), *BODY, ("oldest_reading_s", pa.float64()),
                          ("oldest_reading", pa.string())])
THIRD_SCHEMA = CLOCK_SCHEMA.append(pa.field("third", pa.int64()))
LATE_SCHEMA = pa.schema([("delay", pa.int64()), *BODY])
CLIFF_SCHEMA = pa.schema([("cut", pa.string()), ("step", pa.int64()), *BODY])

READER = '''"""A planted one format reader: the same calls as onefmt_open, made-up values on every day."""
import calendar
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = LAB3 = HLMIN = HERE
COINS = ("AAA", "BBB")
OPEN_COINS = ("AAA", "BBB", "MARKET")
PARTS = ("PRICE", "BASE")
FIRST, LAST = 20251010, 20260531
_dy = object()


class Refused(Exception):
    pass


def _check(day):
    if not FIRST <= int(day) <= LAST:
        raise Refused("REFUSED: day %s" % day)
    return calendar.timegm(time.strptime(str(day), "%Y%m%d"))


def codes(day):
    _check(day)
    return {"A1.S01": "BASE", "B1.S01": "BASE", "C1.S01": "BASE"}


def step(code, day):
    _check(day)
    return "event" if code == "B1.S01" else 60


def kind(code, day):
    _check(day)
    return "ROWS" if code == "B1.S01" else "CLOCK"


def read(code, field, day, coins):
    _check(day)
    one = np.arange(1440) + 1.0
    return np.tile(one if field in ("v",) else one.astype("i8"), (len(coins), 1))


def candidate(code, field, day, coins):
    return read(code, field, day, coins)


def text(code, day, coins):
    _check(day)
    return np.full((len(coins), 1440), "word", object)


def band(code, day, coins):
    _check(day)
    return np.full((len(coins), 1440), 24, np.int8)


def at(code, day, coins, step=60):
    _check(day)
    n = 86400 // step
    shape = (len(coins), n)
    return {"v": np.full(shape, 5.0), "text": np.full(shape, "5.0", object), "a": np.full(shape, 1, "i4"),
            "reason": np.full(shape, "", object), "o": np.full(shape, 1, "i8"), "k": np.full(shape, 1, "i8")}


def price_bins(day, coins, fields=("te", "tl", "px", "hi", "lo", "n", "buy", "sell")):
    d0 = _check(day)
    te = (d0 + 3 * np.arange(1, 28801)) * 1_000_000
    whole = {f: (te if f == "te" else te - 3_000_000 if f == "tl" else np.full(28800, 9.0)) for f in fields}
    return {c: dict(whole) for c in coins}


def minute_close(day, coin):
    import pandas as pd
    d0 = _check(day)
    return pd.Series(np.full(1440, 9.0), index=d0 + 60 * np.arange(1, 1441), name=coin)


def slim(coin):
    import pandas as pd
    t = _check(20260310) + 60 * np.arange(1, 1441)
    return pd.DataFrame({"t": t, "sell_bn_last": 1.0, "sell_hl_last": 1.0})


def hl_minutes(day, coin):
    return slim(coin)


def pct(name, day):
    return 5


def words(coin):
    return os.path.join(HERE, "words.tsv")


def liqmap(coin, trusted_only=True):
    return 5


def liqmap_steps(coin="HYPE", trusted_only=True):
    return 5


def fresh_call(coin):
    return 5
'''

RULE_HEAD = '''import argparse
import sys

import pyarrow as pa
import pyarrow.parquet as pq

p = argparse.ArgumentParser()
for name in ("--coin", "--t", "--bases", "--out"):
    p.add_argument(name, required=True)
a = p.parse_args()
t = int(a.t)
FLAG = FLAG_HERE


def give(**row):
    pq.write_table(pa.table({k: [v] for k, v in row.items()}), a.out)


'''
# the plain rule: how many rows of the base it sees, and their sum; it takes no care of t itself
PLAIN = '''
tab = pq.read_table(a.bases + "/sizes.parquet")
n = tab.num_rows
give(picked=t % 120 == 0, n_seen=float(n), total=float(sum(tab["size"].to_pylist())))
'''


# ---------- plant ----------

def day_s(day):
    """The unix second a day YYYY-MM-DD starts."""
    return int(dt.datetime.fromisoformat(day + "T00:00:00+00:00").timestamp())


def day_of(t):
    """The calendar day of a unix second."""
    return dt.datetime.fromtimestamp(t, dt.UTC).strftime("%Y-%m-%d")


def plant(path, rows, schema=None):
    """Write rows (dicts) as a parquet table."""
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows, schema=schema), path)
    return path


def put(path, text):
    """Write a text file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def clock_rows(pays, n=2, days=(D1, D2)):
    """pays: clock -> (r in the first half, r in the second); n rows a half; readings 2 s old."""
    return [{"clock": c, "coin": "AAA", "t": day_s(day) + 3600 + 60 * i + c, "day": day, "r": float(r),
             "oldest_reading_s": 2.0, "oldest_reading": "book"}
            for c, both in pays.items() for day, r in zip(days, both, strict=True) for i in range(n)]


def example_1(n=10):
    """ASK.md example 1."""
    return clock_rows({0: (3.0, 3.0), **{c: (2.4, 1.8) for c in OTHERS}}, n)


def flat(zero, other):
    """Clock 0 pays zero, each of the 11 pays other, in both halves."""
    return clock_rows({0: (zero, zero), **{c: (other, other) for c in OTHERS}})


def third_rows(pays, n=1):
    """pays: third -> (first half, second half), the same at each of the 12 clocks."""
    out = []
    for third, both in pays.items():
        for r in clock_rows({c: both for c in CLOCKS}, n):
            out.append({**r, "t": r["t"] + 7200 * third, "third": third})
    return out


def late_rows(pays, n=2):
    """pays: delay -> (first half, second half); the same moments at each delay."""
    return [{"delay": d, "coin": "AAA", "t": day_s(day) + 60 * i, "day": day, "r": float(r)}
            for d, both in pays.items() for day, r in zip((D1, D2), both, strict=True) for i in range(n)]


def cliff_rows(pays, counts, cut="size"):
    """pays: step -> (first half, second half); counts: step -> rows, split over the halves."""
    out = []
    for step, n in counts.items():
        for i in range(n):
            half = i % 2
            day = (D1, D2)[half]
            out.append({"cut": cut, "step": step, "coin": "AAA", "t": day_s(day) + 60 * i, "day": day,
                        "r": float(pays[step][half])})
    return out


# ---------- call and read back ----------

class Said:
    """One call: the exit code, the printed lines, the error text."""

    def __init__(self, code, out, err):
        self.code, self.out, self.err = code, out, err
        self.lines = [x for x in out.splitlines() if x.strip()]
        self.last = self.lines[-1] if self.lines else ""

    def __repr__(self):
        return f"exit {self.code}\n{self.out}\n{self.err}"

    def number(self, start):
        """The number at the end of the one printed line that starts so."""
        found = [x for x in self.lines if x.startswith(start)]
        assert len(found) == 1, (start, self)
        return float(re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", found[0][len(start):])[-1])


def call(*argv):
    """main(argv) in this process."""
    module = importlib.import_module(MODULE)
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = module.main([str(x) for x in argv])
        except SystemExit as stop:
            code = stop.code
    return Said(code or 0, out.getvalue(), err.getvalue())


def run(*argv, program=None):
    """The program itself, as the contract's command."""
    path = Path(program or PROGRAM)
    assert path.is_file(), f"no program {path}"
    done = subprocess.run([sys.executable, "-B", str(path), *[str(x) for x in argv]], capture_output=True, text=True,
                          timeout=600, check=False)
    return Said(done.returncode, done.stdout, done.stderr)


def prints(folder):
    """The sha256 of every file under a folder."""
    return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob("*")) if p.is_file()}


class Lab:
    """A planted home: settings, a planted reader, an OUT, and the inputs of one check."""

    def __init__(self, root):
        self.root, self.out, self.in_ = root, root / "out", root / "in"
        self.reader = put(root / "reader" / "onefmt_open.py", READER)
        put(root / "reader" / "words.tsv", "a word")
        self.settings = root / "settings"
        self.set()

    def set(self, **change):
        """The settings with changes (None drops a key)."""
        values = {**KEYS, "READER_PATH": str(self.reader), **change}
        plant(self.settings / "settings.parquet", [{"key": k, "value": v} for k, v in values.items() if v is not None],
              KEY_SCHEMA)

    def table(self, check, rows, schema=None):
        """Plant TABLE of a check."""
        kinds = {"clocks": THIRD_SCHEMA if rows and "third" in rows[0] else CLOCK_SCHEMA, "late": LATE_SCHEMA,
                 "cliff": CLIFF_SCHEMA}
        return plant(self.in_ / f"{check}.parquet", rows, schema or kinds[check])

    def check(self, check, rows, how=call):
        """One table check on planted rows."""
        return how(check, "--table", self.table(check, rows), "--out", self.out, "--settings", self.settings)

    def rule(self, body, name="pick.py", flag=None):
        """Plant RULE: the head that parses its call, then the body."""
        return put(self.root / "rule" / name, RULE_HEAD.replace("FLAG_HERE", repr(flag)) + body)

    def later(self, how=call, picks=None, bases=None, rule=None, out=None):
        """The check later on what is planted."""
        return how("later", "--picks", picks or self.in_ / "T.parquet", "--rule", rule or self.root / "rule" / "pick.py",
                   "--bases", bases or self.in_ / "bases", "--out", out or self.out, "--settings", self.settings)

    def rows(self, check, k=1):
        """The receipt as line -> row, its form asserted."""
        path = self.out / f"approval_{check}_{k}.parquet"
        assert path.is_file(), prints(self.root)
        with pq.ParquetFile(path) as f:
            tab = f.read()
        assert {n: tab.schema.field(n).type for n in tab.column_names} == RECEIPT_TYPES
        assert tab.column_names == list(RECEIPT_TYPES)
        got = tab.to_pylist()
        assert {r["check"] for r in got} == {check}
        assert len({r["line"] for r in got}) == len(got)
        return {r["line"]: r for r in got}

    def results(self, check, k=1):
        """line -> result."""
        return {n: r["result"] for n, r in self.rows(check, k).items()}

    def nothing(self):
        """Nothing was written."""
        assert not self.out.is_dir() or not [p for p in self.out.rglob("*") if p.is_file()], prints(self.out)

    def is_pass(self, said, check, k=1):
        assert (said.code, said.last) == (0, "PASS"), said
        assert set(self.results(check, k).values()) == {"PASS"}

    def is_fail(self, said, check, *lines):
        """FAIL, naming exactly these lines, in the receipt too."""
        assert said.code == 1 and said.last.startswith("FAIL (") and said.last.endswith(")"), said
        got = self.results(check)
        assert {n for n, r in got.items() if r == "FAIL"} == set(lines), (got, said)
        for line in lines:
            assert line in said.last, said
        assert "PASS" not in [x.strip() for x in said.lines]

    def cannot_tell(self, said, check, *words):
        """CANNOT TELL, no value, no pass line judged."""
        assert said.code == 1 and said.last.startswith("CANNOT TELL (") and said.last.endswith(")"), said
        for word in words:
            assert word in said.last, (word, said)
        assert "PASS" not in said.out, said
        got = self.rows(check)
        assert got and all(r["value"] is None and r["result"] == "CANNOT TELL" for r in got.values()), got

    def is_refused(self, said):
        assert said.code == 2 and said.err.strip(), said
        assert not said.out.strip(), said
        self.nothing()


# ---------- the recount, by other code than the tool's ----------

def avg(numbers):
    """The plain mean of a list."""
    seen = list(numbers)
    return sum(seen) / len(seen)


def half_of(row, half_day):
    """1 up to and with the half day, else 2."""
    return 1 if row["day"] <= half_day else 2


def share_line(part, whole, limit):
    """(value, result) of a share line."""
    if whole <= 0:
        return None, "FAIL"
    return part / whole, "PASS" if part / whole >= limit - 1e-9 else "FAIL"


def over_zero(x):
    return x, "PASS" if x > 0 else "FAIL"


def recount_clocks(rows, half_day="2026-02-02", share=0.6666666667, fewest=9):
    """line -> (value, result), then the mean of the 11 and of the 12."""
    whole = {c: avg(r["r"] for r in rows if r["clock"] == c) for c in CLOCKS}
    by_half = {h: avg(avg(r["r"] for r in rows if r["clock"] == c and half_of(r, half_day) == h) for c in OTHERS)
               for h in (1, 2)}
    eleven = avg(whole[c] for c in OTHERS)
    count = float(sum(whole[c] > 0 for c in OTHERS))
    lines = {"a first half": over_zero(by_half[1]), "a second half": over_zero(by_half[2]),
             "b": (count, "PASS" if count >= fewest else "FAIL"), "c": share_line(eleven, whole[0], share)}
    return lines, eleven, avg(whole.values())


def recount_late(rows, half_day="2026-02-02", share=0.5):
    """line -> (value, result)."""
    lines = {}
    for d in DELAYS[1:]:
        for h, word in ((1, "first half"), (2, "second half")):
            lines[f"{d} s {word}"] = over_zero(avg(r["r"] for r in rows if r["delay"] == d and half_of(r, half_day) == h))
    lines["60 s share"] = share_line(avg(r["r"] for r in rows if r["delay"] == 60),
                                     avg(r["r"] for r in rows if r["delay"] == 0), share)
    return lines


def recount_cliff(rows, half_day="2026-02-02", share=0.6666666667):
    """line -> (value, result)."""
    lines = {}
    for cut in sorted({r["cut"] for r in rows}):
        mine = [r for r in rows if r["cut"] == cut]
        for s in (-1, 1):
            for h, word in ((1, "first half"), (2, "second half")):
                lines[f"{cut} {s} {word}"] = over_zero(
                    avg(r["r"] for r in mine if r["step"] == s and half_of(r, half_day) == h))
            lines[f"{cut} {s} share"] = share_line(avg(r["r"] for r in mine if r["step"] == s),
                                                   avg(r["r"] for r in mine if r["step"] == 0), share)
    return lines


def same_lines(got, want):
    """The receipt holds exactly the recounted lines, values within 1e-9."""
    assert set(got) == set(want), (got, want)
    for line, (value, result) in want.items():
        assert got[line]["result"] == result, (line, got[line], value, result)
        if value is None:
            assert got[line]["value"] is None, (line, got[line])
        else:
            assert abs(got[line]["value"] - value) < 1e-9, (line, got[line], value)
