#!/usr/bin/env python3
"""One company at an investing desk, from the first thought to the day it is sold: three people, six agents, one made-up company.

    python3 first_case.py [folder]

The desk is the real one, with real keys and signatures. Only the agents are played by this program, and the company, its reports and all prices are made up. You see
what a report is read for, how a program finds what everybody had overlooked, who has to say yes, and what happens when the reason for owning it is gone.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
from market import Market  # noqa: E402
from year import Fund, as_table  # noqa: E402

NAME, FEW = "PEARL", ("PEARL", "OAK", "SLATE", "TEAK", "WALNUT", "CORAL", "REED", "FLINT")
PAPERS = os.path.join(HERE, "pearl")


class Few(Market):
    """the same made-up market, only eight names of it"""

    def rows(self, first, last):
        return [r for r in super().rows(first, last) if r[1] in FEW]


class Case(Fund):
    KIND, AGENTS = "investing", ("watcher", "reader", "analyst", "skeptic", "judge", "trader")

    def tell(self, who, words):
        self.say(f"\n{self.m.date[self.k]}  {who.upper()}\n   " + "\n   ".join(str(words).splitlines()))

    def no(self, hand, tool, **given):
        """somebody tries something, and the desk or the keeper says no"""
        words, wrong = hand.tries(tool, **given)
        assert wrong or words.startswith("NOT YET"), (tool, words)
        return words.split("\n\nRepair it")[0]

    def days_go_by(self, until):
        """evenings on which nothing happens but the prices"""
        say, self.say, first = self.say, lambda words: None, self.k
        while self.m.date[self.k] < until:
            self.next_morning()
            if (self.k - self.m.first) % 55 == 50:                               # somebody tries the stop button, now and then
                self.office.drill("Ben")
                self.sign("Ben", [self.office.go("Ben")["n"]])
                self.desk.record.read()
        self.say = say
        return self.k - first

    # ------------------------------------------------ what the agents do
    def paper(self, name, as_name):
        with open(os.path.join(PAPERS, name), encoding="utf-8") as fh:
            self.reader("keep", file=as_name, text=fh.read())

    def read(self, report, year, items, first_try=None):
        """the reader takes the numbers out of a report, and the analyst reads it again without knowing them. items: (item, what, unit, must_be, value, quote)"""
        self.reader("keep", file="wanted.csv", text=as_table(("item", "what", "unit", "must_be"), [i[:4] for i in items]))
        work = self.begin(self.reader, "read-a-report", {"report": f"work/reader/{report}", "wanted": "work/reader/wanted.csv", "year": year}, self.case)
        table = lambda rows: as_table(("item", "value", "unit", "quote"), [(i[0], i[4], i[2] if i[5] else "", i[5]) for i in rows])                  # noqa: E731
        self.reader("write", work=work, file="numbers.csv", text=table(first_try or items))
        if first_try:
            said = self.no(self.reader, "done", work=work)
            self.reader("drop", work=work, why="The table of what we want has no line for what was earned only once")
            return said
        self.reader("done", work=work)
        self.judge("write", work=work, file="second.csv", text=as_table(("item", "value", "unit"), [(i[0], i[4], i[2]) for i in items]))
        said = self.judge("done", work=work)
        assert said.startswith("DONE"), said
        return work

    def argue(self, facts, reasons):
        """the skeptic looks for reasons against it, the judge says how strong each one is. reasons: (reason, quote, would_show, until, weight, because)"""
        work = self.begin(self.skeptic, "argue-against", {"idea": "desk", "facts": facts}, self.case)
        self.skeptic("write", work=work, file="reasons.csv", text=as_table(("nr", "reason", "quote", "would_show", "until"), [(n, *r[:4]) for n, r in enumerate(reasons, 1)]))
        self.skeptic("done", work=work)
        self.judge("write", work=work, file="weights.csv", text=as_table(("nr", "weight", "because"), [(n, *r[4:]) for n, r in enumerate(reasons, 1)]))
        said = self.judge("done", work=work)
        assert said.startswith("DONE"), said
        self.tell("the skeptic and the judge", "\n".join(f"{r[4]:7} {r[0]}" for r in sorted(reasons, key=lambda r: ("strong", "some", "weak").index(r[4]))))
        return work

    def ask_and_sign(self, *people):
        """the analyst asks, and people say yes"""
        self.analyst("up", idea=self.case)
        q = self.open_("up", "Ben")[-1]
        for p in people:
            said = self.sign(p, [q["n"]])
        self.desk.record.read()
        self.tell(" and ".join(people), f"{'says' if len(people) == 1 else 'say'} yes. {self.case} is on {self.desk.stage(self.desk.ideas[self.case]).name} now.")
        return said

    def buy(self, percent, why):
        said = self.trader("order", idea=self.case, name=NAME, side="buy", percent=percent, why=why)
        q = self.open_("order", "Ann")[-1]
        self.sign("Ann", [q["n"]])
        self.desk.record.read()
        self.tell("the trader", f"{said}\nAnn signs it.")

    # ------------------------------------------------ the story
    def story(self):
        self.days_go_by(self.m.date[self.m.first])
        self.first_thought()
        self.with_the_orders()
        self.half_a_year_later()
        self.the_customer_leaves()

    def first_thought(self):
        self.case = "pearl-is-cheap"
        price = self.desk.prices()[NAME]
        self.analyst("idea", name=self.case, words=f"Pearl makes pumps for water works. Its operating profit rose by two thirds, and at {price:.2f} it costs only {price / 6.6:.0f} times its profit. Others like it cost 17 times.",
                     why="The report came out in the holidays, and few people follow a company of this size. When they see the profit, they will pay what they pay for the others.",
                     other_side="Holders who are glad that it did not fall, and sell.", rule="Buy for 1.5% of the money. Sell all of it when it costs 17 times its profit, or on 2027-09-30.", give_up_at=25)
        self.tell("the analyst", f"writes down a first thought, {self.case}: the profit rose by two thirds, and nobody has noticed.")
        self.tell("the analyst", "wants to go on without waiting for the others.\nthe desk: " + self.no(self.analyst, "up", idea=self.case))
        self.paper("annual_report_2025.txt", "annual_report_2025.txt")
        q = {"revenue": "Revenue rose by 4 percent to EUR 684 million, after EUR 655 million in the year before.", "costs": "Operating costs were EUR 612 million (2024: EUR 590 million).",
             "profit": "Operating profit rose to EUR 110 million, after EUR 65 million in the year before.", "works": "The sale of the old factory brought EUR 38 million more than it stood in our books.",
             "debt": "Net debt fell to EUR 146 million at the end of June, after EUR 171 million twelve months before.", "orders": "At the end of June we had orders for EUR 410 million, compared with EUR 289 million a year ago.",
             "largest": "The largest customer, a group of water works in the north, stood for 31 percent of our revenue (2024: 27 percent)."}
        usual = [("revenue", "everything it sold", "EUR million", "", "684", q["revenue"]), ("operating costs", "what it cost to make it", "EUR million", "", "612", q["costs"]),
                 ("operating profit", "what is left", "EUR million", "revenue - operating costs", "110", q["profit"]), ("net debt", "loans minus cash", "EUR million", "", "146", q["debt"])]
        self.tell("the reader", "takes four numbers out of the report, each with its sentence. All four stand there, word for word.\nthe keeper: " + self.read("annual_report_2025.txt", "2025", usual, first_try=usual))
        self.wanted = [*usual[:2], ("earned only once", "from selling land, buildings or parts of the company", "EUR million", "", "38", q["works"]), (*usual[2][:3], "revenue - operating costs + earned only once", *usual[2][4:]), usual[3],
                       ("orders", "at the end of June", "EUR million", "", "410", q["orders"]), ("largest customer", "its part of the revenue", "percent", "", "31", q["largest"]),
                       ("customers lost", "how many left in the year", "customers", "", "not found", "")]
        self.numbers = self.read("annual_report_2025.txt", "2025", self.wanted)
        self.tell("the reader", "reads it again and finds what was missing, on page 5: the old factory was sold, and that brought 38 million, once.\nAnother agent reads the same report without knowing these numbers, and finds the same.\n"
                                "How many customers left, the report does not say. That stands there now as: not found.")
        facts = f"runs/{self.numbers}/report_numbers.csv"
        line = {k: self.fact(facts, k) for k in ("operating profit", "earned only once", "orders", "largest customer", "customers lost", "net debt")}
        self.argue(facts, [("Without the sale of the old factory the profit is 72 million and not 110. Then it is as dear as the others, or dearer.", line["earned only once"], "The next report shows an operating profit that is lower than this one", "2026-09-30", "strong", "72 million is a tenth more than the year before, not two thirds more. The case says two thirds"),
                           ("One customer brings a third of what it sells. If that one leaves, the company is another one.", line["largest customer"], "The notice about the contract that ends in December 2026", "2026-12-31", "some", "The contract runs for more than a year. Somebody has to keep an eye on it"),
                           ("Whoever sells it to us now has read page 5.", line["operating profit"], "The price goes on falling behind the others after we bought", "2026-03-31", "some", "The price did not jump on the day of the report, so others have seen it"),
                           ("They do not say how many customers left.", line["customers lost"], "The number stands in the next report, and it is high", "2026-02-28", "weak", "Few companies say it, and the orders have risen")])
        self.analyst("up", idea=self.case)
        q = self.open_("up", "Ben")[-1]
        self.office.refuse("Ben", q["n"], "A third of this profit came from selling a factory. Write down what is left without it, or leave it")
        self.desk.record.read()
        self.tell("Ben", "sees the strong reason in the question, and says no: A third of this profit came from selling a factory. Write down what is left without it, or leave it.")

    def fact(self, file, item):
        """the line of a table in which something stands, word for word"""
        with open(os.path.join(self.folder, file), encoding="utf-8") as fh:
            return next(row for row in fh.read().splitlines() if row.startswith(item))

    def with_the_orders(self):
        self.days_go_by("2025-10-14")
        self.case, price = "pearl-has-orders", self.desk.prices()[NAME]
        self.analyst("idea", name=self.case, words="Pearl has orders for 410 million, two fifths more than a year ago, and an order becomes a pump in nine months. If they all do, the profit without the old factory rises from 72 million to about 95.",
                     why="Everybody talks about the old factory: some are glad about the money, others are angry. The orders stand on page 7, and nobody writes about them. In February the half-year report will show them as revenue.",
                     other_side="Holders who had bought it for the doubled profit and are disappointed now.",
                     rule="Buy for 1.5% of the money below 105. Buy up to 7% when the half-year report shows revenue of at least 380 million. Sell all of it when the largest customer leaves, when orders fall below 350 million, or on 2027-09-30.", give_up_at=25)
        self.tell("the analyst", "leaves the first case where it is, and writes a new one, pearl-has-orders: orders are two fifths higher than a year ago. It also says when to sell: when the largest customer leaves, or when orders fall below 350 million.")
        self.numbers = self.read("annual_report_2025.txt", "2025", self.wanted)
        facts = f"runs/{self.numbers}/report_numbers.csv"
        reasons = [("One customer brings a third of what it sells. If that one leaves, a part of these orders goes too.", self.fact(facts, "largest customer"), "The company says that the contract is not renewed", "2026-12-31", "some", "The case names it as a reason to sell, and that is right"),
                   ("Orders can be put off. Towns often do that when money is short.", self.fact(facts, "orders"), "Revenue in the half-year report is below 380 million", "2026-02-28", "some", "The case only buys more after that number is there"),
                   ("More orders need more metal and more people first, and the debt rises again.", self.fact(facts, "net debt"), "Net debt above 170 million in the half-year report", "2026-02-28", "weak", "It fell while they built the new works"),
                   ("Whoever sells it knows the towns better than we do.", self.fact(facts, "revenue"), "The price falls while the others rise", "2026-03-31", "some", "It is a small amount until the half-year report")]
        self.argue(facts, reasons)
        self.ask_and_sign("Ben")
        self.analyst("keep", file="what_it_costs.csv", text=as_table(("what", "value"), [("price of one share", f"{price:.2f}"), ("all shares together in EUR million", f"{price * 12:.0f}"), ("with its debt in EUR million", f"{price * 12 + 146:.0f}"),
                                                                                        ("times the operating profit without the old factory", f"{(price * 12 + 146) / 72:.1f}"), ("times the operating profit if the orders come", f"{(price * 12 + 146) / 95:.1f}")]))
        own = "work/analyst/what_it_costs.csv"
        self.argue(own, [("At this price a part of the good news is already paid for.", self.fact(own, "times the operating profit without"), "It does not rise on the day of the half-year report", "2026-02-28", "some", "If the orders come it costs a quarter less than it looks today"),
                         ("With so few shares it takes days to get out.", self.fact(own, "all shares together"), "On a bad day less is traded than we want to sell", "2026-12-31", "weak", "1.5% of our money is a small part of what is traded in a week"),
                         ("The 95 million are our own guess.", self.fact(own, "times the operating profit if"), "Operating profit below 45 million in the half-year report", "2026-02-28", "some", "It is, and that is why we begin small"),
                         ("Lenders are paid before us.", self.fact(own, "with its debt"), "The debt is renewed at a higher price", "2026-12-31", "weak", "The debt is two years of profit")])
        self.ask_and_sign("Ben", "Cleo")
        self.tell("the trader", "wants to get all of it at once.\nthe desk: " + self.no(self.trader, "order", idea=self.case, name=NAME, side="buy", percent=7, why="It will be dearer tomorrow"))
        self.buy(1.5, "Buy for 1.5% of the money below 105")
        self.days_go_by("2025-10-15")

    def half_a_year_later(self):
        n = self.days_go_by("2026-02-18")
        self.tell("the desk", f"{n} trading days later. {self.case} made {self.desk.made(self.case, 'money'):+,.0f}. The half-year report is out.")
        self.paper("half_year_report_2026.txt", "half_year_report_2026.txt")
        self.numbers = self.read("half_year_report_2026.txt", "2026, the half-year to December", [
            ("revenue", "from July to December", "EUR million", "", "391", "Revenue rose to EUR 391 million, after EUR 331 million in the same months of the year before."),
            ("operating costs", "in the same months", "EUR million", "", "342", "Operating costs were EUR 342 million (a year before: EUR 298 million)."),
            ("operating profit", "what is left", "EUR million", "revenue - operating costs", "49", "Operating profit rose to EUR 49 million from EUR 33 million."),
            ("orders", "at the end of December", "EUR million", "", "432", "At the end of December we had orders for EUR 432 million, compared with EUR 344 million a year ago."),
            ("net debt", "at the end of December", "EUR million", "", "152", "Net debt was EUR 152 million, after EUR 146 million at the end of June, because we hold more finished pumps that wait for their ships."),
            ("largest customer", "its part of the revenue", "percent", "", "29", "The largest customer stood for 29 percent of our revenue.")])
        self.tell("the reader", "Revenue is 391 million: more than the 380 for which the case had waited. This time 391 - 342 is 49, and nothing was earned only once.")
        facts = f"runs/{self.numbers}/report_numbers.csv"
        self.argue(facts, [("The talks with the largest customer are open, and it says so itself.", self.fact(facts, "largest customer"), "No new contract by the summer", "2026-08-31", "some", "The case sells when that customer leaves. Somebody has to look every week"),
                           ("Finished pumps wait for ships, and the debt rose.", self.fact(facts, "net debt"), "Net debt above 160 million in the next report", "2026-09-30", "weak", "Six million, for a fifth more revenue"),
                           ("Orders grow more slowly than last summer.", self.fact(facts, "orders"), "Orders below 432 million in the next report", "2026-09-30", "some", "They still grow by a quarter in a year"),
                           ("By now everybody has seen it.", self.fact(facts, "operating profit"), "The price stands still although the next numbers are good", "2026-09-30", "some", "That would cost time, not money")])
        self.ask_and_sign("Ben", "Cleo")
        self.buy(3, "Buy up to 7% when the half-year report shows revenue of at least 380 million")
        self.days_go_by("2026-02-19")
        self.buy(2.4, "The second half of it")
        self.days_go_by("2026-02-20")

    def the_customer_leaves(self):
        n = self.days_go_by("2026-07-07")
        held = 100 * self.desk.exposure("money", self.case)[NAME] / self.desk.money()
        self.tell("the desk", f"{n} trading days later. {self.case} holds {held:.1f}% of the money and made {self.desk.made(self.case, 'money'):+,.0f}. Today the company has sent a notice.")
        self.paper("notice_july_2026.txt", "notice_july_2026.txt")
        self.argue("work/reader/notice_july_2026.txt", [
            ("The largest customer leaves, and the case says: then we sell.", "Our largest customer has told us that it will build its own pumps from January 2027 on.", "It has happened", "2026-07-07", "strong", "It is the first of the three reasons to sell that the case names itself"),
            ("Without that customer a third of the revenue is gone.", "In the last twelve months this customer brought revenue of EUR 226 million.", "The numbers for the coming year, in September", "2026-09-30", "strong", "226 of about 740 million"),
            ("The orders look better than they are.", "EUR 118 million of these are for this customer, and will be delivered by December.", "Orders below 300 million at the end of the year", "2026-12-31", "strong", "395 - 118 is 277, and the case gives up below 350"),
            ("It may be the wrong day to sell, because everybody does.", "We will say in September what this means for the coming year.", "It is dearer in September than tomorrow", "2026-09-30", "some", "That is a hope, and not in the case")])
        self.analyst("down", idea=self.case, why="The largest customer leaves. The case says what we do then: we sell all of it", to="thought")
        self.desk.record.read()
        self.tell("the analyst", "takes its own case down. That needs no signature and works at once. The desk writes the order for everything that is held.")
        self.days_go_by("2026-07-08")
        kept = {k: v for k, v in self.desk.units.items() if v}
        assert not kept, kept
        self.tell("the desk", f"All of it is sold. {self.case} made {self.desk.made(self.case, 'money'):+,.0f}, {100 * self.desk.made(self.case, 'money') / self.desk.page.money:+.2f}% of all the money.\n"
                              f"The record has {len(self.desk.record.lines):,} lines, and {sum(e['what'] == 'yes' for e in self.desk.record.lines)} of them are signatures.")


def play(folder, say=print):
    fund = Case(os.path.abspath(folder), Few(2026), say)
    fund.story()
    return fund


if __name__ == "__main__":
    if len(sys.argv) > 2 or sys.argv[1:] and sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    to, t = sys.argv[1] if len(sys.argv) > 1 else "first_case", time.time()
    for x in (to, to.rstrip("/") + "_keys"):                                        # the keys of the made-up people lie beside the desk
        if os.path.exists(x):
            sys.exit(f"{x} is there already. Give another folder.")
    fund = play(to)
    from parts import pages
    pages.show(fund.desk), pages.proof(fund.desk)
    print(f"\n{time.time() - t:.0f} seconds. Look at {to}/desk.html and {to}/proof.html, and then: python3 {os.path.relpath(os.path.join(os.path.dirname(HERE), 'desk.py'))} --desk {to} check")
