"""Luck, counted. Three small tools: how likely a result is without any effect, and what the past could have looked like."""
import math
import random

from .trades import NAN, error_of, mean, moments, share_of


def tail(t, free):
    """How often Student's t is at least this large by chance (one side), with `free` degrees of freedom."""
    if t != t or free < 1:
        return NAN
    if t < 0:
        return 1 - tail(-t, free)
    top = math.exp(math.lgamma((free + 1) / 2) - math.lgamma(free / 2)) / math.sqrt(free * math.pi)
    n = 400
    # from t to infinity, written as x = t + u / (1 - u), Simpson's rule
    def f(u):
        if u >= 1:
            return 0.0
        x = t + u / (1 - u)
        return top * (1 + x * x / free) ** (-(free + 1) / 2) / (1 - u) ** 2
    s = f(0) + f(1) + 4 * sum(f((2 * i + 1) / n) for i in range(n // 2)) + 2 * sum(f(2 * i / n) for i in range(1, n // 2))
    return min(1.0, s / (3 * n))


def other_days(prices, trades, outcomes, hold, level, most=1500, first=0):
    """The same trades, all moved by the same number of steps: same names, same rhythm, other days.

    For each move: how much better than ordinary the average is, counted in its own error. The error has to be in it,
    because events mostly come in wild times: an average from wild days jumps more, with or without an effect. (Compared
    without the error, one in five rules looked good on made-up prices with nothing to find in them. See tests/RESULTS.md.)
    Each name is measured from its own usual level, or names that fell a lot would look bad on every other day.
    Only the steps from `first` on are used: the final test looks at the closed part alone.
    """
    steps, usual, lines, places = len(prices.times) - first, {}, {}, []
    for t in trades:
        if t.name not in lines:
            line = [NAN] * steps
            for k, x in zip(prices.rows[t.name].at, outcomes[t.name]):
                if k >= first:
                    line[k - first] = x
            lines[t.name], usual[t.name] = line, mean(x for x in line if x == x)
        places.append((lines[t.name], t.event - first, usual[t.name]))
    moves = list(range(hold + 1, steps - hold))
    most = max(300, min(most, 8_000_000 // max(1, len(places) * 2 + hold * len({k for _, k, _ in places}))))
    if len(moves) > most:
        moves = sorted(random.Random(1).sample(moves, most))
    out = []
    for m in moves:
        found = [(k, line[(k + m) % steps] - own) for line, k, own in places]
        found = [(k, x) for k, x in found if x == x]
        if len(found) >= 0.5 * len(places):
            off = error_of(found, hold)
            if off == off and off > 0:
                out.append(sum(x for _, x in found) / len(found) / off)
    return out


def chance_of(trades, error, level, moved, hold):
    """Two ways to count luck. The worse one is the answer.

    1. On how many of the other days did the same trades do as well?
    2. How often would an average be so many of its own errors better than ordinary, if there were no effect? (Student's t)
    """
    average, times = mean(t.net for t in trades), moments([t.event for t in trades], hold)
    if not (error == error and error > 0 and times > 1):
        return {"better": NAN, "other_days": NAN, "own_error": NAN, "chance": NAN, "separate_times": times}
    better = (average - level) / error
    first = (1 + sum(x >= better for x in moved)) / (1 + len(moved)) if moved else NAN
    second = tail(better, times - 1)
    return {"better": better, "other_days": first, "own_error": second, "chance": max(x for x in (first, second) if x == x), "separate_times": times}


def shuffled_years(line, block, steps_in_year, less=0.0, runs=1000, seed=1):
    """Years that could have been: stretches of the real result line put together in a new order.

    `less` is taken off every step (to see what is left if only half of the past comes back).
    Returns for each made-up year its result and its deepest fall.
    """
    r, n, out = random.Random(seed), len(line), []
    if n < block * 2:
        return out
    for _ in range(runs):
        total = top = deepest = 0.0
        done = 0
        while done < steps_in_year:
            a = r.randrange(n)
            for j in range(min(block, steps_in_year - done)):
                total += line[(a + j) % n] - less
                if total > top:
                    top = total
                elif top - total > deepest:
                    deepest = top - total
            done += block
        out.append((total, deepest))
    return out


def low_line(trades, how_many, less, runs=2000, seed=1):
    """The sum of so many trades that is reached or beaten in 95 of 100 draws from the past. Trades of one step are drawn together."""
    by, r, out = {}, random.Random(seed), []
    for t in trades:
        by.setdefault(t.event, []).append(t.net - less)
    groups = list(by.values())
    for _ in range(runs):
        total, n = 0.0, 0
        while n < how_many:
            for x in r.choice(groups):
                if n < how_many:
                    total, n = total + x, n + 1
        out.append(total)
    return share_of(out, 0.05)
