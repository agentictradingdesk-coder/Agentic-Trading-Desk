/* ---------- V9 (UI, 28 Oct 2026; QUANT brief docs/design/PROMPT_UI_INTEL_V9_CHARTS.md, interface 5k 213cda69). V9.0: two sections at the top of The day: "What changed since
   the day before" (market.CHANGES / coins[C].derived.CHANGES) and "Worth watching" (market.WATCH). Printed as written; the before -> after
   pair is the file's yesterday/today in the row's units (format only). ---------- */
var PENDSEC9=null;
function chv9(k,v){if(typeof v==='string')return esc(FSTATE[v]||QUAD[v]||v);if(!isNum(v))return null;
  if(/^(RET|OI_CHG)$/.test(k))return pctTxt(v,1,true);if(/^(UP|HL_ACCTS_LONG_SHARE)$/.test(k))return pctTxt(v,0,false);
  if(/^LIQ_TOTAL$/.test(k))return usd(v);if(/^(NET_TAKER|HL_WHALE_NET)$/.test(k))return signedUsd(v);if(/COUNTS\./.test(k))return String(v);return null}
function changes9(c){var X=c?der(c,'CHANGES').v:M.CHANGES,why=c?'No previous report for this coin.':(M.CHANGES_REASON==='NO_PREVIOUS_DAY'?'No previous report to compare.':rw('No data'));
  var sub=(c?esc(c)+': its':'The market: its')+' biggest changes against the report of the day before. Click one for its section.';
  if(!Array.isArray(X))return sec8('What changed since the day before',sub,'<div class="emptybox">'+why+'</div>');
  if(!X.length)return sec8('What changed since the day before',sub,'<div class="emptybox">Nothing changed much since the day before.</div>');
  return sec8('What changed since the day before',sub,'<div class="ch9">'+X.slice(0,5).map(function(x){var a=chv9(x.key,x.yesterday),b=chv9(x.key,x.today);
    return '<button type="button" class="ch9r" data-go="'+esc(x.section||'day')+'"><span class="ct">'+esc(x.text||'Changed')+'</span>'+(a!=null&&b!=null?'<span class="cp num"><span class="cy">'+a+'</span><span class="ca">→</span><span class="cn">'+b+'</span></span>':'<span></span>')+'</button>'}).join('')+'</div>')}
function watch9(){var W=M.WATCH,sub='Facts of the day that line up. Not advice.';
  if(!Array.isArray(W))return sec8('Worth watching',sub,'<div class="emptybox">'+rw('No data')+'</div>');
  if(!W.length)return sec8('Worth watching',sub,'<div class="emptybox">No coin had two facts lining up on the day.</div>');
  return sec8('Worth watching',sub,'<div class="w9">'+W.slice(0,5).map(function(w){
    return '<div class="w9c"><div class="w9h"><a class="w9n" href="#coin='+encodeURIComponent(w.coin)+'">'+esc(w.coin)+'</a><span class="num">'+mv({v:isNum(w.ret)?w.ret:null,why:'No data'})+'</span></div>'+
      '<p class="w9y">'+esc(w.why||'')+'</p><div class="w9s">'+(Array.isArray(w.signals)?w.signals:[]).map(function(s){
        return '<a class="w9g" href="#coin='+encodeURIComponent(w.coin)+'" data-sec="'+esc(GALIAS8[s.section]||s.section||'day')+'"'+(s.why?' title="'+esc(s.why)+'"':'')+'>'+esc(s.text||'')+(s.why?'<span class="w9w">'+esc(s.why)+'</span>':'')+'</a>'}).join('')+'</div></div>'}).join('')+'</div>')}
function v9(c){if(!c&&LWC9){try{LWC9.remove()}catch(e){}LWC9=null;window.LWC9=null}var g=$('g-day');if(!g)return;var add=function(h){var t=document.createElement('div');t.innerHTML=h;return t.firstChild};
  var secs=[].slice.call(g.querySelectorAll(':scope > section')),after=null;
  secs.forEach(function(s){var t=h3of(s);if(c?/^Totals$/.test(t):/^The day in 5 lines$/.test(t))after=s});
  var nodes=[add(changes9(c))];if(!c)nodes.push(add(watch9()));
  var ref=after?after.nextSibling:g.querySelector(':scope > section');nodes.forEach(function(n){g.insertBefore(n,ref)});
  var GIDS8=GROUPS8.map(function(x){return x[0]});
  [].forEach.call(g.querySelectorAll('.ch9r[data-go]'),function(b){var id=GALIAS8[b.getAttribute('data-go')]||b.getAttribute('data-go');if(GIDS8.indexOf(id)<0)id='day';b.setAttribute('data-go',id);
    b.onclick=function(){var t=$('g-'+id);if(t)t.scrollIntoView({behavior:'auto',block:'start'})}});
  [].forEach.call(g.querySelectorAll('.w9g'),function(a){a.addEventListener('click',function(){PENDSEC9=a.getAttribute('data-sec')})});
  if(c){var w=[].slice.call(page.querySelectorAll('section')).find(function(s){return /^When did .* move, and when did it break\?/.test(h3of(s))});
    if(w){var sh=w.querySelector('.sh');
      [].slice.call(w.children).forEach(function(k){if(k!==sh)w.removeChild(k)});sh.querySelector('p').textContent=chart9sub(c);var d=document.createElement('div');d.innerHTML=chart9html(c);while(d.firstChild)w.appendChild(d.firstChild);chart9(c)}}
  if(!c){var wm=[].slice.call(page.querySelectorAll('section')).find(function(s){return /^When did it move, and when did it break\?/.test(h3of(s))});
    if(wm){var shm=wm.querySelector('.sh');shm.querySelector('p').textContent='Every coin from the day open (00:00) to the close (24:00 UTC), thin lines; the median coin bold; the 3 best and 3 worst of the day named at the right with their day move. Under it, on the same hours: forced orders (Binance, sampled) and Binance takers.';
      [].slice.call(wm.children).forEach(function(k){if(k!==shm)wm.removeChild(k)});var dm=document.createElement('div');dm.innerHTML=mchart9html();while(dm.firstChild)wm.appendChild(dm.firstChild);mchart9()}}
  if(c&&PENDSEC9){var id=PENDSEC9;PENDSEC9=null;if(GIDS8.indexOf(id)<0)id='day';var t=$('g-'+id);if(t)setTimeout(function(){t.scrollIntoView({behavior:'auto',block:'start'})},0)}}
/* V9.1 (brief section 2.1): the coin's day as hourly candles with 4 panes under it on the same hours (forced orders, open interest, funding,
   takers + CVD), one crosshair through all panes and one read-out of that hour. TradingView Lightweight Charts 5.2.1 (Apache-2.0), vendored
   flat in static/ (u2_server serves static/<basename> only). Drawing only: every value is the file's (derived.CANDLES_H, LIQ_SHORT_H, LIQ_LONG_H, OI_H, FUND_H, derived.NET_TAKER_H,
   derived.CVD_H); funding is shown in bp per hour (x 10,000, a unit change). */
var LWC9=null;
function t0_9(){var s=String(D.day);return Date.UTC(+s.slice(0,4),+s.slice(4,6)-1,+s.slice(6,8))/1000}
function prec9(p){if(!isNum(p)||p<=0)return 2;if(p>=1000)return 1;if(p>=1)return 2;return Math.min(10,Math.max(2,Math.ceil(-Math.log10(p))+3))}
function arr9(x){return x&&Array.isArray(x.v)?x.v:null}
function css9(n){return getComputedStyle(document.documentElement).getPropertyValue(n).trim()}
var C9={up:'#26a69a',down:'#ef5350'};
function cnt9(v){var a=Math.abs(v);return a>=1e9?(v/1e9).toFixed(2)+'B':a>=1e6?(v/1e6).toFixed(2)+'M':a>=1e4?(v/1e3).toFixed(1)+'k':Math.round(v).toLocaleString('en-US')}
function chart9sub(c){return c+' perpetual, '+dayWords(D.day)+' 00:00-24:00 UTC, one candle an hour. Under it, on the same hours: forced orders (Binance, sampled; shorts up, longs down), open interest (coins), funding (bp per hour) and Binance takers (net per hour, bars; running total CVD, line).'}
function chart9html(c){var CA=der(c,'CANDLES_H');
  if(!Array.isArray(CA.v)||!CA.v.some(function(x){return Array.isArray(x)}))return '<div class="emptybox">'+rw(CA.why||'No data')+'</div>';
  return '<div class="c9" id="c9"></div><div class="c9x" id="c9x"></div><div class="c9r" id="c9r"></div><div class="c9l"><span><i style="background:'+C9.up+'"></i>candle up</span><span><i style="background:'+C9.down+'"></i>candle down</span><span><i style="background:var(--short)"></i>shorts forced out</span><span><i style="background:var(--long)"></i>longs forced out</span><span>Drag or tap an hour: one read-out for every pane.</span></div>'}
function chart9(c){var el=$('c9');if(!el||!window.LightweightCharts)return;var L=window.LightweightCharts,T0=t0_9(),H=function(i){return T0+i*3600};
  var CA=der(c,'CANDLES_H').v,LS=arr9(cell(c,'LIQ_SHORT_H')),LL=arr9(cell(c,'LIQ_LONG_H')),OI=arr9(cell(c,'OI_H')),FU=arr9(cell(c,'FUND_H')),NT=der(c,'NET_TAKER_H').v,CV=der(c,'CVD_H').v;
  var last=null;CA.forEach(function(x){if(Array.isArray(x))last=x[3]});var pr=prec9(last);
  if(LWC9){try{LWC9.remove()}catch(e){}LWC9=null}
  var ink=css9('--ink')||'#e7e9ec',mute=css9('--mute')||'#8b929c',line=css9('--line')||'#1f242c',bg=css9('--bg')||'#0b0d10',UPc=css9('--short')||'#5b9dff',DNc=css9('--long')||'#ff8a3d';
  var ch=L.createChart(el,{autoSize:true,layout:{background:{type:'solid',color:bg},textColor:mute,fontSize:11,fontFamily:getComputedStyle(document.body).fontFamily,attributionLogo:true,panes:{separatorColor:line,enableResize:false}},
    grid:{vertLines:{color:line},horzLines:{color:line}},rightPriceScale:{borderColor:line},timeScale:{visible:false,borderColor:line,timeVisible:true,secondsVisible:false,fixLeftEdge:true,fixRightEdge:false,rightOffset:7},
    crosshair:{mode:0},localization:{timeFormatter:function(t){var d=new Date(t*1000);return two(d.getUTCHours())+':00 UTC'}},handleScroll:false,handleScale:false});
  LWC9=ch;window.LWC9=ch;  /* exposed for the page-vs-file check */
  var LD=der(c,'LADDER').v,LV=LD&&Array.isArray(LD.pct)?LD:null,mxp=LV?Math.max.apply(null,LV.pct.filter(isNum)):0;
  var cs=ch.addSeries(L.CandlestickSeries,{autoscaleInfoProvider:function(orig){var r=orig();if(r&&r.priceRange&&LV&&isNum(last)){r.priceRange.minValue=Math.min(r.priceRange.minValue,last*(1-mxp/100));r.priceRange.maxValue=Math.max(r.priceRange.maxValue,last*(1+mxp/100))}return r},upColor:C9.up,downColor:C9.down,borderUpColor:C9.up,borderDownColor:C9.down,wickUpColor:C9.up,wickDownColor:C9.down,priceFormat:{type:'price',precision:pr,minMove:Math.pow(10,-pr)},title:''},0);
  cs.setData(CA.map(function(x,i){return Array.isArray(x)?{time:H(i),open:x[0],high:x[1],low:x[2],close:x[3]}:{time:H(i)}}));
  var big={type:'custom',formatter:function(v){return usd(v)},minMove:1};
  var s1=ch.addSeries(L.HistogramSeries,{color:UPc,priceFormat:big,priceLineVisible:false,lastValueVisible:false},1),s1b=ch.addSeries(L.HistogramSeries,{color:DNc,priceFormat:big,priceLineVisible:false,lastValueVisible:false},1);
  var hz=function(a,f){return (a||[]).map(function(v,i){return isNum(v)?f(v,i):{time:H(i)}})};
  s1.setData(hz(LS,function(v,i){return {time:H(i),value:v}}));s1b.setData(hz(LL,function(v,i){return {time:H(i),value:-v}}));
  var s2=ch.addSeries(L.LineSeries,{color:ink,lineWidth:2,priceLineVisible:false,lastValueVisible:false,priceFormat:{type:'custom',formatter:cnt9,minMove:0.001}},2);
  s2.setData(hz(OI,function(v,i){return {time:H(i),value:v}}));
  var s3=ch.addSeries(L.HistogramSeries,{priceLineVisible:false,lastValueVisible:false,priceFormat:{type:'custom',formatter:function(v){return v.toFixed(2)+' bp'},minMove:0.01}},3);
  s3.setData(hz(FU,function(v,i){return {time:H(i),value:v*1e4,color:v>=0?mute:(css9('--amber')||'#f2c94c')}}));
  var s4=ch.addSeries(L.HistogramSeries,{priceLineVisible:false,lastValueVisible:false,priceFormat:big},4),s4b=ch.addSeries(L.LineSeries,{color:ink,lineWidth:1,priceLineVisible:false,lastValueVisible:false,priceScaleId:'left',priceFormat:big},4);
  s4.setData(hz(NT,function(v,i){return {time:H(i),value:v,color:v>=0?C9.up:C9.down}}));s4b.setData(hz(CV,function(v,i){return {time:H(i),value:v}}));
  ch.priceScale('left',4).applyOptions({visible:true,borderColor:line});
  var P=ch.panes(),sf=[4,1.1,0.9,0.9,1.3];P.forEach(function(p,i){if(sf[i])p.setStretchFactor(sf[i])});
  var PN=['','Forced orders, $ an hour (shorts up, longs down)','Open interest, coins','Funding, bp per hour (grey: longs paid; amber: shorts paid)','Binance takers, net $ an hour (bars); CVD (line, left scale)'];
  /* V9.2 (QUANT blind test V3 #4): pane names ON the chart at each pane's own top (from the pane element), never from a chart that was
     already replaced (the 'Value is undefined' error came from a timer of a removed chart); hour labels under the chart, every hour when it fits */
  var live=function(){return ch===LWC9&&el.isConnected};
  function labels(){if(!live())return;try{[].forEach.call(el.querySelectorAll('.c9p'),function(x){x.parentNode.removeChild(x)});var er=el.getBoundingClientRect();
    P.forEach(function(p,i){var pe=p.getHTMLElement&&p.getHTMLElement();if(!PN[i]||!pe)return;var d=document.createElement('div');d.className='c9p';d.style.top=(pe.getBoundingClientRect().top-er.top+3)+'px';d.textContent=PN[i];el.appendChild(d)})}catch(e){}}
  function hours(){if(!live())return;try{var ax=$('c9x');if(!ax)return;var td=el.querySelector('table td:nth-child(2)'),x0=td?td.offsetLeft:0,ts=ch.timeScale(),sp=ts.timeToCoordinate(H(1))-ts.timeToCoordinate(H(0)),st=sp>=22?1:sp>=12?2:3;
    var h='';for(var i=0;i<24;i+=st){var x=ts.timeToCoordinate(H(i));if(x!=null)h+='<span style="left:'+(x0+x).toFixed(1)+'px">'+two(i)+'</span>'}ax.innerHTML=h+'<em>UTC hour</em>'}catch(e){}}
  var redo=function(){var f=function(){labels();hours();lmap()};setTimeout(f,0);setTimeout(f,200)};  /* twice: the chart lays itself out after a resize */
  var rd=$('c9r');
  function show(i){if(!rd)return;var x=CA[i],g=function(a){return a&&isNum(a[i])?a[i]:null};
    var it=[['Hour',two(i)+':00-'+two(i+1)+':00 UTC'],['Open · high · low · close',Array.isArray(x)?x.map(function(v){return price(v)}).join(' · '):'No data'],
      ['Shorts forced out',g(LS)!=null?usd(g(LS)):'No data'],['Longs forced out',g(LL)!=null?usd(g(LL)):'No data'],['Open interest',g(OI)!=null?Math.round(g(OI)).toLocaleString('en-US')+' coins':'No data'],
      ['Funding',g(FU)!=null?(g(FU)*1e4).toFixed(2)+' bp per hour':'No data'],['Takers, net',g(NT)!=null?signedUsd(g(NT)):'No data'],['CVD',g(CV)!=null?signedUsd(g(CV)):'No data']];
    rd.innerHTML=it.map(function(r){return '<span><span class="t">'+r[0]+'</span> <span class="num">'+esc(r[1])+'</span></span>'}).join('');rd.setAttribute('data-hour',i)}
  var lastI=CA.length-1;while(lastI>0&&!Array.isArray(CA[lastI]))lastI--;show(lastI);
  ch.subscribeCrosshairMove(function(p){if(!p||p.time==null){show(lastI);return}var i=Math.round((p.time-T0)/3600);if(i>=0&&i<24)show(i)});
  ch.timeScale().fitContent();
  /* V9.2 (brief 2.2): forced orders by price at the close, drawn ON the price axis to the right of the last candle (CoinGlass liquidation map
     pattern): one bar per level of derived.LADDER (within +1..+5% above the close: shorts, blue; within -1..-5% below: longs, orange; the file's
     dollars, cumulative as the file gives them), bar length = $ against the largest level; label "estimated". */
  function lmap(){if(!live())return;[].forEach.call(el.querySelectorAll('.c9m'),function(x){x.parentNode.removeChild(x)});if(!LV||!isNum(last))return;
    var td=el.querySelector('table td:nth-child(2)'),x0=(td?td.offsetLeft:0)+ch.timeScale().timeToCoordinate(H(CA.length-1))+12,x1=(td?td.offsetLeft+td.offsetWidth:el.clientWidth)-4,wd=Math.max(20,x1-x0);
    var mx=0;['up_usd','down_usd'].forEach(function(k){(LV[k]||[]).forEach(function(v){if(isNum(v)&&v>mx)mx=v})});if(!mx)return;
    var box=document.createElement('div');box.className='c9m';box.style.left=x0+'px';box.style.width=wd+'px';
    var hd=document.createElement('div');hd.className='c9mh';hd.textContent='Forced orders if price moves (estimated)';hd.style.top='2px';box.appendChild(hd);
    LV.pct.forEach(function(p,i){[['up',1],['down',-1]].forEach(function(sd){var v=(LV[sd[0]+'_usd']||[])[i];if(!isNum(v))return;var y=cs.priceToCoordinate(last*(1+sd[1]*p/100));if(y==null)return;
      var b=document.createElement('div');b.className='c9mb '+sd[0];b.style.top=(y-6)+'px';b.setAttribute('data-k',sd[0]+p);
      b.innerHTML='<i style="width:'+Math.max(2,v/mx*100).toFixed(1)+'%"></i><span>'+(sd[1]>0?'+':'−')+p+'% '+usd(v)+'</span>';box.appendChild(b)})});
    var cl=cs.priceToCoordinate(last);if(cl!=null){var m=document.createElement('div');m.className='c9mc';m.style.top=cl+'px';m.textContent='close';box.appendChild(m)}
    el.appendChild(box)}
  redo();if(window.requestAnimationFrame)requestAnimationFrame(redo);ch.timeScale().subscribeSizeChange(redo);
  if(window.ResizeObserver){var ro=new ResizeObserver(function(){if(!live()){ro.disconnect();return}setTimeout(function(){if(live())ch.timeScale().fitContent()},50);redo()});ro.observe(el)}}  /* a page loaded hidden (tab not shown) draws its overlays when it gets a size */
/* V9.3 (brief 2.3): the market's day as every coin's path (derived.PATH, thin grey) behind the median coin (market.PATH_MEDIAN, bold), the file's
   top 3 / bottom 3 movers (market.TOP_UP / TOP_DOWN, first 3) coloured and named at the right edge (Velo 'price changes' pattern); under it on
   the same hours: forced orders (LIQ_SHORT_H up, LIQ_LONG_H down) and Binance takers (NET_TAKER_H bars, CVD_H line). Values x 100 = % (unit). */
function mchart9html(){return '<div class="c9" id="m9" style="height:540px"></div><div class="c9x" id="m9x"></div><div class="c9r" id="m9r"></div><div class="c9l"><span><i style="background:var(--ink)"></i>median coin</span><span><i style="background:'+C9.up+'"></i>top 3 of the day</span><span><i style="background:'+C9.down+'"></i>bottom 3</span><span><i style="background:var(--faint)"></i>every other coin</span><span>Drag or tap an hour: one read-out for every pane.</span></div>'}
function mchart9(){var el=$('m9');if(!el||!window.LightweightCharts)return;var L=window.LightweightCharts,T0=t0_9(),H=function(i){return T0+i*3600};
  if(LWC9){try{LWC9.remove()}catch(e){}LWC9=null}
  var ink=css9('--ink')||'#e7e9ec',mute=css9('--mute')||'#8b929c',faint=css9('--faint')||'#5c636e',line=css9('--line')||'#1f242c',bg=css9('--bg')||'#0b0d10',UPc=css9('--short')||'#5b9dff',DNc=css9('--long')||'#ff8a3d';
  var PM=M.PATH_OPEN_MEDIAN,TU=(Array.isArray(M.TOP_UP)?M.TOP_UP:[]).slice(0,3),TD=(Array.isArray(M.TOP_DOWN)?M.TOP_DOWN:[]).slice(0,3),LS=arr9(mcell('LIQ_SHORT_H')),LL=arr9(mcell('LIQ_LONG_H')),NT=M.NET_TAKER_H,CV=M.CVD_H;
  var ch=L.createChart(el,{autoSize:true,layout:{background:{type:'solid',color:bg},textColor:mute,fontSize:11,fontFamily:getComputedStyle(document.body).fontFamily,attributionLogo:true,panes:{separatorColor:line,enableResize:false}},
    grid:{vertLines:{color:line},horzLines:{color:line}},rightPriceScale:{borderColor:line},timeScale:{visible:false,borderColor:line,timeVisible:true,secondsVisible:false,fixLeftEdge:true,fixRightEdge:false,rightOffset:3},
    crosshair:{mode:0},localization:{timeFormatter:function(t){var d=new Date(t*1000);return two(d.getUTCHours())+':00 UTC'}},handleScroll:false,handleScale:false});
  LWC9=ch;window.LWC9=ch;
  var pf={type:'custom',formatter:function(v){return (v>0?'+':'')+v.toFixed(1)+'%'},minMove:0.01},big={type:'custom',formatter:function(v){return usd(v)},minMove:1};
  var pts=function(a){return (a||[]).map(function(v,i){return isNum(v)?{time:H(i),value:v*100}:{time:H(i)}})},S={};
  NAMES.forEach(function(k){if(TU.indexOf(k)>=0||TD.indexOf(k)>=0)return;var p=der(k,'PATH_OPEN').v;if(!Array.isArray(p))return;
    var s=ch.addSeries(L.LineSeries,{color:faint,lineWidth:1,priceLineVisible:false,lastValueVisible:false,crosshairMarkerVisible:false,priceFormat:pf},0);s.setData(pts(p));S[k]=s});
  TU.concat(TD).forEach(function(k){var p=der(k,'PATH_OPEN').v;if(!Array.isArray(p))return;var up=TU.indexOf(k)>=0;
    var s=ch.addSeries(L.LineSeries,{color:up?C9.up:C9.down,lineWidth:2,priceLineVisible:false,lastValueVisible:false,priceFormat:pf},0);s.setData(pts(p));S[k]=s});
  var med=null;if(Array.isArray(PM)){med=ch.addSeries(L.LineSeries,{color:ink,lineWidth:3,priceLineVisible:false,lastValueVisible:false,priceFormat:pf},0);med.setData(pts(PM))}
  var s1=ch.addSeries(L.HistogramSeries,{color:UPc,priceFormat:big,priceLineVisible:false,lastValueVisible:false},1),s1b=ch.addSeries(L.HistogramSeries,{color:DNc,priceFormat:big,priceLineVisible:false,lastValueVisible:false},1);
  var hz=function(a,f){return (a||[]).map(function(v,i){return isNum(v)?f(v,i):{time:H(i)}})};
  s1.setData(hz(LS,function(v,i){return {time:H(i),value:v}}));s1b.setData(hz(LL,function(v,i){return {time:H(i),value:-v}}));
  var s2=ch.addSeries(L.HistogramSeries,{priceLineVisible:false,lastValueVisible:false,priceFormat:big},2),s2b=ch.addSeries(L.LineSeries,{color:ink,lineWidth:1,priceLineVisible:false,lastValueVisible:false,priceScaleId:'left',priceFormat:big},2);
  s2.setData(hz(NT,function(v,i){return {time:H(i),value:v,color:v>=0?C9.up:C9.down}}));s2b.setData(hz(CV,function(v,i){return {time:H(i),value:v}}));
  ch.priceScale('left',2).applyOptions({visible:true,borderColor:line});
  var P=ch.panes(),sf=[4,1.1,1.3];P.forEach(function(p,i){if(sf[i])p.setStretchFactor(sf[i])});ch.timeScale().fitContent();
  var PN=['Every coin vs the day open (00:00 UTC), %','Forced orders, $ an hour, all coins (shorts up, longs down)','Binance takers, net $ an hour (bars); CVD (line, left scale)'];
  var live=function(){return ch===LWC9&&el.isConnected};
  function labels(){if(!live())return;try{[].forEach.call(el.querySelectorAll('.c9p'),function(x){x.parentNode.removeChild(x)});var er=el.getBoundingClientRect();
    P.forEach(function(p,i){var pe=p.getHTMLElement&&p.getHTMLElement();if(!PN[i]||!pe)return;var d=document.createElement('div');d.className='c9p';d.style.top=(pe.getBoundingClientRect().top-er.top+3)+'px';d.textContent=PN[i];el.appendChild(d)})}catch(e){}}
  function hours(){if(!live())return;try{var ax=$('m9x');if(!ax)return;var td=el.querySelector('table td:nth-child(2)'),x0=td?td.offsetLeft:0,ts=ch.timeScale(),sp=ts.timeToCoordinate(H(1))-ts.timeToCoordinate(H(0)),st=sp>=22?1:sp>=12?2:3;
    var h='';for(var i=0;i<24;i+=st){var x=ts.timeToCoordinate(H(i));if(x!=null)h+='<span style="left:'+(x0+x).toFixed(1)+'px">'+two(i)+'</span>'}ax.innerHTML=h+'<em>UTC hour</em>'}catch(e){}}
  /* names at the right edge, at each line's last value, nudged apart so none overlap */
  function names(){if(!live())return;try{[].forEach.call(el.querySelectorAll('.m9n'),function(x){x.parentNode.removeChild(x)});var td=el.querySelector('table td:nth-child(2)'),x0=(td?td.offsetLeft:0)+ch.timeScale().timeToCoordinate(H(24))+6;
    var lab=TU.concat(TD).map(function(k){var p=der(k,'PATH_OPEN').v,v=Array.isArray(p)?p[p.length-1]:null;return isNum(v)&&S[k]?{k:k,t:k+' '+pctTxt(v,1,true),y:S[k].priceToCoordinate(v*100),c:TU.indexOf(k)>=0?'up':'down'}:null}).filter(function(x){return x&&x.y!=null});
    if(med&&Array.isArray(PM)&&isNum(PM[PM.length-1])){var ym=med.priceToCoordinate(PM[PM.length-1]*100);if(ym!=null)lab.push({k:'median',t:'median '+pctTxt(PM[PM.length-1],1,true),y:ym,c:'med'})}
    lab.sort(function(a,b){return a.y-b.y});for(var i=1;i<lab.length;i++)if(lab[i].y-lab[i-1].y<13)lab[i].y=lab[i-1].y+13;
    lab.forEach(function(x){var d=document.createElement('div');d.className='m9n '+x.c;d.setAttribute('data-k',x.k);d.style.left=x0+'px';d.style.top=(x.y-7)+'px';d.textContent=x.t;el.appendChild(d)})}catch(e){}}
  var redo=function(){var f=function(){labels();hours();names()};setTimeout(f,0);setTimeout(f,200)};
  var rd=$('m9r');
  function show(i){if(!rd)return;var g=function(a){return a&&isNum(a[i])?a[i]:null},pc=function(k){var p=der(k,'PATH_OPEN').v;return Array.isArray(p)&&isNum(p[i])?esc(k)+' '+pctTxt(p[i],1,true):esc(k)+' No data'};
    var top=i<24&&Array.isArray(M.LIQ_TOP_H)&&Array.isArray(M.LIQ_TOP_H[i])?M.LIQ_TOP_H[i].map(function(x){return esc(x&&x.coin)+' '+(x&&isNum(x.usd)?usd(x.usd):'No data')}).join(' · '):'';
    var hb=i<24?' (hour '+two(i)+':00-'+two(i+1)+':00)':' (no hour after the close)',it=[['At',two(i)+':00 UTC'+(i===24?', the close':i===0?', the open':'')],['Median coin',Array.isArray(PM)&&isNum(PM[i])?pctTxt(PM[i],1,true):'No data'],['Top 3',TU.map(pc).join(' · ')],['Bottom 3',TD.map(pc).join(' · ')],
      ['Shorts forced out'+hb,g(LS)!=null?usd(g(LS)):'—'],['Longs forced out',g(LL)!=null?usd(g(LL)):'—'],['Takers, net',g(NT)!=null?signedUsd(g(NT)):'—'],['CVD',g(CV)!=null?signedUsd(g(CV)):'—']].concat(top?[['Most forced out this hour',top]]:[]);
    rd.innerHTML=it.map(function(r){return '<span><span class="t">'+r[0]+'</span> <span class="num">'+r[1]+'</span></span>'}).join('');rd.setAttribute('data-hour',i)}
  show(24);ch.subscribeCrosshairMove(function(p){if(!p||p.time==null){show(24);return}var i=Math.round((p.time-T0)/3600);if(i>=0&&i<=24)show(i)});
  redo();ch.timeScale().subscribeSizeChange(redo);
  if(window.ResizeObserver){var ro=new ResizeObserver(function(){if(!live()){ro.disconnect();return}setTimeout(function(){if(live())ch.timeScale().fitContent()},50);redo()});ro.observe(el)}}
/* V9.4 (brief 2.7, 2.8): Binance flow as one waterfall bar (large fills, then small fills, then the last minutes not split, each starting where the
   one before ended) that ends at the takers' net written in the file (NET_TAKER); a coin's sessions next to the market's (ghost bars). Drawing only. */
function flowBar9(w,r,e,net){var xs=[['Large fills',w],['Small fills',r],['Last minutes, not split',e]];if(!xs.every(function(x){return x[1]&&isNum(x[1].v)}))return '';
  var pos=0,lo=0,hi=0,seg=xs.map(function(x){var a=pos,b=pos+x[1].v;pos=b;lo=Math.min(lo,a,b);hi=Math.max(hi,a,b);return [x[0],a,b,x[1].v]});var sp=(hi-lo)||1,X=function(v){return ((v-lo)/sp*100).toFixed(2)};
  return '<div class="fb9"><div class="fbt">'+seg.map(function(g){var l=Math.min(g[1],g[2]),u=Math.max(g[1],g[2]);return '<i class="'+(g[3]>=0?'up':'down')+'" style="top:'+(2+seg.indexOf(g)*12)+'px;left:'+X(l)+'%;width:'+Math.max(0.4,(u-l)/sp*100).toFixed(2)+'%" title="'+esc(g[0]+': '+signedUsd(g[3]))+'"></i>'}).join('')+
    '<b class="z" style="left:'+X(0)+'%"></b>'+(net&&isNum(net.v)?'<b class="n" style="left:'+X(net.v)+'%"></b>':'')+'</div>'+
    '<div class="fbl">'+seg.map(function(g){return '<span><span class="'+(g[3]>=0?'up':'down')+'">'+(g[3]>=0?'▲':'▼')+'</span> '+esc(g[0])+' <span class="num">'+signedUsd(g[3])+'</span></span>'}).join('')+
    '<span class="fbn">= Takers\' net <span class="num">'+(net&&isNum(net.v)?signedUsd(net.v):rw('No data'))+'</span></span></div></div>'}
function sessPanel9(S,who,G){if(!S||typeof S!=='object')return sessPanel(S,who);var ok=SESS.map(function(k){return S[k]}).concat(G&&typeof G==='object'?SESS.map(function(k){return G[k]}):[]).filter(isNum),mx=ok.length?Math.max.apply(null,ok.map(Math.abs)):0;
  var hgt=function(v){return isNum(v)&&mx>0?Math.max(2,Math.round(Math.abs(v)/mx*100)):0};
  return '<section><div class="sh"><div><h3>Where did it happen?</h3><p>'+esc(who)+': the move in each trading session (UTC hours); the outlined bar behind is the median coin.</p></div></div><div class="sess">'+SESS.map(function(k){var v=S[k],g=G&&G[k];
    return '<div class="sc"><div class="sv">'+(isNum(v)?mv({v:v}):rw('No data'))+'</div><div class="sbox s9"><em class="'+(isNum(g)&&g<0?'down':'up')+'" style="height:'+hgt(g)+'%" title="median coin '+(isNum(g)?pctTxt(g,1,true):'No data')+'"></em><i class="'+(isNum(v)&&v<0?'down':'up')+'" style="height:'+hgt(v)+'%"></i></div><div class="sl">'+esc(k)+'<span>'+SESS_H[k]+' · median '+(isNum(g)?pctTxt(g,1,true):'No data')+'</span></div></div>'}).join('')+'</div></section>'}
