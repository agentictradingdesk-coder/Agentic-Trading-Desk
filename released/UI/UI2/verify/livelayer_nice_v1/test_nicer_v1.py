#!/usr/bin/env python3
"""test_nicer_v1.py (UI, 29 Oct 2026): THE LIVE TAB'S CHILDREN START EVEN WHEN THE SERVER RUNS AT NICE 20.
Why: the UI2 server ran at nice 20 (restarted from a job at nice 15 + 'renice -n 10'); macOS os.nice(10) then raises EPERM, so every
Popen(preexec_fn=lambda: os.nice(10)) in u2_faces/livelayer.py failed and u2_livesnap / u2_livefast never started (LIVE4 09:07Z; probe J20263615).
Checks, smallest first: (1) the file: no 'lambda: os.nice' left, preexec_fn=_nicer exactly 2 times, _nicer defined once;
(2) _nicer with os.nice raising PermissionError: no raise; (3) with os.nice raising a non-OSError (ValueError): it is NOT swallowed;
(4) _nicer normal: os.nice(10) called once with 10; (5) REAL: a python at the highest nice it can reach starts a child with
preexec_fn=_nicer: rc 0 and the child prints; (6) informational: the old lambda in the same place (fails on macOS, may pass on Linux).
USE: python3 -B test_nicer_v1.py <livelayer.py>"""
import ast, os, subprocess, sys, textwrap

src = open(sys.argv[1]).read()
ok_n = bad = 0
def ok(c, m):
    global ok_n, bad
    print(('ok   ' if c else 'FAIL ') + m); ok_n += bool(c); bad += (not c)

ok('lambda: os.nice' not in src, "1 no 'lambda: os.nice' left in livelayer.py")
ok(src.count('preexec_fn=_nicer') == 2, '1 preexec_fn=_nicer used 2 times (u2_livesnap, u2_livefast): %d' % src.count('preexec_fn=_nicer'))
fn = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == '_nicer']
ok(len(fn) == 1, '1 _nicer defined once')
code = ast.get_source_segment(src, fn[0]) if fn else 'def _nicer(): pass'

class FakeOS:
    def __init__(self, exc=None): self.calls = []; self.exc = exc
    def nice(self, n):
        self.calls.append(n)
        if self.exc: raise self.exc
        return 0
def load(fake):
    g = {'os': fake}; exec(code, g); return g['_nicer']

f = FakeOS(PermissionError(1, 'Operation not permitted'))
try:
    load(f)(); ok(f.calls == [10], '2 os.nice EPERM: no raise, os.nice asked once with 10')
except Exception as e:
    ok(False, '2 os.nice EPERM raised %r' % e)
f = FakeOS(ValueError('x'))
try:
    load(f)(); ok(False, '3 a ValueError was swallowed')
except ValueError:
    ok(True, '3 a non-OSError is not swallowed')
f = FakeOS(); load(f)(); ok(f.calls == [10], '4 normal: os.nice(10) once')

child = textwrap.dedent('''
    import os, subprocess, sys
    %s
    def old(): os.nice(10)
    which = sys.argv[1]
    try:
        r = subprocess.run([sys.executable, '-c', 'print("child ran")'], preexec_fn=_nicer if which == 'new' else old, capture_output=True, text=True)
        print(which, r.returncode, r.stdout.strip())
    except Exception as e:
        print(which, 'POPEN-FAIL', type(e).__name__)
''') % textwrap.indent(code, '    ').lstrip()
def at_max(which):
    return subprocess.run(['nice', '-n', '40', sys.executable, '-c', child, which], capture_output=True, text=True)
r = at_max('new'); out = (r.stdout + r.stderr).strip()
ok(r.returncode == 0 and out.startswith('new 0 child ran'), '5 REAL at the highest nice: a child started with preexec_fn=_nicer runs: ' + out)
r = at_max('old'); print('info 6 the old lambda at the highest nice: ' + (r.stdout + r.stderr).strip() + ' (macOS: POPEN-FAIL expected)')
print('%s %d/%d' % ('PASS' if not bad else 'FAIL', ok_n, ok_n + bad)); sys.exit(1 if bad else 0)
