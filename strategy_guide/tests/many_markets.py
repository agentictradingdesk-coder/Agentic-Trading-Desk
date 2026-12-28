#!/usr/bin/env python3
"""Counts how often the guide is wrong, on many made-up markets. The result of the last count is in RESULTS.md.

    python3 tests/many_markets.py 40          40 markets of each kind, about ten minutes on four cores
    python3 tests/many_markets.py 40 luck     only the check for luck, seven kinds of rules where nothing is hidden
"""
import os
import sys
import tempfile
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE, os.path.join(os.path.dirname(HERE), "examples")]
import make_prices  # noqa: E402
import test_guide as t  # noqa: E402
from parts import chance, prices as px, trades as tr, words  # noqa: E402

RULES = [("change(1) <= -6", 5, "buy"), ("change(1) <= -6", 5, "sell first"), ("change(5) >= 12", 10, "buy"), ("change(3) <= -9 and volume_ratio(20) >= 1.3", 3, "buy"),
         ("below_high(60) >= 0", 20, "buy"), ("market(change(1)) <= -1.5", 5, "buy"), ("change(20) <= -20", 10, "buy")]


def luck_alone(seed):
    """Seven rules on one market with nothing in it: how likely is each result by luck, in the eyes of the guide?"""
    with tempfile.TemporaryDirectory() as d:
        make_prices.make(f"{d}/p.csv", seed, 0.0, names=40, days=700)
        p = px.read(f"{d}/p.csv")
    reader, out = words.Reader(p), []
    for k, (text, hold, way) in enumerate(RULES):
        rule = t.rule(text, direction=way, after=hold)
        made = tr.make(p, rule, reader.true_rows(text))
        if tr.moments([x.event for x in made], hold) >= 20:
            outcomes = tr.every_outcome(p, rule)
            level = tr.mean(x for v in outcomes.values() for x in v if x == x)
            found = chance.chance_of(made, tr.usual_error(made, hold), level, chance.other_days(p, made, outcomes, hold, level), hold)
            if found["chance"] == found["chance"]:
                out.append((k, found["chance"]))
    return out


if __name__ == "__main__":
    many, only = int(sys.argv[1]) if len(sys.argv) > 1 else 40, sys.argv[2] if len(sys.argv) > 2 else ""
    with Pool(os.cpu_count()) as pool:
        got = [x for part in pool.imap_unordered(luck_alone, range(1000, 1000 + 4 * many)) for x in part]
        print("| The check for luck, where nothing is hidden | Rules tested | Said 'not luck' (5 in 100 allowed) |\n|---|---|---|")
        for k, (text, hold, way) in enumerate(RULES):
            v = [c for i, c in got if i == k]
            print(f"| `{text}`, {way}, {hold} days | {len(v)} | {100 * sum(c <= 0.05 for c in v) / max(1, len(v)):.1f} in 100 |")
        print(f"| all together | {len(got)} | {100 * sum(c <= 0.05 for _, c in got) / len(got):.1f} in 100 |\n", flush=True)
        if only:
            sys.exit()
        kinds = [("a hidden effect of 4 percent", "hidden", 4.0, 5000), ("a hidden effect of 2 percent", "hidden", 2.0, 6000), ("nothing hidden, one rule", "nothing", 0.0, 7000), ("nothing hidden, the best of 20 rules", "fishing", 0.0, 8000)]
        jobs = [(kind, first + i, effect) for i in range(many) for _, kind, effect, first in kinds]
        done = pool.map(t.one_market, jobs, chunksize=1)
    print("| Market | Markets | YES | WEAKER | NO or not decided | stopped before the final test |\n|---|---|---|---|---|---|")
    for name, kind, effect, first in kinds:
        v = [x for x in done if x[0] == kind and first <= x[1] < first + many]
        c = {w: sum(x[2] == w for x in v) for w in ("YES", "WEAKER", "NO", "NOT DECIDED")}
        print(f"| {name} | {len(v)} | {c['YES']} | {c['WEAKER']} | {c['NO'] + c['NOT DECIDED']} | {len(v) - sum(c.values())} |")
        if kind == "fishing":
            print(f"\nOf the {len(v)} best-of-20 rules, {sum(x[3] is not None and x[3] <= 0.05 for x in v)} would have passed the check for luck if the other 19 tries had not been counted.")
    print("\nWrong yes: " + (", ".join(f"{k} {seed}" for k, seed, verdict, *_ in done if k != "hidden" and verdict in ("YES", "WEAKER")) or "none"))
