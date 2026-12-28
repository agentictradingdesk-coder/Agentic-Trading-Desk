#!/usr/bin/env python3
"""test_keeper_v1.py (UI, 30 Oct 2026): THE SERVER KEEPS THE LIVE SNAPSHOT FRESH ITSELF (UI2 V2.2; LIVE4 30 Oct 14:24:09Z: with no Live page
open latest.json went 18 min old). Checks, smallest first, on code/u2_faces/livelayer.py loaded with U2_LIVE_KEEP_S=0 (no real thread, no
real child): (1) the file: start_keeper() called once at module level, KEEP_S read from U2_LIVE_KEEP_S; ui2.sh exports U2_LIVE_KEEP_S=60;
(2) loaded with 0, and with the variable unset: no keeper thread; (3) the loop asks `rounds` times; (4) an ask that raises is said (LIVEKEEP) and the loop goes on;
(5) a set stop ends the loop after one ask, at once; (6) start_keeper: 0 starts nothing, >0 starts ONE daemon thread, a second call starts
nothing, it asks again and again; (7) the real fresh() asked 20 times in a row by the loop starts the snapshot child ONCE (MIN_GAP_S).
USE: python3 -B test_keeper_v1.py <livelayer.py>"""
import ast, importlib.util, io, os, sys, tempfile, threading, time

P = os.path.abspath(sys.argv[1]); src = open(P).read()
ok_n = bad = 0
def ok(c, m):
    global ok_n, bad
    print(('ok   ' if c else 'FAIL ') + m); ok_n += bool(c); bad += (not c)

top = [n for n in ast.parse(src).body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(n.value.func, 'id', '') == 'start_keeper']
ok(len(top) == 1, '1 start_keeper() called once at module level: %d' % len(top))
ok("os.environ.get('U2_LIVE_KEEP_S'" in src, '1 KEEP_S is read from U2_LIVE_KEEP_S')
sh = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(P))), 'ui2.sh')
ok(os.path.exists(sh) and 'U2_LIVE_KEEP_S=60' in open(sh).read(), '1 ui2.sh exports U2_LIVE_KEEP_S=60')

tmp = tempfile.mkdtemp(prefix='keep_')
os.environ.update(U2_LIVE_KEEP_S='0', U2_LIVE_CACHE=os.path.join(tmp, 'cache'), U2_LIVE_STATE=os.path.join(tmp, 'state'), U2_LIVE_DIR=tmp)
os.makedirs(os.environ['U2_LIVE_CACHE']); os.makedirs(os.environ['U2_LIVE_STATE'])
spec = importlib.util.spec_from_file_location('ll_under_test', P); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
ok(not any(t.name == 'u2-live-keeper' for t in threading.enumerate()) and L._KEEPER == [], '2 loaded with U2_LIVE_KEEP_S=0: no keeper thread')

os.environ.pop('U2_LIVE_KEEP_S')
spec0 = importlib.util.spec_from_file_location('ll_under_test0', P); L0 = importlib.util.module_from_spec(spec0)
L0_err, old = io.StringIO(), sys.stderr; sys.stderr = L0_err
try:
    spec0.loader.exec_module(L0)
finally:
    sys.stderr = old
ok(L0.KEEP_S == 0 and L0._KEEPER == [], '2 loaded with U2_LIVE_KEEP_S unset: off (KEEP_S 0, no thread); only ui2.sh turns it on')
for t, s_ in L0._KEEPER:
    s_.set(); t.join(2)
os.environ['U2_LIVE_KEEP_S'] = '0'

calls = []
n = L._keeper_loop(0.001, threading.Event(), rounds=3, ask=lambda: calls.append(1))
ok(n == 3 and len(calls) == 3, '3 the loop asks rounds=3 times: %d asks' % len(calls))

err, old = io.StringIO(), sys.stderr; sys.stderr = err
def boom(): raise ValueError('planted')
try:
    n = L._keeper_loop(0.001, threading.Event(), rounds=2, ask=boom)
finally:
    sys.stderr = old
ok(n == 2 and err.getvalue().count('LIVEKEEP ValueError: planted') == 2, '4 an ask that raises is said and the loop goes on: %d rounds, %r' % (n, err.getvalue()[:60]))

st = threading.Event(); st.set(); calls = []; t0 = time.time()
n = L._keeper_loop(30, st, ask=lambda: calls.append(1))
ok(n == 1 and len(calls) == 1 and time.time() - t0 < 1, '5 a set stop ends the loop after one ask, at once')

ok(L.start_keeper(0) is False and L._KEEPER == [], '6 start_keeper(0) starts nothing')
calls = []; L.fresh = lambda: calls.append(time.time())        # the loop's default ask (fresh) is looked up at call time
started = L.start_keeper(0.02); second = L.start_keeper(0.02)
th = L._KEEPER[0][0] if L._KEEPER else None
t0 = time.time()
while len(calls) < 3 and time.time() - t0 < 3:
    time.sleep(0.01)
ok(started is True and second is False and th is not None and th.daemon and th.name == 'u2-live-keeper' and len(L._KEEPER) == 1,
   '6 start_keeper(0.02) starts ONE daemon thread, a second call starts nothing')
ok(len(calls) >= 3, '6 the keeper asks again and again: %d asks' % len(calls))
if L._KEEPER:
    L._KEEPER[0][1].set(); th.join(2)
ok(th is not None and not th.is_alive(), '6 its stop ends it')

# (7) the real fresh(): no latest.json yet, so it wants a snapshot; the loop asks 20 times; the child is started once (one at a time)
spec2 = importlib.util.spec_from_file_location('ll_under_test2', P); L2 = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(L2)
kids = []
class FakeKid:
    returncode = None
    def poll(self): return None
class FakeSub:
    DEVNULL = -3
    @staticmethod
    def Popen(*a, **k): kids.append(a); return FakeKid()
L2.subprocess = FakeSub
L2._keeper_loop(0.001, threading.Event(), rounds=20, ask=L2.fresh)
ok(len(kids) == 1, '7 the real fresh() asked 20 times by the loop starts the snapshot child once: %d' % len(kids))

print('KEEPER %s %d/%d' % ('PASS' if not bad else 'FAIL', ok_n, ok_n + bad)); sys.exit(1 if bad else 0)
