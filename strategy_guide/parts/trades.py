"""Turns a rule into trades, the way they could really have been made.

The event is known at the close of a step. The trade begins at the next open (or the next close), never earlier. When a
stop loss and a target were both touched in one step, nobody can say which came first, so the worse one counts. When the
price opens beyond the stop, the trade ends at that open and not at the stop.
"""
import math
from array import array

NAN = float("nan")
TOO_LONG = 5   # steps between the event and the next price of this name; after that nobody could have got in "at the next open"


class Trade:
    __slots__ = ("name", "event", "start", "end", "price_in", "price_out", "why", "gross", "net", "unsure", "row", "row_out")

    def __init__(self, name, row, made):
        self.name, self.row = name, row
        self.event, self.start, self.end, self.price_in, self.price_out, self.why, self.gross, self.net, self.unsure, self.row_out = made


class Rule:
    """The numbers of RULE.toml that decide how a trade goes."""

    def __init__(self, page):
        leave, cost = page["leave"], page["cost"]
        self.page = page
        self.sell_first = page["trade"]["direction"].strip().lower().startswith("sell")
        self.at_open = "open" in page["enter"]["at"]
        self.steps = int(leave["after_steps"])
        self.stop, self.target = float(leave["stop_percent"]), float(leave["target_percent"])
        self.cost, self.borrow = 2 * float(cost["percent_per_side"]), float(cost.get("borrow_percent_a_year", 0))
        self.when_text = " and ".join(f"({t})" for t in (page[p]["if"].strip() for p in ("event", "when", "which")) if t)
        if page["trade"]["direction"].strip().lower() not in ("buy", "sell first"):
            raise ValueError('[trade] direction is "buy" or "sell first".')
        if page["enter"]["at"].strip().lower() not in ("next open", "next close"):
            raise ValueError('[enter] at is "next open" or "next close". The price of the event itself is gone when you know it.')
        if self.steps < 1:
            raise ValueError("[leave] after_steps must be at least 1.")
        if self.stop < 0 or self.target < 0 or self.stop >= 100 and not self.sell_first:
            raise ValueError("[leave] stop_percent and target_percent are distances from your price: 0 (none) or more, and a stop under 100.")


def play(rows, i, rule, closed_at=None):
    """One trade after an event in row i. None when it could not begin, or when its end is not in the data."""
    at, c = rows.at, rows.col["close"]
    e, n = i + 1, len(at)
    if e >= n or at[e] - at[i] > TOO_LONG:
        return None
    o, v = rows.col.get("open"), rows.col.get("volume")
    at_open = rule.at_open and o is not None and o[e] == o[e] and o[e] > 0
    if v is not None and v[e] == 0:
        return None   # nothing was traded in that step, so nobody got in
    price = o[e] if at_open else c[e]
    first, last = (e, e + rule.steps - 1) if at_open else (e + 1, e + rule.steps)
    ended = False
    if last >= n:
        if closed_at is None or closed_at - at[n - 1] <= TOO_LONG:
            return None   # still open when the data ends
        last, ended = n - 1, True   # this name disappeared: out at its last price
        if first > last:
            return None
    h, low = rows.col.get("high"), rows.col.get("low")
    side = -1.0 if rule.sell_first else 1.0
    stop = price * (1 - side * rule.stop / 100) if rule.stop else None
    goal = price * (1 + side * rule.target / 100) if rule.target else None
    out, k_out, why, unsure = c[last], last, "end" if ended else "time", False
    if stop is not None or goal is not None:
        for k in range(first, last + 1):
            op = o[k] if o is not None and o[k] == o[k] and not (k == e and at_open) else None
            worst = (low if side > 0 else h)[k] if h is not None and low is not None else c[k]
            best = (h if side > 0 else low)[k] if h is not None and low is not None else c[k]
            if worst != worst or best != best:
                worst = best = c[k]
            only_close = h is None or low is None
            if stop is not None and op is not None and side * (op - stop) <= 0:
                out, k_out, why = op, k, "stop"
                break
            if goal is not None and op is not None and side * (op - goal) >= 0:
                out, k_out, why = op, k, "target"
                break
            hit_stop, hit_goal = stop is not None and side * (worst - stop) <= 0, goal is not None and side * (best - goal) >= 0
            if hit_stop:
                out, k_out, why, unsure = c[k] if only_close else stop, k, "stop", hit_goal
                break
            if hit_goal:
                out, k_out, why = c[k] if only_close else goal, k, "target"
                break
    gross = side * 100.0 * (out / price - 1.0)
    return at[i], at[e], at[k_out], price, out, why, gross, gross - rule.cost, unsure, k_out


def every_outcome(prices, rule, only=None):
    """What the trade would have made after every single step of every name: {name: [net percent, or unknown]}."""
    days, end = rule.borrow / 365.0 * prices.gap() / 86400.0, len(prices.times) - 1
    out = {}
    for name, rows in prices.rows.items():
        line = array("d", [NAN]) * len(rows)
        for i in range(len(rows)):
            made = play(rows, i, rule, end)
            if made:
                line[i] = made[7] - days * (made[2] - made[1])
        out[name] = line
    return out


def make(prices, rule, true_rows, not_before=0):
    """The trades of a rule: one at a time in each name, oldest first."""
    days, end, found = rule.borrow / 365.0 * prices.gap() / 86400.0, len(prices.times) - 1, []
    for name, hits in true_rows.items():
        rows, free = prices.rows[name], -1
        for i in hits:
            if i < free or rows.at[i] < not_before:
                continue
            made = play(rows, i, rule, end)
            if made:
                t = Trade(name, i, made)
                t.net -= days * (t.end - t.start)
                found.append(t)
                free = t.row_out
    return sorted(found, key=lambda t: (t.event, t.name))


def middle(values):
    s = sorted(values)
    n = len(s)
    return NAN if not n else s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def share_of(values, part):
    """The value under which `part` of all of them lie (0.05 = the worst twentieth)."""
    s = sorted(values)
    if not s:
        return NAN
    x = part * (len(s) - 1)
    k = int(x)
    return s[k] + (x - k) * (s[min(k + 1, len(s) - 1)] - s[k])


def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else NAN


def summary(trades):
    nets = [t.net for t in trades]
    won, lost = [x for x in nets if x > 0], [x for x in nets if x <= 0]
    return {"trades": len(nets), "moments": len({t.event for t in trades}), "names": len({t.name for t in trades}),
            "average": mean(nets), "middle": middle(nets), "won_in_100": 100 * len(won) / len(nets) if nets else NAN,
            "average_won": mean(won), "average_lost": mean(lost), "worst": min(nets) if nets else NAN, "best": max(nets) if nets else NAN,
            "stopped": sum(t.why == "stop" for t in trades), "unsure": sum(t.unsure for t in trades), "ended": sum(t.why == "end" for t in trades)}


def moments(steps, hold):
    """How many separate times it happened: steps so close together that their trades overlap count once."""
    count, last = 0, None
    for k in sorted(set(steps)):
        if last is None or k - last >= hold:
            count, last = count + 1, k
    return count


def usual_error(trades, hold=1):
    return error_of([(t.event, t.net) for t in trades], hold)


def error_of(found, hold):
    """How far an average could be off by chance. `found` is a list of (step, result).

    Results of the same step move together, so they count as one. Trades whose time overlaps are partly the same trade, so
    the steps close to each other are added too, the closer the more (Newey and West, 1987).
    """
    by, n = {}, len(found)
    centre = sum(x for _, x in found) / n if n else NAN
    for k, x in found:
        by[k] = by.get(k, 0.0) + x - centre
    if len(by) < 3:
        return NAN
    alone = sum(x * x for x in by.values())
    together = alone + 2 * sum((1 - gap / hold) * sum(x * by[k + gap] for k, x in by.items() if k + gap in by) for gap in range(1, hold))
    return math.sqrt(max(alone, together) * len(by) / (len(by) - 1)) / n


def choose(trades, at_once, first):
    """The trades one could have taken with only so many open at the same time. `first` puts the trades of one step in order."""
    taken, open_until = [], []
    for t in sorted(trades, key=lambda t: (t.start, first(t))):
        open_until = [e for e in open_until if e >= t.start]
        if len(open_until) < at_once:
            taken.append(t)
            open_until.append(t.end)
    return taken


def day_by_day(prices, trades, rule):
    """What one unit in every trade gains or loses at each step, in percent of that unit (the costs fall on the first step)."""
    line, side = [0.0] * len(prices.times), -1.0 if rule.sell_first else 1.0
    a_step = rule.borrow / 365.0 * prices.gap() / 86400.0
    for t in trades:
        rows, before = prices.rows[t.name], t.price_in
        line[t.start] -= rule.cost
        for k in range(t.row + 1, t.row_out + 1):
            now = t.price_out if k == t.row_out else rows.col["close"][k]
            line[rows.at[k]] += side * 100.0 * (now - before) / t.price_in - (a_step if k > t.row + 1 else 0.0)
            before = now
    return line


def worst_fall(line):
    """The deepest fall from the highest point so far, in the same unit as the line."""
    total = top = deepest = 0.0
    for x in line:
        total += x
        top = max(top, total)
        deepest = max(deepest, top - total)
    return deepest
