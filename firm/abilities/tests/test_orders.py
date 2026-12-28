"""Does what-orders-cost find the cost that we built into the orders, with and without a table of prices?"""
import csv
import datetime
import os
import random
import subprocess
import sys
import tempfile
import unittest
from math import sqrt

HOME = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ready", "what-orders-cost")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HOME, "tests"))
import make_orders  # noqa: E402

PRICE, ONE, SURE = "the price ran away while we bought, percent", "one order, all in all, percent", "how sure, percent up or down"


class Orders(unittest.TestCase):
    def go(self, top, *words):
        r = subprocess.run([sys.executable, "-B", os.path.join(HOME, "orders.py"), *words], cwd=top, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def facts(self, top, orders="orders.csv", *prices):
        for words in (("measure", orders, *prices), None, ("big", orders, "answers.csv", "0.9", *prices)):
            if not words:
                make_orders.answer(os.path.join(top, "strange.csv"), top)
                continue
            code, said = self.go(top, *words)
            self.assertEqual(code, 0, said)
        with open(os.path.join(top, "facts.csv"), encoding="utf-8") as fh:
            return {r["what"]: float(r["value"]) for r in csv.DictReader(fh)}

    def test_the_cost_that_we_built_in(self):
        for seed in (8, 9, 10):
            with tempfile.TemporaryDirectory() as top:
                odd = make_orders.make(top, 1500, seed)
                f = self.facts(top)
                truth = make_orders.A + make_orders.B * f["usual move in a day, percent"] * sqrt(f["usual size, percent of the day's volume"] / 100)
                self.assertLess(abs(f[PRICE] - truth), 1.5 * f[SURE], f"firm {seed}")
                with open(os.path.join(top, "strange.csv"), encoding="utf-8") as fh:
                    self.assertGreaterEqual(len({r["nr"] for r in csv.DictReader(fh)} & set(map(str, odd))), 0.8 * len(odd))

    def test_volume_and_usual_move_come_from_the_prices(self):
        """the same orders without after, volume and move, and the prices they were made in"""
        with tempfile.TemporaryDirectory() as top:
            make_orders.make(top, 700, 8)
            whole = self.facts(top)
            with open(os.path.join(top, "orders.csv"), encoding="utf-8") as fh:
                orders = list(csv.DictReader(fh))
            luck = random.Random(1)
            with open(os.path.join(top, "prices.csv"), "w", encoding="utf-8", newline="") as p, open(os.path.join(top, "short.csv"), "w", encoding="utf-8", newline="") as s:
                prices, short = csv.writer(p), csv.writer(s)
                prices.writerow(("date", "name", "close", "volume"))
                short.writerow([c for c in orders[0] if c not in ("after", "volume", "move")])
                for r in orders:
                    r["name"] += r["nr"]                                     # each order has a name of its own, so every number can fit
                    short.writerow([v for c, v in r.items() if c not in ("after", "volume", "move")])
                    day, price, rows = datetime.date.fromisoformat(r["date"]), 50.0, []
                    for back in range(61, 0, -1):
                        rows.append(((day - datetime.timedelta(back)).isoformat(), r["name"], f"{price:.6f}", 1000))
                        price *= 1 + luck.gauss(0, float(r["move"])) / 100
                    prices.writerows([*rows, (r["date"], r["name"], r["after"], r["volume"]), ((day + datetime.timedelta(1)).isoformat(), r["name"], 9999, 1)])
            again = self.facts(top, "short.csv", "prices.csv")
            self.assertLess(abs(again[ONE] - whole[ONE]), whole[SURE] / 2)
            self.assertLess(abs(again["usual move in a day, percent"] / whole["usual move in a day, percent"] - 1), 0.1)

            self.assertIn("Your orders do not say: after, volume, move", self.go(top, "measure", "short.csv")[1])
            with open(os.path.join(top, "prices.csv"), encoding="utf-8") as fh:
                lines = fh.readlines()
            name = orders[0]["name"]
            for keep, says in ((lambda c: c[1] != name, f"has no {name} on"), (lambda c: c[1] != name or c[0] >= orders[0]["date"], "Let it begin three months before")):
                with open(os.path.join(top, "less.csv"), "w", encoding="utf-8") as fh:
                    fh.writelines([lines[0], *(x for x in lines[1:] if keep(x.split(",")))])
                self.assertIn(says, self.go(top, "measure", "short.csv", "less.csv")[1])

    def test_too_few_orders_say_nothing(self):
        with tempfile.TemporaryDirectory() as top:
            make_orders.make(top, 90, 3)
            self.assertIn("nobody can tell the cost from luck", self.go(top, "measure", "orders.csv")[1])


if __name__ == "__main__":
    unittest.main()
