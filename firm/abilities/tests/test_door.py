#!/usr/bin/env python3
"""The door: what an agent behind it can do, and what not. It is started as a real program and spoken to like an AI does.

    python3 -m unittest discover -s tests
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ABILITY = os.path.join(HERE, "ability.py")
REPORT = os.path.join(HERE, "ready", "read-a-report", "tests")
NEW = {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {}}


class Agent:
    """an AI with nothing but the door"""

    def __init__(self, name, where, new=True):
        self.p = subprocess.Popen([sys.executable, ABILITY, "serve", "--as", name], cwd=where, stdin=subprocess.PIPE, stdout=subprocess.PIPE, env={**os.environ, "ABILITIES": "", "ABILITY_RUNS": ""})
        self.n, self.new = 0, new
        if not new:
            self.ask("initialize", protocolVersion="2025-06-18", capabilities={}, clientInfo={"name": "old", "version": "1"})

    def ask(self, method, **params):
        self.n += 1
        if self.new:
            params["_meta"] = NEW
        return self.raw({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params})

    def raw(self, message):
        self.p.stdin.write((message if isinstance(message, str) else json.dumps(message)).encode() + b"\n")
        self.p.stdin.flush()
        return json.loads(self.p.stdout.readline())

    def do(self, tool, **args):
        r = self.ask("tools/call", name=tool, arguments=args)["result"]
        return r["content"][0]["text"], r["isError"]

    def end(self):
        self.p.stdin.close()
        self.p.wait(10)
        self.p.stdout.close()


class TheDoor(unittest.TestCase):
    def setUp(self):
        self.where = tempfile.mkdtemp()
        for f in ("report.txt", "wanted.csv"):
            shutil.copy(os.path.join(REPORT, f), self.where)
        self.agents = []

    def tearDown(self):
        for a in self.agents:
            a.end()
        shutil.rmtree(self.where)

    def agent(self, name, new=True):
        self.agents.append(Agent(name, self.where, new))
        return self.agents[-1]

    def file(self, name):
        with open(os.path.join(REPORT, name), encoding="utf-8") as fh:
            return fh.read()

    def test_the_newest_way_to_speak(self):
        a = self.agent("reader")
        r = a.ask("server/discover")["result"]
        self.assertEqual((r["resultType"], r["supportedVersions"], r["cacheScope"]), ("complete", ["2026-07-28"], "private"))
        r = a.ask("tools/list")["result"]
        self.assertEqual([t["name"] for t in r["tools"]], ["abilities", "begin", "next", "read", "write", "done", "drop"])
        self.assertIn("ttlMs", r)
        self.assertEqual(a.ask("resources/list")["error"]["code"], -32601)
        self.assertEqual(a.raw({"jsonrpc": "2.0", "id": 90, "method": "tools/list"})["error"]["code"], -32602)
        wrong = a.raw({"jsonrpc": "2.0", "id": 91, "method": "tools/list", "params": {"_meta": {**NEW, "io.modelcontextprotocol/protocolVersion": "1999-01-01"}}})["error"]
        self.assertEqual((wrong["code"], wrong["data"]["supported"]), (-32022, ["2026-07-28"]))
        self.assertEqual(a.raw("this is not json")["error"]["code"], -32700)
        self.assertEqual(a.ask("tools/list")["id"], a.n)

    def test_the_older_way_to_speak(self):
        a = self.agent("reader", new=False)
        self.assertEqual(len(a.ask("tools/list")["result"]["tools"]), 7)
        self.assertNotIn("resultType", a.ask("tools/list")["result"])
        self.assertEqual(a.ask("ping")["result"], {})

    def test_two_agents_do_a_whole_work(self):
        one, two = self.agent("reader"), self.agent("second", new=False)
        self.assertIn("read-a-report", one.do("abilities")[0])
        words, bad = one.do("begin", ability="read-a-report", given={"report": "report.txt", "wanted": "wanted.csv", "year": "2026"})
        self.assertFalse(bad)
        self.assertIn("Step 1 of 3", words)
        self.assertNotIn("python3", words)
        w = "read-a-report-1"
        self.assertIn("HARBOUR", one.do("read", work=w, file="report.txt")[0])
        self.assertTrue(one.do("write", work=w, file="second.csv", text="x")[1])                 # not a file of this step
        self.assertTrue(one.do("write", work=w, file="../../out.csv", text="x")[1])
        self.assertTrue(one.do("write", work=w, file="_log.jsonl", text="x")[1])
        self.assertTrue(one.do("read", work=w, file="_log.jsonl")[1])
        one.do("write", work=w, file="numbers.csv", text=self.file("numbers.csv").replace("costs,371", "costs,359"))
        self.assertIn("NOT YET", one.do("done", work=w)[0])
        one.do("write", work=w, file="numbers.csv", text=self.file("numbers.csv"))
        self.assertIn("Another agent", one.do("done", work=w)[0])
        words, bad = one.do("write", work=w, file="second.csv", text=self.file("second.csv"))
        self.assertTrue(bad)
        self.assertIn("another pair of eyes", words)
        self.assertIn("an agent other than reader", two.do("abilities")[0])
        words, bad = two.do("read", work=w, file="numbers.csv")
        self.assertTrue(bad)
        self.assertIn("not for your eyes", words)
        self.assertFalse(two.do("read", work=w, file="wanted.csv")[1])
        two.do("write", work=w, file="second.csv", text=self.file("second.csv"))
        self.assertIn("DONE", two.do("done", work=w)[0])
        self.assertIn("finished", two.do("done", work=w)[0])
        self.assertFalse(two.do("read", work=w, file="report_numbers.csv")[1])

    def test_nothing_from_outside(self):
        a = self.agent("reader")
        for path in ("/etc/passwd", "../../../../etc/passwd"):
            words, bad = a.do("begin", ability="read-a-report", given={"report": path, "wanted": "wanted.csv", "year": "2026"})
            self.assertTrue(bad, words)
        os.symlink("/etc/passwd", os.path.join(self.where, "nice.txt"))
        self.assertTrue(a.do("begin", ability="read-a-report", given={"report": "nice.txt", "wanted": "wanted.csv", "year": "2026"})[1])
        for tool, args in (("read", {"work": "../..", "file": "x"}), ("next", {"work": "/"}), ("begin", {"ability": "nothing", "given": {}}), ("begin", {"ability": "check-prices"}),
                           ("yes", {"work": "read-a-report-1"}), ("next", {"work": 5}), ("next", {}), ("read", {"work": "x", "file": "y", "who": "somebody else"})):
            self.assertTrue(a.do(tool, **args)[1], (tool, args))


if __name__ == "__main__":
    unittest.main()
