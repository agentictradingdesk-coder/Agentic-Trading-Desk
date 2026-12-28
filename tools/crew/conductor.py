#!/usr/bin/env python3
"""The conductor: starts the crew's scheduled work by the clock, once per slot, and stops on any state it does not know.

usage: python3 tools/conductor.py run <job> --ops <ops> [--lab <lab>] [--now YYYY-MM-DDTHH:MM:SSZ] [--simulate]
       python3 tools/conductor.py status --ops <ops>                 the last line of every job
       python3 tools/conductor.py install-lines --ops <ops>          the owner's launchctl lines (printed, never run)
why: book chapter 9; Google SRE,
     "Distributed Periodic Scheduling with Cron" (skip rather than launch twice; record the launch before it runs; name
     each launch by its scheduled time) and "Automation at Google" (an empty list read as everything; halt on states the
     automation cannot handle); launchd.plist(5) (calendar starts missed in sleep run once on wake, coalesced).
launchd starts one run of a crew job at each time its file in <ops>/running/schedule names (com.tradinglab.crew.<job>.plist,
heartbeat.py around this program). This program decides what that start does:
  1. reads <ops>/running/crew.toml, the job's schedule and <ops>/LIMITS.toml; one that cannot be read: STOP;
  2. a clock behind the last line of the conductor's ledger: STOP;
  3. the slot is the latest time the schedule names at or before now; the launch id is <job>@<slot>. An id already
     launched is REFUSED (a double start), and so is a start while the job's lock is held by a run younger than its
     max_minutes; a lock older than that is a stale lock: STOP (the owner looks at what died). While <ops>/HALT is there
     (the big button, book chapter 23) every start is HELD: a line, and no ticket, because whoever pressed it knows;
  4. an input the job needs that is missing (crew.toml needs): STOP;
  5. the work list, from the job's list program (tools/crew_lists.py <kind>): no header line means the list could not be
     made: STOP. 0 items means nothing to do: the run is written, and nothing is changed;
  6. an agent job in real mode needs the owner's nightly agent budget (LIMITS.toml [agents] night_budget_usd): while it
     reads "owner to set", or the night's spend so far, plus the caps of tonight's agent runs launched and not done,
     plus this run's caps would pass it, the start is HELD, and a ticket says so. The check and the launch line are made
     under one lock (night/conductor/budget.lock), so two starts at the same moment cannot both pass on the same spend.
     Each agent run is capped by team.toml [usage] max_budget_usd through tools/start_agent.sh;
  7. otherwise: the lock, a 'launch' line (before anything runs, with how many scheduled slots this one run covers), the
     items one by one, a 'done' line, the lock removed.
Every STOP opens an alert (A13, a page) in the alert ledger; every HELD for its budget a ticket (A14); the job's next clean start clears
them. The ledger is <ops>/night/conductor/LAUNCHES.tsv: utc, job, slot, launch id, event, detail. --simulate replaces
every launch with a stand-in that writes what the job's real run would leave and calls no model (book tests only).
Exit 0 for a run, a refusal, a hold and nothing to do; 3 for a STOP.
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
import contextlib
import datetime as dt
import fcntl
import glob
import json
import os
import plistlib
import subprocess
import sys
import tomllib

TOOLS = os.path.dirname(_TOOLFILE)
sys.path.insert(0, TOOLS)
import alerts  # noqa: E402
import crew_lists  # noqa: E402
import heartbeat as hb  # noqa: E402

STOP_EXIT = 3
LATE_MINUTES = 5          # a start this long after its slot is a catch-up: launchd starts on time within seconds
COLS = ["utc", "job", "slot", "launch_id", "event", "detail"]


def cdir(ops):
    return os.path.join(ops, "night", "conductor")


def ledger(ops):
    p = os.path.join(cdir(ops), "LAUNCHES.tsv")
    if not os.path.isfile(p):
        return []
    with open(p) as fh:
        return [dict(zip(COLS, ln.rstrip("\n").split("\t"))) for ln in fh if ln.strip() and not ln.startswith("utc\t")]


def write(ops, now, job, slot, lid, event, detail=""):
    p = os.path.join(cdir(ops), "LAUNCHES.tsv")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    new = not os.path.isfile(p)
    with open(p, "a") as fh:
        if new:
            fh.write("\t".join(COLS) + "\n")
        fh.write("\t".join([hb.stamp(now), job, slot, lid, event, " ".join(str(detail).split())]) + "\n")


def plist_path(ops, job):
    return os.path.join(ops, "running", "schedule", f"com.tradinglab.crew.{job}.plist")


def crew_jobs(ops):
    """The crew's job names, from crew.toml (empty when the ops folder has no crew)."""
    p = os.path.join(ops, "running", "crew.toml")
    if not os.path.isfile(p):
        return []
    try:
        with open(p, "rb") as fh:
            return [j["name"] for j in tomllib.load(fh).get("crew", [])]
    except (OSError, tomllib.TOMLDecodeError, KeyError):
        return []


LOCAL_CLOCK = False      # True on a real start (no --now): launchd reads the schedule's hours as the Mac's local time


def start_times(pl, t0, t1):
    import night_world
    return night_world.start_times(pl, t0, t1, local=LOCAL_CLOCK)


def settings(ops, job):
    """(crew.toml's entry for the job, the job's schedule, the limits) or raises ValueError with what cannot be read."""
    try:
        with open(os.path.join(ops, "running", "crew.toml"), "rb") as fh:
            crew = tomllib.load(fh)
    except (OSError, tomllib.TOMLDecodeError) as e:
        raise ValueError(f"crew.toml cannot be read: {e}")
    spec = next((j for j in crew.get("crew", []) if j.get("name") == job), None)
    if spec is None or "work" not in spec or "max_minutes" not in spec:
        raise ValueError(f"crew.toml has no complete entry for {job}")
    try:
        with open(plist_path(ops, job), "rb") as fh:
            pl = plistlib.load(fh)
    except (OSError, plistlib.InvalidFileException, ValueError) as e:
        raise ValueError(f"the schedule of {job} cannot be read: {e}")
    try:
        with open(os.path.join(ops, "LIMITS.toml"), "rb") as fh:
            lim = tomllib.load(fh)
    except (OSError, tomllib.TOMLDecodeError) as e:
        raise ValueError(f"LIMITS.toml cannot be read: {e}")
    return crew.get("conductor", {}), spec, pl, lim


def night_budget(lim):
    v = lim.get("agents", {}).get("night_budget_usd")
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 else None


def run_cap(lab):
    try:
        import team
        v = float(team.load(lab).get("usage", {}).get("max_budget_usd", 0))
        return v if v > 0 else None
    except Exception:
        return None


@contextlib.contextmanager
def budget_lock(ops):
    """Held from the budget check to the launch line: a second agent start waits, then sees the first one's launch."""
    p = os.path.join(cdir(ops), "budget.lock")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def not_done(ops, since):
    """[(launch id, items)] of the agent runs launched since `since` with no 'done' line yet: each may still spend its whole
    cap per item, which its records may not show (the owner's budget of 3 Dec 2026 20:24Z; test OC1b)."""
    try:
        with open(os.path.join(ops, "running", "crew.toml"), "rb") as fh:
            agents = {j.get("name") for j in tomllib.load(fh).get("crew", []) if j.get("agent")}
    except (OSError, tomllib.TOMLDecodeError):
        agents = None                       # unreadable: every launch counts as an agent's (holds more, never less)
    rows = ledger(ops)
    done = {r["launch_id"] for r in rows if r["event"] == "done"}
    out = []
    for r in rows:
        if r["event"] == "launch" and r["launch_id"] not in done and (agents is None or r["job"] in agents):
            try:
                if hb.parse(r["utc"]) < since:
                    continue
                n = int(r["detail"].split()[0])
            except (ValueError, IndexError):
                n = 1
            out.append((r["launch_id"], n))
    return out


def spent_tonight(lab, since):
    """Dollars the crew's kept records report since `since` (each record's last cost-state)."""
    total = 0.0
    for f in glob.glob(os.path.join(lab, "work", "*", "records", "*.jsonl")) + glob.glob(os.path.join(lab, "ops", "records", "*.jsonl")):
        if os.path.getmtime(f) < since.replace(tzinfo=dt.timezone.utc).timestamp():
            continue
        last = 0.0
        for ln in open(f, errors="replace"):
            if '"cost-state"' in ln:
                try:
                    last = float(json.loads(ln).get("totalCostUSD") or 0)
                except ValueError:
                    pass
        total += last
    return total


def work_list(spec, lab, ops, slot):
    """(items or None, why). None: the list could not be made (no header)."""
    cmd = spec.get("work_command")
    if cmd is None:
        text = crew_lists.make(spec["work"], lab, ops, slot)
    else:
        r = subprocess.run([c.replace("$LAB", lab) for c in cmd] + ["--lab", lab, "--ops", ops, "--slot", hb.stamp(slot)],
                           capture_output=True, text=True, timeout=600)
        text = r.stdout
    lines = text.splitlines()
    head = f"# {spec['work']} at {hb.stamp(slot)}: "
    if not lines or not lines[0].startswith(head) or not lines[0].endswith(" items"):
        return None, "the list program printed no header" + (f" ({len(text)} bytes)" if text else " (nothing at all)")
    try:
        n = int(lines[0][len(head):-len(" items")])
    except ValueError:
        return None, f"the list's header has no count ({lines[0][:80]})"
    items = [x for x in lines[1:] if x.strip()]
    if n != len(items):
        return None, f"the header says {n} items and the list holds {len(items)}"
    return items, ""


# ---------- stand-ins for the simulated nights (no model is called) ----------
def standin(job, spec, item, lab, ops, slot):
    """What the job's real run leaves behind, written deterministically from the item and the slot."""
    s = hb.stamp(slot)
    if spec["work"] in ("drafts_waiting", "proposals_waiting", "moves_due", "changes_due"):    # programs that judge (the charter, the forward referee, the ladder):
        return real(job, spec, item, lab, ops, slot)               # never stood in for, they call no model
    if spec["work"] == "autopsies_to_draft":      # Doc's draft stands in as its WHY.md alone: no question to adopt
        run = crew_lists.newest_autopsy(os.path.join(lab, "work", item))
        d = os.path.join(lab, "work", "_drafts", f"{item}-{run}")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "WHY.md"), "w") as fh:
            fh.write(f"- from: autopsy {item} {run}\n- stand-in, {s}: no question drafted\n")
        return 0
    if spec["work"] == "ready_studies":
        p = os.path.join(lab, "work", item, "PROGRESS.md")
        t = open(p).read()
        t = t.replace("- [ ]", "- [x]", 1)
        t = t.rstrip("\n") + f"\n- {s} desk turn (stand-in): one item done\n"
        open(p, "w").write(t)
    elif spec["work"] == "scored_runs":
        study, run = item.split()
        with open(os.path.join(lab, "work", study, "results", run + "_autopsy.md"), "w") as fh:
            fh.write(f"# Autopsy of {run} (stand-in, {s})\n")
    elif spec["work"] == "idea_board":
        p = os.path.join(lab, item)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "a") as fh:
            fh.write(f"- {s} an idea card (stand-in)\n")
    elif spec["work"] == "lessons_to_file":
        p = os.path.join(lab, "lessons", "FILED.tsv")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        have = crew_lists.filed(lab)
        with open(p, "a") as fh:
            for ln in crew_lists.failed_lines(os.path.join(lab, "work", item)):
                i = crew_lists.line_id(item, ln)
                if i not in have:
                    fh.write(f"{i}\t{item}\t{s}\n")
    elif spec["work"] == "morning_report":
        p = os.path.join(lab, "reports", f"MORNING_REPORT_{item}.md")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as fh:
            fh.write(f"# Morning report for the night of {item} (stand-in, {s})\n")
    return 0


def real(job, spec, item, lab, ops, slot):
    """One real start: an agent through tools/start_agent.sh --night, or a program."""
    if spec.get("agent"):
        cmd = [os.path.join(lab, "tools", "start_agent.sh"), spec["agent"]] + ([item] if spec.get("item_is_study") else []) + \
              ["--night", "--max-turns", str(spec.get("max_turns", 40))]
        if spec.get("prompt"):
            cmd += ["--prompt-file", spec["prompt"]]
    else:
        cmd = [sys.executable, os.path.join(lab, spec["program"])] + [x.format(*item.split(), slot=hb.stamp(slot)) for x in spec.get("args", ["{0}"])]
    return subprocess.run(cmd, cwd=lab).returncode


# ---------- one start ----------
class Stop(Exception):
    pass


def begin(ops, lab, job, now, simulate=False):
    """Everything before the work: returns (state, handle). state is 'stop', 'refused', 'held', 'nothing' or 'go'."""
    key_stop, key_held = f"A13:{job}", f"A14:{job}"
    by = f"conductor:{job}"
    now_s = hb.stamp(now)

    def stop(slot, lid, why):
        write(ops, now, job, slot, lid, "stop", why)
        alerts.apply(ops, by, now_s, {key_stop: ("A13", "page", f"the conductor stopped {job}: {why}")})
        return "stop", {"why": why}

    try:
        conf, spec, pl, lim = settings(ops, job)
    except ValueError as e:
        return stop("-", "-", f"unreadable settings: {e}")
    rows = ledger(ops)
    if rows:
        last = max(hb.parse(r["utc"]) for r in rows)
        if now < last:
            return stop("-", "-", f"the clock is behind the last run: now {now_s}, last line {hb.stamp(last)}")
    starts = start_times(pl, now - dt.timedelta(days=8), now + dt.timedelta(seconds=1))
    if not starts:
        return stop("-", "-", "no scheduled time in the last 8 days")
    slot = starts[-1]
    slot_s = hb.stamp(slot)
    lid = f"{job}@{slot_s}"
    mine = [r for r in rows if r["job"] == job]
    if any(r["launch_id"] == lid and r["event"] in ("launch", "nothing", "held") for r in mine):
        write(ops, now, job, slot_s, lid, "refused", "already started for this slot (a double start)")
        return "refused", {}
    if os.path.exists(os.path.join(ops, "HALT")):
        write(ops, now, job, slot_s, lid, "held", "ops/HALT is there: no job of the crew starts until the owner removes it")
        return "held", {}
    lock = os.path.join(cdir(ops), "locks", job + ".lock")
    if os.path.exists(lock):
        try:
            held = json.load(open(lock))
            age = now - hb.parse(held["utc"])
        except (OSError, ValueError, KeyError):
            return stop(slot_s, lid, "a lock that cannot be read")
        if age > dt.timedelta(minutes=int(spec["max_minutes"])):
            return stop(slot_s, lid, f"a stale lock: {held.get('launch_id')} has held it for {int(age.total_seconds() // 60)} minutes (max {spec['max_minutes']})")
        write(ops, now, job, slot_s, lid, "refused", f"the job is running ({held.get('launch_id')})")
        return "refused", {}
    for need in spec.get("needs", []):
        if need == "morning_rows":
            night = crew_lists.morning_report(lab, ops, slot)[0]
            p = os.path.join(ops, "morning", "MORNINGS.csv")
            ok = os.path.isfile(p) and any(ln.startswith(night + ",") for ln in open(p))
            if not ok:
                return stop(slot_s, lid, f"a missing input: the morning page's rows for the night of {night}")
        elif not os.path.exists(os.path.join(lab, need)):
            return stop(slot_s, lid, f"a missing input: {need}")
    items, why = work_list(spec, lab, ops, slot)
    if items is None:
        return stop(slot_s, lid, f"an empty work list: {why}")
    items = items[: int(spec.get("max_items", len(items)) or len(items))]
    launched = [hb.parse(r["slot"]) for r in mine if r["event"] in ("launch", "nothing", "held") and r["slot"] != "-"]
    after = max(launched) if launched else None
    missed = [t for t in starts if (after is None or t > after) and t <= slot]
    if after is None:
        missed = [slot]
    late = now - slot > dt.timedelta(minutes=LATE_MINUTES)       # this slot itself passed while nothing could start
    gone = missed[:-1] + ([slot] if late else [])
    cover = f"covers {len(missed)} scheduled slot(s)" + (f"; {len(gone)} missed ({', '.join(hb.stamp(t) for t in gone)}): one catch-up run for all" if gone else "")
    if not items:
        write(ops, now, job, slot_s, lid, "nothing", f"0 items; {cover}")
        alerts.apply(ops, by, now_s, {})
        return "nothing", {}
    agent = bool(spec.get("agent")) and not simulate
    with (budget_lock(ops) if agent else contextlib.nullcontext()):
        return _launch(ops, lab, job, now, slot_s, lid, lock, items, cover, spec, slot, by, lim, agent)


def _launch(ops, lab, job, now, slot_s, lid, lock, items, cover, spec, slot, by, lim, agent):
    """The budget check (agent jobs in real mode) and the launch: under the budget lock when it is an agent's."""
    now_s, key_held = hb.stamp(now), f"A14:{job}"
    if agent:
        budget, cap = night_budget(lim), run_cap(lab)
        if budget is None:
            write(ops, now, job, slot_s, lid, "held", f"{len(items)} items held: the nightly agent budget is not set (LIMITS.toml [agents] night_budget_usd: owner to set)")
            alerts.apply(ops, by, now_s, {key_held: ("A14", "ticket", f"{job} held: the owner has not set the nightly agent budget")})
            return "held", {}
        night0 = now.replace(hour=12, minute=0, second=0) - (dt.timedelta(days=1) if now.hour < 12 else dt.timedelta(0))
        spent = spent_tonight(lab, night0)
        running = not_done(ops, night0)
        reserved = (cap or 0) * sum(n for _, n in running)
        if cap is None or spent + reserved + cap * len(items) > budget:
            also = f" + {reserved:.2f} held for {len(running)} agent run(s) launched and not done ({', '.join(i for i, _ in running)})" if running else ""
            write(ops, now, job, slot_s, lid, "held", f"{len(items)} items held: spent {spent:.2f} tonight{also} + {len(items)} x cap {cap} would pass the night budget {budget}")
            alerts.apply(ops, by, now_s, {key_held: ("A14", "ticket", f"{job} held: the night's agent budget would be passed")})
            return "held", {}
    os.makedirs(os.path.dirname(lock), exist_ok=True)
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        write(ops, now, job, slot_s, lid, "refused", "the lock was taken by another start at the same moment")
        return "refused", {}
    with os.fdopen(fd, "w") as fh:
        json.dump({"launch_id": lid, "utc": now_s, "pid": os.getpid()}, fh)
    if any(r["job"] == job and r["launch_id"] == lid and r["event"] in ("launch", "nothing", "held") for r in ledger(ops)):
        os.remove(lock)          # a start that read the ledger before another one wrote this slot's launch and finished
        write(ops, now, job, slot_s, lid, "refused", "already started for this slot (seen again under the lock)")
        return "refused", {}
    write(ops, now, job, slot_s, lid, "launch", f"{len(items)} items; {cover}")
    return "go", {"spec": spec, "items": items, "slot": slot, "lid": lid, "lock": lock, "by": by}


def work(ops, lab, job, h, simulate=False):
    codes = []
    for it in h["items"]:
        codes.append((standin if simulate else real)(job, h["spec"], it, lab, ops, h["slot"]))
    h["codes"] = codes
    return h


def finish(ops, job, h, now):
    bad = [c for c in h.get("codes", []) if c != 0]
    write(ops, now, job, hb.stamp(h["slot"]), h["lid"], "done", f"{len(h['items'])} items, {len(bad)} with a non-zero exit")
    try:
        os.remove(h["lock"])
    except OSError:
        pass
    alerts.apply(ops, h["by"], hb.stamp(now), {})
    return 1 if bad else 0


def run(ops, lab, job, now, simulate=False, end=None):
    """One start of a crew job, beginning to end (the CLI's path). Returns (state, exit code)."""
    state, h = begin(ops, lab, job, now, simulate)
    if state != "go":
        return state, (STOP_EXIT if state == "stop" else 0)
    work(ops, lab, job, h, simulate)
    return state, finish(ops, job, h, end or (now if simulate else hb.utc_now()))


def install_lines(ops):
    """The owner's lines: copy each crew schedule into ~/Library/LaunchAgents with $LAB filled in, then bootstrap it."""
    lab = os.path.dirname(os.path.abspath(ops))
    py = sys.executable          # an interpreter that runs this lab (tomllib): the schedules name /usr/bin/python3
    out = [f"mkdir -p {lab}/ops/night/logs"]
    for f in sorted(glob.glob(os.path.join(ops, "running", "schedule", "com.tradinglab.crew.*.plist"))):
        name = os.path.basename(f)
        out.append(f"sed 's#\\$LAB#{lab}#g; s#/usr/bin/python3#{py}#g' {f} > ~/Library/LaunchAgents/{name}")
        out.append(f"launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/{name}")
    return out


def main():
    a = sys.argv[1:]
    if not a or "--ops" not in a:
        sys.exit(__doc__)
    ops = os.path.abspath(a[a.index("--ops") + 1])
    if a[0] == "install-lines":
        print("# The owner runs these once, by hand (the crew never does). To stop: launchctl bootout gui/$(id -u)/<label>")
        print("\n".join(install_lines(ops)))
        return
    if a[0] == "status":
        last = {}
        for r in ledger(ops):
            last[r["job"]] = r
        for j, r in sorted(last.items()):
            print(f"{j:10s} {r['utc']}  {r['event']:8s} {r['launch_id']}  {r['detail']}")
        return
    if a[0] != "run" or len(a) < 2:
        sys.exit(__doc__)
    job = a[1]
    lab = os.path.abspath(a[a.index("--lab") + 1]) if "--lab" in a else os.path.dirname(TOOLS)
    now = hb.parse(a[a.index("--now") + 1]) if "--now" in a else hb.utc_now()
    global LOCAL_CLOCK
    LOCAL_CLOCK = "--now" not in a
    state, code = run(ops, lab, job, now, simulate="--simulate" in a)
    last = [r for r in ledger(ops) if r["job"] == job][-1:]
    for r in last:
        print(f"{r['event'].upper()}  {r['launch_id']}  {r['detail']}")
    sys.exit(code)


if __name__ == "__main__":
    main()
