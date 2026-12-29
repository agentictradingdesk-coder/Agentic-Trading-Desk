"""What an order really costs: the bill, the price that ran away while you traded, and what you did not get."""
import bisect
from math import sqrt

from .chance import tail
from .what import middle, pair_of

SIZES = (0.5, 1, 2, 3, 5)


class Order:
    def __init__(self, r):
        self.t, self.name, self.side, self.fee, self.move, self.volume = r["t"], r["name"], r["side"], r["fee"] or 0.0, r["move"], r["volume"]
        self.wanted, self.got, self.decided = abs(r["wanted"]), abs(r["got"] or 0.0), r["decided"]
        self.wanted = max(self.wanted, self.got)
        self.done = self.got / self.wanted
        market = r["market"] or 0.0
        self.slip = self.side * ((r["price"] / self.decided - 1) * 100 - market) if self.got else None                      # what the market did anyway is not your cost
        self.missed = self.side * ((r["after"] / self.decided - 1) * 100 - market) * (1 - self.done) if r["after"] and self.done < 1 else 0.0
        self.worth = self.wanted * self.decided
        self.size = self.got / self.volume if self.volume else None
        self.x = self.move * sqrt(self.size) if self.move and self.size else None                                           # the price gives way with the square root of the size
        self.row = r


def with_prices(orders, prices):
    """what the orders do not say is taken from the prices of that name: the volume, the usual move, and the price at the end of the day"""
    by = {pair_of(n)[0]: rows for n, rows in prices.items()}
    for r in orders:
        rows = by.get(pair_of(r["name"])[0])
        if not rows or not r["t"]:
            continue
        k = bisect.bisect_right([x[0].date() for x in rows] if len(rows) < 60 else r.setdefault("days", days_of(by, r["name"], rows)), r["t"].date()) - 1
        if k < 0 or rows[k][0].date() != r["t"].date():
            continue
        r["after"] = r["after"] or rows[k][4]
        r["volume"] = r["volume"] or rows[k][5]
        if not r["move"] and k > 30:
            past = [x[4] for x in rows[max(0, k - 61):k]]
            r["move"] = 148.26 * middle([abs(b / a - 1) for a, b in zip(past, past[1:])])


_DAYS = {}


def days_of(by, name, rows):
    return _DAYS.setdefault(id(rows), [x[0].date() for x in rows])


def fees_in_percent(rows, use):
    """is the fee a percent or an amount of money? The size of it says so"""
    got = [r for r in rows if r["fee"] and r["got"] and r["price"]]
    if not got:
        return
    share = middle([100 * r["fee"] / (r["got"] * r["price"]) for r in got])
    if share < 0.0002 and middle([r["fee"] for r in got]) < 1.5:             # 0.01 for an order of 300,000 is no amount of money, it is a percent
        return
    for r in rows:
        if r["fee"] and r["got"]:
            r["fee"] = 100 * r["fee"] / (r["got"] * r["price"])


def line(points):
    """slip = a + b * x, where an order in a wild name says less. (a, b, how often luck gives such a b)"""
    n = len(points)
    if n < 100:
        return None
    keep = points
    for _ in range(6):                                                       # without what is far out, or one accident decides everything
        sxx, sx, s1 = sum(x * x for x, _, _ in keep), sum(u * x for x, u, _ in keep), sum(u * u for _, u, _ in keep)
        sy, sxy = sum(u * y for _, u, y in keep), sum(x * y for x, _, y in keep)
        d = s1 * sxx - sx * sx
        a, b = (sxx * sy - sx * sxy) / d, (s1 * sxy - sx * sy) / d
        off = [abs(y - a * u - b * x) for x, u, y in points]
        usual = middle(off) * 1.4826
        keep = [p for p, o in zip(points, off) if o < 4 * usual]
    left = sum((y - a * u - b * x) ** 2 for x, u, y in keep) / (len(keep) - 2)
    return a, b, tail(b / sqrt(left * s1 / d), len(keep) - 2)


def measure(rows, prices):
    if prices:
        with_prices(rows, prices)
    fees_in_percent(rows, None)
    orders = [Order(r) for r in rows]
    worth = sum(o.worth for o in orders)
    share = lambda f: sum(f(o) * o.worth for o in orders) / worth
    out = {"orders": orders, "worth": worth, "bill": share(lambda o: o.fee * o.done), "ran": share(lambda o: (o.slip or 0) * o.done), "missed": share(lambda o: o.missed),
           "partly": sum(o.done < 0.999 for o in orders), "each": {"bill": sum(o.fee * o.done for o in orders) / len(orders), "ran": sum((o.slip or 0) * o.done for o in orders) / len(orders), "missed": sum(o.missed for o in orders) / len(orders)}}
    out["all"] = out["bill"] + out["ran"] + out["missed"]
    out["each"]["all"] = sum(out["each"].values())
    fit = line([(o.x / o.move, 1 / o.move, o.slip / o.move) for o in orders if o.slip is not None and o.x])
    if fit:
        a, b, p = fit
        known = [o for o in orders if o.x]
        out["fit"] = {"a": a, "b": b, "p": p, "sizes": [(m, sum(a + b * o.x * sqrt(m) for o in known) / len(known) + out["each"]["bill"]) for m in SIZES]}
    return out
