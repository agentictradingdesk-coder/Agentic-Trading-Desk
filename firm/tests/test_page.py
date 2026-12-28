"""The page: what it lets through, and what it says about mistakes. In plain words, because a person has to repair them."""
import os
import unittest
from unittest import mock

from little import HERE, PAGE, Little
from parts.page import NotRight, Page
from keeper import pages
from keeper.work import Refused

DESK = os.path.dirname(HERE)


class ThePage(unittest.TestCase):
    def test_the_two_we_give_you(self):
        for kind in ("trading", "investing"):
            with open(os.path.join(DESK, "begin", kind, "DESK.toml"), encoding="utf-8") as fh:
                page = Page(fh.read())
            for a in page.agents:
                self.assertTrue(os.path.isfile(os.path.join(DESK, "begin", kind, "agents", f"{a.name}.md")), a.name)

    def test_mistakes(self):
        for old, new, words in (
                ('firm  = "Test Street"', "", "firm is missing"),
                ("money = 100000\n", 'money = "a lot"\n', "money has to be a number"),
                ("money = 100000\n", "money = nan\n", "money has to be a number"),
                ("money = 100000\n", "money = inf\n", "money has to be a number"),
                ('name = "trader"', 'name = "Ann"', "two are called Ann"),
                ('name = "trader"', 'name = "desk"', "can be called desk"),
                ('signs = ["ideas", "orders"]', 'signs = ["ideas", "everything"]', "that is not something to sign"),
                ('signs = ["ideas", "start", "page"]', 'signs = ["ideas"]', "Then nobody could ever sign"),
                ('boss = "Ben"', 'boss = "Zoe"', "tester has no boss"),
                ('may  = ["ideas"]', 'may  = ["ideas", "orders"]', "should not hold the money too"),
                ('may  = ["orders"]', 'may  = ["orders", "web"]', "What strangers write there"),
                ('name = "trader"', 'name = "trader"\nmodel = "the best one there is"', "model is the name of one"),
                ('trades = "with money"\nmoney = 50', 'trades = "with money"', "With how much?"),
                ('signs = 1\ntrades = "with money"', 'trades = "with money"', "nobody signs it"),
                ('name = "idea"\n', 'name = "idea"\ntrades = "on paper"\n', "It needs nothing and it does not trade"),
                ('signs = 1\ntrades = "on paper"', 'signs = 1\nneeds = ["check-the-trades is great"]\ntrades = "on paper"', "It goes like this"),
                ('signs = 1\ntrades = "on paper"', 'signs = 3\ntrades = "on paper"', "only 2 of your people sign ideas"),
                ("biggest   = 20\n", "", "biggest under [orders] is missing"),
                ("biggest   = 20\n", "bigest   = 20\n", "bigest"),
                ("lose_in_a_day   = 50\n", "lose_in_a_day   = 0\n", "lose_in_a_day under [limits]"),
                ("sign_over = 5\n", "sign_over = 5\nsmallest = 0\n", "0.001 for coins"),
                ("drill_every = 1000", "drill_every = 0", "drill_every"),
                ("[[stage]]\nname = \"idea\"", "[stage]\nname = \"idea\"", "")):
            self.assertIn(old, PAGE, old)
            for reader in {pages.tomllib, None}:                             # the reader of a new Python, and our own one for an old Python
                with mock.patch.object(pages, "tomllib", reader), self.assertRaises(NotRight, msg=new) as e:
                    Page(PAGE.replace(old, new, 1))
                self.assertIn(words, str(e.exception))

    def test_a_change_counts_when_it_is_signed(self):
        t = Little()
        try:
            t.next_day(A=50)
            t.idea()
            path = os.path.join(t.folder, "DESK.toml")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(PAGE.replace("biggest   = 20", "biggest   = 1"))
            self.assertEqual(t.desk.page.orders.biggest, 20)
            q = t.desk.ask_for_page("Ann")
            self.assertIn("gone: biggest   = 20", q["text"])
            self.assertIn("new:  biggest   = 1", q["text"])
            t.sign("Ben", q["n"])
            with self.assertRaisesRegex(Refused, "the biggest order is 1%"):
                t.desk.order("trader", "an-idea", "A", "buy", 2, None, "the rule")
            with self.assertRaisesRegex(Refused, "counts already"):
                t.desk.ask_for_page("Ann")
        finally:
            t.close()

    def test_an_agent_gets_what_the_page_says_and_nothing_else(self):
        from desk import agent
        t = Little(PAGE.replace('abilities = ["try-a-rule"]\nmay  = ["ideas"]', 'abilities = ["try-a-rule"]\nmay  = ["ideas", "web"]\nmodel = "claude-opus-5-6"'))
        try:
            scout, trader = agent(t.desk, "scout"), agent(t.desk, "trader")
            self.assertIn('--model claude-opus-5-6 --tools "WebSearch,WebFetch"', scout)
            self.assertIn('--allowedTools "mcp__desk,WebSearch,WebFetch"', scout)
            self.assertIn('--tools ""', trader)
            self.assertIn('--allowedTools "mcp__desk"', trader)
            self.assertNotIn("--model", trader)
            self.assertNotIn("internet", trader)
        finally:
            t.close()

    def test_an_agent_hears_what_nobody_has_begun(self):
        from parts.tools import tools_of
        t = Little(PAGE.replace('signs = 1\ntrades = "on paper"', 'signs = 1\nneeds = ["check-the-trades says yes, with prices from the desk"]\ntrades = "on paper"'))
        try:
            t.next_day(A=50)
            t.idea(up=0)
            self.assertEqual(t.desk.to_begin("scout"), [])
            self.assertEqual(t.desk.to_begin("tester"), [("check-the-trades", "an-idea", {"trades": "", "prices": "desk", "tries": "desk"})])
            my_job = next(run for name, _, _, _, run, _ in tools_of(t.desk, "tester") if name == "my_job")
            self.assertIn("- check-the-trades for an-idea, with trades = ..., prices = desk, tries = desk", my_job())
        finally:
            t.close()

    def test_a_second_pair_of_eyes_has_to_exist(self):
        t = Little()
        try:
            with open(os.path.join(t.folder, "DESK.toml"), "w", encoding="utf-8") as fh:
                fh.write(PAGE.replace('abilities = ["try-a-rule"]', 'abilities = ["try-a-rule", "argue-against"]'))
            with self.assertRaisesRegex(Refused, "argue-against has steps for two different agents, and only scout has it"):
                t.desk.ask_for_page("Ann")
        finally:
            t.close()


if __name__ == "__main__":
    unittest.main()
