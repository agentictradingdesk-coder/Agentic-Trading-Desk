#!/usr/bin/env python3
"""mutants_live_hist_v1.py (UI2 V2.39, UI seat, 3 Nov 2026): planted bugs in the keeper, its reader and the chart's ids; each must fail test_live_hist_v1.py.
USE: python3 -B mutants_live_hist_v1.py <home> <work>     exit 0 = every bug caught"""
import os, shutil, subprocess, sys
HOME, W = sys.argv[1:3]
LH, LC = 'code/u2_readers/live_hist.py', 'code/u2_livechart.py'
M = [(LH, "at, size = state.get(fn, 0), os.path.getsize(p)", "at, size = 0, os.path.getsize(p)"),
     (LH, "end = b.rfind(b'\\n') + 1", "end = len(b)"),
     (LH, "_, first = np.unique(a['t'], return_index=True)", "first = np.arange(len(a))"),
     (LH, "if w & WORD_VALUE:", "if False:"),
     (LH, "V.append(''); ER.append(words.get(w, 'EMPTY') if w else 'EMPTY')", "V.append(''); ER.append('EMPTY')"),
     (LH, "val = float('nan'); word = v; vw = True", "val = float('nan'); word = v; vw = False"),
     (LH, "a = a[a['c'] == n]", "a = a"),
     (LH, "(known - as_of) // 1000", "known // 1000"),
     (LH, "if len(c) != 8:", "if len(c) < 4:"),
     (LH, "return behind < 2 * CHUNK", "return True"),
     (LH, "if (t - datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8]))).days < keep_days:", "if (t - datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8]))).days < 0:"),
     (LH, "        if os.path.exists(dst):\n            continue", "        if False:\n            continue"),
     (LC, "'@MARKET' if market else ''", "''"),
     (LC, "if code.startswith(pre) and (st == 'coin') != market:", "if code.startswith(pre):"),
     (LC, "'%s · %s' % (w, p)", "'%s · %s · TEST' % (w, p)")]
caught = 0
for i, (f, old, new) in enumerate(M):
    h = os.path.join(W, 'm%d' % i)
    shutil.copytree(os.path.join(HOME, 'code'), os.path.join(h, 'code'), ignore=shutil.ignore_patterns('__pycache__', '*.pre_*'), copy_function=shutil.copyfile)
    os.makedirs(os.path.join(h, 'verify/live_hist_v1'))
    shutil.copyfile(os.path.join(HOME, 'verify/live_hist_v1/test_live_hist_v1.py'), os.path.join(h, 'verify/live_hist_v1/test_live_hist_v1.py'))
    s = open(os.path.join(h, f), encoding='utf-8').read()
    if old not in s:
        print('NOT FOUND', i, old); continue
    open(os.path.join(h, f), 'w', encoding='utf-8').write(s.replace(old, new, 1))
    rc = subprocess.run([sys.executable, '-B', os.path.join(h, 'verify/live_hist_v1/test_live_hist_v1.py'), h], capture_output=True).returncode
    caught += rc != 0
    print('%s %d %s: %s' % ('caught' if rc else 'SURVIVED', i, os.path.basename(f), old[:60]))
print('MUTANTS caught %d of %d' % (caught, len(M)))
sys.exit(0 if caught == len(M) else 3)
