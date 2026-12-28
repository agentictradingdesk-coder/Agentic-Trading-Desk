#!/usr/bin/env python3
"""make_intel_v10_v1.py (UI seat, 31 Oct 2026; UI2 V2.28, refactor R5, the charts): static/intel_v10.html = static/intel_v9.html (made by make_intel_v9_v1.py) with its hand drawing moved onto the kit:
the 14-day lines (sparkHTML), the hourly lines (lineSvg), the hourly bars (barsSvg), the day chart (dayChart), the coin table
(renderTable, hookTable) and the two rich day charts (chart9, mchart9: candles and panes; every coin's path) are replaced by the V10 block (tools/intel_v10_kit_v1.js), which draws through static/u2chart.js
(U2C.spark, U2C.timeChart, U2C.table). Every other line of the page is kept byte for byte (tests: verify/intel_v10, the page as text
against V9). Never hand-edit intel_v10.html: edit the block and run this again. Remake order: v4 -> v5 -> v6 -> v7 -> v8 -> v9 -> v10.
USE: python3 make_intel_v10_v1.py <intel_v9.html> <intel_v10_kit_v1.js> <out intel_v10.html>"""
import re
import sys

s = open(sys.argv[1], encoding='utf-8').read()
blk = open(sys.argv[2], encoding='utf-8').read()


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
rep('/* ---------- shared blocks ---------- */', blk + '\n/* ---------- shared blocks ---------- */')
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
    "CUR=c;CH={};KIT=[];page.innerHTML=note+(c?coin(c):market());syncTop();hookKit();hookCharts();hookTable();")
# 6. the kit's boxes keep the page's rhythm
rep('.ln{display:block;width:100%;height:90px}', '.ln{display:block;width:100%;height:90px}.kitbox{margin-top:10px}.kitbox.kspark{margin-top:12px}.kitbox .tchart-read,.c9k .tchart-read{font-size:12px}.c9k{margin-top:8px}')
rep('V8: the report sections of make_intel_v8_v1.py;', 'V8: the report sections of make_intel_v8_v1.py; V10: every small chart and the coin table drawn by the kit (make_intel_v10_v1.py);')
for w in ('<svg', '<polyline', '<rect', '<table'):
    assert w not in s.split('<script')[0] or w == '<table', w
open(sys.argv[3], 'w', encoding='utf-8').write(s)
print('ok', len(s))
