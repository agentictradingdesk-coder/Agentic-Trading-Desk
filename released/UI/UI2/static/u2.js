/* UI2 shared shell JS -- BASELINE 1. Owned by the UI SEAT; lanes never edit.
   Provides: nav, badge, generic payload renderer (hover = read_from + fold), and
   U2.drawer -- the shared right-sliding detail drawer (DESIGN_REFS_V1 rule 5).
   A face module (static/<face>.js) may register a custom renderer:
     U2.register('/day/', function(payload, mainEl){...})   -- else generic renders. */
var U2=(function(){
/* SEVEN FACES NOW. F7433 fixed the list at six; the owner ordered a calendar tab on
   20260822, so this is HIS overrule and not a seat's — named here rather than slipped in. */
/* REPLAY IS OFF THE NAV
   MEASURED FIRST: there is no Replay page to remove. F7438/UIM6 merged Day and Replay into
   ONE face on 20260821 -- u2_faces/dayone.py carries ROUTES = [('/day/', day_one),
   ('/replay/', day_one)] and day_one never reads the route, so the two tabs opened THE SAME
   RENDERER over THE SAME PAYLOAD. The nav was offering the Day page twice.
   WHAT CHANGED: the duplicate tab. WHAT DID NOT: the /replay/ route still resolves to the
   Day page, so an old bookmark lands somewhere real instead of on a 404. Nothing is deleted
   and no renderer is parked -- there was never a second one to park.
   F7433's keep-list names REPLAY, so this is a LANDED FLAG being narrowed and it is STAGED
   for the judge in FLAGS_STAGED_UIM90.md, not slipped in. */
/* NINETEEN. THE DESK, LANE_PROMPT_UI_20261001 STEP 4: where the programme stands in one screen (the record, the layers, the test bed,
   the contract), first in the nav; u2_faces/desk.py + static/desk.js. The old Overview stays, second. */
/* TWENTY. THE LIVE TAB (LIVE4, 7 Oct 2026, round L1): the feed, the live layer and every coin's metrics each minute; u2_faces/live.py + static/live.js. */
var FACES=[['/desk/','◎','The desk'],['/live/','●','Live'],['/livelayer/','▦','Live table'],['/','⌂','Overview'],['/day/','☀','Day'],
['/model/','◈','Models'],
['/cockpit/','◫','Cockpit'],['/boards/','☰','Rankings'],['/coverage/','✓','Coverage'],
['/calendar/','📅','Calendar'],
/* TEN. METALABELS, . Contract §V1.12. A real face route (unlike the audit tab, which is a plain
   link to a standalone document): its data is a registered per-day store this lane reads
   through the same funnel as every other, so it belongs inside the shell. */
['/metalabels/','⛭','Metalabels'],
/* NINE. The DAY AUDIT tab, . It is a PLAIN
   LINK and not a face route on purpose -- the page is one standalone document served from
   this lane's static dir, and that file is a SYMLINK to uip21's copy, so there is one page
   on disk and no fork to drift. Leaving the shell is the point: the audit page answers a
   different question and carries its own frame. */
/* ELEVEN. FIRES, . A face route (u2_faces/fires.py) reading the judge's proof files of the Tardis
   edition; the face computes nothing. Landed by the judge (the owner's word); original parked u2.js.pre_uifires. */
['/fires/','⌖','Fires'],
/* TWELVE. RECORD DAY); LANE_PROMPT_UI_20261001 STEP 1, contract V1.41. A face route
   (u2_faces/record.py + static/record.js, its own files) reading the layer-0 record through u2_read's record block; the
   face computes nothing. Original parked as u2.js.v_<sha16> beside this file. */
['/record/','▤','Record day'],
/* SEVENTEEN. LAYERS 1 TO 5 OF THE RECORD, contract V1.42 (UI lane 20261001): one fire through its readings, buckets, cell input and
   grades; the layer 2 cells; the layer 5 ledger; u2_faces/layers.py + static/layers.js. */
['/layers/','☷','Layers 1 to 5'],
/* THIRTEEN. TEST BED E1, LANE_PROMPT_UI_20261001 STEP 2 (contract V1.43): the fire card, the verdicts as of a day, the
   blind weekly scorecards, from the repo's testbed/e1_market_weather/registers/; a face route (u2_faces/e1.py + static/e1.js). */
['/e1/','◍','Test bed E1'],
/* FOURTEEN. TEST BED E2, LANE_PROMPT_UI_20261001 STEP 2 (contract V1.43 E2 rows, V1.47): the entry curve per state as of a
   Monday with its path band, the blind grade grid, the codes raw and in units; u2_faces/e2.py + static/e2.js. */
['/e2/','◔','Test bed E2'],
/* FIFTEEN, SIXTEEN. TEST BED E3 (labels, grade) and E4 (the reserved registers as NOT-YET, the 24 Sep study verbatim),
   LANE_PROMPT_UI_20261001 STEP 2, contract V1.43; u2_faces/e3.py, e4.py + static/e3.js, e4.js. */
['/e3/','◑','Test bed E3'],
['/e4/','◕','Test bed E4'],
/* EIGHTEEN. KNOBS AND RUNS, LANE_PROMPT_UI_20261001 STEP 3, contract V1.44 and V1.45: the bed's dial registries, ledger, evaluator
   and runs as they stand (NOT-YET<V1.45> until they land); u2_faces/run.py + static/run.js. */
['/run/','⚙','Knobs and runs'],
['/static/audit.html','🔎','Day audit']];
// EIGHT NOW. The MODELS tab is the owner's order of 20260823, beside Day as he asked.
// The route is /model/ and NOT /models/: that older panel was DISABLED BY OWNER REVIEW on
// 20260821 and its files are parked. Reviving that route would silently reverse a ruling
// with its own reason, so this is a new page under a newer order and the judge can rule on
// whether the parked one should now go. Only one tab says "Models", so the glass is clear.
// OWNER REVIEW 20260821: machine/gallery/models/scoreboard/heatmap/lens/stops disabled
// (faces parked on disk; routes render the disabled line server-side).
var custom={};
function el(t,c,txt){var e=document.createElement(t);if(c)e.className=c;if(txt!=null)e.textContent=txt;return e}
function frameName(k){var n=String(k).replace(/[._:]+/g,' ').trim();return n&&n!==k?n:(n||'field')}   /* V2.24: a head with spaces, never a code name */
function frameRecords(v,from){   /* V2.24 (R5): a list of records -> the U2C.table spec (pure; verify/frame_r5_v1) */
 var cols=[];v.forEach(function(x){Object.keys(x).forEach(function(c){if(cols.indexOf(c)<0)cols.push(c)})});
 var isRec=function(cv){return cv!=null&&typeof cv==='object'&&!('word'in cv)&&!('v'in cv)};
 return {read_from:from||'',maxH:0,
  columns:cols.map(function(c){
   var vals=v.map(function(x){return x[c]}).filter(function(cv){return cv!=null&&cv!==''&&!isRec(cv)});
   var num=vals.length&&vals.every(function(cv){var u=(cv&&typeof cv==='object')?cv.v:cv;return typeof u==='number'});
   return {key:c,name:frameName(c),kind:num?'number':'text',node:function(r){var cv=r._x[c];return isRec(cv)?rend(c,cv):null}}}),
  rows:v.map(function(x){var o={_x:x};cols.forEach(function(c){var cv=x[c];o[c]=isRec(cv)?'(record)':cv===undefined?null:cv});return o})}}
function frameFields(v){   /* V2.24 (R5): one record -> field and value rows (pure); every value drawn by rend as before */
 return {maxH:0,sortKey:null,columns:[{key:'field',name:'field'},{key:'value',name:'value',node:function(r){return rend(r.field,r._v)}}],
  rows:Object.keys(v).map(function(kk){var x=v[kk];return {field:kk,value:x==null?null:'(drawn)',_v:x}})}}
function rend(k,v){
 if(v&&typeof v==='object'&&'word'in v){var s=el('span');var w=el('span','word w-'+String(v.word).toLowerCase().replace('_',''),v.word);s.append(w,' ',el('span','q',v.why||''),' ',el('span','src',v.read_from||''));return s}
 if(v&&typeof v==='object'&&'v'in v){
  /* UIP1 (G8 root fix): a wrapped value whose v is an OBJECT/ARRAY generic-renders the
     object -- textContent on it prints [object Object], the raw-token class already paid
     for once (UIP0A move_definition). The read_from/fold ride as the container's title. */
  if(v.v!=null&&typeof v.v==='object'){var w2=el('span');w2.title=(v.fold?v.fold+' — ':'')+'from '+(v.read_from||'');w2.append(rend(k,v.v));return w2}
  var s2=el('span','num');s2.textContent=v.v;s2.title=(v.fold?v.fold+' — ':'')+'from '+v.read_from;return s2}
 if(Array.isArray(v)){
  if(v.length&&v.every(function(x){return x==null||typeof x!=='object'})){var row=el('div');v.forEach(function(x){row.append(el('span','chip',String(x)))});return row}
  if(v.length&&v.every(function(x){return x&&typeof x==='object'&&!Array.isArray(x)})){
   /* UI2 V2.24 (refactor R5, the page frame): a list of records is drawn by the kit's one
      table: a head per field, named with spaces for its low dashes (never the code alone); a record inside a cell is drawn as before */
   var host=el('div');U2C.table(host,frameRecords(v,''));return host}
  var d=el('div');v.forEach(function(x,i){var c=el('div','card');c.append(rend(k+'['+i+']',x));d.append(c)});return d}
 if(v&&typeof v==='object'){var host=el('div');U2C.table(host,frameFields(v));return host}   /* V2.24 (R5): one record as field and value, the kit's one table */
 return el('span',null,String(v))}
/* F3880: eight book slots, none green, none red (20260821 UIM3). The old array
   carried two greens (hue 159 and 120) and two reds (hue 340 and 0) three lines above
   this file's own 'no green/red anywhere' sentence. Hues now: blue 210, orange 17,
   violet 252, teal 180, amber 40, slate 205, indigo 245, brown 29. */
var BOOK_SLOTS=['#3987e5','#d95926','#8d7fc7','#00a3a3','#c98500','#7a8b99','#5a4fcf','#b06d2e'];
/* SAME BOOK = SAME COLOUR ON EVERY FACE (N2): the five known books wear FIXED slots;
   an unknown book falls back to a stable alphabetical slot among unknowns. */
var BOOK_FIXED={'SL3_2h':0,'SL3_2h_v2':1,'SL3_DC':2,'SL3_DCO':3,'SL3_DCO_LP2':4};
var BOOK_COLORS={};
function bookColor(b){
 if(b in BOOK_FIXED)return BOOK_SLOTS[BOOK_FIXED[b]];
 if(!(b in BOOK_COLORS)){var un=Object.keys(BOOK_COLORS);un.push(b);un.sort();
  un.forEach(function(k,i){BOOK_COLORS[k]=BOOK_SLOTS[(5+i)%BOOK_SLOTS.length]})}
 return BOOK_COLORS[b]}
function ppfmt(v,dp){if(v==null||isNaN(v))return '';var n=Number(v);return (n>=0?'+':'')+n.toFixed(dp==null?2:dp)+' pp'}
function badge(b){var e=document.getElementById('badge');e.style.display='none';/* V2.61: kept in the page, not shown */var st=(b&&b.state)||'BREAK'
 e.className='badge '+(st==='FROZEN'?'frozen':'break');
 e.innerHTML='<span class="dot"></span>CHAIN '+st+' <b>· '+(b&&b.producers)+' · '+((b&&b.sha)||'').slice(0,8)+'</b>';
 var _as=document.getElementById('badgesrc');_as.textContent='';e.title='from '+(b&&b.read_from)+((b&&b.linked_note)?' | '+b.linked_note+' ('+(b.linked_versions||[]).join(', ')+') -- receipts stamped a linked version are LINKED, not broken (F6894)':'')}
function nav(){var n=document.getElementById('nav');n.innerHTML='';FACES.forEach(function(f){
 var a=el('a');a.innerHTML='<span class="ic">'+f[1]+'</span>'+f[2];a.href=f[0];
 if(location.pathname===f[0]||(f[0]!=='/'&&location.pathname.indexOf(f[0])===0))a.className='here';n.append(a)})}
function generic(p,m){m.append(el('h2',null,p.title||location.pathname));if(p._sub)m.append(el('div','sub',p._sub));
 Object.keys(p).forEach(function(k){if(k[0]==='_'||k==='title')return;
 var c=el('div','card');c.append(el('h3',null,k));c.append(rend(k,p[k]));m.append(c)});
 m.append(el('div','src','rendered in '+p._ms+' ms from disk'))}
/* THE CLEANUP (UI, 23 Oct 2026; plan approved 08:29 Berlin): the menu shows only these. The list above is kept as written (every face
   still answers at its own address; nothing is deleted), and the home page opens the Dashboard. */
/* V2.63: every hover and line of every tab shows a home folder as ~/
   (/Users/<name>/... is drawn ~/...); the payloads keep the whole path, only what is drawn changes. One place for every tab. */
(function(){var RE=/\/Users\/[^\/\s'"]+\//g;
 function fixT(t){if(t.nodeValue&&t.nodeValue.indexOf('/Users/')>=0)t.nodeValue=t.nodeValue.replace(RE,'~/')}
 function fix(n){if(!n)return;if(n.nodeType===3){fixT(n);return}if(n.nodeType!==1)return;
  if(n.title&&n.title.indexOf('/Users/')>=0)n.title=n.title.replace(RE,'~/');
  if(n.querySelectorAll){var a=n.querySelectorAll('[title*="/Users/"]');for(var i=0;i<a.length;i++)a[i].title=a[i].title.replace(RE,'~/')}
  if((n.textContent||'').indexOf('/Users/')>=0&&document.createTreeWalker){var w=document.createTreeWalker(n,4),x;while((x=w.nextNode()))fixT(x)}}
 if(window.MutationObserver)new MutationObserver(function(ms){ms.forEach(function(m){if(m.type==='attributes'||m.type==='characterData')fix(m.target);else m.addedNodes.forEach(fix)})})
  .observe(document.documentElement,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['title']});
 window.U2HOME=function(s){return String(s==null?'':s).replace(RE,'~/')}})();
/* V2.76 (Scribe, 8 Dec 2026):
   Day and Chat leave the menu (their pages still open by address: /day/, /chat/); the Crew board is the KanBan; its floor moved to The Project. */
/* V2.81 (Scribe, 9 Dec 2026): Day back, after Live. */
/* V2.110 (Scribe, 9 Dec 2026): The Project first in the menu and the opening page, then Dashboard and Live. */
FACES=[['/project/','✧','The Project'],['/dashboard/','◎','Dashboard'],['/live/','●','Live'],['/day/','☀','Day'],['/news/','✉','News'],['/crew/','☷','KanBan'],['/livemetrics/','▤','Live Metrics']];
function load(){if(location.pathname==='/')history.replaceState(null,'','/project/'+location.search);nav();fetch('/api'+location.pathname+location.search).then(function(r){return r.json()})

 .then(function(p){badge(p._badge);
 var _s=document.getElementById('badgesrc');
 if(_s)_s.textContent='';/* V2.61: no 'as of day | chain' strip; the STALE SERVER word below still shows */
 /* THE MIXTURE FRAME on every face (S2 sitting, 20260818 handover amendment): the built
    days were made by different chain versions, so pooled figures mix them until the
    second pass. Counts ride from the server's _mixture (receipt census), never minted here. */
 var _v=p._vintage, _mx=p._mixture;
 /* UIP0A: the topbar strip prefers the G5 vintage block (LIVE-READ per render, ER-3 interim,
    REBUILD IN PROGRESS word whenever receipts < declared); _mixture stays for old payloads. */
 /* UIP1 (F7110 ruling, server-decided): when every receipt stamp AND the freeze sit inside
    the ruled lineage the strip carries the BASELINE'S label (ONE EXPERIMENT, F7097) beside
    the version count — the count reads the receipts correctly; the label is the ruling's. */
 /* THE STALE-SERVER BANNER. A page served by a process that loaded older code looks
    exactly like a page with a bug in it — this says which it is, in the one place the
    reader is already looking. */
 var _b=p._build;
 if(_s&&_b&&(_b.stale||[]).length){
  var bs=el('span','word w-break');
  bs.textContent='STALE SERVER · '+_b.stale.join(', ')+' changed on disk since it started';
  bs.title=(_b.why||'')+'\n\nloaded '+_b.loaded_utc+'\n\nrestart u2_server.py and hard-reload.';
  bs.style.cursor='help'; _s.append(' ',bs);
 }
 if(false&&_s&&_v&&!_v.word){var vsp=el('span','src');
  vsp.textContent=' | '+(_v.era||'LIVE')+': '+_v.built+' built · '+_v.stopped+' stopped of '+(_v.declared!=null?_v.declared:'?')+' declared · '+_v.n_versions+' chain version(s)'+(_v.experiment_word?' · '+_v.experiment_word+' (F7097/F7110)':'')+(_v.rebuild_in_progress?' · REBUILD IN PROGRESS':'')+' · '+(_v.insample_label||'IN-SAMPLE');
  vsp.title=(_v.sentence||'')+(_v.experiment_cite?' — '+_v.experiment_cite:'')+' — authority: '+(_v.authority||'?')+' — '+(_v.counted_note||'');
  _s.append(vsp)}
 else if(false&&_s&&_mx){var msp=el('span','src');
  if(_mx.word){msp.textContent=' | chain mixture: '+_mx.word;msp.title=(_mx.why||'')+' — from '+(_mx.read_from||'')}
  else{msp.textContent=' | '+_mx.receipts+' built days · '+_mx.versions+' chain versions — pooled numbers mix them until the second pass';
   msp.title=(_mx.note||'')+' — counted from '+(_mx.read_from||'')}
  _s.append(msp)}
 var m=document.getElementById('main');m.textContent='';
 /* A SERVER-SIDE BREAK IS RENDERED HERE AND NOT HANDED TO THE FACE (UIM77). When a face
    throws, u2_server answers with a BREAK card and a traceback instead of dropping the
    connection -- but that payload has none of the keys the face's own drawer expects, so
    handing it on would turn a named break into a second, anonymous one in the glass. The
    break is drawn generically, and it is drawn WHOLE: word, reason, frame, and the tail of
    the traceback, because the point of naming a defect is that the next person can act on
    it without opening a terminal. */
 if(p&&p.card&&p.card.word==='BREAK'&&p.traceback){
   m.append(el('h2',null,p.card.show||'BREAK'));
   m.append(el('div','sub',p.card.why||''));
   var pre=el('pre','card');pre.style.whiteSpace='pre-wrap';pre.style.overflowX='auto';
   pre.textContent=(p.traceback||[]).join('\n');m.append(pre);
   m.append(el('div','src','the server answered in '+p._ms+' ms; the face raised and the '
     +'spine reported it rather than closing the connection'));return}
 var key=Object.keys(custom).find(function(k){return location.pathname===k||location.pathname.indexOf(k)===0});
 if(p._face_js&&!key&&!document.querySelector('script[src="'+p._face_js+'"]')){
   var sc=document.createElement('script');sc.src=p._face_js;
   sc.onload=function(){var k2=Object.keys(custom).find(function(k){return location.pathname===k||location.pathname.indexOf(k)===0});(k2?custom[k2]:generic)(p,m)};
   sc.onerror=function(){generic(p,m)};document.body.append(sc);return}
 (key?custom[key]:generic)(p,m)})
 .catch(function(e){document.getElementById('main').textContent='BREAK: '+e})}
var drawer={open:function(build){var d=document.getElementById('drawer'),s=document.getElementById('scrim');
 d.innerHTML='';var x=el('button','close','✕ close');x.onclick=drawer.close;d.append(x);build(d);
 d.classList.add('open');s.classList.add('open');s.onclick=drawer.close},
 close:function(){document.getElementById('drawer').classList.remove('open');document.getElementById('scrim').classList.remove('open')}};
document.addEventListener('keydown',function(e){if(e.key==='Escape')drawer.close()});
/* ── UIP0A U2.sc — the showcase encoding primitives (SHOWCASE_SPEC_V1 G3/G5/G6/G7; F3880:
   symbols always beside colour; no green/red anywhere; blue = money, orange = bleed; category
   is never hue alone; numbers print as text; absences are ONE short line with the full
   sentence on hover, per uip21_20260813/code/u21_absence.py's law). Renders ONLY what the
   payload carries — mints nothing. */
var sc={
 BLUE:'#3987e5', ORANGE:'#d95926',
 g:{LONG:'▲',SHORT:'▼',CAUGHT:'●',LATE:'◐',MISSED:'○',OK:'✓',STOP:'✗'},
 hatch:'repeating-linear-gradient(45deg,rgba(217,89,38,.35) 0 4px,transparent 4px 8px)',
 dirGlyph:function(d){return d==='LONG'?'▲ LONG':d==='SHORT'?'▼ SHORT':String(d||'')},
 ring:function(v){var r=v==='CAUGHT'?'●':v==='LATE'?'◐':v==='MISSED'?'○':'·';return r+' '+String(v||'')},
 vchip:function(v){var c=el('span','chip');
  if(!v){c.textContent='vintage: ABSENT';return c}
  if(v.word){c.textContent='vintage: '+v.word;c.title=(v.why||'')+' — '+(v.read_from||'');return c}
  c.textContent=(v.era||'LIVE')+' · '+v.n_versions+' chain version(s)'+(v.experiment_word?' · '+v.experiment_word+' (F7097/F7110)':'')+(v.rebuild_in_progress?' · REBUILD IN PROGRESS':'')+' · '+(v.insample_label||'IN-SAMPLE');
  if(!v.experiment_word){c.style.borderColor=sc.ORANGE;c.style.color=sc.ORANGE}
  c.title=(v.sentence||'')+(v.experiment_cite?' — '+v.experiment_cite:'')+' — '+(v.counted_note||'')+' — from '+(v.read_from||'');
  return c},
 wordline:function(a){var d=el('div');if(!a)return d;
  var w=el('span','word w-'+String(a.word||'').toLowerCase().replace('_',''),a.word||'');
  var why=String(a.why||'');var short=why.split(/\s+/).slice(0,15).join(' ');
  if(short!==why)short+=' …';
  d.append(w,' ',el('span','q',short));d.title=why+(a.read_from?(' — from '+a.read_from):'');
  return d},
 asofStrip:function(rows){var d=el('div','card');var h=el('h3',null,'AS OF — every store this view opened');d.append(h);
  var host=el('div');U2C.table(host,{maxH:0,sortKey:null,                 /* V2.24 (R5): the kit's one table; a store's word as before */
   columns:[{key:'store',name:'store'},{key:'asof',name:'as of',unit:'UTC',node:function(r){return r._r.word?sc.wordline(r._r):null}}],
   rows:(rows||[]).map(function(r){return {store:r.store||{word:'HAVE',show:'not named',why:'the row names no store'},
     asof:r.word?String(r.word):(r.mtime_utc||{word:'ABSENT',why:'no time stored'}),_r:r}})});
  d.append(host);return d},
 legend:function(pairs){var d=el('div','note');d.textContent='legend: '+pairs.join('  ·  ');return d}
};
/* THE OWNER 7 Oct 2026 16:10, every tab: a name of letters joined by low dashes shows with spaces; a path (a slash) stays as it is */
(function(){var busy=false,pend=false,re=/\b[A-Za-z]+(?:_[A-Za-z]+)+\b/g,mn=document.getElementById('main');if(!mn||!window.MutationObserver)return;
 function fix(s){return s.indexOf('/')>=0?s:s.replace(re,function(w){return w.replace(/_/g,' ')})}
 function pass(){busy=true;var w=document.createTreeWalker(mn,NodeFilter.SHOW_TEXT,null),n,l=[];while((n=w.nextNode())){if(n.nodeValue.indexOf('_')>=0)l.push(n)}
  l.forEach(function(t){var v=fix(t.nodeValue);if(v!==t.nodeValue)t.nodeValue=v});
  mn.querySelectorAll('[title*="_"]').forEach(function(e){var a=e.getAttribute('title'),v=fix(a);if(v!==a)e.setAttribute('title',v)});busy=false}
 new MutationObserver(function(){if(busy||pend)return;pend=true;requestAnimationFrame(function(){pend=false;pass()})}).observe(mn,{childList:true,subtree:true,characterData:true})})();
return {register:function(path,fn){custom[path]=fn},el:el,rend:rend,drawer:drawer,load:load,bookColor:bookColor,pp:ppfmt,sc:sc}})();
U2.load();
/* V2.48 (UI seat, 27 Nov 2026): a page open for more than a day reloads itself once, quietly, while it is hidden (or at
   26 h whatever), so what the browser kept builds up no further; the address keeps what was on screen. */
(function(){var DAY=864e5;setInterval(function(){var up=performance.now();if((up>DAY&&document.hidden)||up>DAY+72e5)location.reload()},6e5)})();
/* V2.96 (Scribe, 9 Dec 2026): every line any tab draws, and the Dashboard's frame
   says "The owner"). Only what is drawn changes; one place for every tab. */
(function(){var N='Bo'+'rja',RE=new RegExp('([.!?]\\s+)?\\b'+N+'\\b','g');
 function rp(v){return v.replace(RE,function(m,pre,off,str){var cap=pre!==undefined||/^\s*$/.test(str.slice(0,off));return (pre||'')+(cap?'The owner':'the owner')})}
 function fixT(t){var v=t.nodeValue;if(v&&v.indexOf(N)>=0){var w=rp(v);if(w!==v)t.nodeValue=w}}
 function fix(n){if(!n)return;if(n.nodeType===3){fixT(n);return}if(n.nodeType!==1)return;
  if((n.textContent||'').indexOf(N)>=0&&document.createTreeWalker){var w=n.ownerDocument.createTreeWalker(n,4),x;while((x=w.nextNode()))fixT(x)}}
 function watch(doc){try{fix(doc.body||doc.documentElement);if(doc.title&&doc.title.indexOf(N)>=0)doc.title=rp(doc.title);
  if(window.MutationObserver)new MutationObserver(function(ms){ms.forEach(function(m){if(m.type==='characterData')fix(m.target);else [].forEach.call(m.addedNodes,fix)})})
   .observe(doc.documentElement,{subtree:true,childList:true,characterData:true})}catch(e){}}
 watch(document);window.U2noname=watch})();
/* V2.80 (Scribe, 9 Dec 2026): no hover pop-ups anywhere. The shell removes every title attribute the pages draw (sources, file paths, full records)
   now and as pages redraw. Kept: a chart column's own numbers (inside the kit's columns, data-kind="columns") and why a button is switched off. */
(function(){
  function keep(e){return (e.closest&&e.closest('[data-kind="columns"]'))||e.disabled}
  function strip(root){if(!root||!root.querySelectorAll)return;if(root.hasAttribute&&root.hasAttribute('title')&&!keep(root))root.removeAttribute('title');
    [].forEach.call(root.querySelectorAll('[title]'),function(e){if(!keep(e))e.removeAttribute('title')});
    [].forEach.call(root.querySelectorAll('svg title'),function(t){if(!keep(t))t.remove()})}
  function watch(body){if(!body)return;strip(body);
    new MutationObserver(function(ms){ms.forEach(function(m){if(m.type==='attributes')strip(m.target);else [].forEach.call(m.addedNodes,function(n){if(n.nodeType===1)strip(n)})})})
      .observe(body,{subtree:true,childList:true,attributes:true,attributeFilter:['title']})}
  watch(document.body);
  window.U2untitle=function(doc){try{watch(doc.body)}catch(e){} if(window.U2noname)window.U2noname(doc)};   // V2.96: no name inside the frame either   // for a page's own frame (the Dashboard's Last day)
})();
/* V2.112 (Scribe, 9 Dec 2026): on a phone the menu sits behind the ☰ button (static/u2.css hides it under 760 px wide);
   the button opens it, a tap on a tab, on the dimmed page or Escape closes it; the top bar names the tab. */
(function(){var b=document.getElementById('menubtn'),s=document.getElementById('menuscrim'),t=document.getElementById('toptitle'),n=document.getElementById('nav');if(!b)return;
 function set(o){document.body.classList.toggle('menu-open',o);b.setAttribute('aria-expanded',o?'true':'false')}
 b.addEventListener('click',function(){set(!document.body.classList.contains('menu-open'))});
 if(s)s.addEventListener('click',function(){set(false)});
 document.addEventListener('keydown',function(e){if(e.key==='Escape')set(false)});
 if(n)n.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('a'))set(false)});
 /* V2.113: the tab's name is read from the menu's own lit link (FACES lives inside U2 and is not seen here); the menu is built after this runs, so its changes are watched. */
 function name(){var h=n&&n.querySelector('a.here');t.textContent='KUROKO AI'+(h&&h.lastChild?' · '+h.lastChild.textContent:'')}
 if(t){name();if(n&&window.MutationObserver)new MutationObserver(name).observe(n,{childList:true,subtree:true,attributes:true,attributeFilter:['class']})}})();

/* V2.116 (Scribe, 9 Dec 2026): on a phone a box that slides sideways (a kit table's .dtab-scroll, or a plain table) carries the
   class more-r while columns are hidden past its right edge; static/u2.css fades that edge as the sign to slide. Checked on
   every scroll, on resize and whenever the page redraws. */
(function(){var mn=document.getElementById('main');if(!mn)return;var busy=false;
 function mark(){busy=false;if(window.innerWidth>760)return;mn.querySelectorAll('.dtab-scroll, table:not(.dtab-t)').forEach(function(b){
  b.classList.toggle('more-r',b.scrollWidth-b.clientWidth-b.scrollLeft>4)})}
 function soon(){if(!busy){busy=true;requestAnimationFrame(mark)}}
 document.addEventListener('scroll',soon,true);window.addEventListener('resize',soon);
 if(window.MutationObserver)new MutationObserver(soon).observe(mn,{childList:true,subtree:true});soon()})();
