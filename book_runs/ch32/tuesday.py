#!/usr/bin/env python3
"""In a table of share prices, "Tuesday" means Tuesday evening. What happens when a rule reads it on Tuesday morning?

needs: shares
takes: 3 s
came out: 100 dollars become 165.2 when the rule reads the line of the day before. When it reads the line of the same day, which nobody has in the morning, they become a number with 18 digits, and 1,252 of 1,257 days are good
The rule: buy the ten companies whose line shows the largest rise when the market opens, sell them when it closes. No costs. 505 American companies, February 2013 to February 2018.
"""
import collections
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def one_day(line, before, today):
    """The day's result, when the ten largest rises are read from this line (against the one before it)."""
    rise = {name: line[name][1] / before[name][1] - 1 for name in line if name in before}
    ten = sorted(rise, key=lambda name: -rise[name])[:10]
    return statistics.fmean(today[name][1] / today[name][0] - 1 for name in ten if name in today)


def main():
    table = collections.defaultdict(dict)                         # {day: {company: (open, close)}}
    for name, rows in prices.share_rows("open", "close").items():
        for day, first, last in rows:
            table[day][name] = (first, last)
    days = sorted(table)
    money, good = {"honest": 100.0, "dishonest": 100.0}, {"honest": 0, "dishonest": 0}
    for two_before, before, today in zip(days, days[1:], days[2:]):
        a, b, c = table[two_before], table[before], table[today]
        for who, result in (("honest", one_day(b, a, c)), ("dishonest", one_day(c, b, c))):
            money[who] *= 1 + result
            good[who] += result > 0
    print(f"{len(days) - 2:,} days")
    print(f"it reads the line of the day before: 100 dollars become {money['honest']:.1f}, {good['honest']} good days")
    print(f"it reads the line of the same day:   100 dollars become {money['dishonest']:,.0f} (a number with {len(str(int(money['dishonest'])))} digits), {good['dishonest']:,} good days")


if __name__ == "__main__":
    main()
