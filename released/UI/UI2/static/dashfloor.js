/* static/dashfloor.js -- THE MARKET SKY over the Dashboard's Last hour (UI2 V2.73, Scribe, 8 Dec 2026).
   The Crew floor's way (static/crewfloor.js: one SVG scene, white-shell robots with a dark visor, driven by real records), on the last hour:
   a night harbour city; your five coins float as balloons, high when the coin rose in the hour, low when it fell (blue up, orange down, an
   amber ring when the hour was unusual for it); longs liquidated fall from a balloon as orange embers, shorts liquidated rise as blue sparks
   (more sparks for more dollars); an astronomer robot on the observatory roof follows them with its telescope; a blimp crosses with the
   hour's top headline; the ticker runs every coin's hour.
   An illustration, not a chart: KIT_CENSUS_V3.tsv carries its own row (svg counted). Nothing here is computed but where a balloon floats and
   how many sparks a dollar amount gives. U2S: pure models (verify/dash_floor_v1), then the drawing. */
var U2S = window.U2S = (function () {
  var NS = 'http://www.w3.org/2000/svg', W = 1200, H = 300, MID = 140, SPAN = 64, CAP = 1.5;
  var BLUE = '#3987e5', ORANGE = '#ec835a', AMBER = '#e0a63c';
  function num(v) { return typeof v === 'number' && isFinite(v); }
  function pct(v) { if (!num(v)) return '—'; var s = Math.abs(v).toFixed(2); return (Number(s) === 0 ? '' : v > 0 ? '+' : '−') + s + '%'; }
  function sparks(usd) {
    /* how many sparks a liquidation amount shows: none under $10k, then 2 for each tenfold ($10k 1-2, $100k 3-4, $1M 5-6), at most 8 */
    if (!num(usd) || usd < 1e4) return 0;
    return Math.max(1, Math.min(8, Math.round(2 * Math.log(usd / 1e4) / Math.LN10 + 1)));
  }
  function balloons(L) {
    /* one balloon per focus coin the hour holds, in the focus order: its height from the hour's move (capped at +-1.5%), its colour from the
       sign, its ring from the reader's unusual mark, its sparks from the liquidation dollars */
    var C = (L && L.coins) || {}, list = ((L && L.focus) || []).filter(function (c) { return C[c]; }), n = list.length;
    return list.map(function (c, i) {
      var r = C[c], mv = (r.move || {}).value, m = num(mv) ? Math.max(-CAP, Math.min(CAP, mv)) : 0;
      return { coin: c, move: num(mv) ? mv : null, text: c + ' ' + pct(mv), x: n === 1 ? 480 : Math.round(150 + i * 720 / (n - 1)),
               y: Math.round(MID - m / CAP * SPAN), dir: !num(mv) || mv === 0 ? 'flat' : mv > 0 ? 'up' : 'down',
               unusual: !!((r.move || {}).unusual || (r.liq_long || {}).unusual || (r.liq_short || {}).unusual),
               embers: sparks((r.liq_long || {}).usd), rises: sparks((r.liq_short || {}).usd) };
    });
  }
  function headline(L) {
    /* the blimp's banner: the newest P1 story, else the newest P2, else BTC's hour */
    var rows = ((L && L.news) || {}).rows || [], p1 = rows.filter(function (r) { return r.level === 'P1'; }), p2 = rows.filter(function (r) { return r.level === 'P2'; });
    var best = (p1.length ? p1 : p2).slice().sort(function (a, b) { return (b.known_at_utc || 0) - (a.known_at_utc || 0); })[0];
    if (best && best.title) return (best.title.length > 64 ? best.title.slice(0, 62) + '…' : best.title);
    var b = (((L && L.coins) || {}).BTC || {}).move || {};
    return 'BTC ' + pct(b.value) + ' in the last hour';
  }
  function tickerText(L) {
    var C = (L && L.coins) || {};
    return Object.keys(C).filter(function (c) { return num((C[c].move || {}).value); })
      .sort(function (a, b) { return Math.abs(C[b].move.value) - Math.abs(C[a].move.value); }).slice(0, 24)
      .map(function (c) { var v = C[c].move.value; return (v >= 0 ? '▲ ' : '▼ ') + c + ' ' + pct(v); }).join('     ');
  }

  // ---------- drawing ----------
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var STYLE = '<style>.ds-t{font:600 11px Inter,system-ui,sans-serif;fill:#e7e9ec}.ds-s{font:500 9px Inter,system-ui,sans-serif;fill:#8b929c}' +
    '.ds-tick{font:500 11px ui-monospace,Menlo,monospace;fill:#8b929c}.ds-ban{font:600 10.5px Inter,system-ui,sans-serif;fill:#0b0d10}' +
    '.ds-star{animation:dsTw 3.2s ease-in-out infinite}@keyframes dsTw{0%,100%{opacity:.25}50%{opacity:.9}}' +
    '.ds-eye{animation:dsEye 4s ease-in-out infinite}@keyframes dsEye{0%,90%,100%{opacity:1}94%{opacity:.15}}' +
    '.ds-win{animation:dsWin 6s steps(1) infinite}@keyframes dsWin{0%{opacity:.35}50%{opacity:.6}}' +
    '@media (prefers-reduced-motion: reduce){.ds-star,.ds-eye,.ds-win{animation:none}}</style>';
  var DEFS = '<defs>' +
    '<linearGradient id="dsSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05080f"/><stop offset=".7" stop-color="#0d1626"/><stop offset="1" stop-color="#132036"/></linearGradient>' +
    '<linearGradient id="dsSea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f1a2c"/><stop offset="1" stop-color="#070b13"/></linearGradient>' +
    '<linearGradient id="dsBot" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f4f6f8"/><stop offset="1" stop-color="#b9c0c7"/></linearGradient>' +
    '<radialGradient id="dsUp" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#9cc4ff"/><stop offset="1" stop-color="' + BLUE + '"/></radialGradient>' +
    '<radialGradient id="dsDown" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#ffc2a6"/><stop offset="1" stop-color="' + ORANGE + '"/></radialGradient>' +
    '<radialGradient id="dsFlat" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#c9ced2"/><stop offset="1" stop-color="#79828e"/></radialGradient>' +
    '<radialGradient id="dsMoon" cx=".4" cy=".4" r=".6"><stop offset="0" stop-color="#f2efe6"/><stop offset="1" stop-color="#cfc9b8"/></radialGradient>' +
    '</defs>';
  function sky() {
    var s = '<rect width="' + W + '" height="' + H + '" fill="url(#dsSky)"/>', h = 5;
    for (var i = 0; i < 70; i++) { h = (h * 61 + 29) % 1013; s += '<circle class="ds-star" cx="' + (h * 7 % W) + '" cy="' + (24 + h % 150) + '" r="' + (h % 3 ? .9 : 1.4) + '" fill="#e7e9ec" style="animation-delay:' + (h % 30) / 10 + 's"/>'; }
    s += '<circle cx="1110" cy="58" r="22" fill="url(#dsMoon)" opacity=".9"/><circle cx="1102" cy="52" r="4" fill="#bdb6a3" opacity=".5"/><circle cx="1118" cy="66" r="3" fill="#bdb6a3" opacity=".4"/>';
    var x = 0; h = 17;
    while (x < W) {                                                 // the skyline, then its reflection in the harbour
      h = (h * 53 + 11) % 97; var w = 34 + h % 46, ht = 40 + (h * 5) % 70;
      s += '<rect x="' + x + '" y="' + (236 - ht) + '" width="' + w + '" height="' + ht + '" fill="#14203a"/>';
      for (var k = 0; k < 3; k++) s += '<rect class="ds-win" x="' + (x + 6 + k * 10) + '" y="' + (244 - ht + (h % 4) * 6) + '" width="4" height="5" fill="' + (k === 1 ? AMBER : BLUE) + '" opacity=".4" style="animation-delay:' + ((h + k) % 6) + 's"/>';
      x += w + 3;
    }
    s += '<rect x="0" y="236" width="' + W + '" height="' + (H - 236) + '" fill="url(#dsSea)"/><rect x="0" y="236" width="' + W + '" height="1.2" fill="' + BLUE + '" opacity=".45"/>';
    for (var j = 0; j < 9; j++) s += '<rect x="' + (40 + j * 128) + '" y="' + (250 + (j % 3) * 12) + '" width="' + (30 + j % 4 * 9) + '" height="1.4" rx=".7" fill="' + BLUE + '" opacity=".22"><animate attributeName="opacity" values=".1;.35;.1" dur="' + (3 + j % 3) + 's" repeatCount="indefinite"/></rect>';
    s += '<rect x="0" y="0" width="' + W + '" height="20" fill="#05080f"/><text class="ds-tick" y="14"></text>';
    return s;
  }
  function balloon(b, i) {
    var fill = b.dir === 'up' ? 'dsUp' : b.dir === 'down' ? 'dsDown' : 'dsFlat', dur = (4.6 + (i % 3) * 0.9).toFixed(1), out = '';
    out += '<g transform="translate(' + b.x + ' ' + b.y + ')"><g><animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="' + dur + 's" begin="-' + (i * 0.7).toFixed(1) + 's" repeatCount="indefinite"/>';
    if (b.unusual) out += '<circle cx="0" cy="-22" r="34" fill="none" stroke="' + AMBER + '" stroke-width="1.6" stroke-dasharray="4 5"><animateTransform attributeName="transform" type="rotate" from="0 0 -22" to="360 0 -22" dur="18s" repeatCount="indefinite"/></circle>';
    out += '<path d="M0 -50 C 26 -50 30 -18 8 6 L -8 6 C -30 -18 -26 -50 0 -50 Z" fill="url(#' + fill + ')"/>' +
      '<path d="M0 -50 C 9 -40 10 -14 3 6 M0 -50 C -9 -40 -10 -14 -3 6" fill="none" stroke="#0b0d10" stroke-opacity=".18" stroke-width="1.2"/>' +
      '<path d="M-7 6 L-6 18 M7 6 L6 18" stroke="#8d9398" stroke-width="1"/><rect x="-7" y="18" width="14" height="9" rx="2" fill="#6b5a48"/>' +
      '<text x="0" y="42" text-anchor="middle" class="ds-t">' + esc(b.coin) + '</text><text x="0" y="54" text-anchor="middle" class="ds-s">' + esc(b.text.slice(b.coin.length + 1)) + '</text>';
    for (var e = 0; e < b.embers; e++) {                              // longs forced out: embers fall from the basket
      var dx = ((e * 37) % 21) - 10, d = (2.2 + (e % 4) * 0.5).toFixed(1);
      out += '<circle cx="' + dx + '" cy="28" r="1.8" fill="' + ORANGE + '"><animate attributeName="cy" values="28;92" dur="' + d + 's" begin="-' + (e * 0.37).toFixed(2) + 's" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="' + d + 's" begin="-' + (e * 0.37).toFixed(2) + 's" repeatCount="indefinite"/></circle>';
    }
    for (var u = 0; u < b.rises; u++) {                               // shorts forced out: sparks rise over the top
      var ux = ((u * 29) % 25) - 12, ud = (2.4 + (u % 3) * 0.6).toFixed(1);
      out += '<circle cx="' + ux + '" cy="-52" r="1.6" fill="#9cc4ff"><animate attributeName="cy" values="-52;-110" dur="' + ud + 's" begin="-' + (u * 0.41).toFixed(2) + 's" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="' + ud + 's" begin="-' + (u * 0.41).toFixed(2) + 's" repeatCount="indefinite"/></circle>';
    }
    out += '<title>' + esc(b.text + (b.unusual ? ' · unusual for this coin' : '') + (b.embers ? ' · longs liquidated' : '') + (b.rises ? ' · shorts liquidated' : '')) + '</title></g></g>';
    return out;
  }
  function observatory(bs) {
    /* the astronomer: a white-shell robot on the roof, facing the balloons (drawn mirrored), its telescope sweeping from balloon to balloon */
    var tx = 959, ty = 136, angs = bs.length ? bs.map(function (b) { return (Math.atan2(b.y - 22 - ty, b.x - tx) * 180 / Math.PI).toFixed(1); }) : ['-160'];
    var vals = angs.concat([angs[0]]).join(';'), dur = Math.max(8, angs.length * 3.5);
    return '<g><rect x="940" y="200" width="180" height="36" fill="#14203a"/><rect x="940" y="198" width="180" height="3" fill="' + BLUE + '" opacity=".4"/>' +
      '<path d="M1050 200 Q1085 150 1120 200 Z" fill="#1b2433" stroke="' + BLUE + '" stroke-opacity=".35"/><rect x="1080" y="168" width="7" height="32" fill="#0b1220"/>' +
      '<g transform="translate(' + tx + ' ' + ty + ')"><g><animateTransform attributeName="transform" type="rotate" values="' + vals + '" dur="' + dur + 's" calcMode="spline" keySplines="' +
        angs.map(function () { return '.45 0 .55 1'; }).join(';') + '" repeatCount="indefinite"/>' +
        '<rect x="0" y="-5" width="58" height="10" rx="3" fill="#c9ced2"/><rect x="52" y="-7" width="10" height="14" rx="2" fill="#8d9398"/><circle cx="62" cy="0" r="4" fill="' + BLUE + '" opacity=".7"/></g></g>' +
      '<g transform="translate(990 200) scale(-1.4 1.4)">' +
        '<path d="M-11 0 Q-13 -42 0 -44 Q12 -42 10 0 Z" fill="url(#dsBot)"/><rect x="-4" y="-34" width="10" height="6" rx="2" fill="' + AMBER + '" opacity=".85"/>' +
        '<path d="M4 -34 L16 -42 L22 -46" fill="none" stroke="#c9ced2" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>' +
        '<rect x="-2" y="-51" width="5" height="7" fill="#5b6066"/><rect x="-11" y="-70" width="23" height="20" rx="8" fill="url(#dsBot)"/>' +
        '<rect x="2" y="-65" width="11" height="9" rx="4" fill="#1b2026"/><rect x="4" y="-62" width="8" height="2" rx="1" class="ds-eye" fill="' + BLUE + '"/>' +
        '<path d="M-12 -66 Q0 -84 13 -66 Z" fill="#3a2f56"/><circle cx="0" cy="-80" r="2.6" fill="' + AMBER + '"/><path d="M-12 -58 Q0 -52 13 -58" fill="none" stroke="' + AMBER + '" stroke-width="3" stroke-linecap="round"/>' +
      '</g><text x="1030" y="252" text-anchor="middle" class="ds-s">the market observatory</text></g>';
  }
  function blimp(text) {
    var len = Math.max(220, Math.round(text.length * 6.2) + 40), dur = Math.round((W + len + 260) / 22);
    return '<g><animateTransform attributeName="transform" type="translate" from="' + (-len - 160) + ' 0" to="' + (W + 40) + ' 0" dur="' + dur + 's" repeatCount="indefinite"/>' +
      '<ellipse cx="80" cy="44" rx="78" ry="20" fill="#c9ced2"/><ellipse cx="66" cy="38" rx="50" ry="7" fill="#f4f6f8" opacity=".5"/><path d="M2 44 L-14 30 L-14 58 Z" fill="#8d9398"/>' +
      '<rect x="64" y="62" width="30" height="8" rx="3" fill="#5b6066"/><circle cx="74" cy="66" r="1.6" fill="' + AMBER + '"/><circle cx="84" cy="66" r="1.6" fill="' + AMBER + '"/>' +
      '<path d="M158 44 L170 44" stroke="#8d9398" stroke-width="1"/><rect x="170" y="34" width="' + len + '" height="20" rx="3" fill="#f2efe6"/>' +
      '<text x="' + (170 + len / 2) + '" y="48" text-anchor="middle" class="ds-ban">' + esc(text) + '</text></g>';
  }

  // ---------- the live part ----------
  var S = { svg: null, sig: '' };
  function el(tag, attrs) { var e = document.createElementNS(NS, tag); for (var k in attrs) e.setAttribute(k, attrs[k]); return e; }
  function update(host, L) {
    if (!S.svg || S.svg.parentNode !== host) {
      S.svg = el('svg', { viewBox: '0 0 ' + W + ' ' + H, 'class': 'ds-sky', role: 'img', 'aria-label': 'The last hour as balloons over a night harbour' });
      S.svg.style.cssText = 'display:block;width:100%;height:auto;border-radius:10px'; host.append(S.svg); S.sig = '';
    }
    var bs = balloons(L), sig = (L && L.as_of_us) + '|' + bs.map(function (b) { return b.text; }).join('|');
    if (sig === S.sig) return;
    S.sig = sig;
    S.svg.innerHTML = STYLE + DEFS + sky() + '<g>' + blimp(headline(L)) + '</g>' + bs.map(balloon).join('') + observatory(bs);
    var t = S.svg.querySelector('.ds-tick'), txt = tickerText(L);
    if (t) {
      t.textContent = txt; var len = Math.round(txt.length * 6.7);
      t.append(el('animateTransform', { attributeName: 'transform', type: 'translate', from: W + ' 0', to: (-len) + ' 0', dur: Math.max(30, Math.round((W + len) / 45)) + 's', repeatCount: 'indefinite' }));
    }
  }
  return { balloons: balloons, sparks: sparks, headline: headline, tickerText: tickerText, update: update, MID: MID, SPAN: SPAN };
})();
