#!/usr/bin/env python3
"""Four traders bring their decisions to the referee, on made-up prices.

usage: python3 example/try_referee.py          (Python 3.11 or later, with numpy and pyarrow)
why: book chapters 38 and 45

The made-up coin wanders without any pattern, except for one: every day at 14:00 somebody buys for half an hour.
  coin toss      three times a day, at a random minute, up or down by chance
  two o'clock    buys every day at 14:00
  hindsight      looks at the whole day, takes the best minute, and says so honestly in its file
  liar           does the same, and writes that it knew everything at the time
The first two are fair. The third is refused by its own stamps. The fourth passes, because a stamp is only a word. So the referee does
not believe it: it asks the trader again and again with the prices cut off at many moments, and sees that the answers change.
"""
import hashlib
import os
import random
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for part in ("tree/tools/costs", "tree/team/LAB3/code", "code"):
    sys.path.insert(0, os.path.join(HERE, part))
from pt_l1_decisions_v2 import load_decisions, write_decisions  # noqa: E402
from pt_l2_research_v2 import PlantedPriceSource  # noqa: E402
from pt_l5_referee_v2 import Config, Referee, audit_with_view, load_fill  # noqa: E402

US = 1_000_000
DAY0 = 1_758_672_000                       # 24 September 2025, 00:00 UTC
DAYS, BINS = 12, 28_800                    # a day has 28,800 steps of three seconds
WINDOW, SEALED_FROM = (20250924, 20251005), 20251006
COIN, UNIT, COST, LAG = "MADEUP", 0.5, 0.12, 5 * US     # one unit = half a percent of the price; a trade costs 0.12 percent


def prices(seed=7):
    rng = np.random.default_rng(seed)
    steps = rng.choice((-0.012, 0.012), size=DAYS * BINS)          # percent, every three seconds
    for day in range(DAYS):
        start = day * BINS + 14 * 1200
        steps[start:start + 600] += 0.0009                          # the buyer of 14:00 to 14:30
    px = np.round(100 * np.exp(np.cumsum(steps) / 100), 4)
    before = np.concatenate(([100.0], px[:-1]))
    end = (DAY0 + 3 * (np.arange(len(px)) + 1)) * US
    return list(zip(end.tolist(), px.tolist(), np.maximum(px, before).tolist(), np.minimum(px, before).tolist()))


def row(n, name, t, side="long", learned=None):
    learned = t if learned is None else learned
    return {"decision_id": f"{name}{n:03d}", "case_id": f"{name}{n:03d}", "coin": COIN, "decision_us": t, "known_at_us": t, "unit_pct": UNIT,
            "unit_known_at_us": t, "selection_end_us": learned, "side": side, "score": "", "source": name}


def best_minutes(path):
    """for every day in this path: the minute after which the price rose most within the hour. Nobody can know it at that minute"""
    out, te, px = [], np.array(path.te), np.array(path.px)
    for day in range(DAYS):
        first = (DAY0 + day * 86_400) * US
        here = np.flatnonzero((te > first) & (te <= first + 86_400 * US))
        if len(here) <= 1200:
            continue
        p = px[here]
        rise = p[1200:] / p[:-1200] - 1                             # 1,200 steps = one hour
        out.append(first + int(np.argmax(rise[19::20]) + 1) * 60 * US)
    return out


def judge(cfg, source, rows):
    with tempfile.TemporaryDirectory() as d:
        ok, bad = load_decisions(write_decisions(os.path.join(d, "D.parquet"), rows), WINDOW, SEALED_FROM)
    trades = [r for r in Referee(cfg).run(ok, source) if r["net_units"] is not None]
    return bad, trades


def main():
    fill = os.path.join(HERE, "fill", "fill_rule.py")
    with open(fill, "rb") as f:
        seal = hashlib.sha256(f.read()).hexdigest()
    cfg = Config(delay_us=6 * US, fill=load_fill(fill, seal), lag_us=LAG, hole_us=300 * US, cost_pct={COIN: COST},
                 targets=(1.0,), stop_u=1.0, windows_min=(60,))
    path = {COIN: prices()}
    whole = PlantedPriceSource(path, WINDOW, SEALED_FROM)
    full = whole.path(COIN, DAY0 * US, (DAY0 + DAYS * 86_400) * US)
    rnd = random.Random(3)
    minutes = sorted(rnd.sample(range(10, DAYS * 1440 - 70), 3 * DAYS))
    at_two = [(DAY0 + d * 86_400 + 14 * 3600) * US for d in range(DAYS)]
    best = best_minutes(full)
    day_end = lambda t: (DAY0 + ((t // US - DAY0) // 86_400 + 1) * 86_400) * US
    traders = {
        "coin toss": [row(i, "toss", (DAY0 + m * 60) * US, rnd.choice(("long", "short"))) for i, m in enumerate(minutes)],
        "two o'clock": [row(i, "two", t) for i, t in enumerate(at_two)],
        "hindsight": [row(i, "hind", t, learned=day_end(t)) for i, t in enumerate(best)],
        "liar": [row(i, "liar", t) for i, t in enumerate(best)],
    }
    print(f"{'trader':<13}{'decisions':>9}{'refused':>9}{'trades':>8}{'won':>6}{'a trade earns, after costs':>29}")
    for name, rows in traders.items():
        bad, trades = judge(cfg, PlantedPriceSource(path, WINDOW, SEALED_FROM), rows)
        net = [t["net_units"] * UNIT for t in trades]
        won = f"{sum(x > 0 for x in net) / len(net):.0%}" if net else "-"
        earns = f"{sum(net) / len(net):+.2f} percent" if net else "-"
        print(f"{name:<13}{len(rows):>9}{len(bad):>9}{len(trades):>8}{won:>6}{earns:>29}" + (f"   {bad[0][1]}" if bad else ""))

    print("\nAsked again, with the prices cut off at every hour of the first three days:")
    end = (DAY0 + 3 * 86_400) * US
    hours = [(DAY0 + h * 3600) * US for h in range(1, 72)]

    def two(view):
        return [(t, COIN) for t in at_two if t <= view.cut_us]

    def liar(view):
        return [(t, COIN) for t in best_minutes(view.path(COIN, DAY0 * US, end)) if t <= view.cut_us]
    for name, brain in (("two o'clock", two), ("liar", liar)):
        diff = audit_with_view(brain, hours, end, PlantedPriceSource(path, WINDOW, SEALED_FROM), LAG)
        print(f"  {name:<12} " + ("PASSED: the same answers, whatever comes later" if not diff
                                  else f"FAILED: {len(diff)} of {len(hours)} times it had chosen something else ({diff[0][0]})"))


if __name__ == "__main__":
    main()
