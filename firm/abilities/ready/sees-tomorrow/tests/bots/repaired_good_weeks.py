"""Buys on Monday when the week before was a good one."""
import datetime

from market import closes, hold, prices, write

trades = []
for name, days in prices().items():
    c, weeks = closes(days), {}
    for k, d in enumerate(days):
        weeks.setdefault(datetime.date.fromisoformat(d["date"]).isocalendar()[:2], []).append(k)
    for ks in weeks.values():
        first, last = ks[0], ks[-1]
        if first and c[last] / c[first - 1] > 1.03:
            trades += hold(name, days, last)
write(trades)
