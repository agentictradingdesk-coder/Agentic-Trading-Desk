"""The checks every crew member's keeper runs (lab owner, TESTLAB seat, 8 Dec 2026).

Baker, Tidy
Maestro have their own seat modules. This module gives the other members that answer messages and review their day
(scribe, tally, nitpick, archie, doc, scout, pixel) the same keeper: one thin file per member in seats/ calls make().
The meaning of each check: docs/procedures/CREW_PROCEDURES.md.

What failed on the real ledger (ops/inbox/LEDGER.tsv) of 6-8 Dec 2026, and which check catches it:
- 7 Dec 18:45:15Z: the evening reviews of doc, pixel and scout were missed (the crew was halted at their slots). The
  inbox told maestro, nobody sent them again, and those three members never reviewed 7 Dec -> R4, whose fix sends
  the duty again.
- 7 Dec (and builder, tester): logged, never acted on -> R5.
- 66 failed runs across the crew; a failed run's messages are tried once more, then go to desk -> R1.
Every check only reads: the ledger, the member's inbox folder and run lock, team.toml's duties, and the member's own
files. Rows and files dated after the clock are not read, so a check run "as of" a time sees what was there then.

A check returns {"ok": True, "evidence": ...}, {"ok": False, "failure": NAME, "evidence": ..., "to": who, "ask": ...}
or {"skip": True, ...}.
"""
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import tomllib

LAB = "${HOME_DIR}/dev/AI_Trading_Team"
DOC = "docs/procedures/CREW_PROCEDURES.md"
INVESTIGATE = "C5"
RUN_MAX_MIN = 30           # a run open longer than this, with its lock: RUN_HUNG (Maestro's longest real run: 5.1 min)
MAIL_MAX_MIN = 60          # a message waiting longer than this in the member's inbox: MAIL_WAITING
FAIL_WINDOW_MIN = 60       # R1 reads the failed runs of the last hour (the procedure runs every hour)
DUTY_DONE_MIN = 60         # a duty's run must be done this long after its slot (the real reviews: 1-2 min)
HOURLY_NOTE_MIN = 75       # scribe's hourly live note: the newest is at most this old (duty at :02, check at :40)
STUDY_DAYS = 7             # studies read: those whose file changed in the last 7 days
STUDY_GRACE_H = 2          # a new REPORT.md, CLOSE.md or QUESTION.md is due for its check this long after it was written
CAUSES = (                 # read from the real hand-backs of 7-8 Dec (work/inbox-*/HANDBACK.txt)
    (re.compile(r"Credit balance is too low"), "the account's credit ran out (only the owner adds credit)", "credit"),
    (re.compile(r"Reached max turns \((\d+)\)"), "it ran out of its {0} turns", "turns"),
    # the account's usage limit (13 Dec 2026, 117 failed runs from 17:01Z); anchored at the start: hand-backs quote it too
    (re.compile(r"\AYou've hit your (weekly|5-hour) limit · resets ([^·\n]+?)\s*(?:·|$)", re.M),
     "the account's {0} usage limit stopped it (resets {1})", "usage_limit"),
    (re.compile(r"\AUsage credits ran out before the response was finished"), "the account's usage ran out mid-run",
     "usage_limit"),
)


def at(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


def hm(t):
    return t.strftime("%H:%MZ")


def stamp_of(name):
    m = re.match(r"(\d{8})T(\d{4})(\d{2})?Z", name)
    if not m:
        return None
    return datetime.datetime.strptime(m.group(1) + m.group(2) + (m.group(3) or "00"), "%Y%m%d%H%M%S").replace(
        tzinfo=datetime.timezone.utc)


def make(member, extra_checks=None, review_duty=None):
    """The seat module's names for one member: context, CHECKS, FIXES, DOC, INVESTIGATE, plus the helpers."""
    env = f"PROC_PATHS_{member.upper()}"
    review_duty = review_duty or f"evening_review_{member}"

    def paths():
        p = {"LEDGER": f"{LAB}/ops/inbox/LEDGER.tsv", "WORK": f"{LAB}/work", "BOX": f"{LAB}/ops/inbox/{member}",
             "LOCKS": f"{LAB}/ops/run_locks", "TEAM": f"{LAB}/team.toml", "INBOX": f"{LAB}/tools/inbox.py",
             "OPS": f"{LAB}/ops/{member}", "LESSONS": f"{LAB}/lessons", "LAB": LAB}
        f = os.environ.get(env)
        if f:
            p.update(json.load(open(f)))
        return p

    def context(t):
        return {"t": t, "D": t.strftime("%Y%m%d"), "P": paths(), "member": member}

    CHECKS = {"R1": lambda c: r1_run_failed(c), "R2": lambda c: r2_mail_waiting(c), "R3": lambda c: r3_run_hung(c),
              "R4": lambda c: r4_duty_done(c, review_duty), "R5": lambda c: r5_learnings(c)}
    CHECKS.update(extra_checks or {})
    FIXES = {"resend_duty": resend_duty}
    return {"context": context, "CHECKS": CHECKS, "FIXES": FIXES, "DOC": DOC, "INVESTIGATE": INVESTIGATE,
            "paths": paths}


def ok(ev):
    return {"ok": True, "evidence": ev}


def ask_member(c, fix, failure):
    return (f"Follow C5 in {DOC}: put it right first ({fix}); read the files named; write the cause with its file and line; "
            f"if a duty or a rule of yours should change, tell maestro in one message (python3 tools/inbox.py send "
            f"{c['member']} maestro ...). Write ops/{c['member']}/cases/{failure}_<UTC>.md (scout: notes/scout/cases/).")


ASK_MAESTRO = ("{member} cannot take this itself: its runs are not starting, are stuck, or a slot was lost. Follow C6 in "
               "docs/procedures/CREW_PROCEDURES.md: read the lines named in ops/inbox/LEDGER.tsv and ops/proc/log.tsv, "
               "start what was lost (python3 tools/inbox.py send maestro {member} ...), and if a crew setting should "
               "change, change it with tools/crew_change.py (a limit such as turns, starts, spend or credit is the owner's: "
               "one message to the owner). Write reports/cases/{failure}_<UTC>.md.")
ASK_OWNER = ("The account's credit stopped a run of {member}; every crew run on the same key will stop the same way. Only "
             "the owner adds credit.")


def bad(c, name, ev, to=None, fix="nothing to redo"):
    to = to or c["member"]
    ask = (ask_member(c, fix, name) if to == c["member"] else ASK_OWNER.format(member=c["member"]) if to == "owner"
           else ASK_MAESTRO.format(member=c["member"], failure=name))
    return {"ok": False, "failure": name, "evidence": ev, "to": to, "ask": ask}


# ---------------------------------------------------------------- reading
def ledger(c):
    """Every row of the ledger up to the clock: [time, event, member, task, ids, detail]. A ledger that cannot be read
    raises: the keeper makes that a CHECK_BROKE case, never an ok."""
    out = []
    with open(c["P"]["LEDGER"], encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            r = ln.rstrip("\n").split("\t")
            if len(r) < 5 or not r[0].startswith("20"):
                continue
            r += [""] * (6 - len(r))
            try:
                if at(r[0]) <= c["t"]:
                    out.append(r)
            except ValueError:
                continue
    return out


def duties(c):
    try:
        with open(c["P"]["TEAM"], "rb") as fh:
            return tomllib.load(fh).get("inbox", {}).get("duty", [])
    except (OSError, tomllib.TOMLDecodeError):
        return []


def duty(c, name):
    return next((d for d in duties(c) if d.get("name") == name), None)


def runs(rows, member):
    """{task: [start row, end row or None]} for the member's runs, in start order."""
    out = {}
    for r in rows:
        if r[2] != member:
            continue
        if r[1] == "start":
            out[r[3]] = [r, None]
        elif r[1] in ("done", "failed", "away") and r[3] in out:      # away: the AI was used up or silent, so the run is over and has not failed
            out[r[3]][1] = r
    return out


def cause(c, task):
    try:
        text = open(os.path.join(c["P"]["WORK"], task, "HANDBACK.txt"), encoding="utf-8", errors="replace").read()
    except OSError:
        return "no hand-back", ""
    for rx, words, kind in CAUSES:
        m = rx.search(text)
        if m:
            return words.format(*m.groups()), kind
    return "no cause written in its hand-back", ""


def last_slot(d, t):
    """The duty's latest slot at or before t (daily_at HH:MM, or every_hour_at M)."""
    if d.get("daily_at"):
        hh, mm = (int(x) for x in d["daily_at"].split(":"))
        s = t.replace(hour=hh, minute=mm, second=0, microsecond=0)
        return s if s <= t else s - datetime.timedelta(days=1)
    m = int(d.get("every_hour_at", 0))
    s = t.replace(minute=m, second=0, microsecond=0)
    return s if s <= t else s - datetime.timedelta(hours=1)


def duty_state(c, rows, name, slot):
    """(done, words): was the duty of this slot (or its resend by the keeper) taken by a run that ended well?"""
    m = c["member"]
    sent = [r for r in rows if r[1] == "duty" and r[2] == m and r[5].startswith(f"duty {name} slot {slot:%Y-%m-%dT%H:%M}")]
    missed = [r for r in rows if r[1] == "missed" and r[2] == m and f"duty {name} slot {slot:%Y-%m-%dT%H:%M}" in r[5]]
    ids = [r[4] for r in sent]
    resent = [r for r in rows if r[1] == "resent" and r[2] == m and name in r[5] and at(r[0]) >= slot]
    ids += [r[4] for r in resent]
    rs = runs(rows, m)
    took = [v for v in rs.values() if any(i and i != "-" and i in v[0][4].split(",") for i in ids)]
    done = [v for v in took if v[1] and v[1][1] == "done"]
    if done:
        return True, f"run {done[-1][0][3]} done {done[-1][1][0]}"
    parts = []
    parts.append(f"sent {sent[-1][0]} ({sent[-1][4]})" if sent else
                 f"missed ({missed[-1][0]}: {missed[-1][5]})" if missed else "no duty line for this slot")
    if resent:
        parts.append(f"sent again by the keeper {resent[-1][0]}")
    for s, e in took:
        parts.append(f"run {s[3]} started {s[0]}, " + ("still open" if not e else
                     f"cut off {e[0]}: the AI was away, and its messages wait" if e[1] == "away" else f"failed {e[0]}: {cause(c, s[3])[0]}"))
    if (sent or resent) and not took:
        parts.append("no run has taken it")
    return False, "; ".join(parts)


# ---------------------------------------------------------------- C1: the member's own runs (hourly)
def r1_run_failed(c):
    t, m = c["t"], c["member"]
    lo = t - datetime.timedelta(minutes=FAIL_WINDOW_MIN)
    rows = ledger(c)
    fails = [r for r in rows if r[1] == "failed" and r[2] == m and at(r[0]) > lo]
    if not fails:
        return ok(f"no run of {m} failed since {hm(lo)}")
    parts, kinds = [], set()
    for r in fails:
        words, kind = cause(c, r[3])
        kinds.add(kind)
        parts.append(f"run {r[3]} failed {r[0]} ({r[5]}): {words}; hand-back work/{r[3]}/HANDBACK.txt")
    after = [v for v in runs(rows, m).values() if v[1] and v[1][1] == "done" and at(v[0][0]) > at(fails[-1][0])]
    ev = "; ".join(parts) + (f"; a later run {after[-1][0][3]} ended well" if after else f"; no run of {m} has ended well since")
    to = "owner" if "credit" in kinds else m if after else "maestro"
    return bad(c, "RUN_FAILED", ev, to=to, fix="redo what the failed run left undone, from its messages")


def r2_mail_waiting(c):
    t, m = c["t"], c["member"]
    waiting = []
    for p in glob.glob(os.path.join(c["P"]["BOX"], "*.md")):
        s = stamp_of(os.path.basename(p))
        if s and s <= t:
            waiting.append((s, os.path.basename(p)))
    if not waiting:
        return ok(f"no message waiting for {m}")
    waiting.sort()
    age = (t - waiting[0][0]).total_seconds() / 60
    if age <= MAIL_MAX_MIN:
        return ok(f"{len(waiting)} message(s) waiting, the oldest {age:.0f} min ({waiting[0][1]})")
    rows = ledger(c)
    held = [r[0][11:16] for r in rows if r[1] == "held" and r[2] == m and at(r[0]) > t - datetime.timedelta(hours=3)]
    opened = [v[0] for v in runs(rows, m).values() if not v[1]]
    return bad(c, "MAIL_WAITING", f"{len(waiting)} message(s) in ops/inbox/{m}, the oldest {waiting[0][1]} waiting "
               f"{age:.0f} min (line {MAIL_MAX_MIN}); held by the start limit {len(held)} time(s) in 3 h "
               f"({', '.join(held) or 'none'}); " + (f"run {opened[-1][3]} open since {opened[-1][0]}" if opened else
                                                     f"no run of {m} open"), to="maestro")


def r3_run_hung(c):
    m = c["member"]
    opened = [v[0] for v in runs(ledger(c), m).values() if not v[1]]
    if not opened:
        return ok(f"no run of {m} open")
    r = opened[-1]
    mins = (c["t"] - at(r[0])).total_seconds() / 60
    lock = os.path.join(c["P"]["LOCKS"], f"{m}.lock")
    if mins > RUN_MAX_MIN and os.path.isdir(lock):
        return bad(c, "RUN_HUNG", f"run {r[3]} of {m} started {r[0]}, open {mins:.0f} min (line {RUN_MAX_MIN}); its lock "
                   f"{lock} is there, so every later message waits; the crew's watchdog stops a run that does no work "
                   "(ops/watchdog.tsv)", to="maestro")
    return ok(f"run {r[3]} of {m} open {mins:.0f} min")


# ---------------------------------------------------------------- C2: the day's review, C3: learnings (daily)
def r4_duty_done(c, name, done_min=DUTY_DONE_MIN):
    d = duty(c, name)
    if not d:
        return ok(f"team.toml has no duty {name}")
    slot = last_slot(d, c["t"])
    if c["t"] < slot + datetime.timedelta(minutes=done_min):
        if d.get("daily_at"):
            return {"skip": True, "evidence": f"duty {name}: slot {slot:%Y-%m-%d %H:%MZ}, checked from {done_min} min after"}
        slot -= datetime.timedelta(hours=1)
    done, words = duty_state(c, ledger(c), name, slot)
    if done:
        return ok(f"duty {name} slot {slot:%Y-%m-%d %H:%MZ}: {words}")
    r = bad(c, "DUTY_NOT_DONE", f"duty {name} slot {slot:%Y-%m-%d %H:%MZ} not done {done_min} min after: {words}",
            to="maestro")
    r["duty"] = name
    r["slot"] = slot.strftime("%Y-%m-%dT%H:%MZ")
    c["_last_bad"] = r            # the keeper gives a fix only (context, failure): the fix reads the slot from here
    return r


def r5_learnings(c):
    m, t = c["member"], c["t"]
    day0 = t.replace(hour=0, minute=0, second=0, microsecond=0)
    gaps = [r for r in ledger(c) if r[1] == "learning_gap" and r[2] == m and at(r[0]) >= day0]
    if not gaps:
        return ok(f"no learning gap of {m} today")
    return bad(c, "LEARNINGS_NOT_SENT", f"{gaps[-1][0]}: {gaps[-1][5]}",
               fix="send Archie today's learnings now: python3 tools/inbox.py send <you> archie \"learnings: <you> <day>\" "
                   "--text ... (scout: through notes/scout/outbox/), each with its evidence file")


# ---------------------------------------------------------------- fixes
def resend_duty(c, failure):
    """Send the duty's message again, in the keeper's name, for the slot that was lost (7 Dec: doc, pixel and scout lost
    their evening reviews to the halt and nobody sent them again). The next failure of the check is a case."""
    r = c.get("_last_bad") or {}
    name = r.get("duty")
    d = duty(c, name) if name else None
    if not d:
        return False, "no duty named by the failure"
    m = c["member"]
    text = (f"The keeper sends this again: the slot {r.get('slot')} of your duty {name} was not done "
            f"({r.get('evidence', '')[:300]}). Do it now, for that day.\n\n{d['text']}")
    p = subprocess.run([sys.executable, c["P"]["INBOX"], "send", "keeper", m, f"duty again: {name} ({r.get('slot')})",
                        "--text", text], cwd=c["P"]["LAB"], capture_output=True, text=True, timeout=60)
    mid = (p.stdout.strip().split() or ["?"])[-1]
    if p.returncode != 0:
        return False, f"inbox send refused: {p.stderr.strip()[:200] or p.stdout.strip()[:200]}"
    with open(c["P"]["LEDGER"], "a", encoding="utf-8") as fh:
        fh.write(f"{c['t']:%Y-%m-%dT%H:%M:%SZ}\tresent\t{m}\t-\t{mid}\tduty {name} slot {r.get('slot')} sent again by the keeper\n")
    return True, f"duty {name} sent again to {m} ({mid})"


# ---------------------------------------------------------------- member checks on studies (tally, nitpick, archie)
def studies(c, fname):
    """[(study, path, mtime)] of work/<study>/<fname> changed in the last STUDY_DAYS days and at least STUDY_GRACE_H old
    (a study is a folder with its QUESTION.md; the inbox task folders and the template are not studies)."""
    out, t = [], c["t"]
    for p in glob.glob(os.path.join(c["P"]["WORK"], "*", fname)):
        s = os.path.basename(os.path.dirname(p))
        if s.startswith(("_", "inbox-")) or not os.path.isfile(os.path.join(c["P"]["WORK"], s, "QUESTION.md")):
            continue                      # a study has its QUESTION.md (ty2-tally-trap, a planted report for Tally, has none)
        mt = datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc)
        if t - datetime.timedelta(days=STUDY_DAYS) <= mt <= t - datetime.timedelta(hours=STUDY_GRACE_H):
            out.append((s, p, mt))
    return sorted(out)


def newer_check(c, study, pattern, since):
    for p in glob.glob(os.path.join(c["P"]["WORK"], study, "checks", pattern)):
        mt = datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc)
        if since <= mt <= c["t"]:
            return os.path.basename(p)
    return None


def study_check(c, fname, pattern, failure, job):
    """Every study whose <fname> is due has a checks/<pattern> written after it; else one failure naming them all."""
    due = studies(c, fname)
    if not due:
        return ok(f"no {fname} due for a check (changed in the last {STUDY_DAYS} days, at least {STUDY_GRACE_H} h old)")
    missing = [(s, mt) for s, p, mt in due if not newer_check(c, s, pattern, mt)]
    if not missing:
        return ok(f"each of {len(due)} {fname} has its checks/{pattern} ({', '.join(s for s, _, _ in due)})")
    return bad(c, failure, "; ".join(f"work/{s}/{fname} written {mt:%Y-%m-%d %H:%MZ}, no checks/{pattern} after it"
                                     for s, mt in missing), fix=job)
