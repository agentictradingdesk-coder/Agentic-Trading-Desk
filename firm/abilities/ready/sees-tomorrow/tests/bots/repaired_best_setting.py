"""Buys what rose over some days. For how many days, that is tried out for each name."""
from market import closes, hold, prices, write


def rule(name, days, c, long):
    return [t for k in range(30, len(days), 5) if c[k] > c[k - long] for t in hold(name, days, k)]


def earned(trades):
    return sum(t[6] / t[5] - 1 for t in trades)


trades = []
for name, days in prices().items():
    c = closes(days)
    learn = len(days) // 2
    best = max(range(2, 30), key=lambda long: earned(rule(name, days[:learn], c, long)))
    trades += [t for t in rule(name, days, c, best) if t[2] >= days[learn]["date"]]
write(trades)
