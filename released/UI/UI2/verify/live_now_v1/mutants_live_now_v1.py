#!/usr/bin/env python3
"""mutants_live_now_v1.py (UI2 V2.38, UI seat, 3 Nov 2026): planted bugs in the new code; each must fail a test. USE: python3 -B mutants_live_now_v1.py <node> <home> <work>   exit 0 = every bug caught"""
import os, shutil, subprocess, sys
NODE, HOME, W = sys.argv[1:4]
LN, JS = 'code/u2_readers/live_now.py', 'static/livenow.js'
M = [(LN, "if coin != who:", "if False:"),
     (LN, "if k in seen:", "if False:"),
     (LN, "if as_of > o[0]:", "if True:"),
     (LN, "if len(c) != 8:", "if len(c) < 4:"),
     (LN, "(c if c else listed.get(code, rest))", "c"),
     (LN, "since = round(now - r[1] / 1e6, 1)", "since = round(now - r[0] / 1e6, 1)"),
     (LN, "return '%s %s' % (part, fam), label", "return part, label"),
     (LN, "return ('.'.join(p[:2]) if p[0] == 'X1' else p[0]), ''", "return p[0], ''"),
     (LN, "key=lambda x: (-x['late'], x['group'])", "key=lambda x: x['group']"),
     (LN, "if text in ('NaN', ''):\n        return None", "if False:\n        return None"),
     (LN, "except ValueError:\n        return text", "except ValueError:\n        return None"),
     (LN, "x['empty'] += r['value'] is None", "x['empty'] += 0"),
     (LN, "(('coin_rows', coin_rows), ('market_rows', mkt_rows))", "(('coin_rows', coin_rows), ('market_rows', coin_rows))"),
     (LN, "return label or short", "return short"),
     (LN, "rows = [dict(zip(head, r)) for r in lines[1:] if len(r) == len(head)]", "rows = []"),
     (JS, "if (!rows.length) return 'Gaps today: none written';", "if (rows.length) return 'Gaps today: none written';"),
     (JS, "r.late ? 'crit' : null", "null"),
     (JS, "g.group === picked ? '▾' : '▸'", "'▸'"),
     (JS, "show: r.empty_reason || 'no value'", "show: 'no value'"),
     (JS, "st === 'LATE' ? '⚠ LATE'", "st === 'LATE' ? '✓ on time'"),
     (JS, "return 'New live metrics: ' + a.coin", "return 'TEST · New live metrics: ' + a.coin"),
     (JS, "s >= 60 ? (s / 60) + ' min'", "s >= 60 ? s + ' min'")]
M = [m for m in M if m[1] != "return label or short"] + [(LN, "'name': label or short", "'name': short")]
caught = 0
for i, (f, old, new) in enumerate(M):
    h = os.path.join(W, 'm%d' % i)
    for d in ('code/u2_readers', 'static', 'verify/live_now_v1', 'contracts'):
        os.makedirs(os.path.join(h, d), exist_ok=True)
    for rel in (LN, 'code/u2_readers/live_cadence.py', 'code/u2_readers/live_export.py', 'code/u2_readers/common.py', 'code/u2_readers/__init__.py', 'contracts/live_inputs.json', JS, 'static/u2chart.js',
                'verify/live_now_v1/test_live_now_v1.py', 'verify/live_now_v1/test_livenow_v1.js'):
        shutil.copyfile(os.path.join(HOME, rel), os.path.join(h, rel))
    s = open(os.path.join(h, f), encoding='utf-8').read()
    if old not in s:
        print('NOT FOUND', i, old); continue
    open(os.path.join(h, f), 'w', encoding='utf-8').write(s.replace(old, new, 1))
    a = subprocess.run([sys.executable, '-B', os.path.join(h, 'verify/live_now_v1/test_live_now_v1.py'), h], capture_output=True).returncode
    b = subprocess.run([NODE, os.path.join(h, 'verify/live_now_v1/test_livenow_v1.js'), os.path.join(h, 'static/u2chart.js'), os.path.join(h, 'static/livenow.js')], capture_output=True).returncode
    got = (a, b) != (0, 0); caught += got
    print('%s %d %s: %s' % ('caught' if got else 'SURVIVED', i, os.path.basename(f), old[:60]))
print('MUTANTS caught %d of %d' % (caught, len(M)))
sys.exit(0 if caught == len(M) else 3)
