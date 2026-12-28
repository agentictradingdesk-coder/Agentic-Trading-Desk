#!/usr/bin/env python3
"""mutants_intel_v9_v1.py -- UI 28 Oct 2026: each mutant of static/intel_v9.html (the V9 daily report: V8 + what changed, worth watching) must make check_intel_v9_v1.js FAIL.
USE: python3 -B mutants_intel_v9_v1.py <intel_v9.html> <static dir the test server serves> <base url> <INTEL json> [<HL base url>]
The served intel_v9.html is replaced by each mutant in turn and restored at the end."""
import os, subprocess, sys
SRC, STATIC, BASE, J = sys.argv[1:5]; HLB = sys.argv[5] if len(sys.argv) > 5 else ''
HERE = os.path.dirname(os.path.abspath(__file__)); dst = os.path.join(STATIC, 'intel_v9.html')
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
     ("return r>0?'rgba(38,166,154,'+a+')':'rgba(239,83,80,'+a+')'}", "return r<0?'rgba(38,166,154,'+a+')':'rgba(239,83,80,'+a+')'}"),  # V9.4: green/red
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
     ("' Sector: '+esc(sc.v)+'.'", "' Sector: '+esc(sc.v)+' (QUANT\\'s list, not reviewed).'"),
     ("<p>Hyperliquid (all accounts). Crowd", "<p>Hyperliquid, not reviewed. Crowd"),
     ("['Top 100 most long','HL_WHALES_LONG',gap]", "['Whales most long','HL_WHALES_LONG',gap]"),
     ("extra.push(add(forced8(c)),add(days14_8(c)),add(unusual8(c)));", "extra.push(add(forced8(c)),add(unusual8(c)));"),
     ("hookHeat();arrange8(c);", "hookHeat();"),
     (".top{z-index:30}", ".top{z-index:5}"),
     # V9.0
     ("hookHeat();arrange8(c);v9(c);", "hookHeat();arrange8(c);"),
     ("var nodes=[add(changes9(c))];if(!c)nodes.push(add(watch9()));", "var nodes=[add(changes9(c))];"),
     ("X.slice(0,5).map(function(x){var a=chv9(x.key,x.yesterday),b=chv9(x.key,x.today);", "X.slice(0,5).map(function(x){var b=chv9(x.key,x.yesterday),a=chv9(x.key,x.today);"),
     ("if(/^(NET_TAKER|HL_WHALE_NET)$/.test(k))return signedUsd(v);", "if(/^(NET_TAKER|HL_WHALE_NET)$/.test(k))return usd(v);"),
     ("return esc(FSTATE[v]||QUAD[v]||v)", "return esc(v)"),
     ("W.slice(0,5).map(function(w){", "W.slice(0,4).map(function(w){"),
     ("'<p class=\"w9y\">'+esc(w.why||'')+'</p>", "'<p class=\"w9y\">'+esc(w.coin||'')+'</p>"),
     ("data-sec=\"'+esc(GALIAS8[s.section]||s.section||'day')+'\"", "data-sec=\"'+esc(s.section||'day')+'\""),
     ("a.addEventListener('click',function(){PENDSEC9=a.getAttribute('data-sec')})", "a.addEventListener('click',function(){})"),
     ("if(c?/^Totals$/.test(t):/^The day in 5 lines$/.test(t))after=s", "if(/^Totals$/.test(t))after=s"),
     ("'No previous report for this coin.'", "'No data.'"),
     ("isNum(x.usd)?usd(x.usd):rw('No data')", "isNum(x.usd)?usd(x.long):rw('No data')"),
     ("class=\"ch9r\" data-go=\"'+esc(x.section||'day')+'\">", "class=\"ch9r\" data-go=\"day\">"),
     ("sub='Facts of the day that line up. Not advice.'", "sub='Facts of the day.'"),
     ("@media (max-width:760px){.ch9r{grid-template-columns:1fr}", "@media (max-width:760px){.ch9r{grid-template-columns:1fr 400px}"),
     # V9.1 coin chart
     ("return Array.isArray(x)?{time:H(i),open:x[0],high:x[1],low:x[2],close:x[3]}", "return Array.isArray(x)?{time:H(i),open:x[0],high:x[2],low:x[1],close:x[3]}"),
     ("return Date.UTC(+s.slice(0,4),+s.slice(4,6)-1,+s.slice(6,8))/1000", "return Date.UTC(+s.slice(0,4),+s.slice(4,6)-1,+s.slice(6,8))/1000+3600"),
     ("s1b.setData(hz(LL,function(v,i){return {time:H(i),value:-v}}));", "s1b.setData(hz(LS,function(v,i){return {time:H(i),value:-v}}));"),
     ("s2.setData(hz(OI,function(v,i){return {time:H(i),value:v}}));", "s2.setData(hz(OI,function(v,i){return {time:H(i),value:v*1.01}}));"),
     ("value:v*1e4,color:", "value:v*1e3,color:"),
     ("s4b.setData(hz(CV,function(v,i){return {time:H(i),value:v}}));", "s4b.setData(hz(NT,function(v,i){return {time:H(i),value:v}}));"),
     ("var lastI=CA.length-1;", "var lastI=0;"),
     ("if(i>=0&&i<24)show(i)", "if(i>=0&&i<24)show(Math.max(0,i-1))"),
     ("['Open interest',g(OI)!=null?", "['Open interest',g(OI)!=null&&false?"),
     ("var f=function(){labels();hours();lmap()};", "var f=function(){lmap()};"),
     ("setTimeout(function(){if(live())ch.timeScale().fitContent()},50);redo()", "redo()"),
     ("sp>=22?1:sp>=12?2:3", "sp>=40?1:sp>=12?2:3"),
     # (dropped as equivalent: removing the live() guard in labels(); the try/catch already holds and the 18:36Z error does not reproduce here)
     ("formatter:function(v){return v.toFixed(2)+' bp'}", "formatter:function(v){return v.toFixed(2)}"),
     ("var k=Math.sqrt(Math.min(Math.abs(r)/0.05,1)),a=(0.4+0.6*k).toFixed(2);", "var k=Math.min(Math.abs(r)/0.05,1),a=(0.28+0.72*k).toFixed(2);"),
     ("[-0.05,-0.02,-0.005,0,0.005,0.02,0.05].map(", "[-0.05,0,0.05].map("),
     ("mid?(T.h>26?", "mid?(false?"),
     ("(s.why?'<span class=\"w9w\">'+esc(s.why)+'</span>':'')", "''"),
     # V9.4 colours, Binance waterfall, sessions next to the market
     ("--up:#26a69a;--up2:#7fd1c8;--down:#ef5350;", "--up:#5b9dff;--up2:#7fd1c8;--down:#ff8a3d;"),
     ("return r>0?'rgba(38,166,154,'+a+')':'rgba(239,83,80,'+a+')'}", "return r>0?'rgba(91,157,255,'+a+')':'rgba(255,138,61,'+a+')'}"),
     ("side(L,'long','▼','longs')+side(S,'short','▲','shorts')", "side(L,'down','▼','longs')+side(S,'up','▲','shorts')"),
     (".lbar.up i{background:var(--short)}", ".lbar.up i{background:var(--up)}"),
     ("<path class=\"'+(b?'sl':'')+'\" d=\"'+path(a)+'\"/>", "<path class=\"'+(b?'sd':'')+'\" d=\"'+path(a)+'\"/>"),
     ("var pos=0,lo=0,hi=0,seg=xs.map(function(x){var a=pos,b=pos+x[1].v;", "var pos=0,lo=0,hi=0,seg=xs.map(function(x){var a=0,b=x[1].v;"),
     ("(net&&isNum(net.v)?'<b class=\"n\" style=\"left:'+X(net.v)+'%\"></b>':'')", "''"),
     ("mcell('BN_FLOW_EDGE'),'All coins together',mcell('NET_TAKER'))}", "mcell('BN_FLOW_EDGE'),'All coins together',mcell('BN_WHALE_NET'))}"),
     ("h+=sessPanel9(der(c,'SESSIONS').v,c,M.SESSIONS);", "h+=sessPanel9(der(c,'SESSIONS').v,c,der(c,'SESSIONS').v);"),
     ("<i class=\"'+(g[3]>=0?'up':'down')+'\" style=\"top:", "<i class=\"'+(g[3]>=0?'down':'up')+'\" style=\"top:"),
     # V9.3 market chart
     ("if(TU.indexOf(k)>=0||TD.indexOf(k)>=0)return;var p=der(k,'PATH_OPEN').v;", "if(TU.indexOf(k)>=0||TD.indexOf(k)>=0||k==='BTC')return;var p=der(k,'PATH_OPEN').v;"),
     ("TD=(Array.isArray(M.TOP_DOWN)?M.TOP_DOWN:[]).slice(0,3)", "TD=(Array.isArray(M.TOP_DOWN)?M.TOP_DOWN:[]).slice(1,4)"),
     ("color:up?C9.up:C9.down,lineWidth:2", "color:up?C9.down:C9.up,lineWidth:2"),
     ("var pts=function(a){return (a||[]).map(function(v,i){return isNum(v)?{time:H(i),value:v*100}", "var pts=function(a){return (a||[]).map(function(v,i){return isNum(v)?{time:H(i),value:v*10}"),
     ("med=ch.addSeries(L.LineSeries,{color:ink,lineWidth:3,", "med=ch.addSeries(L.LineSeries,{color:ink,lineWidth:2,"),
     ("for(var i=1;i<lab.length;i++)if(lab[i].y-lab[i-1].y<13)lab[i].y=lab[i-1].y+13;", ""),
     ("var lab=TU.concat(TD).map(function(k){var p=der(k,'PATH_OPEN').v,v=Array.isArray(p)?p[p.length-1]:null;", "var lab=TU.concat(TD).map(function(k){var p=der(k,'PATH_OPEN').v,v=Array.isArray(p)?p[p.length-2]:null;"),
     ("NAMES.forEach(function(k){if(TU.indexOf(k)>=0||TD.indexOf(k)>=0)return;var p=der(k,'PATH_OPEN').v;", "NAMES.forEach(function(k){if(TU.indexOf(k)>=0||TD.indexOf(k)>=0)return;var p=der(k,'PATH').v;"),
     ("var PM=M.PATH_OPEN_MEDIAN,", "var PM=M.PATH_MEDIAN,"),
     ("pc=function(k){var p=der(k,'PATH_OPEN').v;return Array.isArray(p)&&isNum(p[i])", "pc=function(k){var p=der(k,'PATH_OPEN').v;return Array.isArray(p)&&isNum(p[i+1])"),
     ("show(24);ch.subscribeCrosshairMove(", "show(23);ch.subscribeCrosshairMove("),
     ("s1b.setData(hz(LL,function(v,i){return {time:H(i),value:-v}}));\n  var s2=ch.addSeries(L.HistogramSeries,{priceLineVisible:false,lastValueVisible:false,priceFormat:big},2)", "s1b.setData(hz(LS,function(v,i){return {time:H(i),value:-v}}));\n  var s2=ch.addSeries(L.HistogramSeries,{priceLineVisible:false,lastValueVisible:false,priceFormat:big},2)"),
     ("['Top 3',TU.map(pc).join(' · ')]", "['Top 3',TD.map(pc).join(' · ')]"),
     ("dm.innerHTML=mchart9html();while(dm.firstChild)wm.appendChild(dm.firstChild);mchart9()", "dm.innerHTML='';mchart9()"),
     ("  if(c){var w=[].slice.call(page.querySelectorAll('section'))", "  if(false){var w=[].slice.call(page.querySelectorAll('section'))"),
     ('<script src="/static/lightweight-charts-5.2.1.standalone.production.js"></script>', '<script src="/static/lightweight-charts.js"></script>'),
     (",attributionLogo:true,", ",attributionLogo:false,"),
     ("Charts: TradingView Lightweight Charts&trade; 5.2.1", "Charts: 5.2.1"),
     # (dropped as equivalent in V9.3: the market chart removes any coin chart itself, so v9's own removal on the market page changes nothing)
     (".c9{position:relative;width:100%;height:620px;", ".c9{position:relative;width:520px;height:620px;"),
     # V9.2 price-axis forced-order map + heat scale
     ("[['up',1],['down',-1]].forEach(function(sd){", "[['up',-1],['down',1]].forEach(function(sd){"),
     ("b.innerHTML='<i style=\"width:'+Math.max(2,v/mx*100).toFixed(1)+'%\"></i>", "b.innerHTML='<i style=\"width:'+Math.max(2,v/mx*50).toFixed(1)+'%\"></i>"),
     ("var y=cs.priceToCoordinate(last*(1+sd[1]*p/100));", "var y=cs.priceToCoordinate(last*(1+sd[1]*p/1000));"),
     ("(sd[1]>0?'+':'−')+p+'% '+usd(v)+'</span>'", "(sd[1]>0?'+':'−')+p+'% '+usd(v*1.1)+'</span>'"),
     ("hd.textContent='Forced orders if price moves (estimated)';", "hd.textContent='Forced orders if price moves';"),
     ("d.style.top=(pe.getBoundingClientRect().top-er.top+3)+'px'", "d.style.top='3px'"),
     ("LV.pct.forEach(function(p,i){[['up',1]", "LV.pct.slice(1).forEach(function(p,i){[['up',1]"),
     ("<span class=\"t\">(shade grows with the square root of the dollars; the darkest cell = '+usd(mx)+')</span>", "<span class=\"t\">(shade grows with the square root of the dollars; the darkest cell = '+usd(mx/2)+')</span>")]
if os.environ.get('MUT_SLICE'): a_, b_ = map(int, os.environ['MUT_SLICE'].split(':')); M = M[a_:b_]  # run part of the list on a second harness
orig = open(SRC).read(); keep = open(dst).read(); k = 0
try:
    for o, n in M:
        assert orig.count(o) >= 1, (orig.count(o), o[:60])  # V9.3: the coin and market charts share code; a mutant changes every copy
        open(dst, 'w').write(orig.replace(o, n))
        r = subprocess.run(['node', os.path.join(HERE, 'check_intel_v9_v1.js'), BASE, J, ''] + ([HLB] if HLB else []), capture_output=True, text=True)
        ok = r.returncode != 0; k += ok; print('KILLED' if ok else 'SURVIVED', o[:60], '|', (r.stdout.splitlines() or [''])[0], flush=True)
finally:
    open(dst, 'w').write(keep)
print('MUTANTS %d/%d killed' % (k, len(M))); sys.exit(0 if k == len(M) else 1)
