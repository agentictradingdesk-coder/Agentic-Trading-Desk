#!/usr/bin/env python3
"""mutants_intel_v5_v1.py -- UI 28 Oct 2026: each mutant of static/intel_v5.html must make check_intel_v5_v1.js FAIL.
USE: python3 -B mutants_intel_v5_v1.py <intel_v5.html> <static dir the test server serves> <base url> <INTEL json> <HL base url>
The served intel_v4.html is replaced by each mutant in turn (twin kept) and restored at the end."""
import os, shutil, subprocess, sys
SRC, STATIC, BASE, J, HLB = sys.argv[1:6]; HERE = os.path.dirname(os.path.abspath(__file__)); dst = os.path.join(STATIC, 'intel_v5.html')
M = [("function price(x){if(x>=10000)return '$'+x.toLocaleString('en-US',{maximumFractionDigits:0});", "function price(x){if(x>=10000)return '$'+x.toLocaleString('en-US',{maximumFractionDigits:2});"),
     ("var QUAD={NEW_LONGS:'New longs',", "var QUAD={NEW_LONGS:'NEW_LONGS',"),
     ("function sparkHTML(a,b){var all=a.concat(b||[]).filter(isNum);if(all.length<2)", "function sparkHTML(a,b){var all=[];if(all.length<2)"),
     ("(INFO.sha?' · sha16 '+esc(INFO.sha):'')", "''"),
     ("if(c&&!COINS[c]){note=", "if(false){note="),
     ("var D=D0, HIST=Array.isArray(H0)?H0:[];", "var D=D0, HIST=Array.isArray(H0)?H0.slice(1):[];"),
     ("return nt.v<0?'<span class=\"down\">▼ Takers sold", "return nt.v>0?'<span class=\"down\">▼ Takers sold"),
     ("for(var i=L.pct.length-1;i>=0;i--)h+=row('up',i);", "for(var i=0;i<L.pct.length;i++)h+=row('up',i);"),
     ("esc(minus?w.replace(/, minus$/,'')+' of its negative values':w+' of its 14 days')", "esc(w)"),
     ("function hlUnavailable(){var om=D.optional_missing;return Array.isArray(om)&&om.some(function(k){return /^HL_/.test(k)})}", "function hlUnavailable(){return false}"),
     ("(fg.v<0?'less':'more')", "(fg.v<0?'more':'less')"),
     ("var pos=(Math.max(-1,Math.min(1,x.v))+1)/2*100;", "var pos=50;x={v:-x.v};"),
     ("if(!n||!isNum(n.count)||!n.count)return '';", "return '';")]
orig = open(SRC).read(); keep = open(dst).read(); k = 0
try:
    for o, n in M:
        assert orig.count(o) == 1, o[:60]
        open(dst, 'w').write(orig.replace(o, n))
        r = subprocess.run(['node', os.path.join(HERE, 'check_intel_v5_v1.js'), BASE, J, '', HLB], capture_output=True, text=True)
        ok = r.returncode != 0; k += ok; print('KILLED' if ok else 'SURVIVED', o[:60], '|', (r.stdout.splitlines() or [''])[0])
finally:
    open(dst, 'w').write(keep)
print('MUTANTS %d/%d killed' % (k, len(M))); sys.exit(0 if k == len(M) else 1)
