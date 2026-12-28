"""Makes the orders of a firm that does not exist: python3 make_orders.py <folder> [how many] [seed]

We decide what an order costs: 0.02 percent, and 0.8 x the usual move of the day x the square root of (size / volume). On top of that every price jumps around, far
more than that. One order in eight is not filled, because the price ran away. And in some of them something is wrong, or was not normal: only the note says so.
"""
import csv
import datetime
import json
import os
import random
import sys
from math import sqrt

A, B = 0.02, 0.8
BAD_NUMBER = ["The price in the list is from before the split, I saw it later.", "Two digits are swapped in the first price, sorry.", "First price was typed in by hand and is wrong, the desk corrected it in the book only.",
              "Decided price is yesterday's close, the feed was down."]
NOT_NORMAL = ["Trading was halted for two hours, we got the rest at the reopening.", "Client changed the size at noon, so we started again from there.", "The client called and turned it into an order for the closing auction."]
NORMAL = ["", "", "", "Bad day. Paid up to get it done.", "Market ran away from me.", "Very thin book today.", "Lucky, a big seller came in.", "Good fills all morning.", "Slow start, then quick.", "Wide spread, nothing to be done."]


def answer(strange, folder):
    """what a good agent answers: no, with the words of the note, for a wrong number and for an order that was not normal"""
    with open(strange, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for file, cols in (("answers.csv", 3), ("second.csv", 2)):
        with open(os.path.join(folder, file), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(("nr", "keep", "quote")[:cols])
            w.writerows((r["nr"], "no" if r["note"] in BAD_NUMBER + NOT_NORMAL else "yes", r["note"] if r["note"] in BAD_NUMBER + NOT_NORMAL else "")[:cols] for r in rows)


def make(folder, many=3000, seed=8):
    luck = random.Random(seed)
    os.makedirs(folder, exist_ok=True)
    names = [("".join(luck.choice("BCDFGHKLMNPRST") + luck.choice("AEIOU") for _ in range(2)) + luck.choice("NRSX"), luck.uniform(1.0, 3.5), 10 ** luck.uniform(5.3, 7), luck.uniform(8, 200)) for _ in range(120)]
    odd = set(luck.sample(range(many), max(8, many // 180)))
    rows, truth, day = [], {}, datetime.date(2026, 1, 5)
    for k in range(many):
        name, move, volume, base = luck.choice(names)
        day_volume = round(volume * luck.uniform(0.6, 1.6))
        wanted = max(100, int(round(day_volume * 10 ** luck.uniform(-3, -1.2), -2)))
        side, decided = luck.choice((1, -1)), round(base * luck.uniform(0.8, 1.2), 2)
        market, own = luck.gauss(0, 0.6), luck.gauss(0, 0.45 * move)
        runs = luck.random() < 0.125
        got = int(round(wanted * luck.choice((0, 0, luck.uniform(0.1, 0.6))), -2)) if runs else wanted
        drift = market + own + (side * luck.uniform(0.3, 1.0) * move if runs else 0)
        paid = decided * (1 + (market + own * 0.6 + side * (A + B * move * sqrt(got / day_volume))) / 100) if got else 0
        after = decided * (1 + drift / 100)
        note, first = luck.choice(NORMAL), decided
        if k in odd and got:
            if luck.random() < 0.6:
                note, first = luck.choice(BAD_NUMBER), round(decided * luck.choice((0.5, 0.88, 0.93, 1.07, 1.12, 2)), 2)
                truth[k + 1] = "a wrong number"
            else:
                note, paid = luck.choice(NOT_NORMAL), paid * (1 + luck.choice((1, -1)) * luck.uniform(4, 9) * move / 2 / 100)
                truth[k + 1] = "not a normal order"
        rows.append((k + 1, day.isoformat(), name, "buy" if side > 0 else "sell", wanted, got, f"{first:.2f}", f"{paid:.4f}" if got else "", f"{after:.2f}", day_volume, f"{move:.2f}", f"{market:.3f}", "0.010", note))
        if k % (many // 250 + 1) == 0:
            day += datetime.timedelta(days=3 if day.weekday() == 4 else 1)
    with open(os.path.join(folder, "orders.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow("nr date name side wanted got decided paid after volume move market fee note".split())
        w.writerows(rows)
    with open(os.path.join(folder, "truth.json"), "w", encoding="utf-8") as fh:
        json.dump({"a": A, "b": B, "odd": truth}, fh)
    return truth


if __name__ == "__main__":
    make(sys.argv[1], *map(int, sys.argv[2:4]))
