#!/usr/bin/env python3
"""The keeper's planted faults: each one must be found, repaired or turned into one case, and never stop the keeper.

usage: python3 -B tools/proc/proc_drill_caretaker.py        exit 1 on any FAIL
why: book chapter 54: a check nobody has seen fail is a hope. Everything runs in a folder of its own that is removed after;
the project's mail, tables and settings are not touched. The keeper's adopt command runs this on a copy with the new repair
added (PROC_SRC) and takes the repair only when everything passes.
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get("PROC_SRC") or HERE

# This project's own cases: (the failure a check says, the check's id). Each is planted by running the check in an empty
# folder, where nothing is there. Every repair in the settings needs its line here, and gets it before it is taken in.
PROJECT_CASES = [
    # ("NAME_THE_CHECK_SAYS", "the_check"),
]

STANDIN = """import json, sys
a = sys.argv[1:]
with open({box!r}, "a", encoding="utf-8") as fh:
    fh.write(json.dumps({{"from": a[1], "to": a[2], "subject": a[3], "text": a[5]}}) + "\\n")
"""
TEAM = '[inbox]\nmembers = ["caretaker"]\nreaders = ["owner", "keeper"]\n'
fails = []


def check(ok, what):
    print(("PASS  " if ok else "FAIL  ") + what)
    if not ok:
        fails.append(what)


class Bench:
    """A small project in a temporary folder, and the keeper run on it at the times the drill says."""

    def __init__(self, page):
        self.dir = tempfile.mkdtemp(prefix="keeper_drill_")
        self.box = os.path.join(self.dir, "mail.jsonl")
        for name, text in (("defs/caretaker.toml", 'seat = "caretaker"\n' + page), ("team.toml", TEAM),
                           ("paths.json", json.dumps({"LAB": self.dir})), ("mail.py", STANDIN.format(box=self.box))):
            self.write(name, text)

    def write(self, name, text):
        p = os.path.join(self.dir, name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)

    def tick(self, now):
        env = dict({k: v for k, v in os.environ.items() if not k.startswith("PROC_")}, PROC_NOW=now,
                   PROC_OPS=os.path.join(self.dir, "ops"), PROC_DEFS=os.path.join(self.dir, "defs"),
                   PROC_INBOX=os.path.join(self.dir, "mail.py"), PROC_PATHS_CARETAKER=os.path.join(self.dir, "paths.json"))
        r = subprocess.run([sys.executable, "-B", os.path.join(SRC, "proc_keeper.py"), "tick"], capture_output=True, text=True,
                           timeout=60, env=env)
        return r.returncode, r.stdout + r.stderr

    def mail(self):
        if not os.path.isfile(self.box):
            return []
        with open(self.box, encoding="utf-8") as fh:
            return [json.loads(x) for x in fh if x.strip()]

    def results(self):
        with open(os.path.join(self.dir, "ops", "log.tsv"), encoding="utf-8", newline="") as fh:
            return [r["result"] for r in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)]

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def page(check_lines, more="", every='every = "hour"'):
    return f'[[procedure]]\nid = "P1"\nname = "drill"\n{every}\nchecks = ["one"]\n[[check]]\nid = "one"\nsay = "PLANTED"\n{check_lines}\n{more}'


REPAIR = '[[fix]]\nfailure = "PLANTED"\naction = "mend"\nmax_per_day = 2\n[[action]]\nid = "mend"\ncommand = ["{python}", "-c", "%s"]\n'


def case_ok_and_quiet():
    b = Bench(page('kind = "file_ready"\npath = "out/{today}.txt"'))
    b.write("out/2026-12-24.txt", "here")
    b.tick("2026-12-24T10:00:30Z")
    check(b.results() == ["ok"] and not b.mail(), "a step that worked: one line in the log, no message")
    b.close()


def case_repaired():
    b = Bench(page('kind = "file_ready"\npath = "made.txt"', REPAIR % "open('made.txt', 'w').write('x')"))
    b.tick("2026-12-24T10:00:30Z")
    b.tick("2026-12-24T11:00:30Z")
    r = b.results()
    check(r[0] == "PLANTED" and r[1].startswith("FIX mend done") and r[2] == "ok" and not b.mail(),
          "a missing file with a known repair: repaired, checked again, nobody woken")
    b.close()


def case_repair_runs_out():
    b = Bench(page('kind = "file_ready"\npath = "never.txt"', REPAIR % "raise SystemExit(3)"))
    for hour in ("10", "11", "12", "13"):
        b.tick(f"2026-12-24T{hour}:00:30Z")
    m = b.mail()
    check(len(m) == 1 and m[0]["to"] == "caretaker" and "PLANTED" in m[0]["subject"] and "exit" not in m[0]["subject"],
          "a repair that never works: one case, not one an hour")
    check(sum(x.startswith("FIX") for x in b.results()) == 2, "a repair is tried at most max_per_day times")
    b.close()


def case_small_and_old():
    b = Bench(page('kind = "file_ready"\npath = "a.txt"\nmin_kb = 5'))
    b.write("a.txt", "small")
    b.tick("2026-12-24T10:00:30Z")
    check(b.results() == ["PLANTED", "CASE sent"], "a file that is there and too small is a failure")
    b.close()
    b = Bench(page('kind = "file_ready"\npath = "a.txt"\nmax_age_hours = 24'))
    b.write("a.txt", "x")
    os.utime(os.path.join(b.dir, "a.txt"), (1700000000, 1700000000))
    b.tick("2026-12-24T10:00:30Z")
    check(b.results()[0] == "PLANTED", "yesterday's file under today's name is a failure")
    b.close()


def case_tables():
    for table, why in (("shop,sold\nA,1\n", "too few rows"), ("shop\nA\nB\n", "a missing column"), ("shop,sold\nA,1\nB,\n", "an empty cell"),
                       (None, "no table")):
        b = Bench(page('kind = "rows"\npath = "t.csv"\nmin_rows = 2\nfilled = ["shop", "sold"]'))
        if table is not None:
            b.write("t.csv", table)
        b.tick("2026-12-24T10:00:30Z")
        check(b.results()[0] == "PLANTED", f"a table with {why} is a failure")
        b.close()
    b = Bench(page('kind = "rows"\npath = "t.csv"\nmin_rows = 2\nfilled = ["shop", "sold"]'))
    b.write("t.csv", "shop,sold\nA,1\nB,2\n")
    b.tick("2026-12-24T10:00:30Z")
    check(b.results() == ["ok"], "a whole table passes")
    b.close()


def case_commands():
    b = Bench(page('kind = "command_ok"\ncommand = ["{python}", "-c", "print(\'the reason\'); raise SystemExit(4)"]'))
    b.tick("2026-12-24T10:00:30Z")
    check(len(b.mail()) == 1 and "exit 4: the reason" in b.mail()[0]["text"], "a command that fails: the case holds its last words")
    b.close()
    b = Bench(page('kind = "command_ok"\nseconds = 1\ncommand = ["{python}", "-c", "import time; time.sleep(30)"]'))
    code, _ = b.tick("2026-12-24T10:00:30Z")
    check(code == 0 and "stopped after 1 seconds" in b.mail()[0]["text"], "a command that hangs is stopped, and the keeper goes on")
    b.close()


def case_disk():
    b = Bench(page('kind = "disk_free"\nmin_gb = 9000000\nto = "tidy"'))
    b.tick("2026-12-24T10:00:30Z")
    check([m["to"] for m in b.mail()] == ["owner"], "a case for somebody who is not in this team goes to the owner")
    b.close()


def case_bad_setting():
    b = Bench(page('kind = "no_such_kind"'))
    code, _ = b.tick("2026-12-24T10:00:30Z")
    check(code == 0 and b.results()[0] == "CHECK_BROKE" and len(b.mail()) == 1, "a wrong setting is a case, never a stop")
    b.close()


def case_slot():
    b = Bench(page('kind = "file_ready"\npath = "never.txt"', every='every = "day"\nat = "06:00"'))
    b.tick("2026-12-24T05:59:00Z")
    early = os.path.isfile(os.path.join(b.dir, "ops", "log.tsv"))
    b.tick("2026-12-24T06:00:20Z")
    b.tick("2026-12-24T06:01:20Z")
    check(not early and b.results().count("PLANTED") == 1, "a daily step is checked at its time, once")
    b.close()


def case_shipped_page():
    r = subprocess.run([sys.executable, "-B", os.path.join(SRC, "seats", "caretaker.py")], capture_output=True, text=True, timeout=60,
                       env={k: v for k, v in os.environ.items() if not k.startswith("PROC_")})
    check(r.returncode == 0, "this project's settings page is well formed" + ("" if r.returncode == 0 else ": " + r.stdout.strip()[-300:]))
    with open(os.path.join(SRC, "procedures", "caretaker.toml"), "rb") as fh:
        d = tomllib.load(fh)
    checks = {c["id"]: c for c in d.get("check", [])}
    bare = [f["failure"] for f in d.get("fix", []) if f["failure"] not in dict(PROJECT_CASES)]
    check(not bare, "every repair in the settings has its planted case" + (f": not {', '.join(bare)}" if bare else ""))
    for failure, name in PROJECT_CASES:
        c = checks.get(name, {})
        b = Bench(page("\n".join(f"{k} = {json.dumps(v)}" for k, v in c.items() if k not in ("id", "say", "to"))))
        b.tick("2026-12-24T10:00:30Z")
        check(c.get("say") == failure and b.results()[0] == "PLANTED", f"planted in an empty folder, {name} says {failure}")
        b.close()


if __name__ == "__main__":
    for case in (case_ok_and_quiet, case_repaired, case_repair_runs_out, case_small_and_old, case_tables, case_commands, case_disk,
                 case_bad_setting, case_slot, case_shipped_page):
        case()
    print(f"\n{len(fails)} FAIL" if fails else "\nall checks pass")
    sys.exit(1 if fails else 0)
