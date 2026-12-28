#!/usr/bin/env python3
"""mutants_intel_v4_v1.py -- UI 28 Oct 2026: each mutant of static/intel_v4.html must make check_intel_v4_v1.js FAIL.
USE: python3 -B mutants_intel_v4_v1.py <intel_v4.html> <static dir the test server serves> <base url> <INTEL json>
The served intel_v4.html is replaced by each mutant in turn (twin kept) and restored at the end."""
import os, shutil, subprocess, sys
SRC, STATIC, BASE, J = sys.argv[1:5]; HERE = os.path.dirname(os.path.abspath(__file__)); dst = os.path.join(STATIC, 'intel_v4.html')
M = [("function price(x){if(x>=10000)return '$'+x.toLocaleString('en-US',{maximumFractionDigits:0});", "function price(x){if(x>=10000)return '$'+x.toLocaleString('en-US',{maximumFractionDigits:2});"),
     ("var QUAD={NEW_LONGS:'New longs',", "var QUAD={NEW_LONGS:'NEW_LONGS',"),
     ("function sparkHTML(a,b){var all=a.concat(b||[]).filter(isNum);if(all.length<2)", "function sparkHTML(a,b){var all=[];if(all.length<2)"),
     ("(INFO.sha?' · sha16 '+esc(INFO.sha):'')", "''"),
     ("if(c&&!COINS[c]){note=", "if(false){note="),
     ("var D=D0, HIST=Array.isArray(H0)?H0:[];", "var D=D0, HIST=Array.isArray(H0)?H0.slice(1):[];")]
orig = open(SRC).read(); keep = open(dst).read(); k = 0
try:
    for o, n in M:
        assert orig.count(o) == 1, o[:60]
        open(dst, 'w').write(orig.replace(o, n))
        r = subprocess.run(['node', os.path.join(HERE, 'check_intel_v4_v1.js'), BASE, J], capture_output=True, text=True)
        ok = r.returncode != 0; k += ok; print('KILLED' if ok else 'SURVIVED', o[:60], '|', (r.stdout.splitlines() or [''])[0])
finally:
    open(dst, 'w').write(keep)
print('MUTANTS %d/%d killed' % (k, len(M))); sys.exit(0 if k == len(M) else 1)
