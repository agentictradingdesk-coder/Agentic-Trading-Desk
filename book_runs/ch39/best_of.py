#!/usr/bin/env python3
"""Every rule here is a list of coin tosses. How good is the best of ten thousand, and what does it do a year later?

needs: shares, bitcoin
takes: 7 s
came out: the best of 10,000 useless rules is right on 59.9 of 100 days of the year in which it was chosen, and earns 192 in 100. In the next year it is right on 49.3
A rule says "up" or "down" for every day, by lot. The best one is chosen on one year and has to show itself in the next. Bitcoin: six pairs of years from August 2017. The average of
the 505 companies: four pairs of years from February 2013. No costs.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

dice = np.random.default_rng(33)


def play(name, change, year, starts):
    print(f"{name}, {len(change):,} days\n{'':12}the year in which it was chosen      the next year")
    print(f"{'best of':>10}{'right in 100':>16}{'money':>12}{'right in 100':>22}{'money':>9}{'above zero in':>17}")
    for rules in (1, 10, 100, 1000, 10000):
        found = []
        for start in starts:
            this, next_ = change[start:start + year], change[start + year:start + 2 * year]
            for _ in range(200 if rules < 1000 else 30 if rules < 10000 else 4):
                says = np.where(dice.random((rules, 2 * year)) < 0.5, 1, -1)
                right = ((says[:, :year] > 0) == (this > 0)).mean(axis=1)
                best = says[right.argmax()]
                money = (best[year:] * next_).sum()
                found.append((100 * right.max(), (best[:year] * this).sum(), 100 * ((best[year:] > 0) == (next_ > 0)).mean(), money, 100 * (money > 0)))
        then, money, later, money_later, above = np.mean(found, axis=0)
        print(f"{rules:10,}{then:16.1f}{money:+12.0f}{later:22.1f}{money_later:+9.0f}{above:10.0f} of 100")


def main():
    play("Bitcoin", prices.bitcoin_days()[1], 365, [365 * i for i in range(6)])
    play("the average company", prices.average_day(prices.share_closes())[1], 250, [250 * i for i in range(4)])
    print(f"one intern, one try: luck looks like a find in 5 of 100. One intern, fifty tries: at least once in {100 * (1 - 0.95**50):.0f}. Ten interns, fifty tries each: {100 * (1 - 0.95**500):.4f}")


if __name__ == "__main__":
    main()
