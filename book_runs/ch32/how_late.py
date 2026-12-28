#!/usr/bin/env python3
"""A reading is taken a few seconds too late, and the line in the table does not say so. How clever does the rule look then?

needs: seconds
takes: 16 s
came out: taken on time, the reading is right in 50.5 of 100 minutes, a coin. Ten seconds too late it is right in 54.9, half a minute too late in 63.8, and 55 seconds too late in 75.9
Bitcoin, every second of January to August 2024. At every full minute the rule looks at the last 60 seconds: have more dollars been bought, or more sold? Then it says that the price
goes the same way in the next minute. Only the end of the 60 seconds slips.
"""
import concurrent.futures
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

LATE = (0, 5, 10, 15, 20, 30, 40, 50, 55, 60)


def one_month(month):
    """{seconds too late: (right, asked)}"""
    start, price, money, bought, _ = prices.seconds(month)
    pushed = np.concatenate([[0], np.cumsum(2 * bought - money)])                 # dollars bought minus dollars sold, up to every second
    minute = np.arange(120 - start % 60, len(price) - 200, 60)
    goes = np.sign(price[minute + 59] - price[minute - 1])
    out = {}
    for late in LATE:
        says = np.sign(pushed[minute + late] - pushed[minute + late - 60])
        asked = (goes != 0) & (says != 0)
        out[late] = int((says[asked] == goes[asked]).sum()), int(asked.sum())
    return out


def main():
    prices.need("seconds")
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        months = list(pool.map(one_month, prices.SECONDS))
    print("seconds too late     right     asked   right in 100")
    for late in LATE:
        right, asked = (sum(m[late][i] for m in months) for i in (0, 1))
        print(f"{late:16}{right:10,}{asked:10,}{100 * right / asked:15.1f}")
    for late in (0, 55):
        print(f"month by month, {late:2} seconds too late: " + ", ".join(f"{100 * m[late][0] / m[late][1]:.1f}" for m in months))


if __name__ == "__main__":
    main()
