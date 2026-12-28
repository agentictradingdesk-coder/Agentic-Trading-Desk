#!/usr/bin/env python3
"""mutants_u2_settings_v1.py -- UI 28 Oct 2026: each mutant of code/u2_settings.py must make test_u2_settings_v1.py FAIL.
Run: python3 -B mutants_u2_settings_v1.py <u2_settings.py>"""
import os, shutil, subprocess, sys, tempfile
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
M = [("    if unknown:\n", "    if False:\n"), ("    if missing:\n", "    if False:\n"),
     ("if not isinstance(v, str) or not os.path.isabs(v):", "if not isinstance(v, str):"),
     ("        if environ.get(k):\n", "        if False:\n"), ("        if environ.get(k):\n", "        if k in environ:\n"),
     ("    path = path or environ.get('U2_SETTINGS') or DEFAULT", "    path = path or DEFAULT")]
k = 0
for o, n in M:
    s = open(SRC).read(); assert s.count(o) == 1, o
    d = tempfile.mkdtemp(); os.makedirs(os.path.join(d, 'code')); os.makedirs(os.path.join(d, 'settings'))
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(SRC)), '..', 'settings', 'ui2_settings.json'), os.path.join(d, 'settings'))
    f = os.path.join(d, 'code', 'u2_settings.py'); open(f, 'w').write(s.replace(o, n))
    r = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'test_u2_settings_v1.py'), f], capture_output=True, text=True); shutil.rmtree(d)
    ok = r.returncode != 0; k += ok; print('KILLED' if ok else 'SURVIVED', repr(o[:60]))
print('MUTANTS %d/%d killed' % (k, len(M))); sys.exit(0 if k == len(M) else 1)
