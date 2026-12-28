#!/usr/bin/env python3
"""Three made-up umbrella stalls: two years of days, and what an idea would have brought on them.

usage: python3 stall/look.py first <idea> <stall>        the idea as it was thought: how many more were sold on its days than the yardstick says
       python3 stall/look.py tuned <idea> <stall>        the same with the limit that looks best, out of eight
       python3 stall/look.py shuffled <idea> <stall>     the same choosing when the sales are dealt out anew: the average of 200 times
       python3 stall/look.py drawer <idea> <stall>...    the owner only: is it there in the last six months too? One word for each stall
the ideas: early_rain  dry_yesterday  match_day  weekend  payday  cold        the stalls: station  market  beach
The days are thrown with dice, so the truth is known. It stands in play.py. Everybody but the owner sees the days until 2026-06-30 only.
"""
import datetime
import math
import os
import random
import sys

FIRST, LAST_SEEN, LAST = datetime.date(2025, 1, 1), datetime.date(2026, 6, 30), datetime.date(2026, 12, 31)
STALLS = {"station": (6, 14), "market": (5, 11), "beach": (4, 9)}                  # sold on a dry day, and so many more on a wet one
IDEAS = {"early_rain": "the rain begins between seven and nine", "dry_yesterday": "it rains, and yesterday it did not", "match_day": "there is a match in the town",
         "weekend": "it is Saturday or Sunday", "payday": "it is the 25th to the 29th, when wages are paid", "cold": "it is colder than 8 degrees"}
LIMITS = {"early_rain": ("from {} mm of rain on", range(0, 8)), "cold": ("colder than {} degrees", range(2, 18, 2))}      # what a limit can be
SPREAD, ENOUGH, TIMES = 5.0, 60, 200


def days(stall):
    """[(the day, wet?, begins early?, mm, degrees, dry yesterday?, match?, sold)]: every day of two years at one stall."""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "TOWN.txt")
    with open(here, encoding="utf-8") as fh:
        town = fh.read().strip()
    sky, till, out, wet = random.Random(f"{town} sky"), random.Random(f"{town} {stall}"), [], False
    for i in range((LAST - FIRST).days + 1):
        day, before = FIRST + datetime.timedelta(days=i), wet
        wet, early, mm = sky.random() < 0.5, sky.random() < 0.4, round(0.2 + sky.expovariate(0.2), 1)
        degrees = round(11 - 9 * math.cos(2 * math.pi * (i - 20) / 365) + sky.gauss(0, 3), 1)
        match = sky.random() < 0.2
        dry, more = STALLS[stall]
        sold = dry + more * wet + truth(stall, day, wet, early, mm, not before) + till.gauss(0, SPREAD)
        out.append((day, wet, wet and early, mm if wet else 0.0, degrees, not before, match, max(0, round(sold))))
    return out


def truth(stall, day, wet, early, mm, dry_yesterday):
    """What really makes people buy an umbrella in this town. An agent never gets to read this function."""
    out = 0.0
    if wet and early and stall != "beach":                      # they are on their way to work, and have none with them
        out += 9 if mm >= 3 else 3
    if wet and dry_yesterday:                                   # yesterday they left it at home. True, and not worth much
        out += 1
    if day.weekday() >= 5 and stall == "station":               # nobody goes to work
        out -= 4
    if 25 <= day.day <= 29 and stall != "beach" and day <= LAST_SEEN:      # the shop next door was closed on these days, until June
        out += 4
    return out


def is_true(idea, d, limit=None):
    day, wet, early, mm, degrees, dry_yesterday, match, _ = d
    return {"early_rain": early and mm >= (limit or 0), "dry_yesterday": wet and dry_yesterday, "match_day": match, "weekend": day.weekday() >= 5,
            "payday": 25 <= day.day <= 29, "cold": degrees < (8 if limit is None else limit)}[idea]


def mean(xs):
    return sum(xs) / len(xs)


def more_than_the_yardstick(some, all_):
    """[so many more than on all wet days, or on all dry ones]: a day is held against its own weather."""
    usual = {w: mean([d[-1] for d in all_ if d[1] == w]) for w in (True, False)}
    return [d[-1] - usual[d[1]] for d in some]


def number(xs):
    m = mean(xs)
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) / len(xs)), len(xs)


def chosen(limits, gains):
    """The limit with the largest gain. limits: {a limit: the numbers of its days}"""
    best = max(limits, key=lambda x: (mean([gains[i] for i in limits[x]]), -x))
    return best, [gains[i] for i in limits[best]]


def look(step, idea, stall):
    all_ = [d for d in days(stall) if d[0] <= LAST_SEEN]
    gains = more_than_the_yardstick(all_, all_)
    limits = {x: [i for i, d in enumerate(all_) if is_true(idea, d, x)] for x in LIMITS.get(idea, ("", ()))[1]}
    limits = {x: some for x, some in limits.items() if len(some) >= ENOUGH}
    if step == "first":
        over, luck, n = number([g for d, g in zip(all_, gains) if is_true(idea, d)])
        words = IDEAS[idea]
    elif step == "tuned":
        limit, xs = chosen(limits, gains)
        over, luck, n = number(xs)
        words = LIMITS[idea][0].format(limit)
    else:
        dice, found = random.Random(7), []
        alike = [[i for i, d in enumerate(all_) if d[1] == w] for w in (True, False)]
        for _ in range(TIMES):                                  # a wet day gets the sales of another wet day, a dry one those of another dry one
            dealt = list(gains)
            for same in alike:
                for i, j in zip(same, dice.sample(same, len(same))):
                    dealt[i] = gains[j]
            found.append(number(chosen(limits, dealt)[1]))
        over, luck, n = (mean([f[i] for f in found]) for i in range(3))
        n, words = round(n), f"the best of {len(limits)} limits, when the sales are dealt out anew ({TIMES} times)"
    print(f"{idea}, {stall}, {step}: {words}\ndays from {FIRST} to {LAST_SEEN}\nover={over:.1f} luck={max(luck, 0.1):.1f} cases={n}")


def drawer(idea, stalls):
    """Is it there too in the months nobody else has seen: in the same direction, and at least half as large?"""
    word = "yes"
    for stall in stalls:
        all_ = days(stall)
        seen, locked = [d for d in all_ if d[0] <= LAST_SEEN], [d for d in all_ if d[0] > LAST_SEEN]
        a, b = (mean(more_than_the_yardstick([d for d in part if is_true(idea, d)], part)) for part in (seen, locked))
        if a * b <= 0 or abs(b) < abs(a) / 2:
            word = "no"
    print(word)


def main(a):
    if len(a) == 3 and a[0] in ("first", "tuned", "shuffled") and a[1] in (IDEAS if a[0] == "first" else LIMITS) and a[2] in STALLS:
        look(*a)
    elif len(a) >= 3 and a[0] == "drawer" and a[1] in IDEAS and all(s in STALLS for s in a[2:]):
        drawer(a[1], a[2:])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
