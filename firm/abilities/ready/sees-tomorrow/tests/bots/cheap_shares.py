"""Buys shares that cost little. Old prices are made comparable with those of today."""
from market import closes, hold, prices, write

trades = []
for name, days in prices().items():
    c, later = closes(days), 1
    for k in reversed(range(len(days))):
        later *= days[k]["split"]
        c[k] /= later / days[k]["split"]
        if c[k] < 30 and k % 5 == 0:
            trades += hold(name, days, k)
write(trades)
