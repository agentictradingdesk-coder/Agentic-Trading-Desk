#!/usr/bin/env python3
"""Tries the strategy guide on prices whose answers are known. No AI, no internet, about a minute.

    python3 tests/test_guide.py                 everything
    python3 tests/test_guide.py words trades    only these groups
"""
import contextlib
import csv
import gzip
import io
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
sys.path[:0] = [HOME, HERE, os.path.join(HOME, "examples")]
import make_prices  # noqa: E402
from parts import chance, checks, look, map as the_map, prices as px, trades as tr, words  # noqa: E402
from parts.folder import CLOSED, Folder, Refused  # noqa: E402
from parts.pages import PageError, set_value  # noqa: E402

FAILED = []


def ok(what, true, more=""):
    print(("PASS  " if true else "FAIL  ") + what + (f"   {more}" if more and not true else ""), flush=True)
    if not true:
        FAILED.append(what)


def table(path, rows, head=("date", "name", "open", "high", "low", "close", "volume"), cut=","):
    with (gzip.open(path, "wt", newline="") if path.endswith(".gz") else open(path, "w", newline="")) as fh:
        w = csv.writer(fh, delimiter=cut)
        w.writerow(head)
        w.writerows(rows)
    return path


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def fails(do, *a, **k):
    try:
        do(*a, **k)
    except (Refused, PageError, px.CannotRead, words.NotAWord) as e:
        return str(e)
    return ""


def rule(text="", direction="buy", at="next open", after=5, stop=0, target=0, cost=0.0, borrow=0.0, when="", which=""):
    return tr.Rule({"trade": {"direction": direction}, "event": {"if": text}, "when": {"if": when}, "which": {"if": which}, "enter": {"at": at},
                    "leave": {"after_steps": after, "stop_percent": stop, "target_percent": target}, "cost": {"percent_per_side": cost, "borrow_percent_a_year": borrow}})


# ------------------------------------------------------------------ reading files
def reading(d):
    day = ["2024-01-31", "2024-02-01", "2024-02-02"]
    want = [10.0, 11.0, 12.5]

    def closes(path):
        p = px.read(path)
        return [list(r.col["close"]) for r in p.rows.values()], [p.when(k) for k in range(len(p.times))]
    ways = {
        "comma, 2024-01-31": table(f"{d}/a.csv", [[x, "AA", "", "", "", c, 5] for x, c in zip(day, want)]),
        "semicolon and 12,5": table(f"{d}/b.csv", [["31.01.2024", "AA", "10,0"], ["01.02.2024", "AA", "11,0"], ["02.02.2024", "AA", "12,5"]], ("Date", "Ticker", "Close"), ";"),
        "20240131": table(f"{d}/c.csv", [["20240131", "AA", 10], ["20240201", "AA", 11], ["20240202", "AA", 12.5]], ("day", "symbol", "price")),
        "tab and packed": table(f"{d}/d.tsv.gz", [[x, "AA", c] for x, c in zip(day, want)], ("Date", "Symbol", "Close"), "\t"),
        "thousandths of a second": table(f"{d}/e.csv", [[1706659200000, 10], [1706745600000, 11], [1706832000000, 12.5]], ("open_time", "close")),
        "wrong order": table(f"{d}/f.csv", [[x, "AA", c] for x, c in reversed(list(zip(day, want)))], ("date", "name", "close")),
    }
    ways.update({
        "31.01.2024 and 1.010,00 with Spanish names": table(f"{d}/es.csv", [["31.01.2024", "1.010,00", "55,47M"], ["01.02.2024", "11,50", "-"], ["02.02.2024", "12,50", "900K"]], ("Fecha", "Último", "Vol.")),
        "Jan 31, 2024 and 1,010.00": table(f"{d}/en.csv", [["Jan 31, 2024", "$1,010.00", "55.47M"], ["Feb 1, 2024", "$11.50", ""], ["Feb 2, 2024", "$12.50", "0.9M"]], ("Date", "Close/Last", "Volume")),
    })
    for what in ("31.01.2024 and 1.010,00 with Spanish names", "Jan 31, 2024 and 1,010.00"):
        p = px.read(ways.pop(what))
        r = next(iter(p.rows.values())).col
        ok(f"reads {what}", (p.when(0), list(r["close"]), r["volume"][0], r["volume"][1] != r["volume"][1], r["volume"][2]) == (day[0], [1010.0, 11.5, 12.5], 55_470_000.0, True, 900_000.0), str((p.when(0), r)))
    for what, path in ways.items():
        ok(f"reads {what}", closes(path) == ([want], day), str(closes(path)))
    ok("american dates 01/31/2024", closes(table(f"{d}/g.csv", [["01/31/2024", 10], ["02/01/2024", 11], ["02/02/2024", 12.5]], ("date", "close"))) == ([want], day))
    ok("asks when day and month cannot be told apart", "day from the month" in fails(px.read, table(f"{d}/h.csv", [["01/02/2024", 10], ["02/02/2024", 11]], ("date", "close"))))
    p = px.read(table(f"{d}/i.csv", [["2024-01-31", "AA", 10, 5], ["2024-02-01", "AA", 11, 5.5]], ("date", "name", "close", "adj close")))
    ok("takes adjusted prices when they are there", list(p.rows["AA"].col["close"]) == [5.0, 5.5] and "adjusted" in p.notes)
    os.makedirs(f"{d}/many")
    for n in ("AA", "BB"):
        table(f"{d}/many/{n}.csv", [[x, c] for x, c in zip(day, want)], ("date", "close"))
    ok("reads a folder with one file for each name", px.read(f"{d}/many").names == ["AA", "BB"])
    p = px.read(table(f"{d}/j.csv", [["2024-01-31", "AA", 10], ["2024-01-31", "AA", 10.5], ["2024-02-01", "AA", "no"], ["2024-02-02", "AA", 0], ["2024-02-03", "AA", 12]], ("date", "name", "close")))
    ok("counts what it cannot read and what is there twice", (p.unread, p.twice, list(p.rows["AA"].col["close"])) == (2, 1, [10.5, 12.0]))
    rows = [[f"2024-01-{1 + k // 24:02d} {k % 24:02d}:00", "AA", 10 + k] for k in range(100)]
    ok("knows an hour from a day", px.read(table(f"{d}/k.csv", rows, ("time", "name", "close"))).step() == "hour")
    big = [[f"{k}", "AA", 10 + k % 7] for k in range(1_600_000_000, 1_600_000_000 + 86400 * 9000, 86400)]
    ok("loses no row of a long file", px.read(table(f"{d}/l.csv", big, ("ts", "name", "close"))).count() == 9000)
    ok("says what is missing", "closing price" in fails(px.read, table(f"{d}/m.csv", [["2024-01-31", 5]], ("date", "volume"))))


# ------------------------------------------------------------------ the words of a rule
def the_words(d):
    make_prices.make(f"{d}/p.csv", 3, 0, names=8, days=160)
    p = px.read(f"{d}/p.csv")
    n = sorted(p.rows, key=lambda x: -len(p.rows[x]))[0]
    c, o, h, low, v = (list(p.rows[n].col[x]) for x in ("close", "open", "high", "low", "volume"))
    i, r = 100, words.Reader(p)
    moves = [100 * (b / a - 1) for a, b in zip(c, c[1:])]
    before = moves[i - 1 - 20:i - 1]
    middle = sum(before) / 20
    by_hand = {
        "change(3)": 100 * (c[i] / c[i - 3] - 1), "gap()": 100 * (o[i] / c[i - 1] - 1), "body()": 100 * (c[i] / o[i] - 1), "width()": 100 * (h[i] / low[i] - 1),
        "close_place()": 100 * (c[i] - low[i]) / (h[i] - low[i]), "above_average(10)": 100 * (c[i] / (sum(c[i - 9:i + 1]) / 10) - 1),
        "below_high(15)": 100 * (c[i] / max(h[i - 14:i + 1]) - 1), "above_low(15)": 100 * (c[i] / min(low[i - 14:i + 1]) - 1),
        "volume_ratio(20)": v[i] / (sum(v[i - 20:i]) / 20), "turnover(5)": sum(a * b for a, b in zip(c[i - 4:i + 1], v[i - 4:i + 1])) / 5,
        "wild(20)": math.sqrt(sum((x - middle) ** 2 for x in before) / 20), "before(change(1), 4)": moves[i - 5], "average(volume, 3)": sum(v[i - 2:i + 1]) / 3,
        "highest(high, 7)": max(h[i - 6:i + 1]), "lowest(low, 7)": min(low[i - 6:i + 1]), "abs(change(1))": abs(moves[i - 1]), "age()": i + 1,
        "2 * close - open / 4": 2 * c[i] - o[i] / 4,
    }
    by_hand["unusual(20)"] = moves[i - 1] / by_hand["wild(20)"]
    for text, want in by_hand.items():
        got = r.value_of(text)[n][i]
        ok(f"{text}", abs(got - want) <= 1e-9 * max(1, abs(want)), f"{got} and by hand {want}")
    at = p.rows[n].at[i]
    here = [100 * (rows.col["close"][list(rows.at).index(at)] / rows.col["close"][list(rows.at).index(at) - 1] - 1) for rows in p.rows.values() if at in rows.at]
    ok("market(change(1))", abs(r.value_of("market(change(1))")[n][i] - sum(here) / len(here)) < 1e-9)
    ok("part(change(1) < 0)", abs(r.value_of("part(change(1) < 0)")[n][i] - 100 * sum(x < 0 for x in here) / len(here)) < 1e-9)
    ok("place(change(1))", r.value_of("place(change(1))")[n][i] == 1 + sum(x < moves[i - 1] for x in here))
    ok("weekday() and month()", (r.value_of("weekday()")[n][0], r.value_of("month()")[n][0]) == (1.0, 1.0))
    unknown = r.value_of("not (change(50) > 0)")[n]
    ok("unknown stays unknown, also behind a not", all(x != x for x in unknown[:50]) and unknown[60] in (0.0, 1.0))
    texts = [t for t in by_hand] + ["market(change(5))", "part(change(1) < 0)", "place(volume)", "down_steps()", "up_steps()", "change(1) <= -2 and not (volume_ratio(5) > 3 or month() == 2)"]
    late = []
    for cut in (60, 101, 140):
        px.write(p, f"{d}/cut.csv", last=cut)
        short = words.Reader(px.read(f"{d}/cut.csv"))
        for t in texts:
            a, b = r.value_of(t), short.value_of(t)
            for name in b:
                if any(not (x == y or (x != x and y != y) or abs(x - y) < 1e-9 * max(1, abs(x))) for x, y in zip(a[name], b[name])):
                    late.append(t)
    ok(f"no word knows the future ({len(texts)} words, prices cut off at three places)", not late, str(set(late)))
    for bad, why in (("__import__('os')", "know"), ("close.real", "know"), ("change(-1) < 0", "whole number"), ("chang(1) < 0", "I know"), ("price > 5", "column"), ("change(1) <", "cannot read"), ("(lambda: 1)()", "know")):
        ok(f"refuses {bad}", why in fails(r.true_rows, bad), fails(r.true_rows, bad))


# ------------------------------------------------------------------ trades by hand
def trades(d):
    def one(bars, row=0, end=None, **k):
        """bars: (open, high, low, close); the event is in this row."""
        p = px.read(table(f"{d}/t.csv", [[f"2024-01-{1 + j:02d}", "AA", *b, 9] for j, b in enumerate(bars)]))
        got = tr.play(p.rows["AA"], row, rule(**k), len(p.times) - 1 if end is None else end)
        return got and (round(got[3], 4), round(got[4], 4), got[5], got[8])
    flat = (10, 10.2, 9.9, 10)
    up = [flat, (10, 11, 9.95, 10.5), (10.5, 12, 10.4, 11.5), (11.5, 11.6, 11, 11.2), flat]
    ok("in at the next open, out at the close after 2 steps", one(up, after=2) == (10, 11.5, "time", False), str(one(up, after=2)))
    ok("in at the next close, out 2 steps later", one(up, after=2, at="next close") == (10.5, 11.2, "time", False))
    ok("target inside the step", one(up, after=3, target=15) == (10, 11.5, "target", False), str(one(up, after=3, target=15)))
    down = [flat, (10, 10.1, 9.8, 9.9), (8.5, 9, 8.4, 8.8), flat, flat]
    ok("stop inside the step", one([flat, (10, 10.1, 9.4, 9.6), flat, flat], after=2, stop=5) == (10, 9.5, "stop", False))
    ok("opens beyond the stop: out at that open, not at the stop", one(down, after=3, stop=5) == (10, 8.5, "stop", False), str(one(down, after=3, stop=5)))
    ok("stop and target in one step: the stop counts, and it is noted", one([flat, (10, 11.2, 9.4, 10), flat, flat], after=2, stop=5, target=10) == (10, 9.5, "stop", True))
    ok("still open when the prices end: no trade", one(up, row=3, after=3) is None)
    ok("no next price: no trade", one(up, row=4, after=1) is None)
    ok("the name disappeared: out at its last price", one([flat, flat, (10, 10, 7, 7)], after=5, end=40) == (10, 7, "end", False), str(one([flat, flat, (10, 10, 7, 7)], after=5, end=40)))
    ok("sell first wins when it falls, its stop is above", one(down, after=2, direction="sell first") == (10, 8.8, "time", False) and one(up, after=3, stop=8, direction="sell first") == (10, 10.8, "stop", False),
       str(one(up, after=3, stop=8, direction="sell first")))
    p = px.read(table(f"{d}/u.csv", [[f"2024-01-{1 + j:02d}", "AA", *flat, 9] for j in range(20)]))
    made = tr.make(p, rule(after=5, cost=0.1), {"AA": range(20)})
    ok("one trade at a time in a name, costs on both sides", [t.start for t in made] == [1, 6, 11] and all(abs(t.net + 0.2) < 1e-9 for t in made), str([(t.start, t.net) for t in made]))
    made = tr.make(p, rule(after=5, cost=0.0, borrow=36.5, direction="sell first"), {"AA": [0]})
    ok("borrowing costs for each day", abs(made[0].net + 0.4) < 1e-9, str(made[0].net))
    halted = px.read(table(f"{d}/w.csv", [["2024-01-01", "AA", *flat, 9], ["2024-01-02", "AA", *flat, 0], ["2024-01-03", "AA", *flat, 9], ["2024-01-04", "AA", *flat, 9]]))
    ok("nothing traded in the next step: no trade", tr.play(halted.rows["AA"], 0, rule(after=1), 3) is None)
    line = tr.day_by_day(p, tr.make(p, rule(after=5, cost=0.1), {"AA": [0, 7]}), rule(after=5, cost=0.1))
    ok("the line of a day adds up to the trades", abs(sum(line) + 0.4) < 1e-9)
    ok("separate times: overlapping ones count once", tr.moments([1, 2, 3, 6, 7, 20], 5) == 3)
    ok("the error of an average, by hand", abs(tr.error_of([(1, 1.0), (1, 3.0), (5, 0.0), (9, 4.0)], 1) - math.sqrt((0 + 4 + 4) * 3 / 2) / 4) < 1e-12)
    ok("Student's t against the printed tables", all(abs(chance.tail(t, f) - want) < 2e-4 for t, f, want in ((1.833, 9, 0.05), (2.262, 9, 0.025), (1.645, 100000, 0.05), (2.086, 20, 0.025))))


# ------------------------------------------------------------------ a strategy folder from start to end
ANSWERS = {"what": "made-up shares", "hold": "a week", "hold_steps": 5, "money": 20000, "loss_percent": 20, "worth_it_percent": 5, "idea": "Sharp falls come back"}
RULE = {"event.words": "a sharp fall", "event.if": "change(1) <= -7 and volume_ratio(20) >= 1.8", "why.words": "they must sell", "why.other_side": "funds",
        "why.then_also": "more selling, more coming back", "why.then_also_if": "volume_ratio(20) >= 3", "when.words": "always", "which.words": "all", "enter.words": "next open",
        "leave.words": "a week", "cost.words": "fee and gap", "cost.percent_per_side": 0.1, "size.words": "small", "size.percent_of_money_per_trade": 5, "size.at_once": 10,
        "stop_using.words": "under the line"}
WALK = ("event", "after", "why", "try", "luck", "doubts", "when", "which", "size", "stop")


def guide(*a):
    r = subprocess.run([sys.executable, f"{HOME}/guide.py", *a], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def new_folder(path, prices, changes=None):
    f = Folder.start(path)
    for k, v in ANSWERS.items():
        set_value(f.at("PERSON.toml"), "person", k, v)
    fill(f, {**RULE, **(changes or {})})
    sys.path.insert(0, HOME)
    import guide as program
    with contextlib.redirect_stdout(io.StringIO()):
        program.read_in(Folder(path), prices, [], False)
    return Folder(path)


def fill(f, values):
    for k, v in values.items():
        set_value(f.at("RULE.toml"), *k.split("."), v)


def whole_walk(path):
    """All checks in turn. Returns the verdict: YES, WEAKER, NO, NOT DECIDED, or the question that stopped it."""
    import guide as program
    for c in WALK:
        try:
            program.CHECKS[c](Folder(path))
        except Refused:
            pass
        if c == "luck" and (Folder(path).fresh("luck") or {"marks": {"10": ["fails"]}})["marks"]["10"][0] != "holds":
            break   # the closed part stays closed whatever the other checks say
    f = Folder(path)
    try:
        checks.final(f, "yes, open it")
    except Refused:
        s = the_map.state(f)
        return "stopped at " + ", ".join(str(q) for q in the_map.QUESTIONS if q != 11 and s[q][0] in ("fails", "cannot"))
    return f.evidence("final")["result"]["verdict"]


def folder(d):
    make_prices.make(f"{d}/p.csv", 11, 3.0, names=80, days=1200)
    code, out = guide("start", f"{d}/s")
    ok("start makes the two pages", code == 0 and os.path.exists(f"{d}/s/RULE.toml") and "what to trade" in out, out)
    ok("no result before there are prices", "no prices yet" in guide("event", f"{d}/s")[1] or "no event yet" in guide("event", f"{d}/s")[1])
    shutil.rmtree(f"{d}/s")
    f = new_folder(f"{d}/s", f"{d}/p.csv")
    whole = px.read(f"{d}/p.csv")
    p, closed = f.prices(), px.read(f.at(CLOSED, "prices.csv.gz"))
    ok("the last 30 percent are locked away, and nothing is lost", (len(p.times), len(closed.times), p.count() + closed.count()) == (840, 360, whole.count()) and p.times[-1] < closed.times[0])
    dates = {closed.when(k) for k in range(1, len(closed.times) - 1)}   # the first and the last date are named, nothing else
    code, out = guide("can", f"{d}/s")
    ok("the table of the twelve questions", code == 0 and len(re.findall(r"^\d+ ", out, re.M)) >= 12, out)
    for c in WALK:
        code, out = guide(c, f"{d}/s")
        ok(f"{c} runs and names the next step", code == 0 and "Next:" in out, out[-400:])
    shown = "\n".join(read(os.path.join(root, x)) for root, _, names in os.walk(f"{d}/s") if CLOSED not in root and not root.endswith("open") for x in names)
    ok("no page of the study shows a day of the closed part", not [x for x in dates if x in shown], str([x for x in dates if x in shown][:3]))
    joined = f.all_prices()
    ok("open and closed part together are the whole file again", joined.count() == whole.count() and all(list(joined.rows[n].col["close"]) == list(whole.rows[n].col["close"]) for n in whole.names))
    code, out = guide("final", f"{d}/s")
    ok("final first says what to expect and opens nothing", "Written before the look" in out and not f.evidence("final"), out)
    before = f.count_of_tries()
    fill(f, {"event.if": "change(1) <= -6 and volume_ratio(20) >= 1.8"})
    f = Folder(f"{d}/s")
    ok("after a change of the rule the answers are open again", the_map.state(f)[10][0] == "open again" and the_map.state(f)[1][0] == "open again")
    ok("and the closed part stays closed", "Still open" in guide("final", f"{d}/s", "--yes", "yes")[1])
    guide("try", f"{d}/s")
    ok("a changed rule is one more try", Folder(f"{d}/s").count_of_tries() == before + 1)
    fill(f, {"cost.percent_per_side": 0.15})
    guide("try", f"{d}/s")
    ok("other costs are no new try", Folder(f"{d}/s").count_of_tries() == before + 1)
    fill(f, {"when.if": "market(change(50)) > 0"})
    guide("when", f"{d}/s")
    ok("a condition picked from the table counts as the four groups of the table", Folder(f"{d}/s").count_of_tries() == before + 1 + 4, str(Folder(f"{d}/s").count_of_tries()))
    lines = read(f.at("TRIES.tsv")).splitlines()
    write(f.at("TRIES.tsv"), "\n".join(lines[:2]) + "\n")
    ok("taking lines out of TRIES.tsv does not make the count smaller", Folder(f"{d}/s").count_of_tries() == before + 1 + 4)
    write(f.at("TRIES.tsv"), "\n".join(lines) + "\n")
    fill(f, {"event.if": RULE["event.if"], "when.if": "", "cost.percent_per_side": 0.1})
    verdict = whole_walk(f"{d}/s")
    f = Folder(f"{d}/s")
    ok("the hidden effect of 3 percent is found, with all tries counted", verdict == "YES", verdict + " " + str(f.evidence("luck")["says"]))
    ok("the closed part opens only once", "second time" in guide("final", f"{d}/s", "--yes", "again")[1])
    fill(f, {"event.if": "change(1) <= -5"})
    ok("no new rule on prices that were seen", "nobody has seen" in guide("try", f"{d}/s")[1])
    fill(f, {"event.if": RULE["event.if"]})
    code, out = guide("end", f"{d}/s")
    text = read(f"{d}/s/STRATEGY.md")
    ok("the end is written down", code == 0 and "not advice" in text and "opened once" in text)
    page = read(f"{d}/s/MAP.html")
    ok("the page of the map has its four figures", page.count("<figure") == 4 and "YES" in page)
    make_prices.make(f"{d}/new.csv", 11, 3.0, names=80, days=1200)
    rows = list(csv.reader(read(f"{d}/new.csv").splitlines()))
    later = [r[:1] + r[1:] for r in rows]
    for r in later[1:]:
        y, m, dd = r[0].split("-")
        r[0] = f"{int(y) + 3}-{m}-{'28' if (m, dd) == ('02', '29') else dd}"
    table(f"{d}/new.csv", later[1:], rows[0])
    code, out = guide("since", f"{d}/s", f"{d}/new.csv")
    ok("since compares newer prices with the line", code == 0 and "Your line after" in out, out)


def tampered(d):
    make_prices.make(f"{d}/p.csv", 5, 3.0, names=30, days=500)
    f = new_folder(f"{d}/s", f"{d}/p.csv")
    with open(f.at("open", "prices.csv"), "a") as fh:
        fh.write("2030-01-01,AA,1,1,1,1,1\n")
    ok("open prices that were changed by hand are refused", "was changed" in guide("event", f"{d}/s")[1])
    shutil.rmtree(f"{d}/s")
    f = new_folder(f"{d}/s", f"{d}/p.csv")
    with gzip.open(f.at(CLOSED, "prices.csv.gz"), "at") as fh:
        fh.write("2030-01-01,AA,1,1,1,1,1\n")
    ok("a closed part that was changed proves nothing", "changed after it was locked" in fails(f.all_prices))
    for part, line, says in (("RULE.toml", 'percent_per_side = "0.1"', "a number without quotes"), ("RULE.toml", "after_stepps = 5", "no line 'after_stepps'"), ("RULE.toml", "stop_percent = -3", "0 or more"),
                             ("RULE.toml", 'at = "the close"', "gone when you know it"), ("RULE.toml", 'direction = "short"', '"sell first"')):
        with tempfile.TemporaryDirectory() as t:
            g, section = Folder.start(f"{t}/s"), {"percent_per_side": "cost", "after_stepps": "leave", "stop_percent": "leave", "at": "enter", "direction": "trade"}[line.split(" ")[0]]
            fill(g, {"event.if": "change(1) < 0"})
            text = read(g.at(part))
            write(g.at(part), re.sub(rf"^{line.split(' ')[0]} *=.*\n", "", text, flags=re.M).replace(f"[{section}]", f"[{section}]\n{line} #", 1))
            ok(f"a wrong line in a page is said, not guessed: {line}", says in fails(Folder(g.path).rule), fails(Folder(g.path).rule))
    with tempfile.TemporaryDirectory() as t:
        g = Folder.start(f"{t}/s")
        write(g.at("RULE.toml"), '[event]\nif = "change(1) < 0"\n')
        ok("a part that is missing counts as empty", Folder(g.path).rule().steps == 5)
        ok("a date that is no date is said", "Write it like this" in fails(program_of(g, closed_from="the end").read_in, Folder(g.path), f"{d}/p.csv", [], False))
    ok("a wish far above the allowed loss is named", "honest" in " ".join(the_map.person_says(with_person(f, worth_it_percent=80, loss_percent=5))))


def program_of(f, **answers):
    """The program itself, after these answers were written into the folder."""
    with_person(f, **answers)
    import guide as program
    return program


def with_person(f, **answers):
    for k, v in answers.items():
        set_value(f.at("PERSON.toml"), "person", k, v)
    return Folder(f.path)


# ------------------------------------------------------------------ the lock
def lock(d):
    make_prices.make(f"{d}/p.csv", 5, 0, names=10, days=300)
    new_folder(f"{d}/s", f"{d}/p.csv")
    os.makedirs(f"{d}/elsewhere/evidence")
    G = f'python3 "{HOME}/guide.py"'

    def says(tool, given, cwd=d):
        r = subprocess.run([sys.executable, f"{HOME}/hooks/closed_part.py"], input=json.dumps({"tool_name": tool, "tool_input": given, "cwd": cwd}), capture_output=True, text=True)
        return "no" if '"deny"' in r.stdout else "" if not r.stdout and not r.stderr else r.stdout + r.stderr
    no = [("Read", {"file_path": f"{d}/s/{CLOSED}/prices.csv.gz"}), ("Bash", {"command": f"zcat s/{CLOSED}/prices.csv.gz | tail"}), ("Glob", {"pattern": f"s/{CLOSED}/*"}),
          ("Read", {"file_path": f"{d}/p.csv"}), ("Bash", {"command": "tail -5 p.csv"}), ("Bash", {"command": f"{G} map s && cat ./p.csv"}), ("Grep", {"pattern": "2021", "path": f"{d}/p.csv"}),
          ("Edit", {"file_path": f"{d}/s/MAP.md", "old_string": "a", "new_string": "b"}), ("Write", {"file_path": f"{d}/s/evidence/luck.json", "content": "{}"}),
          ("Write", {"file_path": f"{d}/s/TRIES.tsv", "content": ""}), ("Bash", {"command": "echo x > s/TRIES.tsv"}), ("Bash", {"command": "sed -i 's/fails/holds/' s/evidence/luck.json"}),
          ("Bash", {"command": "python3 -c \"print(open('p.csv').read()[-99:])\""})]
    yes = [("Read", {"file_path": f"{d}/s/open/prices.csv"}), ("Bash", {"command": f"{G} data s p.csv --leave-out AB"}), ("Bash", {"command": f"{G} final s --yes 'yes'"}), ("Bash", {"command": f"{G} luck s 2>&1 | tail -20"}),
           ("Edit", {"file_path": f"{d}/s/RULE.toml", "old_string": "a", "new_string": "b"}), ("Bash", {"command": "cat s/TRIES.tsv s/evidence/luck.json"}), ("Grep", {"pattern": "holds", "path": f"{d}/s"}),
           ("Write", {"file_path": f"{d}/elsewhere/evidence/x.json", "content": "{}"}), ("Write", {"file_path": f"{d}/elsewhere/MAP.md", "content": ""}), ("Bash", {"command": "ls -la"})]
    for tool, given in no:
        ok(f"no: {tool} {next(iter(given.values())).replace(d, '').replace(HOME, '')[:70]}", says(tool, given) == "no", says(tool, given))
    for tool, given in yes:
        ok(f"yes: {tool} {next(iter(given.values())).replace(d, '').replace(HOME, '')[:70]}", says(tool, given) == "", says(tool, given))
    with tempfile.TemporaryDirectory() as other:
        ok("silent in every other project", says("Bash", {"command": f"cat MAP.md > evidence/x; ls {CLOSED}"}, other) == "" and says("Write", {"file_path": f"{other}/MAP.md", "content": ""}, other) == "")
    ok("silent when it gets nonsense", subprocess.run([sys.executable, f"{HOME}/hooks/closed_part.py"], input="{", capture_output=True, text=True).stdout == "")
    with open(f"{d}/s/evidence/final.json", "w") as fh:
        fh.write("{}")
    ok("after the final test everything may be read", says("Read", {"file_path": f"{d}/p.csv"}) == "" and says("Read", {"file_path": f"{d}/s/{CLOSED}/prices.csv.gz"}) == "")


# ------------------------------------------------------------------ what data cannot tell
def cannot(d):
    hidden = make_prices.make(f"{d}/split.csv", 21, 0, names=40, days=500, splits=6)
    p = px.read(f"{d}/split.csv")
    found, real = {(n, when) for n, when in look.describe(p)["splits"]}, {tuple(x) for x in hidden["splits"]}
    ok(f"share splits are found ({len(found & real)} of {len(real)}, {len(found - real)} false)", len(found & real) >= len(real) - 1 and len(found - real) <= 1, str((found - real, real - found)))
    f = new_folder(f"{d}/s1", f"{d}/split.csv")
    ok("and stop the way", "share splits" in the_map.next_step(f))
    make_prices.make(f"{d}/live.csv", 22, 0, names=40, days=500, die=0)
    ok("a list without names that disappeared is questioned", any("Ask where the list comes from" in c for c in look.words_about(look.describe(px.read(f"{d}/live.csv")))[1]))
    make_prices.make(f"{d}/close.csv", 23, 0, names=40, days=500, bars=False, volume=False)
    f = new_folder(f"{d}/s2", f"{d}/close.csv", {"event.if": "change(1) <= -7", "why.then_also_if": "change(1) <= -10"})
    answers = look.can(f.prices(), look.describe(f.prices()), 5, 150)[0]
    ok("only closing prices: questions 5, 6 and 7 only partly", [answers[q][0] for q in (5, 6, 7)] == ["partly"] * 3)
    ok("no volume: a rule with volume says so", "no column 'volume'" in fails(words.Reader(f.prices()).true_rows, "volume_ratio(20) > 2"))
    make_prices.make(f"{d}/few.csv", 24, 0, names=6, days=260)
    f = new_folder(f"{d}/s3", f"{d}/few.csv")
    answers = look.can(f.prices(), look.describe(f.prices()), 20, 78)[0]
    ok("too short for the holding time: luck and final test cannot be answered", (answers[10][0], answers[11][0]) == ("no", "no"), str(answers))
    ok("too few times: it ends without a verdict", whole_walk(f"{d}/s3").startswith("stopped"))


# ------------------------------------------------------------------ made-up markets with known answers
FISHING = ["change(1) <= -5", "change(1) >= 5", "change(5) <= -10", "change(5) >= 10", "below_high(60) >= 0", "above_low(60) <= 0", "down_steps() >= 5", "up_steps() >= 5",
           "volume_ratio(20) >= 4", "gap() <= -3", "gap() >= 3", "close_place() <= 2 and change(1) < -3", "above_average(50) <= -15", "above_average(50) >= 15", "unusual(20) <= -4",
           "unusual(20) >= 4", "change(20) <= -20", "change(20) >= 20", "wild(20) >= 4", "weekday() == 1 and change(1) < -2"]


def one_market(job):
    """One made-up market, and one person who walks through the guide with it: (kind, seed) or (kind, seed, percent hidden)."""
    kind, seed, effect = (*job, 4.0 if job[0] == "hidden" else 0.0)[:3]
    with tempfile.TemporaryDirectory() as d:
        make_prices.make(f"{d}/p.csv", seed, effect, names=80, days=1200)
        f = new_folder(f"{d}/s", f"{d}/p.csv")
        if kind == "fishing":
            for text in FISHING:
                fill(f, {"event.if": text})
                with contextlib.suppress(Refused):
                    checks.attempt(Folder(f.path))
            tries = Folder(f.path).tries()
            best = max(tries, key=lambda t: float(t["average_percent"]) * math.sqrt(float(t["separate_times"])))
            fill(f, {"event.if": re.search(r"\((.*)\)", best["rule"])[1], "why.then_also_if": "volume_ratio(20) >= 1.5"})
        verdict = whole_walk(f.path)
        c = (Folder(f.path).evidence("luck") or {"result": {}})["result"]
        return kind, seed, verdict, c.get("chance"), c.get("counted")


def markets(d):
    jobs = [("hidden", s) for s in range(101, 109)] + [("nothing", s) for s in range(201, 209)] + [("fishing", s) for s in range(301, 305)]
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        got = pool.map(one_market, jobs, chunksize=1)
    for kind, seed, verdict, luck, counted in got:
        print(f"      {kind:8} market {seed}: {verdict}" + (f"   (luck {100 * luck:.1f} in 100, with all tries {100 * counted:.0f})" if luck is not None else ""), flush=True)
    good = [v for k, _, v, _, _ in got if k == "hidden"]
    ok(f"a hidden effect of 4 percent: found in {sum(v in ('YES', 'WEAKER') for v in good)} of 8 markets", sum(v in ("YES", "WEAKER") for v in good) >= 6)
    ok("nothing hidden: no yes in 8 markets", not [v for k, _, v, _, _ in got if k == "nothing" and v in ("YES", "WEAKER")])
    ok("the best of 20 rules, picked where nothing is hidden: no yes in 4 markets", not [v for k, _, v, _, _ in got if k == "fishing" and v in ("YES", "WEAKER")])


GROUPS = {"reading": reading, "words": the_words, "trades": trades, "folder": folder, "tampered": tampered, "lock": lock, "cannot": cannot, "markets": markets}

if __name__ == "__main__":
    random.seed(1)
    names = sys.argv[1:] or list(GROUPS)
    for g in names:
        print(f"-- {g}", flush=True)
        with tempfile.TemporaryDirectory() as place:
            GROUPS[g](os.path.realpath(place))
    print(f"{len(FAILED)} FAILED: {FAILED}" if FAILED else "all PASS")
    sys.exit(bool(FAILED))
