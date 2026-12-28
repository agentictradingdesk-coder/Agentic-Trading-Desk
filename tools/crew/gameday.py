#!/usr/bin/env python3
"""Game days: the owner practises handling an outage with the runbook, on a copy, timed; and the restore drill.

usage: python3 tools/gameday.py make [--lab <lab>] [--scenario <runbook>|none] [--seed N] [--now T]
                                    [--market <tables> --start YYYY-MM-DDTHH]   another market's stretch (outage_world)
       python3 tools/gameday.py log <id> detected|declared|step|wrong|all-clear [--step N] [--text "..."] [--lab <lab>] [--now T]
       python3 tools/gameday.py score <id> [--lab <lab>] [--now T] [--player NAME]
       python3 tools/gameday.py restore [--lab <lab>] [--ops <ops>]       every archived sealed day read back against its fingerprints
       (T is YYYY-MM-DDTHH:MM:SSZ, default now)
why: book chapter 57; Google's DiRT (Krishnan 2012: practise the failure before it happens, on purpose); chaos engineering
     (Basiri et al. 2016); RTS 6 Art 14 (continuity arrangements tested at least once a year). book chapter 58's drills
     (tools/drill.py) practise reading a report; a game day practises doing: following a runbook while the trouble runs.
make: a copy in <lab>/gamedays/<id>/ (the runbooks, the running files, MORNING.toml) with a made-up stretch of the paper
desk (tools/outage_world.py; paper.py steps through it there) in which the scenario's outage happens, or nothing does:
one game day in every four is clean (its place in each block of four drawn once, by the block's first seed, and kept
with the keys), and a player who declares
an incident on a clean day is scored with a false alarm. The scenario is drawn from the runbooks when not named; the
answer is kept in <lab>/gamedays/.keys/<id>.key, encoded so that it is not read by accident. The game day reads and
writes only its copy: the lab's own folders are never touched (score checks their fingerprints).
log: the player's moves, each with its time: when the trouble was noticed (detected), the incident declared, each
runbook step done (its number in the runbook's "What you do"), a step found wrong (wrong, with the text), the all clear.
score: the times from the scenario's start (the outage's first hour) to detection, declaration, first step and all clear;
the runbook steps skipped; a false alarm (declared on a clean day) or a miss (nothing noticed on a scenario day); one row
in <lab>/docs/GAMEDAYS.csv. tools/morning.py lists the runbooks not drilled this quarter as unproven, and a step found
wrong that has no change in docs/CHANGES.md (its "<id>:<step>") seven days later as overdue.
restore: each archived day of the recorder's sealed hours (<ops>/night/<archive target>/day=<D>/) is copied out to a
scratch folder and every file's fingerprint compared with the one written when it was archived (FINGERPRINTS.tsv) and
with the original still on the recorder's disk; a sealed day (all but the newest, still being recorded) missing from the
archive is a difference too; prints "equal n of n" per day, exit 1 on any difference.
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
import base64
import csv
import datetime as dt
import hashlib
import json
import os
import random
import re
import shutil
import sys
import tempfile

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import heartbeat as hb  # noqa: E402

SCENARIO_KIND = {"venue_down": "venue_down", "venue_wrong": "offpeg", "stale_values": "stale", "both_down": "both_down",
                 "halt_and_resume": "contradicted", "none": "clean"}
COLS = ["id", "date", "scenario", "clean", "player", "detected_min", "declared_min", "first_step_min", "all_clear_min",
        "steps_skipped", "false_alarm", "missed", "steps_wrong", "lab_unchanged"]
WATCHED = ("ops", "tools", "data", "released", "work")      # the lab's own folders: a game day never changes them


def runbooks(lab):
    d = os.path.join(lab, "ops", "runbooks")
    return sorted(f[:-3] for f in os.listdir(d) if f.endswith(".md") and f != "README.md") if os.path.isdir(d) else []


def steps_of(lab, book):
    """The numbers of the runbook's steps under "What you do"."""
    p = os.path.join(lab, "ops", "runbooks", book + ".md")
    if not os.path.isfile(p):
        return []
    with open(p) as fh:
        text = fh.read()
    part = text.split("**What you do.**", 1)[1] if "**What you do.**" in text else text
    part = re.split(r"\n\*\*", part, maxsplit=1)[0]
    return [int(m) for m in re.findall(r"^(\d+)\. ", part, re.M)]


def lab_fingerprint(lab):
    h = hashlib.sha256()
    for top in WATCHED:
        base = os.path.join(lab, top)
        for root, dirs, files in os.walk(base):
            dirs.sort()
            for f in sorted(files):
                p = os.path.join(root, f)
                if os.path.islink(p):
                    continue
                with open(p, "rb") as fh:
                    h.update(os.path.relpath(p, lab).encode() + b"\0" + hashlib.sha256(fh.read()).digest())
    return h.hexdigest()[:16]


def gdir(lab, gid):
    return os.path.join(lab, "gamedays", gid)


def key_path(lab, gid):
    return os.path.join(lab, "gamedays", ".keys", gid + ".key")


def read_key(lab, gid):
    with open(key_path(lab, gid)) as fh:
        return json.loads(base64.b64decode(fh.read()).decode())


def make(lab, scenario, seed, now, market=None, start=None):
    """market, start: another made-up market's tables and the stretch's first hour (tools/outage_world.py --market)."""
    import outage_world as ow
    import paper
    import trade
    rnd = random.Random(seed)
    books = runbooks(lab)
    gd = os.path.join(lab, "gamedays")
    os.makedirs(os.path.join(gd, ".keys"), exist_ok=True)
    n = 1 + sum(1 for d in os.listdir(gd) if d.startswith("GD"))
    gid = f"GD{n:03d}"
    if scenario is None:               # one in four clean: its place in each block of four drawn once, by the block's first seed
        block = (n - 1) // 4
        bp = os.path.join(gd, ".keys", f"BLOCK{block + 1:03d}.key")
        if os.path.isfile(bp):
            with open(bp) as fh:
                clean_at = json.loads(base64.b64decode(fh.read()).decode())["clean_at"]
        else:
            clean_at = random.Random(f"{seed}-{block}").randrange(4)
            with open(bp, "w") as fh:
                fh.write(base64.b64encode(json.dumps({"block": block + 1, "clean_at": clean_at}).encode()).decode())
        scenario = "none" if (n - 1) % 4 == clean_at else rnd.choice(books)
    if scenario != "none" and scenario not in books:
        sys.exit(f"REFUSED  no runbook {scenario} in ops/runbooks")
    before = lab_fingerprint(lab)
    d = gdir(lab, gid)
    os.makedirs(os.path.join(d, "ops"))
    for x in ("runbooks", "running"):
        shutil.copytree(os.path.join(lab, "ops", x), os.path.join(d, "ops", x))
    shutil.copy2(os.path.join(lab, "ops", "MORNING.toml"), os.path.join(d, "ops", "MORNING.toml"))
    mk = ow.read_market(market) if market else None
    w = ow.world(SCENARIO_KIND[scenario], seed, market=mk,
                 start=dt.datetime.strptime(start, "%Y-%m-%dT%H") if mk else None)
    feed, study = os.path.join(d, "feed"), os.path.join(d, "study")
    os.makedirs(os.path.join(study, "results"))
    with open(os.path.join(study, "results", "run_001.cmd"), "w"):
        pass
    ow.write_history(feed, w)
    paper.admit(feed)
    old_halt = paper.HALT
    paper.HALT = os.path.join(d, "ops", "HALT")
    try:
        for i in range(ow.HOURS):
            for table in ("prices", "venueb", "readings"):
                txt = ow.hour_text(w, i, table)
                if txt:
                    paper.publish(feed, f"{table}_{w['month']}.csv", txt)
            paper.step(study, "run_001", feed, lambda c, e: 0.9, dict(trade.DEFAULTS), 2.0)
    finally:
        paper.HALT = old_halt
    s0, hours, coin = w["outage"]
    key = {"id": gid, "scenario": scenario, "kind": SCENARIO_KIND[scenario], "seed": seed, "made": hb.stamp(now),
           "start": hb.stamp(s0) if scenario != "none" else None, "hours": hours if scenario != "none" else 0,
           "coin": coin, "lab_before": before}
    with open(key_path(lab, gid), "w") as fh:
        fh.write(base64.b64encode(json.dumps(key).encode()).decode())
    with open(os.path.join(d, "README.md"), "w") as fh:
        fh.write(f"# Game day {gid}\n\nThe desk's stretch is in feed/ and study/paper/LEDGER.jsonl "
                 f"({ow.iso(w['hours'][0][0])[:10]} on, {ow.HOURS} hours). Something may "
                 "have gone wrong, or nothing. Read what the desk wrote, decide, and follow the runbook in ops/runbooks/ if one "
                 f"applies. Log every move: python3 tools/gameday.py log {gid} detected|declared|step|wrong|all-clear --now <the "
                 "stretch's time you reached it>. Then: python3 tools/gameday.py score " + gid + "\n")
    print(f"MADE     {gid} in {d} (the answer is in gamedays/.keys/, do not open it)")
    return gid


def log(lab, gid, event, now, step, text):
    if event not in ("detected", "declared", "step", "wrong", "all-clear"):
        sys.exit("REFUSED  the move is one of: detected, declared, step, wrong, all-clear")
    if not os.path.isdir(gdir(lab, gid)):
        sys.exit(f"REFUSED  no game day {gid}")
    if os.path.isfile(os.path.join(gdir(lab, gid), "SCORE.json")):
        sys.exit(f"REFUSED  {gid} is scored: its moves are closed")
    with open(os.path.join(gdir(lab, gid), "MOVES.jsonl"), "a") as fh:
        fh.write(json.dumps({"at": hb.stamp(now), "move": event, "step": step, "text": text}) + "\n")
    print(f"LOGGED   {gid} {hb.stamp(now)} {event}" + (f" step {step}" if step else ""))


def score(lab, gid, now, player):
    k = read_key(lab, gid)
    mp = os.path.join(gdir(lab, gid), "MOVES.jsonl")
    moves = []
    if os.path.isfile(mp):
        with open(mp) as fh:
            moves = [json.loads(x) for x in fh if x.strip()]
    first = {}
    for m in moves:
        first.setdefault(m["move"], m)
    start = hb.parse(k["start"]) if k["start"] else None

    def mins(ev):
        m = first.get(ev)
        if not m or start is None:
            return ""
        return round((hb.parse(m["at"]) - start).total_seconds() / 60, 1)
    clean = k["scenario"] == "none"
    done = {int(m["step"]) for m in moves if m["move"] == "step" and m.get("step") is not None}
    skipped = [s for s in steps_of(lab, k["scenario"]) if s not in done] if not clean else []
    wrong = [str(m["step"]) for m in moves if m["move"] == "wrong" and m.get("step") is not None]
    unchanged = lab_fingerprint(lab) == k["lab_before"]
    row = {"id": gid, "date": now.strftime("%Y-%m-%d"), "scenario": k["scenario"], "clean": "yes" if clean else "no",
           "player": player, "detected_min": mins("detected"), "declared_min": mins("declared"),
           "first_step_min": mins("step"), "all_clear_min": mins("all-clear"),
           "steps_skipped": ";".join(str(s) for s in skipped), "false_alarm": "yes" if clean and "declared" in first else "no",
           "missed": "yes" if not clean and "detected" not in first else "no", "steps_wrong": ";".join(wrong),
           "lab_unchanged": "yes" if unchanged else "NO"}
    gp = os.path.join(lab, "docs", "GAMEDAYS.csv")
    new = not os.path.isfile(gp)
    os.makedirs(os.path.dirname(gp), exist_ok=True)
    with open(gp, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, lineterminator="\n")
        if new:
            w.writeheader()
        w.writerow(row)
    with open(os.path.join(gdir(lab, gid), "SCORE.json"), "w") as fh:
        json.dump(dict(row, key=k), fh, indent=1)
    print(f"SCORED   {gid}: the scenario was {k['scenario']}" + (" (a clean day)" if clean else f", from {k['start']} for {k['hours']} hours"))
    for c in COLS[5:]:
        print(f"  {c}: {row[c]}")
    return row


def restore(ops):
    """{day: (equal, of)} for every archived day, and the lines printed."""
    import morning
    st = morning.settings(ops) or {}
    night = os.path.join(ops, "night")
    target = os.path.join(night, str(st.get("archive", {}).get("target", "archive")))
    sealed = os.path.join(night, "recorder", "sealed")
    out = {}
    work = tempfile.mkdtemp(prefix="restore_drill_")
    try:
        for day in sorted(os.listdir(target)) if os.path.isdir(target) else []:
            fp_path = os.path.join(target, day, "FINGERPRINTS.tsv")
            if not os.path.isfile(fp_path):
                continue
            with open(fp_path) as fh:
                want = dict(line.rstrip("\n").split("\t") for line in fh if "\t" in line)
            dst = os.path.join(work, day)
            shutil.copytree(os.path.join(target, day), dst)          # the restore: out of the archive, into a scratch folder
            eq, bad = 0, []
            for f, fp in sorted(want.items()):
                p = os.path.join(dst, f)
                got = None
                if os.path.isfile(p):
                    with open(p, "rb") as fh:
                        got = hashlib.sha256(fh.read()).hexdigest()[:16]
                orig = os.path.join(sealed, day, f)
                o = None
                if os.path.isfile(orig):
                    with open(orig, "rb") as fh:
                        o = hashlib.sha256(fh.read()).hexdigest()[:16]
                if got == fp and (o is None or o == fp):
                    eq += 1
                else:
                    bad.append(f"{f} (restored {got}, archived as {fp}, on the recorder's disk {o})")
            out[day] = (eq, len(want), bad)
        # every sealed day but the newest (still being recorded) must be in the archive: a day never archived is a difference
        days = sorted(d for d in os.listdir(sealed) if d.startswith("day=")) if os.path.isdir(sealed) else []
        for day in days[:-1]:
            if day not in out:
                n = len([f for f in os.listdir(os.path.join(sealed, day)) if not f.startswith(".")])
                out[day] = (0, n, ["the day is not in the archive"])
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return dict(sorted(out.items()))


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("make", "log", "score", "restore"):
        sys.exit(__doc__)

    def opt(k, default=None):
        return a[a.index(k) + 1] if k in a else default
    lab = opt("--lab", os.path.dirname(TOOLS))
    now = hb.parse(opt("--now")) if "--now" in a else hb.utc_now()
    if a[0] == "make":
        if bool(opt("--market")) != bool(opt("--start")):
            sys.exit("REFUSED  --market and --start go together")
        make(lab, opt("--scenario"), int(opt("--seed", "0")), now, opt("--market"), opt("--start"))
        return 0
    if a[0] == "log":
        log(lab, a[1], a[2], now, opt("--step"), opt("--text", ""))
        return 0
    if a[0] == "score":
        score(lab, a[1], now, opt("--player", "owner"))
        return 0
    res = restore(opt("--ops", os.path.join(lab, "ops")))
    bad = 0
    for day, (eq, n, b) in res.items():
        print(f"{day}: equal {eq} of {n}" + ("" if eq == n else "  DIFFERS: " + "; ".join(b)))
        bad += eq != n
    print(f"{len(res)} archived day(s) read back; {bad} with a difference")
    return 1 if bad or not res else 0


if __name__ == "__main__":
    sys.exit(main())
