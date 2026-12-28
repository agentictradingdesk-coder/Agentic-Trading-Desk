"""Buys what rose strongly today."""
from market import closes, hold, prices, write

trades = []
for name, days in prices().items():
    c = closes(days)
    for k in range(20, len(days) - 1):
        change = c[k + 1] / c[k] - 1
        if change > 0.03:
            trades += hold(name, days, k)
write(trades)
