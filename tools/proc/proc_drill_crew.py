#!/usr/bin/env python3
"""The procedure keeper's drill for the crew members with the shared checks: scribe, tally, nitpick, archie, doc, scout,
pixel (lab owner, TESTLAB seat, 8 Dec 2026).

.

Each case builds a temp world seeded from REAL files of 6-8 Dec 2026 (tools/proc/drill_data/crew/): the 271 ledger
lines of these seven members (6 Dec 11:50Z to 8 Dec 12:00Z), their duty rows of team.toml, the names of Scribe's 64
notes, and real hand-backs (a run out of its 40 turns, a run stopped by the account's credit). It plants one failure (or
none), runs the real keeper with the clock set, and checks what it did: which check failed, why, what the fix did and
who got the case. The inbox is a fake that writes down what it was asked to send. Nothing outside the temp folder is
written.

  python3 -B tools/proc/proc_drill_crew.py              all cases; proof in testlab/proofs/PROC_DRILL_CREW_<UTC>.txt
  python3 -B tools/proc/proc_drill_crew.py --mutants    also breaks the keeper on purpose, once per mutant (4 at a time)
  PROC_SRC=<folder>                                     run the keeper from another copy of tools/proc
"""
import concurrent.futures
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
DATA = os.path.join(HERE, "drill_data", "crew")
MEMBERS = ("scribe", "tally", "nitpick", "archie", "doc", "scout", "pixel")
RESULTS = []
TURNS = "inbox-maestro-20261207T190044Z.txt"       # a real hand-back: "Reached max turns (40)"
CREDIT = "inbox-maestro-20261207T154007Z.txt"      # a real hand-back: "Credit balance is too low"


def at(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


def put(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def touch(p, when):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if not os.path.exists(p):
        put(p, "x\n")
    ts = at(when).timestamp()
    os.utime(p, (ts, ts))


class World:
    """The real ledger and files of the seven members as they were at the clock."""

    def __init__(self, now, label):
        self.now = at(now)
        self.T = T = tempfile.mkdtemp(prefix=f"proc_drill_crew_{label}_")
        put(f"{T}/fake_inbox.py", f'import sys, json\nopen("{T}/inbox.jsonl", "a").write(json.dumps(sys.argv[1:]) + "\\n")\n'
                                  'print("sent 20261208T000000Z_keeper_fake01")\n')
        os.makedirs(f"{T}/defs")
        for m in MEMBERS:
            shutil.copy(os.path.join(SRC, "procedures", f"{m}.toml"), f"{T}/defs/{m}.toml")
            P = {"LEDGER": f"{T}/LEDGER.tsv", "WORK": f"{T}/work", "BOX": f"{T}/box/{m}", "LOCKS": f"{T}/locks",
                 "TEAM": f"{T}/team.toml", "INBOX": f"{T}/fake_inbox.py", "OPS": f"{T}/opsm/{m}", "LESSONS": f"{T}/lessons",
                 "LAB": T}
            put(f"{T}/paths_{m}.json", json.dumps(P))
            os.makedirs(P["BOX"], exist_ok=True)
        os.makedirs(f"{T}/locks")
        shutil.copy(f"{DATA}/team_duties_20261208.toml", f"{T}/team.toml")
        self.rows = read(f"{DATA}/ledger_crew_20261206_08.tsv").splitlines()
        self.write_ledger()
        for name in read(f"{DATA}/scribe_note_names.txt").split():
            put(f"{T}/opsm/scribe/{name}", "")
        put(f"{T}/lessons/LESSONS.md", "# Lessons\n\n- L-001 | 2026-12-07 | keeper | keep | provisional | x | evidence: "
                                       "ops/tidy/receipts/PURGE_20261207T165617Z.tsv | from: 1 run\n")

    def write_ledger(self):
        put(f"{self.T}/LEDGER.tsv", "time\tevent\tmember\ttask\tids\tdetail\n" + "\n".join(self.rows) + "\n")

    def ledger_now(self):
        return read(f"{self.T}/LEDGER.tsv").splitlines()[1:]

    def drop_rows(self, *words):
        self.rows = [r for r in self.ledger_now() if not all(w in r for w in words)]
        self.write_ledger()
        return self

    def add_rows(self, *rows):
        self.rows = sorted(self.ledger_now() + list(rows))
        self.write_ledger()
        return self

    def handback(self, task, real):
        put(f"{self.T}/work/{task}/HANDBACK.txt", read(f"{DATA}/handbacks/{real}"))
        return self

    def keeper(self, *args):
        env = dict({k: v for k, v in os.environ.items() if not k.startswith("PROC_") or k == "PROC_SRC"},
                   PROC_NOW=self.now.strftime("%Y-%m-%dT%H:%M:%SZ"), PROC_OPS=f"{self.T}/ops",
                   PROC_INBOX=f"{self.T}/fake_inbox.py", PROC_DEFS=f"{self.T}/defs",
                   **{f"PROC_PATHS_{m.upper()}": f"{self.T}/paths_{m}.json" for m in MEMBERS})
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

    def results(self, seat, item):
        return [x[4] for x in self.log() if x[1] == seat and x[3] == item and not x[4].startswith(("FIX", "CASE"))]

    def last(self, seat, item):
        r = self.results(seat, item)
        return r[-1] if r else None

    def evidence(self, seat, item):
        r = [x[5] for x in self.log() if x[1] == seat and x[3] == item and not x[4].startswith(("FIX", "CASE"))]
        return r[-1] if r else ""

    def fixes(self, seat):
        return [x for x in self.log() if x[1] == seat and x[4].startswith("FIX")]

    def sent(self):
        p = f"{self.T}/inbox.jsonl"
        return [json.loads(x) for x in read(p).splitlines()] if os.path.exists(p) else []

    def cases_to(self, who, word=""):
        return [c for c in self.sent() if c[1:3] == ["keeper", who] and word in c[3] and not c[3].startswith("duty again")]

    def resends(self, who):
        return [c for c in self.sent() if c[1:3] == ["keeper", who] and c[3].startswith("duty again")]

    def done(self):
        shutil.rmtree(self.T)


def check(case, name, good, seen=""):
    RESULTS.append((case, name, bool(good), seen))


def run_row(t, member, task, mid, end="done", end_t=None):
    rows = [f"{t}\tstart\t{member}\t{task}\t{mid}\tpid 1"]
    if end:
        rows.append(f"{end_t or t}\t{end}\t{member}\t{task}\t{mid}\t" + ("-" if end == "done" else "rc=1"))
    return rows


# ---------------------------------------------------------------- cases
def c01_real_evening_ok():
    """7 Dec 20:50Z, the real files: Scribe, Tally, Nitpick and Archie did their day; every check ok, nothing sent."""
    w = World("2026-12-07T20:50:00Z", "ok")
    res = {}
    for m, procs in (("scribe", "C1 C2 C3 C4"), ("tally", "C1 C2 C3 C4"), ("nitpick", "C1 C2 C3 C4"),
                     ("archie", "C1 C2 C3 C4 C5 C6 C7 C8 C9")):
        for p in procs.split():
            w.keeper("run", m, p)
        res[m] = sorted({x[4] for x in w.log() if x[1] == m})
    good = all(v == ["ok"] for v in res.values()) and not w.sent()
    check("C01 real day ok", "the four members that did their 7 Dec: every check ok, nothing sent", good, (res, w.sent()))
    w.done()


def c02_missed_review_sent_again():
    """7 Dec 18:50Z: Doc's review slot was missed (the halt, real line 18:45:15Z): the keeper sends the duty again."""
    w = World("2026-12-07T18:50:00Z", "resend")
    w.keeper("tick")
    rs = w.resends("doc")
    led = [r for r in w.ledger_now() if "\tresent\tdoc\t" in r]
    good = (w.last("doc", "R4") == "DUTY_NOT_DONE" and "missed" in w.evidence("doc", "R4") and len(rs) == 1
            and "evening_review_doc" in rs[0][3] and "Evening review of your day" in rs[0][5] and len(led) == 1
            and not w.cases_to("maestro"))
    check("C02 missed review", "Doc's missed 7 Dec review is sent again by the keeper, with the duty's text; no case yet",
          good, (w.last("doc", "R4"), rs, led, w.cases_to("maestro")))
    w.done()


def c03_resent_then_done():
    """The resent duty is taken by a run that ends well: the next hour C2 is ok and does not run again that day."""
    w = World("2026-12-07T18:50:00Z", "resent_done")
    w.keeper("tick")
    mid = [r for r in w.ledger_now() if "\tresent\tdoc\t" in r][0].split("\t")[4]
    w.add_rows(*run_row("2026-12-07T18:51:00Z", "doc", "inbox-doc-20261207T185100Z", mid, end_t="2026-12-07T18:53:00Z"))
    w.at("2026-12-07T19:50:00Z").keeper("tick")
    w.at("2026-12-07T20:50:00Z").keeper("tick")
    r4 = w.results("doc", "R4")
    docs = w.cases_to("maestro", "doc: ")        # (scout's real 7 Dec miss is sent again and then a case: right, not Doc's)
    good = r4 == ["DUTY_NOT_DONE", "ok"] and not docs and len(w.resends("doc")) == 1
    check("C03 resent then done", "the resent review, done by a run, counts; C2 stops for the day", good, (r4, docs))
    w.done()


def c04_resent_still_not_done():
    """Nothing takes the resent duty: an hour later the fix has run out (1 a day) and maestro gets one case."""
    w = World("2026-12-07T18:50:00Z", "resent_not")
    w.keeper("tick")
    w.at("2026-12-07T19:50:00Z").keeper("tick")
    w.at("2026-12-07T20:50:00Z").keeper("tick")
    cs = w.cases_to("maestro", "doc: DUTY_NOT_DONE")
    good = (len(w.resends("doc")) == 1 and len(cs) == 1 and "doc" in cs[0][3] and "sent again by the keeper" in cs[0][5]
            and "C6" in cs[0][5])
    check("C04 resent not done", "one resend only; then one case to maestro naming the resend", good,
          (len(w.resends("doc")), [c[3] for c in cs]))
    w.done()


def c05_learnings_gap():
    """7 Dec 19:30:18Z, real: "Doc worked today and sent Archie no learnings": at 19:45 Doc gets a case."""
    w = World("2026-12-07T19:45:00Z", "learn")
    w.keeper("run", "doc", "C3")
    cs = w.cases_to("doc", "LEARNINGS_NOT_SENT")
    w.keeper("run", "tally", "C3")
    good = len(cs) == 1 and "sent Archie no learnings" in cs[0][5] and "archie" in cs[0][5] and w.last("tally", "R5") == "ok"
    check("C05 learnings gap", "the real gap of 7 Dec is a case for Doc; Tally, with no gap, ok", good,
          (cs, w.last("tally", "R5")))
    w.done()


def c06_run_failed():
    """A Scribe run that ran out of its turns (a real hand-back): with a later good run the case goes to Scribe, with
    none to maestro."""
    w = World("2026-12-08T09:30:00Z", "failed")
    w.add_rows(*run_row("2026-12-08T09:10:00Z", "scribe", "inbox-scribe-20261208T091000Z", "m1", end="failed",
                        end_t="2026-12-08T09:14:00Z"))
    w.handback("inbox-scribe-20261208T091000Z", TURNS)
    w.keeper("run", "scribe", "C1")
    a = w.cases_to("maestro", "RUN_FAILED")
    w.add_rows(*run_row("2026-12-08T09:20:00Z", "scribe", "inbox-scribe-20261208T092000Z", "m2", end_t="2026-12-08T09:22:00Z"))
    w.at("2026-12-08T09:31:00Z")
    w2 = World("2026-12-08T09:30:00Z", "failed2")
    w2.rows = w.ledger_now()
    w2.write_ledger()
    w2.handback("inbox-scribe-20261208T091000Z", TURNS)
    w2.keeper("run", "scribe", "C1")
    b = w2.cases_to("scribe", "RUN_FAILED")
    good = (len(a) == 1 and "40 turns" in a[0][5] and len(b) == 1 and "ended well" in b[0][5]
            and w.last("scribe", "R1") == "RUN_FAILED")
    check("C06 run failed", "a failed run: case to maestro while no run ended well since, to Scribe once one did", good,
          ([c[3] for c in a], [c[3] for c in b]))
    w.done()
    w2.done()


def c07_credit_to_owner():
    """A run stopped by the account's credit (real hand-back): only the owner adds credit, so the case is the owner's."""
    w = World("2026-12-08T09:30:00Z", "credit")
    w.add_rows(*run_row("2026-12-08T09:10:00Z", "tally", "inbox-tally-20261208T091000Z", "m1", end="failed",
                        end_t="2026-12-08T09:11:00Z"))
    w.handback("inbox-tally-20261208T091000Z", CREDIT)
    w.keeper("run", "tally", "C1")
    cs = w.cases_to("owner", "RUN_FAILED")
    good = len(cs) == 1 and "credit" in cs[0][5] and not w.cases_to("tally") and not w.cases_to("maestro")
    check("C07 credit", "a run stopped by credit: one case, to the owner only", good, [c[2:4] for c in w.sent()])
    w.done()


def c08_mail_waiting():
    """A message 90 min in Pixel's inbox: maestro gets MAIL_WAITING; one 30 min old is ok."""
    w = World("2026-12-08T11:00:00Z", "mail")
    put(f"{w.T}/box/pixel/20261208T103000Z_owner_aaaaaa.md", "x")
    w.keeper("run", "pixel", "C1")
    first = w.last("pixel", "R2")
    put(f"{w.T}/box/pixel/20261208T093000Z_owner_bbbbbb.md", "x")
    w.keeper("run", "pixel", "C1")
    cs = w.cases_to("maestro", "MAIL_WAITING")
    good = first == "ok" and w.last("pixel", "R2") == "MAIL_WAITING" and len(cs) == 1 and "90 min" in cs[0][5]
    check("C08 mail waiting", "30 min ok; 90 min is a case for maestro", good, (first, [c[5][:160] for c in cs]))
    w.done()


def c09_run_hung():
    """A Nitpick run open 45 min with its lock: RUN_HUNG to maestro; without the lock (it ended, the row is late) ok."""
    w = World("2026-12-08T11:00:00Z", "hung")
    w.add_rows(*run_row("2026-12-08T10:15:00Z", "nitpick", "inbox-nitpick-20261208T101500Z", "m1", end=None))
    w.keeper("run", "nitpick", "C1")
    first = w.last("nitpick", "R3")
    os.makedirs(f"{w.T}/locks/nitpick.lock")
    w.keeper("run", "nitpick", "C1")
    cs = w.cases_to("maestro", "RUN_HUNG")
    good = first == "ok" and w.last("nitpick", "R3") == "RUN_HUNG" and len(cs) == 1 and "45 min" in cs[0][5]
    check("C09 run hung", "an open run without its lock ok; with its lock after 45 min a case for maestro", good,
          (first, w.last("nitpick", "R3")))
    w.done()


def c10_scribe_hourly():
    """Scribe's hourly live check: the 20:02 run dropped -> DUTY_NOT_DONE and the duty sent again; the run there but the
    newest note 2 h old -> LIVE_NOTE_MISSING to Scribe."""
    w = World("2026-12-07T20:40:00Z", "hourly")
    w.drop_rows("inbox-scribe-20261207T200250Z")
    w.keeper("run", "scribe", "C4")
    a = (w.last("scribe", "S1"), len(w.resends("scribe")))
    w2 = World("2026-12-07T20:40:00Z", "hourly2")
    for n in os.listdir(f"{w2.T}/opsm/scribe"):
        if n >= "20261207T1830":
            os.remove(f"{w2.T}/opsm/scribe/{n}")
    w2.keeper("run", "scribe", "C4")
    cs = w2.cases_to("scribe", "LIVE_NOTE_MISSING")
    good = a == ("DUTY_NOT_DONE", 1) and w2.last("scribe", "S1") == "LIVE_NOTE_MISSING" and len(cs) == 1
    check("C10 scribe hourly", "a lost hourly run is sent again; a run with no fresh note is a case for Scribe", good,
          (a, w2.last("scribe", "S1"), w2.evidence("scribe", "S1")[:200]))
    w.done()
    w2.done()


def c11_tally_recount():
    """A study's REPORT.md 3 h old with no recount sheet: a case for Tally; a sheet written before the report does not
    count; one written after it does; a report with no QUESTION.md is not a study."""
    w = World("2026-12-08T12:00:00Z", "tally")
    touch(f"{w.T}/work/s1-flush/QUESTION.md", "2026-12-08T06:00:00Z")
    touch(f"{w.T}/work/s1-flush/checks/tally_20261208.md", "2026-12-08T08:00:00Z")
    touch(f"{w.T}/work/s1-flush/REPORT.md", "2026-12-08T09:00:00Z")
    touch(f"{w.T}/work/ty9-trap/REPORT.md", "2026-12-08T09:00:00Z")
    w.keeper("run", "tally", "C4")
    a = (w.last("tally", "T1"), w.evidence("tally", "T1"))
    cs = w.cases_to("tally", "RECOUNT_MISSING")
    touch(f"{w.T}/work/s1-flush/checks/tally_20261208b.md", "2026-12-08T10:00:00Z")
    w.at("2026-12-08T13:20:00Z").keeper("run", "tally", "C4")
    good = (a[0] == "RECOUNT_MISSING" and "s1-flush" in a[1] and "ty9-trap" not in a[1] and len(cs) == 1
            and "recount.py" in cs[0][5] and w.last("tally", "T1") == "ok")
    check("C11 tally recount", "a report without a later recount is a case for Tally; the recount after it clears it",
          good, (a, w.last("tally", "T1")))
    w.done()


def c12_nitpick():
    """A study's QUESTION.md not read cold, and its REPORT.md not checked: one failure each, both for Nitpick."""
    w = World("2026-12-08T12:00:00Z", "nitpick")
    touch(f"{w.T}/work/s2-ofi/QUESTION.md", "2026-12-08T07:00:00Z")
    touch(f"{w.T}/work/s2-ofi/REPORT.md", "2026-12-08T09:00:00Z")
    touch(f"{w.T}/work/s2-ofi/checks/nitpick_question_20261208.md", "2026-12-08T09:30:00Z")   # after the question
    w.keeper("run", "nitpick", "C4")
    a = (w.last("nitpick", "N1"), w.last("nitpick", "N2"))
    os.remove(f"{w.T}/work/s2-ofi/checks/nitpick_question_20261208.md")
    w.at("2026-12-08T13:22:00Z").keeper("run", "nitpick", "C4")
    b = w.last("nitpick", "N1")
    good = a == ("ok", "REPORT_NOT_CHECKED") and b == "QUESTION_NOT_READ" and len(w.cases_to("nitpick")) == 2
    check("C12 nitpick", "the question-read sheet does not count as the report's check; each missing one is a case", good,
          (a, b, [c[3] for c in w.sent()]))
    w.done()


def c13_archie_close():
    """A closed study whose lessons are not in lessons/LESSONS.md: a case for Archie; filed, ok."""
    w = World("2026-12-08T12:00:00Z", "archie")
    touch(f"{w.T}/work/s3-gap/QUESTION.md", "2026-12-07T07:00:00Z")
    touch(f"{w.T}/work/s3-gap/CLOSE.md", "2026-12-08T08:00:00Z")
    w.keeper("run", "archie", "C4")
    a = w.last("archie", "A1")
    with open(f"{w.T}/lessons/LESSONS.md", "a") as fh:
        fh.write("- L-002 | 2026-12-08 | doc | keep | provisional | y | evidence: work/s3-gap/CLOSE.md | from: 1 run\n")
    w.at("2026-12-08T13:24:00Z").keeper("run", "archie", "C4")
    good = a == "CLOSE_NOT_FILED" and w.last("archie", "A1") == "ok" and len(w.cases_to("archie", "CLOSE_NOT_FILED")) == 1
    check("C13 archie close", "a closed study's lessons not filed is a case for Archie; filed, ok", good,
          (a, w.last("archie", "A1")))
    w.done()


def c16_archie_sweep():
    """9 Dec 2026 (every new learning, not at night). No notebook read: SWEEP_INCOMPLETE. Two new entries:
    a batch, NOT_CURATED, the batch sent to Archie 4 times (no case); all curated: NOT_TESTED, finish.py started on its own
    (no case); batch closed: a new sweep finds nothing new: ok; a new entry later: a new batch."""
    SW = os.path.join(LAB, "tools", "archie", "sweep.py")
    w = World("2026-12-10T04:15:00Z", "sweepnone")
    put(f"{w.T}/tools/archie/sweep.py", read(SW))
    os.makedirs(f"{w.T}/.claude/agent-memory")
    w.keeper("run", "archie", "C5")
    seen = [w.last("archie", "A2")]
    w.done()
    w = World("2026-12-10T04:15:00Z", "sweepflow")
    put(f"{w.T}/tools/archie/sweep.py", read(SW))
    put(f"{w.T}/.claude/agent-memory/tester/MEMORY.md", "# notes\n\n- 2026-12-10: the first entry of the tester, long enough\n"
        "- 2026-12-10: the second entry of the tester, long enough\n")
    with open(f"{w.T}/team.toml", "a") as fh:
        fh.write("\n")
    w.keeper("run", "archie", "C5")
    seen.append(w.last("archie", "A2"))
    D = f"{w.T}/work/archie/20261210T0415"
    sent = read(f"{w.T}/inbox.jsonl").splitlines() if os.path.exists(f"{w.T}/inbox.jsonl") else []
    resent = (sum("archie" in x and "20261210T0415" in x for x in sent) == 1 and not w.cases_to("archie", "NOT_CURATED")
              and os.path.exists(f"{D}/CANDIDATES.tsv"))
    put(f"{w.T}/box/archie/m.md", "waiting")          # a message waits: the next check sends nothing more
    w.at("2026-12-10T04:30:00Z").keeper("run", "archie", "C6")
    sent_b = read(f"{w.T}/inbox.jsonl").splitlines()
    resent = resent and len(sent_b) == len(sent)
    os.remove(f"{w.T}/box/archie/m.md")
    ids = [x.split("\t")[0] for x in read(f"{D}/CANDIDATES.tsv").splitlines()[1:]]
    put(f"{D}/CURATED.tsv", "cand_id\tdecision\n" + "".join(f"{i}\tNOTEBOOK ONLY\n" for i in ids))
    put(f"{w.T}/tools/archie/finish.py", "import sys, json, os\nd = sys.argv[1]\n"
        "ids = [x.split('\\t')[0] for x in open(d + '/CANDIDATES.tsv').read().splitlines()[1:]]\n"
        "json.dump({'seen': {i: {} for i in ids}}, open(os.path.dirname(d) + '/sweep_state.json', 'w'))\n"
        "open(d + '/DONE.txt', 'w').write('committed\\n')\n")
    w.at("2026-12-10T05:15:00Z").keeper("run", "archie", "C5")
    seen.append(w.last("archie", "A2"))
    for _ in range(200):
        if os.path.exists(f"{D}/DONE.txt"):
            break
        time.sleep(0.1)
    started = os.path.exists(f"{D}/DONE.txt") and not w.cases_to("archie", "NOT_TESTED")
    w.at("2026-12-10T06:15:00Z").keeper("run", "archie", "C5")
    seen.append(w.last("archie", "A2"))
    with open(f"{w.T}/.claude/agent-memory/tester/MEMORY.md", "a") as fh:
        fh.write("- 2026-12-10: a third entry written later in the day\n")
    w.at("2026-12-10T07:15:00Z").keeper("run", "archie", "C5")
    seen.append(w.last("archie", "A2"))
    new3 = len(read(f"{w.T}/work/archie/20261210T0715/CANDIDATES.tsv").splitlines()) == 2
    w.done()
    check("C16 archie batches", "no notebook: a case; two new entries: a batch sent 4 times; curated: tests started; "
          "closed: nothing new, ok; one more entry: a batch of one", seen == ["SWEEP_INCOMPLETE", "NOT_CURATED", "NOT_TESTED",
          "ok", "NOT_CURATED"] and resent and started and new3, (seen, resent, started, new3))


def c17_archie_cleanup():
    """9 Dec 2026: the weekly clean-up. A weekday: nothing. Sunday: the audit; items left: sent to Archie (no case); all
    decided: pages.py apply started on its own (no case); closed: ok until next Sunday."""
    PG = os.path.join(LAB, "tools", "archie")
    w = World("2026-12-09T10:40:00Z", "cleanwk")
    w.keeper("run", "archie", "C9")
    seen = [w.last("archie", "A3")]
    w.done()
    w = World("2026-12-13T03:40:00Z", "cleansun")
    for f in ("pages.py", "curate_check.py"):
        put(f"{w.T}/tools/archie/{f}", read(os.path.join(PG, f)))
    # 9 Dec 2026 evening: the lessons live in one table (lessons/LESSONS.tsv), written only by tools/crew/lessons.py; the pages
    # are printed from it. The two rows go into the table, and the page is printed.
    put(f"{w.T}/tools/crew/lessons.py", read(os.path.join(LAB, "tools", "crew", "lessons.py")))
    os.makedirs(f"{w.T}/lessons", exist_ok=True)
    import importlib.util
    sp = importlib.util.spec_from_file_location("drill_lessons", f"{w.T}/tools/crew/lessons.py")
    L = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(L)
    for i, why, rule, held in (("CL01", "x", "read a file before you write over it with Write", "P"),
                               ("CA001", "y", "read a file before you write over it with the Write tool", "W")):
        L.new_page_row("CODING", "Coding", i, why, rule, held, ld=f"{w.T}/lessons", pd=f"{w.T}/docs")
    w.keeper("run", "archie", "C9")
    seen.append(w.last("archie", "A3"))
    D = f"{w.T}/work/archie/cleanup_20261213"
    sent = read(f"{w.T}/inbox.jsonl").splitlines() if os.path.exists(f"{w.T}/inbox.jsonl") else []
    sent_ok = sum("weekly clean-up" in x for x in sent) == 1 and not w.cases_to("archie", "CLEANUP_NOT_DECIDED")
    put(f"{D}/DECIDED.tsv", "item_id\tdecision\tids\tnew_rule\ttopic\tapplies_to\twhy\nS001\tKEEP\tCL01,CA001\t\t\t\tx\n")
    w.at("2026-12-13T04:40:00Z").keeper("run", "archie", "C9")
    seen.append(w.last("archie", "A3"))
    for _ in range(200):
        if os.path.exists(f"{D}/DONE.txt"):
            break
        time.sleep(0.1)
    applied = os.path.exists(f"{D}/DONE.txt") and not w.cases_to("archie", "CLEANUP_NOT_APPLIED")
    w.at("2026-12-13T05:40:00Z").keeper("run", "archie", "C9")
    seen.append(w.last("archie", "A3"))
    w.done()
    check("C17 archie clean-up", "weekday: nothing; Sunday: audit, sent to Archie; decided: applied on its own; closed: ok",
          seen == ["ok", "CLEANUP_NOT_DECIDED", "CLEANUP_NOT_APPLIED", "ok"] and sent_ok and applied, (seen, sent_ok, applied))


def c14_clock():
    """tick: C2 does not run before its hour; runs at its minute; once it passes it does not run again that day."""
    w = World("2026-12-07T17:50:00Z", "clock")
    seen = {}
    for t in ("17:50", "18:40", "18:41", "19:40", "20:40"):
        before = len(w.log())
        w.at(f"2026-12-07T{t}:00Z").keeper("tick")
        seen[t] = sorted({x[2] for x in w.log()[before:] if x[1] == "tally" and x[2] == "C2"})
    want = {"17:50": [], "18:40": ["C2"], "18:41": [], "19:40": [], "20:40": []}
    check("C14 clock", "Tally's C2 waits for 18:40, runs once, passes and stops for the day", seen == want, seen)
    w.done()


def c15_every_member_loads():
    """Each member's procedures name only checks its seat module has, and every module loads."""
    import importlib.util
    import tomllib
    bad = []
    for m in MEMBERS:
        spec = importlib.util.spec_from_file_location(f"drill_{m}", os.path.join(SRC, "seats", f"{m}.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with open(os.path.join(SRC, "procedures", f"{m}.toml"), "rb") as fh:
            d = tomllib.load(fh)
        for p in d["procedure"]:
            bad += [f"{m} {p['id']} {c}" for c in p["checks"] if c not in mod.CHECKS]
        bad += [f"{m} fix {f['action']}" for f in d.get("fix", []) if f["action"] not in mod.FIXES]
        if d["seat"] != m:
            bad.append(f"{m}: seat {d['seat']}")
    check("C15 every member", "7 members: every check and fix named exists", not bad, bad)


CASES = [c01_real_evening_ok, c02_missed_review_sent_again, c03_resent_then_done, c04_resent_still_not_done,
         c05_learnings_gap, c06_run_failed, c07_credit_to_owner, c08_mail_waiting, c09_run_hung, c10_scribe_hourly,
         c11_tally_recount, c12_nitpick, c13_archie_close, c14_clock, c15_every_member_loads, c16_archie_sweep, c17_archie_cleanup]

MUTANTS = [   # (file, old, new, what it breaks)
    ("seats/archie.py", "    uncur = [i for i in ids if i not in have]\n", "    uncur = []\n", "A2: an uncurated candidate is sent to the tests (C16)"),
    ("seats/archie.py", 'open_ = [x for x in _batches(c) if not os.path.exists(os.path.join(x, "DONE.txt"))]', "open_ = []", "A2: a new sweep while a batch is open (C16)"),
    ("seats/archie.py", "    p = subprocess.Popen([sys.executable, \"-B\", prog, d]", "    p = subprocess.Popen([\"true\"]", "finish_sweep starts nothing (C16)"),
    ("seats/archie.py", "    if uncur and archie_busy(c):", "    if False:", "NOT_CURATED sends again while Archie has a message waiting (C16)"),
    ("seats/archie.py", "        if c[\"t\"].weekday() != 6 or os.path.isdir(d):", "        if True:", "A3: the Sunday clean-up never starts (C17)"),
    ("seats/archie.py", "    left = [i for i in items if i not in have]", "    left = []", "A3: undecided items are applied (C17)"),
    ("seats/archie.py", 'if s.get("notebooks_read") != s.get("notebooks_found") or not s.get("notebooks_found"):\n                return', 'if False:\n                return', "A2: a sweep that read no notebook passes (C16)"),
    ("seats/crew_common.py", "MAIL_MAX_MIN = 60 ", "MAIL_MAX_MIN = 100000 ", "waiting mail is never late"),
    ("seats/crew_common.py", "if mins > RUN_MAX_MIN and os.path.isdir(lock):", "if mins > RUN_MAX_MIN and False:",
     "a stuck run is never seen"),
    ("seats/crew_common.py", 'r[1] == "learning_gap"', 'r[1] == "learning_gaps"', "the learnings gap is never read"),
    ("seats/crew_common.py", '    ids += [r[4] for r in resent]\n', '', "a resent duty that was done is not counted"),
    ("seats/crew_common.py", 'to = "owner" if "credit" in kinds', 'to = "maestro" if "credit" in kinds',
     "a credit stop goes to maestro, not the owner"),
    ("seats/crew_common.py", '    with open(c["P"]["LEDGER"], "a", encoding="utf-8") as fh:\n        fh.write(f"{c[\'t\']:%Y-%m-%dT%H:%M:%SZ}\\tresent',
     '    with open(os.devnull, "a", encoding="utf-8") as fh:\n        fh.write(f"{c[\'t\']:%Y-%m-%dT%H:%M:%SZ}\\tresent',
     "the resend is not written in the ledger"),
    ("seats/crew_common.py", 'or not os.path.isfile(os.path.join(c["P"]["WORK"], s, "QUESTION.md"))', "",
     "a folder with no question counts as a study"),
    ("seats/crew_common.py", "if since <= mt <= c[\"t\"]:", "if mt <= c[\"t\"]:", "a sheet older than the report counts"),
    ("seats/scribe.py", "> C.HOURLY_NOTE_MIN * 60", "> 10 ** 9", "an old live note is never late"),
    ("seats/archie.py", 'if f"work/{s}/" not in text]', 'if False]', "a closed study is always taken as filed"),
    ("seats/nitpick.py", '"nitpick_2*.md"', '"nitpick_*.md"', "the question sheet counts as the report's check"),
    ("procedures/tally.toml", "from_hour = 18", "from_hour = 0", "the review is checked before its slot"),
    ("procedures/doc.toml", 'action = "resend_duty"', 'action = "resend_dutyX"', "the missed review is not sent again"),
    ("procedures/tally.toml", "until_pass = true", "until_pass = false", "C2 keeps running after it passed"),
]


def main(argv):
    t0 = time.time()
    for case in CASES:
        try:
            case()
        except Exception as e:  # noqa: BLE001
            check(case.__name__, "raised", False, f"{type(e).__name__}: {e}")
    out = [f"PROC DRILL CREW {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%dT%H:%M:%SZ} (keeper from {SRC})",
           "Each case: a temp world seeded from the real ledger of the seven members (6-8 Dec 2026), their duties, Scribe's",
           "notes and real hand-backs; one planted failure; the real keeper run with the clock set; a fake inbox.", ""]
    for case, name, good, seen in RESULTS:
        out.append(f"{'PASS' if good else 'FAIL'}  {case}: {name}" + ("" if good else f"   seen: {seen}"))
    npass = sum(r[2] for r in RESULTS)
    out.append(f"\n{npass} of {len(RESULTS)} checks pass, {time.time() - t0:.1f} s")
    ok = npass == len(RESULTS)
    if "--mutants" in argv and ok:
        out.append("\nMUTANTS (each breaks the keeper once; the drill must fail on each):")

        def one(mut):
            f, old, new, what = mut
            m = tempfile.mkdtemp(prefix="proc_mutant_crew_")
            shutil.copytree(HERE, f"{m}/proc", ignore=shutil.ignore_patterns("__pycache__"))
            p = f"{m}/proc/{f}"
            text = read(p)
            if text.count(old) != 1:
                shutil.rmtree(m)
                return False, f"  NOT APPLIED  {what} ({f}: text not found once)"
            put(p, text.replace(old, new))
            r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "proc_drill_crew.py")], env=dict(os.environ,
                               PROC_SRC=f"{m}/proc", PROC_DRILL_NO_PROOF="1"), capture_output=True, text=True, timeout=600)
            fails = [x for x in r.stdout.splitlines() if x.startswith("FAIL")]
            shutil.rmtree(m)
            return bool(fails), f"  {'CAUGHT' if fails else 'MISSED'}  {what}: " + (fails[0][6:120] if fails else "every check passed")

        caught = 0
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            for got, line in ex.map(one, MUTANTS):
                caught += got
                out.append(line)
        out.append(f"{caught} of {len(MUTANTS)} mutants caught")
        ok = ok and caught == len(MUTANTS)
    text = "\n".join(out) + "\n"
    print(text)
    if not os.environ.get("PROC_DRILL_NO_PROOF"):
        p = os.path.join(LAB, "testlab", "proofs", f"PROC_DRILL_CREW_{datetime.datetime.now(datetime.timezone.utc):%Y%m%dT%H%M%SZ}.txt")
        put(p, text)
        print(f"proof: {p}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
