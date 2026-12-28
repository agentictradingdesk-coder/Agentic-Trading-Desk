#!/usr/bin/env python3
"""mutants_intel_v6_v1.py -- UI 28 Oct 2026: each mutant of static/intel_v6.html (the section 5f panels) must make check_intel_v6_v1.js FAIL.
USE: python3 -B mutants_intel_v6_v1.py <intel_v6.html> <static dir the test server serves> <base url> <INTEL json> [<HL base url>]
The served intel_v6.html is replaced by each mutant in turn and restored at the end."""
import os, subprocess, sys
SRC, STATIC, BASE, J = sys.argv[1:5]; HLB = sys.argv[5] if len(sys.argv) > 5 else ''
HERE = os.path.dirname(os.path.abspath(__file__)); dst = os.path.join(STATIC, 'intel_v6.html')
M = [("ABOVE_YESTERDAYS_HIGH:\"Broke above yesterday's high\"", "ABOVE_YESTERDAYS_HIGH:\"ABOVE_YESTERDAYS_HIGH\""),
     ("two(Math.floor(m/60))", "two(Math.round(m/60))"),
     ("(fp.v>0?'Longs paid shorts':'Shorts paid longs')", "(fp.v<0?'Longs paid shorts':'Shorts paid longs')"),
     ("(x.v>0?'net bought ':x.v<0?'net sold '", "(x.v<0?'net bought ':x.v>0?'net sold '"),
     ("S.forEach(function(s){h+='<details", "S.slice().reverse().forEach(function(s){h+='<details"),
     ("var SESS=['Asia','Europe','US','Late US']", "var SESS=['Asia','US','Europe','Late US']"),
     ("w.long>0?'longs':'shorts'", "'longs'"),
     ("function whaleMarket(){return whalePanel(", "function whaleMarket(){return comingChip();return whalePanel("),
     ("(vv.v>=0?'above':'below')", "(vv.v>=0?'below':'above')"),
     ("function xu(x){return isNum(x)?'<span class=\"num\">'+x.toFixed(1)", "function xu(x){return isNum(x)?'<span class=\"num\">'+x.toFixed(0)"),
     ("var d=M.DAYS_BACK_USED;if(!Array.isArray(d)||!d.length)return '';", "return '';"),
     ("M.BIGGEST_FOR_THEM,function(c){var x=der(c,'MOVE_VS_USUAL')", "M.BIGGEST_FOR_THEM.slice().sort(),function(c){var x=der(c,'MOVE_VS_USUAL')"),
     ("(Array.isArray(s.coins)?s.coins:[])", "(Array.isArray(s.coins)?s.coins.slice(1):[])"),
     ("high at '+hm(der(c,'DAY_HIGH_MIN').v)", "high at '+hm(der(c,'DAY_LOW_MIN').v)"),
     ("(sc.v!=null?' Sector: '+esc(sc.v)", "(sc.v==null?' Sector: '+esc(sc.v)")]
orig = open(SRC).read(); keep = open(dst).read(); k = 0
try:
    for o, n in M:
        assert orig.count(o) == 1, (orig.count(o), o[:60])
        open(dst, 'w').write(orig.replace(o, n))
        r = subprocess.run(['node', os.path.join(HERE, 'check_intel_v6_v1.js'), BASE, J, ''] + ([HLB] if HLB else []), capture_output=True, text=True)
        ok = r.returncode != 0; k += ok; print('KILLED' if ok else 'SURVIVED', o[:60], '|', (r.stdout.splitlines() or [''])[0])
finally:
    open(dst, 'w').write(keep)
print('MUTANTS %d/%d killed' % (k, len(M))); sys.exit(0 if k == len(M) else 1)
