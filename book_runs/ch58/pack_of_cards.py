#!/usr/bin/env python3
"""Six pages for six troubles, one drill a month. Do you throw a die for the page, or do you draw from a pack of cards?

needs: nothing
takes: 6 s
came out: with a die, one page or more has never been practised after 12 drills in 80 of 100 cases, and it takes 18 drills in the middle case until all six have come up. With a pack all six come up within 8 drills
One drill in four is empty, so that nobody can be sure that today there is trouble. The pack has eight cards, six pages and two empty ones; a card that was drawn stays out until
the pack is used up.
"""
from math import comb

import numpy as np

CASES, PAGES, DRILLS = 200000, 6, 48
dice = np.random.default_rng(152)


def missing(pages, drills):
    """In how many of 100 cases a page has never come up in so many drills with a die, none of them empty (exact)."""
    return 100 * (1 - sum((-1) ** j * comb(pages, j) * ((pages - j) / pages) ** drills for j in range(pages + 1)))


def drills_until_all(drawn):
    """The drill in which the last of the six pages comes up for the first time."""
    first = [np.where((drawn == page).any(axis=1), (drawn == page).argmax(axis=1) + 1, 99) for page in range(PAGES)]
    return np.max(first, axis=0)


def main():
    drawn = np.where(dice.random((CASES, DRILLS)) < 0.25, -1, dice.integers(0, PAGES, (CASES, DRILLS)))          # -1 = an empty one
    for drills in (8, 12, 24):
        so_far = drawn[:, :drills]
        never = PAGES - sum((so_far == page).any(axis=1).astype(int) for page in range(PAGES))
        print(f"a die, {drills:2} drills: a page was never practised in {100 * (never > 0).mean():.0f} of 100 cases, {never.mean():.2f} pages are missing on average, "
              f"no drill was empty in {100 * (so_far >= 0).all(axis=1).mean():.1f} of 100")
    until = drills_until_all(drawn)
    print(f"a die: all six pages have come up after {np.median(until):.0f} drills in the middle case, after {np.percentile(until, 90):.0f} in nine of ten")
    pack = np.argsort(dice.random((CASES, 8)), axis=1)
    last = np.where(pack < PAGES, np.arange(1, 9), 0).max(axis=1)[:20000]
    print(f"a pack: all six after {last.max()} drills at the latest, after {last.mean():.2f} on average, and 2 of 8 are empty")
    print("a die and no empty drill (exact): in so many of 100 cases a page is still missing after 8, 9, 12 and 24 drills")
    for pages in (5, 6, 8):
        print(f"   {pages} pages:" + "".join(f"{missing(pages, drills):5.0f}" for drills in (8, 9, 12, 24)))
    print(f"   6 pages: all have come up after {6 * sum(1 / i for i in range(1, 7)):.1f} drills on average")


if __name__ == "__main__":
    main()
