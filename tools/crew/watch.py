#!/usr/bin/env python3
"""The watcher: during the night, reads what the jobs wrote and alerts before a requirement of ops/MORNING.toml is
breached, while there is still time to act; it also watches the dead man's switch.

usage: python3 tools/watch.py --ops <ops folder> [--now YYYY-MM-DDTHH:MM:SSZ]
why: book chapter 54
Rules A5-A12 of MORNING.toml: the switch silent, an hour not sealed 45 minutes after it ended, a file present but empty
or partial, the clock off, the disk under its floor or filling, an exchange silent, the build or archive mark missing
after its end time, the paper ledger not stepped. The disk (A9) has three: under R7's floor, a page; full within R7's 14
days at the last week's rate, a ticket; full within page_full_within_hours (4) at the last hour's rate, the forecast held
page_held_minutes (5), a page (book chapter 54's rule; the rate is a straight line through the disk log's readings of
the last page_rate_minutes, at least 3 of them over half that time). The paper ledger (A12) missing altogether is a
page once the watcher has watched longer than stale_minutes: no ledger is no step. Each alert opens once and clears
once (tools/alerts.py), and an alert open a day goes on the owner's decisions page once a day, never hourly. It reads files only; it never restarts, fixes or
changes anything: what to do is the owner's, by the runbooks.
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
import glob
import json
import math
import os
import re
import sys
import tomllib

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import alerts  # noqa: E402
import heartbeat as hb  # noqa: E402
import morning  # noqa: E402

BY = "watcher"


def mtime(p):
    return morning.mtime(p)


def hours_to_full(rows, t, minutes):
    """Hours until the disk is full at the rate of a straight line through its readings in the `minutes` up to t: inf
    when not falling, None when fewer than 3 readings fall there or they span less than half of it."""
    pts = [((u - t).total_seconds() / 3600, b) for u, b in rows if t - dt.timedelta(minutes=minutes) <= u <= t]
    if len(pts) < 3 or (pts[-1][0] - pts[0][0]) * 60 < minutes / 2:
        return None
    mx, my = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    den = sum((x - mx) ** 2 for x, _ in pts)
    slope = sum((x - mx) * (y - my) for x, y in pts) / den if den else 0
    return math.inf if slope >= 0 else pts[-1][1] / -slope


def fast_fill(rows, rule):
    """(hours to full now, hours to full at the reading page_held_minutes before) when both forecasts say the disk is
    full within page_full_within_hours at the last page_rate_minutes' rate, else None."""
    if not rows or not rule.get("page_full_within_hours"):
        return None
    t = rows[-1][0]
    held = [u for u, _ in rows if u <= t - dt.timedelta(minutes=rule.get("page_held_minutes", 5))]
    if not held:
        return None
    now_h = hours_to_full(rows, t, rule.get("page_rate_minutes", 60))
    then_h = hours_to_full([r for r in rows if r[0] <= held[-1]], held[-1], rule.get("page_rate_minutes", 60))
    lim = rule["page_full_within_hours"]
    return (now_h, then_h) if now_h is not None and then_h is not None and now_h < lim and then_h < lim else None


def check(ops, conf, now):
    lv = {a["id"]: a for a in conf.get("alert", [])}
    w = conf["watch"]
    night = os.path.join(ops, conf["morning"].get("night", "night"))
    found = {}

    def add(aid, key, detail, level=None):
        found[key] = (aid, level or lv[aid]["level"], detail)

    # A5: the dead man's switch is silent
    db = hb.read(ops, "deadman")
    last = max((b[0] for b in db), default=None)
    if last is None or now - last > dt.timedelta(minutes=w["stale_after_runs"] * w["deadman_every_minutes"]):
        add("A5", "A5:deadman", f"the dead man's switch's last beat: {hb.stamp(last) if last else 'never'}")
    # A6, A7: seals (since the first hour the recorder ever sealed), empty or partial marks
    marks = sorted(glob.glob(os.path.join(night, "recorder", "sealed", "day=*", "SEALED_*.ok")))
    have = {os.path.basename(p)[7:17]: p for p in marks if mtime(p) <= now}
    if have:
        first = dt.datetime.strptime(min(have), "%Y%m%d%H")
        h = first
        missing = []
        while h + dt.timedelta(hours=1, minutes=lv["A6"]["stale_minutes"]) <= now:
            if h.strftime("%Y%m%d%H") not in have:
                missing.append(h.strftime("%Y-%m-%d %H:00"))
            h += dt.timedelta(hours=1)
        if missing:
            add("A6", "A6:seal", f"hours not sealed: {', '.join(missing[:4])}{' ...' if len(missing) > 4 else ''}")
        for hn, p in have.items():
            if dt.datetime.strptime(hn, "%Y%m%d%H") < now - dt.timedelta(hours=30):
                continue
            with open(p) as fh:
                body = fh.read()
            if not body.strip():
                add("A7", f"A7:seal:{hn}", f"the seal mark of {hn} is empty")
            elif "\tall " not in body:
                add("A7", f"A7:seal:{hn}", f"the seal mark of {hn} is partial: {body.split(chr(9))[-1].strip()}")
    # A7, A11: the build's and the archive's marks: yesterday's when present, and the one due most recently (the watcher
    # vouches only for marks due since its own first beat, as the dead man's switch does for runs)
    y = (now - dt.timedelta(days=1)).date()
    jobs = {j["name"]: j for j in conf.get("job", [])}
    st = morning.settings(ops) or {}
    target = os.path.join(night, str(st.get("archive", {}).get("target", "archive")))
    wb = hb.read(ops, "watch")
    since = wb[0][0] if wb else now
    for name, mark, good in (("build", lambda d: os.path.join(night, "build", f"BUILT_{d}.ok"), r"^BUILT\t"),
                             ("archive", lambda d: os.path.join(target, f"day={d:%Y%m%d}", "READBACK.ok"), r"equal 24 of 24")):
        j = jobs[name]
        hh, mm = map(int, j["at"].split(":"))
        due = dt.datetime.combine(now.date(), dt.time(hh, mm)) + dt.timedelta(minutes=j["max_minutes"] + 15)
        if now < due:
            due -= dt.timedelta(days=1)
        dd = (due - dt.timedelta(days=1)).date()       # the day whose mark was due at `due`
        for d in sorted({dd, y}):
            p = mark(d)
            if os.path.isfile(p) and mtime(p) <= now:
                with open(p) as fh:
                    body = fh.read()
                if not body.strip():
                    add("A7", f"A7:{name}:{d}", f"{os.path.basename(p)} is empty")
                elif not re.search(good, body, re.M):
                    add("A7", f"A7:{name}:{d}", f"{os.path.basename(p)} says: {body.strip()[:80]}")
            elif d == dd and due >= since:
                add("A11", f"A11:{name}", f"no {os.path.basename(p)} for {d} by {due:%Y-%m-%d %H:%M}")
    # A8, A9, A10: the recorder's health file
    hp = os.path.join(night, "health", "HEALTH_NOW.json")
    if os.path.isfile(hp) and mtime(hp) <= now:
        try:
            with open(hp) as fh:
                hd = json.load(fh)
        except ValueError:
            hd = None
            add("A7", "A7:health", "HEALTH_NOW.json is empty or cut short")
        if hd:
            hu = hb.parse(hd["utc"])
            if now - hu > dt.timedelta(minutes=15):
                add("A10", "A10:health", f"the health file is {int((now - hu).total_seconds() / 60)} minutes old")
            off = abs(float(hd.get("clock_offset_ms", 0)))
            if off > lv["A8"]["page_ms"]:
                add("A8", "A8:clock", f"the clock is {off / 1000:.0f} s off", "page")
            elif off > lv["A8"]["ticket_ms"]:
                add("A8", "A8:clock", f"the clock is {off:.0f} ms off", "ticket")
            for src, t in sorted(hd.get("last_message", {}).items()):
                if hu - hb.parse(t) > dt.timedelta(minutes=lv["A10"]["silent_minutes"]):
                    add("A10", f"A10:{src}", f"{src} silent since {t}")
    else:
        add("A10", "A10:health", "no health file")
    floor = next(r for r in conf["requirement"] if r["name"] == "disk")
    rows = morning.disk_rows(night, now)
    if rows:
        free = rows[-1][1] / 1e9
        days = morning.disk_trend(rows, rows[-1][0])
        if free < floor["limit"]:
            add("A9", "A9:floor", f"{free:.1f} GB free, under the floor of {floor['limit']} GB", "page")
        elif days is not None and days < floor["full_within_days"]:
            add("A9", "A9:trend", f"{free:.1f} GB free, full in {days:.1f} days at the last week's rate", "ticket")
        ff = fast_fill(rows, lv["A9"])
        if ff:
            add("A9", "A9:fast", f"{free:.1f} GB free, full in {ff[0]:.1f} hours at the last hour's rate "
                f"({ff[1]:.1f} hours {lv['A9'].get('page_held_minutes', 5)} minutes before)", "page")
        elif free < floor["limit"] and "A9:fast" in alerts.open_now(ops):
            # a disk that filled fast and stopped falling because it is full is not fixed: the page stays open until the
            # free space is back over the floor (a clear means "no longer seen", and this is still seen)
            add("A9", "A9:fast", f"{free:.1f} GB free after a fast fill, under the floor of {floor['limit']} GB", "page")
    # A12: the paper ledger has not stepped (a ledger that is not there has no step: since the watcher began watching)
    _, led = morning.ledger(night)
    if led is None and now - since > dt.timedelta(minutes=lv["A12"]["stale_minutes"]):
        add("A12", "A12:paper", f"no paper ledger (watched since {hb.stamp(since)})")
    if led is not None:
        if not led:
            add("A7", "A7:ledger", "the paper ledger is empty")
        else:
            steps = [l["at"] for l in led if l.get("type") in ("tick", "halt")]
            newest = dt.datetime.strptime(max(steps), "%Y-%m-%dT%H:%M:%S") if steps else None
            if newest is None or now - newest > dt.timedelta(minutes=lv["A12"]["stale_minutes"]):
                add("A12", "A12:paper", f"the paper ledger's newest step is for {newest}")
    return found


def cycle(ops, now):
    with open(os.path.join(ops, "MORNING.toml"), "rb") as fh:
        conf = tomllib.load(fh)
    found = check(ops, conf, now)
    res = alerts.apply(ops, BY, hb.stamp(now), found)
    alerts.standing(ops, now, conf["watch"]["standing_after_hours"], hb.parse)
    return found, res


def main():
    a = sys.argv[1:]
    if "--ops" not in a:
        sys.exit(__doc__)
    ops = a[a.index("--ops") + 1]
    now = hb.parse(a[a.index("--now") + 1]) if "--now" in a else hb.utc_now()
    found, (opened, cleared) = cycle(ops, now)
    for k in opened:
        print(f"OPEN   {k}: {found[k][2]}")
    for k in cleared:
        print(f"CLEAR  {k}")
    print(f"{len(found)} alert(s) open by the watcher")


if __name__ == "__main__":
    main()
