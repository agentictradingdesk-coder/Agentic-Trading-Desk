#!/usr/bin/env python3
"""test_keep_v1.py: planted cases for ll_keep_v1, a real copy in a temporary folder. python3 -B test_keep_v1.py <home code>"""
import os, shutil, subprocess, sys, tempfile, time
code = sys.argv[1]; bad = 0; K = os.path.join(code, 'll_keep_v1.py')
def ok(n, c):
    global bad
    print(('ok   ' if c else 'FAIL ') + n); bad += not c
old = 'day=' + time.strftime('%Y%m%d', time.gmtime(time.time() - 5 * 86400)); new = 'day=' + time.strftime('%Y%m%d', time.gmtime())
def world(t):
    r = os.path.join(t, 'export'); os.makedirs(os.path.join(r, old)); os.makedirs(os.path.join(r, new)); os.makedirs(os.path.join(r, 'other'))
    for d in (old, new, 'other'):
        open(os.path.join(r, d, 'a.tsv'), 'w').write(d)
    return r
def run(*a, pre=''):
    return subprocess.run([sys.executable, '-B', '-c', pre + "import runpy,sys; sys.argv=['k']+%r; runpy.run_path(%r, run_name='__main__')" % (list(a), K)], capture_output=True, text=True)
with tempfile.TemporaryDirectory() as t:
    r = world(t); arch = os.path.join(t, 'arch'); x = run(arch, r)
    ok('old day moved and readable', open(os.path.join(arch, 'export', old, 'a.tsv')).read() == old and not os.path.exists(os.path.join(r, old)))
    ok('new day stays', os.path.exists(os.path.join(r, new)))
    ok('a folder not named day= stays', os.path.exists(os.path.join(r, 'other')))
with tempfile.TemporaryDirectory() as t:
    r = world(t); x = run(os.path.join(t, 'nodrive', 'arch'), r)
    ok('missing drive moves nothing', os.path.exists(os.path.join(r, old)) and 'nothing moved' in x.stdout)
with tempfile.TemporaryDirectory() as t:
    r = world(t); arch = os.path.join(t, 'arch'); os.makedirs(os.path.join(arch, 'export', old)); x = run(arch, r)
    ok('already in the archive: both left', os.path.exists(os.path.join(r, old)))
with tempfile.TemporaryDirectory() as t:
    r = world(t); arch = os.path.join(t, 'arch')
    corrupt = "import shutil; _c = shutil.copytree\ndef f(a, b):\n    _c(a, b); open(b + '/a.tsv', 'r+').write('X')\nshutil.copytree = f\n"
    x = run(arch, r, pre=corrupt)
    ok('a copy that reads back different: the Mac copy stays', os.path.exists(os.path.join(r, old, 'a.tsv')) and open(os.path.join(r, old, 'a.tsv')).read() == old and 'differs' in x.stdout)
print('UNITS', 'PASS' if not bad else 'FAIL %d' % bad); sys.exit(3 if bad else 0)
