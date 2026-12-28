#!/usr/bin/env python3
"""What did Bitcoin do on 13 March 2020?

needs: bitcoin
takes: 1 s
came out: in Tokyo it fell by 11.5 in 100 on that day, in Madrid by 3.5. In New York it rose by 7.9, and by London's winter time by 16.2. All four are right
One day of 24 hours in four cities. Only midnight is somewhere else.
"""
import datetime
import os
import sys
import zoneinfo

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

CITIES = {"Tokyo": "Asia/Tokyo", "Madrid": "Europe/Madrid", "London (winter time)": "UTC", "New York": "America/New_York"}


def main():
    minute, close = prices.minutes("BTC", "close", since="2020-03", until="2020-03")
    price = dict(zip(minute.tolist(), close.tolist()))
    for city, zone in CITIES.items():
        first, last = (int(datetime.datetime(2020, 3, day, tzinfo=zoneinfo.ZoneInfo(zone)).timestamp()) // 60 - 1 for day in (13, 14))
        print(f"{city:<21}from {price[first]:,.2f} to {price[last]:,.2f} dollars: {100 * (price[last] / price[first] - 1):+.1f} in 100")


if __name__ == "__main__":
    main()
