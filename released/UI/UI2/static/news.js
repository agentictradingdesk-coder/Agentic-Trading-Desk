/* NEWS_CAL: the calendar's printing and placing rules (UI, 28 Oct 2026). Pure functions, no page: the grid of a month (weeks from Monday, UTC), the day key of an event, the events
   grouped by day, the filters, the countdown words. Nothing computed from the events but their place and the time left. */
var NEWS_CAL = (function () {
  var DAY = 86400000;
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var WD = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  function pad(x) { return (x < 10 ? '0' : '') + x; }
  function dayKey(ms) { var d = new Date(ms); return d.getUTCFullYear() + '-' + pad(d.getUTCMonth() + 1) + '-' + pad(d.getUTCDate()); }
  function evMs(r) { return Number(r.time_utc) / 1000; }                 // the file's time_utc is microseconds since 1970, UTC
  function monthGrid(year, month) {                                     // weeks (Monday first) covering the month; each cell {key, day, inMonth}
    var first = Date.UTC(year, month, 1), wd = (new Date(first).getUTCDay() + 6) % 7, start = first - wd * DAY, weeks = [];
    for (var w = 0; w < 6; w++) {
      var row = [];
      for (var i = 0; i < 7; i++) { var t = start + (w * 7 + i) * DAY, d = new Date(t); row.push({ key: dayKey(t), day: d.getUTCDate(), inMonth: d.getUTCMonth() === month }); }
      if (w >= 4 && !row.some(function (c) { return c.inMonth; })) break;
      weeks.push(row);
    }
    return weeks;
  }
  function weeksFrom(nowMs, back, n, shift) {                         // n weeks (Monday first) starting `back` weeks before this week, moved by `shift` weeks
    var d = new Date(nowMs), midnight = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()), wd = (d.getUTCDay() + 6) % 7;
    var start = midnight - (wd + 7 * (back - (shift || 0))) * DAY, weeks = [];
    for (var w = 0; w < n; w++) { var row = []; for (var i = 0; i < 7; i++) { var t = start + (w * 7 + i) * DAY, x = new Date(t); row.push({ key: dayKey(t), day: x.getUTCDate(), mon: x.getUTCMonth(), inMonth: true }); } weeks.push(row); }
    return weeks;
  }
  function merged(cal, which, p1only) {                                 // the rows the reader asked for, by time; each keeps its own stream
    var out = [];
    if (which !== 'crypto') (cal.macro || []).forEach(function (r) { out.push(r); });
    if (which !== 'macro') (cal.crypto || []).forEach(function (r) { out.push(r); });
    if (p1only) out = out.filter(function (r) { return r.impact === 'P1'; });
    return out.sort(function (a, b) { return Number(a.time_utc) - Number(b.time_utc) || String(a.name).localeCompare(String(b.name)); });
  }
  function byDay(rows) { var g = {}; rows.forEach(function (r) { var k = dayKey(evMs(r)); (g[k] = g[k] || []).push(r); }); return g; }
  function nextUp(rows, nowMs) {                                        // the next P1, and the next event of any impact
    var fut = rows.filter(function (r) { return evMs(r) >= nowMs; });
    return { p1: fut.filter(function (r) { return r.impact === 'P1'; })[0] || null, any: fut[0] || null };
  }
  function left(sec) {                                                  // the time left (or gone) in words
    var a = Math.abs(sec), t = a < 60 ? 'now' : a < 3600 ? Math.round(a / 60) + ' min' : a < 172800 ? Math.floor(a / 3600) + ' h ' + Math.round((a % 3600) / 60) + ' min'
      : Math.floor(a / 86400) + ' d ' + Math.round((a % 86400) / 3600) + ' h';
    if (t === 'now') return 'now';
    return sec >= 0 ? 'in ' + t : t + ' ago';
  }
  function hm(ms) { var d = new Date(ms); return pad(d.getUTCHours()) + ':' + pad(d.getUTCMinutes()); }
  function dayTitle(key, nowMs) {                                       // "Today", "Tomorrow", else "Thu 29 Oct"
    if (key === dayKey(nowMs)) return 'Today';
    if (key === dayKey(nowMs + DAY)) return 'Tomorrow';
    if (key === dayKey(nowMs - DAY)) return 'Yesterday';
    var p = key.split('-'), t = Date.UTC(+p[0], +p[1] - 1, +p[2]);
    return WD[(new Date(t).getUTCDay() + 6) % 7] + ' ' + (+p[2]) + ' ' + MON[+p[1] - 1];
  }
  function dayShow(list, max) {                                       // V2.20 (the calendar in one go): a day box shows
    var m = max == null ? 2 : max, l = list || [];                    // `max` events, the rest counted as '+N more'. V2.21 (CONDUCTOR UI-114625
    if (l.length <= m) return { show: l.slice(), more: 0 };            // must-fix 1): the high-impact (P1) ones first, then the earliest; shown
    var pick = [];                                                    // in time order (the list comes in time order)
    l.forEach(function (r, i) { if (r.impact === 'P1' && pick.length < m) pick.push(i); });
    l.forEach(function (r, i) { if (pick.length < m && pick.indexOf(i) < 0) pick.push(i); });
    pick.sort(function (a, b) { return a - b; });
    return { show: pick.map(function (i) { return l[i]; }), more: l.length - pick.length };
  }
  function monthTitle(year, month) { return ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][month] + ' ' + year; }
  /* THE STORY TABLE'S SPEC for the kit's one table (UI2 V2.17, refactor R5): the same 7
     columns as before, each value as the classifier wrote it; P1 and P2 keep their symbol and word, and their colour by tone; a story
     seen for the first time keeps "\u2691 NEW" and its row highlight; the row's hover keeps rule, stream, story id and spread.
     Pure: rows in, the U2C.table spec out (verify/news_story_v1). */
  function hmsUs(us) { return us ? new Date(Number(us) / 1000).toISOString().slice(11, 19) : ''; }
  var LEVEL = { P1: ['\u2691 P1 alert', 'crit', 1], P2: ['\u25cf P2', 'warn', 2] };
  function storySpec(rows, newKeys, readFrom) {
    newKeys = newKeys || {};
    return {
      read_from: readFrom || '',
      columns: [
        { key: 'seen', name: 'seen', unit: 'UTC', kind: 'time', order: 'known_at_utc' },
        { key: 'level_word', name: 'level', order: 'level_rank', tone: function (r) { return (LEVEL[r.level] || [])[1] || null; } },
        { key: 'coin', name: 'coin' },
        { key: 'kind_word', name: 'kind' },
        { key: 'title', name: 'story', kind: 'link', url: 'url', wrap: true },
        { key: 'n_sources', name: 'how many', unit: 'sources', kind: 'number' },
        { key: 'from', name: 'from' }
      ],
      rows: (rows || []).map(function (r) {
        var isNew = !!newKeys[r.cluster_id], lv = LEVEL[r.level];
        return {
          seen: (isNew ? '\u2691 NEW ' : '') + hmsUs(r.known_at_utc), known_at_utc: Number(r.known_at_utc),
          level: r.level, level_word: lv ? lv[0] : '\u25cb ' + (r.level || ''), level_rank: lv ? lv[2] : 3,
          coin: r.coin ? r.coin : { word: 'HAVE', show: 'no coin', why: 'the story names no coin' },
          kind_word: r.kind_word, title: r.title, url: r.url || null,
          n_sources: r.n_sources || 1, from: (r.source || '') + ' \u00b7 trust ' + (r.trust || ''),
          _new: isNew,
          _title: 'rule ' + (r.rule || '') + ' \u00b7 stream ' + (r.stream || '') + ' \u00b7 story ' + (r.cluster_id || '') +
                  (r.spread_min !== '' && r.spread_min != null ? ' \u00b7 spread ' + r.spread_min + ' min' : '')
        };
      }),
      row_class: function (r) { return r._new ? 'new' : null; },
      row_title: function (r) { return r._title; }
    };
  }
  /* THE EVENT'S FIELDS in the drawer (UI2 V2.24, refactor R5): the kit's one table (was a
     hand table): the same 7 fields, in the same order, with the same words; a field the file leaves empty wears a named word.
     Pure: one event in, the U2C.table spec out (verify/news_ev_r5_v1). */
  function none(show, why) { return { word: 'HAVE', show: show, why: why }; }
  function evFields(r, readFrom) {
    r = r || {};
    var ks = r.known_since_utc ? new Date(Number(r.known_since_utc) / 1000).toISOString().slice(0, 16).replace('T', ' ') + ' UTC' : 'fixed schedule';
    var imp = (r.impact === 'P1' ? '\u2691 ' : r.impact === 'P2' ? '\u25cf ' : '\u25cb ') +
              (r.impact === 'P1' ? 'P1, high: alert 30 min before and at the time' : r.impact === 'P2' ? 'P2, medium: a mark at the time' : (r.impact || ''));
    return {
      read_from: readFrom || '', maxH: 0, sortKey: null,
      columns: [{ key: 'field', name: 'field', cell_class: function () { return 'src'; } }, { key: 'value', name: 'value', wrap: true }],
      rows: [['impact', imp],
             ['kind', r.stream === 'TRADFI' ? 'macro (traditional markets)' : 'crypto'],
             ['coin', r.coin === 'MARKET' ? 'the whole market' : (r.coin || none('no coin', 'the event names no coin'))],
             ['status', r.status || none('no status', 'the file gives this event no status')],
             ['source', (r.source || '') + ' \u00b7 trust ' + (r.trust || '')],
             ['known since', ks],
             ['event id', r.event_id || none('no id', 'the file gives this event no id')]].map(function (x) { return { field: x[0], value: x[1] }; })
    };
  }
  return { DAY: DAY, WD: WD, MON: MON, weeksFrom: weeksFrom, dayKey: dayKey, evMs: evMs, monthGrid: monthGrid, merged: merged, byDay: byDay, nextUp: nextUp, left: left, hm: hm,
           dayTitle: dayTitle, monthTitle: monthTitle, storySpec: storySpec, hmsUs: hmsUs, dayShow: dayShow, evFields: evFields };
})();
if (typeof module !== 'undefined' && module.exports) { module.exports = NEWS_CAL; }

/* static/news.js -- THE NEWS TAB (28 Oct 2026, UI: the two calendar tables became ONE Calendar: month grid + day by day, macro and crypto
   together with filters, the next high-impact event counted down; Berlin time beside UTC; NEWS_CAL below holds the tested rules)
   THE NEWS TAB (UI, 23 Oct 2026; payload u2_faces/news.py; contract LIVE5's ARCH_NEWS_CLASS_V2 section 5; PAPER F258).
   Three parts on one page, switched at the top: Live news (P1 and P2 only, one line per story, newest first; "more" behind one click;
   the feed's red sources on top; NEWS DOWN when the file is over 3 min old), the Macro calendar and the Crypto calendar (the last 7 days
   and the next 30). Asks again every 10 s; a P1 never seen before gives one sound, unless the process says shadow. Every level has a
   symbol beside its colour (the owner is colour-blind, F3880). Nothing computed but ages and countdowns. */
(function () {
  if (typeof window === 'undefined' || !window.U2) { return; }
  var el = U2.el, EVERY = 10000, ST = null;
  var CSS = '#nw-root table{border-collapse:collapse;width:100%;font-size:13px} #nw-root td{padding:.35em .5em;border-bottom:1px solid var(--line);vertical-align:top}'
    + '#nw-root td.num{font-family:var(--mono);white-space:nowrap} #nw-root .p1{color:var(--crit);font-weight:700} #nw-root .p2{color:var(--warn);font-weight:600}'
    + '#nw-root .ban{border:1px solid var(--crit);color:var(--crit);border-radius:10px;padding:.6em 1em;margin:.6em 0;font-weight:600}'
    + '#nw-root .note2{border:1px solid var(--line);border-radius:10px;padding:.5em 1em;margin:.6em 0;color:var(--ink2)}'
    + '#nw-root .chip.on{border-color:var(--accent);color:var(--ink)} #nw-root a{color:var(--ink)} #nw-root .new td{background:rgba(224,166,60,.12)}'
    + '#nw-root .past td{opacity:.55} #nw-root .next{font-size:15px;font-weight:600;margin:.4em 0 .8em}'
    /* V2.67: the kit gives the story table a 520 px box; its scroll rule was never on this page, so the rows ran over
       the lines below. The box now scrolls, the header row stays on top. */
    + '#nw-root .dtab-scroll{overflow:auto} #nw-root .dtab-scroll thead th{position:sticky;top:0;background:var(--card);z-index:2}';
  function css() { if (!document.getElementById('nw-css')) { var s = el('style'); s.id = 'nw-css'; s.textContent = CSS; document.head.append(s); } }
  function utc(us) { return us ? new Date(Number(us) / 1000).toISOString().replace('T', ' ').slice(0, 16) + ' UTC' : ''; }
  function hms(us) { return us ? new Date(Number(us) / 1000).toISOString().slice(11, 19) : ''; }
  function span(sec) {
    var a = Math.abs(sec), t = a < 3600 ? Math.round(a / 60) + ' min' : a < 172800 ? Math.floor(a / 3600) + ' h ' + Math.round((a % 3600) / 60) + ' min'
      : Math.floor(a / 86400) + ' d ' + Math.round((a % 86400) / 3600) + ' h';
    return sec >= 0 ? 'in ' + t : t + ' ago';
  }
  function level(l) { return l === 'P1' ? el('span', 'p1', '⚑ P1 alert') : l === 'P2' ? el('span', 'p2', '● P2') : el('span', null, '○ ' + (l || '')); }
  function beep() {
    try { var C = window.AudioContext || window.webkitAudioContext, c = new C(), o = c.createOscillator(), g = c.createGain();
      o.frequency.value = 880; g.gain.value = 0.08; o.connect(g); g.connect(c.destination); o.start(); setTimeout(function () { o.stop(); c.close(); }, 350); } catch (e) { }
  }
  function storyTable(rows, newKeys, readFrom) {                      // V2.17 (refactor R5): drawn by the kit's one table, U2C.table
    var host = el('div');
    U2C.table(host, NEWS_CAL.storySpec(rows, newKeys, readFrom));
    return host;
  }
  function liveNews(p, box) {
    var n = p.news || {};
    var c = el('div', 'card'); c.append(el('h3', null, 'Live news'));
    if (n.word) { c.append(el('div', 'note2', (n.word === 'NOT_RUNNING' ? '○ Not running yet: ' : '✖ ') + n.why)); box.append(c); return; }
    if (n.down) c.append(el('div', 'ban', '✖ NEWS DOWN: the news process last wrote ' + span(-(n.age_s || 0)) + ' (it writes at least every minute). What you see below is not live.'));
    var red = ((n.health || {}).red) || [];
    /* V2.68: no 'sources not answering', 'shadow mode', 'more' or 'from' lines under Live news */
    var live = (n.live || []).slice().sort(function (a, b) { return b.known_at_utc - a.known_at_utc; });
    var fresh = live.filter(function (r) { return !ST.seen[r.cluster_id]; });
    if (ST.first) { live.forEach(function (r) { ST.seen[r.cluster_id] = 1; }); fresh = []; }
    var p1new = fresh.filter(function (r) { return r.level === 'P1'; });
    fresh.forEach(function (r) { ST.seen[r.cluster_id] = 1; ST.newKeys[r.cluster_id] = 1; });
    if (p1new.length && !n.shadow) beep();
    if (p1new.length) document.title = '⚑ NEWS · Kuroko AI';
    /* V2.69: V2.68 took away the 'more' fold, and with it every market-wide crypto
       tradfi and political story (P3, and P2 over the hourly limit). They are back as rows of the same table, newest first, with no fold line. */
    var all = live.concat(n.more || []).sort(function (a, b) { return b.known_at_utc - a.known_at_utc; }).slice(0, 400);
    c.append(el('div', 'src', all.length + ' stories, newest first · checked ' + new Date().toISOString().slice(11, 19) + ' UTC · written ' + span(-(n.age_s || 0))));
    if (all.length) c.append(storyTable(all, ST.newKeys, n.read_from)); else c.append(el('div', 'note2', 'No stories right now.'));
    box.append(c);
  }
  /* ---------- THE CALENDAR (28 Oct 2026) ---------- */
  var C = NEWS_CAL;
  var CCSS = '#nw-root .cal-top{display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap;margin:.4em 0 1em}'
    + '#nw-root .nxt{display:flex;flex-wrap:wrap;gap:4px 18px;align-items:baseline;margin:.2em 0 .7em;font-size:13px}'
    + '#nw-root .nxt .one{cursor:pointer} #nw-root .nxt .one:hover .nm{text-decoration:underline} #nw-root .nxt .nm{font-weight:600} #nw-root .nxt .cd{font-weight:600;font-family:var(--mono);margin:0 4px}'
    + '#nw-root .mnav{display:flex;align-items:center;gap:10px;font-size:16px;font-weight:600} #nw-root .mnav button{background:var(--card2);border:1px solid var(--line);color:var(--ink);border-radius:8px;width:30px;height:30px;cursor:pointer}'
    + '#nw-root .grid7{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));border-top:1px solid var(--line);border-left:1px solid var(--line)}'
    + '#nw-root .wd{font-size:11px;color:var(--muted);padding:3px 6px;border-right:1px solid var(--line);border-bottom:1px solid var(--line)}'
    + '#nw-root .cell{height:62px;padding:3px 5px 4px;border-right:1px solid var(--line);border-bottom:1px solid var(--line);overflow:hidden;box-sizing:border-box}'
    + '#nw-root .cell .dn{font-size:11.5px;color:var(--ink2);margin-bottom:1px;display:flex;justify-content:space-between;gap:6px} #nw-root .cell .more{color:var(--accent);cursor:pointer;font-weight:600} #nw-root .cell .more:hover{text-decoration:underline} #nw-root .cell.out{background:rgba(255,255,255,.015)} #nw-root .cell.out .dn{color:var(--muted)}'
    + '#nw-root .cell.past{opacity:.55} #nw-root .cell.today{box-shadow:inset 0 0 0 2px var(--accent)} #nw-root .cell.today .dn{color:var(--ink);font-weight:700}'
    + '#drawer .ev{display:block;font-size:12.5px;line-height:1.4;border-radius:5px;background:var(--card2);border-left:3px solid var(--line)} #drawer .ev.mac{border-left-color:var(--s3)} #drawer .ev.cry{border-left-color:var(--accent)} #drawer .ev.P1{background:rgba(217,89,38,.18)} #drawer .ev b{font-weight:600;font-family:var(--mono);margin-right:6px}'
    + '#nw-root .ev{display:block;font-size:11px;line-height:1.3;padding:1px 5px;margin:2px 0;border-radius:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;background:var(--card2);cursor:pointer;border-left:3px solid var(--line)} #nw-root .ev.mac{border-left-color:var(--s3)} #nw-root .ev.cry{border-left-color:var(--accent)}'
    + '#nw-root .ev.P1{background:rgba(217,89,38,.18)} #nw-root .ev b{font-weight:600;font-family:var(--mono);margin-right:4px}'
    + '#nw-root .tag{display:inline-block;font-size:10px;font-weight:700;border:1px solid var(--line);border-radius:4px;padding:0 4px;margin-right:4px;color:var(--ink2)}'
    + '#nw-root .agenda h4{margin:1.2em 0 .3em;font-size:13px} #nw-root .agenda h4.today{color:var(--accent)}'
    + '#nw-root .agenda .row{display:grid;grid-template-columns:110px 120px minmax(0,1fr) 100px;gap:10px;padding:8px 0;border-bottom:1px solid var(--line);font-size:13px;align-items:baseline}'
    + '#nw-root .agenda .row.past{opacity:.55} #nw-root .agenda .t{font-family:var(--mono)} #nw-root .agenda .s{color:var(--muted);font-size:12px}'
    + '#nw-root .two2{display:grid;grid-template-columns:1fr;gap:20px}';
  function berlin(ms) { try { return new Date(ms).toLocaleTimeString('de-DE', { timeZone: 'Europe/Berlin', hour: '2-digit', minute: '2-digit' }) + ' Berlin'; } catch (e) { return ''; } }
  function tag(r) { return el('span', 'tag', r.stream === 'TRADFI' ? 'MACRO' : 'CRYPTO'); }
  function imp(r) { return r.impact === 'P1' ? '⚑ ' : r.impact === 'P2' ? '● ' : '○ '; }
  function evDetail(r) {
    U2.drawer.open(function (d) {
      var ms = C.evMs(r), now = Date.now();
      d.append(el('h3', null, r.name || ''));
      d.append(el('div', 'next', C.dayTitle(C.dayKey(ms), now) + ' · ' + C.hm(ms) + ' UTC · ' + berlin(ms) + ' · ' + C.left((ms - now) / 1000)));
      var t = el('div');                                             // V2.24 (R5): the kit's one table, NEWS_CAL.evFields
      U2C.table(t, C.evFields(r, (((ST && ST.p) || {}).calendar || {}).read_from));
      d.append(t);
    });
  }
  function nextCards(rows, box) {                                     // V2.20: one line (was two cards, 130 px tall): the next high-impact event, then the next of any kind
    var now = Date.now(), nu = C.nextUp(rows, now), w = el('div', 'nxt');
    [[nu.p1, '\u2691 Next high impact:'], [nu.any && nu.any !== nu.p1 ? nu.any : null, 'then:']].forEach(function (x) {
      if (!x[0]) return;
      var r = x[0], ms = C.evMs(r), one = el('span', 'one');
      one.append(el('span', 'src', x[1] + ' '), tag(r), el('span', 'nm', r.name || ''), el('span', 'cd', C.left((ms - now) / 1000)),
                 el('span', 'src', C.dayTitle(C.dayKey(ms), now) + ' \u00b7 ' + C.hm(ms) + ' UTC \u00b7 ' + berlin(ms)));
      one.title = 'click for the details'; one.onclick = function () { evDetail(r); };
      w.append(one);
    });
    if (!w.children.length) w.append(el('div', 'note2', 'No event ahead in the file (it holds the last 7 days and the next 30).'));
    box.append(w);
  }
  function dayList(key, list) {                                       // V2.20: '+N more' opens the whole day in the drawer
    U2.drawer.open(function (d) {
      var now = Date.now(); d.append(el('h3', null, C.dayTitle(key, now) + ' \u00b7 ' + list.length + ' events'));
      list.forEach(function (r) {
        var ms = C.evMs(r), e = el('div', 'ev ' + (r.impact || '') + (r.stream === 'TRADFI' ? ' mac' : ' cry'));
        e.append(el('b', null, C.hm(ms)), document.createTextNode(imp(r) + (r.stream === 'TRADFI' ? '' : '\u25c8 ') + (r.name || '')));
        e.style.cursor = 'pointer'; e.style.margin = '6px 0'; e.style.padding = '6px 8px'; e.onclick = function () { evDetail(r); };
        d.append(e);
      });
    });
  }
  function monthBox(rows, box) {                                      // the last week, this week and the next 4 (the file holds the last 7 days and the next 30)
    var now = Date.now(), weeks = C.weeksFrom(now, 1, 6, (ST.month || 0) * 4);
    var c = el('div', 'card'), nav = el('div', 'mnav'), pb = el('button', null, '‹'), nb = el('button', null, '›');
    pb.onclick = function () { ST.month = (ST.month || 0) - 1; draw(ST.p); }; nb.onclick = function () { ST.month = (ST.month || 0) + 1; draw(ST.p); };
    var f = weeks[0][0], l = weeks[weeks.length - 1][6];
    nav.append(pb, el('span', null, f.day + ' ' + C.MON[f.mon] + ' to ' + l.day + ' ' + C.MON[l.mon]), nb);
    if (ST.month) { var tb = el('span', 'chip', 'back to this week'); tb.onclick = function () { ST.month = 0; draw(ST.p); }; nav.append(tb); }
    c.append(nav);
    var g = el('div', 'grid7'), days = C.byDay(rows), today = C.dayKey(now);
    C.WD.forEach(function (w) { g.append(el('div', 'wd', w)); });
    weeks.forEach(function (week) {
      week.forEach(function (cell) {
        var d = el('div', 'cell' + (cell.key === today ? ' today' : cell.key < today ? ' past' : ''));
        var dn = el('div', 'dn'), ds = C.dayShow(days[cell.key], 2), all = days[cell.key] || [];
        dn.append(el('span', null, (cell.day === 1 || cell === weeks[0][0] ? C.MON[cell.mon] + ' ' : '') + cell.day + (cell.key === today ? ' · today' : '')));
        if (ds.more) { var mo = el('span', 'more', '+' + ds.more + ' more'); mo.title = all.map(function (r) { return C.hm(C.evMs(r)) + ' ' + (r.name || ''); }).join('\n'); mo.onclick = (function (k, l) { return function () { dayList(k, l); }; })(cell.key, all); dn.append(mo); }
        d.append(dn);
        ds.show.forEach(function (r) {
          var e = el('span', 'ev ' + (r.impact || '') + (r.stream === 'TRADFI' ? ' mac' : ' cry')), ms = C.evMs(r);
          e.append(el('b', null, C.hm(ms)), document.createTextNode(imp(r) + (r.stream === 'TRADFI' ? '' : '◈ ') + (r.name || '')));
          e.title = (r.name || '') + ' · ' + C.hm(ms) + ' UTC · ' + berlin(ms) + ' · ' + (r.impact || ''); e.onclick = function () { evDetail(r); };
          d.append(e);
        });
        g.append(d);
      });
    });
    c.append(g);
    c.append(el('div', 'src', 'times in UTC · ⚑ high impact, ● medium · ◈ crypto event (macro events have no mark) · hover an event for its full name, click for its details · +N more: the whole day'));
    box.append(c);
  }
  function agenda(rows, box) {
    var now = Date.now(), c = el('div', 'card agenda'), days = C.byDay(rows), keys = Object.keys(days).sort(), today = C.dayKey(now);
    c.append(el('h3', null, 'Day by day'));
    if (!keys.length) c.append(el('div', 'note2', 'No event in the last 7 days or the next 30.'));
    keys.forEach(function (k) {
      c.append(el('h4', k === today ? 'today' : null, C.dayTitle(k, now)));
      days[k].forEach(function (r) {
        var ms = C.evMs(r), row = el('div', 'row' + (ms < now ? ' past' : ''));
        var t = el('div'); t.append(el('div', 't', C.hm(ms) + ' UTC'), el('div', 's', berlin(ms)));
        var n = el('div'); var nm = el('div'); nm.append(tag(r), document.createTextNode(r.name || '')); n.append(nm, el('div', 's', (r.coin === 'MARKET' ? 'whole market' : r.coin || '') + ' · ' + (r.status || '') + ' · ' + (r.source || '')));
        row.append(t, el('div', 's', C.left((ms - now) / 1000)), n, el('div', r.impact === 'P1' ? 'p1' : r.impact === 'P2' ? 'p2' : null, imp(r) + (r.impact === 'P1' ? 'high' : r.impact === 'P2' ? 'medium' : '')));
        row.style.cursor = 'pointer'; row.onclick = function () { evDetail(r); };
        c.append(row);
      });
    });
    box.append(c);
  }
  function calendarView(p, box) {
    var k = p.calendar || {};
    if (!document.getElementById('nw-ccss')) { var s = el('style'); s.id = 'nw-ccss'; s.textContent = CCSS; document.head.append(s); }
    if (k.word) { box.append(el('div', 'note2', (k.word === 'NOT_RUNNING' ? '○ Not running yet: ' : '✖ ') + k.why)); return; }
    var top = el('div', 'cal-top'), f = el('div');
    [['all', 'All'], ['macro', 'Macro'], ['crypto', 'Crypto']].forEach(function (x) {
      var b = el('span', 'chip' + (ST.which === x[0] ? ' on' : ''), (ST.which === x[0] ? '● ' : '○ ') + x[1]);
      b.onclick = function () { ST.which = x[0]; draw(ST.p); }; f.append(b);
    });
    var p1 = el('span', 'chip' + (ST.p1only ? ' on' : ''), (ST.p1only ? '● ' : '○ ') + '⚑ high impact only'); p1.onclick = function () { ST.p1only = !ST.p1only; draw(ST.p); }; f.append(p1);
    top.append(f, el('div', 'src', (k.macro || []).length + ' macro and ' + (k.crypto || []).length + ' crypto events in the file · updated ' + (k.age_s == null ? '?' : Math.round(k.age_s / 60) + ' min ago')));
    box.append(top);
    var rows = C.merged(k, ST.which, ST.p1only);
    nextCards(C.merged(k, ST.which, false), box);
    var two = el('div', 'two2'), a = el('div'), b = el('div');
    monthBox(rows, a); agenda(rows, b); two.append(a, b); box.append(two);
    box.append(el('div', 'src', 'from ' + k.read_from + ' · written by the news process (LIVE5)'));
  }
  function draw(p) {
    var m = ST.box; m.innerHTML = '';
    var bar = el('div');
    [['calendar', 'Calendar'], ['live', 'Live news']].forEach(function (x) {
      var b = el('span', 'chip' + (ST.part === x[0] ? ' on' : ''), (ST.part === x[0] ? '● ' : '○ ') + x[1]);
      b.onclick = function () { ST.part = x[0]; try { localStorage.setItem('u2_news_part', x[0]); } catch (e) { } draw(ST.p); }; bar.append(b);
    });
    m.append(bar);
    if (ST.part === 'live') liveNews(p, m);
    else calendarView(p, m);
  }
  function poll() {
    if (!ST || location.pathname.indexOf('/news/') !== 0) { ST = null; return; }
    if (document.hidden) { ST.timer = setTimeout(poll, EVERY); return; }
    fetch('/api/news/?v=' + encodeURIComponent(ST.v || '')).then(function (r) { return r.json(); }).then(function (p) {
      if (!ST) return;
      if (!p.same) { ST.p = p; ST.v = p.v; draw(p); }
      else if (ST.p && ST.p.news && p.news_age_s != null) { ST.p.news.age_s = p.news_age_s; ST.p.news.down = p.down; draw(ST.p); }
    }).catch(function () { }).then(function () { if (ST) { clearTimeout(ST.timer); ST.timer = setTimeout(poll, EVERY); } });
  }
  function render(p, m) {
    if (ST && ST.timer) clearTimeout(ST.timer);
    css(); m.innerHTML = '';
    var root = el('div'); root.id = 'nw-root'; m.append(root);
    root.append(el('h2', null, 'News'), el('div', 'sub', p._sub || ''));
    var part = 'calendar'; try { part = localStorage.getItem('u2_news_part') || 'calendar'; } catch (e) { }
    var which = part === 'macro' || part === 'crypto' ? part : 'all'; if (part !== 'live') part = 'calendar';   // the old Macro / Crypto tabs open the calendar filtered
    ST = { p: p, v: p.v, seen: {}, newKeys: {}, first: true, part: part, which: which, p1only: false, month: 0, box: el('div') };
    m.style.maxWidth = 'none';
    root.append(ST.box); draw(p); ST.first = false;
    ST.timer = setTimeout(poll, EVERY);
  }
  U2.register('/news/', render);
})();
