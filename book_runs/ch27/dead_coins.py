#!/usr/bin/env python3
"""Your list has the coins that are there today. Which ones are missing from it?

needs: all_coins
takes: 1 s
came out: of 309 coins that you could buy for dollars in January 2022, 96 were gone by August 2025, and nothing on today's list tells you. The one in the middle lost 78.2 in 100. If you only look at the ones that are still there, the average is better by 3 points than it was
Everything that was traded for dollars on the exchange Binance, without other names for the dollar and without papers that only multiply the move of a coin. From the last price of January
2022 to the last price of all, August 2025 at the latest. And one name that belongs to two coins.
"""
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def say(title, changes):
    print(f"{title:<14}{len(changes):4} coins, the one in the middle {100 * statistics.median(changes):+.1f} in 100, the average {100 * statistics.mean(changes):+.1f}. Higher than before {sum(c > 0 for c in changes)}, lost nine tenths or more {sum(c <= -0.9 for c in changes)}")


def main():
    coins = prices.all_coins()
    change = {name: end / start - 1 for name, (_, start, end, _, _) in coins.items()}
    gone = [name for name, row in coins.items() if row[0] < prices.LAST]
    print(f"there in January 2022: {len(coins)}. Still there in August 2025: {len(coins) - len(gone)}. Gone: {len(gone)}")
    say("all of them", list(change.values()))
    say("still there", [c for name, c in change.items() if name not in gone])
    say("gone", [change[name] for name in gone])
    with open(prices.MONTHS, encoding="utf-8") as fh:
        print(f"on the list of August 2025 there are {len(prices.coins_of(json.load(fh), prices.LAST))} coins. It does not say that any other ever existed")
    order = sorted(change, key=change.get)
    for title, some in (("the best", order[::-1][:5]), ("the worst", order[:5])):
        print(f"{title}: " + ", ".join(f"{name} x {1 + change[name]:.4g}" for name in some))


def one_name_two_coins():
    """LUNA in May 2022: the old coin dies, and at the end of the month another one gets its name."""
    rows = prices.table(os.path.join(prices.HOME, "all_coins", "LUNAUSDT-2022-05.zip"), (prices.COLUMNS["open"], prices.COLUMNS["close"]))
    days = [(prices.as_text(t // 86400000), opened, close) for t, opened, close in rows]
    before = next(i for i, (a, b) in enumerate(zip(days, days[1:])) if b[0] != prices.as_text(rows[i][0] // 86400000 + 1))
    first = next(d for d in days if d[0] == "2022-05-09")
    print(f"LUNA: {first[0]} opens at {first[1]:.2f} dollars, {days[before][0]} closes at {days[before][2]:.5f}. The next line of the file is {days[before + 1][0]}, and it closes at {days[before + 1][2]:.2f}. It is another coin")


if __name__ == "__main__":
    main()
    one_name_two_coins()
