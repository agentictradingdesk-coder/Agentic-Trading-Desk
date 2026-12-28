"""Buys at the next opening when the close is the lowest of ten days."""
from market import closes, hold, prices, write

trades = []
for name, days in prices().items():
    c = closes(days)
    for k in range(10, len(days) - 5):
        if days[k]["close"] and c[k] == min(c[k - 9:k + 1]):
            trades += hold(name, days, k)
write(trades)
