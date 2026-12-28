"""Prices, orders, fills, splits, dividends, and the limits."""
import os
import random
import unittest

from little import PAGE, Little, state
from parts.record import Broken
from keeper.work import Refused


class Money(unittest.TestCase):
    def setUp(self):
        self.t = None

    def tearDown(self):
        if self.t:
            self.t.close()

    def test_a_trade_with_money(self):
        t = self.t = Little()
        t.next_day(A=50, B=20)
        t.idea()
        self.assertIn("It goes out", t.desk.order("trader", "an-idea", "A", "buy", 4, None, "the rule"))
        o = max(t.desk.orders)
        self.assertEqual(t.desk.orders[o]["units"], 80)
        t.filled((o, 80, 50.1, 4))
        t.next_day(A=(50, 52), B=20)
        self.assertEqual(t.desk.units["an-idea", "A", "money"], 80)
        self.assertAlmostEqual(t.desk.money(), 100000 + 80 * (52 - 50.1) - 4, 2)
        t.desk.order("trader", "an-idea", "A", "close", 0, None, "time is over")
        o = max(t.desk.orders)
        t.filled((o, 80, 53, 4))
        t.next_day(A=(53, 60), B=20)
        self.assertAlmostEqual(t.desk.money(), 100000 + 80 * (53 - 50.1) - 8, 2)
        self.assertEqual(t.desk.trades_of(t.desk.ideas["an-idea"]), [("A", "long", "2026-01-06", "2026-01-07", "2026-01-08", "50.1", "53", "0.200")])
        self.assertEqual(state(t.open()), state(t.desk))

    def test_a_split_and_a_dividend(self):
        t = self.t = Little(columns=("open", "close", "split", "dividend"))
        t.next_day(A=100, B=20)
        t.idea()
        t.desk.order("trader", "an-idea", "A", "buy", 5, None, "the rule")
        t.filled((max(t.desk.orders), 50, 100, 0))
        t.next_day(A=100, B=20)
        self.assertEqual(t.desk.money(), 100000)
        said = t.next_day(A={"open": 50, "close": 50, "split": 2, "dividend": 1}, B=20)
        self.assertIn("2 new ones", said)
        self.assertEqual(t.desk.units["an-idea", "A", "money"], 100)
        self.assertEqual(t.desk.money(), 100100)                                 # nobody lost anything, and 100 new ones paid 1 each
        t.desk.order("trader", "an-idea", "A", "close", 0, None, "time is over")
        t.filled((max(t.desk.orders), 100, 51, 0))
        t.next_day(A=51, B=20)
        self.assertEqual(t.desk.money(), 100200)
        name, side, _, _, _, a, b, cost = t.desk.trades_of(t.desk.ideas["an-idea"])[0]
        self.assertAlmostEqual(float(b) / float(a) - 1, 51 / 49 - 1, 4)          # 100 became 50 by the split, and 49 by the dividend
        with open(t.desk.prices_for_tests(), encoding="utf-8") as fh:
            old = [line.split(",") for line in fh.read().splitlines() if ",A," in line]
        self.assertEqual([round(float(r[5]), 4) for r in old], [49, 49, 50, 51])
        self.assertEqual(state(t.open()), state(t.desk))

    def test_three_for_two_leaves_no_half_share(self):
        t = self.t = Little(columns=("open", "close", "split"))
        t.next_day(A=30)
        t.idea(up=1)
        t.desk.order("trader", "an-idea", "A", "buy", 0.2, None, "the rule")      # 6 on paper
        t.desk.order("trader", "an-idea", "A", "buy", 0.04, None, "the rule")     # and 1
        t.next_day(A=30)
        self.assertEqual(t.desk.units["an-idea", "A", "paper"], 7)
        t.next_day(A={"open": 20, "close": 20, "split": 1.5})
        self.assertEqual(t.desk.units["an-idea", "A", "paper"], 10)              # 10.5, and the half was paid out
        t.desk.order("trader", "an-idea", "A", "close", 0, None, "time is over")
        t.next_day(A=20)
        self.assertEqual(len(t.desk.trades_of(t.desk.ideas["an-idea"])), 1)
        self.assertAlmostEqual(t.desk.made("an-idea", "paper"), -0.41, 2)        # only the costs: 0.1% of 210 and of 200
        self.assertEqual(state(t.open()), state(t.desk))

    def test_an_order_that_is_out_on_the_day_of_a_split(self):
        t = self.t = Little(columns=("open", "close", "split"))
        t.next_day(A=100)
        t.idea()
        t.desk.order("trader", "an-idea", "A", "buy", 5, None, "the rule")
        t.filled((max(t.desk.orders), 100, 50.5, 0))                             # the broker already knows: twice as many at half the price
        said = t.next_day(A={"open": 50, "close": 50, "split": 2})
        self.assertFalse(t.desk.stopped, said)
        self.assertEqual(t.desk.units["an-idea", "A", "money"], 100)

    def test_coins_have_small_pieces(self):
        t = self.t = Little(PAGE.replace("[orders]", "[orders]\nsmallest = 0.001"))
        t.next_day(BTC=90000)
        t.idea()
        t.desk.order("trader", "an-idea", "BTC", "buy", 1.3, None, "the rule")
        o = max(t.desk.orders)
        self.assertEqual(t.desk.orders[o]["units"], 0.014)
        t.filled((o, 0.005, 90000, 0.4), (o, 0.009, 90010, 0.7))
        t.next_day(BTC=91000)
        self.assertEqual((t.desk.units["an-idea", "BTC", "money"], t.desk.orders[o]["state"]), (0.014, "done"))
        t.desk.order("trader", "an-idea", "BTC", "close", 0, None, "time is over")
        t.filled((max(t.desk.orders), 0.014, 91000, 1.2))
        t.next_day(BTC=91000)
        self.assertEqual(len(t.desk.trades_of(t.desk.ideas["an-idea"])), 1)
        self.assertEqual(state(t.open()), state(t.desk))

    def test_nobody_gets_around_a_signature_in_slices(self):
        t = self.t = Little()
        t.next_day(A=50)
        t.idea()
        self.assertIn("It goes out", t.desk.order("trader", "an-idea", "A", "buy", 3, None, "one"))
        self.assertIn("waits for a signature", t.desk.order("trader", "an-idea", "A", "buy", 2.5, None, "two"))
        q = t.desk.open_questions("Ann")[-1]
        self.assertIn("goes out", t.sign("Ann", q["n"]))

    def test_sixty_days_in_one_evening_are_one_day(self):
        t = self.t = Little(PAGE.replace('trades = "with money"', 'trades = "with money"\ndays = 3'))
        t.next_day(A=50)
        t.idea(up=1)
        for k in range(5):                                                       # the desk was closed for a week, and then all prices come at once
            t.rows.append(f"2026-01-{7 + k:02},A,50,50")
        t.today = t.today.replace(day=12)
        t.next_day(A=50)
        self.assertEqual(len(t.desk.days), 7)
        self.assertIn("1 trading days, and it takes 3", "".join(t.desk.missing(t.desk.ideas["an-idea"])))

    def test_a_day_that_has_not_been_yet(self):
        t = self.t = Little()
        t.next_day(A=50)
        t.rows.append("2026-01-30,A,50,50")
        with self.assertRaisesRegex(Refused, "has not been yet: 2026-01-30"):
            t.next_day(A=50)

    def test_fills_that_cannot_be_right(self):
        for line, words in (((0, -5, 50, 0), "cannot be right"), ((0, "nan", 50, 0), "cannot be right"), ((0, 10, 0, 0), "cannot be right"), ((0, 81, 50, 0), "was for 80 A, and 81 were traded"),
                            ((0, 80, 40, 0), "was between 49 and 51"), ((0, 80, 60, 0), "was between 49 and 51"), ((77, 5, 50, 0), "no such order was allowed")):
            t = Little(columns=("open", "high", "low", "close"))
            t.next_day(A={"open": 50, "high": 51, "low": 49, "close": 50})
            t.idea()
            t.desk.order("trader", "an-idea", "A", "buy", 4, None, "the rule")
            t.filled((line[0] or max(t.desk.orders), *line[1:]))
            said = t.next_day(A={"open": 50, "high": 51, "low": 49, "close": 50})
            self.assertIn(words, said, line)
            self.assertTrue(t.desk.stopped, line)
            t.close()

    def test_too_big_a_loss_stops_everything(self):
        t = self.t = Little(PAGE.replace("lose_in_a_day   = 50", "lose_in_a_day   = 0.5"))
        t.next_day(A=50)
        t.idea()
        t.desk.order("trader", "an-idea", "A", "buy", 4, None, "the rule")
        t.filled((max(t.desk.orders), 80, 50, 0))
        self.assertIn("0.8% were lost in one day, and 0.5% is the limit", t.next_day(A=(50, 40)))
        self.assertTrue(t.desk.stopped)
        with self.assertRaisesRegex(Refused, "the desk is stopped"):
            t.desk.order("trader", "an-idea", "A", "buy", 1, None, "it is cheap now")
        self.assertIn("waits for a signature", t.desk.order("trader", "an-idea", "A", "close", 0, None, "out"))          # getting out is allowed, but a person looks

    def test_whoever_opens_the_desk_again_sees_the_same(self):
        """three hundred things in a row that nobody planned: agents, people, the broker, splits. Every now and then somebody else opens the same folder"""
        taken, splits = 0, 0
        for seed in range(4):
            r, t = random.Random(seed), Little(columns=("open", "close", "split", "dividend"))
            price = {n: 20.0 + 30 * k for k, n in enumerate("ABCDE")}
            t.next_day(**{n: round(p, 2) for n, p in price.items()})
            for k in range(3):
                t.idea(f"idea-{'abc'[k]}", up=k % 3)
            for _ in range(140):
                what = r.random()
                try:
                    if what < 0.5:
                        t.desk.order("trader", r.choice(list(t.desk.ideas)), r.choice("ABCDE"), r.choice(("buy", "sell", "close")), round(r.uniform(0.1, 9), 2), None, "a try")
                    elif what < 0.6:
                        t.desk.up("scout", r.choice(list(t.desk.ideas)))
                    elif what < 0.7 and t.desk.open_questions():
                        q = r.choice(t.desk.open_questions())
                        t.sign("Ben" if "Ben" in t.desk.may_sign(q) else "Ann", q["n"]) if r.random() < 0.7 else t.desk.refuse(t.desk.may_sign(q)[0], q["n"], "no")
                    elif what < 0.72:
                        t.desk.down("scout", r.choice(list(t.desk.ideas)), None, "a feeling")
                    elif what < 0.73:
                        t.desk.stop("tester", "a feeling")
                    elif what < 0.85 and t.desk.stopped:
                        t.sign("Ben", t.desk.go("Ben")["n"])
                    else:
                        out = [o for o in t.desk.orders.values() if o["state"] == "open" and not o["paper"] and r.random() < 0.8]
                        new, split = {n: p * r.uniform(0.96, 1.04) for n, p in price.items()}, r.choice("ABCDE") if r.random() < 0.15 else ""
                        times = r.choice((2, 3, 1.5, 0.5)) if split else 1
                        t.filled(*((o["n"], o["units"] if o["name"] != split else t.desk.pieces(o["units"] * times), round(new[o["name"]] / (times if o["name"] == split else 1), 4), 0.5) for o in out
                                   if o["units"] * times >= 1))
                        price = {n: p / (times if n == split else 1) for n, p in new.items()}
                        t.next_day(**{n: {"open": round(p, 4), "close": round(p, 4), "split": times if n == split else "", "dividend": 0.1 if r.random() < 0.05 else ""} for n, p in price.items()})
                except Refused:
                    pass
                if r.random() < 0.15:
                    self.assertEqual(state(t.open()), state(t.desk), f"seed {seed}")
            self.assertEqual(state(t.open()), state(t.desk), f"seed {seed}")
            taken, splits = taken + len(t.desk.taken), splits + sum(e["what"] == "split" for e in t.desk.record.lines)
            t.close()
        self.assertGreater(taken, 20)                                            # and it was no quiet day
        self.assertGreater(splits, 5)

    def test_the_list_of_the_broker_only_grows(self):
        t = self.t = Little()
        t.next_day(A=50)
        t.idea()
        t.desk.order("trader", "an-idea", "A", "buy", 4, None, "the rule")
        t.filled((max(t.desk.orders), 80, 50, 4))
        t.next_day(A=50)
        self.assertFalse(t.desk.stopped)
        t.desk.order("trader", "an-idea", "A", "close", 0, None, "time is over")
        with open(os.path.join(t.folder, "orders", "fills.csv"), "w", encoding="utf-8") as fh:             # as many lines as before, and the new one would never be seen
            fh.write(f"order,day,units,price,cost\n{max(t.desk.orders)},{t.today},80,50,4\n")
        self.assertIn("fills.csv was changed: line 2 was order", t.next_day(A=50))
        self.assertTrue(t.desk.stopped)

    def test_a_changed_store_is_noticed(self):
        t = self.t = Little()
        t.next_day(A=50)
        t.idea()
        path = os.path.join(t.folder, "data", "prices.csv")
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("2026-01-02,A,10,10\n")
        t.next_day(A=51)                                                         # something was only added at the end: that is what a power cut looks like, and it is taken off again
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertNotIn("2026-01-02", text)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text.replace(",A,50,,,50", ",A,50,,,55", 1))
        with self.assertRaisesRegex(Refused, "Somebody changed it"):
            t.next_day(A=52)


if __name__ == "__main__":
    unittest.main()
