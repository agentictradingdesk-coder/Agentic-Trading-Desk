"""The record: nobody can change it without being noticed, and what happens when the power goes off."""
import json
import os
import unittest

from little import PAGE, SECRET, Little, state
from parts.record import Broken, sha
from keeper.work import Refused


class TheRecord(unittest.TestCase):
    def setUp(self):
        self.t = Little()
        self.t.next_day(A=50)
        self.t.idea()
        self.file = os.path.join(self.t.folder, "record", "2026-01.jsonl")
        self.end = os.path.join(self.t.folder, "record", "the_end.txt")
        with open(self.file, encoding="utf-8") as fh:
            self.lines = fh.read().splitlines()

    def tearDown(self):
        self.t.close()

    def put(self, lines, end=None):
        with open(self.file, "w", encoding="utf-8") as fh:
            fh.write("".join(x + "\n" for x in lines))
        if end is not None:
            with open(self.end, "w", encoding="utf-8") as fh:
                fh.write(end)

    def broken(self, words):
        with self.assertRaisesRegex(Broken, words):
            self.t.open()

    def anew(self, change):
        """the whole record written anew after a change, with every fingerprint right"""
        lines, last = [json.loads(x) for x in self.lines], ""
        change(lines)
        out = []
        for n, x in enumerate(lines, 1):
            out.append(json.dumps({**x, "n": n, "before": last}, ensure_ascii=False))
            last = sha(out[-1])
        self.put(out, f"{len(out)} {last}")

    def test_a_changed_line(self):
        self.put([x.replace('"percent": 50', '"percent": 90').replace("Something falls", "Something rises") for x in self.lines])
        self.broken("does not fit the line before it")

    def test_lines_taken_away(self):
        self.put(self.lines[:-3])
        self.broken("Somebody took the last lines away")

    def test_the_whole_record_anew(self):
        self.anew(lambda lines: next(x for x in lines if x["what"] == "asks" and x["kind"] == "up").update(text="It is all very safe"))
        self.broken("Ben said yes, and the signature is not theirs")

    def test_a_move_that_nobody_signed(self):
        def change(lines):
            lines[:] = [x for x in lines if x["what"] != "yes" or x["n"] < 8]
        self.anew(change)
        self.broken("nobody signed it|says yes to")

    def test_somebody_at_the_open_desk_notices_it_too(self):
        self.put(self.lines[:-3])
        with self.assertRaisesRegex(Broken, "shorter than it was"):
            self.t.desk.order("trader", "an-idea", "A", "buy", 1, None, "it looks good")

    def test_the_power_goes_off(self):
        with open(self.end, "w", encoding="utf-8") as fh:                        # the end was written, the line was not
            fh.write(f"{len(self.lines) + 1} {'0' * 64}")
        d = self.t.open()
        self.assertEqual(state(d), state(self.t.desk))
        d.order("trader", "an-idea", "A", "buy", 1, None, "and the work goes on")
        self.t.open()
        with open(self.file, "a", encoding="utf-8") as fh:                       # half a line was written
            fh.write('{"n": 99, "ti')
        self.broken("is not complete")

    def test_a_second_copy(self):
        self.t.close()
        self.t = t = Little("copy = \"../elsewhere\"\n" + PAGE)
        t.next_day(A=50)
        copy = os.path.join(t.top.name, "elsewhere")
        self.assertEqual(sorted(f for f in os.listdir(os.path.join(t.folder, "record")) if f != "lock"), sorted(os.listdir(copy)))
        with open(os.path.join(copy, "2026-01.jsonl"), "a", encoding="utf-8") as fh:
            fh.write("one more\n")
        with self.assertRaisesRegex(Broken, "are not the same"):
            t.open()

    def test_two_at_the_same_desk(self):
        a, b = self.t.open(), self.t.open()
        a.order("trader", "an-idea", "A", "buy", 1, None, "from one")
        with self.assertRaisesRegex(Refused, "was it sent twice"):
            b.order("trader", "an-idea", "A", "buy", 1, None, "from the other")
        b.order("trader", "an-idea", "A", "buy", 2, None, "from the other")
        a.record.read()
        self.assertEqual(state(a), state(b))
        self.assertEqual(state(self.t.open()), state(a))

    def test_a_wrong_passphrase_and_a_foreign_key(self):
        q = self.t.desk.stop("scout", "odd") and self.t.desk.go("Ben")
        with self.assertRaisesRegex(Refused, "passphrase was not right|not right"):
            self.t.desk.sign("Ben", [q["n"]], "guess")
        self.assertTrue(self.t.desk.stopped)
        os.environ["DESK_KEYS"] = os.path.join(self.t.top.name, "other")          # somebody makes a key for Ben on another computer
        said = self.t.desk.new_key("Ben", "I am Ben, really")
        self.assertIn("Somebody else has to say that this key is yours", said)
        with self.assertRaisesRegex(Refused, "is not the one that stands in the record"):
            self.t.desk.sign("Ben", [q["n"]], "I am Ben, really")
        os.environ["DESK_KEYS"] = os.path.join(self.t.top.name, "keys")
        self.t.desk.sign("Ben", [q["n"]], SECRET["Ben"])
        self.assertFalse(self.t.desk.stopped)


if __name__ == "__main__":
    unittest.main()
