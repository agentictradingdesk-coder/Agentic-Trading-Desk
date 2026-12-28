"""Does match-the-broker believe the true reason for every difference, and none of the others?"""
import csv
import os
import sys
import tempfile
import unittest

HOME = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ready", "match-the-broker")
sys.dont_write_bytecode = True
sys.path.insert(0, HOME)
sys.path.insert(0, os.path.join(HOME, "tests"))
import broker  # noqa: E402
import make_books  # noqa: E402


class Broker(unittest.TestCase):
    def month(self, seed, trades=1900):
        """(the cases as they really are, the open lines) of a month that we made"""
        with tempfile.TemporaryDirectory() as top:
            make_books.make(top, trades, seed)
            at = [os.path.join(top, f) for f in ("ours.csv", "theirs.csv", "events.csv", "truth.csv")]
            ours, theirs = broker.book(at[0], "ours"), broker.book(at[1], "theirs")
            left, rest, _, parts = broker.match(ours, theirs)
            open_ = {x.nr: x for x in left + rest}
            with open(at[3], encoding="utf-8") as fh:
                truth = [{**r, "say": "so", **{k: " ".join(n for n in r[k].split() if n in open_) for k in ("ours", "theirs")}} for r in csv.DictReader(fh)]
            return [r for r in truth if r["ours"] or r["theirs"]], open_, broker.table(at[2], []), ours + theirs, parts

    def test_the_truth_is_proved_and_every_other_reason_is_not(self):
        lies = 0
        for seed in range(3, 9):
            truth, open_, events, books, parts = self.month(seed)
            all_ = [broker.Case(r, open_, events, books) for r in truth]
            self.assertEqual(broker.look(all_, open_), [], f"month {seed}")
            whole = broker.over([x for x in books if x.book == "ours"], [x for x in books if x.book == "theirs"])
            left = whole - sum(c.money for c in all_)
            self.assertLessEqual(abs(left), sum(broker.slack(a, b) for a, b in parts + [(c.a, c.b) for c in all_ if not c.mistake]))
            for r in truth:
                for other in broker.FINE + broker.MISTAKE[:-1]:
                    if other != r["reason"]:
                        lies += 1
                        self.assertTrue(broker.Case({**r, "reason": other}, open_, events, books).wrong(), f"month {seed}: {r} was believed as {other}")
        self.assertGreater(lies, 3500)

    def test_a_line_counts_once_and_none_is_forgotten(self):
        truth, open_, events, books, _ = self.month(3, 300)
        with_two = next(r for r in truth if r["ours"] and r["theirs"])
        twice = [broker.Case(r, open_, events, books) for r in truth + [{**with_two, "case": "again"}]]
        self.assertIn("A line can only be explained once", "\n".join(broker.look(twice, open_)))
        self.assertIn("in no case", "\n".join(broker.look(twice[1:-1], open_)))

    def test_two_halves_that_belong_together(self):
        """our line and the broker's line, each called 'nobody else has it'"""
        truth, open_, events, books, _ = self.month(3, 300)
        out = []
        for r in truth:
            if r["reason"] == "another day":
                out += [{**r, "theirs": "", "reason": "only we have it"}, {**r, "case": r["case"] + "b", "ours": "", "reason": "only the broker has it"}]
            else:
                out.append(r)
        self.assertIn("Look at them together", "\n".join(broker.look([broker.Case(r, open_, events, books) for r in out], open_)))

    def test_numbers_that_cannot_be_read(self):
        with tempfile.TemporaryDirectory() as top:
            path = os.path.join(top, "ours.csv")
            for bad, says in (("O1,2026-11-02,OAK,buy,many,3,0,-3", "not a number"), ("O1,2.11.26,OAK,buy,1,3,0,-3", "A day looks like"), ("O1,2026-11-02,OAK,b,1,3,0,-3", "It can be: buy, sell"), ("O1,2026-11-02,OAK,buy,nan,3,0,-3", "not a number")):
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write("nr,date,name,side,units,price,fee,money\n" + bad + "\n")
                with self.assertRaisesRegex(broker.Stop, says):
                    broker.book(path, "ours")


if __name__ == "__main__":
    unittest.main()
