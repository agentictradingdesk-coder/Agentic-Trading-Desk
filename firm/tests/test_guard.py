"""The guard that runs before each tool of an agent with a terminal: what it stops, and what it must not stop."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TheGuard(unittest.TestCase):
    def setUp(self):
        self.top = tempfile.TemporaryDirectory()
        self.desk = os.path.join(self.top.name, "my desk")
        for part in ("record", "orders", "ideas", "runs/check-prices-1", "data/in", "agents"):
            os.makedirs(os.path.join(self.desk, part))
        open(os.path.join(self.desk, "DESK.toml"), "w").close()

    def tearDown(self):
        self.top.cleanup()

    def says(self, tool, **given):
        r = subprocess.run([sys.executable, os.path.join(HERE, "hooks", "people_sign.py")], input=json.dumps({"tool_name": tool, "tool_input": given, "cwd": self.desk}), capture_output=True, text=True,
                           env={**os.environ, "DESK_KEYS": os.path.join(self.top.name, "keys")})
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecisionReason"] if r.stdout else ""

    def test_what_it_stops(self):
        for command in ("python3 /x/desk.py sign Ben 12", "python3 ../desk.py --desk . sign Ben all", "script -qc 'python3 \"/x/desk.py\" key Ann' /dev/null", "python3 desk.py refuse Ben 3 no", "echo pass | python3 desk.py down Ann my-idea why"):
            self.assertIn("Only a person", self.says("Bash", command=command), command)
        self.assertIn("Nobody signs for a person", self.says("Bash", command="python3 -c 'from parts.desk import Desk; Desk(\".\").sign(\"Ben\", [3], \"guess\")'"))
        for path, words in (("record/2026-01.jsonl", "record is written by the desk"), ("orders/to_send.csv", "Orders go through the desk"), ("orders/fills.csv", "comes from your broker"), ("data/prices.csv", "takes its prices itself"),
                            ("ideas/a.md", "back to the beginning"), ("runs/check-prices-1/verdict.csv", "one step after the other")):
            self.assertIn(words, self.says("Write", file_path=os.path.join(self.desk, path)), path)
            self.assertIn(words, self.says("Edit", file_path=path), path)
        self.assertIn("record is written", self.says("Bash", command="echo '{}' >> record/2026-01.jsonl"))
        self.assertIn("Orders go through", self.says("Bash", command="sed -i 's/36/360/' orders/to_send.csv"))
        self.assertIn("record is written", self.says("Bash", command="rm -r record"))
        self.assertIn("keys with which people sign", self.says("Read", file_path=os.path.join(self.top.name, "keys", "firm", "ben.key")))
        self.assertIn("keys with which people sign", self.says("Bash", command=f"cat {os.path.join(self.top.name, 'keys')}/firm/ben.key"))

    def test_what_it_lets_through(self):
        for tool, given in (("Bash", {"command": "python3 /x/desk.py todo"}), ("Bash", {"command": "python3 desk.py day"}), ("Bash", {"command": "python3 desk.py stop Ann 'odd prices'"}), ("Bash", {"command": "python3 desk.py show > /tmp/x"}),
                            ("Bash", {"command": "python3 desk.py tonight --as trader"}), ("Bash", {"command": "cat record/2026-01.jsonl | head -3"}), ("Bash", {"command": "cp ~/new.csv data/in/prices.csv"}), ("Write", {"file_path": "DESK.toml"}),
                            ("Write", {"file_path": "agents/scout.md"}), ("Write", {"file_path": "data/in/prices.csv"}), ("Read", {"file_path": "orders/to_send.csv"}), ("Write", {"file_path": os.path.join(self.top.name, "orders", "x.csv")}),
                            ("Bash", {"command": "git log --oneline"})):
            self.assertEqual(self.says(tool, **given), "", (tool, given))

    def test_a_broken_call_stops_nobody(self):
        r = subprocess.run([sys.executable, os.path.join(HERE, "hooks", "people_sign.py")], input="nonsense", capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
