/* ---------- V5 panels (UI, 28 Oct 2026; QUANT PROMPT_UI_INTEL_V5_PANELS be1e6914; interface 91dfe37a sections 5c-5e, 10b, 12b).
   Printing and drawing only: every number is the file's; bars, lines and heat cells are scaled to their own max for drawing. ---------- */
function shareTxt(x){return isNum(x)?Math.round(x*100)+'%':null}
function signedUsd(x){return (x>0?'+':'')+usd(x)}
function bandOf(cell){var x=cell&&cell.cell;if(!x)return '';if(x.band_reason)return rw(REASON[x.band_reason]||'No comparison');if(!x.band_word)return '';
  var w=String(x.band_word),minus=/, minus$/.test(w);return '<span class="mute">'+esc(minus?w.replace(/, minus$/,'')+' of its negative values':w+' of its 14 days')+'</span>'}
function lineSvg(vals,opts){opts=opts||{};var W=1000,H=opts.h||90,ok=(vals||[]).filter(isNum);if(ok.length<2)return '<div class="emptybox">'+rw(opts.why||'No data')+'</div>';
  var lo=Math.min.apply(null,ok.concat(opts.zero?[0]:[])),hi=Math.max.apply(null,ok.concat(opts.zero?[0]:[]));if(hi===lo)hi=lo+1;
  var bw=W/24,Y=function(v){return 6+(1-(v-lo)/(hi-lo))*(H-12)},seg=[],segs=[];
  vals.forEach(function(v,k){if(isNum(v))seg.push(((k+0.5)*bw).toFixed(1)+','+Y(v).toFixed(1));else if(seg.length){segs.push(seg);seg=[]}});if(seg.length)segs.push(seg);
  var s='<svg class="ln" viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none">'+(opts.zero?'<line x1="0" x2="'+W+'" y1="'+Y(0)+'" y2="'+Y(0)+'" stroke="var(--faint)" stroke-dasharray="3 4" vector-effect="non-scaling-stroke"/>':'');
  segs.forEach(function(p){if(p.length>1)s+='<polyline fill="none" stroke="'+(opts.color||'var(--ink)')+'" stroke-width="1.8" vector-effect="non-scaling-stroke" points="'+p.join(' ')+'"/>'});
  return s+'</svg><div class="lnlab"><span>high '+esc(opts.fmt?opts.fmt(Math.max.apply(null,ok)):'')+'</span><span>low '+esc(opts.fmt?opts.fmt(Math.min.apply(null,ok)):'')+'</span></div>'}
function barsSvg(vals,why){var W=1000,H=80,ok=(vals||[]).filter(isNum);if(!ok.length)return '<div class="emptybox">'+rw(why||'No data')+'</div>';
  var mx=Math.max.apply(null,ok.map(Math.abs))||1,bw=W/24,mid=H/2,s='<svg class="ln" viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none"><line x1="0" x2="'+W+'" y1="'+mid+'" y2="'+mid+'" stroke="var(--line)" vector-effect="non-scaling-stroke"/>';
  vals.forEach(function(v,i){if(!isNum(v)||v===0)return;var h=Math.abs(v)/mx*(mid-2);s+='<rect x="'+(i*bw+bw*.15)+'" width="'+(bw*.7)+'" y="'+(v>0?mid-h:mid)+'" height="'+h+'" fill="'+(v>0?'var(--up)':'var(--down)')+'"><title>'+two(i)+':00 UTC '+(v>0?'buyers ':'sellers ')+usd(Math.abs(v))+'</title></rect>'});
  return s+'</svg>'}
function axis24(){return '<div class="axis"><span>00:00</span><span>06:00</span><span>12:00</span><span>18:00</span><span>24:00 UTC</span></div>'}
function takerWords(nt){if(nt.v==null)return rw(nt.why);var a=usd(Math.abs(nt.v));
  return nt.v<0?'<span class="down">▼ Takers sold <b class="num">'+a+'</b> more than they bought</span>':nt.v>0?'<span class="up">▲ Takers bought <b class="num">'+a+'</b> more than they sold</span>':'<span class="mute">Takers bought as much as they sold</span>'}
function aggressivePanel(nt,share,cvd,nth,who){
  var h='<section><div class="sh"><div><h3>Who was aggressive?</h3><p>Market orders on Binance: buyers who crossed the spread against sellers who did. '+esc(who)+'.</p></div></div>';
  h+='<div class="big1">'+takerWords(nt)+(share&&share.v!=null?' <span class="faint">('+(share.v>0?'+':share.v<0?'−':'')+Math.abs(share.v*100).toFixed(1)+'% of all taker volume)</span>':'')+'</div>';
  h+='<div class="q2">Running total through the day (CVD)</div>'+lineSvg(Array.isArray(cvd)?cvd:null,{zero:1,fmt:signedUsd,why:'No data',color:'var(--ink)'})+
     '<div class="q2">Each hour: <span class="up">▲ more buying</span> · <span class="down">▼ more selling</span></div>'+barsSvg(Array.isArray(nth)?nth:null,'No data')+axis24()+'</section>';
  return h}
function ladderProfile(L,withShare){if(!L||!Array.isArray(L.pct))return '<div class="emptybox">'+rw('No data')+'</div>';
  var mx=0;['down_usd','up_usd'].forEach(function(k){(L[k]||[]).forEach(function(v){if(isNum(v)&&v>mx)mx=v})});if(!mx)mx=1;
  var row=function(side,i){var v=(L[side+'_usd']||[])[i],sh=(L[side+'_share_oi']||[])[i],p=L.pct[i];
    return '<div class="lrow"><span class="lp num">'+(side==='up'?'+':'−')+p+'%</span><div class="lbar '+side+'"><i style="width:'+(isNum(v)?v/mx*100:0)+'%"></i></div><span class="lv num">'+(isNum(v)?usd(v):rw('No data'))+(withShare&&isNum(sh)?' <span class="faint">'+(sh*100<1&&sh>0?(sh*100).toFixed(1):Math.round(sh*100))+'% of OI</span>':'')+'</span></div>'};
  var h='<div class="ladder"><div class="lhead up">▲ If price rises: shorts forced out</div>';
  for(var i=L.pct.length-1;i>=0;i--)h+=row('up',i);
  h+='<div class="lmid">price now</div>';
  for(i=0;i<L.pct.length;i++)h+=row('down',i);
  return h+'<div class="lhead down">▼ If price falls: longs forced out</div></div>'}
function ladderHeat(LH){if(!LH||!Array.isArray(LH.pct)||!Array.isArray(LH.up)||!Array.isArray(LH.down))return '<div class="emptybox">'+rw('No data')+'</div>';
  var mx=0;LH.up.concat(LH.down).forEach(function(r){(r||[]).forEach(function(v){if(isNum(v)&&v>mx)mx=v})});if(!mx)mx=1;
  var rows=[];for(var i=LH.pct.length-1;i>=0;i--)rows.push(['up',i]);for(i=0;i<LH.pct.length;i++)rows.push(['down',i]);
  var h='<div class="heat">';rows.forEach(function(r){var a=(LH[r[0]][r[1]]||[]),p=LH.pct[r[1]];
    h+='<div class="hrow"><span class="hl num">'+(r[0]==='up'?'+':'−')+p+'%</span>';
    for(var k=0;k<24;k++){var v=a[k];h+='<i class="hc" style="background:'+(isNum(v)?(r[0]==='up'?'rgba(91,157,255,':'rgba(255,138,61,')+(0.08+0.92*Math.sqrt(v/mx)).toFixed(3)+')':'transparent')+'" title="'+two(k)+':00 UTC · '+(r[0]==='up'?'shorts at risk if +':'longs at risk if −')+p+'% · '+(isNum(v)?usd(v):'No data')+'"></i>'}
    h+='</div>'});
  return h+'</div>'+axis24()+'<div class="legend"><span><span class="sw" style="background:rgba(91,157,255,.9)"></span>shorts at risk above</span><span><span class="sw" style="background:rgba(255,138,61,.9)"></span>longs at risk below</span><span>darker = more dollars; hover a cell for its number</span></div>'}
function chipsOf(title,xs,f){return '<div><h4>'+esc(title)+'</h4>'+(Array.isArray(xs)?(xs.length?'<div class="chips">'+xs.map(function(c){return coinLink(c,'<span class="c">'+esc(c)+'</span><span class="v num">'+f(c)+'</span>')}).join('')+'</div>':'<div class="emptybox">None today.</div>'):'<div class="emptybox">'+rw('No data')+'</div>')+'</div>'}
function bpTxt(v){var a=Math.abs(v).toFixed(1);return (Number(a)===0?'':v<0?'−':'+')+a+' bp'}
function premTxt(p){return p.v==null?rw(p.why):'<span class="num">'+bpTxt(p.v)+'</span>'}
function hlUnavailable(){var om=D.optional_missing;return Array.isArray(om)&&om.some(function(k){return /^HL_/.test(k)})}
function hlPanelCoin(c){var h='<section><div class="sh"><div><h3>Hyperliquid: who is positioned how?</h3><p>Hyperliquid, not reviewed. Crowd = all accounts; whales = the 100 largest positions.</p></div></div>';
  if(hlUnavailable())return h+'<div class="emptybox">'+rw('Unavailable for this day')+' <span class="faint">(no daily Hyperliquid source built for this day yet)</span></div></section>';
  var acc=der(c,'HL_ACCTS_LONG_SHARE'),top=cell(c,'HL_TOP100_LONG');
  var bar=function(lbl,x){return '<div class="crowd"><span>'+lbl+'</span>'+(x.v!=null?'<div class="cbar"><i style="width:'+(x.v*100)+'%"></i></div><span class="num">'+Math.round(x.v*100)+'% long</span>':rw(x.why))+'</div>'};
  h+=bar('Crowd (accounts)',acc)+bar('Whales (top 100)',top);
  var la=cell(c,'HL_LONG_ACCTS'),sa=cell(c,'HL_SHORT_ACCTS'),hoi=cell(c,'HL_OI_USD'),n0=function(x){return x.v!=null?Math.round(x.v).toLocaleString('en-US'):rw(x.why)};
  h+='<div class="kv" style="margin-top:6px"><span>Accounts long / short</span><span class="num">'+n0(la)+' / '+n0(sa)+'</span><span>Open interest on Hyperliquid</span><span class="num">'+(hoi.v!=null?usd(hoi.v):rw(hoi.why))+'</span></div>';
  var g=[['Retail (under $10k)','HL_RETAIL_NET'],['Small ($10k to $100k)','HL_SMALL_NET'],['Large ($100k to $1M)','HL_LARGE_NET'],['Whales (over $1M)','HL_WHALE_NET']];
  h+='<div class="q2">Net buying by account size</div><div class="kv">'+g.map(function(x){var v=cell(c,x[1]);return '<span>'+x[0]+'</span><span class="num '+(v.v>0?'up':v.v<0?'down':'')+'">'+(v.v!=null?(v.v>0?'▲ ':v.v<0?'▼ ':'')+signedUsd(v.v):rw(v.why))+'</span>'}).join('')+'</div>';
  var ol=cell(c,'HL_OPEN_LONG'),os=cell(c,'HL_OPEN_SHORT'),cl=cell(c,'HL_CLOSE_LONG'),cs=cell(c,'HL_CLOSE_SHORT'),ll=cell(c,'HL_LIQ_LONG'),ls=cell(c,'HL_LIQ_SHORT');
  var f=function(x){return x.v!=null?usd(x.v):rw(x.why)};
  h+='<div class="q2">Opened and closed</div><div class="kv"><span>Longs opened / closed</span><span class="num">'+f(ol)+' / '+f(cl)+'</span><span>Shorts opened / closed</span><span class="num">'+f(os)+' / '+f(cs)+'</span><span>Liquidated longs / shorts</span><span class="num"><span class="down">▼ '+f(ll)+'</span> / <span class="up">▲ '+f(ls)+'</span></span></div>';
  return h+'</section>'}
function hlPanelMarket(){var h='<section><div class="sh"><div><h3>Hyperliquid: who is positioned how?</h3><p>Hyperliquid, not reviewed. Crowd = all accounts; whales = the 100 largest positions.</p></div></div>';
  if(hlUnavailable())return h+'<div class="emptybox">'+rw('Unavailable for this day')+' <span class="faint">(no daily Hyperliquid source built for this day yet)</span></div></section>';
  var a=mcell('HL_ACCTS_LONG_SHARE'),w=mcell('HL_WHALES_VS_CROWD');
  h+='<div class="kv"><span>Accounts long (median coin)</span><span class="num">'+(a.v!=null?Math.round(a.v*100)+'%':rw(a.why))+'</span><span>Whales minus crowd (median coin)</span><span class="num">'+(w.v!=null?(w.v>0?'+':w.v<0?'−':'')+Math.abs(Math.round(w.v*100))+' points':rw(w.why))+'</span></div>';
  /* V7.3 (UI 28 Oct): each list shows the value it is ranked by: crowd lists the share of accounts long, whale long/short lists the top 100's
     long share (their ranking key, HL_TOP100_LONG; the crowd's share beside it), buying/selling the whales' net dollars; plus the market's Hyperliquid totals (file keys, printed) */
  var oi=mcell('HL_OI_USD'),wn=mcell('HL_WHALE_NET'),lq=mcell('HL_LIQ_LONG'),sq=mcell('HL_LIQ_SHORT');
  h+='<div class="kv" style="margin-top:6px"><span>Open interest on Hyperliquid (all coins)</span><span class="num">'+(oi.v!=null?usd(oi.v):rw(oi.why))+'</span><span>Whales\' net buying (all coins)</span><span class="num '+(wn.v>0?'up':wn.v<0?'down':'')+'">'+(wn.v!=null?signedUsd(wn.v):rw(wn.why))+'</span><span>Liquidated longs / shorts</span><span class="num">'+(lq.v!=null?usd(lq.v):rw(lq.why))+' / '+(sq.v!=null?usd(sq.v):rw(sq.why))+'</span></div>';
  var crowd=function(c){var s=der(c,'HL_ACCTS_LONG_SHARE');return s.v!=null?Math.round(s.v*100)+'% of accounts long':''};
  var gap=function(c){var s=cell(c,'HL_TOP100_LONG'),a=der(c,'HL_ACCTS_LONG_SHARE');return s.v!=null?'whales '+Math.round(s.v*100)+'% long'+(a.v!=null?' · crowd '+Math.round(a.v*100)+'%':''):''};
  var net=function(c){var s=cell(c,'HL_WHALE_NET');return s.v!=null?'whales '+signedUsd(s.v):''};
  var L=[['Crowd most long','HL_CROWD_LONG',crowd],['Crowd most short','HL_CROWD_SHORT',crowd],['Whales most long','HL_WHALES_LONG',gap],['Whales most short','HL_WHALES_SHORT',gap],['Whales buying','HL_WHALES_BUYING',net],['Whales selling','HL_WHALES_SELLING',net]];
  return h+'<div class="lists">'+L.map(function(l){return chipsOf(l[0],M[l[1]],l[2])}).join('')+'</div></section>'}
function comingChip(){return '<section><div class="sh"><div><h3>Whales or retail on Binance?</h3><p>Trades by size on Binance.</p></div></div><span class="pill">Coming: the trade-by-size feed returns to the daily build</span></section>'}
var HM_TAB=0;
function marketHeat(){var tabs=[['Move','PATH'],['Forced','LIQ'],['Aggressive','NET_TAKER_H'],['Futures vs spot','PREMIUM_H']];
  var rows=NAMES.slice().sort(function(a,b){var x=cell(a,'RET').v,y=cell(b,'RET').v;return (y==null?-1e9:y)-(x==null?-1e9:x)});
  var t=tabs[HM_TAB],get=function(c){if(t[1]==='PATH'){var p=der(c,'PATH');return Array.isArray(p.v)?p.v:null}
    if(t[1]==='LIQ'){var a=cell(c,'LIQ_LONG_H').v,b=cell(c,'LIQ_SHORT_H').v;return Array.isArray(a)&&Array.isArray(b)?a.map(function(v,i){return isNum(v)&&isNum(b[i])?[b[i],v]:null}):null}
    if(t[1]==='NET_TAKER_H'){var n=der(c,'NET_TAKER_H');return Array.isArray(n.v)?n.v:null}var q=cell(c,'PREMIUM_H');return Array.isArray(q.v)?q.v:null};
  var data=rows.map(function(c){return [c,get(c)]}),mx=0;
  data.forEach(function(d){(d[1]||[]).forEach(function(v){if(Array.isArray(v))v.forEach(function(z){if(isNum(z)&&Math.abs(z)>mx)mx=Math.abs(z)});else if(isNum(v)&&Math.abs(v)>mx)mx=Math.abs(v)})});if(!mx)mx=1;
  var fmt=t[1]==='PATH'?function(v){return pctTxt(v,1,true)}:t[1]==='PREMIUM_H'?bpTxt:function(v){return usd(Math.abs(v))};
  var col=function(v){var a=(0.1+0.9*Math.sqrt(Math.abs(v)/mx)).toFixed(3);return v>=0?'rgba(91,157,255,'+a+')':'rgba(255,138,61,'+a+')'};
  var h='<section id="mheat"><div class="sh"><div><h3>Which coins moved when?</h3><p>Every coin by hour, best day first. Blue = up / buyers / shorts forced out / futures above spot; orange = the other side.</p></div><div class="tabs" id="heatTabs">'+tabs.map(function(x,i){return '<button type="button" data-i="'+i+'" class="'+(i===HM_TAB?'on':'')+'">'+x[0]+'</button>'}).join('')+'</div></div><div class="heat big">';
  data.forEach(function(d){h+='<a class="hrow" href="#coin='+encodeURIComponent(d[0])+'"><span class="hl">'+esc(d[0])+'</span>';
    for(var k=0;k<24;k++){var v=d[1]?d[1][k]:null,bg='transparent',tt=two(k)+':00 UTC · '+d[0]+' · ';
      if(Array.isArray(v)){var net=v[0]-v[1];bg=col(net===0?0:net);tt+='shorts forced out '+usd(v[0])+', longs forced out '+usd(v[1])}
      else if(isNum(v)){bg=col(v);tt+=fmt(v)}else tt+='No data';
      h+='<i class="hc" style="background:'+bg+'" title="'+esc(tt)+'"></i>'}
    h+='</a>'});
  return h+'</div>'+axis24()+'<div class="legend"><span><span class="sw" style="background:rgba(91,157,255,.9)"></span>'+['up','buyers','shorts forced out','futures above spot'][HM_TAB]+'</span><span><span class="sw" style="background:rgba(255,138,61,.9)"></span>'+['down','sellers','longs forced out','futures below spot'][HM_TAB]+'</span><span>darker = bigger; hover a cell for its number; select a coin to open it</span></div></section>'}
function hookHeat(){var t=$('heatTabs');if(!t)return;Array.prototype.forEach.call(t.querySelectorAll('button'),function(b){b.onclick=function(){HM_TAB=+b.dataset.i;var s=$('mheat');var w=document.createElement('div');w.innerHTML=marketHeat();s.parentNode.replaceChild(w.firstChild,s);hookHeat()}})}
function v5Market(){var h='';
  h+=aggressivePanel(mcell('NET_TAKER'),null,M.CVD_H,M.NET_TAKER_H,'All coins together');
  h+='<section><div class="two"><div><div class="sh"><div><h3>Where are the forced orders?</h3><p>Estimated, not reviewed: dollars of positions forced out if prices move by these steps (all coins).</p></div></div>'+ladderProfile(M.LADDER,false)+'</div>'+
    '<div><div class="sh"><div><h3>Most at risk</h3><p>By the share of open interest at a 5% move.</p></div></div><div class="lists two-col">'+
    chipsOf('If prices fall',M.MOST_AT_RISK_DOWN,function(c){var L=der(c,'LADDER').v;return L&&Array.isArray(L.down_share_oi)&&isNum(L.down_share_oi[L.down_share_oi.length-1])?Math.round(L.down_share_oi[L.down_share_oi.length-1]*100)+'% of OI':''})+
    chipsOf('If prices rise',M.MOST_AT_RISK_UP,function(c){var L=der(c,'LADDER').v;return L&&Array.isArray(L.up_share_oi)&&isNum(L.up_share_oi[L.up_share_oi.length-1])?Math.round(L.up_share_oi[L.up_share_oi.length-1]*100)+'% of OI':''})+'</div></div></div></section>';
  var pm=mcell('PREMIUM');
  h+='<section><div class="sh"><div><h3>Futures vs spot</h3><p>Perpetual price over the spot index, median coin, at the day end.</p></div></div><div class="big1">'+premTxt(pm)+' <span class="faint">median coin</span></div><div class="lists two-col">'+
    chipsOf('Futures most above spot',M.PREMIUM_HIGH,function(c){return premTxt(cell(c,'PREMIUM'))})+chipsOf('Futures most below spot',M.PREMIUM_LOW,function(c){return premTxt(cell(c,'PREMIUM'))})+'</div>'+
    '<div class="lists two-col" style="margin-top:22px">'+chipsOf('Takers buying most',M.TAKERS_BUYING,function(c){return takerShare(c)})+chipsOf('Takers selling most',M.TAKERS_SELLING,function(c){return takerShare(c)})+'</div></section>';
  h+=marketHeat()+hlPanelMarket()+comingChip();
  return h}
function takerShare(c){var s=der(c,'NET_TAKER_SHARE');return s.v==null?rw(s.why):'<span class="'+(s.v>0?'up':'down')+'">'+(s.v>0?'▲ +':'▼ −')+Math.abs(s.v*100).toFixed(1)+'%</span>'}
function v5Coin(c){var h='';
  h+=aggressivePanel(der(c,'NET_TAKER'),der(c,'NET_TAKER_SHARE'),der(c,'CVD_H').v,der(c,'NET_TAKER_H').v,c+' perpetual');
  h+='<section><div class="two"><div><div class="sh"><div><h3>Where are the forced orders?</h3><p>Estimated, not reviewed: '+esc(c)+' positions forced out if the price moves by these steps.</p></div></div>'+ladderProfile(der(c,'LADDER').v,true)+'</div>'+
    '<div><div class="sh"><div><h3>Forced orders through the day</h3><p>The same levels at each hour\'s close.</p></div></div>'+ladderHeat(der(c,'LADDER_H').v)+'</div></div></section>';
  var pr=cell(c,'PREMIUM'),ph=cell(c,'PREMIUM_H'),fr=cell(c,'FUND_RANK'),fg=der(c,'FUND_GAP_ANN'),dt=cell(c,'DEPTH_TOP'),i5=cell(c,'BOOK_IMB5'),i30=cell(c,'BOOK_IMB30'),ih=cell(c,'BOOK_IMB30_H');
  var gauge=function(lbl,x){if(x.v==null)return '<div class="gauge"><span>'+lbl+'</span>'+rw(x.why)+'</div>';var pos=(Math.max(-1,Math.min(1,x.v))+1)/2*100;
    return '<div class="gauge"><span>'+lbl+'</span><div class="gtrack"><span class="gmid"></span><span class="gmk" style="left:'+pos+'%"></span></div><span class="num">'+(x.v<0?'−':'+')+Math.abs(x.v).toFixed(2)+' '+(x.v>0?'<span class="up">more bids</span>':x.v<0?'<span class="down">more asks</span>':'even')+'</span></div>'};
  h+='<section><div class="grid3">'+
   '<div class="cell"><div class="t">Futures vs spot</div><div class="v">'+premTxt(pr)+'</div><div class="s">'+bandOf(pr)+'</div>'+lineSvg(Array.isArray(ph.v)?ph.v:null,{h:60,zero:1,fmt:bpTxt,why:ph.why})+'</div>'+
   '<div class="cell"><div class="t">Is funding stretched?</div><div class="s" style="font-size:14px;color:var(--ink)">'+(fr.v!=null?'Funding higher than <b class="num">'+Math.round(fr.v*100)+'%</b> of coins':rw(fr.why))+'</div><div class="s" style="margin-top:8px">'+
     (fg.v!=null?(fg.v===0?'Binance and Hyperliquid pay the same':'Binance pays <b class="num">'+ann(Math.abs(fg.v))+'</b> a year '+(fg.v<0?'less':'more')+' than Hyperliquid'):rw(fg.why))+'</div></div>'+
   '<div class="cell"><div class="t">Is the book thin?</div><div class="v num">'+(dt.v!=null?usd(dt.v):rw(dt.why))+'</div><div class="s">at the best bid and ask · '+bandOf(dt)+'</div>'+gauge('5 best levels',i5)+gauge('within 30 bp',i30)+
     lineSvg(Array.isArray(ih.v)?ih.v:null,{h:50,zero:1,fmt:function(v){return (v<0?'−':'+')+Math.abs(v).toFixed(2)},why:ih.why})+'</div>'+
  '</div></section>';
  h+=hlPanelCoin(c)+comingChip();
  return h}
function noticesList(c){var n=COINS[c]&&COINS[c].notices;if(!n||!isNum(n.count)||!n.count)return '';
  return '<div class="q2" style="margin-top:22px">Exchange notices</div>'+newsList(n,'')}
