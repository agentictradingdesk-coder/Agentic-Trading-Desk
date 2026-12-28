#!/usr/bin/env python3
"""The keeper: runs the checks of every step on a clock, repairs what it knows, and sends one case for the rest (lab owner,
TESTLAB seat, 8 Dec 2026).

Each ability has its procedures with a keeper, so the lab runs on its own (Baker's procedures P1-P8 first,
docs/procedures/BAKER_PROCEDURES.md).

A program, no AI. Run every minute from the crew's tick (tools/inbox.py). For each seat with a procedures file
(tools/proc/procedures/<seat>.toml) it runs every procedure whose clock is due:
  each check of the procedure (tools/proc/seats/<seat>.py CHECKS) says ok, or names a failure with its evidence;
  a failure with a fix in the seat's playbook (the [[fix]] rows of the procedures file) gets that fix (the seat module's
    FIXES), at most max_per_day times per failure and day; the next run checks again;
  a failure with no fix, or whose fix ran out, becomes ONE case for the seat (an inbox message with the evidence), at most
    once per failure and day every 6 hours (a check may set its own repeat): the seat investigates it (Baker's P5).
Clocks: every = "minute" (each tick), "hour" (at_minute), "day" or "week" (at, weekday). A minute procedure with
log_every_min writes a check's line only when its result changes or once every that many minutes.
Every check, fix and case is one line in ops/proc/log.tsv; ops/proc/state.json keeps the clocks and counts.

usage: python3 -B tools/proc/proc_keeper.py tick             run what is due (the crew's tick calls this)
       python3 -B tools/proc/proc_keeper.py run <seat> <P>   run one procedure now
       python3 -B tools/proc/proc_keeper.py check <seat> <P> run one procedure's checks only: prints, no fix, no case,
                                                             nothing written
       python3 -B tools/proc/proc_keeper.py status           the last result of every check
       python3 -B tools/proc/proc_keeper.py adopt <seat> <proposal.toml>
              a seat's proposal (P5: failure, action, max_per_day, evidence, drill) becomes a playbook row, only when the
              action is one of the seat's fixes, the seat's drill has a case naming the failure, and the whole drill passes
              on a copy with the row added; writes <proposal>.ADOPTED.txt or prints why not
Test settings (the drill): PROC_NOW (an ISO time), PROC_OPS (state folder), PROC_DEFS (procedures folder), PROC_INBOX
(the inbox program), PROC_PATHS_<SEAT> (a JSON file of the seat's paths).
"""
import datetime
import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(os.path.dirname(HERE))
OPS = os.environ.get("PROC_OPS") or os.path.join(LAB, "ops", "proc")
DEFS = os.environ.get("PROC_DEFS") or os.path.join(HERE, "procedures")
INBOX = os.environ.get("PROC_INBOX") or os.path.join(LAB, "tools", "inbox.py")
CASE_EVERY = 6 * 3600
DRILLS = {"baker": "proc_drill.py", "tidy": "proc_drill_tidy.py"}   # each seat's drill (a case per playbook row)
DRILLS.update({m: "proc_drill_crew.py" for m in ("scribe", "tally", "nitpick", "archie", "doc", "scout", "pixel")})  # 8 Dec


def utcnow():
    t = os.environ.get("PROC_NOW")
    if t:
        return datetime.datetime.fromisoformat(t.replace("Z", "+00:00"))
    return datetime.datetime.now(datetime.timezone.utc)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def seat_module(seat):
    spec = importlib.util.spec_from_file_location(f"proc_seat_{seat}", os.path.join(HERE, "seats", f"{seat}.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load_defs():
    out = []
    for p in sorted(glob.glob(os.path.join(DEFS, "*.toml"))):
        with open(p, "rb") as fh:
            d = tomllib.load(fh)
        d["_file"] = p
        out.append(d)
    return out


def slot_start(proc, t):
    """The start of the procedure's current slot, or None when the procedure has no slot now."""
    if t.hour < proc.get("from_hour", 0) or t.hour > proc.get("to_hour", 23):
        return None
    if proc.get("every") == "week" and t.weekday() != proc.get("weekday", 6):
        return None
    if proc.get("every") == "minute":           # 8 Dec 2026: Tidy's memory alarm (P3), every tick of the crew
        return t.replace(second=0, microsecond=0)
    if proc.get("every") in ("day", "week"):
        hh, mm = (int(x) for x in proc["at"].split(":"))
        s = t.replace(hour=hh, minute=mm, second=0, microsecond=0)
        return s if t >= s else None
    s = t.replace(minute=proc.get("at_minute", 0), second=0, microsecond=0)   # every hour
    return s if t >= s else None


def log(t, seat, proc, item, result, detail):
    os.makedirs(OPS, exist_ok=True)
    p = os.path.join(OPS, "log.tsv")
    new = not os.path.exists(p)
    with open(p, "a", encoding="utf-8") as fh:
        if new:
            fh.write("utc\tseat\tprocedure\titem\tresult\tdetail\n")
        fh.write(f"{iso(t)}\t{seat}\t{proc}\t{item}\t{result}\t{str(detail).replace(chr(9), ' ').replace(chr(10), ' ')[:600]}\n")
    print(f"{iso(t)} {seat} {proc} {item} {result} {str(detail)[:200]}")


def send(seat, subject, text):
    r = subprocess.run([sys.executable, INBOX, "send", "keeper", seat, subject, "--text", text], cwd=LAB,
                       capture_output=True, text=True, timeout=60)
    return r.returncode == 0


def run_proc(d, proc, st, t, mod, dry=False):
    seat = d["seat"]
    quiet = proc.get("log_every_min")          # a minute procedure: a check's line only when its result changes, or
                                               # once every this many minutes (else 1440 lines a day); cases unchanged

    def note(cid, result, detail):
        if quiet:
            k, prev = f"{seat}/{proc['id']}/{cid}", st.setdefault("logged", {}).get(f"{seat}/{proc['id']}/{cid}")
            if prev and prev[0] == result and (t - datetime.datetime.fromisoformat(prev[1].replace("Z", "+00:00"))
                                                 ).total_seconds() < quiet * 60:
                return
            st["logged"][k] = [result, iso(t)]
        log(t, seat, proc["id"], cid, result, detail)

    ctx = mod.context(t)
    day = ctx.get("D", t.strftime("%Y%m%d"))
    fixes = {f["failure"]: f for f in d.get("fix", [])}
    all_ok = True
    for cid in proc["checks"]:
        try:
            r = mod.CHECKS[cid](ctx)
        except Exception as e:                         # a broken check is a case, never a stop
            r = {"ok": False, "failure": "CHECK_BROKE", "evidence": f"{cid}: {type(e).__name__}: {e}"}
        if dry:
            print(f"{iso(t)} {seat} {proc['id']} {cid} {'not yet' if r.get('skip') else 'ok' if r.get('ok') else r['failure']} "
                  f"{str(r.get('evidence', ''))[:200]}")
            all_ok = all_ok and bool(r.get("ok"))
            continue
        if r.get("skip"):
            note(cid, "not yet", r.get("evidence", ""))
            all_ok = False
            continue
        if r["ok"]:
            note(cid, "ok", r.get("evidence", ""))
            continue
        all_ok = False
        f = r["failure"]
        note(cid, f, r.get("evidence", ""))
        fx = fixes.get(f)
        key = f"{seat}|{f}|{day}"
        n = st.setdefault("fixes", {}).get(key, 0)
        if fx and n < fx.get("max_per_day", 2):
            try:
                done, ev = mod.FIXES[fx["action"]](ctx, f)
            except Exception as e:
                done, ev = False, f"{type(e).__name__}: {e}"
            st["fixes"][key] = n + 1
            log(t, seat, proc["id"], cid, f"FIX {fx['action']} {'done' if done else 'not done'} ({n + 1} of "
                f"{fx.get('max_per_day', 2)})", ev)
            if done:
                continue
        ck = st.setdefault("cases", {}).get(key)
        # a check may set its own repeat (8 Dec 2026: the memory alarm, at most once an hour while it lasts)
        if ck and (t - datetime.datetime.fromisoformat(ck.replace("Z", "+00:00"))).total_seconds() < r.get("repeat_s", CASE_EVERY):
            continue
        why = ("no fix known for it" if not fx else f"its fix ({fx['action']}) ran {st['fixes'].get(key, 0)} times today "
               "and it is still failing")
        # a check may name who takes the case (8 Dec 2026, Tidy's procedures: a stuck Tidy run goes to maestro, a drive
        # about to fill straight to the owner, DISK lesson L39); else the seat itself
        to = r.get("to") or seat
        doc = getattr(mod, "DOC", f"docs/procedures/{seat.upper()}_PROCEDURES.md")
        inv = getattr(mod, "INVESTIGATE", "P5")
        text = (f"Procedure {proc['id']} ({proc['name']}) of {seat}, check {cid}, day {day}: {f}; {why}.\n\nEvidence: "
                f"{r.get('evidence', '')}\n\n" + (r.get("ask") or
                f"Investigate it ({seat}'s procedure {inv} in {doc}): read "
                "every log, write the cause with its file and line, try a fix in a copy, and write a proposal with a drill case "
                f"in ops/{seat}/proposals/{f}.toml.") + " Log of every check: ops/proc/log.tsv.")
        if send(to, f"investigate: {f} (day {day})" if to == seat else f"{seat}: {f} (day {day})", text):
            st["cases"][key] = iso(t)
            log(t, seat, proc["id"], cid, "CASE sent", f"to {to}: {f}")
    return all_ok


def save(st):
    os.makedirs(OPS, exist_ok=True)
    p = os.path.join(OPS, "state.json")
    with open(p + ".tmp", "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=1)
    os.replace(p + ".tmp", p)


def load_state():
    p = os.path.join(OPS, "state.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def tick(only=None):
    t = utcnow()
    st = load_state()
    for d in load_defs():
        seat = d["seat"]
        if only and seat != only[0]:
            continue
        mod = seat_module(seat)
        for proc in d.get("procedure", []):
            key = f"{seat}/{proc['id']}"
            if only:
                if proc["id"] != only[1]:
                    continue
            else:
                s = slot_start(proc, t)
                if s is None:
                    continue
                last = st.setdefault("last", {}).get(key)
                if last and datetime.datetime.fromisoformat(last.replace("Z", "+00:00")) >= s:
                    continue
                if proc.get("until_pass") and st.setdefault("passed", {}).get(key) == mod.context(t).get("D"):
                    continue
            st.setdefault("last", {})[key] = iso(t)
            ok = run_proc(d, proc, st, t, mod)
            if ok and proc.get("until_pass"):
                st.setdefault("passed", {})[key] = mod.context(t).get("D")
            save(st)
    save(st)
    return 0


def adopt(seat, prop):
    t = utcnow()
    try:
        with open(prop, "rb") as fh:
            p = tomllib.load(fh)
    except (OSError, tomllib.TOMLDecodeError) as e:
        print(f"REFUSED: {prop} cannot be read: {e}")
        return 3
    miss = [k for k in ("failure", "action", "max_per_day", "evidence", "drill") if not p.get(k)]
    if miss:
        print(f"REFUSED: the proposal lacks {', '.join(miss)}")
        return 3
    mod = seat_module(seat)
    if p["action"] not in mod.FIXES:
        print(f"REFUSED: {p['action']} is not one of {seat}'s fixes ({', '.join(sorted(mod.FIXES))}); a new fix is new code: "
              "a tool request (docs/procedures/EVERY_SEAT.md G2)")
        return 3
    deff = os.path.join(DEFS, f"{seat}.toml")
    with open(deff, "rb") as fh:
        d = tomllib.load(fh)
    if any(f["failure"] == p["failure"] for f in d.get("fix", [])):
        print(f"REFUSED: {p['failure']} already has a playbook row in {deff}")
        return 3
    drill = os.path.join(HERE, DRILLS.get(seat, f"proc_drill_{seat}.py"))
    if not os.path.exists(drill) or p["failure"] not in open(drill, encoding="utf-8").read():
        print(f"REFUSED: no case in {drill} names {p['failure']}: the lab owner writes the drill case first (the "
              "proposal's drill text)")
        return 3
    row = (f"\n# adopted {iso(t)} from {prop}: {' '.join(str(p['evidence']).split())[:300]}\n[[fix]]\n"
           f"failure = {json.dumps(p['failure'])}\naction = {json.dumps(p['action'])}\nmax_per_day = {int(p['max_per_day'])}\n")
    tmp = tempfile.mkdtemp(prefix="proc_adopt_")
    try:
        shutil.copytree(HERE, os.path.join(tmp, "proc"), ignore=shutil.ignore_patterns("__pycache__"))
        with open(os.path.join(tmp, "proc", "procedures", f"{seat}.toml"), "a", encoding="utf-8") as fh:
            fh.write(row)
        r = subprocess.run([sys.executable, "-B", drill], capture_output=True,
                           text=True, timeout=900, env=dict({k: v for k, v in os.environ.items() if not k.startswith("PROC_") or k == "PROC_LAB"},
                                                            PROC_SRC=os.path.join(tmp, "proc"), PROC_DRILL_NO_PROOF="1",
                                                            PROC_DRILL_INNER="1"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode:
        fails = [x for x in r.stdout.splitlines() if x.startswith("FAIL")] or [r.stderr[-300:]]
        print("REFUSED: the drill fails with the row added:\n  " + "\n  ".join(fails[:10]))
        return 3
    shutil.copy2(deff, f"{deff}.pre_PROC_{t:%Y%m%dT%H%M%SZ}_adopt")
    with open(deff, "a", encoding="utf-8") as fh:
        fh.write(row)
    last = [x for x in r.stdout.splitlines() if " checks pass" in x]
    with open(f"{prop}.ADOPTED.txt", "w", encoding="utf-8") as fh:
        fh.write(f"adopted {iso(t)} into {deff}; drill: {(last or ['?'])[0].strip()}\n")
    log(t, seat, "adopt", p["failure"], "ADOPTED", f"{p['action']} max {p['max_per_day']} from {prop}")
    print(f"ADOPTED: {p['failure']} -> {p['action']} (max {p['max_per_day']} a day) in {deff}")
    return 0


def status():
    p = os.path.join(OPS, "log.tsv")
    if not os.path.exists(p):
        print("no runs yet")
        return 0
    last = {}
    for line in open(p, encoding="utf-8").read().splitlines()[1:]:
        x = line.split("\t")
        if len(x) >= 6 and not x[4].startswith(("FIX", "CASE")):
            last[(x[1], x[2], x[3])] = x
    for k in sorted(last):
        x = last[k]
        print(f"{x[1]:8} {x[2]:3} {x[3]:4} {x[4]:22} {x[0]}  {x[5][:110]}")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["tick"]:
        sys.exit(tick())
    if a[:1] == ["run"] and len(a) == 3:
        sys.exit(tick((a[1], a[2])))
    if a[:1] == ["check"] and len(a) == 3:
        for d in load_defs():
            for proc in d.get("procedure", []):
                if d["seat"] == a[1] and proc["id"] == a[2]:
                    run_proc(d, proc, {}, utcnow(), seat_module(a[1]), dry=True)
        sys.exit(0)
    if a[:1] == ["adopt"] and len(a) == 3:
        sys.exit(adopt(a[1], a[2]))
    if a[:1] == ["status"]:
        sys.exit(status())
    print(__doc__)
    sys.exit(2)
