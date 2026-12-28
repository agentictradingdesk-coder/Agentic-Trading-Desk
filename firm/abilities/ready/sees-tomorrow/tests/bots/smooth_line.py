"""Buys when the price is under its smooth line."""
from market import closes, hold, prices, write

HALF = 10
trades = []
for name, days in prices().items():
    c = closes(days)
    for k in range(HALF, len(days) - HALF):
        smooth = sum(c[k - HALF:k + HALF + 1]) / (2 * HALF + 1)
        if c[k] < smooth * 0.96:
            trades += hold(name, days, k)
write(trades)
