#!/usr/bin/env python3
"""There is hardly anything to find. How good does a learner look when tomorrow leaks into its table?

needs: bitcoin
takes: 14 s
came out: learning honestly it is right in 51.6 of 100 cases, a little less often than somebody who always says "higher" (53.4). When the days are mixed before they are divided it is right in 64.6, and in 61.6 when the market is empty and there is nothing to find at all
The question: is the price of Bitcoin higher ten days later? The learner looks for the 15 most similar days that it knows and takes the answer of the majority. Every version runs on
the real days, August 2017 to October 2024, and in 20 empty markets: the same days, shuffled. In an empty market nobody can be better than the mug that always says the usual answer.
Whatever is found there is a leak.
"""
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import prices  # noqa: E402

LIKE, AHEAD, EMPTY = 15, 10, 20
dice = np.random.default_rng(32)


def cards(change):
    """(four clues for every day, is it higher ten days later?): the way of the last 5, 20 and 60 days, and how wild the last 20 days were."""
    price = np.r_[0, np.cumsum(np.log1p(change / 100))]
    n, clues = len(price), []
    for back in (5, 20, 60):
        way = np.full(n, np.nan)
        way[back:] = price[back:] - price[:-back]
        clues.append(way)
    total = np.cumsum(np.r_[0, abs(change)])
    wild = np.full(n, np.nan)
    wild[20:] = (total[20:] - total[:-20]) / 20
    clues.append(wild)
    known = slice(61, n - AHEAD)
    return np.array(clues).T[known], (price[AHEAD:] > price[:-AHEAD])[61:]


def learn(clues, higher, new, ruler):
    """What the 15 most similar known days say about new ones. ruler: the days that tell what is normal."""
    middle, wide = ruler.mean(axis=0), ruler.std(axis=0)
    _, like = cKDTree((clues - middle) / wide).query((new - middle) / wide, k=LIKE)
    return higher[like].mean(axis=1) > 0.5


def best_of_useless(useless, higher, chosen_on, test):
    """Ten of 1,000 clues that mean nothing, chosen because they fitted best on some days."""
    fits = np.array([np.corrcoef(clue[chosen_on], higher[chosen_on])[0, 1] for clue in useless.T])
    ten = np.argsort(-abs(fits))[:10]
    return (useless[test][:, ten] * np.sign(fits[ten])).sum(axis=1) > 0


def versions(change):
    """{name: right in 100}"""
    X, higher = cards(change)
    y, n = higher.astype(float), len(higher)
    cut = int(n * 0.6)
    before, test = np.arange(cut - AHEAD), np.arange(cut, n)
    right = {}

    def score(name, says, days):
        right[name] = 100 * np.mean(says == higher[days])

    score("the mug: always the usual answer", np.full(len(test), y[before].mean() > 0.5), test)
    score("an honest walk through time", learn(X[before], y[before], X[test], X[before]), test)
    score("what is normal is taken from all days", learn(X[before], y[before], X[test], X), test)
    score("it learns from yesterday's card, whose answer comes in nine days", np.array([learn(X[:t], y[:t], X[t:t + 1], X[:t])[0] for t in test]), test)
    mixed = dice.permutation(n)
    some, rest = mixed[:cut], mixed[cut:]
    score("the days are mixed before they are divided", learn(X[some], y[some], X[rest], X[some]), rest)
    useless = dice.normal(size=(n, 1000))
    score("the best 10 of 1,000 useless clues, chosen on all days", best_of_useless(useless, y, np.arange(n), test), test)
    score("the best 10 of 1,000 useless clues, chosen on the days before", best_of_useless(useless, y, before, test), test)
    return right


def main():
    _, change = prices.bitcoin_days()
    real = versions(change)
    empty = [versions(dice.permutation(change)) for _ in range(EMPTY)]
    print(f"right in 100, {len(change):,} days of Bitcoin{'':34} real days   {EMPTY} empty markets")
    for name, right in real.items():
        print(f"{name:<66}{right:9.1f}{np.mean([e[name] for e in empty]):19.1f}")


if __name__ == "__main__":
    main()
