#!/usr/bin/env python3
"""Every sentence once with something right and once with something wrong. A check that never says no is worth nothing."""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from keeper import sentences as s  # noqa: E402

FILES = {
    "report.txt": "Revenue rose to EUR 412 million (2025: EUR 388 million).\nNet debt fell to €1.2 bil-\nlion. The fleet has 34 ships, and 2,310 people work here.\nLoss on ships (7) -\n",
    "wanted.csv": "item\nrevenue\nnet debt\npeople\ninvestments\n",
    "numbers.csv": 'item,value,quote\nrevenue,412,"Revenue rose to EUR 412 million (2025: EUR 388 million)."\nnet debt,1.2,Net debt fell to €1.2 billion\n'
                   'people,2310,"and 2,310 people work here"\ninvestments,not found,\n',
    "bad.csv": 'item,value,quote\nrevenue,421,"Revenue rose to EUR 412 million (2025: EUR 388 million)."\nnet debt,1.3,Net debt fell to €1.3 billion\npeople,,2310\n',
    "second.csv": "item;value\nrevenue;412.0\nnet debt;1.2\npeople;2,310\ninvestments;Not Found\n",
    "facts.csv": "name,move,day\nOAK,+3.41%,2026-12-28\nELM,-1.96%,2026-12-28\nall,1200000,2026-12-28\n",
    "page.md": "On 28 December 2026 OAK rose 3.4%, ELM fell 1.96%, the book is 1.2 million.\n1. one\n",
    "doubts.csv": "nr,look_at,do\n7,OAK rose 3.4%,ask two people\n",
    "page2.md": "OAK rose 3.5%, the book is 1,3 million. This is guaranteed. We hold eleven names.",
    "sign.md": "OAK -3.4%",
    "calls.csv": "n,known,decided\n1,2026-12-28T09:00:00Z,2026-12-28T10:00:00+00:00\n2,2026-12-27,2026-12-28\n",
    "late.csv": "n,known,decided\n1,2026-12-28,2026-12-27\n2,soon,2026-12-27\n",
    "thirds.csv": "name,weight\nOAK,33.3\nELM,33.3\nFIR,33.3\n",
    "twice.csv": "name,weight,link\nOAK,50,https://a.example/x\nELM,40,http://b.example/y\nOAK,x,see the news\n",
    "torn.csv": "name,weight\nOAK,1,2\n",
    "nothing.txt": "",
}
RIGHT = """page.md is there
thirds.csv has at least 1 row
thirds.csv has at most 3 rows
thirds.csv has 3 rows
numbers.csv has as many rows as wanted.csv
thirds.csv has the columns name, weight
name in twice.csv is never empty
weight in thirds.csv is always a number
look_at in doubts.csv always has a number in it
do in doubts.csv always has a number in it
link in twice.csv is always a link unless weight is x
weight in thirds.csv is between 0 and 33.3
name in twice.csv is one of OAK, ELM
name in thirds.csv is never twice the same
weight in thirds.csv adds up to 100
every item of wanted.csv is in numbers.csv
every name in twice.csv is a name in facts.csv
page.md speaks of every name in twice.csv
every number in page.md stands in facts.csv
every number in the look_at of doubts.csv stands in facts.csv
every quote in numbers.csv stands in report.txt unless value is not found
every value in numbers.csv stands in its quote unless value is not found
every known in calls.csv is before its decided
every known in calls.csv is not after its decided
page.md has at most 40 words
page.md never says guaranteed, risk-free
second.csv says the same as numbers.csv in value"""
WRONG = {  # the sentence: words that have to stand in the answer
    "nothing.txt is there": "empty", "gone.csv is there": "not there", "thirds.csv has at least 4 rows": "has 3 rows", "thirds.csv has at most 2 rows": "has 3 rows",
    "thirds.csv has 2 rows": "has 3 rows", "numbers.csv has as many rows as thirds.csv": "4 rows", "thirds.csv has the columns name, price": "no column price",
    "value in bad.csv is never empty": "row 3 (people)", "weight in twice.csv is always a number": "'x', not a number", "link in twice.csv is always a link": "see the news", "name in twice.csv always has a number in it": "OAK",
    "weight in twice.csv is between 0 and 45": "50", "name in twice.csv is one of ELM, FIR": "'OAK'", "name in twice.csv is never twice the same": "as in row 1",
    "weight in thirds.csv adds up to 90": "99.9", "every item of wanted.csv is in bad.csv": "investments is missing", "every name in thirds.csv is a name in facts.csv": "'FIR'",
    "page2.md speaks of every name in thirds.csv": "ELM", "every number in page2.md stands in facts.csv": "3.5", "every number in sign.md stands in facts.csv": "-3.4", "every number in doubts.csv stands in facts.csv": "7", "every number in the price of doubts.csv stands in facts.csv": "no column price",
    "every quote in bad.csv stands in report.txt": "does not say", "every value in bad.csv stands in its quote": "421", "every known in late.csv is before its decided": "cannot compare",
    "page.md has at most 10 words": "words", "page2.md never says guaranteed, risk-free": "guaranteed", "bad.csv says the same as numbers.csv in value": "421",
    "price in thirds.csv is never empty": "no column price", "name in torn.csv is never empty": "3 cells",
}


class Sentences(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.where = tempfile.mkdtemp()
        for name, text in FILES.items():
            with open(os.path.join(cls.where, name), "w", encoding="utf-8") as fh:
                fh.write(text)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.where)

    def test_right(self):
        for w in RIGHT.splitlines():
            self.assertEqual(s.faults(s.Folder(self.where), w), [], w)

    def test_wrong(self):
        for w, says in WRONG.items():
            got = " | ".join(s.faults(s.Folder(self.where), w))
            self.assertIn(says, got, w)

    def test_every_sentence_is_tried_both_ways(self):
        for says, _, _, run in s.SENTENCES:
            self.assertTrue(any(s.understand(w)[0] is run for w in RIGHT.splitlines()), says)
            self.assertTrue(any(s.understand(w)[0] is run for w in WRONG), says)
            self.assertIs(s.understand(says)[0], run, says)

    def test_a_sentence_nobody_knows_is_refused(self):
        for w in ("every number in page.md is true", "page.md looks good", "weight in book.csv sums to 100", ""):
            self.assertRaises(s.NotKnown, s.understand, w)
        with self.assertRaises(s.NotKnown) as e:
            s.understand("every numbers in page.md stand in facts.csv")
        self.assertIn("every number in page.md stands in facts.csv", str(e.exception))

    def test_numbers(self):
        def stands(text, facts):
            have = s.numbers_in(facts)
            return all(any(n.rounds(h) for h in have) for n in s.numbers_in(text) + s.numbers_as_words(text))
        for text, facts, good in (("fell 4.6%", "-4.62%", 1), ("+4.6%", "-4.62%", 0), ("-4.6%", "+4.62%", 0), ("412 million", "412000000", 1), ("EUR 412 million", "EUR 412m", 1),
                                  ("two names", "2", 1), ("two names", "3", 0), ("18 December 2026", "2026-12-18", 1), ("3", "3.41", 0), ("3.4", "3.41", 1), ("(7)", "-7", 1),
                                  ("twenty-five", "25", 1), ("three hundred", "300", 1), ("0.05", "0.051", 0), ("one of them", "9", 1)):
            self.assertEqual(stands(text, facts), bool(good), (text, facts))


if __name__ == "__main__":
    unittest.main()
