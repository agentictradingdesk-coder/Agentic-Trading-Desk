"""Maestro's checks for the procedure keeper (lab owner, TESTLAB seat, 8 Dec 2026).

Maestro is the third: of the members that run
every day it failed most (both runs of its 7 Dec evening recap ran out of their 40 turns; held by the start limit in 10
of the 24 hours to 8 Dec 10:31Z; the flow message of 8 Dec 10:15Z got no flow note). The meaning of each check is
docs/procedures/MAESTRO_PROCEDURES.md.

Every check only reads: the ledger (ops/inbox/LEDGER.tsv), Maestro's reports, its hand-backs, its inbox folder and its
run lock. Rows and files dated after the clock are not read, so a check run "as of" a time sees what was there then.
A failure Maestro can put right is a case for maestro; one of its own runs, which it cannot see while stuck, goes to
desk (the crew's own rule for Maestro, tools/inbox.py); a run stopped by the account's credit goes to the owner.
Lines from the real ledger of 6-8 Dec 2026: 102 Maestro runs, the longest 5.1 min; 213 messages started, the longest
wait 46 min; 77 flow messages, 76 with a note.

A check returns {"ok": True, "evidence": ...}, {"ok": False, "failure": NAME, "evidence": ..., "to": who, "ask": ...}
or {"skip": True, ...}. Maestro has no automatic fix: FIXES is empty, so every failure is a case.
"""
import datetime
import glob
import json
import os
import re
import tomllib

LAB = "${HOME_DIR}/dev/AI_Trading_Team"
DEFAULT = {
    "LEDGER": f"{LAB}/ops/inbox/LEDGER.tsv",
    "REPORTS": f"{LAB}/reports",
    "WORK": f"{LAB}/work",
    "MAILBOX": f"{LAB}/ops/inbox/maestro",
    "LOCKS": f"{LAB}/ops/run_locks",
    "TEAM": f"{LAB}/team.toml",
}
DOC = "docs/procedures/MAESTRO_PROCEDURES.md"
INVESTIGATE = "P5"
RUN_MAX_MIN = 30           # a Maestro run open longer than this, with its lock: RUN_HUNG (the longest real run: 5.1 min)
MAIL_MAX_MIN = 60          # a message waiting longer than this in ops/inbox/maestro: MAIL_WAITING (the longest real: 46 min)
FAIL_WINDOW_MIN = 60       # M1 reads the failed runs of the last hour (P4 runs every hour)
FLOW_FROM_MIN = 90         # F1 reads the flow messages sent 90 ...
FLOW_TO_MIN = 30           # ... to 30 min ago (P2 runs every hour: each message is read once)
NOTE_LATE_S = 120          # a flow note counts up to 2 min after the run that took the message ended
HELD_WINDOW_H = 3          # M2's evidence counts the "held" lines of the last 3 hours
CAUSES = (                 # read from the real hand-backs of 7-8 Dec (work/inbox-*/HANDBACK.txt)
    (re.compile(r"Credit balance is too low"), "the account's credit ran out (only the owner adds credit)", "credit"),
    (re.compile(r"Reached max turns \((\d+)\)"), "it ran out of its {0} turns", "turns"),
    # the account's usage limit (13 Dec 2026, 117 failed runs from 17:01Z); anchored at the start: hand-backs quote it too
    (re.compile(r"\AYou've hit your (weekly|5-hour) limit · resets ([^·\n]+?)\s*(?:·|$)", re.M),
     "the account's {0} usage limit stopped it (resets {1})", "usage_limit"),
    (re.compile(r"\AUsage credits ran out before the response was finished"), "the account's usage ran out mid-run",
     "usage_limit"),
)
ASK_MAESTRO = ("Follow P5 in docs/procedures/MAESTRO_PROCEDURES.md: put it right first if it is yours ({fix}); read the "
               "files named; write the cause with its file and line; if a duty or rule of yours should change, write the "
               "change and apply it with tools/crew_change.py (a limit, such as turns, starts, spend or credit, is the "
               "owner's: one message to the owner); write reports/cases/{failure}_<UTC>.md.")
ASK_DESK = ("Maestro cannot take this itself: its own runs are stuck or not starting (the crew's rule: what Maestro cannot "
            "take goes to desk). Read the lines named in ops/inbox/LEDGER.tsv and ops/proc/log.tsv; a limit (the 4 starts "
            "an hour, turns, spend, credit) is the owner's.")
ASK_OWNER = ("The account's credit stopped a Maestro run; every crew run on the same key will stop the same way. Only the "
             "owner adds credit. Maestro's messages wait or go to desk until then.")


def paths():
    p = dict(DEFAULT)
    f = os.environ.get("PROC_PATHS_MAESTRO")
    if f:
        p.update(json.load(open(f)))
    return p


def context(t):
    return {"t": t, "D": t.strftime("%Y%m%d"), "P": paths()}


def ok(ev):
    return {"ok": True, "evidence": ev}


def bad(name, ev, to="maestro", fix="nothing to redo"):
    ask = ASK_MAESTRO.format(fix=fix, failure=name) if to == "maestro" else ASK_DESK if to == "desk" else ASK_OWNER
    return {"ok": False, "failure": name, "evidence": ev, "to": to, "ask": ask}


def at(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


def hm(t):
    return t.strftime("%H:%MZ")


def stamp_of(name):
    """The UTC time in a report's name: 20261208T073534Z_... or a flow note's 20261208T0901Z...; None if it has none."""
    m = re.match(r"(\d{8})T(\d{4})(\d{2})?Z", name)
    if not m:
        return None
    return datetime.datetime.strptime(m.group(1) + m.group(2) + (m.group(3) or "00"), "%Y%m%d%H%M%S").replace(
        tzinfo=datetime.timezone.utc)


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


def runs(rows, member="maestro"):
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


def carriers(rows, mid):
    """The Maestro runs whose message list holds this message id, in start order."""
    return [v for v in runs(rows).values() if mid in v[0][4].split(",")]


def cause(c, task):
    """(words, kind) for a failed run, from its hand-back."""
    try:
        text = open(os.path.join(c["P"]["WORK"], task, "HANDBACK.txt"), encoding="utf-8", errors="replace").read()
    except OSError:
        return "no hand-back", ""
    for rx, words, kind in CAUSES:
        m = rx.search(text)
        if m:
            return words.format(*m.groups()), kind
    return ("no cause written in its hand-back (perhaps its 5-dollar spend cap: python3 tools/context_report.py on its "
            "record)"), ""


def worked_since(rows, since):
    """True when a Maestro run started after `since` ended well: Maestro is working, so it can put a miss right."""
    return any(v[1] and v[1][1] == "done" and at(v[0][0]) >= since for v in runs(rows).values())


def why_missing(c, rows, name, slot):
    """What the ledger says about a duty's message today: its line, the runs that carried it and how they ended."""
    sent = [r for r in rows if r[1] == "duty" and r[2] == "maestro" and r[5].startswith(f"duty {name} slot {slot:%Y-%m-%dT%H:%M}")]
    if not sent:
        missed = [r for r in rows if r[1] == "missed" and r[2] == "maestro" and name in r[5] and at(r[0]) >= slot]
        return (f"the slot was missed ({missed[-1][0]}: {missed[-1][5]})" if missed else
                f"no duty line for {name} since {hm(slot)} (the crew halted, or its tick stopped)")
    parts = [f"duty sent {sent[-1][0]} ({sent[-1][4]})"]
    cs = carriers(rows, sent[-1][4])
    if not cs:
        parts.append("no Maestro run has taken it yet")
    for s, e in cs:
        if not e:
            parts.append(f"run {s[3]} started {s[0]}, still open")
        elif e[1] == "done":
            parts.append(f"run {s[3]} done {e[0]}")
        elif e[1] == "away":
            parts.append(f"run {s[3]} cut off {e[0]}: the AI was away, and its messages wait")
        else:
            parts.append(f"run {s[3]} failed {e[0]}: {cause(c, s[3])[0]}")
    gone = [r for r in rows if r[1] == "undelivered" and r[2] == "maestro" and r[4] == sent[-1][4]]
    if gone:
        parts.append(f"then undelivered: {gone[-1][5]}")
    return "; ".join(parts)


def blocks(text):
    """[(heading, body)] of the report's ### blocks."""
    out, head, body = [], None, []
    for ln in text.splitlines():
        if ln.startswith("### "):
            if head is not None:
                out.append((head, "\n".join(body)))
            head, body = ln[4:], []
        elif ln.startswith("## ") and head is not None:
            out.append((head, "\n".join(body)))
            head, body = None, []
        elif head is not None:
            body.append(ln)
    if head is not None:
        out.append((head, "\n".join(body)))
    return out


def named(member, heading):
    return re.search(rf"(?<![\w-]){re.escape(member)}(?![\w-])", heading, flags=re.I) is not None


def morning_report(c, day_start, slot):
    """(path, text) of today's morning report written since the slot, or (None, "")."""
    found = []
    for p in glob.glob(os.path.join(c["P"]["REPORTS"], f"{day_start:%Y%m%d}T*_inbox.md")):
        s = stamp_of(os.path.basename(p))
        if s and slot <= s <= c["t"]:
            try:
                text = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            if text.startswith("# Morning report"):
                found.append((p, text))
    return sorted(found)[0] if found else (None, "")


def goal_members(text, members):
    """The members whose block in the morning report sets a goal."""
    out = []
    for m in members:
        for head, body in blocks(text):
            if named(m, head) and re.search(r"goal", head + body, flags=re.I):
                out.append(m)
                break
    return out


def slot_today(c, d):
    hh, mm = (int(x) for x in d.get("daily_at", "00:00").split(":"))
    return c["t"].replace(hour=hh, minute=mm, second=0, microsecond=0)


# ---------------------------------------------------------------- P1: the morning report (daily, 08:30)
def d1_morning_report(c):
    d = duty(c, "morning_goals")
    if not d:
        return ok("team.toml has no morning_goals duty: no report due")
    slot = slot_today(c, d)
    if c["t"] < slot:
        return {"skip": True, "evidence": f"the morning duty's slot is {hm(slot)}"}
    rows = ledger(c)
    p, text = morning_report(c, c["t"], slot)
    if not p:
        why = why_missing(c, rows, "morning_goals", slot)
        to = "maestro" if worked_since(rows, slot) else "desk"
        return bad("MORNING_REPORT_MISSING", f"no reports/{c['t']:%Y%m%d}T*_inbox.md starting '# Morning report' since "
                   f"{hm(slot)}: {why}", to=to, fix="write today's morning report now (prompts/start_maestro_morning.md)")
    members = sorted({x["member"] for x in duties(c) if x.get("member")})
    heads = blocks(text)
    absent = [m for m in members if not any(named(m, h) for h, _ in heads)]
    # every member's block sets a goal, also a member with no run since the cut-off (both real reports, 7 and 8 Dec,
    # give those "Goals: their evening duties")
    nogoal = [m for m in members if m not in absent and not any(
        named(m, h) and re.search(r"goal", h + b, flags=re.I) for h, b in heads)]
    if absent or nogoal:
        return bad("MORNING_REPORT_INCOMPLETE", f"{os.path.basename(p)}: " + "; ".join(
            x for x in (f"no ### block names {', '.join(absent)}" if absent else "",
                        f"the block of {', '.join(nogoal)} sets no goal" if nogoal else "") if x)
                   + f" (every member with a duty in team.toml: {', '.join(members)})",
                   fix="add the missing blocks and goals to today's report")
    return ok(f"{os.path.basename(p)}: {len(members)} members, each named, each with a goal")


# ---------------------------------------------------------------- P2: a note for every flow message (hourly, :50)
def flow_notes(c):
    out = []
    for p in glob.glob(os.path.join(c["P"]["REPORTS"], "flow", "*.md")):
        s = stamp_of(os.path.basename(p))
        if s and s <= c["t"]:
            out.append((s, os.path.basename(p)))
    return sorted(out)


def f1_flow_notes(c):
    t = c["t"]
    lo, hi = t - datetime.timedelta(minutes=FLOW_FROM_MIN), t - datetime.timedelta(minutes=FLOW_TO_MIN)
    rows = ledger(c)
    sent = [r for r in rows if r[1] == "flow" and r[2] == "maestro" and r[4] not in ("", "-") and lo < at(r[0]) <= hi]
    if not sent:
        return ok(f"no flow message sent between {hm(lo)} and {hm(hi)}")
    notes, good, missing, later = flow_notes(c), [], [], 0
    for r in sent:
        done = [v for v in carriers(rows, r[4]) if v[1] and v[1][1] == "done"]
        if not done:
            later += 1                     # not taken yet, still running, or failed: P4's (M2, M3, M1)
            continue
        s, e = done[-1]
        start = at(r[0]).replace(second=0) - datetime.timedelta(minutes=1)
        end = at(e[0]) + datetime.timedelta(seconds=NOTE_LATE_S)
        n = [name for when, name in notes if start <= when <= end]
        if n:
            good.append(f"{r[0][11:16]}Z -> {n[0]}")
        else:
            missing.append(f"flow message {r[4]} ({r[0]}, {r[5]}), taken by run {s[3]} (done {e[0]}): no "
                           f"reports/flow/ note stamped {start:%H:%M}-{end:%H:%M}Z; its hand-back: work/{s[3]}/HANDBACK.txt")
    if missing:
        return bad("FLOW_NOTE_MISSING", "; ".join(missing) + (f" (with a note: {', '.join(good)})" if good else ""),
                   fix="write the note now in reports/flow/<YYYYMMDDTHHMMZ>.md, from your hand-back")
    return ok(f"{len(good)} flow message(s) with a note: {', '.join(good)}" + (f"; {later} not finished yet (P4)" if later else ""))


# ---------------------------------------------------------------- P3: the evening recap (daily, 20:30)
def e1_evening_recap(c):
    d = duty(c, "evening_goals")
    if not d:
        return ok("team.toml has no evening_goals duty: no recap due")
    slot = slot_today(c, d)
    if c["t"] < slot:
        return {"skip": True, "evidence": f"the evening duty's slot is {hm(slot)}"}
    rows = ledger(c)
    p = os.path.join(c["P"]["REPORTS"], "evening", f"{c['t']:%Y-%m-%d}.md")
    if not os.path.isfile(p):
        why = why_missing(c, rows, "evening_goals", slot)
        to = "maestro" if worked_since(rows, slot) else "desk"
        return bad("EVENING_RECAP_MISSING", f"no reports/evening/{c['t']:%Y-%m-%d}.md: {why}", to=to,
                   fix="write today's recap now (your evening_goals duty, steps 1-5)")
    text = open(p, encoding="utf-8", errors="replace").read()
    mslot = slot_today(c, duty(c, "morning_goals") or {"daily_at": "07:30"})
    mp, mtext = morning_report(c, c["t"], mslot)
    if not mp:
        return ok(f"{os.path.basename(p)} written; no morning report today to mark it against")
    members = sorted({x["member"] for x in duties(c) if x.get("member")})
    goals = goal_members(mtext, members)
    marked = [m for m in goals if any(named(m, ln) and re.search(r"\b(met|unknown)\b", ln, flags=re.I)
                                      for ln in text.splitlines())]
    unmarked = [m for m in goals if m not in marked]
    if unmarked:
        return bad("EVENING_RECAP_INCOMPLETE", f"{os.path.basename(p)} marks no goal (met, not met or unknown) for "
                   f"{', '.join(unmarked)}, whose goals are in {os.path.basename(mp)}",
                   fix="mark each of those goals, with the file or ledger line that shows it")
    return ok(f"{os.path.basename(p)}: each of the {len(goals)} goals of {os.path.basename(mp)} marked ({', '.join(goals)})")


# ---------------------------------------------------------------- P4: Maestro's own runs (hourly, :55)
def m1_run_failed(c):
    t = c["t"]
    lo = t - datetime.timedelta(minutes=FAIL_WINDOW_MIN)
    rows = ledger(c)
    fails = [r for r in rows if r[1] == "failed" and r[2] == "maestro" and at(r[0]) > lo]
    if not fails:
        return ok(f"no Maestro run failed since {hm(lo)}")
    parts, kinds = [], set()
    for r in fails:
        words, kind = cause(c, r[3])
        kinds.add(kind)
        gone = [x for x in rows if x[1] == "undelivered" and x[3] == r[3]]
        back = [x for x in rows if x[1] == "returned" and x[3] == r[3]]
        parts.append(f"run {r[3]} failed {r[0]} ({r[5]}): {words}; " + (
            f"{len(gone)} message(s) went to desk" if gone else f"{len(back)} message(s) returned for one more try"
            if back else "its messages: see the ledger") + f"; hand-back work/{r[3]}/HANDBACK.txt")
    after = [v for v in runs(rows).values() if v[1] and v[1][1] == "done" and at(v[0][0]) > at(fails[-1][0])]
    ev = "; ".join(parts) + (f"; a later run {after[-1][0][3]} ended well" if after else "; no Maestro run has ended well since")
    return bad("RUN_FAILED", ev, to="owner" if "credit" in kinds else "maestro",
               fix="redo what the failed run left undone")


def m2_mail_waiting(c):
    t = c["t"]
    waiting = []
    for p in glob.glob(os.path.join(c["P"]["MAILBOX"], "*.md")):
        s = stamp_of(os.path.basename(p))
        if s and s <= t:
            waiting.append((s, os.path.basename(p)))
    if not waiting:
        return ok("no message waiting for Maestro")
    waiting.sort()
    age = (t - waiting[0][0]).total_seconds() / 60
    if age <= MAIL_MAX_MIN:
        return ok(f"{len(waiting)} message(s) waiting, the oldest {age:.0f} min ({waiting[0][1]})")
    rows = ledger(c)
    held = [r[0][11:16] for r in rows if r[1] == "held" and r[2] == "maestro"
            and at(r[0]) > t - datetime.timedelta(hours=HELD_WINDOW_H)]
    opened = [v[0] for v in runs(rows).values() if not v[1]]
    last = rows[-1][0] if rows else "none"
    return bad("MAIL_WAITING", f"{len(waiting)} message(s) in ops/inbox/maestro, the oldest {waiting[0][1]} waiting "
               f"{age:.0f} min (line {MAIL_MAX_MIN}); held by the start limit {len(held)} time(s) in the last "
               f"{HELD_WINDOW_H} h ({', '.join(held) or 'none'}); "
               + (f"run {opened[-1][3]} open since {opened[-1][0]}" if opened else "no Maestro run open")
               + f"; the ledger's newest line {last}", to="desk")


def m3_run_hung(c):
    rows = ledger(c)
    opened = [v[0] for v in runs(rows).values() if not v[1]]
    if not opened:
        return ok("no Maestro run open")
    r = opened[-1]
    mins = (c["t"] - at(r[0])).total_seconds() / 60
    lock = os.path.join(c["P"]["LOCKS"], "maestro.lock")
    if mins > RUN_MAX_MIN and os.path.isdir(lock):
        return bad("RUN_HUNG", f"Maestro's run {r[3]} started {r[0]}, open {mins:.0f} min (line {RUN_MAX_MIN}; the longest "
                   f"real run 5.1 min); its lock {lock} is there, so every later message waits. Its pid is in the lock; the "
                   "crew's watchdog stops a run that does no work: see ops/watchdog.tsv", to="desk")
    return ok(f"Maestro's run {r[3]} open {mins:.0f} min")


CHECKS = {"D1": d1_morning_report, "F1": f1_flow_notes, "E1": e1_evening_recap, "M1": m1_run_failed,
          "M2": m2_mail_waiting, "M3": m3_run_hung}
FIXES = {}   # none: a fix comes only from a Maestro proposal whose drill passes (P5, proc_keeper.py adopt)
