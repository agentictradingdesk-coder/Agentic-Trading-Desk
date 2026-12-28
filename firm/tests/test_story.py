"""The first case of the investing desk, from the first thought to the sale. Takes half a minute."""
import os
import sys
import tempfile
import unittest

from little import HERE, state

sys.path.insert(0, os.path.join(os.path.dirname(HERE), "example"))
from first_case import play  # noqa: E402
from parts import check, pages  # noqa: E402
from parts.desk import Desk  # noqa: E402


class TheFirstCase(unittest.TestCase):
    def test_it(self):
        with tempfile.TemporaryDirectory() as top:
            said = []
            fund = play(os.path.join(top, "desk"), said.append)
            text = "\n".join(said)
            for words in ("cannot go up yet: read-a-report has to be done; argue-against has to be done", "684 - 612 = 72, and you say 110", "strong  Without the sale of the old factory", "A third of this profit came from selling a factory",
                          "the biggest order is 4%", "pearl-has-orders is on full now", "strong  The largest customer leaves", "All of it is sold"):
                self.assertIn(words, text)
            d = Desk(fund.folder)
            self.assertEqual(state(d), state(fund.desk))
            self.assertFalse(state(d)["units"])
            self.assertEqual({n: d.stage(i).name for n, i in d.ideas.items()}, {"pearl-is-cheap": "thought", "pearl-has-orders": "thought"})
            self.assertEqual([words for ok, words in check.look(fund.folder)[0] if not ok], [])
            with open(pages.show(d), encoding="utf-8") as fh:
                self.assertIn("pearl-has-orders", fh.read())
            with open(pages.proof(d, "pearl-has-orders"), encoding="utf-8") as fh:
                self.assertIn("The largest customer leaves", fh.read())


if __name__ == "__main__":
    unittest.main()
