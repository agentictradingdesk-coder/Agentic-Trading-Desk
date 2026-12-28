#!/usr/bin/env python3
"""The trading report: what the paper system did in a day or a week, from its ledger, every number traced to its line.

usage: python3 tools/report.py <study> --day YYYY-MM-DD --out <report folder> [--feed <folder>]
       python3 tools/report.py <study> --week YYYY-Www --out <report folder> [--feed <folder>]
why: book chapter 51
A trading desk's daily record (the blotter of SEC rule 17a-3: every trade itemised, every day) and its P&L, which product
control makes apart from the traders and the business approves before it is final. Here the record is the paper ledger
(tools/paper.py, work/<study>/paper/LEDGER.jsonl): the report reads only the ledger's lines written up to the end of the
period (so it says the same thing tomorrow) and the feed's prices (default <study>/feed) to check each trade's money.
A day is the lines whose 'at' falls on it (UTC): what the system did that day. The report holds:
  what went wrong, first: every missed drop, every trade never settled, every hour of the feed no step processed (a step
  skipped or refused), every hour missing from the feed, every trade whose recorded money the prices do not give, and any
  break in the ledger's chain;
  what the system did: sharp drops seen, decided (taken, not taken, each with its reason), missed, settled, stopped, still
  waiting at the end of the period; the money of the settled trades split into the market's move (gross), fees, spread
  and stop slip, which add to the net exactly, in dollars on the trade size and as a percent of a trade;
  the week by day (weekly report).
Every trade's parts come from the ledger alone (the decision's costs and the settlement's net in dollars):
  P (what the sale brings in) = (N + net + f N) / (1 - f);  fees = f N + f P;  spread = N h / (1 + h) + P h / (1 - h);
  stop slip = P s / ((1 - s)(1 - h)) when stopped, else 0;  gross = net + fees + spread + slip
(N the trade size, f the fee, h the half spread, s the slip, all as recorded on the decision), each rounded to the cent,
so the four parts add to the ledger's net to the cent. tools/reconcile.py counts the same totals again, with its own code.
It writes, in the report folder: REPORT.md (tools/check_report.py's form), results/run_001.csv (every number) and
results/run_001.cmd (this command, for tools/recount.py), and FACTS.csv: one row for every number in the answer, each a
quote of its ledger line, a count of ledger lines, or a sum of other rows (tools/check_facts.py rechecks every row).
Nothing here approves or publishes: that is the owner's (tools/publish_report.py).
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
import hashlib
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import measures  # noqa: E402
import paper  # noqa: E402
import team  # noqa: E402
import trade  # noqa: E402

LAB = os.path.realpath(team.ROOT)
CENT, P4 = Decimal("0.01"), Decimal("0.0001")
NOT_CHECKED = [
    "- the prices themselves: the report trusts the feed it was given, and paper fills every trade at the hour's price",
    "- what caused any move: the ledger records what the system did and the readings it saw, not why the market moved",
    "- anything after the last ledger line of the period: lines written later are not read",
]


def q2(x):
    return x.quantize(CENT, rounding=ROUND_HALF_UP)


def q4(x):
    return x.quantize(P4, rounding=ROUND_HALF_UP)


def s2(x):
    v = q2(x)
    return "0.00" if v == 0 else f"{v:.2f}"


def s4(x):
    v = q4(x)
    return "0.0000" if v == 0 else f"{v:.4f}"


def days_of(period):
    """(kind, label, [YYYY-MM-DD ...]) for --day or --week."""
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", period):
        dt.date.fromisoformat(period)
        return "day", period, [period]
    m = re.fullmatch(r"(\d{4})-W(\d{2})", period)
    if not m:
        sys.exit(f"REFUSED: {period!r} is neither a day (YYYY-MM-DD) nor a week (YYYY-Www)")
    mon = dt.date.fromisocalendar(int(m.group(1)), int(m.group(2)), 1)
    return "week", period, [(mon + dt.timedelta(days=i)).isoformat() for i in range(7)]


def runs_past(study, last_day):
    """True when the ledger holds a line written after last_day (its last line is enough: the ledger only moves forward)."""
    p = paper.ledger_path(study)
    if not os.path.isfile(p):
        return False
    with open(p, "rb") as f:
        f.seek(0, 2)
        f.seek(max(0, f.tell() - 4096))
        tail = [x for x in f.read().decode(errors="replace").splitlines() if x.strip()]
    try:
        return json.loads(tail[-1]).get("at", "")[:10] > last_day
    except (ValueError, IndexError):
        return False


def ledger_lines(study, last_day):
    """The ledger's raw lines (text, parsed) written up to the end of last_day, and the chain's problems among them."""
    raw = open(paper.ledger_path(study)).read().splitlines() if os.path.isfile(paper.ledger_path(study)) else []
    out, prev, chain = [], "start", []
    for i, text in enumerate(raw, 1):
        try:
            l = json.loads(text)
        except ValueError:
            chain.append(f"line {i} cannot be read")
            break
        if l.get("at", "")[:10] > last_day:
            break
        body = {k: v for k, v in l.items() if k != "sha"}
        if l.get("prev") != prev or l.get("n") != i or l.get("sha") != hashlib.sha256((prev + json.dumps(body, sort_keys=True)).encode()).hexdigest():
            chain.append(f"line {i}: the chain is broken (a line edited, removed or added out of turn)")
            break
        if l.get("type") == "void":
            chain.append(f"line {i}: void: {l.get('reason')}")
        prev = l["sha"]
        out.append((text, l))
    return out, chain


def parts(dec, st):
    """{gross, fees, spread, slip, net} in dollars (Decimal, to the cent) of one settled trade, from its decision's
    recorded costs and its settlement's net in dollars."""
    c = dec["costs"]
    f, h, s = Decimal(str(c["fee_pct"])) / 100, Decimal(str(c["half_spread_pct"])) / 100, Decimal(str(c["stop_slip_pct"])) / 100
    n, net = Decimal(str(c["trade_usd"])), Decimal(str(st["net_usd"]))
    p = (n + net + f * n) / (1 - f)
    fees = q2(f * n + f * p)
    spread = q2(n * h / (1 + h) + p * h / (1 - h))
    slip = q2(p * s / ((1 - s) * (1 - h))) if st.get("stopped") == "yes" else Decimal("0.00")
    return {"gross": net + fees + spread + slip, "fees": fees, "spread": spread, "slip": slip, "net": net}


def quote_of(text, keys):
    """The words of a ledger line that state the given keys, from its "n" on (unique in the ledger): a contiguous piece."""
    l = json.loads(text)
    ks = sorted(l)
    first = ks.index("n") if "n" in ks and ks.index("n") <= min(ks.index(k) for k in keys) else 0
    last = max(ks.index(k) for k in keys)
    piece = ", ".join(f"{json.dumps(k)}: {json.dumps(l[k], sort_keys=True)}" for k in ks[first:last + 1])
    assert piece in text, piece
    return piece


class Facts:
    """The facts table: one row for every number the answer states."""

    def __init__(self, source):
        self.rows, self.source = [], source

    def add(self, fact, value, unit, quote="", how="quote", limit="", source=None):
        rid = f"F{len(self.rows) + 1}"
        self.rows.append({"id": rid, "fact": fact, "value": value, "unit": unit, "source": source or self.source,
                          "quote": quote, "how": how, "does_not_show": limit})
        return rid

    def count(self, fact, value, regex, limit):
        return self.add(fact, str(value), "count", how=f"count {regex}", limit=limit)

    def total(self, fact, value, unit, ids, limit):
        if not ids:
            return self.add(fact, value, unit, how="= 0", limit=limit)
        return self.add(fact, value, unit, how="= " + " + ".join(ids), limit=limit)


def build(study, period, feed=None):
    kind, label, days = days_of(period)
    rel_study = os.path.relpath(os.path.realpath(study), LAB)
    lines, chain = ledger_lines(study, days[-1])
    start = next((l for _, l in lines if l.get("type") == "start"), None)
    trade_usd = None
    src = os.path.join(rel_study, "paper", "LEDGER.jsonl")
    F = Facts(src)
    in_p = [(t, l) for t, l in lines if l.get("at", "")[:10] in days]
    dayre = "(" + "|".join(re.escape(d) for d in days) + ")"
    at = f'"at": "{dayre}T'

    def cnt(kind_):
        return [(t, l) for t, l in in_p if l.get("type") == kind_]
    decides, missed, settles, unsettled, ticks = cnt("decide"), cnt("missed"), cnt("settle"), cnt("unsettled"), cnt("tick")
    taken = [(t, l) for t, l in decides if l.get("take") == "yes"]
    not_taken = [(t, l) for t, l in decides if l.get("take") != "yes"]
    stopped = [(t, l) for t, l in settles if l.get("stopped") == "yes"]
    closed_same = [(t, l) for t, l in settles + unsettled if l.get("when", "")[:10] in days]
    waiting = len(taken) - len(closed_same)
    decided_by = {(l["subject"], l["when"]): (t, l) for t, l in lines if l.get("type") == "decide"}

    # the feed: its hours, and each trade's money from the prices
    feed = feed or os.path.join(study, "feed")
    prices = measures.read_rows([feed], "prices") if os.path.isdir(feed) else []
    pidx = trade.price_index(prices)
    feed_hours = sorted({r["time"] for r in prices})
    first_tick = next((l["at"] for _, l in lines if l.get("type") == "tick"), None)
    last_seen = max((l["at"] for _, l in lines), default="")
    if runs_past(study, days[-1]):      # the system ran on after the period: every hour of it was due
        last_seen = max(last_seen, f"{days[-1]}T23:00:00")
    ticked = {l["at"] for _, l in lines if l.get("type") == "tick"}
    expected = []
    for d in days:
        for hh in range(24):
            t = f"{d}T{hh:02d}:00:00"
            if first_tick and first_tick <= t <= last_seen:
                expected.append(t)
    gaps_feed = [t for t in expected if feed_hours and t not in set(feed_hours)]
    not_processed = [t for t in expected if t not in ticked and t not in gaps_feed]

    wrong = []      # (text, facts ids)
    for t, l in missed:
        wrong.append((f"Missed: the sharp drop of {l['subject']} at {l['when']} was never decided (written {l['at']}: no step ran for its hour in time).", []))
    for t, l in unsettled:
        wrong.append((f"Never settled: the {l['subject']} trade decided at {l['when']} ({l.get('reason', '')}).", []))
    for h in not_processed:
        wrong.append((f"Hour not processed: {h} is in the feed, but no step of the system processed it (skipped or refused).", []))
    for h in gaps_feed:
        wrong.append((f"Feed gap: the feed has no prices for {h}.", []))
    for c in chain:
        wrong.append((f"The ledger's chain: {c}.", []))
    trades = []
    for t, l in settles:
        dt_, dl = decided_by.get((l["subject"], l["when"]), (None, None))
        if dl is None:
            wrong.append((f"The {l['subject']} trade settled at {l['at']} has no decision in the ledger.", []))
            continue
        trade_usd = trade_usd or l.get("trade_usd")
        pt = parts(dl, l)
        d = pidx.get(l["subject"], (None, {}))[1]
        p1, low1 = d.get(l["exit"], (None, None))
        if p1 is None or low1 is None:
            check = None
        else:
            net, _, hit = trade.fill(dl["entry_price"], dl["sigma"], p1, low1, dl["costs"])
            check = (round(100 * net, 4), "yes" if hit else "no")
        if check is not None and (Decimal(str(check[0])) != Decimal(str(l["net_pct"])) or check[1] != l["stopped"]):
            wrong.append((f"The {l['subject']} trade decided at {l['when']}: its recorded net does not follow from the feed's prices.", []))
        trades.append((t, l, dt_, dl, pt))

    # ---- the facts and the numbers
    rows = []         # (name, value, unit)

    def row(name, value, unit):
        rows.append((name, value, unit))
        return value
    n_usd = trade_usd if trade_usd is not None else (start or {}).get("trade_usd") or trade.settings()["trade_usd"]
    n_usd_s = str(int(n_usd)) if float(n_usd).is_integer() else str(n_usd)
    f_size = None
    if trades:
        tt, tl = trades[0][0], trades[0][1]
        f_size = F.add("the trade size the day's first settled trade was made at", n_usd_s, "usd", quote_of(tt, ["trade_usd"]),
                       limit="the size of that trade; every trade's own size is on its own line")
    row("trade size", n_usd_s, "usd")
    lim_lines = "lines written in the period, by the ledger's clock (UTC); not what the market did"
    fx = {}
    fx["ticks"] = F.count("hours processed in the period", len(ticks), at + r'[^"]*", "n": \d+, "prev": "[0-9a-f]+", "sha": "[0-9a-f]+", "type": "tick"\}', lim_lines)
    fx["decided"] = F.count("drops decided in the period", len(decides), at + r'.*"type": "decide"', lim_lines)
    fx["taken"] = F.count("drops taken", len(taken), at + r'.*"take": "yes", "type": "decide"', lim_lines)
    fx["not_taken"] = F.count("drops not taken", len(not_taken), at + r'.*"take": "no", "type": "decide"', lim_lines)
    fx["missed"] = F.count("drops missed", len(missed), at + r'.*"type": "missed"', lim_lines)
    fx["seen"] = F.add("sharp drops seen: decided and missed", str(len(decides) + len(missed)), "count", how=f"= {fx['decided']} + {fx['missed']}", limit=lim_lines)
    fx["settled"] = F.count("trades settled", len(settles), at + r'.*"type": "settle"', lim_lines)
    fx["stopped"] = F.count("trades settled at their stop", len(stopped), at + r'.*"stopped": "yes".*"type": "settle"', lim_lines)
    fx["unsettled"] = F.count("trades never settled", len(unsettled), at + r'.*"type": "unsettled"', lim_lines)
    fx["closed_same"] = F.count("trades decided and closed in the period", len(closed_same), at + r'.*"type": "(settle|unsettled)", "when": "' + dayre + "T", lim_lines)
    fx["waiting"] = F.add("trades taken in the period and still waiting for their exit at its end", str(waiting), "count",
                          how=f"= {fx['taken']} - {fx['closed_same']}", limit="decisions of the period only; a trade from the day before is counted on its own day")
    for k, name in (("ticks", "hours processed"), ("seen", "sharp drops seen"), ("decided", "drops decided"), ("taken", "taken"),
                    ("not_taken", "not taken"), ("missed", "missed"), ("settled", "trades settled"), ("stopped", "stopped"),
                    ("unsettled", "never settled"), ("waiting", "waiting at the end")):
        row(name, next(r["value"] for r in F.rows if r["id"] == fx[k]), "count")
    row("problems listed under what went wrong", str(len(wrong)), "count")

    # every trade's parts
    per = {"gross": [], "fees": [], "spread": [], "slip": [], "net": [], "pct": [], "gross_pct": [], "fees_pct": [], "spread_pct": [], "slip_pct": []}
    tot = {k: Decimal("0.00") for k in ("gross", "fees", "spread", "slip", "net")}
    trade_lines = []
    pct_sum = Decimal("0")
    for t, l, dt_, dl, pt in trades:
        who = f"{l['subject']} {l['when']}"
        ff = F.add(f"{who}: fee, percent a side", str(dl["costs"]["fee_pct"]), "pct", quote_of(dt_, ["costs"]), limit="as recorded on the decision")
        fh = F.add(f"{who}: half spread, percent", str(dl["costs"]["half_spread_pct"]), "pct", quote_of(dt_, ["costs"]), limit="as recorded on the decision")
        fs = F.add(f"{who}: stop slip, percent", str(dl["costs"]["stop_slip_pct"]), "pct", quote_of(dt_, ["costs"]), limit="as recorded on the decision")
        fn = F.add(f"{who}: trade size", str(dl["costs"]["trade_usd"]), "usd", quote_of(dt_, ["costs"]), limit="as recorded on the decision")
        fnet = F.add(f"{who}: net, dollars", s2(pt["net"]), "usd", quote_of(t, ["net_usd"]), limit="the ledger's net of this trade")
        fpct = F.add(f"{who}: net, percent of the trade", f"{Decimal(str(l['net_pct'])):.4f}", "pct", quote_of(t, ["net_pct"]), limit="the ledger's net of this trade")
        P = f"({fn} + {fnet} + {ff} / 100 * {fn}) / (1 - {ff} / 100)"
        ffee = F.add(f"{who}: fees, dollars", s2(pt["fees"]), "usd", how=f"= {ff} / 100 * {fn} + {ff} / 100 * {P}", limit="paper fees; a real venue's fee schedule is not modelled")
        fspr = F.add(f"{who}: spread, dollars", s2(pt["spread"]), "usd", how=f"= {fn} * {fh} / 100 / (1 + {fh} / 100) + {P} * {fh} / 100 / (1 - {fh} / 100)", limit="half the spread each way, as set")
        if l.get("stopped") == "yes":
            fsl = F.add(f"{who}: stop slip, dollars", s2(pt["slip"]), "usd", how=f"= {P} * {fs} / 100 / ((1 - {fs} / 100) * (1 - {fh} / 100))", limit="the slip as set; a real stop can slip more")
        else:
            fsl = F.add(f"{who}: stop slip, dollars (not stopped)", "0.00", "usd", how="= 0", limit="no stop, no slip")
        fgr = F.add(f"{who}: gross, the market's move, dollars", s2(pt["gross"]), "usd", how=f"= {fnet} + {ffee} + {fspr} + {fsl}", limit="the move from the decision's price to the exit, before costs")
        # each part also as a percent of the trade (the plan: every part in dollars and in percent); the gross percent is the
        # net's percent plus the costs', so the parts add up in percent as they do in dollars
        n_ = Decimal(str(dl["costs"]["trade_usd"]))
        pp = {k: q4(pt[k] / n_ * 100) for k in ("fees", "spread", "slip")}
        pp["gross"] = Decimal(str(l["net_pct"])) + pp["fees"] + pp["spread"] + pp["slip"]
        pt = dict(pt, pct=Decimal(str(l["net_pct"])), **{k + "_pct": v for k, v in pp.items()})
        fpf = F.add(f"{who}: fees, percent of the trade", s4(pp["fees"]), "pct", how=f"= {ffee} / {fn} * 100", limit="the dollars over the trade size")
        fps = F.add(f"{who}: spread, percent of the trade", s4(pp["spread"]), "pct", how=f"= {fspr} / {fn} * 100", limit="the dollars over the trade size")
        fpl = F.add(f"{who}: stop slip, percent of the trade", s4(pp["slip"]), "pct", how=f"= {fsl} / {fn} * 100", limit="the dollars over the trade size")
        fpg = F.add(f"{who}: gross, percent of the trade", s4(pp["gross"]), "pct", how=f"= {fpct} + {fpf} + {fps} + {fpl}", limit="the net's percent plus the costs'")
        for k, fid in (("gross", fgr), ("fees", ffee), ("spread", fspr), ("slip", fsl), ("net", fnet), ("pct", fpct),
                       ("gross_pct", fpg), ("fees_pct", fpf), ("spread_pct", fps), ("slip_pct", fpl)):
            per[k].append(fid)
        for k in tot:
            tot[k] += pt[k]
        pct_sum += Decimal(str(l["net_pct"]))
        trade_lines.append((l, dl, pt))
    lim_money = "paper money on the recorded trade size: fills at the hour's price, the costs as set"
    ftot = {k: F.total(f"total {k}, dollars", s2(tot[k]), "usd", per[k], lim_money) for k in tot}
    avg = q4(pct_sum / len(trades)) if trades else None
    favg = F.add("net a trade on average, percent", s4(avg), "pct", how=f"= ({' + '.join(per['pct'])}) / {len(trades)}", limit=lim_money) if trades else None
    avgp = {}
    for k, name in (("gross", "gross"), ("fees", "fees"), ("spread", "spread"), ("slip", "stop slip")):
        if trades:
            avgp[k] = q4(sum((pt[k + "_pct"] for _, _, pt in trade_lines), Decimal("0")) / len(trades))
            F.add(f"{name} a trade on average, percent", s4(avgp[k]), "pct", how=f"= ({' + '.join(per[k + '_pct'])}) / {len(trades)}", limit=lim_money)
    for k, name in (("gross", "gross (the market's move)"), ("fees", "fees"), ("spread", "spread"), ("slip", "stop slip"), ("net", "net")):
        row(f"{name}, total", s2(tot[k]), "usd")
    if trades:
        for k, name in (("gross", "gross"), ("fees", "fees"), ("spread", "spread"), ("slip", "stop slip")):
            row(f"{name} a trade on average", s4(avgp[k]), "pct")
        row("net a trade on average", s4(avg), "pct")

    # the decisions with their reasons
    dec_text = []
    for t, l in decides:
        m = re.match(r"forecast ([\d.]+); expected ([+-]?[\d.]+)% after costs; (.*)", l.get("reason", ""))
        who = f"{l['when']} {l['subject']}"
        if m:
            fc, ex = m.group(1), m.group(2).lstrip("+")
            F.add(f"{who}: forecast in the decision's reason", fc, "ratio", quote_of(t, ["reason"]), limit="the forecast the rule used; not the outcome")
            F.add(f"{who}: expected money after costs in the reason, percent", ex, "pct", quote_of(t, ["reason"]), limit="expected from earlier months; not the result")
            row(f"{who} forecast", fc, "ratio")
            row(f"{who} expected after costs", ex, "pct")
            dec_text.append(f"- {who}: {'taken' if l.get('take') == 'yes' else 'not taken'}; forecast {fc}, expected {ex}% after costs; readings {m.group(3)}.")
        else:
            dec_text.append(f"- {who}: {'taken' if l.get('take') == 'yes' else 'not taken'}; {l.get('reason', '')}.")
    tr_text = []
    for l, dl, pt in trade_lines:
        who = f"{l['subject']} {l['when']}"
        row(f"{who} net", s2(pt["net"]), "usd")
        row(f"{who} net percent", f"{Decimal(str(l['net_pct'])):.4f}", "pct")
        row(f"{who} gross", s2(pt["gross"]), "usd")
        row(f"{who} fees", s2(pt["fees"]), "usd")
        row(f"{who} spread", s2(pt["spread"]), "usd")
        row(f"{who} stop slip", s2(pt["slip"]), "usd")
        for k, name in (("gross", "gross"), ("fees", "fees"), ("spread", "spread"), ("slip", "stop slip")):
            row(f"{who} {name} percent", s4(pt[k + "_pct"]), "pct")
        tr_text.append(f"- {l['subject']} decided {l['when']}, out {l['exit']}, {'stopped' if l['stopped'] == 'yes' else 'not stopped'}: "
                       f"net {s2(pt['net'])} usd ({Decimal(str(l['net_pct'])):.4f}%) = gross {s2(pt['gross'])} ({s4(pt['gross_pct'])}%) "
                       f"- fees {s2(pt['fees'])} ({s4(pt['fees_pct'])}%) - spread {s2(pt['spread'])} ({s4(pt['spread_pct'])}%) "
                       f"- stop slip {s2(pt['slip'])} ({s4(pt['slip_pct'])}%).")

    # the week by day
    by_day = []
    if kind == "week":
        for d in days:
            dtr = [(l, pt) for l, dl, pt in trade_lines if l["at"][:10] == d]
            ids = [per["net"][i] for i, (l, dl, pt) in enumerate(trade_lines) if l["at"][:10] == d]
            nd = sum((pt["net"] for _, pt in dtr), Decimal("0.00"))
            fdn = F.count(f"{d}: trades settled", len(dtr), f'"at": "{re.escape(d)}T.*"type": "settle"', lim_lines)
            F.total(f"{d}: net, dollars", s2(nd), "usd", ids, lim_money)
            del fdn
            row(f"{d} trades settled", str(len(dtr)), "count")
            row(f"{d} net", s2(nd), "usd")
            by_day.append(f"- {d}: {len(dtr)} {'trade' if len(dtr) == 1 else 'trades'} settled, net {s2(nd)} usd.")

    # ---- the answer
    title = f"# {os.path.basename(rel_study)} {label}: {'daily' if kind == 'day' else 'weekly'} trading report"
    A = []
    if wrong:
        A.append("What went wrong, listed first:")
        A += ["- " + w for w, _ in wrong]
    else:
        A.append("What went wrong: nothing. Every hour of the feed was processed, no drop was missed, every trade due was "
                 "settled, the prices give every recorded net, and the ledger's chain holds.")
    A.append("")
    A.append(f"What the system did: {len(ticks)} hours processed; {len(decides) + len(missed)} sharp drops seen, "
             f"{len(decides)} decided ({len(taken)} taken, {len(not_taken)} not taken) and {len(missed)} missed; "
             f"{len(settles)} {'trade' if len(settles) == 1 else 'trades'} settled ({len(stopped)} stopped), {len(unsettled)} never settled, "
             f"{waiting} waiting at the end.")
    if trades:
        A.append(f"Money on trades of {n_usd_s} usd: gross {s2(tot['gross'])} usd, fees {s2(tot['fees'])} usd, spread "
                 f"{s2(tot['spread'])} usd, stop slip {s2(tot['slip'])} usd, net {s2(tot['net'])} usd. A trade on average: "
                 f"gross {s4(avgp['gross'])}%, fees {s4(avgp['fees'])}%, spread {s4(avgp['spread'])}%, stop slip {s4(avgp['slip'])}%, "
                 f"net {s4(avg)}%.")
    else:
        A.append("Money: no trade was settled, so there is no money to count.")
    if by_day:
        A += ["", "The week by day:"] + by_day
    if kind == "day":
        A += ["", "Decisions:"] + (dec_text or ["- none"])
        A += ["", "Trades settled:"] + (tr_text or ["- none"])
    answer = "\n".join(A)
    return {"title": title, "answer": answer, "rows": rows, "facts": F.rows, "label": label, "kind": kind,
            "trade_lines": trade_lines, "wrong": wrong, "rel_study": rel_study, "days": days, "last_line": lines[-1][1]["n"] if lines else 0}


def numbers_in(text):
    """The numbers a sentence states (dates and times, names with digits and list markers excepted)."""
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}(T\d\d:\d\d:\d\d)?\b|\b\d{4}-W\d{2}\b", " ", text)
    text = re.sub(r"(?m)^\s*\d+\.\s", " ", text)
    return [m.group(0) for m in re.finditer(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w])", text)]


def write(out, rep, cmd):
    os.makedirs(os.path.join(out, "results"), exist_ok=True)
    with open(os.path.join(out, "results", "run_001.cmd"), "w") as fh:
        fh.write(cmd + "\n")
    with open(os.path.join(out, "results", "run_001.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["name", "value", "unit"])
        w.writerows(rep["rows"])
    seen, table = set(), []
    for name, value, unit in rep["rows"]:
        table.append(f"| {name} | {value} | {unit} | results/run_001.csv | {cmd} |")
    with open(os.path.join(out, "REPORT.md"), "w") as fh:
        fh.write(rep["title"] + "\n\n## Answer\n\n" + rep["answer"] + "\n\n## Numbers and where each came from\n\n"
                 "| name | value | unit | file | how |\n|---|---|---|---|---|\n" + "\n".join(table) + "\n\n## What was not checked\n\n"
                 + "\n".join(NOT_CHECKED) + "\n")
    cols = ["id", "fact", "value", "unit", "source", "quote", "how", "does_not_show"]
    with open(os.path.join(out, "FACTS.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rep["facts"])
    del seen


def main():
    a = sys.argv[1:]
    if len(a) < 4 or "--out" not in a or not ("--day" in a or "--week" in a):
        sys.exit(__doc__)
    study = os.path.realpath(a[0])
    period = a[a.index("--day") + 1] if "--day" in a else a[a.index("--week") + 1]
    out = a[a.index("--out") + 1]
    feed = a[a.index("--feed") + 1] if "--feed" in a else None
    if not study.startswith(LAB + os.sep):
        sys.exit(f"REFUSED: the study {study} is not inside the project {LAB}")
    rep = build(study, period, feed)
    cmd = "python3 tools/report.py " + os.path.relpath(study, LAB) + (" --day " if "--day" in a else " --week ") + period + \
        " --out " + os.path.relpath(os.path.realpath(out), LAB) + (" --feed " + os.path.relpath(os.path.realpath(feed), LAB) if feed else "")
    write(out, rep, cmd)
    print(f"{rep['title'][2:]}: {len(rep['wrong'])} problems, {len(rep['trade_lines'])} trades settled; written to {out}")


if __name__ == "__main__":
    main()
