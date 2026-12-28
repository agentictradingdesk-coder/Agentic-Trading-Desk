#!/usr/bin/env python3
"""make_intel_v10_v3.py (UI2 V2.31, UI seat, 1 Nov 2026: v2 + the quadrant glyph by a fixed class qg-<quadrant> in the page's style, same ink as V2.30
(quadHTML, LIVE4 UI-162937 item A), the coin words by U2C.inkWord, the
price ladder out (QUANT R24), the check refuses a colour set from a value (color:'+); v2 in tools/archive. V2: UI seat, 31 Oct 2026; UI2 V2.29, refactor R5 finished; LIVE4 review UI-142041 must-fix 1; V2.28's make_intel_v10_v1.py is in tools/archive): static/intel_v10.html = static/intel_v9.html (made by make_intel_v9_v1.py) with its hand drawing moved onto the kit:
the 14-day lines (sparkHTML), the hourly lines (lineSvg), the hourly bars (barsSvg), the day chart (dayChart), the coin table
(renderTable, hookTable) and the two rich day charts (chart9, mchart9: candles and panes; every coin's path) are replaced by the V10 block (tools/intel_v10_kit_v1.js), which draws through static/u2chart.js
(U2C.spark, U2C.timeChart, U2C.table); V2.29 (the second block, tools/intel_v10_shapes_v1.js): the heat maps, the tile map, the
session and bucket columns, the account-size bars, the flow steps and the panels' bars and markers, drawn by U2C.heatGrid,
U2C.treemap, U2C.columns and U2C.meter in the kit's inks (the page's own green and red, and its own styled bars, are gone from the
script; the check at the end refuses them). Every other line of the page is kept byte for byte (tests: verify/intel_v10, the page as text
against V9). Never hand-edit intel_v10.html: edit the block and run this again. Remake order: v4 -> v5 -> v6 -> v7 -> v8 -> v9 -> v10.
USE: python3 make_intel_v10_v3.py <intel_v9.html> <intel_v10_kit_v3.js> <intel_v10_shapes_v2.js> <out intel_v10.html>"""
import os
import re
import sys

s = open(sys.argv[1], encoding='utf-8').read()
blk = open(sys.argv[2], encoding='utf-8').read()
shp = open(sys.argv[3], encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70])
    s = s.replace(a, b)


def cut(name, must):
    """the whole top-level function `name` of the V9 page: from 'function name(' to the next top-level function, comment or var"""
    i = s.index('function ' + name + '(')
    m = re.compile(r'\n(?=function |/\*|var )').search(s, i + 10)
    assert m is not None, (name, 'no end')
    body = s[i:m.start() + 1]
    for w in must:
        assert w in body, (name, w)
    return body


# 1. the kit in the page (the chart library stays: the kit uses the one already loaded)
rep('<script src="/static/lightweight-charts-5.2.1.standalone.production.js"></script>',
    '<script src="/static/lightweight-charts-5.2.1.standalone.production.js"></script><script src="/static/u2chart.js"></script>')
# 2. the hand drawing out; the V10 block in its place (the block's functions keep the V9 names and arguments)
for name, must in (('sparkHTML', ['<svg class="spark"']), ('lineSvg', ['<svg class="ln"', '<polyline']), ('barsSvg', ['<rect']),
                   ('dayChart', ['<svg viewBox', '<polyline']), ('renderTable', ["document.querySelector('#tbl tbody')"]),
                   ('hookTable', ["$('tbl')"]), ('chart9html', ['<div class="c9" id="c9">']), ('chart9', ['L.createChart(el', 'L.CandlestickSeries']),
                   ('mchart9html', ['<div class="c9" id="m9"']), ('mchart9', ['L.createChart(el', 'PATH_OPEN_MEDIAN'])):
    rep(cut(name, must), '')
rep("var SORT={i:1,dir:-1},SHOWALL=false,FILTER='';\n", '')
rep('/* ---------- shared blocks ---------- */', blk + '\n' + shp + '\n/* ---------- shared blocks ---------- */')
# 3. the table's place: the kit draws it into #tblk (all coins, scrolling; no 'show all' button)
rep("""'<table id="tbl"><thead><tr>'+COLS.map(function(c,i){return '<th data-i="'+i+'" class="'+(c.r?'r ':'')+(c.hm?'hm':'')+'">'+c.h+'</th>'}).join('')+'</tr></thead><tbody></tbody></table><div id="tblMore"></div></section>';""",
    """'<div id="tblk"></div></section>';""")
# 4. the hourly bars carry their own time axis now
rep("""+barsSvg(Array.isArray(nth)?nth:null,'No data')+axis24()+'</section>';""", """+barsSvg(Array.isArray(nth)?nth:null,'No data')+'</section>';""")
# 4b. each hourly line says what it is; the hour bars' words wear the kit's inks (money up, bleed down), as the bars do
rep("""lineSvg(Array.isArray(cvd)?cvd:null,{zero:1,fmt:signedUsd,why:'No data',color:'var(--ink)'})""",
    """lineSvg(Array.isArray(cvd)?cvd:null,{zero:1,fmt:signedUsd,why:'No data',color:'var(--ink)',name:'running total (CVD)'})""")
rep("""lineSvg(Array.isArray(ph.v)?ph.v:null,{h:60,zero:1,fmt:bpTxt,why:ph.why})""",
    """lineSvg(Array.isArray(ph.v)?ph.v:null,{h:60,zero:1,fmt:bpTxt,why:ph.why,name:'futures vs spot'})""")
rep("""fmt:function(v){return (v<0?'−':'+')+Math.abs(v).toFixed(2)},why:ih.why})""",
    """fmt:function(v){return (v<0?'−':'+')+Math.abs(v).toFixed(2)},why:ih.why,name:'book imbalance within 30 bp'})""")
rep("""'<div class="q2">Each hour: <span class="up">▲ more buying</span> · <span class="down">▼ more selling</span></div>'""",
    """'<div class="q2">Each hour: '+kinkHTML('money','▲ more buying')+' · '+kinkHTML('bleed','▼ more selling')+'</div>'""")
# 5. draw the kit's boxes right after the page is written
rep("CUR=c;CH={};page.innerHTML=note+(c?coin(c):market());syncTop();hookCharts();hookTable();",
    "CUR=c;CH={};KIT=[];page.innerHTML=note+(c?coin(c):market());syncTop();hookKit();hookTable();")
# 5b. V2.29: the page's own drawing out (the second block holds the kit's versions, same names and arguments); three were no longer
#     called since V2.28 (the ladder is on the coin's day chart) and leave; hookCharts drew the hour guides of the old SVG lines (V2.28
#     moved those lines onto the kit, so CH stayed empty) and leaves with its call
for name, must in (('ladderProfile', ['class="lbar']), ('ladderHeat', ['class="hc"']), ('heatScale9', ['linear-gradient']),
                   ('marketHeat', ['<section id="mheat">', 'rgba(38,166,154,']), ('sessBars', ['class="sbox"']), ('squarify', ['worst(']),
                   ('moveCol', ['rgba(239,83,80,']), ('treemap8', ['squarify(groups']), ('buckets8', ['class="bkc"']),
                   ('cohort8', ['class="cb"']), ('grid14', ['rgba(38,166,154,']), ('flowBar9', ['class="fbt"']),
                   ('sessPanel9', ['class="sbox s9"']), ('hookCharts', ['.guide']), ('quadHTML', ['QUAD_C[k]'])):
    rep(cut(name, must), '')
rep('/* 4. return buckets (market.RETURN_BUCKETS) */\n', '')
rep('/* 6b. Hyperliquid by account size (signed bars) */\n', '')
rep("var C9={up:'#26a69a',down:'#ef5350'};", '')
rep("var QUAD_C={NEW_LONGS:'var(--up)',SHORT_COVERING:'var(--up2)',NEW_SHORTS:'var(--down)',LONG_UNWIND:'var(--down2)',NO_CLEAR_DRIVER:'var(--neutral)'};", '')   # V2.31: read by nothing (quadHTML is the kit's)                 # read by nothing since V2.28 (chart9 is on the kit)
rep('.up{color:var(--up)}.down{color:var(--down)}', '.up{color:var(--up)}.down{color:var(--down)}.qg-NEW_LONGS{color:var(--up)}.qg-SHORT_COVERING{color:var(--up2)}.qg-NEW_SHORTS{color:var(--down)}.qg-LONG_UNWIND{color:var(--down2)}.qg-NO_CLEAR_DRIVER{color:var(--mute)}')   # V2.31: the quadrant glyph's ink as V2.30, by class
# the panels' bars and markers: the same words, the kit's shapes
rep("""(x.v!=null?'<div class="cbar"><i style="width:'+(x.v*100)+'%"></i></div><span class="num">'""", """(x.v!=null?shareBar(x.v)+'<span class="num">'""")
rep("""var pos=(Math.max(-1,Math.min(1,x.v))+1)/2*100;
    return '<div class="gauge"><span>'+lbl+'</span><div class="gtrack"><span class="gmid"></span><span class="gmk" style="left:'+pos+'%"></span></div><span class="num">'""",
    """
    return '<div class="gauge"><span>'+lbl+'</span>'+gaugeBar(x.v)+'<span class="num">'""")
rep("""(up.v!=null?'<div class="bar up-track" style="height:12px"><i style="width:'+(up.v*100)+'%;background:var(--up)"></i></div>'+""",
    """(up.v!=null?kitHTML(U2C.meter({kind:'fill',v:up.v,max:1,role:'money',track:{role:'bleed',f:0.13},height:12,cls:{track:'bar up-track'}}))+""")
rep("""    h+='<div class="stack">'+ks.map(function(k){return '<i style="flex:'+qc[k]+' 1 0;background:'+(QUAD_C[k]||'var(--neutral)')+(k==='NO_CLEAR_DRIVER'?';color:var(--ink)':'')+'" title="'+esc(word(QUAD,k))+': '+qc[k]+' coins">'+(QUAD_G[k]||'')+' '+qc[k]+'</i>'}).join('')+'</div>';""",
    """    h+=quadStack(ks,qc);""")
rep("""return '<span><span class="sw" style="background:'+(QUAD_C[k]||'var(--neutral)')+'"></span><b>'""", """return '<span>'+quadSwatch(k)+'<b>'""")
rep("""    (rp.v!=null?'<div class="track"><span class="mk" style="left:'+(Math.max(0,Math.min(1,rp.v))*100)+'%"></span></div>':'<div class="track" style="opacity:.45"></div>')+""",
    """    closeBar(rp.v)+""")
# 6. the kit's boxes keep the page's rhythm
rep('.ln{display:block;width:100%;height:90px}', '.ln{display:block;width:100%;height:90px}.kitbox{margin-top:10px}.kitbox.kspark{margin-top:12px}.kitbox .tchart-read,.c9k .tchart-read{font-size:12px}.c9k{margin-top:8px}')
rep('V8: the report sections of make_intel_v8_v1.py;', 'V8: the report sections of make_intel_v8_v1.py; V10: every chart, shape and table drawn by the kit (make_intel_v10_v3.py);')
# 7. the page draws nothing itself, in its markup AND in its script (LIVE4 UI-142041: V2.28 checked only before the first script): no
#    svg, no direct chart library, no table, no size set from a value, no shade or colour set from a value, no green or red literal
#    (the same patterns as guard G14, tests/test_kit_census_v2.py)
SCRIPT = s[s.index('<script'):]
BAD = {'svg': r"createElementNS\(|<svg\b|<path\b|<polyline\b|<rect\b", 'lwc': r"LightweightCharts\.|createChart\(",
       'table': r"el\(\s*['\"]table['\"]|createElement\(\s*['\"]table['\"]|<table\b",
       'style': r"(?:width|height|left|right|top|bottom)\s*:\s*['\"]\s*\+|\.style\.(?:width|height|left|right|top|bottom)\s*=",
       'shade': r"rgba\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*['\"]|background\s*:\s*['\"]\s*\+|\.style\.background\s*=|color\s*:\s*['\"]\s*\+|\.style\.color\s*=",
       'redgreen': r"#26a69a|#ef5350|#089981|#f23645|38,\s*166,\s*154|239,\s*83,\s*80"}
for k, pat in BAD.items():
    for m in re.finditer(pat, SCRIPT):
        raise SystemExit('REFUSED: the page script draws by itself (%s) at %r' % (k, SCRIPT[max(0, m.start() - 50):m.end() + 20]))
assert len(sys.argv) == 5 and os.path.abspath(sys.argv[4]) not in [os.path.abspath(x) for x in sys.argv[1:4]], 'the out file must be a fourth path, not an input'
open(sys.argv[4], 'w', encoding='utf-8').write(s)
print('ok', len(s))
