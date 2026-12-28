"""The four made-up markets: the scripted analyst, the referee, and the answers.

usage: python3 examples/four_markets/test_four_markets.py
why: book chapter 36
Plays examples/four_markets/example.py once (about half a minute) and looks at what came out. Standard library only; needs git.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class FourMarkets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="four_markets_")
        cls.out = os.path.join(cls.tmp, "ex")
        r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "example.py"), cls.out], capture_output=True, text=True, timeout=900)
        cls.log = r.stdout + r.stderr
        if r.returncode:
            raise AssertionError(cls.log[-3000:])
        cls.rows = {x.split("\t")[0]: x.split("\t") for x in read(os.path.join(cls.out, "SCORE.tsv")).splitlines()[1:]}

    @classmethod
    def tearDownClass(cls):
        for d, _, _ in os.walk(cls.tmp):                    # the markets lock their sealed files
            os.chmod(d, 0o755)
        shutil.rmtree(cls.tmp)

    def test_the_same_seeds_give_the_same_table(self):
        self.assertEqual(read(os.path.join(self.out, "SCORE.tsv")), read(os.path.join(HERE, "example", "SCORE.tsv")))

    def test_a_the_planted_kind_is_found_and_passes(self):
        a = self.rows["A"]
        self.assertEqual(a[3], "yes: " + a[2])
        self.assertEqual((a[4], a[6]), ("PASS", "yes"))

    def test_b_luck_is_stopped(self):
        b = self.rows["B"]
        self.assertEqual((b[2], b[4], b[6]), ("nothing", "FAIL", "yes"))
        self.assertIn("once luck is counted", self.log)

    def test_c_the_trap_is_named_and_left_out(self):
        self.assertIn("taker_signal=yes would show", self.log)
        c = self.rows["C"]
        self.assertNotIn("taker_signal", c[3])
        self.assertEqual((c[2], c[4], c[6]), ("nothing", "FAIL", "yes"))

    def test_d_a_rare_cousin_is_a_miss_not_a_false_yes(self):
        d = self.rows["D"]
        self.assertNotEqual(d[3], "yes: " + d[2])
        self.assertEqual((d[4], d[6]), ("FAIL", "no"))
        self.assertIn("fewer than min_drops", self.log)

    def test_the_answers_stay_outside_every_market(self):
        for w in "ABCD":
            proj = os.path.join(self.out, w, "w01", "project")
            self.assertFalse([f for _, _, fs in os.walk(proj) for f in fs if f.endswith(".json") and "key" in f])
            self.assertTrue(os.path.isfile(os.path.join(self.out, "keys_" + w, "w01.json")))

    def test_the_analyst_never_sees_the_makers_of_the_market(self):
        for w in "ABCD":
            tools = os.path.join(self.out, w, "w01", "project", "tools")
            for name in ("make_world.py", "data/make_world.py", "simulator.py", "models/simulator.py"):
                self.assertFalse(os.path.lexists(os.path.join(tools, name)), name)
            self.assertFalse(os.path.exists(os.path.join(tools, "..", "examples")))


if __name__ == "__main__":
    unittest.main()
