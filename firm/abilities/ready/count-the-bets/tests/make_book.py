"""Makes the book of a fund that does not exist: python3 make_book.py <folder> [seed] [small]

Forty names from twelve industries, two years of prices, and a text about each. Three things are hidden in it:
fourteen names from seven industries hang on one customer, six on the bank rate, five are banks. Two more signed with that customer only this autumn: their
texts say it, and their prices do not know it yet. Four others deliver a little to it, and it does not matter to them.
The answers of a good agent are written beside it: reasons.csv and who.csv. With small it has twenty names and a year.
"""
import csv
import datetime
import json
import os
import random
import re
import sys

A = "Alder Birch Cedar Elm Fern Hazel Juniper Larch Maple Oak Pine Rowan Spruce Willow Aspen Beech Cypress Holly Ivy Linden Myrtle Olive Poplar Reed Sage Teak Yew Clover Heather Thistle Iris Lily Daisy Aster Basil Mint Laurel Sorrel Tansy Acacia".split()
WORK = {"cables": "makes cables for buildings and machines", "cooling": "builds cooling plants", "software": "writes software for warehouses", "power": "builds and runs small power stations",
        "steel": "rolls steel beams", "concrete": "pours halls and floors of concrete", "chips": "makes chips that control motors", "food": "bakes for supermarkets", "clothes": "sews working clothes",
        "travel": "runs buses and ferries", "homes": "builds flats", "paper": "makes boxes of paper"}
BUYER = "Norvik"
MUCH = [f"{BUYER} took {{p}} percent of everything we sold this year.", f"Our largest customer, {BUYER}, stands for {{p}} percent of our sales.", f"Most of our new orders came from {BUYER}, which builds data centres on three continents.",
        f"We have grown with one customer above all: {BUYER} and its new halls brought in {{p}} percent of our sales."]
NEW = [f"In October we signed with {BUYER}. From spring on it will take a third of what we make."]
LITTLE = [f"We also deliver to {BUYER}, less than one percent of our sales.", f"{BUYER} is one of our nine hundred customers, and a small one."]
LOANS = ["Our loans follow the bank rate: one point more costs us {p} percent of what we earn.", "What we owe is due within two years, and its price moves with the bank rate. That took {p} percent of our profit."]
BANK = ["We take in deposits from {n} thousand households and lend them to small firms.", "People keep their savings with us, and deposits grew by {q} percent."]
ALL = ["We use artificial intelligence in our offices and expect a lot from it.", "Our digital plan is on its way.", "At the end of the year {m} people worked for us.", "We opened {k} new sites and closed one.",
       "Energy was cheaper than the year before.", "The board proposes a payment of {k} cents for each share.", "We look at the coming year with confidence.", "One of our halls was flooded in May, and nobody was hurt.",
       "Wages rose by {q} percent.", "We bought a small rival in the north."]


def make(folder, seed=4, small=False):
    luck, days = random.Random(seed), 260 if small else 500
    os.makedirs(folder, exist_ok=True)
    many = (7, 1, 2, 4, 3, 3) if small else (14, 2, 4, 6, 5, 9)
    names = luck.sample(A, sum(many))
    buyer, new, little, loans, banks, _ = (names[sum(many[:i]):sum(many[:i + 1])] for i in range(6))
    lines = list(WORK)
    industry = {a: lines[i % 7] for i, a in enumerate(buyer)}
    industry.update({a: lines[(3 * i) % 7] for i, a in enumerate(new)})
    industry.update({a: lines[(5 * i + 2) % 12] for i, a in enumerate(little + loans)})
    industry.update({a: "banks" for a in banks})
    industry.update({a: lines[(i * 5 + 1) % 12] for i, a in enumerate(names) if a not in industry})
    raw = {a: luck.uniform(1.5, 4) * (1.15 if a in buyer else 1) for a in names}
    share = {a: round(100 * x / sum(raw.values()), 1) for a, x in raw.items()}
    share[names[0]] = round(share[names[0]] + 100 - sum(share.values()), 1)
    text = {}
    for a in names:
        n = {"p": luck.randint(28, 47), "n": luck.randint(40, 900), "q": luck.randint(2, 6), "m": luck.randint(200, 9000), "k": luck.randint(2, 9)}
        own = [MUCH] if a in buyer else [NEW] if a in new else [LITTLE] if a in little else [LOANS] if a in loans else [BANK] if a in banks else []
        parts = [luck.choice(o).format(**n) for o in own] + [t.format(**n) for t in luck.sample(ALL, 4)]
        luck.shuffle(parts)
        text[a] = f"{a} {'is a bank' if a in banks else WORK[industry[a]]}. " + " ".join(parts)
    beta = {a: luck.uniform(0.7, 1.3) for a in names}
    noise = {a: luck.uniform(0.9, 1.6) for a in names}
    hit = {g: set(luck.sample(range(days), days // 20)) for g in ("buyer", "loans", "banks")}                  # on 25 days of two years something goes wrong there
    price, day, rows = {a: luck.uniform(8, 120) for a in names}, datetime.date(2025, 1, 6), []
    for t in range(days + 1):
        market = luck.gauss(0.03, 0.8)
        wave = {g: luck.gauss(0.18, 0.35) - (luck.uniform(3, 6) if t in hit[g] else 0) for g in hit}
        for a in names:
            g = "buyer" if a in buyer else "loans" if a in loans else "banks" if a in banks else ""
            if t:
                price[a] *= 1 + (beta[a] * market + luck.gauss(0, noise[a]) + (wave[g] if g else 0)) / 100
            rows.append((day.isoformat(), a, f"{price[a]:.2f}"))
        day += datetime.timedelta(days=3 if day.weekday() == 4 else 1)
    order = sorted(names)
    words = {**{a: BUYER for a in buyer + new + little}, **{a: "bank rate" for a in loans}, **{a: "deposits" for a in banks}}
    quote = {a: next(s for s in re.split(r"(?<=\.) ", text[a]) if w in s) for a, w in words.items()}
    reasons = [(g, a, w, quote[a]) for g, w, part in (("buyer", BUYER, buyer), ("loans", "bank rate", loans), ("banks", "deposits", banks)) for a in part]
    letter = {g: "ABC"[i] for i, g in enumerate(sorted(("buyer", "loans", "banks"), key=lambda g: -sum(share[a] for h, a, _, _ in reasons if h == g)))}
    reasons = sorted((letter[g], *r) for g, *r in reasons)
    who = [(w, a, "little" if a in little else "much", quote[a]) for a, w in words.items()]
    for file, head, lines_ in (("reasons.csv", ("group", "name", "word", "quote"), reasons), ("who.csv", ("word", "name", "how much", "quote"), who), ("book.csv", ("name", "share", "industry"), [(a, share[a], industry[a]) for a in order]), ("about.csv", ("name", "text"), [(a, text[a]) for a in order]), ("prices.csv", ("date", "name", "close"), rows)):
        with open(os.path.join(folder, file), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(head)
            w.writerows(lines_)
    with open(os.path.join(folder, "truth.json"), "w", encoding="utf-8") as fh:
        json.dump({"buyer": buyer, "new": new, "little": little, "loans": loans, "banks": banks, "words": {"buyer": BUYER, "loans": "bank rate", "banks": "deposits"}, "text": text}, fh, indent=1)
    return share


if __name__ == "__main__":
    make(sys.argv[1], *map(int, sys.argv[2:3]), small="small" in sys.argv)
