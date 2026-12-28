#!/usr/bin/env python3
"""Did it go up on Tuesday? How often does the answer depend on whose Tuesday it is?

needs: bitcoin, shares
takes: 2 s
came out: on 50.0 of 100 days five honest clocks do not give the same answer. London's winter time and New York differ on 19.1 of 100 days, London's winter time and Tokyo on 32.3
Bitcoin, January 2018 to August 2025: from midnight to midnight in four cities, and from closing bell to closing bell in New York. The 505 companies: since the opening, or since
yesterday's close?
"""
import datetime
import os
import sys
import zoneinfo

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

FIRST, LAST, ONE_DAY = datetime.date(2018, 1, 1), datetime.date(2025, 8, 30), datetime.timedelta(1)
CLOCKS = {"London, winter time": ("UTC", 0, 0), "New York": ("America/New_York", 0, 0), "Madrid": ("Europe/Madrid", 0, 0), "Tokyo": ("Asia/Tokyo", 0, 0),
          "New York, bell to bell": ("America/New_York", 16, 1)}                 # (zone, the hour at which a day begins, on the day before?)


def moves(minute, close, zone, hour, before):
    """The change on every day of this clock."""
    days = [FIRST + ONE_DAY * (i - before) for i in range((LAST - FIRST).days + 2)]
    starts = [int(datetime.datetime(d.year, d.month, d.day, hour, tzinfo=zoneinfo.ZoneInfo(zone)).timestamp()) // 60 for d in days]
    price = close[np.searchsorted(minute, starts) - 1]                            # the last minute that is over by then
    return price[1:] / price[:-1] - 1


def bitcoin():
    minute, close = prices.minutes("BTC", "close", since="2017-12")
    change = {name: moves(minute, close, *clock) for name, clock in CLOCKS.items()}
    way = np.sign(list(change.values()))
    print(f"Bitcoin, {way.shape[1]:,} days. Another answer than London's winter time: " + ", ".join(f"{name} on {100 * (w != way[0]).mean():.1f} of 100 days" for name, w in zip(CLOCKS, way) if name != "London, winter time"))
    differ = (way != way[0]).any(axis=0)
    tuesday = np.arange(way.shape[1]) % 7 == (1 - FIRST.weekday()) % 7
    print(f"not the same answer on all five clocks: on {100 * differ.mean():.1f} of 100 days, on {100 * differ[tuesday].mean():.1f} of 100 Tuesdays ({tuesday.sum()})")
    for i in np.argsort(-abs(change["London, winter time"] - change["Tokyo"]))[:3]:
        print(f"   {FIRST + ONE_DAY * int(i)}: " + ", ".join(f"{name} {100 * c[i]:+.1f}" for name, c in change.items()))


def shares():
    since_open, since_close = [], []
    for rows in prices.share_rows("open", "close").values():
        for (_, _, before), (_, opened, close) in zip(rows, rows[1:]):
            since_open.append(np.sign(close - opened))
            since_close.append(np.sign(close - before))
    a, b = np.array(since_open), np.array(since_close)
    print(f"the companies, {len(a):,} days: since the opening and since yesterday's close, another answer on {100 * (a != b).mean():.1f} of 100 days, the opposite on {100 * (a * b < 0).mean():.1f}")


if __name__ == "__main__":
    bitcoin()
    shares()
