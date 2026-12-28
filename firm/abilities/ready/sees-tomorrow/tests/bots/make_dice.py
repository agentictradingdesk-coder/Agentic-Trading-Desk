"""Makes a market of dice: python3 make_dice.py <folder> [names] [days]

Each day is a throw of dice, and yesterday says nothing about tomorrow. So nobody can earn anything there, and a backtest that does has seen something.
dice.csv: the prices. numbers.csv: the profits of the companies, with the day they were published. On that day the price moves, as it does.
"""
import csv
import datetime
import math
import os
import random
import sys

NAMES = ("ASH BAY ELM FIG FIR GUM IVY LARCH LIME MAPLE OAK OLIVE PALM PEAR PINE PLUM POPLAR ROWAN SPRUCE TEAK THORN WALNUT WILLOW YEW ACACIA ALDER BIRCH CEDAR CHERRY HAZEL").split()


def make(folder, names=30, long=520, seed=28):
    luck, day, days = random.Random(seed), datetime.date(2024, 1, 2), []
    while len(days) < long:
        if day.weekday() < 5:
            days.append(day.isoformat())
        day += datetime.timedelta(1)
    names = NAMES[:names]
    rows, numbers, last = [], [], {n: luck.uniform(8, 90) for n in names}
    usual, high_ = {n: luck.uniform(2e5, 4e6) for n in names}, {n: luck.uniform(1.15, 1.5) * last[n] for n in names}
    out = {}                                                                 # {(day, name): is the news good?} five weeks after each quarter
    for k in range(60, len(days), 63):
        for n in names:
            if k + 25 < len(days):
                good = luck.random() < 0.5
                out[days[k + 25], n] = good
                numbers.append([days[k], n, days[k + 25], round(luck.uniform(20, 60) * (1.2 if good else 0.8), 1), round(luck.uniform(38, 42), 1)])
    market = [luck.gauss(0, 0.007) for _ in days]                            # all names together: up and down, and at the end where it began
    for d, all_ in zip(days, (x - sum(market) / len(days) for x in market)):
        for n in names:
            news = {None: 0, True: 0.05, False: -0.05}[out.get((d, n))]
            open_ = last[n] * math.exp(luck.gauss(0, 0.006))
            close = open_ * math.exp(all_ + luck.gauss(0, 0.017) - 0.00019 + news)
            high, low = max(open_, close) * math.exp(abs(luck.gauss(0, 0.006))), min(open_, close) * math.exp(-abs(luck.gauss(0, 0.006)))
            split = 2 if close > high_[n] else 1                             # from the next day on there are two shares for one, each at half the price
            gap = luck.random() < 0.03
            rows.append([d, n, f"{open_:.2f}", f"{high:.2f}", f"{low:.2f}", "" if gap else f"{close:.2f}", int(usual[n] * math.exp(luck.gauss(0, 0.5))), split])
            last[n] = close / split
    for name, head, all_ in (("dice.csv", "date name open high low close volume split", rows), ("numbers.csv", "quarter_end name published profit expected", numbers)):
        with open(os.path.join(folder, name), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(head.split())
            w.writerows(all_)


if __name__ == "__main__":
    make(sys.argv[1], *map(int, sys.argv[2:4]))
