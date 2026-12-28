#!/usr/bin/env python3
"""mutants_intel_dash_r5_v1.py (UI seat, 31 Oct 2026; UI2 V2.22): planted bugs in the Dashboard's table specs (INTEL_FMT.tableSpec,
coinRows); each must make test_intel_dash_r5_v1.js fail. USE: python3 -B mutants_intel_dash_r5_v1.py <node> <test> <dashboard.js> <work>"""
import os, subprocess, sys
M = [
 ('number column on any number', "kind: vals.length && vals.every(num) ? 'number' : 'text'", "kind: vals.length && vals.some(num) ? 'number' : 'text'"),
 ('lacking value printed as text', "v === undefined ? null : v;", "v === undefined ? '' : v;"),
 ('page-made empty not named', "v === '' && empties[c[0]] ? { word: 'HAVE'", "false ? { word: 'HAVE'"),
 ('read_from dropped', "return { read_from: from || '', maxH: 0,", "return { read_from: '', maxH: 0,"),
 ('LIQ sorts on the short side', "var src = k === 'LIQ' ? 'LIQ_LONG' : k,", "var src = k === 'LIQ' ? 'LIQ_SHORT' : k,"),
 ('missing as zero', "o[k] = !c.missing && raw && num(raw.value) ? raw.value : {", "o[k] = !c.missing && raw && num(raw.value) ? raw.value : 0 && {"),
 ('flag never set', "o._flag = fl.length > 0;", "o._flag = false;"),
 ('reason word lost', "{ word: 'ABSENT', show: c.text, why:", "{ word: 'ABSENT', why:"),
]
def main():
    node, test, src, work = sys.argv[1:5]; os.makedirs(work, exist_ok=True)
    base = open(src, encoding='utf-8').read(); alive = 0
    for i, (name, old, new) in enumerate(M):
        if base.count(old) != 1: print('STOP mutant %r: its line is found %d times' % (name, base.count(old))); return 2
        p = os.path.join(work, 'mutant_%02d_dashboard.js' % i); open(p, 'w', encoding='utf-8').write(base.replace(old, new))
        caught = subprocess.run([node, test, p], capture_output=True, text=True).returncode != 0; alive += not caught
        print('%s mutant: %s' % ('CAUGHT' if caught else 'ALIVE ', name))
    ctl = subprocess.run([node, test, src], capture_output=True, text=True).returncode == 0
    print('MUTANTS caught %d of %d; control (the real page) %s' % (len(M) - alive, len(M), 'PASS' if ctl else 'FAIL'))
    return 0 if alive == 0 and ctl else 1
if __name__ == '__main__':
    sys.exit(main())
