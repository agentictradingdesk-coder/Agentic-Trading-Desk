#!/usr/bin/env python3
"""mutants_live_metrics_v1.py (UI2 V2.35, UI seat, 2 Nov 2026): planted bugs in the new code; each must fail a test. USE: python3 -B mutants_live_metrics_v1.py <node> <home> <work>   exit 0 = every bug caught"""
import os, shutil, subprocess, sys
NODE, HOME, W = sys.argv[1:4]
LC, LE, JS = 'code/u2_readers/live_cadence.py', 'code/u2_readers/live_export.py', 'static/livemetrics.js'
M = [(LC, "'LATE' if since_arrival_s > cadence_s + ALLOW_S else 'ON_TIME'", "'LATE' if since_arrival_s > cadence_s else 'ON_TIME'"),
     (LC, "'LATE' if since_arrival_s > cadence_s + ALLOW_S else 'ON_TIME'", "'ON_TIME'"),
     (LC, "if cadence_s is None:\n        return 'NO_CADENCE'", "if cadence_s is None:\n        cadence_s = 1"),
     (LC, "(b - a) // cadence_us - (0 if (b - a) % cadence_us else 1)", "(b - a) // cadence_us"),
   # left out: > to >= is equivalent, a gap of exactly one cadence counts 0 either way
     (LC, "k = (c[0], c[1], as_of, side, c[7])\n        if k in seen:", "k = (c[0], c[1], as_of, side, c[7])\n        if False:"),
     (LC, "if len(c) != 8:\n            continue\n        try:\n            as_of, known, side", "if len(c) < 4:\n            continue\n        try:\n            as_of, known, side"),
     (LC, "if len(c) != 8:\n            continue\n        try:\n            as_of, known = int", "if len(c) < 4:\n            continue\n        try:\n            as_of, known = int"),
     (LC, "(r[1] - r[0]) / 1e6 for r in rs", "(r[0] - r[0]) / 1e6 for r in rs"),
     (LC, "state_of(since, cad), 'compute_ms'", "state_of(age, cad), 'compute_ms'"),
     (LC, "if cad and now - coin_arr / 1e6 > cad + ALLOW_S:", "if False:"),
     (LC, "r = max(rs, key=lambda x: x[0])", "r = min(rs, key=lambda x: x[0])"),
     (LC, "'value': value_word(r[2])", "'value': float(r[2])"),
     (LC, "if v != CONTRACT_VERSION:", "if False:"),
     (LC, "return [os.environ.get('U2_LIVE_EXPORT', '')] + more", "return [os.environ.get('U2_LIVE_EXPORT', '')]"),
     (LC, "new = max(new, coin_new)", "new = coin_new"),
     (LC, "c if c else listed.get(code, rest)", "c"),
     (LC, "c if c else listed.get(code, rest)", "rest"),
     (LC, "k = (c[0], c[1], as_of)\n        if k in seen:", "k = (c[0], c[1], as_of)\n        if False:"),
     (LC, "tot[t] = tot.get(t, 0.0) + ms", "tot[t] = ms"),
     (LC, "sum(x > 1000 for x in v)", "0"),
     (LC, "if r[2] == 'NaN':", "if False:"),
   # left out: if code and store != 'inputs' to if code: the inputs block replaces coins next, the same answer
     (LC, "'empty_reason': r[4] if len(r) > 4 else ''", "'empty_reason': ''"),
     (LC, "merge(rows, parse_inputs(tail_lines(p, take), seen))", "merge(rows, parse(tail_lines(p, take), seen))"),
     (JS, "test ? 'New inputs, top 52 coins' : 'Live layer metrics'", "'Live layer metrics'"),
     (JS, "title: 'Compute time per tick, by producer'", "title: 'TEST · Compute time per tick, by producer'"),
     (JS, "show: r.empty_reason || 'no value'", "show: 'no value'"),
     (JS, "st === 'LATE' ? 'crit' : null", "null"),
     (JS, "st === 'LATE' ? '⚠ LATE'", "st === 'LATE' ? '✓ on time'"),
     (JS, "r.side === 1 ? '▲ up'", "r.side === 1 ? '▼ down'"),
     (JS, "s >= 60 ? (s / 60) + ' min'", "s >= 60 ? s + ' min'"),
     (JS, "value: r.value == null ? { word: 'ABSENT'", "value: r.value === 'x' ? { word: 'ABSENT'"),
     (JS, "show: 'see compute table'", "show: 'x'")]
caught = 0
for i, (f, old, new) in enumerate(M):
    h = os.path.join(W, 'm%d' % i)
    for d in ('code/u2_readers', 'static', 'verify/live_metrics_v1', 'contracts'):
        os.makedirs(os.path.join(h, d), exist_ok=True)
    for rel in (LC, LE, 'code/u2_readers/common.py', 'code/u2_readers/__init__.py', 'contracts/live_inputs.json', JS, 'static/u2chart.js', 'verify/live_metrics_v1/test_cadence_v1.py', 'verify/live_metrics_v1/test_livemetrics_v1.js'):
        shutil.copyfile(os.path.join(HOME, rel), os.path.join(h, rel))
    s = open(os.path.join(h, f), encoding='utf-8').read()
    if old not in s:
        print('NOT FOUND', i, old); continue
    open(os.path.join(h, f), 'w', encoding='utf-8').write(s.replace(old, new, 1))
    a = subprocess.run([sys.executable, '-B', os.path.join(h, 'verify/live_metrics_v1/test_cadence_v1.py'), h], capture_output=True).returncode
    b = subprocess.run([NODE, os.path.join(h, 'verify/live_metrics_v1/test_livemetrics_v1.js'), os.path.join(h, 'static/u2chart.js'), os.path.join(h, 'static/livemetrics.js')], capture_output=True).returncode
    got = (a, b) != (0, 0); caught += got
    print('%s %d %s: %s' % ('caught' if got else 'SURVIVED', i, os.path.basename(f), old[:60]))
print('MUTANTS caught %d of %d' % (caught, len(M)))
sys.exit(0 if caught == len(M) else 3)
