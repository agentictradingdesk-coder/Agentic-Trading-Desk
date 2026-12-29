"""The example files. Everything in them is made up, so the right answer is known: it was built in here.

  python3 make.py [folder]          writes all of them again, always the same
"""
import csv
import math
import os
import random
import sys
from datetime import date, datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))


def short(x, n=8):
    return f"{x:.{n}f}".rstrip("0").rstrip(".")


def save(path, head, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def workdays(first, n):
    out, d = [], first
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(1)
    return out


def tickers(rng, n, length=4):
    out = set()
    while len(out) < n:
        out.add("".join(rng.choice("BCDFGKLMNPRSTV") if k % 2 == 0 else rng.choice("AEIOU") for k in range(length)))
    return sorted(out)


# ---------------------------------------------------------------- 1. the list of trades of an exchange
def my_trades(folder, seed=3, n=760):
    """Built in: a fee for every trade, evenings that lose, bigger bets after a loss, losers that are kept too long"""
    r = random.Random(seed)
    price = {"BTC": 71000.0, "ETH": 2850.0, "SOL": 148.0, "XRP": 0.61, "DOGE": 0.162, "SUI": 3.4}
    rows, t, lost, true = [], datetime(2026, 6, 1), False, {"trades": n, "net": 0.0, "fees": 0.0, "evening": 0.0}
    for _ in range(n):
        while True:
            t += timedelta(minutes=r.expovariate(1 / 210))
            if t.hour < 7:
                t = t.replace(hour=7, minute=r.randrange(50))
            if t.weekday() != 5 or r.random() >= 0.6:
                break
        name, side = r.choices(list(price), (6, 4, 5, 3, 3, 2))[0], 1 if r.random() < 0.58 else -1
        for c in price:
            price[c] *= math.exp(r.gauss(0, 0.0035))
        evening = t.hour >= 20
        size = 1500 * math.exp(r.gauss(0, 0.25)) * (1.7 if lost and r.random() < 0.7 else 1)
        x = r.gauss(-0.0042 if evening else 0.0016, 0.0065)
        hold = math.exp(r.gauss(3.4, 0.7)) * (2.6 if x < 0 else 1)
        digits = {"BTC": 1, "ETH": 2, "SOL": 2, "XRP": 4, "DOGE": 5, "SUI": 4}[name]
        q, a, b = float(f"{size / price[name]:.3g}"), round(price[name], digits), round(price[name] * (1 + side * x), digits)
        end, won = t + timedelta(minutes=hold), side * (b - a) * q
        rows += [(t.replace(microsecond=0), name, side, q, a, 0), (end.replace(microsecond=0), name, -side, q, b, won)]
        fee = q * (a + b) * 0.0005
        true["net"], true["fees"], true["evening"] = true["net"] + won - fee, true["fees"] + fee, true["evening"] + (won - fee if evening else 0)
        lost, price[name], t = x < 0, price[name] * (1 + side * x), end
    rows.sort(key=lambda z: z[0], reverse=True)
    save(f"{folder}/my_trades/my_trades.csv", ["Date(UTC)", "Symbol", "Side", "Price", "Quantity", "Amount", "Fee", "Fee Coin", "Realized Profit", "Quote Asset"],
         [[f"{t:%Y-%m-%d %H:%M:%S}", nm + "USDT", "BUY" if s > 0 else "SELL", short(p), short(q), short(q * p), short(q * p * 0.0005), "USDT", short(g), "USDT"] for t, nm, s, q, p, g in rows])
    return true


# ---------------------------------------------------------------- 2. your own list, and the statement of the broker
def broker(folder, seed=11, n=700):
    """Built in: nine real mistakes. All the other differences are only written another way"""
    r = random.Random(seed)
    names, days = tickers(r, 24), workdays(date(2026, 10, 1), 42)
    price, ours, theirs, true = {k: r.uniform(20, 240) for k in names}, [], [], []
    fee = lambda q, p: round(1 + 0.0002 * q * p, 2)

    def line(book, d, name, s, q, p, f=None):
        book.append([d, name, s, q, round(p, 2), fee(q, p) if f is None else f])
    kinds = ["parts"] * 90 + ["later"] * 12 + ["hidden"] * 10 + ["back"] * 5 + ["typing"] * 2 + ["twice"] * 2 + ["side"] + ["missing"] * 2 + ["extra"] * 2
    special = dict(zip(r.sample(range(20, n - 20), len(kinds)), kinds))
    for k in range(n):
        d, name, s, q = days[k * len(days) // n], r.choice(names), r.choice((1, 1, -1)), r.randrange(2, 90) * 10
        price[name] *= math.exp(r.gauss(0, 0.012))
        p, kind = round(price[name], 2), special.get(k)
        a, b = [d, name, s, q, p], [d, name, s, q, p]
        if kind == "parts":
            cut = sorted(r.sample(range(1, q // 10), min(2, q // 10 - 1))) if q > 20 else []
            parts = [10 * (y - x) for x, y in zip([0] + cut, cut + [q // 10])]
            f, rest = fee(q, p), fee(q, p)
            line(ours, *a, f)
            for i, x in enumerate(parts):
                g = round(f * x / q, 2) if i < len(parts) - 1 else round(rest, 2)
                rest -= g
                line(theirs, d, name, s, x, p, g)
            continue
        if kind == "later":
            b[0] = days[min(len(days) - 1, days.index(d) + 1)]
        elif kind == "hidden":
            line(ours, d, name, s, q, round(p + s * fee(q, p) / q, 2), 0.0)
            line(theirs, *b, round(s * (round(p + s * fee(q, p) / q, 2) - p) * q, 2))
            continue
        elif kind == "back":
            line(ours, *a)
            line(theirs, *b)
            wrong = round(p * 1.01, 2)
            theirs += [[d, name, s, q, wrong, fee(q, wrong)], [d, name, s, -q, wrong, -fee(q, wrong)]]
            continue
        elif kind == "typing":
            q = r.choice([x for x in range(120, 900, 10) if x // 100 != x // 10 % 10])
            swapped = int(str(q)[1] + str(q)[0] + str(q)[2:])
            a[3], b[3] = swapped, q
        elif kind == "side":
            b[2] = -s
        if kind != "missing":
            line(ours, *a)
        if kind != "extra":
            line(theirs, *b)
        if kind == "twice":
            line(theirs, *b)
        if kind in ("typing", "twice", "side", "missing", "extra"):
            true.append(kind)
    word = {1: "BUY", -1: "SELL"}
    save(f"{folder}/broker_statement/my_list.csv", ["Date", "Name", "Buy/Sell", "Shares", "Price", "Fee"], [[f"{d:%Y-%m-%d}", nm, word[s].title(), q, f"{p:.2f}", f"{f:.2f}"] for d, nm, s, q, p, f in ours])
    save(f"{folder}/broker_statement/broker_statement.csv", ["Trade Date", "Symbol", "Side", "Quantity", "Price", "Commission", "Net Amount", "Currency"],
         [[f"{d:%m/%d/%Y}", nm, word[s], q, f"{p:.2f}", f"{f:.2f}", f"{-s * q * p - f:.2f}", "USD"] for d, nm, s, q, p, f in theirs])
    return {"mistakes": sorted(true)}


# ---------------------------------------------------------------- 3. orders
def orders(folder, seed=4, n=1500):
    """Built in: the price gives way with the square root of the size, and orders that stay open run away. The bill is the smallest part"""
    r = random.Random(seed)
    names = {k: (r.uniform(15, 260), r.uniform(1.1, 3.2), r.uniform(4e4, 9e5)) for k in tickers(r, 60)}
    days, rows, true, worth = workdays(date(2026, 1, 5), 230), [], [0.0, 0.0, 0.0], 0.0
    for k in range(n):
        name = r.choice(list(names))
        p0, move, usual = names[name]
        d, s, p = days[k * len(days) // n], r.choice((1, -1)), round(p0 * math.exp(r.gauss(0, 0.12)), 2)
        volume = int(usual * math.exp(r.gauss(0, 0.35)))
        want = max(10, round(volume * min(0.25, math.exp(r.gauss(-4.3, 1.1))) / 10) * 10)
        got = want if r.random() < 0.86 else round(want * r.uniform(0.1, 0.9) / 10) * 10
        slip = 0.04 + 0.62 * move * math.sqrt(got / volume) + r.gauss(0, 0.28 * move)
        run = r.gauss(0.05, 0.4) * move if got == want else r.gauss(0.75, 0.6) * move      # it ran away, that is why the rest was not filled
        paid, end = round(p * (1 + s * slip / 100), 4), round(p * (1 + s * run / 100), 2)
        rows.append([f"{d:%Y-%m-%d}", name, "Buy" if s > 0 else "Sell", want, got, f"{p:.2f}", f"{paid:.4f}" if got else "", f"{end:.2f}", volume, f"{move:.2f}", f"{0.0001 * got * paid:.2f}"])
        w = want * p
        worth += w
        true[0] += 0.01 * got * paid / w * w
        true[1] += s * (paid / p - 1) * 100 * got / want * w if got else 0
        true[2] += s * (end / p - 1) * 100 * (1 - got / want) * w
    save(f"{folder}/orders/orders.csv", ["Date", "Symbol", "Side", "Ordered", "Filled", "Arrival Price", "Avg Price", "Price After", "Day Volume", "Daily Volatility %", "Commission"], rows)
    return {"bill": true[0] / worth, "ran": true[1] / worth, "missed": true[2] / worth}


# ---------------------------------------------------------------- 4. positions, and their daily prices
FIRMS = {1: "Chips, Servers, Cooling, Copper, Power Lines, Memory, Data Centers, Cables, Networks, Lasers, Wafers, Turbines", 2: "Bank, Insurance, Loans, Savings, Credit Cards",
         0: "Shoes, Water, Bread, Toys, Ferries, Paper, Pills, Farms, Hotels, Coffee, Cinemas, Timber, Soap"}


def positions(folder, seed=6, length=320):
    """Built in: twelve firms hang on one thing (the boom in data centers), five on another (banks and money). The rest stand alone"""
    r = random.Random(seed)
    days, groups = workdays(date(2025, 8, 4), length), {f"{x} Inc": g for g, v in FIRMS.items() for x in v.split(", ")}
    names = list(groups)
    value = {k: round(r.uniform(9000, 31000) * (1.35 if groups[k] == 1 else 1), -1) for k in names}
    p, rows = {k: r.uniform(18, 210) for k in names}, []
    for d in days:
        everybody, one, two = r.gauss(0.0003, 0.006), (r.gauss(0, 0.004) if r.random() > 0.05 else -abs(r.gauss(0.035, 0.012))), (r.gauss(0, 0.004) if r.random() > 0.05 else -abs(r.gauss(0.03, 0.01)))
        for k in names:
            p[k] *= 1 + everybody + (one if groups[k] == 1 else two if groups[k] == 2 else 0) + r.gauss(0, 0.011)
        rows.append([f"{d:%Y-%m-%d}"] + [f"{p[k]:.2f}" for k in sorted(names)])
    save(f"{folder}/positions/daily_prices.csv", ["Date"] + sorted(names), rows)
    save(f"{folder}/positions/positions.csv", ["Company", "Shares", "Price", "Market Value"], [[k, round(value[k] / p[k]), f"{p[k]:.2f}", f"{round(value[k] / p[k]) * p[k]:.2f}"] for k in sorted(names, key=lambda k: -value[k])])
    return {"together": sorted(k for k in names if groups[k] == 1), "second": sorted(k for k in names if groups[k] == 2)}


# ---------------------------------------------------------------- 5. nothing but prices
def prices(folder, seed=8, n=40, length=950):
    """Built in: after a hard fall with much trading, the price comes back within a week"""
    r = random.Random(seed)
    names, days, rows = tickers(r, n), workdays(date(2023, 3, 1), length), []
    p, usual, push = {k: r.uniform(15, 220) for k in names}, {k: r.uniform(2e5, 5e6) for k in names}, {k: [] for k in names}
    for d in days:
        everybody = r.gauss(0.0002, 0.006)
        for k in names:
            x = everybody + r.gauss(0, 0.014) + (push[k].pop() if push[k] else 0.0)
            v = usual[k] * math.exp(r.gauss(0, 0.3))
            if r.random() < 0.012:
                x -= r.uniform(0.05, 0.11)
                v *= r.uniform(2.4, 5)
                push[k] = [r.gauss(0.0075, 0.004) for _ in range(5)]
            elif r.random() < 0.008:                                         # a hard fall in which nobody trades does not come back
                x -= r.uniform(0.05, 0.10)
            p[k] *= 1 + x
            rows.append([f"{d:%Y-%m-%d}", k, f"{p[k]:.2f}", int(v)])
    save(f"{folder}/prices/prices.csv", ["Date", "Symbol", "Close", "Volume"], rows)
    return {"comes back in percent": 5 * 0.75}


# ---------------------------------------------------------------- 6. prices and news
GOOD_FOR_NOTHING = ("{} opens a new office in Porto.", "{} sponsors a sailing race.", "{} names a new head of its canteen.", "{} takes part in a trade fair next week.", "{} shows a new logo.")
NUMBERS = ("{} earned {} percent less than a year ago and lowers its forecast.", "Quarterly sales of {} stay {} percent below what was expected.", "{} takes back its forecast for the year after a weak quarter.")
OTHER = ("A court orders {} to pay {} million.", "{} calls back {} thousand products.", "The head of {} leaves at once.")


def news(folder, seed=9, n=60, length=560):
    """Built in: a hard fall without a reason in the news comes back. After bad numbers it goes on"""
    r = random.Random(seed)
    names, days, rows, told = tickers(r, n), workdays(date(2024, 5, 6), length), [], []
    p, push, why = {k: r.uniform(15, 220) for k in names}, {k: [] for k in names}, {}
    for d in days:
        everybody = r.gauss(0.0002, 0.006)
        for k in names:
            x = everybody + r.gauss(0, 0.012) + (push[k].pop() if push[k] else 0.0)
            if not push[k] and r.random() < 0.009:
                x -= r.uniform(0.10, 0.17)
                kind = r.choices(("none", "numbers", "other"), (5, 4, 2))[0]
                push[k] = [r.gauss({"none": 0.0055, "numbers": -0.004, "other": 0.0}[kind], 0.002) for _ in range(10)]
                why[f"{d:%Y-%m-%d} {k}"] = {"none": "nothing in it", "numbers": "own numbers", "other": "other own news"}[kind]
                if kind != "none":
                    told.append([d, k, r.choice(NUMBERS if kind == "numbers" else OTHER).format(k, r.randrange(12, 60))])
                elif r.random() < 0.4:
                    told.append([d, k, r.choice(GOOD_FOR_NOTHING).format(k)])
            elif r.random() < 0.006:
                told.append([d, k, r.choice(GOOD_FOR_NOTHING).format(k)])
            p[k] *= 1 + x
            rows.append([f"{d:%Y-%m-%d}", k, f"{p[k]:.2f}"])
    save(f"{folder}/prices_and_news/prices.csv", ["Date", "Symbol", "Close"], rows)
    save(f"{folder}/prices_and_news/news.csv", ["Date", "Symbol", "Headline"], [[f"{d:%Y-%m-%d}", k, t] for d, k, t in told])
    return {"why": why}


# ---------------------------------------------------------------- 7. a backtest
def backtest(folder, seed=5, honest=False, name="backtest"):
    """Built in: it buys at the lowest and sells at the highest price of the day, because its program knew the whole day"""
    r = random.Random(seed)
    days, bars, rows = workdays(date(2023, 1, 2), 750), {}, []
    for k, p in {"ACME": 80.0, "BOLT": 35.0, "CORE": 140.0, "DYNA": 62.0}.items():
        bars[k] = []
        for d in days:
            path = [p * (1 + r.gauss(0, 0.004))]
            for _ in range(12):
                path.append(path[-1] * (1 + r.gauss(0.00002, 0.0045)))
            p = path[-1]
            bars[k].append((d, path[0], max(path), min(path), p, r.randrange(400000, 3000000)))
    save(f"{folder}/{name}/daily_prices.csv", ["Date", "Symbol", "Open", "High", "Low", "Close", "Volume"], [[f"{bars[k][i][0]:%Y-%m-%d}", k, *(f"{x:.2f}" for x in bars[k][i][1:5]), bars[k][i][5]] for i in range(len(days)) for k in bars])
    for k in bars:
        i = 20
        while True:
            i += 1 + int(r.expovariate(1 / 6))
            if i >= len(days) - 12:
                break
            hold = r.randrange(1, 8)
            a, b = bars[k][i], bars[k][i + hold]
            near = lambda: r.random() if honest else min(1, abs(r.gauss(0, 0.06)))
            way_in, way_out = round(a[3] + (a[2] - a[3]) * near(), 2), round(b[2] - (b[2] - b[3]) * near(), 2)
            q = round(10000 / way_in)
            rows.append((a[0], b[0], k, q, way_in, way_out))
            i += hold
    rows.sort()
    save(f"{folder}/{name}/backtest.csv", ["Entry Date", "Exit Date", "Symbol", "Type", "Shares", "Entry Price", "Exit Price", "Profit"], [[f"{a:%Y-%m-%d}", f"{b:%Y-%m-%d}", k, "Long", q, f"{i:.2f}", f"{o:.2f}", f"{(o - i) * q:.2f}"] for a, b, k, q, i, o in rows])
    return {"profit": sum((o - i) * q for _, _, _, q, i, o in rows)}


ALL = {"my_trades": my_trades, "broker_statement": broker, "orders": orders, "positions": positions, "prices": prices, "prices_and_news": news, "backtest": backtest}


def make(folder):
    """writes all of them. {name: what was built in}"""
    return {k: f(folder) for k, f in ALL.items()}


if __name__ == "__main__":
    to = sys.argv[1] if len(sys.argv) > 1 else HERE
    for k, v in make(to).items():
        print(k, str(v)[:160])
