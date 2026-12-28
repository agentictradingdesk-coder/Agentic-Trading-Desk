"""Makes a market of names that do not exist: python3 make_falls.py <folder> [names] [days] [seed]

We decide what comes after a fall, as a well-known study of real shares has found it (Savor 2012, https://repository.upenn.edu/handle/20.500.14332/34495):
when there was news about the company, it goes on falling a little. When there was none, somebody only had to sell, and it comes back.
In the next ten days: own numbers -2.5 percent, other own news -1.2, the whole industry 0, nothing known +3.5.
"""
import csv
import datetime
import json
import os
import random
import sys

NEXT = {"own numbers": -2.5, "other own news": -1.2, "whole industry": 0.0, "nothing known": 3.5}
INDUSTRY = "airlines banks chips drugs energy food homes insurers machines paper retail steel telecoms toys".split()
OWN = ["{N} earned {p} percent less than a year ago and lowers its forecast.", "Quarterly sales of {N} stay {q} percent below what was expected.", "{N} takes back its forecast for the year after a weak quarter.", "{N} reports a loss for the quarter, after a profit the year before."]
OTHER = ["The head of {N} leaves at once.", "A court orders {N} to pay {k} million.", "{N} calls back {k} thousand products.", "{N} sells new shares to pay its debts.", "The tax office searches the offices of {N}.", "The largest customer of {N} ends its contract."]
WHOLE = ["The government ends its help for {I} from next year.", "A rival abroad halves its prices, and all {I} are under pressure.", "A new law makes it much dearer to be in {I}.", "Brokers lower their view on all {I}."]
SMALL = ["", "", "", "{N} opens an office in Lisbon.", "{N} sponsors a sailing race.", "{N} says that it knows of no reason for the fall.", "A trade fair for {I} opens in Milan.", "{N} names a new head of its canteen.", "Nobody at {N} could say why the share fell."]


def make(folder, many=140, days=750, seed=3):
    luck = random.Random(seed)
    os.makedirs(folder, exist_ok=True)
    names = set()
    while len(names) < many:
        names.add("".join(luck.choice("BCDFGHKLMNPRST") + luck.choice("AEIOU") for _ in range(2)))
    names = sorted(names)
    lines = INDUSTRY[:max(3, many // 10)]
    industry = {n: lines[i % len(lines)] for i, n in enumerate(luck.sample(names, many))}
    date, day = [], datetime.date(2024, 1, 2)
    for _ in range(days):
        date.append(day.isoformat())
        day += datetime.timedelta(days=3 if day.weekday() == 4 else 1)
    push, news, truth = {n: [0.0] * (days + 11) for n in names}, [], []
    text = lambda pool, n: luck.choice(pool).format(N=n, I=industry[n], p=luck.randint(11, 60), q=luck.randint(6, 30), k=luck.randint(12, 400))        # noqa: E731

    def one(n, t, why, size):
        push[n][t] -= size
        for k in range(1, 11):
            push[n][t + k] += NEXT[why] / 10
        truth.append((date[t], n, why))
    busy = {n: set() for n in names}                                         # one fall at a time for each name
    for t in range(20, days):
        for n in names:
            if luck.random() < 0.0028 and not busy[n] & set(range(t - 12, t + 12)):
                why = luck.choices(("own numbers", "other own news", "nothing known"), (4, 3, 4))[0]
                one(n, t, why, luck.uniform(14, 24))
                busy[n].add(t)
                s = text({"own numbers": OWN, "other own news": OTHER, "nothing known": SMALL}[why], n)
                if s:
                    news.append((date[t], n if "A trade fair" not in s else industry[n], s))
        if luck.random() < 0.035:
            i = luck.choice(lines)
            mine = [n for n in names if industry[n] == i and not busy[n] & set(range(t - 12, t + 12))]
            if len(mine) > 5:
                news.append((date[t], i, text(WHOLE, mine[0])))
                for n in mine:
                    one(n, t, "whole industry", luck.uniform(9, 19))
                    busy[n].add(t)
    for _ in range(many * days // 90):                                       # and a lot that has nothing to do with anything
        n, t = luck.choice(names), luck.randrange(days)
        s = text(SMALL[3:5] + SMALL[7:8], n)
        news.append((date[t], n, s))
    price, rows = {n: luck.uniform(8, 200) for n in names}, []
    wild = {n: luck.uniform(1.0, 2.0) for n in names}
    for t in range(days):
        market = luck.gauss(0.02, 0.8)
        for n in names:
            if t:
                price[n] *= 1 + (market + luck.gauss(0, wild[n]) + push[n][t]) / 100
            rows.append((date[t], n, f"{price[n]:.2f}"))
    for file, head, lines_ in (("prices.csv", ("date", "name", "close"), rows), ("names.csv", ("name", "industry"), sorted(industry.items())), ("news.csv", ("date", "name", "text"), sorted(news))):
        with open(os.path.join(folder, file), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(head)
            w.writerows(lines_)
    with open(os.path.join(folder, "truth.json"), "w", encoding="utf-8") as fh:
        json.dump({f"{d} {n}": w for d, n, w in truth}, fh)
    return truth


def answer(falls, folder):
    """what a good agent answers: the reason we put in, with the words of the news"""
    with open(os.path.join(folder, "truth.json"), encoding="utf-8") as fh:
        truth = json.load(fh)
    with open(falls, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for r in rows:
        why = truth.get(f"{r['date']} {r['name']}", "nothing known")
        texts = r["news"].split(" | ")
        pool = {"own numbers": OWN, "other own news": OTHER, "whole industry": WHOLE}.get(why, [])
        ends = [p.split("}")[-1] for p in pool]
        out.append((r["nr"], why, next((t for t in texts if any(t.endswith(e) for e in ends)), "") if pool else ""))
    for file, cols in (("reasons.csv", 3), ("second.csv", 2)):
        with open(os.path.join(folder, file), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(("nr", "why", "quote")[:cols])
            w.writerows(o[:cols] for o in out)


if __name__ == "__main__":
    make(sys.argv[1], *map(int, sys.argv[2:5]))
