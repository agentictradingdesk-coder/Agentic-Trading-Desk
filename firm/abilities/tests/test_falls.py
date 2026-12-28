"""Does after-a-fall find what is there, and does it claim nothing where nothing is? We decide what happens after each fall, so we know."""
import csv
import os
import random
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ready", "after-a-fall")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HOME, "tests"))
import make_falls  # noqa: E402


def what_next(seed, mixed=False, gone=0):
    """{reason: what the program says}. mixed: the reasons are dealt out again by luck, so none of them can mean anything. gone: so many of those without news are not traded any more three days later"""
    with tempfile.TemporaryDirectory() as top:
        make_falls.make(top, 140, 750, seed)

        def go(*words):
            r = subprocess.run([sys.executable, "-B", os.path.join(HOME, "falls.py"), *words], cwd=top, capture_output=True, text=True)
            assert not r.returncode, r.stdout + r.stderr
        go("find", "prices.csv", "news.csv", "names.csv", "10")
        make_falls.answer(os.path.join(top, "falls.csv"), top)
        if mixed:
            path = os.path.join(top, "reasons.csv")
            with open(path, encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            why = [r["why"] for r in rows]
            random.Random(seed).shuffle(why)
            with open(path, "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, list(rows[0]))
                w.writeheader()
                w.writerows({**r, "why": y} for r, y in zip(rows, why))
        if gone:
            why, stop = {}, {}
            for file in ("falls.csv", "reasons.csv"):
                with open(os.path.join(top, file), encoding="utf-8") as fh:
                    for r in csv.DictReader(fh):
                        why.setdefault(r["nr"], {}).update(r)
            with open(os.path.join(top, "prices.csv"), encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            days = sorted({r["date"] for r in rows})
            for r in reversed(list(why.values())):
                if r["why"] == "nothing known" and days.index(r["date"]) < len(days) - 11 and len(stop) < gone:
                    stop.setdefault(r["name"], days[days.index(r["date"]) + 3])
            with open(os.path.join(top, "prices.csv"), "w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, list(rows[0]))
                w.writeheader()
                w.writerows(r for r in rows if r["date"] <= stop.get(r["name"], "9"))
            go("find", "prices.csv", "news.csv", "names.csv", "10")
            make_falls.answer(os.path.join(top, "falls.csv"), top)
        go("after", "prices.csv", "falls.csv", "reasons.csv", "10", "0.3")
        if gone:
            with open(os.path.join(top, "facts.csv"), encoding="utf-8") as fh:
                return {r["what"]: r["value"] for r in csv.DictReader(fh)}
        with open(os.path.join(top, "what_next.csv"), encoding="utf-8") as fh:
            return {r["why"]: r["so it"] for r in csv.DictReader(fh)}


class Falls(unittest.TestCase):
    def test_what_we_built_in_is_found(self):
        with ThreadPoolExecutor(3) as pool:
            all_ = list(pool.map(what_next, (3, 4, 5)))
        self.assertEqual({a["nothing known"] for a in all_}, {"comes back"})
        self.assertNotIn("comes back", {a["own numbers"] for a in all_})
        self.assertIn("falls on", {a["own numbers"] for a in all_})

    def test_a_share_that_disappears_is_not_forgotten(self):
        """twelve that fell without news are not traded any more three days later. Bought by somebody, or worth nothing? As long as nobody knows, it is no chance"""
        f = what_next(3, gone=12)
        self.assertGreaterEqual(int(f["not traded any more soon afterwards, counted with the last price"]), 12)
        self.assertEqual(f["nothing known: so it"], "nobody can tell")
        self.assertNotIn("careful", f)

    def test_reasons_dealt_out_by_luck_mean_nothing(self):
        with ThreadPoolExecutor(4) as pool:
            for a in pool.map(lambda s: what_next(s, True), range(3, 9)):
                self.assertEqual(set(a.values()), {"nobody can tell"})


if __name__ == "__main__":
    unittest.main()
