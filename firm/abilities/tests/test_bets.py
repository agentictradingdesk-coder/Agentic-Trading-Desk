"""Does count-the-bets find the names that hang together, and does it find nothing where there is only luck?"""
import csv
import json
import os
import random
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ready", "count-the-bets")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HOME, "tests"))
import make_book  # noqa: E402


def groups(top):
    r = subprocess.run([sys.executable, "-B", os.path.join(HOME, "bets.py"), "together", "book.csv", "prices.csv"], cwd=top, capture_output=True, text=True)
    assert not r.returncode, r.stderr
    found = {}
    with open(os.path.join(top, "groups.csv"), encoding="utf-8") as fh:
        for x in csv.DictReader(fh):
            found.setdefault(x["group"], set()).add(x["name"])
    return list(found.values())


class Bets(unittest.TestCase):
    def test_the_hidden_ones_are_found(self):
        def one(seed):
            with tempfile.TemporaryDirectory() as top:
                make_book.make(top, seed)
                with open(os.path.join(top, "truth.json"), encoding="utf-8") as fh:
                    truth = json.load(fh)
                return seed, groups(top), [set(truth[k]) for k in ("buyer", "loans", "banks")]
        with ThreadPoolExecutor(4) as pool:
            for seed, found, truth in pool.map(one, range(4, 8)):
                self.assertEqual(sorted(map(sorted, found)), sorted(map(sorted, truth)), f"book {seed}")

    def test_luck_makes_no_groups(self):
        """the same moves, but the days of each name shuffled: now nothing hangs together"""
        def one(seed):
            luck = random.Random(seed)
            with tempfile.TemporaryDirectory() as top:
                make_book.make(top, 4)
                price = {}
                with open(os.path.join(top, "prices.csv"), encoding="utf-8") as fh:
                    for r in csv.DictReader(fh):
                        price.setdefault(r["name"], []).append((r["date"], float(r["close"])))
                with open(os.path.join(top, "prices.csv"), "w", encoding="utf-8", newline="") as fh:
                    w = csv.writer(fh)
                    w.writerow(("date", "name", "close"))
                    for name, p in price.items():
                        steps, now = [b / a for (_, a), (_, b) in zip(p, p[1:])], 50.0
                        luck.shuffle(steps)
                        for (day, _), step in zip(p, [1.0, *steps]):
                            now *= step
                            w.writerow((day, name, f"{now:.4f}"))
                return len(groups(top))
        with ThreadPoolExecutor(4) as pool:
            self.assertLessEqual(sum(pool.map(one, range(8))), 1)


if __name__ == "__main__":
    unittest.main()
