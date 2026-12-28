#!/usr/bin/env python3
"""The exchange was gone for hours. Where is the price when it comes back?

needs: bitcoin, shares
takes: 2 s
came out: the first price is the old one, in 25 of 33 cases to the hundredth. Then it moves: 0.50 in 100 within the first minute in the middle case, against 0.03 in an ordinary one. After the longest hole it was 7.40 in 100 higher five minutes later
Every hole of ten minutes or more in the minutes of Bitcoin, August 2017 to August 2025. The companies sleep every night: an emergency exit 2 in 100 below the evening price was already
jumped over in the morning on 11 of 100 days on which it was reached.
"""
import datetime
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def bitcoin():
    dice = np.random.default_rng(51)
    minute, first, high, low, last = prices.minutes("BTC", "open", "high", "low", "close")
    holes = np.flatnonzero(np.diff(minute) > 10)                  # the last minute before each hole
    hours = (minute[holes + 1] - minute[holes] - 1) / 60
    back = 100 * (first[holes + 1] / last[holes] - 1)
    print(f"{len(holes)} holes of ten minutes or more, {hours.sum():.0f} hours together, {np.median(hours):.1f} in the middle case")
    print(f"the first price is the last one, to 0.01 in 100: {(abs(back) <= 0.01).sum()} of {len(holes)}, to 0.1: {(abs(back) <= 0.1).sum()}. The largest step: {abs(back).max():.2f}")
    usual = dice.integers(100, len(last) - 100, 20000)            # ordinary minutes to compare with, none of them near a hole
    usual = usual[minute[usual + 61] - minute[usual - 1] == 62]
    for wait in (1, 5, 15, 60):
        then, ordinary = (100 * (last[i + wait] / last[i] - 1) for i in (holes, usual))
        print(f"   {wait:2} minutes later: moved by {np.median(abs(then)):.2f} in 100 in the middle case, ordinary {np.median(abs(ordinary)):.2f}. By 1 or more in {(abs(then) >= 1).sum()} of {len(holes)}, "
              f"ordinary {100 * (abs(ordinary) >= 1).mean():.1f} of 100. The largest {then[np.argmax(abs(then))]:+.1f}")
    span, ordinary = (np.median([100 * (high[i + 1:i + 16].max() / low[i + 1:i + 16].min() - 1) for i in some]) for some in (holes, usual[:4000]))
    print(f"   from the lowest to the highest price of the first quarter of an hour: {span:.2f} in 100, ordinary {ordinary:.2f}")
    for k in np.argsort(-hours, kind="stable")[:6]:
        i = holes[k]
        when = datetime.datetime.fromtimestamp(int(minute[i]) * 60, datetime.timezone.utc)
        print(f"   {when:%d %b %Y}, gone for {hours[k]:.1f} hours: first price {back[k]:+.2f}, " + ", ".join(f"after {w} minutes {100 * (last[i + w] / last[i] - 1):+.2f}" for w in (5, 15, 60)))


def shares():
    nights, reached, jumped = [], 0, []
    for name, rows in prices.share_rows("open", "low", "close").items():
        for (_, _, _, evening), (day, morning, low, _) in zip(rows, rows[1:]):
            if (name, day) in prices.NO_FALLS:
                continue
            step, way_out = 100 * (morning / evening - 1), 0.98 * evening
            nights.append((step, name, day))
            if low <= way_out:
                reached += 1
                if morning <= way_out:
                    jumped.append(step)
    steps = np.array([n[0] for n in nights])
    print(f"the companies, {len(steps):,} nights: 1 in 100 or more away from the evening price in {100 * (abs(steps) >= 1).mean():.1f} of 100. The largest fall: {min(nights)[0]:.1f} ({min(nights)[1]}, {min(nights)[2]})")
    print(f"an exit 2 in 100 below the evening price: reached on {reached:,} days, already jumped over in the morning on {len(jumped):,} ({100 * len(jumped) / reached:.0f} of 100). "
          f"Then it sold {-np.mean(jumped):.2f} lower on average, and one time in ten {-np.quantile(jumped, 0.1):.2f} or more")


if __name__ == "__main__":
    bitcoin()
    shares()
