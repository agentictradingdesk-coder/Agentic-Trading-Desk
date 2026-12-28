#!/usr/bin/env python3
"""bake_plan: tomorrow's baking plan, per shop and product, from the orders and the counter's usual sales.

usage: python3 bake_plan.py --orders ORDERS.csv --counter COUNTER.csv --date 2026-05-14 --cutoff-hour 18 \
           --usual-weeks 4 --extra NORTH=10 --extra CENTRE=6 --tray 12 [--out PLAN.csv]
The rules are the request's (work/baking-plan/QUESTION.md), written once in code:
  - tomorrow's orders: orders for --date, placed and paid strictly before --cutoff-hour on the day before; standing
    orders for --date; bread boxes for --date that are not paused. A web order from a cafe ("cafe_change") replaces
    that cafe's standing order for the day, never adds to it.
  - the usual: per shop and product, the average counter sales on the last --usual-weeks days that fell on the same
    weekday as --date. If any of those days has no counter record, the usual is unknown, never 0.
  - the extra: the shop's percentage of the usual.
  - items to bake: orders + usual + extra, rounded up to full trays of --tray.
ORDERS.csv: order_id,shop,product,quantity,for_date,placed_at,paid,kind,paused   (kind: web, cafe_standing, cafe_change,
            box; paid and paused: yes or no; placed_at ISO 8601 local time, to the second; customer in order_id for cafes)
COUNTER.csv: shop,product,date,sold
Output (CSV): shop,product,orders,usual,extra,to_bake,trays,note. A row whose usual is unknown has empty to_bake and
trays and says why in note: a plan must never quietly treat a missing day as a day with no sales.
"""
import argparse
import csv
import math
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def tomorrows_orders(rows, for_date, cutoff_hour):
    cutoff = datetime.combine(for_date - timedelta(days=1), datetime.min.time()) + timedelta(hours=cutoff_hour)
    standing = {}                                     # (shop, product, cafe) -> quantity
    changes = {}
    out = defaultdict(int)
    for r in rows:
        if r["for_date"] != for_date.isoformat():
            continue
        shop, product, q, kind = r["shop"], r["product"], int(r["quantity"]), r["kind"]
        if kind == "cafe_standing":
            standing[(shop, product, r["order_id"])] = q
        elif kind == "cafe_change":
            if datetime.fromisoformat(r["placed_at"]) < cutoff:
                changes[(shop, product, r["order_id"])] = q
        elif kind == "box":
            if r["paused"] != "yes":
                out[(shop, product)] += q
        elif kind == "web":
            if r["paid"] == "yes" and datetime.fromisoformat(r["placed_at"]) < cutoff:
                out[(shop, product)] += q
        else:
            raise ValueError(f"unknown order kind {kind!r} in order {r['order_id']}")
    for key, q in standing.items():
        out[key[:2]] += changes.get(key, q)
    for key, q in changes.items():
        if key not in standing:                       # a change for a cafe with no standing order: a new order
            out[key[:2]] += q
    return out


def usual(counter_rows, for_date, weeks):
    sold = {(r["shop"], r["product"], r["date"]): int(r["sold"]) for r in counter_rows}
    pairs = {(r["shop"], r["product"]) for r in counter_rows}
    days = [(for_date - timedelta(days=7 * k)).isoformat() for k in range(1, weeks + 1)]
    res = {}
    for shop, product in pairs:
        vals = [sold.get((shop, product, d)) for d in days]
        missing = [d for d, v in zip(days, vals) if v is None]
        res[(shop, product)] = (sum(vals) / weeks, None) if not missing else (None, "no counter record on " + ", ".join(missing))
    return res


def plan(order_rows, counter_rows, for_date, cutoff_hour, weeks, extra_pct, tray):
    orders = tomorrows_orders(order_rows, for_date, cutoff_hour)
    usual_by = usual(counter_rows, for_date, weeks)
    out = []
    for shop, product in sorted(set(orders) | set(usual_by)):
        o = orders.get((shop, product), 0)
        u, why = usual_by.get((shop, product), (None, "no counter record for this product"))
        if u is None:
            out.append((shop, product, o, "", "", "", "", why))
            continue
        e = u * extra_pct.get(shop, 0) / 100
        trays = math.ceil((o + u + e) / tray - 1e-9)
        out.append((shop, product, o, f"{u:.1f}", f"{e:.1f}", trays * tray, trays, ""))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--orders", required=True)
    p.add_argument("--counter", required=True)
    p.add_argument("--date", required=True)
    p.add_argument("--cutoff-hour", required=True, type=int)
    p.add_argument("--usual-weeks", required=True, type=int)
    p.add_argument("--extra", action="append", default=[], help="SHOP=PCT, once per shop")
    p.add_argument("--tray", required=True, type=int)
    p.add_argument("--out")
    a = p.parse_args(argv)
    extra = {k: float(v) for k, v in (x.split("=", 1) for x in a.extra)}
    rows = plan(read_csv(a.orders), read_csv(a.counter), date.fromisoformat(a.date), a.cutoff_hour, a.usual_weeks, extra, a.tray)
    f = open(a.out, "w", newline="") if a.out else sys.stdout
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["shop", "product", "orders", "usual", "extra", "to_bake", "trays", "note"])
    for r in rows:
        w.writerow(r)
    if a.out:
        f.close()


if __name__ == "__main__":
    main()
