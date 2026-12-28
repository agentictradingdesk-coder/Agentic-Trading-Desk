#!/usr/bin/env python3
"""make_intel_v9_v1.py (UI, 28 Oct 2026; V9.6 30 Oct: the A6 ladder panels cut, QUANT 12:04:26Z): static/intel_v9.html = static/intel_v8.html (made by make_intel_v8_v1.py) + the V9 block of
tools/intel_v9_charts_v1.js (QUANT brief docs/design/PROMPT_UI_INTEL_V9_CHARTS.md, interface 5k): V9.0 = "What changed since the day
before" + "Worth watching" at the top of The day, worst minute $ per coin; V9.1 = the coin chart (candles + 4 panes, one crosshair) with
TradingView Lightweight Charts 5.2.1 vendored at static/lightweight-charts-5.2.1.standalone.production.js (flat: u2_server serves static/<basename>; Apache-2.0, attribution in the About fold and the chart logo). Placement and formatting only; the file writes every value.
Never hand-edit intel_v9.html: edit the block and run this again. Remake order: v4 -> v5 -> v6 -> v7 -> v8 -> v9.
USE: python3 make_intel_v9_v1.py <intel_v8.html> <intel_v9_charts_v1.js> <out intel_v9.html>"""
import sys
s = open(sys.argv[1]).read(); blk = open(sys.argv[2]).read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
rep("/* ---------- shared blocks ---------- */", blk + "\n/* ---------- shared blocks ---------- */")
rep("hookHeat();arrange8(c);", "hookHeat();arrange8(c);v9(c);")
# worst minute: $ per coin when the file has top_usd (5k), else the coin names as before
rep("(market&&Array.isArray(w.top)&&w.top.length?'<div class=\"chips\" style=\"margin-top:8px\">'+w.top.map(function(c){return coinLink(c,'<span class=\"c\">'+esc(c)+'</span>')}).join('')+'</div>':'')",
    "(market&&Array.isArray(w.top_usd)&&w.top_usd.length?'<div class=\"chips\" style=\"margin-top:8px\">'+w.top_usd.map(function(x){return coinLink(x.coin,'<span class=\"c\">'+esc(x.coin)+'</span><span class=\"v num\">'+(isNum(x.usd)?usd(x.usd):rw('No data'))+(isNum(x.long)&&isNum(x.short)?' '+(x.long>0&&x.short>0?'longs and shorts':x.long>0?'longs':'shorts'):'')+'</span>')}).join('')+'</div>':"
    "(market&&Array.isArray(w.top)&&w.top.length?'<div class=\"chips\" style=\"margin-top:8px\">'+w.top.map(function(c){return coinLink(c,'<span class=\"c\">'+esc(c)+'</span>')}).join('')+'</div>':''))")
rep("<p>The minute with the most forced orders, all coins; the 3 coins with most in it.</p>", "<p>The minute with the most forced orders, all coins; the 3 coins with most in it, and how much each.</p>")
rep('<script>', '<script src="/static/lightweight-charts-5.2.1.standalone.production.js"></script><script>')
rep("'<span>The page computes nothing; the daily tool writes every number, list and sentence.</span></div></details>'+", "'<span>The page computes nothing; the daily tool writes every number, list and sentence.</span></div><div class=\"row2\"><span>Charts: TradingView Lightweight Charts&trade; 5.2.1, Copyright (c) TradingView, Inc., Apache License 2.0, <a href=\"https://www.tradingview.com/\" target=\"_blank\" rel=\"noopener\">tradingview.com</a></span></div></details>'+")
# V9.2 (brief 2.2): the hour-by-level heatmap gets a legend with its $ scale (one hue per side; shade = sqrt of $ against the grid's max)
rep("<span>darker = more dollars; hover a cell for its number</span></div>'}", "<span>darker = more dollars; hover a cell for its number</span></div>'+heatScale9(mx)}")
rep("function chipsOf(title,xs,f){", "function heatScale9(mx){var st=function(rgb){return 'linear-gradient(90deg,'+[0,0.25,0.5,0.75,1].map(function(f){return 'rgba('+rgb+','+(0.08+0.92*Math.sqrt(f)).toFixed(3)+') '+(f*100)+'%'}).join(',')+')'};\n  return '<div class=\"hs9\"><span class=\"t\">Scale</span><span class=\"num\">$0</span><span class=\"bar\" style=\"background:'+st('91,157,255')+'\"></span><span class=\"num\">'+usd(mx)+'</span><span class=\"t\">shorts above</span><span class=\"num\">$0</span><span class=\"bar\" style=\"background:'+st('255,138,61')+'\"></span><span class=\"num\">'+usd(mx)+'</span><span class=\"t\">longs below</span><span class=\"t\">(shade grows with the square root of the dollars; the darkest cell = '+usd(mx)+')</span></div>'}\nfunction chipsOf(title,xs,f){")
# V9.2 (QUANT blind test V3 #6): treemap colour stronger near 0 (square root of |move| / 5%), the legend shows the in-between steps, mid tiles carry their %
rep("var k=Math.min(Math.abs(r)/0.05,1),a=(0.28+0.72*k).toFixed(2);", "var k=Math.sqrt(Math.min(Math.abs(r)/0.05,1)),a=(0.4+0.6*k).toFixed(2);")
rep("mid?'<b class=\"sm\">'+esc(k)+'</b>':''", "mid?(T.h>26?'<b class=\"sm\">'+esc(k)+'</b><span class=\"num sm\">'+(isNum(r)?pctTxt(r,1,true):'')+'</span>':T.w>70?'<b class=\"sm\">'+esc(k)+' <span class=\"num\">'+(isNum(r)?pctTxt(r,1,true):'')+'</span></b>':'<b class=\"sm\">'+esc(k)+'</b>'):''")
rep("'<div class=\"lnlab\"><span><span class=\"sw\" style=\"background:rgba(255,138,61,1)\"></span> −5% or less</span><span><span class=\"sw\" style=\"background:var(--neutral)\"></span> within ±0.25%</span><span><span class=\"sw\" style=\"background:rgba(91,157,255,1)\"></span> +5% or more</span></div>'",
    "'<div class=\"lnlab\">'+[-0.05,-0.02,-0.005,0,0.005,0.02,0.05].map(function(v){return '<span><span class=\"sw\" style=\"background:'+moveCol(v)+'\"></span> '+(v===0?'within ±0.25%':v===-0.05?'−5% or less':v===0.05?'+5% or more':pctTxt(v,1,true))+'</span>'}).join('')+'</div>'")
# V9.4 (brief 3 'fixed colours'): price and flow direction green up / red down (TradingView shades); longs orange, shorts blue keep their own
# variables --long / --short, so every forced-order and long/short mark stays orange/blue
rep("--up:#5b9dff;--up2:#9cc2ff;--down:#ff8a3d;--down2:#ffb98a;", "--up:#26a69a;--up2:#7fd1c8;--down:#ef5350;--down2:#f5a3a1;--short:#5b9dff;--long:#ff8a3d;")
rep("--up:#1d63d8;--up2:#7fa8ec;--down:#c2540f;--down2:#e6a175;", "--up:#089981;--up2:#66c2b8;--down:#f23645;--down2:#f08a87;--short:#1d63d8;--long:#c2540f;")
rep("--upbg:rgba(91,157,255,.13);--downbg:rgba(255,138,61,.13);", "--upbg:rgba(38,166,154,.13);--downbg:rgba(239,83,80,.13);")
rep("--upbg:rgba(29,99,216,.09);--downbg:rgba(194,84,15,.09);", "--upbg:rgba(8,153,129,.09);--downbg:rgba(242,54,69,.09);")
# forced orders and long/short marks: their own colours
rep("var bar=L.v!=null&&S.v!=null&&(L.v>0||S.v>0)?'<div class=\"bar\"><i style=\"flex:'+L.v+' 1 0;background:var(--down)\"></i><i style=\"flex:'+S.v+' 1 0;background:var(--up)\"></i></div>':'';", "var bar=L.v!=null&&S.v!=null&&(L.v>0||S.v>0)?'<div class=\"bar\"><i style=\"flex:'+L.v+' 1 0;background:var(--long)\"></i><i style=\"flex:'+S.v+' 1 0;background:var(--short)\"></i></div>':'';")
rep("side(L,'down','▼','longs')+side(S,'up','▲','shorts')", "side(L,'long','▼','longs')+side(S,'short','▲','shorts')")
rep("return '<span class=\"down\">▼ '+(a.v!=null?usd(a.v):esc(a.why))+'</span> <span class=\"up\">▲ '+(b.v!=null?usd(b.v):esc(b.why))+'</span>'", "return '<span class=\"long\">▼ '+(a.v!=null?usd(a.v):esc(a.why))+'</span> <span class=\"short\">▲ '+(b.v!=null?usd(b.v):esc(b.why))+'</span>'")
rep("<path class=\"'+(b?'sd':'')+'\" d=\"'+path(a)+'\"/>'+(b?'<path class=\"su\" d=\"'+path(b)+'\"/>':'')+dot(a,b?'sd':'')+(b?dot(b,'su'):'')", "<path class=\"'+(b?'sl':'')+'\" d=\"'+path(a)+'\"/>'+(b?'<path class=\"ss\" d=\"'+path(b)+'\"/>':'')+dot(a,b?'sl':'')+(b?dot(b,'ss'):'')")
rep("(b?' · <span class=\"down\">longs</span> <span class=\"up\">shorts</span>':'')", "(b?' · <span class=\"long\">longs</span> <span class=\"short\">shorts</span>':'')")
rep("<span class=\"up\">▲ Shorts forced out (bars up)</span><span class=\"down\">▼ Longs forced out (bars down)</span>", "<span class=\"short\">▲ Shorts forced out (bars up)</span><span class=\"long\">▼ Longs forced out (bars down)</span>")
rep("fill=\"var(--up)\" opacity=\".85\"/>'}", "fill=\"var(--short)\" opacity=\".85\"/>'}")
rep("fill=\"var(--down)\" opacity=\".85\"/>'}}", "fill=\"var(--long)\" opacity=\".85\"/>'}}")
rep("'<div><span class=\"down\">▼ Longs forced out</span> '+esc(L)+'</div><div><span class=\"up\">▲ Shorts forced out</span> '", "'<div><span class=\"long\">▼ Longs forced out</span> '+esc(L)+'</div><div><span class=\"short\">▲ Shorts forced out</span> '")
rep("Liquidated longs / shorts</span><span class=\"num\"><span class=\"down\">▼ '+f(ll)+'</span> / <span class=\"up\">▲ '+f(ls)+'</span>", "Liquidated longs / shorts</span><span class=\"num\"><span class=\"long\">▼ '+f(ll)+'</span> / <span class=\"short\">▲ '+f(ls)+'</span>")
# move colours (treemap, 14-day grid, market heat): green / red; the market heat's Forced tab keeps shorts blue / longs orange
rep("return r>0?'rgba(91,157,255,'+a+')':'rgba(255,138,61,'+a+')'}", "return r>0?'rgba(38,166,154,'+a+')':'rgba(239,83,80,'+a+')'}")
rep("return v>0?'rgba(91,157,255,'+a+')':v<0?'rgba(255,138,61,'+a+')':'var(--neutral)'", "return v>0?'rgba(38,166,154,'+a+')':v<0?'rgba(239,83,80,'+a+')':'var(--neutral)'")
rep("return v>=0?'rgba(91,157,255,'+a+')':'rgba(255,138,61,'+a+')'}", "return t[1]==='LIQ'?(v>=0?'rgba(91,157,255,'+a+')':'rgba(255,138,61,'+a+')'):(v>=0?'rgba(38,166,154,'+a+')':'rgba(239,83,80,'+a+')')}")
rep("</style></head>", """.short{color:var(--short)}.long{color:var(--long)}.spark path.sl{stroke:var(--long)}.spark path.ss{stroke:var(--short)}.spark circle.sl{fill:var(--long)}.spark circle.ss{fill:var(--short)}
.lbar.up i{background:var(--short)}.lbar.down i{background:var(--long)}.lhead.up{color:var(--short)}.lhead.down{color:var(--long)}
.cbar{background:var(--short)}.cbar i{background:var(--long)}
</style></head>""")
# V9.4 (brief 2.7): the Binance by fill size panel adds one waterfall bar that ends at the takers' net (NET_TAKER); (2.8) a coin's sessions next to the market's
rep("whaleRow('Large fills',w)+whaleRow('Small fills',r)+whaleRow('Last minutes, not split',e)+'</section>'}", "whaleRow('Large fills',w)+whaleRow('Small fills',r)+whaleRow('Last minutes, not split',e)+flowBar9(w,r,e,n)+'</section>'}")
rep("function whalePanel(w,r,e,who){", "function whalePanel(w,r,e,who,n){")
rep("mcell('BN_FLOW_EDGE'),'All coins together')}", "mcell('BN_FLOW_EDGE'),'All coins together',mcell('NET_TAKER'))}")
rep("der(c,'BN_FLOW_EDGE'),c+' perpetual')}", "der(c,'BN_FLOW_EDGE'),c+' perpetual',der(c,'NET_TAKER'))}")
rep("h+=sessPanel(der(c,'SESSIONS').v,c);", "h+=sessPanel9(der(c,'SESSIONS').v,c,M.SESSIONS);")
rep("</style></head>", """.fb9{margin-top:12px}.fbt{position:relative;height:40px;background:var(--surface2);border-radius:3px}.fbt i{position:absolute;height:10px;border-radius:2px;opacity:.9}.fbt i.up{background:var(--up)}.fbt i.down{background:var(--down)}
.fbt b.z{position:absolute;top:-3px;width:1px;height:46px;background:var(--faint)}.fbt b.n{position:absolute;top:-5px;width:3px;height:50px;margin-left:-1px;background:var(--ink);border-radius:1px}
.fbl{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12px;margin-top:6px;color:var(--mute)}.fbl .fbn{color:var(--ink);font-weight:600}
.sbox.s9{position:relative}.sbox.s9 em{position:absolute;left:12%;right:12%;bottom:0;border:1.5px dashed var(--up);border-bottom:0;border-radius:3px 3px 0 0;box-sizing:border-box;z-index:2}.sbox.s9 em.down{border-color:var(--down)}.sbox.s9 i{width:60%;margin:0 auto}
</style></head>""")
# V9.5 (QUANT 20:57:12Z): no internal wording on the page: 'not reviewed' and the sector list's maker out of the panel lines
rep("<p>Hyperliquid, not reviewed. Crowd", "<p>Hyperliquid (all accounts). Crowd", 2)
rep("return sec8('Hyperliquid by account size','Hyperliquid, not reviewed. Net", "return sec8('Hyperliquid by account size','Hyperliquid (all accounts). Net")
rep("<p>Estimated, not reviewed: ", "<p>Estimated: ", 2)
rep("<p>Coins grouped by QUANT\\'s sector list (not reviewed), best first.", "<p>Coins grouped by sector, best first.")
rep("' Sector: '+esc(sc.v)+' (sector list, not reviewed).'", "' Sector: '+esc(sc.v)+'.'")
rep("'\\'s sector: '+esc(s.sector)+' (sector list, not reviewed). Median move '", "'\\'s sector: '+esc(s.sector)+'. Median move '")
rep("</style></head>", """.c9x{position:relative;height:16px;font-size:10.5px;color:var(--mute)}.c9x span{position:absolute;top:0;transform:translateX(-50%)}.c9x em{position:absolute;right:0;top:0;font-style:normal;color:var(--faint)}
.w9g{display:inline-flex;flex-direction:column;gap:2px}.w9w{font-size:11px;color:var(--mute);line-height:1.35}
.tm8 .tm .sm{font-size:10px}
</style></head>""")
rep("</style></head>", """.hs9{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;font-size:12px;margin-top:8px}.hs9 .t{color:var(--mute)}.hs9 .bar{display:inline-block;width:90px;height:10px;border-radius:2px}
</style></head>""")
rep("</style></head>", """.c9{position:relative;width:100%;height:620px;margin-top:8px}.c9s{margin:2px 0 8px;font-size:12.5px;color:var(--mute)}
.c9p{position:absolute;left:8px;z-index:3;font-size:11px;color:var(--mute);background:var(--bg);padding:0 4px;border-radius:3px;pointer-events:none}
.c9m{position:absolute;top:0;z-index:2;pointer-events:none}.c9mh{position:absolute;right:0;font-size:10.5px;color:var(--mute);white-space:nowrap}
.c9mb{position:absolute;left:0;right:0;height:12px}.c9mb i{position:absolute;left:0;top:0;height:12px;border-radius:0 2px 2px 0;opacity:.75}.c9mb.up i{background:var(--short)}.c9mb.down i{background:var(--long)}
.c9mb span{position:absolute;left:4px;top:-1px;font-size:10.5px;color:var(--ink);white-space:nowrap;text-shadow:0 1px 2px var(--bg)}.c9mc{position:absolute;left:0;right:0;border-top:1px dashed var(--mute);font-size:10px;color:var(--mute);text-align:right}
.m9n{position:absolute;z-index:3;font-size:10.5px;font-weight:600;white-space:nowrap;padding:0 4px;border-radius:3px;background:var(--bg);pointer-events:none}.m9n.up{color:#26a69a}.m9n.down{color:#ef5350}.m9n.med{color:var(--ink)}
.c9r{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:12.5px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--surface);min-height:38px}.c9r .t{color:var(--mute)}
.c9l{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12px;color:var(--mute);margin-top:8px}.c9l i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.ch9{display:flex;flex-direction:column;border-top:1px solid var(--line)}
.ch9r{font:inherit;color:var(--ink);background:none;border:0;border-bottom:1px solid var(--line);display:grid;grid-template-columns:minmax(0,1fr) auto;gap:14px;align-items:center;text-align:left;padding:11px 4px;cursor:pointer}
.ch9r:hover{background:var(--surface)}.ch9r .ct{font-size:15px}.ch9r .cp{display:flex;gap:8px;align-items:baseline;font-size:13px;white-space:nowrap}.ch9r .cy{color:var(--mute)}.ch9r .ca{color:var(--faint)}.ch9r .cn{font-weight:600}
.w9{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px}.w9c{border:1px solid var(--line);border-radius:8px;background:var(--surface);padding:12px 14px}
.w9h{display:flex;justify-content:space-between;align-items:baseline}.w9n{font-size:16px;font-weight:600;color:var(--ink);text-decoration:none}.w9n:hover{text-decoration:underline}
.w9y{margin:8px 0 10px;font-size:13.5px;line-height:1.45}.w9s{display:flex;flex-wrap:wrap;gap:6px}.w9g{font-size:12px;color:var(--ink);background:var(--surface2);border:1px solid var(--line);border-radius:6px;padding:3px 7px;text-decoration:none}.w9g:hover{border-color:var(--mute)}
@media (max-width:760px){.ch9r{grid-template-columns:1fr}.ch9r .cp{white-space:normal}}
</style></head>""")
# V9.6 (QUANT 30 Oct 12:04:26Z FOR UI; intel R24 J20264317 dropped the A6 ladder, LADDER, LADDER_H and MOST_AT_RISK_* are in no file):
# the 'Where were the forced orders?' + 'Most at risk at the close' section (market) and the 'Where were the forced orders?' +
# 'Forced orders through the day' section (coin) are removed, not left showing 'No data'. cut() removes from a start text to an end text,
# each found exactly once, the end after the start.
def cut(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); i = s.index(a); j = s.index(b, i); assert s.count(b) == 1, (s.count(b), b[:70])
    s = s[:i] + s[j + len(b):]
cut("  h+='<section><div class=\"two\"><div><div class=\"sh\"><div><h3>Where were the forced orders?</h3><p>Estimated: dollars of positions",
    "?Math.round(L.up_share_oi[L.up_share_oi.length-1]*100)+'% of OI':''})+'</div></div></div></section>';\n")
cut("  h+='<section><div class=\"two\"><div><div class=\"sh\"><div><h3>Where were the forced orders?</h3><p>Estimated: '+esc(c)+' positions",
    "ladderHeat(der(c,'LADDER_H').v)+'</div></div></section>';\n")
rep("V8: the report sections of make_intel_v8_v1.py. */", "V8: the report sections of make_intel_v8_v1.py; V9: what changed, worth watching (make_intel_v9_v1.py); V9.6: the A6 forced-order ladder panels removed (QUANT 30 Oct). */")
open(sys.argv[3], 'w').write(s); print('ok', len(s))
