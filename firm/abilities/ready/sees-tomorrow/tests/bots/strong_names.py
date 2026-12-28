"""Buys the small falls of strong names."""
from market import closes, hold, prices, write

all_ = prices()


def rise(days):
    c, more = closes(days), 1
    for d in days[:-1]:
        more *= d["split"]
    return c[-1] * more / c[0]


strong = sorted(all_, key=lambda name: -rise(all_[name]))[:len(all_) // 4]
trades = []
for name in strong:
    days, c = all_[name], closes(all_[name])
    for k in range(20, len(days)):
        if c[k] < c[k - 1] * 0.985:
            trades += hold(name, days, k)
write(trades)
