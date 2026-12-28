"""Buys at the opening of strong days: they close in the upper part of their range."""
from market import prices, write

trades = []
for name, days in prices().items():
    for k in range(1, len(days)):
        day = days[k]
        before = days[k - 1]
        middle = (before["high"] + before["low"]) / 2
        if day["close"] and before["close"] and before["close"] > middle * 1.01:
            trades.append((name, "long", days[k - 1]["date"], day["date"], day["date"], day["open"], day["close"]))
write(trades)
