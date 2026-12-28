"""DESK.toml: everything the desk may do, on one page. Reads it, and says in plain words what is not right about it."""
import re

from keeper.pages import PageError, read_text
from keeper.settings import NotRight, strange

PAGE = "DESK.toml"
SIGNS, MAY, TRADES = ("ideas", "orders", "start", "page"), ("ideas", "orders", "web"), ("", "on paper", "with money")
TOP = ("firm", "money", "copy", "person", "agent", "stage", "orders", "limits", "stop")
ORDERS = {"sign_over": 0, "biggest": None, "a_day": None, "price_off": None, "cost": 0.1, "smallest": 1, "prices": "check-prices"}
LIMITS = {"one_name": None, "all_together": None, "lose_in_a_day": None, "lose_in_a_month": None}
NEED = re.compile(r"([a-z][a-z0-9-]*) (?:is done|says ([\w-]+))(?:,? with ([a-z_]+(?:(?:,| and) [a-z_]+)*) from the desk)?")


class Need:
    """'check-the-trades says yes, with trades and prices from the desk': which ability, what its verdict has to be, and what the desk itself puts in"""

    def __init__(self, words):
        m = NEED.fullmatch(" ".join(words.split()))
        if not m:
            raise ValueError(f"I do not know {words!r}. It goes like this: check-the-trades is done, or: check-the-trades says yes, or: check-the-trades says yes, with trades and prices from the desk")
        self.words, self.ability, self.verdict, self.ours = words, m[1], m[2] or "", re.split(r", | and ", m[3]) if m[3] else []


class Thing:
    """a part of the page as an object: person.name, stage.money"""

    def __init__(self, given, known):
        self.__dict__.update({k: given.get(k, d) for k, d in known.items()})


PERSON = {"name": "", "job": "", "signs": []}
AGENT = {"name": "", "does": "", "boss": "", "abilities": [], "may": [], "model": ""}
STAGE = {"name": "", "means": "", "needs": [], "signs": 0, "days": 0, "trades": "", "money": 0, "again": 0}


class Page:
    def __init__(self, text):
        try:
            page = read_text(text)
        except PageError as e:
            raise NotRight([str(e)]) from None
        self.text = text
        bad = strange(page, TOP, "on the page")
        for part, know in (("person", PERSON), ("agent", AGENT), ("stage", STAGE)):
            if not isinstance(page.get(part, []), list) or not all(isinstance(x, dict) for x in page.get(part, [])):
                raise NotRight([f"every {part} begins with [[{part}]], with two brackets"])
            for n, x in enumerate(page.get(part, []), 1):
                bad += strange(x, tuple(know), f"for {part} {x.get('name') or n}")
        for part, know in (("orders", ORDERS), ("limits", LIMITS), ("stop", {"drill_every": 0})):
            if not isinstance(page.get(part, {}), dict):
                raise NotRight([f"{part} has to be a part of its own: [{part}]"])
            bad += strange(page.get(part, {}), tuple(know), f"under [{part}]")
        self.firm, self.money, self.copy = page.get("firm", ""), page.get("money", 0), page.get("copy", "")
        self.people, self.agents, self.stages = ([Thing(x, know) for x in page.get(part, [])] for part, know in (("person", PERSON), ("agent", AGENT), ("stage", STAGE)))
        self.orders, self.limits, self.stop = Thing(page.get("orders", {}), ORDERS), Thing(page.get("limits", {}), LIMITS), Thing(page.get("stop", {}), {"drill_every": 60})
        bad += self.look()
        if bad:
            raise NotRight(bad)

    def look(self):
        bad = []
        if not isinstance(self.firm, str) or not self.firm.strip():
            bad.append("firm is missing: the name of your firm")
        if not number(self.money) or self.money <= 0:
            bad.append("money has to be a number above 0: what the desk works with")
        names = [x.name for x in self.people + self.agents]
        for part, all_ in (("person", self.people), ("agent", self.agents), ("stage", self.stages)):
            if not all_:
                bad.append(f"there is no {part}. Each one begins with [[{part}]]")
            bad += [f"{part} {n} has no name" for n, x in enumerate(all_, 1) if not isinstance(x.name, str) or not re.fullmatch(r"[\w][\w .-]{0,40}", x.name)]
        bad += [f"two are called {n}. Everybody needs a name of their own, people and agents" for n in sorted({n for n in names if names.count(n) > 1})]
        bad += ["nobody and nothing can be called desk: that is the program itself"] if "desk" in [n.lower() for n in names if isinstance(n, str)] else []
        for p in self.people:
            bad += [f"{p.name} signs {s!r}, and that is not something to sign. It can be: {', '.join(SIGNS)}" for s in p.signs if s not in SIGNS]
        for kind, why in (("page", "a change of this page"), ("start", "going on after a stop")):
            if self.people and not self.who_signs(kind):
                bad.append(f"nobody signs {kind!r}. Then nobody could ever sign {why}")
        people = [p.name for p in self.people]
        for a in self.agents:
            if a.boss not in people:
                bad.append(f"{a.name} has no boss: a person on this page who answers for what it does")
            if not isinstance(a.model, str) or not re.fullmatch(r"[\w.:/@\[\]-]*", a.model):
                bad.append(f"{a.name}: model is the name of one, like claude-opus-5-6, or left out")
            if not a.does:
                bad.append(f"{a.name}: does is missing. One sentence")
            bad += [f"{a.name} may {m!r}, and I do not know that. It can be: {', '.join(MAY)}" for m in a.may if m not in MAY]
            if "ideas" in a.may and "orders" in a.may:
                bad.append(f"{a.name} may have ideas and give orders. Whoever has the idea should not hold the money too. Give one of them to another agent")
            if "web" in a.may and "orders" in a.may:
                bad.append(f"{a.name} may look at the web and give orders. What strangers write there should never reach the one who gives orders. Give one of them to another agent")
        bad += self.look_at_the_road()
        for part, know in (("orders", ORDERS), ("limits", LIMITS)):
            for k, usual in know.items():
                v = getattr(getattr(self, part), k)
                if k != "prices" and (not number(v) or v < 0 or (v == 0 and usual is None)):
                    bad.append(f"{k} under [{part}] {'is missing' if v is None else 'has to be a number'}")
        if number(self.orders.smallest) and not self.orders.smallest:
            bad.append("smallest under [orders] has to be above 0: 1 for whole shares, 0.001 for coins")
        if not isinstance(self.orders.prices, str) or not self.orders.prices:
            bad.append("prices under [orders] has to say where the prices come from: the name of an ability, or a file like \"data/prices.csv\"")
        if not number(self.stop.drill_every) or self.stop.drill_every < 1:
            bad.append("drill_every under [stop] has to be a number of trading days")
        return bad

    def look_at_the_road(self):
        bad, money, names = [], 0, [s.name for s in self.stages]
        bad += [f"two stages are called {n}" for n in sorted({n for n in names if names.count(n) > 1})]
        for k, s in enumerate(self.stages):
            at = f"stage {s.name}"
            if k == 0 and (s.needs or s.signs or s.days or s.trades):
                bad.append(f"{at} is the first one. It needs nothing and it does not trade: everybody may have an idea")
            if s.trades not in TRADES:
                bad.append(f"{at}: trades is {s.trades!r}. It can be: on paper, with money, or nothing")
            for key in ("signs", "days", "money", "again"):
                if not number(getattr(s, key)) or getattr(s, key) < 0:
                    bad.append(f"{at}: {key} has to be a number")
                    return bad
            if s.trades == "with money" and not s.money:
                bad.append(f"{at} trades with money. With how much? money = 2 means two percent")
            if s.money and s.trades != "with money":
                bad.append(f"{at} has money, but it does not trade with it")
            if s.trades == "with money" and s.signs < 1:
                bad.append(f"{at} trades with money and nobody signs it. signs = 2 is a good number")
            if s.money and s.money < money:
                bad.append(f"{at} has less money than the stage before it")
            money = max(money, s.money)
            if s.signs > len(self.who_signs("ideas")):
                bad.append(f"{at} needs {s.signs} signatures, and only {len(self.who_signs('ideas'))} of your people sign ideas")
            for w in s.needs:
                try:
                    Need(w)
                except (ValueError, TypeError, AttributeError) as e:
                    bad.append(f"{at}: {e}")
            if s.again and not s.needs:
                bad.append(f"{at} has to be proven again, but it needs nothing")
        return bad

    # ------------------------------------------------ who is who
    def who_signs(self, kind):
        return [p.name for p in self.people if kind in p.signs]

    def agent(self, name):
        return next((a for a in self.agents if a.name == name), None)

    def person(self, name):
        return next((p for p in self.people if p.name.lower() == name.lower()), None)

    def stage(self, name):
        return next((s for s in self.stages if s.name == name), None)

    def needs(self, stage):
        return [Need(w) for w in stage.needs]


def number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and -1e15 < v < 1e15          # also not "nan" and not "inf", with which every limit would hold
