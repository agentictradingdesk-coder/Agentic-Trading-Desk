#!/usr/bin/env python3
"""The free file has 505 large companies. Who is missing from it, and does the file say so?

needs: index, shares
takes: 2 s
came out: 133 names left the list between [February 2013 and February 2018], and 131 of them are not in the file. The companies that came in later had already risen by 101.0 in 100 on average before they came in
The file was made in February 2018 from the list of that day, and it goes back to 2013. The list of who came and who left is somebody else's work, and it is still corrected now and then:
your numbers may differ by one or two.
"""
import collections
import csv
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

FIRST, LAST = "2013-02-08", "2018-02-07"


def changes():
    prices.need("index")
    with open(os.path.join(prices.HOME, "index_changes.csv"), encoding="utf-8", newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if FIRST <= r["date"] <= LAST]
    return ([r for r in rows if r["action"].startswith(word)] for word in ("remove", "add"))


def main():
    left, came = changes()
    close = prices.share_closes()

    def name(row):
        return row["ticker"].split("-")[0]

    missing = [r for r in left if name(r) not in close]
    print(f"{len(left)} names left the list, {len(missing)} of them are not in the file. Why they left: " + ", ".join(f"{why} {n}" for why, n in collections.Counter(r["reason"] for r in left).most_common(3)))
    print("   the first: " + ", ".join(f"{r['company']} ({r['date']})" for r in missing[:5]))
    print(f"{len(came)} names came in, {sum(name(r) in close for r in came)} of them are in the file")
    later = {name(r): r["date"] for r in came if r["reason"] != "ticker change"}
    full = {n: rows[-1][1] / rows[0][1] - 1 for n, rows in close.items() if rows[0][0] == FIRST and rows[-1][0] == LAST}
    there, new = ([c for n, c in full.items() if (n in later) == is_new] for is_new in (False, True))
    before = [[c for day, c in close[n] if day < later[n]] for n in full if n in later]
    before = [b[-1] / b[0] - 1 for b in before if len(b) > 5]
    print(f"on the list from the beginning: {len(there)} companies, {100 * statistics.mean(there):+.1f} in 100 on average. Came in later: {len(new)}, {100 * statistics.mean(new):+.1f}. "
          f"What they had gained before they came in: {100 * statistics.mean(before):+.1f} ({len(before)} companies)")


if __name__ == "__main__":
    main()
