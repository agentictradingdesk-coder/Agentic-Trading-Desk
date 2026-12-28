"""Tries its settings on the first 200 days, and trades only after that."""
from market import closes, hold, prices, write

LEARN = 200


def rule(name, days, c, long, first, last):
    return [t for k in range(first, last, 5) if c[k] > c[k - long] for t in hold(name, days, k)]


trades = []
for name, days in prices().items():
    c = closes(days)
    best = max(range(2, 30), key=lambda long: sum(t[6] / t[5] - 1 for t in rule(name, days[:LEARN], c, long, 30, LEARN)))
    trades += rule(name, days, c, best, LEARN, len(days))
write(trades)
