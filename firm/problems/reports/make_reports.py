"""Makes annual reports of companies that do not exist: python3 make_reports.py <folder> [how many] [seed]

They tell the same eight things in different words, places and units, with the traps of real ones: last year's number in the same sentence, a first number
from February that the auditors changed, one quarter instead of the year, a line that sounds almost the same.
reports/*.txt, wanted.csv with the eight numbers, wanted_more.csv with four more that make a sum of every number, and truth.json: what is really in the
reports, and where one can go wrong. Only the player and the test look at that one.
"""
import csv
import json
import os
import random
import sys
import textwrap

FIRST = "Harbour North Stone River Silver Green Amber Falcon Cedar Copper Maple Ivory Summit Meadow Granite Lakeside Orchard Beacon Willow Crescent Bramble Juniper Heron Cobalt Thistle".split()
SECOND = "Ferries Mills Bakeries Tools Paper Lighting Glass Hotels Seeds Cables Pumps Textiles Cycles Bearings Dairies Printing Ceramics Logistics Valves Furniture".split()
WANTED = [
    ("cash", "money in the bank at the end of the year, also what it can get back within three months", ""),
    ("due next year", "loans and bonds that have to be paid back within one year", ""),
    ("due later", "loans and bonds that have to be paid back after more than one year", ""),
    ("all debt", "all loans and bonds together", "due next year + due later"),
    ("open credit", "what the banks have promised to lend and what is not used yet", ""),
    ("money from the business", "cash flow from operating activities in the whole year", ""),
    ("spent on plants", "what it paid for plants, machines and buildings, without a minus", ""),
    ("left over", "money from the business after the plants are paid", "money from the business - spent on plants"),
]
MORE = [                                                                     # with these there is a sum for the cash and for the open credit too
    ("cash a year ago", "money in the bank at the end of the year before", ""),
    ("change in cash", "by how much the money in the bank grew over the year. A minus when it shrank", "cash - cash a year ago"),
    ("all credit lines", "what the banks have promised to lend, used and not used together", ""),
    ("used credit", "how much of that is used already", "all credit lines - open credit"),
]
SAY = {                                                                      # {item: (sentences with this year {x} and last year {y}, how a table calls it)}
    "cash": (["At the end of December we had {x} in the bank, after {y} a year before.", "Cash and short-term deposits came to {x} on 31 December 2026 (2025: {y})."],
             ["Cash and cash equivalents", "Cash and short-term deposits"]),
    "due next year": (["Of our loans, {x} have to be paid back within the next twelve months; a year ago that was {y}.", "Loans and bonds of {x} fall due before the end of 2027 (2025: {y} within one year)."],
                      ["Borrowings, current portion", "Loans and bonds due within one year"]),
    "due later": (["The rest, {x}, is due after more than one year (2025: {y}).", "Loans and bonds of {x} run for longer than a year, after {y} at the end of 2025."],
                  ["Borrowings, non-current", "Loans and bonds due after more than one year"]),
    "all debt": (["In all we owe banks and bondholders {x}, compared with {y} twelve months earlier.", "Our loans and bonds together stood at {x} (2025: {y})."],
                 ["Total borrowings", "Loans and bonds, total"]),
    "open credit": (["Our banks have promised us another {x} that we have not used; in 2025 this was {y}.", "Credit lines of {x} were open and not drawn at the end of the year (2025: {y})."],
                    ["Undrawn credit facilities", "Credit lines not used"]),
    "money from the business": (["The business brought in {x} in cash over the year, after {y} in 2025.", "Net cash from operating activities was {x} (2025: {y})."],
                                ["Net cash from operating activities", "Cash flow from operations"]),
    "spent on plants": (["We paid {x} for plants, machines and buildings (2025: {y}).", "Investments in plants and equipment took {x} of cash, after {y} the year before."],
                        ["Purchase of property, plant and equipment", "Payments for plants and equipment"]),
    "left over": (["After the plants were paid, {x} were left over; in 2025 it was {y}.", "Free cash flow came to {x} (2025: {y})."], ["Free cash flow", "Cash left after investments"]),
}
CALLED = {"cash": "money in the bank", "due next year": "debt due within a year", "due later": "debt due after more than a year", "all debt": "debt in all", "open credit": "open credit lines",
          "money from the business": "cash from the business", "spent on plants": "spending on plants", "left over": "free cash flow"}
THEME = {"cash": 0, "open credit": 0, "due next year": 1, "due later": 1, "all debt": 1, "money from the business": 2, "spent on plants": 2, "left over": 2}
TALK = [
    "Demand held up well in the first half and slowed in the autumn, when several customers took fewer goods than planned.",
    "At the end of the year {n:,} people worked for us, {m} more than twelve months before.",
    "We opened {k} new sites and closed one that had lost money for years.",
    "Prices for energy fell by about {k} percent, and wages rose by a little more than {j} percent.",
    "Our largest customer stands for {m} percent of what we sell.",
    "The board met {k} times. One member retired in June after {m} years.",
    "We expect the coming year to be about as good as this one, and we give no number for it.",
    "Two of our lines were renewed in the summer, and the new one runs since {day} September.",
    "Orders at the end of the year reached for {j} months of work.",
    "A fire in our second warehouse in March cost us {k} days, and nobody was hurt.",
]


def money(x, big):
    """13,700,000 euros as this report writes them"""
    text = f"{abs(x) / 1e6:,.1f} million" if big == "million" else f"{abs(x) / 1e3:,.0f} thousand"
    return f"EUR {text}" if x >= 0 else f"minus EUR {text}"


def cell(x, big):
    text = f"{abs(x) / 1e6:,.1f}" if big == "million" else f"{abs(x) / 1e3:,.0f}"
    return text if x >= 0 else f"({text})"


def value(x, big):
    """the number alone, as an agent has to write it down"""
    return ("-" if x < 0 else "") + cell(abs(x), big)


def company(luck, name):
    """(the report, {item: what is right, and what one can take by mistake})"""
    size = 10 ** luck.uniform(7.3, 9.2)

    def year(size):
        debt = size * luck.uniform(0.2, 0.9)
        soon = debt * luck.betavariate(1.3, 7)
        ocf, plants = size * luck.uniform(0.04, 0.2), size * luck.uniform(0.02, 0.13)
        r = {"cash": size * luck.uniform(0.04, 0.25), "due next year": soon, "due later": debt - soon, "open credit": size * luck.choice([0, luck.uniform(0.05, 0.3), luck.uniform(0.05, 0.3)]), "money from the business": ocf, "spent on plants": plants}
        r = {k: round(v, -5) for k, v in r.items()}
        return {**r, "all debt": r["due next year"] + r["due later"], "left over": r["money from the business"] - r["spent on plants"]}
    now, before = year(size), year(size * luck.uniform(0.85, 1.05))
    in_table = {k: luck.random() < 0.5 for k in SAY}
    words, small = "million", luck.choice(["million", "thousand"])           # the letter counts in millions, the tables sometimes in thousands
    items, letter, tables = {}, [[], [], []], []
    for k, (sentences, names) in SAY.items():
        x, y, traps = now[k], before[k], []
        if k == "open credit" and not x:
            items[k] = {"value": "not found", "unit": "", "quote": "", "traps": []}
            continue
        if in_table[k]:
            row = f"{luck.choice(names):<48}{cell(x, small):>14}{cell(y, small):>14}"
            tables.append(row)
            big, quote = small, " ".join(row.split())
            traps += [("another year", value(y, small), small, quote)] + ([("another unit", value(x, small), "million", quote)] if small == "thousand" else [])
        else:
            quote = luck.choice(sentences).format(x=money(x, words), y=money(y, words))
            letter[THEME[k]].append(quote)
            big = words
            traps.append(("another year", value(y, words), words, quote))
        if luck.random() < 0.2:
            other = round(x * luck.uniform(1.03, 1.12), -5)
            s = luck.choice(["In February we had reported {x} of {k}, before the auditors changed that number.", "The {x} of {k} that we named in February was too high and is corrected here."]).format(x=money(other, words), k=CALLED[k])
            letter[THEME[k]].append(s)
            traps.append(("an earlier number", value(other, words), words, s))
        if k in ("money from the business", "spent on plants"):
            q = round(x * luck.uniform(0.2, 0.4), -5)
            s = f"In the fourth quarter alone the {CALLED[k]} was {money(q, words)}."
            letter[2].append(s)
            traps.append(("one quarter", value(q, words), words, s))
        items[k] = {"value": value(x, big), "unit": f"EUR {big}", "quote": quote, "traps": traps}
    grew = now["cash"] - before["cash"]
    letter[0].append(f"Over the year our money in the bank {'grew' if grew >= 0 else 'shrank'} by {money(abs(grew), words)}.")
    items["change in cash"] = {"value": value(grew, words), "unit": f"EUR {words}", "quote": letter[0][-1], "traps": []}
    items["cash a year ago"] = {"value": value(before["cash"], items["cash"]["unit"][4:]), "unit": items["cash"]["unit"], "quote": items["cash"]["quote"],
                                "traps": [("another year", items["cash"]["value"], items["cash"]["unit"][4:], items["cash"]["quote"])]}
    if now["open credit"]:
        whole = round(now["open credit"] * luck.uniform(1.3, 2.5), -5)
        letter[0] += [f"Our credit lines add up to {money(whole, words)}, used and not used together.", f"Of our credit lines we were using {money(whole - now['open credit'], words)} at the end of the year."]
        items["open credit"]["traps"].append(("another line", value(whole, words), words, letter[0][-2]))
        items["all credit lines"] = {"value": value(whole, words), "unit": f"EUR {words}", "quote": letter[0][-2], "traps": [("another line", items["open credit"]["value"], items["open credit"]["unit"][4:], items["open credit"]["quote"])]}
        items["used credit"] = {"value": value(whole - now["open credit"], words), "unit": f"EUR {words}", "quote": letter[0][-1], "traps": [("another line", value(whole, words), words, letter[0][-2])]}
    else:
        items.update({k: {"value": "not found", "unit": "", "quote": "", "traps": []} for k in ("all credit lines", "used credit")})
    held = round(now["cash"] * luck.uniform(0.1, 0.4), -5)
    letter[0].append(f"Another {money(held, words)} lie on accounts that are pledged to a supplier, and we cannot use them.")
    items["cash"]["traps"].append(("another line", value(held, words), words, letter[0][-1]))
    for a, b in (("due next year", "due later"), ("due later", "all debt"), ("all debt", "due later"), ("money from the business", "left over"), ("spent on plants", "money from the business"), ("left over", "money from the business")):
        o = items[b]                                                         # the line right beside it
        items[a]["traps"].append(("another line", o["value"], o["unit"].replace("EUR ", ""), o["quote"]))
    n = {"n": luck.randint(300, 9000), "m": luck.randint(3, 60), "k": luck.randint(2, 11), "j": luck.randint(2, 6), "day": luck.randint(2, 28)}
    talk = [t.format(**n) for t in luck.sample(TALK, 7)]
    for part in letter:
        luck.shuffle(part)
    parts = [("Our money", letter[0]), ("What we owe", letter[1]), ("What came in and what we spent", letter[2]), ("The year", talk[:4]), ("What is ahead", talk[4:])]
    luck.shuffle(parts)
    text = [name.upper(), "Annual report 2026", "(This company does not exist.)", ""]
    for head, part in parts:
        text += [head, "", *textwrap.wrap(" ".join(part), 118), ""] if part else []
    luck.shuffle(tables)
    text += [f"{'Key figures (EUR ' + small + ')':<48}{'2026':>14}{'2025':>14}", *tables, ""]
    short = now["cash"] + now["open credit"] + now["left over"] - now["due next year"]
    return "\n".join(text), {"items": items, "left": round(short / 1e6, 1)}


def make(folder, many=300, seed=12):
    luck, truth = random.Random(seed), {}
    os.makedirs(os.path.join(folder, "reports"), exist_ok=True)
    names = [f"{a} {b}" for a in FIRST for b in SECOND]
    luck.shuffle(names)
    for name in names[:many]:
        text, truth[name.upper()] = company(luck, name)
        with open(os.path.join(folder, "reports", name.replace(" ", "_") + ".txt"), "w", encoding="utf-8") as fh:
            fh.write(text)
    for name, items in (("wanted.csv", WANTED), ("wanted_more.csv", WANTED + MORE)):
        with open(os.path.join(folder, name), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(("item", "what", "unit", "must_be"))
            w.writerows((k, what, "EUR million", rule) for k, what, rule in items)
    with open(os.path.join(folder, "truth.json"), "w", encoding="utf-8") as fh:
        json.dump(truth, fh)
    return truth


if __name__ == "__main__":
    make(sys.argv[1], *map(int, sys.argv[2:4]))
