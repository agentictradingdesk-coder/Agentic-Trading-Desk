/* static/crewfloor.js -- THE CREW'S TRADING FLOOR (UI2 V2.58, Scribe, 8 Dec 2026).
   The bakery's way (AI_Bakery site/index.html: one SVG scene, robots with a white shell and a dark visor, driven by the day's real records),
   on the crew feed: one desk per agent that has a task open or wrote in the last 30 minutes; each robot wears a trader's hat with a card in
   the band; a working robot types and its screen draws, a waiting one leans back, one that needs the owner raises its hand, a stuck one's screen
   blinks; each new message flies as a paper from the sender's desk to the reader's; the ticker runs the newest messages.
   An illustration, not a chart: KIT_CENSUS_V3.tsv carries its own row (svg counted). Nothing here is computed but who sits where and which
   pose a state word gives. U2F: pure models (verify/crew_v1), then the drawing. */
var U2F = window.U2F = (function () {
  var NS = 'http://www.w3.org/2000/svg', W = 1200, H = 300, FLOOR = 262, MAX = 8, RECENT_MS = 30 * 60000;
  var POSE = { working: 'type', blocked: 'stuck', 'case': 'stuck', waiting: 'idle', 'needs you': 'hand' };
  var RANK = { hand: 0, stuck: 1, type: 2, idle: 3, chat: 4 };
  function name(a) { var s = String(a == null ? '' : a); return s ? s.charAt(0).toUpperCase() + s.slice(1) : '?'; }
  function key(a) { return String(a == null ? '' : a).toLowerCase().replace(/\s+/g, ''); }
  function desks(p, nowMs) {
    /* who sits on the floor: every agent with an open task (its strongest pose), then the agents who wrote or were written to in the last
       30 min; never the owner (he is the one watching); at most 8, by pose then name */
    var by = {};
    (p.open || []).forEach(function (t) {
      var pose = POSE[t.state] || 'type', who = t.state === 'needs you' ? t.from : t.agent, k = key(who);
      if (!k || k === 'owner' || k === 'you') return;
      if (!by[k] || RANK[pose] < RANK[by[k].pose]) by[k] = { key: k, name: name(who), pose: pose, task: t.what || '' };
    });
    (p.messages || []).forEach(function (m) {
      var t = Date.parse(m.time); if (isNaN(t) || nowMs - t > RECENT_MS) return;
      [m.from, m.to].forEach(function (w) { var k = key(w); if (k && k !== 'owner' && k !== 'you' && !by[k]) by[k] = { key: k, name: name(w), pose: 'chat', task: 'wrote ' + (m.subject || '') }; });
    });
    return Object.keys(by).map(function (k) { return by[k]; })
      .sort(function (a, b) { return RANK[a.pose] - RANK[b.pose] || (a.name < b.name ? -1 : 1); }).slice(0, MAX);
  }
  function flights(p, seen, seated) {
    /* the messages not flown yet, oldest first; a desk that is not on the floor sends or takes the paper at the edge */
    var at = {}; seated.forEach(function (d, i) { at[d.key] = i; });
    return (p.messages || []).filter(function (m) { return m.id && !seen[m.id]; }).slice(0, 12).reverse()
      .map(function (m) { return { id: m.id, from: at[key(m.from)], to: at[key(m.to)], text: name(m.from) + ' → ' + name(m.to) + ': ' + (m.subject || '') }; });
  }
  function tickerText(p) { return (p.messages || []).slice(0, 14).map(function (m) { return '▲ ' + name(m.from) + ' → ' + name(m.to) + '  ' + (m.subject || ''); }).join('     '); }
  function deskX(i, n) { var span = Math.min(150, (W - 60) / Math.max(1, n)); return Math.round(W / 2 - span * (n - 1) / 2 - 55 + i * span); }

  // ---------- drawing ----------
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function seedOf(s) { var h = 7; for (var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 9973; return h; }
  function chartPts(s) { var h = seedOf(s), y = 14, out = []; for (var i = 0; i <= 12; i++) { h = (h * 73 + 41) % 997; y = Math.max(3, Math.min(23, y + (h % 9) - 4.2)); out.push((2 + i * 3.1).toFixed(1) + ',' + y.toFixed(1)); } return out.join(' '); }
  var DEFS = '<defs>' +
    '<linearGradient id="kfSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070b14"/><stop offset=".75" stop-color="#101a2c"/><stop offset="1" stop-color="#162238"/></linearGradient>' +
    '<linearGradient id="kfBot" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f4f6f8"/><stop offset="1" stop-color="#b9c0c7"/></linearGradient>' +
    '<linearGradient id="kfFloor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b2433"/><stop offset="1" stop-color="#0c111a"/></linearGradient>' +
    '<pattern id="kfWin" width="9" height="11" patternUnits="userSpaceOnUse"><rect x="2" y="2" width="4" height="5" fill="#3987e5" opacity=".35"/></pattern>' +
    '<pattern id="kfWin2" width="13" height="9" patternUnits="userSpaceOnUse"><rect x="3" y="2" width="6" height="3" fill="#e0a63c" opacity=".28"/></pattern>' +
    '</defs>';
  function city() {
    var s = '<rect width="' + W + '" height="' + H + '" fill="url(#kfSky)"/>', x = 0, h = 11;
    while (x < W) { h = (h * 53 + 17) % 101; var w = 40 + h % 50, ht = 70 + (h * 7) % 120; s += '<rect x="' + x + '" y="' + (FLOOR - 40 - ht) + '" width="' + w + '" height="' + (ht + 40) + '" fill="#0d1422"/><rect x="' + x + '" y="' + (FLOOR - 40 - ht) + '" width="' + w + '" height="' + (ht + 40) + '" fill="url(#' + (h % 3 ? 'kfWin' : 'kfWin2') + ')"/>'; x += w + 6; }
    s += '<g class="kf-holo"><rect x="470" y="34" width="260" height="78" rx="6" fill="#0a1628" stroke="#3987e5" stroke-opacity=".6"/>' +
      '<text x="600" y="54" text-anchor="middle" class="kf-holo-t">CREW EXCHANGE · WALL ST</text>' +
      '<polyline class="kf-holo-line" points="482,98 510,90 534,94 560,78 586,84 610,66 636,72 662,58 690,62 718,48" fill="none" stroke="#3987e5" stroke-width="2"/></g>';
    s += '<rect x="0" y="' + FLOOR + '" width="' + W + '" height="' + (H - FLOOR) + '" fill="url(#kfFloor)"/><rect x="0" y="' + FLOOR + '" width="' + W + '" height="1.5" fill="#3987e5" opacity=".5"/>';
    s += '<rect x="0" y="0" width="' + W + '" height="20" fill="#05080f"/><text class="kf-tick" y="14"></text>';
    return s;
  }
  function robot(d) {
    var acc = d.pose === 'hand' ? '#e0a63c' : d.pose === 'stuck' ? '#ec835a' : d.pose === 'idle' ? '#79828e' : '#3987e5';
    var lean = d.pose === 'idle' ? -10 : 0;
    var arm = d.pose === 'hand'
      ? '<g class="kf-wave"><path d="M2 -40 L10 -72" stroke="#c9ced2" stroke-width="6" stroke-linecap="round"/><circle cx="10" cy="-74" r="3.5" fill="#5b6066"/></g>'
      : '<g class="' + (d.pose === 'type' || d.pose === 'chat' ? 'kf-type' : '') + '"><path d="M2 -40 L18 -28 L30 -27" fill="none" stroke="#c9ced2" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="31" cy="-27" r="3" fill="#5b6066"/></g>';
    return '<g class="kf-bot kf-' + d.pose + '"><g transform="rotate(' + lean + ' 0 -4)">' +
      // chair
      '<rect x="-16" y="-4" width="30" height="5" rx="2" fill="#2a3242"/><rect x="-14" y="-34" width="5" height="32" rx="2" fill="#2a3242"/>' +
      // legs, sitting: thigh forward, shin down
      '<path d="M-2 -6 L22 -6 L22 16" fill="none" stroke="#8d9398" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/><rect x="20" y="14" width="12" height="5" rx="2" fill="#3b3f44"/>' +
      // body
      '<path d="M-11 -4 Q-13 -46 0 -48 Q12 -46 10 -4 Z" fill="url(#kfBot)"/><rect x="-4" y="-38" width="10" height="7" rx="2" fill="' + acc + '" opacity=".85"/>' +
      arm +
      // head with visor, hat with the card in its band
      '<g class="kf-head"><rect x="-2" y="-55" width="5" height="7" fill="#5b6066"/><rect x="-11" y="-74" width="23" height="20" rx="8" fill="url(#kfBot)"/>' +
      '<rect x="2" y="-69" width="11" height="9" rx="4" fill="#1b2026"/><rect x="4" y="-66" width="8" height="2" rx="1" class="kf-eye" fill="' + acc + '"/>' +
      '<path d="M-18 -73 Q0 -79 20 -73 Q0 -69 -18 -73 Z" fill="#6b5a48"/><path d="M-10 -74 L-9 -87 Q1 -91 11 -87 L12 -74 Z" fill="#7d6a55"/><path d="M-6 -87 Q1 -84 8 -87" fill="none" stroke="#5a4b3c" stroke-width="1.6"/>' +
      '<rect x="-10" y="-79" width="22" height="4" fill="#1c1611"/>' +
      '<g transform="rotate(-14 -6 -80)"><rect x="-10" y="-85" width="10" height="8" fill="#f2efe6"/><text x="-5" y="-79.4" text-anchor="middle" class="kf-card">PRESS</text></g></g>' +
      '</g></g>';
  }
  function desk(d, i, n) {
    var x = deskX(i, n), st = d.pose === 'stuck' ? ' kf-blink' : d.pose === 'idle' ? ' kf-dim' : '';
    var line = d.pose === 'hand' ? '#e0a63c' : d.pose === 'stuck' ? '#ec835a' : '#3987e5';
    return '<g class="kf-desk" transform="translate(' + x + ' ' + (FLOOR - 28) + ') scale(1.4)">' + robot(d) +
      '<rect x="24" y="-31" width="76" height="5" rx="1.5" fill="#3a4454"/><rect x="30" y="-26" width="4" height="46" fill="#232b38"/><rect x="90" y="-26" width="4" height="46" fill="#232b38"/>' +
      '<rect x="64" y="-40" width="4" height="9" fill="#232b38"/><g class="kf-screen' + st + '"><rect x="44" y="-70" width="46" height="31" rx="3" fill="#081120" stroke="' + line + '" stroke-opacity=".7"/>' +
      '<polyline transform="translate(46 -67)" class="kf-chart" points="' + chartPts(d.key) + '" fill="none" stroke="' + line + '" stroke-width="1.6"/></g>' +
      (d.pose === 'hand' ? '<g class="kf-bubble"><circle cx="16" cy="-96" r="9" fill="#e0a63c"/><text x="16" y="-92" text-anchor="middle" class="kf-bang">!</text></g>' : '') +
      '<text x="42" y="38" text-anchor="middle" class="kf-name">' + esc(d.name) + '</text><title>' + esc(d.name + ': ' + d.task) + '</title></g>';
  }

  // ---------- the live part ----------
  var S = { svg: null, seated: [], seen: {}, sig: '', busy: false, q: [] };
  function el(tag, attrs) { var e = document.createElementNS(NS, tag); for (var k in attrs) e.setAttribute(k, attrs[k]); return e; }
  function mount(host) {
    if (S.svg && S.svg.parentNode === host) return S.svg;
    S.svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, 'class': 'kf-floor', role: 'img', 'aria-label': 'The crew as robots at their desks on a trading floor' });
    host.append(S.svg); return S.svg;
  }
  function update(host, p) {
    var svg = mount(host), seated = desks(p, Date.now()), sig = seated.map(function (d) { return d.key + ':' + d.pose; }).join('|');
    if (sig !== S.sig || !svg.firstChild) {
      svg.innerHTML = DEFS + city() + '<g class="kf-desks">' + seated.map(function (d, i) { return desk(d, i, seated.length); }).join('') + '</g><g class="kf-air"></g>';
      S.sig = sig; S.seated = seated;
    }
    var t = svg.querySelector('.kf-tick'), txt = tickerText(p);
    if (t && t.getAttribute('data-txt') !== txt) {                // the ticker: one pass from the right edge to past the left, then again
      t.setAttribute('data-txt', txt); t.textContent = txt;
      var len = Math.round(txt.length * 6.7), a = el('animateTransform', { attributeName: 'transform', type: 'translate', from: W + ' 0', to: (-len) + ' 0', dur: Math.max(30, Math.round((W + len) / 45)) + 's', repeatCount: 'indefinite' });
      t.append(a);
    }
    var first = !Object.keys(S.seen).length;
    flights(p, S.seen, S.seated).forEach(function (f, i, all) { S.seen[f.id] = 1; if (!first || i >= all.length - 4) S.q.push(f); });   // first visit: the last 4 fly
    (p.messages || []).forEach(function (m) { if (m.id) S.seen[m.id] = 1; });
    fly();
  }
  function fly() {
    if (S.busy || !S.q.length || !S.svg) return;
    var f = S.q.shift(), n = S.seated.length, air = S.svg.querySelector('.kf-air');
    if (!air) return;
    S.busy = true;
    var x0 = f.from == null ? -30 : deskX(f.from, n) + 90, x1 = f.to == null ? W + 30 : deskX(f.to, n) + 90, y = FLOOR - 140, top = 40 + Math.random() * 20;
    var g = el('g', { 'class': 'kf-paper' }); g.innerHTML = '<rect x="-9" y="-6" width="18" height="12" rx="1.5" fill="#f2efe6"/><path d="M-9 -6 L0 1 L9 -6" fill="none" stroke="#8d9398" stroke-width="1.2"/><title>' + esc(f.text) + '</title>';
    var lab = el('text', { 'class': 'kf-fly-t', 'text-anchor': 'middle' }); lab.textContent = f.text.length > 60 ? f.text.slice(0, 58) + '…' : f.text;
    air.append(g, lab);
    var t0 = null, dur = 1900;
    function step(ts) {
      if (t0 == null) t0 = ts; var u = Math.min(1, (ts - t0) / dur), e = u < .5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
      var x = x0 + (x1 - x0) * e, yy = y - Math.sin(Math.PI * e) * (y - top);
      g.setAttribute('transform', 'translate(' + x.toFixed(1) + ' ' + yy.toFixed(1) + ') rotate(' + ((x1 > x0 ? 1 : -1) * 12 * Math.cos(Math.PI * e)).toFixed(1) + ')');
      lab.setAttribute('x', x.toFixed(1)); lab.setAttribute('y', (yy - 12).toFixed(1)); lab.setAttribute('opacity', (u < .15 ? u / .15 : u > .85 ? (1 - u) / .15 : 1).toFixed(2));
      if (u < 1 && S.svg && S.svg.isConnected !== false) requestAnimationFrame(step);
      else { g.remove(); lab.remove(); S.busy = false; setTimeout(fly, 350); }
    }
    requestAnimationFrame(step);
  }
  return { desks: desks, flights: flights, tickerText: tickerText, deskX: deskX, update: update, MAX: MAX };
})();
