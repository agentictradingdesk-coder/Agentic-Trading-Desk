/* ---------- V7 layout (UI, 28 Oct 2026; the owner's yes ~11:18Z to QUANT's UX_RESEARCH_TRADER_INFO_V1.md a159c0f7 section 4): the same panels,
   PLACED into 8 named sections in a fixed order (market and coin pages alike), a sticky section bar, an "Unusual today" strip from the
   file's own flags (interface 5g: market.UNUSUAL_TODAY, coins[C].derived.UNUSUAL_TODAY), "est." badges on estimates, detail collapsed. Placement only:
   no number is made here. Section anchors scroll by script (the address #coin=<C> stays the route). ---------- */
/* V7.2 (a daily report, not a live screen): the closed UTC day D, past tense; Why before
   'Into the next day (as of D close)', which holds key levels, forced orders and what was scheduled (Next merged into it: 7 sections) */
function closeAt(){return dayWords(D.day)+' 24:00 UTC'}
function builtWords(u){var m=/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(String(u||''));return m?(+m[3])+' '+MO[+m[2]-1]+' '+m[1]+' '+m[4]+':'+m[5]+' UTC':''}
var GROUPS=[['brief','Brief','What happened on '+dayWords(D.day)+'?'],['move','Move','How did the day unfold, and how broad was it?'],
  ['positioning','Positioning','Who was in, and how crowded?'],['flows','Flows','Who was aggressive, and how thick was the book?'],
  ['why','Why','What news moved it?'],['risk','Into the next day','As of '+closeAt()+': key levels, forced orders, what was scheduled'],
  ['coins','Coins','Who led and who lagged?']];
var GALIAS={next:'risk'};
/* panel title (start of its h3) -> section; first match wins; the checks fail on any panel left unplaced */
var PLACE=[[/^When did .* move/,'move'],[/^Where did it happen\?/,'move'],[/^Sectors$/,'move'],[/^Worst minute$/,'move'],
  [/^Was the move big\?/,'brief'],
  [/^Who paid funding\?/,'positioning'],[/^Futures vs spot$/,'positioning'],[/^Hyperliquid/,'positioning'],[/^(Whales or retail|Large or small trades) on Binance\?/,'positioning'],
  [/^Who was aggressive\?/,'flows'],[/^Futures vs spot, funding and the book$/,'positioning'],  /* QUANT 12:30:13Z: premium and funding are positioning cost */
  [/^Key levels$/,'risk'],[/^Where were the forced orders\?/,'risk'],[/^Most at risk at the close$/,'risk'],[/^Forced orders through the day$/,'risk'],[/^Cost and crowding at the close$/,'risk'],
  [/^Why did .* move\?/,'why'],[/^What was scheduled after the day\?/,'risk'],
  [/^Which coins moved when\?/,'coins'],[/^Which coins stood out\?/,'coins'],[/^All coins$/,'coins'],[/^Peers/,'coins']];
var COLLAPSE=[/^Which coins moved when\?/,/^All coins$/];
var ESTIM=[/^Where were the forced orders\?/,/^Forced orders through the day$/];
function h3of(n){var h=n.querySelector&&n.querySelector('h3');return h?h.textContent:''}
function placeOf(t){for(var i=0;i<PLACE.length;i++)if(PLACE[i][0].test(t))return PLACE[i][1];return null}
function anyOf(rs,t){return rs.some(function(r){return r.test(t)})}
/* the strip prints the file's own flags (interface 5g): market.UNUSUAL_TODAY / coins[C].derived.UNUSUAL_TODAY, {key, section, text, score},
   highest score first, max 5; text as is; section = the anchor; never ranked or tested here */
var GIDS=GROUPS.map(function(g){return g[0]});
function unusualStrip(c){var h='<div class="unus"><span class="ut">Unusual on '+esc(dayWords(D.day))+'</span>',U=c?der(c,'UNUSUAL_TODAY'):plain('UNUSUAL_TODAY');
  if(!Array.isArray(U.v))return h+rw(U.why||'No data')+'</div>';
  var xs=U.v.slice(0,5).map(function(x){var sc=x&&(GALIAS[x.section]||x.section),go=GIDS.indexOf(sc)>=0?sc:'brief';return '<button type="button" class="uchip" data-go="'+go+'"><span class="amb">◆</span> '+esc(x&&x.text||'Unusual')+'</button>'});
  return h+(xs.length?xs.join(''):'<span class="mute">Nothing unusual vs its usual days.</span>')+'</div>'}
function peersSection(c){var S=M.SECTORS,s=null;if(Array.isArray(S))for(var i=0;i<S.length;i++)if(Array.isArray(S[i].coins)&&S[i].coins.indexOf(c)>=0)s=S[i];
  var h='<section><div class="sh"><div><h3>Peers</h3><p>'+(s?esc(c)+'\'s sector: '+esc(s.sector)+' (QUANT\'s list, not reviewed). Median move '+mv({v:isNum(s.ret_median)?s.ret_median:null,why:'No data'})+'.':'Its sector and neighbours.')+'</p></div></div>';
  if(!s)return h+'<div class="emptybox">'+rw('No data')+' for this coin.</div></section>';
  return h+'<div class="chips">'+s.coins.map(function(k){return coinLink(k,'<span class="c">'+esc(k)+(k===c?' (this coin)':'')+'</span><span class="v">'+mv(cell(k,'RET'))+'</span>')}).join('')+'</div></section>'}
function splitTwo(sec){var two=sec.querySelector(':scope > .two');if(!two)return [sec];var kids=[].slice.call(two.children);
  if(kids.length<2||!kids.every(function(k){return h3of(k)}))return [sec];
  var g=kids.map(function(k){return placeOf(h3of(k))});if(g.every(function(x){return x===g[0]}))return [sec];
  return kids.map(function(k){var s=document.createElement('section');s.appendChild(k);return s})}
function arrange(c){var kids=[].slice.call(page.children),out={},order=GROUPS.map(function(g){return g[0]}),last='brief';
  order.forEach(function(k){out[k]=[]});
  if(c){var tmp=document.createElement('div');tmp.innerHTML=peersSection(c);kids.push(tmp.firstChild)}
  kids.forEach(function(n){
    if(n.tagName==='SECTION'&&!h3of(n)&&n.querySelector('.grid3')&&c){var t=document.createElement('div');t.innerHTML='<div class="sh"><div><h3>Futures vs spot, funding and the book</h3><p>'+esc(c)+' at '+esc(closeAt())+'.</p></div></div>';n.insertBefore(t.firstChild,n.firstChild)}
    (n.tagName==='SECTION'?splitTwo(n):[n]).forEach(function(x){var t=h3of(x),g=x.classList&&(x.classList.contains('hero')||x.classList.contains('keys'))||!t?'brief':placeOf(t);
      if(!g){g=last;x.setAttribute('data-unplaced',t)}last=g;
      if(t&&anyOf(ESTIM,t)){var h=x.querySelector('h3');h.insertAdjacentHTML('beforeend',' <span class="est" title="Estimated, not measured: read the sizes relative to each other">est.</span>')}
      if(t&&anyOf(COLLAPSE,t)){var d=document.createElement('details');d.className='more';d.innerHTML='<summary>Show: '+esc(t)+'</summary>';d.appendChild(x);x=d}
      out[g].push(x)})});
  page.innerHTML='';
  var bar=document.createElement('nav');bar.className='secbar';bar.setAttribute('aria-label','Sections');
  bar.innerHTML=GROUPS.map(function(g,i){return '<button type="button" data-go="'+g[0]+'"><span class="sn">'+(i+1)+'</span>'+esc(c&&g[0]==='coins'?'Peers':g[1])+'</button>'}).join('');
  page.appendChild(bar);
  GROUPS.forEach(function(g,i){var w=document.createElement('div');w.className='grp';w.id='g-'+g[0];
    w.innerHTML='<div class="gh"><span class="gn">'+(i+1)+'</span><span class="gt">'+esc(c&&g[0]==='coins'?'Peers':g[1])+'</span><span class="gq">'+esc(c&&g[0]==='coins'?'Its sector and neighbours.':g[2])+'</span></div>';
    var xs=out[g[0]];if(g[0]==='brief'){var k=xs.findIndex(function(x){return x.classList&&x.classList.contains('keys')});var u=document.createElement('div');u.innerHTML=unusualStrip(c);xs.splice(k>=0?k:xs.length,0,u.firstChild)}
    if(!xs.length){var e=document.createElement('div');e.className='emptybox';e.innerHTML=rw('No data')+(c?' for this coin.':' for this day.');xs=[e]}
    xs.forEach(function(x){w.appendChild(x)});page.appendChild(w)});
  function go(id){var t=$('g-'+id);if(t)t.scrollIntoView({behavior:'auto',block:'start'})}
  [].forEach.call(page.querySelectorAll('[data-go]'),function(b){b.onclick=function(){go(b.getAttribute('data-go'))}});
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){[].forEach.call(bar.children,function(b){b.classList.toggle('on',b.getAttribute('data-go')===e.target.id.slice(2))})}})},{rootMargin:'-60px 0px -70% 0px'});
    [].forEach.call(page.querySelectorAll('.grp'),function(g){io.observe(g)})}}
