#!/usr/bin/env python3
"""The test lab's flow guard (TESTLAB seat, 8 Dec 2026). Run by the crew's own one-minute tick (tools/inbox.py), so it
works whether or not any Claude session is awake.

No seat or tool may get stuck: every case has a way forward, also while nobody is awake.

Each minute it looks at every test-lab tool and every builder and tester, and acts (each kind of stuck and its answer is in
testlab/FLOW.md):
  S1 a run that hangs                -> tools/run_watchdog.py stops and restarts it (not here)
  S2 a member's run ended with its step still open, no mail waiting -> the member is told again (at most every 20 min)
  S3 a member's runs fail at start (HANDBACK "start_agent: ...") twice in 30 min -> the lab owner, with the reason
  S4 a tool blocked on a question or a keeper fault for over 20 min -> the lab owner
  S5 the same step checked 8 times or more without a tick, or a member told 3 times with no move -> the lab owner
The lab owner is the TESTLAB seat when it is awake; when no one answers a case within 20 minutes, the night lab owner run
(crew member "labowner", .claude/agents/labowner.md) is started with the case, and it rules under PROCEDURE_TOOL_V1.md.
  S6 a step that waits for the owner (Y1, his yes before real days) -> when ASK.md holds his yes in the form "Owner's yes
     for this tool (thread message cmsg_..., the owner, <when>...): \"<his words>\"", the guard applies it (k _yes) itself;
     otherwise the lab owner, who applies the yes the owner already gave elsewhere in the ask or asks him once
  S7 a background helper of the lab is not running (the door: reviews and fresh-agent trials; the real-test runner; the
     release of a tool whose steps all passed) -> started again, detached, logged
The night lab owner writes a ruling draft in testlab/rulings/drafts/<tool>__<STEP or NONE>__<anything>.md; this guard applies
it with testlab/k _rule (the guard runs outside any member's sandbox) and moves it to drafts/applied/.
A tool HELD by the owner is left alone.
  S10 a seat asks for a new tool (docs/procedures/EVERY_SEAT.md G2: ops/<seat>/requests/<tool>/REQUEST.md) -> the lab owner,
     until FILED.txt (the tool's name in the lab) or REFUSED.txt (why) is written beside the request
  S12 a locked test that a ruling changes -> the lab owner (the TESTLAB seat, or the night lab owner)
     writes one line in testlab/rulings/drafts/reopen_pending.tsv: <tool> TAB <locked test file> TAB <ruling>; when the tool
     stands at T2 with that file locked, this guard runs k _reopen once (logged in reopen_done.tsv), so nobody waits for a seat
  S15 a tool parked with k waituntil <UTC>: no case; at that time its block is cleared and its member woken
  S16 a lab program (testlab/keeper/*.py) changed without the install gate (testlab/keeper/lab_install.py, INSTALLS.tsv)
     -> written to testlab/keeper/LIVE_EDITS.tsv and a lab owner case until it is put back or installed through the gate
     (TESTLAB's own keeper)
  S14 a crew member's message waits over 15 min with no run of that member (held, failed, not started) -> the lab owner,
     with the ledger's last line on the member
  S11 a seat proposes a playbook fix (ops/<seat>/proposals/<FAILURE>.toml, Baker's P5) -> the lab owner, until
     tools/proc/proc_keeper.py adopt writes <proposal>.ADOPTED.txt, or the lab owner writes <proposal>.REFUSED.txt

usage: python3 -B testlab/keeper/flow_guard.py [--dry]       prints what it would do; --dry sends nothing
       python3 -B testlab/keeper/flow_guard.py take <words>  the TESTLAB seat takes the open cases matching the words: no night
                                                             lab owner is started on them for 60 minutes
Writes ops/flow_guard/state.json (what was sent when) and one line per action in ops/flow_guard/guard.tsv.
"""
import datetime
import glob
import importlib.util
import json
import os
import re
import subprocess
import sys
import time

KDIR = os.path.dirname(os.path.abspath(__file__))
TL = os.path.dirname(KDIR)
LAB = os.path.dirname(TL)
STATE = os.path.join(LAB, "ops", "flow_guard", "state.json")
INBOX = os.path.join(LAB, "tools", "inbox.py")
NUDGE_EVERY = 20 * 60
IDLE_BEFORE_NUDGE = 8 * 60
OWNER_AFTER = 20 * 60
LOOP_CHECKS = 8
LOOP_NUDGES = 3

NUDGE_TEXT = ("Your run ended with a step still open. Run testlab/k tools, then for each tool whose step is yours: testlab/k take "
              "<tool>, testlab/k status, do the step, testlab/k check. If you cannot: testlab/k blocked \"<reason>\" (a fault "
              "of the keeper itself: testlab/k blocked \"keeper: <what>\") and go on with your next tool. The team keeps moving.")


def keeper():
    spec = importlib.util.spec_from_file_location("keeper_for_guard", os.path.join(KDIR, "keeper.py"))
    k = importlib.util.module_from_spec(spec)
    saved = sys.argv
    sys.argv = ["k"]
    try:
        spec.loader.exec_module(k)
    finally:
        sys.argv = saved
    return k


def utcnow():
    return datetime.datetime.now(datetime.timezone.utc)


RUN_WAIT_MAX_S = 7200
RUN_REQUESTS = ("t3_run_request", "real_run_request", "v1_run_request")


def run_wait_age(h, now_ts):
    """Seconds since the oldest run request in the tool's .keeper (the step then waits for the keeper's own run outside
    the member's session: no reminder to the member, no "checked N times" case); None when there is none."""
    ages = [now_ts - os.path.getmtime(p) for p in (os.path.join(h, ".keeper", f) for f in RUN_REQUESTS) if os.path.exists(p)]
    return max(ages) if ages else None


def secs_since(iso, now):
    try:
        return (now - datetime.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))).total_seconds()
    except ValueError:
        return 1e9


def ledger(now):
    p = os.path.join(LAB, "ops", "inbox", "LEDGER.tsv")
    rows = []
    with open(p, encoding="utf-8") as fh:
        for line in fh.readlines()[-3000:]:
            x = line.rstrip("\n").split("\t")
            if len(x) >= 4:
                rows.append({"time": x[0], "event": x[1], "member": x[2], "task": x[3], "rest": "\t".join(x[4:])})
    return rows


def waiting(member):
    d = os.path.join(LAB, "ops", "inbox", member)
    return len(glob.glob(os.path.join(d, "*.md"))) if os.path.isdir(d) else 0


def running(member, rows):
    ended = {r["task"] for r in rows if r["event"] in ("done", "failed", "away")}
    return any(r["event"] == "start" and r["member"] == member and r["task"] not in ended for r in rows[-400:])


def last_event(member, rows):
    for r in reversed(rows):
        if r["member"] == member and r["event"] in ("start", "done", "failed", "away"):
            return r
    return None


def send(to, subject, text, dry):
    if dry:
        print(f"WOULD SEND to {to}: {subject}")
        return True
    r = subprocess.run([sys.executable, INBOX, "send", "keeper", to, subject, "--text", text], cwd=LAB, capture_output=True,
                       text=True, timeout=60)
    return r.returncode == 0


def log(now, member, what, dry):
    print(f"GUARD {member}: {what}")
    if not dry:
        with open(os.path.join(LAB, "ops", "flow_guard", "guard.tsv"), "a", encoding="utf-8") as fh:
            fh.write(f"{now:%Y-%m-%dT%H:%M:%SZ}\t{member}\t{what}\n")


def owner_case(st, key, text, now, dry):
    """Hand a case to the lab owner: written to testlab/LABOWNER_CASES.md (the TESTLAB seat's watch reads it); if the case
    is still open OWNER_AFTER later, the night lab owner run is started with it."""
    cases = st.setdefault("cases", {})
    c = cases.get(key)
    if c is None:
        cases[key] = {"opened": f"{now:%Y-%m-%dT%H:%M:%SZ}", "text": text, "labowner_sent": None}
        if not dry:
            with open(os.path.join(TL, "LABOWNER_CASES.md"), "a", encoding="utf-8") as fh:
                fh.write(f"\n## {now:%Y-%m-%dT%H:%M:%SZ} {key}\n{text}\n")
        log(now, "labowner", f"case opened: {key}", dry)
        return
    if c.get("taken") and secs_since(c["taken"], now) < 3600:
        return                                         # the TESTLAB seat is on it
    if c["labowner_sent"] is None and secs_since(c["opened"], now) > OWNER_AFTER:
        body = (f"A case for the lab owner, open since {c['opened']} with no answer: {key}\n\n{c['text']}\n\n"
                "Rule it under testlab/PROCEDURE_TOOL_V1.md and your card (.claude/agents/labowner.md).")
        if send("labowner", f"lab owner case: {key}", body, dry):
            c["labowner_sent"] = f"{now:%Y-%m-%dT%H:%M:%SZ}"
            log(now, "labowner", f"night lab owner started on {key}", dry)


PY = os.path.join(TL, ".venv", "bin", "python")
ENV = dict(os.environ, ARROW_DEFAULT_MEMORY_POOL="system")


def alive(pattern):
    """A Python process whose command holds the pattern. 8 Dec 2026 11:42Z (lesson L-048): a bare pgrep -f also matched a
    shell whose command text named the helper, so the guard thought the door was running and did not start it."""
    def table(field):
        out = subprocess.run(["ps", "-axo", f"pid=,{field}="], capture_output=True, text=True).stdout
        return dict(line.strip().split(None, 1) for line in out.splitlines() if len(line.strip().split(None, 1)) == 2)
    comm, args = table("comm"), table("args")
    if not args:                                       # ps blind here: the old way, never "nothing runs" by default
        return subprocess.run(["pgrep", "-f", "[Pp]ython.*" + re.escape(pattern)], capture_output=True).returncode == 0
    return any(pattern in a and "python" in os.path.basename(comm.get(pid, "")).lower() for pid, a in args.items())


def run_nice(n):
    """The nice value for tool n's outside runs: RUN_NICE, or the number a kept lab owner ruling of the tool gives on a line
    "outside run nice: <0 to 15>" (two numbers: the gentler one). Anything else, or a ruling that cannot be read: RUN_NICE."""
    try:
        said = [int(x) for x in keeper().ruled_lines(os.path.join(TL, "tools", n), "outside run nice") if x.isdigit()]
    except (OSError, AttributeError, ValueError):
        return RUN_NICE
    said = [x for x in said if x <= RUN_NICE]
    return max(said) if said else RUN_NICE


def spawn(cmd, logname, now, what, dry, nice=0):
    """Start a lab helper detached from the tick (its own session), output appended to its log. nice > 0: the helper and
    everything it starts run at that lower priority (the outside test runners, 10 Dec 2026)."""
    log(now, "helper", what, dry)
    if dry:
        return
    try:                                               # a helper that cannot start never stops the guard (drill, 8 Dec 07:48Z)
        with open(os.path.join(LAB, "ops", logname), "a", encoding="utf-8") as fh:
            subprocess.Popen(cmd, cwd=LAB, env=ENV, stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                             start_new_session=True, preexec_fn=(lambda: os.nice(nice)) if nice else None)
    except OSError as e:
        log(now, "helper", f"could not start ({e}); the lab owner case follows", dry)


def runner_args():
    out = subprocess.run(["ps", "-axo", "args="], capture_output=True, text=True).stdout
    return [a.rstrip() for a in out.splitlines() if "python" in a.lower() and os.path.join(KDIR, "t3_runner.py") in a]


REAL_SLOTS = 4                                         # real-day runners at once (a V1 judge measured 140 MB, 8 Dec 16:48Z)
# 10 Dec 2026 14:2xZ (lab owner; the live recorder dropped 499 links in the 13-14Z hour at load 24 on 15 cores, while 3 real-day
# fills of 6-10 GB each, 3 T3 runs and planted faults ran at once, two of them the same test twice): the outside runners
# (real-day and T3) are heavy now. At most HEAVY_SLOTS of them at once, real-day and T3 counted together; none starts while
# the 1-minute load is at or above LOAD_MAX (one per core); each runs at nice RUN_NICE so the recorder and the live layer
# come first.
# 10 Dec 2026 14:5xZ (lab owner): the drops were the Wi-Fi link, not the load (the recorder's connections run in their own
# processes at nice -20; drops rose while the load fell; the owner moved the Mac to the cable): the load hold is lifted on the
# owner's word ("run all you can"). What stays: HEAVY_SLOTS outside runners at once, one per tool, nice 15, and a memory
# guard against the 23 Nov freeze: no runner starts while the Mac's free memory is under MEM_FREE_MIN percent
# (kern.memorystatus_level; a real-day fill takes 6-10 GB).
HEAVY_SLOTS = 9                                        # 10 Dec 15:00Z, owner: faster; the old limits (REAL_SLOTS 4 + MUT_SLOTS 5) rule again
MEM_FREE_MIN = int(os.environ.get("FLOW_GUARD_MEM_MIN") or 30)
RUN_NICE = 15


def mem_free_pct():
    """the Mac's free memory in percent (kern.memorystatus_level, as memory_pressure prints it); 100 when unreadable"""
    try:
        return int(subprocess.run(["sysctl", "-n", "kern.memorystatus_level"], capture_output=True, text=True,
                                  timeout=5).stdout.strip())
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return 100


def machine_busy():
    """a reason not to start a runner (free memory under MEM_FREE_MIN), else None"""
    free = mem_free_pct()
    return f"free memory {free} % < {MEM_FREE_MIN} %" if free < MEM_FREE_MIN else None


def real_args():
    out = subprocess.run(["ps", "-axo", "args="], capture_output=True, text=True).stdout
    return [a.rstrip() for a in out.splitlines() if "python" in a.lower() and os.path.join(KDIR, "real_runner.py") in a]


def proc_since(path):
    """When a runner started without a tool name (it ends with path) began, in epoch seconds, or None."""
    out = subprocess.run(["ps", "-axo", "etime=,args="], capture_output=True, text=True).stdout
    for line in out.splitlines():
        et, _, a = line.strip().partition(" ")
        if a.rstrip().endswith(path) and "python" in a.lower():
            d, _, hms = et.rpartition("-")
            parts = [int(x) for x in hms.split(":")]
            while len(parts) < 3:
                parts.insert(0, 0)
            return time.time() - ((int(d) if d else 0) * 86400 + parts[0] * 3600 + parts[1] * 60 + parts[2])
    return None


def alive_all_runner():
    """An older T3 runner started without a tool name (it works through every request) holds a slot too."""
    return any(a.endswith("t3_runner.py") for a in runner_args())


def all_runner_since():
    """When the older all-tools runner started (epoch seconds), or None. It works through the requests that were there when
    it started, so a tool runner leaves those to it: two runs on one tool would share its files (8 Dec 15:08Z)."""
    out = subprocess.run(["ps", "-axo", "etime=,args="], capture_output=True, text=True).stdout
    for line in out.splitlines():
        et, _, a = line.strip().partition(" ")
        if a.rstrip().endswith(os.path.join(KDIR, "t3_runner.py")) and "python" in a.lower():
            d, _, hms = et.rpartition("-")
            parts = [int(x) for x in hms.split(":")]
            while len(parts) < 3:
                parts.insert(0, 0)
            return time.time() - ((int(d) if d else 0) * 86400 + parts[0] * 3600 + parts[1] * 60 + parts[2])
    return None


def on_old_list(k, n, since):
    """The older runner's list is the requests there when it started (a member's k check rewrites the file, so its time
    says nothing): a tool at T3 since before then, which that runner has not yet written (t3_outside.json "at")."""
    h = os.path.join(TL, "tools", n)
    s = k.load(h)
    t3 = (s.get("steps", {}).get("T3") or {}).get("opened")
    if not t3 or datetime.datetime.strptime(t3, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp() > since:
        return False
    try:
        at = json.load(open(os.path.join(h, ".keeper", "t3_outside.json"), encoding="utf-8")).get("at", "")
        done = datetime.datetime.strptime(at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp() >= since
    except (OSError, ValueError):
        done = False
    return not done


def runner_alive(n):
    return any(a.endswith(f"t3_runner.py {n}") for a in runner_args())


OWNER_AUDIT = os.path.join(LAB, "tools", "owner_ask_check.py")
OWNER_AUDIT_LAST = os.path.join(LAB, "ops", "flow_guard", "owner_audit_last_hour")


def owner_audit_hourly(now, dry):
    """S18 (10 Dec 2026, TESTLAB; AGENTS.md Rule 1): once an hour, from minute 20, the audit of what the project threads
    asked the owner (tools/owner_ask_check.py audit --send): each question that is not money, live trading or safety is
    logged in ops/owner_asks/OWNER_ASKS.tsv and its seat gets one message. Under a second; never blocks a post."""
    hour = now.strftime("%Y%m%dT%H")
    if now.minute < 20 or not os.path.exists(OWNER_AUDIT):
        return
    try:
        if open(OWNER_AUDIT_LAST).read().strip() == hour:
            return
    except OSError:
        pass
    if not dry:
        with open(OWNER_AUDIT_LAST, "w") as fh:
            fh.write(hour + "\n")
    spawn(["/usr/bin/timeout", "300", sys.executable, "-B", OWNER_AUDIT, "audit", "--send"], "owner_audit.log", now,
          "owner question audit (rule 1)", dry)


def helpers(now, dry):
    """S7: the door, the real-test runner and the release of finished tools keep running whoever is awake."""
    owner_audit_hourly(now, dry)
    if not alive("door.py tick"):
        spawn([PY, "-B", os.path.join(KDIR, "door.py"), "tick"], "door_tick.log", now, "door tick was not running: started", dry)
    # 8 Dec 2026 (TESTLAB): one real-day runner per waiting tool (real_runner.py <tool>), at most REAL_SLOTS at once, as the T3
    # runners; rule_sweep's V1 waited behind echo_share's 22-minute judge in the one runner for all tools. While an older runner
    # without a name is alive, none starts: it may hold any tool, and a request's time says nothing (a member's k check rewrites
    # it; 16:49:42Z a second runner started on echo_share that way). The guard starts no runner without a name any more.
    rq = (glob.glob(os.path.join(TL, "tools", "*", ".keeper", "real_run_request"))
          + glob.glob(os.path.join(TL, "tools", "*", ".keeper", "v1_run_request")))
    reqs = glob.glob(os.path.join(TL, "tools", "*", ".keeper", "t3_run_request"))
    held = machine_busy() if (rq or reqs) else None
    if held is not None:
        log(now, "helper", f"outside runner starts held: {held} (the Mac must not freeze)", dry)
        rq = reqs = []
    heavy = len(real_args()) + len(runner_args()) if (rq or reqs) else 0   # outside runners alive, both kinds
    # 10 Dec 2026 14:4xZ (labowner note 20261210T143650Z, fault A): feed_fill_before_build's real runner and T3 runner started in
    # the same minute; its real run (567 s alone) passed the 900 s limit beside its own T3 run and the tool went back to B7.
    # One outside runner per tool at a time: a tool with either kind alive (or started this tick) gets no second one.
    busy_tools = {a.rsplit(" ", 1)[-1] for a in real_args() + runner_args() if not a.endswith(".py")} if (rq or reqs) else set()
    if rq:
        ra = real_args()
        since = proc_since(os.path.join(KDIR, "real_runner.py"))
        busy = sum(1 for a in ra if not a.endswith("real_runner.py")) + (1 if since else 0)
        for n in sorted({os.path.basename(os.path.dirname(os.path.dirname(r))) for r in rq}):
            if busy >= REAL_SLOTS or heavy >= HEAVY_SLOTS:
                break
            if any(a.endswith(f"real_runner.py {n}") for a in ra) or n in busy_tools:
                continue
            if since:
                break                                  # an older all-tools runner is alive: it may hold any tool
            spawn([PY, "-B", os.path.join(KDIR, "real_runner.py"), n], os.path.join("flow_guard", "real_runner.log"), now,
                  f"real-day request of {n} waiting: its own real runner started", dry, nice=run_nice(n))
            busy += 1
            heavy += 1
            busy_tools.add(n)
    # 8 Dec 2026 15:08Z: one T3
    # runner per waiting tool, the batch's tools first, at most keeper.MUT_SLOTS at once (one planted-fault slot each)
    if reqs:
        k = keeper()
        b = k.batch()
        names = sorted((os.path.basename(os.path.dirname(os.path.dirname(r))) for r in reqs),
                       key=lambda n: (b is not None and n not in b, n))
        since = all_runner_since()
        busy = sum(1 for n in names if runner_alive(n)) + (1 if since else 0)
        for n in names:
            if busy >= k.MUT_SLOTS or heavy >= HEAVY_SLOTS:
                break
            if runner_alive(n) or n in busy_tools:
                continue
            if since and on_old_list(k, n, since):
                continue                               # the older runner has it on its list
            spawn([PY, "-B", os.path.join(KDIR, "t3_runner.py"), n], os.path.join("flow_guard", "t3_runner.log"), now,
                  f"T3 request of {n} waiting: its own T3 runner started", dry, nice=run_nice(n))
            busy += 1
            heavy += 1
    # 9 Dec 2026: every tick the release
    # watch lists tested tools that are not released (a lab owner note each, a fixed one tried again) and calls of a tool from a
    # work folder (docs/procedures/RELEASE_PROCEDURES.md)
    if not dry:
        for what in ("held", "callers"):
            try:
                subprocess.run([PY, "-B", os.path.join(KDIR, "release_watch.py"), what], cwd=LAB, env=ENV, timeout=60,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except (OSError, subprocess.TimeoutExpired) as e:
                log(now, "helper", f"release_watch {what} could not run ({e})", dry)
    if alive(os.path.join(KDIR, "release_testlab.py")):   # 8 Dec 14:52Z: this lab's own release only (the drill's world
        return                                         # saw the real lab's release and failed S7)
    for st_md in sorted(glob.glob(os.path.join(TL, "tools", "*", "STATUS.md"))):
        t = os.path.basename(os.path.dirname(st_md))
        held = os.path.join(LAB, "ops", "flow_guard", f"release_held_{t}")
        with open(st_md, encoding="utf-8", errors="replace") as fh:
            done = "All steps passed" in fh.read()
        if done and not os.path.exists(os.path.expanduser(f"~/volat_release/TestLab/{t}")) and not os.path.exists(held):
            if not dry:
                open(held, "w").close()                # one try per tool; a HELD release goes to the lab owner by its log
            # 8 Dec 2026: "python3" from the crew's tick was a Python with no tomllib; gate and line_census were held since
            # 10:03Z with "No module named 'tomllib'": the same interpreter as the other helpers
            spawn([PY, "-B", os.path.join(KDIR, "release_testlab.py"), t], os.path.join("flow_guard", f"release_{t}.log"),
                  now, f"{t}: all steps passed: release started", dry)
            return


def apply_drafts(now, dry):
    """The night lab owner's ruling drafts: testlab/rulings/drafts/<tool>__<STEP|NONE>__*.md, applied with k _rule."""
    d = os.path.join(TL, "rulings", "drafts")
    for p in sorted(glob.glob(os.path.join(d, "*.md"))):     # a wrongly named draft is refused, never left lying
        parts = os.path.basename(p).split("__")
        tool, step = (parts[0], parts[1]) if len(parts) >= 3 else ("", "")
        with open(p, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        ok = re.fullmatch(r"[a-z][a-z0-9_]{1,40}", tool) and os.path.isdir(os.path.join(TL, "tools", tool)) and \
            text.lstrip().lower().startswith("by the night lab owner") and re.search(r"cmsg_\w{20,}", text)
        dst = os.path.join(d, "applied" if ok else "refused")
        if dry:
            print(f"WOULD {'APPLY' if ok else 'REFUSE'} draft {os.path.basename(p)}")
            continue
        os.makedirs(dst, exist_ok=True)
        if ok:
            r = subprocess.run([os.path.join(TL, "k"), "_rule", tool, p] + ([] if step == "NONE" else [step]), cwd=LAB,
                               capture_output=True, text=True, timeout=120, env={k: v for k, v in os.environ.items() if k != "KEEPER_WHO"})
            if r.returncode != 0:                      # 8 Dec 2026: the keeper refused it (e.g. it does not answer the open block)
                dst = os.path.join(d, "refused")
                log(now, "labowner", f"draft refused by the keeper for {tool}: {(r.stdout or r.stderr).strip()[:300]}", dry)
            else:
                log(now, "labowner", f"draft applied to {tool}: {(r.stdout or r.stderr).strip()[-200:]}", dry)
        else:
            log(now, "labowner", f"draft refused (name <tool>__<STEP|NONE>__*.md, first words 'By the night lab owner', an owner id): {os.path.basename(p)}", dry)
        os.replace(p, os.path.join(dst, os.path.basename(p)))


def release_waits(k, now, dry):
    """S15 (8 Dec 2026 19:03Z TESTLAB): a tool parked with k waituntil <UTC> (blocked text "WAIT UNTIL <UTC>: ...") raises no
    case; at or after that time its block is cleared and the member of its step is woken (or, when the tool is in the
    scheduler's queue, the scheduler wakes it as it enters)."""
    d = os.path.join(TL, "tools")
    for n in sorted(os.listdir(d)):
        h = os.path.join(d, n)
        if not os.path.exists(k.spath(h)):
            continue
        s = k.load(h)
        b = str(s.get("blocked") or "")
        m = re.match(r"WAIT UNTIL (\d{4}-\d\d-\d\dT\d\d:\d\dZ): ", b)
        if not m:
            continue
        until = datetime.datetime.strptime(m.group(1)[:16], "%Y-%m-%dT%H:%M").replace(tzinfo=datetime.timezone.utc)
        if now < until:
            continue
        log(now, "helper", f"{n}: the wait until {m.group(1)} is over: block cleared, member woken (S15)", dry)
        if dry:
            continue
        s["blocked"] = None
        s["failures"] = [f"The wait is over ({m.group(1)}). It waited for: {b[m.end():]}"]
        k.save(h, s)
        try:
            k.notify(h, s, "")
        except Exception as e:
            log(now, "helper", f"{n}: wake after the wait failed: {e!r}"[:200], dry)


def apply_reopens(k, now, dry):
    """S12: the lab owner's queued reopens (testlab/rulings/drafts/reopen_pending.tsv), each run once when its tool is at T2."""
    d = os.path.join(TL, "rulings", "drafts")
    p, donep = os.path.join(d, "reopen_pending.tsv"), os.path.join(d, "reopen_done.tsv")
    if not os.path.exists(p):
        return
    done = set()
    if os.path.exists(donep):
        with open(donep, encoding="utf-8") as fh:
            done = {line.rstrip("\n").split("\t", 1)[1] for line in fh if "\t" in line}
    with open(p, encoding="utf-8", errors="replace") as fh:
        rows = [line.rstrip("\n").split("\t") for line in fh if line.strip() and not line.startswith("#")]
    for f in rows:
        if len(f) < 3 or not re.fullmatch(r"[a-z][a-z0-9_]{1,40}", f[0]) or "ruling" not in f[2].lower():
            continue
        tool, file, ruling = f[0], f[1], f[2]
        # 9 Dec 2026 TESTLAB: a row whose ruling is a draft the keeper REFUSED never runs (news_drift_v1_1, 06:15:45Z: the night lab
        # owner's draft news_drift_v1_1__T2__20261209T061455Z crossed with ruling 5, was refused into rulings/drafts/refused/, and
        # its queued reopen still ran, so the tester followed a withdrawn reading)
        dm = re.match(r"\s*ruling\s+([a-z][a-z0-9_]{1,40}__[A-Z][A-Z0-9]{0,3}__\d{8}T\d{6}Z)", ruling)
        if dm and os.path.exists(os.path.join(d, "refused", dm.group(1) + ".md")):
            continue
        key = f"{tool}|{file}|{ruling[:120]}"
        h = os.path.join(TL, "tools", tool)
        if key in done or not os.path.exists(k.spath(h)):
            continue
        s = k.load(h)
        cur = k.current(s)
        if cur is None or cur["id"] != "T2" or any(x not in s.get("locks", {}) for x in file.split(",")) or str(s.get("blocked") or "").startswith("HELD"):
            continue
        if dry:
            print(f"WOULD REOPEN {tool} {file}")
            continue
        env = {x: v for x, v in os.environ.items() if x != "KEEPER_WHO"}
        env["KEEPER_HOME"] = h
        r = subprocess.run([os.path.join(TL, "k"), "_reopen", file, ruling], cwd=LAB, capture_output=True, text=True,
                           timeout=120, env=env)
        log(now, "labowner", f"{tool}: reopen of {file} (S12): {(r.stdout + r.stderr).strip()[-200:]}", dry)
        if r.returncode == 0:
            with open(donep, "a", encoding="utf-8") as fh:
                fh.write(f"{now.strftime('%Y-%m-%dT%H:%M:%SZ')}\t{key}\n")


def live_edits(now, dry):
    """S16 (8 Dec 2026 19:2xZ TESTLAB): on
    8 Dec TESTLAB changed six lab programs while they ran, before testing them. A watched program whose bytes differ from its
    last row in INSTALLS.tsv is written once to LIVE_EDITS.tsv (the record the owner and Maestro read) and is a case."""
    try:
        spec = importlib.util.spec_from_file_location("lab_install", os.path.join(KDIR, "lab_install.py"))
        li = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(li)
        bad = li.check()
    except Exception as e:                             # a broken gate never stops the guard
        log(now, "labowner", f"the install gate check failed: {e!r}"[:300], dry)
        return {}
    out = {}
    rec = os.path.join(KDIR, "LIVE_EDITS.tsv")
    seen = open(rec, encoding="utf-8").read() if os.path.exists(rec) else ""
    for r, sh, was in bad:
        out[f"lab program changed without the install gate: {r}"] = (
            f"{r} is now {sh}; its last install is {was or 'none'} (testlab/keeper/INSTALLS.tsv). A lab program was changed while "
            f"it runs, without a test and a proof. TESTLAB: put the last installed file back (its .pre_TESTLAB_ twin), or test "
            f"the change on a copy and install it: python3 testlab/keeper/lab_install.py install <staged> <live> <proof> <label> "
            f"-- <test command>. Night lab owner: you cannot change the lab's programs; write a note to TESTLAB "
            f"(ops/labowner/<UTC>_for_testlab.md) naming the file.")
        if f"\t{r}\t{sh}\t" not in seen and not dry:
            with open(rec, "a", encoding="utf-8") as fh:
                if not seen:
                    fh.write("utc\tprogram\tsha16_now\tlast_installed\n")
                    seen = "x"
                fh.write(f"{now:%Y-%m-%dT%H:%M:%SZ}\t{r}\t{sh}\t{was or 'none'}\n")
            log(now, "labowner", f"S16: {r} changed without the install gate (now {sh}, installed {was or 'never'})", dry)
    return out


def scheduler():
    spec = importlib.util.spec_from_file_location("scheduler_for_guard", os.path.join(KDIR, "scheduler.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


WAIT_CASE_S = 15 * 60


def waiting_messages(now):
    """S14 (8 Dec 2026 16:30Z, TESTLAB): a crew member's message (ops/inbox/<member>/*.md) older than 15
    minutes while that member has no run -> one case per member for the lab owner, with the ledger's last word on it (held by
    the start limit, failed, not delivered). The lab owner itself and the owner's box are left out."""
    import tomllib
    try:
        with open(os.path.join(LAB, "team.toml"), "rb") as fh:
            members = set(tomllib.load(fh)["inbox"]["members"]) - {"labowner"}
    except (OSError, KeyError, ValueError):
        return {}
    oldest = {}
    for p in glob.glob(os.path.join(LAB, "ops", "inbox", "*", "*.md")):
        m = p.split(os.sep)[-2]
        if m not in members:
            continue
        sent = None
        try:
            with open(p, encoding="utf-8") as fh:
                for line in fh.read(2000).splitlines():
                    if line.startswith("Sent: "):
                        sent = line[6:].strip(); break
        except OSError:
            continue
        if sent and (m not in oldest or sent < oldest[m][0]):
            oldest[m] = (sent, oldest.get(m, (None, 0))[1] + 1)
        elif sent:
            oldest[m] = (oldest[m][0], oldest[m][1] + 1)
    out = {}
    for m, (sent, n) in oldest.items():
        try:
            age = secs_since(sent, now)
        except (ValueError, TypeError):
            continue
        if age < WAIT_CASE_S or run_alive(m):
            continue
        last = ""
        try:
            with open(os.path.join(LAB, "ops", "inbox", "LEDGER.tsv"), encoding="utf-8") as fh:
                for line in fh.read().splitlines()[-3000:]:
                    f = line.split("\t")
                    if len(f) > 2 and f[2] == m:
                        last = line
        except OSError:
            pass
        out[f"messages wait: {m}"] = (f"{n} message(s) for {m} in ops/inbox/{m}/, the oldest sent {sent} ({int(age // 60)} min), and "
                                     f"no run of {m}. The ledger's last line on {m}: {last[:240] or 'none'}. Find why (held by "
                                     f"the start limit: team.toml [inbox] no_start_limit; failed runs; the tick) and fix it, "
                                     f"unless it really has to wait.")
    return out


def run_alive(member):
    lk = os.path.join(LAB, "ops", "run_locks", member + ".lock")     # a folder holding pid, task, since (tools/run_lock.py)
    try:
        with open(os.path.join(lk, "pid"), encoding="utf-8") as fh:
            pid = int(fh.read().strip())
        os.kill(pid, 0)
        return True
    except (OSError, ValueError):
        return False


def run(dry=False):
    now = utcnow()
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    st = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    k = keeper()
    apply_drafts(now, dry)
    apply_reopens(k, now, dry)
    release_waits(k, now, dry)
    helpers(now, dry)
    # S13 (8 Dec 2026): the
    # scheduler moves tools into and out of the batch; a tool over an hour in the batch is a case for the lab owner
    sched_cases, active = {}, None
    if os.path.exists(os.path.join(KDIR, "schedule.toml")):
        try:
            sched_cases = scheduler().tick(k, now, dry)
            active = k.batch()
        except Exception as e:                         # a broken scheduler never stops the guard; every tool then moves
            log(now, "scheduler", f"the scheduler failed: {e!r}"[:300], dry)
    rows = ledger(now)
    d = os.path.join(TL, "tools")
    open_of, live_keys = {}, set()
    for n in sorted(os.listdir(d)):
        h = os.path.join(d, n)
        if not os.path.exists(k.spath(h)):
            continue
        s = k.load(h)
        cur = k.current(s)
        b = s.get("blocked") or ""
        if cur is None or str(b).startswith(("HELD", "WAIT UNTIL ")):   # a timed wait is no case (S15 ends it)
            continue
        if b:                                          # S4: blocked
            key = f"{n}: blocked at {str(b)[:3]}"
            live_keys.add(key)
            owner_case(st, key, f"Tool {n} is blocked: {b}", now, dry)
            continue
        if s.get("review_pending"):
            continue
        if cur["who"] in ("owner", "door") and cur["id"] == "Y1":   # S6: waits for the owner's yes before real days
            if getattr(k, "Y1_OFF", None):                 # 16:36Z, TESTLAB: Y1 switched off for every tool (keeper.Y1_OFF
                if not dry:                                # 16:35:12Z): the keeper ticks it (k _y1off), nobody waits
                    r = subprocess.run([os.path.join(TL, "k"), "_y1off", n], capture_output=True, text=True, timeout=60, cwd=LAB)
                    log(now, "owner", f"{n}: {(r.stdout + r.stderr).strip()[:160]}", dry)
                continue
            yes = re.search(r"Owner's yes for this tool \(thread message (cmsg_\w{20,}), the owner, ([^,)]+)[^)]*\): \"([^\"]{5,300})",
                            k.read(os.path.join(h, "ASK.md")))
            if yes and not k.real_cmsg(yes.group(1)):  # 17 Dec: a dummy id is never the owner's yes
                yes = None
            if yes:                                    # his yes is already written in the ask: apply it, nobody waits
                if not dry:
                    r = subprocess.run([os.path.join(TL, "k"), "_yes", n, yes.group(1),
                                        f"{yes.group(3)} ({yes.group(2)})"], capture_output=True, text=True, timeout=60,
                                       cwd=LAB)
                    log(now, "owner", f"{n}: Y1 passed with the owner's yes already in ASK.md ({yes.group(1)}): "
                        f"{(r.stdout + r.stderr).strip()[:150]}", dry)
                continue
            key = f"{n}: Y1 waits for the owner's yes"
            live_keys.add(key)
            owner_case(st, key, f"Tool {n} is at Y1 (the owner's yes before real days). If ASK.md already holds the owner's yes covering "
                       f"real days, apply it: testlab/k _yes {n} <his message id> \"<his words>\"; otherwise ask him once and keep the "
                       f"other tools moving.", now, dry)
            continue
        if active is not None and n not in active:
            continue                                   # S13: a tool in the scheduler's queue is nobody's to work now
        w = k.assignee(s, cur["who"])
        age = run_wait_age(h, now.timestamp())         # 11 Dec 2026: the step waits for the keeper's own run, not for the member
        if age is not None:
            if age > RUN_WAIT_MAX_S:
                key = f"{n}: the keeper's run was asked {int(age // 3600)} h ago and has not run"
                live_keys.add(key)
                owner_case(st, key, f"Tool {n}, step {cur['id']}: a run request in .keeper is {int(age // 60)} min old. "
                           f"Look at ops/flow_guard/t3_runner.log and real_runner.log.", now, dry)
            continue
        if cur["who"] in ("builder", "tester"):
            open_of.setdefault(w, []).append(n)
        checks = (s.get("steps", {}).get(cur["id"]) or {}).get("checks", 0)
        if checks >= LOOP_CHECKS:                      # S5: the same step checked again and again (one case per 8 checks)
            key = f"{n}: step {cur['id']} checked {checks // LOOP_CHECKS * LOOP_CHECKS}+ times"
            live_keys.add(key)
            owner_case(st, key, f"Tool {n}, step {cur['id']}, has been checked {checks} times without a tick. Last answer of "
                       f"the check: {' | '.join(s.get('failures') or [])[:1500]}", now, dry)
    # S2: a member with an open step, no run, no mail
    nud = st.setdefault("nudges", {})
    for w, tools in open_of.items():
        if running(w, rows) or waiting(w):
            continue
        le = last_event(w, rows)
        if le and secs_since(le["time"], now) < IDLE_BEFORE_NUDGE:
            continue
        x = nud.get(w, {"at": None, "count": 0, "tools": []})
        if x["at"] and secs_since(x["at"], now) < NUDGE_EVERY:
            continue
        x["count"] = x["count"] + 1 if sorted(tools) == sorted(x.get("tools", [])) else 1
        x["tools"], x["at"] = sorted(tools), f"{now:%Y-%m-%dT%H:%M:%SZ}"
        nud[w] = x
        if send(w, "your open steps", NUDGE_TEXT, dry):
            log(now, w, f"told again about open steps on {', '.join(tools)} (time {x['count']})", dry)
        if x["count"] >= LOOP_NUDGES:                  # S5: told 3 times, nothing moved
            key = f"{w}: told {x['count']} times on {', '.join(tools)}"
            live_keys.add(key)
            owner_case(st, key, f"{w} was told {x['count']} times about its open steps on {', '.join(tools)} and nothing moved. "
                       f"Its last notes: ops/{w}/ (newest file).", now, dry)
    # S3: runs failing at start
    for w in set(r["member"] for r in rows if r["event"] == "failed"):
        fails = [r for r in rows if r["member"] == w and r["event"] == "failed" and secs_since(r["time"], now) < 1800]
        if len(fails) < 2:
            continue
        why = ""
        hb = os.path.join(LAB, "work", fails[-1]["task"], "HANDBACK.txt")
        if os.path.isfile(hb):
            with open(hb, encoding="utf-8", errors="replace") as fh:
                why = " ".join(line.strip() for line in fh.read().splitlines()[-6:])
        if re.search(r"start_agent:|Traceback|Error", why):
            key = f"{w}: runs fail at start"
            live_keys.add(key)
            owner_case(st, key, f"{w}'s runs failed {len(fails)} times in 30 min. The last HANDBACK: {why[:800]}", now, dry)
    # S10: a seat asks for a new tool (EVERY_SEAT.md G2); open until FILED.txt or REFUSED.txt sits beside the request
    for rq in sorted(glob.glob(os.path.join(LAB, "ops", "*", "requests", "*", "REQUEST.md"))):
        hd = os.path.dirname(rq)
        if any(os.path.exists(os.path.join(hd, f)) for f in ("FILED.txt", "REFUSED.txt")):
            continue
        seat, tool = rq.split(os.sep)[-4], os.path.basename(hd)
        key = f"tool request: {seat}/{tool}"
        live_keys.add(key)
        owner_case(st, key, f"{seat} asks for a new tool, {tool}: {rq}. Read it, write the design (testlab/templates/"
                   f"DESIGN_TEMPLATE.md) and put it through testlab/k ask; then write FILED.txt beside the request with the "
                   f"tool's name in the lab, or REFUSED.txt with why (and tell {seat}).", now, dry)
    # S11: a playbook proposal (BAKER_PROCEDURES.md P5); open until adopted (proc_keeper.py adopt) or refused
    for pr in sorted(glob.glob(os.path.join(LAB, "ops", "*", "proposals", "*.toml"))):
        if any(os.path.exists(f"{pr}.{x}.txt") for x in ("ADOPTED", "REFUSED")):
            continue
        seat = pr.split(os.sep)[-3]
        key = f"playbook proposal: {seat}/{os.path.basename(pr)}"
        live_keys.add(key)
        owner_case(st, key, f"{seat} proposes a playbook fix: {pr}. Write its drill case in tools/proc/proc_drill.py (the "
                   f"proposal's drill text), then python3 -B tools/proc/proc_keeper.py adopt {seat} {pr}; it is adopted only "
                   f"when the whole drill passes. Not sound: write {pr}.REFUSED.txt with why and tell {seat}.", now, dry)
    for key, text in waiting_messages(now).items():   # S14: a member's message waits with no run for it
        live_keys.add(key)
        owner_case(st, key, text, now, dry)
    for key, text in sched_cases.items():             # S13: over an hour in the batch
        live_keys.add(key)
        owner_case(st, key, text, now, dry)
    for key, text in live_edits(now, dry).items():    # S16: a lab program changed without the install gate
        live_keys.add(key)
        owner_case(st, key, text, now, dry)
    # a case whose cause is gone is closed
    for key in [x for x in st.get("cases", {}) if x not in live_keys]:
        log(now, "labowner", f"case closed (cause gone): {key}", dry)
        del st["cases"][key]
    if not dry:
        tmp = STATE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(st, fh, indent=1)
        os.replace(tmp, STATE)
    return 0


def take(words):
    st = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    now = utcnow()
    hit = [k for k in st.get("cases", {}) if all(w.lower() in k.lower() for w in words)]
    for k in hit:
        st["cases"][k]["taken"] = f"{now:%Y-%m-%dT%H:%M:%SZ}"
        print(f"taken by TESTLAB for 60 min: {k}")
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(st, fh, indent=1)
    return 0 if hit else 1


if __name__ == "__main__":
    if sys.argv[1:2] == ["take"]:
        sys.exit(take(sys.argv[2:]))
    sys.exit(run("--dry" in sys.argv[1:]))
