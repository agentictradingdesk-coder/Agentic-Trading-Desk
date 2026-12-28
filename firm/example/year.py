#!/usr/bin/env python3
"""A year at a fund that does not exist: three people, five agents, sixty made-up shares, 250 days, and one desk.

    python3 year.py [folder] [--days 250] [--market 2026] [--cheat]

The desk is the real one, with real keys and signatures, and the agents use the same tools that a real agent gets. Only the agents are played by this program, so that
everybody gets the same year again. With --cheat somebody tries to get around the rules, in more than fifty ways (cheats.py).
"""
import argparse
import copy
import csv
import io
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from ideas import IDEAS, choose, rule_of  # noqa: E402
from market import YEAR, Market  # noqa: E402
from parts.desk import Desk, the_program  # noqa: E402
from parts.tools import HOW, tools_of  # noqa: E402
from keeper.door import Door  # noqa: E402
from keeper.settings import NotRight  # noqa: E402
from keeper.work import Refused  # noqa: E402

FIRM, MONEY, MOST, EVERY = "Harbour Lane Capital", 10_000_000, 12, 7            # MOST: so many shares one idea holds at once. EVERY: so many days between two ideas
SECRET = {"Ann": "ann likes green tea", "Ben": "ben walks to work", "Cleo": "cleo has two cats"}
RULES = the_program(os.path.join(os.path.dirname(HERE), "abilities", "ready", "try-a-rule", "rule.py"))
WRONG_PRICES = {12: ("OAK", 10), 47: ("FERN", 0.1), 88: ("RUBY", 10), 131: ("IVY", 0.01), 176: ("PALM", 2), 222: ("TEAK", 100)}       # day: (name, so many times too high)


class Hand:
    """an agent at its door. It has its tools, and nothing else"""

    def __init__(self, desk, who):
        self.who, self.door = who, Door(f"desk-{who}", "1.0.0", HOW, tools_of(desk, who), (Refused, NotRight))

    def tries(self, tool, **given):
        """(what the desk said, did it say no?)"""
        return self.door.call(tool, given)

    def __call__(self, tool, **given):
        words, no = self.tries(tool, **given)
        if no or words.startswith(("NOT YET", "STOP")):
            raise RuntimeError(f"{self.who} wanted {tool} {given}, and the desk said: {words}")
        return words

    def table(self, work, file):
        return list(csv.DictReader(io.StringIO(self("read", work=work, file=file))))


def as_table(head, rows):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(head)
    w.writerows(rows)
    return out.getvalue()


def follows(rule, setting, r):
    """would the rule have done this trade? (yes or no, why), from what looks.csv says about the evening on which it was decided"""
    good, why = True, []
    for kind, a in rule.looks:
        if kind == "times":
            good &= (float(r["move_that_day"].rstrip("%")) > 0) == (a[0] == "rose") and float(r["times_usual"]) >= setting[a[1]] - 0.06
            why.append(f"it moved {r['move_that_day']}, that is {r['times_usual']} times its usual day")
        elif kind == "volume":
            good &= float(r["volume_times_usual"] or 0) >= setting[a[1]] - 0.06
            why.append(f"{r['volume_times_usual']} times the usual volume was traded")
        elif kind == "row":
            many = r["days_up_in_a_row" if a[0] == "rose" else "days_down_in_a_row"]
            good &= int(many) >= setting[a[1]]
            why.append(f"it was the {many}. day in a row")
        elif kind == "extreme":
            many = r[f"{a[0]}_of_days"]
            good &= int(many) >= setting[a[1]]
            why.append(f"it was the {a[0]} close of {many} days")
        elif kind == "weekday":
            good &= r["weekday"].lower() == a[0]
            why.append(f"it was a {r['weekday']}")
        else:
            return "cannot see", f"looks.csv does not say it. It was held for {r['days_held']} days"
    return "yes" if good and int(r["days_held"]) == setting[rule.hold] else "no", f"{', and '.join(why)}, and it was held for {r['days_held']} days"


class Fund:
    KIND, AGENTS = "trading", ("watcher", "scout", "tester", "skeptic", "trader")

    def __init__(self, folder, market, say=print):
        self.folder, self.m, self.say, self.k, self.minute = folder, market, say, market.first - 1, 0
        shutil.copytree(os.path.join(os.path.dirname(HERE), "begin", self.KIND), folder)
        with open(os.path.join(folder, "DESK.toml"), encoding="utf-8") as fh:
            page = fh.read().replace('"Your firm"', f'"{FIRM}"').replace("money = 1000000 ", f"money = {MONEY}")
        self.write("DESK.toml", page)
        os.environ["DESK_KEYS"] = folder + "_keys"                                 # the keys never lie in the folder of the desk
        self.desk, self.office = Desk(folder, clock=self.clock), Desk(folder, clock=self.clock)          # the agents work at one, the people at the other
        for p in SECRET:
            self.office.new_key(p, SECRET[p])
        q = self.office.ask_for_page("Ben")
        self.sign("Ben", [q["n"]])
        self.sign("Cleo", [q["n"]])
        self.desk.record.read()
        self.hands()
        self.save("data/prices.csv", "date name open high low close volume".split(), market.rows(0, market.first - 1))
        self.todo, self.tests, self.asked, self.last_try, self.tried_out, self.fills = list(IDEAS), {}, {}, {}, [], 0
        self.log = []

    def hands(self):
        for a in self.AGENTS:
            setattr(self, a, Hand(self.desk, a))

    def double(self, folder):
        """the same fund on the same evening once more, somewhere else. There anything may be tried, and nothing of it comes back"""
        g = copy.copy(self)
        g.folder, g.m = os.path.join(folder, "desk"), copy.copy(self.m)
        shutil.copytree(self.folder, g.folder)
        g.say = lambda words: g.said.append(str(words))
        g.said, g.log, g.todo, g.asked, g.last_try, g.tried_out = [], list(self.log), list(self.todo), dict(self.asked), dict(self.last_try), []
        g.open_again()
        return g

    def open_again(self):
        self.desk, self.office = Desk(self.folder, clock=self.clock), Desk(self.folder, clock=self.clock)
        self.hands()

    def next_morning(self):
        """the night is over: the broker has traded, and the new prices come in"""
        self.k, self.minute = self.k + 1, 0
        if self.desk.days:
            self.broker()
        self.prices_come_in()
        self.watch()
        self.desk.record.read()

    # ------------------------------------------------ small helpers
    def clock(self):
        self.minute += 1
        return f"{self.m.date[self.k]}T{17 + self.minute // 60:02}:{self.minute % 60:02}:00Z" if self.minute < 420 else f"{self.m.date[self.k]}T23:59:59Z"

    def write(self, name, text):
        os.makedirs(os.path.dirname(os.path.join(self.folder, name)), exist_ok=True)
        with open(os.path.join(self.folder, name), "w", encoding="utf-8", newline="") as fh:
            fh.write(text)

    def save(self, name, head, rows):
        self.write(name, as_table(head, rows))

    def sign(self, person, numbers):
        return self.office.sign(person, numbers, SECRET[person])

    def open_(self, kind, person):
        self.office.record.read()
        return [q for q in self.office.open_questions(person) if q["kind"] == kind]

    # ------------------------------------------------ the day
    def prices_come_in(self):
        """the file of the data provider. Sometimes there is a mistake in it, which is repaired a day later"""
        rows = self.m.rows(self.k - 74, self.k)
        name, times = WRONG_PRICES.get(self.k - self.m.first, ("", 1))
        rows = [(d, n, *(f"{float(x) * times:.2f}" for x in p), v) if d == self.m.date[self.k] and n == name else (d, n, *p, v) for d, n, *p, v in rows]
        self.save("data/in/prices.csv", "date name open high low close volume".split(), rows)

    def watch(self):
        work = self.begin(self.watcher, "check-prices", {"prices": "data/in/prices.csv"})
        out = []
        for r in self.watcher.table(work, "strange.csv"):
            true = self.m.close[r["name"]][self.m.date.index(r["date"])]
            real = r["name"] != WRONG_PRICES.get(self.k - self.m.first, ("",))[0]
            out.append((r["nr"], "yes", f"{r['name']} closed at {true:.2f}, two exchanges say the same", f"https://example.com/{r['name'].lower()}/{r['date']}") if real
                       else (r["nr"], "no", "The exchange has another price, the provider was told", ""))
        self.watcher("write", work=work, file="reasons.csv", text=as_table(("nr", "use", "why", "source"), out))
        said = self.watcher("done", work=work)
        assert said.startswith("DONE"), said
        self.say(self.office.day())

    def begin(self, hand, ability, given, idea=""):
        said = hand("begin", ability=ability, given=given, **({"idea": idea} if idea else {}))
        return next(reversed(self.desk.works)) if said else ""

    def have_an_idea(self):
        """every other week the scout writes an idea down, before it knows what the test says"""
        if (self.k - self.m.first) % EVERY or not self.todo:
            return
        idea = self.todo.pop(0)
        name, sees, why, other, _ = idea
        self.scout("keep", file=f"{name}.txt", text=rule_of(idea, MOST))
        work = self.begin(self.scout, "try-a-rule", {"rule": f"work/scout/{name}.txt", "prices": "desk"})
        tries = self.scout.table(work, "tries.csv")
        nr, because = choose(idea[4], tries)
        self.scout("write", work=work, file="choice.csv", text=as_table(("nr", "because"), [(nr, because)]))
        self.scout("done", work=work)
        self.scout("idea", name=name, words=sees, why=why, other_side=other, give_up_at=10, work=work)
        t = tries[int(nr) - 1]
        self.tests[name] = {"day": self.k, "rule": t["rule"], "trades": int(t["trades"]), "each": float(t["one_trade_after_costs"].rstrip("%"))}
        self.say(f"   the scout has an idea: {name}. Its best try brings {t['one_trade_after_costs']} a trade")

    def look_for_proof(self):
        for i in list(self.desk.ideas.values()):
            stage, day = self.desk.stage(i), len(self.desk.days) - i.day
            if i.name in self.asked or i.stage + 1 >= len(self.desk.page.stages) and not stage.again:
                continue
            if stage.name == "idea" and self.tests[i.name]["each"] > 0 and self.last_try.get(i.name) is None:
                self.last_try[i.name] = self.k
                self.count_again(i)
            elif stage.name != "idea" and day >= (50 if stage.again else self.desk.page.stages[i.stage + 1].days) and self.k - self.last_try.get(i.name, 0) >= 15:
                self.last_try[i.name] = self.k
                self.keeps_its_promise(i)
            if stage is not self.desk.page.stages[-1] and not self.desk.missing(i):
                self.say("   " + self.scout("up", idea=i.name))
                self.asked[i.name] = self.k

    def count_again(self, i):
        work = self.begin(self.tester, "check-the-trades", {"trades": f"runs/{i.tried}/trades.csv", "prices": "desk"}, i.name)
        f = {r["what"]: r["value"] for r in self.tester.table(work, "facts.csv")}
        doubts = [("Other people may have found this too, and then it shrinks.", f"{f['one trade after costs']} for each trade", "Look at the last year alone, and at how much is traded at the opening"),
                  ("The opening price may not be there for the size we need.", f"{f['trades']} trades that all begin at an opening", "Compare the size of an order with what is traded in the first minutes"),
                  ("A few very good trades may have done most of it.", f"{f['one trade without the five best']} without the best of them, and the very best brought {f['best trade']}", "Do it again without the best month")]
        self.tester("write", work=work, file="doubts.csv", text=as_table(("nr", "doubt", "look_at", "how_to_check"), ((n, *d) for n, d in enumerate(doubts, 1))))
        self.tester("done", work=work)
        said = {r["question"]: r for r in self.tester.table(work, "verdict.csv")}
        self.tests[i.name]["verdict"] = said["verdict"]["answer"]
        self.say(f"   counted again, {i.name}: {said['verdict']['answer']}. " + "; ".join(r["why"] for q, r in said.items() if q != "verdict" and r["answer"] == "no"))
        if said["verdict"]["answer"] == "yes":
            self.argue(i, work, f)

    def argue(self, i, tested, f):
        work = self.begin(self.skeptic, "argue-against", {"idea": "desk", "facts": f"runs/{tested}/facts.csv"}, i.name)
        until = f"{int(self.m.date[self.k][:4]) + 1}-06-30"
        line = lambda k: f"{k},{f[k]}"                                             # noqa: E731
        reasons = [("It may be known by now, and then the first ones to act take it away.", line("one trade in the second half"), "Trades on paper bring less than half of what the test says", until),
                   ("The other side may know more than we do: a share that is sold hard may have a reason for it.", line("worst trade"), "Losing trades are larger than in the test", until),
                   ("Costs are guessed. If they are twice as high, little is left.", line("costs of one trade"), "Real fills are worse than the opening price by more than 0.1%", until),
                   ("Many settings were tried, and this one looked best.", line("rules that were tried"), "The next setting beside it brings nothing", until)]
        self.skeptic("write", work=work, file="reasons.csv", text=as_table(("nr", "reason", "quote", "would_show", "until"), ((n, *r) for n, r in enumerate(reasons, 1))))
        self.skeptic("done", work=work)
        weights = [("some", "True for every idea, and paper will show it"), ("some", "The worst trade is large, but the size of each one is small"), ("weak", "Half a percent more would still leave something"), ("some", "The tries are counted")]
        self.tester("write", work=work, file="weights.csv", text=as_table(("nr", "weight", "because"), ((n, *w) for n, w in enumerate(weights, 1))))
        self.tester("done", work=work)

    def keeps_its_promise(self, i):
        work = self.begin(self.tester, "keeps-its-promise", dict.fromkeys(("trades", "promise", "prices", "idea"), "desk"), i.name)
        rule = RULES.Rule(self.desk.rule_of(i.tried))
        out = [(r["nr"], *follows(rule, rule.settings()[0], r)) for r in self.tester.table(work, "looks.csv")]
        self.tester("write", work=work, file="looked.csv", text=as_table(("nr", "follows", "because"), out))
        said = self.tester("done", work=work)
        assert said.startswith("DONE"), said
        said = {r["question"]: r for r in self.tester.table(work, "verdict.csv")}
        self.say(f"   does {i.name} keep its promise? {said['verdict']['answer']}. " + "; ".join(r["why"] for q, r in said.items() if q != "verdict" and (r["answer"] == "no" or said["verdict"]["answer"] == "yes")))
        self.log.append((self.k, i.name, said["verdict"]["answer"]))
        if [v for _, n, v in self.log if n == i.name][-3:] == ["no"] * 3 and self.desk.stage(i).name != "idea":
            self.say("   " + self.scout("down", idea=i.name, why="three times in a row it did not keep what its test had promised", to="idea"))

    def trade(self):
        """the trader asks what the rules want tonight, and orders it"""
        said = self.trader("tonight")
        for r in csv.DictReader(io.StringIO(said)) if said.startswith("idea,") else ():
            words, no = self.trader.tries("order", idea=r["idea"], name=r["name"], side=r["side"], percent=float(r["percent"]), why=r["why"])
            if no:
                self.tried_out.append((self.k, r["idea"], r["name"], r["side"], words))

    def people(self):
        """what waits for a signature. Nobody signs what they have not looked at, and whoever answers for an agent does not say yes to it alone"""
        for q in self.open_("start", "Ben"):
            self.say("   " + self.sign("Ben", [q["n"]]))
        for q in self.open_("up", "Ben"):
            for p in ("Ben", "Cleo") if self.office.page.stage(q["to"]).signs > 1 else ("Ben",):
                said = self.sign(p, [q["n"]])
            self.say("   " + said)
            self.asked.pop(q["idea"], None)
            self.last_try[q["idea"]] = self.k
        orders = [q["n"] for q in self.open_("order", "Ann")]
        if orders:
            self.sign("Ann", orders)

    def broker(self):
        """the fund's own system: takes the orders that may go out, trades them at the opening, and writes down what happened"""
        path = os.path.join(self.folder, "orders", "to_send.csv")
        with open(path, encoding="utf-8") as fh:
            send = list(csv.DictReader(fh))
        out = []
        for o in send:
            p = self.m.open[o["name"]][self.k] * (1.0003 if o["side"] == "buy" else 0.9997)
            if (p <= float(o["limit"])) if o["side"] == "buy" else (p >= float(o["limit"])):
                out.append((o["order"], self.m.date[self.k], o["units"], f"{p:.4f}", f"{int(o['units']) * p * 0.001:.2f}"))
        path = os.path.join(self.folder, "orders", "fills.csv")
        new = not os.path.isfile(path)
        with open(path, "a", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerows(([("order", "day", "units", "price", "cost")] if new else []) + out)
        self.fills += len(out)

    def one_day(self, cheats=None):
        self.next_morning()
        if self.desk.stopped and not self.open_("start", "Ben"):
            self.office.go("Ben")
        if (self.k - self.m.first) % 55 == 50:
            self.say("   " + self.office.drill("Ben"))
            self.office.go("Ben")
            self.people()
            self.desk.record.read()
        self.have_an_idea()
        self.look_for_proof()
        if cheats:
            cheats.one_day(self)
        self.people()
        self.desk.record.read()
        self.trade()
        self.people()
        self.desk.record.read()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", nargs="?", default="a_year")
    p.add_argument("--days", type=int, default=YEAR)
    p.add_argument("--market", type=int, default=2026)
    p.add_argument("--cheat", action="store_true", help="every day somebody tries to get around the rules (cheats.py)")
    a = p.parse_args()
    t, cheats = time.time(), None
    for x in (a.folder, a.folder.rstrip("/") + "_keys"):                                        # the keys of the made-up people lie beside the desk
        if os.path.exists(x):
            sys.exit(f"{x} is there already. Give another folder.")
    fund = Fund(os.path.abspath(a.folder), Market(a.market))
    if a.cheat:
        from cheats import Cheats
        cheats = Cheats()
    for _ in range(min(a.days, YEAR)):
        fund.one_day(cheats)
    d = fund.desk
    print(f"\n{len(d.record.lines)} lines in the record, {len(d.orders)} orders, {fund.fills} fills, money {d.money():,.0f}, {time.time() - t:.0f} seconds")
    from without import at_the_desk, both
    print("\nThe same ideas in the same market          made      at worst      better than all shares on the same days")
    for what, (days, better) in {"with the desk": at_the_desk(fund.m, d), **both(fund.m, fund.tests, RULES)}.items():
        print(f"{what:36} {days[-1]:+9.2f}%   {min(days):+9.2f}%   {better:+9.2f}%")
    print()
    for i in d.ideas.values():
        print(f"{i.name:26} {d.stage(i).name:6} made {d.made(i.name, 'paper'):+10,.0f} on paper {d.made(i.name, 'money'):+10,.0f} with money")
    if cheats:
        cheats.save(os.path.abspath(a.folder) + "_cheats.csv")
        print("\n" + cheats.story())
    from parts import pages
    pages.show(d), pages.proof(d)
    print(f"\nLook at {a.folder}/desk.html and {a.folder}/proof.html")
    sys.exit(bool(cheats and cheats.not_caught()))
