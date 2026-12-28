#!/usr/bin/env python3
"""test_make_v10_v1.py (UI seat, 31 Oct 2026; UI2 V2.28, refactor R5, the charts): the served market page is the made one.
USE: python3 -B test_make_v10_v1.py <home> <out folder>     exit 0 = every check PASS
M1 tools/make_intel_v10_v1.py over static/intel_v9.html and tools/intel_v10_kit_v1.js makes static/intel_v10.html byte for byte (no hand edit)
M2 the made page draws nothing by hand: no svg, no chart library call, no hand table (its G14 row 0 0 0) and loads the kit after the library
M3 teeth: a page edited by hand (one character) is told apart"""
import hashlib
import os
import re
import subprocess
import sys

PAT = {'svg': re.compile(r"createElementNS\(|<svg\b|<path\b|<polyline\b|<rect\b"), 'lwc': re.compile(r"LightweightCharts\.|createChart\("),
       'table': re.compile(r"el\(\s*['\"]table['\"]|createElement\(\s*['\"]table['\"]|<table\b", re.I)}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main():
    home, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    made = os.path.join(out, 'intel_v10_made.html')
    r = subprocess.run([sys.executable, '-B', os.path.join(home, 'tools', 'make_intel_v10_v1.py'), os.path.join(home, 'static', 'intel_v9.html'),
                        os.path.join(home, 'tools', 'intel_v10_kit_v1.js'), made], capture_output=True, text=True)
    res = []
    served = os.path.join(home, 'static', 'intel_v10.html')
    res.append(('M1 the served page is the made one', r.returncode == 0 and sha(made) == sha(served), '%s vs %s %s' % (sha(made) if r.returncode == 0 else 'NO PAGE', sha(served), r.stderr[-200:])))
    t = open(served, encoding='utf-8').read()
    counts = {k: len(p.findall(t)) for k, p in PAT.items()}
    kit_after = t.find('/static/lightweight-charts-5.2.1.standalone.production.js') < t.find('/static/u2chart.js') and t.count('/static/u2chart.js') == 1
    res.append(('M2 no hand drawing, the kit loaded after the library', counts == {'svg': 0, 'lwc': 0, 'table': 0} and kit_after, '%s kit after: %s' % (counts, kit_after)))
    bent = os.path.join(out, 'intel_v10_bent.html')
    open(bent, 'w', encoding='utf-8').write(t.replace('Drag or tap an hour', 'Drag or tap an hour.', 1))
    res.append(('M3 teeth: a hand edit is told apart', sha(bent) != sha(made), ''))
    ok = True
    for name, good, why in res:
        print('%s %s%s' % ('PASS' if good else 'FAIL', name, '' if good else ': ' + why))
        ok = ok and good
    print('MAKE V10 %s: %d of %d' % ('PASS' if ok else 'FAIL', sum(1 for x in res if x[1]), len(res)))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
