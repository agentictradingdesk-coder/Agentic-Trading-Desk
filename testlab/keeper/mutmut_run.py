"""mutmut, run by the keeper inside the team's shell sandbox (7 Dec 2026). The sandbox refuses the semaphore limit query
(os.sysconf SC_SEM_NSEMS_MAX) that Python makes before a process pool starts; the pool itself works there. So the query
is skipped, and mutmut's own command line runs as usual: usage as mutmut's (python mutmut_run.py run | results | show).

8 Dec 2026 (TESTLAB, lab owner): every mutant worker is capped in memory and in time. At 09:35Z one worker (a planted
fault that never stopped allocating) reached 25 GB in 2 minutes, pushed the Mac's swap from 2 to 25 GB and took 30 GB of
its disk; the owner stopped it by hand. macOS does not enforce a memory rlimit, so a small watcher process (started here;
a separate process, so that mutmut's forks never copy a running thread) looks at this process's descendants every 2 s:
a worker above MEM_CAP_GB, or alive longer than WALL_CAP_S, gets SIGXCPU (mutmut records
it as "timeout", which counts as caught, like its own CPU limit) and SIGKILL 5 s later if still alive. It touches only
processes descended from this one; when the run itself ends (or the keeper's time limit stops it), any worker it left
behind is stopped too. One line per stop in testlab/keeper/.mem_guard.tsv (or, where the sandbox refuses that, in the
tool's .keeper/mem_guard.tsv).
8 Dec 2026 10:5xZ: an agent's sandbox refuses ps, so there the watcher cannot see the workers (two T3 runs were refused
by the first version, blind_sheet and trade_sim). There each worker caps itself instead: after every fork, a small
thread in the new process reads that process's own peak memory (getrusage, allowed in the sandbox; a forked process
starts its count afresh) every second, and, once a mutant is under test, its age; over a cap it sends itself SIGXCPU
(mutmut: timeout) and SIGKILL 5 s later. Never a run without caps: one of the two always holds.
Settings (environment): MUTMUT_MEM_CAP_GB (default 4), MUTMUT_WALL_CAP_S (default 900).
"""
import concurrent.futures.process as _process
import os
import resource
import signal
import subprocess
import sys
import threading
import time

_process._check_system_limits = lambda: None          # only the limit query; nothing else of mutmut or Python changes

HERE = os.path.dirname(os.path.abspath(__file__))
MEM_CAP_GB = float(os.environ.get("MUTMUT_MEM_CAP_GB", "4"))
WALL_CAP_S = float(os.environ.get("MUTMUT_WALL_CAP_S", "900"))
LOG = os.environ.get("MUTMUT_GUARD_LOG") or os.path.join(HERE, ".mem_guard.tsv")
PS = os.environ.get("MUTMUT_GUARD_PS", "/bin/ps")       # changed only by the guard's own test


def etime_s(x):
    d, _, rest = x.rpartition("-")
    parts = [float(p) for p in rest.split(":")]
    while len(parts) < 3:
        parts.insert(0, 0.0)
    return (float(d) if d else 0.0) * 86400 + parts[0] * 3600 + parts[1] * 60 + parts[2]


def table():
    """{pid: (ppid, pgid, rss bytes, age s)} of every process, or {} when ps gives nothing."""
    try:
        out = subprocess.run([PS, "-axo", "pid=,ppid=,pgid=,rss=,etime="], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.TimeoutExpired):
        return {}
    rows = {}
    for ln in out.splitlines():
        p = ln.split()
        if len(p) == 5 and p[0].isdigit():
            rows[int(p[0])] = (int(p[1]), int(p[2]), int(p[3]) * 1024, etime_s(p[4]))
    return rows


def descendants(root, rows):
    """Every process forked from the run: its children's chain, and its own process group (set at start)."""
    kids, todo = {pid for pid, r in rows.items() if r[1] == root and pid != root}, [root]
    while todo:
        parent = todo.pop()
        for pid, r in rows.items():
            if r[0] == parent and pid not in kids:
                kids.add(pid)
                todo.append(pid)
    return sorted(kids)


def note(pid, why):
    """One line in the lab's log; where a member's sandbox may not write there, in the tool's own .keeper folder."""
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\t{os.getcwd()}\tworker {pid}\t{why}\n"
    for path in (LOG, os.path.join(os.path.dirname(os.getcwd()), "mem_guard.tsv")):
        try:
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(line)
            return
        except OSError:
            continue


def self_cap():
    """In each forked worker (the sandbox's way): its own memory, every second, and its age once a mutant is under test."""
    me, t_mut = os.getpid(), None
    unit = 1 if sys.platform == "darwin" else 1024             # ru_maxrss: bytes on macOS, KB on Linux
    while True:
        time.sleep(1)
        try:
            rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * unit
        except (OSError, ValueError):
            continue
        if t_mut is None and "__mutmut_" in os.environ.get("MUTANT_UNDER_TEST", ""):
            t_mut = time.time()                                # mutmut names the mutant in the worker just after the fork
        age = time.time() - t_mut if t_mut else 0.0
        why = (f"memory {rss / 1e9:.1f} GB over the cap {MEM_CAP_GB:g} GB" if rss > MEM_CAP_GB * 1e9 else
               f"alive {age:.0f} s over the cap {WALL_CAP_S:g} s" if age > WALL_CAP_S else None)
        if why:
            note(me, why + ": SIGXCPU, sent by the worker itself (no process list here; mutmut: timeout)")
            os.kill(me, signal.SIGXCPU)
            time.sleep(5)
            note(me, "still alive 5 s after SIGXCPU: SIGKILL")
            os.kill(me, signal.SIGKILL)


def start_self_cap():
    threading.Thread(target=self_cap, name="mutmut_mem_guard", daemon=True).start()


def keep_survivors(out, names):
    """The keeper removes its planted-fault copy once the results are read (clean up), so first each
    surviving fault's change is kept as text, <out>/<name>.txt, a few hundred bytes each (8 Dec 2026)."""
    import contextlib
    import io
    from mutmut.__main__ import cli
    os.makedirs(out, exist_ok=True)
    for n in names:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            try:
                cli.main(args=["show", n], prog_name="mutmut", standalone_mode=False)
            except SystemExit:
                pass
            except Exception as e:          # one that cannot be shown is still named, never dropped
                print(f"# {n}: mutmut could not show it: {type(e).__name__}: {e}")
        with open(os.path.join(out, f"{n}.txt"), "w", encoding="utf-8") as fh:
            fh.write(buf.getvalue())
    print(f"kept {len(names)} surviving fault(s) in {out}")


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def guard(root):
    me, stopped = os.getpid(), {}
    while True:
        time.sleep(2)
        rows = table()
        if not alive(root):
            # The run ended or was stopped (the keeper's time limit stops only the run itself): a worker it left behind
            # has no one to read its result. Every process still in the run's own group is stopped now.
            for pid, r in sorted(rows.items()):
                if r[1] == root and pid != me:
                    try:
                        os.kill(pid, signal.SIGKILL)
                        note(pid, "left behind when the run ended: SIGKILL")
                    except OSError:
                        pass
            return
        now = time.time()
        for pid in descendants(root, rows):
            if pid == me:
                continue
            rss, age = rows[pid][2], rows[pid][3]
            why = (f"memory {rss / 1e9:.1f} GB over the cap {MEM_CAP_GB:g} GB" if rss > MEM_CAP_GB * 1e9 else
                   f"alive {age:.0f} s over the cap {WALL_CAP_S:g} s" if age > WALL_CAP_S else None)
            if why and pid not in stopped:
                try:
                    os.kill(pid, signal.SIGXCPU)
                    stopped[pid] = now
                    note(pid, why + ": SIGXCPU (mutmut: timeout)")
                except OSError:
                    pass
        for pid, t in list(stopped.items()):
            if now - t > 5:
                try:
                    os.kill(pid, signal.SIGKILL)
                    note(pid, "still alive 5 s after SIGXCPU: SIGKILL")
                except OSError:
                    pass
                del stopped[pid]


if __name__ == "__main__":
    if sys.argv[1:2] == ["_guard"]:
        guard(int(sys.argv[2]))
        sys.exit(0)
    if sys.argv[1:2] == ["_keep"]:
        keep_survivors(sys.argv[2], sys.argv[3:])
        sys.exit(0)
    if sys.argv[1:2] == ["run"] and os.getpid() not in table():
        # an agent's sandbox: ps gives nothing, so every worker caps itself (above); the run goes on, never without caps
        os.register_at_fork(after_in_child=start_self_cap)
        note(os.getpid(), "the run: ps gives nothing here, so each worker caps itself (memory and time, read in the worker)")
    elif sys.argv[1:2] == ["run"]:
        try:
            os.setpgid(0, 0)          # the run and every worker it forks: one process group, so none can be left behind
        except OSError:
            pass
        cmd = [sys.executable, "-B", os.path.abspath(__file__), "_guard", str(os.getpid())]
        quiet = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            subprocess.Popen(cmd, start_new_session=True, **quiet)     # the watcher stays outside the run's group
        except (OSError, subprocess.SubprocessError):
            subprocess.Popen(cmd, **quiet)                             # a sandbox that refuses a new session
    from mutmut.__main__ import cli
    sys.argv[0] = "mutmut"
    cli()
