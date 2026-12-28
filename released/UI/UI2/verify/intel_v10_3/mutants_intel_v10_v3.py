#!/usr/bin/env python3
"""mutants_intel_v10_v3.py (UI2 V2.31, UI seat, 1 Nov 2026: v2 + 3 planted bugs, the word ink and the quadrant glyph; v2 in verify/archive.
V2: UI seat, 31 Oct 2026; UI2 V2.29): planted bugs in the two V10 blocks
(tools/intel_v10_kit_v3.js: 9; tools/intel_v10_shapes_v2.js: 16); each page is made by make_intel_v10_v3.py into
<harness static>/intel_v10_m.html and must make check_intel_v10_v1.js, check_shapes_v2.js or text_eq_v10_v3.js (against the V2.28 page
<old file>) fail, or be refused by the make step itself (a drawing of the page's own: the check at the end of the make); the real
blocks pass. USE: python3 -B mutants_intel_v10_v3.py <make_intel_v10_v3.py> <intel_v9.html> <intel_v10_kit_v3.js>
<intel_v10_shapes_v2.js> <harness static> <base url> <INTEL json> <node> <old file in harness static>"""
import os, subprocess, sys

K = [
 ('the forced tile loses the shorts', "U2C.spark(null,{series:[{values:a,role:'bleed'},{values:b,role:'money'}],why:why})", "U2C.spark(a,{why:why})"),
 ('the table sorted the wrong way', "var SORT={i:1,dir:-1},FILTER='';", "var SORT={i:1,dir:1},FILTER='';"),
 ('the table capped at 15', "rows:xs.map(function(c){var r={coin:c};", "rows:xs.slice(0,15).map(function(c){var r={coin:c};"),
 ('the top 3 not named', "fmt:pc,edgeName:k+(isNum(lv)?' '+pc(lv):''),prov:src})});", "fmt:pc,prov:src})});"),
 ('the coin readout not at the last hour', "var h=U2C.timeChart(el,{fixed:true,readLast:true,readLabel:hourWords,height:620,", "var h=U2C.timeChart(el,{fixed:true,readLabel:hourWords,height:620,"),
 ('the CVD on the right scale', "{id:'cv',name:'CVD',kind:'line',role:'ink',width:1,pane:4,scale:'left',points:hp(CV)", "{id:'cv',name:'CVD',kind:'line',role:'ink',width:1,pane:4,points:hp(CV)"),
 ('the pane titles dropped', "paneTitles:['','Forced orders, $ an hour (shorts up, longs down)','Open interest, coins',", "paneTitles0:['','Forced orders, $ an hour (shorts up, longs down)','Open interest, coins',"),
 ('a word inked by a page colour', "function kinkHTML(role,t){return kitHTML(U2C.inkWord({role:role,text:t}))}", "function kinkHTML(role,t){return '<span style=\"color:'+U2C.palette()[role]+'\">'+esc(t)+'</span>'}"),
 ('the tile words changed', "'</span><span>'+d0+' to '+d1+'</span></div>'}", "'</span><span>'+d0+' - '+d1+'</span></div>'}"),
]
S = [
 ('the hour map floor moved', "scale:{max:mx,curve:'sqrt',floor:0.1},read_from:srcOf(),", "scale:{max:mx,curve:'sqrt',floor:0.2},read_from:srcOf(),"),
 ('the hour map worst day first', "return (y==null?-1e9:y)-(x==null?-1e9:x)});\n  var t=tabs[HM_TAB]", "return (x==null?-1e9:x)-(y==null?-1e9:y)});\n  var t=tabs[HM_TAB]"),
 ('the tile shade floor moved', "var MOVE_INK={scale:{max:0.05,curve:'sqrt',floor:0.4}", "var MOVE_INK={scale:{max:0.05,curve:'sqrt',floor:0.3}"),
 ('tiles not by open interest', "return {key:k,w:x.w,v:isNum(r)?r:null", "return {key:k,w:1,v:isNum(r)?r:null"),
 ('bucket columns on a wrong scale', "span:true,max:mx,min:3,", "span:true,max:mx*2,min:3,"),
 ('account bars on a wrong scale', "kitHTML(U2C.meter({kind:'signed',v:isNum(v)?v:null,max:mx,", "kitHTML(U2C.meter({kind:'signed',v:isNum(v)?v:null,max:mx*2,"),
 ('a quadrant part one wide', "return {n:qc[k],role:q[0]", "return {n:1,role:q[0]"),
 ('the crowd share halved', "U2C.meter({kind:'fill',v:x,max:1,role:'money',track:{role:'bleed'},cls:{track:'cbar'}})", "U2C.meter({kind:'fill',v:x,max:2,role:'money',track:{role:'bleed'},cls:{track:'cbar'}})"),
 ('the book marker from 0', "lo:-1,hi:1,mid:true", "lo:0,hi:1,mid:true"),
 ('where it closed mirrored', "U2C.meter({kind:'mark',v:p==null?null:Math.max(0,Math.min(1,p))", "U2C.meter({kind:'mark',v:p==null?null:1-Math.max(0,Math.min(1,p))"),
 ('session columns not whole percents', "cls:{wrap:'sess',col:'sc',top:'sv',box:'sbox s9',label:'sl'},max:mx,min:2,round:true,", "cls:{wrap:'sess',col:'sc',top:'sv',box:'sbox s9',label:'sl'},max:mx,min:2,round:false,"),
 ('the median column dropped', "        behind:{v:isNum(g)?g:null,", "        behind0:{v:isNum(g)?g:null,"),
 ('flow steps reversed', "segs:seg.map(function(g){return {a:g[1],b:g[2],", "segs:seg.map(function(g){return {a:g[2],b:g[1],"),
 ('the quadrant glyph one class', "return '<span class=\"'+(QUAD_G[k]?'qg-'+k:'')+'\">'", "return '<span class=\"'+(QUAD_G[k]?'qg-NEW_LONGS':'')+'\">'"),
 ('the quadrant glyph by a colour from a value', "return '<span class=\"'+(QUAD_G[k]?'qg-'+k:'')+'\">'", "return '<span style=\"color:'+(k==='NEW_LONGS'?'var(--up)':'var(--down)')+'\">'"),
 ('green comes back', "var MOVE_INK={scale:", "var GREEN='rgba(38,166,154,'+1+')';var MOVE_INK={scale:"),
]


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).returncode


def main():
    make, v9, blk, shp, static, base, intel, node, old = sys.argv[1:10]
    here = os.path.dirname(os.path.abspath(__file__))
    v1 = os.path.join(os.path.dirname(here), 'intel_v10', 'check_intel_v10_v1.js')
    chk = [[node, v1, base, intel, 'intel_v10_m.html'], [node, os.path.join(here, 'check_shapes_v2.js'), base, intel, 'intel_v10_m.html'],
           [node, os.path.join(here, 'text_eq_v10_v3.js'), base, old, 'intel_v10_m.html']]
    out, mb, ms = os.path.join(static, 'intel_v10_m.html'), os.path.join(static, '..', 'mutant_block.js'), os.path.join(static, '..', 'mutant_shapes.js')
    texts = {'kit': open(blk, encoding='utf-8').read(), 'shapes': open(shp, encoding='utf-8').read()}
    alive = total = 0
    for which, lst in (('kit', K), ('shapes', S)):
        for name, a, b in lst:
            if texts[which].count(a) != 1:
                print('STOP mutant %r: its line is found %d times' % (name, texts[which].count(a))); return 2
            open(mb, 'w', encoding='utf-8').write(texts['kit'].replace(a, b) if which == 'kit' else texts['kit'])
            open(ms, 'w', encoding='utf-8').write(texts['shapes'].replace(a, b) if which == 'shapes' else texts['shapes'])
            total += 1
            if run([sys.executable, '-B', make, v9, mb, ms, out]) != 0:
                print('CAUGHT mutant (%s): %s (the make refused it)' % (which, name), flush=True); continue
            caught = any(run(c) != 0 for c in chk)
            alive += not caught
            print('%s mutant (%s): %s' % ('CAUGHT' if caught else 'ALIVE ', which, name), flush=True)
    run([sys.executable, '-B', make, v9, blk, shp, out])
    ctl = all(run(c) == 0 for c in chk)
    print('MUTANTS caught %d of %d; control (the real blocks) %s' % (total - alive, total, 'PASS' if ctl else 'FAIL'))
    return 0 if alive == 0 and ctl else 1


if __name__ == '__main__':
    sys.exit(main())
