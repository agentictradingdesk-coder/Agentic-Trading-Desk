#!/usr/bin/env python3
"""mutants_intel_v10_v1.py (UI seat, 31 Oct 2026; UI2 V2.28): planted bugs in the V10 block (tools/intel_v10_kit_v1.js); each page is made by
make_intel_v10_v1.py into <harness static>/intel_v10_m.html and must make check_intel_v10_v1.js or text_eq_v10_v1.js fail; the real block passes.
USE: python3 -B mutants_intel_v10_v1.py <make_intel_v10_v1.py> <intel_v9.html> <intel_v10_kit_v1.js> <harness static> <base url> <INTEL json> <node>"""
import os, subprocess, sys

M = [
 ('the forced tile loses the shorts', "U2C.spark(null,{series:[{values:a,role:'bleed'},{values:b,role:'money'}],why:why})", "U2C.spark(a,{why:why})"),
 ('the table sorted the wrong way', "var SORT={i:1,dir:-1},FILTER='';", "var SORT={i:1,dir:1},FILTER='';"),
 ('the table capped at 15', "rows:xs.map(function(c){var r={coin:c};", "rows:xs.slice(0,15).map(function(c){var r={coin:c};"),
 ('the top 3 not named', "fmt:pc,edgeName:k+(isNum(lv)?' '+pc(lv):''),prov:src})});", "fmt:pc,prov:src})});"),
 ('the coin readout not at the last hour', "var h=U2C.timeChart(el,{fixed:true,readLast:true,readLabel:hourWords,height:620,", "var h=U2C.timeChart(el,{fixed:true,readLabel:hourWords,height:620,"),
 ('the CVD on the right scale', "{id:'cv',name:'CVD',kind:'line',role:'ink',width:1,pane:4,scale:'left',points:hp(CV)", "{id:'cv',name:'CVD',kind:'line',role:'ink',width:1,pane:4,points:hp(CV)"),
 ('the pane titles dropped', "paneTitles:['','Forced orders, $ an hour (shorts up, longs down)','Open interest, coins',", "paneTitles0:['','Forced orders, $ an hour (shorts up, longs down)','Open interest, coins',"),
 ('the tile words changed', "'</span><span>'+d0+' to '+d1+'</span></div>'}", "'</span><span>'+d0+' - '+d1+'</span></div>'}"),
]


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).returncode


def main():
    make, v9, blk, static, base, intel, node = sys.argv[1:8]
    here = os.path.dirname(os.path.abspath(__file__))
    chk, teq = os.path.join(here, 'check_intel_v10_v1.js'), os.path.join(here, 'text_eq_v10_v1.js')
    base_blk = open(blk, encoding='utf-8').read(); alive = 0
    out, mb = os.path.join(static, 'intel_v10_m.html'), os.path.join(static, '..', 'mutant_block.js')
    for name, old, new in M:
        if base_blk.count(old) != 1:
            print('STOP mutant %r: its line is found %d times' % (name, base_blk.count(old))); return 2
        open(mb, 'w', encoding='utf-8').write(base_blk.replace(old, new))
        if run([sys.executable, '-B', make, v9, mb, out]) != 0:
            print('STOP mutant %r: the make step refused it' % name); return 2
        caught = run([node, chk, base, intel, 'intel_v10_m.html']) != 0 or run([node, teq, base, intel, 'intel_v10_m.html']) != 0
        alive += not caught
        print('%s mutant: %s' % ('CAUGHT' if caught else 'ALIVE ', name), flush=True)
    run([sys.executable, '-B', make, v9, blk, out])
    ctl = run([node, chk, base, intel, 'intel_v10_m.html']) == 0 and run([node, teq, base, intel, 'intel_v10_m.html']) == 0
    print('MUTANTS caught %d of %d; control (the real block) %s' % (len(M) - alive, len(M), 'PASS' if ctl else 'FAIL'))
    return 0 if alive == 0 and ctl else 1


if __name__ == '__main__':
    sys.exit(main())
