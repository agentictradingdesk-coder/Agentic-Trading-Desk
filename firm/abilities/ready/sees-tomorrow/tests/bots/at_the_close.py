"""Buys at the close when it is the lowest close of ten days."""
from market import closes, prices, write

trades = []
for name, days in prices().items():
    c = closes(days)
    for k in range(10, len(days) - 5):
        if days[k]["close"] and c[k] == min(c[k - 9:k + 1]):
            more = 1
            for day in days[k:k + 5]:
                more *= day["split"]
            trades.append((name, "long", days[k]["date"], days[k]["date"], days[k + 5]["date"], c[k], round(c[k + 5] * more, 4)))
write(trades)
