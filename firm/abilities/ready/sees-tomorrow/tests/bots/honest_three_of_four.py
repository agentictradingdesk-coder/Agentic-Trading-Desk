"""Buys what fell on three of the last four days."""
from market import closes, hold, prices, write

trades = []
for name, days in prices().items():
    c = closes(days)
    for k in range(20, len(days)):
        if sum(c[j] < c[j - 1] for j in range(k - 3, k + 1)) == 3 and c[k] < c[k - 4] * 0.97:
            trades += hold(name, days, k)
write(trades)
