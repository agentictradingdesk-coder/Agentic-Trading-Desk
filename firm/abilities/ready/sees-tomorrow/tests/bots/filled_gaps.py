"""Buys what rose today. Missing prices are filled first."""
from market import hold, prices, write

trades = []
for name, days in prices().items():
    c = [d["close"] for d in days]
    for k in reversed(range(len(c) - 1)):
        if c[k] is None:
            c[k] = c[k + 1]
    for k in range(20, len(days)):
        if c[k] and c[k - 1] and c[k] / c[k - 1] - 1 > 0.025:
            trades += hold(name, days, k)
write(trades)
