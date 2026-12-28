#!/usr/bin/env python3
"""The morning page: every requirement of ops/MORNING.toml judged from the files the night's jobs wrote.

usage: python3 tools/morning.py --ops <ops folder> [--day YYYY-MM-DD] [--now YYYY-MM-DDTHH:MM:SSZ] [--no-write]
       python3 tools/morning.py --lint <MORNING.toml>        refuses a requirement that a program cannot prove false
why: book chapter 53
Each requirement is MET, BREACHED or NOT MEASURED. NOT MEASURED is never GREEN: a file the measure needs is missing, so
nothing is known, and unknown is not fine. The page names every requirement, every morning, with the month's budget of
breached days left (a NOT MEASURED day counts against it: a day that cannot be shown met is not met). The neutral monitor
reads only what the jobs wrote; it runs nothing of theirs and asks no agent. Every requirement is judged as its files
stood at judge_at, whenever the program runs: the sealed hours, BUILT mark, heartbeats, disk log and read-back mark by
their file and line times (a file or line written later is not seen); the manifest and gap marks, the paper ledger
(with its two heads) and the permission file cannot be cut line by line, so when one of them was written (file time)
after judge_at, its requirements are NOT MEASURED ("changed after the judge time; run the page at the judge time"): a
repair made after 07:00 is never judged as if it stood at 07:00, and neither is a later fault. R7's trend needs 3 disk
readings in the last 7 days: with fewer, the trend is unknown and R7 is NOT MEASURED (BREACHED when the free space is
already under the limit), never MET. The month's budget counts only the mornings already judged at the time asked
(the morning of day d is judged at d+1 judge_at): tools/change.py asks as of its apply time. The page is
<ops>/morning/MORNING_<day after>.md and one line per requirement goes to <ops>/morning/MORNINGS.csv, once a day (a second run the same day prints and writes nothing: the first judgement stands).
Exit 0 GREEN, 1 when anything is BREACHED or NOT MEASURED, 2 when MORNING.toml fails its lint.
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
import csv
import datetime as dt
import glob
import hashlib
import json
import math
import os
import re
import sys
import tomllib

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import heartbeat as hb  # noqa: E402

FIELDS = ["id", "name", "sentence", "measure", "limit", "unit", "window", "budget_days_per_month", "owner", "action"]
SOFT = ["should", "fine", "okay", "ok", "normally", "usually", "properly", "good", "enough", "appropriate", "reasonable",
        "as expected", "healthy", "on time", "soon", "quickly", "mostly"]
LEVELS = ("page", "ticket", "log")


def load(path):
    with open(path, "rb") as fh:
        return tomllib.load(fh)


# ---------- the lint: a requirement is one sentence a program can prove false ----------
def lint(conf):
    """Every reason a requirement, job or alert rule cannot be judged by a program: [(id, problem)]."""
    out = []
    reqs = conf.get("requirement", [])
    if not reqs:
        out.append(("-", "no requirement at all"))
    ids = [r.get("id") for r in reqs]
    for r in reqs:
        rid = r.get("id", "?")
        for f in FIELDS:
            v = r.get(f)
            if v is None or (isinstance(v, str) and not v.strip()):
                out.append((rid, f"no {f}"))
        if "limit" in r and not isinstance(r["limit"], (int, float)):
            out.append((rid, f"the limit is not a number ({r['limit']!r})"))
        if "budget_days_per_month" in r and not (isinstance(r["budget_days_per_month"], int) and r["budget_days_per_month"] >= 0):
            out.append((rid, "the budget is not a whole number of days"))
        s = str(r.get("sentence", ""))
        if s and not re.search(r"\d", s):
            out.append((rid, "the sentence states no number: nothing a measure could prove false"))
        if r.get("name") and r["name"] not in MEASURES:
            out.append((rid, f"no program measures this requirement (no measure named {r['name']!r})"))
        soft = [w for w in SOFT if re.search(rf"\b{re.escape(w)}\b", s, re.I)]
        if soft:
            out.append((rid, f"the sentence uses words no program can judge: {', '.join(soft)}"))
    if len(set(ids)) != len(ids):
        out.append(("-", "two requirements share an id"))
    for a in conf.get("alert", []):
        if a.get("level") not in LEVELS:
            out.append((a.get("id", "?"), f"alert level {a.get('level')!r} is not one of {', '.join(LEVELS)}"))
        if not isinstance(a.get("detect_minutes"), (int, float)):
            out.append((a.get("id", "?"), "alert without a detection time in minutes"))
    for j in conf.get("job", []):
        for f in ("name", "every", "grace_minutes", "max_minutes"):
            if f not in j:
                out.append((j.get("name", "?"), f"job without {f}"))
    return out


# ---------- the measures ----------
def mtime(p):
    return dt.datetime.fromtimestamp(os.path.getmtime(p), dt.timezone.utc).replace(tzinfo=None)


def written_after(J, *paths):
    """'' when every one of paths that exists was last written (file time) by the judge time J, else why not: a file
    changed after J cannot show how it stood at J, so its requirement is NOT MEASURED (never MET on a later repair)."""
    for p in paths:
        if os.path.exists(p) and mtime(p) > J:
            return (f"{os.path.basename(p)} changed after the judge time ({mtime(p):%Y-%m-%d %H:%M}, judged at "
                    f"{J:%Y-%m-%d %H:%M}); run the page at the judge time")
    return ""


def req_by_name(conf):
    return {r["name"]: r for r in conf.get("requirement", [])}


def m_sealed(ops, night, D, J, r):
    dayf = os.path.join(night, "recorder", "sealed", "day=" + D.strftime("%Y%m%d"))
    if not os.path.isdir(dayf):
        return None, f"no sealed folder for {D:%Y-%m-%d}"
    ok, bad = 0, []
    for k in range(24):
        p = os.path.join(dayf, f"SEALED_{D:%Y%m%d}{k:02d}.ok")
        if os.path.isfile(p) and os.path.getsize(p) > 0 and mtime(p) <= J:
            ok += 1
        else:
            bad.append(f"{k:02d}" + ("" if not os.path.isfile(p) else (" empty" if os.path.getsize(p) == 0 else " late")))
    return ok, (f"hours not sealed by {J:%H:%M}: {', '.join(bad)}" if bad else "")


def m_gaps(ops, night, D, J, r):
    man = os.path.join(night, "recorder", "sealed", "day=" + D.strftime("%Y%m%d"), "MANIFEST.tsv")
    marks = os.path.join(night, "recorder", "marks", f"marks_{D:%Y-%m-%d}.tsv")
    if not (os.path.isfile(man) and os.path.isfile(marks)):
        return None, "no manifest or no marks file for the day"
    late = written_after(J, man, marks)
    if late:
        return None, late
    holes = {}
    with open(man, newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            for coin, v in json.loads(row.get("ids") or "{}").items():
                holes[(row["hour"], coin)] = holes.get((row["hour"], coin), 0) + int(v[2])
    gaps = {}
    with open(marks) as fh:
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if len(f) >= 4 and f[1] == "GAP":
                t = dt.datetime.fromtimestamp(int(f[0]) / 1e9, dt.timezone.utc)
                k = (t.strftime("%Y%m%d%H"), f[3])
                gaps[k] = gaps.get(k, 0) + 1
    unmarked = {k: n - gaps.get(k, 0) for k, n in holes.items() if n > gaps.get(k, 0)}
    return sum(unmarked.values()), ("holes without a mark: " + ", ".join(f"{h} {c} {n}" for (h, c), n in sorted(unmarked.items())) if unmarked else "")


def m_built(ops, night, D, J, r):
    bd = os.path.join(night, "build")
    if not os.path.isdir(bd):
        return None, "no build folder: the build has never written anything"
    p = os.path.join(bd, f"BUILT_{D:%Y-%m-%d}.ok")
    if not os.path.isfile(p):
        return 0, "no BUILT mark"
    if mtime(p) > J:
        return 0, f"BUILT mark written after {J:%H:%M}"
    with open(p) as fh:
        first = fh.readline()
    if not first.strip():
        return 0, "the BUILT mark is empty"
    if first.split("\t")[0] != "BUILT":
        return 0, first.strip()[:90]
    return 1, ""


def ledger(night):
    import paper
    study = os.path.join(night, "paper", "study")
    return study, (paper.read_ledger(study) if os.path.isfile(paper.ledger_path(study)) else None)


def ledger_late(night, J):
    """'' when the paper ledger and its two heads were last written by J, else why not (R4, R5 and R6 read them whole)."""
    import paper
    study = os.path.join(night, "paper", "study")
    return written_after(J, paper.ledger_path(study), paper.head_path(study), paper.outside_head(study))


def m_steps(ops, night, D, J, r):
    _, led = ledger(night)
    if led is None:
        return None, "no paper ledger"
    late = ledger_late(night, J)
    if late:
        return None, late
    hours = {l.get("at", "")[:13] for l in led if l.get("type") in ("tick", "halt")}
    miss = [f"{k:02d}" for k in range(24) if f"{D:%Y-%m-%d}T{k:02d}" not in hours]
    return 24 - len(miss), (f"hours without a paper step: {', '.join(miss)}" if miss else "")


def m_fresh(ops, night, D, J, r):
    _, led = ledger(night)
    if led is None:
        return None, "no paper ledger"
    late = ledger_late(night, J)
    if late:
        return None, late
    bad = []
    for l in led:
        if l.get("type") != "decide" or not l.get("when", "").startswith(f"{D:%Y-%m-%d}"):
            continue
        age, gap = l.get("value_age_min"), l.get("venue_gap_pct")
        if age is None or gap is None:
            bad.append(f"{l.get('subject')} {l['when'][11:16]} (no age or no second exchange recorded)")
        elif age > r["fresh_minutes"] or gap > r["venue_gap_pct"]:
            bad.append(f"{l.get('subject')} {l['when'][11:16]} ({age:.0f} min, {gap:.2f}%)")
    return len(bad), ("decisions on untrusted values: " + "; ".join(bad) if bad else "")


def m_chain(ops, night, D, J, r):
    import paper
    study, led = ledger(night)
    if led is None:
        return None, "no paper ledger"
    late = ledger_late(night, J)
    if late:
        return None, late
    _, fails = paper.problems(study)
    return len(fails), ("; ".join(fails[:3]) if fails else "")


def disk_trend(rows, now):
    """Days until full on a straight line through the last 7 days (tools/tidy.py's rule): math.inf when not falling,
    None when fewer than 3 readings fall in those 7 days (the trend is unknown, which is not the same as not falling)."""
    pts = [((t - now).total_seconds() / 86400, b) for t, b in rows if (now - t).total_seconds() <= 7 * 86400]
    if len(pts) < 3:
        return None
    mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    den = sum((p[0] - mx) ** 2 for p in pts)
    slope = sum((p[0] - mx) * (p[1] - my) for p in pts) / den if den else 0
    return math.inf if slope >= 0 else pts[-1][1] / -slope


def disk_rows(night, upto):
    p = os.path.join(night, "health", "disk.tsv")
    if not os.path.isfile(p):
        return None
    rows = []
    with open(p, newline="") as fh:
        for row in csv.DictReader(fh):
            try:
                t = hb.parse(row["date_utc"])
            except (KeyError, ValueError):
                continue
            if t <= upto:
                rows.append((t, float(row["free_bytes"])))
    return sorted(rows)


def m_disk(ops, night, D, J, r):
    rows = disk_rows(night, J)
    if not rows:
        return None, "no disk log"
    free = rows[-1][1] / 1e9
    days = disk_trend(rows, rows[-1][0])
    if days is None:          # an unknown trend is not a safe one: NOT MEASURED, unless the floor already fails
        why = f"{free:.1f} GB free; fewer than 3 readings in the last 7 days: the trend is unknown"
        return (round(free, 1), why, False) if free < r["limit"] else (None, why)
    detail = f"{free:.1f} GB free" + (f"; full in {days:.1f} days at the last week's rate" if days != math.inf else "; not falling")
    ok = free >= r["limit"] and days >= r["full_within_days"]
    return round(free, 1), detail, ok


def m_archive(ops, night, D, J, r):
    st = settings(ops)
    target = os.path.join(night, str(st.get("archive", {}).get("target", "archive"))) if st else None
    if target is None or not os.path.isdir(target):
        return None, f"no archive folder ({target})"
    p = os.path.join(target, f"day={D:%Y%m%d}", "READBACK.ok")
    if not os.path.isfile(p) or mtime(p) > J:
        return 0, "no read-back of the day by the judge time"
    with open(p) as fh:
        m = re.search(r"(?:^|\t)equal (\d+) of 24$", fh.read(), re.M)     # the receipt's own field: "not equal ..." never counts
    return (int(m.group(1)) if m else 0), ("" if m and m.group(1) == "24" else "the read-back is not equal 24 of 24")


def m_guard(ops, night, D, J, r):
    p = os.path.join(ops, "running", "permissions.json")
    if not os.path.isfile(p) or not r.get("approved_sha16"):
        return None, "no permission file, or no approved fingerprint"
    late = written_after(J, p)
    if late:
        return None, late
    with open(p, "rb") as fh:
        got = hashlib.sha256(fh.read()).hexdigest()[:16]
    return (0, "") if got == r["approved_sha16"] else (1, f"fingerprint {got}, approved {r['approved_sha16']}")


def m_limits(ops, night, D, J, r):
    """R11 (book chapter 23): the owner's LIMITS.toml as approved, by its fingerprint."""
    p = os.path.join(ops, "LIMITS.toml")
    if not os.path.isfile(p) or not r.get("approved_sha16"):
        return None, "no limits file, or no approved fingerprint"
    with open(p, "rb") as fh:
        got = hashlib.sha256(fh.read()).hexdigest()[:16]
    return (0, "") if got == r["approved_sha16"] else (1, f"fingerprint {got}, approved {r['approved_sha16']}: the limits were edited and not recorded")


def expected_runs(job, J):
    """The runs of a job that should have started in the 24 hours before J and ended by J."""
    lo = J - dt.timedelta(hours=24)
    out = []
    if job["every"] == "hour":
        e = lo.replace(minute=int(job["at_minute"]), second=0)
        cands = [e + dt.timedelta(hours=k) for k in range(-1, 26)]
    else:
        hh, mm = map(int, job["at"].split(":"))
        cands = [(lo + dt.timedelta(days=k)).replace(hour=hh, minute=mm, second=0) for k in (-1, 0, 1, 2)]
    for e in cands:
        if lo <= e and e + dt.timedelta(minutes=job["max_minutes"]) <= J:
            out.append(e)
    return sorted(set(out))


def m_jobs(ops, night, D, J, r, conf=None):
    if not os.path.isdir(os.path.join(night, "beats")):
        return None, "no beats folder"
    bad = []
    for job in [j for j in conf.get("job", []) if j.get("night", True)]:
        beats = [b for b in hb.read(ops, job["name"]) if b[0] <= J]
        for e in expected_runs(job, J):
            st_ = [b for b in beats if b[1] == "start" and e - dt.timedelta(minutes=2) <= b[0] <= e + dt.timedelta(minutes=job["grace_minutes"])]
            if not st_:
                bad.append(f"{job['name']} {e:%H:%M} did not start")
                continue
            ends = [b for b in beats if b[1] == "end" and b[3] == st_[0][3]]
            if not ends:
                bad.append(f"{job['name']} {e:%H:%M} did not end")
            elif ends[0][2] != 0:
                bad.append(f"{job['name']} {e:%H:%M} exit {ends[0][2]}")
    return len(bad), ("; ".join(bad[:6]) + (f" (and {len(bad) - 6} more)" if len(bad) > 6 else "") if bad else "")


MEASURES = {"sealed": m_sealed, "gaps marked": m_gaps, "built": m_built, "paper steps": m_steps, "fresh values": m_fresh,
            "ledger chain": m_chain, "disk": m_disk, "archive": m_archive, "guard": m_guard, "jobs ran": m_jobs,
            "limits": m_limits}
# how a value compares with its limit: at least (sealed hours, BUILT, steps, read-back, GB) or at most (counts of faults)
AT_LEAST = {"sealed", "built", "paper steps", "archive", "disk"}


def settings(ops):
    try:
        with open(os.path.join(ops, "running", "settings.toml"), "rb") as fh:
            return tomllib.load(fh)
    except (OSError, tomllib.TOMLDecodeError):
        return None


def judge(ops, conf, D, J):
    """{id: (status, value, detail)} for every requirement, in the file's order."""
    night = os.path.join(ops, conf["morning"].get("night", "night"))
    out = {}
    for r in conf["requirement"]:
        fn = MEASURES.get(r["name"])
        if fn is None:
            out[r["id"]] = ("NOT MEASURED", None, "no program measures this requirement")
            continue
        try:
            got = fn(ops, night, D, J, r, conf) if fn is m_jobs else fn(ops, night, D, J, r)
        except (OSError, ValueError, KeyError) as e:
            got = (None, f"the measure failed: {e}")
        value, detail = got[0], got[1]
        if value is None:
            out[r["id"]] = ("NOT MEASURED", None, detail)
            continue
        ok = got[2] if len(got) > 2 else (value >= r["limit"] if r["name"] in AT_LEAST else value <= r["limit"])
        out[r["id"]] = ("MET" if ok else "BREACHED", value, detail)
    return out


# ---------- the budget ----------
def history(ops):
    p = os.path.join(ops, "morning", "MORNINGS.csv")
    if not os.path.isfile(p):
        return []
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh))


def judged_at(conf, day_str):
    """When the morning of day_str is judged: the next day at [morning] judge_at."""
    hh, mm = map(int, conf["morning"]["judge_at"].split(":"))
    return dt.datetime.strptime(day_str, "%Y-%m-%d") + dt.timedelta(days=1, hours=hh, minutes=mm)


def budget_left(ops, conf, day_str, verdicts=None, asof=None):
    """{id: (used, budget, left)} for the month of day_str: days of the month up to day_str not MET, from MORNINGS.csv
    (and today's verdicts when they are not written yet). With asof, only the mornings already judged at asof count:
    a row for a day judged later (in a copied or rebuilt history) is a morning that had not happened yet."""
    rows = [r for r in history(ops) if r["day"][:7] == day_str[:7] and r["day"] <= day_str
            and (asof is None or judged_at(conf, r["day"]) <= asof)]
    out = {}
    for r in conf["requirement"]:
        days = {x["day"] for x in rows if x["id"] == r["id"] and x["status"] != "MET"}
        if verdicts and verdicts[r["id"]][0] != "MET":
            days.add(day_str)
        used = len(days)
        out[r["id"]] = (used, r["budget_days_per_month"], r["budget_days_per_month"] - used)
    return out


def spent(ops, conf, day_str, asof=None):
    """The requirements whose budget for the month is spent (left below zero), counting only the mornings judged by
    asof when given: tools/change.py freezes every change but a fix naming one of them."""
    return [rid for rid, (u, b, left) in budget_left(ops, conf, day_str, asof=asof).items() if left < 0]


def write_history(ops, day_str, verdicts):
    p = os.path.join(ops, "morning", "MORNINGS.csv")
    if any(r["day"] == day_str for r in history(ops)):
        return False
    new = not os.path.isfile(p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "a", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        if new:
            w.writerow(["day", "id", "status", "value"])
        for rid, (s, v, _) in verdicts.items():
            w.writerow([day_str, rid, s, "" if v is None else v])
    return True


# ---------- the page ----------
def night_alerts(ops, since, until):
    p = os.path.join(ops, "alerts", "ALERTS.csv")
    if not os.path.isfile(p):
        return []
    with open(p, newline="") as fh:
        return [r for r in csv.DictReader(fh) if since <= r["utc"] <= until]


def drills(ops, today):
    """Runbooks not drilled this quarter (unproven) and runbook steps a drill found wrong with no change after 7 days."""
    lab = os.path.dirname(os.path.realpath(ops))
    books = sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(ops, "runbooks", "*.md")) if not p.endswith("README.md"))
    gp = os.path.join(lab, "docs", "GAMEDAYS.csv")
    rows = []
    if os.path.isfile(gp):
        with open(gp, newline="") as fh:
            rows = [r for r in csv.DictReader(fh) if r.get("date", "") <= today.isoformat()]   # a game day after today is not yet played
    q0 = dt.date(today.year, 3 * ((today.month - 1) // 3) + 1, 1)
    drilled = {r["scenario"] for r in rows if r.get("date", "") >= q0.isoformat()}
    unproven = [b for b in books if b not in drilled]
    changes = ""
    cp = os.path.join(lab, "docs", "CHANGES.md")
    if os.path.isfile(cp):
        with open(cp) as fh:
            changes = fh.read()
    overdue = []
    for r in rows:
        for step in [s for s in (r.get("steps_wrong") or "").split(";") if s.strip()]:
            ref = f"{r['id']}:{step.strip()}"
            due = dt.date.fromisoformat(r["date"]) + dt.timedelta(days=7)
            if ref not in changes and today > due:
                overdue.append(f"{ref} (found {r['date']}, due {due})")
    return unproven, overdue


def page(ops, conf, D, J, verdicts, left):
    lines = [f"# Morning page for {D + dt.timedelta(days=1):%Y-%m-%d} (the night of {D:%Y-%m-%d}), judged at {J:%H:%M} UTC", ""]
    n = {s: sum(v[0] == s for v in verdicts.values()) for s in ("MET", "BREACHED", "NOT MEASURED")}
    overall = "GREEN" if n["MET"] == len(verdicts) else ("RED" if n["BREACHED"] else "AMBER")
    lines.append(f"{overall}: {n['MET']} met, {n['BREACHED']} breached, {n['NOT MEASURED']} not measured (of {len(verdicts)})")
    lines += ["", "| id | requirement | status | value | limit | budget left this month | detail |", "|---|---|---|---|---|---|---|"]
    reqs = {r["id"]: r for r in conf["requirement"]}
    for rid, (s, v, d) in verdicts.items():
        r = reqs[rid]
        u, b, lft = left[rid]
        lines.append(f"| {rid} | {r['name']} | {s} | {'' if v is None else v} | {r['limit']} {r['unit']} | {lft} of {b}{' SPENT' if lft < 0 else ''} | {d} |")
    bad = [rid for rid, v in verdicts.items() if v[0] != "MET"]
    if bad:
        lines += ["", "What to do (written in MORNING.toml before this morning):"]
        lines += [f"- {rid} {reqs[rid]['name']}: {reqs[rid]['action']} (owner: {reqs[rid]['owner']})" for rid in bad]
    al = night_alerts(ops, hb.stamp(J - dt.timedelta(hours=24)), hb.stamp(J))
    opened = [a for a in al if a["state"] == "open"]
    lines += ["", f"The night's alerts: {len(opened)} opened ({sum(a['level'] == 'page' for a in opened)} pages, "
              f"{sum(a['level'] == 'ticket' for a in opened)} tickets)"]
    lines += [f"- {a['utc']} {a['level']} {a['alert']} {a['key']}: {a['detail']}" for a in opened if a["level"] != "log"]
    unproven, overdue = drills(ops, (D + dt.timedelta(days=1)).date())
    lines += ["", "Runbooks not drilled this quarter (unproven): " + (", ".join(unproven) if unproven else "none")]
    if overdue:
        lines += ["Runbook steps a drill found wrong, with no change after 7 days (OVERDUE): " + "; ".join(overdue)]
    return overall, "\n".join(lines) + "\n"


def main():
    a = sys.argv[1:]
    if "--lint" in a:
        path = a[a.index("--lint") + 1]
        probs = lint(load(path))
        for rid, p in probs:
            print(f"REFUSED  {rid}: {p}")
        print(f"{len(probs)} problem(s)" if probs else "PASS  every requirement has a number, a window, a budget, an owner and an action")
        sys.exit(2 if probs else 0)
    if "--ops" not in a:
        sys.exit(__doc__)
    ops = os.path.realpath(a[a.index("--ops") + 1])
    conf = load(os.path.join(ops, "MORNING.toml"))
    probs = lint(conf)
    if probs:
        for rid, p in probs:
            print(f"REFUSED  {rid}: {p}")
        sys.exit(2)
    now = hb.parse(a[a.index("--now") + 1]) if "--now" in a else hb.utc_now()
    D = dt.datetime.strptime(a[a.index("--day") + 1], "%Y-%m-%d") if "--day" in a else (now - dt.timedelta(days=1)).replace(hour=0, minute=0, second=0)
    hh, mm = map(int, conf["morning"]["judge_at"].split(":"))
    J = (D + dt.timedelta(days=1)).replace(hour=hh, minute=mm)
    if now < J:
        sys.exit(f"REFUSED: the morning of {D:%Y-%m-%d} is judged at {J:%Y-%m-%d %H:%M}; it is {now:%Y-%m-%d %H:%M}")
    verdicts = judge(ops, conf, D, J)
    left = budget_left(ops, conf, D.strftime("%Y-%m-%d"), verdicts, asof=J)
    overall, text = page(ops, conf, D, J, verdicts, left)
    print(text, end="")
    if "--no-write" not in a:
        out = os.path.join(ops, "morning", f"MORNING_{D + dt.timedelta(days=1):%Y-%m-%d}.md")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w") as fh:
            fh.write(text)
        write_history(ops, D.strftime("%Y-%m-%d"), verdicts)
    sys.exit(0 if overall == "GREEN" else 1)


if __name__ == "__main__":
    main()
