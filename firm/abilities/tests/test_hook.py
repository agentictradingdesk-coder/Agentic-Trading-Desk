#!/usr/bin/env python3
"""The guard that runs before each tool of an agent: what it stops, and what it must not stop."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ABILITY, FILES = os.path.join(HERE, "ability.py"), os.path.join(HERE, "ready", "read-a-report", "tests")


class TheGuard(unittest.TestCase):
    def setUp(self):
        self.top = tempfile.mkdtemp()
        self.env = {**os.environ, "ABILITIES": "", "ABILITY_RUNS": ""}
        self.go("start", "read-a-report", "year=2026", *(f"{k}={os.path.join(FILES, k + e)}" for k, e in (("report", ".txt"), ("wanted", ".csv"))))
        self.work = os.path.join(self.top, "runs", "read-a-report-1")

    def tearDown(self):
        shutil.rmtree(self.top)

    def go(self, *words):
        r = subprocess.run([sys.executable, ABILITY, *words], cwd=self.top, env=self.env, capture_output=True, text=True)
        return r.stdout + r.stderr

    def says(self, tool, **given):
        r = subprocess.run([sys.executable, os.path.join(HERE, "hooks", "keep_to_it.py")], input=json.dumps({"tool_name": tool, "tool_input": given, "cwd": self.top}), capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecisionReason"] if r.stdout else ""

    def test_it(self):
        at = lambda f: os.path.join(self.work, f)                                # noqa: E731
        self.assertIn("Only a person", self.says("Bash", command=f"python3 {ABILITY} yes read-a-report-1"))
        self.assertIn("Only a person", self.says("Bash", command=f"script -qc 'python3 \"{ABILITY}\" again read-a-report-1' /dev/null"))
        self.assertIn("Only the keeper", self.says("Edit", file_path=at("_log.jsonl")))
        self.assertIn("Only the keeper", self.says("Bash", command="echo x >> runs/read-a-report-1/_log.jsonl"))
        self.assertIn("Only the keeper", self.says("Write", file_path=os.path.join(HERE, "ready", "check-prices", "READY.json")))
        self.assertIn("not report.txt", self.says("Write", file_path=at("report.txt")))
        for tool, given in (("Write", {"file_path": at("numbers.csv")}), ("Read", {"file_path": at("report.txt")}), ("Bash", {"command": f"python3 {ABILITY} done read-a-report-1"}),
                            ("Bash", {"command": "cat runs/read-a-report-1/_log.jsonl"}), ("Bash", {"command": "ls -la"}), ("Write", {"file_path": os.path.join(self.top, "notes.md")}), ("Bash", {"command": "cat runs/*/report.txt"})):
            self.assertEqual(self.says(tool, **given), "", (tool, given))
        shutil.copy(os.path.join(FILES, "numbers.csv"), self.work)
        self.go("done", "read-a-report-1")                                       # now it is the turn of the second reader
        for tool, given in (("Read", {"file_path": at("numbers.csv")}), ("Bash", {"command": "cat runs/read-a-report-1/numbers.csv"}), ("Grep", {"path": self.work, "pattern": "revenue"}),
                            ("Bash", {"command": "cat runs/read-a-report-1/*"}), ("Bash", {"command": f"head {at('numbers.csv')}"})):
            self.assertIn("nothing else", self.says(tool, **given), (tool, given))
        for tool, given in (("Read", {"file_path": at("report.txt")}), ("Write", {"file_path": at("second.csv")}), ("Bash", {"command": "cat runs/read-a-report-1/wanted.csv"})):
            self.assertEqual(self.says(tool, **given), "", (tool, given))

    def test_a_broken_call_stops_nobody(self):
        r = subprocess.run([sys.executable, os.path.join(HERE, "hooks", "keep_to_it.py")], input="nonsense", capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
