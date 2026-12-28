/* ---------- V10.2 (UI2 V2.29, refactor R5 finished; LIVE4 review UI-142041 must-fix 1): the shapes
   this page still drew with its own styled HTML and its own colours are drawn by the kit now: the heat maps (U2C.heatGrid, their swatches
   U2C.shadeSwatch), the tile map (U2C.treemap), the bars, markers and stacks (U2C.meter) and the columns
   (U2C.columns), all in the kit's inks (money blue, bleed orange; the page's green and red are gone from every drawing). The ladder's
   bars and its hourly heat map (ladderProfile, ladderHeat, heatScale9) were no longer called since V2.28 (the ladder is on the coin's
   day chart): they leave the page. The page writes
   HTML text, so it takes each shape's outerHTML (kitHTML); every word, title and number stays the page's. Tools:
   tools/make_intel_v10_v3.py (V2.31: the quadrant glyph by a fixed class, quadHTML; the look as V2.30). ---------- */
function kitHTML(n){return n&&n.outerHTML||''}
function kitBreak(e,x){e.textContent='';U2C.nothingHere(e,{word:'BREAK',why:'the kit could not draw this: '+String(x&&x.message||x)})}
/* every coin by hour, best day first (the four tabs): one row a coin */
function marketHeat(){var tabs=[['Move','PATH'],['Forced','LIQ'],['Aggressive','NET_TAKER_H'],['Futures vs spot','PREMIUM_H']];
  var rows=NAMES.slice().sort(function(a,b){var x=cell(a,'RET').v,y=cell(b,'RET').v;return (y==null?-1e9:y)-(x==null?-1e9:x)});
  var t=tabs[HM_TAB],get=function(c){if(t[1]==='PATH'){var p=der(c,'PATH');return Array.isArray(p.v)?p.v:null}
    if(t[1]==='LIQ'){var a=cell(c,'LIQ_LONG_H').v,b=cell(c,'LIQ_SHORT_H').v;return Array.isArray(a)&&Array.isArray(b)?a.map(function(v,i){return isNum(v)&&isNum(b[i])?[b[i],v]:null}):null}
    if(t[1]==='NET_TAKER_H'){var n=der(c,'NET_TAKER_H');return Array.isArray(n.v)?n.v:null}var q=cell(c,'PREMIUM_H');return Array.isArray(q.v)?q.v:null};
  var data=rows.map(function(c){return [c,get(c)]}),mx=0;
  data.forEach(function(d){(d[1]||[]).forEach(function(v){if(Array.isArray(v))v.forEach(function(z){if(isNum(z)&&Math.abs(z)>mx)mx=Math.abs(z)});else if(isNum(v)&&Math.abs(v)>mx)mx=Math.abs(v)})});if(!mx)mx=1;
  var fmt=t[1]==='PATH'?function(v){return pctTxt(v,1,true)}:t[1]==='PREMIUM_H'?bpTxt:function(v){return usd(Math.abs(v))};
  /* a forced-orders hour holds shorts and longs: it is shaded by shorts minus longs (blue: more shorts forced out), as before */
  var g=U2C.heatGrid({cls:{grid:'heat big',row:'hrow',label:'hl',cell:'hc'},scale:{max:mx,curve:'sqrt',floor:0.1},read_from:srcOf(),
    rows:data.map(function(d){var cs=[];for(var k=0;k<24;k++){var v=d[1]?d[1][k]:null;cs.push(Array.isArray(v)?v[0]-v[1]:v)}return {label:d[0],href:'#coin='+encodeURIComponent(d[0]),cells:cs}}),
    tip:function(ri,k){var d=data[ri],v=d[1]?d[1][k]:null,tt=two(k)+':00 UTC · '+d[0]+' · ';
      return tt+(Array.isArray(v)?'shorts forced out '+usd(v[0])+', longs forced out '+usd(v[1]):isNum(v)?fmt(v):'No data')}});
  var h='<section id="mheat"><div class="sh"><div><h3>Which coins moved when?</h3><p>Every coin by hour, best day first. Blue = up / buyers / shorts forced out / futures above spot; orange = the other side.</p></div><div class="tabs" id="heatTabs">'+tabs.map(function(x,i){return '<button type="button" data-i="'+i+'" class="'+(i===HM_TAB?'on':'')+'">'+x[0]+'</button>'}).join('')+'</div></div>'+kitHTML(g);
  return h+axis24()+'<div class="legend"><span>'+kitHTML(U2C.shadeSwatch({role:'money',f:0.9}))+['up','buyers','shorts forced out','futures above spot'][HM_TAB]+'</span><span>'+kitHTML(U2C.shadeSwatch({role:'bleed',f:0.9}))+['down','sellers','longs forced out','futures below spot'][HM_TAB]+'</span><span>darker = bigger; hover a cell for its number; select a coin to open it</span></div></section>'}
/* the move in each trading session: one column a session */
function sessBars(S){if(!S||typeof S!=='object')return '<div class="emptybox">'+rw('No data')+'</div>';
  var ok=SESS.map(function(k){return S[k]}).filter(isNum),mx=ok.length?Math.max.apply(null,ok.map(Math.abs)):0;
  return kitHTML(U2C.columns({cls:{wrap:'sess',col:'sc',top:'sv',box:'sbox',label:'sl'},max:mx,min:2,round:true,
    cols:SESS.map(function(k){var v=S[k];return {top:isNum(v)?mv({v:v}):rw('No data'),v:isNum(v)?v:null,label:esc(k)+'<span>'+SESS_H[k]+'</span>'}})}))}
/* the same with the median coin's column outlined behind */
function sessPanel9(S,who,G){if(!S||typeof S!=='object')return sessPanel(S,who);var ok=SESS.map(function(k){return S[k]}).concat(G&&typeof G==='object'?SESS.map(function(k){return G[k]}):[]).filter(isNum),mx=ok.length?Math.max.apply(null,ok.map(Math.abs)):0;
  return '<section><div class="sh"><div><h3>Where did it happen?</h3><p>'+esc(who)+': the move in each trading session (UTC hours); the outlined bar behind is the median coin.</p></div></div>'+
    kitHTML(U2C.columns({cls:{wrap:'sess',col:'sc',top:'sv',box:'sbox s9',label:'sl'},max:mx,min:2,round:true,
      cols:SESS.map(function(k){var v=S[k],g=G&&G[k];return {top:isNum(v)?mv({v:v}):rw('No data'),v:isNum(v)?v:null,
        behind:{v:isNum(g)?g:null,tip:'median coin '+(isNum(g)?pctTxt(g,1,true):'No data')},
        label:esc(k)+'<span>'+SESS_H[k]+' · median '+(isNum(g)?pctTxt(g,1,true):'No data')+'</span>'}})}))+'</section>'}
/* 3b. the tile map: a coin a tile, its area its open interest, its shade its day's move, grouped by sector */
var MOVE_INK={scale:{max:0.05,curve:'sqrt',floor:0.4},within:0.0025,none:'soft'};
function treemap8(){var S=Array.isArray(M.SECTORS)?M.SECTORS:[],seen={},groups=[];
  S.forEach(function(s){var cs=(Array.isArray(s.coins)?s.coins:[]).filter(function(k){return COINS[k]&&isNum(der(k,'OI_USD').v)&&der(k,'OI_USD').v>0});cs.forEach(function(k){seen[k]=1});if(cs.length)groups.push({name:s.sector,coins:cs})});
  var other=NAMES.filter(function(k){return !seen[k]&&isNum(der(k,'OI_USD').v)&&der(k,'OI_USD').v>0});if(other.length)groups.push({name:'Other',coins:other});
  if(!groups.length)return sec8('Where did the money go?','','<div class="emptybox">'+rw('No data')+'</div>');
  groups.forEach(function(g){g.w=g.coins.reduce(function(a,k){return a+der(k,'OI_USD').v},0)});groups.sort(function(a,b){return b.w-a.w});
  /* V8.1 ('some names are not visible'): mid tiles show the name; tiles too small for a name are listed under the map */
  var m=U2C.treemap({W:1000,H:520,cls:{map:'tm8',tile:'tm',group:'tmg'},ink:MOVE_INK,read_from:srcOf(),
    groups:groups.map(function(g){return {name:g.name,w:g.w,items:g.coins.map(function(k){return {k:k,w:der(k,'OI_USD').v}}).sort(function(a,b){return b.w-a.w}).map(function(x){var k=x.k,r=cell(k,'RET').v;
      return {key:k,w:x.w,v:isNum(r)?r:null,href:'#coin='+encodeURIComponent(k),data:{coin:k},tip:k+' · '+(g.name)+' · '+(isNum(r)?pctTxt(r,1,true):'No data')+' · open interest '+usd(der(k,'OI_USD').v)}})}}),
    content:function(t,T){var k=t.key,r=t.v,big=T.w>58&&T.h>34,mid=!big&&T.w>30&&T.h>15;if(!big&&!mid)return null;
      return big?'<b>'+esc(k)+'</b><span class="num">'+(isNum(r)?pctTxt(r,1,true):'')+'</span>':(T.h>26?'<b class="sm">'+esc(k)+'</b><span class="num sm">'+(isNum(r)?pctTxt(r,1,true):'')+'</span>':T.w>70?'<b class="sm">'+esc(k)+' <span class="num">'+(isNum(r)?pctTxt(r,1,true):'')+'</span></b>':'<b class="sm">'+esc(k)+'</b>')}});
  var small=(m.small||[]).slice();
  return sec8('Where did the money go?','Each tile is a coin: size = open interest at '+esc(closeAt())+', colour = the day\'s move (strongest at ±5%, grey within ±0.25%), grouped by sector. Click a tile for the coin.',
    kitHTML(m)+'<div class="lnlab">'+[-0.05,-0.02,-0.005,0,0.005,0.02,0.05].map(function(v){return '<span>'+kitHTML(U2C.shadeSwatch({v:v,spec:MOVE_INK}))+' '+(v===0?'within ±0.25%':v===-0.05?'−5% or less':v===0.05?'+5% or more':pctTxt(v,1,true))+'</span>'}).join('')+'</div>'+(small.sort(function(a,b){return der(b,'OI_USD').v-der(a,'OI_USD').v}).length?'<div class="q2">Tiles too small to name ('+small.length+'), largest first</div><div class="chips tms">'+small.map(function(k){return coinLink(k,'<span class="c">'+esc(k)+'</span><span class="v">'+mv(cell(k,'RET'))+'</span>')}).join('')+'</div>':''))}
/* 4. return buckets (market.RETURN_BUCKETS): one column a bucket, a button that lists its coins */
function buckets8(){var B=M.RETURN_BUCKETS;if(!Array.isArray(B)||!B.length)return sec8('How broad was the move, coin by coin?','','<div class="emptybox">'+rw('No data')+'</div>');
  var mx=Math.max.apply(null,B.map(function(b){return isNum(b.n)?b.n:0}))||1;
  return sec8('How broad was the move, coin by coin?','Coins by their day\'s move. Click a bar for its coins.',kitHTML(U2C.columns({cls:{wrap:'bk8',col:'bkc',top:'bn num',box:'bb',label:'bl'},span:true,max:mx,min:3,
    cols:B.map(function(b,i){var n=isNum(b.n)?b.n:null,up=!(isNum(b.hi)&&b.hi<=0);
      return {tag:'button',attrs:{'data-i':i},tip:(b.coins||[]).join(', ')||'No coins',top:n==null?rw('No data'):String(n),v:n,role:up?'money':'bleed',label:esc(b.label||'')}})}))+'<div class="bkl" id="bkl"></div>')}
/* 6b. Hyperliquid by account size (signed bars from the middle) */
function cohort8(c){var G=c?function(k){return cell(c,k)}:mcell;if(hlUnavailable())return '';
  var R=[['Retail (under $10k)','HL_RETAIL_NET'],['Small ($10k to $100k)','HL_SMALL_NET'],['Large ($100k to $1M)','HL_LARGE_NET'],['Whales (over $1M)','HL_WHALE_NET']].map(function(x){return [x[0],G(x[1])]});
  var mx=Math.max.apply(null,R.map(function(x){return isNum(x[1].v)?Math.abs(x[1].v):0}))||1;
  var vs=R.map(function(x){return x[1].v}).filter(isNum),one=vs.length&&(vs.every(function(v){return v>0})||vs.every(function(v){return v<0}));
  /* V8.3 (blind test V2, QUANT 14:55:12Z): when every size group sits on the same side, say who took the other side */
  var note=one?'<div class="q2 co8n">All account sizes were net taker '+(vs[0]>0?'buyers':'sellers')+': the other side of their trades was resting (limit) orders, which these groups do not count.</div>':'';
  return sec8('Hyperliquid by account size','Hyperliquid (all accounts). Net taker dollars bought (+) or sold (−) by each size of account, '+(c?esc(c):'all coins')+'.',
    note+'<div class="co8">'+R.map(function(x){var v=x[1].v;return '<div class="cr"><span>'+x[0]+'</span>'+kitHTML(U2C.meter({kind:'signed',v:isNum(v)?v:null,max:mx,cls:{track:'cb',mid:'mid'}}))+'<span class="num">'+(isNum(v)?signedUsd(v)+' <span class="pill">'+(v>0?'net buyers':v<0?'net sellers':'even')+'</span>':rw(x[1].why))+'</span></div>'}).join('')+'</div>')}
/* 9. the last 14 days: coins x days from the history rows (the report day outlined) */
function grid14(c){var t=D14[D14T],k=t[1],rows=c?[c]:NAMES.slice().sort(function(a,b){var x=cell(a,'RET').v,y=cell(b,'RET').v;return (isNum(y)?y:-9)-(isNum(x)?x:-9)});
  if(HIST.length<2)return '<div class="emptybox">'+rw('No history')+'</div>';
  var all=[];rows.forEach(function(cn){HIST.forEach(function(h){var v=h14(h,cn,k);if(v!=null)all.push(Math.abs(v))})});all.sort(function(a,b){return a-b});
  var clip=all.length?all[Math.min(all.length-1,Math.floor(all.length*0.95))]:0;
  var g=U2C.heatGrid({flat:true,columns:'56px repeat('+HIST.length+',minmax(0,1fr))',cls:{grid:'g14',head:'dh',label:'rl',cell:'gc',cellTag:'span',mark:'rep'},
    head:HIST.map(function(x){return String(+String(x.day).slice(6))}),mark:HIST.length-1,scale:{max:clip||1,curve:'linear',floor:0.18},zero:true,within:clip?null:Infinity,none:'soft',read_from:srcOf(),
    rows:rows.map(function(cn){return {label:cn,href:'#coin='+encodeURIComponent(cn),cells:HIST.map(function(x){return h14(x,cn,k)})}}),
    tip:function(ri,j,v){return rows[ri]+' · '+dayWords(HIST[j].day)+' · '+(v==null?'No data':t[2](v))}});
  /* V8.3 (blind test V2): the values in words, not hover only: market = the 3 highest and 3 lowest coins on the report day; coin = its 3 highest and lowest days */
  var L=HIST[HIST.length-1],pr=function(a){return a.map(function(x){return '<span class="chip14"><b>'+esc(x[0])+'</b> <span class="num">'+t[2](x[1])+'</span></span>'}).join('')},words='';
  if(!c){var vals=rows.map(function(cn){return [cn,h14(L,cn,k)]}).filter(function(x){return x[1]!=null}).sort(function(a,b){return b[1]-a[1]});
    /* ties: when more coins share the 3rd value, say how many more (the cap of funding makes many equal) */
    var more=function(v,x){var n=vals.filter(function(y){return y[1]===x[1]}).length-v.filter(function(y){return y[1]===x[1]}).length;return n>0?'<span class="t">+'+n+' more at '+t[2](x[1])+'</span>':''};
    var top=vals.slice(0,3),bot=vals.slice(-3).reverse();
    words=vals.length?'<div class="w14"><span class="t">Highest on '+esc(dayWords(L.day))+'</span>'+pr(top)+more(top,top[top.length-1])+'<span class="t">Lowest</span>'+pr(bot)+more(bot,bot[bot.length-1])+'</div>':''}
  else{var dv=HIST.map(function(x){return [dayWords(x.day).replace(/ \d{4}$/,''),h14(x,c,k)]}).filter(function(x){return x[1]!=null}).sort(function(a,b){return b[1]-a[1]});
    words=dv.length?'<div class="w14"><span class="t">Its highest days</span>'+pr(dv.slice(0,3))+'<span class="t">Its lowest days</span>'+pr(dv.slice(-3).reverse())+'</div>':''}
  return kitHTML(g)+words+'<div class="lnlab"><span>'+esc(dayWords(HIST[0].day))+' to '+esc(dayWords(HIST[HIST.length-1].day))+'; the report day outlined</span><span>colour strongest at ±'+(clip?t[2](clip).replace(/^[+−]/,''):'No data')+' (the 95th percentile of this grid), orange below 0, blue above</span></div>'}
/* large fills, small fills and the edge minutes as steps to the takers' net (each step from the running total before it) */
function flowBar9(w,r,e,net){var xs=[['Large fills',w],['Small fills',r],['Last minutes, not split',e]];if(!xs.every(function(x){return x[1]&&isNum(x[1].v)}))return '';
  var pos=0,lo=0,hi=0,seg=xs.map(function(x){var a=pos,b=pos+x[1].v;pos=b;lo=Math.min(lo,a,b);hi=Math.max(hi,a,b);return [x[0],a,b,x[1].v]});
  return '<div class="fb9">'+kitHTML(U2C.meter({kind:'flow',lo:lo,hi:hi,cls:{track:'fbt'},segs:seg.map(function(g){return {a:g[1],b:g[2],tip:g[0]+': '+signedUsd(g[3])}}),
      marks:[{at:0,cls:'z'}].concat(net&&isNum(net.v)?[{at:net.v,cls:'n'}]:[])}))+
    '<div class="fbl">'+seg.map(function(g){return '<span><span class="'+(g[3]>=0?'up':'down')+'">'+(g[3]>=0?'▲':'▼')+'</span> '+esc(g[0])+' <span class="num">'+signedUsd(g[3])+'</span></span>'}).join('')+
    '<span class="fbn">= Takers\' net <span class="num">'+(net&&isNum(net.v)?signedUsd(net.v):rw('No data'))+'</span></span></div></div>'}
/* the share bars and markers of the panels (crowd, breadth, book imbalance, where it closed, who drove the move) */
function shareBar(x){return kitHTML(U2C.meter({kind:'fill',v:x,max:1,role:'money',track:{role:'bleed'},cls:{track:'cbar'}}))}
function gaugeBar(v){return kitHTML(U2C.meter({kind:'mark',v:Math.max(-1,Math.min(1,v)),lo:-1,hi:1,mid:true,track:{from:'bleed',to:'money',f:1},cls:{track:'gtrack',mid:'gmid',mark:'gmk'}}))}
function closeBar(p){return kitHTML(U2C.meter({kind:'mark',v:p==null?null:Math.max(0,Math.min(1,p)),lo:0,hi:1,track:{from:'bleed',to:'money',f:0.13},opacity:p==null?0.45:null,cls:{track:'track',mark:'mk'}}))}
var QUAD_INK={NEW_LONGS:['money',1],SHORT_COVERING:['money',0.55],NEW_SHORTS:['bleed',1],LONG_UNWIND:['bleed',0.55],NO_CLEAR_DRIVER:['faint',1]};
function quadStack(ks,qc){return kitHTML(U2C.meter({kind:'parts',cls:{track:'stack'},parts:ks.map(function(k){var q=QUAD_INK[k]||['faint',1];
  return {n:qc[k],role:q[0],f:q[1],textInk:q[0]==='faint'?'ink':null,html:(QUAD_G[k]||'')+' '+qc[k],tip:word(QUAD,k)+': '+qc[k]+' coins'}})}))}
/* the quadrant word's glyph (V2.31, LIVE4 UI-162937 item A: its colour was set from a value in an inline style): now a fixed class per quadrant
   (qg-<quadrant>, made by make_intel_v10_v3.py in the page's style: the same up, up2, down, down2, mute inks as V2.30; a look change is the owner's) */
function quadHTML(q,short){if(q.v==null)return rw(q.why);var k=q.v;   /* V2.31: the glyph's ink by a fixed class of the page's own (qg-<quadrant>), never a colour from a value (LIVE4 UI-162937 item A); the look as V2.30 */
  return '<span class="'+(QUAD_G[k]?'qg-'+k:'')+'">'+(QUAD_G[k]||'')+'</span> '+esc(word(QUAD,k))}
function quadSwatch(k){var q=QUAD_INK[k]||['faint',1];return kitHTML(U2C.shadeSwatch({role:q[0],f:q[1]}))}
