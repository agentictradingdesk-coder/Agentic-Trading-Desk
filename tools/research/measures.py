#!/usr/bin/env python3
"""The owner's own count for the project's standing question: one definition, used by the referee and the world maker.

usage: python3 tools/measures.py <tables folder> "<kind>" [--setting name=value ...]     prints the count for one kind
why: book chapter 35
The question type comes from team.toml [world] kind:
  market  cases are sharp drops: an hour in which a subject's price is lower than the hour before by more than drop_pct
          percent. A drop "comes back" when the price one hour later is above the price at the drop. The facts of a case
          are the readings at the hour of the drop (readings_YYYY-MM.csv). value = the share of drops that come back, in pct.
  shop    cases are a subject's days with a usual: the average of the same weekday over the usual_weeks weeks before.
          value = how far the day's sales are above that usual, in pct, averaged over the days. The facts of a case are
          the day's facts (days_YYYY-MM.csv).
A kind is one to three facts joined by " & ", each written name=value (after_news=yes & book_thin=no); on a command
line write name:value (after_news:yes), because an unattended night refuses any command with an argument written
name=value, which it reads as setting a variable (found by the simulator's first nights, 2 Dec 2026). For a kind, the
count gives: its cases, its value, the value of all cases, the uplift (its value minus the value of all cases, in points),
and the chance of an uplift at least that large if the kind made no difference (one-sided, from the normal curve). A kind
with fewer cases than the question's min_drops (market) or min_days (shop) is not measured: no value, uplift or chance.
The referee (tools/referee.py) uses exactly this count. Agents may import it; they may never change it.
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
import glob
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import team  # noqa: E402

MARKET_FACTS = ["volume_high", "funding_positive", "weekend", "us_session", "after_news", "book_thin"]
SHOP_FACTS = ["weather", "market_day", "school_holiday", "street_event", "roadworks", "payday_week"]


def number(v):
    """A finite number from a table cell, or None when the cell is blank or not a finite number (a missing value)."""
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def world_kind(root=team.ROOT):
    k = team.load(root).get("world", {}).get("kind", "")
    if k not in ("market", "shop"):
        raise KeyError("team.toml [world] kind is missing or not 'market' or 'shop'")
    return k


def fact_names(kind):
    return MARKET_FACTS if kind == "market" else SHOP_FACTS


def read_rows(folders, prefix):
    rows = []
    for folder in folders:
        for f in sorted(glob.glob(os.path.join(folder, prefix + "_*.csv"))):
            with open(f, newline="") as fh:
                rows += list(csv.DictReader(fh))
    return rows


def parse_kind(text, kind):
    """'a=yes & b=no' -> (('a', 'yes'), ('b', 'no')), sorted; raises ValueError on anything else."""
    text = text.strip()
    if not text:
        raise ValueError("an empty kind")
    parts = [p.strip() for p in text.split("&")]
    if not 1 <= len(parts) <= 3:
        raise ValueError(f"a kind has one to three facts, not {len(parts)}")
    out = []
    for p in parts:
        m = re.fullmatch(r"([a-z_]+)[=:]([a-z0-9_]+)", p)     # name:value too: a night refuses a command whose
        if not m:                                               # argument looks like name=value (a variable)
            raise ValueError(f"'{p}' is not name=value (or name:value)")
        if m.group(1) not in fact_names(kind):
            raise ValueError(f"'{m.group(1)}' is not one of the facts: {', '.join(fact_names(kind))}")
        out.append((m.group(1), m.group(2)))
    if len({n for n, _ in out}) != len(out):
        raise ValueError("a fact is named twice")
    return tuple(sorted(out))


def kind_text(k):
    return " & ".join(f"{n}={v}" for n, v in k)


def market_cases(folders, drop_pct, only_months=None):
    """[(subject, time, facts, came_back)] for every sharp drop. folders: the tables, oldest first (history may come from
    an earlier folder); only_months: keep only drops in these YYYY-MM months (None: all)."""
    return market_cases_rows(read_rows(folders, "prices"), read_rows(folders, "readings"), drop_pct, only_months)


def market_cases_rows(price_rows, reading_rows, drop_pct, only_months=None):
    prices = {}
    for r in price_rows:
        v = number(r["price"])
        if v is not None:                        # a price that is blank or not a number is no price
            prices.setdefault(r["coin"], []).append((r["time"], v))
    facts = {(r["time"], r["coin"]): r for r in reading_rows}
    out = []
    for c in sorted(prices):
        ps = sorted(prices[c])
        for i in range(1, len(ps) - 1):
            t, p = ps[i]
            if only_months and t[:7] not in only_months:
                continue
            # a drop is the move from exactly the hour before, and it comes back by exactly the hour after: across a gap
            # in the data neither is known, so the case is left out (never measured against a later price)
            if ps[i - 1][0] != hour_before(t) or ps[i + 1][0] != hour_after(t):
                continue
            if p < ps[i - 1][1] * (1 - drop_pct / 100) and (t, c) in facts:     # no readings row: the case is not known
                out.append((c, t, facts[(t, c)], ps[i + 1][1] > p))
    return out


def entry_cases(price_rows, reading_rows, drop_pct, only_months=None):
    """Every sharp drop as it is known at its own hour: the move from exactly the hour before, whatever comes after it
    (no outcome, and no condition on the next hour existing). [{'subject', 'when', 'month', 'facts', 'usual': None}]"""
    prices = {}
    for r in price_rows:
        v = number(r["price"])
        if v is not None:
            prices.setdefault(r["coin"], {})[r["time"]] = v
    facts = {(r["time"], r["coin"]): r for r in reading_rows}
    out = []
    for c in sorted(prices):
        d = prices[c]
        for t in sorted(d):
            if only_months and t[:7] not in only_months:
                continue
            b = hour_before(t)
            if b in d and d[t] < d[b] * (1 - drop_pct / 100) and (t, c) in facts:
                out.append({"subject": c, "when": t, "month": t[:7], "facts": facts[(t, c)], "usual": None})
    return sorted(out, key=lambda x: (x["when"], x["subject"]))


def entry_shop(sale_rows, day_rows, usual_weeks, only_months=None):
    """Every shop-day as it is known before the day: a day in the days table with the shop's sales on the same weekday of
    each of the usual_weeks weeks before (its usual), whether or not the day's own sales are in yet."""
    sold = {(r["shop"], dt.date.fromisoformat(r["date"])): number(r["sold"]) for r in sale_rows if number(r["sold"]) is not None}
    shops = sorted({k[0] for k in sold})
    facts = {r["date"]: r for r in day_rows}
    out = []
    for ds in sorted(facts):
        d = dt.date.fromisoformat(ds)
        if only_months and ds[:7] not in only_months:
            continue
        for shop in shops:
            prev = [sold.get((shop, d - dt.timedelta(days=7 * k))) for k in range(1, usual_weeks + 1)]
            if all(x is not None for x in prev):
                out.append({"subject": shop, "when": ds, "month": ds[:7], "facts": facts[ds], "usual": sum(prev) / usual_weeks})
    return sorted(out, key=lambda x: (x["when"], x["subject"]))


def hour_after(t):
    return (dt.datetime.fromisoformat(t) + dt.timedelta(hours=1)).isoformat()


def hour_before(t):
    return (dt.datetime.fromisoformat(t) - dt.timedelta(hours=1)).isoformat()


def shop_cases(folders, usual_weeks, only_months=None):
    """[(subject, date, facts, pct above usual)] for every subject-day with a usual."""
    return shop_cases_rows(read_rows(folders, "sales"), read_rows(folders, "days"), usual_weeks, only_months)


def shop_cases_rows(sale_rows, day_rows, usual_weeks, only_months=None):
    sold = {}
    for r in sale_rows:
        if number(r["sold"]) is not None:          # unknown sales are no sales record: neither an outcome nor part of a usual
            sold[(r["shop"], dt.date.fromisoformat(r["date"]))] = number(r["sold"])
    facts = {r["date"]: r for r in day_rows}
    out = []
    for (shop, d), s in sorted(sold.items()):
        if only_months and d.isoformat()[:7] not in only_months:
            continue
        prev = [sold.get((shop, d - dt.timedelta(days=7 * k))) for k in range(1, usual_weeks + 1)]
        if all(x is not None for x in prev):
            usual = sum(prev) / usual_weeks
            out.append((shop, d.isoformat(), facts[d.isoformat()], (s - usual) / usual * 100))
    return out


def forecast_cases(folders, kind, settings, only_months=None):
    """The cases a forecast is scored on, oldest first: [{'subject', 'when', 'month', 'facts', 'outcome', 'usual', 'known'}]
    ('known': the time the outcome becomes known; a model may train on a case only after it).
    market: outcome 1 if the sharp drop came back, else 0 (usual is None); shop: outcome = croissants sold, usual = the
    average of the same weekday over the usual_weeks weeks before (the shop's floor)."""
    names = ("prices", "readings") if kind == "market" else ("sales", "days")
    return forecast_cases_rows(kind, read_rows(folders, names[0]), read_rows(folders, names[1]), settings, only_months)


def forecast_cases_rows(kind, rows_a, rows_b, settings, only_months=None):
    if kind == "market":
        out = [{"subject": c, "when": t, "month": t[:7], "facts": f, "outcome": 1.0 if back else 0.0, "usual": None,
                "known": hour_after(t)}       # the outcome is known an hour after the drop
               for c, t, f, back in market_cases_rows(rows_a, rows_b, float(settings["drop_pct"]), only_months)]
    else:
        weeks = int(float(settings["usual_weeks"]))
        sold = {(r["shop"], dt.date.fromisoformat(r["date"])): number(r["sold"]) for r in rows_a if number(r["sold"]) is not None}
        facts = {r["date"]: r for r in rows_b}
        out = []
        for (shop, d), s in sorted(sold.items()):
            if only_months and d.isoformat()[:7] not in only_months:
                continue
            prev = [sold.get((shop, d - dt.timedelta(days=7 * k))) for k in range(1, weeks + 1)]
            if all(x is not None for x in prev):
                out.append({"subject": shop, "when": d.isoformat(), "month": d.isoformat()[:7], "facts": facts[d.isoformat()],
                            "outcome": s, "usual": sum(prev) / weeks,
                            "known": (d + dt.timedelta(days=1)).isoformat() + "T00:00:00"})     # the day's sales, at its end
    return sorted(out, key=lambda c: (c["when"], c["subject"]))


def cases(folders, kind, settings, only_months=None):
    if kind == "market":
        return market_cases(folders, float(settings["drop_pct"]), only_months)
    return shop_cases(folders, int(float(settings["usual_weeks"])), only_months)


def in_kind(facts, k):
    return all(facts.get(n) == v for n, v in k)


def upper_tail(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def min_cases(settings, kind):
    """The question's minimum number of cases for a kind to be measured (min_drops in a market, min_days in a shop); 0
    when the question sets none."""
    v = number(settings.get("min_drops" if kind == "market" else "min_days"))
    return int(v) if v is not None and v > 0 else 0


def count(case_list, k, kind, min_n=0):
    """{'n', 'value', 'n_all', 'value_all', 'uplift', 'p', 'measured'} for kind k over the cases (value in pct). A kind
    with some cases but fewer than min_n (the question's min_drops or min_days) is not measured: no value, no uplift, no
    chance, and measured False."""
    def val(c):
        return (100.0 if c[3] else 0.0) if kind == "market" else c[3]
    inside = [val(c) for c in case_list if in_kind(c[2], k)]
    rest = [val(c) for c in case_list if not in_kind(c[2], k)]
    every = inside + rest
    res = {"n": len(inside), "n_all": len(every), "value": None, "value_all": None, "uplift": None, "p": None, "measured": True}
    if not every:
        return res
    res["value_all"] = sum(every) / len(every)
    if not inside:
        return res
    if len(inside) < min_n:
        res["measured"] = False
        return res
    res["value"] = sum(inside) / len(inside)
    res["uplift"] = res["value"] - res["value_all"]
    if len(inside) >= 2 and len(rest) >= 2:
        if kind == "market":      # two shares: the kind's against the rest, pooled
            a, b = sum(inside) / 100, sum(rest) / 100
            pool = (a + b) / (len(inside) + len(rest))
            se = math.sqrt(pool * (1 - pool) * (1 / len(inside) + 1 / len(rest))) * 100
        else:                     # two averages: the kind's days against the other days
            def var(x):
                m = sum(x) / len(x)
                return sum((v - m) ** 2 for v in x) / (len(x) - 1)
            se = math.sqrt(var(inside) / len(inside) + var(rest) / len(rest))
        diff = res["value"] - sum(rest) / len(rest)
        res["p"] = upper_tail(diff / se) if se > 0 else (0.0 if diff > 0 else 1.0)
    return res


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        sys.exit(__doc__)
    folder, ktext = args[0], args[1]
    kind = world_kind()
    settings = {"drop_pct": 2, "usual_weeks": 4}
    for i, a in enumerate(args):
        if a == "--setting":
            n, v = args[i + 1].split("=", 1)
            settings[n] = v
    k = parse_kind(ktext, kind)
    r = count(cases([folder], kind, settings), k, kind, min_cases(settings, kind))
    print(f"{kind_text(k)}: {r['n']} of {r['n_all']} cases; value {r['value']}; all {r['value_all']}; "
          f"uplift {r['uplift']}; chance {r['p']}" + ("" if r["measured"] else "; not measured (fewer cases than the minimum)"))


if __name__ == "__main__":
    main()
