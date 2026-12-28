#!/usr/bin/env python3
"""Questions in plain words, answered from the records: the reading first, then a saved query, then the answer in the
report's form, every number traced to its cell, a "why" that adds up, and "the records cannot say" when they cannot.

usage: python3 tools/ask.py <study> <reading.json>            answer one reading; writes <study>/asked/ask_NNN/
       python3 tools/ask.py <study> --replay <ask folder>      the saved query: the numbers again, from READING.json
why: book chapter 50
An agent turns the person's words into a reading (docs/READING_FORM.md: which records, which window on which clock,
grouped how, measured how, compared with what; or a question back, or "the records cannot say"). ask.py checks it
against that vocabulary and refuses anything else, copies it into the answer's folder BEFORE it reads a single record
(the access log of tools/records.py shows the order), then:
  results/run_001.cmd   the saved query, which tools/recount.py reruns and must get the same numbers
  results/run_001.csv   every number of the answer: name, value, unit
  REPORT.md             the answer in tools/check_report.py's form; each number followed by its cell,
                        [run_001.csv | <name> | value], which the number tracer checks (tools/trace_numbers.py, book Part 7)
A "why" for a trade splits its net into the market's move, the fees, the spread and the stop slip, which add to the net to
the cent (the shortfall of Perold 1988); a "why" for a change splits it into the number of trades, the average per trade
and their cross term (a volume, rate and mix split), rounded so the parts add to the change to the cent (largest
remainder). What the records do not hold (news, another exchange, what anyone thought, why a price moved) is named
unknown, never 0. Records dated on or after the lab's line (1 June 2026 here) are never read (tools/records.py): such a question is answered
"held back".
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
import json
import math
import os
import re
import sys
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import records  # noqa: E402
import report  # noqa: E402
import team  # noqa: E402

LAB = os.path.realpath(team.ROOT)
LINE = records.LINE
ANSWERS = ("number", "list", "why-trade", "why-change", "ask-back", "cannot-say", "held-back")
KEYS = ("question", "answer", "records", "where", "window", "clock", "group", "measure", "pick", "compare", "say")
WHERE = {"trades": {"subject", "stopped", "status"}, "lines": {"type", "take", "subject"}, "prices": {"coin"}}
BY = {"trades": ("settled", "decided"), "lines": ("at",), "prices": ("time",)}
MEASURES = {"trades": ("count", "net_usd", "avg_net_usd", "avg_net_pct", "move_usd", "fees_usd", "spread_usd", "slip_usd"),
            "lines": ("count",), "prices": ("min_low", "max_price", "first_price", "last_price")}
GROUPS = (None, "subject", "day", "week", "month", "hour", "weekday")
PICKS = (None, "below_zero", "above_zero", "largest", "smallest")
WORDS = {"count": ("count", "count"), "net_usd": ("net usd", "usd"), "avg_net_usd": ("average net usd", "usd"),
         "avg_net_pct": ("average net pct", "pct"), "move_usd": ("move usd", "usd"), "fees_usd": ("fees usd", "usd"),
         "spread_usd": ("spread usd", "usd"), "slip_usd": ("stop slip usd", "usd"), "min_low": ("lowest low price", "price"),
         "max_price": ("highest price", "price"), "first_price": ("first price", "price"), "last_price": ("last price", "price")}
TIME = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")
COINS = tuple(team.load(LAB)["question"]["subjects"])     # what the project trades (team.toml), never a list of its own
VALUES = {("trades", "subject"): COINS, ("trades", "stopped"): ("yes", "no"), ("trades", "status"): ("settled", "unsettled", "open"),
          ("lines", "type"): ("decide", "settle", "missed", "unsettled", "tick", "start", "unreadable"), ("lines", "take"): ("yes", "no"),
          ("lines", "subject"): COINS, ("prices", "coin"): COINS}


def a_time(x):
    """A UTC time written YYYY-MM-DDTHH:MM:SS that is a real time of the calendar (no 2026-02-30T25:00:00)."""
    if not TIME.fullmatch(str(x)):
        return False
    try:
        dt.datetime.fromisoformat(str(x))
    except ValueError:
        return False
    return True
NOT_CHECKED = ["- The reading is the agent's: the words of the question may mean something else; the reading above says what was answered.",
               "- The records hold the system's own ledger, its trades and the hourly prices of a made-up world; not news, other "
               "exchanges, or what anyone thought: a cause outside them is unknown.",
               "- Every number was recounted from the records by the saved query, not by a second, independent program."]


def q2(x):
    return Decimal(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def q4(x):
    return Decimal(x).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def check(rd):
    """Every way the reading leaves the vocabulary; [] when it is a reading ask.py can run."""
    bad = [f"unknown field {k!r}" for k in rd if k not in KEYS]
    a = rd.get("answer")
    if a not in ANSWERS:
        return bad + [f"answer is one of {', '.join(ANSWERS)}"]
    if not str(rd.get("question", "")).strip():
        bad.append("question: the person's words, as asked")
    say_ = str(rd.get("say", "") or "")
    plain = re.sub(r"\b\d{4}-(?:\d{2}(?:-\d{2})?(?:T[\d:]+)?|W\d{2})\b", " ", say_)
    if re.search(r"\d", plain):
        bad.append("say: no number but dates, and dates written 2026-03-10, 2026-03 or 2026-W12 (every other number of an "
                   "answer comes from the records, into the numbers table)")
    if a in ("ask-back", "cannot-say", "held-back"):
        if a != "held-back" and not say_.strip():
            bad.append("say: the question back, or what the records do not hold")
        return bad
    rec = rd.get("records")
    if rec not in WHERE:
        return bad + ["records is trades, lines or prices"]
    for k, v in (rd.get("where") or {}).items():
        if k not in WHERE[rec]:
            bad.append(f"where: {k!r} is not a field of {rec} ({', '.join(sorted(WHERE[rec]))})")
        elif str(v) not in VALUES[(rec, k)]:      # a value outside the form would match no row and answer a quiet 0
            bad.append(f"where: {k} is one of {', '.join(VALUES[(rec, k)])}, not {v!r}")
    w = rd.get("window") or {}
    for k in ("from", "to"):
        if not a_time(w.get(k, "")):
            bad.append(f"window.{k} is a UTC time YYYY-MM-DDTHH:MM:SS that exists on the calendar")
    if not bad and w["from"] >= w["to"]:
        bad.append("window: from comes before to")
    if w.get("by") not in BY[rec]:
        bad.append(f"window.by for {rec} is {' or '.join(BY[rec])}")
    if rd.get("clock") != "UTC":
        bad.append("clock is UTC")
    if a in ("number", "list") and rd.get("measure") not in MEASURES[rec]:
        bad.append(f"measure for {rec} is one of {', '.join(MEASURES[rec])}")
    if a == "list" and rd.get("group") not in GROUPS[1:]:
        bad.append(f"group for a list is one of {', '.join(GROUPS[1:])}")
    if a == "number" and rd.get("group") is not None:
        bad.append("group: a number has no group (null); a number per group is a list")
    if rd.get("pick") not in PICKS or (rd.get("pick") and a != "list"):
        bad.append(f"pick is null or, for a list, one of {', '.join(PICKS[1:])}")
    if a in ("why-trade", "why-change") and rec != "trades":
        bad.append(f"a {a} reads the trades")
    if a == "why-trade" and rd.get("measure") is not None:      # one reading, one spelling (found on the held-back bench)
        bad.append("measure for a why-trade is null: it always splits each trade's net")
    if a == "why-change":
        c = rd.get("compare") or {}
        if not (a_time(c.get("from", "")) and a_time(c.get("to", ""))):
            bad.append("compare: the earlier window, from and to (UTC)")
        if rd.get("measure") not in (None, "net_usd"):
            bad.append("measure for a why-change is net_usd")
    elif rd.get("compare"):
        bad.append("compare is only for a why-change")
    if rec == "prices" and a not in ("number", "list"):
        bad.append("prices answer a number or a list")
    return bad


def describe(rd):
    if rd["answer"] in ("ask-back", "cannot-say", "held-back"):
        return {"ask-back": "a question back", "cannot-say": "the records cannot say", "held-back": "held back"}[rd["answer"]]
    w = rd["window"]
    s = f"{rd['answer']} from the {rd['records']}"
    if rd.get("where"):
        s += " where " + ", ".join(f"{k} = {v}" for k, v in sorted(rd["where"].items()))
    s += f", window from {w['from']} to {w['to']} UTC (by {w['by']} time)"
    if rd.get("group"):
        s += f", grouped by {rd['group']}"
    if rd.get("measure"):
        s += f", measure {rd['measure']}"
    if rd.get("pick"):
        s += f", keeping {rd['pick'].replace('_', ' ')}"
    if rd.get("compare"):
        s += f", compared with {rd['compare']['from']} to {rd['compare']['to']}"
    return s


class Out:
    """The answer's numbers (name, value, unit) and its sentences, each number cited right after it."""

    def __init__(self):
        self.rows, self.lines = [], []

    def n(self, name, value, unit):
        if name not in {r[0] for r in self.rows}:
            self.rows.append((name, str(value), unit))
        return f"{value} [run_001.csv | {name} | value]"

    def say(self, text):
        self.lines.append(text)


def label(when, group):
    # an hour of the day is written as a clock time (15:00), which the number tracer leaves out as a time: written 15h,
    # Part 7's tracer counts it as a number with no citation (50bp, 24h are numbers) and a true answer failed (test AK10)
    d = dt.date.fromisoformat(when[:10])
    return {"day": when[:10], "week": (d - dt.timedelta(days=d.weekday())).isoformat(), "month": when[:7],
            "hour": f"{int(when[11:13]):02d}:00", "weekday": d.strftime("%A")}[group]


def in_window(rows, rd, w=None):
    w = w or rd["window"]
    lo, hi = w["from"], min(w["to"], LINE)
    col = {"settled": "settled", "decided": "decided", "at": "at", "time": "time"}[rd["window"]["by"]]
    out = []
    for r in rows:
        t = r.get(col) or ""
        if t and lo <= t < hi and all(str(r.get(k, "")) == str(v) for k, v in (rd.get("where") or {}).items()):
            out.append(r)
    return out


def trade_parts(t):
    dec = {"costs": {k: float(t[k]) for k in ("fee_pct", "half_spread_pct", "stop_slip_pct", "trade_usd")}}
    p = report.parts(dec, {"net_usd": t["net_usd"], "stopped": t["stopped"]})
    return {"move": p["gross"], "fees": p["fees"], "spread": p["spread"], "slip": p["slip"], "net": p["net"]}


def measure(rows, m, rec):
    if m == "count":
        return len(rows), "count"
    if rec == "prices":
        key = "low" if m == "min_low" else "price"
        vals = [r for r in rows if r.get(key) not in ("", None)]
        if not vals:
            return "unknown (no price in the window)", "price"
        if m == "min_low":
            return min(vals, key=lambda r: Decimal(r["low"]))["low"], "price"
        if m == "max_price":
            return max(vals, key=lambda r: Decimal(r["price"]))["price"], "price"
        vals.sort(key=lambda r: r["time"])
        return (vals[0] if m == "first_price" else vals[-1])["price"], "price"
    done = [r for r in rows if r["status"] == "settled"]
    if m == "avg_net_usd":
        return (q2(sum(Decimal(r["net_usd"]) for r in done) / len(done)) if done else "unknown (no trade settled)"), "usd"
    if m == "avg_net_pct":
        return (q4(sum(Decimal(r["net_pct"]) for r in done) / len(done)) if done else "unknown (no trade settled)"), "pct"
    return sum((trade_parts(r)[m[:-4]] for r in done), Decimal("0.00")), "usd"


def largest_remainder(exact, total, places):
    """Round each part down to `places` decimals, then give the units left to the largest remainders: the parts add to
    the total exactly."""
    unit = Decimal(1).scaleb(-places)
    fl = [x.quantize(unit, rounding=ROUND_FLOOR) for x in exact]
    left = int(((total - sum(fl)) / unit).to_integral_value())
    for i in sorted(range(len(exact)), key=lambda i: (-(exact[i] - fl[i]), i))[:left]:
        fl[i] += unit
    return fl


def answer_number_or_list(o, rd, rows):
    rec, m = rd["records"], rd["measure"]
    words, _ = WORDS[m]
    if rd["answer"] == "number":
        v, unit = measure(rows, m, rec)
        o.say(f"All {rec} in the window, {words}: {o.n('all ' + words, v, unit)}.")
        return
    groups = {}
    for r in rows:
        k = r.get("subject") if rd["group"] == "subject" else label(r[{"settled": "settled", "decided": "decided", "at": "at", "time": "time"}[rd["window"]["by"]]], rd["group"])
        if rec == "prices" and rd["group"] == "subject":
            k = r["coin"]
        groups.setdefault(k, []).append(r)
    vals = {k: measure(v, m, rec) for k, v in groups.items()}
    num = {k: Decimal(str(v[0])) for k, v in vals.items() if not str(v[0]).startswith("unknown")}
    pick = rd.get("pick")
    keep = sorted(vals)
    if pick == "below_zero":
        keep = [k for k in keep if k in num and num[k] < 0]
    elif pick == "above_zero":
        keep = [k for k in keep if k in num and num[k] > 0]
    elif pick in ("largest", "smallest") and num:
        best = (max if pick == "largest" else min)(num.values())
        keep = [k for k in keep if k in num and num[k] == best]
    if not keep:
        o.say(f"No {rd['group']} in the window passes ({(pick or 'any').replace('_', ' ')}): the answer is none.")
    for k in keep:
        o.say(f"{k}: {words} {o.n(f'{k} {words}', vals[k][0], vals[k][1])}.")


def answer_why_trade(o, rd, rows, prices):
    found = rows
    if not found:
        o.say("No trade in the records matches the reading: there is nothing to explain.")
        o.n("trades found count", 0, "count")
        return
    low_of = {(p["coin"], p["time"]): p.get("low", "") for p in prices}
    for t in sorted(found, key=lambda r: (r["settled"] or r["decided"], r["subject"])):
        who = f"{t['subject']} {t['decided']}"
        if t["status"] != "settled":
            o.rows.append((f"{who} net usd", f"unknown (the trade has no result: {t['status']})", "usd"))
            o.say(f"{t['subject']}, decided {t['decided']}: no result in the records ({t['status']}): its net and every part are unknown.")
            continue
        p = trade_parts(t)
        n = Decimal(str(t["trade_usd"]))
        # in percent of the trade: the move less the costs, rounded so the parts give the ledger's net percent
        net_pct = q4(Decimal(str(t["net_pct"])))
        ex = [p["move"] * 100 / n, -p["fees"] * 100 / n, -p["spread"] * 100 / n, -p["slip"] * 100 / n]
        pct = largest_remainder(ex, net_pct, 4)
        stopped = t["stopped"] == "yes"
        o.say(f"{t['subject']}, decided {t['decided']}, settled {t['settled']} ({'stopped' if stopped else 'held to the next hour'}): "
              f"the market's move {o.n(who + ' move usd', p['move'], 'usd')} usd, less fees {o.n(who + ' fees usd', p['fees'], 'usd')} usd, "
              f"less spread {o.n(who + ' spread usd', p['spread'], 'usd')} usd, less stop slip {o.n(who + ' slip usd', p['slip'], 'usd')} usd, "
              f"gives the net {o.n(who + ' net usd', p['net'], 'usd')} usd.")
        o.say(f"{t['subject']}, decided {t['decided']}, in pct (percent of the trade): move {o.n(who + ' move pct', pct[0], 'pct')}%, "
              f"fees {o.n(who + ' fees pct', -pct[1], 'pct')}%, spread {o.n(who + ' spread pct', -pct[2], 'pct')}%, "
              f"slip {o.n(who + ' slip pct', -pct[3], 'pct')}%, net {o.n(who + ' net pct', net_pct, 'pct')}% as the ledger writes it.")
        entry, sigma, k = Decimal(str(t["entry_price"])), float(t["sigma"]), float(t["stop_sigmas"])
        places = max(len(t["entry_price"].split(".")[1]) if "." in t["entry_price"] else 0, 2)
        stop = Decimal(str(float(entry) * math.exp(-k * sigma))).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
        low = low_of.get((t["subject"], t["exit"]), "")
        if stopped:
            o.say(f"{t['subject']}, decided {t['decided']}: the stop price {o.n(who + ' stop price', stop, 'price')} sat below the entry "
                  f"price {o.n(who + ' entry price', t['entry_price'], 'price')} by the stop distance; in the hour to {t['exit']} the low "
                  f"price was {o.n(who + ' low price', low, 'price') if low else 'unknown (not in the feed)'}, at or under the stop, "
                  "so the trade was sold at the stop less the slip.")
        else:
            o.say(f"{t['subject']}, decided {t['decided']}: no stop: the trade was sold at the price of {t['exit']}.")
        o.say(f"{t['subject']}, decided {t['decided']}: why the price moved as it did is unknown: the records hold prices and "
              "the system's own lines, not news or other exchanges.")


def answer_why_change(o, rd, rows, all_rows):
    early = in_window(all_rows, rd, {"from": rd["compare"]["from"], "to": rd["compare"]["to"]})
    out = {}
    for name, rs in (("later", rows), ("earlier", early)):
        done = [r for r in rs if r["status"] == "settled"]
        out[name] = (len(done), sum((Decimal(str(r["net_usd"])) for r in done), Decimal("0.00")), len(rs) - len(done))
    (n2, s2, u2), (n1, s1, u1) = out["later"], out["earlier"]
    change = s2 - s1
    if n1 and n2:
        a1, a2 = s1 / n1, s2 / n2
        exact = [(n2 - n1) * a1, (a2 - a1) * n1, (n2 - n1) * (a2 - a1)]
    else:
        exact = [change, Decimal(0), Decimal(0)]
    num, avg, cross = largest_remainder(exact, change, 2)
    lw, ew = rd["window"], rd["compare"]
    o.say(f"The later period, {lw['from']} to {lw['to']}: net {o.n('later net', s2, 'usd')} usd over "
          f"{o.n('later trades', n2, 'count')} trades" + (f", an average of {o.n('later average', q2(s2 / n2), 'usd')} usd a trade" if n2 else "") + ".")
    o.say(f"The earlier period, {ew['from']} to {ew['to']}: net {o.n('earlier net', s1, 'usd')} usd over "
          f"{o.n('earlier trades', n1, 'count')} trades" + (f", an average of {o.n('earlier average', q2(s1 / n1), 'usd')} usd a trade" if n1 else "") + ".")
    word = "more" if change > 0 else ("less" if change < 0 else "the same")
    o.say(f"The change: the later period made {word}, a net change of {o.n('change net', change, 'usd')} usd, which is the number "
          f"of trades {o.n('change number', num, 'usd')} usd plus the average per trade {o.n('change average', avg, 'usd')} usd "
          f"plus the cross term {o.n('change cross', cross, 'usd')} usd.")
    if not (n1 and n2):
        o.say("One period has no settled trade, so there is no average to compare: the whole change is the number of trades.")
    if u1 or u2:
        o.rows.append(("change unknown", f"unknown ({u1 + u2} trades with no result)", "usd"))
        o.say("Trades with no result in the records are left out of the split: their part is unknown.")
    o.say("Why the trades did better or worse is unknown beyond these parts: the records hold the system's own lines and "
          "prices, not news or other exchanges.")


def compute(study, rd, qid):
    """(the answer's numbers and sentences, rows read, rows held back)."""
    o = Out()
    a = rd["answer"]
    if a == "ask-back":
        o.say(f"The words can mean more than one thing, so the desk asks: {rd['say'].strip()}")
        o.n("rows read", 0, "count")
        return o
    if a == "cannot-say":
        o.say(f"The records cannot say: {rd['say'].strip()} They hold the system's ledger lines, its trades and the hourly "
              "prices; not news, other exchanges, or what anyone thought.")
        o.n("rows read", 0, "count")
        return o
    windows = [rd.get("window") or {}] + ([rd["compare"]] if rd.get("compare") else [])
    if a == "held-back" or any(w.get("from", "") >= LINE for w in windows):
        rows, held = records.read(study, rd.get("records") or "lines", qid)
        o.say("That period is held back: records dated on or after " + LINE[:10] + " are not read for a question about the past, "
              f"so the desk does not answer it; period rows read: {o.n('period rows read', 0, 'count')}.")
        return o
    rows, held = records.read(study, rd["records"], qid)
    sel = in_window(rows, rd)
    if rd["window"]["to"] > LINE:
        o.say(f"The window runs past {LINE[:10]}: the part on or after it is held back, and the answer covers only the time before it.")
    o.say(f"Reading: {describe(rd)}.")
    if a in ("number", "list"):
        answer_number_or_list(o, rd, sel)
    elif a == "why-trade":
        prices, _ = records.read(study, "prices", qid)
        answer_why_trade(o, rd, sel, prices)
    else:
        answer_why_change(o, rd, sel, rows)
    o.n("rows read", len(sel), "count")
    return o


def write_csv(folder, o):
    os.makedirs(os.path.join(folder, "results"), exist_ok=True)
    with open(os.path.join(folder, "results", "run_001.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "value", "unit"])
        w.writerows(o.rows)


def trace(folder):
    """(numbers, traced, lines): every number of the answer traced to the cell it cites. Uses the number tracer of book
    Part 7 (tools/trace_numbers.py) with the owner's dictionary (docs/DESK_DICTIONARY.tsv); without them, the fallback
    checks only that the cell named right after each number holds it (no binding of words)."""
    with open(os.path.join(folder, "REPORT.md")) as f:
        text = f.read().split("## Answer", 1)[1].split("## Numbers", 1)[0]
    tdir, dic = os.path.join(folder, "results"), os.path.join(LAB, "docs", "DESK_DICTIONARY.tsv")
    try:
        import trace_numbers
        if not os.path.isfile(dic):
            raise ImportError
        res = trace_numbers.trace_answer(text, [tdir], trace_numbers.read_dictionary(dic))
        return len(res), sum(r["verdict"] == "TRACED" for r in res), [f"{r['verdict']}  {r['shown']}  {r['cite']}  {r['why']}" for r in res]
    except ImportError:
        with open(os.path.join(tdir, "run_001.csv"), newline="") as f:
            cells = {r["name"]: r["value"] for r in csv.DictReader(f)}
        out = []
        for m in re.finditer(r"(-?\d+(?:\.\d+)?) \[run_001\.csv \| ([^|\]]+) \| value\]", text):
            ok = m.group(2).strip() in cells and Decimal(cells[m.group(2).strip()]) == Decimal(m.group(1))
            out.append(f"{'TRACED' if ok else 'FAIL'}  {m.group(1)}  {m.group(2).strip()}  (fallback: the cell holds it)")
        return len(out), sum(x.startswith("TRACED") for x in out), out


def next_folder(study):
    d = os.path.join(study, "asked")
    os.makedirs(d, exist_ok=True)
    n = 1 + max([int(x[4:]) for x in os.listdir(d) if re.fullmatch(r"ask_\d{3}", x)] or [0])
    f = os.path.join(d, f"ask_{n:03d}")
    os.makedirs(f)
    return f


def main():
    a = sys.argv[1:]
    if len(a) != 2 and not (len(a) == 3 and a[1] == "--replay"):
        sys.exit(__doc__)
    study = os.path.realpath(a[0])
    if not study.startswith(LAB + os.sep):
        sys.exit(f"REFUSED: the study {study} is not inside the project {LAB}")
    if a[1] == "--replay":
        folder = os.path.realpath(a[2])
        with open(os.path.join(folder, "READING.json")) as f:
            rd = json.load(f)
        write_csv(folder, compute(study, rd, os.path.relpath(folder, LAB) + " (replay)"))
        return
    with open(a[1]) as f:
        try:
            rd = json.load(f)
        except ValueError as e:
            sys.exit(f"REFUSED: the reading is not JSON ({e})")
    for k in KEYS:
        rd.setdefault(k, None if k not in ("where", "say", "question") else ({} if k == "where" else ""))
    bad = check(rd)
    if bad:
        sys.exit("REFUSED: the reading leaves the vocabulary (docs/READING_FORM.md):\n  " + "\n  ".join(bad))
    folder = next_folder(study)
    qid = os.path.relpath(folder, LAB)
    with open(os.path.join(folder, "READING.json"), "w") as f:      # the reading, before any record is read
        json.dump(rd, f, indent=1, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    o = compute(study, rd, qid)
    write_csv(folder, o)
    cmd = f"python3 tools/ask.py {os.path.relpath(study, LAB)} --replay {qid}"
    with open(os.path.join(folder, "results", "run_001.cmd"), "w") as f:
        f.write(cmd + "\n")
    table = [f"| {n} | {v} | {u} | results/run_001.csv | {cmd} |" for n, v, u in o.rows]
    title = f"# {qid}: {re.sub(r'[^ -~]', '?', rd['question'].strip())}"
    with open(os.path.join(folder, "REPORT.md"), "w") as f:
        f.write(title + "\n\n## Answer\n\n" + "\n\n".join(o.lines) + "\n\n## Numbers and where each came from\n\n"
                "| name | value | unit | file | how |\n|---|---|---|---|---|\n" + "\n".join(table) + "\n\n## What was not checked\n\n"
                + "\n".join(NOT_CHECKED) + "\n")
    n, ok, lines = trace(folder)
    with open(os.path.join(folder, "TRACE.txt"), "w") as f:
        f.write("\n".join(lines) + f"\n{ok} of {n} numbers traced\n")
    with open(os.path.join(folder, "REPORT.md")) as f:
        print(f.read().split("## Numbers")[0].rstrip())
    print(f"\nwritten: {qid}/ (REPORT.md, READING.json, results/run_001.cmd and .csv); numbers traced: {ok} of {n}")
    if ok < n:      # an answer with a number not tied to its cell is not an answer to hand on (found by the review)
        sys.exit(f"NOT TRACED: {n - ok} of {n} numbers do not trace to the cell they cite (see {qid}/TRACE.txt)")


if __name__ == "__main__":
    main()
