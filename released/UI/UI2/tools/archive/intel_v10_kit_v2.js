/* ---------- V10 (UI2 V2.28, refactor R5, the charts): every small
   chart and the coin table of this page are drawn by the kit (static/u2chart.js): U2C.spark for the 14-day lines, U2C.timeChart for the
   hourly lines, bars and the day chart, U2C.table for the coin table. The page writes a placeholder (kitBox) where a drawing goes and
   hookKit() draws them after the page is written. Every number is the file's; the kit prints them and draws them, it computes none.
   Tools: tools/make_intel_v10_v2.py (static/intel_v10.html = intel_v9.html + this block + tools/intel_v10_shapes_v1.js). V2.29
   (LIVE4 UI-142041): a drawing that fails prints the kit's BREAK (kitBreak), and the funding bars name their legend's role. ---------- */
var KIT=[];
function kitBox(cls,draw){var id='k10_'+KIT.length;KIT.push({id:id,draw:draw});return '<div class="kitbox '+(cls||'')+'" id="'+id+'"></div>'}
function hookKit(){var ks=KIT;KIT=[];ks.forEach(function(k){var e=$(k.id);if(e)try{k.draw(e)}catch(x){kitBreak(e,x)}})}   /* V2.29: a failure prints the kit's BREAK */
function kinkHTML(role,t){return '<span style="color:'+U2C.palette()[role]+'">'+esc(t)+'</span>'}
function srcOf(){return (INFO&&INFO.file)||('INTEL_'+D.day+'.json')}
function hourPts(vals,mul){var T0=t0_9();return (vals||[]).map(function(v,i){return [T0+i*3600,isNum(v)?v*(mul||1):null]})}
function hourWords(t){var h=Math.round((t-t0_9())/3600);return two(h)+':00 to '+two(h+1)+':00 UTC'}
/* 14-day lines (s11): one run, or longs and shorts on one shared scale (the kit's spark) */
function sparkHTML(a,b){var all=a.concat(b||[]).filter(isNum);if(all.length<2)return '<div class="pl"><span>last '+HIST.length+' days</span><span class="rw">No history</span></div>';
  var n=a.length,why=n+' days, oldest first, as each day file stores them';
  var d0=HIST.length?String(dayWords(HIST[0].day)).replace(/^\w+ /,'').replace(/ \d{4}$/,''):'',d1=HIST.length?String(dayWords(HIST[HIST.length-1].day)).replace(/^\w+ /,'').replace(/ \d{4}$/,''):'';
  return kitBox('kspark',function(e){e.append(b?U2C.spark(null,{series:[{values:a,role:'bleed'},{values:b,role:'money'}],why:why}):U2C.spark(a,{why:why}))})+
    '<div class="pl"><span>last '+n+' days'+(b?' · <span class="long">longs</span> <span class="short">shorts</span>':'')+'</span><span>'+d0+' to '+d1+'</span></div>'}
/* an hourly line (CVD, futures vs spot, book imbalance): the kit's time chart, 0 marked, the high and the low printed under it */
function lineSvg(vals,opts){opts=opts||{};var ok=(vals||[]).filter(isNum);if(ok.length<2)return '<div class="emptybox">'+rw(opts.why||'No data')+'</div>';
  return kitBox('kline',function(e){U2C.timeChart(e,{fixed:true,readLast:true,readLabel:hourWords,height:(opts.h||90)+70,
      series:[{id:'v',name:opts.name||'the hour\'s value',kind:'line',role:'ink',points:hourPts(vals),fmt:opts.fmt||null,ref:opts.zero?0:null,prov:{read_from:srcOf()}}]})})+
    '<div class="lnlab"><span>high '+esc(opts.fmt?opts.fmt(Math.max.apply(null,ok)):'')+'</span><span>low '+esc(opts.fmt?opts.fmt(Math.min.apply(null,ok)):'')+'</span></div>'}
/* each hour's net taker dollars: the kit's bars, money's ink up (more buying), bleed's down (more selling) */
function barsSvg(vals,why){var ok=(vals||[]).filter(isNum);if(!ok.length)return '<div class="emptybox">'+rw(why||'No data')+'</div>';
  return kitBox('kbars',function(e){U2C.timeChart(e,{fixed:true,readLast:true,readLabel:hourWords,height:150,
      series:[{id:'nt',name:'takers, net',kind:'histogram',signed:true,points:hourPts(vals),fmt:signedUsd,prov:{read_from:srcOf()}}]})})}
/* the day chart: the hourly path over the hourly forced orders (shorts up, longs down), one 24 h axis; the hour's most liquidated coins
   under the readout */
function dayChart(id,path,pathWhy,pathLabel,lq,sh,top){
  var ok=path&&path.some(isNum),T=Array.isArray(top)?top:null;
  var pctS=function(v){return pctTxt(v,1,true)},neg=function(v){return usd(Math.abs(v))};
  return kitBox('kday',function(e){U2C.timeChart(e,{fixed:true,readLast:true,readLabel:hourWords,height:330,panes:[3,2],
      paneTitles:[pathLabel+', vs its first hourly close (at each hour\'s end)','Forced orders, $ an hour (shorts up, longs down)'],
      readExtra:function(t){if(!T)return '';var h=Math.round((t-t0_9())/3600),x=T[h];
        return 'Most liquidated this hour: '+(Array.isArray(x)&&x.length?x.map(function(y){return (y&&y.coin)+' '+(y&&isNum(y.usd)?usd(y.usd):'No data')}).join(' · '):'none in the file')},
      empty:{word:'ABSENT',why:pathLabel+': '+(pathWhy||'No data')+'; forced orders by hour: '+(lq.why||sh.why||'none in this day')},
      series:[{id:'path',name:pathLabel+(ok?'':': '+(pathWhy||'No data')),kind:'line',role:'ink',points:hourPts(ok?path:[]),fmt:pctS,ref:0,prov:{read_from:srcOf()}},
              {id:'sh',name:'shorts forced out',kind:'histogram',role:'money',pane:1,points:hourPts(sh.v),fmt:usd,prov:{read_from:srcOf()}},
              {id:'lq',name:'longs forced out',kind:'histogram',role:'bleed',pane:1,points:hourPts(lq.v,-1),fmt:neg,prov:{read_from:srcOf()}}]})})}
/* the coin table: the kit's one table; the page's columns, words and colours (COLS), all coins, sorted by the 24 h move first */
var SORT={i:1,dir:-1},FILTER='';
function tableSpec(){var xs=NAMES.filter(function(c){return !FILTER||c.indexOf(FILTER)>=0});
  var tmp=document.createElement('div');function txt(h){tmp.innerHTML=h;return tmp.textContent}
  return {read_from:srcOf(),maxH:560,sortKey:'c'+SORT.i,sortDir:SORT.dir,on_row:function(r){go(r.coin)},none:{word:'HAVE',show:'No coin matches.',why:'no coin name holds "'+FILTER+'"'},
    columns:COLS.map(function(k,i){return {key:'c'+i,name:k.h,order:'k'+i,node:function(r){var s=document.createElement('span');s.innerHTML=k.f(r.coin);return s},
      cell_class:function(){return (k.r?'r ':'')+(k.hm?'hm':'')||null}}}),
    rows:xs.map(function(c){var r={coin:c};COLS.forEach(function(k,i){r['c'+i]=txt(k.f(c))||{word:'ABSENT',why:'the file has no value here'};var o=k.k(c);r['k'+i]=o==null?null:o});return r})}}
function renderTable(){var host=$('tblk');if(!host)return;host.textContent='';U2C.table(host,tableSpec())}
function hookTable(){var q=$('q');if(q)q.oninput=function(){FILTER=this.value.trim().toUpperCase();renderTable()};renderTable()}
/* the coin's day (brief 2.1) on the kit: hourly candles, under them on the same hours forced orders (shorts up, longs down), open interest,
   funding (bp per hour: dim where longs paid, mark where shorts paid) and Binance takers (bars, money up and bleed down) with the CVD on the
   left scale; one readout for every pane, the last hour when the pointer is away; the forced orders if price moves (derived.LADDER) drawn on
   the price axis to the right of the last candle */
function chart9html(c){var CA=der(c,'CANDLES_H');
  if(!Array.isArray(CA.v)||!CA.v.some(function(x){return Array.isArray(x)}))return '<div class="emptybox">'+rw(CA.why||'No data')+'</div>';
  return '<div class="c9k" id="c9"></div><div class="c9l"><span>Drag or tap an hour: one read-out for every pane.</span></div>'}
function chart9(c){var el=$('c9');if(!el)return;try{chart9in(c,el)}catch(x){kitBreak(el,x)}}   /* V2.29: a failure prints BREAK, the page lives on */
function chart9in(c,el){var T0=t0_9(),H=function(i){return T0+i*3600};
  if(LWC9){try{LWC9.remove()}catch(e){}LWC9=null}
  var CA=der(c,'CANDLES_H').v,LS=arr9(cell(c,'LIQ_SHORT_H')),LL=arr9(cell(c,'LIQ_LONG_H')),OI=arr9(cell(c,'OI_H')),FU=arr9(cell(c,'FUND_H')),NT=der(c,'NET_TAKER_H').v,CV=der(c,'CVD_H').v;
  var last=null;CA.forEach(function(x){if(Array.isArray(x))last=x[3]});
  var LD=der(c,'LADDER').v,LV=LD&&Array.isArray(LD.pct)?LD:null,mxp=LV?Math.max.apply(null,LV.pct.filter(isNum)):0;
  var hp=function(a,mul){return (a||[]).map(function(v,i){return [H(i),isNum(v)?v*(mul||1):null]})},src={read_from:srcOf()};
  var h=U2C.timeChart(el,{fixed:true,readLast:true,readLabel:hourWords,height:620,panes:[4,1.1,0.9,0.9,1.3],rightOffset:LV?7:1,
    paneTitles:['','Forced orders, $ an hour (shorts up, longs down)','Open interest, coins','Funding, bp per hour (dim: longs paid; amber: shorts paid)','Binance takers, net $ an hour (bars); CVD (line, left scale)'],
    ladder:LV&&isNum(last)?{series:'px',last:last,pct:LV.pct,up:LV.up_usd,down:LV.down_usd,fmt:usd,title:'Forced orders if price moves (estimated)'}:null,
    series:[{id:'px',name:c+', open high low close',kind:'candles',points:CA.map(function(x,i){return Array.isArray(x)?[H(i),x[0],x[1],x[2],x[3]]:[H(i),null,null,null,null]}),fmt:price,
             range:LV&&isNum(last)?[last*(1-mxp/100),last*(1+mxp/100)]:null,prov:src},
            {id:'ls',name:'shorts forced out',kind:'histogram',role:'money',pane:1,points:hp(LS),fmt:usd,prov:src},
            {id:'ll',name:'longs forced out',kind:'histogram',role:'bleed',pane:1,points:hp(LL,-1),fmt:function(v){return usd(Math.abs(v))},prov:src},
            {id:'oi',name:'open interest',kind:'line',role:'ink',pane:2,points:hp(OI),fmt:function(v){return Math.round(v).toLocaleString('en-US')+' coins'},prov:src},
            {id:'fu',name:'funding',kind:'histogram',role:'dim',pane:3,points:hp(FU),inkBy:function(v){return v>=0?'dim':'mark'},fmt:function(v){return (v*1e4).toFixed(2)+' bp per hour'},prov:src},
            {id:'nt',name:'takers, net',kind:'histogram',signed:true,pane:4,points:hp(NT),fmt:signedUsd,prov:src},
            {id:'cv',name:'CVD',kind:'line',role:'ink',width:1,pane:4,scale:'left',points:hp(CV),fmt:signedUsd,prov:src}]});
  LWC9=h;window.LWC9=h}
/* the market's day (brief 2.3) on the kit: every coin's path from the day open (dim, thin, not read out) behind the median coin (bold); the
   file's top 3 and bottom 3 movers in money's and bleed's ink, named at the right edge with their day move; under them forced orders and
   Binance takers with the CVD on the left scale; the readout names the hour's most forced out coins */
function mchart9html(){return '<div class="c9k" id="m9"></div><div class="c9l"><span>The thin dim lines: every other coin.</span><span>Drag or tap an hour: one read-out for every pane.</span></div>'}
function mchart9(){var el=$('m9');if(!el)return;try{mchart9in(el)}catch(x){kitBreak(el,x)}}
function mchart9in(el){var T0=t0_9(),H=function(i){return T0+i*3600};
  if(LWC9){try{LWC9.remove()}catch(e){}LWC9=null}
  var PM=M.PATH_OPEN_MEDIAN,TU=(Array.isArray(M.TOP_UP)?M.TOP_UP:[]).slice(0,3),TD=(Array.isArray(M.TOP_DOWN)?M.TOP_DOWN:[]).slice(0,3),LS=arr9(mcell('LIQ_SHORT_H')),LL=arr9(mcell('LIQ_LONG_H')),NT=M.NET_TAKER_H,CV=M.CVD_H;
  var hp=function(a,mul){return (a||[]).map(function(v,i){return [H(i),isNum(v)?v*(mul||1):null]})},src={read_from:srcOf()},pc=function(v){return pctTxt(v,1,true)};
  var S=[];
  NAMES.forEach(function(k){if(TU.indexOf(k)>=0||TD.indexOf(k)>=0)return;var p=der(k,'PATH_OPEN').v;if(!Array.isArray(p))return;
    S.push({id:'p_'+k,name:k,kind:'line',role:'dim',width:1,marker:false,read:false,legend:false,points:hp(p),fmt:pc,prov:src})});
  TU.concat(TD).forEach(function(k){var p=der(k,'PATH_OPEN').v;if(!Array.isArray(p))return;var lv=p[p.length-1];
    S.push({id:'p_'+k,name:k,kind:'line',role:TU.indexOf(k)>=0?'money':'bleed',width:2,points:hp(p),fmt:pc,edgeName:k+(isNum(lv)?' '+pc(lv):''),prov:src})});
  if(Array.isArray(PM)){var lm=PM[PM.length-1];S.push({id:'med',name:'median coin',kind:'line',role:'ink',width:3,points:hp(PM),fmt:pc,edgeName:'median'+(isNum(lm)?' '+pc(lm):''),prov:src})}
  S.push({id:'ls',name:'shorts forced out',kind:'histogram',role:'money',pane:1,points:hp(LS),fmt:usd,prov:src},
         {id:'ll',name:'longs forced out',kind:'histogram',role:'bleed',pane:1,points:hp(LL,-1),fmt:function(v){return usd(Math.abs(v))},prov:src},
         {id:'nt',name:'takers, net',kind:'histogram',signed:true,pane:2,points:hp(NT),fmt:signedUsd,prov:src},
         {id:'cv',name:'CVD',kind:'line',role:'ink',width:1,pane:2,scale:'left',points:hp(CV),fmt:signedUsd,prov:src});
  var h=U2C.timeChart(el,{fixed:true,readLast:true,height:560,panes:[4,1.1,1.3],rightOffset:3,
    paneTitles:['Every coin vs the day open (00:00 UTC), %','Forced orders, $ an hour, all coins (shorts up, longs down)','Binance takers, net $ an hour (bars); CVD (line, left scale)'],
    readLabel:function(t){var i=Math.round((t-T0)/3600);return two(i)+':00 UTC'+(i===24?', the close':i===0?', the open':'')+(i<24?' (bars: hour '+two(i)+':00 to '+two(i+1)+':00)':'')},
    readExtra:function(t){var i=Math.round((t-T0)/3600),x=i<24&&Array.isArray(M.LIQ_TOP_H)?M.LIQ_TOP_H[i]:null;
      return Array.isArray(x)&&x.length?'Most forced out this hour: '+x.map(function(y){return (y&&y.coin)+' '+(y&&isNum(y.usd)?usd(y.usd):'No data')}).join(' · '):''},
    series:S});
  LWC9=h;window.LWC9=h}
