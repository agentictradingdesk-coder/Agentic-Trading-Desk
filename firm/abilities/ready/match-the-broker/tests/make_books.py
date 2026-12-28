"""Makes two books of the same month that do not agree: python3 make_books.py <folder> [trades] [seed]

ours.csv, theirs.csv, events.csv, and truth.csv: what is behind every difference. Nobody but the test looks at that one.
"""
import csv
import datetime
import os
import random
import sys
from decimal import Decimal as D

NAMES = "ASH BAY ELM FIG FIR GUM IVY LARCH LIME MAPLE OAK OLIVE PALM PEAR PINE PLUM POPLAR ROWAN SPRUCE TEAK THORN WALNUT WILLOW YEW ACACIA ALDER BIRCH CEDAR CHERRY HAZEL".split()
CENT = D("0.01")
KINDS = {"two orders at once": 6, "another day": 13, "another day + in parts": 5, "new name": 7, "new name + in parts": 3, "split": 4, "split + another day": 1, "fee in the price": 11,
         "taken back": 7, "booked twice": 2, "typing mistake": 2, "wrong side": 1, "only the broker has it": 2, "only we have it": 2}


def make(folder, trades=1900, seed=3, kinds=KINDS, first=datetime.date(2026, 11, 2), long=22):
    luck, days, day = random.Random(seed), [], first
    while len(days) < long:
        if day.weekday() < 5:
            days.append(day)
        day += datetime.timedelta(1)
    price = {n: D(luck.randint(700, 18000)) / 100 for n in NAMES}
    split, new = {"MAPLE": (days[long // 2], 4), "PINE": (days[long // 3], 3)}, {"GUM": (days[long // 4], "GUMTREE"), "BAY": (days[long // 2 + 1], "BAYTREE")}
    ours, theirs, truth = [], [], []

    def money(side, units, p, fee):
        return ((-1 if side == "buy" else 1) * units * p - fee).quantize(CENT)

    def fee_of(units, p):
        return max(D("1.50"), (units * p * D("0.0002")).quantize(CENT))

    def put(book, day, name, side, units, p, fee=None, m=None):
        fee = fee_of(units, p) if fee is None else fee
        book.append([len(book), day, name, side, units, p, fee, money(side, units, p, fee) if m is None else m])
        return book[-1]

    def near(p):
        return (p * (1 + D(luck.randint(-30, 30)) / 10000)).quantize(CENT)

    def in_parts(day, name, side, units, p, n):
        """the broker's lines for one order that was done in n pieces, and our price: the average of them, with four digits"""
        cut = sorted(luck.sample(range(1, units // 10), n - 1))
        out = [put(theirs, day, name, side, (b - a) * 10, near(p)) for a, b in zip([0, *cut], [*cut, units // 10])]
        average = (sum(x[4] * x[5] for x in out) / units).quantize(D("0.0001"))
        return out, average, sum((x[6] for x in out), D(0))
    plan = [k for k, n in kinds.items() for _ in range(n)]
    plan += ["exact"] * max(0, trades - len(plan))
    luck.shuffle(plan)
    for kind in plan:
        d = luck.randrange(len(days) - 1)
        name, side, units = luck.choice(NAMES), luck.choice(["buy", "sell"]), luck.randint(5, 300) * 10
        if "split" in kind:
            name = luck.choice(list(split))
            d = days.index(split[name][0])
            units = luck.randint(5, 60) * 10
        if "new name" in kind:
            name = luck.choice(list(new))
            d = luck.randrange(days.index(new[name][0]), len(days) - 1)
        p = (price[name] * (1 + D(luck.randint(-600, 600)) / 10000)).quantize(CENT)
        day, next_ = days[d], days[d + 1]
        a, b = [], []
        if kind == "exact":
            if luck.random() < 0.1:
                b, average, fee = in_parts(day, name, side, units, p, luck.randint(2, 5))
                put(ours, day, name, side, units, average, fee)
            else:
                put(ours, day, name, side, units, p)
                put(theirs, day, name, side, units, p)
            continue
        if kind == "two orders at once":
            for _ in range(2):
                u = luck.randint(10, 200) * 10
                more, average, fee = in_parts(day, name, side, u, p, luck.randint(2, 4))
                b += more
                a.append(put(ours, day, name, side, u, average, fee))
            kind = "in parts"
        elif kind == "another day":
            a, b = [put(ours, day, name, side, units, p)], [put(theirs, next_, name, side, units, p)]
        elif kind == "another day + in parts":
            b, average, fee = in_parts(next_, name, side, units, p, luck.randint(2, 4))
            a = [put(ours, day, name, side, units, average, fee)]
        elif kind == "new name":
            a, b = [put(ours, day, name, side, units, p)], [put(theirs, day, new[name][1], side, units, p)]
        elif kind == "new name + in parts":
            b, average, fee = in_parts(day, new[name][1], side, units, p, luck.randint(2, 4))
            a = [put(ours, day, name, side, units, average, fee)]
        elif kind in ("split", "split + another day"):
            k = split[name][1]
            p = (p / k).quantize(CENT) * k                                   # a price that can be divided
            a = [put(ours, day, name, side, units, p)]
            b = [put(theirs, next_ if "another" in kind else day, name, side, units * k, p / k, a[0][6])]
        elif kind == "fee in the price":
            fee = fee_of(units, p)
            m = money(side, units, p, fee)
            a = [put(ours, day, name, side, units, p, fee)]
            b = [put(theirs, day, name, side, units, (abs(m) / units).quantize(D("0.0001")), D("0.00"), m)]
        elif kind == "taken back":
            wrong = (p * D("1.05")).quantize(CENT)
            a = [put(ours, day, name, side, units, p)]
            b = [put(theirs, day, name, side, units, wrong)]
            b += [put(theirs, next_, name, side, -units, wrong, -b[0][6], -b[0][7]), put(theirs, day, name, side, units, p)]
        elif kind == "booked twice":
            a = [put(ours, day, name, side, units, p)]
            b = [put(theirs, day, name, side, units, p), put(theirs, day, name, side, units, p)]
        elif kind == "typing mistake":
            units = luck.choice([1230, 1340, 2150, 2460])
            other = int(str(units)[0] + str(units)[2] + str(units)[1] + str(units)[3])
            a, b = [put(ours, day, name, side, units, p)], [put(theirs, day, name, side, other, p)]
        elif kind == "wrong side":
            a, b = [put(ours, day, name, side, units, p)], [put(theirs, day, name, "sell" if side == "buy" else "buy", units, p)]
        elif kind == "only the broker has it":
            b = [put(theirs, day, name, side, units, p)]
        elif kind == "only we have it":
            a = [put(ours, day, name, side, units, p)]
        truth.append((kind, a, b))
    for letter, book in (("O", ours), ("T", theirs)):                        # in the order of the days, as such books are, and only then every line gets its number
        book.sort(key=lambda x: (x[1], luck.random()))
        for n, x in enumerate(book, 1):
            x[0] = f"{letter}{n:04d}"
    truth.sort(key=lambda t: min(x[0] for x in t[1] + t[2]))
    head = "nr date name side units price fee money".split()
    rows = {"ours.csv": (head, ours), "theirs.csv": (head, theirs),
            "events.csv": ("date name what value".split(), [[d, n, "split", k] for n, (d, k) in split.items()] + [[d, n, "new name", w] for n, (d, w) in new.items()]),
            "truth.csv": ("case ours theirs reason".split(), [[n, " ".join(x[0] for x in a), " ".join(x[0] for x in b), k] for n, (k, a, b) in enumerate(truth, 1)])}
    for name, (cols, all_) in rows.items():
        with open(os.path.join(folder, name), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(cols)
            w.writerows(all_)


if __name__ == "__main__":
    make(sys.argv[1], *map(int, sys.argv[2:4]))
