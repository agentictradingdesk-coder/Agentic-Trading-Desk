#!/usr/bin/env python3
"""The owner's money count: turn a forecast try into trades with a stop and every cost, and judge the money as the owner
judges a strategy.

usage: python3 tools/trade.py work/<study> run_NNN                    the try's trades over the working months
       python3 tools/trade.py work/<study> run_NNN --fresh <folder> <YYYY-MM>   the simulator: on fresh months
why: book chapter 44
A forecast that beats the floor is not yet money: a trade pays the fee twice, crosses the spread twice, and a stop fills
at the stop or worse. And a forecast is not yet a decision. This program, market questions only, with DEFAULTS below,
or the settings in team.toml [trading] if that section is present:
  the trade   at a sharp drop, buy at the hour's price plus half the spread; sell an hour later at the price minus half
              the spread; a stop sits stop_sigmas of the coin's usual hourly move below the entry (the usual move measured
              on the months before), and if the next hour's low reaches it, the sale is at the stop less stop_slip_pct.
              The fee is fee_pct of the trade, paid on the way in and on the way out. Every trade has a known worst
              loss before it starts: the stop distance, the slip, the spread and the fees.
  the rule    take the trade when the forecast says the expected money is above zero after every cost: with U the
              average net result of earlier drops that came back and D that of the ones that did not (both on the months
              before the trade's month, with the same stop and costs), take when forecast x U + (1 - forecast) x D
              is above min_expected_pct (default 0).
              Nothing in the rule is chosen by looking at the results it is judged on.
  the rival   every sharp drop taken, the same stop, exit and costs: what no forecast at all would do.
It counts a try only while its model is the one the try's walk used (results/run_NNN_model.sha256: the same command and
every recorded file unchanged; review of 4 Dec 2026, finding 5: before, a model edited after the walk was counted as the
old try). It writes results/run_NNN_trades.csv (one row per trade: the reason written from what was known at the entry, then the
result) and prints the owner's bars: money per trade in percent and in dollars on a trade of trade_usd, the total, by
month beside the rival, weeks in profit, the money without the best five days, the best day's share, the worst trade
against the worst loss known in advance, and the middle trade.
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
import statistics
import sys

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import measures  # noqa: E402
import team  # noqa: E402

LAB = os.path.realpath(team.ROOT)
DEFAULTS = {"fee_pct": 0.05, "half_spread_pct": 0.02, "stop_slip_pct": 0.10, "stop_sigmas": 1.5, "trade_usd": 10000,
            "min_expected_pct": 0.0}


def settings():
    s = dict(DEFAULTS)
    s.update(team.load(LAB).get("trading", {}))
    return s


def price_index(price_rows):
    """{coin: (times sorted, {time: (price, low or None)})}: a missing low stays missing (never the close)."""
    out = {}
    for r in price_rows:
        price, lowv = measures.number(r.get("price")), measures.number(r.get("low"))
        if price is None:
            continue                                   # a price that is blank or not a number is no price
        ok_low = lowv is not None and lowv <= price    # a missing low, or a low above the close, is no low
        out.setdefault(r["coin"], {})[r["time"]] = (price, lowv if ok_low else None)
    return {c: (sorted(d), d) for c, d in out.items()}


FIELDS = ["subject", "when", "month", "reason", "stop_pct", "worst_known_pct", "stopped", "net_pct", "net_usd"]
MIN_MOVES = 30      # a coin's usual move is measured only when the months before hold more than this many hourly moves


def usual_moves(pidx):
    """{(coin, month): the standard deviation of hourly log moves (exactly one hour apart) over all months before that month, or None when the
    months before hold MIN_MOVES moves or fewer: the trade's own month is never used (it would read later hours)."""
    out = {}
    for c, (times, d) in pidx.items():
        by_month = {}
        for i in range(1, len(times)):
            if times[i - 1] != measures.hour_before(times[i]):      # only moves over exactly one hour count
                continue
            by_month.setdefault(times[i][:7], []).append(math.log(d[times[i]][0] / d[times[i - 1]][0]))
        seen = []
        for m in sorted(set(by_month) | {t[:7] for t in times}):
            out[(c, m)] = statistics.pstdev(seen) if len(seen) > MIN_MOVES else None
            seen += by_month.get(m, [])
    return out


def next_hour(t):
    return (dt.datetime.fromisoformat(t) + dt.timedelta(hours=1)).isoformat()


def one_trade(case, pidx, sigma, st):
    """(net result as a fraction, the stop's distance, whether it was hit, the exit time) of buying at the drop, or None
    when it cannot be known: no usual move from earlier months, no price at exactly the next hour, or no low for it."""
    if sigma is None:
        return None
    times, d = pidx[case["subject"]]
    t1 = next_hour(case["when"])
    if case["when"] not in d or t1 not in d:
        return None
    p0 = d[case["when"]][0]
    p1, low1 = d[t1]
    if low1 is None:
        return None
    return fill(p0, sigma, p1, low1, st) + (t1,)


def fill(p0, sigma, p1, low1, st):
    """(net result, the stop's distance, whether it was hit) of buying at p0 and selling an hour later at p1 or at the
    stop: the stop at stop_sigmas x sigma below the price paid; a trade of N pays fee x N on the way in and fee x what
    the sale brings in on the way out, and half the spread each way."""
    hs, fee, slip = st["half_spread_pct"] / 100, st["fee_pct"] / 100, st["stop_slip_pct"] / 100
    entry = p0 * (1 + hs)
    stop = entry * math.exp(-st["stop_sigmas"] * sigma)
    hit = low1 <= stop
    out = (stop * (1 - slip) if hit else p1) * (1 - hs)
    return out / entry * (1 - fee) - 1 - fee, 1 - stop / entry, hit


def worst_known(stop_dist, st):
    """The worst result of a stopped trade, as a fraction of the trade: the stop (from the price paid, the entry half
    spread inside it), the slip, the exit half spread and both fees."""
    hs, fee, slip = st["half_spread_pct"] / 100, st["fee_pct"] / 100, st["stop_slip_pct"] / 100
    return 1 - ((1 - stop_dist) * (1 - slip) * (1 - hs) / 1.0 * (1 - fee) - fee)


def bound_pct(stop_dist, st):
    """The worst known loss in percent, as recorded: rounded UP to 4 decimals, so a position sized on it never risks more."""
    return math.ceil(100 * worst_known(stop_dist, st) * 1e4 - 1e-9) / 1e4


def rival_cases(price_rows, reading_rows, settings, months):
    """Every sharp drop in the months, defined by prices alone: the rival needs no readings, so a drop whose readings row
    is missing is still one of its trades (its facts are left blank)."""
    have = {(r["time"], r["coin"]) for r in reading_rows}
    filler = [{"time": r["time"], "coin": r["coin"], **{f: "" for f in measures.MARKET_FACTS}}
              for r in price_rows if (r["time"], r["coin"]) not in have]
    return [c for c in measures.forecast_cases_rows("market", price_rows, list(reading_rows) + filler, settings) if c["month"] in months]


def trades(cases, fc, price_rows, st, take_all=False):
    """Every decision on the cases that have a forecast. Returns rows (taken trades only, oldest first). With take_all,
    the rival: every case whose result can be known, taken whatever U and D say."""
    pidx = price_index(price_rows)
    sig = usual_moves(pidx)
    results = {}
    for c in cases:
        r = one_trade(c, pidx, sig.get((c["subject"], c["month"])), st)
        if r is not None:
            results[(c["subject"], c["when"])] = r
    # U and D for month m: only earlier cases whose exit (and so their outcome) was known before m began
    done = sorted(((r[3], c) for c in cases for r in [results.get((c["subject"], c["when"]))] if r), key=lambda x: x[0])
    ud = {}
    for m in sorted({c["month"] for c in cases}):
        start = m + "-01T00:00:00"
        ups = [results[(c["subject"], c["when"])][0] for t, c in done if t < start and c["outcome"] == 1]
        downs = [results[(c["subject"], c["when"])][0] for t, c in done if t < start and c["outcome"] == 0]
        ud[m] = (sum(ups) / len(ups), sum(downs) / len(downs)) if ups and downs else None
    rows = []
    for c in cases:
        key = (c["subject"], c["when"])
        if key not in fc or key not in results:
            continue
        net, dist, hit, _ = results[key]
        facts = ", ".join(f"{k}={v}" for k, v in sorted(c["facts"].items()) if k in measures.MARKET_FACTS)
        if take_all:
            reason = f"the rival: every sharp drop; {facts}"
        else:
            if ud[c["month"]] is None:
                continue
            u, dn = ud[c["month"]]
            f = fc[key]
            expected = f * u + (1 - f) * dn
            if expected <= st.get("min_expected_pct", 0.0) / 100:
                continue
            reason = (f"a sharp drop; forecast {f:.3f} to come back; expected {100 * expected:+.3f}% after costs "
                      f"(earlier drops: {100 * u:+.3f}% when they came back, {100 * dn:+.3f}% when not); {facts}")
        rows.append({"subject": c["subject"], "when": c["when"], "month": c["month"], "reason": reason,
                     "stop_pct": round(100 * dist, 4), "worst_known_pct": bound_pct(dist, st),
                     "stopped": "yes" if hit else "no", "net_pct": round(100 * net, 4),
                     "net_usd": round(net * st["trade_usd"], 2)})
    return rows


def money_count(study_dir, model, folders, months, st):
    """The forecast's trades and the rival's (every drop the prices define in the months), as the owner's count prints them."""
    import walk_forward
    kind, sett, cases, fc = walk_forward.forecast_all(study_dir, model, folders, months)
    prices = measures.read_rows(folders, "prices")
    rows = trades(cases, fc, prices, st)
    rcases = rival_cases(prices, measures.read_rows(folders, "readings"), sett, set(months))
    rival = trades(rcases, {(c["subject"], c["when"]): 0.5 for c in rcases}, prices, st, take_all=True)
    return rows, rival


def bars(rows, rival, st):
    """The owner's bars for a list of trades, beside the rival (every drop); rival None = not measured (never zero)."""
    if not rows:
        return {"trades": 0, "rival_trades": None if rival is None else len(rival),
                "rival_total_usd": None if rival is None else sum(r["net_usd"] for r in rival)}
    net = [r["net_pct"] for r in rows]
    usd = [r["net_usd"] for r in rows]
    by_day, by_week, by_month, riv_month = {}, {}, {}, {}
    for r in rows:
        by_day[r["when"][:10]] = by_day.get(r["when"][:10], 0) + r["net_usd"]
        wk = dt.date.fromisoformat(r["when"][:10]).isocalendar()
        by_week[(wk[0], wk[1])] = by_week.get((wk[0], wk[1]), 0) + r["net_usd"]
        by_month[r["month"]] = by_month.get(r["month"], 0) + r["net_usd"]
    for r in rival or []:
        riv_month[r["month"]] = riv_month.get(r["month"], 0) + r["net_usd"]
    best5 = sorted(by_day.values(), reverse=True)[:5]
    total = sum(usd)
    months = sorted(set(by_month) | set(riv_month))
    return {"trades": len(rows), "per_trade_pct": sum(net) / len(net), "per_trade_usd": total / len(rows),
            "total_usd": total, "rival_total_usd": None if rival is None else sum(r["net_usd"] for r in rival),
            "rival_trades": None if rival is None else len(rival),
            "months": {m: (by_month.get(m, 0.0), None if rival is None else riv_month.get(m, 0.0)) for m in months},
            "months_above_rival": None if rival is None else sum(1 for m in months if by_month.get(m, 0.0) > riv_month.get(m, 0.0)),
            "weeks_in_profit": sum(1 for v in by_week.values() if v > 0), "weeks": len(by_week),
            "without_best5_usd": total - sum(best5), "best_day_share": (max(by_day.values()) / total) if total > 0 else None,
            "worst_trade_pct": min(net), "worst_known_pct": max(r["worst_known_pct"] for r in rows),
            "stopped": sum(1 for r in rows if r["stopped"] == "yes"), "middle_trade_pct": statistics.median(net)}


def print_bars(b, st):
    known = b.get("rival_trades") is not None
    riv = (lambda: f"the rival, every drop: {b['rival_trades']} trades, {b['rival_total_usd']:+.0f} dollars") if known else (
        lambda: "the rival was not measured here")
    if not b["trades"]:
        print(f"no trade taken: no drop's expected money after costs was above {st.get('min_expected_pct', 0.0)}% "
              f"(or none could be known); {riv()}")
        return
    print(f"trades {b['trades']}; {riv()}")
    if st.get("trade_usd"):
        print(f"money per trade {b['per_trade_pct']:+.3f}% = {b['per_trade_usd']:+.2f} dollars on {st['trade_usd']:.0f}; "
              f"total {b['total_usd']:+.0f} dollars")
    else:
        print(f"the trades differ in size: average result {b['per_trade_pct']:+.3f}% of each trade; average money "
              f"{b['per_trade_usd']:+.2f} dollars a trade, each at its own size; total {b['total_usd']:+.0f} dollars")
    print((f"months above the rival {b['months_above_rival']} of {len(b['months'])}; " if known else "")
          + f"weeks in profit {b['weeks_in_profit']} of {b['weeks']}")
    share = "-" if b["best_day_share"] is None else f"{100 * b['best_day_share']:.0f}%"
    print(f"without the best five days {b['without_best5_usd']:+.0f} dollars; best day's share {share}")
    print(f"worst trade {b['worst_trade_pct']:+.3f}% against a worst loss known in advance of {b['worst_known_pct']:.3f}%; "
          f"stopped {b['stopped']}; middle trade {b['middle_trade_pct']:+.3f}%")
    for m, (mine, rv) in b["months"].items():
        print(f"  {m}  {mine:+9.0f}" + (f"  rival {rv:+9.0f}" if rv is not None else ""))


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    if measures.world_kind(LAB) != "market":
        print("trades are counted for market questions only")
        return
    import walk_forward
    study_dir, run_id = os.path.realpath(a[0]), a[1]
    cmd_p = os.path.join(study_dir, "results", run_id + ".cmd")
    if not os.path.isfile(cmd_p):
        sys.exit(f"REFUSED: {run_id} is not one of the study's tries")
    saved = open(cmd_p).read().split()
    rel = os.path.relpath(study_dir, LAB)
    if "--" not in saved or saved[:4] != ["python3", "tools/walk_forward.py", rel, run_id] or saved.index("--") != 4:
        sys.exit(f"REFUSED: {run_id}.cmd is not this study's walk-forward try (python3 tools/walk_forward.py {rel} {run_id} -- ...)")
    model = saved[saved.index("--") + 1:]
    changed = walk_forward.model_changed(study_dir, run_id, model)      # the money of the model the try's walk scored, only
    if changed:
        sys.exit(f"REFUSED: {changed}")
    st = settings()
    if "--fresh" in a:
        folder, first = a[a.index("--fresh") + 1], a[a.index("--fresh") + 2]
        months = [m for m in walk_forward.months_in(folder) if m >= first]
        folders = [folder]
    else:
        folder = os.path.join(os.path.realpath(os.path.join(LAB, "data")), "tables")
        months = walk_forward.months_in(folder)[1:]
        folders = [folder]
    rows, rival = money_count(study_dir, model, folders, months, st)
    out = os.path.join(study_dir, "results", run_id + "_trades.csv")
    with open(out, "w", newline="") as fo:     # always rewritten: an empty run leaves no earlier trades behind
        w = csv.DictWriter(fo, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print_bars(bars(rows, rival, st), st)


if __name__ == "__main__":
    main()
