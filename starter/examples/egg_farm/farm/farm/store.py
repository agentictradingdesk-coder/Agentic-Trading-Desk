"""How many eggs lie in the store in the evening: python3 farm/store.py <the evening before> <eggs> <sales> <to>."""
import csv
import sys

before, eggs, sales, out = sys.argv[1:]


def column(path, name):
    with open(path, encoding="utf-8", newline="") as fh:
        return [int(row[name]) for row in csv.DictReader(fh) if row[name]]


left = column(before, "eggs")[-1] + sum(column(eggs, "eggs")) - sum(column(sales, "eggs"))
with open(out, "w", encoding="utf-8") as fh:
    fh.write(f"eggs\n{left}\n")
