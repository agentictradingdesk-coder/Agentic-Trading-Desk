#!/usr/bin/env python3
"""Why did some falls come back and others not? Twelve explanations that were found in two years. Do they hold in the third?

needs: shares
takes: 3 s
came out: only 5 of 12 explanations point in the same direction a year later, and 4 of them are still at least half as strong. The best one, "it was a Monday", goes from +19.6 to -10.4
Falls of 5 in 100 or more in one day, 505 American companies. The explanations are read off the 713 falls of 2013 and 2014, and then put to the 915 falls of 2015.
"""
import collections
import datetime
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def explanations(rows, i, market):
    """{explanation: does it fit this fall?}, only from what was known on the evening of the fall."""
    day, opened, high, low, close, volume = rows[i]
    closes = [r[4] for r in rows[i - 60:i]]
    before, week_before = closes[-1], closes[-6]
    changes = [abs(b / a - 1) for a, b in zip(closes, closes[1:])]
    weekday = datetime.date.fromisoformat(day).weekday()
    return {"it fell with the whole market": market <= -1,
            "it fell alone": market > -0.3,
            "more than three times the usual trading": volume > 3 * np.median([r[5] for r in rows[i - 20:i]]),
            "it ended the day at the bottom": close - low <= 0.2 * (high - low),
            "it opened with a gap": opened / before - 1 <= -0.03,
            "it had been falling for days": before / week_before - 1 <= -0.05,
            "it had been rising for days": before / week_before - 1 >= 0.05,
            "it was a Monday": weekday == 0,
            "it was a Friday": weekday == 4,
            "the share is cheap": close < 20,
            "the fall was very large, over ten": 100 * (close / before - 1) <= -10,
            "the share is always wild": 100 * np.median(changes) > 1.5}


def the_falls():
    """[(day, higher the next evening?, explanations)]"""
    shares = prices.share_rows("open", "high", "low", "close", "volume")
    average = collections.defaultdict(list)
    for rows in shares.values():
        for a, b in zip(rows, rows[1:]):
            average[b[0]].append(100 * (b[4] / a[4] - 1))
    average = {day: np.mean(changes) for day, changes in average.items()}
    out = []
    for rows in shares.values():
        for i in range(61, len(rows) - 1):
            day, close = rows[i][0], rows[i][4]
            if day <= "2015-12-31" and 100 * (close / rows[i - 1][4] - 1) <= -5:
                out.append((day, rows[i + 1][4] > close, explanations(rows, i, average[day])))
    return out


def difference(falls, why):
    """(points more often higher when the explanation fits, how many falls it fits, how many of 100 of those were higher)"""
    fits, not_ = ([higher for _, higher, whys in falls if whys[why] == yes] for yes in (True, False))
    return 100 * (np.mean(fits) - np.mean(not_)), len(fits), 100 * np.mean(fits)


def main():
    falls = the_falls()
    first, third = [f for f in falls if f[0] < "2015"], [f for f in falls if f[0] >= "2015"]
    for name, some in (("2013 and 2014", first), ("2015", third)):
        print(f"{name}: {len(some)} falls, higher the next evening {100 * np.mean([f[1] for f in some]):.1f} of 100")
    print(f"{'points more often higher':<42}2013 and 2014              2015")
    found = sorted(((why, difference(first, why)) for why in falls[0][2]), key=lambda x: -abs(x[1][0]))
    same = strong = 0
    for why, (points, n, share) in found:
        later, n_later, share_later = difference(third, why)
        same += points * later > 0
        strong += points * later > 0 and abs(later) >= abs(points) / 2
        print(f"{why:<42}{points:+5.1f} ({n} falls, {share:.0f} of 100)   {later:+5.1f} ({n_later}, {share_later:.0f})")
    print(f"the same direction: {same} of {len(found)}, and at least half as strong: {strong}")


if __name__ == "__main__":
    main()
