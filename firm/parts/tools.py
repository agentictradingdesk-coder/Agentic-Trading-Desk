"""What an agent can do at the desk: its tools, over the same door as the abilities (keeper/door.py). Each agent only gets the tools for what the page allows it.

Behind this door there is no file system, no terminal and no key. An agent reads, writes what its step has to leave, asks, and stops the desk if something is odd.
"""
import os
import re

from keeper import sentences
from keeper.door import PART, Door, abilities_tools, inside, with_work
from keeper.settings import NotRight
from keeper.work import Refused, Work

from .money import rows
from .record import Broken


class Shop:
    """the desk, as the tools of the abilities want to see it"""
    Refused, NotRight, Work, sentences = Refused, NotRight, Work, sentences

    def __init__(self, desk):
        self.desk = desk

    def work(self, name):
        return self.desk.work(name)

    def runs(self):
        return os.path.join(self.desk.folder, "runs")


def tools_of(desk, who):
    """[(name, what it does, arguments, which must be there, the function, only reads?)] for one agent"""
    agent = desk.page.agent(who) if desk.page else None
    if not agent:
        raise Refused(f"There is no agent {who!r} on the signed page.")
    desks_of_all, mine = os.path.join(desk.folder, "work"), os.path.join(desk.folder, "work", who)

    def for_agents(words):
        """what a person has to do is not for an agent: it hears that somebody was asked"""
        first = words.split("\n\nThe person ")[0]
        return words if first == words else first + "\n\nThe people were asked, and it is their turn. You do nothing more in this work."

    def fresh(run):
        def go(**k):
            try:
                desk.record.read()                                               # what the others did in the meantime
                return run(**k)
            except Broken as e:
                raise Refused(f"THE DESK DOES NOT WORK ANY MORE. {e} Do nothing, and tell a person.") from None
        return go

    def my_job():
        a, out = desk.page.agent(who), []
        path = os.path.join(desk.folder, "agents", f"{who}.md")
        if f"the job page of {who}" in desk.not_as_signed():
            raise Refused(f"What you are told to do was changed, and nobody signed that. Do nothing today, and tell {a.boss}.")
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fh:
                out.append(fh.read().strip())
        out.append(f"You are {who}. {a.does} {a.boss} answers for what you do.")
        if desk.stopped:
            out.append(f"THE DESK IS STOPPED ({desk.stopped['why']}). No orders, nothing goes up. Everything else goes on.")
        if a.abilities:
            out.append("Your abilities:\n" + "\n".join(f"- {x.name}: {x.does}\n  begin it with\n" + "\n".join(f"     {k}: {v}" for k, v in {**x.given, **x.words}.items()) for x in map(desk.ability, a.abilities)))
        turn = []
        for name in desk.works:
            if name not in desk.proven_works:
                w = desk.work(name)
                if w.state == "open" and w.step and (w.step.by == "agent" and desk.works[name]["who"] == who or w.step.by == "another agent" and who not in w.agents and desk.works[name]["ability"] in a.abilities):
                    turn.append(f"- {name}: {w.step.name}" + (f", for {desk.works[name]['idea']}" if desk.works[name]["idea"] else ""))
        out.append("It is your turn in:\n" + "\n".join(turn) if turn else "No open work waits for you.")
        new = [f"- {ability} for {idea}, with " + ", ".join(f"{k} = {v or '...'}" for k, v in given.items()) for ability, idea, given in desk.to_begin(who)]
        up = [f"- {i.name}, to {desk.page.stages[i.stage + 1].name}" for i in desk.ideas.values() if "ideas" in a.may and i.stage + 1 < len(desk.page.stages) and not desk.missing(i) and not desk.changed(i)
              and not any(q["kind"] == "up" and q["idea"] == i.name for q in desk.open_questions())]
        out += ["Nobody has begun this yet, and you can (begin):\n" + "\n".join(new)] if new else []
        out += ["Nothing is missing any more, ask the people (up):\n" + "\n".join(up)] if up and not desk.stopped else []
        return "\n\n".join(out)

    def ideas():
        out = []
        for i in desk.ideas.values():
            s = desk.stage(i)
            out.append(f"{i.name} is on {s.name}, for {len(desk.days) - i.day} trading days. {i.words}" + (f"\n   its rule was tried in {i.tried}" if i.tried else "")
                       + (f"\n   has to be proven again within {desk.days_left(i):g} trading days, or it goes down: {'; '.join(n.words for n in desk.page.needs(s))}" if s.again and s.trades else "")
                       + "".join(f"\n   {p['ability']} said {p['verdict'] or 'what it found'}, in {p['work']}" for p in i.proofs[-3:]) + "\n   to go up: " + ("; ".join(desk.missing(i)) or ("nothing is missing, ask with up" if s is not desk.page.stages[-1] else "it is at the top")))
        return "\n".join(out) or "There is no idea yet."

    def book():
        o, m = desk.page.orders, desk.page.limits
        out = [f"The desk works with {desk.money():,.0f}. The last prices are of {desk.days[-1]['day']}." if desk.days else "There are no prices yet."]
        for i in desk.ideas.values():
            s = desk.stage(i)
            if s.trades:
                kind = "paper" if s.trades == "on paper" else "money"
                have = ", ".join(f"{u} {n}" for (x, n, k), u in desk.units.items() if x == i.name and k == kind and u) or "nothing"
                out.append(f"{i.name}, {s.trades}: holds {have}. Made {desk.made(i.name, kind):+,.0f}")
        out += [f"Order {o['n']}: {o['side']} {o['units']} {o['name']} for {o['idea']}, {dict(open='goes out', asks='waits for a signature')[o['state']]}" for o in desk.orders.values() if o["state"] in ("open", "asks")]
        return "\n".join(out + [f"Limits: one order {o.biggest:g}%, one name {m.one_name:g}%, {o.a_day:g} orders a day, an order over {o.sign_over:g}% needs a signature."])

    def tonight():
        lines = [",".join((i, n, side, f"{percent:g}", f'"{why}"')) for i, n, side, percent, why in desk.tonight()]
        return "idea,name,side,percent,why\n" + "\n".join(lines) if lines else "The rules want nothing tonight."

    def look(file, start=0):
        path = inside(os.path.join(desk.folder, file), [os.path.join(desk.folder, "data"), os.path.join(desk.folder, "ideas"), desks_of_all], Refused)
        if os.path.isdir(path):
            return "\n".join(sorted(os.listdir(path)))
        if not os.path.isfile(path):
            raise Refused(f"There is no {file}.")
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        return text[start:start + PART] + (f"\n\n[there is more: go on with start = {start + PART}, it has {len(text)} characters]" if start + PART < len(text) else "")

    def keep(file, text):
        if not re.fullmatch(r"[A-Za-z0-9][\w-]*(\.\w+)+", file):
            raise Refused(f"{file!r} cannot be the name of a file. A plain name with an ending, like trades.csv")
        os.makedirs(mine, exist_ok=True)
        with open(os.path.join(mine, file), "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        return f"Kept as work/{who}/{file}"

    def begin(ability, given, idea=""):
        a = desk.ability(ability)
        places = [os.path.join(desk.folder, "data"), os.path.join(desk.folder, "ideas"), os.path.join(desk.folder, "runs"), desks_of_all]
        given = {k: inside(os.path.join(desk.folder, v), places, Refused) if k in a.given and v != "desk" else v for k, v in given.items()}
        w = desk.begin(who, ability, given, idea)
        w.door = True
        return for_agents(w.words())

    def done(work_):
        w = desk.work(work_)
        w.door = True
        said = w.done(who)
        desk.look_at(work_)
        verdict = next((e["verdict"] for e in reversed(desk.record.lines[-3:]) if e["what"] == "proof" and e["work"] == work_), "")
        return for_agents(said) + (f"\nIts verdict: {verdict}" if verdict else "")

    def drop(work_, why):
        said = desk.work(work_).drop(who, why)
        desk.look_at(work_)
        return said

    def note(text):
        with desk.record.alone():
            desk.record.write(who, "note", text=text)
        return "Noted."
    def mine_to_do(run):
        """a step belongs to an agent for whom the page allows this ability, also when it is only the second pair of eyes"""
        def go(**k):
            ability = desk.work(k["work"]).ability.name
            if ability not in agent.abilities:
                raise Refused(f"{who} does not do {ability}. The page says who does what.")
            return run(**k)
        return go
    text, idea = ("text", ""), ("text", "the name of the idea")
    work = [(n, does, args, must, mine_to_do(run) if n == "write" else run, reads) for n, does, args, must, run, reads in with_work(abilities_tools(who, Shop(desk))) if n in ("next", "read", "write")]
    out = [("my_job", "Who you are here, what you may do, and what waits for you. Call this first.", {}, [], my_job, True),
           ("ideas", "Every idea, where it stands, and what it needs to go up.", {}, [], ideas, True),
           ("book", "What the desk holds, what it made, which orders are out, and the limits.", {}, [], book, True),
           ("look", "Reads a file: data/..., ideas/..., or what you and the others kept: work/" + who + "/...", {"file": ("text", "like data/prices.csv"), "start": ("number", "from this character on")}, ["file"], look, True),
           ("keep", "Keeps a file of your own, for example the trades of a test.", {"file": ("text", "a plain name, like trades.csv"), "text": ("text", "everything that stands in it")}, ["file", "text"], keep, False)]
    if agent.abilities:
        out += [("begin", "Begins a piece of work with one of your abilities. For a file or a number that the desk knows better, give \"desk\": trades, prices, book, idea.",
                 {"ability": ("text", "one of yours"), "given": ("names", "what it needs: {\"trades\": \"work/" + who + "/trades.csv\", \"prices\": \"desk\"}"), "idea": ("text", "if it is about an idea: its name")},
                 ["ability", "given"], begin, False)]
        out += work + [("done", "Your step is done. The keeper looks at it and says what is not right, or what comes next.", {"work": ("text", "the name of the work")}, ["work"],
                        mine_to_do(lambda work: done(work)), False),
                       ("drop", "Ends a work that you began with the wrong files, or that makes no sense any more. Nothing of it may be used.", {"work": ("text", "the name of the work"), "why": text}, ["work", "why"],
                        lambda work, why: drop(work, why), False)]
    if "ideas" in agent.may:
        out += [("idea", "Writes a new idea down.", {"name": ("text", "short, like falls-come-back"), "words": ("text", "what you see"), "why": ("text", "why it pays: who gives you this money, and why would they go on?"),
                                                     "other_side": ("text", "who is on the other side of the trade"),
                                                     "give_up_at": ("amount", "after losing so many percent of the money it got, it stops"),
                                                     "work": ("text", "where you tried its rule here, like try-a-rule-3. The rule and the number of tries come from there"),
                                                     "rule": ("text", "only without work: when exactly in, when exactly out"),
                                                     "settings": ("number", "only without work: how many settings you tried before this one looked best")},
                 ["name", "words", "why", "other_side", "give_up_at"], lambda **k: desk.new_idea(who, **k), False),
                ("up", "Asks the people whether an idea may go one stage up.", {"idea": idea}, ["idea"], lambda idea: desk.up(who, idea), False)]
    if "orders" in agent.may:
        out += [("tonight", "What the rules of your ideas want tonight, counted by a program: first what has to go, then what comes.", {}, [], tonight, True),
                ("order", "Wants to buy or sell for an idea. The desk says no if a limit is in the way, or asks a person.",
                 {"idea": idea, "name": ("text", "what to buy or sell"), "side": ("text", "buy, sell, or close for all that is held of it"), "percent": ("amount", "how much, in percent of all the money, like 0.5"),
                  "limit": ("amount", "not worse than this price. Without it: the last price, and a little more"), "why": ("text", "which part of the rule says so")}, ["idea", "name", "side", "why"],
                 lambda idea, name, side, why, percent=0, limit=None: desk.order(who, idea, name, side, percent, limit, why), False)]
    out += [("down", "Takes an idea down. Everybody may, at once. When in doubt, do it.", {"idea": idea, "why": text, "to": ("text", "the stage, or nothing for one down")}, ["idea", "why"],
             lambda idea, why, to="": desk.down(who, idea, to or None, why), False),
            ("stop", "STOPS THE WHOLE DESK. Everybody may, at once. Only a person starts it again.", {"why": ("text", "what you saw")}, ["why"], lambda why: desk.stop(who, why), False),
            ("note", "Writes something into the record, for your boss.", {"text": text}, ["text"], note, False)]
    return [(n, does, args, must, fresh(run), reads) for n, does, args, must, run, reads in out]


def a_number(text, what):
    try:
        return float(str(text).replace("%", "").replace(",", ""))
    except ValueError:
        raise Refused(f"{what} is {text!r}, not a number") from None


HOW = ("You work at a desk that handles money. Call my_job first: it says who you are, what you may do and what waits for you. You think, programs check, people sign. "
       "If something is refused, the answer says why: repair the work, do not look for a way around it. If something is odd, call stop.")


def serve(desk, who):
    Door(f"desk-{who}", "1.0.0", HOW, tools_of(desk, who), (Refused, NotRight)).open()


def orders_from(desk, who, path):
    """a program hands in many orders at once: a table with idea, name, side, percent, limit, why"""
    out = []
    for r in rows(path):
        try:
            out.append(desk.order(who, r["idea"], r["name"], r["side"], a_number(r.get("percent") or "0", "percent"), a_number(r["limit"], "limit") if r.get("limit") else None, r.get("why", "")))
        except Refused as e:
            out.append(f"NO. {e}")
    return "\n".join(out)
