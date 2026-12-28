"""Archie's checks for the procedure keeper (lab owner, TESTLAB seat, 8 Dec 2026). The shared checks R1-R5 and the fix
are in crew_common.py; the meaning of each: docs/procedures/CREW_PROCEDURES.md."""
import datetime
import glob
import importlib.util
import os

_s = importlib.util.spec_from_file_location("proc_crew_common_archie", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                         "crew_common.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)


def a1_close_filed(c):
    """Every closed study (CLOSE.md) has its lessons in the register (tools/lessons.py add names the study). lessons/LESSONS.md
    is the register as tools/lessons.py prints it from the lessons table (lessons/LESSONS.tsv, 9 Dec 2026): reading it reads the
    table's own lines."""
    due = C.studies(c, "CLOSE.md")
    if not due:
        return C.ok(f"no CLOSE.md due (changed in the last {C.STUDY_DAYS} days, at least {C.STUDY_GRACE_H} h old)")
    p = os.path.join(c["P"]["LESSONS"], "LESSONS.md")
    text = open(p, encoding="utf-8", errors="replace").read()
    missing = [(s, mt) for s, _, mt in due if f"work/{s}/" not in text]
    if not missing:
        return C.ok(f"each of {len(due)} CLOSE.md has lessons in lessons/LESSONS.md")
    return C.bad(c, "CLOSE_NOT_FILED", "; ".join(f"work/{s}/CLOSE.md written {mt:%Y-%m-%d %H:%MZ}, no lesson in "
                                                f"lessons/LESSONS.md names work/{s}/" for s, mt in missing),
                 fix="python3 tools/check_close.py work/<study>, then python3 tools/lessons.py add work/<study>")


TASK = """Lessons batch (the learnings from all agents' notebooks, curated, tested and added by topic; every time there is a new learning,
not at night). Procedure: docs/procedures/ARCHIE_PROCEDURES.md. The keeper has already swept the notebooks: D = {d}
(CANDIDATES.tsv: the new or changed notebook entries, and the new incident files, keeper cases and guard refusals, column
kind; SWEEP.json). Do NOT run the sweep yourself. An incident or a case file can be its own evidence (it is not a notebook);
a refusal is most often SET-UP, or a REPEAT when a page rule already told that member not to do it.
1. Read D/CANDIDATES.tsv. Curate exactly these candidates in this run (the first ones without a row in D/CURATED.tsv; at
   most 25: your 40 turns): {todo}
   For each, open the notebook line and the files it names, and write one row each. Columns,
   tab-separated, header first: cand_id, decision, topic, wrong, rule, evidence_file, evidence_line, member, date, why,
   applies_to, repeat_of
   decision: LESSON (a rule another agent should follow), REPEAT (a rule a topic page already has was broken AGAIN: put
   the page row's id in repeat_of, and in wrong what happened this time), NOTEBOOK ONLY (the seat's own
   names, paths, state), SET-UP (a fault of the team's set-up: sandbox, keeper, permissions; the lab owner fixes it),
   DUPLICATE (a page row says it and this is the same time, not a new one: name the id in why).
   Before you write LESSON, look the rule up in the lessons table: python3 tools/lessons.py find <two or three words of it>
   --all (the register and the six topic pages; never grep or edit the printed pages): there already and this is a later,
   other time -> REPEAT.
   For a LESSON: topic is one of coding, testing, disk, live, nightly, research; wrong = what went wrong, in plain words;
   rule = the rule now, ONE sentence of at most 40 words; evidence_file = the file that shows it (a log, a receipt, a proof,
   code; never a notebook); evidence_line = one line copied WORD FOR WORD from that file. No file shows it: NOTEBOOK ONLY.
   applies_to = where the rule matters, so the step's own instructions show it at the moment it is needed: all (every
   agent, every step: keep these few), a member (tidy), member:duty (tidy:hourly_disk), or builder:STEP / tester:STEP
   (builder:B7). Several: comma-separated.
   why = your reason, in one plain sentence: the agent who wrote the entry reads it.
2. Write ONLY this run's new rows, header first, to a NEW file D/CURATED_part_<UTC stamp, e.g. 20261210T1430Z>.tsv with the
   Write tool. Never rewrite or append to D/CURATED.tsv: the keeper merges every part file into it (the first row of each
   cand_id is kept). The keeper checks every row's column count when it merges; do not check it yourself with awk or any
   shell line. Then stop.
The keeper sends this again while candidates are left; once every candidate has a row it runs the tests (C1-C5, a fresh
agent), files what held on the topic pages, and sends each notebook's owner its note. You never judge your own rows and
never write a topic page or the journal. Send no message. Hand back "Result: <n> curated in this run, <left> left; <l>
lesson, <s> set-up, <b> notebook only, <u> duplicate"."""


def _batches(c):
    root = os.path.join(c["P"]["WORK"], "archie")
    return sorted(x for x in glob.glob(os.path.join(root, "2*T*")) if os.path.exists(os.path.join(x, "SWEEP.json")))


def _ids(p):
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8", errors="replace") as fh:
        fh.readline()
        return [x.split("\t", 1)[0] for x in fh if x.strip()]


def merge_parts(d):
    """10 Dec 2026 (lab owner; labowner note ops/labowner/20261210T142301Z_for_testlab.md): Archie writes each run's rows to
    D/CURATED_part_*.tsv; before A2 counts, every part is merged into D/CURATED.tsv (the first row of each cand_id kept, the
    header of the first file read) and moved to D/merged/. No agent rewrites the large file. Returns (parts merged, rows added)."""
    import shutil
    parts = sorted(glob.glob(os.path.join(d, "CURATED_part_*.tsv")))
    if not parts:
        return 0, 0
    cur = os.path.join(d, "CURATED.tsv")
    # 14 Dec 2026 (lab owner ruling, Maestro 20261214T073655Z): a part with a row of MORE tab fields than its header, or a
    # header unlike CURATED.tsv's, is not merged: a stray tab shifts every later field. It is renamed .BAD and listed in
    # D/BAD_PARTS.txt, which the next batch message to Archie carries. A row with FEWER fields is kept: Archie's rows leave
    # out empty last fields (applies_to, repeat_of; 1,520 of 1,849 rows of the 12 Dec batch), and readers pad them.
    head0 = None
    if os.path.exists(cur):
        with open(cur, encoding="utf-8", errors="replace") as fh:
            head0 = fh.readline().rstrip("\n").split("\t")
    good, notes = [], []
    for f in parts:
        with open(f, encoding="utf-8", errors="replace") as fh:
            lines = fh.read().split("\n")
        h = lines[0].split("\t")
        long_ = [(i + 1, len(x.split("\t"))) for i, x in enumerate(lines) if i and x.strip() and len(x.split("\t")) > len(h)]
        if long_ or (head0 is not None and h != head0):
            bad = f + ".BAD"
            os.replace(f, bad)
            what = (f"header {len(h)} fields unlike CURATED.tsv's {len(head0)}" if head0 is not None and h != head0 else "")
            what += "; ".join(f"line {n}: {k} fields" for n, k in long_[:20])
            notes.append(f"{os.path.basename(bad)} NOT merged (header {len(h)} fields): {what}")
        else:
            good.append(f)
    if notes:
        with open(os.path.join(d, "BAD_PARTS.txt"), "a", encoding="utf-8") as fh:
            fh.write("\n".join(notes) + "\n")
    parts = good
    if not parts:
        return 0, 0
    header, rows, seen = None, [], set()
    for f in ([cur] if os.path.exists(cur) else []) + parts:
        with open(f, encoding="utf-8", errors="replace") as fh:
            h = fh.readline()
            header = header or h
            for x in fh:
                k = x.split("\t", 1)[0]
                if x.strip() and k not in seen:
                    seen.add(k)
                    rows.append(x if x.endswith("\n") else x + "\n")
    before = len(set(_ids(cur)))                       # ids, not lines (a file can hold an id twice)
    tmp = cur + ".part_merge"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(header if header.endswith("\n") else header + "\n")
        fh.writelines(rows)
    os.replace(tmp, cur)
    os.makedirs(os.path.join(d, "merged"), exist_ok=True)
    for f in parts:
        shutil.move(f, os.path.join(d, "merged", os.path.basename(f)))
    return len(parts), len(rows) - before


def a2_lessons_batch(c):
    """9 Dec 2026: every hour, the open batch of notebook
    entries goes on (curated by Archie, then tested, filed, notes sent); with no open batch, a new sweep of every notebook,
    and a batch when it finds new or changed entries."""
    import json
    import subprocess
    import sys
    if c["D"] < "20261209":
        return C.ok("the lessons batches start on 9 Dec 2026")
    open_ = [x for x in _batches(c) if not os.path.exists(os.path.join(x, "DONE.txt"))]
    if open_:
        d = open_[-1]
    else:
        stamp = c["t"].strftime("%Y%m%dT%H%M")
        root = os.path.join(c["P"]["WORK"], "archie")
        prog = os.path.join(c["P"]["LAB"], "tools", "archie", "sweep.py")
        nb = c["P"].get("NOTEBOOKS") or os.path.join(c["P"]["LAB"], ".claude", "agent-memory")
        r = subprocess.run([sys.executable, "-B", prog, "run", "--day", stamp, "--root", nb, "--out", root,
                            "--state", os.path.join(root, "sweep_state.json"), "--messages", "/nonexistent/*",
                            "--sources", c["P"]["LAB"]],
                           cwd=c["P"]["LAB"], capture_output=True, text=True, timeout=60)
        if r.returncode:
            return C.bad(c, "SWEEP_FAILED", f"{prog} run --day {stamp}: rc {r.returncode}: {(r.stderr or r.stdout)[-300:]}")
        d = os.path.join(root, stamp)
        if not _ids(os.path.join(d, "CANDIDATES.tsv")):
            with open(os.path.join(d, "DONE.txt"), "w", encoding="utf-8") as fh:
                fh.write("nothing new\n")
            s = json.load(open(os.path.join(d, "SWEEP.json"), encoding="utf-8"))
            if s.get("notebooks_read") != s.get("notebooks_found") or not s.get("notebooks_found"):
                return C.bad(c, "SWEEP_INCOMPLETE", f"{d}/SWEEP.json: notebooks read {s.get('notebooks_read')} of {s.get('notebooks_found')}")
            return C.ok(f"swept {s['notebooks_read']} of {s['notebooks_found']} notebooks: nothing new ({d})")
    c["_archie_day"] = d
    s = json.load(open(os.path.join(d, "SWEEP.json"), encoding="utf-8"))
    if s.get("notebooks_read") != s.get("notebooks_found") or not s.get("notebooks_found"):
        return C.bad(c, "SWEEP_INCOMPLETE", f"{d}/SWEEP.json: notebooks read {s.get('notebooks_read')} of {s.get('notebooks_found')}")
    merge_parts(d)
    ids = _ids(os.path.join(d, "CANDIDATES.tsv"))
    have = set(_ids(os.path.join(d, "CURATED.tsv")))
    uncur = [i for i in ids if i not in have]
    c["_archie_todo"] = uncur[:25]
    if uncur and archie_busy(c):
        return {"ok": False, "skip": True, "evidence": f"{len(uncur)} of {len(ids)} left in {d}; Archie has a message waiting or a run open"}
    if uncur:
        return C.bad(c, "NOT_CURATED", f"{len(uncur)} of {len(ids)} candidates in {d}/CANDIDATES.tsv have no row in "
                     f"{d}/CURATED.tsv (first {uncur[:3]})", fix="Archie curates the next 25 (the keeper sends it)")
    if os.path.exists(os.path.join(d, "FINISH.lock")):
        return {"ok": False, "skip": True, "evidence": f"the tests are running ({d}/FINISH.lock)"}
    return C.bad(c, "NOT_TESTED", f"all {len(ids)} candidates curated in {d}/CURATED.tsv, but the batch is not closed (no "
                 f"{d}/DONE.txt: the tests, filing and notes have not run or stopped: {d}/FINISH.log)",
                 fix="python3 tools/archie/finish.py " + d)


def archie_busy(c):
    """a message waits in Archie's box, or its last run has a start and no end: the inbox would fold a new message into it"""
    if glob.glob(os.path.join(c["P"]["BOX"], "*.md")):
        return True
    rows = [r for r in C.ledger(c) if r[2] == "archie" and r[1] in ("start", "done", "failed", "away", "stopped", "killed")]
    return bool(rows) and rows[-1][1] == "start"


def send_batch(c, failure):
    """NOT_CURATED: send Archie the batch task once (25 candidates a run). The inbox puts every waiting message into one run,
    so the keeper sends the next part only when Archie is idle (A2 checks every 15 minutes; at most 4 starts an hour)."""
    import subprocess
    import sys
    d = c.get("_archie_day")
    text = TASK.format(d=d, todo=", ".join(c.get("_archie_todo") or []))
    bp = os.path.join(d, "BAD_PARTS.txt")
    if os.path.exists(bp):
        text += ("\n\nThese part files were NOT merged: a row has more tab fields than the header (a tab inside a field), "
                 "or the header differs from CURATED.tsv's. Their candidates are still to do: write them again in a NEW part "
                 "file, one row a line, no tab or line break inside a field.\n" + open(bp, encoding="utf-8").read())
    p = subprocess.run([sys.executable, c["P"]["INBOX"], "send", "keeper", "archie", f"lessons batch {os.path.basename(d)}",
                        "--text", text], cwd=c["P"]["LAB"], capture_output=True, text=True, timeout=60)
    if p.returncode:
        return False, f"inbox send refused: {(p.stderr or p.stdout).strip()[:200]}"
    if os.path.exists(bp):
        os.makedirs(os.path.join(d, "merged"), exist_ok=True)
        os.replace(bp, os.path.join(d, "merged", "BAD_PARTS_sent_" + c["t"].strftime("%Y%m%dT%H%M%SZ") + ".txt"))
    return True, f"batch {d} sent to archie: {(p.stdout.strip().split() or ['?'])[-1]}"


def finish_sweep(c, failure):
    """NOT_TESTED: start tools/archie/finish.py on the batch, on its own (the tests call a fresh agent and take longer than
    one keeper tick); the next check finds the batch closed (DONE.txt), or the case."""
    import subprocess
    import sys
    d = c.get("_archie_day")
    prog = os.path.join(c["P"]["LAB"], "tools", "archie", "finish.py")
    p = subprocess.Popen([sys.executable, "-B", prog, d], cwd=c["P"]["LAB"], stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, start_new_session=True)
    return True, f"started {prog} {d} (pid {p.pid}); log {d}/FINISH.log"


CLEANUP_TASK = """Weekly clean-up of the six topic pages. Procedure:
docs/procedures/ARCHIE_PROCEDURES.md. The keeper has already made the audit: D = {d} (AUDIT.tsv: SAME = rows that say the same
thing, GONE = a row whose evidence file is no longer there, BROKEN = a rule broken twice or more). Do NOT run the audit yourself.
Read D/AUDIT.tsv, look each row up (python3 tools/lessons.py find <its id> --all; the printed pages docs/*_LESSONS.md show them
too, never edit them), open the files they name, and write D/DECIDED.tsv whole with the Write tool,
one row per item, tab-separated, header first: item_id, decision, ids, new_rule, topic, applies_to, why
- SAME: MERGE when the rows truly say the same thing (new_rule: ONE sentence of at most 40 words that keeps every point of
  the old rows that still matters; topic: one of coding, testing, disk, live, nightly, research; applies_to must be one of:
  all, a member (tidy), member:duty (tidy:hourly_disk, from team.toml), builder:STEP or tester:STEP (builder:B7), or several
  joined with commas; free text is refused), else KEEP (why: what differs).
- GONE: RETIRE when the rule is no longer true or nothing shows it any more (why: what changed), else KEEP (why: what still
  shows it).
- BROKEN: KEEP when the rule is right (why: say whether its step has been changed: lessons/REPEATS.tsv, the change requests),
  RETIRE only when the rule itself is wrong (why: what is wrong).
why: one plain sentence; the agents read it. A fresh agent checks every MERGE and RETIRE; what it disagrees with is not done.
Send no message. Hand back "Result: <n> items: <m> merge, <r> retire, <k> keep"."""


def _cleanups(c):
    return sorted(x for x in glob.glob(os.path.join(c["P"]["WORK"], "archie", "cleanup_*")) if os.path.isdir(x))


def a3_weekly_cleanup(c):
    """9 Dec 2026: on Sundays the keeper audits the six
    topic pages (tools/archie/pages.py audit); Archie decides each item; pages.py apply (a fresh agent checks each merge and
    retirement) closes it. An open clean-up goes on every hour until it is closed."""
    import subprocess
    import sys
    open_ = [x for x in _cleanups(c) if not os.path.exists(os.path.join(x, "DONE.txt"))]
    if open_:
        d = open_[-1]
    else:
        sunday = c["t"] - datetime.timedelta(days=(c["t"].weekday() + 1) % 7)
        d = os.path.join(c["P"]["WORK"], "archie", f"cleanup_{sunday:%Y%m%d}")
        if c["t"].weekday() != 6 or os.path.isdir(d):
            return C.ok(f"no clean-up open; the next on Sunday ({'done ' + d if os.path.isdir(d) else 'not yet this week'})")
        prog = os.path.join(c["P"]["LAB"], "tools", "archie", "pages.py")
        r = subprocess.run([sys.executable, "-B", prog, "audit", d], cwd=c["P"]["LAB"], capture_output=True, text=True, timeout=60)
        if r.returncode:
            return C.bad(c, "AUDIT_FAILED", f"{prog} audit {d}: rc {r.returncode}: {(r.stderr or r.stdout)[-300:]}")
        if os.path.exists(os.path.join(d, "DONE.txt")):
            return C.ok(f"clean-up {d}: nothing to clean ({r.stdout.strip()[-160:]})")
    c["_archie_cleanup"] = d
    items = _ids(os.path.join(d, "AUDIT.tsv"))
    have = set(_ids(os.path.join(d, "DECIDED.tsv")))
    left = [i for i in items if i not in have]
    if left and archie_busy(c):
        return {"ok": False, "skip": True, "evidence": f"clean-up {d}: {len(left)} items left; Archie busy"}
    if left:
        return C.bad(c, "CLEANUP_NOT_DECIDED", f"{len(left)} of {len(items)} items in {d}/AUDIT.tsv have no row in {d}/DECIDED.tsv",
                     fix="Archie decides them (the keeper sends it)")
    if os.path.exists(os.path.join(d, "APPLY.lock")):
        return {"ok": False, "skip": True, "evidence": f"clean-up {d} is being applied"}
    return C.bad(c, "CLEANUP_NOT_APPLIED", f"all {len(items)} items decided in {d}/DECIDED.tsv; not applied (no DONE.txt; {d}/APPLY.log)",
                 fix="python3 tools/archie/pages.py apply " + d)


def send_cleanup(c, failure):
    import subprocess
    import sys
    d = c.get("_archie_cleanup")
    p = subprocess.run([sys.executable, c["P"]["INBOX"], "send", "keeper", "archie", f"weekly clean-up {os.path.basename(d)}",
                        "--text", CLEANUP_TASK.format(d=d)], cwd=c["P"]["LAB"], capture_output=True, text=True, timeout=60)
    if p.returncode:
        return False, f"inbox send refused: {(p.stderr or p.stdout).strip()[:200]}"
    return True, f"clean-up {d} sent to archie: {(p.stdout.strip().split() or ['?'])[-1]}"


def apply_cleanup(c, failure):
    import subprocess
    import sys
    d = c.get("_archie_cleanup")
    prog = os.path.join(c["P"]["LAB"], "tools", "archie", "pages.py")
    sh = (f'echo $$ > "{d}/APPLY.lock"; "{sys.executable}" -B "{prog}" apply "{d}" >> "{d}/APPLY.log" 2>&1; '
          f'echo "rc=$?" >> "{d}/APPLY.log"; rm -f "{d}/APPLY.lock"')
    p = subprocess.Popen(["/bin/sh", "-c", sh], cwd=c["P"]["LAB"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         stdin=subprocess.DEVNULL, start_new_session=True)
    return True, f"started {prog} apply {d} (pid {p.pid}); log {d}/APPLY.log"


_m = C.make("archie", {"A1": a1_close_filed, "A2": a2_lessons_batch, "A3": a3_weekly_cleanup}, review_duty="evening_lessons")
_m["FIXES"].update({"send_batch": send_batch, "finish_sweep": finish_sweep, "send_cleanup": send_cleanup,
                    "apply_cleanup": apply_cleanup})
context, CHECKS, FIXES, DOC, INVESTIGATE = _m["context"], _m["CHECKS"], _m["FIXES"], _m["DOC"], _m["INVESTIGATE"]
