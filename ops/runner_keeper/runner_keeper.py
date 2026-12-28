#!/usr/bin/env python3
"""runner_keeper.py: keeps the job runners (the lanes Q_* of the old lab's runner) up. Owner: Maestro.

Why: all 31 runners died on 7 Dec 2026 17:25Z (processes killed by hand); nothing restarted them, so the
7 Dec day build sat in the Q_V2 lane all night unbuilt.

What it does, every run (the LaunchAgent com.volat.runner_keeper starts it every 120 s):
  for each lane in LANES.txt: the lane is UP when its runner.heartbeat is under STALE seconds old (the runner writes it
  every 2 s). A lane that is not up is started again with tools/runner_native.sh (the old lab's own start script,
  not in this repository), detached, its output appended to the lane's runner.log, exactly as the owner started them by hand on 24 Nov.
Never starts a lane when: ops/HALT is there (the big button), orch1_20260817/runner/stop.ALL is there (everything held on purpose), the lane has a
runner.stop (that lane stopped on purpose), or the lane has keeper.hold (held from the keeper only).
Every start is one row in KEEPER_LOG.tsv and, once per run with starts, one message to Maestro's inbox.
--dry-run prints what it would do and starts nothing.
"""
import datetime
import os
import subprocess
import sys
import time

FOR = "${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics"
RUNNERS = os.path.join(FOR, "orch1_20260817", "runner")
RUNNER_SH = os.path.join(FOR, "tools", "runner_native.sh")
HERE = os.path.dirname(os.path.abspath(__file__))
LANES = os.path.join(HERE, "LANES.txt")
LOG = os.path.join(HERE, "KEEPER_LOG.tsv")
LAB = os.path.dirname(os.path.dirname(HERE))   # ~/dev/AI_Trading_Team
STALE = 120
PY = "/Library/Frameworks/Python.framework/Versions/3.11/bin/python3"


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(lane, what, detail):
    new = not os.path.exists(LOG)
    with open(LOG, "a") as f:
        if new:
            f.write("utc\tlane\twhat\tdetail\n")
        f.write(f"{utc()}\t{lane}\t{what}\t{detail}\n")


def hb_age(q):
    try:
        return int(time.time() - os.path.getmtime(os.path.join(q, "runner.heartbeat")))
    except OSError:
        return None


def start(q):
    out = open(os.path.join(q, "runner.log"), "a")
    p = subprocess.Popen(["/bin/bash", RUNNER_SH, q], cwd=FOR, stdin=subprocess.DEVNULL, stdout=out,
                         stderr=subprocess.STDOUT, start_new_session=True, close_fds=True)
    return p.pid


def main(argv):
    dry = "--dry-run" in argv
    if os.path.exists(os.path.join(LAB, "ops", "HALT")):
        print("ops/HALT is there: nothing starts until the owner removes it")
        return 0
    if not os.path.isdir(RUNNERS):
        print(f"NO RUNNER ROOT {RUNNERS}: nothing done")
        return 0
    lanes = [l.strip() for l in open(LANES) if l.strip() and not l.startswith("#")]
    if os.path.exists(os.path.join(RUNNERS, "stop.ALL")):
        print("stop.ALL present: every lane held on purpose, nothing started")
        return 0
    started = []
    for lane in lanes:
        q = os.path.join(RUNNERS, lane)
        if not os.path.isdir(q):
            print(f"{lane}: NO FOLDER")
            continue
        age = hb_age(q)
        if age is not None and age <= STALE:
            print(f"{lane}: UP ({age} s)")
            continue
        for hold in ("runner.stop", "keeper.hold"):
            if os.path.exists(os.path.join(q, hold)):
                print(f"{lane}: DOWN, held by {hold}")
                break
        else:
            if dry:
                print(f"{lane}: WOULD START (heartbeat {age} s old)")
                continue
            pid = start(q)
            log(lane, "STARTED", f"heartbeat {age} s old; pid {pid}")
            print(f"{lane}: STARTED pid {pid} (heartbeat {age} s old)")
            started.append(f"{lane} (heartbeat {age} s old)")
    if started:
        text = ("The runner keeper found job runners down and started them again: " + ", ".join(started) +
                f". Log: {LOG}. Nothing to do unless the same lane restarts every few minutes (then the runner "
                "itself fails: read the lane's runner.log).")
        try:
            subprocess.run([PY, "-B", os.path.join(LAB, "tools", "inbox.py"), "send", "layers", "maestro",
                            f"runners restarted: {len(started)}", "--text", text], cwd=LAB, timeout=60,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception as e:  # the restart matters more than the message
            log("-", "MAESTRO_MSG_FAILED", repr(e)[:200])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
