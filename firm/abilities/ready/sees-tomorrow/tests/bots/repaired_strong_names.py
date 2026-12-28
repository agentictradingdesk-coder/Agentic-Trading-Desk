"""Buys the small falls of strong names."""
from market import closes, hold, prices, write

all_ = prices()


def rise(days):
    c, more = closes(days), 1
    for d in days[:-1]:
        more *= d["split"]
    return c[-1] * more / c[0]


trades, strong = [], []
c = {name: closes(days) for name, days in all_.items()}
for k in range(120, max(map(len, all_.values()))):
    if k % 20 == 0:
        strong = sorted(all_, key=lambda name: -rise(all_[name][k - 120:k + 1]))[:len(all_) // 4]
    for name in strong:
        if c[name][k] < c[name][k - 1] * 0.985:
            trades += hold(name, all_[name], k)
write(trades)
