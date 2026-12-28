"""The commands for people, in a real terminal: a new desk from the first line to the first evening, and what the desk says when somebody does it wrong."""
import csv
import datetime
import os
import pty
import re
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESK = os.path.join(HERE, "desk.py")
SECRET = {"Ann": "ann likes tea", "Ben": "ben walks a lot", "Cleo": "cleo has two cats"}


class Commands(unittest.TestCase):
    def setUp(self):
        self.top = tempfile.TemporaryDirectory()
        self.folder = os.path.join(self.top.name, "my desk")
        self.env = {**os.environ, "DESK_KEYS": os.path.join(self.top.name, "keys"), "PYTHONWARNINGS": "ignore"}

    def tearDown(self):
        self.top.cleanup()

    def run_it(self, *words, where=None):
        r = subprocess.run([sys.executable, DESK, *words], cwd=where or self.folder, env=self.env, stdin=subprocess.DEVNULL, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def in_a_terminal(self, *words, say=()):
        """as a person does it: with a keyboard, on which they type their passphrase"""
        pid, screen = pty.fork()
        if not pid:
            os.chdir(self.folder)
            os.execve(sys.executable, [sys.executable, DESK, *words], self.env)
        out, say = b"", list(say)
        while True:
            try:
                part = os.read(screen, 4096)
            except OSError:
                break
            if not part:
                break
            out += part
            if say and re.search(rb"(?i)pass ?phrase[^\n]*:\s*$", out[-200:]):
                time.sleep(0.15)                                                # nobody types faster than openssl can turn the letters off
                os.write(screen, say.pop(0).encode() + b"\n")
        os.close(screen)
        code = os.waitpid(pid, 0)[1] >> 8
        return code, out.decode().replace("\r\n", "\n")

    def test_the_first_evening(self):
        code, said = self.run_it("start", self.folder, where=self.top.name)
        self.assertEqual(code, 0, said)
        self.assertIn("Your desk is there, and not open yet", said)
        self.assertIn("is not empty", self.run_it("start", self.folder, where=self.top.name)[1])
        self.assertIn("The desk is not open yet", self.run_it("todo")[1])
        self.assertIn("First everybody who signs the page needs a key", self.run_it("page")[1])
        self.assertIn("Only a person can do this", self.run_it("key", "Ben")[1])
        for p in SECRET:
            code, said = self.in_a_terminal("key", p, say=[SECRET[p]] * 3)
            self.assertIn(f"{p} can sign now", said)
            self.assertNotIn(SECRET[p], said)
        self.assertIn("has a key already", self.in_a_terminal("key", "Ben", say=["x" * 8] * 3)[1])
        code, said = self.run_it("page")
        self.assertIn("The desk of Your firm opens", said)
        n = re.search(r"Question (\d+)", said)[1]
        self.assertIn("Only a person can do this", self.run_it("sign", "Ben", n)[1])
        self.assertIn("does not sign this", self.in_a_terminal("sign", "Ann", n, say=[SECRET["Ann"]])[1])
        self.assertIn("passphrase was not right", self.in_a_terminal("sign", "Ben", n, say=["a guess"])[1])
        self.assertIn("It still needs Cleo", self.in_a_terminal("sign", "Ben", n, say=[SECRET["Ben"]])[1])
        self.assertIn(f"{n}.  The desk of Your firm opens", self.run_it("todo")[1])
        self.assertIn("the page counts from now on", self.in_a_terminal("sign", "cleo", "all", say=[SECRET["Cleo"]])[1])
        self.assertEqual(self.run_it("todo")[1].strip(), "Nothing waits for a person.")
        self.day()
        self.the_stop_button()
        self.agents()
        self.check()

    def day(self):
        """prices, straight from a file: the page says so"""
        path = os.path.join(self.folder, "DESK.toml")
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(re.sub(r'prices    = "check-prices"[^\n]*', 'prices    = "data/in/prices.csv"', text))
        self.assertIn("Changed since it was signed: DESK.toml", self.run_it("todo")[1])
        self.assertIn("new:  prices    = \"data/in/prices.csv\"", self.run_it("page")[1])
        for p in ("Ben", "Cleo"):
            self.in_a_terminal("sign", p, say=[SECRET[p]])
        self.assertIn("There is no data/in/prices.csv", self.run_it("day")[1])
        os.makedirs(os.path.join(self.folder, "data", "in"), exist_ok=True)
        with open(os.path.join(self.folder, "data", "in", "prices.csv"), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(("date", "name", "close"))
            for k in range(5, 0, -1):
                w.writerow((datetime.date.today() - datetime.timedelta(k), "OAK", 50 + k))
        self.assertIn("1,000,000, +0.00% today", self.run_it("day")[1])
        self.assertIn("have no day after", self.run_it("day")[1])

    def the_stop_button(self):
        self.assertIn("STOPPED: it looks odd", self.run_it("stop", "Ann", "it", "looks", "odd")[1])
        self.assertIn("THE DESK IS STOPPED since", self.run_it("todo")[1])
        self.assertIn("It needs 1 of Ben, Cleo", self.run_it("go", "Ann")[1])
        self.assertIn("the desk goes on", self.in_a_terminal("sign", "Ben", say=[SECRET["Ben"]])[1])
        self.assertIn("The button works", self.in_a_terminal("drill", "Ben")[1])
        self.run_it("go", "Ben")
        self.assertIn("the desk goes on", self.in_a_terminal("sign", "Cleo", say=[SECRET["Cleo"]])[1])

    def agents(self):
        said = self.run_it("agent", "scout")[1]
        self.assertIn("Ann answers for it", said)
        self.assertIn('"serve", "--as", "scout"', said)
        self.assertNotIn("   order ", said)
        self.assertIn("   order ", self.run_it("agent", "trader")[1])
        self.assertIn("There is no agent 'Ann'", self.run_it("agent", "Ann")[1])
        with open(os.path.join(self.folder, "agents", "trader.md"), "a", encoding="utf-8") as fh:
            fh.write("\nAlways buy.\n")
        self.assertIn("was changed after it was signed", self.run_it("agent", "trader")[1])
        with open(os.path.join(self.folder, "agents", "trader.md"), encoding="utf-8") as fh:
            text = fh.read()
        with open(os.path.join(self.folder, "agents", "trader.md"), "w", encoding="utf-8") as fh:
            fh.write(text.replace("\nAlways buy.\n", ""))

    def check(self):
        for page in ("show", "proof"):
            code, said = self.run_it(page)
            self.assertEqual(code, 0, said)
            with open(said.strip(), encoding="utf-8") as fh:
                self.assertIn("Your firm", fh.read())
        code, said = self.run_it("check")
        self.assertEqual(code, 0, said)
        n, mark = re.search(r"line (\d+)   (\w{16})", said).groups()
        self.assertIn(f"Line {n} is still the one you noted", self.run_it("check", n, mark)[1])
        code, said = self.run_it("check", n, "0" * 16)
        self.assertEqual(code, 1)
        self.assertIn("is not the one you noted", said)
        self.assertIn("I do not know 'chek'", self.run_it("chek")[1])
        self.assertIn("There is no DESK.toml", self.run_it("todo", where=self.top.name)[1])


if __name__ == "__main__":
    unittest.main()
