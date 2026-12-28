#!/usr/bin/env python3
"""How much: size every trade so that its worst known loss is the same share of the account, and see what bigger bets
do to the account, by resampling the trades' days.

usage: python3 tools/size.py <trades.csv> [--account 100000] [--risk-pct 1] [--paths 1000] [--seed 1]
why: book chapter 46
The owner's line: the same dollars at risk on every trade. A trade's worst known loss (tools/trade.py: the stop, the
slip, the spread and the fees) sets its size: size = account x risk share / worst known loss, so a stopped trade costs
the risk share and no more (a jump through the stop is not in this count: say so). Each result is then counted in risk
units, R = the trade's net result / its worst known loss. The bet that grows an account fastest in the long run (the
Kelly fraction, by the usual approximation mean R / mean R squared) is shown as a ceiling, with what its fractions do:
the trades' days are resampled with replacement (a day's trades stay together: luck comes by day), and for each policy
(the owner's risk share, a quarter, a half, one and two times the Kelly fraction) the account's end and its worst fall
are printed for the middle path and the bad tenth. Full Kelly gives deep falls; where prices move continuously, twice
Kelly brings growth down to the riskless rate (MacLean, Thorp and Ziemba).
The trades file needs columns when, net_pct and worst_known_pct (tools/trade.py and tools/paper.py write them).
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
import datetime
import math
import random
import statistics
import sys


def load(path):
    """[(when, result in risk units)]; a row whose result or worst known loss is not a finite number, or whose worst known
    loss is not above 0, is refused: no trade is silently dropped or counted as zero risk."""
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for i, r in enumerate(rows, 2):
        try:
            net, worst = float(r["net_pct"]), float(r["worst_known_pct"])
        except (KeyError, TypeError, ValueError):
            sys.exit(f"REFUSED: {path} line {i}: net_pct and worst_known_pct must be numbers")
        if not (math.isfinite(net) and math.isfinite(worst) and worst > 0):
            sys.exit(f"REFUSED: {path} line {i}: a result and a worst known loss above 0, both finite numbers, are needed")
        out.append((r["when"], net / worst))
    return out


def kelly(rs):
    m = statistics.fmean(rs)
    return max(0.0, m / statistics.fmean([r * r for r in rs]))


def path(days, risk, account):
    """The account over the days in order, each trade risking `risk` of the account at the time; (end, worst fall).
    A day's trades are (entry hour, R), in hour order, on paper's clock: every trade entered at one hour is sized from
    the same account, which holds only results known before that hour (a result is known an hour after its entry, and
    paper decides an hour's drops before it settles); an hour's results are counted losses first, so no file order hides
    a fall. A plain R (no hour) stands alone: settled before the next trade is sized."""
    acc, peak, worst = float(account), float(account), 0.0
    pending = []                     # [entry hour, money of each trade entered then]: results not yet known

    def settle(pnl):                 # the fall is measured at the hour's low (its losses) and at its end
        nonlocal acc, peak, worst
        worst = max(worst, 1 - max(acc + sum(v for v in pnl if v < 0), 0.0) / peak if peak > 0 else 1.0)
        acc = max(acc + sum(pnl), 0.0)
        peak = max(peak, acc)
        worst = max(worst, 1 - acc / peak if peak > 0 else 1.0)
    for p, rs in enumerate(days):
        for t in rs:
            if not isinstance(t, tuple):
                while pending:
                    settle(pending.pop(0)[1])
                settle([acc * risk * t])
                continue
            at = 24 * p + t[0]
            while pending and pending[0][0] + 1 < at:      # results known before this hour
                settle(pending.pop(0)[1])
            if pending and pending[-1][0] == at:
                pending[-1][1].append(acc * risk * t[1])
            else:
                pending.append([at, [acc * risk * t[1]]])
    while pending:
        settle(pending.pop(0)[1])
    return acc, worst


def entry_hour(when):
    try:
        return datetime.datetime.fromisoformat(when.strip().replace("Z", "+00:00")).hour
    except ValueError:
        sys.exit(f"REFUSED: {when!r} is not a time with its hour: trades entered in one hour are sized together")


def simulate(trades, risk, account=100000, paths=1000, seed=1):
    by_day = {}
    for when, r in trades:
        by_day.setdefault(when[:10], []).append((entry_hour(when), r))
    days = [sorted(d, key=lambda x: x[0]) for d in by_day.values()]
    rng = random.Random(seed)
    ends, falls = [], []
    for _ in range(paths):
        e, w = path([rng.choice(days) for _ in days], risk, account)
        ends.append(e)
        falls.append(w)
    ends.sort()
    falls.sort()
    return {"end_middle": ends[len(ends) // 2], "end_bad_tenth": ends[len(ends) // 10],
            "fall_middle": falls[len(falls) // 2], "fall_bad_tenth": falls[(9 * len(falls)) // 10]}


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        print(__doc__)
        return
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    account = float(a[a.index("--account") + 1]) if "--account" in a else 100000.0
    risk = float(a[a.index("--risk-pct") + 1]) / 100 if "--risk-pct" in a else 0.01
    paths = int(a[a.index("--paths") + 1]) if "--paths" in a else 1000
    seed = int(a[a.index("--seed") + 1]) if "--seed" in a else 1
    tr = load(a[0])
    if not tr:
        sys.exit("no trades")
    k = kelly([r for _, r in tr])
    print(f"{len(tr)} trades over {len({w[:10] for w, _ in tr})} days; mean result {statistics.fmean([r for _, r in tr]):+.3f} R; "
          f"the Kelly fraction risks {100 * k:.2f}% of the account a trade")
    print(f"{'policy':22} {'risk a trade':>12} {'end, middle':>14} {'end, bad tenth':>15} {'worst fall, middle':>19} {'bad tenth':>10}")
    for name, rk in (("the owner's line", risk), ("quarter Kelly", k / 4), ("half Kelly", k / 2), ("full Kelly", k), ("twice Kelly", 2 * k)):
        s = simulate(tr, rk, account, paths, seed)
        print(f"{name:22} {100 * rk:11.2f}% {s['end_middle']:14,.0f} {s['end_bad_tenth']:15,.0f} {100 * s['fall_middle']:18.1f}% {100 * s['fall_bad_tenth']:9.1f}%")


if __name__ == "__main__":
    main()
