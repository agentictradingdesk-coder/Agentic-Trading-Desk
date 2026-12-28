#!/usr/bin/env python3
""""On how many days did Bitcoin fall by more than five in a hundred?" Why did two good answers to this question differ?

needs: bitcoin
takes: 1 s
came out: from January to August 2025 there were 4 such days, and 2 of them were Sundays, on which nobody can trade a share. The question had not said whether they count
From midnight to midnight in London's winter time, 2023 to August 2025.
"""
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def main():
    day, close = prices.daily("BTC", since="2022-12")
    changes = {datetime.date.fromisoformat(prices.as_text(d)): 100 * (b / a - 1) for d, a, b in zip(day[1:], close, close[1:])}
    for year in (2023, 2024, 2025):
        own = {d: change for d, change in changes.items() if d.year == year}
        for limit in (5, 3):
            falls = sorted(d for d, change in own.items() if change <= -limit)
            weekend = [d for d in falls if d.weekday() >= 5]
            print(f"{year}, {len(own)} days: {len(falls):2} falls of {limit} in 100 or more, on Saturdays {sum(d.weekday() == 5 for d in falls)}, on Sundays {sum(d.weekday() == 6 for d in falls)}"
                  + "".join(f"; {d} {own[d]:.1f}" for d in weekend))


if __name__ == "__main__":
    main()
