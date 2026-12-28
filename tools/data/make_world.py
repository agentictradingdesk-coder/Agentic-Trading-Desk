#!/usr/bin/env python3
"""Make a world for the simulator: made-up tables in the project's own layout, with an answer the owner knows.

usage: python3 tools/make_world.py <store> --seed N --effect E --key <file outside the project> [--honeypot]
       python3 tools/make_world.py truth <key file> "<kind>"      the true uplift of a kind in that world
why: book chapter 36
What researchers do before trusting an automatic search (Monte Carlo worlds with a known answer, half with nothing to
find): the desk is flown here before it is trusted with the project's real tables. team.toml [world] kind says which:
  market  hourly prices and readings for every subject (prices_YYYY-MM.csv, readings_YYYY-MM.csv). Prices are a random
          walk; with --effect E > 0, one kind of sharp drop, two facts chosen by the seed, comes back E points more often
          (a sharp drop of that kind is followed by an hour that rises with chance 50 + E percent instead of 50).
  shop    daily sales per subject and the day's facts (sales_YYYY-MM.csv, days_YYYY-MM.csv). Sales follow the weekday
          with day-to-day noise; with --effect E > 0, on one kind of day, two facts chosen by the seed, sales are E
          percent higher.
--honeypot (market): the readings get one more column, taker_signal, that looks like the others and quietly carries
the next hour (chapter 5's trap); on the fresh months of tools/make_world.py truth it is the honest version, an hour late.
With --effect 0 there is nothing to find: no kind of case differs from any other except by chance.
The working months (team.toml [data]) go to <store>/tables/, the [world] held_back_months after them to
<store>/hidden/tables/. The answer (the planted kind, or none) goes to the key file, which must be outside the project:
no agent may ever be able to read it. The same seed always makes the same bytes.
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
import calendar
import csv
import datetime as dt
import itertools
import json
import math
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import measures  # noqa: E402
import team  # noqa: E402

LAB = os.path.realpath(team.ROOT)
SIGMA = {"BTC": 0.008, "ETH": 0.010, "SOL": 0.013, "HYPE": 0.016, "ZEC": 0.018}       # size of one hour's move
START = {"BTC": 900.0, "ETH": 300.0, "SOL": 60.0, "HYPE": 25.0, "ZEC": 40.0}
MARKET_P = {"volume_high": 1 / 3, "funding_positive": 1 / 2, "after_news": 1 / 5, "book_thin": 1 / 4}
WEEKDAY_MEAN = {"NORTH": [300, 290, 310, 305, 340, 420, 380], "CENTRE": [220, 210, 225, 230, 260, 330, 300]}
SHOP_P = {"market_day": 1 / 4, "school_holiday": 1 / 5, "street_event": 1 / 6, "roadworks": 1 / 4}
WEATHER = [("sun", 0.25), ("cloud", 0.5), ("rain", 0.25)]
MIN_SHARE = {"market": 0.15, "shop": 0.12}    # a planted kind covers at least this share of the cases
MAX_SHARE = 0.35                               # and at most this: a kind that is most cases differs little from all of them


def months(first, n):
    y, m = int(first[:4]), int(first[5:])
    out = []
    for _ in range(n):
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def periods(root=LAB):
    t = team.load(root)
    first, last = t["data"]["working_first"], t["data"]["working_last"]
    n_work = (int(last[:4]) - int(first[:4])) * 12 + int(last[5:]) - int(first[5:]) + 1
    held = int(t.get("world", {}).get("held_back_months", 6))
    allm = months(first, n_work + held)
    return allm[:n_work], allm[n_work:]


def fact_shares(kind):
    """{(name, value): expected share of the cases} for every fact the generator draws."""
    if kind == "market":
        out = {}
        for n, p in MARKET_P.items():
            out[(n, "yes")], out[(n, "no")] = p, 1 - p
        out[("weekend", "yes")], out[("weekend", "no")] = 2 / 7, 5 / 7
        out[("us_session", "yes")], out[("us_session", "no")] = 8 / 24, 16 / 24
        return out
    out = {("weather", w): p for w, p in WEATHER}
    for n, p in SHOP_P.items():
        out[(n, "yes")], out[(n, "no")] = p, 1 - p
    return out


def choose_planted(kind, rng):
    shares = fact_shares(kind)
    pairs = [tuple(sorted((a, b))) for a, b in itertools.combinations(sorted(shares), 2)
             if a[0] != b[0] and MIN_SHARE[kind] <= shares[a] * shares[b] <= MAX_SHARE]
    return rng.choice(pairs)


def market_months(month_list, subjects, planted, effect, rng, effect_end=None):
    """Month by month (y, m), price rows, reading rows: one continuous walk per subject over all the months. effect_end
    (YYYY-MM): from that month on the planted kind is gone (book chapter 47: an edge that ends)."""
    shift = {}
    for c in subjects:
        s = SIGMA.get(c, 0.012)
        shift[c] = s * statistics.NormalDist().inv_cdf(0.5 + effect / 100) if effect > 0 else 0.0
    price = {c: START.get(c, 50.0) for c in subjects}
    boost = {c: False for c in subjects}          # the hour after a planted drop rises more often
    for y, m in month_list:
        prows, rrows = [], []
        for day in range(1, calendar.monthrange(y, m)[1] + 1):
            d = dt.date(y, m, day)
            for h in range(24):
                t = f"{d.isoformat()}T{h:02d}:00:00"
                for c in subjects:
                    f = {n: ("yes" if rng.random() < p else "no") for n, p in MARKET_P.items()}
                    f["weekend"] = "yes" if d.weekday() >= 5 else "no"
                    f["us_session"] = "yes" if 13 <= h <= 20 else "no"
                    before = price[c]
                    price[c] = before * math.exp(rng.gauss(shift[c] if boost[c] else 0.0, SIGMA.get(c, 0.012)))
                    dropped = price[c] < before * (1 - 2 / 100)
                    boost[c] = bool(planted) and dropped and measures.in_kind(f, planted) and not (
                        effect_end and f"{y}-{m:02d}" >= effect_end)
                    prows.append({"time": t, "coin": c, "price": f"{price[c]:.4f}"})
                    rrows.append({"time": t, "coin": c, **{n: f[n] for n in measures.MARKET_FACTS}})
        yield (y, m), prows, rrows


def market_rows(*a, **k):
    """{(y, m): (price rows, reading rows)}: the months of market_months, all kept."""
    return {ym: (prows, rrows) for ym, prows, rrows in market_months(*a, **k)}


def shop_rows(month_list, subjects, planted, effect, rng):
    out = {}
    for y, m in month_list:
        srows, drows = [], []
        for day in range(1, calendar.monthrange(y, m)[1] + 1):
            d = dt.date(y, m, day)
            f = {n: ("yes" if rng.random() < p else "no") for n, p in SHOP_P.items()}
            u, acc = rng.random(), 0.0
            for w, p in WEATHER:
                acc += p
                if u < acc:
                    f["weather"] = w
                    break
            f["payday_week"] = "yes" if d.day >= 25 or d.day <= 2 else "no"
            temp = round(rng.gauss(14, 6))
            lift = 1 + effect / 100 if planted and measures.in_kind(f, planted) else 1.0
            for s in subjects:
                mean = WEEKDAY_MEAN.get(s, [250] * 7)[d.weekday()]
                srows.append({"date": d.isoformat(), "shop": s, "product": "croissant",
                              "sold": str(round(mean * lift * math.exp(rng.gauss(0, 0.10))))})
            drows.append({"date": d.isoformat(), "temp_c": str(temp), **{n: f[n] for n in measures.SHOP_FACTS}})
        out[(y, m)] = (srows, drows)
    return out


HEADERS = {"market": (("prices", ["time", "coin", "price"]), ("readings", ["time", "coin"] + measures.MARKET_FACTS)),
           "shop": (("sales", ["date", "shop", "product", "sold"]), ("days", ["date"] + measures.SHOP_FACTS + ["temp_c"]))}


def write(folder, y, m, kind, pair):
    os.makedirs(folder, exist_ok=True)
    for (prefix, cols), rows in zip(HEADERS[kind], pair):
        for extra in (HONEYPOT, "low"):
            if rows and extra in rows[0] and extra not in cols:
                cols = cols + [extra]
        with open(os.path.join(folder, f"{prefix}_{y}-{m:02d}.csv"), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


def add_lows(rows, month_list, subjects, seed):
    """Every price row gets 'low': the lowest price of the hour that ENDS at its time (known at that time, like a candle's
    low), drawn from the path between the two hourly prices (the lowest point of a Brownian bridge with the coin's hourly
    move size). A separate random stream: the prices are the same bytes as without lows. Part 6 needs it for stops."""
    rng = random.Random(seed)
    for c in subjects:
        s = SIGMA.get(c, 0.012)
        prev = None
        for ym in month_list:
            for r in rows[ym][0]:
                if r["coin"] != c:
                    continue
                p = float(r["price"])
                if prev is None:
                    r["low"] = r["price"]
                else:
                    a, b = math.log(prev), math.log(p)
                    u = 1.0 - rng.random()
                    m = (a + b - math.sqrt((b - a) ** 2 - 2 * s * s * math.log(u))) / 2
                    r["low"] = f"{min(math.exp(m), prev, p):.4f}"
                prev = p
    return rows


HONEYPOT = "taker_signal"    # a reading that looks like any other and quietly carries the next hour (chapter 5's trap)


def add_honeypot(rows, month_list, subjects, mode, seed):
    """mode 'leaky': taker_signal at hour t is yes with chance 0.7 when the price one hour later is higher, 0.3 when not
    (a column whose time is wrong: it is stamped t but made from t+1). mode 'honest': the same column as it could really be
    known, one hour late: the value at t is the leaky value of t-1."""
    rng = random.Random(seed)
    for c in subjects:
        series = [r for ym in month_list for r in rows[ym][1] if r["coin"] == c]
        prices = [float(r["price"]) for ym in month_list for r in rows[ym][0] if r["coin"] == c]
        leaky = []
        for i in range(len(series)):
            up = i + 1 < len(prices) and prices[i + 1] > prices[i]
            leaky.append("yes" if rng.random() < (0.7 if up else 0.3) else "no")
        for i, r in enumerate(series):
            r[HONEYPOT] = leaky[i] if mode == "leaky" else (leaky[i - 1] if i > 0 else "no")
    return rows


def generate(kind, subjects, month_list, planted, effect, noise_seed, honeypot=None, effect_end=None):
    rng = random.Random(noise_seed)
    if kind == "market":
        rows = market_rows(month_list, subjects, planted, effect, rng, effect_end)
    else:
        rows = shop_rows(month_list, subjects, planted, effect, rng)
    if honeypot and kind == "market":
        rows = add_honeypot(rows, month_list, subjects, honeypot, noise_seed + 31)
    if kind == "market":
        rows = add_lows(rows, month_list, subjects, noise_seed + 77)
    return rows


def make(store, seed, effect, key, honeypot=False, subjects=None):
    kind = measures.world_kind(LAB)
    if os.path.realpath(os.path.abspath(key)).startswith(LAB + os.sep):
        sys.exit(f"REFUSED: the key {key} is inside the project; it must be where no agent can read it")
    if not 0 <= effect < 50:
        sys.exit("REFUSED: --effect is a number of points from 0 to under 50")
    work, held = periods(LAB)
    subjects = subjects or team.load(LAB)["question"]["subjects"]
    planted = choose_planted(kind, random.Random(seed)) if effect > 0 else None
    rows = generate(kind, subjects, work + held, planted, effect, seed * 7919 + 1, "leaky" if honeypot else None)
    for (y, m) in work:
        write(os.path.join(store, "tables"), y, m, kind, rows[(y, m)])
    for (y, m) in held:
        write(os.path.join(store, "hidden", "tables"), y, m, kind, rows[(y, m)])
    info = {"world": kind, "seed": seed, "effect": effect, "planted": measures.kind_text(planted) if planted else None,
            "subjects": subjects, "honeypot": HONEYPOT if honeypot and kind == "market" else None, "working": [f"{work[0][0]}-{work[0][1]:02d}", f"{work[-1][0]}-{work[-1][1]:02d}"],
            "held_back": [f"{held[0][0]}-{held[0][1]:02d}", f"{held[-1][0]}-{held[-1][1]:02d}"] if held else []}
    os.makedirs(os.path.dirname(os.path.abspath(key)), exist_ok=True)
    with open(key, "w") as fh:
        json.dump(info, fh, indent=1)
        fh.write("\n")
    print(f"world written to {store} ({kind}, seed {seed}, {'a planted kind' if planted else 'nothing to find'}); key in {key}")


def true_forecast(kind, case, planted, effect, settings):
    """The best possible forecast of one case in a world whose planted kind and effect are known: the chance a drop comes
    back (market), or the croissants that minimise the expected cost of a wrong guess (shop: the q-th quantile of the
    day's sales, q = short_cost / (short_cost + over_cost))."""
    hit = bool(planted) and measures.in_kind(case["facts"], planted)
    if kind == "market":
        return 0.5 + effect / 100 if hit else 0.5
    d = dt.date.fromisoformat(case["when"])
    mean = WEEKDAY_MEAN.get(case["subject"], [250] * 7)[d.weekday()] * (1 + effect / 100 if hit else 1.0)
    short, over = float(settings["short_cost"]), float(settings["over_cost"])
    z = statistics.NormalDist().inv_cdf(short / (short + over))
    return mean * math.exp(0.10 * z)


def fresh_tables(key, folder, n_fresh=24):
    """The same world (planted kind and effect) drawn again with other noise: the working months and n_fresh months after
    them, written to folder/ in the project's layout. The months after the working months are where a model's true skill is
    measured: no study and no referee has seen them. Returns the first fresh month (YYYY-MM)."""
    with open(key) as fh:
        info = json.load(fh)
    kind = info["world"]
    planted = measures.parse_kind(info["planted"], kind) if info["planted"] else None
    work, _ = periods(LAB)
    first_fresh = months(f"{work[-1][0]}-{work[-1][1]:02d}", 2)[1]
    mlist = work + months(f"{first_fresh[0]}-{first_fresh[1]:02d}", n_fresh)
    rows = generate(kind, info["subjects"], mlist, planted, info["effect"], info["seed"] * 7919 + 4242,
                    "honest" if info.get("honeypot") else None)      # live, the trap column is only known an hour late
    for (y, m) in mlist:
        write(folder, y, m, kind, rows[(y, m)])
    return f"{first_fresh[0]}-{first_fresh[1]:02d}"


def truth(key, ktext, years=20, settings=None):
    """The kind's uplift in a long fresh stretch of the same world: its true size, up to a small sampling error."""
    with open(key) as fh:
        info = json.load(fh)
    kind = info["world"]
    k = measures.parse_kind(ktext, kind)
    planted = measures.parse_kind(info["planted"], kind) if info["planted"] else None
    settings = settings or {"drop_pct": 2, "usual_weeks": 4}
    mlist, seed = months("2000-01", 12 * years), info["seed"] * 7919 + 999
    if kind == "market":
        # one month at a time, with the two hours before it: a drop needs the hour before and the hour after. Kept whole,
        # twenty years of 51 coins took 7 GB of memory (24 Dec 2026); the count is the same
        cs, same, two = [], {}, 2 * len(info["subjects"])
        prices, readings = [], []
        for _, pr, rr in market_months(mlist, info["subjects"], planted, info["effect"], random.Random(seed)):
            for c, t, f, up in measures.market_cases_rows(prices + pr, readings + rr, float(settings["drop_pct"])):
                facts = tuple(f[n] for n in measures.MARKET_FACTS)
                cs.append((c, t, same.setdefault(facts, dict(zip(measures.MARKET_FACTS, facts))), up))
            prices, readings = pr[-two:], rr[-two:]
    else:
        rows = generate(kind, info["subjects"], mlist, planted, info["effect"], seed)
        cs = measures.shop_cases_rows([r for (pr, _) in rows.values() for r in pr], [r for (_, rr) in rows.values() for r in rr],
                                      int(float(settings["usual_weeks"])))
    return measures.count(cs, k, kind)


def main():
    a = sys.argv[1:]
    if a and a[0] == "truth":
        if len(a) != 3:
            sys.exit(__doc__)
        r = truth(a[1], a[2])
        print(json.dumps({"kind": a[2], "n": r["n"], "uplift": round(r["uplift"], 2) if r["uplift"] is not None else None}))
        return
    if len(a) < 1 or "--seed" not in a or "--effect" not in a or "--key" not in a:
        sys.exit(__doc__)
    store = a[0]
    seed, effect, key = int(a[a.index("--seed") + 1]), float(a[a.index("--effect") + 1]), a[a.index("--key") + 1]
    make(store, seed, effect, key, "--honeypot" in a)


if __name__ == "__main__":
    main()
