#!/usr/bin/env python3
"""The 15-minute flow check: what is off in the crew's flow, told to Maestro only when something is (card
tools/cards/flow_check.md).

usage: python3 tools/flow_check.py [--now <UTC>]
           prints what the check would find for the window ending now, and sends nothing, writes nothing. The inbox
           tick (tools/inbox.py tick) runs the check itself once per slot of team.toml [inbox] flow_every_minutes and
           sends Maestro one message when it finds something; --now is for the tests only.
why: book chapter 54: work that is stuck looks like silence, so a program asks every quarter of an hour.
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
import sys

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import inbox  # noqa: E402  (reuse: cfg, ledger_rows, read_msg, post, log, the clock's format)

LAB = inbox.LAB
MAX_BACK = datetime.timedelta(hours=24)        # card R2: a window reaches at most a day back (H3)


def slot_of(now, every):
    return now.replace(minute=now.minute - now.minute % every, second=0, microsecond=0)


def window_start(rows, now, every):
    """The previous good check's time (its "flow" line); on the first check, one slot back; never over a day (R2, H5)."""
    done = [inbox.parse_iso(r["time"]) for r in rows if r["event"] == "flow"]
    start = max(done) if done else now - datetime.timedelta(minutes=every)
    return max(start, now - MAX_BACK)


def hm(t):
    return t.strftime("%H:%MZ")


def find(c, rows, start, now):
    """Each thing off in (start, now], as (whose, line); each thing belongs to one window by its own time (R2, H2)."""
    things = []
    inside = lambda t: start < t <= now
    wait = datetime.timedelta(minutes=int(c["flow_waiting_minutes"]))
    for member in c["members"]:
        for p in sorted(glob.glob(os.path.join(inbox.BOX, member, "*.md"))):
            h, _ = inbox.read_msg(p)
            sent = inbox.parse_iso(h["Sent"])
            if inside(sent + wait):
                things.append((member, f"a message waits in {member}'s inbox since {hm(sent)}, over {wait.seconds // 60} min: "
                                       f"\"{h['Subject']}\" from {h['From']} (ops/inbox/{member}/{os.path.basename(p)})"))
    for r in rows:
        t = inbox.parse_iso(r["time"])
        if not inside(t):
            continue
        m, task = r["member"], r["task"]
        if r["event"] == "failed":
            things.append((m, f"{m}'s run failed at {hm(t)} ({r['detail']}): work/{task}/HANDBACK.txt"))
        elif r["event"] == "held":
            things.append((m, f"{m} was not started at {hm(t)}: {r['detail']} (ops/inbox/LEDGER.tsv)"))
        elif r["event"] == "done" and task.startswith("inbox-"):
            hb = os.path.join(LAB, "work", task, "HANDBACK.txt")
            text = inbox._text(hb) if os.path.isfile(hb) else ""
            if not any(line.startswith("Result:") for line in text.splitlines()):
                things.append((m, f"{m}'s run ended at {hm(t)} with no Result line: work/{task}/HANDBACK.txt"))
    for p in sorted(glob.glob(os.path.join(LAB, "ops", "incidents", "*.md"))):
        t = datetime.datetime.fromtimestamp(int(os.path.getmtime(p)), datetime.timezone.utc)
        if inside(t):
            title = inbox._text(p).splitlines()[0].lstrip("#").strip() if inbox._text(p).strip() else "(empty)"
            things.append(("-", f"a new incident note at {hm(t)}: {title} (ops/incidents/{os.path.basename(p)})"))
    return things


def run(c, now):
    """The tick's step (R1, R3, R4, R5): once per slot; one message to flow_to when something not about it is off."""
    every = int(c["flow_every_minutes"])
    if every <= 0:
        return
    to = str(c["flow_to"])
    slot = inbox.iso(slot_of(now, every))
    rows = inbox.ledger_rows()
    if any(r["event"] in ("flow", "flow_error") and r["detail"].startswith(f"slot {slot} ") for r in rows):
        return
    if inbox.ai(now, "quiet", now):       # the AI is away, or has just come back: what waits is not stuck. The next window starts here
        inbox.log(now, "flow", to, "-", "-", f"slot {slot} found 0 (not looked: the AI is away, or has just come back)")
        return
    start = window_start(rows, now, every)
    try:
        things = find(c, rows, start, now)
    except Exception as e:  # noqa: BLE001  (R5, H4: whatever breaks the check, the tick goes on)
        print(f"inbox: flow check failed ({type(e).__name__}: {e}): nothing sent")
        inbox.log(now, "flow_error", to, "-", "-", f"slot {slot} {type(e).__name__}: {e}")
        return
    sent = [line for whose, line in things if whose != to]          # R4, H1: never about flow_to to flow_to
    mine = len(things) - len(sent)
    mid = "-"
    if sent:
        n = len(sent)
        mid = inbox.post("inbox", to, f"flow: {n} thing{'s' if n != 1 else ''} off since {hm(start)}",
                         f"The flow check (tools/flow_check.py, card tools/cards/flow_check.md) found these between {hm(start)} "
                         f"and {hm(now)} (UTC). For each: chase the member with one message, or send labowner one message when "
                         "no member can put it right; the owner only for money, live trading, data at risk or a paste "
                         "only they can run (your role file, Flow).\n\n" + "\n".join(f"- {line}" for line in sent), now)
    inbox.log(now, "flow", to, "-", mid, f"slot {slot} found {len(things)}" + (f" ({mine} about {to}, not sent)" if mine else ""))


def main(a):
    now = None
    if a[:1] == ["--now"] and len(a) == 2:
        try:
            now = inbox.parse_iso(a[1])
        except ValueError:
            return inbox.refuse(f"--now must be YYYY-MM-DDTHH:MM:SSZ, got {a[1]!r}")
    elif a:
        print(__doc__)
        return 2
    now = inbox.utc(now)
    c = inbox.cfg()
    every = int(c["flow_every_minutes"]) or 15
    start = window_start(inbox.ledger_rows(), now, every)
    things = find(c, inbox.ledger_rows(), start, now)
    print(f"flow check {hm(start)} to {hm(now)} (UTC), by hand: nothing sent" + ("" if things else "; nothing off"))
    for whose, line in things:
        print(f"- {line}" + (f"  [about {whose}: never sent to {whose}]" if whose == c["flow_to"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
