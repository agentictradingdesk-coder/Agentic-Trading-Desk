/* ---------- V8 report (UI, 28 Oct 2026; QUANT brief docs/design/PROMPT_UI_INTEL_V8_REPORT.md 2b5a312f, interface 5i dbdd6246; QUANT blind test 12:55:33Z). The page prints the file; drawing
   only: tile and bar sizes, colour scales (clipped at the grid's own 5th/95th percentile, the clip printed). Sections in the brief's order. */
var GROUPS8=[['day','The day','What happened on '+dayWords(D.day)+'?'],['why','Why','What news moved it?'],
  ['drove','Who drove it','Who was in, who was aggressive, who paid?'],['forced','Forced out','Who was forced out, and when?'],
  ['when','When','When and where did it happen?'],['days14','Last 14 days','How did the day sit in its last 14 days?'],
  ['unusual','Unusual','What was unusual on '+dayWords(D.day)+'?'],['risk','Into the next day','As of '+closeAt()+': key levels, forced orders, what was scheduled'],
  ['coins','Coins','Who led and who lagged?']];
var GALIAS8={next:'risk',move:'when',positioning:'drove',flows:'drove',brief:'day'};
var PLACE8=[[/^The day in 5 lines$/,'day'],[/^Totals$/,'day'],[/^Where did the money go\?/,'day'],[/^How broad was the move, coin by coin\?/,'day'],[/^Was the move big\?/,'day'],
  [/^Why did .* move\?/,'why'],
  [/^Who paid funding\?/,'drove'],[/^Futures vs spot$/,'drove'],[/^Futures vs spot, funding and the book$/,'drove'],[/^Hyperliquid/,'drove'],[/^(Whales or retail|Large or small trades) on Binance\?/,'drove'],[/^Who was aggressive\?/,'drove'],
  [/^Who was forced out\?/,'forced'],[/^Worst minute$/,'forced'],
  [/^When did .* move/,'when'],[/^Where did it happen\?/,'when'],[/^Which coins moved when\?/,'when'],[/^Sectors$/,'when'],
  [/^The last 14 days$/,'days14'],[/^Unusual on /,'unusual'],
  [/^Key levels$/,'risk'],[/^Where were the forced orders\?/,'risk'],[/^Most at risk at the close$/,'risk'],[/^Forced orders through the day$/,'risk'],[/^Cost and crowding at the close$/,'risk'],[/^What was scheduled after the day\?/,'risk'],
  [/^Which coins stood out\?/,'coins'],[/^All coins$/,'coins'],[/^Peers/,'coins']];
var COLLAPSE8=[/^Which coins moved when\?/,/^All coins$/];
var ESTIM8=[/^Where were the forced orders\?/,/^Forced orders through the day$/];
function placeOf8(t){for(var i=0;i<PLACE8.length;i++)if(PLACE8[i][0].test(t))return PLACE8[i][1];return null}
function splitTwo8(sec){var two=sec.querySelector(':scope > .two');if(!two)return [sec];var kids=[].slice.call(two.children);
  if(kids.length<2||!kids.every(function(k){return h3of(k)}))return [sec];
  var g=kids.map(function(k){return placeOf8(h3of(k))});if(g.every(function(x){return x===g[0]}))return [sec];
  return kids.map(function(k){var s=document.createElement('section');s.appendChild(k);return s})}
function sec8(title,sub,body,id){return '<section'+(id?' id="'+id+'"':'')+'><div class="sh"><div><h3>'+esc(title)+'</h3>'+(sub?'<p>'+sub+'</p>':'')+'</div></div>'+body+'</section>'}
/* 1. the day in 5 lines (market.HEADLINES, printed as written, in order) */
function headlines8(){var H=M.HEADLINES;if(!Array.isArray(H))return sec8('The day in 5 lines','The closed day in findings, from the daily file.','<div class="emptybox">'+rw('No data')+'</div>');
  return sec8('The day in 5 lines','The closed day in findings, from the daily file.',H.length?'<ol class="hl8">'+H.map(function(x){return '<li>'+esc(x)+'</li>'}).join('')+'</ol>':'<div class="emptybox">No findings in the file for this day.</div>')}
/* 2. totals strip (dated) */
function totals8(c){var G=c?function(k){return cell(c,k)}:mcell,R=c?function(k){return der(c,k)}:mcell;
  var it=[['Longs forced out',G('LIQ_LONG'),function(v){return usd(v)}],['Shorts forced out',G('LIQ_SHORT'),function(v){return usd(v)}],['Forced vs a usual day',R('LIQ_VS_USUAL'),function(v){return v.toFixed(1)+'×'}],
    ['Open interest',G('OI_CHG'),function(v){return pctTxt(v,1,true)}],['Binance takers, net',c?der(c,'NET_TAKER'):mcell('NET_TAKER'),function(v){return signedUsd(v)}],
    [(R('FUNDING_PAID').v<0?'Funding over the day, shorts paid longs':'Funding over the day, longs paid shorts'),R('FUNDING_PAID'),function(v){return usd(Math.abs(v))}],['Hyperliquid whales, net',G('HL_WHALE_NET'),function(v){return signedUsd(v)}]];
  return sec8('Totals',(c?esc(c)+', ':'All coins, ')+esc(dayWords(D.day))+' 00:00-24:00 UTC.','<div class="tot8">'+it.map(function(x){return '<div><span class="t">'+x[0]+'</span><span class="v num">'+(x[1].v==null?rw(x[1].why):x[2](x[1].v))+'</span></div>'}).join('')+'</div>')}
/* 3. treemap: size = open interest (derived.OI_USD), colour = the day's move (RET, clipped at +/-5%, grey within +/-0.25%), grouped by sector */
function squarify(items,x,y,w,h){var out=[],rest=items.slice(),tot=rest.reduce(function(a,b){return a+b.w},0);if(!rest.length||tot<=0)return out;
  var scale=w*h/tot;rest=rest.map(function(r){return {r:r,a:r.w*scale}});
  function worst(row,side){var s=row.reduce(function(a,b){return a+b.a},0),mx=Math.max.apply(null,row.map(function(r){return r.a})),mn=Math.min.apply(null,row.map(function(r){return r.a}));return Math.max(side*side*mx/(s*s),s*s/(side*side*mn))}
  while(rest.length){var side=Math.min(w,h),row=[rest[0]],i=1;while(i<rest.length&&worst(row.concat([rest[i]]),side)<=worst(row,side)){row.push(rest[i]);i++}
    var s=row.reduce(function(a,b){return a+b.a},0),o=0;
    if(w>=h){var cw=s/h;row.forEach(function(q){var ch=q.a/cw;out.push({r:q.r,x:x,y:y+o,w:cw,h:ch});o+=ch});x+=cw;w-=cw}
    else{var rh=s/w;row.forEach(function(q){var qw=q.a/rh;out.push({r:q.r,x:x+o,y:y,w:qw,h:rh});o+=qw});y+=rh;h-=rh}
    rest=rest.slice(row.length)}
  return out}
function moveCol(r){if(!isNum(r))return 'var(--surface2)';if(Math.abs(r)<0.0025)return 'var(--neutral)';var k=Math.min(Math.abs(r)/0.05,1),a=(0.28+0.72*k).toFixed(2);
  return r>0?'rgba(91,157,255,'+a+')':'rgba(255,138,61,'+a+')'}
function treemap8(){var S=Array.isArray(M.SECTORS)?M.SECTORS:[],seen={},groups=[];
  S.forEach(function(s){var cs=(Array.isArray(s.coins)?s.coins:[]).filter(function(k){return COINS[k]&&isNum(der(k,'OI_USD').v)&&der(k,'OI_USD').v>0});cs.forEach(function(k){seen[k]=1});if(cs.length)groups.push({name:s.sector,coins:cs})});
  var other=NAMES.filter(function(k){return !seen[k]&&isNum(der(k,'OI_USD').v)&&der(k,'OI_USD').v>0});if(other.length)groups.push({name:'Other',coins:other});
  if(!groups.length)return sec8('Where did the money go?','','<div class="emptybox">'+rw('No data')+'</div>');
  groups.forEach(function(g){g.w=g.coins.reduce(function(a,k){return a+der(k,'OI_USD').v},0)});groups.sort(function(a,b){return b.w-a.w});
  var W=1000,H=520,tiles='',labels='',small=[];  /* V8.1 ('some names are not visible'): mid tiles show the name; tiles too small for a name are listed under the map */
  squarify(groups,0,0,W,H).forEach(function(G){var g=G.r,cs=g.coins.map(function(k){return {k:k,w:der(k,'OI_USD').v}}).sort(function(a,b){return b.w-a.w});
    squarify(cs,G.x,G.y,G.w,G.h).forEach(function(T){var k=T.r.k,r=cell(k,'RET').v,big=T.w>58&&T.h>34,mid=!big&&T.w>30&&T.h>15;if(!big&&!mid)small.push(k);
      tiles+='<a class="tm" href="#coin='+encodeURIComponent(k)+'" data-coin="'+esc(k)+'" style="left:'+(T.x/W*100).toFixed(3)+'%;top:'+(T.y/H*100).toFixed(3)+'%;width:'+(T.w/W*100).toFixed(3)+'%;height:'+(T.h/H*100).toFixed(3)+'%;background:'+moveCol(r)+'" title="'+esc(k+' · '+(g.name)+' · '+(isNum(r)?pctTxt(r,1,true):'No data')+' · open interest '+usd(der(k,'OI_USD').v))+'">'+(big?'<b>'+esc(k)+'</b><span class="num">'+(isNum(r)?pctTxt(r,1,true):'')+'</span>':mid?'<b class="sm">'+esc(k)+'</b>':'')+'</a>'});
    if(G.w>=90&&G.h>=40)labels+='<span class="tmg" style="left:'+(G.x/W*100).toFixed(3)+'%;top:'+(G.y/H*100).toFixed(3)+'%;width:'+(G.w/W*100).toFixed(3)+'%;height:'+(G.h/H*100).toFixed(3)+'%"><i>'+esc(g.name)+'</i></span>'});
  return sec8('Where did the money go?','Each tile is a coin: size = open interest at '+esc(closeAt())+', colour = the day\'s move (strongest at ±5%, grey within ±0.25%), grouped by sector. Click a tile for the coin.',
    '<div class="tm8">'+tiles+labels+'</div>'+'<div class="lnlab"><span><span class="sw" style="background:rgba(255,138,61,1)"></span> −5% or less</span><span><span class="sw" style="background:var(--neutral)"></span> within ±0.25%</span><span><span class="sw" style="background:rgba(91,157,255,1)"></span> +5% or more</span></div>'+(small.sort(function(a,b){return der(b,'OI_USD').v-der(a,'OI_USD').v}).length?'<div class="q2">Tiles too small to name ('+small.length+'), largest first</div><div class="chips tms">'+small.map(function(k){return coinLink(k,'<span class="c">'+esc(k)+'</span><span class="v">'+mv(cell(k,'RET'))+'</span>')}).join('')+'</div>':''))}
/* 4. return buckets (market.RETURN_BUCKETS) */
function buckets8(){var B=M.RETURN_BUCKETS;if(!Array.isArray(B)||!B.length)return sec8('How broad was the move, coin by coin?','','<div class="emptybox">'+rw('No data')+'</div>');
  var mx=Math.max.apply(null,B.map(function(b){return isNum(b.n)?b.n:0}))||1;
  return sec8('How broad was the move, coin by coin?','Coins by their day\'s move. Click a bar for its coins.','<div class="bk8">'+B.map(function(b,i){var n=isNum(b.n)?b.n:null,up=!(isNum(b.hi)&&b.hi<=0);
    return '<button type="button" class="bkc" data-i="'+i+'" title="'+esc((b.coins||[]).join(', ')||'No coins')+'"><span class="bn num">'+(n==null?rw('No data'):n)+'</span><span class="bb"><i class="'+(up?'up':'down')+'" style="height:'+(n?Math.max(3,n/mx*100):0)+'%"></i></span><span class="bl">'+esc(b.label||'')+'</span></button>'}).join('')+'</div><div class="bkl" id="bkl"></div>')}
function hookBuckets(){var B=M.RETURN_BUCKETS;[].forEach.call(page.querySelectorAll('.bkc'),function(b){b.onclick=function(){var x=B[+b.dataset.i]||{},l=$('bkl');
  [].forEach.call(page.querySelectorAll('.bkc'),function(o){o.classList.toggle('on',o===b)});
  l.innerHTML='<div class="q2">'+esc(x.label||'')+': '+(isNum(x.n)?x.n:0)+' coins</div>'+((x.coins||[]).length?'<div class="chips">'+x.coins.map(function(k){return coinLink(k,'<span class="c">'+esc(k)+'</span><span class="v">'+mv(cell(k,'RET'))+'</span>')}).join('')+'</div>':'<div class="emptybox">No coins in this bucket.</div>')}})}
/* 6b. Hyperliquid by account size (signed bars) */
function cohort8(c){var G=c?function(k){return cell(c,k)}:mcell;if(hlUnavailable())return '';
  var R=[['Retail (under $10k)','HL_RETAIL_NET'],['Small ($10k to $100k)','HL_SMALL_NET'],['Large ($100k to $1M)','HL_LARGE_NET'],['Whales (over $1M)','HL_WHALE_NET']].map(function(x){return [x[0],G(x[1])]});
  var mx=Math.max.apply(null,R.map(function(x){return isNum(x[1].v)?Math.abs(x[1].v):0}))||1;
  var vs=R.map(function(x){return x[1].v}).filter(isNum),one=vs.length&&(vs.every(function(v){return v>0})||vs.every(function(v){return v<0}));
  /* V8.3 (blind test V2, QUANT 14:55:12Z): when every size group sits on the same side, say who took the other side */
  var note=one?'<div class="q2 co8n">All account sizes were net taker '+(vs[0]>0?'buyers':'sellers')+': the other side of their trades was resting (limit) orders, which these groups do not count.</div>':'';
  return sec8('Hyperliquid by account size','Hyperliquid, not reviewed. Net taker dollars bought (+) or sold (−) by each size of account, '+(c?esc(c):'all coins')+'.',
    note+'<div class="co8">'+R.map(function(x){var v=x[1].v,w=isNum(v)?Math.abs(v)/mx*50:0;return '<div class="cr"><span>'+x[0]+'</span><div class="cb"><span class="mid"></span>'+(isNum(v)?'<i class="'+(v>=0?'up':'down')+'" style="'+(v>=0?'left:50%':'right:50%')+';width:'+w.toFixed(2)+'%"></i>':'')+'</div><span class="num">'+(isNum(v)?signedUsd(v)+' <span class="pill">'+(v>0?'net buyers':v<0?'net sellers':'even')+'</span>':rw(x[1].why))+'</span></div>'}).join('')+'</div>')}
/* 7. who was forced out */
function forced8(c){var G=c?function(k){return cell(c,k)}:mcell,R=c?der(c,'LIQ_VS_USUAL'):mcell('LIQ_VS_USUAL'),l=G('LIQ_LONG'),s=G('LIQ_SHORT');
  var b='<div class="tot8"><div><span class="t">Longs forced out</span><span class="v num">'+(l.v==null?rw(l.why):usd(l.v))+'</span></div><div><span class="t">Shorts forced out</span><span class="v num">'+(s.v==null?rw(s.why):usd(s.v))+'</span></div><div><span class="t">Against a usual day</span><span class="v num">'+(R.v==null?rw(R.why):R.v.toFixed(1)+'×')+'</span></div></div>';
  if(!c)b+='<div class="lists" style="margin-top:18px">'+chipsOf('Most forced out',M.MOST_LIQUIDATED,function(k){var a=cell(k,'LIQ_LONG').v,z=cell(k,'LIQ_SHORT').v;return isNum(a)&&isNum(z)?usd(a+z):''})+'</div>';
  return sec8('Who was forced out?',(c?esc(c):'All coins')+', liquidations on the day.',b)}
/* 9. the last 14 days: coins x days from the history rows (the report day outlined) */
var D14=[['Funding a year','FUND_ANN_BN',function(v){return ann(v)}],['Open interest change','OI_CHG',function(v){return pctTxt(v,1,true)}],['Day move','RET',function(v){return pctTxt(v,1,true)}]],D14T=0;
function h14(row,c,k){var r=row&&row.coins&&row.coins[c];if(!r)return null;var v=(r.derived&&k in r.derived)?r.derived[k]:r[k];return isNum(v)?v:null}
function grid14(c){var t=D14[D14T],k=t[1],rows=c?[c]:NAMES.slice().sort(function(a,b){var x=cell(a,'RET').v,y=cell(b,'RET').v;return (isNum(y)?y:-9)-(isNum(x)?x:-9)});
  if(HIST.length<2)return '<div class="emptybox">'+rw('No history')+'</div>';
  var all=[];rows.forEach(function(cn){HIST.forEach(function(h){var v=h14(h,cn,k);if(v!=null)all.push(Math.abs(v))})});all.sort(function(a,b){return a-b});
  var clip=all.length?all[Math.min(all.length-1,Math.floor(all.length*0.95))]:0;
  var col=function(v){if(v==null)return 'var(--surface2)';if(!clip)return 'var(--neutral)';var q=Math.min(Math.abs(v)/clip,1),a=(0.18+0.82*q).toFixed(2);return v>0?'rgba(91,157,255,'+a+')':v<0?'rgba(255,138,61,'+a+')':'var(--neutral)'};
  var h='<div class="g14" style="grid-template-columns:56px repeat('+HIST.length+',minmax(0,1fr))"><span></span>'+HIST.map(function(x,i){var d=String(x.day);return '<span class="dh'+(i===HIST.length-1?' rep':'')+'">'+(+d.slice(6))+'</span>'}).join('');
  rows.forEach(function(cn){h+='<a class="rl" href="#coin='+encodeURIComponent(cn)+'">'+esc(cn)+'</a>'+HIST.map(function(x,i){var v=h14(x,cn,k);return '<span class="gc'+(i===HIST.length-1?' rep':'')+'" style="background:'+col(v)+'" title="'+esc(cn+' · '+dayWords(x.day)+' · '+(v==null?'No data':t[2](v)))+'"></span>'}).join('')});
  /* V8.3 (blind test V2): the values in words, not hover only: market = the 3 highest and 3 lowest coins on the report day; coin = its 3 highest and lowest days */
  var L=HIST[HIST.length-1],pr=function(a){return a.map(function(x){return '<span class="chip14"><b>'+esc(x[0])+'</b> <span class="num">'+t[2](x[1])+'</span></span>'}).join('')},words='';
  if(!c){var vals=rows.map(function(cn){return [cn,h14(L,cn,k)]}).filter(function(x){return x[1]!=null}).sort(function(a,b){return b[1]-a[1]});
    /* ties: when more coins share the 3rd value, say how many more (the cap of funding makes many equal) */
    var more=function(v,x){var n=vals.filter(function(y){return y[1]===x[1]}).length-v.filter(function(y){return y[1]===x[1]}).length;return n>0?'<span class="t">+'+n+' more at '+t[2](x[1])+'</span>':''};
    var top=vals.slice(0,3),bot=vals.slice(-3).reverse();
    words=vals.length?'<div class="w14"><span class="t">Highest on '+esc(dayWords(L.day))+'</span>'+pr(top)+more(top,top[top.length-1])+'<span class="t">Lowest</span>'+pr(bot)+more(bot,bot[bot.length-1])+'</div>':''}
  else{var dv=HIST.map(function(x){return [dayWords(x.day).replace(/ \d{4}$/,''),h14(x,c,k)]}).filter(function(x){return x[1]!=null}).sort(function(a,b){return b[1]-a[1]});
    words=dv.length?'<div class="w14"><span class="t">Its highest days</span>'+pr(dv.slice(0,3))+'<span class="t">Its lowest days</span>'+pr(dv.slice(-3).reverse())+'</div>':''}
  return h+'</div>'+words+'<div class="lnlab"><span>'+esc(dayWords(HIST[0].day))+' to '+esc(dayWords(HIST[HIST.length-1].day))+'; the report day outlined</span><span>colour strongest at ±'+(clip?t[2](clip).replace(/^[+−]/,''):'No data')+' (the 95th percentile of this grid), orange below 0, blue above</span></div>'}
function days14_8(c){return sec8('The last 14 days',(c?esc(c)+': its':'Every coin: its')+' last 14 days, one column a day; the highest and lowest are listed under the grid.',
  '<div class="tabs" id="t14">'+D14.map(function(t,i){return '<button type="button" data-i="'+i+'"'+(i===D14T?' class="on"':'')+'>'+t[0]+'</button>'}).join('')+'</div><div id="g14">'+grid14(c)+'</div>')}
function hook14(c){var t=$('t14');if(!t)return;[].forEach.call(t.querySelectorAll('button'),function(b){b.onclick=function(){D14T=+b.dataset.i;[].forEach.call(t.querySelectorAll('button'),function(o){o.classList.toggle('on',o===b)});$('g14').innerHTML=grid14(c)}})}
/* 10. unusual on D as its own section (the strip prints the file's flags; see unusualStrip) */
function unusual8(c){return '<section><div class="sh"><div><h3>Unusual on '+esc(dayWords(D.day))+'</h3><p>Flags written by the daily tool, highest first. Click one for its panel.</p></div></div>'+unusualStrip(c).replace('<span class="ut">Unusual on '+esc(dayWords(D.day))+'</span>','')+'</section>'}
/* plain words for the terms the page uses (blind test 12:55:33Z, item 4) */
function glossary8(){var W=[['bp','basis point: 0.01%. 10 bp = 0.1%.'],['Open interest (OI)','the dollars in open futures positions.'],['Taker','the side that crossed the spread: a market buy or a market sell.'],
  ['CVD','the running total of taker buys minus taker sells over the day.'],['Funding','what longs pay shorts (or the reverse) to hold a perpetual future; shown as a yearly rate.'],
  ['Funding z','how far the day\'s funding sat from the coin\'s own usual, in standard deviations.'],['Base (funding)','the exchange\'s default funding rate; below base = shorts paid more.'],
  ['Premium','the futures price over the spot index.'],['VWAP','the average price of the day, each minute weighted by the dollars traded.'],
  ['Forced orders (A6 model)','an estimate of positions that would be liquidated if price moved by each step; not measured.'],['P1, P2, P3','news importance: P1 = moves the market, P3 = minor.'],
  ['Top 100 / whales','top 100 = the 100 largest Hyperliquid positions in the coin; whales = Hyperliquid accounts over $1M.'],
  ['Top 100 minus crowd','the top 100 positions\' share long minus the share of all accounts long, in points: below 0 = the biggest positions were more short than the crowd.'],
  ['Sampled','Binance publishes at most one liquidation per coin per second, so its liquidation totals are a lower bound.'],
  ['Net taker buyers / sellers','an account size group that bought (or sold) with market orders on balance; the other side was resting limit orders.']];
  return '<details class="more gl8"><summary>Words used on this page</summary><dl>'+W.map(function(x){return '<dt>'+esc(x[0])+'</dt><dd>'+esc(x[1])+'</dd>'}).join('')+'</dl></details>'}
/* V8.3 (blind test V2): plain words where the term stands: a dotted underline with the meaning on hover, the first time in each panel */
var TIPS=[[/\bbp\b/,'basis point: 0.01%'],[/\bCVD\b/,'running total of taker buys minus taker sells'],[/\b(at|below|above) base\b/,'base = the exchange default funding rate'],
  [/\bsampled\b/,'Binance publishes at most one liquidation per coin per second: a lower bound'],[/\bP[123]\b/,'news importance: P1 moves the market, P3 minor'],
  [/[0-9] z\b/,'z = standard deviations from the coin\'s own usual'],[/Top 100 minus crowd/,'top 100 share long minus all accounts share long, in points']];
function explain8(){var w=document.createTreeWalker(page,NodeFilter.SHOW_TEXT,{acceptNode:function(n){var p=n.parentNode;return p.closest('ul.list,.gl8,abbr,script,style,button,.secbar,a.tm')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT}}),ns=[],n;
  while((n=w.nextNode()))ns.push(n);var done={};
  ns.forEach(function(n){var t=n.nodeValue,sec=n.parentNode.closest('section'),key=sec?([].indexOf.call(page.querySelectorAll('section'),sec)):-1;
    for(var i=0;i<TIPS.length;i++){var m=TIPS[i][0].exec(t);if(!m||done[key+'|'+i])continue;done[key+'|'+i]=1;var st=m.index+(m[0].charAt(0)>='0'&&m[0].charAt(0)<='9'?2:0),tx=m[0].charAt(0)>='0'&&m[0].charAt(0)<='9'?'z':m[0];
      var a=document.createElement('abbr');a.className='tip8';a.title=TIPS[i][1];a.textContent=tx;var after=n.splitText(st);after.nodeValue=after.nodeValue.slice(tx.length);n.parentNode.insertBefore(a,after);return}})}
function arrange8(c){var kids=[].slice.call(page.children),out={},last='day',GIDS8=GROUPS8.map(function(g){return g[0]});
  GIDS8.forEach(function(k){out[k]=[]});
  var add=function(html){var t=document.createElement('div');t.innerHTML=html;return t.firstChild};
  var extra=[];if(!c){extra.push(add(headlines8()),add(totals8(null)),add(treemap8()),add(buckets8()))}else extra.push(add(totals8(c)));
  extra.push(add(forced8(c)),add(days14_8(c)),add(unusual8(c)));var co=cohort8(c);if(co)extra.push(add(co));if(c)extra.push(add(peersSection(c)));
  var put=function(x){var t=h3of(x),g=x.classList&&(x.classList.contains('hero')||x.classList.contains('keys'))||!t?'day':placeOf8(t);
      if(!g){g=last;x.setAttribute('data-unplaced',t)}last=g;
      if(t&&anyOf(ESTIM8,t)){var h=x.querySelector('h3');h.insertAdjacentHTML('beforeend',' <span class="est" title="Estimated, not measured: read the sizes relative to each other">estimated</span>')}
      if(t&&anyOf(COLLAPSE8,t)){var d=document.createElement('details');d.className='more';d.innerHTML='<summary>Show: '+esc(t)+'</summary>';d.appendChild(x);x=d}
      out[g].push(x)};
  kids.forEach(function(n){
    if(n.tagName==='SECTION'&&!h3of(n)&&n.querySelector('.grid3')&&c){var t=document.createElement('div');t.innerHTML='<div class="sh"><div><h3>Futures vs spot, funding and the book</h3><p>'+esc(c)+' at '+esc(closeAt())+'.</p></div></div>';n.insertBefore(t.firstChild,n.firstChild)}
    (n.tagName==='SECTION'?splitTwo8(n):[n]).forEach(put)});
  /* the day: hero, (market) the 5 lines, totals, tiles, treemap, buckets; the new sections go to their place by title */
  extra.forEach(function(x){var t=h3of(x),g=placeOf8(t)||'day';if(g==='day'){var L=out.day,k=L.findIndex(function(y){return y.classList&&y.classList.contains('keys')});
      if(/^The day in 5 lines$|^Totals$/.test(t))L.splice(k>=0?k:L.length,0,x);else L.push(x)}else out[g].push(x)});
  /* keep the day's order: hero, 5 lines, totals, tiles, treemap, buckets, was the move big */
  var rank=function(x){var t=h3of(x);return x.classList&&x.classList.contains('hero')?0:/^The day in 5 lines$/.test(t)?1:/^Totals$/.test(t)?2:x.classList&&x.classList.contains('keys')?3:/^Where did the money go/.test(t)?4:/^How broad was the move, coin/.test(t)?5:6};
  out.day.sort(function(a,b){return rank(a)-rank(b)});
  out.drove.sort(function(a,b){var r=function(x){var t=h3of(x);return /^(Whales or retail|Large or small trades)/.test(t)?0:/^Hyperliquid by account/.test(t)?1:/^Hyperliquid/.test(t)?2:/^Who was aggressive/.test(t)?3:/^Futures vs spot/.test(t)?4:5};return r(a)-r(b)});
  out.forced.sort(function(a,b){return (/^Who was forced out/.test(h3of(a))?0:1)-(/^Who was forced out/.test(h3of(b))?0:1)});
  page.innerHTML='';
  var bar=document.createElement('nav');bar.className='secbar';bar.setAttribute('aria-label','Sections');
  bar.innerHTML=GROUPS8.map(function(g,i){return '<button type="button" data-go="'+g[0]+'"><span class="sn">'+(i+1)+'</span>'+esc(c&&g[0]==='coins'?'Peers':g[1])+'</button>'}).join('');
  page.appendChild(bar);
  GROUPS8.forEach(function(g,i){var w=document.createElement('div');w.className='grp';w.id='g-'+g[0];
    w.innerHTML='<div class="gh"><span class="gn">'+(i+1)+'</span><span class="gt">'+esc(c&&g[0]==='coins'?'Peers':g[1])+'</span><span class="gq">'+esc(c&&g[0]==='coins'?'Its sector and neighbours.':g[2])+'</span></div>';
    var xs=out[g[0]];if(!xs.length){var e=document.createElement('div');e.className='emptybox';e.innerHTML=rw('No data')+(c?' for this coin.':' for this day.');xs=[e]}
    xs.forEach(function(x){w.appendChild(x)});page.appendChild(w)});
  page.appendChild(add(glossary8()));
  function go(id){id=GALIAS8[id]||id;var t=$('g-'+id);if(t)t.scrollIntoView({behavior:'auto',block:'start'})}
  [].forEach.call(page.querySelectorAll('[data-go]'),function(b){var id=GALIAS8[b.getAttribute('data-go')]||b.getAttribute('data-go');if(GIDS8.indexOf(id)<0)id='day';b.setAttribute('data-go',id);b.onclick=function(){go(id)}});
  hookBuckets();hook14(c);explain8();
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){[].forEach.call(bar.children,function(b){b.classList.toggle('on',b.getAttribute('data-go')===e.target.id.slice(2))})}})},{rootMargin:'-60px 0px -70% 0px'});
    [].forEach.call(page.querySelectorAll('.grp'),function(g){io.observe(g)})}}
