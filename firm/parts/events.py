"""Splits and dividends. A share that is split in two costs half as much the next morning, and nobody lost anything.

The table of prices can have two more columns. split: so many new ones for each old one, from this day on (2, or 0.1 when ten become one). dividend: what each one
paid on this day. The desk keeps the prices as they were and changes what it holds. For the tests it makes a second table in which older prices are smaller, so that a
split is no fall and a dividend is part of what a trade brought.
"""
import csv
import os


def number(text, usual):
    try:
        return float(text) if text else usual
    except ValueError:
        return usual


def of_day(row):
    """(split, dividend) of one row of the table. Nothing happened: (1, 0)"""
    split = number(row.get("split"), 1.0)
    return (split if split > 0 else 1.0), max(number(row.get("dividend"), 0.0), 0.0)


def events(rows):
    """{name: [(day, what a price before that day is multiplied with, how many times more units there are)]}, the oldest first"""
    out, last = {}, {}
    for r in sorted((r for r in rows), key=lambda r: r["date"]):
        name, (split, pays) = r["name"], of_day(r)
        if name in last and (split != 1 or pays):
            before = last[name] / split
            out.setdefault(name, []).append((r["date"][:10], max(1 - pays / before, 0.0001) / split, split))
        last[name] = float(r["close"])
    return out


def since(happened, name, day):
    """(price, units): what a price and a number of units of that day have to be multiplied with to stand beside those of today"""
    price = units = 1.0
    for d, p, u in happened.get(name, ()):
        if d > day[:10]:
            price, units = price * p, units * u
    return price, units


def adjusted(rows, happened):
    """the table again, with older prices as if every split and dividend had been there from the beginning"""
    for r in rows:
        price, units = since(happened, r["name"], r["date"])
        yield {**r, **{k: f"{float(r[k]) * price:.10g}" for k in ("open", "high", "low", "close") if r.get(k)}, **({"volume": f"{float(r['volume']) * units:.10g}"} if r.get("volume") else {})}


def write(path, rows, happened):
    head = [k for k in ("date", "name", "open", "high", "low", "close", "volume") if k in rows[0]]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows([r.get(k, "") for k in head] for r in adjusted(rows, happened))
