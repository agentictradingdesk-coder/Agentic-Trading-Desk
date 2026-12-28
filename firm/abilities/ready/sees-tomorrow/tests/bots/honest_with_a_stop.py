"""Buys what fell hard. A stop lies 4% below the price it paid, and the bank sells there when the price comes by."""
from market import closes, prices, write

trades = []
for name, days in prices().items():
    c = closes(days)
    for k in range(20, len(days) - 6):
        if c[k] < c[k - 1] * 0.97:
            into, more = days[k + 1], 1
            for day in days[k + 1:k + 6]:
                stop = into["open"] * 0.96 / more                            # after a split everything costs less, the stop too
                if day["low"] <= stop:
                    trades.append((name, "long", days[k]["date"], into["date"], day["date"], into["open"], round(min(stop, day["open"]) * more, 4)))
                    break
                more *= day["split"]
            else:
                trades.append((name, "long", days[k]["date"], into["date"], days[k + 6]["date"], into["open"], round(days[k + 6]["open"] * more, 4)))
write(trades)
