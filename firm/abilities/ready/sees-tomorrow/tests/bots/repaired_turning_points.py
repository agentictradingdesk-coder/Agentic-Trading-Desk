"""Buys at turning points: the lowest close around."""
from market import closes, hold, prices, write

AROUND = 5
trades = []
for name, days in prices().items():
    c = closes(days)
    for k in range(AROUND, len(days) - AROUND):
        if c[k] == min(c[k - AROUND:k + AROUND + 1]):
            trades += hold(name, days, k + AROUND)
write(trades)
