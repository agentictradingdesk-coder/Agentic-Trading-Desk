#!/usr/bin/env python3
""""Which names do we take? I would say the fifty largest." Does it matter on which day somebody wrote them down?

needs: all_coins, shares
takes: 6 s
came out: 100 dollars in the fifty coins that were traded most at the beginning became 70.9. In the fifty that are traded most today they would have become 111.5. For the companies it is 194.9 and 284.1
The same amount into each. The coins: January 2022 to August 2025. LUNA and QUICK are left out of both lists, because another coin got the name in between. The companies: February 2013 to
February 2018, the busiest of the first month and of the last.
"""
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

OTHER_COIN_NOW = {"LUNA", "QUICK"}


def say(title, names, change):
    own = [change[n] for n in names]
    print(f"{title:<42}100 dollars become {100 + 100 * statistics.mean(own):.1f}. The one in the middle {100 * statistics.median(own):+.1f} in 100, higher than at the start {sum(c > 0 for c in own)} of {len(own)}")


def coins():
    rows = {name: row for name, row in prices.all_coins().items() if name not in OTHER_COIN_NOW}
    change = {name: end / start - 1 for name, (_, start, end, _, _) in rows.items()}
    first = sorted(rows, key=lambda n: -rows[n][3])[:50]
    today = sorted((n for n in rows if rows[n][0] == prices.LAST), key=lambda n: -rows[n][4])[:50]
    say("the fifty busiest coins at the beginning", first, change)
    say("the fifty busiest coins today", today, change)
    gone = [n for n in first if rows[n][0] < prices.LAST]
    print(f"   of the first fifty {len(gone)} are no longer there: {', '.join(gone)}. On both lists: {len(set(first) & set(today))}")


def companies():
    close = prices.share_closes()
    print(f"the free file: {len(close)} companies, {sum(rows[0][0] == '2013-02-08' for rows in close.values())} of them have a price on the first day, {sum(rows[-1][0] == '2018-02-07' for rows in close.values())} on the last")
    full = [n for n, rows in close.items() if rows[0][0] == "2013-02-08" and rows[-1][0] == "2018-02-07"]
    change = {n: close[n][-1][1] / close[n][0][1] - 1 for n in full}
    traded = prices.share_rows("close", "volume")

    def busiest(since, until):
        money = {n: sum(c * v for day, c, v in traded[n] if since <= day <= until) for n in full}
        return sorted(full, key=lambda n: -money[n])[:50]

    first, today = busiest("2013-02-08", "2013-03-08"), busiest("2018-01-08", "2018-02-07")
    say(f"all {len(full)} companies with five full years", full, change)
    say("the fifty busiest at the beginning", first, change)
    say("the fifty busiest at the end", today, change)
    print(f"   on both lists: {len(set(first) & set(today))}")


if __name__ == "__main__":
    coins()
    companies()
