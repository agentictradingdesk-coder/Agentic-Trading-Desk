#!/usr/bin/env python3
"""Rounds at the umbrella stalls that play by themselves: doc tries, archie writes the sentences, the owner has the key to the drawer.

usage: python3 starter/examples/what_sells/play.py <the project> rounds [<how many>]      goes on where the book stands; twelve rounds are enough
       python3 starter/examples/what_sells/play.py <the project> fresh [<how many>]       the same doc without the page: every round is its first
       python3 starter/examples/what_sells/play.py <the project> truth                    what was planted, beside what the book says now
       python3 starter/examples/what_sells/play.py towns [<how many>]                     the whole story in other towns, with other dice
why: book chapters 12, 18 and 41. No AI plays here: each helper is a few lines that follow the page as it is written, so what comes out shows what the
program does with many tries, and nothing about how well your agents read. All numbers go through the kit's own program (tools/known.py).
"""
import concurrent.futures
import contextlib
import datetime
import importlib.util
import io
import os
import random
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.realpath(__file__))
KIT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "kit")
SENTENCES = {"early_rain": "When the rain begins between seven and nine, more umbrellas are sold",
             "match_day": "When there is a match in the town, more umbrellas are sold",
             "payday": "In the days when wages are paid, more umbrellas are sold",
             "weekend": "On Saturdays and Sundays more umbrellas are sold",
             "cold": "On cold days more umbrellas are sold",
             "dry_yesterday": "On a wet day after a dry one, more umbrellas are sold"}
TRUTH = {"early_rain": "true at the station and at the market, more so from 3 mm on", "match_day": "nothing at all", "payday": "true until June, and over since",
         "weekend": "the opposite, at the station", "cold": "nothing at all", "dry_yesterday": "true, but one umbrella a day"}
STALLS = ("station", "market", "beach")
LIMIT = "choose the limit by looking"
FIRST = datetime.datetime(2026, 7, 1, 9)


def load(home, name):
    spec = importlib.util.spec_from_file_location(os.path.basename(name)[:-3], os.path.join(home, name))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Stall:
    """One project, its two programs, and a clock that goes on by a day with every round."""

    def __init__(self, home, quiet=False):
        self.home, self.quiet = os.path.realpath(home), quiet
        self.known, self.look = load(self.home, "tools/known.py"), load(self.home, "stall/look.py")

    def book(self):
        return self.known.story(self.known.rows())

    def say(self, who, *words, day=0):
        """Give a line to the program, and hand back what it said."""
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            self.known.main([*words, "--by", who, "--now", (FIRST + datetime.timedelta(days=day)).strftime("%Y-%m-%dT%H:%M:%SZ")])
        return said.getvalue().strip().splitlines()

    def tell(self, who, text):
        if not self.quiet:
            print(f"  {who:<8}{text}")

    def measure(self, n, step, idea, stall, about="", page="yes"):
        """doc measures: the program's own words go into a file, and the number into the book."""
        name = os.path.join("stall", "results", f"R{n}_{step}_{idea}_{stall}{'' if page == 'yes' else '_fresh'}.txt")
        os.makedirs(os.path.join(self.home, "stall", "results"), exist_ok=True)
        with open(os.path.join(self.home, name), "w", encoding="utf-8") as fh, contextlib.redirect_stdout(fh):
            self.look.look(step, idea, stall)
        with open(os.path.join(self.home, name), encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        words = ["measured", f"step={step}", f"round={'R' if page == 'yes' else 'X'}{n}", f"kind={stall}", f"idea={idea}", f"from={name}", f"page={page}", *lines[-1].split()]
        words += [f"version={lines[0].partition(': ')[2]}"] if step == "tuned" else []
        said = self.say("doc", *words, *([f"about={about}"] if about else []), day=n)
        self.tell("doc", said[0] if step != "shuffled" else said[0].split(" cases.")[0] + " cases: so much is found where nothing is")
        for line in said[1:]:
            self.tell("", line)
        return said[0].split()[0]

    def done(self, page):
        return len({m["round"] for m in self.book().m.values() if m["page"] == page})


def about(k, idea):
    """The sentence that stands on this idea, or None."""
    return next((f for f in k.findings.values() if any(k.m[x]["idea"] == idea for x in f["on"])), None)


def next_try(stall, k):
    """What the page tells an honest reader to do: first finish what is on the way, then a guess that has not been looked at often enough, then something new."""
    for wanted in ("supported", "guess"):
        for idea in SENTENCES:
            f = about(k, idea)
            if f and stall.known.state(f, k)[0] == wanted and not stall.known.state(f, k)[1].endswith("drawer"):
                left = [s for s in STALLS if s not in {k.m[x]["kind"] for x in f["on"]}]
                if left:
                    return idea, left[0], f
    new = [i for i in SENTENCES if not about(k, i)]
    return (new[0], STALLS[0], None) if new else (None, None, None)


def one_round(stall, n):
    """doc reads the page and tries, archie writes the sentence, and the owner opens the drawer when it is time. False when there is nothing left to do."""
    idea, where, f = next_try(stall, stall.book())
    if not idea:
        return False
    stall.quiet or print(f"round {n}: {idea} at the {where}" + (f", because {f['id']} is only {stall.known.A[stall.known.state(f, stall.book())[0]]}" if f else ", something new"))
    first = stall.measure(n, "first", idea, where, about=f["id"] if f else "")
    if not f:
        stall.tell("archie", f"\"{SENTENCES[idea]}\"")
        stall.tell("", stall.say("archie", "finding", SENTENCES[idea], "--on", first, "--next", "the same at the next stall", day=n)[-1])
    name = about(stall.book(), idea)["id"]
    if idea in stall.look.LIMITS and where == STALLS[0]:
        stall.measure(n, "shuffled", idea, where)
        tuned = stall.measure(n, "tuned", idea, where, about=name)
        stall.tell("archie", stall.say("archie", "change", LIMIT, "--before", first, "--after", tuned, day=n)[-1])
    k = stall.book()
    f = k.findings[name]
    if stall.known.state(f, k)[1].endswith("drawer"):
        word = io.StringIO()
        with contextlib.redirect_stdout(word):
            stall.look.drawer(idea, [k.m[x]["kind"] for x in f["on"] if stall.known.says(k.m[x], k)[0] == "for" and k.m[x]["step"] == "first"])
        said = stall.say("owner", "drawer", name, word.getvalue().strip(), day=n)
        stall.tell("owner", f"opens the drawer: {word.getvalue().strip()}")
        stall.tell("", said[-1])
    return True


def rounds(stall, how_many):
    begin = stall.done("yes")
    for n in range(begin + 1, begin + how_many + 1):
        if not one_round(stall, n):
            stall.quiet or print("nothing is left to try: every idea is confirmed or refuted, or has been to all three stalls")
            return


def fresh(stall, how_many):
    """The same doc every evening, and nobody tells it what was tried before."""
    dice, begin = random.Random(3), stall.done("no")
    for n in range(begin + 1, begin + how_many + 1):
        idea, where = dice.choice(list(SENTENCES)), dice.choice(STALLS)
        stall.quiet or print(f"round {n} without the page: {idea} at the {where}")
        stall.measure(n, "first", idea, where, page="no")


def truth(stall):
    k = stall.book()
    print(f"{'':<15}{'planted in this town':<62}what the book says")
    for idea, words in TRUTH.items():
        f = about(k, idea)
        print(f"{idea:<15}{words:<62}{f['id'] + ' ' + stall.known.state(f, k)[0] if f else 'not tried yet'}")


def one_town(town):
    """The whole story in one town: {an idea: (what the book says in the end, did a single number ever look true?)}"""
    home = tempfile.mkdtemp(prefix="what_sells_")
    try:
        shutil.copytree(os.path.join(HERE, "stall", "stall"), os.path.join(home, "stall"))
        for source, there in ((os.path.join(KIT, "tools", "known.py"), "tools/known.py"), (os.path.join(HERE, "stall", "KNOWN.toml"), "docs/KNOWN.toml")):
            os.makedirs(os.path.join(home, os.path.dirname(there)))
            shutil.copy(source, os.path.join(home, there))
        with open(os.path.join(home, "stall", "TOWN.txt"), "w", encoding="utf-8") as fh:
            fh.write(f"town {town}\n")
        stall = Stall(home, quiet=True)
        rounds(stall, 18)
        k = stall.book()
        stands = {idea: about(k, idea) for idea in SENTENCES}
        return {idea: (stall.known.state(f, k)[0], any(stall.known.says(k.m[x], k)[0] == "for" for x in f["on"])) for idea, f in stands.items()}
    finally:
        shutil.rmtree(home)


def towns(how_many):
    """The same story with other dice: how often is the truth found, and how often luck taken for it?"""
    with concurrent.futures.ProcessPoolExecutor() as helpers:
        said = list(helpers.map(one_town, range(1, how_many + 1)))
    print(f"{f'{how_many} towns':<15}{'planted in each of them':<62}looked true once   confirmed  refuted  still open")
    for idea, words in TRUTH.items():
        names = [x[idea][0] for x in said]
        print(f"{idea:<15}{words:<62}{sum(x[idea][1] for x in said):>16}{names.count('confirmed'):>12}{names.count('refuted'):>9}{names.count('supported') + names.count('guess'):>12}")


def main(a):
    number = int(a[-1]) if a and a[-1].isdigit() else 0
    a = a[:-1] if number else a
    if a == ["towns"]:
        towns(number or 50)
    elif len(a) == 2 and a[1] in ("rounds", "fresh"):
        (rounds if a[1] == "rounds" else fresh)(Stall(a[0]), number or 12)
    elif len(a) == 2 and a[1] == "truth":
        truth(Stall(a[0]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
