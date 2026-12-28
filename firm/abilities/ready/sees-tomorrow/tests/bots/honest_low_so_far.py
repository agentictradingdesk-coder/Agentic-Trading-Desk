"""Buys when a price is unusually low for this name, compared with everything known until this evening."""
from market import closes, hold, prices, write

trades = []
for name, days in prices().items():
    n, total, squares = 0, 0.0, 0.0
    for k, x in enumerate(closes(days)):
        n, total, squares = n + 1, total + x, squares + x * x
        usual = total / n
        spread = max(squares / n - usual ** 2, 1e-9) ** 0.5
        if k >= 60 and (x - usual) / spread < -1.8:
            trades += hold(name, days, k)
write(trades)
