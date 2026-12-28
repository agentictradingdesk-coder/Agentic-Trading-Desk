"""What is in the price file, what is wrong with it, and which of the twelve questions it can answer at all."""
import math
import random

from . import prices as px
from .trades import NAN, Rule, every_outcome, middle, share_of
from .words import FEWEST, Reader

SPLITS = (2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 50)


def describe(p):
    """Everything that can be said about the file without looking at a single result."""
    rows, last, gap = p.count(), len(p.times) - 1, p.gap()
    found = {"rows": rows, "names": len(p.names), "steps": len(p.times), "step": p.step(), "first": p.when(0), "last": p.when(last),
             "years": round(p.years(), 2), "columns": p.columns, "unread": p.unread, "unread_examples": p.unread_examples, "twice": p.twice,
             "adjusted": "adjusted" in p.notes}
    found["ended_early"] = sorted(n for n, r in p.rows.items() if last - r.at[-1] > 5)
    found["came_later"] = sum(r.at[0] > 5 for r in p.rows.values())
    found["holes"] = sum(r.at[-1] - r.at[0] + 1 - len(r) for r in p.rows.values())
    found["short"] = sorted(n for n, r in p.rows.items() if len(r) < 60)
    found["weekend"] = gap < 86400 * 1.5 and any((t // 86400 + 4) % 7 in (0, 6) for t in p.times[:2000])
    wrong, still, no_trade, splits = 0, 0, 0, []
    for n, r in p.rows.items():
        c, o, h, low, v = (r.col.get(x) for x in ("close", "open", "high", "low", "volume"))
        if h is not None and low is not None:
            slack = 1.0005
            wrong += sum(1 for i, x in enumerate(c) if h[i] < low[i] or x > h[i] * slack or x * slack < low[i]
                         or (o is not None and (o[i] > h[i] * slack or o[i] * slack < low[i])))
        run = 0
        for a, b in zip(c, c[1:]):
            run = run + 1 if a == b else 0
            still += run == 5
        if v is not None:
            no_trade += sum(1 for x in v if x == 0)
        splits += [(n, p.when(r.at[i])) for i in looks_like_split(c, o)]
    found.update(wrong=wrong, still=still, no_trade=no_trade, splits=splits)
    return found


def looks_like_split(c, o):
    """Steps where the price opened at a simple part (or a multiple) of the last close, far outside of what it usually does."""
    out = []
    moves = [abs(math.log(b / a)) for a, b in zip(c, c[1:])]
    usual = middle([m for m in moves if m > 0]) if moves else 0
    for i in range(1, len(c)):
        now = o[i] if o is not None and o[i] == o[i] and o[i] > 0 else c[i]
        jump = c[i - 1] / now
        for n in SPLITS:
            for want in (n, 1 / n):
                if abs(math.log(jump / want)) < max(0.03, 2 * usual) and abs(math.log(jump)) > max(0.5, 12 * usual):
                    out.append(i)
                    break
            else:
                continue
            break
    return out


def words_about(d):
    """The same in sentences: what it is, and what a person has to look at. The second list is what stands in the way."""
    says, care = [], []
    says.append(f"{d['rows']:,} rows: {d['names']} name{'s' if d['names'] != 1 else ''}, one row for each {d['step']}, from {d['first']} to {d['last']} "
                f"({d['years']:.1f} years).")
    says.append(f"Columns that can be used: {', '.join(d['columns'])}.")
    if d["adjusted"]:
        says.append("The file has adjusted prices, so splits and dividends are taken out of open, high, low and close.")
    if d["splits"]:
        care.append(f"{len(d['splits'])} jumps look like a share split and not like a price move, for example {spell(d['splits'][:3])}. "
                    "Take adjusted prices, or leave these names out with --leave-out.")
    if d["wrong"]:
        care.append(f"In {d['wrong']} rows the high, the low and the close contradict each other.")
    if d["unread"]:
        care.append(f"{d['unread']} rows could not be read and were left out, for example: {d['unread_examples'][0]}")
    if d["twice"]:
        care.append(f"{d['twice']} rows were in the file twice (same name, same time); the last one counts.")
    if d["still"]:
        care.append(f"{d['still']} times a price did not move at all for five steps or more: often a sign that nobody traded or the data stood still.")
    if d["no_trade"]:
        care.append(f"In {d['no_trade']} rows the volume is 0: nobody could buy or sell there, so no trade starts there.")
    if d["holes"]:
        care.append(f"{d['holes']} steps are missing in the middle of the names.")
    if d["names"] >= 20 and not d["ended_early"]:
        care.append("Not one of the names disappears before the end. In real life some do. If the list was made from the names that exist today, "
                    "every result will look better than it was. Ask where the list comes from.")
    elif d["ended_early"]:
        says.append(f"{len(d['ended_early'])} names end before the last day, so the names that disappeared are in it. That is good.")
    return says, care


def spell(pairs):
    return ", ".join(f"{n} on {when}" for n, when in pairs)


def smallest(p, hold, separate, outcomes=None):
    """The smallest average result of a trade that can be told from luck, for a number of separate times it happens.

    Two sizes: after ordinary steps, and after the largest moves (wild times stay wild, so there is more luck in them).
    2.5 errors: then a real effect is seen in 8 of 10 cases, and nothing is taken for something in 1 of 20.
    """
    if outcomes is None:
        outcomes = every_outcome(p, Rule({"trade": {"direction": "buy"}, "event": {"if": ""}, "when": {"if": ""}, "which": {"if": ""},
                                          "enter": {"at": "next open"}, "cost": {"percent_per_side": 0},
                                          "leave": {"after_steps": hold, "stop_percent": 0, "target_percent": 0}}))
    moves = Reader(p).true_rows("abs(change(1)) >= 0")
    size = {n: [abs(b / a - 1) for a, b in zip(r.col["close"], r.col["close"][1:])] for n, r in p.rows.items()}
    every = [x for v in size.values() for x in v]
    line = share_of(every if len(every) < 200_000 else random.Random(1).sample(every, 200_000), 0.98)
    all_of_them, wild = [], []
    for n, v in outcomes.items():
        for i in moves[n]:
            if v[i] == v[i]:
                all_of_them.append(v[i])
                if i and size[n][i - 1] >= line:
                    wild.append(v[i])
    return [(k, 2.5 * scatter(all_of_them) / math.sqrt(k), 2.5 * scatter(wild) / math.sqrt(k)) for k in separate]


def scatter(v):
    if len(v) < 30:
        return NAN
    m = sum(v) / len(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def can(p, d, hold, closed_steps):
    """For each of the twelve questions: yes, partly or no, and what is missing. Uses the open part only."""
    has, names, steps = set(p.columns), len(p.names), len(p.times)
    windows, windows_closed = steps // max(1, hold), closed_steps // max(1, hold)
    out, bars, cost_hint = {}, {"high", "low"} <= has, None
    out[1] = ("yes", "price and volume are there") if "volume" in has else ("partly", "only events of the price, there is no volume")
    if not bars:
        out[1] = ("partly", out[1][1] + ", and nothing about what happened inside a step (no high and low)")
    out[2] = ("no", "no price file knows a reason. You give it, and the file can only speak against it")
    calm = market_kinds(p)
    if names < FEWEST:
        out[3] = ("partly", f"{names} name{'s' if names > 1 else ''}: the market around it is not in the file, only its own calm and wild times")
    elif calm["rising"] < 20 or calm["rising"] > 80:
        out[3] = ("partly", f"the market rose in {calm['rising']:.0f} of 100 steps, so the file hardly knows the other kind of market")
    elif d["years"] < 2:
        out[3] = ("partly", f"only {d['years']:.1f} years: one kind of market can fill all of it")
    else:
        out[3] = ("yes", f"{names} names over {d['years']:.1f} years, the market rose in {calm['rising']:.0f} of 100 steps")
    if names < 20:
        out[4] = ("partly" if names > 1 else "no", f"{names} name{'s are too few to compare' if names > 1 else ' leaves nothing to choose'}")
    elif "volume" not in has:
        out[4] = ("partly", "no volume, so nobody can say which of them you could really trade")
    else:
        out[4] = ("yes", f"{names} names with volume")
    out[5] = ("yes", "high and low show the best and the worst point of every step") if bars else ("partly", "only closing prices: the worst point in between stays hidden")
    out[6] = ("yes", "the open after the event is there") if "open" in has else ("partly", "no open, so the first price you can have is the next close")
    out[7] = ("yes", "high and low show when a stop loss was touched") if bars else ("partly", "a stop loss can only be tried at closing prices")
    if bars and "volume" in has:
        cost_hint = gap_between(p)
    out[8] = ("partly", "a price file has no costs in it. You bring the fee, " + (f"and the gap between buyers and sellers is roughly {cost_hint:.2f} percent here (a guess from high and low)"
                                                                                  if cost_hint and cost_hint == cost_hint else "and what the gap between buyers and sellers costs"))
    out[9] = ("yes", "the falls in between can be counted") if windows >= 40 else ("partly", f"only {windows} separate stretches of your holding time: too few for the bad ones")
    sizes = smallest(p, hold, (25, 50, 100, 200))
    fits = [s for s in sizes if s[0] <= windows]
    if windows < 20:
        out[10] = ("no", f"your holding time fits only {windows} times into the open part. 20 separate times are the least")
    else:
        k, small, wild = fits[-1] if fits else (20, *[2.5 * x / math.sqrt(20) for x in (sizes[0][1] * 2, sizes[0][2] * 2)])
        out[10] = ("yes" if windows >= 50 else "partly", f"if it happens {k} separate times, an average of {small:.1f} percent for each trade can be told from luck ({wild:.1f} after wild steps)")
    if windows_closed >= 20:
        out[11] = ("yes", f"the closed part has room for {windows_closed} separate times")
    else:
        out[11] = ("partly" if windows_closed >= 10 else "no", f"the closed part has room for only {windows_closed} separate times, 10 are the least and 20 are better")
    out[12] = ("yes", "the bad stretches of the past give the line") if windows >= 40 else ("partly", "few bad stretches to learn from")
    return out, sizes


def market_kinds(p):
    """In how many of 100 steps the average of all names stood higher than 50 steps before."""
    if len(p.names) < FEWEST:
        return {"rising": NAN}
    value = Reader(p).value_of("market(change(50))")
    by = {}
    for n, r in p.rows.items():
        for k, x in zip(r.at, value[n]):
            by[k] = x
    seen = [x for x in by.values() if x == x]
    return {"rising": 100 * sum(x > 0 for x in seen) / len(seen) if seen else NAN}


def gap_between(p):
    """A rough guess of the gap between buyers and sellers, from highs and lows only (Corwin and Schultz, 2012), in percent."""
    guesses, k = [], 3 - 2 * math.sqrt(2)
    for r in list(p.rows.values())[:300]:
        h, low, one = r.col["high"], r.col["low"], []
        for i in range(1, len(r)):
            if min(low[i], low[i - 1]) > 0 and h[i] > 0 and h[i - 1] > 0:
                b = math.log(h[i] / low[i]) ** 2 + math.log(h[i - 1] / low[i - 1]) ** 2
                g = math.log(max(h[i], h[i - 1]) / min(low[i], low[i - 1])) ** 2
                a = (math.sqrt(2 * b) - math.sqrt(b)) / k - math.sqrt(g / k)
                one.append(max(0.0, 2 * (math.exp(a) - 1) / (1 + math.exp(a))))
        if one:
            guesses.append(100 * sum(one) / len(one))
    return middle(guesses) if guesses else NAN


def suggest_closed(p, share=0.30):
    """The date from which the last part of the steps stays closed."""
    k = int(len(p.times) * (1 - share))
    return k, p.when(k)


def step_of(p, date):
    """The first step on or after a date."""
    t = px.seconds_of(date)
    return next((k for k, x in enumerate(p.times) if x >= t), len(p.times))
