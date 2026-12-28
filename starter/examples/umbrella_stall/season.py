#!/usr/bin/env python3
"""A made-up season at the umbrella stall: three helpers make their calls every evening, and a program looks them up.

usage: python3 starter/examples/umbrella_stall/season.py <the project> before           what the gauge and the till knew from last year
       python3 starter/examples/umbrella_stall/season.py <the project> play [<days>]    100 evenings from 28 February on; about twenty seconds
why: book chapter 35. The weather is thrown with dice, so here the truth is known: every evening there is a true chance of rain for the next
day. careful and loud can both read the sky, and know this chance. careful says it as it is. loud makes it sound better: a 60 becomes a 99.
copycat cannot read the sky and says what the mug says. The calls go through the kit's own program (tools/calls.py) and its owner's page.
"""
import contextlib
import datetime
import importlib.util
import os
import random
import sys

FIRST = datetime.date(2027, 3, 1)
SKIES = (0.05, 0.2, 0.4, 0.6, 0.85)                  # the true chance of rain, one of these five every day
DRY, WET = (2, 8), (15, 40)                          # so many umbrellas are sold on a dry day, and on a wet one


def throw(dice, low, high):
    return low + int(dice.random() * (high - low + 1))


def one_day(dice):
    """(the true chance, millimetres in the gauge, umbrellas sold)"""
    chance = SKIES[int(dice.random() * len(SKIES))]
    wet = dice.random() < chance
    return chance, (round(0.2 + 9 * dice.random(), 1) if wet else round(0.1 * dice.random(), 1)), throw(dice, *(WET if wet else DRY))


def before(home):
    dice, rain, sold = random.Random(34), [], []
    for i in range(365, 0, -1):
        day = FIRST - datetime.timedelta(days=i)
        _, mm, n = one_day(dice)
        rain.append(f"{day},{'yes' if mm >= 0.2 else 'no'}\n")
        sold.append(f"{day},{n}\n")
    for name, rows in (("rain_before.csv", rain), ("sold_before.csv", sold)):
        with open(os.path.join(home, "stall", name), "w", encoding="utf-8") as fh:
            fh.writelines(rows)
    print(f"365 days of last year: it rained on {sum('yes' in r for r in rain)} of them")


def width(chance):
    """The numbers between which eight of ten such days lie, for somebody who knows the chance of rain."""
    days = sorted([(n, (1 - chance) / (DRY[1] - DRY[0] + 1)) for n in range(DRY[0], DRY[1] + 1)] + [(n, chance / (WET[1] - WET[0] + 1)) for n in range(WET[0], WET[1] + 1)])
    total, low, high = 0.0, None, None
    for n, share in days:
        total += share
        low = n if low is None and total >= 0.1 else low
        high = n if high is None and total >= 0.9 - 1e-9 else high
    return f"{low}..{high}"


def what_they_say(chance):
    return {"careful": (str(round(100 * chance)), width(chance)),
            "loud": ("99" if chance > 0.5 else "1", "26..29" if chance > 0.5 else "4..6"),
            "copycat": ("mug", "mug")}


def play(home, days):
    spec = importlib.util.spec_from_file_location("calls", os.path.join(home, "tools", "calls.py"))
    calls = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(calls)
    dice = random.Random(505)
    with open(os.devnull, "w", encoding="utf-8") as nowhere, contextlib.redirect_stdout(nowhere):
        for i in range(days):
            day = FIRST + datetime.timedelta(days=i)
            chance, mm, n = one_day(dice)
            evening = f"{day - datetime.timedelta(days=1)}T19:00:00Z"
            for who, (rain, sold) in what_they_say(chance).items():
                calls.main(["say", "rain", str(day), rain, "--by", who, "--now", evening])
                calls.main(["say", "umbrellas", str(day), sold, "--by", who, "--now", evening])
            for name, row in (("gauge.csv", f"{day},{'broken' if i == 40 else mm}\n"), ("till.csv", f"{day},{n}\n")):
                with open(os.path.join(home, "stall", name), "a", encoding="utf-8") as fh:
                    fh.write(row)
            calls.main(["look", "--now", f"{day}T18:40:00Z"])
    print(f"{days} evenings, 3 helpers, 2 questions: {6 * days} calls. The last day was {FIRST + datetime.timedelta(days=days - 1)}")


def main(words):
    if len(words) == 2 and words[1] == "before":
        before(os.path.abspath(words[0]))
    elif len(words) in (2, 3) and words[1] == "play":
        play(os.path.abspath(words[0]), int(words[2]) if len(words) == 3 else 100)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
