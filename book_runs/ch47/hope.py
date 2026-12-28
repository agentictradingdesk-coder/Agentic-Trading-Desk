#!/usr/bin/env python3
""""I will stop when I am back at zero." How often does a dead rule come back?

needs: nothing
takes: 1 s
came out: 10 usual moves behind, it is back at zero within 1,000 days in 27.2 of 100 cases, and the others are then 79 behind. 20 behind, in 7.7
The rule is right on half of the days and wins or loses one usual move. Every day costs a little: 0.2 in 100 for each change of place, a change on 54 of 100 days, and a usual
day of Bitcoin moves 1.763 in 100 (the daily rule of chapter 43). 20,000 lives.
"""
import numpy as np

LIVES, DAYS = 20000, 1000
COST = 0.2 * 0.54 / 1.763


def main():
    dice = np.random.default_rng(411)
    print(f"a day costs {COST:.3f} usual moves")
    for behind in (10, 20):
        result = np.cumsum(np.where(dice.random((LIVES, DAYS)) < 0.5, 1.0, -1.0) - COST, axis=1) - behind
        back = (result >= 0).any(axis=1)
        when = (result >= 0).argmax(axis=1)[back]
        print(f"{behind} usual moves behind: back at zero within {DAYS:,} days in {100 * back.mean():.1f} of 100 cases, half of those within {np.median(when):.0f} days. "
              f"The others are then {-np.median(result[~back, -1]):.0f} behind")


if __name__ == "__main__":
    main()
