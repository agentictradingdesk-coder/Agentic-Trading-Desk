#!/usr/bin/env python3
"""this home's own tests (hl_live_day_tool V1.0, QUANT 30 Oct 2026): the settings render and the entry script's settings rules, on planted
files. python3 -B tests/test_hl_live_day_tool_v1.py   (prints N/N PASS; exit 0 only when all pass)"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HOME, 'bin'))
import render_settings_v1 as RS  # noqa: E402
RES = []


def check(name, ok, detail=''):
    RES.append(bool(ok)); print('%s %s %s' % ('PASS' if ok else 'FAIL', name, '' if ok else detail))


SP = os.path.join(HOME, 'tree', 'team', 'RESEARCH', 'tools', 'hl_live_day', 'settings', 'hl_live_day_v1.json')
raw = open(SP).read()
ENV = {'HLT_' + k: '/x/' + k.lower() for k in RS.SCALARS}; ENV.update(HLT_TEST_ROOTS='/t1:/t2', HLT_BLOCKED_ROOTS='/b1:/b2:/b3')
check('T1 the home settings are JSON, hold every token and no machine path', json.loads(raw) and all(('@%s@' % k) in raw for k in RS.SCALARS)
      and '["@TEST_ROOTS@"]' in raw and '["@BLOCKED_ROOTS@"]' in raw and '/Users/' not in raw and '/Volumes/' not in raw)
s = json.loads(RS.render(raw, ENV))
check('T2 render: scalars, the FORMAT file under LAB_DAYS, the two lists', s['raw_root'] == '/x/hl_raw' and s['store_root'] == '/x/live_hl'
      and s['format_from'] == '/x/lab_days/FORMAT.json' and s['coins_root'] == '/x/lab_days' and s['gate_file'] == '/x/gate'
      and s['test_roots'] == ['/t1', '/t2'] and s['blocked_roots'] == ['/b1', '/b2', '/b3'], s)
for k in ('HLT_GATE', 'HLT_BLOCKED_ROOTS'):
    try:
        RS.render(raw, dict(ENV, **{k: ''})); ok = False
    except ValueError as e:
        ok = k in str(e)
    check('T3 an empty %s is refused, named' % k, ok)
try:
    RS.render(raw.replace('"streams"', '"x": "@OTHER@", "streams"'), ENV); ok = False
except ValueError as e:
    ok = '@OTHER@' in str(e)
check('T4 a token left over is refused', ok)
with tempfile.TemporaryDirectory() as td:
    st = os.path.join(td, 'S.env'); open(st, 'w').write('PYTHON=%s\nNOPE=1\n' % sys.executable)
    p = subprocess.run(['bash', os.path.join(HOME, 'hl.sh'), 'check', st], capture_output=True, text=True)
    check('T5 hl.sh refuses an unknown settings key (exit 2)', p.returncode == 2 and 'unknown settings key NOPE' in p.stderr, p.stderr)
    open(st, 'w').write('PYTHON=%s\nOUT=%s\n' % (sys.executable, td))
    p = subprocess.run(['bash', os.path.join(HOME, 'hl.sh'), 'run', st, '20261029'], capture_output=True, text=True)
    check('T6 run refuses empty data settings before any output (exit 2)', p.returncode == 2 and not any(n.startswith('hl_') for n in os.listdir(td)), p.stderr)
print('%d/%d PASS' % (sum(RES), len(RES)))
sys.exit(0 if all(RES) else 1)
