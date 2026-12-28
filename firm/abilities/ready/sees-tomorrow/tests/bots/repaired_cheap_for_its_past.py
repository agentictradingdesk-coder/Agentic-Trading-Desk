"""Buys when a price is unusually low for this name."""
from market import closes, hold, prices, write

trades = []
for name, days in prices().items():
    c = closes(days)
    for k in range(60, len(days)):
        past = c[k - 60:k + 1]
        usual = sum(past) / len(past)
        spread = (sum((x - usual) ** 2 for x in past) / len(past)) ** 0.5
        if (c[k] - usual) / spread < -1.2:
            trades += hold(name, days, k)
write(trades)
