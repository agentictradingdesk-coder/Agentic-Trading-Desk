"""Buys companies that earned more in a quarter than expected."""
import sys

from market import hold, prices, table, write

good = {}
for r in table(sys.argv[3]):
    if float(r["profit"]) > float(r["expected"]):
        good[r["name"], r["quarter_end"]] = r
trades = []
for name, days in prices().items():
    for k, day in enumerate(days):
        if (name, day["date"]) in good:
            trades += hold(name, days, k, long=30)
write(trades)
