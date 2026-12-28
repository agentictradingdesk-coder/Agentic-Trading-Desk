#!/usr/bin/env python3
"""Which questions can our prices answer at all, and how long would we have to wait for the others?

needs: bitcoin, shares
takes: 2 s
came out: whether Bitcoin rises after a halving, we shall know in 2,984 years: there were 2, and it takes 748. Whether shares rise after a public holiday can be known tonight, because it takes 22 cases and there are 45
On every card stands the smallest effect that would still be worth something. The number of cases it takes comes from how much the results scatter. The line is the one from chapter 41:
luck does it in 5 of 100, and a true effect is noticed nine times out of ten.
"""
import datetime
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

LINE = (1.644854 + 1.281552) ** 2
MOON, FIRST_MOON = 29.530588861, datetime.datetime(2000, 1, 21, 4, 40)


def show(question, effect, cases, scatter, usual, a_year):
    takes = math.ceil(LINE * (scatter / effect) ** 2)
    wait = "it can be known now" if len(cases) >= takes else "it never happened" if not cases else f"{(takes - len(cases)) / a_year:,.1f} more years"
    print(f"{question:<58}{effect:6.1f}{len(cases):8,}{takes:8,}{scatter:9.2f}{f'{statistics.mean(cases):.2f}' if cases else '-':>11}{usual:9.2f}   {wait}")


def bitcoin():
    day, price = prices.daily("BTC")
    dates = [datetime.date(1970, 1, 1) + datetime.timedelta(int(d)) for d in day]
    place, n = {d: i for i, d in enumerate(dates)}, len(price)
    change = [None] + [100 * (b / a - 1) for a, b in zip(price, price[1:])]
    scatter, usual, years = statistics.pstdev(change[1:]), statistics.mean(change[1:]), (dates[-1] - dates[0]).days / 365.25

    def half_year(i):
        return 100 * (price[i + 182] / price[i] - 1)

    halves = [half_year(i) for i in range(0, n - 182, 182)]
    show("Bitcoin in the half year after its halving", 10, [half_year(place[datetime.date(*d)]) for d in ((2020, 5, 11), (2024, 4, 20))], statistics.stdev(halves), statistics.mean(half_year(i) for i in range(n - 182)), 1 / 4)
    moons = {(FIRST_MOON + datetime.timedelta(days=MOON * k)).date() for k in range(340)}
    show("Bitcoin on the day after a full moon", 0.5, [change[place[d] + 1] for d in sorted(moons) if d in place and place[d] + 1 < n], scatter, usual, 365.25 / MOON)
    show("Bitcoin on Mondays", 0.5, [c for d, c in zip(dates[1:], change[1:]) if d.weekday() == 0], scatter, usual, 52.18)
    for row in (5, 7, 10):
        after = [change[i + 1] for i in range(row, n - 1) if max(change[i - row + 1:i + 1]) < 0 and (i == row or change[i - row] >= 0)]
        show(f"Bitcoin on the day after {row} falling days", 1, after, scatter, usual, len(after) / years)
    for fall in (10, 7, 5):
        after = [change[i + 1] for i in range(1, n - 1) if change[i] < -fall]
        show(f"Bitcoin on the day after a fall of more than {fall} in 100", 1, after, statistics.stdev(after), usual, len(after) / years)


def shares():
    lines = {name: dict(rows) for name, rows in prices.share_closes().items()}
    days = sorted({d for own in lines.values() for d in own})
    moved = {b: {name: 100 * (own[b] / own[a] - 1) for name, own in lines.items() if a in own and b in own and abs(own[b] / own[a] - 1) < 0.6} for a, b in zip(days, days[1:])}     # more than 60 in a night: the file is wrong
    market = {d: statistics.mean(own.values()) for d, own in moved.items()}
    scatter, usual = statistics.pstdev(market.values()), statistics.mean(market.values())
    dates = [datetime.date.fromisoformat(d) for d in days]
    years = (dates[-1] - dates[0]).days / 365.25
    after = [i for i in range(1, len(days)) if (dates[i] - dates[i - 1]).days > (3 if dates[i - 1].weekday() == 4 else 1)]
    show("the companies on the first day after a public holiday", 0.5, [market[days[i]] for i in after], scatter, usual, len(after) / years)
    show("the companies on the last day before a public holiday", 0.5, [market[days[i - 1]] for i in after], scatter, usual, len(after) / years)

    def grown(year, january):
        return 100 * (math.prod(1 + market[d] / 100 for d in days[1:] if d[:4] == year and (d[5:7] == "01") == january) - 1)

    good = {y: (grown(y, True), grown(y, False)) for y in ("2014", "2015", "2016", "2017")}
    show("the companies in the eleven months after a January", 5, [rest for _, rest in good.values()], scatter * math.sqrt(231), statistics.mean(rest for _, rest in good.values()), 1)
    print("   January and the rest of the year, in 100: " + "; ".join(f"{y} {a:+.1f}, {b:+.1f}" for y, (a, b) in good.items()))
    for further in (5, 10):
        cases = []
        for today, tomorrow in zip(days[1:], days[2:]):
            fell = [name for name, change in moved[today].items() if change - market[today] < -further and name in moved[tomorrow]]
            if fell:
                cases.append(statistics.mean(moved[tomorrow][name] for name in fell) - market[tomorrow])
        show(f"companies that fell {further} further than the others, next day", 0.5, cases, statistics.stdev(cases), 0, len(cases) / years)


if __name__ == "__main__":
    print(f"{'the question':<58}effect   there   takes  scatter  on average    usual   when we can know it")
    bitcoin()
    shares()
