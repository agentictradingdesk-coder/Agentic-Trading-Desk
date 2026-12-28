#!/usr/bin/env python3
"""How much of a result hangs on its five best days?

needs: shares, bitcoin
takes: 2 s
came out: the rule "up today, down tomorrow" has made 146 in 100 on 2,631 days of Bitcoin, and 112 of them on its five best days. Without them 34 are left
Next to it: just holding Bitcoin, and just holding the average of the 505 companies. No costs.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402


def main():
    _, bitcoin = prices.bitcoin_days()
    _, companies = prices.average_day(prices.share_closes())
    other_way = np.where(bitcoin[:-1] > 0, -bitcoin[1:], bitcoin[1:])
    for name, result in (("up today, down tomorrow, Bitcoin", other_way), ("holding Bitcoin", bitcoin), ("holding the average company", companies)):
        order = np.sort(result)[::-1]
        total, best, worst = result.sum(), order[:5].sum(), order[-5:].sum()
        print(f"{name:<33} {len(result):,} days, {total:+.0f} in 100. The five best days {best:+.0f} ({', '.join(f'{x:.0f}' for x in order[:5])}). Without them {total - best:+.0f}, "
              f"without the five worst {total - worst:+.0f}")


if __name__ == "__main__":
    main()
