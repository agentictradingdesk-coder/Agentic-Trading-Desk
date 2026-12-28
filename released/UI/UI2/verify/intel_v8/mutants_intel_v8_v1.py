#!/usr/bin/env python3
"""mutants_intel_v8_v1.py -- UI 28 Oct 2026: each mutant of static/intel_v8.html (the V8 daily report) must make check_intel_v8_v1.js FAIL.
USE: python3 -B mutants_intel_v8_v1.py <intel_v8.html> <static dir the test server serves> <base url> <INTEL json> [<HL base url>]
The served intel_v8.html is replaced by each mutant in turn and restored at the end."""
import os, subprocess, sys
SRC, STATIC, BASE, J = sys.argv[1:5]; HLB = sys.argv[5] if len(sys.argv) > 5 else ''
HERE = os.path.dirname(os.path.abspath(__file__)); dst = os.path.join(STATIC, 'intel_v8.html')
M = [("hookBuckets();hook14(c);explain8();", "hookBuckets();hook14(c);"),
     ("var top=vals.slice(0,3),bot=vals.slice(-3).reverse();", "var top=vals.slice(-3),bot=vals.slice(0,3);"),
     ("return n>0?'<span class=\"t\">+'+n+' more at '", "return n<0?'<span class=\"t\">+'+n+' more at '"),
     ("one=vs.length&&(vs.every(function(v){return v>0})", "one=false&&(vs.every(function(v){return v>0})"),
     ("mcell('BN_RETAIL_NET'),mcell('BN_FLOW_EDGE')", "mcell('BN_RETAIL_NET'),mcell('BN_RETAIL_NET')"),
     ("der(c,'BN_RETAIL_NET'),der(c,'BN_FLOW_EDGE')", "der(c,'BN_RETAIL_NET'),der(c,'BN_WHALE_NET')"),
     ("</b> in funding over the day'}", "</b> in funding'}"),
     ("mid=!big&&T.w>30&&T.h>15;if(!big&&!mid)small.push(k);", "mid=!big&&T.w>30&&T.h>15;"),
     ("mid=!big&&T.w>30&&T.h>15;", "mid=!big&&T.w>3&&T.h>1.5;"),
     ("'<ol class=\"hl8\">'+H.map(", "'<ol class=\"hl8\">'+H.slice().reverse().map("),
     ("[['Longs forced out',G('LIQ_LONG')", "[['Longs forced out',G('LIQ_SHORT')"),
     ("return {k:k,w:der(k,'OI_USD').v}}).sort(", "return {k:k,w:1}}).sort("),
     ("return r>0?'rgba(91,157,255,'+a+')':'rgba(255,138,61,'+a+')'}", "return r<0?'rgba(91,157,255,'+a+')':'rgba(255,138,61,'+a+')'}"),
     ("var n=isNum(b.n)?b.n:null,", "var n=isNum(b.n)?b.n+1:null,"),
     ("['Whales (over $1M)','HL_WHALE_NET']].map(", "['Whales (over $1M)','HL_LARGE_NET']].map("),
     ("if(!c)b+='<div class=\"lists\" style=\"margin-top:18px\">'", "if(false)b+='<div class=\"lists\" style=\"margin-top:18px\">'"),
     ("'<span class=\"gc'+(i===HIST.length-1?' rep':'')", "'<span class=\"gc'+(i===0?' rep':'')"),
     ("D14T=+b.dataset.i;", "D14T=D14T;"),
     ("['why','Why','What news moved it?'],\n  ['drove','Who drove it'", "['drove','Who drove it'"),
     ("[/^Sectors$/,'when']", "[/^Sectors$/,'day']"),
     ("var GALIAS8={next:'risk',move:'when',positioning:'drove',flows:'drove',brief:'day'};", "var GALIAS8={};"),
     ("<summary>About this report (source file)</summary>", "<summary>About this report (source file)</summary></details>"),
     ("page.appendChild(add(glossary8()));", ""),
     (".replace(/_proxy$/,'')", ".replace(/_xproxy$/,'')"),
     ("' (sector list, not reviewed).'", "' (QUANT\\'s list, not reviewed).'"),
     ("['Top 100 most long','HL_WHALES_LONG',gap]", "['Whales most long','HL_WHALES_LONG',gap]"),
     ("extra.push(add(forced8(c)),add(days14_8(c)),add(unusual8(c)));", "extra.push(add(forced8(c)),add(unusual8(c)));"),
     ("hookHeat();arrange8(c);", "hookHeat();"),
     (".top{z-index:30}", ".top{z-index:5}")]
orig = open(SRC).read(); keep = open(dst).read(); k = 0
try:
    for o, n in M:
        assert orig.count(o) == 1, (orig.count(o), o[:60])
        open(dst, 'w').write(orig.replace(o, n))
        r = subprocess.run(['node', os.path.join(HERE, 'check_intel_v8_v1.js'), BASE, J, ''] + ([HLB] if HLB else []), capture_output=True, text=True)
        ok = r.returncode != 0; k += ok; print('KILLED' if ok else 'SURVIVED', o[:60], '|', (r.stdout.splitlines() or [''])[0], flush=True)
finally:
    open(dst, 'w').write(keep)
print('MUTANTS %d/%d killed' % (k, len(M))); sys.exit(0 if k == len(M) else 1)
