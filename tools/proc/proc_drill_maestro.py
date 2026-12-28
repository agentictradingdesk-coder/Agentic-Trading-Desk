#!/usr/bin/env python3
"""The procedure keeper's drill for Maestro (lab owner, TESTLAB seat, 8 Dec 2026).

.

Each case builds a temp world seeded from REAL files of 6-8 Dec 2026 (tools/proc/drill_data/maestro/): Maestro's 416
ledger lines (6 Dec 11:50Z to 8 Dec 10:35Z), the morning reports of 7 and 8 Dec, the evening recaps of 6 and 7 Dec, the
first line of every crew report of those days, the names of the 86 flow notes, the hand-backs of its four failed runs
of 7 Dec and of its run of 8 Dec 10:17Z, and the team's duty rows. It plants one failure (or none), runs the real keeper
with the clock set, and checks what it did: which check failed, why, and who got the case. The inbox is a fake that
writes down what it was asked to send. Nothing outside the temp folder is written.

  python3 -B tools/proc/proc_drill_maestro.py              all cases; proof in testlab/proofs/PROC_DRILL_MAESTRO_<UTC>.txt
  python3 -B tools/proc/proc_drill_maestro.py --mutants    also breaks the keeper on purpose, once per mutant
  PROC_SRC=<folder>                                        run the keeper from another copy of tools/proc
"""
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.environ.get("PROC_LAB") or os.path.dirname(os.path.dirname(HERE))
SRC = os.environ.get("PROC_SRC") or HERE
DATA = os.path.join(HERE, "drill_data", "maestro")
RESULTS = []
MORNING_8 = "20261208T073534Z_inbox.md"
MORNING_7 = "20261207T073042Z_inbox.md"


def at(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


def put(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


class World:
    """The real files of 6-8 Dec as they were at the clock (the checks read nothing dated after it)."""

    def __init__(self, now, label, duties="20261208"):
        self.now = at(now)
        self.T = T = tempfile.mkdtemp(prefix=f"proc_drill_maestro_{label}_")
        self.P = {"LEDGER": f"{T}/LEDGER.tsv", "REPORTS": f"{T}/reports", "WORK": f"{T}/work", "MAILBOX": f"{T}/mailbox",
                  "LOCKS": f"{T}/locks", "TEAM": f"{T}/team.toml"}
        put(f"{T}/paths.json", json.dumps(self.P))
        put(f"{T}/fake_inbox.py", f'import sys, json\nopen("{T}/inbox.jsonl", "a").write(json.dumps(sys.argv[1:]) + "\\n")\n')
        os.makedirs(f"{T}/defs")
        shutil.copy(os.path.join(SRC, "procedures", "maestro.toml"), f"{T}/defs/maestro.toml")
        for d in ("mailbox", "locks", "reports/flow", "reports/evening"):
            os.makedirs(f"{T}/{d}", exist_ok=True)
        self.duties(duties)
        self.rows = read(f"{DATA}/ledger_maestro_20261206_08.tsv").splitlines()
        self.write_ledger()
        for ln in read(f"{DATA}/report_first_lines.tsv").splitlines():     # every crew report, by its real first line
            name, first = ln.split("\t", 1)
            put(f"{T}/reports/{name}", first + "\n")
        for name in (MORNING_7, MORNING_8):                                # the two morning reports, whole
            shutil.copy(f"{DATA}/reports/{name}", f"{T}/reports/{name}")
        for day in ("2026-12-06", "2026-12-07"):
            shutil.copy(f"{DATA}/reports/evening_{day}.md", f"{T}/reports/evening/{day}.md")
        for name in read(f"{DATA}/flow_note_names.txt").split():
            put(f"{T}/reports/flow/{name}", "")
        for f in os.listdir(f"{DATA}/handbacks"):
            put(f"{T}/work/{f[:-4]}/HANDBACK.txt", read(f"{DATA}/handbacks/{f}"))

    def duties(self, which):
        shutil.copy(f"{DATA}/team_duties_{which}.toml" if which != "none" else os.devnull, self.P["TEAM"])
        return self

    def write_ledger(self):
        put(self.P["LEDGER"], "time\tevent\tmember\ttask\tids\tdetail\n" + "\n".join(self.rows) + "\n")

    def drop_rows(self, *words):
        """Remove the ledger rows holding all these words (a planted fault)."""
        self.rows = [r for r in self.rows if not all(w in r for w in words)]
        self.write_ledger()
        return self

    def drop_where(self, fn):
        self.rows = [r for r in self.rows if not fn(r)]
        self.write_ledger()
        return self

    def add_rows(self, *rows):
        self.rows += list(rows)
        self.rows.sort()
        self.write_ledger()
        return self

    def keeper(self, *args):
        env = dict({k: v for k, v in os.environ.items() if not k.startswith("PROC_") or k == "PROC_SRC"},
                   PROC_NOW=self.now.strftime("%Y-%m-%dT%H:%M:%SZ"), PROC_OPS=f"{self.T}/ops",
                   PROC_INBOX=f"{self.T}/fake_inbox.py", PROC_PATHS_MAESTRO=f"{self.T}/paths.json",
                   PROC_DEFS=f"{self.T}/defs")
        r = subprocess.run([sys.executable, "-B", os.path.join(SRC, "proc_keeper.py"), *args], env=env, capture_output=True,
                           text=True, timeout=120)
        if r.returncode:
            raise RuntimeError(f"keeper rc {r.returncode}: {r.stderr[-400:]}")
        return r.stdout

    def at(self, s):
        self.now = at(s)
        return self

    def log(self):
        p = f"{self.T}/ops/log.tsv"
        return [x.split("\t") for x in read(p).splitlines()[1:]] if os.path.exists(p) else []

    def results(self, item):
        return [x[4] for x in self.log() if x[3] == item and not x[4].startswith(("FIX", "CASE"))]

    def last(self, item):
        r = self.results(item)
        return r[-1] if r else None

    def evidence(self, item):
        r = [x[5] for x in self.log() if x[3] == item and not x[4].startswith(("FIX", "CASE"))]
        return r[-1] if r else ""

    def cases(self):
        p = f"{self.T}/inbox.jsonl"
        return [json.loads(x) for x in read(p).splitlines()] if os.path.exists(p) else []

    def cases_to(self, who, word=""):
        return [c for c in self.cases() if c[1:3] == ["keeper", who] and word in c[3]]

    def done(self):
        shutil.rmtree(self.T, ignore_errors=True)


def check(case, name, cond, seen):
    RESULTS.append((case, name, bool(cond), str(seen)[:300]))


# ---------------------------------------------------------------- P1: the morning report
def c01_morning_real():
    """The real morning reports of 8 and 7 Dec, each with that day's duties: ok, no case."""
    w = World("2026-12-08T08:30:10Z", "morning8")
    w.keeper("run", "maestro", "P1")
    check("C01 morning", "8 Dec: D1 ok, 12 members each named, each with a goal",
          w.last("D1") == "ok" and MORNING_8 in w.evidence("D1") and "12 members" in w.evidence("D1"), w.evidence("D1"))
    check("C01 morning", "8 Dec: no case", not w.cases(), w.cases())
    v = World("2026-12-07T08:30:10Z", "morning7", duties="20261207_morning")
    v.keeper("run", "maestro", "P1")
    check("C01 morning", "7 Dec (its duties: no builder or tester yet): D1 ok", v.last("D1") == "ok" and MORNING_7 in
          v.evidence("D1"), v.evidence("D1"))
    u = World("2026-12-07T08:30:10Z", "morning7now")
    u.keeper("run", "maestro", "P1")
    check("C01 morning", "7 Dec's report against today's duties: builder and tester have no block",
          u.last("D1") == "MORNING_REPORT_INCOMPLETE" and "no ### block names builder, tester" in u.evidence("D1"),
          u.evidence("D1"))
    for x in (w, v, u):
        x.done()


def c02_morning_incomplete():
    """A goal taken out of Tidy's block, a whole Baker block taken out: each named, the case to maestro."""
    w = World("2026-12-08T08:30:10Z", "nogoal")
    p = f"{w.P['REPORTS']}/{MORNING_8}"
    text = read(p)
    head = text.index("### Tidy")
    nxt = text.index("\n### ", head + 1)
    put(p, text[:head] + "\n".join(x for x in text[head:nxt].splitlines() if "goal" not in x.lower()) + text[nxt:])
    w.keeper("run", "maestro", "P1")
    check("C02 incomplete", "Tidy's block with no goal: MORNING_REPORT_INCOMPLETE naming tidy only",
          w.last("D1") == "MORNING_REPORT_INCOMPLETE" and "the block of tidy sets no goal" in w.evidence("D1")
          and "no ### block" not in w.evidence("D1"), w.evidence("D1"))
    cs = w.cases_to("maestro", "MORNING_REPORT_INCOMPLETE")
    check("C02 incomplete", "one case to maestro, asking it to follow P5 and write reports/cases/",
          len(cs) == 1 and "P5" in cs[0][-1] and "reports/cases/MORNING_REPORT_INCOMPLETE_<UTC>.md" in cs[0][-1]
          and "ops/maestro/proposals" not in cs[0][-1], w.cases())
    v = World("2026-12-08T08:30:10Z", "noblock")
    p = f"{v.P['REPORTS']}/{MORNING_8}"
    text = read(p)
    head = text.index("### Baker")
    put(p, text[:head] + text[text.index("\n### ", head + 1) + 1:])
    v.keeper("run", "maestro", "P1")
    check("C02 incomplete", "no Baker block: MORNING_REPORT_INCOMPLETE naming baker", v.last("D1") == "MORNING_REPORT_INCOMPLETE"
          and "no ### block names baker" in v.evidence("D1"), v.evidence("D1"))
    w.done()
    v.done()


def c03_morning_missing():
    """No morning report: why, from the ledger; to maestro when Maestro is working, else to desk."""
    w = World("2026-12-08T08:30:10Z", "missing")
    os.remove(f"{w.P['REPORTS']}/{MORNING_8}")
    w.keeper("run", "maestro", "P1")
    ev = w.evidence("D1")
    check("C03 missing", "report gone, the duty's run done 07:37:48Z: MORNING_REPORT_MISSING to maestro; the other reports "
          "of 07:46-08:16Z (real first lines) are not taken for it", w.last("D1") == "MORNING_REPORT_MISSING"
          and "duty sent 2026-12-08T07:30:42Z (20261208T073042Z_schedule_d63ad0)" in ev
          and "run inbox-maestro-20261208T073244Z done 2026-12-08T07:37:48Z" in ev
          and len(w.cases_to("maestro", "MORNING_REPORT_MISSING")) == 1, (ev, w.cases()))
    v = World("2026-12-08T08:30:10Z", "missing_failed")
    os.remove(f"{v.P['REPORTS']}/{MORNING_8}")
    v.drop_where(lambda r: r.split("\t")[1] == "done" and "2026-12-08T07:30" <= r[:16] <= "2026-12-08T08:30")
    v.add_rows("2026-12-08T07:37:48Z\tfailed\tmaestro\tinbox-maestro-20261208T073244Z\t20261208T073042Z_schedule_d63ad0\trc 1")
    put(f"{v.P['WORK']}/inbox-maestro-20261208T073244Z/HANDBACK.txt", read(f"{DATA}/handbacks/inbox-maestro-20261207T190044Z.txt"))
    v.keeper("run", "maestro", "P1")
    ev = v.evidence("D1")
    check("C03 missing", "its run failed (out of turns) and no Maestro run ended well since 07:30: the case goes to desk",
          v.last("D1") == "MORNING_REPORT_MISSING" and "failed 2026-12-08T07:37:48Z: it ran out of its 40 turns" in ev
          and len(v.cases_to("desk", "MORNING_REPORT_MISSING")) == 1 and not v.cases_to("maestro"), (ev, v.cases()))
    u = World("2026-12-08T08:30:10Z", "missing_noduty")
    os.remove(f"{u.P['REPORTS']}/{MORNING_8}")
    u.drop_rows("duty morning_goals slot 2026-12-08")
    u.keeper("run", "maestro", "P1")
    check("C03 missing", "no duty line today (a halt): the evidence says so", u.last("D1") == "MORNING_REPORT_MISSING"
          and "no duty line for morning_goals since 07:30Z" in u.evidence("D1"), u.evidence("D1"))
    x = World("2026-12-08T08:30:10Z", "noduty_toml").duties("none")
    os.remove(f"{x.P['REPORTS']}/{MORNING_8}")
    x.keeper("run", "maestro", "P1")
    check("C03 missing", "team.toml has no morning duty: ok, no case", x.last("D1") == "ok" and not x.cases(), x.evidence("D1"))
    for y in (w, v, u, x):
        y.done()


# ---------------------------------------------------------------- P2: a note for every flow message
def c04_flow_real_miss():
    """The real miss of 8 Dec: the flow message of 10:15:30Z, taken by run 10:17-10:18Z, got no note."""
    w = World("2026-12-08T10:50:10Z", "flow")
    w.keeper("run", "maestro", "P2")
    ev = w.evidence("F1")
    check("C04 flow", "10:50: FLOW_NOTE_MISSING for 20261208T101530Z_inbox_7ff43b, its run and hand-back named",
          w.last("F1") == "FLOW_NOTE_MISSING" and "20261208T101530Z_inbox_7ff43b" in ev
          and "inbox-maestro-20261208T101733Z (done 2026-12-08T10:18:34Z)" in ev and "work/inbox-maestro-20261208T101733Z/HANDBACK.txt" in ev, ev)
    check("C04 flow", "only the messages of 09:20-10:20Z are read: 09:30 and 09:45 with their notes",
          "(with a note: 09:30Z -> 20261208T0933Z.md, 09:45Z -> 20261208T0947Z.md)" in ev, ev)
    check("C04 flow", "one case to maestro", len(w.cases_to("maestro", "FLOW_NOTE_MISSING")) == 1, w.cases())
    v = World("2026-12-08T09:50:10Z", "flow_ok")
    v.keeper("run", "maestro", "P2")
    check("C04 flow", "09:50: the four messages of 08:20-09:20Z each have a note: ok", v.last("F1") == "ok"
          and v.evidence("F1").startswith("4 flow message(s) with a note") and not v.cases(), v.evidence("F1"))
    u = World("2026-12-08T10:50:10Z", "flow_late_note")
    put(f"{u.P['REPORTS']}/flow/20261208T1046Z.md", "")
    u.keeper("run", "maestro", "P2")
    check("C04 flow", "a note written at 10:46Z (after the run ended) does not count for 10:15", u.last("F1") == "FLOW_NOTE_MISSING",
          u.evidence("F1"))
    x = World("2026-12-08T10:50:10Z", "flow_noted")
    put(f"{x.P['REPORTS']}/flow/20261208T1018Z.md", "")
    x.keeper("run", "maestro", "P2")
    check("C04 flow", "the same with a note at 10:18Z: ok", x.last("F1") == "ok" and not x.cases(), x.evidence("F1"))
    for y in (w, v, u, x):
        y.done()


def c05_flow_not_taken():
    """A flow message no run has finished is not P2's (M2 and M3 watch it)."""
    w = World("2026-12-08T10:50:10Z", "flow_open").drop_rows("inbox-maestro-20261208T101733Z", "\tdone\t")
    w.keeper("run", "maestro", "P2")
    check("C05 flow open", "the 10:15 message's run still open: ok, '1 not finished yet'", w.last("F1") == "ok"
          and "1 not finished yet" in w.evidence("F1") and not w.cases(), w.evidence("F1"))
    w.done()


# ---------------------------------------------------------------- P3: the evening recap
def c06_evening():
    """The real recap of 7 Dec marks every goal of that morning; taken away, a case; a goal unmarked, a case."""
    w = World("2026-12-07T20:30:10Z", "evening", duties="20261207_morning")
    w.keeper("run", "maestro", "P3")
    check("C06 evening", "7 Dec: E1 ok, the 10 goals of the morning marked", w.last("E1") == "ok"
          and "each of the 10 goals" in w.evidence("E1")
          and "archie, baker, doc, maestro, nitpick, pixel, scout, scribe, tally, tidy" in w.evidence("E1"), w.evidence("E1"))
    v = World("2026-12-07T20:30:10Z", "evening_missing", duties="20261207_morning")
    os.remove(f"{v.P['REPORTS']}/evening/2026-12-07.md")
    v.keeper("run", "maestro", "P3")
    ev = v.evidence("E1")
    check("C06 evening", "no recap: EVENING_RECAP_MISSING, both runs out of turns, then undelivered to desk",
          v.last("E1") == "EVENING_RECAP_MISSING" and "run inbox-maestro-20261207T190044Z failed 2026-12-07T19:03:58Z: it ran out "
          "of its 40 turns" in ev and "inbox-maestro-20261207T194557Z failed 2026-12-07T19:50:05Z: it ran out of its 40 turns" in ev
          and "undelivered: to desk after 2 tries" in ev, ev)
    check("C06 evening", "Maestro's runs after 19:50Z ended well: the case goes to maestro",
          len(v.cases_to("maestro", "EVENING_RECAP_MISSING")) == 1, v.cases())
    u = World("2026-12-07T20:30:10Z", "evening_unmarked", duties="20261207_morning")
    p = f"{u.P['REPORTS']}/evening/2026-12-07.md"
    lines = [x for x in read(p).splitlines() if "tidy" not in x.lower()]
    put(p, "\n".join(lines + ["| tidy | hourly reports, no new ask until openfiles can run | (not marked yet) |"]) + "\n")
    u.keeper("run", "maestro", "P3")
    check("C06 evening", "Tidy's goal with no mark: EVENING_RECAP_INCOMPLETE naming tidy, to maestro",
          u.last("E1") == "EVENING_RECAP_INCOMPLETE" and "for tidy, whose goals are in 20261207T073042Z_inbox.md" in u.evidence("E1")
          and len(u.cases_to("maestro", "EVENING_RECAP_INCOMPLETE")) == 1, (u.evidence("E1"), u.cases()))
    x = World("2026-12-06T20:30:10Z", "evening6", duties="20261207_morning")
    x.keeper("run", "maestro", "P3")
    check("C06 evening", "6 Dec (no morning report that day): ok on the recap alone", x.last("E1") == "ok"
          and "no morning report today" in x.evidence("E1"), x.evidence("E1"))
    for y in (w, v, u, x):
        y.done()


# ---------------------------------------------------------------- P4: Maestro's own runs
def c07_run_failed():
    """The real failures of 7 Dec: out of turns (to maestro), out of credit (to the owner); an hour later, ok."""
    w = World("2026-12-07T19:55:10Z", "failed_turns")
    w.keeper("run", "maestro", "P4")
    ev = w.evidence("M1")
    check("C07 failed", "19:55: RUN_FAILED for 19:03:58Z and 19:50:05Z, out of 40 turns, to maestro",
          w.last("M1") == "RUN_FAILED" and "inbox-maestro-20261207T190044Z failed 2026-12-07T19:03:58Z (rc 1): it ran out of its 40 turns" in ev
          and "inbox-maestro-20261207T194557Z failed 2026-12-07T19:50:05Z (rc 1): it ran out of its 40 turns; 1 message(s) went to desk" in ev
          and len(w.cases_to("maestro", "RUN_FAILED")) == 1, (ev, w.cases()))
    v = World("2026-12-07T15:55:10Z", "failed_credit")
    v.keeper("run", "maestro", "P4")
    ev = v.evidence("M1")
    check("C07 failed", "15:55: RUN_FAILED, the account's credit, to the owner (only he adds credit), never 19:03Z (after the clock)",
          v.last("M1") == "RUN_FAILED" and "the account's credit ran out" in ev and "19:03" not in ev
          and len(v.cases_to("owner", "RUN_FAILED")) == 1 and not v.cases_to("maestro"), (ev, v.cases()))
    check("C07 failed", "the owner's case says only he adds credit", v.cases_to("owner") and "Only the owner adds credit"
          in v.cases_to("owner")[0][-1], v.cases())
    u = World("2026-12-07T21:55:10Z", "failed_old")
    u.keeper("run", "maestro", "P4")
    check("C07 failed", "21:55: no failure in the last hour: ok", u.last("M1") == "ok" and not u.cases_to("maestro", "RUN_FAILED"),
          u.evidence("M1"))
    for y in (w, v, u):
        y.done()


def c08_mail_waiting():
    """A message waiting 70 min: MAIL_WAITING to desk with the held lines; the real longest wait (46 min): ok."""
    w = World("2026-12-08T10:31:55Z", "mail")
    put(f"{w.P['MAILBOX']}/20261208T092155Z_tester3_aaaaaa.md", "From: tester3\n")
    put(f"{w.P['MAILBOX']}/20261208T101000Z_labowner_bbbbbb.md", "From: labowner\n")
    w.keeper("run", "maestro", "P4")
    ev = w.evidence("M2")
    check("C08 mail", "70 min: MAIL_WAITING, 2 waiting, the oldest named, held 3 times in 3 h (08:30, 09:31, 10:31), no run open",
          w.last("M2") == "MAIL_WAITING" and "2 message(s)" in ev and "20261208T092155Z_tester3_aaaaaa.md waiting 70 min" in ev
          and "held by the start limit 3 time(s)" in ev and "08:30, 09:31, 10:31" in ev and "no Maestro run open" in ev, ev)
    check("C08 mail", "the case goes to desk (Maestro cannot take its own stuck mail)", len(w.cases_to("desk", "MAIL_WAITING")) == 1
          and not w.cases_to("maestro"), w.cases())
    v = World("2026-12-08T07:32:40Z", "mail46")
    put(f"{v.P['MAILBOX']}/20261208T064625Z_tester3_80b501.md", "From: tester3\n")    # the real longest wait: 46 min
    v.keeper("run", "maestro", "P4")
    check("C08 mail", "the real longest wait (46 min, 8 Dec 06:46-07:32Z): ok", v.last("M2") == "ok" and not v.cases_to("desk"),
          v.evidence("M2"))
    w.done()
    v.done()


def c09_run_hung():
    """A Maestro run open 40 min with its lock: RUN_HUNG to desk; without its lock, or at 20 min: ok."""
    start = "2026-12-08T10:40:00Z\tstart\tmaestro\tinbox-maestro-20261208T104000Z\t20261208T103406Z_labowner_8f8408\tpid 1"
    w = World("2026-12-08T11:20:10Z", "hung").add_rows(start)
    os.makedirs(f"{w.P['LOCKS']}/maestro.lock")
    w.keeper("run", "maestro", "P4")
    check("C09 hung", "40 min with its lock: RUN_HUNG to desk", w.last("M3") == "RUN_HUNG" and "open 40 min" in w.evidence("M3")
          and len(w.cases_to("desk", "RUN_HUNG")) == 1, (w.evidence("M3"), w.cases()))
    v = World("2026-12-08T11:20:10Z", "hung_nolock").add_rows(start)
    v.keeper("run", "maestro", "P4")
    check("C09 hung", "no lock: ok (the run ended without its done line)", v.last("M3") == "ok" and not v.cases(), v.evidence("M3"))
    u = World("2026-12-08T11:00:10Z", "hung_20").add_rows(start)
    os.makedirs(f"{u.P['LOCKS']}/maestro.lock")
    u.keeper("run", "maestro", "P4")
    check("C09 hung", "20 min with its lock: ok", u.last("M3") == "ok", u.evidence("M3"))
    for y in (w, v, u):
        y.done()


def c10_clock():
    """Through 8 Dec: P1 once at 08:30, P2 at each :50, P3 once at 20:30, P4 at each :55; nothing before its time."""
    w = World("2026-12-08T08:29:10Z", "clock")
    for t in ("08:29", "08:30", "08:31", "08:50", "08:51", "08:55", "09:50", "09:55", "20:29", "20:30", "20:31"):
        w.at(f"2026-12-08T{t}:10Z").keeper("tick")
    ran = sorted({(x[0][11:16], x[2]) for x in w.log() if not x[4].startswith(("FIX", "CASE"))})
    want = [("08:30", "P1"), ("08:50", "P2"), ("08:55", "P4"), ("09:50", "P2"), ("09:55", "P4"), ("20:30", "P3")]
    check("C10 clock", "P1 once at 08:30, P2 at :50, P4 at :55, P3 once at 20:30; nothing before its time, nothing twice",
          ran == want, ran)
    w.done()


def c11_broken():
    """No ledger: every check that needs it says CHECK_BROKE (a case), never ok."""
    w = World("2026-12-08T10:55:10Z", "broken")
    os.remove(w.P["LEDGER"])
    w.keeper("run", "maestro", "P4")
    check("C11 broken", "M1 and M3: CHECK_BROKE, one case each day", w.last("M1") == "CHECK_BROKE" and w.last("M3") == "CHECK_BROKE"
          and len(w.cases_to("maestro", "CHECK_BROKE")) == 1, (w.results("M1"), w.results("M3"), w.cases()))
    w.done()


CASES = [c01_morning_real, c02_morning_incomplete, c03_morning_missing, c04_flow_real_miss, c05_flow_not_taken, c06_evening,
         c07_run_failed, c08_mail_waiting, c09_run_hung, c10_clock, c11_broken]

MUTANTS = [   # (file, old, new, what it breaks)
    ("seats/maestro.py", "RUN_MAX_MIN = 30 ", "RUN_MAX_MIN = 3000 ", "a hung run never seen"),
    ("seats/maestro.py", "MAIL_MAX_MIN = 60 ", "MAIL_MAX_MIN = 30 ", "the real 46-min wait called stuck"),
    ("seats/maestro.py", "if mins > RUN_MAX_MIN and os.path.isdir(lock):", "if mins > RUN_MAX_MIN:", "a run with no lock called hung"),
    ("seats/maestro.py", 'to="owner" if "credit" in kinds else "maestro"', 'to="maestro"', "a credit stop sent to maestro"),
    ("seats/maestro.py", 'if text.startswith("# Morning report"):', "if True:", "any report taken for the morning report"),
    ("seats/maestro.py", 'named(m, h) and re.search(r"goal", h + b, flags=re.I) for h, b in heads)]',
     "named(m, h) for h, b in heads)]", "a block with no goal accepted"),
    ("seats/maestro.py", '            if named(m, head) and re.search(r"goal", head + body, flags=re.I):',
     "            if named(m, head) and False:", "the recap judged against no goals"),
    ("seats/maestro.py", "if not any(named(m, h) for h, _ in heads)]", "if False]", "a missing member block not seen"),
    ("seats/maestro.py", "n = [name for when, name in notes if start <= when <= end]",
     "n = [name for when, name in notes if start <= when]", "a later note counted for an earlier message"),
    ("seats/maestro.py", 'r[4] not in ("", "-") and lo < at(r[0]) <= hi]', 'r[4] not in ("", "-") and at(r[0]) <= hi]',
     "old flow messages read again every hour"),
    ("seats/maestro.py", '    return any(v[1] and v[1][1] == "done" and at(v[0][0]) >= since for v in runs(rows).values())',
     "    return True", "a case for a stopped Maestro sent to Maestro"),
    ("seats/maestro.py", '                if at(r[0]) <= c["t"]:\n                    out.append(r)',
     '                out.append(r)', "ledger lines after the clock read"),
    ("seats/maestro.py", r'and re.search(r"\b(met|unknown)\b", ln, flags=re.I)', "", "an unmarked goal taken as marked"),
    ("seats/maestro.py", 'and r[2] == "maestro" and at(r[0]) > lo]', 'and r[2] == "maestro"]', "an old failure read every hour"),
    ("seats/maestro.py", 'return {"ok": False, "failure": name, "evidence": ev, "to": to, "ask": ask}',
     'return {"ok": False, "failure": name, "evidence": ev, "to": to}', "the case asks Maestro to write where it may not"),
    ("seats/maestro.py", 'done = [v for v in carriers(rows, r[4]) if v[1] and v[1][1] == "done"]',
     "done = [v for v in carriers(rows, r[4])]", "a flow message still being worked on judged"),
    ("seats/maestro.py", "    with open(c[\"P\"][\"LEDGER\"], encoding=\"utf-8\", errors=\"replace\") as fh:\n        for ln in fh:",
     "    for ln in (open(c[\"P\"][\"LEDGER\"], encoding=\"utf-8\", errors=\"replace\") if os.path.exists(c[\"P\"][\"LEDGER\"]) else []):\n        if True:",
     "a missing ledger read as empty (all ok)"),
    ("proc_keeper.py", 'to = r.get("to") or seat', "to = seat", "every case to the seat itself"),
]


def run_cases():
    RESULTS.clear()
    for f in CASES:
        try:
            f()
        except Exception as e:  # a case that crashes is a failed check
            RESULTS.append((f.__name__, "ran without crashing", False, f"{type(e).__name__}: {e}"))
    return list(RESULTS)


def main(argv):
    t0 = time.time()
    res = run_cases()
    out = [f"PROC DRILL (Maestro) {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%dT%H:%M:%SZ}, keeper source {SRC}",
           "Each case: a temp world seeded from the real files of 6-8 Dec (Maestro's 416 ledger lines, the morning reports of",
           "7 and 8 Dec, the recaps of 6 and 7 Dec, every crew report's first line, the 86 flow note names, five hand-backs,",
           "the team's duty rows); one planted failure; the real keeper run with the clock set; a fake inbox.", ""]
    for case, name, good, seen in res:
        out.append(f"{'PASS' if good else 'FAIL'}  {case}: {name}" + ("" if good else f"   seen: {seen}"))
    npass = sum(r[2] for r in res)
    out.append(f"\n{npass} of {len(res)} checks pass, {time.time() - t0:.1f} s")
    ok = npass == len(res)
    if "--mutants" in argv and ok:
        out.append("\nMUTANTS (each breaks the keeper once; the drill must fail on each):")
        caught = 0
        for f, old, new, what in MUTANTS:
            m = tempfile.mkdtemp(prefix="proc_mutant_maestro_")
            shutil.copytree(SRC, f"{m}/proc", ignore=shutil.ignore_patterns("__pycache__"))
            p = f"{m}/proc/{f}"
            text = read(p)
            if text.count(old) != 1:
                out.append(f"  NOT APPLIED  {what} ({f}: text not found once)")
                shutil.rmtree(m)
                continue
            put(p, text.replace(old, new))
            r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "proc_drill_maestro.py")], env=dict(os.environ,
                               PROC_SRC=f"{m}/proc", PROC_DRILL_NO_PROOF="1"), capture_output=True, text=True, timeout=600)
            fails = [x for x in r.stdout.splitlines() if x.startswith("FAIL")]
            caught += bool(fails)
            out.append(f"  {'CAUGHT' if fails else 'MISSED'}  {what}: " + (fails[0][6:120] if fails else "every check passed"))
            shutil.rmtree(m)
        out.append(f"{caught} of {len(MUTANTS)} mutants caught")
        ok = ok and caught == len(MUTANTS)
    text = "\n".join(out) + "\n"
    print(text)
    if not os.environ.get("PROC_DRILL_NO_PROOF"):
        p = os.path.join(LAB, "testlab", "proofs", f"PROC_DRILL_MAESTRO_{datetime.datetime.now(datetime.timezone.utc):%Y%m%dT%H%M%SZ}.txt")
        put(p, text)
        print(f"proof: {p}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
