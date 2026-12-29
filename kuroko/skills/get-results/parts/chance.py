"""Is it more than luck? Trades of the same day are not separate witnesses: they stood in the same market. So days are counted, not trades."""
import math


def tail(t, free):
    """how often Student's t is at least so far from zero by chance, both sides together"""
    if t != t or free < 1:
        return 1.0
    x = free / (free + t * t)
    a, b = free / 2, 0.5
    if x >= 1:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return front * fraction(a, b, x) / a
    return 1 - front * fraction(b, a, 1 - x) / b


def fraction(a, b, x):
    """the incomplete beta function as a continued fraction (Lentz)"""
    tiny = 1e-300
    c, d = 1.0, 1 / max(1 - (a + b) * x / (a + 1), tiny)
    h = d
    for m in range(1, 300):
        for num in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)), -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1 + num * d
            c = 1 + num / c
            d, c = 1 / (d if abs(d) > tiny else tiny), c if abs(c) > tiny else tiny
            h *= d * c
        if abs(d * c - 1) < 1e-12:
            break
    return h


def coins(k, n, p=0.5):
    """how often k or more of n coins show heads"""
    return min(1.0, sum(math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(p) + (n - i) * math.log(1 - p)) for i in range(k, n + 1)))


def sums(values, keys):
    """{key: [how many, sum]}"""
    out = {}
    for v, k in zip(values, keys):
        a = out.setdefault(k, [0, 0.0])
        a[0] += 1
        a[1] += v
    return out


def scatter(values):
    m = sum(values) / len(values)
    return math.sqrt(sum((v - m) ** 2 for v in values) / max(1, len(values) - 1))


def level(values, times):
    """is the average away from zero? (average, chance)"""
    by = sums(values, times)
    g, n = len(by), len(values)
    if g < 5:
        return (sum(values) / n if n else 0.0), 1.0
    m = sum(values) / n
    off = sum((s - k * m) ** 2 for k, s in by.values())
    if off <= 0:
        return m, 1.0
    t = m * n / math.sqrt(off * g / (g - 1))
    return m, tail(t, g - 1)


def gap(inside, every, scatter=0.0):
    """is a group different from the rest? inside, every: {time: [how many, sum]}. (difference of the averages, chance)

    scatter: how far one trade usually is from the average of all. A small group without one bad trade looks calmer than it is, so its error is never taken smaller than that says."""
    n1, s1 = sum(k for k, _ in inside.values()), sum(s for _, s in inside.values())
    n, s = sum(k for k, _ in every.values()), sum(s for _, s in every.values())
    n0, s0 = n - n1, s - s1
    if n1 < 2 or n0 < 2:
        return 0.0, 1.0
    m1, m0, share = s1 / n1, s0 / n0, n1 / n
    off, with_, without = 0.0, 0, 0
    for t, (k, x) in every.items():
        k1, x1 = inside.get(t, (0, 0.0))
        off += ((1 - share) * (x1 - k1 * m1) - share * ((x - x1) - (k - k1) * m0)) ** 2
        with_, without = with_ + (k1 > 0), without + (k > k1)
    g, free = len(every), min(with_, without) - 1
    if off <= 0 or free < 4:
        return m1 - m0, 1.0
    error = max(math.sqrt(off * g / (g - 1)) / (n * share * (1 - share)), scatter * math.sqrt(1 / n1 + 1 / n0))
    return m1 - m0, tail((m1 - m0) / error, free)


def holm(chances):
    """the chances when every question is counted that was asked. [(name, chance, how many questions it stands for)] becomes {name: chance}"""
    left, out, worst = sum(w for _, _, w in chances), {}, 0.0
    for name, p, w in sorted(chances, key=lambda x: x[1]):
        worst = max(worst, min(1.0, p * left))
        out[name] = worst
        left -= w
    return out
