/* static/crew.js -- THE CREW TAB, a board (UI2 V2.55 table, V2.56 board; Scribe, 8 Dec 2026).
   The shape of yesterday's board (AI_Trading_Team tools/crew/board.py: Waiting, Working, Done today, Needs you, then the day's messages),
   drawn from the crew feed as stored. U2W: pure models (verify/crew_v1), then the page. The only things worked out here are which column a
   state word goes to and how long ago a time was; the clock is shown in the owner's zone (the feed's own "zone"). Asked again every 30 s. */
var U2W = window.U2W = (function () {
  var COLS = [['waiting', 'Waiting', 'Nothing waiting'], ['working', 'Working', 'Nobody is working'],
              ['done', 'Done today', 'Nothing closed today'], ['needs', 'Needs you', 'Nothing needs you']];
  var COL_OF = { waiting: 'waiting', working: 'working', blocked: 'working', 'case': 'working', done: 'done', failed: 'done', 'needs you': 'needs' };
  var TAG = { blocked: 'blocked', 'case': 'stuck', failed: 'failed' };
  function clock(iso, zone) {
    if (!iso) return '';
    var d = new Date(iso); if (isNaN(d)) return String(iso);
    try { return d.toLocaleTimeString('en-GB', { timeZone: zone || 'UTC', hour: '2-digit', minute: '2-digit' }); } catch (e) { return iso.slice(11, 16) + 'Z'; }
  }
  function ago(iso, nowMs) {
    if (!iso) return null; var t = Date.parse(iso); if (isNaN(t)) return null;
    var m = Math.round((nowMs - t) / 60000);
    return m < 1 ? 'just now' : m < 120 ? m + ' min' : m < 2880 ? (m / 60).toFixed(1) + ' h' : Math.round(m / 1440) + ' days';
  }
  function who(a) { var s = String(a == null ? '' : a); return s === 'owner' ? 'You' : s ? s.charAt(0).toUpperCase() + s.slice(1) : '?'; }
  function initials(a) { var s = String(a == null ? '' : a); return s === 'owner' ? 'Y' : s.charAt(0).toUpperCase(); }
  function newestFirst(a, b) { return a.since < b.since ? 1 : a.since > b.since ? -1 : 0; }
  function cardOf(t, zone, nowMs) {
    var col = COL_OF[t.state] || 'working', tag = TAG[t.state], chips = [];
    if (tag) chips.push({ text: tag, warn: true });
    if (!COL_OF[t.state]) chips.push({ text: 'state: ' + t.state, warn: true });        // a state word this page does not know: kept and said
    if (t.from) chips.push({ text: 'from ' + t.from });
    if (t.times > 1) chips.push({ text: t.times + ' times' });
    if (col !== 'done' && ago(t.since, nowMs)) chips.push({ text: 'open ' + ago(t.since, nowMs) });
    return { col: col, name: who(t.agent), av: initials(t.agent), time: clock(t.since, zone), ask: t.what || '', chips: chips,
      need: col === 'needs', bad: !!tag, run: t.state === 'working',
      hover: (t.source || '') + (t.step_since ? ' · this step since ' + clock(t.step_since, zone) : ''), since: t.since || '' };
  }
  function board(p, nowMs) {
    var out = { waiting: [], working: [], done: [], needs: [] };
    (p.open || []).concat(p.closed || [], p.other || []).forEach(function (t) { var c = cardOf(t, p.zone, nowMs); out[c.col].push(c); });
    out.done.sort(newestFirst); out.needs.sort(newestFirst);
    return out;
  }
  function messages(p) {
    return (p.messages || []).map(function (m) { return { time: clock(m.time, p.zone), from: who(m.from), to: who(m.to), subject: m.subject || '', id: m.id || '' }; });
  }
  function feedWords(p) {
    if (p.old) return '⚠ not updated for ' + Math.round(p.age_s / 60) + ' min: the crew tick may have stopped (last ' + clock(p.drawn, p.zone) + ')';
    return 'updated ' + clock(p.drawn, p.zone);
  }
  function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function cardEl(c) {                                   // Trello-like: a label bar, the task, then who, tags and the time
    var d = el('div', 'kb-card' + (c.col === 'done' ? ' kb-closed' : ''));
    d.title = [c.ask].concat(c.chips.filter(function (x) { return !x.warn; }).map(function (x) { return x.text; }), c.hover ? [c.hover] : []).join('\n');   // the whole task on hover (the card shows 4 lines)
    var lb = el('div', 'kb-labels'); lb.append(el('span', 'kb-lab ' + (c.need ? 'kb-l-need' : c.bad ? 'kb-l-bad' : c.run ? 'kb-l-run' : c.col === 'done' ? 'kb-l-done' : '')));
    var f = el('div', 'kb-foot'); f.append(el('span', 'kb-av' + (c.need ? ' kb-you' : ''), c.av), el('span', 'kb-who', c.name));
    c.chips.forEach(function (x) { if (x.warn || / times$/.test(x.text)) f.append(el('span', 'kb-tag' + (x.warn ? ' kb-warn' : ''), x.text)); });
    f.append(el('span', 'kb-tm', c.time));
    d.append(lb, el('div', 'kb-ask', c.ask), f);
    return d;
  }
  var TIMER = null, MSGS_OPEN = true, FLOOR = null, FLOOR_ON = true;
  function floor(m, p) {                                 // V2.58: the trading floor above the board (static/crewfloor.js), kept across redraws
    if (!FLOOR) {
      FLOOR = el('div'); var bar = el('div', 'kf-bar'), btn = el('button', null, 'Hide the floor'), box = el('div', 'kf-wrap');
      try { FLOOR_ON = localStorage.getItem('u2-crew-floor') !== 'off'; } catch (e) { }
      btn.textContent = FLOOR_ON ? 'Hide the floor' : 'Show the floor'; box.hidden = !FLOOR_ON;
      btn.addEventListener('click', function () { FLOOR_ON = !FLOOR_ON; box.hidden = !FLOOR_ON; btn.textContent = FLOOR_ON ? 'Hide the floor' : 'Show the floor'; try { localStorage.setItem('u2-crew-floor', FLOOR_ON ? 'on' : 'off'); } catch (e) { } });
      FLOOR.append(box, bar); bar.append(btn); FLOOR.box = box;
    }
    m.append(FLOOR);
    function go() { try { window.U2F.update(FLOOR.box, p); } catch (e) { } }
    if (window.U2F) go();
    else if (!document.getElementById('u2-crewfloor')) { var sc = document.createElement('script'); sc.id = 'u2-crewfloor'; sc.src = '/static/crewfloor.js'; sc.onload = go; document.body.append(sc); }
  }
  function draw(p, m) {
    var y = window.scrollY || 0, keep = {};
    if (m.querySelectorAll) [].forEach.call(m.querySelectorAll('.kb-list'), function (l) { keep[l.dataset.col] = l.scrollTop; });
    m.textContent = ''; m.className = 'kb-main';
    var top = el('div', 'kb-head'), h = el('h2', null, 'KanBan'); h.title = p._sub || ''; top.append(h);
    if (!p.card) top.append(el('span', 'kb-when' + (p.old ? ' kb-old' : ''), feedWords(p)));
    m.append(top);
    if (p.card) { var x = el('div', 'card'); m.append(x); U2C.nothingHere(x, p.card, { lead: 'The crew board could not be read.' }); return; }
    if (document.body) floor(m, p);                       // V2.78: the floor is back on the KanBan
    var b = board(p, Date.now()), g = el('div', 'kb-board');
    COLS.forEach(function (c) {
      var s = el('section', 'kb-lane'), hd = el('div', 'kb-lane-h'), list = el('div', 'kb-list');
      hd.append(el('span', null, c[1]), el('span', 'kb-n', String(b[c[0]].length))); if (list.dataset) list.dataset.col = c[0];
      if (b[c[0]].length) b[c[0]].forEach(function (k) { list.append(cardEl(k)); }); else list.append(el('div', 'kb-empty', c[2]));
      s.append(hd, list); g.append(s);
    });
    m.append(g);
    var ms = messages(p), det = el('details', 'kb-msgs'), box = el('div', 'kb-lane');
    // V2.95:
    // the title says what the feed holds: 'last 24 hours' once the feed says its window (messages_hours), else the count and the oldest one's time
    var sum = el('summary', null, p.messages_hours ? 'Messages, last ' + p.messages_hours + ' hours · ' + ms.length : 'Messages · ' + ms.length + (ms.length ? ', since ' + ms[ms.length - 1].time : ''));
    det.open = MSGS_OPEN; det.addEventListener('toggle', function () { MSGS_OPEN = det.open; });
    if (ms.length) ms.forEach(function (x) { var e = el('div', 'kb-ev'); e.title = x.id; e.append(el('span', 'kb-t', x.time), el('span', 'kb-fr', x.from + ' → ' + x.to), el('span', null, x.subject)); box.append(e); });
    else box.append(el('div', 'kb-empty', 'No message today'));
    det.append(sum, box); m.append(det);
    if (m.querySelectorAll) [].forEach.call(m.querySelectorAll('.kb-list'), function (l) { if (keep[l.dataset.col]) l.scrollTop = keep[l.dataset.col]; });
    if (y && window.scrollTo) window.scrollTo(0, y);
  }
  function page(p, m) {
    draw(p, m);
    if (TIMER) clearTimeout(TIMER);
    (function tick() {
      TIMER = setTimeout(function () {
        if (location.pathname.indexOf('/crew/') !== 0) return;
        if (document.hidden) { tick(); return; }
        fetch('/api/crew/').then(function (r) { return r.json(); }).then(function (q) { q._sub = p._sub; draw(q, m); }).catch(function () { }).then(tick);
      }, 30000);
    })();
  }
  return { board: board, cardOf: cardOf, messages: messages, feedWords: feedWords, clock: clock, ago: ago, COLS: COLS, page: page };
})();
if (window.U2) U2.register('/crew/', U2W.page);
