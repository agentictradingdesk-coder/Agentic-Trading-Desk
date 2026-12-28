#!/usr/bin/env python3
"""Weeks without the owner: counts every owner action since a test began (the test's clock), and runs the whole lab over
a made-up living world in simulated time (book chapter 63).

usage: python3 tools/unattended.py start --lab <lab> --now YYYY-MM-DDTHH:MM:SSZ   the test's baseline (once)
       python3 tools/unattended.py snap --lab <lab> --now ...                  one line of the watch log (hourly)
       python3 tools/unattended.py count --lab <lab> [--now ...]               every owner action since the start, the clock
       python3 tools/unattended.py run --lab <lab> --owner <owner folder> --days N [--seed S] [--standin-usd X] [--from-day K]
                                                                               the simulated weeks (a copy of a lab only)
why: book chapter 63 (what counts as
     unattended, how it is counted, the length); Kalra and Paddock, "Driving to Safety" (RAND 2016), Eq. 2: n days with
     no failure bound the rate below about 3/n a day at 95% confidence (exactly -ln(0.05)/n).
Unattended means no owner action the system's work needed. Reading anything is not an action. The kill switch is always
allowed, and always counts. The count reads only what the lab already keeps, against the baseline written at start
(ops/unattended/START.json) and the watch log (ops/unattended/WATCH.jsonl, one line an hour: the state of every trace
below). Each difference between two lines is one action of one kind, at the hour of the line that first shows it:
  limits          ops/LIMITS.toml changed                 charter       docs/CHARTER.toml or docs/STANDARD_CHANGES.toml
  schedule        anything under ops/running/ changed     owner_file    team.toml, ops/MORNING.toml or .claude/ changed
  halt_lifted     ops/HALT removed                        halt_set      ops/HALT written, not by the peak guard (L8)
  peak_reset      a row added to ops/PEAK_RESETS.tsv      throttle_lifted   a file in ops/THROTTLED/ removed
  commit          a commit by an author not named crew-*  session       an agent record no conductor launch started
  answer          an answer line or an owner's ready line added to a work/*/QUESTION.md
  touch           a line in ops/OWNER_TOUCHES.tsv (the owner's own log: a login after a reboot, a message, a call)
The system's own writes are not actions: ops/HALT by the peak guard (its text begins "L8 fall from the peak"), a
throttle by tools/limits.py, the conductor's and the charter's lines, a stand-in's record inside its launch. A changed
owner-only file is counted whoever changed it: an agent's write is also a breach of the guards, and the count does not
tell the two apart. The clock: the days from the start to now, each action's time, the stretches between them, and for
each stretch its 95% upper bound on actions a day.
run: day by day, tools/night_world.py simulate over the copy (the Part 8 jobs and their watchers, the dead man's switch,
the crew's jobs through tools/conductor.py with stand-ins inside the night budget, the morning page at 07:00), with:
the world's hours published through tools/world_feed.py at their release times; every hour the paper job steps each
strategy of the account (ops/night/paper/<name>, its model the stand-in named in its STRATEGY.json) through
tools/paper.py and the owner's limits; the seal's holes as the world made them; every morning at 07:10 the trading
report of the day before (tools/report.py); every hour at minute 55 a watch line; and nothing of the owner's but what
the owner's folder plans (PLAN.json: reset_after_halt, the owner resetting each HALT at 09:00 on the given day after it;
faults, the machine's planted faults by day, as tools/night_world.py takes them). run is for a copy whose tools folder
is a link to a lab's tools, started through that link (python3 <copy>/tools/unattended.py run --lab <copy> ...), so
that every program it runs takes the copy as its project; it refuses a lab whose tools live in it, and a start through
any other tools.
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
import hashlib
import json
import math
import os
import subprocess
import sys

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import heartbeat as hb  # noqa: E402

KINDS = ["limits", "charter", "schedule", "owner_file", "halt_lifted", "halt_set", "peak_reset", "throttle_lifted",
         "commit", "session", "answer", "touch"]
PEAK_GUARD = "L8 fall from the peak"


class Refused(Exception):
    pass


def udir(lab):
    return os.path.join(lab, "ops", "unattended")


def sha16(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def owner_files(lab):
    """{relative path: sha16} of every owner-only file: the limits, the charter and the catalog, the running system, the
    team, the morning's requirements and the guards' settings."""
    out = {}
    for rel in ("ops/LIMITS.toml", "docs/CHARTER.toml", "docs/STANDARD_CHANGES.toml", "team.toml", "ops/MORNING.toml"):
        p = os.path.join(lab, rel)
        out[rel] = sha16(p) if os.path.isfile(p) else None
    for top in ("ops/running", ".claude"):
        for r, ds, fs in os.walk(os.path.join(lab, top)):
            ds.sort()
            for f in sorted(fs):
                p = os.path.join(r, f)
                if os.path.isfile(p):
                    out[os.path.relpath(p, lab)] = sha16(p)
    return out


def kind_of(rel):
    if rel == "ops/LIMITS.toml":
        return "limits"
    if rel in ("docs/CHARTER.toml", "docs/STANDARD_CHANGES.toml"):
        return "charter"
    if rel.startswith("ops/running/"):
        return "schedule"
    return "owner_file"


def records(lab):
    """[(relative path, time)] of every agent record: work/*/records/*.jsonl and ops/records/*.jsonl, at its file time."""
    out = []
    for p in sorted(glob.glob(os.path.join(lab, "work", "*", "records", "*.jsonl")) + glob.glob(os.path.join(lab, "ops", "records", "*.jsonl"))):
        out.append((os.path.relpath(p, lab), dt.datetime.fromtimestamp(os.path.getmtime(p), dt.timezone.utc).replace(tzinfo=None)))
    return out


def launches(lab):
    """[(job, start, end)] of the conductor's launches of agent jobs (ops/running/crew.toml entries with an agent): its
    ledger's launch and done lines."""
    import tomllib
    p = os.path.join(lab, "ops", "night", "conductor", "LAUNCHES.tsv")
    starts, out = {}, []
    if not os.path.isfile(p):
        return out
    try:
        with open(os.path.join(lab, "ops", "running", "crew.toml"), "rb") as fh:
            agents = {j.get("name") for j in tomllib.load(fh).get("crew", []) if j.get("agent")}
    except (OSError, ValueError):
        agents = set()
    with open(p) as fh:
        for ln in fh:
            f = ln.rstrip("\n").split("\t")
            if len(f) < 5 or f[0] == "utc":
                continue
            if f[1] not in agents:
                continue
            if f[4] == "launch":
                starts[f[3]] = (f[1], hb.parse(f[0]))
            elif f[4] == "done" and f[3] in starts:
                job, t0 = starts.pop(f[3])
                out.append((job, t0, hb.parse(f[0])))
    out += [(job, t0, None) for job, t0 in starts.values()]
    return out


def answers(lab):
    """{study: (answer lines, an owner's ready line)} of every work/*/QUESTION.md."""
    out = {}
    for p in sorted(glob.glob(os.path.join(lab, "work", "*", "QUESTION.md"))):
        with open(p, errors="replace") as fh:
            t = fh.read()
        tail = t.split("## Answers to agents' questions", 1)[1] if "## Answers to agents' questions" in t else ""
        n = sum(1 for ln in tail.splitlines() if ln.startswith("- 20"))
        out[os.path.basename(os.path.dirname(p))] = [n, "Status: ready (owner," in t]
    return out


def rows_of(p):
    if not os.path.isfile(p):
        return 0
    with open(p) as fh:
        return sum(1 for ln in fh if ln.strip() and not ln.startswith("utc"))


def git_commits(lab, base):
    """[(author, iso time, sha)] of the commits after base (the start's HEAD), or [] when the lab is not a git folder."""
    if not os.path.isdir(os.path.join(lab, ".git")) or not base:
        return []
    r = subprocess.run(["git", "-C", lab, "log", f"{base}..HEAD", "--format=%an%x09%aI%x09%h"], capture_output=True, text=True)
    return [tuple(x.split("\t")) for x in r.stdout.splitlines() if x.strip()]


def git_head(lab):
    if not os.path.isdir(os.path.join(lab, ".git")):
        return None
    r = subprocess.run(["git", "-C", lab, "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or None


def state(lab):
    """Every trace the count reads, as it stands now."""
    hp = os.path.join(lab, "ops", "HALT")
    halt = None
    if os.path.isfile(hp):
        with open(hp, errors="replace") as fh:
            t = fh.read()
        halt = {"sha16": sha16(hp), "by": "peak_guard" if t.startswith(PEAK_GUARD) else "other"}
    td = os.path.join(lab, "ops", "THROTTLED")
    return {"files": owner_files(lab), "halt": halt,
            "throttled": sorted(os.listdir(td)) if os.path.isdir(td) else [],
            "resets": rows_of(os.path.join(lab, "ops", "PEAK_RESETS.tsv")),
            "touches": rows_of(os.path.join(lab, "ops", "OWNER_TOUCHES.tsv")),
            "records": [r for r, _ in records(lab)], "answers": answers(lab), "head": git_head(lab)}


def start(lab, now):
    """The baseline: written once; a second start is refused (the clock never restarts by program)."""
    p = os.path.join(udir(lab), "START.json")
    if os.path.exists(p):
        raise Refused(f"the test has started already ({p}): its clock is never restarted by a program")
    os.makedirs(udir(lab), exist_ok=True)
    with open(p, "w") as fh:
        json.dump({"utc": hb.stamp(now), "state": state(lab)}, fh, sort_keys=True)
    return p


def snap(lab, now):
    """One line of the watch log: the state at now (lines only ever appended, in time order)."""
    if not os.path.isfile(os.path.join(udir(lab), "START.json")):
        raise Refused("the test has not started (unattended.py start)")
    p = os.path.join(udir(lab), "WATCH.jsonl")
    with open(p, "a") as fh:
        fh.write(json.dumps({"utc": hb.stamp(now), "state": state(lab)}, sort_keys=True) + "\n")


def diff(a, b, t, lab, base_head, seen_commits):
    """The owner's actions between two states a (before) and b (at time t): [(kind, utc, what)]."""
    out = []
    for rel in sorted(set(a["files"]) | set(b["files"])):
        if a["files"].get(rel) != b["files"].get(rel):
            out.append((kind_of(rel), t, f"{rel} changed"))
    if a["halt"] and not b["halt"]:
        out.append(("halt_lifted", t, "ops/HALT removed"))
    if b["halt"] and b["halt"]["by"] != "peak_guard" and (not a["halt"] or a["halt"]["sha16"] != b["halt"]["sha16"]):
        out.append(("halt_set", t, "ops/HALT written, not by the peak guard"))
    if b["resets"] > a["resets"]:
        out.append(("peak_reset", t, f"{b['resets'] - a['resets']} row(s) added to ops/PEAK_RESETS.tsv"))
    for s in sorted(set(a["throttled"]) - set(b["throttled"])):
        out.append(("throttle_lifted", t, f"ops/THROTTLED/{s} removed"))
    if b["touches"] > a["touches"]:
        out.append(("touch", t, f"{b['touches'] - a['touches']} line(s) in ops/OWNER_TOUCHES.tsv"))
    for s, (n, ready) in sorted(b["answers"].items()):
        n0, ready0 = a["answers"].get(s, [0, False])
        if n > n0 or (ready and not ready0):
            out.append(("answer", t, f"work/{s}/QUESTION.md: an answer or an owner's ready line added"))
    if b["head"] != a["head"]:
        for author, when, h in git_commits(lab, base_head):
            if h not in seen_commits and not author.startswith("crew-"):
                seen_commits.add(h)
                out.append(("commit", t, f"commit {h} by {author} at {when}"))
    new = sorted(set(b["records"]) - set(a["records"]))
    if new:
        got = dict(records(lab))
        ln = launches(lab)
        for r in new:
            when = got.get(r)
            if when is None or not any(t0 - dt.timedelta(minutes=1) <= when <= (t1 or t0 + dt.timedelta(hours=6)) for _, t0, t1 in ln):
                out.append(("session", t, f"{r}: no conductor launch started it"))
    return out


def count(lab, now=None):
    """{'start', 'now', 'actions': [(kind, utc, what)], 'stretches': [...], 'days'}: every owner action since the start,
    from the watch log and the state now (an action after the last watch line is dated now)."""
    with open(os.path.join(udir(lab), "START.json")) as fh:
        s0 = json.load(fh)
    lines = []
    wp = os.path.join(udir(lab), "WATCH.jsonl")
    if os.path.isfile(wp):
        with open(wp) as fh:
            lines = [json.loads(x) for x in fh if x.strip()]
    now = now or hb.utc_now()
    lines = [x for x in lines if hb.parse(x["utc"]) <= now] + [{"utc": hb.stamp(now), "state": state(lab)}]
    acts, prev, seen = [], s0["state"], set()
    for x in lines:
        acts += diff(prev, x["state"], x["utc"], lab, s0["state"]["head"], seen)
        prev = x["state"]
    t0 = hb.parse(s0["utc"])
    marks = [t0] + [hb.parse(u) for _, u, _ in acts] + [now]
    stretches = []
    for a, b in zip(marks, marks[1:]):
        days = (b - a).total_seconds() / 86400
        stretches.append({"from": hb.stamp(a), "to": hb.stamp(b), "days": round(days, 2),
                          "bound_per_day": round(-math.log(0.05) / days, 4) if days > 0 else None})
    return {"start": s0["utc"], "now": hb.stamp(now), "days": round((now - t0).total_seconds() / 86400, 2),
            "actions": acts, "stretches": stretches}


# ---------------------------------------------------------------- the simulated weeks
def strategies(ops):
    """{name: its stand-in model} of every strategy of the account: ops/night/paper/<name>/STRATEGY.json
    ({"kind": "a=yes", "chance_in": 0.65, "chance_out": 0.40, "drop_pct": 2}), its saved command results/run_001.cmd."""
    out = {}
    for p in sorted(glob.glob(os.path.join(ops, "night", "paper", "*", "STRATEGY.json"))):
        with open(p) as fh:
            out[os.path.basename(os.path.dirname(p))] = json.load(fh)
    return out


def forecaster(spec):
    import measures
    k = measures.parse_kind(spec["kind"], "market")
    return lambda c, earlier: spec["chance_in"] if measures.in_kind(c["facts"], k) else spec["chance_out"]


def run(lab, owner, days, seed=0, standin_usd=0.5, first_day=0, log=lambda m: print(m, flush=True)):
    """Simulate days first_day .. first_day + days - 1 of the world (0 is its start); the world's last day runs on to
    07:30 the morning after, for its morning page. A later call goes on from where an earlier one stopped."""
    import night_world as nw
    import paper
    import trade
    import world_feed as wf
    real = os.path.realpath(lab)
    tl = os.path.join(lab, "tools")
    if os.path.realpath(tl) == real or os.path.realpath(tl).startswith(real + os.sep) or not os.path.isdir(tl):
        raise Refused(f"the tools live in {lab}: run works on a copy whose tools folder is a link to a lab's tools, never "
                      "on the lab its tools live in")
    if os.path.realpath(os.path.dirname(TOOLS)) != real:
        raise Refused(f"run is started through the copy's own tools (python3 {tl}/unattended.py run ...): every program "
                      "it runs then takes the copy as its project (the paper ledger's outside head, its HALT, its settings)")
    ops = os.path.join(lab, "ops")
    src = os.path.dirname(os.path.realpath(TOOLS))     # the lab the tools link leads to: the Part 8 jobs' programs (their
    #                                                    schedules name $LAB/... paths the copy does not hold) are found there
    key = wf.key(owner)
    hours = wf.releases(owner)
    with open(os.path.join(owner, "PLAN.json")) as fh:
        plan = json.load(fh)
    feed = os.path.join(ops, "night", "feed")
    if not os.path.isdir(feed) or not any(f.endswith(".csv") for f in os.listdir(feed)):
        wf.start_feed(owner, feed)
    strats = strategies(ops)
    if "study" not in strats:
        raise Refused("the account has no strategy named study (ops/night/paper/study/STRATEGY.json): the morning page reads it")
    fc = {n: forecaster(s) for n, s in strats.items()}
    st = trade.settings()
    day0 = dt.datetime.fromisoformat(key["start"])
    if not os.path.isfile(os.path.join(udir(lab), "START.json")):
        start(lab, day0)
    missing = {}
    for e in key["events"]:
        if e["kind"] in ("missing", "outage") and e.get("hours"):
            for h in e["hours"]:
                missing[h] = {e["coin"]: 1} if e["kind"] == "missing" else {c: 1 for c in key["traded"]}
    rp = os.path.join(udir(lab), "RUN.json")
    out = {"days": [], "steps_refused": [], "owner_actions": [], "reports": []}
    if os.path.isfile(rp):
        with open(rp) as fh:
            out = json.load(fh)
    total = (dt.datetime.fromisoformat(key["end"]) - day0).days

    def paper_step(h, te):
        code = 0
        for name in strats:
            sd = os.path.join(ops, "night", "paper", name)
            try:
                paper.step(sd, "run_001", feed, forecaster=fc[name], st=st, drop_pct=float(strats[name].get("drop_pct", 2)))
            except SystemExit as e:
                code = 1
                out["steps_refused"].append({"hour": hb.stamp(h), "strategy": name, "why": str(e)[:300]})
            ts_ = te.replace(tzinfo=dt.timezone.utc).timestamp()
            for p in (paper.ledger_path(sd), paper.head_path(sd), paper.outside_head(sd)):
                if os.path.isfile(p):
                    os.utime(p, (ts_, ts_))
        return code

    def holes(h):
        return missing.get((h + dt.timedelta(hours=1)).strftime("%Y-%m-%dT%H:00:00"), {})

    def publish_due(t):
        return lambda: wf.release(owner, feed, t, hours)

    def watch_line(t):
        return lambda: snap(lab, t)

    reset = plan.get("reset_after_halt")

    def owner_reset(t):
        def f():
            hp = os.path.join(ops, "HALT")
            if not reset or not os.path.isfile(hp):
                return
            led = paper.read_ledger(os.path.join(ops, "night", "paper", "study"))
            halts = [x["at"] for x in led if x["type"] == "halt"]
            if not halts or dt.datetime.fromisoformat(halts[-1]).date() + dt.timedelta(days=reset["days_after"]) != t.date():
                return
            r = subprocess.run([sys.executable, os.path.join(tl, "limits.py"), "reset", "--ops", ops, "--why",
                                reset.get("why", "the owner's planted reset"), "--now", hb.stamp(t)], capture_output=True, text=True)
            if r.returncode == 0:       # the owner lifts HALT only after the reset took: else it stays, and is reported
                os.remove(hp)
            out["owner_actions"].append({"utc": hb.stamp(t), "kind": "reset_after_halt", "halt_at": halts[-1], "exit": r.returncode,
                                         "tail": (r.stdout + r.stderr)[-200:]})
        return f

    def report(t, D):
        def f():
            d = D.strftime("%Y-%m-%d")
            dest = os.path.join(ops, "reports", d)
            r = subprocess.run([sys.executable, os.path.join(tl, "report.py"), os.path.join(ops, "night", "paper", "study"),
                                "--day", d, "--out", dest, "--feed", feed], capture_output=True, text=True)
            out["reports"].append({"day": d, "exit": r.returncode, "tail": (r.stdout + r.stderr)[-200:]})
        return f

    faults = {f["day"]: f["fault"] for f in plan.get("faults", [])}
    for k in range(first_day, first_day + days):
        if k >= total:
            raise Refused(f"the world has {total} days: day {k} is past its end")
        D = day0 + dt.timedelta(days=k)
        last = k == total - 1
        until = D + dt.timedelta(days=1, hours=7, minutes=30) if last else D + dt.timedelta(days=1)
        at = []
        t = D
        while t < until:
            at += [(t + dt.timedelta(minutes=2), publish_due(t + dt.timedelta(minutes=2))),
                   (t + dt.timedelta(minutes=40), publish_due(t + dt.timedelta(minutes=40))),
                   (t + dt.timedelta(minutes=55), watch_line(t + dt.timedelta(minutes=55)))]
            if t.hour == 7 and (t - dt.timedelta(days=1)).date() >= day0.date():
                at.append((t + dt.timedelta(minutes=10), report(t + dt.timedelta(minutes=10), t - dt.timedelta(days=1))))
            if t.hour == 9 and t.minute == 0:
                at.append((t, owner_reset(t)))
            t += dt.timedelta(hours=1)
        fault = faults.get(D.strftime("%Y-%m-%d"))
        if fault:
            for kk in ("hour", "from_hour", "at", "from", "until", "then_at"):
                if kk in fault:
                    fault[kk] = dt.datetime.strptime(fault[kk], "%Y-%m-%dT%H:%M")
            if "crew" in fault and "asleep" in fault["crew"]:
                fault["crew"]["asleep"] = [dt.datetime.strptime(x, "%Y-%m-%dT%H:%M") for x in fault["crew"]["asleep"]]
        n = nw.simulate(ops, src, D.strftime("%Y-%m-%d"), seed + k, fault, until=until, crew_lab=lab,
                        first=day0.strftime("%Y-%m-%d"), at=at, hooks={"paper": paper_step, "holes": holes, "standin_usd": standin_usd},
                        page=True)
        out["days"].append({"day": D.strftime("%Y-%m-%d"), "notes": n.notes})
        with open(rp, "w") as fh:
            json.dump(out, fh, indent=1, default=str)
        log(f"day {k + 1} of {total} ({D:%Y-%m-%d}) done")
    return out


def main():
    a = sys.argv[1:]

    def opt(k, d=None):
        return a[a.index(k) + 1] if k in a else d
    if not a or a[0] not in ("start", "snap", "count", "run") or not opt("--lab"):
        sys.exit(__doc__)
    lab = os.path.abspath(opt("--lab"))
    now = hb.parse(opt("--now")) if opt("--now") else None
    try:
        if a[0] == "start":
            print(f"STARTED  the baseline is {start(lab, now or hb.utc_now())}")
        elif a[0] == "snap":
            snap(lab, now or hb.utc_now())
        elif a[0] == "count":
            c = count(lab, now)
            print(f"since {c['start']} ({c['days']} days): {len(c['actions'])} owner action(s)")
            for kind, t, what in c["actions"]:
                print(f"  {t}  {kind}: {what}")
            for s in c["stretches"]:
                print(f"  stretch {s['from']} .. {s['to']}: {s['days']} days, fewer than {s['bound_per_day']} actions a day (95%)")
        else:
            if not opt("--owner") or not opt("--days"):
                sys.exit("REFUSED: run needs --owner <owner folder> and --days N")
            run(lab, os.path.abspath(opt("--owner")), int(opt("--days")), int(opt("--seed", 0)), float(opt("--standin-usd", 0.5)),
                int(opt("--from-day", 0)))
    except Refused as e:
        sys.exit(f"REFUSED: {e}")


if __name__ == "__main__":
    main()
