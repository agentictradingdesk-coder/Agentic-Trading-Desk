#!/usr/bin/env python3
"""The second count: every total of a trading report counted again from the ledger, by code that shares nothing with
the report's, and every difference (a break) listed, with the trade or the period that explains it.

usage: python3 tools/reconcile.py <report folder> [--study <study>]
why: book chapter 51
Algorithmic traders must reconcile their own trading records with what someone else recorded (the EU's RTS 6, article
17); a bank's daily P&L is made by product control, apart from the desk that traded. A paper system has no broker, so
the other record is this program: it reads the report's claims (its title, its table, its answer) and the study's
paper/LEDGER.jsonl (and the feed's price tables, for the hours), and imports nothing from tools/report.py or
tools/paper.py. It checks:
  1. every total the report states (hours, drops seen, decided, taken, not taken, missed, settled, stopped, never settled,
     waiting, gross, fees, spread, stop slip, net in dollars, net a trade on average in percent) equals its own count, to
     the cent and to four decimals of a percent;
  2. every trade the report lists is a settled trade of the period in the ledger, once, with the same money and parts;
     every settled trade of the period is listed;
  3. the report's own sums: net = gross - fees - spread - stop slip, for the totals and for every trade;
  4. nothing in the report is dated on or after the hold-back line (tools/team.py hold_back_line);
  5. every problem of the period in the ledger (missed drop, trade never settled, hour not processed, feed gap, broken
     chain) is named in the report's answer;
  6. a weekly report: each total equals the sum of its days' reports, where those reports exist beside it.
Each FAIL line names the number and the kind of error that explains it, when one does: period (another day's or week's
figures), source (another study's), comparability (another unit or trade size), identity (parts that do not add up),
omission (a trade left out), duplicate (a trade counted twice), after the line, or arithmetic. Exit 1 on any FAIL.
The parts of a trade, from the ledger (N the size, f the fee, h the half spread, s the slip, as the decision recorded):
the sale brings in P = (N (1 + f) + net) / (1 - f); fees f (N + P); spread N - N / (1 + h) + P / (1 - h) - P; slip, when
stopped, P / ((1 - s)(1 - h)) - P / (1 - h); gross = net + fees + spread + slip; each rounded half up to the cent.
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
import datetime
import glob
import hashlib
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(_TOOLFILE)
sys.path.insert(0, HERE)
import team  # noqa: E402  (the lab's settings only: nothing of report.py or paper.py)

LINE = team.hold_back_line()
fails = []


def say(ok, what):
    if not ok:
        fails.append(what)
        print("FAIL  " + what)
    return ok


def cents(x):
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def read_report(folder):
    text = open(os.path.join(folder, "REPORT.md")).read()
    title = text.split("\n", 1)[0]
    m = re.search(r"(?ms)^## Answer\s*$(.*?)(?=^## )", text)
    answer = m.group(1) if m else ""
    table = {}
    names = []
    for l in text.split("\n"):
        c = [x.strip() for x in l.strip().strip("|").split("|")] if l.startswith("|") else None
        if c and len(c) == 5 and c[0] not in ("name",) and not set(c[0]) <= set("-:"):
            names.append(c[0])
            table.setdefault(c[0], []).append(c[1])
    return title, answer, table, names, text


def period_days(label):
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", label):
        return [label]
    y, w = label.split("-W")
    mon = datetime.date.fromisocalendar(int(y), int(w), 1)
    return [(mon + datetime.timedelta(days=i)).isoformat() for i in range(7)]


def ledger(study):
    """All lines in order, and the first chain problem (its own walk of the fingerprints)."""
    out, prev, broken = [], "start", None
    p = os.path.join(study, "paper", "LEDGER.jsonl")
    for i, raw in enumerate(open(p) if os.path.isfile(p) else [], 1):
        try:
            d = json.loads(raw)
        except ValueError:
            broken = broken or (i, "a line cannot be read")
            break
        want = hashlib.sha256((prev + json.dumps({k: d[k] for k in d if k != "sha"}, sort_keys=True)).encode()).hexdigest()
        if d.get("sha") != want or d.get("prev") != prev or d.get("n") != i:
            broken = broken or (i, "the chain is broken")
        if d.get("type") == "void":
            broken = broken or (i, "void")
        prev = d.get("sha", "")
        out.append(d)
    return out, broken


def count(lines, days, feed_hours=None):
    """The second count of one period: {name: value as text} and the trades {(coin, when): parts}."""
    inp = [d for d in lines if d.get("at", "")[:10] in days]
    upto = [d for d in lines if d.get("at", "")[:10] <= days[-1]]
    kinds = {}
    for d in inp:
        kinds.setdefault(d["type"], []).append(d)
    dec = {(d["subject"], d["when"]): d for d in upto if d["type"] == "decide"}
    taken = [d for d in kinds.get("decide", []) if d.get("take") == "yes"]
    closed_same = [d for d in kinds.get("settle", []) + kinds.get("unsettled", []) if d["when"][:10] in days]
    trades, tot = {}, {k: Decimal(0) for k in ("gross", "fees", "spread", "slip", "net")}
    pcts = []
    for d in kinds.get("settle", []):
        c = dec[(d["subject"], d["when"])]["costs"]
        N = Decimal(repr(c["trade_usd"])) if not isinstance(c["trade_usd"], int) else Decimal(c["trade_usd"])
        f = Decimal(repr(c["fee_pct"])) / 100
        h = Decimal(repr(c["half_spread_pct"])) / 100
        s = Decimal(repr(c["stop_slip_pct"])) / 100
        net = Decimal(repr(d["net_usd"]))
        P = (N * (1 + f) + net) / (1 - f)
        fees = cents(f * (N + P))
        spread = cents(N - N / (1 + h) + P / (1 - h) - P)
        slip = cents(P / ((1 - s) * (1 - h)) - P / (1 - h)) if d["stopped"] == "yes" else Decimal("0.00")
        gross = net + fees + spread + slip
        t = {"gross": gross, "fees": fees, "spread": spread, "slip": slip, "net": net, "pct": Decimal(repr(d["net_pct"])), "at": d["at"],
             "stopped": d["stopped"] == "yes"}
        for k in ("fees", "spread", "slip"):      # each part as a percent of the trade; the gross's is the net's plus the costs'
            t[k + "_pct"] = (t[k] * 100 / N).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
        t["gross_pct"] = t["pct"] + t["fees_pct"] + t["spread_pct"] + t["slip_pct"]
        trades.setdefault((d["subject"], d["when"]), []).append(t)
        for k in tot:
            tot[k] += t[k]
        pcts.append(t["pct"])
    ticks = {d["at"] for d in lines if d["type"] == "tick"}
    first_tick = min(ticks) if ticks else None
    last = max((d["at"] for d in upto), default="")
    if any(d.get("at", "")[:10] > days[-1] for d in lines):      # the system ran on after the period: all its hours were due
        last = max(last, f"{days[-1]}T23:00:00")
    hours = [f"{day}T{h:02d}:00:00" for day in days for h in range(24)]
    hours = [t for t in hours if first_tick and first_tick <= t <= last]
    gaps = [t for t in hours if feed_hours is not None and t not in feed_hours]
    unprocessed = [t for t in hours if t not in ticks and t not in gaps]
    v = {"hours processed": len(kinds.get("tick", [])), "sharp drops seen": len(kinds.get("decide", [])) + len(kinds.get("missed", [])),
         "drops decided": len(kinds.get("decide", [])), "taken": len(taken), "not taken": len(kinds.get("decide", [])) - len(taken),
         "missed": len(kinds.get("missed", [])), "trades settled": len(kinds.get("settle", [])),
         "stopped": sum(1 for d in kinds.get("settle", []) if d["stopped"] == "yes"),
         "never settled": len(kinds.get("unsettled", [])), "waiting at the end": len(taken) - len(closed_same)}
    out = {k: str(n) for k, n in v.items()}
    for k, name in (("gross", "gross (the market's move), total"), ("fees", "fees, total"), ("spread", "spread, total"),
                    ("slip", "stop slip, total"), ("net", "net, total")):
        out[name] = f"{cents(tot[k]):.2f}"
    if pcts:
        out["net a trade on average"] = f"{(sum(pcts) / len(pcts)).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP):.4f}"
        allt = [t for ts in trades.values() for t in ts]
        for k, name in (("gross", "gross"), ("fees", "fees"), ("spread", "spread"), ("slip", "stop slip")):
            out[f"{name} a trade on average"] = f"{(sum(t[k + '_pct'] for t in allt) / len(allt)).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP):.4f}"
    problems = [("missed", d["subject"], d["when"]) for d in kinds.get("missed", [])]
    problems += [("never settled", d["subject"], d["when"]) for d in kinds.get("unsettled", [])]
    problems += [("hour not processed", "", t) for t in unprocessed] + [("feed gap", "", t) for t in gaps]
    return out, trades, problems


def norm(v):
    v = v.strip()
    try:
        return Decimal(v)
    except Exception:  # noqa: BLE001
        return None


def explain(name, said, true, alt):
    """The kind of error that explains one break, from the other counts in alt."""
    s, t = norm(said), norm(true)
    for label, other in alt.get("period", []):
        if other.get(name) == said:
            return f"period: these are the figures of {label}"
    for label, other in alt.get("source", []):
        if other.get(name) == said:
            return f"source: these are the figures of {label}"
    if s is not None and t not in (None, Decimal(0)) and s != 0:
        r = s / t
        for k in (Decimal(10), Decimal(100), Decimal("0.1"), Decimal("0.01")):
            if abs(r - k) < Decimal("0.0005") * k:
                return f"comparability: {said} is {k} times the true {true} (another unit or trade size)"
    for kind, (cnt, money) in alt.get("one_trade", {}).items():
        if said in (cnt, money.get(name)):
            return kind
    if s is not None and t is not None and sorted(said.lstrip("-")) == sorted(true.lstrip("-")) and said != true:
        return f"arithmetic: the digits of {true} swapped"
    return f"arithmetic: the ledger gives {true}"


MONEY = (("gross", "gross (the market's move), total"), ("fees", "fees, total"), ("spread", "spread, total"),
         ("slip", "stop slip, total"), ("net", "net, total"))
COUNTS_OF_A_TRADE = ("sharp drops seen", "drops decided", "taken", "trades settled")


def with_trades(mine, ts, sign):
    """The second count with the trades ts (dicts of parts) added (sign 1) or taken away (sign -1)."""
    out = dict(mine)
    for k, nm in MONEY:
        out[nm] = f"{cents(norm(mine[nm]) + sign * sum(t[k] for t in ts)):.2f}"
    return out


def causes(mine, pcts, trades, foreign, alt):
    """Every cause that could explain the breaks, in the order they are preferred when two explain as many:
    (words, test(name, said) -> bool). The cause that explains the most breaks is named on every line it explains."""
    out = []
    late = [t for t in foreign if t["when"][:10] >= LINE]
    if late:
        m = with_trades(mine, late, 1)
        n = len(late)
        for k in COUNTS_OF_A_TRADE + ("waiting at the end",):
            m[k] = str(int(mine[k]) + n)
        m["stopped"] = str(int(mine["stopped"]) + sum(1 for t in late if t["stopped"]))
        ps = pcts + [t["pct"] for t in late if t["pct"] is not None]
        if ps:
            m["net a trade on average"] = f"{(sum(ps) / len(ps)).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP):.4f}"
        out.append((f"after the line: the {', '.join(t['coin'] + ' trade decided ' + t['when'] for t in late)} counted in, "
                    f"dated on or after {LINE}", lambda k, said, m=m: m.get(k) == said))
    for (coin, when), ts in trades.items():
        t = ts[0]
        for kind, sign in (("omission", -1), ("duplicate", 1)):
            m = with_trades(mine, [t], sign)
            m["trades settled"] = str(int(mine["trades settled"]) + sign)
            m["waiting at the end"] = str(int(mine["waiting at the end"]) - sign)
            if t["stopped"]:
                m["stopped"] = str(int(mine["stopped"]) + sign)
            ps = list(pcts) + ([t["pct"]] if sign > 0 else [])
            if sign < 0:
                ps.remove(t["pct"])
            if ps:
                m["net a trade on average"] = f"{(sum(ps) / len(ps)).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP):.4f}"
            out.append((f"{kind}: the {coin} trade decided {when} {'left out' if sign < 0 else 'counted twice'}",
                        lambda k, said, m=m: m.get(k) == said))
    for kind in ("period", "source"):
        for label, other in alt.get(kind, []):
            out.append((f"{kind}: these are the figures of {label}", lambda k, said, o=other: o.get(k) == said))

    def unit(k, said):
        s, t = norm(said), norm(mine.get(k, "") or "")
        if s is None or t in (None, Decimal(0)) or s == 0:
            return False
        r = s / t
        return any(abs(r - x) < Decimal("0.0005") * x + Decimal("0.01") / abs(t) for x in (Decimal(10), Decimal(100), Decimal("0.1"), Decimal("0.01")))
    out.append(("comparability: another unit or trade size", unit))
    for part in ("spread", "fees", "slip"):
        left = f"{cents(norm(mine[MONEY[0][1]]) - norm(mine[dict(MONEY)[part]])):.2f}"
        out.append((f"identity: the gross leaves out the {dict(MONEY)[part].split(',')[0]} (parts that do not add up)",
                    lambda k, said, left=left: k == MONEY[0][1] and said == left))
    return out


# The sentences of the answer, read by what each number says it is: every number of the answer is placed by one of these
# forms and compared with the second count, so a number under the wrong name, with the tables right, is a break (found by
# the book's review). A number no form places is a break too.
N2, N4 = r"(-?\d+\.\d\d)", r"(-?\d+\.\d{4})"
S_DID = re.compile(r"What the system did: (\d+) hours processed; (\d+) sharp drops seen, (\d+) decided \((\d+) taken, (\d+) not taken\) "
                   r"and (\d+) missed; (\d+) trades? settled \((\d+) stopped\), (\d+) never settled, (\d+) waiting at the end\.")
S_DID_NAMES = ("hours processed", "sharp drops seen", "drops decided", "taken", "not taken", "missed", "trades settled", "stopped",
               "never settled", "waiting at the end")
S_MONEY = re.compile(rf"Money on trades of (\d+) usd: gross {N2} usd, fees {N2} usd, spread {N2} usd, stop slip {N2} usd, net {N2} usd\. "
                     rf"A trade on average: gross {N4}%, fees {N4}%, spread {N4}%, stop slip {N4}%, net {N4}%\.")
S_MONEY_NAMES = ("trade size", "gross (the market's move), total", "fees, total", "spread, total", "stop slip, total", "net, total",
                 "gross a trade on average", "fees a trade on average", "spread a trade on average", "stop slip a trade on average",
                 "net a trade on average")
S_DAY = re.compile(rf"- (\d{{4}}-\d\d-\d\d): (\d+) trades? settled, net {N2} usd\.")
S_DEC = re.compile(r"- (\d{4}-\d\d-\d\dT[\d:]+) (\S+): (taken|not taken); forecast ([\d.]+), expected ([+-]?[\d.]+)% after costs; readings [^\n]*\.")
S_TRADE = re.compile(rf"- (\S+) decided (\S+), out (\S+), (stopped|not stopped): net {N2} usd \({N4}%\) = gross {N2} \({N4}%\) - fees {N2} "
                     rf"\({N4}%\) - spread {N2} \({N4}%\) - stop slip {N2} \({N4}%\)\.")


def sentence_breaks(answer, mine, trades, lines, days):
    """[(what, said, counted)] for every number of the answer's sentences that differs from the second count, and every
    number no form places (counted None)."""
    out, spans = [], []
    dec = {(d["subject"], d["when"]): d for d in lines if d.get("type") == "decide"}
    sizes = {str(dec[k]["costs"]["trade_usd"]) for k in trades if k in dec}
    for m in S_DID.finditer(answer):
        spans.append(m.span())
        out += [(n, v, mine.get(n)) for n, v in zip(S_DID_NAMES, m.groups()) if norm(v) != norm(mine.get(n, "x"))]
    for m in S_MONEY.finditer(answer):
        spans.append(m.span())
        for n, v in zip(S_MONEY_NAMES, m.groups()):
            want = (sizes.pop() if len(sizes) == 1 else None) if n == "trade size" else mine.get(n)
            if want is None or norm(v) != norm(want):
                out.append((n, v, want))
    for m in S_DAY.finditer(answer):
        spans.append(m.span())
        d = m.group(1)
        ts = [t for tl in trades.values() for t in tl if t["at"][:10] == d]
        if norm(m.group(2)) != len(ts):
            out.append((f"{d} trades settled", m.group(2), str(len(ts))))
        if norm(m.group(3)) != sum((t["net"] for t in ts), Decimal(0)):
            out.append((f"{d} net", m.group(3), f"{sum((t['net'] for t in ts), Decimal(0)):.2f}"))
    for m in S_DEC.finditer(answer):
        spans.append(m.span())
        d = dec.get((m.group(2), m.group(1)))
        r = re.match(r"forecast ([\d.]+); expected ([+-]?[\d.]+)% after costs", (d or {}).get("reason", ""))
        if not d or not r or (m.group(3) == "taken") != (d.get("take") == "yes"):
            out.append((f"decision {m.group(2)} {m.group(1)}", m.group(3), None))
        else:
            if m.group(4) != r.group(1):
                out.append((f"decision {m.group(2)} {m.group(1)} forecast", m.group(4), r.group(1)))
            if m.group(5).lstrip("+") != r.group(2).lstrip("+"):
                out.append((f"decision {m.group(2)} {m.group(1)} expected", m.group(5), r.group(2)))
    for m in S_TRADE.finditer(answer):
        spans.append(m.span())
        t = trades.get((m.group(1), m.group(2)), [None])[0]
        if t is None:
            out.append((f"trade {m.group(1)} {m.group(2)}", "listed", None))
            continue
        got = m.groups()[4:]
        want = (t["net"], t["pct"], t["gross"], t["gross_pct"], t["fees"], t["fees_pct"], t["spread"], t["spread_pct"], t["slip"], t["slip_pct"])
        names = ("net", "net percent", "gross", "gross percent", "fees", "fees percent", "spread", "spread percent", "stop slip", "stop slip percent")
        out += [(f"trade {m.group(1)} {m.group(2)} {n}", g, f"{w}") for n, g, w in zip(names, got, want) if norm(g) != w]
        if (m.group(4) == "stopped") != t["stopped"]:
            out.append((f"trade {m.group(1)} {m.group(2)} stopped", m.group(4), "stopped" if t["stopped"] else "not stopped"))
    rest = list(answer)
    for a_, b_ in spans:
        rest[a_:b_] = [" "] * (b_ - a_)
    rest = re.sub(r"\b\d{4}-\d\d-\d\d(T\d\d:\d\d:\d\d)?\b|\b\d{4}-W\d\d\b", " ", "".join(rest))
    out += [("a number no sentence form places", n, None) for n in re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w])", rest)]
    return out


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    folder = os.path.realpath(a[0])
    study = os.path.realpath(a[a.index("--study") + 1]) if "--study" in a else os.path.dirname(os.path.dirname(folder))
    title, answer, table, names, text = read_report(folder)
    m = re.match(r"# (\S+) (\d{4}-\d{2}-\d{2}|\d{4}-W\d{2}): (daily|weekly) trading report", title)
    if not say(bool(m), f"the title names the study, the period and the kind ({title[:70]!r})"):
        return finish()
    name, label = m.group(1), m.group(2)
    say(name == os.path.basename(study), f"title: the report says it is of {name}, it sits in {os.path.basename(study)}: source")
    days = period_days(label)

    # 4. the hold-back line
    late = sorted(set(re.findall(r"\b(\d{4}-\d{2}-\d{2})(?:T[\d:]+)?\b", text)) - {d for d in days if d < LINE})
    late = [d for d in late if d >= LINE]
    for d in late:
        say(False, f"after the line: the report names {d}, on or after {LINE}; nothing dated there is read for the past")

    lines, broken = ledger(study)
    feed = os.path.join(study, "feed")
    feed_hours = None
    if os.path.isdir(feed):
        feed_hours = set()
        for p in glob.glob(os.path.join(feed, "prices_*.csv")):
            with open(p, newline="") as fh:
                for r in csv.DictReader(fh):
                    feed_hours.add(r["time"])
    mine, trades, problems = count(lines, days, feed_hours)

    # other counts that may explain a break: neighbouring periods, sibling studies, one trade more or less
    alt = {"period": [], "source": [], "one_trade": {}}
    if len(days) == 1:
        d0 = datetime.date.fromisoformat(days[0])
        near = [(d0 + datetime.timedelta(days=k)).isoformat() for k in (-1, 1, -2, 2, -3, 3, -7, 7)]
        alt["period"] = [(d, count(lines, [d])[0]) for d in near]
    else:
        mon = datetime.date.fromisoformat(days[0])
        for k in (-1, 1, -2, 2):
            ds = [(mon + datetime.timedelta(days=7 * k + i)).isoformat() for i in range(7)]
            alt["period"].append((datetime.date.fromisoformat(ds[0]).strftime("%G-W%V"), count(lines, ds)[0]))
    for sib in sorted(glob.glob(os.path.join(os.path.dirname(study), "*", "paper", "LEDGER.jsonl"))):
        sd = os.path.dirname(os.path.dirname(sib))
        if os.path.realpath(sd) != study:
            alt["source"].append((os.path.basename(sd), count(ledger(sd)[0], days)[0]))
    for (coin, when), ts in trades.items():
        for t in ts[:1]:
            for kind, sign in (("omission", -1), ("duplicate", 1)):
                money = {}
                for k, nm in (("gross", "gross (the market's move), total"), ("fees", "fees, total"), ("spread", "spread, total"),
                              ("slip", "stop slip, total"), ("net", "net, total")):
                    money[nm] = f"{cents(norm(mine[nm]) + sign * t[k]):.2f}"
                cnt = str(int(mine["trades settled"]) + sign)
                alt["one_trade"][f"{kind}: the {coin} trade decided {when} {'left out' if sign < 0 else 'counted twice'}"] = (cnt, money)

    # the trades the report lists, and those it lists that are not settled trades of this period in this ledger
    listed = {}
    for nm in names:
        mm = re.fullmatch(r"(\S+) (\d{4}-\d{2}-\d{2}T[\d:]+) net", nm)
        if mm:
            listed.setdefault((mm.group(1), mm.group(2)), 0)
            listed[(mm.group(1), mm.group(2))] += 1
    foreign = []
    for key in listed:
        if key not in trades:
            vals = {p: norm(table.get(f"{key[0]} {key[1]} {lab}", [""])[0]) for p, lab in
                    (("gross", "gross"), ("fees", "fees"), ("spread", "spread"), ("slip", "stop slip"), ("net", "net"))}
            if None not in vals.values():
                foreign.append(dict(vals, coin=key[0], when=key[1], stopped=vals["slip"] != 0,
                                    pct=norm(table.get(f"{key[0]} {key[1]} net percent", [""])[0])))

    # 1. the totals: every break is listed with the cause that explains the most of them, when it explains this one
    breaks = []
    for k, v in mine.items():
        said = table.get(k)
        if said is None:
            if not (k == "net a trade on average" and v is None):
                breaks.append((k, None, v))
            continue
        if not said or norm(said[0]) != norm(v):
            breaks.append((k, said[0] if said else "(nothing)", v))
    for k in [k for k in table if k.endswith("a trade on average")]:
        if k not in mine:
            breaks.append((k, table[k][0], "0"))
    pcts = [t["pct"] for ts in trades.values() for t in ts]
    cand = causes(mine, pcts, trades, foreign, alt)
    score = [sum(1 for k, said, v in breaks if said is not None and test(k, said)) for _, test in cand]
    best = cand[score.index(max(score))] if score and max(score) > 0 else None
    cause = best[0] if best else None
    if best:      # two kinds that explain every break alike: both are named, the owner decides (found on the held-back plants)
        ties = [c for c, n in zip(cand, score) if n == max(score) and c[0].split(":")[0] != best[0].split(":")[0]]
        if ties:
            stated = sum(1 for _, said, _ in breaks if said is not None)
            fit = "each fits every break" if max(score) == stated else f"each fits {max(score)} of the {stated} breaks"
            cause = " or ".join([best[0]] + [c[0] for c in ties[:2]]) + f" ({fit})"
            best = (cause, lambda k, said, fs=[best[1]] + [c[1] for c in ties[:2]]: any(f(k, said) for f in fs))
    for k, said, v in breaks:
        if said is None:
            say(False, f"'{k}': the report does not state it (the ledger counts {v})" + (f": {cause}" if cause else ""))
            continue
        why = cause if best and best[1](k, said) else explain(k, said, v, alt)
        if v == "0" and k.endswith("a trade on average"):
            say(False, f"'{k}': the report says {said}, the ledger has no settled trade: {why}")
        else:
            say(False, f"'{k}': the report says {said}, the ledger counts {v}: {why}")
    whole = f": {cause}" if cause else ""

    # 2. trade by trade
    elsewhere = cause if cause and cause.split(":")[0] in ("period", "source") else None      # (a tie names both)
    for key, n in listed.items():
        if key not in trades:
            kind = "after the line" if key[1][:10] >= LINE else (elsewhere or "a trade that is not a settled trade of this period in this ledger: source or period")
            say(False, f"trade {key[0]} {key[1]}: listed with net {table.get(key[0] + ' ' + key[1] + ' net', ['?'])[0]}, not in the ledger's period: {kind}")
            continue
        if n > len(trades[key]):
            say(False, f"trade {key[0]} {key[1]}: listed {n} times, settled once: duplicate")
        t = trades[key][0]
        for part, label_ in (("net", "net"), ("gross", "gross"), ("fees", "fees"), ("spread", "spread"), ("slip", "stop slip")):
            v = table.get(f"{key[0]} {key[1]} {label_}", [None])[0]
            if v is not None and norm(v) != t[part]:
                if elsewhere:
                    why = elsewhere
                elif norm(v) and t[part] and abs(norm(v) / t[part]) in (Decimal(10), Decimal("0.1")):
                    why = "comparability: another unit or trade size"
                elif part == "gross" and norm(v) in (t["gross"] - t["spread"], t["gross"] - t["fees"], t["gross"] - t["slip"]):
                    why = "identity: the trade's gross leaves out one of its costs (parts that do not add up)"
                else:
                    why = "arithmetic"
                say(False, f"trade {key[0]} {key[1]} {label_}: the report says {v}, the ledger gives {t[part]:.2f}: {why}")
        for part, label_ in (("gross", "gross"), ("fees", "fees"), ("spread", "spread"), ("slip", "stop slip")):
            v = table.get(f"{key[0]} {key[1]} {label_} percent", [None])[0]
            if v is None or norm(v) != t[part + "_pct"]:
                say(False, f"trade {key[0]} {key[1]} {label_} percent: the report says {v or '(nothing)'}, the ledger gives "
                    f"{t[part + '_pct']}: " + (elsewhere or ("omission" if v is None else "arithmetic")))
        v = table.get(f"{key[0]} {key[1]} net percent", [None])[0]
        if v is not None and norm(v) != t["pct"]:
            say(False, f"trade {key[0]} {key[1]} net percent: the report says {v}, the ledger gives {t['pct']}: "
                + (elsewhere or ("comparability: another unit" if norm(v) and abs(norm(v) / t["pct"]) in (Decimal(100), Decimal("0.01")) else "arithmetic")))
    if listed or len(days) == 1:
        for key in trades:
            if key not in listed:
                say(False, f"trade {key[0]} {key[1]}: settled in the period (net {trades[key][0]['net']:.2f} usd), not listed in the report: "
                    + (elsewhere or "omission"))

    # 3. the report's own sums
    def tv(k):
        return norm(table[k][0]) if k in table and table[k] else None
    g, fe, sp, sl, ne = (tv(k) for k in ("gross (the market's move), total", "fees, total", "spread, total", "stop slip, total", "net, total"))
    if None not in (g, fe, sp, sl, ne) and g - fe - sp - sl != ne:
        led = [norm(mine[nm]) for _, nm in MONEY]
        if cause and cause.startswith("comparability"):
            why = cause + " (each total rounded to the cent on its own)"
        elif ne != led[4] and [g, fe, sp, sl] == led[:4]:
            why = "arithmetic: the net is not the report's own parts, which match the ledger"
        elif ne == led[4]:
            why = "identity: a part does not fit the others (the net matches the ledger)"
        else:
            why = cause or "identity"
        say(False, f"the report's own sums: gross {g} - fees {fe} - spread {sp} - stop slip {sl} is {g - fe - sp - sl}, not its net {ne}: {why}")
    for key in listed:
        vals = [tv(f"{key[0]} {key[1]} {p}") for p in ("gross", "fees", "spread", "stop slip", "net")]
        if None not in vals and vals[0] - vals[1] - vals[2] - vals[3] != vals[4]:
            t = trades.get(key, [None])[0]
            why = ("arithmetic: the net is not the trade's own parts" if t and vals[4] != t["net"] and vals[0] == t["gross"]
                   else "identity: a part does not fit the others (parts that do not add up)")
            say(False, f"trade {key[0]} {key[1]}: gross {vals[0]} - fees {vals[1]} - spread {vals[2]} - stop slip {vals[3]} is not its net {vals[4]}: {why}")

    # 7. every number of the answer's sentences, read by what it says it is
    for what, said, counted in sentence_breaks(answer, mine, trades, lines, days):
        if counted is None:
            say(False, f"the answer: {what} {said!r}: the second count cannot tell what it is: arithmetic or a sentence out of form")
        else:
            say(False, f"the answer's sentence: '{what}' is {said}, the ledger counts {counted}: " + (cause or "arithmetic: a number under "
                "another name, or a wrong one"))

    # 5. every problem of the period is in the answer, each under its own name: an hour that was not processed and a drop missed in it are two
    said = answer.lower().split("\n")
    for kind, coin, when in problems:
        say(any(kind in x and when.lower() in x and coin.lower() in x for x in said), f"what went wrong: the ledger's {kind} {coin} {when} is not named in the report's answer{whole}")
    if broken and broken[0] <= max((d["n"] for d in lines if d.get("at", "")[:10] <= days[-1]), default=0):
        say("chain" in answer, f"what went wrong: the ledger's chain is broken at line {broken[0]} ({broken[1]}), and the answer does not say so")

    # 6. a week is the sum of its days
    if len(days) == 7:
        sums, have = {}, 0
        for d in days:
            df = os.path.join(os.path.dirname(folder), f"day_{d}")
            if not os.path.isfile(os.path.join(df, "REPORT.md")):
                continue
            have += 1
            dt_ = read_report(df)[2]
            for k in mine:
                if k in dt_ and not k.endswith("a trade on average") and k != "waiting at the end":
                    sums[k] = sums.get(k, Decimal(0)) + norm(dt_[k][0])
        if have == 7:
            for k, v in sums.items():
                if k in table:
                    say(norm(table[k][0]) == v, f"week = sum of its days: '{k}' is {table[k][0]} in the week, {v} over its seven daily reports")
    return finish()


def finish():
    print("all PASS" if not fails else f"{len(fails)} FAIL")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
