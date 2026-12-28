#!/usr/bin/env python3
"""Bitcoin never closes. Does its busiest half hour move when New York changes its clocks?

needs: bitcoin
takes: 1 s
came out: yes, by one hour. In summer the busiest minute is 14:00 in London's winter time, in winter 15:00, and both are ten o'clock in New York. The half hour after New York opens is 2.11 times as busy as the middle of the day in summer, and 2.21 times in winter
Weekdays from January 2021 to August 2025: dollars traded in every minute of the day, against the middle minute of the same day.
"""
import datetime
import os
import sys
import zoneinfo

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

NEW_YORK = zoneinfo.ZoneInfo("America/New_York")


def clock(minute):
    return f"{minute // 60 % 24:02d}:{minute % 60:02d}"


def main():
    minute, money = prices.minutes("BTC", "money", since="2021-01")
    first = minute[0] // 1440
    table = np.full((minute[-1] // 1440 - first + 1, 1440), np.nan)                # one line a day, one column a minute
    table[minute // 1440 - first, minute % 1440] = money
    behind = {4: [], 5: []}                                                       # hours that New York is behind London's winter time: 4 in summer, 5 in winter
    for i, day in enumerate(table):
        noon = datetime.datetime.fromtimestamp((first + i) * 86400 + 43200, datetime.timezone.utc)
        if noon.weekday() <= 4 and np.isfinite(day).sum() >= 1430:
            behind[-int(noon.astimezone(NEW_YORK).utcoffset().total_seconds() // 3600)].append(day / (np.nanmedian(day) or 1))
    for hours, days in behind.items():
        usual = np.nanmedian(days, axis=0)
        top = np.argsort(-usual, kind="stable")[:6]
        print(f"New York {hours} hours behind, {len(days)} days. The busiest minutes: " + "; ".join(f"{clock(m)}, in New York {clock(m - 60 * hours)}, {usual[m]:.1f} times the middle" for m in top))
        half = {name: np.mean(usual[(np.arange(30) + 60 * hours + start) % 1440]) for name, start in (("09:30 to 10:00 in New York", 570), ("an hour earlier", 510), ("an hour later", 630))}
        print("   " + ", ".join(f"{name}: {times:.2f}" for name, times in half.items()))


if __name__ == "__main__":
    main()
