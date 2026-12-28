/* ---------- V6 panels (UI, 28 Oct 2026): interface INTEL_UI_DATA_INTERFACE_V1 section 5f "Context of the day" (QUANT 10:48:30Z, job 20263178).
   Prints the file's values only (coins[C].derived.* plain values, market B cells and plain lists); computes nothing shown. ---------- */
function hm(m){return isNum(m)?two(Math.floor(m/60))+':'+two(m%60)+' UTC':rw('No data')}
function xu(x){return isNum(x)?'<span class="num">'+x.toFixed(1)+'× usual</span>':rw('No data')}
var SESS=['Asia','Europe','US','Late US'],SESS_H={'Asia':'00–08','Europe':'08–14','US':'14–21','Late US':'21–24'};
var PRIOR={ABOVE_YESTERDAYS_HIGH:"Broke above yesterday's high",BELOW_YESTERDAYS_LOW:"Broke below yesterday's low",INSIDE_YESTERDAYS_RANGE:"Stayed inside yesterday's range"};
function sessBars(S){if(!S||typeof S!=='object')return '<div class="emptybox">'+rw('No data')+'</div>';
  var ok=SESS.map(function(k){return S[k]}).filter(isNum),mx=ok.length?Math.max.apply(null,ok.map(Math.abs)):0;
  return '<div class="sess">'+SESS.map(function(k){var v=S[k],h=isNum(v)&&mx>0?Math.max(2,Math.round(Math.abs(v)/mx*100)):0;
    return '<div class="sc"><div class="sv">'+(isNum(v)?mv({v:v}):rw('No data'))+'</div><div class="sbox"><i class="'+(isNum(v)&&v<0?'down':'up')+'" style="height:'+h+'%"></i></div><div class="sl">'+esc(k)+'<span>'+SESS_H[k]+'</span></div></div>'}).join('')+'</div>'}
function sessPanel(S,who){return '<section><div class="sh"><div><h3>Where did it happen?</h3><p>'+esc(who)+': the move in each trading session (UTC hours).</p></div></div>'+sessBars(S)+'</section>'}
function whoPaid(fp){if(fp.v==null)return rw(fp.why);if(fp.v===0)return 'Nobody paid funding';
  return (fp.v>0?'Longs paid shorts':'Shorts paid longs')+' about <b class="num">'+usd(Math.abs(fp.v))+'</b> in funding over the day'}
function worstMin(w,market){if(!w||typeof w!=='object'||!isNum(w.usd))return rw('No data');
  var side=market?'':(isNum(w.long)&&isNum(w.short)?(w.long>0&&w.short>0?'longs and shorts':w.long>0?'longs':'shorts'):'');
  return '<b class="num">'+usd(w.usd)+'</b>'+(side?' of '+side:' forced out')+' in one minute at <span class="num">'+hm(w.minute)+'</span>'+
    (market&&Array.isArray(w.top)&&w.top.length?'<div class="chips" style="margin-top:8px">'+w.top.map(function(c){return coinLink(c,'<span class="c">'+esc(c)+'</span>')}).join('')+'</div>':'')}
function whaleRow(lbl,x){return '<div class="crowd"><span>'+lbl+'</span><span class="'+(x.v==null?'':x.v>0?'up':x.v<0?'down':'')+' num">'+(x.v==null?rw(x.why):(x.v>0?'net bought ':x.v<0?'net sold ':'even ')+usd(Math.abs(x.v)))+'</span><span class="faint num">'+(x.v==null?'':signedUsd(x.v))+'</span></div>'}
/* V8.2 (QUANT 14:30:57Z, interface 5j): a third line, the edge minutes the 5-minute size split misses (BN_FLOW_EDGE), so the three add up
   to the takers' net; names: large fills / small fills (the word 'whales' is kept for Hyperliquid accounts over $1M, blind test) */
function whalePanel(w,r,e,who){return '<section><div class="sh"><div><h3>Large or small trades on Binance?</h3><p>'+esc(who)+': net taker dollars on Binance by fill size (large = fills of $25k or more, small = under $25k). The three lines add up to the takers\' net.</p></div></div>'+
  whaleRow('Large fills',w)+whaleRow('Small fills',r)+whaleRow('Last minutes, not split',e)+'</section>'}
function whaleMarket(){return whalePanel(mcell('BN_WHALE_NET'),mcell('BN_RETAIL_NET'),mcell('BN_FLOW_EDGE'),'All coins together')}
function whaleCoin(c){return whalePanel(der(c,'BN_WHALE_NET'),der(c,'BN_RETAIL_NET'),der(c,'BN_FLOW_EDGE'),c+' perpetual')}
function usualSpan(){var d=M.DAYS_BACK_USED;if(!Array.isArray(d)||!d.length)return '';var a=d[d.length-1],b=d[0];
  return ' Usual = the last '+d.length+' days ('+dayWords(a)+' to '+dayWords(b)+').'}
function sectorsPanel(){var S=M.SECTORS;var h='<section><div class="sh"><div><h3>Sectors</h3><p>Coins grouped by QUANT\'s sector list (not reviewed), best first. Open a sector to see its coins.</p></div></div>';
  if(!Array.isArray(S)||!S.length)return h+'<div class="emptybox">'+rw('No data')+'</div></section>';
  h+='<div class="sect"><div class="sr sh2"><span>Sector</span><span>Coins</span><span>Median move</span><span>Up</span><span>Best</span><span>Worst</span></div>';
  S.forEach(function(s){h+='<details class="sd"><summary class="sr"><span class="sn">'+esc(s.sector)+'</span><span class="num">'+(isNum(s.n)?s.n:rw('No data'))+'</span><span>'+mv({v:isNum(s.ret_median)?s.ret_median:null,why:'No data'})+'</span><span class="num">'+(isNum(s.up_share)?Math.round(s.up_share*100)+'%':rw('No data'))+'</span><span>'+(s.best?esc(s.best):rw('No data'))+'</span><span>'+(s.worst?esc(s.worst):rw('No data'))+'</span></summary>'+
    '<div class="chips">'+(Array.isArray(s.coins)?s.coins:[]).map(function(c){return coinLink(c,'<span class="c">'+esc(c)+'</span><span class="v">'+mv(cell(c,'RET'))+'</span>')}).join('')+'</div></details>'});
  return h+'</div></section>'}
function v6Market(){var h='';
  h+=sessPanel(M.SESSIONS,'Median coin');
  h+='<section><div class="sh"><div><h3>Is this move big?</h3><p>Median coin.'+usualSpan()+'</p></div></div><div class="grid3">'+
    '<div class="cell"><div class="t">7 days</div><div class="v">'+mv(mcell('RET_7D'))+'</div></div>'+
    '<div class="cell"><div class="t">30 days</div><div class="v">'+mv(mcell('RET_30D'))+'</div></div>'+
    '<div class="cell"><div class="t">Today vs the usual move</div><div class="v">'+(function(x){return x.v==null?rw(x.why):xu(x.v)})(mcell('MOVE_VS_USUAL'))+'</div></div></div>'+
    chipsOf('Biggest move for them (vs their own usual)',M.BIGGEST_FOR_THEM,function(c){var x=der(c,'MOVE_VS_USUAL');return x.v==null?'':x.v.toFixed(1)+'×'})+'</section>';
  h+='<section><div class="two"><div><div class="sh"><div><h3>Who paid funding?</h3><p>Estimated: funding rate × open interest × price, hourly, all coins.</p></div></div><div class="big1">'+whoPaid(mcell('FUNDING_PAID'))+'</div></div>'+
    '<div><div class="sh"><div><h3>Worst minute</h3><p>The minute with the most forced orders, all coins; the 3 coins with most in it.</p></div></div><div class="big1">'+worstMin(M.WORST_LIQ_MINUTE,true)+'</div></div></div></section>';
  h+=sectorsPanel();
  return h}
function v6Coin(c){var h='',o=der(c,'DAY_OPEN'),hi=der(c,'DAY_HIGH'),lo=der(c,'DAY_LOW'),vw=der(c,'VWAP'),vv=der(c,'VS_VWAP'),pd=der(c,'PRIOR_DAY'),sc=der(c,'SECTOR');
  var px=function(x){return x.v==null?rw(x.why):'<span class="num">'+price(x.v)+'</span>'};
  h+='<section><div class="sh"><div><h3>Key levels</h3><p>'+esc(c)+' perpetual, the day in UTC.'+(sc.v!=null?' Sector: '+esc(sc.v)+' (QUANT\'s list, not reviewed).':'')+'</p></div></div><div class="grid3">'+
    '<div class="cell"><div class="t">Open · high · low</div><div class="v">'+px(o)+' · '+px(hi)+' · '+px(lo)+'</div><div class="s">high at '+hm(der(c,'DAY_HIGH_MIN').v)+' · low at '+hm(der(c,'DAY_LOW_MIN').v)+'</div></div>'+
    '<div class="cell"><div class="t">VWAP</div><div class="v">'+px(vw)+'</div><div class="s">'+(vv.v==null?rw(vv.why):'closed '+mv(vv)+' '+(vv.v>=0?'above':'below')+' VWAP')+'</div></div>'+
    '<div class="cell"><div class="t">Yesterday\'s range</div><div class="v" style="font-size:15px">'+(pd.v==null?rw(pd.why):esc(PRIOR[pd.v]||'Unavailable'))+'</div></div></div></section>';
  var um=der(c,'USUAL_MOVE'),dr=der(c,'DAY_RANGE');
  h+='<section><div class="sh"><div><h3>Is this move big?</h3><p>Against '+esc(c)+'\'s own usual day.'+usualSpan()+'</p></div></div><div class="grid3">'+
    '<div class="cell"><div class="t">7 days · 30 days</div><div class="v">'+mv(der(c,'RET_7D'))+' · '+mv(der(c,'RET_30D'))+'</div></div>'+
    '<div class="cell"><div class="t">Today\'s move</div><div class="v">'+(function(x){return x.v==null?rw(x.why):xu(x.v)})(der(c,'MOVE_VS_USUAL'))+'</div><div class="s">usual move '+(um.v==null?rw(um.why):'<span class="num">'+pctTxt(um.v,1,false)+'</span>')+'</div></div>'+
    '<div class="cell"><div class="t">Today\'s range</div><div class="v">'+(function(x){return x.v==null?rw(x.why):xu(x.v)})(der(c,'RANGE_VS_USUAL'))+'</div><div class="s">high to low '+(dr.v==null?rw(dr.why):'<span class="num">'+pctTxt(dr.v,1,false)+'</span>')+'</div></div></div></section>';
  h+=sessPanel(der(c,'SESSIONS').v,c);
  h+='<section><div class="two"><div><div class="sh"><div><h3>Who paid funding?</h3><p>Estimated: funding rate × open interest × price, hourly.</p></div></div><div class="big1">'+whoPaid(der(c,'FUNDING_PAID'))+'</div></div>'+
    '<div><div class="sh"><div><h3>Worst minute</h3><p>The minute with the most forced orders in '+esc(c)+'.</p></div></div><div class="big1">'+worstMin(der(c,'WORST_LIQ_MINUTE').v,false)+'</div></div></div></section>';
  return h}
