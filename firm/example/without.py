"""The same ideas in the same market, without a desk. What would they have brought?

nobody asks      every idea whose own test looks good gets money on the day it is written down, all of them the same, together at most all the money
only a test      the same, but only the ideas that passed the honest test, in which somebody else counts all tries

Each result stands there twice: as it is, and compared with holding all shares for the same money on the same days. In a year in which everything rises every idea
looks clever, so the second one is what the ideas themselves brought.
"""
from statistics import mean

from market import NAMES

MOST, SHARE, COST = 12, 15, 0.2                                                # as at the desk: 12 names for each idea, at most 15% of the money, and what a trade costs


def everybody(market):
    """what all shares together brought from one opening to the next, as a number that begins with 1"""
    out = [1.0]
    for k in range(1, len(market.days)):
        out.append(out[-1] * mean(market.open[n][k] / market.open[n][k - 1] for n in NAMES))
    return out


def year(market, tests, which, rules):
    """([the money in percent, day by day], what is left of it compared with all shares on the same days). rules = the program of try-a-rule"""
    first, last, all_ = market.first, len(market.days), everybody(market)
    ideas = {n: t for n, t in tests.items() if which(t)}
    made, better = [0.0] * (last - first), 0.0
    table = rules.Table([dict(zip(("date", "name", "open", "high", "low", "close", "volume"), r)) for r in market.rows(0, last - 1)])
    for n, t in ideas.items():
        rule = rules.Rule(t["rule"])
        for _, side, _, i, o, p, q in table.test(rule, rule.settings()[0], t["day"], last - 1):
            got = (1 if side == "long" else -1) * (q / p - 1) * 100 - COST
            part = min(SHARE, 100 / sum(x["day"] <= i for x in ideas.values())) / MOST / 100
            made[min(o, last - 1) - first] += part * got
            better += part * (got - (1 if side == "long" else -1) * (all_[o] / all_[i] - 1) * 100)
    return [sum(made[:k + 1]) for k in range(len(made))], better


def at_the_desk(market, desk):
    """the same two things for what the desk really traded with money: (day by day in percent, better than all shares on the same days)"""
    first, all_, at, open_ = market.first, everybody(market), {d: k for k, d in enumerate(market.date)}, {}
    made, better, money = [0.0] * (len(market.days) - first), 0.0, desk.page.money / 100
    for f in (f for f in desk.record.lines if f["what"] == "fill" and not desk.orders[f["order"]]["paper"]):
        o, k = desk.orders[f["order"]], at[f["day"]]
        sign, before = 1 if o["side"] == "buy" else -1, open_.pop((o["idea"], o["name"]), None)
        made[k - first] -= f["cost"] / money
        better -= f["cost"] / money
        if before is None:
            open_[o["idea"], o["name"]] = sign * f["units"], f["price"], k
            continue
        units, price, i = before
        made[k - first] += units * (f["price"] - price) / money
        better += units * (f["price"] - price * all_[k] / all_[i]) / money
    return [sum(made[:k + 1]) for k in range(len(made))], better


def both(market, tests, rules):
    return {"nobody asks": year(market, tests, lambda t: t["each"] > 0, rules), "only a test": year(market, tests, lambda t: t.get("verdict") == "yes", rules)}
