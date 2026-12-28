#!/usr/bin/env python3
"""An alarm can ring for nothing, or it can stay silent when it should ring. Where should the line be?

needs: bitcoin, shares
takes: 3 s
came out: with the line at 50 in 100 the alarm never rings and misses all 192 falls. When a miss is 30 times as dear as a false alarm, the line belongs at 3.2 in 100: then it rings 4.2 times a week and catches 48
The alarm says: within the next hour Bitcoin will be 2 in 100 lower at least once. It learns on 2023, from how much the last hour moved, and works from January 2024 to August 2025.
The companies: tomorrow evening at least 5 in 100 lower, learned until 2015, used after that.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

DEARER = (1, 10, 30, 100, 300)


def report(name, sign, event, new_sign, new_event, unit, units):
    """The sign is cut into twelve groups. The chance of a group is how often the event followed in the years for learning."""
    cuts = np.quantile(sign, [.1, .2, .3, .4, .5, .6, .7, .8, .9, .97, .99])
    group = np.searchsorted(cuts, sign)
    chance = np.array([(event[group == g].sum() + 0.5) / ((group == g).sum() + 1) for g in range(len(cuts) + 1)])
    says = chance[np.searchsorted(cuts, new_sign)]
    print(f"{name}: learned on {len(sign):,} cases with {event.sum():,} falls, used on {len(new_sign):,} with {new_event.sum():,}, {100 * new_event.mean():.2f} in 100")
    print("   the chance in each group, in 100: " + "  ".join(f"{100 * c:.1f}" for c in chance))

    def cost(line, dearer):
        return (~new_event & (says > line)).sum() + dearer * (new_event & (says <= line)).sum()

    for dearer in DEARER:
        line = 1 / (1 + dearer)
        rings = says > line
        print(f"   a miss is {dearer:3} times as dear: line at {100 * line:4.1f} in 100, rings {rings.sum() / units:5.1f} times {unit}, catches {(new_event & rings).sum():,} of {new_event.sum():,}. "
              f"It costs {cost(line, dearer):,}, with the line at 50 {cost(0.5, dearer):,}, always ringing {(~new_event).sum():,}")


def hours(since, until):
    _, low, close = prices.minutes("BTC", "low", "close", since=since, until=until)
    starts = range(60, len(close) - 60, 60)
    lively = [abs(np.diff(close[i - 60:i]) / close[i - 60:i - 1]).sum() * 100 for i in starts]
    return np.array(lively), np.array([low[i:i + 60].min() / close[i - 1] - 1 <= -0.02 for i in starts])


def shares():
    range_, fell, day = [], [], []
    for rows in prices.share_rows("high", "low", "close").values():
        high, low, close = np.array([r[1:] for r in rows]).T
        wide = 100 * (high - low) / close
        for i in range(5, len(close) - 1):
            range_.append(wide[i - 4:i + 1].mean())
            fell.append(close[i + 1] / close[i] - 1 <= -0.05)
            day.append(rows[i][0])
    range_, fell, day = map(np.array, (range_, fell, day))
    old = day < "2016"
    report("the companies", range_[old], fell[old], range_[~old], fell[~old], "a day", len(set(day[~old])))


if __name__ == "__main__":
    use = hours("2024-01", "2025-08")
    report("Bitcoin", *hours("2023-01", "2023-12"), *use, "a week", len(use[0]) / 168)
    shares()
