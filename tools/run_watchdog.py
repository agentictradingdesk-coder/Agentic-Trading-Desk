#!/usr/bin/env python3
"""Run one crew command and stop it when it gets no work done.

usage: python3 tools/run_watchdog.py <member> <idle_seconds> -- <command ...>
Runs the command in its own process group. Every 30 s it adds up the CPU time of the command and everything under it.
If, after <idle_seconds>, that total is still under 3 s AND the session's record holds no answer (the run sent its first
request to the AI service and never got one: 7-8 Dec 2026, runs sat for hours at 0.1 s CPU), the whole group is stopped, one
line goes to ops/watchdog.tsv, and the exit code is 124 so the caller starts the run again. Otherwise the command's own exit
code. 13 Dec 2026: low CPU alone stopped runs that were working with slow answers (builder3, labowner, tidy), so each start
gets its own --session-id and its record is read: one line of type "assistant" means it was answered, and it is left alone.
It stops only the process group it started itself.
"""
import glob, os, signal, subprocess, sys, time, uuid

LAB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cpu_of_group(pgid):
    out = subprocess.run(["ps", "-Ao", "pgid=,time="], capture_output=True, text=True).stdout
    tot = 0.0
    for line in out.splitlines():
        p = line.split()
        if len(p) == 2 and p[0] == str(pgid):
            m, _, s = p[1].rpartition(":")
            h, _, m = m.rpartition(":")
            tot += (float(h) * 3600 if h else 0) + (float(m) * 60 if m else 0) + float(s)
    return tot


def with_session(cmd):
    """(the command with its own session id after the claude program, the pattern of its record); (cmd, "") for another command"""
    at = next((i for i, x in enumerate(cmd) if os.path.basename(x) == "claude"), None)
    if at is None or "--session-id" in cmd or "--resume" in cmd:
        return cmd, ""
    sid = str(uuid.uuid4())
    home = next((x.split("=", 1)[1] for x in cmd[:at] if x.startswith("CLAUDE_CONFIG_DIR=")), None)
    home = home or os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    return [*cmd[:at + 1], "--session-id", sid, *cmd[at + 1:]], os.path.join(home, "projects", "*", sid + ".jsonl")


def answers(record):
    """how many answer lines the session's record holds; 0 when there is no record"""
    n = 0
    for p in glob.glob(record) if record else []:
        with open(p, encoding="utf-8", errors="replace") as fh:
            n += sum('"type":"assistant"' in line.replace('": "', '":"') for line in fh)
    return n


def main():
    a = sys.argv[1:]
    if len(a) < 4 or a[2] != "--":
        sys.exit(__doc__)
    member, idle, cmd = a[0], int(a[1]), a[3:]
    cmd, record = with_session(cmd)
    step = min(30, max(1, idle))
    t0 = time.time()
    p = subprocess.Popen(cmd, start_new_session=True)
    while True:
        try:
            return p.wait(timeout=step)
        except subprocess.TimeoutExpired:
            pass
        if time.time() - t0 >= idle and (cpu := cpu_of_group(p.pid)) < 3.0 and not answers(record):
            os.killpg(p.pid, signal.SIGTERM)
            try:
                p.wait(timeout=20)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
            os.makedirs(os.path.join(LAB, "ops"), exist_ok=True)
            with open(os.path.join(LAB, "ops", "watchdog.tsv"), "a") as fh:
                fh.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{member}\tstopped\tno work after "
                         f"{int(time.time() - t0)} s (CPU {cpu:.1f} s, no answer line in its record): no answer from the AI service; started again\n")
            return 124


if __name__ == "__main__":
    sys.exit(main())
