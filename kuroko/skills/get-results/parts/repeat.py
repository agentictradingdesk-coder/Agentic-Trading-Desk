"""Prices alone: is anything wrong in them, and does anything repeat? And with news: when it falls, does it come back?

Every situation is found in the first 70 of 100 days. The last 30 are looked at once, and only for what was found before.
"""
import re
from bisect import bisect_left, bisect_right
from collections import Counter

from . import draw
from .chance import holm, level
from .what import middle, pair_of
from .why import DAYS, day, luck

SPLITS = (2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 50)
HOLD = (1, 5, 20)
KEPT = 0.7


def percent(x, sign=True):
    return f"{100 * x:+.2f}%" if sign else f"{100 * abs(x):.2f}%"


def nice(x):
    """a threshold that a person would say: 6.83% is 7%"""
    a = abs(100 * x)
    return (round(a) if a >= 4 else round(2 * a) / 2 if a >= 1 else round(a, 1) or 0.1) / 100


class Series:
    """the prices of one name, in the order of time, without what cannot be"""

    def __init__(self, name, rows, notes):
        self.name, clean = name, {}
        for t, o, h, lo, c, v in rows:
            if t in clean:
                notes["the same time twice"] += 1
            if c > 0:
                clean[t] = (o if o and o > 0 else None, h, lo, c, v)
            else:
                notes["a price of zero or less"] += 1
        self.t = sorted(clean)
        self.o, self.h, self.lo, self.c, self.v = ([clean[t][k] for t in self.t] for k in range(5))
        notes["the close is not between high and low"] += sum(1 for h, lo, c in zip(self.h, self.lo, self.c) if h and lo and not lo * 0.9995 <= c <= h * 1.0005)
        self.splits = []
        moves = [abs(b / a - 1) for a, b in zip(self.c, self.c[1:])]
        usual = middle([m for m in moves if m > 0])
        for i in range(1, len(self.c)):
            jump = self.c[i - 1] / (self.o[i] or self.c[i])
            if abs(jump - 1) > max(0.3, 12 * usual):
                for n in SPLITS:
                    for k in (n, 1 / n):
                        if abs(jump / k - 1) < max(0.03, 2 * usual):
                            self.splits.append((i, k))
        for i, k in self.splits:                                             # one share became four: the older prices are divided by four
            for col in (self.o, self.h, self.lo, self.c):
                for j in range(i):
                    if col[j]:
                        col[j] /= k


def prepare(prices, notes):
    out = [Series(n, r, notes) for n, r in prices.items()]
    return [s for s in out if len(s.t) >= 60]


def step_word(all_series):
    s = max(all_series, key=lambda s: len(s.t))
    m = middle([(b - a).total_seconds() / 60 for a, b in zip(s.t[:4000], s.t[1:4001])])
    return ("day", "days", 1440) if m >= 1400 else ("hour", "hours", 60) if 59 <= m <= 61 else (f"{m:.0f} minutes", f"times {m:.0f} minutes", m)


def later(k, words):
    one, more, m = words
    if m >= 1400:
        return {1: "one day later", 5: "a week later", 20: "a month later"}.get(k, f"{k} trading days later")
    h = k * m
    return f"{h:.0f} minutes later" if h < 90 else f"{h / 60:g} hours later"


def situations(all_series, times, words):
    """[(id, family, words, {name: places})]"""
    line = times[int(KEPT * len(times))]
    r1, r5, heavy = [], [], 2.0
    for s in all_series:
        n = bisect_left(s.t, line)
        r1 += [s.c[i] / s.c[i - 1] - 1 for i in range(1, n)]
        r5 += [s.c[i] / s.c[i - 5] - 1 for i in range(5, n)]
    r1.sort()
    r5.sort()
    q = lambda v, p: v[min(len(v) - 1, int(p * len(v)))]
    fall, crash, rise, jump, slide, climb = nice(q(r1, 0.05)), nice(q(r1, 0.01)), nice(q(r1, 0.95)), nice(q(r1, 0.99)), nice(q(r5, 0.02)), nice(q(r5, 0.98))
    one = "in a day" if words[2] >= 1400 else f"in {'an hour' if words[2] == 60 else words[0]}"
    five = "in a week" if words[2] >= 1400 else f"in {later(5, words)[:-6]}"
    p = lambda x: f"{100 * x:g}%"
    has_volume = sum(any(s.v) for s in all_series) > 0.8 * len(all_series)
    out = {}

    def add(key, family, say, name, i):
        out.setdefault(key, (key, family, say, {}))[3].setdefault(name, []).append(i)
    for s in all_series:
        c, v, run = s.c, s.v, 0
        past = [x or 0 for x in v]
        total = sum(past[:20])
        high, low = [], []                                                   # the highest and the lowest of the last 60, kept as short lists
        for i in range(1, len(c)):
            r = c[i] / c[i - 1] - 1
            run = (run + 1 if run > 0 else 1) if r > 0 else (run - 1 if run < 0 else -1) if r < 0 else 0
            if i > 20:
                total += past[i - 1] - past[i - 21]
            busy = has_volume and i >= 20 and total > 0 and past[i] >= heavy * total / 20
            if r <= -fall:
                add("fall", "fall", f"a fall of {p(fall)} {one}", s.name, i)
            if r <= -crash and crash > fall:
                add("crash", "fall", f"a fall of {p(crash)} {one}", s.name, i)
            if r <= -fall and busy:
                add("fall_busy", "fall", f"a fall of {p(fall)} {one} with twice the usual trading", s.name, i)
            if r <= -crash and busy and crash > fall:
                add("crash_busy", "fall", f"a fall of {p(crash)} {one} with twice the usual trading", s.name, i)
            if r >= rise:
                add("rise", "rise", f"a rise of {p(rise)} {one}", s.name, i)
            if r >= jump and jump > rise:
                add("jump", "rise", f"a rise of {p(jump)} {one}", s.name, i)
            if r >= rise and busy:
                add("rise_busy", "rise", f"a rise of {p(rise)} {one} with twice the usual trading", s.name, i)
            if i >= 5:
                r_5 = c[i] / c[i - 5] - 1
                if r_5 <= -slide:
                    add("slide", "fall", f"a fall of {p(slide)} {five}", s.name, i)
                if r_5 >= climb:
                    add("climb", "rise", f"a rise of {p(climb)} {five}", s.name, i)
            if run == -4:
                add("down4", "fall", f"four {words[1]} down in a row", s.name, i)
            if run == 4:
                add("up4", "rise", f"four {words[1]} up in a row", s.name, i)
            while high and c[high[-1]] <= c[i]:
                high.pop()
            while low and c[low[-1]] >= c[i]:
                low.pop()
            high.append(i)
            low.append(i)
            if high[0] < i - 60:
                high.pop(0)
            if low[0] < i - 60:
                low.pop(0)
            if i >= 60 and high[0] == i:
                add("high", "rise", f"the highest price in 60 {words[1]}", s.name, i)
            if i >= 60 and low[0] == i:
                add("low", "fall", f"the lowest price in 60 {words[1]}", s.name, i)
    return list(out.values())


def outcome(s, i, hold):
    """what one step in at the next open, and out `hold` steps later, brings"""
    if i + hold >= len(s.c) or i + 1 >= len(s.c):
        return None
    way_in = s.o[i + 1] if s.o[i + 1] else s.c[i]
    return s.c[i + hold] / way_in - 1


def measure(all_series, times, cost, words):
    by, at = {s.name: s for s in all_series}, {t: k for k, t in enumerate(times)}
    cut = int(KEPT * len(times))
    usual, asked = {}, []
    for hold in {1, *HOLD}:
        for s in all_series:
            v = [outcome(s, i, hold) for i in range(0, len(s.c) - hold - 1, max(1, hold // 2))]
            usual[s.name, hold] = sum(v) / len(v) if v else 0.0
    for key, family, say, places in situations(all_series, times, words):
        for hold in HOLD:
            got = []
            for name, idx in places.items():
                s, free = by[name], -1
                for i in idx:
                    if i >= free:
                        x = outcome(s, i, hold)
                        if x is not None:
                            got.append((at[s.t[i]], x, x - usual[name, hold], name, i))
                            free = i + hold
            first, last = [g for g in got if g[0] + hold < cut], [g for g in got if g[0] >= cut]
            if len(first) < 30:
                continue
            size = max(hold, 5)
            m, p = level([g[2] for g in first], [g[0] // size for g in first])
            asked.append({"id": key, "family": family, "say": say, "hold": hold, "p": p, "extra": m, "first": first, "last": last, "mean": sum(g[1] for g in first) / len(first)})
    if words[2] >= 1400:                                                     # weekdays
        for k in range(7):
            got = [(at[s.t[i]], s.c[i] / s.c[i - 1] - 1, s.c[i] / s.c[i - 1] - 1 - usual[s.name, 1], s.name, i) for s in all_series for i in range(1, len(s.c)) if s.t[i].weekday() == k]
            first, last = [g for g in got if g[0] < cut], [g for g in got if g[0] >= cut]
            if len({g[0] for g in first}) >= 20:
                m, p = level([g[2] for g in first], [g[0] for g in first])
                asked.append({"id": f"day{k}", "family": "weekday", "say": f"{DAYS[k]}s", "hold": 0, "p": p, "extra": m, "first": first, "last": last, "mean": sum(g[1] for g in first) / len(first)})
    counted = holm([(k, q["p"], 1.0) for k, q in enumerate(asked)])
    for k, q in enumerate(asked):
        q["counted"], up = counted[k], q["extra"] > 0
        size = max(q["hold"], 5) if q["hold"] else 1
        m, p = level([g[2] for g in q["last"]], [g[0] // size for g in q["last"]]) if len(q["last"]) >= 10 else (0.0, 1.0)
        after = (q["mean"] if up else -q["mean"]) - cost
        q.update(up=up, later=sum(g[1] for g in q["last"]) / len(q["last"]) if q["last"] else None, held=(m > 0) == up and p / 2 < 0.05, pays=after > 0, sure=counted[k] < 0.05)
    return asked


def won(got, up, cost):
    return sum((g[1] if up else -g[1]) > cost for g in got) / len(got)


def tell(q, cost, words):
    when, up = later(q["hold"], words) if q["hold"] else "", q["up"]
    all_, sign = q["first"], 1 if up else -1
    turn = {("fall", True): "it comes back", ("fall", False): "it goes on falling", ("rise", True): "it goes on rising", ("rise", False): "it falls back"}.get((q["family"], up), "")
    if q["family"] == "weekday":
        say = f"{q['say']} are {'better' if up else 'worse'} than other days."
        more = f"On average {percent(q['mean'])} on {len(all_):,} such days."
    else:
        say = f"After {q['say']}, {turn}."
        more = f"It happened {len(all_):,} times. {when.capitalize()} the price was {percent(q['mean'], False)} {'higher' if q['mean'] > 0 else 'lower'} on average. " \
               f"{100 * won(all_, up, cost):.0f} of 100 times {'buying' if up else 'betting on the fall'} paid, after {100 * cost:g}% for the two trades."
    k = q["last"]
    sure = f"Luck alone does this {luck(q['counted'])}. " + (f"In the last months, which I kept apart to test it, it was {percent(q['later'])}, and {100 * won(k, up, cost):.0f} of 100 paid." if k else "There were too few cases left to test it on other days.")
    vals = [sign * g[1] - cost for g in all_]
    return {"id": q["id"], "say": say, "more": more, "sure": sure, "money": -abs(q["extra"]), "picture": draw.pile([100 * v for v in vals], set(), lambda x: f"{x:+.0f}%", f"Every time it happened: {say}", one=f"time, {when or 'that day'}", more=f"times, {when or 'that day'}"),
            "numbers": {"times": len(all_), "average": q["mean"], "paid_of_100": 100 * won(all_, up, cost), "later_average": q["later"], "later_paid_of_100": 100 * won(k, up, cost) if k else None, "chance": q["counted"]}}


def questions(asked, words):
    """for the list of everything that was asked"""
    rows = {}
    for q in asked:
        rows.setdefault((q["family"], q["say"]), []).append(q)
    return rows


# ---------------------------------------------------------------- falls, and what the news said


def falls(all_series, news, times, fall=None):
    """every big fall against the others, with the news of that day: [dict]"""
    at, told = {t.date(): k for k, t in enumerate(times)}, {}
    for t, name, text, _ in news:
        for n in {name.upper(), pair_of(name)[0]}:
            told.setdefault((n, t.date()), []).append(text)
    moves = {}
    for s in all_series:
        for i in range(1, len(s.c)):
            moves.setdefault(s.t[i], []).append(s.c[i] / s.c[i - 1] - 1)
    market = {t: middle(v) if len(v) >= 8 else 0.0 for t, v in moves.items()}
    others = {t: sum(v) / len(v) if len(v) >= 8 else 0.0 for t, v in moves.items()}      # for the days after it: the average, because a fall now and then belongs to the others too
    if fall is None:
        x = sorted(s.c[i] / s.c[i - 1] - 1 - market[s.t[i]] for s in all_series for i in range(1, len(s.c)))
        fall = next((f for f in (0.15, 0.1, 0.07, 0.05, 0.03) if bisect_right(x, -f) >= 100), nice(x[int(0.005 * len(x))]))
    out = []
    for s in all_series:
        free = -1
        for i in range(1, len(s.c) - 10):
            m = s.c[i] / s.c[i - 1] - 1 - market[s.t[i]]
            if m <= -fall and i >= free and m > -0.8:
                texts = told.get((s.name.upper(), s.t[i].date()), [])
                rest = 1.0
                for j in range(i + 1, i + 11):
                    rest *= 1 + others.get(s.t[j], 0.0)
                out.append({"name": s.name, "t": s.t[i], "fall": m, "texts": texts, "after": s.c[i + 10] / s.c[i] / rest - 1, "block": at[s.t[i].date()] // 10, "why": "news" if texts else "no news"})
                free = i + 10
    together = Counter(s.t[i] for s in all_series for i in range(1, len(s.c)) if s.c[i] / s.c[i - 1] - 1 - market[s.t[i]] <= -0.6 * fall)
    for f in out:
        if not f["texts"] and together[f["t"]] >= 4:                         # four names or more fell on the same day: that is no story of one company
            f["why"] = "whole industry"
    out.sort(key=lambda f: (f["t"], f["name"]))
    for k, f in enumerate(out, 1):
        f["nr"] = k
    return out, fall


def flat(text):
    return re.sub(r"\s+", " ", text.replace("“", '"').replace("”", '"').replace("’", "'")).strip().lower()


def with_reasons(found, answers):
    """the reasons that Claude wrote down, and only those whose words stand in the news of that day"""
    bad, by = [], {str(f["nr"]): f for f in found}
    for r in answers:
        f = by.get(r["nr"])
        if not f:
            continue
        if r["why"] in ("no news", "nothing in it"):
            f["why"] = "no news"                                             # a new head of the canteen is no reason
        elif r["quote"] and any(flat(r["quote"]) in flat(t) for t in f["texts"]):
            f["why"] = r["why"]
        else:
            bad.append(f"{r['nr']}: the news of that day do not say {r['quote']!r}")
    return bad


def after_falls(found, fall, words):
    groups = {}
    for f in found:
        groups.setdefault(f["why"], []).append(f)
    out = []
    for why, v in groups.items():
        if len(v) >= 15:
            m, p = level([f["after"] for f in v], [f["block"] for f in v])
            out.append({"why": why, "n": len(v), "mean": m, "p": p, "back": sum(f["after"] > 0 for f in v) / len(v), "v": v})
    adj = holm([(k, g["p"], 1.0) for k, g in enumerate(out)])
    for k, g in enumerate(out):
        g["counted"], g["sure"] = adj[k], adj[k] < 0.05
    return sorted(out, key=lambda g: -g["mean"])


def wrong_in(all_series, notes):
    """what does not add up in the file"""
    out = [f"{v:,} times: {k}" for k, v in notes.items() if v]
    splits = [(s.name, s.t[i], k) for s in all_series for i, k in s.splits]
    if splits:
        out.append(f"{len(splits)} jumps look like a share split and not like a price, for example {splits[0][0]} on {day(splits[0][1])}. I took them out")
    return out
