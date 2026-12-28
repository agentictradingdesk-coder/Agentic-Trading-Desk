#!/usr/bin/env python3
"""Run one program under a budget of memory and time, and write down what it used.

usage: python3 tools/run_budget.py [--mem-mb N] [--minutes M] [--log <file.csv>] -- <command> [args ...]
why: book chapter 24
The budget comes from team.toml [budget]; --mem-mb and --minutes may ask for less, never more (a flag above team.toml is
refused before anything runs). The program and every process it starts are watched together, four times a second: when
their memory (resident, in MB) passes the budget, or the time runs out, all of them are stopped (its process group and
every process under it, a helper in a group of its own too), and the line says which limit it was. At most [budget]
max_runs budgeted programs run at once on this computer; one more is refused with the names of the runs in its way, so a
night's work never starves the machine that also records the market. Counting the runs and writing this one's line is
one step under a lock (scratch/.budget_runs/.lock), so programs started together cannot all slip in.
Every run adds one line to the log (default docs/BUDGET.csv): when, the command, peak memory, seconds, how it ended.
Exit: the program's own code, 2 when a flag asks for more than team.toml, 3 when it was stopped for its budget, 4 when
the machine was busy.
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
import fcntl
import os
import signal
import subprocess
import sys
import time

LAB = os.path.dirname(os.path.dirname(_TOOLFILE))
sys.path.insert(0, os.path.join(LAB, "tools"))
import team  # noqa: E402

RUNS = os.path.join(LAB, "scratch", ".budget_runs")   # one file per running budgeted program: its pid and command


def _libproc():
    """macOS's own process library: reads a child's memory without the ps command, which a sandbox may refuse."""
    import ctypes
    import ctypes.util
    lib = ctypes.CDLL(ctypes.util.find_library("proc") or "/usr/lib/libproc.dylib")

    class Usage(ctypes.Structure):
        _fields_ = [("uuid", ctypes.c_uint8 * 16), ("user", ctypes.c_uint64), ("system", ctypes.c_uint64),
                    ("idle", ctypes.c_uint64), ("interrupts", ctypes.c_uint64), ("pageins", ctypes.c_uint64),
                    ("wired", ctypes.c_uint64), ("resident", ctypes.c_uint64), ("footprint", ctypes.c_uint64),
                    ("start", ctypes.c_uint64), ("exit", ctypes.c_uint64)]

    def rss(pid):
        u = Usage()
        return u.resident if lib.proc_pid_rusage(pid, 0, ctypes.byref(u)) == 0 else 0

    def kids(pid):
        buf = (ctypes.c_int * 1024)()
        n = lib.proc_listchildpids(pid, buf, ctypes.sizeof(buf))
        return [buf[i] for i in range(max(n, 0)) if buf[i] > 0]
    return rss, kids


def _proc_fs():
    """Linux's /proc: the same two questions, read from files."""
    def rss(pid):
        with open(f"/proc/{pid}/status") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) * 1024
        return 0

    def kids(pid):
        out = []
        for t in os.listdir(f"/proc/{pid}/task"):
            with open(f"/proc/{pid}/task/{t}/children") as f:
                out += [int(x) for x in f.read().split()]
        return out
    return rss, kids


def _ps():
    """The ps command, where nothing else answers."""
    def table():
        r = subprocess.run(["ps", "-A", "-o", "pid=,ppid=,rss="], capture_output=True, text=True, check=True)
        rows = [line.split() for line in r.stdout.splitlines()]
        return [tuple(map(int, x)) for x in rows if len(x) == 3 and all(p.isdigit() for p in x)]

    def rss(pid):
        return next((kb * 1024 for p, _, kb in table() if p == pid), 0)

    def kids(pid):
        return [p for p, pp, _ in table() if pp == pid]
    return rss, kids


def watcher():
    """The first way of reading a running program's memory that works here, or None (then memory is read at the end)."""
    for make in ((_libproc,) if sys.platform == "darwin" else (_proc_fs,)) + (_ps,):
        try:
            rss, kids = make()
            rss(os.getpid())
            kids(os.getpid())
            return rss, kids
        except Exception as e:  # noqa: BLE001  (the next way is tried; the reason is kept for the line)
            watcher.why = f"{make.__name__}: {e}"
    return None


def tree_rss_mb(root_pid, w):
    """Resident memory, in MB, of root_pid and all its descendants."""
    rss, kids = w
    total, todo, seen = 0, [root_pid], set()
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        try:
            total += rss(p)
            todo.extend(kids(p))
        except Exception:  # noqa: BLE001  (a process that ended between two reads)
            continue
    return total / 1048576


def descendants(root_pid, w):
    """Every process under root_pid now (children, their children ...), whatever group or session each one is in."""
    _, kids = w
    out, todo = [], [root_pid]
    while todo:
        try:
            k = kids(todo.pop())
        except Exception:  # noqa: BLE001  (a process that ended between two reads)
            continue
        out += [x for x in k if x not in out]
        todo += k
    return out


def stop(proc, w):
    """Stop the program, its process group and every process under it: a helper that started a group or session of its
    own is not in the program's group, so it is found by walking the tree before anything is stopped."""
    tree = descendants(proc.pid, w) if w else []
    for sig in (signal.SIGTERM, signal.SIGKILL):
        for kill in [lambda s_: os.killpg(proc.pid, s_)] + [lambda s_, p=p: os.kill(p, s_) for p in tree]:
            try:
                kill(sig)
            except OSError:
                pass
        t0 = time.time()
        while time.time() - t0 < 10 and (proc.poll() is None or any(alive(p) for p in tree)):
            time.sleep(0.05)
        if proc.poll() is not None and not any(alive(p) for p in tree):
            break
    proc.wait()


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def running_others():
    out = []
    if os.path.isdir(RUNS):
        for name in os.listdir(RUNS):
            if name.isdigit() and alive(int(name)):
                with open(os.path.join(RUNS, name)) as f:
                    out.append(f"pid {name}: {f.read().strip()[:80]}")
            elif name.isdigit():
                os.remove(os.path.join(RUNS, name))   # a run that ended without cleaning up after itself
    return out


def main():
    argv = sys.argv[1:]
    if "--" not in argv:
        sys.exit(__doc__)
    opts, cmd = argv[:argv.index("--")], argv[argv.index("--") + 1:]
    if not cmd:
        sys.exit(__doc__)
    b = team.load(LAB).get("budget", {})
    mem, minutes, max_runs = float(b.get("mem_mb", 4000)), float(b.get("minutes", 60)), int(b.get("max_runs", 2))
    cap = {"--mem-mb": mem, "--minutes": minutes}
    log = os.path.join(LAB, "docs", "BUDGET.csv")
    for i, o in enumerate(opts):
        if o in cap and float(opts[i + 1]) > cap[o]:
            print(f"REFUSED: {o} {opts[i + 1]} is more than team.toml [budget] gives ({cap[o]:g}): a run may ask for less, "
                  f"never more. Nothing was run.")
            sys.exit(2)
        if o == "--mem-mb":
            mem = float(opts[i + 1])
        elif o == "--minutes":
            minutes = float(opts[i + 1])
        elif o == "--log":
            log = opts[i + 1]
    os.makedirs(RUNS, exist_ok=True)
    mine = os.path.join(RUNS, str(os.getpid()))
    with open(os.path.join(RUNS, ".lock"), "w") as lock:     # count the others and take a place in one step
        fcntl.flock(lock, fcntl.LOCK_EX)
        others = running_others()
        if len(others) >= max_runs:
            print(f"BUSY: {len(others)} budgeted program(s) already running (team.toml [budget] max_runs = {max_runs}):")
            for o in others:
                print("  " + o)
            print("Try again when one ends; the machine is shared.")
            sys.exit(4)
        with open(mine, "w") as f:
            f.write(" ".join(cmd))
    peak, how = 0.0, ""
    w = watcher()
    try:
        start = time.time()
        proc = subprocess.Popen(cmd, start_new_session=True)
        while proc.poll() is None:
            if w:
                peak = max(peak, tree_rss_mb(proc.pid, w))
            if peak > mem:
                how = f"stopped: memory {peak:.0f} MB passed the budget of {mem:.0f} MB"
            elif time.time() - start > minutes * 60:
                how = f"stopped: time passed the budget of {minutes:g} minutes"
            if how:
                stop(proc, w)
                break
            time.sleep(0.25)
    finally:
        if os.path.exists(mine):
            os.remove(mine)
    secs = time.time() - start
    code = proc.returncode
    note = ""
    if not w:   # nothing could read the running program: its peak is read once it has ended (the time budget still held)
        import resource
        r = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        peak = r / 1048576 if sys.platform == "darwin" else r / 1024
        note = f"; memory read only at the end ({getattr(watcher, 'why', 'no way to read it')})"
        if peak > mem and not how:
            how = f"over budget: memory {peak:.0f} MB passed {mem:.0f} MB (read at the end, too late to stop it)"
    end = (how or ("ok" if code == 0 else f"failed with exit {code}")) + note
    new = not os.path.isfile(log)
    os.makedirs(os.path.dirname(os.path.abspath(log)), exist_ok=True)
    with open(log, "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(["date_utc", "command", "peak_mb", "seconds", "mem_budget_mb", "minutes_budget", "end"])
        w.writerow([dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), " ".join(cmd), f"{peak:.0f}",
                    f"{secs:.1f}", f"{mem:.0f}", f"{minutes:g}", end])
    print(f"BUDGET  peak {peak:.0f} MB of {mem:.0f}, {secs:.1f} s of {minutes * 60:.0f}: {end}")
    if how:
        print("Read the data in pieces, or only the columns and months you need (docs/CODING.md), and run it again.")
        sys.exit(3)
    sys.exit(code)


if __name__ == "__main__":
    main()
