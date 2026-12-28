#!/usr/bin/env python3
"""A simulated night of the example lab's running system: the files its jobs write, with a known answer.

usage: python3 tools/night_world.py make <ops copy> --day YYYY-MM-DD [--seed N] [--fault JSON] [--until YYYY-MM-DDTHH:MM]
       a whole night, to 07:30, or to --until (the morning page's judge time is 07:00: a night written past it is
       NOT MEASURED there, as the files changed after the judge time)
why: book chapter 53 (book Part 8)
Nothing in this example is installed on the machine, so the night is simulated, the way Parts 5 and 6 used made-up
markets: what each job writes, and when, from the running system's own files (<ops>/running: the schedules, settings,
released versions and permissions), with an optional planted fault whose answer is known. The jobs:
  seal     each hour at the schedule's minute: seals the hour before (recorder/sealed/day=<D>/SEALED_<H>.ok, MANIFEST.tsv
           with the holes it counted, recorder/marks/marks_<D>.tsv with one GAP line per hole);
  paper    each hour: the paper step's lines in a real chained ledger (tools/paper.py's append): a tick for the hour, a
           decision for each drop with the age of the values it used and the gap to the second exchange, or an
           'untrusted' line when a value is older than the settings' limit or not confirmed;
  build    daily: BUILT_<D>.ok once every hour of D has its seal mark, else NOT BUILT naming the missing hours;
  archive  daily: copies D's sealed hours to the archive folder the settings name, with each file's fingerprint
           (FINGERPRINTS.tsv), and reads them back (READBACK.ok);
  health   every 5 minutes: HEALTH_NOW.json (clock offset, last message per exchange) and a line of health/disk.tsv
           (date_utc, free_bytes), seven days of hourly history first (every 5 minutes since 3 Dec 2026, round 2 of the
           outside review: the 4-hour disk page reads the last hour's rate and needs it held 5 minutes).
Every job is started through its schedule: a program that does not exist does not run, a job without the heartbeat
wrapper writes no beats, a job whose run never ended is not started again (launchd starts no second copy). Every file
gets the simulated time as its file time, the paper ledger's two heads included; the running files, copied from the lab
with today's file times, get an hour before the night as theirs when they are newer (in the world they were in place
before the night), so the morning page's judge-time cut sees the world's times, not the copy's. The noise of a clean night (written before any result): holes in 15% of
hours, all marked; a late price (100-150 minutes old) in 8% of hours; a second exchange 1.2-3% away in 5% of hours; job
start delays of up to a minute; quiet spells of 1-4 minutes on one exchange in 3% of
5-minute ticks; clock offsets within 50 ms; disk falling about 0.25 GB a day.
Planted faults (--fault JSON, "kind" and its fields; times YYYY-MM-DDTHH:MM): R1-R10 (chapter 1's), never_started, hung,
stale, partial, empty_file, exit_nonzero, beats_unwritable, source_silent, disk (chapter 2's); clock (ms from at; then_ms
from then_at; normal again from until); disk_trend (free_gb, gb_per_day over the week and the night); disk_fast (from
at, the disk fills gb_per_hour from free_gb); ledger_gone (at at the paper ledger is deleted and every paper run exits 1
writing nothing, as tools/paper.py refuses a ledger its heads do not match; at until the file is put back); no_mark
(job build or archive runs and exits 0 but writes no mark).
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
import hashlib
import json
import os
import plistlib
import random
import shutil
import sys
import tomllib

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import heartbeat as hb  # noqa: E402

COINS = ["BTC", "ETH", "SOL", "HYPE", "ZEC"]
GB = 10 ** 9
H = dt.timedelta(hours=1)
M = dt.timedelta(minutes=1)


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def sha16_file(p):
    with open(p, "rb") as fh:
        return sha16_bytes(fh.read())


def hour_name(t):
    return t.strftime("%Y%m%d%H")


def iso_hour(t):
    return t.strftime("%Y-%m-%dT%H:00:00")


def write(path, text, t, append=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a" if append else "w") as fh:
        fh.write(text)
    ts = t.replace(tzinfo=dt.timezone.utc).timestamp()
    os.utime(path, (ts, ts))


# ---------- the running system, as its files say ----------
def load_running(ops, lab):
    """The schedules, settings, pointers and permissions of <ops>/running. A file that cannot be read is reported, not
    guessed: its jobs do not start (a settings file that does not parse stops every job that reads it)."""
    run = os.path.join(ops, "running")
    out = {"jobs": {}, "problems": [], "settings": None, "pointers": None}
    sd = os.path.join(run, "schedule")
    for f in sorted(os.listdir(sd)) if os.path.isdir(sd) else []:
        if not f.endswith(".plist"):
            continue
        try:
            with open(os.path.join(sd, f), "rb") as fh:
                p = plistlib.load(fh)
            out["jobs"][p["Label"].rsplit(".", 1)[-1]] = p
        except (plistlib.InvalidFileException, KeyError, ValueError) as e:
            out["problems"].append(f"schedule {f} cannot be read: {e}")
    for key, name in (("settings", "settings.toml"), ("pointers", "pointers.toml")):
        try:
            with open(os.path.join(run, name), "rb") as fh:
                out[key] = tomllib.load(fh)
        except (OSError, tomllib.TOMLDecodeError) as e:
            out["problems"].append(f"{name} cannot be read: {e}")
    pp = os.path.join(run, "permissions.json")
    out["perm_sha16"] = sha16_file(pp) if os.path.isfile(pp) else None
    return out


def resolve(arg, lab, pointers):
    s = arg.replace("$LAB", lab)
    for k, v in (pointers or {}).items():
        s = s.replace("{" + k + "}", str(v))
    return s


def launch(plist, lab, pointers):
    """What launchd would do with this job: (writes beats?, the command runs?, why not)."""
    args = [resolve(a, lab, pointers) for a in plist.get("ProgramArguments", [])]
    wrapped = len(args) > 2 and args[1].endswith("tools/heartbeat.py") and args[2] == "run"
    if wrapped and not os.path.isfile(args[1]):
        return False, False, f"no such program {args[1]}"
    cmd = args[args.index("--") + 1:] if wrapped and "--" in args else args
    prog = cmd[1] if cmd and cmd[0].endswith("python3") and len(cmd) > 1 else (cmd[0] if cmd else "")
    if "{" in prog:
        return wrapped, False, f"a version the pointers do not name: {prog}"
    if not os.path.exists(prog):
        return wrapped, False, f"no such program {prog}"
    return wrapped, True, ""


def start_times(plist, t0, t1, local=False):
    """The times launchd starts the job in [t0, t1): StartCalendarInterval (Hour/Minute, a dict or a list) or
    StartInterval (seconds, from midnight). t0, t1 and the result are UTC. local=True reads the schedule's hours as the
    Mac's local time, as launchd does on a real Mac (book chapter 9); the simulated nights keep local=False,
    their clock being UTC."""
    if local:
        import calendar
        import time as _time
        to_local = lambda t: dt.datetime.fromtimestamp(calendar.timegm(t.timetuple()))          # noqa: E731
        to_utc = lambda t: dt.datetime.fromtimestamp(_time.mktime(t.timetuple()), dt.timezone.utc).replace(tzinfo=None)   # noqa: E731
        return sorted(u for u in (to_utc(x) for x in start_times(plist, to_local(t0) - dt.timedelta(days=1), to_local(t1) + dt.timedelta(days=1)))
                      if t0 <= u < t1)
    out = []
    if "StartInterval" in plist:
        step = dt.timedelta(seconds=int(plist["StartInterval"]))
        t = t0.replace(hour=0, minute=0, second=0)
        while t < t1:
            if t >= t0:
                out.append(t)
            t += step
        return out
    cal = plist.get("StartCalendarInterval")
    cals = cal if isinstance(cal, list) else ([cal] if cal else [])
    day = t0.replace(hour=0, minute=0, second=0)
    while day < t1:
        for c in cals:
            if "Weekday" in c and (day.weekday() + 1) % 7 != int(c["Weekday"]) % 7:
                continue
            hours = [c["Hour"]] if "Hour" in c else range(24)
            for h in hours:
                t = day.replace(hour=int(h), minute=int(c.get("Minute", 0)))
                if t0 <= t < t1:
                    out.append(t)
        day += dt.timedelta(days=1)
    return sorted(out)


# ---------- the night ----------
class Night:
    def __init__(self):
        self.events = []
        self.key = []

    def at(self, t, fn):
        self.events.append((t, len(self.events), fn))

    def sorted(self):
        return sorted(self.events, key=lambda e: (e[0], e[1]))


class Materializer:
    """Plays a night's events in time order: advance(T) writes everything that happened by T."""
    def __init__(self, night):
        self.ev = night.sorted()
        self.i = 0

    def advance(self, t):
        while self.i < len(self.ev) and self.ev[self.i][0] <= t:
            self.ev[self.i][2]()
            self.i += 1


def prepare(ops_dst, lab, crew=False):
    """A fresh ops folder for a simulated night: the owner's MORNING.toml and the running system, copied from the lab.
    crew=False leaves the crew's jobs out (crew.toml and the crew's schedules): the night of Part 8, as it was built."""
    os.makedirs(ops_dst, exist_ok=True)
    shutil.copy2(os.path.join(lab, "ops", "MORNING.toml"), os.path.join(ops_dst, "MORNING.toml"))
    if os.path.isfile(os.path.join(lab, "ops", "LIMITS.toml")) and not os.path.isfile(os.path.join(ops_dst, "LIMITS.toml")):
        shutil.copy2(os.path.join(lab, "ops", "LIMITS.toml"), os.path.join(ops_dst, "LIMITS.toml"))     # the owner's limits (Part 8)
    if not os.path.isdir(os.path.join(ops_dst, "running")):
        shutil.copytree(os.path.join(lab, "ops", "running"), os.path.join(ops_dst, "running"))
        if not crew:
            for f in [os.path.join(ops_dst, "running", "crew.toml")] + [os.path.join(ops_dst, "running", "schedule", x)
                      for x in os.listdir(os.path.join(ops_dst, "running", "schedule")) if x.startswith("com.tradinglab.crew.")]:
                if os.path.exists(f):
                    os.remove(f)
    os.makedirs(os.path.join(ops_dst, "night", "archive"), exist_ok=True)     # the archive disk's folder
    for rb in ("runbooks",):
        src = os.path.join(lab, "ops", rb)
        if os.path.isdir(src) and not os.path.isdir(os.path.join(ops_dst, rb)):
            shutil.copytree(src, os.path.join(ops_dst, rb))
    return ops_dst


def night(ops, lab, day, seed=0, fault=None, until=None, crew_lab=None, hooks=None):
    """The events of the night of `day` (YYYY-MM-DD), from day 00:00 to day+1 07:30 (or `until`). With crew_lab (the
    folder whose work/ the crew works on), the crew's jobs run too, through tools/conductor.py with stand-ins (Part 8).
    hooks (book chapter 63: tools/unattended.py), each optional:
      paper(h, te) -> exit code: the paper job's real step for hour h, run at its end time te in place of the simulated
                     lines; the job's end beat carries the code it returns (a step that refuses ends non-zero);
      holes(h) -> {coin: n} or None: the sealed hour's holes as the world made them (each marked), in place of the
                     random 15%; None keeps the random draw;
      standin_usd: a number: the crew's agent jobs go through the conductor's night budget as real starts do
                     (LIMITS.toml [agents], team.toml [usage]); each stand-in agent item leaves a cost record of this many
                     dollars at its start (<lab>/ops/records/), which the budget counts."""
    hooks = hooks or {}
    fault = fault or {}
    kind = fault.get("kind", "")
    rnd = random.Random(seed)
    D = dt.datetime.strptime(day, "%Y-%m-%d")
    t0, t1 = D, until or (D + dt.timedelta(hours=31, minutes=30))
    R = load_running(ops, lab)
    st = R["settings"] or {}
    streams = int(st.get("recorder", {}).get("streams", 8)) if R["settings"] else 8
    nt = os.path.join(ops, "night")
    N = Night()
    jobs_note = {}

    def beat(job, ev, t, code=None, rid=""):
        def f():
            if kind == "beats_unwritable" and fault.get("job") == job and t >= fault["at"]:
                write(os.path.join(nt, "logs", job + ".err.log"), f"{hb.stamp(t)} BEAT NOT WRITTEN: permission denied\n", t, True)
                return
            hb.beat(ops, job, ev, t, code, rid)
            p = hb.beats_path(ops, job)
            ts = t.replace(tzinfo=dt.timezone.utc).timestamp()
            os.utime(p, (ts, ts))
        N.at(t, f)

    hung = set()                      # jobs with a run that never ended: launchd does not start them again

    def stamp_running():
        ts_ = (D - H).replace(tzinfo=dt.timezone.utc).timestamp()
        for root, _, files in os.walk(os.path.join(ops, "running")):
            for f in files:
                if os.path.getmtime(os.path.join(root, f)) > ts_:
                    os.utime(os.path.join(root, f), (ts_, ts_))
    N.at(D - H, stamp_running)

    def scheduled(job):
        p = R["jobs"].get(job)
        if p is None:
            jobs_note[job] = "no schedule"
            return
        wrapped, runs, why = launch(p, lab, R["pointers"])
        times = start_times(p, t0, t1)
        if not runs:
            jobs_note[job] = why
        starts = [(t + dt.timedelta(seconds=rnd.randint(0, 60)), wrapped, runs) for t in times]
        for x in starts:
            if job in hung:
                return
            yield x

    # settings that every job reads: a settings file that does not parse stops them (they exit 78, EX_CONFIG)
    config_ok = R["settings"] is not None

    # --- seal ---
    hole_hours = {}
    for ts, wrapped, runs in scheduled("seal"):
        h = (ts - H).replace(minute=0, second=0)     # the hour before
        dur = dt.timedelta(minutes=rnd.uniform(1, 6))
        if wrapped:
            beat("seal", "start", ts, rid=hb.stamp(ts))
        if not runs or not config_ok:
            if wrapped:
                beat("seal", "end", ts + M, 127 if not runs else 78, hb.stamp(ts))
            continue
        if kind == "hung" and fault.get("job") == "seal" and h >= fault["from"]:
            hung.add("seal")
            continue
        te = ts + dur
        dayf = os.path.join(nt, "recorder", "sealed", "day=" + h.strftime("%Y%m%d"))
        holes = {}
        if rnd.random() < 0.15:
            holes[rnd.choice(COINS)] = rnd.randint(1, 3)
        if hooks.get("holes"):
            got = hooks["holes"](h)
            holes = dict(got) if got is not None else holes
        if kind == "R2" and h == fault["hour"]:
            holes = {"BTC": 2}           # the planted hour has holes; one of them is left without its mark
        hole_hours[h] = holes
        stale = kind == "stale" and h >= fault["from_hour"]
        if not stale:
            n_str = streams - 1 if (kind == "partial" and h == fault["hour"]) else streams
            body = "" if ((kind == "R1" and h == fault["hour"]) or (kind == "empty_file" and fault.get("file") == "seal" and h == fault["hour"])) \
                else f"{hb.stamp(te)}\tc0de5eal00000001\t{'all' if n_str == streams else 'only'} {n_str} of {streams} streams\n"

            def seal_it(h=h, holes=holes, body=body, te=te, dayf=dayf):
                man = os.path.join(dayf, "MANIFEST.tsv")
                if not os.path.isfile(man):
                    write(man, "stream\thour\tkind\tfile\tsha16\trows\tids\tlate_rows\n", te)
                lines = ""
                for s in range(streams):
                    ids = {c: [1000, 9000, holes.get(c, 0)] for c in COINS} if s == 0 else {}
                    f = f"day={h.strftime('%Y%m%d')}/s{s}/hour={h.strftime('%H')}.parquet"
                    lines += f"s{s}\t{hour_name(h)}\tmain\t{f}\t{sha16_bytes((f + str(holes)).encode())}\t{1000 + s}\t{json.dumps(ids, sort_keys=True)}\t0\n"
                write(man, lines, te, True)
                marks = os.path.join(nt, "recorder", "marks", f"marks_{h.strftime('%Y-%m-%d')}.tsv")
                gl = ""
                for c, n in sorted(holes.items()):
                    for k in range(n):
                        if kind == "R2" and h == fault["hour"] and k == 0:
                            continue          # the planted hole without its mark
                        ns = int((h + dt.timedelta(minutes=10 + k)).replace(tzinfo=dt.timezone.utc).timestamp()) * 10 ** 9
                        gl += f"{ns}\tGAP\ts0\t{c}\t{2000 + 10 * k}\t{2003 + 10 * k}\t3\tseen at the hour's merge\n"
                if gl or not os.path.isfile(marks):
                    write(marks, gl, te, True)
                write(os.path.join(dayf, f"SEALED_{hour_name(h)}.ok"), body, te)
            N.at(te, seal_it)
        if wrapped:
            beat("seal", "end", te, 0, hb.stamp(ts))

    # --- paper ---
    study = os.path.join(nt, "paper", "study")
    pst = st.get("paper", {})
    fresh, gap_lim = float(pst.get("fresh_minutes", 90)), float(pst.get("venue_gap_pct", 1.0))
    tried = {"run": "run_001", "cmd_sha": "0123456789abcdef"}
    led_state = {"started": False}

    def paper_lines(h, te):
        import paper
        if not led_state["started"]:
            if not paper.read_ledger(study):       # a ledger names its try once: a second night continues it (Part 8)
                paper.append(study, {"type": "start", "at": iso_hour(h), **tried})
            led_state["started"] = True
        if kind == "R4" and h == fault["hour"]:
            return                     # the feed had not reached the hour: nothing to decide, no tick (never decided late)
        cases = []
        for c in COINS:
            if rnd.random() < 0.04:
                cases.append((c, rnd.uniform(5, 55), rnd.uniform(0, 0.3)))
        if rnd.random() < 0.08:
            cases.append((rnd.choice(COINS), rnd.uniform(100, 150), rnd.uniform(0, 0.3)))
        if rnd.random() < 0.05:
            cases.append((rnd.choice(COINS), rnd.uniform(5, 55), rnd.uniform(1.2, 3.0)))
        if kind == "R5" and h == fault["hour"]:
            cases.append(("SOL", 130.0, 0.1))
        if kind == "R6" and h == fault["hour"]:
            cases.append(("ETH", 20.0, 0.1))
        seen = set()
        for c, age, gap in cases:
            if c in seen:
                continue
            seen.add(c)
            planted = (kind == "R5" and h == fault["hour"] and c == "SOL")
            if (age > fresh or gap > gap_lim) and not planted:
                why = (f"value {age:.0f} minutes old (limit {fresh:.0f})" if age > fresh else
                       f"second exchange {gap:.2f}% away (limit {gap_lim:.2f}%)")
                paper.append(study, {"type": "untrusted", "at": iso_hour(h), "subject": c, "when": iso_hour(h), "reason": why})
            else:
                take = rnd.random() < 0.4
                paper.append(study, {"type": "decide", "at": iso_hour(h), "subject": c, "when": iso_hour(h), **tried,
                                     "take": "yes" if take else "no", "value_age_min": round(age, 1),
                                     "venue_gap_pct": round(gap, 3), "reason": "simulated decision"})
        paper.append(study, {"type": "tick", "at": iso_hour(h)})
        ts_ = te.replace(tzinfo=dt.timezone.utc).timestamp()
        for p in (paper.ledger_path(study), paper.head_path(study), paper.outside_head(study)):
            if os.path.isfile(p):
                os.utime(p, (ts_, ts_))

    gone = (fault["at"], fault.get("until")) if kind == "ledger_gone" else None
    for ts, wrapped, runs in scheduled("paper"):
        h = ts.replace(minute=0, second=0)
        dur = dt.timedelta(minutes=rnd.uniform(1, 4))
        if wrapped:
            beat("paper", "start", ts, rid=hb.stamp(ts))
        if not runs or not config_ok:
            if wrapped:
                beat("paper", "end", ts + M, 127 if not runs else 78, hb.stamp(ts))
            continue
        te = ts + dur
        if gone and ts >= gone[0] and (gone[1] is None or ts < gone[1]):
            if wrapped:              # paper.py refuses a ledger whose lines are gone: exit 1, nothing written
                beat("paper", "end", te, 1, hb.stamp(ts))
            continue
        code = 1 if (kind == "exit_nonzero" and fault.get("job") == "paper" and h == fault["hour"]) else 0
        if hooks.get("paper"):
            def real_step(h=h, te=te, code=code, rid=hb.stamp(ts)):
                got = hooks["paper"](h, te)
                if wrapped:
                    hb.beat(ops, "paper", "end", te, max(code, int(got or 0)), rid)
                    ts_ = te.replace(tzinfo=dt.timezone.utc).timestamp()
                    os.utime(hb.beats_path(ops, "paper"), (ts_, ts_))
            N.at(te, real_step)
            continue
        N.at(te, lambda h=h, te=te: paper_lines(h, te))
        if wrapped:
            beat("paper", "end", te, code, hb.stamp(ts))
    if kind == "R6":
        def edit():
            import paper
            p = paper.ledger_path(study)
            with open(p) as fh:
                lines = fh.read().splitlines()
            for i, ln in enumerate(lines):
                j = json.loads(ln)
                if j.get("type") == "decide" and j.get("when") == iso_hour(fault["hour"]):
                    j["take"] = "no" if j.get("take") == "yes" else "yes"
                    lines[i] = json.dumps(j, sort_keys=True)
                    break
            write(p, "\n".join(lines) + "\n", fault["hour"] + dt.timedelta(minutes=40))
        N.at(fault["hour"] + dt.timedelta(minutes=40), edit)

    if gone:
        kept = {}

        def delete_ledger():
            import paper
            p = paper.ledger_path(study)
            if os.path.isfile(p):
                with open(p, "rb") as fh:
                    kept["bytes"] = fh.read()
                os.remove(p)
        N.at(gone[0], delete_ledger)
        if gone[1] is not None:
            def put_back():
                import paper
                if "bytes" in kept:
                    with open(paper.ledger_path(study), "wb") as fh:
                        fh.write(kept["bytes"])
                    ts_ = gone[1].replace(tzinfo=dt.timezone.utc).timestamp()
                    os.utime(paper.ledger_path(study), (ts_, ts_))
            N.at(gone[1], put_back)

    # --- build (the day before its run) ---
    for ts, wrapped, runs in scheduled("build"):
        d = (ts - dt.timedelta(days=1)).date()
        if kind == "never_started" and fault.get("job") == "build":
            continue
        if wrapped:
            beat("build", "start", ts, rid=hb.stamp(ts))
        if not runs or not config_ok:
            if wrapped:
                beat("build", "end", ts + M, 127 if not runs else 78, hb.stamp(ts))
            continue
        if kind == "hung" and fault.get("job") == "build":
            hung.add("build")
            continue
        te = ts + dt.timedelta(minutes=rnd.uniform(20, 50))

        def build_it(d=d, ts=ts, te=te):
            dayf = os.path.join(nt, "recorder", "sealed", "day=" + d.strftime("%Y%m%d"))
            miss = [f"{k:02d}" for k in range(24)
                    if not os.path.isfile(os.path.join(dayf, f"SEALED_{d.strftime('%Y%m%d')}{k:02d}.ok"))]
            if d < D.date():
                miss = []                # the day before the simulated night: its hours were sealed before the night began
            if kind == "R3":
                body = f"NOT BUILT\t{d}\tmissing part: the funding table\n"
            elif miss:
                body = f"NOT BUILT\t{d}\tmissing sealed hours: {','.join(miss)}\n"
            elif kind == "empty_file" and fault.get("file") == "built":
                body = ""
            else:
                body = f"BUILT\t{d}\tparts 24 of 24 hours\tlists recorder,day_files\n"
            if kind == "no_mark" and fault.get("job") == "build":
                return                   # the build ends 0 and writes no mark
            write(os.path.join(nt, "build", f"BUILT_{d}.ok"), body, te)
        N.at(te, build_it)
        if wrapped:
            beat("build", "end", te, 0, hb.stamp(ts))

    # --- archive ---
    target = os.path.join(nt, str(st.get("archive", {}).get("target", "archive"))) if R["settings"] else None
    for ts, wrapped, runs in scheduled("archive"):
        d = (ts - dt.timedelta(days=1)).date()
        if wrapped:
            beat("archive", "start", ts, rid=hb.stamp(ts))
        if not runs or not config_ok:
            if wrapped:
                beat("archive", "end", ts + M, 127 if not runs else 78, hb.stamp(ts))
            continue
        if kind == "hung" and fault.get("job") == "archive":
            hung.add("archive")
            continue
        te = ts + dt.timedelta(minutes=rnd.uniform(10, 30))
        ok_target = target is not None and os.path.isdir(target)

        def arch(d=d, te=te, ok_target=ok_target):
            if not ok_target:
                write(os.path.join(nt, "logs", "archive.err.log"), f"{hb.stamp(te)} archive target {target} does not exist\n", te, True)
                return
            dayf = os.path.join(nt, "recorder", "sealed", "day=" + d.strftime("%Y%m%d"))
            n = sum(os.path.isfile(os.path.join(dayf, f"SEALED_{d.strftime('%Y%m%d')}{k:02d}.ok")) for k in range(24))
            if d < D.date():
                n = 24                   # the day before the simulated night: sealed before it began
            if kind == "R8":
                n = min(n, 23)
            os.makedirs(target, exist_ok=True)
            dst = os.path.join(target, f"day={d.strftime('%Y%m%d')}")
            fps = []
            for f in sorted(os.listdir(dayf)) if os.path.isdir(dayf) else []:      # the copy, and each file's fingerprint
                with open(os.path.join(dayf, f), "rb") as fh:
                    b = fh.read()
                os.makedirs(dst, exist_ok=True)
                with open(os.path.join(dst, f), "wb") as fh:
                    fh.write(b)
                ts_ = te.replace(tzinfo=dt.timezone.utc).timestamp()
                os.utime(os.path.join(dst, f), (ts_, ts_))
                fps.append(f"{f}\t{sha16_bytes(b)}\n")
            if fps:
                write(os.path.join(dst, "FINGERPRINTS.tsv"), "".join(fps), te)
            if kind == "no_mark" and fault.get("job") == "archive":
                return                   # the archive ends 0 and writes no read-back mark
            write(os.path.join(dst, "READBACK.ok"), f"READBACK\t{d}\tequal {n} of 24\n", te)
        N.at(te, arch)
        code = 0 if ok_target else 1
        if kind == "R10":
            code = 1
        if wrapped:
            beat("archive", "end", te, code, hb.stamp(ts))

    # --- health: every 5 minutes, the disk log too, with seven days of hourly history first ---
    free0 = {"R7": 19.5, "disk": 28.0}.get(kind, rnd.uniform(140, 180)) * GB
    slope = {"disk": -0.55 * GB}.get(kind, -0.25 * GB / 24)        # bytes an hour
    hist_slope = {"disk": -4.6 * GB / 24}.get(kind, -0.25 * GB / 24)
    if kind == "disk_trend":
        free0, slope = fault["free_gb"] * GB, -fault["gb_per_day"] * GB / 24
        hist_slope = slope
    if kind == "disk_fast":
        free0 = fault.get("free_gb", 40) * GB

    def disk_hist():
        rows = "date_utc,free_bytes\n"
        for k in range(7 * 24, 0, -1):
            rows += f"{hb.stamp(D - k * H)},{int(free0 - k * hist_slope + rnd.gauss(0, 0.05 * GB))}\n"
        write(os.path.join(nt, "health", "disk.tsv"), rows, D - H)
    N.at(D - H, disk_hist)
    t = t0
    quiet_until = {}
    while t < t1:
        k = (t - t0) / H
        free = free0 + k * slope + rnd.gauss(0, 0.05 * GB)
        if kind == "disk_fast" and t >= fault["at"]:
            free = max(0.0, free - fault.get("gb_per_hour", 12) * GB * ((t - fault["at"]) / H))
        off = max(-50, min(50, rnd.gauss(0, 15)))
        if kind == "clock" and t >= fault["at"] and (fault.get("until") is None or t < fault["until"]):
            off = fault.get("ms", 600000)
            if fault.get("then_at") is not None and t >= fault["then_at"]:
                off = fault["then_ms"]
        if "hyperliquid" not in quiet_until and rnd.random() < 0.03:
            quiet_until["hyperliquid"] = t + dt.timedelta(minutes=rnd.uniform(1, 4))
        last = {"binance": t - dt.timedelta(seconds=rnd.uniform(1, 20)), "hyperliquid": t - dt.timedelta(seconds=rnd.uniform(1, 30))}
        if "hyperliquid" in quiet_until:
            if t < quiet_until["hyperliquid"]:
                last["hyperliquid"] = t - dt.timedelta(minutes=rnd.uniform(1, 4))
            else:
                del quiet_until["hyperliquid"]
        if kind == "source_silent" and t >= fault["at"]:
            last[fault.get("source", "hyperliquid")] = fault["at"]
        doc = {"utc": hb.stamp(t), "clock_offset_ms": round(off, 1), "disk_free_bytes": int(free),
               "last_message": {s: hb.stamp(v) for s, v in last.items()}}
        N.at(t, lambda doc=doc, t=t: write(os.path.join(nt, "health", "HEALTH_NOW.json"), json.dumps(doc, sort_keys=True) + "\n", t))
        N.at(t, lambda t=t, free=free: write(os.path.join(nt, "health", "disk.tsv"), f"{hb.stamp(t)},{int(free)}\n", t, True))
        t += dt.timedelta(minutes=5)

    if kind == "R9":
        def widen():
            p = os.path.join(ops, "running", "permissions.json")
            with open(p) as fh:
                j = json.load(fh)
            j["agents_may_write"]["scribe"].append("ops/running/*")
            write(p, json.dumps(j, indent=1, sort_keys=True) + "\n", D + dt.timedelta(hours=14))
        N.at(D + dt.timedelta(hours=14), widen)
    if crew_lab is not None:
        crew_events(N, ops, lab, crew_lab, D, t0, t1, seed, fault, beat, R, hooks.get("standin_usd"))
    N.notes = jobs_note
    return N


def crew_events(N, ops, lab, crew_lab, D, t0, t1, seed, fault, beat, R, standin_usd=None):
    """The crew's jobs (book chapter 9): launchd starts each crew schedule at its times; each start runs
    tools/conductor.py between two beats, with stand-ins for the agents. Planted faults (fault["crew"]): "doubles" (a list
    of {job, day, mode during|after}), "asleep" ([from, to]: no start in it, one start per job with missed starts at
    `to`), "unknown" ({state, job, day}: a state planted one second before that start)."""
    import conductor
    rnd = random.Random(seed * 31 + 7)            # its own draws: the Part 8 jobs' noise is unchanged
    cf = (fault or {}).get("crew", {})
    asleep = cf.get("asleep")
    names = sorted(n for n, p in R["jobs"].items() if p.get("Label", "").startswith("com.tradinglab.crew."))
    plan = []
    for job in names:
        p = R["jobs"][job]
        wrapped, runs, why = launch(p, lab, R["pointers"])
        missed = False
        for t in start_times(p, t0, t1):
            ts = t + dt.timedelta(seconds=rnd.randint(0, 60))
            if asleep and asleep[0] <= t < asleep[1]:
                missed = True
                continue
            plan.append((ts, job, "start"))
        if missed and t0 <= asleep[1] < t1:
            plan.append((asleep[1] + dt.timedelta(seconds=rnd.randint(0, 30)), job, "start"))
    for d in cf.get("doubles", []):
        hit = [x for x in plan if x[1] == d["job"] and x[0].strftime("%Y-%m-%d") == d["day"]]
        if hit:
            plan.append((hit[0][0], d["job"], "double_" + d["mode"]))
    unk = cf.get("unknown")

    def plant(state, job, ts):
        def f():
            c = os.path.join(ops, "night", "conductor")
            if state == "stale_lock":
                os.makedirs(os.path.join(c, "locks"), exist_ok=True)
                with open(os.path.join(c, "locks", job + ".lock"), "w") as fh:
                    json.dump({"launch_id": f"{job}@earlier", "utc": hb.stamp(ts - dt.timedelta(hours=3)), "pid": 0}, fh)
            elif state == "empty_list":
                p = os.path.join(ops, "running", "crew.toml")
                t = open(p).read().replace(f'name = "{job}"\n', f'name = "{job}"\nwork_command = ["/usr/bin/true"]\n', 1)
                open(p, "w").write(t)
            elif state == "missing_input":
                p = os.path.join(ops, "morning", "MORNINGS.csv")
                if os.path.isfile(p):
                    os.remove(p)
            elif state == "bad_settings":
                p = os.path.join(ops, "running", "crew.toml")
                t = open(p).read()
                open(p, "w").write(t[: len(t) // 2] + "\n[[crew\n")
            elif state == "clock_behind":
                conductor.write(ops, ts + dt.timedelta(hours=2), job, "-", "-", "note", "a line from a clock two hours ahead")
        N.at(ts - dt.timedelta(seconds=1), f)

    for ts, job, what in sorted(plan):
        if unk and job == unk["job"] and what == "start" and ts.strftime("%Y-%m-%d") == unk["day"]:
            plant(unk["state"], job, ts)
            unk = None
        dur = dt.timedelta(minutes=rnd.uniform(2, 10)) if what == "start" else None
        if what == "double_during":
            ts, dur = ts + dt.timedelta(minutes=1), dt.timedelta(seconds=20)
        elif what == "double_after":
            ts, dur = ts + dt.timedelta(minutes=16), dt.timedelta(seconds=20)
        rid = hb.stamp(ts)
        beat(job, "start", ts, rid=rid)
        box = {}

        def go(job=job, ts=ts, box=box):
            st, h = conductor.begin(ops, crew_lab, job, ts, simulate=standin_usd is None)   # the budget, as real starts
            box["st"], box["h"] = st, h
            if st == "go":
                conductor.work(ops, crew_lab, job, h, simulate=True)
                if standin_usd is not None and h["spec"].get("agent"):
                    standin_cost(crew_lab, job, ts, len(h["items"]), standin_usd)
        N.at(ts, go)

        N.at(ts + dur, lambda job=job, te=ts + dur, box=box, rid=rid: (end_beat(ops, job, te, box, rid, conductor, fault)))


def standin_cost(lab, job, ts, n, usd):
    """A stand-in agent run's cost record, one per item, as a real run's record ends (a cost-state line), dated at its
    start so the conductor's night budget (tools/conductor.py spent_tonight) counts it."""
    d = os.path.join(lab, "ops", "records")
    os.makedirs(d, exist_ok=True)
    for i in range(n):
        p = os.path.join(d, f"standin_{job}_{ts.strftime('%Y%m%dT%H%M%S')}_{i}.jsonl")
        write(p, json.dumps({"type": "cost-state", "totalCostUSD": usd, "job": job, "standin": True}) + "\n", ts)


def end_beat(ops, job, te, box, rid, conductor, fault):
    code = 0
    if box.get("st") == "go":
        code = conductor.finish(ops, job, box["h"], te)
    elif box.get("st") == "stop":
        code = conductor.STOP_EXIT
    f = fault or {}
    if f.get("kind") == "beats_unwritable" and f.get("job") == job and te >= f["at"]:
        return
    hb.beat(ops, job, "end", te, code, rid)


def make(ops, lab, day, seed=0, fault=None, until=None, crew_lab=None):
    """Write the whole night (to day+1 07:30, or `until`) into ops/night; returns the night (its notes say which jobs
    could not start, and why)."""
    n = night(ops, lab, day, seed, fault, until, crew_lab)
    Materializer(n).advance(until or dt.datetime.strptime(day, "%Y-%m-%d") + dt.timedelta(hours=31, minutes=30))
    return n


def simulate(ops, lab, day, seed=0, fault=None, until=None, stop_watch=None, stop_deadman=None, crew_lab=None, first=None, at=None,
             hooks=None, page=False):
    """A night with its watchers: the jobs' files as they happen, the watcher every 15 minutes and the dead man's switch
    at minutes 7, 22, 37 and 52 (each started up to 90 seconds late, each between its two beats), the morning page at 07:00.
    stop_watch / stop_deadman: the time a checker stops running (a planted fault). Both were running before the night:
    each has a beat a quarter of an hour before it starts (on the first night of consecutive nights only: a later night's
    night before wrote them). first: the first day of consecutive simulated nights (the
    morning page judges every day from it; default this day). at: [(time, fn)], called with the world written up to that
    time (a test's checkpoint). hooks: as night(). page=True writes the morning page file too
    (morning/MORNING_<day after>.md, as tools/morning.py writes it)."""
    import deadman
    import watch
    import morning
    rnd = random.Random(seed * 7919 + 3)
    D = dt.datetime.strptime(day, "%Y-%m-%d")
    end = until or (D + dt.timedelta(hours=31, minutes=30))
    n = night(ops, lab, day, seed, fault, end, crew_lab, hooks)
    mat = Materializer(n)
    if first is None or D <= dt.datetime.strptime(first, "%Y-%m-%d"):     # a later night of a run: the night before
        hb.beat(ops, "watch", "start", D - dt.timedelta(minutes=15), run_id="before")   # already wrote their beats
        hb.beat(ops, "watch", "end", D - dt.timedelta(minutes=14), 0, "before")
        hb.beat(ops, "deadman", "start", D - dt.timedelta(minutes=8), run_id="before")
        hb.beat(ops, "deadman", "end", D - dt.timedelta(minutes=7), 0, "before")
    runs = []
    t = D
    while t < end:
        for who, off in (("watch", 0), ("deadman", 7)):
            runs.append((t + dt.timedelta(minutes=off, seconds=rnd.randint(0, 90)), who))
        t += dt.timedelta(minutes=15)
    d1 = D
    while d1 < end:
        runs.append((d1.replace(hour=7, minute=0) + dt.timedelta(seconds=rnd.randint(0, 60)), "morning"))
        d1 += dt.timedelta(days=1)
    for t, fn in at or []:
        runs.append((t, fn))
    for t, who in sorted(runs, key=lambda x: (x[0], str(x[1]))):
        if t >= end:
            continue
        if callable(who):
            mat.advance(t)
            who()
            continue
        if (who == "watch" and stop_watch and t >= stop_watch) or (who == "deadman" and stop_deadman and t >= stop_deadman):
            continue
        mat.advance(t)
        rid = hb.stamp(t)
        hb.beat(ops, who, "start", t, run_id=rid)
        if who == "watch":
            watch.cycle(ops, t)
        elif who == "deadman":
            deadman.cycle(ops, t)
        else:
            conf = morning.load(os.path.join(ops, "MORNING.toml"))
            J = t.replace(minute=0, second=0)
            Dm = J.replace(hour=0) - dt.timedelta(days=1)
            if Dm >= (dt.datetime.strptime(first, "%Y-%m-%d") if first else D):   # not a day the simulation did not make
                v = morning.judge(ops, conf, Dm, J)
                if page:
                    left = morning.budget_left(ops, conf, Dm.strftime("%Y-%m-%d"), v, asof=J)
                    _, text = morning.page(ops, conf, Dm, J, v, left)
                    write(os.path.join(ops, "morning", f"MORNING_{Dm + dt.timedelta(days=1):%Y-%m-%d}.md"), text, t)
                morning.write_history(ops, Dm.strftime("%Y-%m-%d"), v)
        hb.beat(ops, who, "end", t + dt.timedelta(seconds=20), 0, rid)
    mat.advance(end)
    return n


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] != "make" or "--day" not in a:
        sys.exit(__doc__)
    ops = a[1]
    lab = os.path.dirname(TOOLS)
    prepare(ops, lab)
    fault = json.loads(a[a.index("--fault") + 1]) if "--fault" in a else None
    for k in ("hour", "from_hour", "at", "from", "until", "then_at"):
        if fault and k in fault:
            fault[k] = dt.datetime.strptime(fault[k], "%Y-%m-%dT%H:%M")
    until = dt.datetime.strptime(a[a.index("--until") + 1], "%Y-%m-%dT%H:%M") if "--until" in a else None
    n = make(ops, lab, a[a.index("--day") + 1], int(a[a.index("--seed") + 1]) if "--seed" in a else 0, fault, until)
    for j, why in sorted(n.notes.items()):
        print(f"{j}: did not start: {why}")
    print(f"night written in {os.path.join(ops, 'night')}")


if __name__ == "__main__":
    main()
