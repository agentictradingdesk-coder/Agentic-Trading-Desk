#!/usr/bin/env python3
"""test_slow_errlog_v1.py (UI, 30 Oct 2026): THE LIVE SNAPSHOT IS NEVER STUCK, AND ITS ERRORS ARE KEPT (UI2 V2.3; LIVE4 29 Oct 10:17:45Z asks
1 and 2, the owner go). On code/u2_faces/livelayer.py loaded with U2_LIVE_KEEP_S=0, a fake clock and a fake Popen, smallest first:
(1) no latest.json: one ask starts one child, its stderr is a file named ERR_LOG (not DEVNULL); (2) a child younger than SLOW_S is left
alone, no second one; (3) a child older than SLOW_S is killed, reaped (wait), said (rc KILLED_SLOW, LIVESNAP killed on stderr) and a fresh
one starts in the same ask; (4) a finished child with rc 1 is said (LIVESNAP rc 1) and reaped; (5) REAL: a real child that writes to stderr
leaves its line in ERR_LOG. USE: python3 -B test_slow_errlog_v1.py <livelayer.py>"""
import importlib.util, io, os, subprocess, sys, tempfile, time as _t

P = os.path.abspath(sys.argv[1])
ok_n = bad = 0
def ok(c, m):
    global ok_n, bad
    print(('ok   ' if c else 'FAIL ') + m); ok_n += bool(c); bad += (not c)

tmp = tempfile.mkdtemp(prefix='slow_')
os.environ.update(U2_LIVE_KEEP_S='0', U2_LIVE_CACHE=os.path.join(tmp, 'cache'), U2_LIVE_STATE=os.path.join(tmp, 'state'), U2_LIVE_DIR=tmp)
os.makedirs(os.environ['U2_LIVE_STATE'])
def load(name):
    spec = importlib.util.spec_from_file_location(name, P); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
L = load('ll_slow')
ok(getattr(L, 'SLOW_S', None) == 120.0 and getattr(L, 'ERR_LOG', '').endswith('livesnap.err.log'), '0 SLOW_S 120 and ERR_LOG <cache>/livesnap.err.log')

class Clock:
    t = 1_000_000.0
    def time(self): return Clock.t
    def sleep(self, s): Clock.t += s
    def monotonic(self): return Clock.t
L.time = Clock()
kids = []
class Kid:
    def __init__(s, stderr): s.stderr = stderr; s.rc = None; s.killed = False; s.waited = False; s.returncode = None
    def poll(s): return s.rc
    def kill(s): s.killed = True; s.rc = -9
    def wait(s, timeout=None): s.waited = True; return s.rc
class Sub:
    DEVNULL = subprocess.DEVNULL; TimeoutExpired = subprocess.TimeoutExpired
    @staticmethod
    def Popen(a, **k):
        st = k.get('stderr'); k_ = Kid(getattr(st, 'name', st)); kids.append(k_); return k_
L.subprocess = Sub

_, ran = L.fresh()
ok(len(kids) == 1 and (ran or {}).get('started') is True, '1 no latest.json: one ask starts one child')
ok(kids and kids[0].stderr == L.ERR_LOG, '1 the child stderr is ERR_LOG, not DEVNULL: %r' % (kids[0].stderr if kids else None))
Clock.t += 100; _, ran = L.fresh()
ok(len(kids) == 1 and not kids[0].killed, '2 a child 100 s old is left alone, no second one')
err, old = io.StringIO(), sys.stderr; sys.stderr = err
try:
    Clock.t += 21; _, ran = L.fresh()
finally:
    sys.stderr = old
ok(kids[0].killed and kids[0].waited, '3 a child 121 s old is killed and reaped')
ok((ran or {}).get('rc') == 'KILLED_SLOW' and 'LIVESNAP killed after' in err.getvalue(), '3 said: rc KILLED_SLOW on the page, LIVESNAP killed on stderr: %r' % ran)
ok(len(kids) == 2 and (ran or {}).get('started') is True, '3 a fresh child starts in the same ask')
kids[1].rc = 1; kids[1].returncode = 1
err = io.StringIO(); sys.stderr = err
try:
    Clock.t += 30; _, ran = L.fresh()
finally:
    sys.stderr = old
ok((ran or {}).get('rc') == 1 and 'LIVESNAP rc 1' in err.getvalue(), '4 a finished child with rc 1 is said and reaped: %r' % ran)

# (5) real child: its stderr line lands in ERR_LOG
L2 = load('ll_slow_real')
script = os.path.join(tmp, 'snap_err.py'); open(script, 'w').write("import sys; sys.stderr.write('PLANTED STDERR LINE\\n')\n")
L2.SNAP = script; L2.PY = sys.executable
real = subprocess.Popen
class RealSub:
    DEVNULL = subprocess.DEVNULL; TimeoutExpired = subprocess.TimeoutExpired
    @staticmethod
    def Popen(a, **k):
        if a[0] == '/usr/sbin/taskpolicy' and not os.path.exists(a[0]): a = a[2:]   # Linux test box: no taskpolicy
        return real(a, **k)
L2.subprocess = RealSub
L2.fresh(); kid = L2._RUN[0][0] if L2._RUN else None
if kid: kid.wait(10)
txt = open(L2.ERR_LOG).read() if os.path.exists(L2.ERR_LOG) else ''
ok('PLANTED STDERR LINE' in txt, '5 REAL: the child stderr line is in ERR_LOG (%d bytes)' % len(txt))
print('SLOW_ERRLOG %s %d/%d' % ('PASS' if not bad else 'FAIL', ok_n, ok_n + bad)); sys.exit(1 if bad else 0)
