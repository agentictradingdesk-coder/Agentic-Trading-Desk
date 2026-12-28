#!/usr/bin/env python3
"""The members' inboxes, and the 1-minute tick that wakes the right member (card tools/cards/inbox.md).

usage: python3 tools/inbox.py send <from> <to> <subject> (--text <body> | --file <path>) [--reply-to <id>]
           one message into ops/inbox/<to>/; prints its id. exit 2 refused, 3 too many hops (write to maestro)
       python3 tools/inbox.py send ... --ask
           the same, and the message expects an answer: the tick's open-question watch follows it (card R15)
       python3 tools/inbox.py watch <member> [--once]
           for a member's LIVE session (run it as a monitor): marks the member live (ops/live/<member>.alive), prints one
           line per new message and moves it to ops/inbox/<member>/live_read/; the tick starts no run for a live member
           (card R14)
       python3 tools/inbox.py list
           each inbox's waiting messages, and each member's state
       python3 tools/inbox.py tick [--now <UTC>] [--starter <program>]
           the Mac's scheduler runs this every minute (never a member: guard_bash refuses it). It closes finished runs
           (a failed run's messages go back, then to maestro), sends the scheduled duties, and starts each member with
           mail and no run going through tools/start_agent.sh. When the AI is used up or does not answer, nobody is
           started and nobody has failed until it is back (tools/ai_away.py). --now and --starter are for the tests only.
why: members talk to each other without anyone watching; a 1-minute program checks all inboxes and wakes up the right
     member.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import datetime
import glob
import os
import re
import secrets
import shutil
import subprocess
import sys
import time

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
import run_lock  # noqa: E402  (reuse: a member's lock, and the tick's own)
import team  # noqa: E402

BOX = os.path.join(LAB, "ops", "inbox")
LEDGER = os.path.join(BOX, "LEDGER.tsv")
NAME = re.compile(r"[A-Za-z0-9_-]+")
SYSTEM = ("schedule", "inbox")          # the tick's own names: never a sender from the command line
MAX_BODY = 64 * 1024
LIVE_DIR = os.path.join(LAB, "ops", "live")     # card R14: <member>.alive, refreshed by `watch` while a live session runs
LIVE_FRESH = datetime.timedelta(minutes=3)
ASKS = os.path.join(BOX, "ASKS.tsv")            # card R15: messages sent with --ask
ANSWERS = os.path.join(BOX, "ANSWERS.tsv")      # card R15: every reply (its id, the id it answers)
ASK_WAIT = datetime.timedelta(minutes=15)       # no answer this long: an alarm to the asker and to [inbox] flow_to
UNREAD_WAIT = datetime.timedelta(minutes=10)    # an answer left unread this long in the asker's inbox: the same alarm
ASK_DAYS = 2                                    # an ask older than this is no longer watched
ATTACH = os.path.join(BOX, "attachments")       # card R16: copies of files a message names outside the crew folder
ATTACH_MAX_BYTES = 2 * 1024 * 1024
ATTACH_MAX_FILES = 5
PATH_RX = re.compile(r"(?<![\w.])(/(?:Volumes|Users|home|private|tmp|opt|var|mnt|media|srv)/[^\s`'\"<>()\[\]{},;|]+)")
FIELDS = ("From", "To", "Sent", "Subject", "Id", "Hops", "Reply-to", "Tries")
AWAY = "75"                             # start_agent.sh ends with it when the AI is away: nobody was started, and nobody has failed
CUT_OFF = "\n\nThis was given to {member} once before, in work/{task}. That run was cut off, because the AI was away. Look there first: a part of it may be done.\n"
ENDS = ("done", "failed", "away", "limit")   # how a run can end in the ledger; "limit" stands in the lab's own ledger from 20 to 24 December


def cfg():
    c = dict(team.load(LAB).get("inbox", {}))
    c.setdefault("members", [])
    c.setdefault("readers", [])
    for k, v in (("max_hops", 3), ("max_starts_per_hour", 4), ("max_tries", 2), ("grace_minutes", 30),
                 ("dead_minutes", 10), ("max_turns", 40), ("claude_config_dir", ""), ("duty", []),
                 ("time_zone", "UTC"), ("flow_every_minutes", 0), ("flow_waiting_minutes", 30), ("flow_to", "maestro"), ("rounds_only", []), ("learning_check_at", ""), ("learning_members", []), ("outbox", {}), ("no_start_limit", []), ("member_max_turns", {})):
        c.setdefault(k, v)
    return c


def utc(now=None):
    return now or datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s):
    return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)


def _text(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


# ---------- messages ----------
def read_msg(path):
    head, _, body = _text(path).partition("\n\n")
    h = {}
    for line in head.splitlines():
        k, _, v = line.partition(": ")
        h[k] = v
    return h, body


def write_msg(folder, h, body):
    """One message, whole or not at all: a hidden temporary name in the same folder, then a rename (card R1)."""
    os.makedirs(folder, exist_ok=True)
    tmp = os.path.join(folder, f".{h['Id']}.tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write("".join(f"{k}: {h[k]}\n" for k in FIELDS) + "\n" + body.rstrip("\n") + "\n")
    os.replace(tmp, os.path.join(folder, h["Id"] + ".md"))
    return h["Id"]


def find_msg(mid):
    for p in (glob.glob(os.path.join(BOX, "*", mid + ".md")) + glob.glob(os.path.join(BOX, "*", "live_read", mid + ".md"))
              + glob.glob(os.path.join(LAB, "work", "inbox-*", "messages", mid + ".md"))):
        return p
    return None


def post(frm, to, subject, body, now, hops=0, reply_to="-"):
    t = utc(now)
    mid = f"{t.strftime('%Y%m%dT%H%M%SZ')}_{frm}_{secrets.token_hex(3)}"
    h = {"From": frm, "To": to, "Sent": iso(t), "Subject": " ".join(subject.split()), "Id": mid, "Hops": str(hops),
         "Reply-to": reply_to, "Tries": "0"}
    out = write_msg(os.path.join(BOX, to), h, body)
    if reply_to not in (None, "", "-"):
        _row(ANSWERS, ("answer_id", "answers", "to", "sent"), (mid, reply_to, to, iso(t)))
    return out


def _row(path, head, row):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new = not os.path.isfile(path)
    with open(path, "a", encoding="utf-8") as fh:
        if new:
            fh.write("\t".join(head) + "\n")
        fh.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in row) + "\n")


def _rows(path):
    if not os.path.isfile(path):
        return []
    lines = _text(path).splitlines()
    head = lines[0].split("\t") if lines else []
    return [dict(zip(head, ln.split("\t"))) for ln in lines[1:] if ln.count("\t") == len(head) - 1]


def attach(frm, text, now):
    """card R16: each file the body names by an absolute path outside the crew folder is copied (up to ATTACH_MAX_FILES, each up
    to ATTACH_MAX_BYTES) into ops/inbox/attachments/<stamp>_<from>_<hex>/, and the body gets a list of the copies, so a member
    whose file tools cannot read that path can still read it. A folder, a missing file or a large one is listed as not copied.
    9 Dec 2026: an asker named a file on the data drive, which the receiver could not open."""
    lab = os.path.realpath(LAB) + os.sep
    found = []
    for m in PATH_RX.finditer(text):
        p = m.group(1).rstrip(".:")
        if p not in found and not (os.path.realpath(p) + os.sep).startswith(lab):
            found.append(p)
    if not found:
        return text
    folder = os.path.join(ATTACH, f"{utc(now).strftime('%Y%m%dT%H%M%SZ')}_{frm}_{secrets.token_hex(3)}")
    lines, copied = [], 0
    for p in found:
        if os.path.isfile(p) and os.path.getsize(p) <= ATTACH_MAX_BYTES and copied < ATTACH_MAX_FILES:
            os.makedirs(folder, exist_ok=True)
            dest = os.path.join(folder, f"{copied + 1}_{os.path.basename(p)}")
            shutil.copyfile(p, dest)
            copied += 1
            lines.append(f"- {p} -> {os.path.relpath(dest, LAB)}")
        else:
            why = ("a folder" if os.path.isdir(p) else "not found" if not os.path.exists(p)
                   else f"over {ATTACH_MAX_BYTES // (1024 * 1024)} MB" if os.path.getsize(p) > ATTACH_MAX_BYTES else "too many files")
            lines.append(f"- {p}: not copied ({why})")
    return text.rstrip("\n") + "\n\nattachments (copies inside the crew folder, readable by every member):\n" + "\n".join(lines) + "\n"


def owner_gate(frm, to, subject, text):
    """Crew rule 1 (10 Dec 2026, a fully autonomous desk): a message that asks the owner for a decision goes out only when it is marked
    with a word of team.toml [inbox] owner_is_asked_about (tools/owner_ask_check.py); notices pass. None when it may go."""
    if to != "owner" or frm == "owner":
        return None
    try:
        import owner_ask_check as m  # noqa: PLC0415  (here: a project may have the mail without it)
    except ImportError as e:
        if e.name != "owner_ask_check":
            raise
        return None
    body = f"{subject}\n{text or ''}"
    r = m.refusal(body)
    q = m.question(body)
    if q:
        m.log("inbox", frm, "inbox.send", "refused" if r else "asked", q)
    return r


def send(a, now=None):
    c = cfg()
    if len(a) < 3:
        return refuse("send needs <from> <to> <subject>")
    frm, to, subject, rest = a[0], a[1], a[2], a[3:]
    text, reply_to, ask = None, None, False
    while rest:
        if rest[0] == "--text" and len(rest) > 1:
            text, rest = rest[1], rest[2:]
        elif rest[0] == "--file" and len(rest) > 1:
            try:
                text = _text(rest[1])
            except OSError as e:
                return refuse(f"cannot read {rest[1]}: {e}")
            rest = rest[2:]
        elif rest[0] == "--reply-to" and len(rest) > 1:
            reply_to, rest = rest[1], rest[2:]
        elif rest[0] == "--ask":
            ask, rest = True, rest[1:]
        else:
            return refuse(f"unknown option {rest[0]}")
    gate = owner_gate(frm, to, subject, text)
    if gate:
        print(f"inbox: REFUSED: {gate}")
        return 3
    code, why, hops = check_send(c, frm, to, subject, text, reply_to)
    if code == 3:
        print(f"inbox: REFUSED: {why}")
        return 3
    if code:
        return refuse(why)
    text = attach(frm, text, now)
    mid = post(frm, to, subject, text, now, hops, reply_to or "-")
    if ask:
        _row(ASKS, ("id", "from", "to", "sent", "subject"), (mid, frm, to, iso(utc(now)), " ".join(subject.split())))
    print(mid)
    return 0


# ---------- live sessions (card R14) and open questions (card R15) ----------
def live(member, now):
    """True when a live session of the member ran `watch` in the last LIVE_FRESH (its .alive file is that fresh)."""
    p = os.path.join(LIVE_DIR, member + ".alive")
    try:
        return utc(now) - datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc) <= LIVE_FRESH
    except OSError:
        return False


def watch(a, sleep=20):
    """A member's live session runs this as a monitor: every message that reaches its inbox is printed (one line) and moved to
    ops/inbox/<member>/live_read/, and ops/live/<member>.alive is refreshed, so the tick starts no inbox run for it. 9 Dec 2026:
    answers went to short inbox runs of the asker and never reached the live session that asked."""
    if not a or not NAME.fullmatch(a[0]):
        return refuse("watch needs <member>")
    member, once = a[0], "--once" in a[1:]
    c = cfg()
    if member not in set(c["members"]) | set(c["readers"]):
        return refuse(f"{member!r} is not a member or reader in team.toml [inbox]")
    os.makedirs(LIVE_DIR, exist_ok=True)
    seen = os.path.join(BOX, member, "live_read")
    while True:
        now = utc()
        with open(os.path.join(LIVE_DIR, member + ".alive"), "w", encoding="utf-8") as fh:
            fh.write(f"pid {os.getpid()} at {iso(now)}\n")
        for p in sorted(glob.glob(os.path.join(BOX, member, "*.md"))):
            try:
                h, _ = read_msg(p)
                os.makedirs(seen, exist_ok=True)
                dest = os.path.join(seen, os.path.basename(p))
                os.replace(p, dest)
            except OSError:
                continue                  # taken by a run that started before this session went live
            log(now, "live_read", member, "-", h.get("Id", "-"), f"from {h.get('From', '-')}")
            re_ = h.get("Reply-to", "-")
            print(f"INBOX {h.get('Id', '-')} from {h.get('From', '-')}: {h.get('Subject', '')}"
                  + (f" (answer to {re_})" if re_ not in ("", "-") else "") + f" -> {os.path.relpath(dest, LAB)}", flush=True)
        if once:
            return 0
        time.sleep(sleep)


def questions(c, now):
    """card R15: each message sent with --ask in the last ASK_DAYS days: no answer after ASK_WAIT, or an answer still waiting
    unread in the asker's inbox after UNREAD_WAIT, gives one alarm message to the asker and to [inbox] flow_to."""
    done = {(r["ids"], r["detail"].split(":", 1)[0]) for r in ledger_rows() if r["event"] == "ask_alarm"}
    answers = _rows(ANSWERS)
    for a in _rows(ASKS):
        try:
            sent = parse_iso(a["sent"])
        except (KeyError, ValueError):
            continue
        if now - sent > datetime.timedelta(days=ASK_DAYS):
            continue
        got = [r for r in answers if r.get("answers") == a["id"]]
        alarms = []
        if not got and now - sent >= ASK_WAIT:
            alarms.append(("no_answer", f"no answer from {a['to']} after {int((now - sent).total_seconds() // 60)} min"))
        for r in got:
            if os.path.isfile(os.path.join(BOX, a["from"], r["answer_id"] + ".md")) and now - parse_iso(r["sent"]) >= UNREAD_WAIT:
                alarms.append((f"unread {r['answer_id']}", f"the answer {r['answer_id']} from {a['to']} is unread in "
                                                           f"ops/inbox/{a['from']}/ after {int(UNREAD_WAIT.total_seconds() // 60)} min"))
        for kind, why in alarms:
            if (a["id"], kind) in done:
                continue
            body = (f"Open question {a['id']} (\"{a['subject']}\", from {a['from']} to {a['to']}, sent {a['sent']}): {why}.\n"
                    f"Asker: read ops/inbox/{a['from']}/ (or run python3 tools/inbox.py watch {a['from']} in your live session).\n")
            for who in dict.fromkeys((a["from"], c["flow_to"])):
                if who in set(c["members"]) | set(c["readers"]):
                    post("inbox", who, f"open question: {why}", body, now)
            log(now, "ask_alarm", a["from"], "-", a["id"], f"{kind}: {why}")


def check_send(c, frm, to, subject, text, reply_to):
    """(0, "", hops) when a message may be sent; (2, why, 0) refused (card R2); (3, why, 0) too many hops (card R3)."""
    names = set(c["members"]) | set(c["readers"])
    for who, role in ((frm, "sender"), (to, "receiver")):
        if not NAME.fullmatch(who or "") or who not in names:
            return 2, f"{role} {who!r} is not a member or reader in team.toml [inbox]", 0
    if frm == "owner" or frm in SYSTEM:
        return 2, f"no message is sent in the name of {frm!r}: the owner speaks in the thread, the schedule is the tick's", 0
    if not (subject or "").strip() or text is None or not text.strip():
        return 2, "a message needs a subject and a body", 0
    if len(text.encode("utf-8")) > MAX_BODY:
        return 2, f"the body is over {MAX_BODY // 1024} KB: put it in a file of your own and name the file", 0
    hops = 0
    if reply_to:
        p = find_msg(reply_to) if NAME.fullmatch(reply_to) else None
        if not p:
            return 2, f"no message {reply_to!r} to reply to", 0
        hops = int(read_msg(p)[0].get("Hops", "0")) + 1
        if hops > int(c["max_hops"]):
            return 3, (f"this reply would be hop {hops}, past max_hops {c['max_hops']}: two members cannot answer "
                       "each other without end. Write to maestro instead, with what is still open."), 0
    return 0, "", hops


def cfg_problem(c):
    """Why team.toml [inbox] cannot be used, or None (card R13)."""
    both = sorted(set(c["members"]) & set(c["readers"]))
    if both:
        return f"team.toml [inbox]: {', '.join(both)} is both a member and a reader: a seat's mail would wake the member"
    if not isinstance(c["outbox"], dict):
        return "team.toml [inbox] outbox must be a table: member = \"folder\""
    stray = sorted(m for m in c["outbox"] if m not in c["members"])
    if stray:
        return f"team.toml [inbox] outbox names {', '.join(stray)}, not a member"
    return None


def send_outbox(c, now):
    """Each file in a shell-less member's outbox folder, sent in its name once its run is over (card R12)."""
    for member, folder in sorted(c["outbox"].items()):
        if running(member):
            continue
        box = os.path.join(LAB, folder)
        for p in sorted(glob.glob(os.path.join(box, "*.md"))):
            head, _, body = _text(p).partition("\n\n")
            h = {}
            for ln in head.splitlines():
                k, sep, v = ln.partition(":")
                if sep:
                    h[k.strip()] = v.strip()
            reply = h.get("Reply-to") if h.get("Reply-to") not in (None, "", "-") else None
            code, why, hops = check_send(c, member, h.get("To", ""), h.get("Subject", ""), body, reply)
            name = os.path.basename(p)
            if code == 0:
                mid = post(member, h["To"], h["Subject"], body, now, hops, reply or "-")
                dest = "sent"
                log(now, "outbox_sent", member, "-", mid, f"{folder}/{name} to {h['To']}")
            else:
                dest = "refused"
                log(now, "undelivered", member, "-", "-", f"{folder}/{name}: {why}")
            os.makedirs(os.path.join(box, dest), exist_ok=True)
            os.replace(p, os.path.join(box, dest, name))


def refuse(why):
    print(f"inbox: REFUSED: {why}", file=sys.stderr)
    return 2


# ---------- the ledger ----------
def ledger_rows():
    if not os.path.isfile(LEDGER):
        return []
    rows = []
    for line in _text(LEDGER).splitlines()[1:]:
        p = line.split("\t")
        if len(p) == 6:
            rows.append(dict(zip(("time", "event", "member", "task", "ids", "detail"), p)))
    return rows


def log(now, event, member="-", task="-", ids="-", detail="-"):
    os.makedirs(BOX, exist_ok=True)
    new = not os.path.isfile(LEDGER)
    with open(LEDGER, "a", encoding="utf-8") as fh:
        if new:
            fh.write("time\tevent\tmember\ttask\tids\tdetail\n")
        fh.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in (iso(now), event, member, task, ids, detail)) + "\n")


def running(member):
    lock = os.path.join(LAB, "ops", "run_locks", member + ".lock")
    pid = run_lock._read(lock, "pid") if os.path.isdir(lock) else ""
    return bool(pid) and run_lock._alive(pid)


# ---------- the tick ----------
def ai(now, what, *a):
    """One question to tools/ai_away.py, when this project has it: is the AI there? None when nobody knows: whatever breaks it, the tick
    goes on (R5)."""
    try:
        import ai_away  # noqa: PLC0415  (here, so that a broken program never stops the tick from loading)
        return getattr(ai_away, what)(*a)
    except ImportError as e:
        if e.name != "ai_away":           # a project without it is no trouble
            check_error(now, "ai_away_error", "-", "is the AI there", e)
    except Exception as e:  # noqa: BLE001
        check_error(now, "ai_away_error", "-", "is the AI there", e)
    return None


def close_runs(c, now, rows):
    """Each started run that ended: done (rc 0), away (the AI was used up or did not answer: its messages wait, and no try is counted) or
    failed; a failed run's messages go back, or to maestro (card R7)."""
    ended = {r["task"] for r in rows if r["event"] in ENDS}
    failed_now = set()
    for r in rows:
        if r["event"] != "start" or r["task"] in ended:
            continue
        task, member = r["task"], r["member"]
        hb = os.path.join(LAB, "work", task, "HANDBACK.txt")
        lines = _text(hb).splitlines() if os.path.isfile(hb) else []
        rc = next((ln[3:] for ln in reversed(lines) if re.fullmatch(r"rc=-?\d+", ln.strip())), None)
        if rc is None:
            if running(member) or now - parse_iso(r["time"]) < datetime.timedelta(minutes=int(c["dead_minutes"])):
                continue
            rc = "none"
        if rc == "0":
            log(now, "done", member, task, r["ids"])
            continue
        if rc == AWAY or ai(now, "away", member, hb, rc, now):
            log(now, "away", member, task, r["ids"], "the AI was away: its messages wait")
            failed_now.add(member)
            for p in sorted(glob.glob(os.path.join(LAB, "work", task, "messages", "*.md"))):
                h, body = read_msg(p)
                told = rc == AWAY or "That run was cut off, because the AI was away." in body
                write_msg(os.path.join(BOX, member), h, body if told else body.rstrip("\n") + CUT_OFF.format(member=member, task=task))
                os.remove(p)
            continue
        log(now, "failed", member, task, r["ids"], f"rc {rc}")
        failed_now.add(member)
        for p in sorted(glob.glob(os.path.join(LAB, "work", task, "messages", "*.md"))):
            h, body = read_msg(p)
            h["Tries"] = str(int(h.get("Tries", "0")) + 1)
            if int(h["Tries"]) >= int(c["max_tries"]):
                lead = str(c["flow_to"])      # the member who takes what is stuck (team.toml [inbox] flow_to)
                to = ("desk" if "desk" in c["readers"] else "owner") if member == lead else lead
                post("inbox", to, f"not delivered: {h['Id']} to {member}",
                     f"{member}'s run failed {h['Tries']} times on this message (last: task {task}, rc {rc}). "
                     "The message:\n\n" + _text(p), now)
                log(now, "undelivered", member, task, h["Id"], f"to {to} after {h['Tries']} tries")
            else:
                write_msg(os.path.join(BOX, member), h, body)
                log(now, "returned", member, task, h["Id"], f"tries {h['Tries']}")
            os.remove(p)
    return failed_now


def duty_slot(d, now):
    if "every_hour_at" in d:
        s = now.replace(minute=int(d["every_hour_at"]), second=0)
        return s if s <= now else s - datetime.timedelta(hours=1)
    hh, mm = (int(x) for x in str(d["daily_at"]).split(":"))
    s = now.replace(hour=hh, minute=mm, second=0)
    return s if s <= now else s - datetime.timedelta(days=1)


def send_duties(c, now, rows):
    """Each duty once per slot, never late past the grace; a missed slot told to maestro (card R6)."""
    missed = []
    for d in c["duty"]:
        name, member = d["name"], d["member"]
        mine = [r for r in rows if r["member"] == member and r["detail"].startswith(f"duty {name} ")]
        on = [r for r in mine if r["event"] == "duty_on"]
        if not on:
            log(now, "duty_on", member, "-", "-", f"duty {name} on")
            continue
        slot = duty_slot(d, now)
        if slot < parse_iso(on[0]["time"]) or any(r["detail"] == f"duty {name} slot {iso(slot)}" for r in mine):
            continue
        if ai(now, "shut", member, now):  # the AI is away: when it is back, one round goes out for all that were missed
            continue
        back = ai(now, "back_since", member, slot)
        if now - (back or slot) <= datetime.timedelta(minutes=int(c["grace_minutes"])):
            late = "\n\nThe AI was away. This one round stands for all that were missed in that time." if back else ""
            mid = post("schedule", member, f"duty: {name} ({iso(slot)})", d["text"].rstrip("\n") + late, now)
            log(now, "duty", member, "-", mid, f"duty {name} slot {iso(slot)}")
            supersede_duty(member, name, mid, now)
        else:
            sent = [r["detail"].split(" slot ")[1] for r in mine if r["event"] == "duty"]
            log(now, "missed", member, "-", "-", f"duty {name} slot {iso(slot)}")
            missed.append(f"- {member}: duty {name}, slot {iso(slot)} not sent ({iso(now)} is past the grace of "
                          f"{c['grace_minutes']} min); last sent slot {sent[-1] if sent else 'none'}; slots between are missed too")
    if missed:
        post("inbox", str(c["flow_to"]), "missed duties", "The tick found these duty slots too late to send:\n" + "\n".join(missed), now)


def supersede_duty(member, name, newest, now):
    """Only the newest waiting copy of one duty stays in a member's inbox (ruling 12 Dec part 1 point 4): the older copies
    are moved to ops/inbox/<member>/superseded/ (kept, never deleted), one ledger line each."""
    for p in sorted(glob.glob(os.path.join(BOX, member, "*.md"))):
        h, _ = read_msg(p)
        if h.get("From") == "schedule" and h.get("Id") != newest and h.get("Subject", "").startswith(f"duty: {name} ("):
            dest = os.path.join(BOX, member, "superseded")
            os.makedirs(dest, exist_ok=True)
            shutil.move(p, os.path.join(dest, os.path.basename(p)))
            log(now, "superseded", member, "-", h["Id"], f"duty {name}: a newer copy {newest} waits")


def task_lessons(member, subjects):
    """9 Dec 2026 (TESTLAB):
    the held lessons Archie placed on this member or on the duty this run does (the lessons table's applies_to,
    lessons/LESSONS.tsv, read by tools/archie/where.py),
    written into the run's TASK.md. Never stops the tick: any fault gives no block."""
    try:
        import importlib.util  # noqa: PLC0415
        sp = importlib.util.spec_from_file_location("archie_where", os.path.join(LAB, "tools", "archie", "where.py"))
        w = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(w)
        b = w.block(w.member_keys(member, subjects))
        return ("\n" + b) if b else ""
    except Exception:  # noqa: BLE001
        return ""


def start(c, member, now, starter):
    waiting = sorted(glob.glob(os.path.join(BOX, member, "*.md")))
    task = f"inbox-{member}-{now.strftime('%Y%m%dT%H%M%SZ')}"
    tdir = os.path.join(LAB, "work", task)
    os.makedirs(os.path.join(tdir, "messages"))
    ids, lines, subjects = [], [], []
    for p in waiting:                     # moved before the start: no message is in two runs (card R4, H4)
        h, _ = read_msg(p)
        shutil.move(p, os.path.join(tdir, "messages", os.path.basename(p)))
        ids.append(h["Id"])
        subjects.append(h["Subject"])
        lines.append(f"  - {h['Id']}: from {h['From']}, \"{h['Subject']}\" (hops {h['Hops']}, tries {h['Tries']})")
    with open(os.path.join(tdir, "TASK.md"), "w", encoding="utf-8") as fh:
        fh.write(f"# {task}: messages for {member} ({iso(now)})\n\n- role: {member}\n"
                 f"- task: read each message in work/{task}/messages/ and deal with it as your start message says.\n"
                 "- messages:\n" + "\n".join(lines) + f"\n- written by tools/inbox.py tick at {iso(now)}.\n"
                 + task_lessons(member, subjects))
    env = dict(os.environ)
    if c["claude_config_dir"]:
        env["CLAUDE_CONFIG_DIR"] = os.path.expandvars(os.path.expanduser(c["claude_config_dir"].replace("$HOME", "~", 1)))
    env["PATH"] = os.pathsep.join([os.path.expanduser("~/.local/bin"), "/opt/homebrew/bin", "/usr/local/bin", env.get("PATH", "/usr/bin:/bin")])
    with open(os.path.join(tdir, "HANDBACK.txt"), "w", encoding="utf-8") as out:   # the run keeps its own copy of the file
        p = subprocess.Popen(["/bin/sh", "-c", '"$0" "$@"; echo "rc=$?"', starter, member, task, "--night", "--prompt-file",
                              "prompts/start_inbox.md", "--max-turns", str(c["member_max_turns"].get(member, c["max_turns"]))],
                             cwd=LAB, stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, env=env, start_new_session=True)
    log(now, "start", member, task, ",".join(ids), f"pid {p.pid}")


def tick(now, starter):
    c = cfg()
    if run_lock.take("inbox_tick", "tick", os.getpid()) != 0:
        return 3
    try:
        rc = _work(c, now, starter)
        draw_board(now)                   # after the work, inside the tick's lock: one drawing at a time
        return rc
    finally:
        run_lock.release("inbox_tick", os.getpid())


def draw_board(now):
    """The owner's board (tools/board.py, card board.md R7): drawn after each tick; a failure is said, never stops the tick."""
    try:
        b = subprocess.run([sys.executable, os.path.join(TOOLS, "board.py"), "--now", iso(now)], cwd=LAB,
                           capture_output=True, text=True, timeout=50, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as e:
        print(f"inbox: board not drawn ({type(e).__name__}): the last page stays")
        return
    if b.returncode != 0:
        print(f"inbox: board not drawn (exit {b.returncode}): {(b.stderr or b.stdout).strip()[-300:]}")


def flow(c, now):
    """The 15-minute flow check (tools/flow_check.py, card flow_check.md): whatever breaks it, the tick goes on (R5)."""
    try:
        import flow_check  # noqa: PLC0415  (here, so a broken check never stops the tick from loading)
        flow_check.run(c, now)
    except Exception as e:  # noqa: BLE001
        check_error(now, "flow_error", str(c["flow_to"]), "flow check", e)


def testlab_guard(now):
    """The test lab's flow guard (testlab/keeper/flow_guard.py, TESTLAB seat, 8 Dec 2026): never stops the tick (R5)."""
    guard = os.path.join(LAB, "testlab", "keeper", "flow_guard.py")
    if not os.path.isfile(guard):         # a project with no test lab
        return
    try:
        g = subprocess.run([sys.executable, "-B", guard], cwd=LAB,
                           capture_output=True, text=True, timeout=90)
        if g.returncode:
            check_error(now, "testlab_guard_error", "-", "test lab flow guard", RuntimeError((g.stderr or g.stdout)[-300:]))
    except (OSError, subprocess.TimeoutExpired) as e:
        check_error(now, "testlab_guard_error", "-", "test lab flow guard", e)


def proc_tick(now):
    """The procedure keeper (tools/proc/proc_keeper.py, TESTLAB seat, 8 Dec 2026: Baker's procedures run on their clocks, known fixes applied, the rest a case to Baker): never stops the tick (R5)."""
    keeper = os.path.join(LAB, "tools", "proc", "proc_keeper.py")
    if not os.path.isfile(keeper):        # a project with no procedures
        return
    try:
        g = subprocess.run([sys.executable, "-B", keeper, "tick"], cwd=LAB,
                           capture_output=True, text=True, timeout=90)
        if g.returncode:
            check_error(now, "proc_keeper_error", "-", "procedure keeper", RuntimeError((g.stderr or g.stdout)[-300:]))
    except (OSError, subprocess.TimeoutExpired) as e:
        check_error(now, "proc_keeper_error", "-", "procedure keeper", e)


def learning(c, now):
    """The evening learning loop's check (tools/learning_check.py, card learning_check.md): never stops the tick (R5)."""
    try:
        import learning_check  # noqa: PLC0415  (here, so a broken check never stops the tick from loading)
        learning_check.run(c, now)
    except Exception as e:  # noqa: BLE001
        check_error(now, "learning_error", "-", "learning check", e)


def check_error(now, event, member, name, e):
    """A check that cannot run is printed at every tick and written once an hour, so a broken check never floods the
    ledger and the owner's board (card flow_check.md R5, learning_check.md R5)."""
    print(f"inbox: {name} not run ({type(e).__name__}: {e})")
    if not any(r["event"] == event and now - parse_iso(r["time"]) < datetime.timedelta(hours=1) for r in ledger_rows()):
        log(now, event, member, "-", "-", f"{type(e).__name__}: {e}")


def _work(c, now, starter):
    """One tick's work: close ended runs, then (unless ops/HALT) send the duties due and start each member with mail."""
    rows = ledger_rows()
    failed_now = close_runs(c, now, rows)
    send_outbox(c, now)                   # card R12: answers of the members with no shell
    try:
        questions(c, now)                 # card R15: never stops the tick
    except Exception as e:  # noqa: BLE001
        log(now, "error", "-", "-", "-", f"questions: {e}")
    halt = os.path.exists(os.path.join(LAB, "ops", "HALT"))
    if halt:
        if not any(r["event"] == "halt" and now - parse_iso(r["time"]) < datetime.timedelta(hours=1) for r in rows):
            log(now, "halt", detail="ops/HALT is there: no duty sent, no run started")
        print("inbox: ops/HALT is there: no duty sent, no run started")
        return 0
    send_duties(c, now, ledger_rows())
    flow(c, now)                          # before the starts: Maestro is woken in this same tick
    learning(c, now)
    if not ai(now, "quiet", now):         # while the AI is away, and while one starts after the other, what waits is not stuck
        testlab_guard(now)                # the test lab's flow guard: its messages start in this same tick
    proc_tick(now)                        # the procedure keeper: Baker's cases start in this same tick
    rows = ledger_rows()
    hour = now - datetime.timedelta(hours=1)
    for member in ai(now, "order", c["members"]) or c["members"]:
        if not glob.glob(os.path.join(BOX, member, "*.md")) or member in failed_now or running(member):
            continue
        if live(member, now):             # card R14: its live session reads its mail (watch); no inbox run
            continue
        if member in c["rounds_only"] and not any(read_msg(p)[0].get("From") == "schedule"
                                                  for p in glob.glob(os.path.join(BOX, member, "*.md"))):
            continue                      # card R11: its mail waits for its round
        recent = [r for r in rows if r["member"] == member and parse_iso(r["time"]) > hour]
        idle = {r["task"] for r in recent if r["event"] in ("away", "limit")}   # the AI was away: such a run did no work and does not count
        if member not in c["no_start_limit"] and sum(r["event"] == "start" and r["task"] not in idle for r in recent) >= int(c["max_starts_per_hour"]):
            if not any(r["event"] == "held" for r in recent):
                log(now, "held", member, detail=f"{c['max_starts_per_hour']} starts in the last hour: its messages wait")
            continue
        why = ai(now, "why_not", member, now)
        if why:
            print(f"inbox: {member} waits: {why}")
            continue
        start(c, member, now, starter)
    ai(now, "tell", now)                  # the owner hears once that the AI is away, and what a program finds in that time
    return 0


def show():
    c = cfg()
    rows = ledger_rows()
    for name in list(c["members"]) + list(c["readers"]):
        waiting = sorted(glob.glob(os.path.join(BOX, name, "*.md")))
        state = ""
        if name in c["members"]:
            starts = [r for r in rows if r["member"] == name and r["event"] == "start"]
            last = starts[-1] if starts else None
            end = next((r["event"] for r in rows if last and r["task"] == last["task"] and r["event"] in ENDS), "running or not closed")
            state = ("running now; " if running(name) else "") + (f"last start {last['time']} {last['task']} ({end})" if last else "never started")
        print(f"{name}: {len(waiting)} waiting" + (f"; {state}" if state else ""))
        for p in waiting:
            h, _ = read_msg(p)
            print(f"  {h['Id']}  from {h['From']}  \"{h['Subject']}\"  (tries {h['Tries']})")
    return 0


def main(a):
    if a and a[0] in ("send", "list", "tick", "watch"):
        why = cfg_problem(cfg())
        if why:
            return refuse(why)
    if a and a[0] == "send":
        return send(a[1:])
    if a == ["list"]:
        return show()
    if a and a[0] == "watch":
        return watch(a[1:])
    if a and a[0] == "tick":
        now, starter, rest = None, os.path.join(LAB, "tools", "start_agent.sh"), a[1:]
        while rest:
            if rest[0] == "--now" and len(rest) > 1:
                try:
                    now = parse_iso(rest[1])
                except ValueError:
                    return refuse(f"--now must be YYYY-MM-DDTHH:MM:SSZ, got {rest[1]!r}")
                rest = rest[2:]
            elif rest[0] == "--starter" and len(rest) > 1:
                starter, rest = os.path.abspath(rest[1]), rest[2:]
            else:
                return refuse(f"unknown option {rest[0]}")
        return tick(utc(now), starter)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
