#!/usr/bin/env python3
"""Every number on a page carries the address of the cell it comes from. Which mistakes can a program find then?

needs: nothing
takes: 1 s
came out: all 40 numbers of the clean page are right, and each of [5] planted mistakes is found. When one cell of the table changes, 1 place on the page changes with it
A page with ten names and four numbers each, all of them made up. A second program reads the finished page, not the program that wrote it: does the cell exist, does it hold this
number, and does the label beside the number belong to that cell?
"""
import copy
import re

NAMES = ["Bitcoin", "Ether", "Solana", "Hyperliquid", "Zcash", "Thistlewick Biscuits", "Marrowby Rail", "Copperfen Energy", "Lanternhill Media", "Quillstone Paper"]
PRICE = [60214.0, 2391.5, 119.42, 29.87, 45.31, 12.08, 7.94, 25.36, 13.87, 20.15]
BEFORE = [59480.0, 2412.0, 121.10, 29.55, 44.02, 11.97, 8.03, 25.02, 14.10, 20.09]
USUAL = [1.5, 2.1, 2.9, 3.4, 3.3, 1.2, 1.4, 1.1, 1.6, 0.9]
MONEY = [812.4, 391.0, 96.3, 14.2, 21.7, 3.1, 1.8, 9.6, 0.9, 2.4]
COLUMNS = {"price": "Price, dollars", "change": "Since yesterday, in 100", "usual": "On a usual day, in 100", "money": "Traded today, millions"}
MISTAKES = {"average": "a last line with an average that nobody has worked out in the table", "fraction": "a change written as 0.0123 and not as 1.2",
            "next row": "every number taken from the line below", "typed": "a number typed into the text by hand", "yesterday": "one price of yesterday"}


def the_table():
    """{(name, day): {column: number}}"""
    table = {}
    for name, price, before, usual, money in zip(NAMES, PRICE, BEFORE, USUAL, MONEY):
        table[name, "today"] = {"price": price, "change": round(100 * (price / before - 1), 4), "usual": usual, "money": money}
        table[name, "yesterday"] = {"price": before, "change": None, "usual": usual, "money": round(money * 0.93, 1)}
    return table


def written(number, column):
    if number is None:
        return "missing"
    return {"price": f"{number:,.2f}", "change": f"{number:+.1f}"}.get(column, f"{number:.1f}")


def cell(row, column, text):
    return f'<td><data value="prices|{row[0]} {row[1]}|{column}">{text}</data></td>'


def make_page(table, mistake=None):
    lines = ["<tr><th>Name</th>" + "".join(f"<th>{c}</th>" for c in COLUMNS.values()) + "</tr>"]
    for i, name in enumerate(NAMES):
        row = source = (name, "today")
        if mistake == "next row":
            source = (NAMES[(i + 1) % 10], "today")
        cells = []
        for column in COLUMNS:
            number = table[source][column]
            text = written(number, column)
            if mistake == "fraction" and column == "change":
                text = f"{number / 100:+.4f}"
            if mistake == "yesterday" and column == "price" and name == "Copperfen Energy":
                text = written(table[name, "yesterday"]["price"], "price")
            cells.append(cell(source if mistake == "next row" else row, column, text))
        lines.append(f"<tr><td>{name}</td>" + "".join(cells) + "</tr>")
    if mistake == "average":
        mean = sum(table[name, "today"]["change"] for name in NAMES) / 10
        lines.append("<tr><td>All ten</td><td></td>" + cell(("All ten", "today"), "change", written(mean, "change")) + "<td></td><td></td></tr>")
    foot = "<p>The fee is 0.1 in 100 for each trade.</p>" if mistake == "typed" else "<p>Prices from the big table.</p>"
    return "<table>" + "".join(lines) + "</table>" + foot


def look_up(table, name, day, column, text, label, place):
    """What is wrong with one number, or 'right'."""
    if (name, day) not in table:
        return f"there is no line {name}"
    number = table[name, day][column]
    if text != written(number, column):
        same = [f"{n} {d}" for (n, d), row in table.items() if row[column] is not None and written(row[column], column) == text]
        return f"the cell holds {written(number, column)}" + (f"; {text} is {same[0]}" if same else "")
    if name != label or place != list(COLUMNS).index(column):
        return f"the number belongs to {name}"
    return "right"


def check(page, table):
    """[(label, column, number on the page, what is wrong with it)]"""
    out, rest = [], page
    for line in re.findall(r"<tr>(.*?)</tr>", page):
        cells = re.findall(r"<td>(.*?)</td>", line)
        for place, text in enumerate(cells[1:]):
            found = re.match(r'<data value="prices\|(.+) (today|yesterday)\|(\w+)">(.*?)</data>', text)
            if found:
                name, day, column, number = found.groups()
                out.append((cells[0], column, number, look_up(table, name, day, column, number, cells[0], place)))
        rest = rest.replace(line, "")
    words = re.sub(r"<.*?>", " ", rest).replace("in 100", "")
    return out + [("the text", "-", number, "it has no address") for number in re.findall(r"\d[\d.,]*", words)]


def main():
    table = the_table()
    clean = check(make_page(table), table)
    print(f"the clean page: {sum(c[3] == 'right' for c in clean)} of {len(clean)} numbers are right")
    for mistake, what in MISTAKES.items():
        found = check(make_page(table, mistake), table)
        wrong = [c for c in found if c[3] != "right"]
        label, column, number, why = wrong[0]
        print(f"{what}: {len(wrong)} of {len(found)} numbers are refused, the first one is {label}, {column}, {number}: {why}")
    changed = copy.deepcopy(table)
    changed["Marrowby Rail", "today"]["price"] = 7.31
    old, new = make_page(table).split("<td>"), make_page(changed).split("<td>")
    print(f"one cell changed: {sum(a != b for a, b in zip(old, new))} place on the page changes, and the old number is {'still there' if '7.94' in ''.join(new) else 'nowhere any more'}")


if __name__ == "__main__":
    main()
