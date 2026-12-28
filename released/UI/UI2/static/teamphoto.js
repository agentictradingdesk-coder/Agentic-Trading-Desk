/* static/teamphoto.js -- THE TEAM PHOTO (UI2 V2.78, Scribe, 9 Dec 2026; "The animation should be in the Kanban, not in the
   project tab and the project tab should maybe have more of an animated team photo?"). An illustration, not a chart: the crew members
   (from /api/project/ members, in their order) as robots posing for a group photo, each with the tool of its job, a name plate under it.
   Animated by CSS only: blinking eyes, a gentle sway, a wave (the camera's flash removed in V2.90). No value is drawn from data but the names. PAPER F258. */
var U2P = window.U2P = (function () {
  var PROP = { maestro: 'baton', sleuth: 'glass', baker: 'hat', tidy: 'broom', scribe: 'quill', archie: 'book', labowner: 'wrench' };
  var ACC = { maestro: '#e0a63c', sleuth: '#7fb3ff', baker: '#f2c27a', tidy: '#6fd3a8', scribe: '#c59bff', archie: '#ff9f80', labowner: '#5fd0e0' };
  var CSS = '.tp-svg{width:100%;height:auto;display:block;border-radius:14px}'
    + '.tp-eye{animation:tpBlink 5s infinite;transform-box:fill-box;transform-origin:center} .tp-bot:nth-child(2n) .tp-eye{animation-delay:1.7s} .tp-bot:nth-child(3n) .tp-eye{animation-delay:3.1s}'
    + '@keyframes tpBlink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}'
    + '.tp-sway{animation:tpSway 6s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%} .tp-bot:nth-child(2n) .tp-sway{animation-delay:-2s} .tp-bot:nth-child(3n) .tp-sway{animation-delay:-4s}'
    + '@keyframes tpSway{0%,100%{transform:rotate(-1.5deg)}50%{transform:rotate(1.5deg)}}'
    + '.tp-wave{animation:tpWave 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:0% 100%} @keyframes tpWave{0%,100%{transform:rotate(-10deg)}50%{transform:rotate(18deg)}}'
    + '.tp-flash{animation:tpFlash 9s infinite;opacity:0} @keyframes tpFlash{0%,88%,100%{opacity:0}89%{opacity:.85}93%{opacity:0}}'
    + '.tp-name{font:600 12px ui-sans-serif,system-ui,sans-serif;fill:#e9ecef} .tp-role{font:500 9.5px ui-sans-serif,system-ui,sans-serif;fill:#aab2bd} .tp-title{font:600 15px ui-sans-serif,system-ui,sans-serif;fill:#e9ecef;letter-spacing:2px}';
  function prop(k, acc) {
    switch (PROP[k]) {
      case 'baton': return '<g class="tp-wave"><path d="M18 -38 L34 -64" stroke="#c9ced2" stroke-width="6" stroke-linecap="round"/><path d="M34 -64 L46 -86" stroke="#f2efe6" stroke-width="2.5"/></g>';
      case 'glass': return '<path d="M18 -38 L28 -50" stroke="#c9ced2" stroke-width="6" stroke-linecap="round"/><circle cx="34" cy="-58" r="9" fill="#0d1b2e" fill-opacity=".5" stroke="' + acc + '" stroke-width="3"/>';
      case 'hat': return '<path d="M-14 -78 h28 v-6 a8 8 0 0 0 -4 -14 a9 9 0 0 0 -16 -2 a8 8 0 0 0 -8 16 z" fill="#f7f4ec" stroke="#d8d2c4"/>';
      case 'broom': return '<path d="M18 -36 L30 -6" stroke="#8a6a44" stroke-width="3"/><path d="M26 -10 L38 -10 L42 6 L22 6 z" fill="' + acc + '"/>';
      case 'quill': return '<g class="tp-wave"><path d="M18 -38 L30 -58" stroke="#c9ced2" stroke-width="6" stroke-linecap="round"/><path d="M30 -58 q10 -18 4 -30 q-10 10 -6 30" fill="' + acc + '"/></g>';
      case 'book': return '<rect x="10" y="-40" width="22" height="16" rx="2" fill="' + acc + '"/><path d="M21 -40 v16" stroke="#7a3f2e" stroke-width="1.5"/>';
      case 'wrench': return '<path d="M18 -38 L30 -54" stroke="#c9ced2" stroke-width="6" stroke-linecap="round"/><path d="M30 -54 l6 -10 a6 6 0 1 0 -6 -2 z" fill="#9aa3ad"/>';
    }
    return '';
  }
  function bot(m, x, y, s, bare) {
    var k = m.key, acc = ACC[k] || '#9fd0ff';
    return '<g class="tp-bot" transform="translate(' + x + ' ' + y + ') scale(' + s + ')"><g class="tp-sway">'
      + '<ellipse cx="0" cy="2" rx="22" ry="5" fill="#000" fill-opacity=".25"/>'
      + '<rect x="-9" y="-14" width="7" height="16" rx="3" fill="#7d858e"/><rect x="2" y="-14" width="7" height="16" rx="3" fill="#7d858e"/>'
      + '<rect x="-16" y="-46" width="32" height="34" rx="9" fill="#d5dade"/><rect x="-9" y="-38" width="18" height="10" rx="3" fill="' + acc + '" fill-opacity=".85"/>'
      + '<path d="M-14 -38 L-24 -20" stroke="#c9ced2" stroke-width="6" stroke-linecap="round"/>'
      + '<rect x="-2" y="-52" width="4" height="7" fill="#5b6066"/><rect x="-14" y="-76" width="28" height="25" rx="10" fill="#e3e7ea"/>'
      + '<rect x="-10" y="-70" width="20" height="11" rx="5" fill="#1b2026"/><rect x="-7" y="-66" width="4" height="3" rx="1.5" class="tp-eye" fill="' + acc + '"/><rect x="3" y="-66" width="4" height="3" rx="1.5" class="tp-eye" fill="' + acc + '"/>'
      + '<path d="M-4 -56 q4 3 8 0" stroke="#5b6066" stroke-width="1.5" fill="none"/>'
      + prop(k, acc) + '</g>'
      + (bare ? '</g>' : '')   // V2.104: a portrait draws the robot alone, no name plate
      + (bare ? '' : '<rect x="-38" y="10" width="76" height="30" rx="5" fill="#0b1220" fill-opacity=".8" stroke="' + acc + '" stroke-opacity=".6"/>'
      + '<text x="0" y="24" text-anchor="middle" class="tp-name">' + esc(m.name) + '</text>'
      + '<text x="0" y="35" text-anchor="middle" class="tp-role">' + esc(ROLE1[k] || '')   /* V2.106 no 'works with you' (the owner 12:23:20Z) */ + '</text></g>');
  }
  var ROLE1 = { baker: 'the daily build', tidy: 'disks and order', scribe: 'screens and live', archie: 'the lessons', labowner: 'the test lab', sleuth: 'the research', maestro: 'goals and flow' };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function places(n) {                                                 // back row then front row, the front one lower and larger
    var back = Math.ceil(n / 2), front = n - back, out = [];
    for (var i = 0; i < back; i++) out.push({ x: 480 + (i - (back - 1) / 2) * 200, y: 140, s: 1.15 });   // on the riser (V2.90: shorter photo)
    for (var j = 0; j < front; j++) out.push({ x: 480 + (j - (front - 1) / 2) * 200, y: 268, s: 1.2 });   // between the back row's places
    return out;
  }
  function svg(members) {
    var ms = members || [], P = places(ms.length);
    var s = '<svg class="tp-svg" viewBox="0 0 960 320" role="img" aria-label="The crew, a team photo"><defs>'
      + '<radialGradient id="tpBg" cx="50%" cy="40%" r="70%"><stop offset="0" stop-color="#2a3550"/><stop offset="1" stop-color="#0e1424"/></radialGradient></defs>'
      + '<rect width="960" height="320" fill="url(#tpBg)"/><rect y="232" width="960" height="88" fill="#141b2c"/>'
      + '<rect x="120" y="138" width="720" height="10" rx="4" fill="#26324d"/><ellipse cx="480" cy="234" rx="440" ry="12" fill="#1d2740"/>'
      + '<text x="480" y="32" text-anchor="middle" class="tp-title">THE CREW</text>';
    // the back row first, so the front row stands in front of it
    ms.forEach(function (m, i) { s += bot(m, P[i].x, P[i].y, P[i].s); });
    s += '</svg>';                                                   // V2.90: no camera flash
    return s;
  }
  // V2.104: one robot
  // large, under a spotlight in its own colour
  function portrait(box, m) {
    if (!document.getElementById('tp-css')) { var c = document.createElement('style'); c.id = 'tp-css'; c.textContent = CSS; document.head.append(c); }
    var acc = ACC[m.key] || '#9fd0ff', id = 'tpS' + String(m.key).replace(/\W/g, '');
    box.innerHTML = '<svg class="tp-svg" viewBox="0 0 260 320" role="img" aria-label="' + esc(m.name) + '"><defs>'
      + '<radialGradient id="' + id + '" cx="50%" cy="38%" r="65%"><stop offset="0" stop-color="' + acc + '" stop-opacity=".32"/><stop offset=".55" stop-color="#1a2338"/><stop offset="1" stop-color="#0e1424"/></radialGradient></defs>'
      + '<rect width="260" height="320" fill="url(#' + id + ')"/><rect y="262" width="260" height="58" fill="#141b2c"/><ellipse cx="130" cy="264" rx="96" ry="10" fill="' + acc + '" fill-opacity=".18"/>'
      + bot(m, 130, 262, 2.55, true) + '</svg>';
  }
  function draw(box, members) {
    if (!document.getElementById('tp-css')) { var c = document.createElement('style'); c.id = 'tp-css'; c.textContent = CSS; document.head.append(c); }
    box.innerHTML = svg(members);
  }
  return { draw: draw, svg: svg, places: places, PROP: PROP, portrait: portrait };
})();
