#!/usr/bin/env python3
"""The evening learning loop's check: what the loop should have left today, each gap a ledger line the owner's board
shows (card tools/cards/learning_check.md).

usage: python3 tools/learning_check.py [--now <UTC>]
           prints the gaps it would find today and writes nothing. The inbox tick runs it once a day at team.toml
           [inbox] learning_check_at and writes each gap in ops/inbox/LEDGER.tsv; --now is for the tests only.
why: learning is enforced: the notebooks and the learnings are kept current.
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
import inbox  # noqa: E402  (reuse: cfg, ledger_rows, read_msg, log, the clock's format)
import session_record  # noqa: E402  (reuse: the record names)

LAB = inbox.LAB


def day_of(t):
    return t.date().isoformat()


def changed_on(path, day):
    return os.path.isfile(path) and day_of(datetime.datetime.fromtimestamp(os.path.getmtime(path), datetime.timezone.utc)) == day


def learnings_sent(day):
    """Who sent Archie a "learnings:" message today (UTC day of its Sent line)."""
    out = set()
    for p in glob.glob(os.path.join(inbox.BOX, "archie", "*.md")) + glob.glob(os.path.join(LAB, "work", "inbox-archie-*", "messages", "*.md")):
        h, _ = inbox.read_msg(p)
        if h.get("Subject", "").startswith("learnings:") and h.get("Sent", "")[:10] == day:
            out.add(h.get("From", ""))
    return out


def worked(member, rows, day):
    """A start today for other messages than its evening review duty alone, or a run started by hand today (R2)."""
    review = {r["ids"] for r in rows if r["event"] in ("duty", "resent") and r["member"] == member and r["detail"].startswith("duty evening_review")}
    for r in rows:
        if r["event"] == "start" and r["member"] == member and r["time"][:10] == day and set(r["ids"].split(",")) - review:
            return True
    for p in glob.glob(os.path.join(LAB, "work", "*", "records", "*.jsonl")):
        m = session_record.STAMP.fullmatch(os.path.basename(p))
        if m and m.group(2) == member and not os.path.basename(os.path.dirname(os.path.dirname(p))).startswith("inbox-"):
            if f"{m.group(1)[:4]}-{m.group(1)[4:6]}-{m.group(1)[6:8]}" == day:
                return True
    return False


def find(c, now):
    day, rows = day_of(now), inbox.ledger_rows()
    sent = learnings_sent(day)
    gaps = []
    for m in c["learning_members"]:
        if not worked(m, rows, day):
            continue
        if m not in sent:
            gaps.append((m, f"{m.capitalize()} worked today and sent Archie no learnings"))
        if not changed_on(os.path.join(LAB, ".claude", "agent-memory", m, "MEMORY.md"), day):
            gaps.append((m, f"{m.capitalize()} worked today and did not update its notebook"))
    if sent and not os.path.isfile(os.path.join(LAB, "lessons", "JOURNAL", f"{day}.md")):
        gaps.append(("archie", f"Archie wrote no journal of today's learnings (lessons/JOURNAL/{day}.md)"))
    if not os.path.isfile(os.path.join(LAB, "reports", "evening", f"{day}.md")):
        gaps.append(("maestro", f"Maestro wrote no evening recap (reports/evening/{day}.md)"))
    return gaps


def run(c, now):
    """The tick's step (R1, R4): once a day at learning_check_at, each gap a ledger line."""
    at = str(c.get("learning_check_at", "") or "")
    if not at:
        return
    day = day_of(now)
    if any(r["event"] in ("learning", "learning_error") and r["detail"].startswith(f"day {day} ") for r in inbox.ledger_rows()):
        return
    try:
        hh, mm = (int(x) for x in at.split(":"))               # a time that is not HH:MM is the day's one error line
        if now < now.replace(hour=hh, minute=mm, second=0, microsecond=0):
            return
        gaps = find(c, now)
    except Exception as e:  # noqa: BLE001  (R5: whatever breaks the check, the tick goes on)
        print(f"inbox: learning check failed ({type(e).__name__}: {e})")
        inbox.log(now, "learning_error", "-", "-", "-", f"day {day} {type(e).__name__}: {e}")
        return
    for m, line in gaps:
        inbox.log(now, "learning_gap", m, "-", "-", line)
    inbox.log(now, "learning", "-", "-", "-", f"day {day} gaps {len(gaps)}")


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
    gaps = find(inbox.cfg(), now)
    print(f"learning check for {day_of(now)} (UTC), by hand: nothing written" + ("" if gaps else "; no gap"))
    for _, line in gaps:
        print(f"- {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
