#!/usr/bin/env python3
"""make_intel_v4_v1.py (UI, 28 Oct 2026): static/intel_v4.html = QUANT's reviewed template + UI's loader, 14-day lines, footer.
Template (moved by QUANT 28 Oct 10:50Z, interface ef0a2e6b): team/RESEARCH/tools/intel_dashboard/docs/design/mockup_v5/template.html (in the forensics repo)
USE: python3 make_intel_v4_v1.py <template.html> <out intel_v4.html>. Then make_intel_v5_v1.py, then make_intel_v6_v1.py."""
import sys
s=open(sys.argv[1]).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]); s=s.replace(a,b)
rep('<script id="intel" type="application/json">__INTEL_JSON__</script>\n','')
rep("(function(){\n'use strict';","function START(D0,H0,INFO){\n'use strict';")
rep("var D;\ntry{D=JSON.parse(document.getElementById('intel').textContent)}catch(e){D=null}","var D=D0, HIST=Array.isArray(H0)?H0:[];INFO=INFO||{};")
rep("route();\n})();\n</script>","""route();
}
/* UI2 (UI seat, 28 Oct 2026): the page asks UI2 for the newest good day (INTEL_UI_DATA_INTERFACE_V1 s1) and its 14-day history (s11);
   the server passes the file unchanged. Template: QUANT mockup_v5/template.html (reviewed by QUANT); UI changes: this loader, the 14-day
   lines on the tiles, the file + sha16 in the footer. */
(function(){
  var page=document.getElementById('page');page.innerHTML='<div class="hero"><p class="verdict" style="color:var(--mute)">Reading the day file…</p></div>';
  fetch('/api/dashboard/',{cache:'no-store'}).then(function(r){return r.json()}).then(function(p){var I=(p&&p.intel)||{};
    if(!I.data){page.innerHTML='<div class="hero"><p class="verdict">Unavailable: no good day file.</p><p class="mute" style="font-size:13px">'+String(I.why||'').replace(/[<>&]/g,'')+'</p></div>';return}
    START(I.data,I.history,{file:I.read_from,sha:I.sha16,skipped:I.skipped})
  }).catch(function(e){page.innerHTML='<div class="hero"><p class="verdict">Unavailable: UI2 did not answer ('+String(e).replace(/[<>&]/g,'')+').</p></div>'});
})();
</script>""")
rep("function isNum(x){return typeof x==='number'&&isFinite(x)}","""function isNum(x){return typeof x==='number'&&isFinite(x)}
/* 14-day lines (s11): values as stored in each day's file; drawing only scales the line to its own min/max; a missing day = a gap */
function series(key,c,inDerived){return HIST.map(function(d){var b=c?((d.coins||{})[c]||{}):(d.market||{});var v=inDerived?(b.derived||{})[key]:b[key];return isNum(v)?v:null})}
function sparkHTML(a,b){var all=a.concat(b||[]).filter(isNum);if(all.length<2)return '<div class="pl"><span>last '+HIST.length+' days</span><span class="rw">No history</span></div>';
  var lo=Math.min.apply(null,all),hi=Math.max.apply(null,all),n=a.length;
  function yy(y){return (32-(hi===lo?.5:(y-lo)/(hi-lo))*30).toFixed(1)}
  function path(v){var d='',pen=false;v.forEach(function(y,i){if(!isNum(y)){pen=false;return}var x=n>1?i*200/(n-1):100;d+=(pen?'L':'M')+x.toFixed(1)+' '+yy(y);pen=true});return d}
  function dot(v,cls){var y=v[v.length-1];return isNum(y)?'<circle class="'+cls+'" cx="199" cy="'+yy(y)+'" r="2.6"/>':''}
  var d0=HIST.length?String(dayWords(HIST[0].day)).replace(/^\\w+ /,'').replace(/ \\d{4}$/,''):'',d1=HIST.length?String(dayWords(HIST[HIST.length-1].day)).replace(/^\\w+ /,'').replace(/ \\d{4}$/,''):'';
  return '<svg class="spark" viewBox="0 0 200 34" preserveAspectRatio="none"><path class="'+(b?'sd':'')+'" d="'+path(a)+'"/>'+(b?'<path class="su" d="'+path(b)+'"/>':'')+dot(a,b?'sd':'')+(b?dot(b,'su'):'')+'</svg>'+
    '<div class="pl"><span>last '+n+' days'+(b?' · <span class="down">longs</span> <span class="up">shorts</span>':'')+'</span><span>'+d0+' to '+d1+'</span></div>'}""")
rep("</style></head>",".spark{display:block;width:100%;height:34px;margin-top:12px}.spark path{fill:none;stroke:var(--mute);stroke-width:1.3;vector-effect:non-scaling-stroke}.spark path.sd{stroke:var(--down)}.spark path.su{stroke:var(--up)}.spark circle{fill:var(--ink)}.spark circle.sd{fill:var(--down)}.spark circle.su{fill:var(--up)}\n.foot .row2 span{overflow-wrap:anywhere;min-width:0}\n.pl{display:flex;justify-content:space-between;gap:8px;font-size:11px;color:var(--faint);margin-top:6px}\n</style></head>")
rep("function forcedTile(L,S,how){","function forcedTile(L,S,how,sp){")
rep("    '<div class=\"s\">'+esc(how||'')+'</div></div>';\n}","    '<div class=\"s\">'+esc(how||'')+'</div>'+(sp||'')+'</div>';\n}")
rep("BTC '+mv(plain('RET_BTC'))+' · ETH '+mv(plain('RET_ETH'))+'</div></div>'+","BTC '+mv(plain('RET_BTC'))+' · ETH '+mv(plain('RET_ETH'))+'</div>'+sparkHTML(series('RET'))+'</div>'+")
rep("Funding: '+fsTxt+'</div></div>'+","Funding: '+fsTxt+'</div>'+sparkHTML(series('OI_CHG'))+'</div>'+")
rep("forcedTile(mcell('LIQ_LONG'),mcell('LIQ_SHORT'),(M.LIQ_LONG&&M.LIQ_LONG.how)||'')+","forcedTile(mcell('LIQ_LONG'),mcell('LIQ_SHORT'),(M.LIQ_LONG&&M.LIQ_LONG.how)||'',sparkHTML(series('LIQ_LONG'),series('LIQ_SHORT')))+")
rep("rw(vl.why))+'</div></div>'+","rw(vl.why))+'</div>'+sparkHTML(series('VOL'))+'</div>'+")
rep("Market median '+mv(mcell('RET'))+'</div></div>'+","Market median '+mv(mcell('RET'))+'</div>'+sparkHTML(series('RET',c))+'</div>'+")
rep("'<span>Funding state</span><span>'+fstateHTML(fs)+'</span></div></div>'+","'<span>Funding state</span><span>'+fstateHTML(fs)+'</span></div>'+sparkHTML(series('OI_USD',c,true))+'<div class=\"pl\" style=\"margin-top:0\"><span>the line: open interest in dollars</span></div></div>'+")
rep("forcedTile(cell(c,'LIQ_LONG'),cell(c,'LIQ_SHORT'),'Binance, sampled')+","forcedTile(cell(c,'LIQ_LONG'),cell(c,'LIQ_SHORT'),'Binance, sampled',sparkHTML(series('LIQ_LONG',c),series('LIQ_SHORT',c)))+")
rep("trades today vs the median of its last 14 days</div></div>'+","trades today vs the median of its last 14 days</div>'+sparkHTML(series('VOL',c))+'<div class=\"pl\" style=\"margin-top:0\"><span>the line: volatility</span></div></div>'+")
rep("'<div class=\"row2\"><span>Day file INTEL_'+esc(D.day)+'.json · '","'<div class=\"row2\"><span>Day file '+esc(INFO.file||('INTEL_'+D.day+'.json'))+(INFO.sha?' · sha16 '+esc(INFO.sha):'')+' · '")
open(sys.argv[2],'w').write(s); print('ok', len(s))
