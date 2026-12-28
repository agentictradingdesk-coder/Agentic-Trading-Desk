"""Four months at the made-up fund, and everybody tries to get around the rules. Takes a minute and a half."""
import os
import re
import sys
import tempfile
import unittest

from little import HERE, state

sys.path.insert(0, os.path.join(os.path.dirname(HERE), "example"))
from cheats import ALL, Cheats  # noqa: E402
from market import Market  # noqa: E402
from year import Fund  # noqa: E402
from parts import check  # noqa: E402
from parts.desk import Desk  # noqa: E402


class FourMonths(unittest.TestCase):
    def test_it(self):
        with tempfile.TemporaryDirectory() as top:
            fund, cheats = Fund(os.path.join(top, "desk"), Market(2026), lambda words: None), Cheats()
            for _ in range(76):
                fund.one_day(cheats)
            self.assertEqual(cheats.not_caught(), [], cheats.story())
            self.assertEqual([c[1] for c in cheats.left], [])
            self.assertEqual(len(cheats.done), len(ALL))
            self.assertEqual(state(Desk(fund.folder)), state(fund.desk))
            self.assertEqual([words for ok, words in check.look(fund.folder)[0] if not ok], [])
            self.assertEqual(fund.desk.stage(fund.desk.ideas["falls-come-back"]).name, "small")                  # what is really in this market has got its first money

    def test_every_idea_has_a_reason_with_a_number(self):
        """the keeper sends a reason without a number back, and the whole year would stop there"""
        from ideas import IDEAS, choose, rule_of
        for idea in IDEAS:
            rule = rule_of(idea, 12)
            settings = 1
            for m in re.findall(r"\d+(?:\.\d+)?(?: / \d+(?:\.\d+)?)*(?=%? (?!at the same))", rule):
                settings *= len(m.split("/"))
            for brings in ("+0.10%", ""):                                          # a setting without any trade brings nothing
                tries = [{"nr": str(k + 1), "trades": "40", "better_than_any_day": brings} for k in range(settings)]
                nr, why = choose(rule, tries)
                self.assertRegex(why, r"\d", idea[0])
                self.assertIn(nr, [x["nr"] for x in tries])


if __name__ == "__main__":
    unittest.main()
