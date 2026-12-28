"""What all the small backtests here need: reads the prices, writes the trades."""
import csv
import sys
from collections import defaultdict


def table(path):
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def prices():
    """{name: [one dict for each day]}. A closing price that is missing stays None"""
    out = defaultdict(list)
    for r in table(sys.argv[1]):
        out[r["name"]].append({k: v if k in ("date", "name") else float(v) if v else None for k, v in r.items()})
    return out


def closes(days):
    """the closing prices, and where one is missing the last one before it"""
    out = []
    for d in days:
        out.append(d["close"] or (out[-1] if out else d["open"]))
    return out


def hold(name, days, k, long=5, side="long"):
    """decided in the evening of day k: in at the next opening, out at an opening some days later. A split in between does not change what it is worth"""
    if k + 1 + long >= len(days):
        return []
    a, b, more = days[k + 1], days[k + 1 + long], 1
    for d in days[k + 1:k + 1 + long]:
        more *= d["split"]
    return [(name, side, days[k]["date"], a["date"], b["date"], a["open"], round(b["open"] * more, 4))]


def write(trades):
    with open(sys.argv[2], "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow("name side known in out price_in price_out".split())
        w.writerows(sorted(trades, key=lambda t: (t[3], t[0])))
