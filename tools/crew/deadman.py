#!/usr/bin/env python3
"""The dead man's switch: alerts when a job's beat is missing, a job started and did not end, a job ended with a non-zero
exit, or the watcher itself has gone silent.

usage: python3 tools/deadman.py --ops <ops folder> [--now YYYY-MM-DDTHH:MM:SSZ]
why: book chapter 29;
     book chapter 29: a schedule is a program on a timetable, and the watcher is watched.
A silent job is found by the absence of its beat (tools/heartbeat.py), never by its output, which a silent job does not
write. The jobs and their times come from ops/MORNING.toml [[job]] (what must run), not from the running schedules (how it
is started): a schedule changed by mistake does not change what is expected. The switch vouches only for runs since it
began watching (its own first beat). It runs on its own schedule (running/schedule/com.tradinglab.deadman.plist), apart
from the watcher's, and each watches the other: the watcher (tools/watch.py) alerts when this switch's beats stop.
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
import datetime as dt
import os
import sys
import tomllib

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import alerts  # noqa: E402
import heartbeat as hb  # noqa: E402

BY = "deadman"
LOCAL_CLOCK = False      # True on a real run (no --now): the crew's launchd hours are the Mac's local time


def to_utc_at(hh, mm, weekday=None):
    """A launchd local Hour:Minute (and Weekday, 0 = Sunday) as UTC at today's offset (book chapter 9)."""
    import time as _time
    off = _time.localtime().tm_gmtoff // 60
    m = hh * 60 + mm - off
    shift, m = divmod(m, 1440)
    return m // 60, m % 60, (None if weekday is None else (int(weekday) + shift) % 7)


def expected(job, lo, now):
    """Expected starts e of a job with lo <= e and e + grace <= now, newest last."""
    out = []
    if job["every"] == "hour":
        e = lo.replace(minute=int(job["at_minute"]), second=0) - dt.timedelta(hours=1)
        step = dt.timedelta(hours=1)
    elif job["every"] == "week":                 # a crew job on one weekday (Part 8): launchd's Weekday, 0 = Sunday
        hh, mm = map(int, job["at"].split(":"))
        e = (lo - dt.timedelta(days=8)).replace(hour=hh, minute=mm, second=0)
        while (e.weekday() + 1) % 7 != int(job["weekday"]) % 7:
            e += dt.timedelta(days=1)
        step = dt.timedelta(days=7)
    else:
        hh, mm = map(int, job["at"].split(":"))
        e = (lo - dt.timedelta(days=1)).replace(hour=hh, minute=mm, second=0)
        step = dt.timedelta(days=1)
    while e <= now:
        if e >= lo and e + dt.timedelta(minutes=job["grace_minutes"]) <= now:
            out.append(e)
        e += step
    return out


def crew_watch(ops):
    """The crew's jobs (book chapter 9), watched like the others: their times from their launchd files, their
    longest run from ops/running/crew.toml. None when the ops folder has no crew."""
    import plistlib
    p = os.path.join(ops, "running", "crew.toml")
    if not os.path.isfile(p):
        return []
    try:
        with open(p, "rb") as fh:
            crew = tomllib.load(fh)
    except (OSError, tomllib.TOMLDecodeError):
        return []           # the conductor stops on it and pages; the switch still watches the beats it can name
    grace = int(crew.get("conductor", {}).get("grace_minutes", 15))
    out = []
    for j in crew.get("crew", []):
        try:
            with open(os.path.join(ops, "running", "schedule", f"com.tradinglab.crew.{j['name']}.plist"), "rb") as fh:
                cal = plistlib.load(fh).get("StartCalendarInterval", {})
        except (OSError, ValueError, KeyError):
            continue
        for c in cal if isinstance(cal, list) else [cal]:
            hh, mm, wd = int(c.get("Hour", 0)), int(c.get("Minute", 0)), c.get("Weekday")
            if LOCAL_CLOCK:
                hh, mm, wd = to_utc_at(hh, mm, wd)
            w = {"name": j["name"], "at": f"{hh:02d}:{mm:02d}",
                 "grace_minutes": grace, "max_minutes": int(j.get("max_minutes", 60)), "every": "week" if "Weekday" in c else "day"}
            if "Weekday" in c:
                w["weekday"] = int(wd)
            out.append(w)
    return out


def check(ops, conf, now):
    """{key: (alert id, level, detail)} of everything wrong now."""
    levels = {a["id"]: a["level"] for a in conf.get("alert", [])}
    w = conf["watch"]
    found = {}
    mine = hb.read(ops, BY)
    since = mine[0][0] if mine else now           # the switch vouches only for runs since it began watching
    lo = max(since, now - dt.timedelta(hours=26))   # a day and its grace: a missed daily run stays the latest until the next is due
    for job in conf.get("job", []) + crew_watch(ops):
        name = job["name"]
        beats = [b for b in hb.read(ops, name) if b[0] <= now]
        runs = expected(job, lo, now)
        if runs:
            e = runs[-1]
            started = [b for b in beats if b[1] == "start" and e - dt.timedelta(minutes=2) <= b[0] <= e + dt.timedelta(minutes=job["grace_minutes"])]
            if not started:
                found[f"A1:{name}"] = ("A1", levels.get("A1", "page"), f"{name} expected at {e:%Y-%m-%d %H:%M} has no start beat")
        starts = [b for b in beats if b[1] == "start"]
        ends = {b[3]: b for b in beats if b[1] == "end"}
        if starts:
            s = starts[-1]
            if s[3] not in ends and now - s[0] > dt.timedelta(minutes=job["max_minutes"]):
                found[f"A2:{name}"] = ("A2", levels.get("A2", "page"), f"{name} started {hb.stamp(s[0])} and has not ended after {job['max_minutes']} minutes")
        done = [b for b in beats if b[1] == "end"]
        if done and done[-1][2] not in (0, None):
            found[f"A3:{name}"] = ("A3", levels.get("A3", "page"), f"{name} ended {hb.stamp(done[-1][0])} with exit {done[-1][2]}")
    wb = hb.read(ops, "watch")
    limit = dt.timedelta(minutes=w["stale_after_runs"] * w["watcher_every_minutes"])
    last = max((b[0] for b in wb), default=None)
    if last is None or now - last > limit:
        found["A4:watch"] = ("A4", levels.get("A4", "page"), f"the watcher's last beat: {hb.stamp(last) if last else 'never'}")
    return found


def cycle(ops, now):
    with open(os.path.join(ops, "MORNING.toml"), "rb") as fh:
        conf = tomllib.load(fh)
    found = check(ops, conf, now)
    return found, alerts.apply(ops, BY, hb.stamp(now), found)


def main():
    a = sys.argv[1:]
    if "--ops" not in a:
        sys.exit(__doc__)
    ops = a[a.index("--ops") + 1]
    now = hb.parse(a[a.index("--now") + 1]) if "--now" in a else hb.utc_now()
    global LOCAL_CLOCK
    LOCAL_CLOCK = "--now" not in a
    found, (opened, cleared) = cycle(ops, now)
    for k in opened:
        print(f"OPEN   {k}: {found[k][2]}")
    for k in cleared:
        print(f"CLEAR  {k}")
    print(f"{len(found)} alert(s) open by the dead man's switch")


if __name__ == "__main__":
    main()
