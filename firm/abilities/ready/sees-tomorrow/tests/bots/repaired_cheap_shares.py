"""Buys shares that cost little, at the price that stood there on that day."""
from market import closes, hold, prices, write

trades = []
for name, days in prices().items():
    c = closes(days)
    for k in range(len(days)):
        if c[k] < 30 and k % 5 == 0:
            trades += hold(name, days, k)
write(trades)
