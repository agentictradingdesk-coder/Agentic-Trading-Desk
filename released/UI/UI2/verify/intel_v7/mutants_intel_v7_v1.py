#!/usr/bin/env python3
"""mutants_intel_v7_v1.py -- UI 28 Oct 2026: each mutant of static/intel_v7.html (the 8-section layout) must make check_intel_v7_v1.js FAIL.
USE: python3 -B mutants_intel_v7_v1.py <intel_v7.html> <static dir the test server serves> <base url> <INTEL json> [<HL base url>]
The served intel_v7.html is replaced by each mutant in turn and restored at the end."""
import os, subprocess, sys
SRC, STATIC, BASE, J = sys.argv[1:5]; HLB = sys.argv[5] if len(sys.argv) > 5 else ''
HERE = os.path.dirname(os.path.abspath(__file__)); dst = os.path.join(STATIC, 'intel_v7.html')
M = [("['Whales most long','HL_WHALES_LONG',gap]", "['Whales most long','HL_WHALES_LONG',crowd]"),
     ("var s=cell(c,'HL_TOP100_LONG'),a=der(c,'HL_ACCTS_LONG_SHARE');", "var s=der(c,'HL_ACCTS_LONG_SHARE'),a=der(c,'HL_ACCTS_LONG_SHARE');"),
     ("['Whales buying','HL_WHALES_BUYING',net]", "['Whales buying','HL_WHALES_BUYING',gap]"),
     ("oi=mcell('HL_OI_USD')", "oi=mcell('HL_WHALE_NET')"),
     ("n0(la)+' / '+n0(sa)", "n0(sa)+' / '+n0(la)"),
     ("[/^Futures vs spot, funding and the book$/,'positioning']", "[/^Futures vs spot, funding and the book$/,'flows']"),
     (".top{z-index:30}", ".top{z-index:5}"),
     ("['positioning','Positioning','Who was in, and how crowded?'],['flows','Flows','Who was aggressive, and how thick was the book?']",
      "['flows','Flows','Who was aggressive, and how thick was the book?'],['positioning','Positioning','Who was in, and how crowded?']"),
     ("['why','Why','What news moved it?'],['risk','Into the next day',", "['risk','Into the next day',"),
     ("var GALIAS={next:'risk'};", "var GALIAS={};"),
     ("function closeAt(){return dayWords(D.day)+' 24:00 UTC'}", "function closeAt(){return 'now'}"),
     ("'<span class=\"num\">Daily report: '+dayWords(D.day)+', 00:00-24:00 UTC'", "'<span class=\"num\">'+dayWords(D.day)+''"),
     ("<span class=\"ut\">Unusual on '+esc(dayWords(D.day))+'</span>", "<span class=\"ut\">Unusual today</span>"),
     ("[/^What was scheduled after the day\\?/,'risk'],", ""),
     ("var xs=U.v.slice(0,5).map(", "var xs=U.v.slice(1,6).map("),
     ("esc(x&&x.text||'Unusual')", "esc(x&&x.key||'Unusual')"),
     ("var sc=x&&(GALIAS[x.section]||x.section),go=GIDS.indexOf(sc)>=0?sc:'brief';", "var go='brief';"),
     ("U=c?der(c,'UNUSUAL_TODAY'):plain('UNUSUAL_TODAY');", "U=c?der(c,'UNUSUAL'):plain('BIGGEST_FOR_THEM');"),
     ("'<span class=\"mute\">Nothing unusual vs its usual days.</span>'", "''"),
     ("[/^Sectors$/,'move']", "[/^Sectors$/,'pos']"),
     ("[/^Key levels$/,'risk'],", ""),
     ("var COLLAPSE=[/^Which coins moved when\\?/,/^All coins$/];", "var COLLAPSE=[];"),
     ("var ESTIM=[/^Where were the forced orders\\?/,/^Forced orders through the day$/];", "var ESTIM=[];"),
     ("function splitTwo(sec){var two=", "function splitTwo(sec){return [sec];var two="),
     ("function go(id){var t=$('g-'+id);if(t)", "function go(id){var t=null;if(t)"),
     (".secbar{position:sticky;top:0;", ".secbar{position:static;top:0;"),
     ("b.classList.toggle('on',b.getAttribute('data-go')===e.target.id.slice(2))", "b.classList.toggle('on',false)"),
     ("S[i].coins.indexOf(c)>=0", "S[i].coins.indexOf(c)>0"),
     ("xs.splice(k>=0?k:xs.length,0,u.firstChild)", "xs.splice(xs.length,0,u.firstChild)"),
     ("arrange(c);", "")]
orig = open(SRC).read(); keep = open(dst).read(); k = 0
try:
    for o, n in M:
        assert orig.count(o) == 1, (orig.count(o), o[:60])
        open(dst, 'w').write(orig.replace(o, n))
        r = subprocess.run(['node', os.path.join(HERE, 'check_intel_v7_v1.js'), BASE, J, ''] + ([HLB] if HLB else []), capture_output=True, text=True)
        ok = r.returncode != 0; k += ok; print('KILLED' if ok else 'SURVIVED', o[:60], '|', (r.stdout.splitlines() or [''])[0])
finally:
    open(dst, 'w').write(keep)
print('MUTANTS %d/%d killed' % (k, len(M))); sys.exit(0 if k == len(M) else 1)
