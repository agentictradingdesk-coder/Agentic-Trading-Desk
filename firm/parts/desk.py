"""The desk: holds the page, the record, the ideas and the money together, and says no when something is not allowed.

Nothing is kept in memory that does not follow from the record. Whoever opens the desk reads the record from its first line and does with each line what was done
then: that is how the desk knows where everything stands, and how it notices that somebody wrote a line that nobody allowed. A step up without its signatures
does not count, however well it is written.
"""
import csv
import functools
import importlib.util
import os
import re
from concurrent.futures import ThreadPoolExecutor

import keeper
from . import events, keys
from .money import Money, rows, tidy, write
from .page import PAGE, Page, NotRight
from .record import Broken, Record, clock, sha, sha_file
from keeper.settings import Ability
from keeper.work import Refused, Work

US, FRESH, SOON = "desk", 10, 10                                             # a proof made of the desk's own trades is good for so many trading days. SOON: so early it says that one is missing
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@functools.lru_cache(None)
def programs():
    """one fingerprint for all programs of the desk and of the keeper, as they are running now"""
    places = [HERE, os.path.join(HERE, "parts"), os.path.dirname(os.path.abspath(keeper.__path__[0] + "/x"))]
    return sha("\n".join(f"{f} {sha_file(os.path.join(p, f))}" for p in places for f in sorted(os.listdir(p)) if f.endswith(".py")))


class No(Refused):
    """The desk says no, and why."""


class Idea:
    """an idea and where it stands"""

    def __init__(self, line):
        self.name, self.who, self.words, self.sha = line["idea"], line["who"], line["words"], line["sha"]
        self.give_up_at, self.tried = line["give_up_at"], line["tried"]          # tried: the work in which its rule was tried, if the desk was there
        self.stage, self.n, self.day, self.made_before = 0, line["n"], 0, 0.0      # n: the line since which it stands there. day: how many days the desk had seen by then
        self.proofs, self.all_stages = [], [(line["time"][:10], 0)]


class Desk(Money):
    no, PROGRAMS, programs = No, "the programs of the desk", staticmethod(programs)

    def __init__(self, folder=".", clock=clock):
        self.folder = os.path.abspath(folder)
        if not os.path.isfile(os.path.join(self.folder, PAGE)):
            raise No(f"There is no {PAGE} in {self.folder}. Begin with: python3 desk.py start my-desk")
        self.page, self.behind, self.keys, self.stopped, self.founding = None, {}, {}, None, True
        self.ideas, self.asks, self.orders, self.days, self.works, self.proven_works = {}, {}, {}, [], {}, set()
        self.units, self.cash, self.drilled, self.taken, self.last_prices, self.seen, self.dropped, self.counted = {}, {}, 0, [], None, None, {}, {}
        self.later = []
        self.record = Record(os.path.join(self.folder, "record"), clock, self.copy_to())
        for line in self.record.lines:
            self.apply(line)
        self.look_at_signatures()
        self.record.told = self.apply

    def copy_to(self):
        """where the second copy of the record is kept, if the page names a place"""
        try:
            to = Page(self.page_text()).copy
        except NotRight:
            to = ""
        return os.path.join(self.folder, to) if to else ""

    def page_text(self):
        with open(os.path.join(self.folder, PAGE), encoding="utf-8") as fh:
            return fh.read()

    # ------------------------------------------------ what each line means
    def apply(self, e):
        do = getattr(self, "on_" + e.get("what", ""), None)
        if do is None:
            raise Broken(f"Line {e['n']} of the record says {e.get('what')!r}, and nobody here writes that.")
        try:
            do(e)
        except (KeyError, TypeError, AttributeError) as x:
            raise Broken(f"Line {e['n']} of the record ({e['what']}) is not complete: {x}.") from None

    def on_key(self, e):
        if not self.founding:
            self.signed(e, "key")
        self.keys[e["person"]] = e["public"]

    def on_asks(self, e):
        self.asks[e["n"]] = {**e, "yes": [], "open": True}

    def on_yes(self, e):
        for n in e["to"]:
            if n not in self.asks:
                raise Broken(f"Line {e['n']}: {e['who']} says yes to {n}, and nobody asked that.")
        if e["who"] not in self.keys:
            raise Broken(f"Line {e['n']} says that {e['who']} said yes, and {e['who']} has no key.")
        check = (e["n"], e["who"], self.keys[e["who"]], self.to_sign(e["who"], e["to"], e["signed"]), e["signature"])
        if self.later is None:
            self.look_at_signature(check)
        else:
            self.later.append(check)
        for n in e["to"]:
            self.asks[n]["yes"].append(e["who"])

    def look_at_signature(self, check):
        n, who, public, text, signature = check
        if not keys.right(public, text, signature):
            raise Broken(f"Line {n} says that {who} said yes, and the signature is not theirs.")

    def look_at_signatures(self):
        """every signature since the first day, each time somebody opens the desk"""
        with ThreadPoolExecutor(8) as many:
            list(many.map(self.look_at_signature, self.later))
        self.later = None

    def on_no(self, e):
        self.asks[e["to"]]["open"] = False
        if self.asks[e["to"]]["kind"] == "order":
            self.orders[self.asks[e["to"]]["order"]]["state"] = "refused"

    def on_page(self, e):
        self.signed(e, "page")
        q = self.asks[e["question"]]
        old, self.page, self.behind, self.founding = self.page, Page(q["page"]), q["behind"], False
        for i in self.ideas.values():                                          # the stages may stand in another order now, or have gone
            i.stage = next((k for k, s in enumerate(self.page.stages) if s.name == old.stages[i.stage].name), 0)

    def on_idea(self, e):
        if e["idea"] in self.ideas:                                            # written anew: it begins from the beginning
            old = self.ideas[e["idea"]]
            self.ideas[e["idea"]] = new = Idea(e)
            new.all_stages = old.all_stages + new.all_stages
        else:
            self.ideas[e["idea"]] = Idea(e)
        self.ideas[e["idea"]].day = len(self.days)

    def on_moves(self, e):
        i, to = self.ideas[e["idea"]], [s.name for s in self.page.stages].index(e["to"])
        if to > i.stage:
            self.signed(e, "up")
            if to != i.stage + 1:
                raise Broken(f"Line {e['n']}: {i.name} jumped over a stage.")
        i.stage, i.n, i.day, i.made_before = to, e["n"], len(self.days), self.made(i.name, "money")               # what it made stands in the record too: in the line of the last day
        i.all_stages.append((e["time"][:10], to))

    def on_begins(self, e):
        self.works[e["work"]] = e

    def on_proof(self, e):
        self.proven_works.add(e["work"])
        if e["idea"] in self.ideas:
            self.ideas[e["idea"]].proofs.append(e)

    def on_ended(self, e):
        self.proven_works.add(e["work"])
        self.dropped[e["work"]] = len(self.days)

    def on_order(self, e):
        self.orders[e["n"]] = {**e, "state": "asks", "filled": 0}

    def on_approved(self, e):
        o = self.orders[e["order"]]
        if self.must_be_signed(o):
            self.signed(e, "order")
        o["state"], o["was_out"] = "open", True

    def on_expired(self, e):
        self.orders[e["order"]]["state"] = "expired"

    def on_fill(self, e):
        o = self.orders[e["order"]]
        kind, sign = "paper" if o["paper"] else "money", 1 if o["side"] == "buy" else -1
        at = (o["idea"], o["name"], kind)
        self.units[at] = tidy(self.units.get(at, 0) + sign * e["units"])
        self.cash[o["idea"], kind] = self.cash.get((o["idea"], kind), 0.0) - sign * e["units"] * e["price"] - e["cost"]
        o["filled"] = tidy(o["filled"] + e["units"])
        o.setdefault("fills", []).append(e)
        o["state"] = "done" if o["filled"] > o["units"] - 1e-9 else o["state"]
        self.taken += [] if o["paper"] else [(e["order"], e["units"], e["price"])]

    def on_split(self, e):
        for (i, name, kind), units in list(self.units.items()):
            if name == e["name"] and units:                                     # what is less than one piece is paid out
                self.units[i, name, kind] = whole = self.pieces(units * e["times"])
                self.cash[i, kind] = self.cash.get((i, kind), 0.0) + (units * e["times"] - whole) * e["price"]
        for o in self.orders.values():
            if o["name"] == e["name"] and o["state"] in ("open", "asks"):
                o.update(units=self.pieces(o["units"] * e["times"]), filled=tidy(o["filled"] * e["times"]), price=o["price"] / e["times"], limit=o["limit"] / e["times"])

    def on_dividend(self, e):
        for (i, name, kind), units in self.units.items():
            if name == e["name"] and units:
                self.cash[i, kind] = self.cash.get((i, kind), 0.0) + units * e["each"]

    def on_day(self, e):
        self.days.append(e)
        self.last_prices = None

    def on_stop(self, e):
        self.stopped = e

    def on_start(self, e):
        self.signed(e, "start")
        self.stopped = None

    def on_drill(self, e):
        self.drilled = len(self.days)

    def on_note(self, e):
        pass

    on_refused = on_alarm = on_note

    # ------------------------------------------------ questions and signatures
    def to_sign(self, person, numbers, when):
        """what a person really signs: their name, the time, and each question with its fingerprint. In it is everything that stood in the record up to then"""
        return f"{person} says yes on {when}\n" + "\n".join(f"to {n}: {self.fingerprint(n)}" for n in numbers)

    def fingerprint(self, n):
        """the fingerprint of line n. It stands in the line after it"""
        lines = self.record.lines
        return lines[n]["before"] if n < len(lines) else self.record.last

    def may_sign(self, q):
        """the people whose yes counts for this question"""
        page = Page(q["page"]) if self.founding and q["kind"] == "page" else self.page
        if q["kind"] in ("step", "stuck"):
            return [p.name for p in page.people]
        right = {"page": "page", "key": "page", "up": "ideas", "order": "orders", "start": "start"}[q["kind"]]
        return [p for p in page.who_signs(right) if q["kind"] != "key" or p != q["person"]]

    def still_needs(self, q):
        """what is missing until this question is settled, in words. Nothing: it is settled"""
        may = self.may_sign(q)
        have = [p for p in dict.fromkeys(q["yes"]) if p in may]
        need = min(2, len(may)) if q["kind"] == "page" else self.page.stage(q["to"]).signs if q["kind"] == "up" else 1
        if len(have) < need:
            others = [p for p in may if p not in have]
            return f"{need - len(have)} of {', '.join(others)}" if need - len(have) < len(others) else " and ".join(others) or "somebody who may sign this, and there is nobody"
        if q["kind"] == "up" and set(have) == {q["boss"]} and set(may) - {q["boss"]}:
            return f"somebody other than {q['boss']}, who answers for the agent that had the idea"
        return ""

    def signed(self, e, kind):
        """a line that needs signatures: are they there? This is asked again whenever somebody opens the desk"""
        q = self.asks.get(e.get("question"))
        if not q or q["kind"] != kind or not q["open"] or self.still_needs(q):
            raise Broken(f"Line {e['n']} of the record says {e['what']}, and nobody signed it.")
        q["open"] = False

    def open_questions(self, person=None):
        return [q for q in self.asks.values() if q["open"] and (person is None or person in self.may_sign(q) and person not in q["yes"])]

    def ask(self, who, kind, text, **more):
        return self.record.write(who, "asks", kind=kind, text=text, **more)

    def sign(self, person, numbers, secret=None):
        """a person says yes. Gives back what followed from it, in words"""
        for n in numbers:
            q = self.asks.get(n)
            if not q or not q["open"]:
                raise No(f"There is no open question {n}.")
            if person not in self.may_sign(q):
                raise No(f"{person} does not sign this. It needs {self.still_needs(q)}.")
            if q["kind"] == "stuck":
                raise No(f"There is nothing to say yes to in {n}: a step did not work out. python3 desk.py again {person} {n} \"what should be different\", or: python3 desk.py refuse {person} {n} \"why\"")
            if person in q["yes"]:
                raise No(f"{person} has said yes to {n} already. It still needs {self.still_needs(q)}.")
        if person not in self.keys:
            raise No(f"{person} has no key yet. First: python3 desk.py key {person}")
        when = self.record.clock()
        signature = keys.sign((self.page or Page(self.asks[numbers[0]]["page"])).firm, person, self.to_sign(person, numbers, when), secret)
        if not keys.right(self.keys[person], self.to_sign(person, numbers, when), signature):
            raise No(f"The key on this computer is not the one that stands in the record for {person}.")
        with self.record.alone():
            if any(not self.asks[n]["open"] for n in numbers):
                raise No("Somebody was faster. Look again: python3 desk.py todo")
            self.record.write(person, "yes", to=numbers, signed=when, signature=signature)
            return "\n".join(self.settle(self.asks[n]) for n in numbers)

    def refuse(self, person, n, why=""):
        with self.record.alone():
            q = self.asks.get(n)
            if not q or not q["open"]:
                raise No(f"There is no open question {n}.")
            if person not in self.may_sign(q):
                raise No(f"This is not for {person} to say.")
            self.record.write(person, "no", to=n, why=why)
            if q["kind"] in ("step", "stuck"):
                self.work(q["work"]).person("no", person, why)
                self.look_at(q["work"])
            return f"{n} is refused."

    def again(self, person, n, why="", step=None):
        """a person wants a piece of work once more, from this step on, and says what should be different"""
        with self.record.alone():
            q = self.asks.get(n)
            if not q or not q["open"] or q["kind"] not in ("step", "stuck"):
                raise No(f"There is no open work behind {n}.")
            words = self.work(q["work"]).person("again", person, why, step)
            self.record.write(person, "no", to=n, why=f"once more: {why}")
            return words

    def settle(self, q):
        """does what the question was about, if everybody who has to has said yes"""
        wait = self.still_needs(q)
        if wait:
            return f"{q['n']}: noted. It still needs {wait}."
        n, kind = q["n"], q["kind"]
        if kind == "page":
            self.record.write(US, "page", question=n, sha=sha(q["page"]))
            return f"{n}: the page counts from now on."
        if kind == "key":
            self.record.write(US, "key", question=n, person=q["person"], public=q["public"])
            return f"{n}: the new key of {q['person']} counts from now on."
        if kind == "start":
            self.record.write(US, "start", question=n)
            return f"{n}: the desk goes on."
        if kind == "step":
            q["open"] = False
            words = self.work(q["work"]).person("yes", q["yes"][-1])
            self.look_at(q["work"])
            return f"{n}: {words}"
        if kind == "up":
            i = self.ideas[q["idea"]]
            why = self.changed(i) or "; ".join(self.missing(i))
            if self.stopped or why:                                            # a yes to something that is no longer so is no yes
                self.record.write(US, "no", to=n, why=why or "the desk is stopped")
                return f"{n}: {i.name} stays where it is. {why or 'The desk is stopped.'}"
            old = self.stage(i)
            if self.page.stage(q["to"]).trades != old.trades:                     # what it did on paper ends here, with money it begins afresh
                self.take_back(i, f"{i.name} went up")
            self.record.write(US, "moves", idea=i.name, to=q["to"], question=n)
            if self.stage(i).trades != old.trades:
                self.close_all(i, old, f"{i.name} went up")
            return f"{n}: {i.name} is on {q['to']} now."
        o = self.orders[q["order"]]
        bad = self.against(o["idea"], o["name"], o["side"], o["units"], o["price"], o["n"])
        if bad:
            self.record.write(US, "no", to=n, why="; ".join(bad))
            return f"{n}: the order does not go out any more. " + "; ".join(bad)
        self.record.write(US, "approved", order=o["n"], question=n)
        self.write_out()
        return f"{n}: order {o['n']} goes out."

    # ------------------------------------------------ people: keys, the page, stop and go
    def person(self, name):
        page = self.page or Page(self.page_text())
        p = page.person(name)
        if not p:
            raise No(f"There is no person {name!r} on the page. There is: {', '.join(x.name for x in page.people)}")
        return p.name

    def new_key(self, name, secret=None):
        name = self.person(name)
        public = keys.make((self.page or Page(self.page_text())).firm, name, secret)
        with self.record.alone():
            if self.founding:
                self.record.write(name, "key", person=name, public=public)
                return f"{name} can sign now."
            q = self.ask(name, "key", f"{name} has a new key. Everything {name} signs from now on is signed with it. Is it really theirs? Ask them, not a screen.", person=name, public=public)
            return f"Somebody else has to say that this key is yours: question {q['n']}, for {', '.join(self.may_sign(self.asks[q['n']]))}."

    def ask_for_page(self, who):
        """the page as it lies there now becomes the one that counts, once it is signed"""
        text = self.page_text()
        new = Page(text)
        behind = self.stands_behind(new)
        if self.page and text == self.page.text and behind == self.behind:
            raise No("This page counts already, and nothing that stands behind it was changed.")
        with self.record.alone():
            for q in self.open_questions():
                if q["kind"] == "page":
                    self.record.write(US, "no", to=q["n"], why="there is a newer one")
            missing = [p for p in new.who_signs("page") if p not in self.keys]
            if self.founding and missing:
                raise No(f"First everybody who signs the page needs a key: {', '.join(missing)}. python3 desk.py key {missing[0]}")
            alone = [f"{a.name} has steps for two different agents, and only {' and '.join(have) or 'nobody'} has it on this page" for a, have in
                     ((self.ability(n), [x.name for x in new.agents if n in x.abilities]) for n in sorted({n for x in new.agents for n in x.abilities})) if len(have) < 2 and any(s.by == "another agent" for s in a.steps)]
            if alone:
                raise No("; ".join(alone) + ". Give it to one more: abilities = [...]")
            q = self.ask(who, "page", self.what_changed(new, behind), page=text, behind=behind)
            return self.asks[q["n"]]

    def stands_behind(self, page):
        """{what: its fingerprint}. Whoever signs the page signs these too: the programs of the desk, what each agent is told, and every ability with its settings"""
        out = {self.PROGRAMS: self.programs()}
        for a in page.agents:
            job = os.path.join(self.folder, "agents", f"{a.name}.md")
            if os.path.isfile(job):
                out[f"the job page of {a.name}"] = sha_file(job)
            for x in [*a.abilities, *([page.orders.prices] if re.fullmatch(r"[a-z][a-z0-9-]*", page.orders.prices) else [])]:
                out[f"the ability {x}"] = self.ability(x).fingerprint()
        return out

    def not_as_signed(self):
        """what stands behind the page and was changed since people signed it"""
        now = self.stands_behind(self.page)
        return sorted(k for k in {**now, **self.behind} if now.get(k) != self.behind.get(k))

    def what_changed(self, new, behind):
        many = len([k for k in behind if k.startswith("the ability")])
        if not self.page:
            return (f"The desk of {new.firm} opens. It works with {new.money:,.0f}. {len(new.people)} people answer for it, {len(new.agents)} agents work for it, and an idea goes "
                    + ", ".join(s.name + (f" ({s.money:g}% of the money)" if s.money else "") for s in new.stages)
                    + f". What is signed with it, as it is today: the programs of the desk, {many} abilities with their settings, and what each agent is told.")
        old, lines = self.page.text.splitlines(), new.text.splitlines()
        out = [f"   gone: {x.strip()}" for x in old if x not in lines and x.strip()] + [f"   new:  {x.strip()}" for x in lines if x not in old and x.strip()]
        out += [f"   {'changed' if k in self.behind and k in behind else 'new' if k in behind else 'gone'}: {k}" for k in sorted({**behind, **self.behind}) if behind.get(k) != self.behind.get(k)]
        return "The page changes:\n" + "\n".join(out[:60])

    def stop(self, who, why):
        """everybody may stop the desk, and it works at once"""
        with self.record.alone():
            return self.stop_now(who, why)

    def stop_now(self, who, why):
        if self.stopped:
            return f"The desk is stopped already, since {self.stopped['time'][:16].replace('T', ' ')}."
        self.record.write(who, "stop", why=why or "no reason given")
        for o in [o for o in self.orders.values() if o["state"] == "open"]:
            self.record.write(US, "expired", order=o["n"], why="the desk was stopped")
        self.write_out()
        return f"STOPPED: {why or 'no reason given'}. No order goes out and no idea goes up, until a person signs that it goes on."

    def go(self, who):
        if not self.stopped:
            raise No("The desk is not stopped.")
        with self.record.alone():
            for q in self.open_questions():
                if q["kind"] == "start":
                    return q
            s = self.stopped
            q = self.ask(who, "start", f"The desk goes on. {s['who']} stopped it on {s['time'][:16].replace('T', ' ')}: {s['why']}. Is that repaired?")
            return self.asks[q["n"]]

    def drill(self, who):
        """tries the stop button for real: stops, tries to get an order through, and says what happened"""
        with self.record.alone():
            if self.stopped:
                raise No("The desk is stopped already.")
            left = [o["n"] for o in self.orders.values() if o["state"] == "open" and not o["paper"]]
            self.stop_now(who, "a drill: does the button work?")
            trading = [i for i in self.ideas.values() if self.stage(i).trades]
            got = "no idea was trading, so there was no order to try" if not trading else ""
            if trading:
                last = self.prices()
                bad = self.against(trading[0].name, next(iter(last)), "buy", 1, next(iter(last.values())), 0)
                if not any("stopped" in b for b in bad):
                    raise Broken("The desk was stopped and an order still went through. Do not use it, and find out why.")
                got = f"an order of {trading[0].name} was tried and refused"
            self.record.write(who, "drill", tried=got, taken_back=left)
            return f"The button works: {got}{f', and {len(left)} open orders were taken back' if left else ''}. The desk is stopped until somebody signs: python3 desk.py go"

    # ------------------------------------------------ the road
    def stage(self, idea):
        return self.page.stages[idea.stage]

    def idea(self, name):
        if name not in self.ideas:
            raise No(f"There is no idea {name!r}. There is: {', '.join(self.ideas) or 'none yet'}")
        return self.ideas[name]

    def idea_file(self, name):
        return os.path.join(self.folder, "ideas", f"{name}.md")

    def new_idea(self, who, name, words, why, other_side, give_up_at, rule="", settings=0, work=""):
        """writes an idea down. A new version of an old one begins from the beginning. work: where its rule was tried here at the desk. Then the rule is the one that was
        tried, and the desk counts the tries by itself. Without it: rule, and settings = how many were tried before this one looked best"""
        self.open_()
        agent = self.page.agent(who)
        if not agent or "ideas" not in agent.may:
            raise No(f"{who} does not have ideas here. The page says who may.")
        if not re.fullmatch(r"[a-z][a-z0-9-]{2,40}", name):
            raise No("The name of an idea has small letters and dashes, like falls-come-back.")
        if work:
            rule, settings = self.rule_of(work), len(self.tries_of(work))
        for what, text in (("words", words), ("why", why), ("other_side", other_side), ("rule", rule)):
            if len(str(text).split()) < 5:
                raise No(f"{what} is too short. {dict(words='What do you see? One or two sentences', why='Why does it pay? Somebody has to give you that money', other_side='Who is on the other side, and why do they do it?', rule='When exactly in, when exactly out? So that somebody else would do the same')[what]}.")
        if not settings and not any("tries" in self.ability(n.ability).words for s in self.page.stages for n in self.page.needs(s)):
            settings = 1                                                       # at this desk nobody tries rules on the past
        if not isinstance(settings, int) or settings < 1:
            raise No("settings is a whole number: how many settings did you try before you took this rule? 1 if you only had this one.")
        if not isinstance(give_up_at, (int, float)) or not 0 < give_up_at <= 50:
            raise No("give_up_at is a number up to 50: after losing so many percent of the money it got, the idea stops.")
        text = f"# {name}\n\n{words.strip()}\n\n**Why it pays.** {why.strip()}\n\n**Who is on the other side.** {other_side.strip()}\n\n**The rule.** {rule.strip()}\n\n**We give it up** after it lost {give_up_at:g}% of the money it got.\n"
        with self.record.alone():
            old = self.ideas.get(name)
            if old and self.stage(old).trades:
                raise No(f"{name} is trading, on {self.stage(old).name}. A new rule is a new idea: give it a name of its own, or take this one down first.")
            os.makedirs(os.path.join(self.folder, "ideas"), exist_ok=True)
            with open(self.idea_file(name), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            self.record.write(who, "idea", idea=name, words=words.strip(), give_up_at=give_up_at, settings=settings, tried=work, sha=sha(text))
        return f"{name} is written down. Next: " + "; ".join(self.missing(self.ideas[name]))

    # ------------------------------------------------ rules that a program can follow
    def tries_of(self, work):
        """every setting that was tried in this work. The work may be open: what somebody has seen has been tried"""
        w = self.work(work)
        path, was = os.path.join(w.folder, "tries.csv"), next((f["tries.csv"] for f in w.files.values() if "tries.csv" in f), "")
        if not was:
            return []
        if not os.path.isfile(path) or sha_file(path) != was:
            raise No(f"The list of tries in {work} was changed. Put it back.")
        return rows(path)

    def rule_of(self, work):
        """the rule that was chosen in this work, word for word"""
        w = self.work(work)
        if work not in self.works or w.state != "finished" or not any("the_rule.txt" in f for f in w.files.values()):
            raise No(f"{work} is not a finished try of a rule.")
        path = os.path.join(w.folder, "the_rule.txt")
        if not os.path.isfile(path) or sha_file(path) != next(f["the_rule.txt"] for f in w.files.values() if "the_rule.txt" in f):
            raise No(f"The rule in {work} was changed after it was tried.")
        with open(path, encoding="utf-8") as fh:
            return fh.read().strip()

    def tonight(self):
        """what the rules of the ideas that trade want tonight: [(idea, name, side, percent, why)]. The program that tried them on the past says it, so nobody has to count"""
        out = []
        for i in [i for i in self.ideas.values() if i.tried and self.stage(i).trades and not self.changed(i)]:
            on_the_way = {o["name"] for o, _ in self.coming(i.name, None, self.stage(i).trades == "on paper")}
            go, come = self.the_rule_wants(i)
            out += [(i.name, n, "close", 0, why) for n, why in go.items() if n not in on_the_way] + [(i.name, n, *what) for n, what in come.items() if n not in on_the_way]
        return out

    def the_rule_wants(self, i):
        """({name: why} of what has to go, {name: (side, percent, why)} of what may come) after the last close. It is counted once a day: until the next one nothing of it changes"""
        key = i.name, i.n, len(self.days)
        if key not in self.counted:
            engine = the_program(os.path.join(self.ability(self.works[i.tried]["ability"]).folder, "rule.py"))
            rule, stage, table = engine.Rule(self.rule_of(i.tried)), self.stage(i), self.table(engine)
            setting = rule.settings()[0]
            go, come = table.last(int(max([300, *(2 * x for x in setting if x < 2000)]))).tonight(rule, setting, self.held_since(i, stage.trades == "on paper"))
            most = (stage.money or next((s.money for s in self.page.stages if s.money), 1)) / rule.most
            self.counted = {k: v for k, v in self.counted.items() if k[2] == key[2]}
            self.counted[key] = go, {n: ("buy" if rule.side == "long" else "sell", int(most * 9990) / 10000, "the rule wants it tonight" + (f" ({how} times its usual day)" if how and rule.looks[0][0] == "times" else ""))
                                     for n, how in come}
        return self.counted[key]

    def table(self, engine):
        """all prices, as the program of the rules wants to see them. Only what is new since the last time is read"""
        size, happened = self.days[-1]["store_size"], self.happened()
        self.price_store()
        if happened:
            return engine.Table(events.adjusted(rows(self.price_file()), happened))
        if not self.seen or self.seen[0] is not engine or self.seen[1] > size:
            self.seen = engine, size, engine.Table(rows(self.price_file()))
        elif self.seen[1] < size:
            with open(self.price_file(), encoding="utf-8", newline="") as fh:
                head = [k.strip().lower() for k in fh.readline().split(",")]
                fh.seek(self.seen[1])
                self.seen[2].add(list(csv.DictReader(fh, head)))
            self.seen = engine, size, self.seen[2]
        return self.seen[2]

    def held_since(self, i, paper):
        """{name: (the day it was bought, at what price)} of what an idea holds, as prices stand today"""
        out, happened = {}, self.happened()
        fills = sorted((f for o in self.orders.values() if o["idea"] == i.name and o["paper"] == paper for f in o.get("fills", [])), key=lambda f: f["n"])
        have = {}
        for f in fills:
            name = self.orders[f["order"]]["name"]
            if not have.get(name):
                out[name] = f["day"], f["price"] * events.since(happened, name, f["day"])[0]
            have[name] = tidy(have.get(name, 0) + f["units"] * events.since(happened, name, f["day"])[1] * (1 if self.orders[f["order"]]["side"] == "buy" else -1))
        return {n: v for n, v in out.items() if self.held(i.name, n, "paper" if paper else "money")}

    def changed(self, i):
        path = self.idea_file(i.name)
        if not os.path.isfile(path) or sha_file(path) != i.sha:
            return f"The text of {i.name} was changed after it was written down"
        return ""

    def days_there(self, i):
        """so many trading days it has been on its stage. A day counts if the desk was there: two months of prices in one evening are one day"""
        return len({d["time"][:10] for d in self.days[i.day:]})

    def missing(self, i):
        """what this idea needs for the next stage and does not have yet"""
        if i.stage + 1 >= len(self.page.stages):
            return []
        to, out = self.page.stages[i.stage + 1], []
        here = self.days_there(i)
        if here < to.days:
            out.append(f"it has been on {self.stage(i).name} for {here} trading days, and it takes {to.days}")
        for need in self.page.needs(to):
            why = self.not_proven(i, need, i.n)
            if why:
                out.append(why)
        return out

    def proof_of(self, i, need, since):
        """(the newest proof of this need that counts, "") or (None, why there is none)"""
        why = f"{need.ability} has to be done" + (f" and say {need.verdict}" if need.verdict else "") + (f", with {' and '.join(need.ours)} from the desk" if need.ours else "")
        for p in reversed(i.proofs):
            if p["ability"] != need.ability or p["began"] < since or p["idea_sha"] != i.sha or set(need.ours) - set(p["ours"]):
                continue
            if i.who in p["by"]:
                why = f"{need.ability} was done by {i.who}, who had the idea. Somebody else has to do it"
                continue
            if need.verdict and p["verdict"] != need.verdict:
                return None, f"{need.ability} says {p['verdict'] or 'nothing'}, and it has to say {need.verdict}"
            try:
                if sha_file(self.work(p["work"]).finished()) == p["sha"]:
                    return p, ""
                why = f"the result of {p['work']} was changed"
            except Refused as e:
                why = str(e)
        return None, why

    def not_proven(self, i, need, since):
        """why this need is not met. Nothing: it is"""
        p, why = self.proof_of(i, need, since)
        if p and "trades" in need.ours and len(self.days) - p["day"] > FRESH:
            return f"{need.ability} was done {len(self.days) - p['day']} trading days ago. Do it again with what happened since"
        return why

    def proven_until(self, i):
        """the day (counted) on which this idea was last proven to belong where it is"""
        proofs = [self.proof_of(i, need, i.n)[0] for need in self.page.needs(self.stage(i))]
        return max(i.day, min(p["day"] for p in proofs)) if all(proofs) else i.day

    def days_left(self, i):
        """so many trading days until this idea has to be proven again. None: never"""
        again = self.stage(i).again if self.stage(i).trades else 0
        return again - (len(self.days) - self.proven_until(i)) if again else None

    def to_begin(self, who):
        """what nobody has begun yet and this agent could do for an idea: [(ability, idea, {what it needs: what to give})]. Not before the time on the stage is over, and
        nothing more for an idea that has had its no"""
        agent, out, today = self.page.agent(who), {}, len(self.days)
        for i in [i for i in self.ideas.values() if i.who != who and not self.changed(i)]:
            left, to = self.days_left(i), self.page.stages[i.stage + 1:i.stage + 2]
            needs = [(n, bool(self.not_proven(i, n, i.n))) for s in to if self.days_there(i) >= s.days for n in self.page.needs(s)]
            if left is not None and left <= SOON:                                # what it was proven with is still true, and getting old
                needs += [(n, not p or today - p["day"] > SOON) for n in self.page.needs(self.stage(i)) for p in [self.proof_of(i, n, i.n)[0]]]
            said = {p["ability"]: p for p in i.proofs if p["idea_sha"] == i.sha and p["began"] > i.n}
            if any(n.verdict and n.ability in said and said[n.ability]["verdict"] != n.verdict and ("trades" not in n.ours or today - said[n.ability]["day"] < FRESH) for n, _ in needs):
                continue
            for n, missing in needs:
                busy = any(e["ability"] == n.ability and e["idea"] == i.name and e["n"] > i.n and (w not in self.proven_works or today - self.dropped.get(w, -FRESH) < FRESH) for w, e in self.works.items())
                if missing and n.ability in agent.abilities and not busy:
                    given = self.would_give(i, n)
                    if given.get("facts") != "" or sum(m for _, m in needs) == 1:      # who argues against it wants to see the numbers first
                        out[n.ability, i.name] = given
        return [(a, i, g) for (a, i), g in out.items()]

    def would_give(self, i, need):
        """what this ability needs, as far as the desk knows it"""
        a, out = self.ability(need.ability), {}
        for k in [*a.given, *a.words]:
            p = next((p for p in reversed(i.proofs) if p["ability"] != need.ability and p["idea_sha"] == i.sha), None) if k == "facts" else None
            if k in need.ours or k in ("prices", "idea", "tries") or k == "trades" and i.tried:
                out[k] = US
            elif p:
                facts = os.path.join("runs", p["work"], "facts.csv")
                out[k] = facts if os.path.isfile(os.path.join(self.folder, facts)) else os.path.relpath(self.work(p["work"]).finished(), self.folder)
            else:
                out[k] = ""
        return out

    def look_out(self):
        """what nobody has to sign and somebody should know: what has to be proven again soon, and where more is held than there may be. The desk never sells because
        a paper is late or a price has risen: it lets nobody buy more, and says so every day"""
        out, limits = [], self.page.limits
        part = lambda v: 100 * abs(v) / self.money()                              # noqa: E731
        for i in self.ideas.values():
            s, left = self.stage(i), self.days_left(i)
            if left is not None and left <= SOON:
                out.append(f"{i.name} has to be proven again within {left:g} trading days, or it goes down to {self.page.stages[i.stage - 1].name}: {'; '.join(n.words for n in self.page.needs(s))}")
            has = sum(map(part, self.exposure("money", i.name).values())) if s.money else 0
            if has > 1.1 * s.money:
                out.append(f"{i.name} holds {has:.1f}% of the money, and on {s.name} it gets {s.money:g}%. It cannot buy more. Somebody has to decide: sell the rest, or prove that it belongs higher")
        whole = self.exposure("money")
        out += [f"the desk holds {part(v):.1f}% in {n}, and {limits.one_name:g}% is the limit for one name. It cannot buy more of it" for n, v in whole.items() if part(v) > 1.1 * limits.one_name]
        if sum(map(part, whole.values())) > 1.1 * limits.all_together:
            out.append(f"all together the desk holds {sum(map(part, whole.values())):.0f}% of the money, and {limits.all_together:g}% is the limit. It can only sell")
        return out

    def up(self, who, name):
        """asks the people whether an idea may go one stage up"""
        self.open_()
        with self.record.alone():
            i = self.idea(name)
            if self.page.agent(who) and "ideas" not in self.page.agent(who).may:
                raise No(f"{who} does not bring ideas up. The page says who may.")
            if self.stopped:
                raise No("The desk is stopped. Nothing goes up.")
            if self.changed(i):
                self.move_down(i, 0, US, self.changed(i))
                raise No(f"{self.changed(i)}. It is back at the beginning.")
            if i.stage + 1 >= len(self.page.stages):
                raise No(f"{name} is at the top already.")
            if any(q["kind"] == "up" and q["idea"] == name for q in self.open_questions()):
                raise No(f"Somebody has asked that already. It waits for the people: python3 desk.py todo")
            if len(self.days) - self.drilled > self.page.stop.drill_every:
                raise No(f"Nobody has tried the stop button for {len(self.days) - self.drilled} trading days. First: python3 desk.py drill")
            miss = self.missing(i)
            if miss:
                raise No(f"{name} cannot go up yet: " + "; ".join(miss) + ".")
            to = self.page.stages[i.stage + 1]
            boss = self.page.agent(i.who).boss if self.page.agent(i.who) else ""
            q = self.ask(who, "up", self.reasons(i, to), idea=name, to=to.name, boss=boss)
            return f"{name} may go up to {to.name}, if the people say yes. Question {q['n']}, it needs {self.still_needs(self.asks[q['n']])}."

    def reasons(self, i, to):
        """everything a person has to know before they sign that an idea goes up"""
        out = [f"{i.name} goes from {self.stage(i).name} to {to.name}. {to.means}" + (f" It gets up to {to.money:g}% of the money, {self.money() * to.money / 100:,.0f}." if to.money else ""), "", i.words, ""]
        for need in self.page.needs(to):
            p = next(p for p in reversed(i.proofs) if p["ability"] == need.ability and p["idea_sha"] == i.sha and i.who not in p["by"])
            out.append(f"{p['ability']}, done by {' and '.join(p['by']) or 'a program'}" + (f": {p['verdict']}" if p["verdict"] else "") + f"   (runs/{p['work']})")
            out += [f"   - {w}" for w in p["words"]]
            out += [f"   - said before, in {b['work']}: {w}" for b in i.proofs if b is not p and b["ability"] == p["ability"] and b["idea_sha"] == i.sha for w in b["words"] if w.startswith("strong: ") and w not in p["words"]]
        out += ["", f"It gives up after losing {i.give_up_at:g}% of its money."] if to.money else []
        return "\n".join(out)

    def down(self, who, name, to=None, why=""):
        """down is free, for everybody, at once"""
        with self.record.alone():
            i = self.idea(name)
            names = [s.name for s in self.page.stages]
            if to and to not in names:
                raise No(f"There is no stage {to!r}. There is: {', '.join(names)}")
            k = names.index(to) if to else max(i.stage - 1, 0)
            if k >= i.stage:
                raise No(f"{name} is on {self.stage(i).name}. Down from there is: {', '.join(names[:i.stage]) or 'nowhere'}.")
            self.move_down(i, k, who, why)
            self.write_out()
            return f"{name} is on {names[k]} now."

    def move_down(self, i, k, who, why):
        old = self.stage(i)
        for q in self.open_questions():
            if q["kind"] == "up" and q["idea"] == i.name:
                self.record.write(US, "no", to=q["n"], why=f"{i.name} went down")
        self.take_back(i, f"{i.name} went down")
        if k < i.stage:
            self.record.write(who, "moves", idea=i.name, to=self.page.stages[k].name, why=why)
        if self.stage(i).trades != old.trades:
            self.close_all(i, old, f"{i.name} went down: {why}")

    def take_back(self, i, why):
        """the orders of an idea that are still out, or wait for a signature"""
        for q in self.open_questions():
            if q["kind"] == "order" and self.orders[q["order"]]["idea"] == i.name:
                self.record.write(US, "no", to=q["n"], why=why)
        for o in [o for o in self.orders.values() if o["idea"] == i.name and o["state"] == "open"]:
            self.record.write(US, "expired", order=o["n"], why=why)

    def close_all(self, i, stage, why):
        """what an idea still holds from a stage where it is no more"""
        kind = {"with money": "money", "on paper": "paper"}.get(stage.trades)
        for (idea, name, k), units in list(self.units.items()):
            if idea == i.name and units and k == kind:
                self.give(US, i.name, name, "sell" if units > 0 else "buy", abs(units), self.prices()[name], kind == "paper", why)

    # ------------------------------------------------ the work of the abilities
    def work(self, name):
        if os.path.basename(name) != name or not os.path.isdir(os.path.join(self.folder, "runs", name)):
            raise No(f"There is no work {name!r}.")
        return Work(os.path.join(self.folder, "runs", name))

    def ability(self, name):
        for place in (os.path.join(self.folder, "abilities"), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "abilities", "ready")):
            if os.path.isfile(os.path.join(place, name, "ability.toml")):
                return Ability(os.path.join(place, name))
        raise No(f"There is no ability {name!r}.")

    def begin(self, who, ability, given, idea=""):
        """an agent begins a piece of work. What the desk knows better it puts in itself: given = {"trades": "desk"}"""
        self.open_()
        agent = self.page.agent(who)
        if not agent or ability not in agent.abilities:
            raise No(f"{who} does not do {ability}. The page says who does what.")
        a = self.ability(ability)
        if a.fingerprint() != self.behind.get(f"the ability {ability}"):
            raise No(f"{ability} is not as it was when people signed the page. Somebody changed it, its settings perhaps. If that was on purpose: python3 desk.py page")
        i = self.idea(idea) if idea else None
        given, ours = dict(given), {}
        if i and "tries" in a.words:
            given["tries"] = "desk"                                            # nobody counts their own tries
            if i.tried and "trades" in a.given:
                self.rule_of(i.tried)
                given["trades"] = self.work(i.tried).finished()                # and what is tested is what was tried
        live = given.get("trades") == "desk"
        if i and live:
            self.not_too_often(i, ability)
        with self.record.alone():
            for k, v in given.items():
                if v == "desk" and (k in a.given or k in a.words):
                    given[k] = self.tries(i, live) if k == "tries" else self.from_desk(k, i)
                    ours[k] = sha_file(given[k]) if k in a.given else given[k]
            w = Work.begin(a, given, who, os.path.join(self.folder, "runs"))
            files = {k: w.lines[0]["files"][f] for k, f in w.lines[0]["given"].items()}
            self.record.write(who, "begins", work=os.path.basename(w.folder), ability=ability, idea=idea, idea_sha=i.sha if i else "", files=files, ours=ours)
        w.next()
        self.look_at(os.path.basename(w.folder))
        return w

    def not_too_often(self, i, ability):
        """a test on the trades of the desk itself is not repeated until luck says yes. Who sees a no coming and leaves the test, or drops it, has had a no"""
        last = next((e["work"] for e in reversed(self.works.values()) if e["ability"] == ability and e["idea"] == i.name and e["n"] > i.n and "trades" in e["ours"]), None)
        if not last:
            return
        if last not in self.proven_works:
            raise No(f"{last} is not finished. Finish that one: whoever begins again and again gets a yes by luck")
        p = next((p for p in i.proofs if p["work"] == last), None)
        ago = len(self.days) - (p["day"] if p else self.dropped[last])
        if (not p or p["verdict"] == "no") and ago < FRESH:
            raise No(f"{ability} {'said no to' if p else 'was dropped for'} {i.name} {ago} trading days ago. It can be done again after {FRESH}: whoever asks every day gets a yes by luck")

    def tries(self, i, live):
        """how often luck had a chance. For a test in the past: every setting of every rule that was ever tried here, written down or not, and what people say they
        tried elsewhere, once more for each other list of trades. For trades of the desk itself: every idea that ever came to this stage"""
        lines = self.record.lines
        if live:
            return str(sum(e["what"] == "moves" and e["to"] == self.stage(i).name and "question" in e for e in lines))
        lists = {}
        for e in self.works.values():
            if "tries" in e["ours"] and "trades" in e["files"] and "trades" not in e["ours"]:
                lists.setdefault(e["idea_sha"], set()).add(e["files"]["trades"])
        here = sum(len(self.tries_of(w)) for w in self.works)
        return str(here + sum(e["settings"] * max(1, len(lists.get(e["sha"], ()))) for e in {e["sha"]: e for e in lines if e["what"] == "idea" and not e["tried"]}.values()))

    def from_desk(self, what, i):
        """a file that the desk makes itself"""
        os.makedirs(os.path.join(self.folder, "data", "made"), exist_ok=True)
        path = os.path.join(self.folder, "data", "made", what + ".csv")
        if what == "prices":
            self.price_store()
            return self.prices_for_tests()
        if what == "idea" and i:
            return self.idea_file(i.name)
        if what == "promise" and i:
            return self.promise(i)
        if what == "trades" and i:
            rows, head = self.trades_of(i), ("name", "side", "known", "in", "out", "price_in", "price_out", "cost")
            if not rows:
                raise No(f"{i.name} has not finished a trade since it came to {self.stage(i).name}.")
        elif what == "book":
            money = self.money()
            head, rows = ("name", "weight"), [(n, f"{100 * v / money:.2f}") for n, v in sorted(self.exposure("money").items()) if v]
        else:
            raise No(f"The desk does not make {what!r}. It makes: prices, tries, book, and for an idea: idea, trades (the ones it made here) and promise (the ones of the test that it came up with).")
        with open(path, "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(head)
            w.writerows(rows)
        return path

    def promise(self, i):
        """the trades of the test with which this idea convinced everybody. Exactly those, from the work in which they were counted again"""
        for p in reversed(i.proofs):
            e = self.works[p["work"]]
            if p["idea_sha"] == i.sha and p["verdict"] == "yes" and "trades" in e["files"] and "trades" not in p["ours"] and i.who not in p["by"]:
                path = os.path.join(self.folder, "runs", p["work"], self.work(p["work"]).lines[0]["given"]["trades"])
                if not os.path.isfile(path) or sha_file(path) != e["files"]["trades"]:
                    raise No(f"The trades of the test in {p['work']} were changed after they were counted.")
                happened, then, trades = self.happened(), self.days[p["day"] - 1]["day"] if p["day"] else "", rows(path)
                if any(events.since(happened, t["name"], then)[0] != 1 for t in trades):               # split since then: its old prices have to stand beside those of today
                    for t in trades:
                        t.update({k: f"{float(t[k]) * events.since(happened, t['name'], then)[0]:.10g}" for k in ("price_in", "price_out")})
                    path = os.path.join(self.folder, "data", "made", "promise.csv")
                    write(path, list(trades[0]), [list(t.values()) for t in trades])
                return path
        raise No(f"There is no test of {i.name} that somebody else has counted again.")

    def look_at(self, name):
        """a piece of work went on: is it finished, or does it wait for a person?"""
        if name in self.proven_works or name not in self.works:
            return
        w, e = self.work(name), self.works[name]
        with self.record.alone():
            if name in self.proven_works:
                return
            if w.state == "finished":
                path = w.finished()
                verdict, words = in_words(path)
                by = sorted({x["who"] for x in w.lines if x["what"] == "right" and x["by"] in ("agent", "another agent")})
                self.record.write(US, "proof", work=name, ability=e["ability"], idea=e["idea"], idea_sha=e["idea_sha"], began=e["n"], day=len(self.days), by=by, ours=list(e["ours"]), sha=sha_file(path),
                                  verdict=verdict, words=words)
            elif w.state == "stopped":
                for q in self.open_questions():
                    if q["kind"] in ("step", "stuck") and q["work"] == name:
                        self.record.write(US, "no", to=q["n"], why=f"{w.lines[-1]['who']} dropped it")
                self.record.write(US, "ended", work=name, why=w.lines[-1].get("why") or "a person stopped it")
            elif w.state == "asks" or w.step and w.step.by == "person":
                if not any(q["kind"] in ("step", "stuck") and q["work"] == name for q in self.open_questions()):
                    self.ask(e["who"], "stuck" if w.state == "asks" else "step", w.words().split("\n\nThe person ")[0], work=name)

    # ------------------------------------------------ the rest stands in money.py
    def open_(self):
        if not self.page:
            raise No("The desk is not open yet: its page is not signed. python3 desk.py page")


@functools.lru_cache(None)
def the_program(path):
    """a program of an ability, to ask it something directly"""
    spec = importlib.util.spec_from_file_location("the_rules", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def in_words(path):
    """(the verdict, the lines a person should see) of the result of an ability. A table with a row that begins with verdict has one"""
    if not path.endswith(".csv"):
        return "", []
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = [r for r in csv.reader(fh) if r]
    verdict = next((r[1].strip().lower() for r in rows if r[0].strip().lower() == "verdict" and len(r) > 1), "")
    head = [c.strip().lower() for c in rows[0]] if rows else []
    if "weight" in head and "reason" in head:                                   # reasons against it: the strong ones
        return verdict, [f"{r[head.index('weight')]}: {r[head.index('reason')]}" for r in rows[1:]][:4]
    return verdict, [": ".join(r[:3]) if len(r) < 3 else f"{r[0]} {r[1]}. {r[2]}" for r in rows[1:]][:8]
