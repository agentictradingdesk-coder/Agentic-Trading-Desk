#!/usr/bin/env python3
"""test_make_v10_v3.py (UI2 V2.31, UI seat, 1 Nov 2026: v2 + M5 a colour set from a value is refused (LIVE4 UI-162937 item A)
and M6 the page reads no price ladder (QUANT R24); v2 in verify/archive. V2: UI seat, 31 Oct 2026; UI2 V2.29): the served market page is the made one.
USE: python3 -B test_make_v10_v3.py <home> <out folder>     exit 0 = every check PASS
M1 tools/make_intel_v10_v3.py over static/intel_v9.html, tools/intel_v10_kit_v3.js and tools/intel_v10_shapes_v2.js makes static/intel_v10.html
   byte for byte (no hand edit)
M2 the made page draws nothing by hand, in its markup and its script (LIVE4 UI-142041: V2.28 looked only before the first script): no svg,
   no chart library call, no hand table, no size set from a value, no colour made from a value (its G14 V2 row 0 0 0 0 0), no green or red
   literal in the script; the kit loaded after the library
M3 teeth: a page edited by hand (one character) is told apart
M4 teeth of the make's own check: a block that sets a bar's width from a value, or brings the page's green back, is refused by the make
M5 teeth: a block that sets a word's colour from a value ('color:'+ or .style.color=) is refused by the make
M6 the page's script asks for no LADDER key and keeps no QUAD_C table"""
import hashlib
import os
import re
import subprocess
import sys

PAT = {'svg': re.compile(r"createElementNS\(|<svg\b|<path\b|<polyline\b|<rect\b"), 'lwc': re.compile(r"LightweightCharts\.|createChart\("),
       'table': re.compile(r"el\(\s*['\"]table['\"]|createElement\(\s*['\"]table['\"]|<table\b", re.I),
       'style': re.compile(r"(?:width|height|left|right|top|bottom)\s*:\s*['\"]\s*\+|\.style\.(?:width|height|left|right|top|bottom)\s*="),
       'shade': re.compile(r"rgba\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*['\"]|background\s*:\s*['\"]\s*\+|\.style\.background\s*=|color\s*:\s*['\"]\s*\+|\.style\.color\s*=")}
RG = re.compile(r"#26a69a|#ef5350|#089981|#f23645|38,\s*166,\s*154|239,\s*83,\s*80")


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


def main():
    home, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    made = os.path.join(out, 'intel_v10_made.html')
    mk = [sys.executable, '-B', os.path.join(home, 'tools', 'make_intel_v10_v3.py'), os.path.join(home, 'static', 'intel_v9.html')]
    kit, shp = os.path.join(home, 'tools', 'intel_v10_kit_v3.js'), os.path.join(home, 'tools', 'intel_v10_shapes_v2.js')
    r = subprocess.run(mk + [kit, shp, made], capture_output=True, text=True)
    res = []
    served = os.path.join(home, 'static', 'intel_v10.html')
    res.append(('M1 the served page is the made one', r.returncode == 0 and sha(made) == sha(served), '%s vs %s %s' % (sha(made) if r.returncode == 0 else 'NO PAGE', sha(served), r.stderr[-200:])))
    t = open(served, encoding='utf-8').read()
    counts = {k: len(p.findall(t)) for k, p in PAT.items()}
    kit_after = t.find('/static/lightweight-charts-5.2.1.standalone.production.js') < t.find('/static/u2chart.js') and t.count('/static/u2chart.js') == 1
    rg = len(RG.findall(t[t.index('<script'):]))
    res.append(('M2 no hand drawing (markup and script), no green or red, the kit loaded after the library',
                counts == {'svg': 0, 'lwc': 0, 'table': 0, 'style': 0, 'shade': 0} and rg == 0 and kit_after, '%s green/red %d kit after: %s' % (counts, rg, kit_after)))
    bent = os.path.join(out, 'intel_v10_bent.html')
    open(bent, 'w', encoding='utf-8').write(t.replace('Drag or tap an hour', 'Drag or tap an hour.', 1))
    res.append(('M3 teeth: a hand edit is told apart', sha(bent) != sha(made), ''))
    sh = open(shp, encoding='utf-8').read(); refused = []
    for i, plant in enumerate(("\nfunction planted9(v){return '<i style=\"width:'+v+'%\"></i>'}\n", "\nvar planted9='#26a69a';\n")):
        p = os.path.join(out, 'shapes_planted_%d.js' % i); open(p, 'w', encoding='utf-8').write(sh + plant)
        q = subprocess.run(mk + [kit, p, os.path.join(out, 'intel_v10_planted_%d.html' % i)], capture_output=True, text=True)
        refused.append(q.returncode != 0 and 'REFUSED' in (q.stdout + q.stderr))
    res.append(('M4 teeth: the make refuses a bar sized from a value and the page\'s green', all(refused), str(refused)))
    refused = []
    for i, plant in enumerate(("\nfunction planted8(c,t){return '<b style=\"color:'+c+'\">'+t+'</b>'}\n", "\nfunction planted7(e,c){e.style.color=c}\n")):
        p = os.path.join(out, 'shapes_colour_%d.js' % i); open(p, 'w', encoding='utf-8').write(sh + plant)
        q = subprocess.run(mk + [kit, p, os.path.join(out, 'intel_v10_colour_%d.html' % i)], capture_output=True, text=True)
        refused.append(q.returncode != 0 and 'REFUSED' in (q.stdout + q.stderr))
    res.append(('M5 teeth: the make refuses a colour set from a value', all(refused), str(refused)))
    js = t[t.index('<script'):]
    js_code = re.sub(r'/\*.*?\*/', '', js, flags=re.S)
    lad = len(re.findall(r"['\"]LADDER['\"]|\.LADDER\b", js_code)); qc = len(re.findall(r'\bQUAD_C\b', js_code))
    res.append(('M6 no LADDER key asked, no QUAD_C table', lad == 0 and qc == 0, 'LADDER %d QUAD_C %d' % (lad, qc)))
    ok = True
    for name, good, why in res:
        print('%s %s%s' % ('PASS' if good else 'FAIL', name, '' if good else ': ' + why))
        ok = ok and good
    print('MAKE V10.3 %s: %d of %d' % ('PASS' if ok else 'FAIL', sum(1 for x in res if x[1]), len(res)))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
