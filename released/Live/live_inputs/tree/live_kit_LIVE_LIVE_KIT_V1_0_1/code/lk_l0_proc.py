"""lk_l0_proc.py (Live/live_kit V1.0 R1, LIVE4 lane KIT, 6 Nov 2026; ARCHITECTURE.md 6.1, layer L0): the process and file primitives every
kit module uses, ONE computation each (REVIEW_R1 A2, A3, A7, A8, A13, M3). Imports nothing of the kit; never raises on the step path.
  nice_self(n=10) -> True when os.nice(n) took; an OSError is caught and False returned (LESSONS_LIVE4 9: macOS raises at nice 20, a runner
      job; the child goes on at the priority it has). Moved from live_inputs ll_dayroll_v2.nice_child, fdaoi carry_child, Slots' child.
  reap(pid, block=False) -> None while the child runs; its exit code once it ended; 'LOST' when it was reaped elsewhere (ChildProcessError:
      fdaoi's carry_child guard, D19)
  kill_group(pid) -> SIGKILL to the child's process group (every kit child leads its own group, so its own children die with it), else to
      the pid alone; True when a signal was sent; never raises
  own_group() -> makes the calling (child) process the leader of a new process group; never raises
  which(prog) -> the program's path when it can be started (a path that exists, or a name found on PATH), else None
  extra_threads() -> threads of this process besides the calling one (threading's count)
  fork_refused(threads_ok) -> '' when a fork is safe, else 'FORK REFUSED: <n> other threads ...' (A13: on macOS a fork while another
      thread holds a lock can deadlock the child; the tool says threads_ok=True only when it knows its threads hold no lock at fork time)
  publish_once(tmp, path) -> 'PUBLISHED' or 'EXISTS': tmp becomes path only when path does not exist, atomically, nothing rewritten and
      nothing removed (A8): an atomic no-replace rename (macOS renamex_np RENAME_EXCL, Linux renameat2 RENAME_NOREPLACE); where the disk
      refuses it, os.link(tmp, path) (fails when path exists) and the temp name moved to <dir>/.published/ (a second name of the same
      bytes, no space used); where the disk has no hard links, a rename when path is absent ('PUBLISHED' with a race window, named in
      ARCHITECTURE.md 19). Never raises for an existing path.
  alive(pid) -> True while a process with that pid exists (a zombie of ours is reaped first by the caller's reap)
  lock_held(path) -> True while another process holds the exclusive flock of path (a running try holds its <rc file>.lock: taken by
      the parent before the spawn and passed to the child, so it is held from the first moment; released when the child ends or is
      killed). The identity check of an adopted child: no ps, no pid reuse, works inside a sandbox (J20270281)
  RC WRAPPER (REVIEW_R2 N1, Q2; V1.0.1 REVIEW_R3 S1, S2): python3 -B lk_l0_proc.py --rc <rc file> --lockfd <fd> -- <command ...>
      writes '<its pid> <start ns>' into the try's lock file (the fd it inherited, locked by its parent), runs the command with this
      process's output files AND the locked fd (so the lock is held while the wrapper or the command lives: killing the wrapper alone never
      frees it), then writes the exit code to <rc file> whole (tmp + os.replace) and exits with it (no rc file = still running, or killed)
  kill_group(pid) kills the process group the pid led even after the leader died (killpg first), else the pid alone"""
import ctypes, errno, fcntl, os, signal, subprocess, sys, threading, time


def nice_self(n=10):
    try:
        os.nice(n)
        return True
    except OSError:
        return False


def reap(pid, block=False):
    try:
        got, status = os.waitpid(pid, 0 if block else os.WNOHANG)
    except ChildProcessError:
        return 'LOST'
    if got == 0:
        return None
    return os.waitstatus_to_exitcode(status)


def kill_group(pid):
    try:                                                                    # V1.0.1: a group outlives its leader (the wrapper killed alone, S2):
        os.killpg(pid, signal.SIGKILL)                                      # a group id is never reused while the group lives, so this hits
        return True                                                         # only the group this pid led
    except OSError:
        pass
    try:
        os.kill(pid, signal.SIGKILL)
        return True
    except OSError:
        return False


def own_group():
    try:
        os.setpgid(0, 0)
    except OSError:
        pass


def which(prog):
    if os.sep in prog:
        return prog if os.access(prog, os.X_OK) else None
    for d in os.environ.get('PATH', '').split(os.pathsep):
        p = os.path.join(d or '.', prog)
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return None


def extra_threads():
    return threading.active_count() - 1


def fork_refused(threads_ok=False):
    n = extra_threads()
    if n > 0 and not threads_ok:
        return 'FORK REFUSED: %d other threads in this process (a fork may deadlock the child on a lock they hold; threads_ok=True only when safe)' % n
    return ''


def _norep():
    try:
        lib = ctypes.CDLL(None, use_errno=True)
    except OSError:
        return None
    if hasattr(lib, 'renamex_np'):                                        # macOS: RENAME_EXCL = 0x4
        return lambda a, b: lib.renamex_np(a, b, 4)
    if hasattr(lib, 'renameat2'):                                         # Linux: AT_FDCWD = -100, RENAME_NOREPLACE = 1
        return lambda a, b: lib.renameat2(-100, a, -100, b, 1)
    return None


_NOREP = _norep()


def publish_once(tmp, path):
    if _NOREP is not None:
        if _NOREP(os.fsencode(tmp), os.fsencode(path)) == 0:
            return 'PUBLISHED'
        e = ctypes.get_errno()
        if e == errno.EEXIST:
            return 'EXISTS'
    try:
        os.link(tmp, path)
    except FileExistsError:
        return 'EXISTS'
    except OSError:
        if os.path.exists(path):
            return 'EXISTS'
        os.rename(tmp, path)
        return 'PUBLISHED'
    aside = os.path.join(os.path.dirname(path), '.published'); os.makedirs(aside, exist_ok=True)
    os.rename(tmp, os.path.join(aside, os.path.basename(tmp)))
    return 'PUBLISHED'


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except OSError:
        return True


def lock_held(path):
    try:
        f = open(path, 'a')
    except OSError:
        return False
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fcntl.flock(f, fcntl.LOCK_UN)
        return False
    except BlockingIOError:
        return True
    except OSError:
        return False
    finally:
        f.close()


def run_with_rc(rc_file, cmd, lockfd=None):
    if lockfd is not None:                                                  # S1: the try's lock names its wrapper (pid, start): found without the pid file
        try:
            os.ftruncate(lockfd, 0); os.write(lockfd, ('%d %d\n' % (os.getpid(), time.time_ns())).encode())
        except OSError:
            pass
    try:
        rc = subprocess.call(cmd, pass_fds=(lockfd,) if lockfd is not None else ())   # S2: the command holds the lock too
    except OSError as ex:
        print('COMMAND_MISSING %s (%s)' % (cmd[0] if cmd else '', ex), flush=True); rc = 127
    with open(rc_file + '.tmp', 'w') as f:
        f.write('%d\n' % rc); f.flush(); os.fsync(f.fileno())
    os.replace(rc_file + '.tmp', rc_file)
    return rc


if __name__ == '__main__' and len(sys.argv) > 6 and sys.argv[1] == '--rc' and sys.argv[3] == '--lockfd' and sys.argv[5] == '--':
    sys.exit(run_with_rc(sys.argv[2], sys.argv[6:], int(sys.argv[4])))
if __name__ == '__main__' and len(sys.argv) > 4 and sys.argv[1] == '--rc' and sys.argv[3] == '--':
    sys.exit(run_with_rc(sys.argv[2], sys.argv[4:]))
