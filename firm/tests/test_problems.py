"""Does the page about the six hard problems say what really comes out? Runs every demo and looks its numbers up in problems/README.md."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "problems")
sys.dont_write_bytecode = True
# {problem: (what the demo has to say, what the page says about it)}
SAYS = {
    "backtest": (["It earned 4.80% per trade. Without tomorrow in it: -0.20%", "it still sees tomorrow"], ["earned 4.80% per trade, and -0.20% when it was repaired"]),
    "broker": (["65 differences: 56 are only written another way, 9 are mistakes", "303,306.55 apart", "303,307.36"], ["65 differences. 56 are only written another way. 9 are mistakes", "303,306.55 euros apart"]),
    "files": (["65 differences: 56 are only written another way, 9 are mistakes", "'11/13/2026' is no day that is written day month year"], ["In the end stands the same list of mistakes"]),
    "bets": (["It looks like 37.0 bets. It is 3.9", "16 names hang on one customer: 46.9% of the money, and 75.7%"], ["It looks like 37 bets and is 4", "47% of the money, and 76%"]),
    "orders": (["One order costs 0.335%", "runs away while we buy: 0.162%", "went on without us: 0.163%", "at 1.6 times today's size, and from 3.5 times"], ["| **one order, all in all** | **0.34%**, 0.05% more or less |", "at 1.6 times today's size, and from 3.5 times"]),
    "falls": (["nothing known      98 falls   +4.49%", "own numbers       116 falls   -2.21%", "all together      472 falls   +0.34%"], ["| nothing known | 98 | +4.49% | comes back |", "| own bad numbers | 116 | -2.21% | falls on |", "| all together | 472 | +0.34% | nobody can tell |"]),
}


class Problems(unittest.TestCase):
    def test_the_page_says_what_comes_out(self):
        with open(os.path.join(HOME, "README.md"), encoding="utf-8") as fh:
            page = re.sub(r"\s+", " ", fh.read())

        def one(name):
            with tempfile.TemporaryDirectory() as top:
                r = subprocess.run([sys.executable, "-B", os.path.join(HOME, "demo.py"), name, os.path.join(top, "new")], capture_output=True, text=True)
                return name, r.stdout + r.stderr, os.path.isfile(os.path.join(top, "new", "result.json"))
        with ThreadPoolExecutor(3) as pool:
            for name, said, there in pool.map(one, SAYS):
                self.assertTrue(there, f"{name}: {said}")
                for words in SAYS[name][0] + ["NOT YET"]:
                    self.assertIn(words, said, name)
                for words in SAYS[name][1]:
                    self.assertIn(words, page, name)

    def test_a_small_night_of_reports(self):
        with tempfile.TemporaryDirectory() as top:
            r = subprocess.run([sys.executable, "-B", "-c", f"import json, sys; sys.path.insert(0, {HOME!r}); import demo; print(json.dumps(demo.reports({top!r}, lambda _: None, 40)))"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            night = json.loads(r.stdout)["wanted_more"]
        self.assertGreater(night["alone"]["wrong"], 5)
        self.assertGreater(night["alone"]["accused"], 0)
        self.assertEqual((night["end"]["wrong"], night["end"]["missing"], night["end"]["accused"], night["done_at_the_end"]), (0, 0, 0, 40))


if __name__ == "__main__":
    unittest.main()
