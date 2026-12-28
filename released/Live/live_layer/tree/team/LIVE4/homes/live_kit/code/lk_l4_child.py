"""lk_l4_child.py (Live/live_kit V1.0 R1, LIVE4 lane KIT, 6 Nov 2026; ARCHITECTURE.md 6.1, layer L4): heavy work OFF the live loop, in a child
process at a lower priority, never waited on by the loop, never killed by a priority call (LESSONS_LIVE4 9), never left hung (REVIEW_R1 M3).
Imports lk_l0_proc only.
  priority_prefix(nice=10, background=False) -> the command prefix of a spawned child: ['nice', '-n', '<nice>'] (live_layer's seal child),
      with background=True ['/usr/sbin/taskpolicy', '-b', 'nice', '-n', '<nice>'] when taskpolicy exists (live_layer's band table child)
  SpawnTask(key, cmd, log_dir, word='SEAL', ok_text='SEALED', tries_max=2, nice=10, background=False, cwd=None, log=print, max_s=1800)
      a FRESH process (subprocess, no fork of the loop's memory) in its own session (its own children die with it):
      .start(): a day whose earlier try exited rc 0 (its <log>.rc file, written by the lk_l0_proc rc wrapper) with '<ok_text> <key>' in
        its log is UP TO DATE (no new child, M2, Q2); a child of this key still running from an earlier process (the pid file
        <log_dir>/<word lower>_<key>.pid: pid, start, try, log, rc file; alive and holding the try's lock <rc file>.lock) is ADOPTED: watched by
        its rc file and its lock, its age against max_s, never started twice (REVIEW_R2 N1, D30); V1.0.1: the running try is FOUND by its
        lock (<log>.rc.lock held, no rc: the wrapper writes its pid and start into it), so a parent that died before the pid file is no
        gap (REVIEW_R3 S1); the lock is passed to the command too, so it is held while the wrapper OR the command lives (S2); else the log
        <log_dir>/<word lower>_<key>.try<n>.log with n the next free number after the logs present (opened 'x', never overwritten);
        a command that cannot be found is named '<WORD> SPAWN FAILED <key> try <n>: COMMAND_MISSING <prog>' and counts as a failed try (A3);
        a priority program that cannot be found starts the child without it, named PRIORITY REFUSED
      .check() each step (never blocks) -> 'RUNNING' | 'OK' | 'FAILED': rc 0 and '<ok_text> <key>' in the log is OK; a child older than
        max_s is killed with its group and named '<WORD> HUNG <key> try <n> after <max_s> s: killed'; a failed, hung or missing try is
        retried once from the same command (tries_max 2), then '<WORD> FAILED <key> after <n> tries (rc ..): <log tail>'
      .wait(timeout_s) -> the state after at most timeout_s (check() in a loop); never raises (a stop and tests only)
      (live_layer shadow_v18 _start_child / _check_child / wait_seals, behaviour verbatim in a fresh log folder)
  ForkChild(max_s=600, threads_ok=False): a forked child that runs fn() and sends its answer back pickled through a pipe;
      .start(fn, what) -> False when busy, or when a fork is refused (other threads: .refused names why, A13);
      .poll(block=False) -> None while it runs, ('ok', value) or ('err', text) once it ended; a child older than max_s is killed with its
      group: ('err', 'HUNG after <max_s> s: killed'); poll(block=True) waits at most until max_s; .busy (live_inputs ll_dayroll_v2.Child)"""
import fcntl, glob, json, os, pickle, re, select, subprocess, sys, time
from lk_l0_proc import alive, fork_refused, lock_held, kill_group, nice_self, own_group, reap as reap_pid, which

HERE = os.path.dirname(os.path.abspath(__file__))

TASKPOLICY = '/usr/sbin/taskpolicy'


def priority_prefix(nice=10, background=False):
    pre = [TASKPOLICY, '-b'] if (background and os.path.exists(TASKPOLICY)) else []
    return pre + ['nice', '-n', str(nice)] if nice is not None else pre


class SpawnTask(object):
    def __init__(self, key, cmd, log_dir, word='SEAL', ok_text='SEALED', tries_max=2, nice=10, background=False, cwd=None, log=print, max_s=1800):
        self.key = str(key); self.cmd = list(cmd); self.log_dir = log_dir; self.word = word; self.ok_text = ok_text
        self.tries_max = tries_max; self.nice = nice; self.background = background; self.cwd = cwd; self.say = log; self.max_s = float(max_s)
        self.tries = 0; self.state = 'START'; self.proc = None; self.log = None; self.priority_refused = 0; self.spawn_err = ''
        self.t0 = 0.0; self.killed = False; self.adopted = None; self.rc_file = None
        self.pid_file = os.path.join(log_dir, '%s_%s.pid' % (word.lower(), self.key))

    def _logs(self):
        pat = re.compile(r'^%s_%s\.try(\d+)\.log$' % (re.escape(self.word.lower()), re.escape(self.key)))
        out = []
        for f in glob.glob(os.path.join(glob.escape(self.log_dir), '%s_%s.try*.log' % (self.word.lower(), self.key))):
            m = pat.match(os.path.basename(f))
            if m:
                out.append((int(m.group(1)), f))
        return sorted(out)

    @staticmethod
    def _rc(rc_file):
        try:
            return int(open(rc_file).read().strip())
        except (OSError, ValueError):
            return None

    def _done_before(self, logs):
        """Q2: a day is UP TO DATE only when a try's child exited rc 0 (its .rc file) and its log holds '<ok_text> <key>'"""
        for _, f in logs:
            try:
                if self._rc(f + '.rc') == 0 and '%s %s' % (self.ok_text, self.key) in open(f, errors='replace').read():
                    return f
            except OSError:
                pass
        return None

    def _live_tries(self):
        """S1: the tries of this key still running, found by their LOCKS (no pid file needed): a <log>.rc.lock held, with no <log>.rc;
        -> [(lock, pid or None, start_ns)], the wrapper's pid and start read from the lock file"""
        out = []
        for lk in glob.glob(os.path.join(glob.escape(self.log_dir), '%s_%s.try*.log.rc.lock' % (self.word.lower(), self.key))):
            if os.path.exists(lk[:-5]) or not lock_held(lk):
                continue
            pid = None; st = None
            try:
                a = open(lk).read().split()
                pid, st = int(a[0]), int(a[1])
            except (OSError, ValueError, IndexError):                       # the wrapper has not written yet: the pid file, when it is this try's
                try:
                    info = json.load(open(self.pid_file))
                    if info.get('rc_file') == lk[:-5]:
                        pid, st = int(info['pid']), int(info['start_ns'])
                except (OSError, ValueError, KeyError, TypeError):
                    pass
                if st is None:
                    try:
                        st = os.stat(lk).st_mtime_ns
                    except OSError:
                        st = time.time_ns()
            out.append((lk, pid, st))
        return sorted(out)

    def _adopt(self):
        """N1, S1: a try of this task still running from an earlier process (its lock held, no rc yet) is adopted, never started twice"""
        live = self._live_tries()
        if not live:
            return None
        lk, pid, st = live[-1]
        rcf = lk[:-5]; log = rcf[:-3]; m = re.search(r'\.try(\d+)', os.path.basename(log))
        self.adopted = pid if pid is not None else 0; self.rc_file = rcf; self.log = log; self.tries = int(m.group(1)) if m else 1
        self.state = 'RUNNING'; self.killed = False
        self.t0 = time.monotonic() - max(0.0, (time.time_ns() - st) / 1e9)
        self.say('%s CHILD %s ADOPTED pid %s (try %d, running %.0f s, log %s)' % (self.word, self.key, pid, self.tries, time.monotonic() - self.t0, self.log))
        return pid if pid is not None else 0

    def start(self):
        os.makedirs(self.log_dir, exist_ok=True)
        logs = self._logs()
        if self.tries == 0:
            f = self._done_before(logs)
            if f:
                self.state = 'OK'; self.log = f
                self.say('%s %s UP TO DATE (done before: %s, rc 0)' % (self.word, self.key, os.path.basename(f)))
                return None
            pid = self._adopt()
            if pid is not None:
                return pid
        self.tries += 1; self.adopted = None
        n = (logs[-1][0] if logs else 0) + 1                                 # M2: the next try number after the logs present
        self.log = os.path.join(self.log_dir, '%s_%s.try%d.log' % (self.word.lower(), self.key, n))
        try:
            out = open(self.log, 'x')
        except FileExistsError:                                             # a second writer in the same moment: a stamped name, never a raise
            self.log = os.path.join(self.log_dir, '%s_%s.try%d.%d.log' % (self.word.lower(), self.key, n, time.time_ns())); out = open(self.log, 'x')
        self.rc_file = self.log + '.rc'
        self.proc = None; self.spawn_err = ''; self.state = 'RUNNING'; self.t0 = time.monotonic(); self.killed = False
        if not self.cmd or not which(self.cmd[0]):
            self.spawn_err = 'COMMAND_MISSING %s' % (self.cmd[0] if self.cmd else '(empty command)')
            out.write(self.spawn_err + '\n'); out.close()
            self.say('%s SPAWN FAILED %s try %d: %s' % (self.word, self.key, self.tries, self.spawn_err))
            return None
        pre = priority_prefix(self.nice, self.background)
        if pre and not which(pre[0]):
            self.priority_refused += 1
            self.say('PRIORITY REFUSED %s %s try %d (%s not found): started at the parent priority' % (self.word, self.key, self.tries, pre[0])); pre = []
        lk = open(self.rc_file + '.lock', 'a')                              # N1: the try's lock, held by the child from its first moment
        wrap = [sys.executable, '-B', os.path.join(HERE, 'lk_l0_proc.py'), '--rc', self.rc_file, '--lockfd', str(lk.fileno()), '--']   # N1, Q2, S1, S2
        try:
            fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.proc = subprocess.Popen(pre + wrap + self.cmd, stdout=out, stderr=subprocess.STDOUT, cwd=self.cwd, start_new_session=True,
                                         pass_fds=(lk.fileno(),))
        except OSError as ex:                                               # found but cannot start (permissions, a bad interpreter line)
            self.spawn_err = 'SPAWN_ERROR %s (%s)' % (self.cmd[0], ex)
            out.write(self.spawn_err + '\n'); out.close()
            self.say('%s SPAWN FAILED %s try %d: %s' % (self.word, self.key, self.tries, self.spawn_err))
            return None
        finally:
            lk.close()                                                      # the child keeps the lock; this process lets it go
        out.close()
        info = dict(pid=self.proc.pid, start_ns=time.time_ns(), try_=self.tries, log=self.log, rc_file=self.rc_file, cmd=self.cmd)
        info['try'] = info.pop('try_')
        with open(self.pid_file + '.tmp', 'w') as f:
            json.dump(info, f); f.flush(); os.fsync(f.fileno())
        os.replace(self.pid_file + '.tmp', self.pid_file)
        self.say('%s CHILD %s try %d started: pid %d, log %s' % (self.word, self.key, self.tries, self.proc.pid, self.log))
        return self.proc.pid

    def _ended(self):
        """None while the try runs (its lock held: the wrapper OR the command alive, S2), else its rc ('GONE' when it ended with no rc
        written: killed)"""
        if self.adopted is not None:
            if self.adopted:
                reap_pid(self.adopted)                                      # a zombie of ours (a test, or a task started in this process)
            elif self.adopted == 0:                                         # adopted before its wrapper wrote its pid: read it now
                try:
                    self.adopted = int(open(self.rc_file + '.lock').read().split()[0]) or 0
                except (OSError, ValueError, IndexError):
                    pass
            if lock_held(self.rc_file + '.lock'):
                return None
            rc = self._rc(self.rc_file)
            return rc if rc is not None else 'GONE'
        try:
            rc = self.proc.poll()
        except ChildProcessError:
            rc = 'LOST'
        if rc is not None and lock_held(self.rc_file + '.lock'):          # S2: the wrapper ended, the command still runs
            return None
        if rc is not None and not isinstance(rc, str):
            r2 = self._rc(self.rc_file)
            rc = r2 if r2 is not None else rc
        return rc

    def check(self):
        if self.state != 'RUNNING':
            return self.state
        if self.proc is None and self.adopted is None:
            rc = self.spawn_err.split(' ', 1)[0]; txt = self.spawn_err
        else:
            rc = self._ended()
            if rc is None:
                if not self.killed and time.monotonic() - self.t0 > self.max_s:
                    kill_group(self.adopted if self.adopted is not None else self.proc.pid); self.killed = True   # the whole group, its leader dead or not
                    self.say('%s HUNG %s try %d after %g s: killed' % (self.word, self.key, self.tries, self.max_s))
                return self.state
            txt = open(self.log, errors='replace').read()
        if rc == 0 and not self.killed and '%s %s' % (self.ok_text, self.key) in txt:
            self.state = 'OK'
            self.say([l for l in txt.splitlines() if l.startswith(self.ok_text)][-1])
        elif self.tries < self.tries_max:
            self.say('%s CHILD %s try %d rc %s: retry from the same snapshot' % (self.word, self.key, self.tries, rc)); self.start()
        else:
            self.state = 'FAILED'
            self.say('%s FAILED %s after %d tries (rc %s): %s' % (self.word, self.key, self.tries, rc, txt[-300:].replace('\n', ' | ')))
        return self.state

    def wait(self, timeout_s=600):
        a = time.monotonic()
        while self.check() == 'RUNNING' and time.monotonic() - a < timeout_s:
            time.sleep(0.02)
        return self.state


class ForkChild(object):
    def __init__(self, max_s=600, threads_ok=False):
        self.pid = None; self.r = None; self.buf = b''; self.what = None; self.max_s = float(max_s); self.threads_ok = threads_ok
        self.t0 = 0.0; self.killed = False; self.eof = False; self.refused = ''

    @property
    def busy(self):
        return self.pid is not None

    def start(self, fn, what=''):
        if self.pid is not None:
            return False
        self.refused = fork_refused(self.threads_ok)
        if self.refused:
            return False
        r, w = os.pipe(); pid = os.fork()
        if pid == 0:
            os.close(r)
            try:
                own_group(); nice_self(10)
                try:
                    b = pickle.dumps(('ok', fn()), protocol=pickle.HIGHEST_PROTOCOL)
                except BaseException as e:
                    b = pickle.dumps(('err', repr(e)))
                with os.fdopen(w, 'wb') as f:
                    f.write(b)
            finally:
                os._exit(0)
        os.close(w); self.pid, self.r, self.buf, self.what = pid, r, b'', what
        self.t0 = time.monotonic(); self.killed = False; self.eof = False
        return True

    def poll(self, block=False):
        if self.pid is None:
            return None
        while not self.eof:
            left = self.t0 + self.max_s - time.monotonic()
            if left <= 0 and not self.killed:
                kill_group(self.pid); self.killed = True
            wait = (0.05 if self.killed else max(0.0, min(left, 0.5))) if block else 0
            rd, _, _ = select.select([self.r], [], [], wait)
            if rd:
                b = os.read(self.r, 1 << 20)
                if b:
                    self.buf += b
                    continue
                self.eof = True
                break
            if not block:
                return None
        os.close(self.r); reap_pid(self.pid, block=True); self.pid = None
        if self.killed:
            return ('err', 'HUNG after %g s: killed' % self.max_s)
        try:
            return pickle.loads(self.buf)
        except Exception as e:
            return ('err', 'no answer from the child: %r' % e)
