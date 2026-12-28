"""The locked tests of reading_lookup (tester8, T2, 2026-12-10), from SCOPE, the contract, ARCHITECTURE and rulings 1 to 5.

For the builder, how these tests read the tool:
- reading_lookup.main(argv) takes the words after the program name and returns the exit code (or ends with SystemExit of it).
- A refusal is one line, on either stream. A fault (exit 3) is also returned, never a traceback out of main.
- census prints for each day and build word one line: the build word, then found, read, refused, missing, in that order
  (labels between them are fine), and one line each that says "slowest find" and "slowest read", with the code and seconds.
- The made-up reader (FAKE) has the real reader's functions, shapes and refusals; the real one is used by test_real_*.
"""
import contextlib
import datetime
import importlib.util
import io
import os
import re
import time
from collections import Counter

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
import reading_lookup as tool
from hypothesis import given, settings
from hypothesis import strategies as st

DAY = "2026-03-15"
FIND_COLS = ["code", "name", "meaning", "unit", "scope", "step", "build", "status", "first", "last", "where"]
READ_COLS = ["code", "coin", "known_at", "value", "word", "unit", "build", "empty_reason"]
MARKET_WHY = "a market reading: ask for MARKET"
NO_VALUE = "the reader holds no value"

FAKE = '''
import types
import numpy as np
import pyarrow as pa
FIRST, LAST = 20251010, 20260531
COINS = ("ADA", "BTC", "HYPE")
OPEN_COINS = ("BTC", "HYPE", "MARKET")


class Refused(Exception):
    pass


class NotBuilt(LookupError):
    pass


class Duplicate(ValueError):
    pass


class StaleInput(ValueError):
    pass


class BlockChanged(ValueError):
    pass


class WrongKind(ValueError):
    pass


class LawRefused(PermissionError):
    pass


DY = types.SimpleNamespace(NotBuilt=NotBuilt, Duplicate=Duplicate, StaleInput=StaleInput, BlockChanged=BlockChanged,
                           WrongKind=WrongKind, Refused=LawRefused)
STORE = ("T.NUM.long", "T.NUM", "T.SLOW", "T.SLOWX", "T.FIVE", "T.WORD", "T.ROWS", "T.ROWW", "T.MKT", "T.EMPTY", "T.GONE",
         "T.DUP", "T.STALE", "T.BOOM")


def _check(day, coins):
    d = int(day)
    bad = [c for c in coins if c not in COINS and c != "MARKET"]
    if bad:
        raise Refused("REFUSED: coins %s are not among the open coins %s" % (bad, " ".join(COINS)))
    if not FIRST <= d <= LAST:
        raise Refused("REFUSED: day %d is outside the open days %d..%d" % (d, FIRST, LAST))
    return d


def codes(day):
    d = _check(day, [])
    return {c: "X1.FAKE" for c in STORE if not (c == "T.GONE" and d == LAST)}


def _open(code, day, coins):
    d = _check(day, coins)
    if code not in codes(d):
        raise NotBuilt("%s %s: no part holds this code that day" % (code, d))
    if code == "T.DUP":
        raise Duplicate("T.DUP %d: held by parts A, B: refused" % d)
    if code == "T.STALE":
        raise StaleInput("T.STALE %d: STALE_INPUT, refused" % d)
    if code == "T.BOOM":
        raise ValueError("disk gone")
    held = [c for c in coins if c not in OPEN_COINS]
    if held:
        raise Refused("REFUSED: part X1.FAKE is open for %s only; held back: %s" % (" ".join(OPEN_COINS), " ".join(held)))
    return d


def kind(code, day):
    _open(code, day, [])
    return "ROWS" if code.startswith("T.ROW") else "CLOCK"


def _one(code, coin):
    if code in ("T.NUM", "T.NUM.long", "T.GONE"):
        v = np.arange(1440) * 0.25 + 11.25
        v[100], v[200], v[1439] = -303.5, 404.125, 22.75
        v[300:337] = np.nan
    elif code in ("T.SLOW", "T.SLOWX"):
        v = np.arange(288) + 1000.0
        if code == "T.SLOWX":
            v[145:] = -900000.0
    elif code == "T.FIVE":
        v = np.arange(17280) * 2.0
    elif code == "T.MKT":
        v = np.arange(1440) + 7000.0
        return v if coin == "MARKET" else v * np.nan
    else:
        v = np.full(1440, np.nan)
    if coin == "MARKET":
        return v * np.nan
    return v if coin == "HYPE" else v * -3.0


def read(code, field, day, coins):
    d = _open(code, day, coins)
    if kind(code, d) == "ROWS":
        raise WrongKind("%s %d: a ROWS code; read() reads CLOCK codes" % (code, d))
    if field != "v" or code == "T.WORD":
        raise NotBuilt("%s %d: part X1.FAKE has no field %s" % (code, d, field))
    return np.array([_one(code, c) for c in coins])


def text(code, day, coins):
    d = _open(code, day, coins)
    if code != "T.WORD":
        raise NotBuilt("%s %d: part X1.FAKE has no field w" % (code, d))
    out = np.full((len(coins), 1440), None, object)
    out[:, :900], out[:, 900:] = "UP", "DOWN"
    out[:, 500:503] = None
    return out


def at(code, day, coins, step=60):
    d = _open(code, day, coins)
    if kind(code, d) != "ROWS":
        raise WrongKind("%s %d: a CLOCK code; rows() and at() read ROWS codes" % (code, d))
    n = 86400 // step
    v = np.tile(np.arange(n) + 5000.0, (len(coins), 1))
    t = np.array([[str(x) for x in r] for r in v], object)
    if code == "T.ROWW":
        t[:] = "CALM"
        v[:] = np.nan
    why = np.full(v.shape, "", object)
    v[:, :60], t[:, :60], why[:, :60] = np.nan, "", "NO_ROW_KNOWN"
    return {"v": v, "text": t, "reason": why, "a": np.zeros(v.shape, np.int32), "o": np.zeros(v.shape, np.int64),
            "k": np.zeros(v.shape, np.int64)}


def step(code, day):
    return "event" if kind(code, day) == "ROWS" else 86400 // (17280 if code == "T.FIVE" else 1440)


def pct(name, day):
    _check(day, [])
    if name != "PCTT":
        raise Refused("REFUSED: the PCT part holds PCTT")
    return pa.table({"owner": ["HYPE", "BTC", "HYPE"], "metric": ["m1", "m1", "m2"], "side": ["up", "up", "down"],
                     "window": ["14d", "14d", "24h"], "c_70": [1.5, 9.5, 2.5]})


def candidate(code, field, day, coins):
    d = _check(day, coins)
    if [c for c in coins if c not in OPEN_COINS]:
        raise Refused("REFUSED: candidate readings are open for %s only" % " ".join(OPEN_COINS))
    if code == "T.CAND":
        return np.tile(np.arange(1440) + 3000.5, (len(coins), 1))
    if code == "T.CANDW":
        return np.full((len(coins), 1440), "MAYBE", object)
    raise Refused("REFUSED: no candidate reading %s on %d" % (code, d))
'''

HEAD = ["code", "card_name", "short", "kind", "unit", "scope", "step", "step_s", "meaning", "first", "last", "build", "source",
        "register_status"]


def row(code, name, short, meaning, unit="bps", scope="coin", step="1 min", build="BUILT", first="20250910", last="20260309"):
    return {"code": code, "card_name": name, "short": short, "kind": "VALUE", "unit": unit, "scope": scope, "step": step,
            "step_s": "60", "meaning": meaning, "first": first, "last": last, "build": build, "source": "here",
            "register_status": "IN_FORCE"}


ROWS = [
    row("T.NUM.long", "the long one", "num_long", "longs forced out"),
    row("T.NUM", "mark premium over index, bp", "mark_premium", 'the "how far" 5" band'),
    row("T.SLOW", "slow one", "slow_one", "a value of five minutes", step="5 min"),
    row("T.SLOWX", "slow other", "slow_other", "a value of five minutes too", step="5 min"),
    row("T.FIVE", "five seconds", "five_s", 'the 5" open quote only'),
    row("T.WORD", "direction", "direction_word", "which way", unit="word"),
    row("T.ROWS", "an event value", "event_value", "known when it came"),
    row("T.ROWW", "an event word", "event_word", "known when it came", unit="word"),
    row("T.MKT", "whole market", "whole_market", "Liquidations of the market", scope="market"),
    row("T.EMPTY", "nothing there", "nothing_there", "never a value"),
    row("T.GONE", "", "gone_short", "not on the last day", unit=""),
    row("PCTT.c_70", "percent table column c_70", "c_70", "a cut", unit="metric_unit", scope="table"),
    row("T.CAND", "maybe one", "maybe_one", "open", build="CANDIDATE"),
    row("T.CANDW", "maybe word", "maybe_word", "open", unit="word", build="CANDIDATE"),
    row("T.CREF", "maybe none", "maybe_none", "open", build="CANDIDATE"),
    row("T.NB", "never made", "never_made", "planned", unit="", build="NOT_BUILT", first="", last=""),
]
LOST = row("T.LOST", "lost reading", "lost_reading", "in no store")
DUP = row("T.DUP", "two parts", "two_parts", "held twice")
STALE = row("T.STALE", "old input", "old_input", "input changed")
BOOM = row("T.BOOM", "broken disk", "broken_disk", "a fault")


def write_settings(folder, register, reader):
    cells = {"register": [str(register)], "reader": [str(reader)], "census_coin": ["HYPE"]}     # ruling reading_lookup_5
    pq.write_table(pa.table(cells), folder / "settings.parquet")
    return folder


def write_register(path, rows, head=HEAD):
    lines = ["# a comment", '# another "one"\twith a tab', "\t".join(head)] + ["\t".join(r[c] for c in head) for r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


@pytest.fixture(scope="session")
def lab(tmp_path_factory):
    """make(rows) gives a settings folder whose register holds these rows; .reader is the made-up reader, loaded apart."""
    home = tmp_path_factory.mktemp("lab")
    path = home / "fake_open.py"
    path.write_text(FAKE, encoding="utf-8")

    def make(rows=None, head=HEAD):
        d = tmp_path_factory.mktemp("set")
        write_register(d / "REG.tsv", ROWS if rows is None else rows, head)
        return write_settings(d, d / "REG.tsv", path)

    make.reader = load_reader(path, "apart_fake")
    make.path = path
    make.base = make()
    return make


def load_reader(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(where, *argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = tool.main([str(a) for a in argv] + ["--settings", str(where)])
        except SystemExit as e:
            rc = e.code
    return rc or 0, out.getvalue(), err.getvalue()


def table(where, path, *argv):
    rc, out, err = run(where, *argv, "--out", path)
    assert rc == 0, out + err
    with pq.ParquetFile(path) as f:
        return f.read()


def nums(text):
    return {float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", re.sub(r"(?<=\d),(?=\d{3})", "", text))}


def start(day):
    return int(datetime.datetime.strptime(str(day).replace("-", ""), "%Y%m%d").replace(tzinfo=datetime.timezone.utc).timestamp())


def is_text(t):
    return pa.types.is_string(t) or pa.types.is_large_string(t)


def one_line(rc, out, err):
    assert rc == 2, (rc, out, err)
    lines = [x for x in (out + err).splitlines() if x.strip()]
    assert len(lines) == 1, lines
    return lines[0]


# ---- the recount: separate code that asks the reader itself ----

def ask_reader(rd, code, coin, day, held):
    """(sort, steps) of a reading; one call of the reader where it can be, as each call adds a line to its open log"""
    if code not in held:
        arr, sort = rd.candidate(code, "v", day, [coin])[0], "candidate"
    else:
        try:
            arr, sort = rd.read(code, "v", day, [coin])[0], "number"
        except rd.DY.WrongKind:
            got = rd.at(code, day, [coin])
            return "rows", [(float(v), None) if v == v else (None, t or None) for v, t in zip(got["v"][0], got["text"][0])]
        except rd.DY.NotBuilt:
            arr, sort = rd.text(code, day, [coin])[0], "word"
    sort = "market" if coin == "MARKET" and sort != "candidate" else sort
    if arr.dtype == object:
        return sort, [(None, w or None) for w in arr]
    return sort, [(float(v) if v == v else None, None) for v in arr]


def reader_steps(rd, code, scope, coin, day):
    """[(value or None, word or None)] of each step of the day, from the reader called directly"""
    day = int(str(day).replace("-", ""))
    held = rd.codes(day)
    if scope == "market" and coin != "MARKET":
        return [(None, None)] * len(ask_reader(rd, code, "MARKET", day, held)[1])
    return ask_reader(rd, code, coin, day, held)[1]


def wrong(tab, rd, code, scope, coin, day):
    """is the tool's table of this reading anything but the reader's?"""
    want = reader_steps(rd, code, scope, coin, day)
    gap = 86400 // len(want)
    d0 = start(day)
    if tab.column("code").to_pylist() != [code] * len(want) or tab.column("coin").to_pylist() != [coin] * len(want):
        return True
    if tab.column("known_at").to_pylist() != [d0 + gap * k for k in range(len(want))]:
        return True
    if list(zip(tab.column("value").to_pylist(), tab.column("word").to_pylist())) != want:
        return True
    return [w is None for w in tab.column("empty_reason").to_pylist()] != [w != (None, None) for w in want]


def recount(rd, rows, day):
    """{build word: [found, read, refused, missing]} for one day, and the sort of each reading read"""
    day = int(str(day).replace("-", ""))
    named = tuple(getattr(rd.DY, n) for n in ("NotBuilt", "Duplicate", "StaleInput", "BlockChanged", "WrongKind", "Refused"))
    tabs, counts, sorts = {}, {}, {}
    held = rd.codes(day)
    for r in rows:
        code, build = r["code"], r["build"]
        c = counts.setdefault(build, [0, 0, 0, 0])
        c[0] += 1
        coin = "MARKET" if r["scope"] == "market" else "HYPE"
        ok = False
        if build != "NOT_BUILT":
            try:
                if code.startswith("PCT") and "." in code:
                    t, col = code.split(".", 1)
                    if t not in tabs:
                        tabs[t] = rd.pct(t, day)
                    ok = col in tabs[t].column_names
                    sort = "percent table"
                else:
                    sort = ask_reader(rd, code, coin, day, held)[0]
                    ok = True
            except (rd.Refused,) + named:
                ok = False
        if ok:
            sorts.setdefault(sort, r)
        c[1 if ok else 3 if build == "BUILT" else 2] += 1
    return counts, sorts


def census_counts(out, word):
    """the four counts printed after a build word, one list per day, in print order"""
    flat = re.sub(r"(?<=\d),(?=\d{3})", "", out)
    whole = r"(?<![\w.\-])(\d+)(?!\w|\.\d|-)"               # a count stands alone: the digits of a code or a name are not one
    pat = r"(?<![\w.])" + word + r"(?!\w)" + r"[^\d\n]*" + whole + (r"[^\d\n]+" + whole) * 3
    return [[int(x) for x in m] for m in re.findall(pat, flat)]


def slowest(out, what):
    """the seconds printed on each 'slowest find' or 'slowest read' line"""
    secs = []
    for line in out.splitlines():
        if not re.search("slowest " + what, line, re.I):
            continue
        tail = re.split("slowest " + what, line, flags=re.I)[1]
        tail = re.split("slowest", tail, flags=re.I)[0]
        hit = re.findall(r"(?<![\w.\-])(\d+\.\d+)(?=\s*(?:s\b|sec|[,;)|]|$|\s))", tail)
        assert hit, line
        secs.append(max(float(x) for x in hit))
    return secs


# ---- known answers: read ----

def test_known_minute(lab, tmp_path):
    rc, out, _ = run(lab.base, "read", "T.NUM", "HYPE", DAY + "T12:00")
    assert rc == 0
    assert 191.25 in nums(out) and "bps" in out and "T.NUM" in out and "HYPE" in out     # 11.25 + 720 x 0.25
    assert re.search(r"2026-03-15[T ]12:00", out)
    assert "CANDIDATE" not in out and "EMPTY" not in out
    t = table(lab.base, tmp_path / "o.parquet", "read", "T.NUM", "HYPE", DAY + "T12:00")
    assert t.to_pylist() == [{"code": "T.NUM", "coin": "HYPE", "known_at": start(DAY) + 43200, "value": 191.25, "word": None,
                              "unit": "bps", "build": "BUILT", "empty_reason": None}]


def test_known_other_coin(lab):
    assert -573.75 in nums(run(lab.base, "read", "T.NUM", "BTC", DAY + "T12:00")[1])     # the made-up BTC is -3 times HYPE


def test_known_minute_between_steps(lab):
    rc, out, _ = run(lab.base, "read", "T.SLOW", "HYPE", DAY + "T12:04")
    assert rc == 0 and 1144.0 in nums(out)                                               # 5 minute steps: the one of 12:00
    assert re.search(r"2026-03-15[T ]12:00", out)


@pytest.mark.parametrize("minute,value,second", [("00:00", 0.0, 0), ("00:01", 24.0, 60), ("23:59", 34536.0, 86340)])
def test_known_edges_of_the_day_and_a_true_zero(lab, tmp_path, minute, value, second):
    t = table(lab.base, tmp_path / "o.parquet", "read", "T.FIVE", "HYPE", f"{DAY}T{minute}").to_pylist()
    assert [(r["value"], r["known_at"], r["empty_reason"]) for r in t] == [(value, start(DAY) + second, None)]


def test_known_day(lab):
    rc, out, _ = run(lab.base, "read", "T.NUM", "HYPE", DAY)
    assert rc == 0
    assert {11.25, 22.75, -303.5, 404.125, 1440.0, 37.0} <= nums(out)                    # first, last, least, most, steps, EMPTY
    assert "EMPTY" in out and "bps" in out


def test_known_word(lab, tmp_path):
    rc, out, _ = run(lab.base, "read", "T.WORD", "HYPE", DAY)
    assert rc == 0 and "UP" in out and "DOWN" in out
    assert {897.0, 540.0, 3.0, 1440.0} <= nums(out)
    rc, out, _ = run(lab.base, "read", "T.WORD", "HYPE", DAY + "T15:00")
    assert rc == 0 and "DOWN" in out and "UP" not in out
    t = table(lab.base, tmp_path / "o.parquet", "read", "T.WORD", "HYPE", DAY)
    assert Counter(t.column("word").to_pylist()) == {"UP": 897, "DOWN": 540, None: 3}
    assert t.column("value").null_count == 1440


def test_known_event_reading(lab, tmp_path):
    t = table(lab.base, tmp_path / "o.parquet", "read", "T.ROWS", "HYPE", DAY)
    assert t.num_rows == 1440 and t.column("value").to_pylist()[59:62] == [None, 5060.0, 5061.0]
    assert t.column("word").null_count == 1440
    assert set(t.column("empty_reason").to_pylist()[:60]) == {"NO_ROW_KNOWN"}
    rc, out, _ = run(lab.base, "read", "T.ROWS", "HYPE", DAY + "T00:10")
    assert rc == 0 and "EMPTY" in out and "NO_ROW_KNOWN" in out
    rc, out, _ = run(lab.base, "read", "T.ROWW", "HYPE", DAY + "T10:00")
    assert rc == 0 and "CALM" in out


def test_known_empty_is_never_zero(lab, tmp_path):
    rc, out, _ = run(lab.base, "read", "T.NUM", "HYPE", DAY + "T05:00")
    assert rc == 0 and "EMPTY" in out and NO_VALUE in out
    t = table(lab.base, tmp_path / "o.parquet", "read", "T.NUM", "HYPE", DAY + "T05:00").to_pylist()
    assert len(t) == 1 and t[0]["value"] is None and t[0]["word"] is None and t[0]["empty_reason"] == NO_VALUE
    rc, out, _ = run(lab.base, "read", "T.EMPTY", "HYPE", DAY)
    assert rc == 0 and "EMPTY" in out and 1440.0 in nums(out)


def test_known_market_reading(lab, tmp_path):
    rc, out, _ = run(lab.base, "read", "T.MKT", "HYPE", DAY)
    assert rc == 0 and "EMPTY" in out and MARKET_WHY in out and 1440.0 in nums(out)
    t = table(lab.base, tmp_path / "o.parquet", "read", "T.MKT", "HYPE", DAY)
    assert t.num_rows == 1440 and t.column("value").null_count == 1440
    assert set(t.column("empty_reason").to_pylist()) == {MARKET_WHY}
    assert 7720.0 in nums(run(lab.base, "read", "T.MKT", "MARKET", DAY + "T12:00")[1])


@pytest.mark.parametrize("code,when,shown", [("T.CAND", DAY + "T12:00", "3720.5"), ("T.CAND", DAY, "3000.5"),
                                             ("T.CANDW", DAY + "T12:00", "MAYBE"), ("T.CANDW", DAY, "MAYBE")])
def test_known_candidate_is_marked(lab, code, when, shown):
    rc, out, _ = run(lab.base, "read", code, "HYPE", when)
    assert rc == 0 and "CANDIDATE" in out and shown in out


def test_known_candidate_is_marked_in_find(lab):
    assert "CANDIDATE" in run(lab.base, "find", "T.CAND")[1]


def test_known_percent_table(lab, tmp_path):
    rc, out, _ = run(lab.base, "read", "PCTT.c_70", "HYPE", DAY)
    assert rc == 0 and {2.0, 1.5, 2.5} <= nums(out) and 9.5 not in nums(out)
    assert all(w in out for w in ("m1", "m2", "up", "down", "14d", "24h"))
    t = table(lab.base, tmp_path / "o.parquet", "read", "PCTT.c_70", "HYPE", DAY)
    assert set(t.column_names) == set(READ_COLS) | {"metric", "side", "window"}
    assert all(is_text(t.schema.field(c).type) for c in ("metric", "side", "window"))
    got = sorted((r["metric"], r["side"], r["window"], r["value"], r["code"], r["coin"]) for r in t.to_pylist())
    assert got == [("m1", "up", "14d", 1.5, "PCTT.c_70", "HYPE"), ("m2", "down", "24h", 2.5, "PCTT.c_70", "HYPE")]


@pytest.mark.parametrize("code,when", [("T.NUM", DAY), ("T.WORD", DAY), ("T.EMPTY", DAY + "T12:00"), ("T.CANDW", DAY + "T12:00")])
def test_known_read_table_types(lab, tmp_path, code, when):
    s = table(lab.base, tmp_path / "o.parquet", "read", code, "HYPE", when).schema
    assert s.names == READ_COLS
    assert s.field("known_at").type == pa.int64() and s.field("value").type == pa.float64()
    assert all(is_text(s.field(c).type) for c in READ_COLS if c not in ("known_at", "value"))


# ---- known answers: find ----

def found(where, tmp_path, *words):
    return table(where, tmp_path / "f.parquet", "find", *words).column("code").to_pylist()


def test_known_find_exact_first_then_register_order(lab, tmp_path):
    assert found(lab.base, tmp_path, "T.NUM") == ["T.NUM", "T.NUM.long"]
    assert found(lab.base, tmp_path, "maybe") == ["T.CAND", "T.CANDW", "T.CREF"]


@pytest.mark.parametrize("words,codes", [
    (["PREMIUM", "Index"], ["T.NUM"]), (["liquidation"], ["T.MKT"]), (["remium"], ["T.NUM"]), (["premium", "market"], []),
    (["gone_short"], ["T.GONE"]), (["five minutes"], ["T.SLOW", "T.SLOWX"]), (["index,", "bp"], ["T.NUM"]),
    (["minutes", "slow", "other"], ["T.SLOWX"]), (["quote", "only"], ["T.FIVE"]), (["how far"], ["T.NUM"])])
def test_known_find_words(lab, words, codes):
    rc, out, _ = run(lab.base, "find", *words)
    assert rc == 0
    assert [c for c in (r["code"] for r in ROWS) if re.search(r"(?<![\w.])" + re.escape(c) + r"(?![\w]|\.\w)", out)] == codes
    if not codes:
        assert "0 readings" in out


def test_known_find_row(lab, tmp_path):
    t = table(lab.base, tmp_path / "f.parquet", "find", "T.NUM")
    assert t.schema.names == FIND_COLS and all(is_text(f.type) for f in t.schema)
    assert t.to_pylist()[0] == {"code": "T.NUM", "name": "mark premium over index, bp", "meaning": 'the "how far" 5" band',
                                "unit": "bps", "scope": "coin", "step": "1 min", "build": "BUILT", "status": "IN_FORCE",
                                "first": "20250910", "last": "20260309", "where": "part X1.FAKE"}
    out = run(lab.base, "find", "T.NUM")[1]
    for cell in ("mark premium over index, bp", 'the "how far" 5" band', "bps", "BUILT", "IN_FORCE", "20250910", "20260309", "part X1.FAKE"):
        assert cell in out


def test_known_find_short_name_and_null_cells(lab, tmp_path):
    r = table(lab.base, tmp_path / "f.parquet", "find", "T.GONE").to_pylist()[0]
    assert r["name"] == "gone_short" and r["unit"] is None
    r = table(lab.base, tmp_path / "g.parquet", "find", "T.NB").to_pylist()[0]
    assert (r["unit"], r["first"], r["last"], r["build"]) == (None, None, None, "NOT_BUILT")


@pytest.mark.parametrize("code,where", [("T.SLOWX", "part X1.FAKE"), ("PCTT.c_70", "percent table"), ("T.CANDW", "candidate"),
                                        ("T.NB", "not built"), ("T.GONE", "not in the store that day")])
def test_known_find_where(lab, tmp_path, code, where):
    r = table(lab.base, tmp_path / "f.parquet", "find", code).to_pylist()
    assert [x["where"] for x in r if x["code"] == code] == [where]
    assert where in run(lab.base, "find", code)[1]


def test_known_same_answer_twice(lab):
    for argv in (("find", "maybe"), ("read", "T.NUM", "HYPE", DAY)):
        assert run(lab.base, *argv) == run(lab.base, *argv)


# ---- known answers: census ----

def test_known_census_clean(lab):
    rc, out, err = run(lab.base, "census", "--day", DAY)
    assert rc == 0, out + err
    assert census_counts(out, "BUILT") == [[12, 12, 0, 0]]
    assert census_counts(out, "CANDIDATE") == [[3, 2, 1, 0]]
    assert census_counts(out, "NOT_BUILT") == [[1, 0, 1, 0]]
    assert "T.CREF" in out and "no candidate reading T.CREF" in out and "T.NB" in out
    assert len(slowest(out, "find")) == 1 and len(slowest(out, "read")) == 1


def test_known_census_names_the_empty(lab):
    out = run(lab.base, "census", "--day", DAY)[1]
    assert re.search(r"(?i)empty\D{0,20}\b1\b|\b1\D{0,20}empty", out)
    assert any("T.EMPTY" in x and NO_VALUE in x for x in out.splitlines())


def test_known_census_two_days(lab):
    rc, out, _ = run(lab.base, "census", "--day", DAY, "--day", "2026-05-31")
    assert rc == 1                                                  # T.GONE is BUILT and in no store on 31 May
    assert census_counts(out, "BUILT") == [[12, 12, 0, 0], [12, 11, 0, 1]]
    assert DAY in out and "2026-05-31" in out and "T.GONE" in out and "gone_short" in out


# ---- planted ----

@pytest.mark.parametrize("bad,why", [(LOST, "no candidate reading T.LOST"), (DUP, "held by parts A, B"), (STALE, "STALE_INPUT")])
def test_planted_missing_reading_is_named(lab, bad, why):
    rc, out, _ = run(lab(ROWS + [bad]), "census", "--day", DAY)
    assert rc == 1
    assert census_counts(out, "BUILT") == [[13, 12, 0, 1]]
    assert bad["code"] in out and bad["card_name"] in out and why in out


def test_planted_missing_goes_on_after(lab):
    rc, out, _ = run(lab([LOST, DUP] + ROWS), "census", "--day", DAY)
    assert rc == 1 and census_counts(out, "BUILT") == [[14, 12, 0, 2]]
    assert "T.LOST" in out and "T.DUP" in out


@pytest.mark.parametrize("argv,words", [
    (("NOSUCH.S99", "HYPE", DAY), ["no reading of that code: NOSUCH.S99"]),
    (("T.NB", "HYPE", DAY), ["not built", "T.NB", "never made"]),
    (("T.NUM", "HYPE", "2026-06-01"), ["REFUSED: day 20260601 is outside the open days 20251010..20260531", "BUILT"]),
    (("T.NUM", "HYPE", "2026-06-01T00:00"), ["is outside the open days"]),
    (("T.NUM", "HYPE", "2025-10-09T23:59"), ["REFUSED: day 20251009 is outside the open days"]),
    (("T.MKT", "HYPE", "2026-06-01"), ["is outside the open days"]),
    (("PCTT.c_70", "HYPE", "2026-06-01"), ["is outside the open days"]),
    (("T.NUM", "ADA", DAY), ["REFUSED: part X1.FAKE is open for BTC HYPE MARKET only; held back: ADA", "BUILT"]),
    (("T.NUM", "NOCOIN", DAY), ["REFUSED: coins ['NOCOIN'] are not among the open coins ADA BTC HYPE"]),
    (("T.CAND", "ADA", DAY), ["REFUSED: candidate readings are open for BTC HYPE MARKET only", "CANDIDATE"]),
    (("T.CREF", "HYPE", DAY), ["REFUSED: no candidate reading T.CREF on 20260315", "CANDIDATE"]),
    (("T.GONE", "HYPE", "2026-05-31"), ["REFUSED: no candidate reading T.GONE on 20260531", "BUILT"])])
def test_planted_refusals(lab, tmp_path, argv, words):
    got = one_line(*run(lab.base, "read", *argv))
    assert all(w in got for w in words), got
    one_line(*run(lab.base, "read", *argv, "--out", tmp_path / "no.parquet"))
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("when", ["yesterday", "2026-02-30", DAY + "T25:00", DAY + "T12:60", DAY + "T"])
def test_planted_bad_time(lab, tmp_path, when):
    one_line(*run(lab.base, "read", "T.NUM", "HYPE", when, "--out", tmp_path / "no.parquet"))
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("bad,why", [(DUP, "T.DUP 20260315: held by parts A, B: refused"), (STALE, "T.STALE 20260315: STALE_INPUT, refused")])
def test_planted_store_refusal_is_quoted(lab, bad, why):
    got = one_line(*run(lab(ROWS + [bad]), "read", bad["code"], "HYPE", DAY))
    assert why in got and "BUILT" in got


def test_planted_fault_is_not_a_refusal(lab, tmp_path):
    where = lab(ROWS + [BOOM])
    rc, _, _ = run(where, "read", "T.BOOM", "HYPE", DAY, "--out", tmp_path / "no.parquet")
    assert rc == 3 and list(tmp_path.iterdir()) == []
    assert run(where, "census", "--day", DAY)[0] == 3


@pytest.mark.parametrize("column", ["code", "card_name", "short", "meaning", "unit", "scope", "step", "build", "register_status",
                                    "first", "last"])
def test_planted_register_without_a_column(lab, column):
    got = one_line(*run(lab(head=[c for c in HEAD if c != column]), "find", "T.NUM"))
    assert column in got


@pytest.mark.parametrize("cells", [None, {"register": ["a"]}, {"reader": ["a"]}, {"register": ["a", "a"], "reader": ["b", "b"]}])
def test_planted_bad_settings(tmp_path, cells):
    if cells:
        pq.write_table(pa.table(cells), tmp_path / "settings.parquet")
    one_line(*run(tmp_path, "find", "T.NUM"))


@pytest.mark.parametrize("argv", [("find", "T.NUM"), ("read", "T.NUM", "HYPE", DAY), ("census", "--day", DAY)])
def test_planted_settings_without_the_census_coin(lab, argv):
    """ruling reading_lookup_5: refused like any missing key; every other cell is good, so the same words pass with the key"""
    where = lab()
    assert run(where, *argv)[0] == 0
    with pq.ParquetFile(where / "settings.parquet") as f:
        whole = f.read()
    pq.write_table(whole.drop_columns(["census_coin"]), where / "settings.parquet")
    one_line(*run(where, *argv))


# ---- cut-off ----

@pytest.mark.parametrize("minute", ["12:00", "12:01", "12:04"])
def test_cutoff_no_later_step_is_used(lab, tmp_path, minute):
    """T.SLOWX is T.SLOW up to the step of 12:00, then another value altogether: both must answer the same."""
    a, b = (table(lab.base, tmp_path / f"{c}.parquet", "read", c, "HYPE", f"{DAY}T{minute}").to_pylist() for c in ("T.SLOW", "T.SLOWX"))
    assert [(r["value"], r["known_at"]) for r in a] == [(r["value"], r["known_at"]) for r in b] == [(1144.0, start(DAY) + 43200)]


# ---- rules that always hold ----

CELL = st.text("abcAB12 .,-", max_size=8)
WORD = st.text("abAB12.,", min_size=1, max_size=3).filter(lambda w: any(c.isalnum() for c in w))


def plain(text):
    return re.sub(r"[^0-9a-z]+", " ", text.lower())


@settings(max_examples=40, deadline=None)
@given(cells=st.lists(st.tuples(CELL, CELL, CELL), min_size=1, max_size=8), words=st.lists(WORD, min_size=1, max_size=2))
def test_property_find_is_every_row_with_all_the_words(lab, cells, words):
    rows = [row(f"R{i}.S", *c) for i, c in enumerate(cells)]
    where = lab(rows)
    need = [p for w in words for p in plain(w).split()]
    want = [r["code"] for r in rows
            if all(p in " ".join(plain(r[c]) for c in ("code", "card_name", "short", "meaning")) for p in need)]
    if want:
        assert table(where, where / "f.parquet", "find", *words).column("code").to_pylist() == want
    else:
        rc, out, _ = run(where, "find", *words)
        assert rc == 0 and "0 readings" in out


@settings(max_examples=30, deadline=None)
@given(minute=st.integers(0, 1439), code=st.sampled_from(["T.NUM", "T.SLOW", "T.FIVE", "T.WORD", "T.ROWS", "T.CAND"]))
def test_property_a_minute_is_the_step_at_or_before_it(lab, tmp_path_factory, minute, code):
    when = f"{DAY}T{minute // 60:02d}:{minute % 60:02d}"
    got = table(lab.base, tmp_path_factory.mktemp("m") / "o.parquet", "read", code, "HYPE", when).to_pylist()
    steps = reader_steps(lab.reader, code, "coin", "HYPE", DAY)
    gap = 86400 // len(steps)
    k = minute * 60 // gap
    assert [(r["value"], r["word"], r["known_at"]) for r in got] == [(*steps[k], start(DAY) + k * gap)]
    assert start(DAY) + minute * 60 - gap < got[0]["known_at"] <= start(DAY) + minute * 60


# ---- the recount, and its chance line ----

COMPARED = [r for r in ROWS if r["code"] not in ("PCTT.c_70", "T.CREF", "T.NB")]


def day_tables(lab, tmp_path):
    return [table(lab.base, tmp_path / f"{i}.parquet", "read", r["code"], "MARKET" if r["scope"] == "market" else "HYPE", DAY)
            for i, r in enumerate(COMPARED)]


def wrong_count(lab, tabs):
    return sum(wrong(t, lab.reader, r["code"], r["scope"], "MARKET" if r["scope"] == "market" else "HYPE", DAY)
               for t, r in zip(tabs, COMPARED))


def test_recount_every_reading_equals_the_reader(lab, tmp_path):
    assert wrong_count(lab, day_tables(lab, tmp_path)) == 0


def test_chance_tables_handed_round_are_all_wrong(lab, tmp_path):
    tabs = day_tables(lab, tmp_path)
    assert wrong_count(lab, tabs) == 0
    assert wrong_count(lab, tabs[1:] + tabs[:1]) == len(COMPARED)


@settings(max_examples=15, deadline=None)
@given(rows=st.lists(st.sampled_from(ROWS + [LOST, DUP, STALE]), min_size=1, unique_by=lambda r: r["code"]),
       day=st.sampled_from([DAY, "2026-05-31"]))
def test_recount_census_of_any_register(lab, rows, day):
    rc, out, _ = run(lab(rows), "census", "--day", day)
    want, _ = recount(lab.reader, rows, day)
    assert {b: census_counts(out, b) for b in want} == {b: [c] for b, c in want.items()}
    assert rc == (1 if sum(c[3] for c in want.values()) else 0)


# ---- speed ----

def test_speed_find_and_read_under_one_second(lab):
    rows = ROWS + [row(f"Z{i}.S{i}", f"name {i}", f"short_{i}", "words of a meaning " * 20) for i in range(4000)]
    where = lab(rows)
    for argv in (("find", "Z3999.S3999"), ("read", "T.FIVE", "HYPE", DAY)):
        t0 = time.perf_counter()
        assert run(where, *argv)[0] == 0
        assert time.perf_counter() - t0 < 1.0                       # ask, Accepted when: each find and each read under 1 second


def test_speed_census_prints_each_under_one_second(lab):
    t0 = time.perf_counter()
    out = run(lab.base, "census", "--day", DAY)[1]
    assert time.perf_counter() - t0 < 60                            # design, Speed budget: 60 s a census day
    assert max(slowest(out, "find") + slowest(out, "read")) < 1.0


# ---- the real register and the real reader (the ask's two inputs) ----

REAL_REGISTER = os.path.join(os.sep, "Users", "owner", "volat_release", "Metric_Register", "register", "current", "METRICS_V2.tsv")
REAL_READER = os.path.join(os.sep, "Volumes", "WDBLACK", "LAB_DATA", "ONE_PLACE", "CANDIDATES_ONEFMT_20261210", "onefmt_open.py")
REAL_DAYS = ["2025-10-10", "2026-03-15", "2026-05-31"]


@pytest.fixture(scope="module")
def real(tmp_path_factory):
    return write_settings(tmp_path_factory.mktemp("real"), REAL_REGISTER, REAL_READER)


@pytest.fixture(scope="module")
def real_rows():
    with open(REAL_REGISTER, encoding="utf-8") as fh:
        lines = [x for x in fh.read().split("\n") if x and not x.startswith("#")]
    head = lines[0].split("\t")
    return [dict(zip(head, x.split("\t"))) for x in lines[1:]]


@pytest.fixture(scope="module")
def real_reader():
    return load_reader(REAL_READER, "apart_real")


@pytest.fixture(scope="module")
def real_recount(real_reader, real_rows):
    return {d: recount(real_reader, real_rows, d) for d in REAL_DAYS}


@pytest.fixture(scope="module")
def real_census(real):
    t0 = time.perf_counter()
    rc, out, err = run(real, "census", *[x for d in REAL_DAYS for x in ("--day", d)])
    return rc, out, err, time.perf_counter() - t0


def test_real_census_equals_the_recount(real_census, real_recount):
    _, out, _, _ = real_census
    for b in sorted({b for d in REAL_DAYS for b in real_recount[d][0]}):
        assert census_counts(out, b) == [real_recount[d][0][b] for d in REAL_DAYS], b


def test_real_every_built_reading_is_read(real_census, real_rows):
    """ruling reading_lookup_6: 1,227 read; the three rows the register calls BUILT, whose column the store never held, are
    missing by name on each day, exit 1. When the register's owner corrects the three rows: missing 0, exit 0."""
    rc, out, err, _ = real_census
    built = {r["code"] for r in real_rows if r["build"] == "BUILT"}
    lost = built & {"PCT24.n_empty", "PCT24.n_none", "PCT24.min_count"}
    assert census_counts(out, "BUILT") == [[len(built), len(built) - len(lost), 0, len(lost)]] * len(REAL_DAYS)
    assert len(built) - len(lost) == 1227
    named = Counter()
    for line in out.splitlines():
        if "the percent table has no such column" in line:
            named.update(built & set(re.findall(r"PCT\w+\.\w+", line)))
    assert set(named) == lost and all(n >= len(REAL_DAYS) for n in named.values()), named
    assert rc == (1 if lost else 0), err[-500:]


def test_real_unread_readings_are_named(real_census, real_rows):
    assert [r["code"] for r in real_rows if r["build"] == "NOT_BUILT" and r["code"] not in real_census[1]] == []


def test_real_speed(real_census):
    _, out, _, secs = real_census
    assert secs < 60 * len(REAL_DAYS)
    finds, reads = slowest(out, "find"), slowest(out, "read")
    assert finds and reads and max(finds + reads) < 1.0


@pytest.mark.parametrize("day", REAL_DAYS)
def test_real_first_of_each_sort_equals_the_reader(real, real_reader, real_recount, tmp_path, day):
    _, sorts = real_recount[day]
    assert {"number", "word", "market"} <= set(sorts)
    for sort, r in sorts.items():
        coin = "MARKET" if r["scope"] == "market" else "HYPE"
        t = table(real, tmp_path / f"{sort}.parquet", "read", r["code"], coin, day)
        if sort != "percent table":
            assert not wrong(t, real_reader, r["code"], r["scope"], coin, day), (sort, r["code"])
            continue
        name, col = r["code"].split(".", 1)
        src = [x for x in real_reader.pct(name, int(day.replace("-", ""))).to_pylist() if x["owner"] == coin]
        key = ("metric", "side", "window")
        want = Counter((*[None if x[k] is None else str(x[k]) for k in key], x[col] if x[col] == x[col] else None) for x in src)
        assert Counter((*[x[k] for k in key], x["value"]) for x in t.to_pylist()) == want


def test_real_example_1(real):
    rc, out, _ = run(real, "read", "E3.S01", "HYPE", DAY + "T12:00")
    assert rc == 0 and "bp" in out and re.search(r"2026-03-15[T ]12:00", out)
    assert any(abs(x + 4.1926) < 0.00005 for x in nums(out)), out


def test_real_example_2(real, tmp_path):
    t = table(real, tmp_path / "a.parquet", "read", "A4.S02", "MARKET", DAY)
    assert t.num_rows == 1440 and set(t.column("word").to_pylist()) <= {"NO_FUEL", "FLUSH"}
    t = table(real, tmp_path / "b.parquet", "read", "A4.S02", "HYPE", DAY)
    assert t.column("empty_reason").to_pylist() == [MARKET_WHY] * 1440
    rc, out, _ = run(real, "read", "X1.CTXM.S01", "MARKET", DAY)
    assert rc == 0 and "CANDIDATE" in out
    t = table(real, tmp_path / "c.parquet", "read", "X1.CTXM.S01", "MARKET", DAY + "T12:00")
    assert isinstance(t.column("value")[0].as_py(), float)


@pytest.mark.parametrize("argv,word", [(("X1.VOLX.S01", "HYPE", "2026-06-01"), "outside the open days"),
                                       (("X1.VOLX.S01", "ADA", DAY), "held back"), (("X1.CTCJ.S01", "HYPE", DAY), "not built"),
                                       (("NOSUCH.S99", "HYPE", DAY), "no reading of that code")])
def test_real_example_3_refused(real, tmp_path, argv, word):
    assert word in one_line(*run(real, "read", *argv, "--out", tmp_path / "no.parquet"))
    assert list(tmp_path.iterdir()) == []


def test_real_day_edge(real, real_reader, tmp_path):
    """00:00 of a day is that day's own first step, 23:59 its last minute, and the open days end at 31 May 23:59."""
    for i, (day, minute, second) in enumerate([(DAY, "00:00", 0), ("2026-03-14", "23:59", 86340), ("2025-10-10", "00:00", 0),
                                               ("2026-05-31", "23:59", 86340)]):
        t = table(real, tmp_path / f"{i}.parquet", "read", "E3.S01", "HYPE", f"{day}T{minute}").to_pylist()
        want = reader_steps(real_reader, "E3.S01", "coin", "HYPE", day)
        assert [(r["value"], r["word"], r["known_at"]) for r in t] == [(*want[second // (86400 // len(want))], start(day) + second)]
    for when in ("2026-06-01T00:00", "2025-10-09T23:59"):
        assert "outside the open days" in one_line(*run(real, "read", "E3.S01", "HYPE", when))
