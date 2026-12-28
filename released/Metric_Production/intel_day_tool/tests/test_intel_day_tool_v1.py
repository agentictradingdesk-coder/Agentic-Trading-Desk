#!/usr/bin/env python3
"""this home's own tests (intel_day_tool V1.0, QUANT 30 Oct 2026): the settings render and the entry script's settings rules, on planted
files. python3 -B tests/test_intel_day_tool_v1.py   (prints N/N PASS; exit 0 only when all pass)"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HOME, 'bin'))
import render_settings_v1 as RS  # noqa: E402
RES = []


def check(name, ok, detail=''):
    RES.append(bool(ok)); print('%s %s %s' % ('PASS' if ok else 'FAIL', name, '' if ok else detail))


SP = os.path.join(HOME, 'tree', 'team', 'RESEARCH', 'tools', 'intel_dashboard', 'settings', 'intel_day_v3.json')
raw = open(SP).read()
ENV = {'INTEL_LAB_DAYS': '/x/lab_days', 'INTEL_OUT': '/x/out', 'INTEL_NEWS_ROOT': '/x/news', 'INTEL_LIVE_HL': '/x/hl'}
check('T1 the home settings hold each of the 4 tokens once and no machine path', all(raw.count(t) == 1 for t in RS.TOKENS)
      and '/Users/' not in raw and '/Volumes/' not in raw)
s = json.loads(RS.render(raw, ENV))
check('T2 render puts every value where its token was', s['lab_root'] == '/x/lab_days' and s['out_dir'] == '/x/out'
      and s['v3']['news_root'] == '/x/news' and s['v3']['live_overlay']['root'] == '/x/hl', (s['lab_root'], s['out_dir']))
try:
    RS.render(raw, dict(ENV, INTEL_NEWS_ROOT='')); ok = False
except ValueError as e:
    ok = 'INTEL_NEWS_ROOT' in str(e)
check('T3 an empty value is refused, named', ok)
try:
    RS.render(raw + ' "@OTHER@"', ENV); ok = False
except ValueError as e:
    ok = '@OTHER@' in str(e)
check('T4 a token left over is refused', ok)
with tempfile.TemporaryDirectory() as td:
    out = os.path.join(td, 's.json'); open(out, 'w').write('x')
    env = dict(os.environ, **ENV)
    p = subprocess.run([sys.executable, '-B', os.path.join(HOME, 'bin', 'render_settings_v1.py'), SP, out], env=env, capture_output=True, text=True)
    check('T5 an existing output file is refused (exit 2), untouched', p.returncode == 2 and open(out).read() == 'x', p.stdout)
    st = os.path.join(td, 'S.env'); open(st, 'w').write('PYTHON=%s\nNOPE=1\n' % sys.executable)
    p = subprocess.run(['bash', os.path.join(HOME, 'intel.sh'), 'check', st], capture_output=True, text=True)
    check('T6 intel.sh refuses an unknown settings key (exit 2)', p.returncode == 2 and 'unknown settings key NOPE' in p.stderr, p.stderr)
    open(st, 'w').write('PYTHON=%s\nOUT=%s\n' % (sys.executable, td))
    p = subprocess.run(['bash', os.path.join(HOME, 'intel.sh'), 'run', st, '20261029'], capture_output=True, text=True)
    check('T7 run refuses empty data settings before any output (exit 2)', p.returncode == 2 and not any(n.startswith('intel_') for n in os.listdir(td)), p.stderr)
print('%d/%d PASS' % (sum(RES), len(RES)))
sys.exit(0 if all(RES) else 1)
