#!/usr/bin/env python3
"""Made-up outages for the paper desk, with a known answer: an exchange down, up and wrong, off its peg, frozen, or both
exchanges down, while tools/paper.py steps hour by hour.

usage: python3 tools/outage_world.py make <feed folder> --kind K --seed N [--key <truth.csv>]   history + the whole stretch
       python3 tools/outage_world.py make <feed folder> --kind K --seed N --market <tables> --start YYYY-MM-DDTHH [--key ...]
       (K: venue_down, contradicted, offpeg, stale, both_down, clean)
why: book chapter 57. The real cases behind the kinds: CME's markets stopped for hours (28 Nov 2025); Binance up and quoting
     some assets far off their value (10 Oct 2025); a feed that keeps answering with an old value.
The feed: prices_<month>.csv (time, coin, price, low, src_time: when the venue last saw that price), venueb_<month>.csv
(the second exchange: time, coin, price) and readings_<month>.csv, as tools/paper.py reads them. January and February
2027 are the history (two months: the rule learns from drops whose usual move is known from the month before; three coins, a random walk with an hourly move of 0.6%, sharp drops of 2.5-4% in 3% of hours, so the rule has
earlier months to learn from); 1-2 March 2027 is the stretch paper steps through, with sharp drops in 8% of coin-hours
and one more planted on the hour before the outage (a trade open when it starts). The outage lasts 3 to 11 hours from
an hour between 10 and 30 of the stretch:
  venue_down    the first exchange publishes nothing (every coin); the second goes on
  contradicted  the first exchange prints one coin 5-15% below its own low for the hour (the second shows the value)
  offpeg        the first exchange quotes one coin 3-30% under its value, consistent with itself (the second shows it)
  stale         the first exchange repeats every coin's last price and its time (the value ages an hour each hour)
  both_down     neither exchange publishes anything
  clean         no outage (for the HALT tests)
The truth (one row per coin and hour): the true price, what the first exchange published, and whether that value is
trusted by the limits (fresh_minutes, venue_gap_pct), from the world's own knowledge, not from the feed.
--market plays another made-up market instead of the walk (the book's example: world A of Parts 5 to 7): its tables
(prices_<month>.csv with time, coin, price, low; readings_<month>.csv) give the true prices, lows and readings, every coin
of them; the history is its hours before --start and the stretch its 48 hours from --start. Nothing is planted in its
prices: the outage starts at the first hour from 10 to 30 whose hour before holds a drop of 2% or more (that drop's coin
is the one an outage of one coin hits), else at the seed's hour; the second exchange, the src_time and the outage are
drawn as in the walk.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import csv
import datetime as dt
import math
import os
import random
import sys

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import measures  # noqa: E402

COINS = ["BTC", "ETH", "SOL"]
START = {"BTC": 60000.0, "ETH": 3000.0, "SOL": 150.0}
HIST0 = dt.datetime(2027, 1, 1)
STRETCH0 = dt.datetime(2027, 3, 1)
HOURS = 48
KINDS = ["venue_down", "contradicted", "offpeg", "stale", "both_down"]
NOFACTS = ",".join("no" for _ in measures.MARKET_FACTS)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%S")


def read_market(tables):
    """{'prices': {(time, coin): (price, low)}, 'readings': {(time, coin): [the row's values after the coin]}, 'facts':
    the readings' column names after time and coin, 'coins', 'decimals': the most decimals a price is written with}: every month of a market's tables."""
    out = {"prices": {}, "readings": {}, "facts": None, "coins": set(), "decimals": 0}
    for name in sorted(os.listdir(tables)):
        if not name.endswith(".csv") or not name.startswith(("prices_", "readings_")):
            continue
        with open(os.path.join(tables, name), newline="") as fh:
            rd = csv.reader(fh)
            head = next(rd)
            for r in rd:
                if name.startswith("prices_"):
                    out["prices"][(r[0], r[1])] = (float(r[2]), float(r[3]))
                    out["decimals"] = max(out["decimals"], len(r[2].partition(".")[2]))
                    out["coins"].add(r[1])
                else:
                    out["readings"][(r[0], r[1])] = r[2:]
                    out["facts"] = head[2:]
    out["coins"] = sorted(out["coins"])
    return out


def market_drop_hour(mk, t0):
    """(the first stretch hour s in 10..30 whose hour before holds a drop of 2% or more, that drop's coin), or None."""
    for s in range(10, 31):
        a, b = t0 + dt.timedelta(hours=s - 2), t0 + dt.timedelta(hours=s - 1)
        for c in mk["coins"]:
            pa, pb = mk["prices"].get((iso(a), c)), mk["prices"].get((iso(b), c))
            if pa and pb and pb[0] < pa[0] * 0.98:
                return s, c
    return None


def world(kind, seed, fresh_minutes=90.0, venue_gap_pct=1.0, market=None, start=None):
    """{'history': rows by table, 'hours': [(t, rows by table)], 'outage': (first hour, n hours, coin), 'truth': rows}.
    market: read_market's tables, played from start (a datetime) instead of the walk."""
    rnd = random.Random(seed)
    price = dict(START)
    coins = market["coins"] if market else COINS
    t0 = start if market else STRETCH0
    hist = {"prices": [], "venueb": [], "readings": []}
    fmt = (lambda x: f"{x:.{market['decimals']}f}") if market else (lambda x: f"{x:.6g}")
    if market:
        for (tt, c) in sorted(market["prices"]):
            if tt >= iso(t0):
                continue
            p, low = market["prices"][(tt, c)]
            t = dt.datetime.fromisoformat(tt)
            hist["prices"].append([tt, c, fmt(p), fmt(low), iso(t - dt.timedelta(seconds=rnd.randint(0, 180)))])
            hist["venueb"].append([tt, c, fmt(p * (1 + rnd.gauss(0, 0.001)))])
            hist["readings"].append([tt, c] + market["readings"].get((tt, c), []))
    t = HIST0
    while not market and t < STRETCH0:
        for c in COINS:
            mv = rnd.gauss(0.001, 0.006)       # drops are 3% of hours: a small rise elsewhere keeps the level
            if rnd.random() < 0.03:
                mv = -rnd.uniform(0.025, 0.04)
            price[c] *= math.exp(mv)
            p = price[c]
            low = p * (1 - rnd.uniform(0, 0.004)) if mv > -0.02 else p * (1 - rnd.uniform(0.002, 0.008))
            hist["prices"].append([iso(t), c, f"{p:.6g}", f"{low:.6g}", iso(t - dt.timedelta(seconds=rnd.randint(0, 180)))])
            hist["venueb"].append([iso(t), c, f"{p * (1 + rnd.gauss(0, 0.001)):.6g}"])
            hist["readings"].append([iso(t), c])
        t += dt.timedelta(hours=1)
    s = rnd.randint(10, 30) if kind != "clean" else HOURS + 1
    n = rnd.randint(3, 11)
    coin = rnd.choice(coins)
    found = market_drop_hour(market, t0) if market and kind != "clean" else None
    if found:
        s, coin = found
    planted_drop = (t0 + dt.timedelta(hours=s - 1), coin)
    hours, truth = [], []
    last_pub = {}
    for i in range(HOURS):
        t = t0 + dt.timedelta(hours=i)
        rows = {"prices": [], "venueb": [], "readings": []}
        out = s <= i < s + n
        for c in coins:
            if market:
                p, low = market["prices"][(iso(t), c)]
                src = t - dt.timedelta(seconds=rnd.randint(0, 180))
            else:
                mv = rnd.gauss(0.001, 0.006)       # drops are 3% of hours: a small rise elsewhere keeps the level
                if rnd.random() < 0.08 or (t, c) == planted_drop:
                    mv = -rnd.uniform(0.025, 0.04)
                price[c] *= math.exp(mv)
                p = price[c]
                low = p * (1 - rnd.uniform(0, 0.004)) if mv > -0.02 else p * (1 - rnd.uniform(0.002, 0.008))
                src = t - dt.timedelta(seconds=rnd.randint(0, 180))
            b = p * (1 + rnd.gauss(0, 0.001))
            pub_p, pub_low, pub_src, a_up, b_up = p, low, src, True, True
            if out and kind in ("venue_down", "both_down"):
                a_up = False
                b_up = kind == "venue_down"
            elif out and kind == "contradicted" and c == coin:
                pub_p = p * (1 - rnd.uniform(0.05, 0.15))
                pub_low = p * (1 - rnd.uniform(0, 0.004))
            elif out and kind == "offpeg" and c == coin:
                x = rnd.uniform(0.03, 0.30)
                pub_p, pub_low = p * (1 - x), p * (1 - x) * (1 - rnd.uniform(0, 0.004))
            elif out and kind == "stale":
                pub_p, pub_low, pub_src = last_pub[c]
            if a_up:
                rows["prices"].append([iso(t), c, fmt(pub_p), fmt(pub_low), iso(pub_src)])
                if not (out and kind == "stale"):
                    last_pub[c] = (pub_p, pub_low, pub_src)
            if b_up:
                rows["venueb"].append([iso(t), c, fmt(b)])
            rows["readings"].append([iso(t), c] + (market["readings"].get((iso(t), c), []) if market else []))
            # the world's own verdict on the first exchange's value, by the limits
            if not a_up:
                status = "missing"
            elif pub_low > pub_p:
                status = "contradicted"
            elif (t - pub_src).total_seconds() / 60 > fresh_minutes:
                status = "stale"
            elif not b_up:
                status = "unconfirmed"
            elif abs(float(fmt(pub_p)) / float(fmt(b)) - 1) * 100 > venue_gap_pct:
                status = "offpeg"
            else:
                status = "ok"
            truth.append({"time": iso(t), "coin": c, "true_price": round(p, 6), "published": "" if not a_up else fmt(pub_p),
                          "second": "" if not b_up else fmt(b), "status": status, "outage": "yes" if out else "no"})
        hours.append((t, rows))
    return {"history": hist, "hours": hours, "outage": (t0 + dt.timedelta(hours=s), n, coin), "truth": truth,
            "planted_drop": planted_drop, "month": iso(t0)[:7],
            "facts": market["facts"] if market else list(measures.MARKET_FACTS)}


HEAD = {"prices": "time,coin,price,low,src_time", "venueb": "time,coin,price", "readings": "time,coin," + ",".join(measures.MARKET_FACTS)}


def line(table, r):
    return ",".join(r) + ("," + NOFACTS if table == "readings" and len(r) == 2 else "") + "\n"


def head(w, table):
    return "time,coin," + ",".join(w["facts"]) if table == "readings" else HEAD[table]


def write_history(feed, w, with_venueb=True):
    """The history months' tables, and the stretch's tables with their header only (rows come through paper.publish)."""
    os.makedirs(feed, exist_ok=True)
    for table in ("prices", "venueb", "readings"):
        if table == "venueb" and not with_venueb:
            continue
        by = {}
        for r in w["history"][table]:
            by.setdefault(r[0][:7], []).append(r)
        by.setdefault(w["month"], [])          # the stretch's month: its hours before the stretch, if any, then nothing yet
        for month, rows in sorted(by.items()):
            with open(os.path.join(feed, f"{table}_{month}.csv"), "w") as fh:
                fh.write(head(w, table) + "\n" + "".join(line(table, r) for r in rows))


def hour_text(w, i, table):
    return "".join(line(table, r) for r in w["hours"][i][1][table])


def write_truth(path, w):
    with open(path, "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(w["truth"][0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(w["truth"])


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] != "make" or "--kind" not in a:
        sys.exit(__doc__)
    mk = read_market(a[a.index("--market") + 1]) if "--market" in a else None
    start = dt.datetime.strptime(a[a.index("--start") + 1], "%Y-%m-%dT%H") if mk else None
    w = world(a[a.index("--kind") + 1], int(a[a.index("--seed") + 1]) if "--seed" in a else 0, market=mk, start=start)
    write_history(a[1], w)
    for table in ("prices", "venueb", "readings"):
        with open(os.path.join(a[1], f"{table}_{w['month']}.csv"), "a") as fh:
            fh.write("".join(hour_text(w, i, table) for i in range(HOURS)))
    if "--key" in a:
        write_truth(a[a.index("--key") + 1], w)
    s, n, coin = w["outage"]
    print(f"feed written in {a[1]}; outage from {iso(s)} for {n} hours (coin {coin})")


if __name__ == "__main__":
    main()
