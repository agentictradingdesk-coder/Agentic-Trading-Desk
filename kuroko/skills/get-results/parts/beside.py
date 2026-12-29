"""The trades beside the prices: what came after you had closed, and what had happened before you opened."""
import bisect
from datetime import timedelta

from .chance import level
from .what import middle, pair_of

BEST = 0.2                                                                  # nobody gets the best fifth of every day


class Prices:
    """the price of each name at any moment, and only what was known then: a bar counts when it is over"""

    def __init__(self, prices):
        self.by = {}
        for name, rows in prices.items():
            times = [r[0] for r in rows]
            step = middle([(b - a).total_seconds() for a, b in zip(times[:5000], times[1:5001])]) if len(times) > 2 else 86400
            self.by[name.upper()] = self.by[pair_of(name)[0]] = (times, [r[4] for r in rows], timedelta(seconds=step), [(r[3], r[2]) for r in rows] if any(r[2] and r[3] for r in rows) else None)

    def find(self, name):
        return self.by.get(name.upper()) or self.by.get(pair_of(name)[0])

    def at(self, s, t):
        times, close, step, _ = s
        k = bisect.bisect_right(times, t if step >= timedelta(days=1) else t - step) - 1
        return close[k] if k >= 0 and t - times[k] <= 5 * step + timedelta(days=4 if step >= timedelta(days=1) else 0) else None


    def range_at(self, s, t):
        """the lowest and the highest price of the bar in which t lies"""
        times, _, step, ends = s
        k = bisect.bisect_right(times, t) - 1
        return ends[k] if ends and k >= 0 and t - times[k] < step and ends[k][0] and ends[k][1] and ends[k][1] > ends[k][0] else None


def too_good(L, P):
    """does it always get the best price of the day? Only somebody who knows how the day ends can do that: [dict]"""
    got, at_middle, there = {"in": [], "out": []}, 0.0, 0
    for i, t in enumerate(L.ts):
        s, sd = P.find(t.name), t.side or 1
        if not s:
            continue
        both = []
        for word, when, price, turn in (("in", t.t_in, t.p_in, sd), ("out", t.t_out, t.p_out, -sd)):
            r = P.range_at(s, when) if when and price else None
            if r and r[0] * 0.999 <= price <= r[1] * 1.001:
                place = min(1.0, max(0.0, (price - r[0]) / (r[1] - r[0])))
                got[word].append((place if turn > 0 else 1 - place, L.block[i]))
                both.append(sum(r) / 2)
        if len(both) == 2 and t.size:
            there += 1
            at_middle += sd * (both[1] / both[0] - 1) * t.size - t.fee
    out = []
    for word, v in got.items():
        if len(v) >= 20:
            m, p = level([x - BEST for x, _ in v], [b for _, b in v])
            out.append({"word": word, "place": m + BEST, "trades": len(v), "p": p if m < 0 else 1.0})
    if not out:
        return []
    q = min(out, key=lambda q: q["p"])
    return [{"ask": "too_good", "net": L.net and sum(L.net), "p": min(1.0, q["p"] * len(out)), "weight": 1.0, "both_halves": True, "places": {o["word"]: o["place"] for o in out if o["p"] < 0.01}, "trades": there, "at_middle": at_middle if there > 0.9 * len(L.ts) else None}]


def beside(L, prices):
    """the questions that need prices: [dict], and what is known about each trade: the move just before it began"""
    P, n = Prices(prices), len(L.ts)
    L.run = [None] * n
    fit, rows, good = 0, [], too_good(L, P)
    winners = [h for h, x in zip(L.hold, L.net) if h and x > 0]
    usual = middle(winners) or L.usual_hold
    if not usual:
        return good, "" if good else "The trades have only one time each, so the prices do not help"
    for i, t in enumerate(L.ts):
        s = P.find(t.name)
        if not s or not t.t_in or not t.t_out or s[2].total_seconds() / 60 > max(1440, usual / 2):
            continue
        a, b = P.at(s, t.t_in), P.at(s, t.t_out)
        if not a or not b or t.p_in and abs(a / t.p_in - 1) > 0.05:
            continue
        fit += 1
        wait = timedelta(minutes=usual)
        before, later = P.at(s, t.t_in - wait), P.at(s, t.t_out + wait)
        if before:
            L.run[i] = (t.side or 1) * (a / before - 1)
        cut = P.at(s, t.t_in + wait) if L.hold[i] and L.hold[i] > usual * 1.05 else None
        size = t.size or 100.0
        rows.append((i, (t.side or 1) * (later / b - 1) * size if later else None, ((t.side or 1) * (cut / a - 1) * size - ((t.side or 1) * (b / a - 1) * size)) if cut else 0.0))
    if fit < 20:
        return good, "" if good else f"The prices fit only {fit} of {n:,} trades, so they are not used" if prices else ""
    out = good
    for ask, want in (("later_win", True), ("later_loss", False)):
        v = [(x, L.block[i]) for i, x, _ in rows if x is not None and (L.net[i] > 0) == want]
        if len(v) >= 10:
            m, p = level([x for x, _ in v], [b for _, b in v])
            half = len(v) // 2
            out.append({"ask": ask, "net": m * len(v), "trades": len(v), "p": p, "weight": 1.0, "minutes": usual, "both_halves": sum(x for x, _ in v[:half]) * sum(x for x, _ in v[half:]) > 0})
    v = [(x, L.block[i]) for i, _, x in rows]
    if sum(bool(x) for x, _ in v) >= 10:
        m, p = level([x for x, _ in v], [b for _, b in v])
        half = len(v) // 2
        out.append({"ask": "time_stop", "net": m * len(v), "trades": sum(bool(x) for x, _ in v), "p": p, "weight": 1.0, "minutes": usual, "both_halves": sum(x for x, _ in v[:half]) * sum(x for x, _ in v[half:]) > 0})
    return out, f"The prices fit {fit:,} of {n:,} trades"
