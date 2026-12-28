"""Does sees-tomorrow find every backtest that looks ahead, and does it leave the honest ones alone? Twelve that do, each repaired once, and four honest ones."""
import csv
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ready", "sees-tomorrow")
BOTS = os.path.join(HOME, "tests", "bots")
sys.dont_write_bytecode = True
sys.path.insert(0, HOME)
sys.path.insert(0, BOTS)
import make_dice  # noqa: E402
import tomorrow  # noqa: E402

DAY = "import csv, sys\nrows = list(csv.DictReader(open(sys.argv[1])))\nout = open(sys.argv[2], 'w')\nout.write('date,name,side,price\\n')\n"


class Tomorrow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.top = tempfile.TemporaryDirectory()
        cls.dice = os.path.join(cls.top.name, "dice.csv")
        make_dice.make(cls.top.name, 12, 260, seed=7)

    @classmethod
    def tearDownClass(cls):
        cls.top.cleanup()

    def look(self, start, more="none", at_once=1):
        """(the facts, or nothing; what it said)"""
        with tempfile.TemporaryDirectory() as here:
            r = subprocess.run([sys.executable, "-B", os.path.join(HOME, "tomorrow.py"), "look", self.dice, "--start", start, "--more", more, "--at-once", str(at_once)],
                               cwd=here, capture_output=True, text=True)
            if r.returncode:
                return None, r.stdout + r.stderr
            with open(os.path.join(here, "facts.csv"), encoding="utf-8") as fh:
                return {x["what"]: x["value"] for x in csv.DictReader(fh)}, r.stdout

    def program(self, text):
        path = os.path.join(self.top.name, "backtest.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(DAY + text)
        return f"python3 {path} DATA ORDERS"

    def test_twelve_that_see_tomorrow_and_sixteen_that_do_not(self):
        bots = [f for f in sorted(os.listdir(BOTS)) if f.endswith(".py") and f not in ("market.py", "make_dice.py")]

        def one(f):
            numbers = "quarters" in f
            return self.look(f"python3 {BOTS}/{f} DATA ORDERS" + " MORE1" * numbers, f"{self.top.name}/numbers.csv:published" if numbers else "none")
        with ThreadPoolExecutor(4) as pool:
            for f, (facts, said) in zip(bots, pool.map(one, bots)):
                honest = f.startswith(("honest_", "repaired_"))
                self.assertTrue(facts, f"{f}: {said}")
                self.assertEqual(facts["verdict"] == tomorrow.CLEAN, honest, f"{f}: {facts}")
        self.assertEqual(sum(not f.startswith(("honest_", "repaired_")) for f in bots), 12)

    def test_another_future_leaves_the_past_alone_and_looks_like_a_market(self):
        t = tomorrow.Table(self.dice, "date", "name")
        for seed in (1, 2):
            rows = {(r[0], r[1]): r for r in t.other_future(t.days[100], seed, "open")}
            changed = 0
            for r in t.rows:
                o = rows[r[0], r[1]]
                if r[0] < t.days[100]:
                    self.assertEqual(r, o)
                else:
                    changed += r[5] != o[5]
                    self.assertLessEqual(float(o[4]), float(o[2]) * 1.0001)
                    self.assertGreaterEqual(float(o[3]), float(o[2]) * 0.9999)
                if r[0] == t.days[100]:
                    self.assertEqual(r[2], o[2], "what is known when the day begins")
            self.assertGreater(changed, 1500)

    def test_a_backtest_that_does_not_read_the_prices(self):
        facts, said = self.look(self.program("out.write('2024-02-01,ASH,buy,3\\n')\n"))
        self.assertIsNone(facts)
        self.assertIn("does not read DATA", said)

    def test_a_backtest_that_throws_dice_itself(self):
        facts, said = self.look(self.program("import random\nfor r in rows:\n    if random.random() < 0.1:\n        out.write(f\"{r['date']},{r['name']},buy,{r['open']}\\n\")\n"))
        self.assertIsNone(facts)
        self.assertIn("something else each time", said)

    def test_a_backtest_that_fails_says_why(self):
        facts, said = self.look(self.program("raise SystemExit('no key for the data')\n"))
        self.assertIsNone(facts)
        self.assertIn("no key for the data", said)

    def test_the_opening_it_decides_with(self):
        text = "last = {}\nfor r in rows:\n    if r['name'] in last and float(r['open']) < last[r['name']] * 0.99:\n        out.write(f\"{r['date']},{r['name']},buy,{r['open']}\\n\")\n    last[r['name']] = float(r['close'] or r['open'])\n"
        facts, _ = self.look(self.program(text), at_once=4)
        self.assertEqual(facts["verdict"], tomorrow.SAME)

    def test_a_repair_in_a_folder_below(self):
        lab, here = os.path.join(self.top.name, "lab"), os.path.join(self.top.name, "here")
        os.makedirs(os.path.join(lab, "rules"))
        os.makedirs(here)
        with open(os.path.join(lab, "main.py"), "w", encoding="utf-8") as fh:
            fh.write("import csv, sys\nfrom rules.mine import wants\nby = {}\nfor r in csv.DictReader(open(sys.argv[1])):\n    by.setdefault(r['name'], []).append(r)\nout = open(sys.argv[2], 'w')\n"
                     "out.write('date,name,side,price\\n')\nfor n, d in by.items():\n    for k in range(5, len(d) - 2):\n        if wants(d, k):\n            out.write(f\"{d[k]['date']},{n},buy,{d[k]['open']}\\n\")\n")
        rule = os.path.join(lab, "rules", "mine.py")
        line = "    return float(d[k + 1]['high']) > float(d[k - 1]['high']) * 1.03"
        with open(rule, "w", encoding="utf-8") as fh:
            fh.write(f"def wants(d, k):\n{line}\n")
        call = [sys.executable, "-B", os.path.join(HOME, "tomorrow.py")]
        start = ["--start", f"cd {lab} && python3 main.py DATA ORDERS"]
        self.assertEqual(subprocess.run([*call, "look", self.dice, *start], cwd=here).returncode, 0)
        for name, text in (("where.csv", f'file,line,code,why,repair\n{rule},2,"{line.strip()}",tomorrow,yesterday\n'), ("repaired.txt", "def wants(d, k):\n" + line.replace("k + 1", "k - 2") + "\n")):
            with open(os.path.join(here, name), "w", encoding="utf-8") as fh:
                fh.write(text)
        self.assertEqual(subprocess.run([*call, "fits", "where.csv", "facts.csv"], cwd=here).returncode, 0)
        r = subprocess.run([*call, "beside", self.dice, "repaired.txt", "facts.csv", "where.csv", *start], cwd=here, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(os.path.join(here, "before_after.csv"), encoding="utf-8") as fh:
            self.assertIn("verdict,sees tomorrow,nothing found", fh.read())
        with open(rule, encoding="utf-8") as fh:
            self.assertIn("k + 1", fh.read(), "the original stays what it was")


if __name__ == "__main__":
    unittest.main()
