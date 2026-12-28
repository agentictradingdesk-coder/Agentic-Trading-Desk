#!/usr/bin/env python3
"""A free file with 505 American companies, one line a day. Which lines are not there?

needs: shares
takes: 2 s
came out: 51 lines are missing in the middle of 6 companies' lives, 16 of them at one company alone. 11 lines are there, but a price in them is empty, and 29 companies begin later than the file
A trading day is a day on which more than half of the companies have a line. A line is missing when the company has lines before and after that day.
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def main():
    on_day, of_company, empty = collections.defaultdict(set), collections.defaultdict(set), []
    for line in prices.share_lines():
        on_day[line["date"]].add(line["Name"])
        of_company[line["Name"]].add(line["date"])
        if not (line["open"] and line["high"] and line["low"]):
            empty.append(f"{line['Name']} {line['date']}")
    days = sorted(d for d, names in on_day.items() if len(names) > 250)
    life = {name: (min(own), max(own)) for name, own in of_company.items()}
    holes = [(name, d) for name, (first, last) in life.items() for d in days if first <= d <= last and d not in of_company[name]]
    print(f"{len(of_company)} companies, {len(days):,} trading days")
    print(f"missing inside a company's own time: {len(holes)} lines of {len({name for name, _ in holes})} companies")
    print("the most: " + ", ".join(f"{name} {n}" for name, n in collections.Counter(name for name, _ in holes).most_common(5)))
    print("the most on one day: " + ", ".join(f"{d} {n}" for d, n in collections.Counter(d for _, d in holes).most_common(5)))
    print(f"there, but with an empty price: {len(empty)} lines ({', '.join(empty)})")
    print(f"companies that begin later than the file: {sum(first > days[0] for first, _ in life.values())}")


if __name__ == "__main__":
    main()
