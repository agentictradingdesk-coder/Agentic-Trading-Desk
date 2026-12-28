"""A little desk for the tests: two people, three agents, a page with a short road, and prices from a file. It opens in a second."""
import datetime
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "example")]
from parts.desk import Desk  # noqa: E402

PAGE = """
firm  = "Test Street"
money = 100000
[[person]]
name  = "Ann"
signs = ["ideas", "orders"]
[[person]]
name  = "Ben"
signs = ["ideas", "start", "page"]
[[agent]]
name = "scout"
does = "Has ideas."
boss = "Ann"
abilities = ["try-a-rule"]
may  = ["ideas"]
[[agent]]
name = "tester"
does = "Counts them again."
boss = "Ben"
abilities = ["check-the-trades", "keeps-its-promise"]
[[agent]]
name = "trader"
does = "Writes orders."
boss = "Ann"
may  = ["orders"]
[[stage]]
name = "idea"
[[stage]]
name = "paper"
signs = 1
trades = "on paper"
[[stage]]
name = "money"
signs = 1
trades = "with money"
money = 50
[orders]
sign_over = 5
biggest   = 20
a_day     = 10
price_off = 5
cost      = 0.1
prices    = "data/in/prices.csv"
[limits]
one_name        = 40
all_together    = 100
lose_in_a_day   = 50
lose_in_a_month = 50
[stop]
drill_every = 1000
"""
SECRET = {"Ann": "ann likes tea", "Ben": "ben walks a lot"}


class Little:
    """a desk, and a calendar that only goes on when next_day is called"""

    def __init__(self, page=PAGE, columns=("open", "close")):
        self.top = tempfile.TemporaryDirectory()
        self.folder, self.today, self.columns, self.rows = os.path.join(self.top.name, "desk"), datetime.date(2026, 1, 5), columns, []
        os.makedirs(self.folder)
        os.environ["DESK_KEYS"] = os.path.join(self.top.name, "keys")
        with open(os.path.join(self.folder, "DESK.toml"), "w", encoding="utf-8") as fh:
            fh.write(page)
        self.desk = self.open()
        for p in SECRET:
            self.desk.new_key(p, SECRET[p])
        self.sign("Ben", self.desk.ask_for_page("Ben")["n"])

    def clock(self):
        return f"{self.today}T18:00:00Z"

    def open(self):
        return Desk(self.folder, clock=self.clock)

    def sign(self, who, *numbers):
        return self.desk.sign(who, list(numbers), SECRET[who])

    def next_day(self, **prices):
        """one more day with these prices: A=50, or A=(49, 50) for opening and close, or A={"open": .., "close": .., "split": 2}"""
        while True:
            self.today += datetime.timedelta(1)
            if self.today.weekday() < 5:
                break
        for name, p in prices.items():
            r = p if isinstance(p, dict) else {"open": p[0], "close": p[1]} if isinstance(p, tuple) else {"open": p, "close": p}
            self.rows.append(",".join([str(self.today), name] + [str(r.get(c, "")) for c in self.columns]))
        os.makedirs(os.path.join(self.folder, "data", "in"), exist_ok=True)
        with open(os.path.join(self.folder, "data", "in", "prices.csv"), "w", encoding="utf-8") as fh:
            fh.write("\n".join([",".join(("date", "name", *self.columns))] + self.rows) + "\n")
        return self.desk.day()

    def idea(self, name="an-idea", up=2):
        self.desk.new_idea("scout", name, "Something falls and comes back again", "Somebody has to sell today", "People who cannot wait for it", 50, "Buy it when it fell and sell it later", 1)
        for _ in range(up):
            self.desk.up("scout", name)
            self.sign("Ben", self.desk.open_questions()[-1]["n"])
        return self.desk.ideas[name]

    def filled(self, *lines):
        """the broker says what it traded: (order, units, price, cost)"""
        path = os.path.join(self.folder, "orders", "fills.csv")
        new = not os.path.isfile(path)
        day = self.today + datetime.timedelta(1)
        while day.weekday() > 4:
            day += datetime.timedelta(1)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(("order,day,units,price,cost\n" if new else "") + "".join(f"{o},{day},{u},{p},{c}\n" for o, u, p, c in lines))

    def close(self):
        self.top.cleanup()


def state(desk):
    """everything that follows from the record, to compare two desks"""
    return {"units": {k: v for k, v in desk.units.items() if v}, "cash": {k: round(v, 4) for k, v in desk.cash.items()}, "stopped": bool(desk.stopped), "days": len(desk.days), "money": desk.money(),
            "ideas": {n: (i.stage, i.n, i.day, round(i.made_before, 2), len(i.proofs)) for n, i in desk.ideas.items()}, "orders": {n: (o["state"], o["units"], o["filled"], round(o["limit"], 6)) for n, o in desk.orders.items()},
            "open": sorted(q["n"] for q in desk.open_questions()), "taken": desk.taken, "drilled": desk.drilled}
