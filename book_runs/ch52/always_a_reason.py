#!/usr/bin/env python3
"""Can you always find a reason afterwards?

needs: bitcoin, shares
takes: 2 s
came out: yes. On 95.3 of 100 days of Bitcoin at least one good reason to buy and at least one good reason to sell fit at the same time, and on no day at all there was none. For the companies it is 67.7
Twelve sentences that are heard on every trading floor, six for buying and six for selling. Each is made into a fixed rule that knows only the days before. Bitcoin from August 2017
to August 2025, and 504 American companies from 2013 to 2018.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def over(x, days, what):
    """what (mean, max, min) of the last so many days, for every day."""
    out = np.full(len(x), np.nan)
    out[days - 1:] = what(np.lib.stride_tricks.sliding_window_view(x, days), axis=1)
    return out


def three_in_a_row(x):
    return x & np.r_[False, x[:-1]] & np.r_[False, False, x[:-2]]


def reasons(close, volume):
    """({reason to buy: on which days it fits}, {reason to sell: ...}), without the first 59 days, for which nobody knows three months."""
    change = np.r_[0, close[1:] / close[:-1] - 1]
    average, high, low = over(close, 50, np.mean), over(close, 60, np.max), over(close, 60, np.min)
    up, down = three_in_a_row(change > 0), three_in_a_row(change < 0)
    busy = volume > 1.5 * over(volume, 20, np.mean)
    buy = {"It has fallen three days in a row, so it is due to turn": down,
           "It has risen three days in a row, so it is running": up,
           "It stands above its average of fifty days, so the trend is up": close > average,
           "It is a tenth or more below its high of three months, so it is cheap": close <= 0.9 * high,
           "It has just made a new high of a month, so the way is clear": close >= over(close, 20, np.max),
           "A great deal was traded on a day when it rose, so big buyers are in": busy & (change > 0)}
    sell = {"It has risen three days in a row, so it is due to turn": up,
            "It has fallen three days in a row, so it is sliding": down,
            "It stands below its average of fifty days, so the trend is down": close < average,
            "It is a tenth or more above its low of three months, so it is dear": close >= 1.1 * low,
            "It has just made a new low of a month, so there is no floor": close <= over(close, 20, np.min),
            "A great deal was traded on a day when it fell, so big sellers are out": busy & (change < 0)}
    return tuple({name: fits[59:] for name, fits in side.items()} for side in (buy, sell))


def report(name, all_):
    buy, sell = ({reason: np.concatenate([one[side][reason] for one in all_]) for reason in all_[0][side]} for side in (0, 1))
    b, s = (np.any(list(side.values()), axis=0) for side in (buy, sell))
    print(f"{name}, {len(b):,} days: a reason to buy on {100 * b.mean():.1f} of 100, a reason to sell on {100 * s.mean():.1f}, both on {100 * (b & s).mean():.1f}, none on {100 * (~b & ~s).mean():.1f}")
    for what, side in (("buy", buy), ("sell", sell)):
        for reason, fits in side.items():
            print(f"   {what:<5}{100 * fits.mean():5.1f}  {reason}")


def bitcoin():
    minute, close, traded = prices.minutes("BTC", "close", "traded")
    day = minute // 1440
    first = np.r_[0, np.flatnonzero(np.diff(day)) + 1]
    return reasons(close[np.r_[first[1:] - 1, len(day) - 1]], np.add.reduceat(traded, first))


def main():
    report("Bitcoin", [bitcoin()])
    shares = [rows for rows in prices.share_rows("close", "volume").values() if len(rows) >= 100]
    report(f"{len(shares)} companies", [reasons(*np.array([row[1:] for row in rows]).T) for rows in shares])


if __name__ == "__main__":
    main()
