#!/usr/bin/env python3
"""The owner's board: every message, who works on what, what ended today and what needs the owner (card tools/cards/board.md).

usage: python3 tools/board.py [--now <UTC>]
           draws ops/board/index.html from what the team already writes. The inbox tick (tools/inbox.py tick) runs it after
           each tick, so the page is at most a minute old; --now is for the tests only.
why: one board shows the messages and what each agent is working on; every message and every task is there, with
     no extra work for the agents. No agent writes to it.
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
import html
import json
import os
import re
import sys
import tomllib
from zoneinfo import ZoneInfo

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
import api_credit  # noqa: E402  (the month's spending on the owner's API key, card R7)
import inbox  # noqa: E402  (reuse: the messages, the ledger, the settings)
import run_lock  # noqa: E402  (reuse: who holds a live run)
import session_record  # noqa: E402  (reuse: refused steps, counted from the record)

ZONE = {"tz": ZoneInfo("UTC")}      # the owner's time zone: team.toml [inbox] time_zone, set by draw()
OUT = os.path.join(LAB, "ops", "board")
NEEDS = ("failed", "held", "missed", "undelivered", "halt", "learning_gap", "flow_error", "learning_error")
CHANGES = os.path.join(LAB, "ops", "changes")
E = html.escape


def hm(t):
    return t.astimezone(ZONE["tz"]).strftime("%H:%M")


def bday(t):
    return t.astimezone(ZONE["tz"]).date()


def stamp_time(s):
    return datetime.datetime.strptime(s, "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc)


def first_line(path, prefix=""):
    for line in inbox._text(path).splitlines():
        if line.strip() and line.strip().startswith(prefix):
            return line.strip()[len(prefix):].strip()
    return ""


def refused(task_dir):
    return sum(len(session_record.refusals(p)) for p in glob.glob(os.path.join(task_dir, "records", "*.jsonl")))


# ---------- what the team wrote ----------
TASK = re.compile(r"inbox-.+-(\d{8}T\d{6}Z)")


def all_messages(today, since=None):
    """Every message in an inbox folder, and every message of an inbox task started today or later (the owner's day): a message
    sent today is moved into a task only at or after its sending, so older task folders cannot hold one (card R1).
    9 Dec 2026 TESTLAB (only the messages of the past 24 hours are kept, and the count matches): with
    since (a UTC time), task folders started at or after since are read instead, so yesterday's folders count too."""
    paths = glob.glob(os.path.join(inbox.BOX, "*", "*.md"))
    for t in glob.glob(os.path.join(LAB, "work", "inbox-*")):
        m = TASK.fullmatch(os.path.basename(t))
        if m and (stamp_time(m.group(1)) >= since if since is not None else bday(stamp_time(m.group(1))) >= today):
            paths += glob.glob(os.path.join(t, "messages", "*.md"))
    out = []
    for p in paths:
        h, body = inbox.read_msg(p)           # a message that cannot be read stops the drawing: the last page stays (R7)
        out.append((inbox.parse_iso(h["Sent"]), h, body, p))
    return sorted(out, key=lambda m: (m[0], m[1]["Id"]), reverse=True)


def working():
    out = []
    for lk in sorted(glob.glob(os.path.join(LAB, "ops", "run_locks", "*.lock"))):
        member = os.path.basename(lk)[:-5]
        pid = run_lock._read(lk, "pid")
        if member == "inbox_tick" or not pid or not run_lock._alive(pid):
            continue
        task, since = run_lock._read(lk, "task"), run_lock._read(lk, "since")
        out.append({"member": member, "task": task, "since": since})      # what it was asked: asked() at drawing
    return out


def hand_records():
    """Every run started by hand (not by the inbox): (start, member, task, record path), from the record file names."""
    out = []
    for p in glob.glob(os.path.join(LAB, "work", "*", "records", "*.jsonl")):
        task = os.path.basename(os.path.dirname(os.path.dirname(p)))
        m = session_record.STAMP.fullmatch(os.path.basename(p))
        if m and not task.startswith("inbox-"):
            out.append((stamp_time(m.group(1)), m.group(2), task, p))
    return out


def done_runs(rows, hand, today):
    out = []
    for r in rows:
        if r["event"] not in ("done", "failed") or bday(inbox.parse_iso(r["time"])) != today:
            continue
        tdir = os.path.join(LAB, "work", r["task"])
        hb = os.path.join(tdir, "HANDBACK.txt")
        result = first_line(hb, "Result:") if os.path.isfile(hb) else ""
        out.append({"time": inbox.parse_iso(r["time"]), "member": r["member"], "task": r["task"], "how": r["event"],
                    "rc": r["detail"] if r["event"] == "failed" else "", "result": result, "refused": refused(tdir), "by": "inbox"})
    for t, member, task, p in hand:
        if bday(t) == today:
            out.append({"time": t, "member": member, "task": task, "how": "ended", "rc": "", "result": "",
                        "refused": len(session_record.refusals(p)), "by": "by hand"})
    return sorted(out, key=lambda x: x["time"], reverse=True)


def next_duty(c, member, now):
    best = None
    for d in c["duty"]:
        if d["member"] != member:
            continue
        if "every_hour_at" in d:
            s = now.replace(minute=int(d["every_hour_at"]), second=0)
            s = s if s >= now else s + datetime.timedelta(hours=1)
        else:
            hh, mm = (int(x) for x in str(d["daily_at"]).split(":"))
            s = now.replace(hour=hh, minute=mm, second=0)
            s = s if s >= now else s + datetime.timedelta(days=1)
        best = s if best is None or s < best else best
    return best


# ---------- the owner's words (card R10: never a code on a card's face) ----------
DUTY_SUBJECT = re.compile(r"duty: ([A-Za-z0-9_]+)")
TASK_CODE = re.compile(r"^[A-Za-z]{0,6}\d+[a-z]?:\s*")          # "T15: ", "NP3: ", "M7: "
TASK_DATE = re.compile(r"\s*\([^()]*\d{4}[^()]*\)\s*$")        # " (6 Dec 2026, afternoon)"


def who(name):
    return {"schedule": "the clock", "owner": "you", "inbox": "the inbox"}.get(name, name.capitalize())


def duty_title(c, name):
    for d in c["duty"]:
        if d.get("name") == name and d.get("title"):
            return str(d["title"])
    return name.replace("_", " ")


def msg_text(c, h):
    m = DUTY_SUBJECT.match(h["Subject"])
    if h["From"] == "schedule" and m:
        return duty_title(c, m.group(1))
    if h["From"] == "inbox":              # the tick's own notes (flow, missed duties, not delivered): their subject
        return h["Subject"][:1].upper() + h["Subject"][1:]
    return f"{who(h['From'])} asked: {h['Subject']}"


def task_title(task):
    """A run started by hand: its TASK.md's first line without the code and the date."""
    p = os.path.join(LAB, "work", task, "TASK.md")
    t = first_line(p).lstrip("#").strip() if os.path.isfile(p) else ""
    t = TASK_DATE.sub("", TASK_CODE.sub("", t)).strip()
    return (t[:1].upper() + t[1:]) if t else "a task started by hand"


def asked(c, task):
    """What the member was asked in this run, in words."""
    if not task.startswith("inbox-"):
        return task_title(task)
    texts = [msg_text(c, inbox.read_msg(p)[0]) for p in sorted(glob.glob(os.path.join(LAB, "work", task, "messages", "*.md")))]
    if not texts:
        return "messages"
    return texts[0] + (f" and {len(texts) - 1} more" if len(texts) > 1 else "")


def blocked(n):
    return "" if not n else f"{n} step{'s' if n > 1 else ''} blocked by the rules"


def need_text(c, r):
    m, d = who(r["member"]) if r["member"] != "-" else "", r["detail"]
    if r["event"] == "failed":
        what = asked(c, r["task"]) if r["task"] != "-" else ""
        return f"{m}'s run failed ({d.replace('rc ', 'exit code ')})" + (f": {what}" if what else "")
    if r["event"] == "missed":
        x = re.match(r"duty (\S+) slot (\S+)", d)
        return (f"{m} missed its {duty_title(c, x.group(1))} at {hm(inbox.parse_iso(x.group(2)))}" if x
                else f"{m} missed a round ({d})")
    if r["event"] == "held":
        return f"{m} was not started: {d.replace(': its messages wait', ', its messages wait')}"
    if r["event"] == "undelivered":
        x = re.match(r"to (\S+) after (\d+) tries", d)
        return (f"A message to {m} failed {x.group(2)} times and went to {who(x.group(1))}" if x
                else f"A message to {m} could not be delivered ({d})")
    if r["event"] == "halt":
        return "Paused: the HALT file is there, so no member is woken and no round is sent"
    if r["event"] == "flow_error":
        return "The 15-minute flow check could not run, so Maestro was not told what is off: " + re.sub(r"^slot \S+ ", "", d)
    if r["event"] == "learning_error":
        return "The evening learning check could not run: " + re.sub(r"^day \S+ ", "", d)
    return d                                       # learning_gap: its detail is already a plain sentence


# ---------- Maestro's changes to the crew (tools/crew_change.py) ----------
def change_rows():
    p = os.path.join(CHANGES, "LEDGER.tsv")
    if not os.path.isfile(p):
        return []
    cols = ("time", "id", "member", "event", "commit", "detail")
    return [dict(zip(cols, ln.rstrip("\n").split("\t"))) for ln in inbox._text(p).splitlines()[1:] if ln.count("\t") == len(cols) - 1]


def change_file(cid):
    """The change's own file (why, evidence, edits), wherever it is now; {} when it cannot be read."""
    for sub in ("applied", "back"):
        p = os.path.join(CHANGES, sub, cid + ".toml")
        if os.path.isfile(p):
            try:
                with open(p, "rb") as fh:
                    return tomllib.load(fh)
            except (OSError, tomllib.TOMLDecodeError):
                return {}
    return {}


def change_lines(today):
    """Each change event of today, in words (card R11): (time, id, event, the line, what is inside)."""
    rows = change_rows()
    what = {r["id"]: r["detail"] for r in rows if r["event"] == "applied"}
    out = []
    for r in rows:
        t = inbox.parse_iso(r["time"])
        if bday(t) != today:
            continue
        whom = "the whole crew" if r["member"] == "crew" else who(r["member"])
        w, f = what.get(r["id"], r["id"]), change_file(r["id"])
        if r["event"] == "applied":
            line = f"Maestro changed how {whom} works: {w}" + (f". Why: {f['why']}" if f.get("why") else "")
        elif r["event"] == "back":
            line = f"Taken back: {w} ({r['detail']})"
        elif r["event"] == "kept":
            line = f"Kept after a day: {w} ({r['detail']})"
        elif r["event"] == "worse":
            line = f"Worse the day after, and it could not be taken back: {w} ({r['detail']})"
        else:
            line = f"{r['event']}: {w}"
        files = [e.get("file", "?") for e in f.get("edit", []) if isinstance(e, dict)]
        inside = (([f"Files changed: {', '.join(files)}"] if files else [])
                  + ([f"Evidence: {', '.join(map(str, f['evidence']))}"] if isinstance(f.get("evidence"), list) else [])
                  + ([f"Version: git commit {r['commit']}"] if r["commit"] not in ("", "-") else [])
                  + [f"Change {r['id']} for {whom}"])
        out.append((t, r["id"], r["event"], line, inside))
    return out


def first_cells(path):
    """The first cell of each data row of a TSV (its header and # lines left out)."""
    out = []
    for line in inbox._text(path).splitlines():
        if line.startswith("/"):
            out.append(line.split("\t"))
    return out


def tidy_asks_waiting(now):
    """Tidy's questions to a seat about its files, over a day old, with folders still there that no YES or KEEP file of
    that seat names (card R12): (seat, asked at, folders, GB)."""
    asks, ok = os.path.join(LAB, "ops", "tidy", "asks"), os.path.join(LAB, "approved", "tidy")
    answered = {}
    for f in sorted(os.listdir(ok)) if os.path.isdir(ok) else []:
        m = re.fullmatch(r"(?:YES|KEEP)_([A-Za-z0-9]+)_\d{8}T\d{6}Z\.tsv", f)
        if m:
            answered.setdefault(m.group(1), set()).update(r[0].rstrip("/") for r in first_cells(os.path.join(ok, f)))
    out = []
    for f in sorted(os.listdir(asks)) if os.path.isdir(asks) else []:
        m = re.fullmatch(r"ASK_([A-Za-z0-9]+)_(\d{8}T\d{6}Z)\.tsv", f)
        if not m or now - stamp_time(m.group(2)) < datetime.timedelta(hours=24):
            continue
        rows = [r for r in first_cells(os.path.join(asks, f))
                if r[0].rstrip("/") not in answered.get(m.group(1), set()) and os.path.lexists(r[0].rstrip("/"))]
        if rows:
            gb = sum(float(r[1]) for r in rows if len(r) > 1 and re.fullmatch(r"\d+(\.\d+)?", r[1]))
            out.append((m.group(1), stamp_time(m.group(2)), len(rows), gb, f))
    return out


def incident_groups(days):
    """Today's incident notes, one group per thing they are about: the file name without its date and a last _<letter>."""
    groups = {}
    for p in glob.glob(os.path.join(LAB, "ops", "incidents", "*.md")):
        b = os.path.basename(p)
        if b[:10] in days:
            groups.setdefault(re.sub(r"_[a-z]$", "", b[11:-3]), []).append(p)
    out = []
    for key, ps in groups.items():
        ps.sort(key=lambda q: (os.path.getmtime(q), q), reverse=True)     # the newest note first
        out.append((os.path.getmtime(ps[0]), key, ps))
    return sorted(out, reverse=True)


# ---------- the page ----------
CSS = """
:root{--bg:#f7f7f8;--panel:#fff;--line:#e6e6ea;--text:#1d1d22;--soft:#5d5d6b;--mute:#8b8b98;--accent:#4f5bd5;--warn:#b26a00}
@media (prefers-color-scheme:dark){:root{--bg:#141417;--panel:#1c1c21;--line:#2c2c33;--text:#ececf1;--soft:#a9a9b6;--mute:#7c7c89;--accent:#8f98ff;--warn:#f0b357}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:13px/1.45 -apple-system,BlinkMacSystemFont,"Inter",system-ui,sans-serif;letter-spacing:-.005em}
.wrap{max-width:1280px;margin:0 auto;padding:22px 26px 40px}
.top{display:flex;align-items:center;justify-content:space-between;margin-bottom:16px}
h1{font-size:19px;font-weight:600;letter-spacing:-.02em;margin:0}
.tick{font-size:12px;color:var(--soft);display:flex;align-items:center;gap:7px}
.dot{width:7px;height:7px;border-radius:50%;background:var(--accent);box-shadow:0 0 0 3px color-mix(in srgb,var(--accent) 20%,transparent)}
#stale{display:none;margin:0 0 14px;padding:8px 12px;border:1px solid var(--warn);border-radius:8px;color:var(--warn)}
.crew{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 20px;padding:0;list-style:none}
.who{display:flex;align-items:center;gap:7px;padding:5px 12px 5px 5px;border:1px solid var(--line);border-radius:999px;background:var(--panel);font-size:12px}
.av{width:22px;height:22px;border-radius:50%;display:grid;place-items:center;font-size:10.5px;font-weight:600;border:1.5px solid var(--line);color:var(--soft);flex:none}
.av.run{border-color:var(--accent);color:var(--accent)}
.mute{color:var(--mute)}.soft{color:var(--soft)}.acc{color:var(--accent)}.warn{color:var(--warn)}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;align-items:start}
@media (max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
h2{margin:0 0 9px;font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.07em;color:var(--mute);display:flex;align-items:center;gap:7px}
.n{font-size:11px;font-weight:500;padding:0 7px;border-radius:999px;border:1px solid var(--line);color:var(--soft);text-transform:none;letter-spacing:0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:9px 11px;margin-bottom:8px}
.card.need{border-left:3px solid var(--warn)}
.row{display:flex;align-items:center;gap:7px}.nm{font-weight:600;font-size:12.5px}
.tm{margin-left:auto;font-size:11px;color:var(--mute);font-variant-numeric:tabular-nums;white-space:nowrap}
.ask{display:block;margin-top:5px;font-size:12.5px;overflow-wrap:anywhere}
details.card summary{list-style:none;cursor:pointer}details.card summary::-webkit-details-marker{display:none}
.inside{margin-top:6px}
.meta{margin-top:6px;display:flex;gap:6px;flex-wrap:wrap}
.chip{font-size:11px;color:var(--soft);border:1px solid var(--line);border-radius:6px;padding:0 6px;overflow-wrap:anywhere}
.empty{border:1px dashed var(--line);border-radius:10px;padding:16px 10px;text-align:center;color:var(--mute);font-size:12px}
.sec{margin:26px 0 10px}
.tl{border-left:1px solid var(--line);margin-left:8px;padding-left:16px}
.ev{position:relative;padding:4px 0}
.ev:before{content:"";position:absolute;left:-20px;top:11px;width:7px;height:7px;border-radius:50%;background:var(--bg);border:1.5px solid var(--mute)}
.ev summary{display:flex;gap:12px;align-items:baseline;cursor:pointer;list-style:none;font-size:12.5px}
.ev summary::-webkit-details-marker{display:none}
.ev .t{width:40px;flex:none;color:var(--mute);font-variant-numeric:tabular-nums}
.ev .fr{width:170px;flex:none;color:var(--soft)}
.ev pre{margin:6px 0 10px 52px;padding:10px 12px;background:var(--panel);border:1px solid var(--line);border-radius:8px;white-space:pre-wrap;font:12px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--text)}
.hand summary{cursor:pointer;font-size:12.5px;color:var(--soft)}
.hl{list-style:none;margin:8px 0 0;padding:0;font-size:12px;color:var(--soft)}
.hl li{padding:4px 0;border-top:1px solid var(--line);overflow-wrap:anywhere}
.hl .t{color:var(--mute);font-variant-numeric:tabular-nums;margin-right:8px}
footer{margin-top:28px;color:var(--mute);font-size:11.5px}
"""

JS = """<script>
/* card tools/cards/board.md R9: reload every 30 s; a page drawn over 180 s ago says STALE (the clock has stopped drawing it). */
/* A reload keeps what the owner opened and where he was on the page. */
(function(){var d=Date.parse(document.body.dataset.drawn),k="board-open";
try{var o=JSON.parse(sessionStorage.getItem(k)||"{}");(o.ids||[]).forEach(function(i){
var e=document.querySelector('details[data-id="'+CSS.escape(i)+'"]');if(e){e.open=true;}});window.scrollTo(0,o.y||0);}catch(e){}
function check(){if(Date.now()-d>180*1000){var s=document.getElementById("stale");s.style.display="block";}}
check();setInterval(check,5000);setTimeout(function(){try{sessionStorage.setItem(k,JSON.stringify({y:window.scrollY,
ids:[].map.call(document.querySelectorAll("details[open]"),function(e){return e.dataset.id;})}));}catch(e){}
location.reload();},30*1000);})();
</script>"""


def credit_line(now):
    """The month's spending on the owner's API key (card R7, tools/cards/api_credit.md), or "" when the key is off."""
    name, credit, stop = api_credit.usage()
    if not name:
        return ""
    month = now.strftime("%Y-%m")
    try:
        dollars, runs = api_credit.spent(month)
    except (OSError, ValueError) as e:
        return f"API credit: this month's spending cannot be counted ({e})"
    return (f"API credit: ${dollars:.2f} of ${credit:.0f} this month ({runs} runs); the crew's runs use it until "
            f"${stop:.0f}, then your subscription")


def crew_split():
    """team.toml [crew_split] (the owner: members and abilities); {} when absent or unreadable."""
    try:
        with open(os.path.join(LAB, "team.toml"), "rb") as fh:
            return tomllib.load(fh).get("crew_split", {})
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def crew_label(split, m):
    """(the name shown, the tag after it): a member by its name; an ability by its name, its job and its member."""
    if not split:
        return m.capitalize(), ""
    names = split.get("names", {})
    if m in split.get("members", []):
        return names.get(m, m.capitalize()), ("parked" if m in split.get("parked", []) else "")
    base = m.rstrip("0123456789")
    who = split.get("ability_of", {}).get(base)
    if not who:
        return m.capitalize(), ""
    job = split.get("ability_name", {}).get(base, base)
    owner = "you" if who == "owner" else names.get(who, who.capitalize())
    return m.capitalize(), f"ability ({job}) of {owner}"


def initials(name):
    return E("C" if name == "schedule" else name[:2].capitalize() if name in ("tally", "tidy") else name[:1].upper())


def card(member, time_text, ask, chips, cls="", run=False, data="", hover=""):
    chip = "".join(f'<span class="chip">{c}</span>' for c in chips if c)
    tip = f' title="{E(hover)}"' if hover else ""
    return (f'<div class="card {cls}"{data}{tip}><div class="row"><span class="av{" run" if run else ""}">{initials(member)}</span>'
            f'<span class="nm">{E(who(member) if member != "owner" else "You")}</span><span class="tm">{time_text}</span></div>'
            f'<div class="ask">{ask}</div>' + (f'<div class="meta">{chip}</div>' if chip else "") + '</div>')


def column(sid, title, items, empty, n=None):
    body = "".join(items) or f'<div class="empty">{empty}</div>'
    return f'<section id="{sid}"><h2>{title} <span class="n">{len(items) if n is None else n}</span></h2>{body}</section>'


def draw(now):
    c = inbox.cfg()
    ZONE["tz"] = ZoneInfo(c["time_zone"])
    place = c["time_zone"].rsplit("/", 1)[-1].replace("_", " ")
    rows = inbox.ledger_rows()
    today = bday(now)
    msgs = all_messages(today)
    work = working()
    hand = hand_records()
    done = done_runs(rows, hand, today)
    members = list(c["members"])

    waiting = []
    for sent, h, body, p in msgs:
        if os.path.basename(os.path.dirname(p)) in members and os.path.dirname(os.path.dirname(p)) == inbox.BOX:
            tries = int(h["Tries"]) if str(h["Tries"]).isdigit() else 0
            waiting.append(card(h["To"], hm(sent), E(msg_text(c, h)), [f"tried {tries} time{'s' if tries > 1 else ''} before" if tries else ""],
                                data=f' data-id="{E(h["Id"])}"', hover=f'{h["Id"]} ({os.path.relpath(p, LAB)})'))
    waiting.reverse()                         # oldest first: the next to be picked up on top

    working_cards = []
    for w in work:
        since = hm(inbox.parse_iso(w["since"])) if re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", w["since"]) else E(w["since"] or "?")
        working_cards.append(card(w["member"], f"since {since}", E(asked(c, w["task"])), ["&#9680; working"], run=True,
                                  hover=f"work/{w['task']}"))

    done_cards, hand_rows = [], []
    for x in done:
        ref = blocked(x["refused"])
        ref = f'<span class="warn">{ref}</span>' if ref else ""
        if x["by"] == "by hand":              # many on a building day: one folded card, each run a line inside
            hand_rows.append(f'<li title="{E("work/" + x["task"])}"><span class="t">{hm(x["time"])}</span>{E(who(x["member"]))} '
                             f'&middot; {E(task_title(x["task"]))}' + (f" &middot; {ref}" if ref else "") + "</li>")
            continue
        how = "&#10003; done" if x["how"] == "done" else "&#9632; failed, " + E(x["rc"].replace("rc ", "exit code "))
        res = E(x["result"]) if x["result"] else '<span class="mute">no summary written</span>'
        ask = f'<b>{E(asked(c, x["task"]))}</b><br>{res}'
        done_cards.append(card(x["member"], hm(x["time"]), ask, [how, ref], cls="need" if x["how"] == "failed" else "",
                               hover=f"work/{x['task']}"))
    n_done = len(done_cards) + len(hand_rows)
    if hand_rows:
        done_cards.append(f'<details class="card hand" data-id="hand-runs"><summary>{len(hand_rows)} runs started by hand today (by the desk or a '
                          f'coordinator, not by the inbox)</summary><div class="inside"><ul class="hl">{"".join(hand_rows)}</ul></div></details>')

    need_cards = []
    for r in rows:
        if r["event"] in NEEDS and bday(inbox.parse_iso(r["time"])) == today:
            need_cards.append(card(r["member"] if r["member"] != "-" else "schedule", hm(inbox.parse_iso(r["time"])), E(need_text(c, r)),
                                   [], cls="need", hover=f'{r["event"]}: {r["detail"]}' + (f' (work/{r["task"]})' if r["task"] != "-" else "")))
    for sent, h, body, p in msgs:
        if os.path.dirname(p) == os.path.join(inbox.BOX, "owner"):
            need_cards.append(card(h["From"], hm(sent), E(f"{who(h['From'])} wrote to you: {h['Subject']}"), [], cls="need",
                                   hover=h["Id"]))
    days = {today.isoformat(), now.date().isoformat()}
    for t, key, ps in incident_groups(days):
        newest = first_line(ps[0]).lstrip("#").strip()
        notes = "".join(f'<li title="{E(os.path.relpath(q, LAB))}">{E(first_line(q).lstrip("#").strip())}</li>' for q in ps)
        need_cards.append(f'<details class="card need" data-id="incident-{E(key)}"><summary><span class="row"><span class="av">!</span>'
                          f'<span class="nm">{E(key.replace("_", " "))}</span><span class="tm">{len(ps)} note{"s" if len(ps) > 1 else ""} today'
                          f'</span></span><span class="ask">{E(newest)}</span></summary><div class="inside"><ul class="hl">{notes}</ul></div></details>')
    for seat, t, n, gb, f in tidy_asks_waiting(now):        # card R12: a test left on the disk, its seat silent for a day
        when = t.astimezone(ZONE["tz"]).strftime("%d %b %H:%M")
        need_cards.append(card("tidy", when, E(f"{seat} has not answered Tidy about {n} folder{'s' if n != 1 else ''} of its "
                                               f"files ({gb:.1f} GB) since {when}"), [], cls="need", hover=f"ops/tidy/asks/{f}"))
    changes = change_lines(today)
    for t, cid, ev, line, inside in changes:
        if ev == "worse":                     # the program could not take it back: only the owner can (card R11)
            need_cards.append(card("maestro", hm(t), E(line), [], cls="need", hover=f"ops/changes/LEDGER.tsv: {cid}"))
    ch = "".join(f'<details class="ev" data-id="change-{E(cid)}-{E(ev)}"><summary><span class="t">{hm(t)}</span><span>{E(line)}</span>'
                 f'</summary><div class="inside"><ul class="hl">{"".join(f"<li>{E(x)}</li>" for x in inside)}</ul></div></details>'
                 for t, cid, ev, line, inside in changes)
    if os.path.exists(os.path.join(LAB, "ops", "HALT")):
        need_cards.insert(0, card("schedule", "", "Paused: the HALT file is there, so no member is woken and no round is sent",
                                  [], cls="need", hover="ops/HALT"))
    away = inbox.ai(now, "line", now)     # the AI is used up or does not answer (tools/ai_away.py)
    if away:
        need_cards.insert(0, card("schedule", "", E(away), [], cls="need", hover="ops/ai_away/LEDGER.tsv"))

    running = {w["member"] for w in work}
    split = crew_split()
    order = ([m for m in split.get("members", []) if m in members] + [m for m in members if m not in split.get("members", [])]
             if split else members)
    crew = []
    for m in order:
        ends = [(inbox.parse_iso(r["time"]), r["event"]) for r in rows if r["member"] == m and r["event"] in ("done", "failed", "away")]
        ends += [(t, "started by hand") for t, who, task, p in hand if who == m]
        last = max(ends, default=None)
        when = "" if last is None else (hm(last[0]) if bday(last[0]) == today else last[0].astimezone(ZONE["tz"]).strftime("%d %b %H:%M"))
        lastx = f"last {when} {last[1]}" if last else "no run yet"
        nd = next_duty(c, m, now)
        nxt = ("next round " + hm(nd) + ("" if bday(nd) == today else " tomorrow")) if nd else "works when asked"
        state = '<span class="acc">&#9680; working</span>' if m in running else '<span class="mute">&#9675; idle</span>'
        label, tag = crew_label(split, m)
        if split and tag.startswith("ability") and not any('class="sub' in x for x in crew):
            crew.append('<li class="sub mute">Abilities, each called for one job by its member:</li>')
        crew.append(f'<li class="who" data-member="{E(m)}"><span class="av{" run" if m in running else ""}">{initials(m)}</span>'
                    f'{E(label)} {state} <span class="mute">&middot; {E(tag) + " &middot; " if tag else ""}{lastx} &middot; {nxt}</span></li>')
        if split and m == "labowner" and "sleuth" in split.get("members", []):   # Sleuth is a seat, not started by the clock
            crew.append('<li class="who" data-member="sleuth"><span class="av">S</span>Sleuth <span class="mute">&middot; '
                        + E(split.get("seat", {}).get("sleuth", "a seat")) + ' &middot; works with you</span></li>')

    tl = []
    for sent, h, body, p in msgs:
        if bday(sent) != today:
            continue
        subject = msg_text(c, h) if h["From"] == "schedule" else h["Subject"]
        tl.append(f'<details class="ev" data-id="{E(h["Id"])}"><summary><span class="t">{hm(sent)}</span>'
                  f'<span class="fr">{E(who(h["From"]))} &rarr; {E(who(h["To"]))}</span><span>{E(subject)}</span></summary>'
                  f'<div class="inside"><pre>{E(body.strip())}</pre></div></details>')

    b = now.astimezone(ZONE["tz"])
    day = f"{b.strftime('%A')} {b.day} {b.strftime('%B')}"
    drawn = inbox.iso(now)
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width\">"
            f"<title>Board</title><style>{CSS}</style></head>\n<body data-drawn=\"{drawn}\"><div class=\"wrap\">\n"
            f'<p id="stale">STALE: this page was drawn at {hm(now)} and the clock has not drawn it since. Is the 1-minute clock running?</p>\n'
            f'<div class="top"><h1>Board</h1><div class="tick"><span class="dot"></span>{day} &middot; drawn {hm(now)} {E(place)} time, again each minute</div></div>\n'
            + (f'<p id="credit" class="mute">{E(cl)}</p>\n' if (cl := credit_line(now)) else "")
            + f'<section id="members"><ul class="crew">{"".join(crew)}</ul></section>\n<div class="grid">\n'
            + column("waiting", "Waiting", waiting, "Nothing waiting")
            + column("working", "Working", working_cards, "Nobody is working")
            + column("done", "Done today", done_cards, "No run ended today", n_done)
            + column("needs", "Needs you", need_cards, "Nothing needs you")
            + f'</div>\n<section id="changes" class="sec"><h2>Changed today <span class="n">{len(changes)}</span></h2>'
            f'<div class="tl">{ch or "<div class=empty>Maestro changed nothing in how the crew works today</div>"}</div></section>\n'
            + f'<section id="messages" class="sec"><h2>Messages today <span class="n">{len(tl)}</span></h2>'
            f'<div class="tl">{"".join(tl) or "<div class=empty>No message today</div>"}</div></section>\n'
            "<footer>Drawn by tools/board.py from ops/inbox (messages, ledger), work/ (hand-backs, records), ops/run_locks and "
            "ops/incidents, ops/changes. No agent writes this page. Click a message to read it whole.</footer>\n"
            f"</div>{JS}</body></html>\n")


# ---------- the Crew tab's data (TESTLAB 15:47Z 8 Dec 2026) ----------
# Tasks disappear once they are closed at the end of the day. feed() writes ops/board/crew.json each minute with the board: the
# open tasks, the tasks closed today (gone the next day, his day), and today's messages between the agents. The UI's Crew
# tab only prints it.
FEED_HOURS = 24       # 9 Dec 2026 TESTLAB: every message of the last 24 h, no cap (was the newest 300)
OPEN_STEP_ROLE = {"J1": "tester", "T2": "tester", "T3": "tester", "V1": "tester", "X1": "tester", "Y1": "owner"}


def iso_or(s):
    return s if isinstance(s, str) and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", s) else ""


def lab_tasks(now):
    """The test lab's batch: each tool, its open step and whose it is; the queue behind it; the flow guard's open cases."""
    out = []
    try:
        with open(os.path.join(LAB, "ops", "scheduler", "batch.json")) as fh:
            batch = json.load(fh)
    except (OSError, ValueError):
        batch = {}
    for tool, rec in (batch.get("active") or {}).items():
        try:
            with open(os.path.join(LAB, "testlab", "tools", tool, ".keeper", "state.json")) as fh:
                st = json.load(fh)
        except (OSError, ValueError):
            continue
        open_steps = [(v.get("opened", ""), k) for k, v in (st.get("steps") or {}).items() if v.get("closed") is None]
        opened, step = max(open_steps) if open_steps else ("", "-")
        role = OPEN_STEP_ROLE.get(step, "builder")
        agent = rec.get(role, role) if role != "owner" else "owner"
        what = f"build {tool}: step {step}" + (f" (blocked: {st['blocked'][:140]})" if st.get("blocked") else "")
        out.append({"agent": agent, "state": "blocked" if st.get("blocked") else "working", "what": what,
                    "since": iso_or(rec.get("entered")), "step_since": iso_or(opened), "from": "lab owner",
                    "source": f"testlab/tools/{tool}/.keeper/state.json"})
    for tool in batch.get("queue") or []:
        out.append({"agent": "lab owner", "state": "waiting", "what": f"build {tool}: waits for a place in the batch",
                    "since": "", "from": "lab owner", "source": "ops/scheduler/batch.json"})
    try:
        with open(os.path.join(LAB, "ops", "flow_guard", "state.json")) as fh:
            cases = json.load(fh).get("cases") or {}
    except (OSError, ValueError):
        cases = {}
    for key, v in cases.items():
        out.append({"agent": "lab owner", "state": "case", "what": key, "since": iso_or(v.get("opened")),
                    "from": "flow guard", "source": "ops/flow_guard/state.json"})
    return out


def answered():
    """ops/board/answered.tsv (8 Dec 16:27Z, TESTLAB): message id, when, who, why. A note to the owner that the lab owner has
    answered or handled; the board shows it as done with the why. Only the lab owner writes it (append only)."""
    out = {}
    try:
        with open(os.path.join(LAB, "ops", "board", "answered.tsv"), encoding="utf-8") as fh:
            for line in fh:
                f = line.rstrip("\n").split("\t")
                if len(f) >= 4 and not line.startswith("#"):
                    out[f[0]] = f[3]
    except OSError:
        pass
    return out


def keeper_wait_tool(h):
    """The tool of a keeper note "<tool>: waits for the owner" (8 Dec 16:23Z), else None."""
    m = re.fullmatch(r"([a-z0-9_]+): waits for the owner", h.get("Subject") or "")
    return m.group(1) if h.get("From") == "keeper" and m else None


def tool_waits_for_owner(tool):
    """True only while the tool's open step is Y1 (his yes before real days) and it is not blocked: everything else is the
    lab owner's (his yes only for money and critical things)."""
    try:
        with open(os.path.join(LAB, "testlab", "tools", tool, ".keeper", "state.json")) as fh:
            st = json.load(fh)
    except (OSError, ValueError):
        return True                                       # unreadable: keep showing it
    open_steps = [(v.get("opened", ""), k) for k, v in (st.get("steps") or {}).items() if v.get("closed") is None]
    step = max(open_steps)[1] if open_steps else ""
    return step == "Y1" and not st.get("blocked")


def feed(now):
    c = inbox.cfg()
    ZONE["tz"] = ZoneInfo(c["time_zone"])
    rows = inbox.ledger_rows()
    today = bday(now)
    msgs = all_messages(today)
    members = list(c["members"])
    tasks, owner_seen = [], {}
    for sent, h, body, p in msgs:                         # newest first
        box = os.path.basename(os.path.dirname(p))
        if os.path.dirname(os.path.dirname(p)) != inbox.BOX:
            continue
        if box in members:
            tasks.append({"agent": h["To"], "state": "waiting", "what": msg_text(c, h), "since": inbox.iso(sent),
                          "from": who(h["From"]), "source": os.path.relpath(p, LAB)})
        elif box == "owner" and bday(sent) == today:      # a note to the owner: shown on its day; the same note once, the newest
            key = (h["From"], h["Subject"])
            if key in owner_seen:
                owner_seen[key]["times"] += 1
                continue
            owner_seen[key] = {"agent": "owner", "state": "needs you", "what": f"{who(h['From'])} wrote to you: {h['Subject']}",
                               "since": inbox.iso(sent), "from": who(h["From"]), "source": os.path.relpath(p, LAB), "times": 1}
            why = answered().get(h.get("Id") or "")      # 8 Dec 16:27Z, TESTLAB: a note the lab owner answered (ops/board/answered.tsv)
            if why:
                owner_seen[key]["state"] = "done"
                owner_seen[key]["what"] += ": answered by the lab owner, " + why
            tool = keeper_wait_tool(h)                    # 8 Dec 16:23Z, TESTLAB:
            if tool and not tool_waits_for_owner(tool):  # a keeper note whose tool has moved on is answered, not "needs you"
                owner_seen[key]["state"] = "done"
                owner_seen[key]["what"] += ": answered, the tool moved on"
            tasks.append(owner_seen[key])
    for w in working():
        tasks.append({"agent": w["member"], "state": "working", "what": asked(c, w["task"]), "since": iso_or(w["since"]),
                      "from": "", "source": "work/" + w["task"]})
    tasks += lab_tasks(now)
    # the ledger's failed runs are the closed-today list below; its holds and misses are events, not tasks (the board keeps them)
    for x in done_runs(rows, hand_records(), today):          # closed today: shown until the end of the owner's day, then gone
        tasks.append({"agent": x["member"], "state": "done" if x["how"] in ("done", "ended") else "failed",
                      "what": asked(c, x["task"]) + (f": {x['result']}" if x["result"] else ""), "since": inbox.iso(x["time"]),
                      "from": "", "source": "work/" + x["task"]})
    order = {"needs you": 0, "blocked": 1, "case": 2, "working": 3, "waiting": 4, "failed": 5, "done": 6}
    tasks.sort(key=lambda t: (order.get(t["state"], 9), t["since"] or "9"))
    since = now - datetime.timedelta(hours=FEED_HOURS)
    talk = [{"time": inbox.iso(sent), "from": who(h["From"]), "to": who(h["To"]), "subject": h["Subject"], "id": h["Id"]}
            for sent, h, body, p in all_messages(today, since) if since <= sent <= now]
    return {"drawn": inbox.iso(now), "zone": c["time_zone"], "day": today.isoformat(),
            "rule": "open tasks, and tasks closed today until the end of the day ",
            "tasks": tasks, "messages": talk, "messages_hours": FEED_HOURS,
            "counts": {k: sum(1 for t in tasks if t["state"] == k) for k in order}}


def write_feed(d):
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, f".crew.json.{os.getpid()}.tmp")
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(d, fh, ensure_ascii=False, indent=1)
        os.replace(tmp, os.path.join(OUT, "crew.json"))
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def write(page):
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, f".index.html.{os.getpid()}.tmp")
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(page)
        os.replace(tmp, os.path.join(OUT, "index.html"))
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def main(a):
    now = None
    if a[:1] == ["--now"] and len(a) == 2:
        now = inbox.parse_iso(a[1])
    elif a:
        print(__doc__)
        return 2
    now = inbox.utc(now)
    try:
        write_feed(feed(now))                 # the Crew tab's data (UI2): its failure is said, the board is still drawn
    except Exception as e:
        print(f"board: crew feed not written, the last one stays: {type(e).__name__}: {e}", file=sys.stderr)
    try:
        write(draw(now))
    except Exception as e:  # the last page stays; the reason is said (card R7)
        print(f"board: not drawn, the last page stays: {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
