#!/usr/bin/env python3
"""Tries to get past the keeper, in every way that somebody in a hurry would think of."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from keeper import pages, tries  # noqa: E402
from keeper.settings import Ability, NotRight  # noqa: E402
from keeper.work import Refused, Work, is_ready  # noqa: E402

PAGE = '''
name = "look"
does = "x"
use_when = "x"
result = "end.txt"
[given]
data = "a file"
[words]
day = "a day"
[set]
n = 2
[keeper]
tries = 2
then_ask = "Ann"
minutes = 0.05
[[step]]
name = "count"
by = "program"
run = "python3 {here}/p.py count {data}"
leaves = "facts.csv"
[[step]]
name = "write"
by = "agent"
ask = "Write page.md for {day}"
leaves = "page.md"
right_if = "every number in page.md stands in facts.csv"
[[step]]
name = "read"
by = "another agent"
ask = "Read page.md"
sees = "page.md"
leaves = "read.csv"
right_if = "read.csv has {n} rows"
[[step]]
name = "sign"
by = "person"
ask = "May it go out?"
[[step]]
name = "end"
by = "program"
run = "python3 {here}/p.py end page.md"
leaves = "end.txt"
'''
PROGRAM = '''
import sys, time
what, file = sys.argv[1:]
text = open(file).read()
if what == "count":
    if "crash" in text: sys.exit("no way")
    if "slow" in text: time.sleep(30)
    if "meddle" in text: open(file, "a").write("more")
    open("facts.csv", "w").write("what,n\\nrows,%d\\n" % len(text.split()))
else:
    open("end.txt", "w").write(text.upper())
'''
CASES = '''
[[case]]
name = "good"
given = { data = "data.txt", day = "Monday" }
does = { write = "page.md", read = "read.csv" }
ends = "right"
[[case]]
name = "wrong number"
like = "good"
change = { file = "page.md", from = "3", to = "4" }
ends = "write"
[[case]]
name = "one row"
like = "good"
change = { file = "read.csv", from = "b\\n", to = "" }
ends = "read"
'''


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


class Keeper(unittest.TestCase):
    def setUp(self):
        self.top = tempfile.mkdtemp()
        self.home = os.path.join(self.top, "abilities", "look")
        for name, text in {"ability.toml": PAGE, "p.py": PROGRAM, "tests/cases.toml": CASES, "tests/data.txt": "a b c", "tests/page.md": "3 words\n", "tests/read.csv": "x\na\nb\n"}.items():
            put(os.path.join(self.home, name), text)
        self.said = []
        self.assertTrue(tries.attempt(Ability(self.home), self.said.append), self.said)
        self.data = os.path.join(self.top, "data.txt")
        put(self.data, "a b c")

    def tearDown(self):
        shutil.rmtree(self.top)

    def begin(self, text="a b c"):
        put(self.data, text)
        w = Work.begin(Ability(self.home), {"data": self.data, "day": "Monday"}, "one", os.path.join(self.top, "runs"))
        w.next()
        return w

    def leave(self, w, name, text):
        put(os.path.join(w.folder, name), text)

    def no(self, words, run, *args):
        with self.assertRaises((Refused, NotRight)) as e:
            run(*args)
        self.assertIn(words, str(e.exception))

    def test_the_whole_way(self):
        w = self.begin()
        self.leave(w, "page.md", "3 words\n")
        self.assertIn("Another agent", w.done("one"))
        self.leave(w, "read.csv", "x\na\nb\n")
        self.assertIn("belongs to a person", w.done("two"))
        self.no("belongs to a person", w.done, "two")
        self.assertIn("DONE", w.person("yes", "Ann"))
        with open(w.finished()) as fh:
            self.assertEqual(fh.read(), "3 WORDS\n")
        self.leave(w, "end.txt", "something else")
        self.no("was changed after", w.finished)
        self.no("was changed after", Work(w.folder).next)

    def test_nobody_jumps_over_a_step(self):
        w = self.begin()
        for name in ("read.csv", "end.txt"):
            self.leave(w, name, "x\na\nb\n")
        self.no("not finished", w.finished)
        self.assertIn("page.md is not there", w.done("one"))
        self.assertEqual(w.at, 1)
        self.no("There is no question", w.person, "yes", "Ann")

    def test_what_was_right_stays_as_it_is(self):
        w = self.begin()
        self.leave(w, "page.md", "3 words\n")
        w.done("one")
        self.leave(w, "page.md", "3 other words\n")
        self.leave(w, "read.csv", "x\na\nb\n")
        self.assertIn("We go back to step 2", w.done("two"))
        self.assertEqual(w.at, 1)
        self.leave(w, "facts.csv", "what,n\nrows,99\n")
        self.leave(w, "page.md", "99 words\n")
        self.assertIn("facts.csv was changed", w.done("one"))                   # and the program counts again
        self.assertIn("NOT YET", w.done("one"))
        self.leave(w, "data.txt", "a b c d")
        self.no("given at the beginning", w.done, "one")

    def test_the_rules_do_not_change_on_the_way(self):
        w = self.begin()
        put(os.path.join(self.home, "p.py"), PROGRAM + "\n# a small change")
        self.assertFalse(is_ready(Ability(self.home)))
        self.no("was changed while this work was open", w.done, "one")
        self.no("was not tried since", self.begin)

    def test_whoever_began_a_work_may_drop_it(self):
        w = self.begin()
        self.no("Only one can drop it", w.drop, "two", "I do not like it")
        self.no("Say why", w.drop, "one", " ")
        self.assertIn("is dropped", w.drop("one", "it was the wrong file"))
        self.no("was stopped by one", w.done, "one")
        self.assertIn("STOPPED by one: it was the wrong file", Work(w.folder).words())

    def test_too_often_wrong_and_a_person_is_asked(self):
        w = self.begin()
        self.leave(w, "page.md", "4 words\n")
        self.assertIn("try 1 of 2", w.done("one"))
        self.assertIn("STOP", w.done("one"))
        self.leave(w, "page.md", "3 words\n")
        self.no("waits for a person (Ann)", w.done, "one")
        self.no("say yes to", w.person, "yes", "Ann")
        self.assertIn("Step 2 of 5", w.person("again", "Ann"))
        self.assertIn("Step 3 of 5", w.done("one"))
        self.assertIn("STOPPED by Ann: enough", w.person("no", "Ann", "enough"))
        self.no("was stopped by Ann", w.done, "two")
        self.no("was stopped by Ann", w.person, "again", "Ann")

    def test_a_person_wants_it_once_more(self):
        w = self.begin()
        self.leave(w, "page.md", "3 words\n")
        self.no("Nothing waits for a person", w.person, "again", "Ann")
        w.done("one")
        self.leave(w, "read.csv", "x\na\nb\n")
        w.done("two")
        self.no("Again from which step", w.person, "again", "Ann", "", 9)
        words = w.person("again", "Ann", "shorter, please", 2)
        self.assertIn("Step 2 of 5", words)
        self.assertIn("Ann wants it once more: shorter, please", words)
        self.assertIn("shorter, please", Work(w.folder).next())
        self.leave(w, "page.md", "3\n")
        self.assertIn("Step 3 of 5", w.done("two"))                              # whoever writes it now, the other one reads it
        self.assertNotIn("shorter", w.next())
        self.no("another pair of eyes", w.done, "two")
        self.assertIn("belongs to a person", w.done("one"))
        self.assertIn("DONE", w.person("yes", "Ann"))

    def test_another_agent_is_somebody_else(self):
        w = self.begin()
        self.leave(w, "page.md", "3 words\n")
        w.done("one")
        self.leave(w, "read.csv", "x\na\nb\n")
        self.no("another pair of eyes", w.done, "one")
        self.assertEqual(w.to_see(), ["page.md", "read.csv"])
        self.no("another pair of eyes", w.may_write, "one", "read.csv")
        self.no("only read.csv can be written", w.may_write, "two", "page.md")

    def test_programs_that_fail_hang_or_meddle(self):
        for text, says in (("crash", "no way"), ("slow", "longer than"), ("meddle", "the program changed data.txt")):
            w = self.begin(text)
            self.assertIn("STOP", w.words(), text)
            self.assertIn(says, w.words(), text)
            self.assertFalse(os.path.exists(os.path.join(w.folder, "end.txt")))

    def test_a_log_that_somebody_repaired(self):
        w = self.begin()
        self.leave(w, "page.md", "4 words\n")
        w.done("one")
        path = os.path.join(w.folder, "_log.jsonl")
        with open(path) as fh:
            lines = fh.read().splitlines()
        for change in (lambda x: [*x[:-1], x[-1].replace('"wrong"', '"right"')], lambda x: x[:-2], lambda x: x[:1] + x[2:], lambda x: [*x[:-1], x[-1].replace('"wrong"', '"right"')] + [json.dumps({"n": len(x) + 1, "what": "end", "before": "0"})], lambda x: [*x, "nonsense"]):
            with open(path, "w") as fh:
                fh.write("\n".join(change(list(lines))) + "\n")
            self.no("Begin this work again", Work, w.folder)

    def test_only_a_person_in_a_terminal(self):
        w = self.begin()
        self.leave(w, "page.md", "4 words\n")
        w.done("one"), w.done("one")
        env = {**os.environ, "ABILITIES": os.path.dirname(self.home), "ABILITY_RUNS": os.path.join(self.top, "runs")}
        for word in ("yes", "again", "no"):
            r = subprocess.run([sys.executable, os.path.join(HERE, "ability.py"), word, "look-1"], env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("Only a person", r.stderr)

    def test_a_check_that_sees_nothing_is_not_ready(self):
        for old, new, says in (('ends = "write"', 'ends = "right"', "FAIL  wrong number"), ('from = "3", to = "4"', 'from = "words", to = "Words"', "FAIL  wrong number"),
                               ('ends = "read"', 'ends = "write"', "FAIL  one row")):
            put(os.path.join(self.home, "tests", "cases.toml"), CASES.replace(old, new))
            said = []
            self.assertFalse(tries.attempt(Ability(self.home), said.append))
            self.assertIn(says, "\n".join(said))
            self.assertFalse(is_ready(Ability(self.home)))
        put(os.path.join(self.home, "tests", "cases.toml"), CASES[:CASES.index('[[case]]\nname = "one row"')])
        said = []
        self.assertFalse(tries.attempt(Ability(self.home), said.append))
        self.assertIn('no case has a fault on purpose in the step "read"', "\n".join(said))

    def test_a_page_that_is_not_right(self):
        for old, new, says in (('name = "look"', 'name = "other"', "has to be the name of its folder"), ("then_ask", "than_ask", "Did you mean 'then_ask'"), ('result = "end.txt"', 'result = "x.txt"', "no step leaves it"),
                               ('by = "agent"', 'by = "robot"', "It can be: program, agent, another agent, person"), ('right_if = "every number in page.md stands in facts.csv"', "", "how would anybody notice"),
                               ("stands in facts.csv", "stands in later.csv", "no step up to here leaves it"), ("every number in page.md stands", "every number in page.md is", "I do not know the sentence"),
                               ("{day}", "{week}", "I do not know {week}"), ('leaves = "page.md"', 'leaves = "facts.csv"', "there already"), ("tries = 2", "tries = 0", "from 1 to 10"),
                               ('run = "python3 {here}/p.py count {data}"', "", "there is no run"), ('sees = "page.md"', 'sees = "secret.md"', "sees names secret.md"), ("[keeper]", "[keeper", "line"),
                               ('leaves = "end.txt"', 'leaves = "../end.txt"', "cannot be the name of a file"), ('ask = "May it go out?"', 'ask = "May it?"\nleaves = "x.txt"', "a person says yes or no here")):
            self.assertIn(old, PAGE)
            put(os.path.join(self.home, "ability.toml"), PAGE.replace(old, new, 1))
            self.no(says, Ability, self.home)

    def test_a_new_one_works_at_once(self):
        for more in ([], ["--like", "check-prices"]):
            env = {**os.environ, "ABILITIES": os.path.join(self.top, "mine"), "ABILITY_RUNS": os.path.join(self.top, "runs")}
            go = lambda *w: subprocess.run([sys.executable, os.path.join(HERE, "ability.py"), *w], env=env, capture_output=True, text=True)        # noqa: E731,B023
            name = "my-own" + str(len(more))
            self.assertEqual(go("new", name, *more).returncode, 0)
            self.assertIn("was not tried", go("start", name).stderr)
            r = go("try", name)
            self.assertIn(f"READY. {name}", r.stdout, r.stdout + r.stderr)
            self.assertIn("is there already", go("new", name).stderr)

    def test_the_ready_ones_are_ready(self):
        ready = os.path.join(HERE, "ready")
        for name in sorted(os.listdir(ready)):
            self.assertTrue(is_ready(Ability(os.path.join(ready, name))), f"{name} was changed: python3 ability.py try {name}")

    @unittest.skipUnless(sys.version_info >= (3, 11), "Python's own reader came with 3.11")
    def test_our_own_reader_reads_like_python(self):
        import tomllib
        for top, _, files in os.walk(HERE):
            for f in files:
                if f.endswith(".toml"):
                    with open(os.path.join(top, f), "rb") as fh:
                        self.assertEqual(pages.read(os.path.join(top, f), own=True), tomllib.load(fh), f)
        for text in ("a = nan", "a = +nan", "a = inf", "a = -inf", "a = 1_000", "a = -0.5", "a = 1e3", "a = 2026-12-28", "a = [1, 2.5, nan]"):
            self.assertEqual(repr(pages.read_text(text, own=True)), repr(tomllib.loads(text)), text)


if __name__ == "__main__":
    unittest.main()
