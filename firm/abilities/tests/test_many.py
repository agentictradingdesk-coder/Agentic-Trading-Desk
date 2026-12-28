#!/usr/bin/env python3
"""A whole pile in one night, with a small program in the place of the AI: one that is right, wrong, silent, stubborn, or stops in the middle."""
import csv
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from keeper import many, tries  # noqa: E402
from keeper.settings import Ability, NotRight  # noqa: E402
from keeper.work import Refused, Work  # noqa: E402

PAGE = '''
name = "count-it"
does = "x"
use_when = "x"
result = "end.csv"
[given]
text = "a file"
[words]
day = "a day"
[keeper]
tries = 3
then_ask = "Ann"
minutes = 1
[[step]]
name = "count"
by = "agent"
ask = "How many words has {text}? Write n.csv: what, n"
leaves = "n.csv"
right_if = "n in n.csv is always a number"
[[step]]
name = "count again"
by = "another agent"
sees = "{text}"
ask = "Count the words of {text}. Write second.csv: what, n"
leaves = "second.csv"
right_if = "n in second.csv is always a number"
check = "python3 {here}/p.py same"
if_not = "count"
[[step]]
name = "end"
by = "program"
run = "python3 {here}/p.py end"
leaves = "end.csv"
'''
PROGRAM = '''
import csv, sys, shutil
def n(f): return [r["n"] for r in csv.DictReader(open(f))]
if sys.argv[1] == "same":
    a, b = n("n.csv"), n("second.csv")
    if a != b: sys.exit(f"words: {a[0]} or {b[0]}?")
else:
    shutil.copyfile("n.csv", "end.csv")
'''
CASES = '''
[[case]]
name = "good"
given = { text = "text.txt", day = "Monday" }
does = { count = "n.csv", "count again" = "second.csv" }
ends = "right"
[[case]]
name = "no number"
like = "good"
change = { file = "n.csv", from = "3", to = "three" }
ends = "count"
[[case]]
name = "another number"
like = "good"
change = { file = "n.csv", from = "3", to = "4" }
ends = "count again"
'''
AI = '''
import json, os, sys
top = sys.argv[1]
asked = sys.stdin.read()
second = "second.csv" in asked
seen = sorted(os.listdir("."))
words = open("text.txt").read().split()
with open(os.path.join(top, "asked.jsonl"), "a") as fh:
    fh.write(json.dumps({"who": "second" if second else "first", "name": words[0], "seen": seen, "asked": asked}) + "\\n")
n, how = len(words), words[0]
looks = sum(json.loads(l)["name"] == words[0] and (json.loads(l)["who"] == "second") == second for l in open(os.path.join(top, "asked.jsonl")))
if how == "silent" or os.path.exists(os.path.join(top, "off")): sys.exit("no more today")
if how == "words" and not second and looks == 1: n = "many"
if how == "first" and not second and looks == 1: n += 1
if how == "second" and second and looks == 1: n += 1
if how == "stubborn" and not second: n += 1
if how == "stays" and looks > 1: sys.exit(0)
if how == "stays" and second: n += 1
if "print" in sys.argv: print(f"Here it is:\\n```csv\\nwhat,n\\nwords,{n}\\n```\\nGood luck!")
else: open("second.csv" if second else "n.csv", "w").write(f"what,n\\nwords,{n}\\n")
'''


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


class Pile(unittest.TestCase):
    def setUp(self):
        self.top, self.said = os.path.realpath(tempfile.mkdtemp()), []
        self.home = os.path.join(self.top, "count-it")
        for name, text in {"ability.toml": PAGE, "p.py": PROGRAM, "tests/cases.toml": CASES, "tests/text.txt": "a b c", "tests/n.csv": "what,n\nwords,3\n", "tests/second.csv": "what,n\nwords,3\n"}.items():
            put(os.path.join(self.home, name), text)
        self.assertTrue(tries.attempt(Ability(self.home), self.said.append), self.said)
        put(os.path.join(self.top, "ai.py"), AI)
        self.old, many.WAIT = many.WAIT, (0, 0)

    def tearDown(self):
        many.WAIT = self.old
        shutil.rmtree(self.top)

    def files(self, *names):
        for n in names:
            put(os.path.join(self.top, "pile", n + ".txt"), n + " b c d")

    def go(self, *more, words=None, **k):
        k = {"ask": f"python3 {self.top}/ai.py {self.top} " + " ".join(more), **k}
        m = many.Many(Ability(self.home), words or [f"text={self.top}/pile/*.txt", "day=Monday"], os.path.join(self.top, "runs"), say=self.said.append, **k)
        self.words = m.go()
        with open(os.path.join(m.top, "many.csv"), encoding="utf-8") as fh:
            self.rows = {r["work"]: r for r in csv.DictReader(fh)}
        return m

    def asked(self, name):
        import json
        with open(os.path.join(self.top, "asked.jsonl"), encoding="utf-8") as fh:
            return [x for x in map(json.loads, fh) if x["name"] == name]

    def test_right_wrong_and_stubborn(self):
        self.files("right", "words", "first", "second", "stubborn", "stays")
        self.go()
        self.assertEqual({k: r["state"] for k, r in self.rows.items()}, {**{k: "done" for k in ("right", "words", "first", "second")}, **{k: "a person is asked" for k in ("stubborn", "stays")}})
        self.assertEqual([len(self.asked(k)) for k in ("right", "words", "first", "second", "stubborn")], [2, 3, 3, 4, 4])
        self.assertEqual(self.rows["stubborn"]["why"], "words: 5 or 4?")
        self.assertIn("python3 ability.py next pile/", self.words)
        with open(os.path.join(self.top, "runs", "pile", "all_end.csv"), encoding="utf-8") as fh:
            self.assertEqual(sorted(fh.read().split()), sorted(["work,what,n", "first,words,4", "right,words,4", "second,words,4", "words,words,4"]))
        first, again = self.asked("first")[0], self.asked("first")[2]
        self.assertEqual(first["seen"], ["text.txt"])
        self.assertEqual(again["seen"], ["n.csv", "text.txt"])                   # what the second one found stays hidden
        self.assertIn("do not agree about: words", again["asked"])
        self.assertNotIn("4 or 5", again["asked"])
        self.assertIn("The last try was not right", self.asked("words")[1]["asked"])
        self.assertEqual(self.asked("right")[1]["seen"], ["text.txt"])
        w = Work(os.path.join(self.top, "runs", "pile", "stubborn"))
        self.assertIn("5 or 4?", w.words())
        w.person("yes", "Ann")
        self.assertEqual(w.state, "finished")
        w = Work(os.path.join(self.top, "runs", "pile", "stays"))
        self.assertIn("Ann wants it once more: it is 5", w.person("again", "Ann", "it is 5"))
        self.assertEqual(w.at, 0)
        put(os.path.join(w.folder, "n.csv"), "what,n\nwords,5\n")
        self.assertIn("DONE", w.done("one"))                                     # the second one had said so all the time
        self.go()
        self.assertEqual({r["state"] for r in self.rows.values()}, {"done"})
        self.assertIn("6 of 6 are done, 6 of them from before", self.words)

    def test_whoever_did_it_first_cannot_be_the_second(self):
        self.files("one")
        w = Work.begin(Ability(self.home), {"text": os.path.join(self.top, "pile", "one.txt"), "day": "Monday"}, "x", os.path.join(self.top, "runs"))
        w.next()
        put(os.path.join(w.folder, "n.csv"), "what,n\nwords,5\n")
        w.done("one")
        put(os.path.join(w.folder, "second.csv"), "what,n\nwords,4\n")
        self.assertIn("This one belongs to one", w.done("two"))
        put(os.path.join(w.folder, "n.csv"), "what,n\nwords,4\n")
        self.assertIn("Another agent does this one", w.done("two"))              # the second one repaired the first one's work, so somebody else has to look
        self.assertEqual((w.at, w.state), (1, "open"))
        self.assertIn("DONE", w.done("three"))

    def test_silent_stopped_and_started_again(self):
        self.files("silent", "a", "b")
        self.go(at_once=1)
        self.assertEqual({k: r["state"] for k, r in self.rows.items()}, {"a": "done", "b": "done", "silent": "open"})
        self.assertIn("no more today", self.rows["silent"]["why"])
        self.assertIn("1 is still open", self.words)
        self.files("c", "d", "e", "f", "g")
        put(os.path.join(self.top, "off"), "")
        self.go(at_once=1)
        self.assertIn("did not answer 5 times in a row", self.words)
        os.unlink(os.path.join(self.top, "off"))
        self.go(most=3)
        self.assertIn("That is the most you allowed", self.words)
        shutil.rmtree(os.path.join(self.top, "pile"))
        self.files("a", "b", "c", "d", "e", "f", "g")
        self.go()
        self.assertEqual({r["state"] for r in self.rows.values()}, {"done"})

    def test_an_ai_that_only_prints_and_a_table(self):
        self.files("x", "y")
        put(os.path.join(self.top, "my list.csv"), "work,text,day\nfirst one,pile/x.txt,Monday\nsecond one,pile/y.txt,Friday\n")
        self.go("print", words=[os.path.join(self.top, "my list.csv")], prints=True)
        self.assertEqual({k: r["state"] for k, r in self.rows.items()}, {"first_one": "done", "second_one": "done"})
        self.assertIn("----- text.txt\nx b c d", self.asked("x")[0]["asked"])
        with open(os.path.join(self.top, "runs", "my_list", "all_end.csv"), encoding="utf-8") as fh:
            self.assertIn("first_one,words,4", fh.read())

    def test_what_cannot_be_begun(self):
        self.files("x")
        for words, k, says in ((["text=a.txt", "day=x"], {}, "needs a star"), (["nothing.csv"], {}, "There is no file"), (None, {"ask": ""}, "Which AI does it"), (None, {"until": "7"}, "looks like 07:00"),
                               ([f"text={self.top}/pile/*.pdf", "day=x"], {}, "There is nothing in"), (None, {"at_once": 0}, "from 1 to 64")):
            with self.assertRaises(Refused) as e:
                self.go(words=words, **k)
            self.assertIn(says, str(e.exception))
        put(os.path.join(self.top, "runs", "pile", "_many"), "")
        with self.assertRaises(Refused) as e:
            self.go()
        self.assertIn("working on pile already", str(e.exception))
        put(os.path.join(self.home, "ability.toml"), PAGE.replace('if_not = "count"', 'if_not = "end"'))
        with self.assertRaises(NotRight) as e:
            Ability(self.home)
        self.assertIn("if_not is for another agent", str(e.exception))


if __name__ == "__main__":
    unittest.main()
