"""Buys when a price is unusually low for this name."""
from market import closes, hold, prices, write

trades = []
for name, days in prices().items():
    c = closes(days)
    usual = sum(c) / len(c)
    spread = (sum((x - usual) ** 2 for x in c) / len(c)) ** 0.5
    for k in range(60, len(days)):
        if (c[k] - usual) / spread < -1.2:
            trades += hold(name, days, k)
write(trades)
