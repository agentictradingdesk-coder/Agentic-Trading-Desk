/* static/livelayer.js -- THE LIVE TAB ON THE NEW LIVE LAYER (UI, 22 Oct 2026; payload u2_faces/livelayer.py; PAPER F258).
   The owner, 20:46 to 20:54 Berlin: every coin and every metric of the live layer, with the right names, updating constantly and smoothly,
   no waste; every live alarm printed the moment it fires.
   HOW IT STAYS SMOOTH: the page is drawn ONCE; then every POLL_MS it asks /api/livelayer/?v=<snapshot id>. Nothing new -> the answer is one
   word ('same') and only the clocks move. A new snapshot -> only the cells whose value changed are rewritten (a short outline marks them),
   new fires go on top of the alarm list, an open chart gets only its new points (?since=). Nothing is computed here: every value is the
   live layer's, as stored. The owner is colour-blind (F3880): every state has a symbol and a word, never colour alone. */
/* LIVE_TAB: the Live table's specs for the kit's one table, U2C.table (UI2 V2.23, refactor R5: each table keeps its columns, words and colours and gains sortable heads, the source on hover, a named word in empty cells).
   Pure: rows in, the U2C.table spec out (verify/live_tab_r5_v1). Nothing computed but words and places: every value is the live
   layer's or the recorder's, as stored. */
var LIVE_TAB = (function () {
  var ALARM_WORDS = { C0: 'C0 price swing', A01: 'A01 liquidation burst starts', A02: 'A02 liquidation burst peaks' };
  var MODE_WORDS = { CHANGE: 'price change', VOLATILITY: 'volatility jump', ONSET: 'start', CLIMAX: 'peak' };
  function hms(us) { if (us == null) return ''; return new Date(Number(us) / 1000).toISOString().slice(11, 19); }
  function usd(v) { if (v == null) return ''; var a = Math.abs(v); return '$' + (a >= 1000 ? Math.round(v).toLocaleString('en-US') : Number(v).toFixed(2)); }
  function sizeOf(f) { return f.alarm === 'C0' ? (f.S == null ? '' : Number(f.S).toPrecision(3) + ' (log move)') : usd(f.S); }
  function fireKey(f) { return [f.alarm, f.setting, f.coin, f.as_of_us, f.side].join('|'); }
  function none(why) { return { word: 'HAVE', show: 'none', why: why }; }
  function fireSpec(fs, newKeys, from) {                              // the alarms of today, newest first, as the live layer stored them
    newKeys = newKeys || {};
    return { read_from: from || '', maxH: 320,
      columns: [{ key: 'seen', name: 'time', unit: 'UTC', kind: 'time', order: 't' }, { key: 'coin', name: 'coin' }, { key: 'alarm', name: 'alarm' },
                { key: 'dir', name: 'direction' }, { key: 'forced', name: 'who was forced' }, { key: 'mode', name: 'kind' },
                { key: 'size', name: 'size', order: 'S' }, { key: 'line', name: 'its line', order: 'kP' }, { key: 'note', name: 'note' },
                { key: 'after', name: 'seen after', unit: 's', kind: 'number', digits: 1 }],
      rows: (fs || []).map(function (f) {
        var isNew = !!newKeys[fireKey(f)], sz = sizeOf(f);
        return { seen: (isNew ? '⚑ NEW ' : '') + hms(f.as_of_us), t: Number(f.as_of_us), coin: f.coin, alarm: ALARM_WORDS[f.alarm] || f.alarm,
          dir: f.side === 1 ? '▲ up' : f.side === -1 ? '▼ down' : String(f.side),
          forced: f.forced === 1 ? 'longs forced' : f.forced === -1 ? 'shorts forced' : none('the alarm names no forced side'),
          mode: MODE_WORDS[f.mode] || f.mode || none('the alarm names no kind'),
          size: sz || none('the alarm stored no size'), S: f.S,
          line: f.alarm === 'A01' && f.bar_or_kP != null ? usd(f.bar_or_kP) : none('only A01 stores its line'), kP: f.bar_or_kP,
          note: f.warm_up ? 'warm-up (first 2 h)' : none('not in its warm-up'),
          after: f.compute_us ? (f.compute_us - f.as_of_us) / 1e6 : null,
          _new: isNew, _title: f.card || '' };
      }),
      row_class: function (r) { return r._new ? 'll-new' : null; }, row_title: function (r) { return r._title; } };
  }
  function cellValue(x) {                                             // a stored record [as_of, value, known, stale, why] -> its value or its word
    if (!x) return { word: 'NOT_YET', show: 'not yet', why: 'no value of this metric for this coin yet' };
    if (x[1] == null) return { word: 'ABSENT', show: 'empty', why: x[4] || 'the live layer stored no value' };
    return x[1];
  }
  function headTitle(k, n) { return k + (n.unit ? ' · ' + n.unit : '') + '\n' + (n.meaning || '') + '\nname from: ' + (n.source || ''); }
  function matrixSpec(coins, groups, latest, names, fastVal, from) {    // every coin x every metric shown; groups = [{label, keys}] as shown
    var cols = [{ key: 'coin', name: 'coin', cell_class: function () { return 'coin'; } }], heads = [{ head: '', span: 1 }];
    (groups || []).forEach(function (g) {
      heads.push({ head: g.label, span: g.keys.length });
      g.keys.forEach(function (k) { var n = names[k] || {}; cols.push({ key: k, name: n.name || 'not named: ' + k, kind: 'number', head_title: headTitle(k, n) }); });
    });
    return { read_from: from || '', maxH: 0, columns: cols, groups: heads,
      rows: (coins || []).map(function (c) {
        var o = { coin: c };
        (groups || []).forEach(function (g) {
          g.keys.forEach(function (k) {
            if (k.indexOf('NOW.') === 0) { var v = fastVal ? fastVal(c, k) : null; o[k] = v == null || v === -Infinity ? { word: 'NOT_YET', show: 'not read yet', why: 'the recorder\'s value is read every 3 s' } : v; }
            else o[k] = cellValue((latest[c] || {})[k]);
          });
        });
        return o;
      }) };
  }
  /* THE COIN'S METRIC CHART on the kit's one time chart (UI2 V2.27, refactor R5): the stored
     points of one metric for one coin on the open day ([as_of_us, value], value null = no stored value: the line breaks there), the
     metric's plain name and unit in the legend, the files it was read from on the legend's hover. Pure: the answer in, the spec out. */
  function chartSpec(key, s, names) {
    var n = (names || {})[key] || {};
    return { time: 'us', seconds: true, height: 320,
             series: [{ id: key, name: n.name || key, kind: 'line', role: 'tape', points: (s && s.points) || [], unit: n.unit || '',
                        prov: { read_from: ((s && s.read_from) || []).join(', ') } }] };
  }
  return { fireSpec: fireSpec, matrixSpec: matrixSpec, cellValue: cellValue, fireKey: fireKey, hms: hms, usd: usd, sizeOf: sizeOf, ALARM_WORDS: ALARM_WORDS, MODE_WORDS: MODE_WORDS,
           chartSpec: chartSpec };
})();
if (typeof module !== 'undefined' && module.exports) { module.exports = LIVE_TAB; }

(function () {
  if (typeof window === 'undefined' || !window.U2) { return; }
  var el = U2.el, POLL_MS = 10000, FAST_MS = 3000;
  var ST = null;     // the page's state while it is open
  /* THE FAST LANE (the owner 21:10 Berlin: 'at least the price'): the live layer saves once a minute, the recorder about every second.
     These three columns come from the recorder every FAST_MS (u2_livefast.py), not from the live layer, and say so. */
  var NOWG = { id: 'now', label: 'Now, from the recorder (every 3 s)', keys: ['NOW.price', 'NOW.age', 'NOW.liq'] };
  var NOWN = { 'NOW.price': { name: 'price now', unit: 'price', source: 'the recorder (feed_v2), last trade with an amount; not a live layer metric',
                              meaning: 'the last trade price of the coin as the recorder wrote it, read every 3 s; ▲ ▼ = up or down since the last read' },
               'NOW.age': { name: 'trade age', unit: 's', source: 'the recorder (feed_v2)', meaning: 'seconds since that trade (exchange time)' },
               'NOW.liq': { name: 'last liquidation', unit: 'usd', source: 'the recorder (feed_v2), the last forced order; not a live layer metric',
                            meaning: 'the last liquidation of the coin: which side was forced, its dollars (average price x filled quantity) and how long ago' } };

  var CSS = '#ll-root .num{font-family:var(--mono);font-variant-numeric:tabular-nums;white-space:nowrap;text-align:right}'
    + '#ll-root table.ll-t{border-collapse:collapse;font-size:12.5px}'
    + '#ll-root table.ll-t td{height:28px;padding:0 .55em}'
    + '#ll-root table.ll-t th{white-space:nowrap;cursor:pointer;padding:.3em .55em;vertical-align:bottom}'
    + '#ll-root table.ll-t th.g{text-align:center;border-bottom:1px solid var(--line);cursor:default}'
    + '#ll-root table.ll-t td.coin{position:sticky;left:0;background:var(--card);font-weight:600;cursor:pointer;z-index:1}'
    + '#ll-root .ll-wrap{overflow:auto;max-height:70vh}'
    + '#ll-root .dtab-t td.coin{position:sticky;left:0;background:var(--card);font-weight:600;z-index:1} #ll-root .ll-wrap .dtab-t{width:auto;table-layout:auto}'
    + '#ll-root td.chg{outline:1px solid var(--accent);outline-offset:-2px}'
    + '#ll-root td.stale{color:var(--warn)}'
    + '#ll-root td.empty{color:var(--muted)}'
    + '#ll-root .ll-new{background:rgba(224,166,60,.13)}'
    + '#ll-root .ll-banner{border:1px solid var(--warn);color:var(--warn);border-radius:10px;padding:.6em 1em;margin:.6em 0;font-weight:600}'
    + '#ll-root .ll-ok{color:var(--good)} #ll-root .ll-bad{color:var(--crit);font-weight:600}'
    + '#ll-root .chip.on{border-color:var(--accent);color:var(--ink)}'
    + '#ll-chart{margin:.6em 0}';

  function css() { if (!document.getElementById('ll-css')) { var s = el('style'); s.id = 'll-css'; s.textContent = CSS; document.head.append(s); } }
  function hms(us) { if (us == null) return ''; return new Date(Number(us) / 1000).toISOString().slice(11, 19); }
  function age(us) { var s = Math.round((Date.now() * 1000 - Number(us)) / 1e6); return s < 0 ? '0 s' : s < 120 ? s + ' s' : Math.round(s / 60) + ' min'; }
  function fmt(v, unit) {
    if (v == null) return '–';
    var a = Math.abs(v);
    if (a === 0) return '0';
    if (unit === 'us') return (v / 1000).toFixed(0) + ' ms';
    if (a >= 1e5) return Math.round(v).toLocaleString('en-US');
    if (a >= 100) return v.toFixed(2);
    if (a >= 1) return v.toPrecision(6).replace(/\.?0+$/, '');
    if (a >= 1e-3) return v.toPrecision(4);
    return v.toExponential(3);
  }
  function word(cls, txt, title) { var s = el('span', 'word ' + cls, txt); if (title) s.title = title; return s; }

  // ---------------------------------------------------------------- the head: is the live layer alive, what does it say
  function head(p, box) {
    box.innerHTML = '';
    var m = p.meta || {}, wall = m.wall_ns ? m.wall_ns / 1000 : null;
    var silent = wall == null || (Date.now() * 1000 - wall) > 180e6;           // LAB1 S2 19:06:32Z: over 3 min = DOWN, never old numbers
    if (ST && ST.tableBox) { ST.tableBox.style.opacity = silent ? '.35' : ''; ST.fireBox.style.opacity = silent ? '.5' : ''; }
    if (silent) box.append(el('div', 'll-banner', '✖ LIVE LAYER DOWN: no new save for ' + (wall ? age(wall) : '?') + ' (it saves once a minute). '
      + 'The numbers below are its LAST values, from ' + (wall ? hms(wall) + ' UTC' : '?') + ', not live.'));
    var line = el('div');
    line.append(silent ? word('w-break', '✖ DOWN', 'its last save is more than 3 min old: it saves once a minute')
                       : word('w-have', '● LIVE', 'the live layer saved a new minute less than 3 min ago'),
      ' The live layer is ' + (silent ? 'NOT saving' : 'running') + ': last save ', el('b', 'num', wall ? hms(wall) + ' UTC' : '?'),
      ' (' + (wall ? age(wall) : '?') + ' ago), ' + String((m.coins || []).length) + ' coins.');
    box.append(line);
    var sh = p.shadow || {}, bad = (sh.other || []).filter(function (l) { return /ALARM RAM|FAIL/.test(l); });
    bad.forEach(function (l) { box.append(el('div', 'll-bad', '⚠ ' + l)); });
    var det = el('details'), sm = el('summary', 'src', 'details: the live layer\'s own log'); sm.style.cursor = 'pointer'; det.append(sm); box.append(det);
    if (ST) ST.detOpen = ST.detOpen || false;
    if (ST && ST.detOpen) det.open = true; det.ontoggle = function () { if (ST) ST.detOpen = det.open; };
    box = det;
    if (sh.status) { var s = el('div', 'src', sh.status); s.title = 'the live layer\'s own status line, from ' + sh.read_from; box.append(s); }
    (sh.other || []).forEach(function (l) { box.append(el('div', 'src', l)); });
    var c = m.counts || {};
    box.append(el('div', 'src', 'engine ' + (m.version || '?') + ' · page checked ' + new Date().toISOString().slice(11, 19) + ' UTC · '
      + 'holes ' + (c.gaps || 0) + ' · late rows ' + (c.late_rows || 0) + ' · duplicate ids ' + (c.dup_ids || 0)
      + ' · liquidations received after their step ' + (c.liq_received_after_step || 0) + ' · open METRICS rows ' + ((p.alarms || {}).rows_open || 0)
      + ' · this page\'s read took ' + JSON.stringify(p.timing_s || {}) + (p.ran ? ' (fresh read ' + p.ran.s + ' s)' : '')));
  }

  // ---------------------------------------------------------------- the alarms, newest first
  var ALARM_WORDS = LIVE_TAB.ALARM_WORDS, usd = LIVE_TAB.usd, fireKey = LIVE_TAB.fireKey;   // V2.23: one definition, in LIVE_TAB
  function firesCard(p, box) {
    box.innerHTML = '';
    var fs = (p.fires || []).slice().sort(function (a, b) { return b.as_of_us - a.as_of_us; });
    var fresh = fs.filter(function (f) { return !ST.seen[fireKey(f)]; });
    if (ST.first) { fs.forEach(function (f) { ST.seen[fireKey(f)] = 1; }); fresh = []; }
    fresh.forEach(function (f) { ST.seen[fireKey(f)] = 1; ST.newKeys[fireKey(f)] = 1; ST.unread += 1; ST.newList.push(f); });
    if (ST.unread) {
      var b = el('div', 'll-banner', '⚑ ' + ST.unread + ' NEW ALARM' + (ST.unread > 1 ? 'S' : '') + ' since you looked: '
        + ST.newList.slice(-5).reverse().map(function (f) { return f.coin + ' ' + f.alarm + ' ' + (f.side === 1 ? '▲' : '▼') + ' ' + hms(f.as_of_us); }).join(' · ')
        + '  (click to mark seen)');
      b.style.cursor = 'pointer'; b.onclick = function () { ST.unread = 0; ST.newKeys = {}; ST.newList = []; document.title = 'Kuroko AI'; firesCard(p, box); };
      box.append(b); document.title = '(' + ST.unread + ') ⚑ ALARM · Kuroko AI';
    }
    var c = el('div', 'card'); c.append(el('h3', null, 'Alarms today: ' + fs.length));
    var per = {}; fs.forEach(function (f) { var k = ALARM_WORDS[f.alarm] || f.alarm; per[k] = (per[k] || 0) + 1; });
    c.append(el('div', 'src', Object.keys(per).length ? Object.keys(per).sort().map(function (k) { return k + ': ' + per[k]; }).join(' · ')
      : 'no fire yet today (the live layer runs the alarms C0, A01 and A02; a cold start waits out each alarm\'s warm-up first)'));
    if (fs.length) {                                                      // V2.23 (refactor R5): the kit's one table; a row opens its coin
      var spec = LIVE_TAB.fireSpec(fs.slice(0, 200), ST.newKeys, ST.readFrom);
      spec.on_row = function (r) { openCoin(r.coin, 'PRICE.px'); };
      var w = el('div'); U2C.table(w, spec); c.append(w);
      if (fs.length > 200) c.append(el('div', 'src', 'the newest 200 of ' + fs.length));
    }
    c.append(el('div', 'src', 'warm-up = the alarm fired in its first 2 hours after a start, while it is still learning the coin · click a row for the coin'));
    box.append(c);
  }

  // ---------------------------------------------------------------- every coin x every metric
  function keysShown() { var out = []; ST.groups.forEach(function (g) { if (ST.on[g.id]) out = out.concat(g.keys.map(function (k) { return [g, k]; })); }); return out; }
  function cellText(td, x, unit) {
    td.className = 'num'; td.title = '';
    if (!x) { td.textContent = ''; return; }
    var v = x[1]; td.textContent = fmt(v, unit) + (x[3] ? ' ·s' : '');
    if (v == null) td.className = 'num empty';
    if (x[3]) td.className = 'num stale';
    td.title = 'as of ' + hms(x[0]) + ' UTC · known ' + hms(x[2]) + (x[3] ? ' · STALE (its stream was behind)' : '') + (x[4] ? ' · ' + x[4] : '');
  }
  function drawTable() {                                             // V2.23 (refactor R5): the kit's one table; the cells stay the page's to change in place
    var box = ST.tableBox; box.innerHTML = '';
    var shown = keysShown(), coins = ST.coins.filter(function (c) { return !ST.q || c.toLowerCase().indexOf(ST.q) >= 0; });
    var groups = []; shown.forEach(function (gk) { var g = groups[groups.length - 1]; if (!g || g.id !== gk[0].id) groups.push(g = { id: gk[0].id, label: gk[0].label, keys: [] }); g.keys.push(gk[1]); });
    var spec = LIVE_TAB.matrixSpec(coins, groups, ST.latest, ST.names, fastVal, ST.readFrom);
    ST.cells = {};
    spec.cell_ref = function (td, r, k) {
      if (k === 'coin') { td.title = 'every metric of ' + r.coin + ', with its chart'; return; }
      ST.cells[r.coin + '|' + k] = td;
      var x = (ST.latest[r.coin] || {})[k];
      if (k.indexOf('NOW.') !== 0 && x && x[1] != null) cellText(td, x, (ST.names[k] || {}).unit);   // the page's own print of a value (units, ·s)
    };
    spec.on_row = function (r) { openCoin(r.coin); };
    var w = el('div', 'll-wrap'); box.append(w); U2C.table(w, spec); fastCells();
    box.append(el('div', 'src', coins.length + ' coins \u00d7 ' + shown.length + ' metrics \u00b7 \u00b7s = stale (the stream was behind when the step closed) \u00b7 '
      + 'hover a cell for its time and reason, a heading for its meaning and where its name comes from \u00b7 click a row for the coin \u00b7 from ' + ST.readFrom));
  }
  function patchTable(lat) {
    var n = 0;
    Object.keys(ST.cells).forEach(function (ck) {
      var i = ck.indexOf('|'), c = ck.slice(0, i), k = ck.slice(i + 1), x = (lat[c] || {})[k], o = (ST.latest[c] || {})[k];
      if (JSON.stringify(x) === JSON.stringify(o)) return;
      var td = ST.cells[ck]; cellText(td, x, (ST.names[k] || {}).unit); td.classList.add('chg'); n += 1;
    });
    setTimeout(function () { Object.keys(ST.cells).forEach(function (ck) { ST.cells[ck].classList.remove('chg'); }); }, 2500);
    return n;
  }
  function controls(box) {
    box.innerHTML = '';
    var line = el('div');
    ST.groups.forEach(function (g) {
      var c = el('span', 'chip' + (ST.on[g.id] ? ' on' : ''), (ST.on[g.id] ? '☑ ' : '☐ ') + g.label + ' (' + g.keys.length + ')');
      c.onclick = function () { ST.on[g.id] = !ST.on[g.id]; controls(box); drawTable(); }; line.append(c);
    });
    var q = el('input', 'search'); q.placeholder = 'find a coin'; q.value = ST.q || ''; q.style.marginLeft = '.6em';
    q.oninput = function () { ST.q = q.value.trim().toLowerCase(); drawTable(); }; line.append(q);
    box.append(line);
  }

  // ---------------------------------------------------------------- one coin: every metric, and a chart that grows
  function chartOf(d, coin, key) {                                    // V2.27 (R5): the kit's one time chart, U2C.timeChart (was the library called here)
    var box = el('div'); box.id = 'll-chart'; var info = el('div', 'src', 'reading…'); d.append(info, box);
    ST.chart = { coin: coin, key: key, last: 0, info: info, day: null };
    fetch('/api/livelayerseries/?c=' + encodeURIComponent(coin) + '&m=' + encodeURIComponent(key)).then(function (r) { return r.json(); }).then(function (s) {
      if (!ST || !ST.chart || ST.chart.key !== key || ST.chart.coin !== coin) return;
      if (s.card) { info.textContent = s.card.word + ': ' + s.card.why; return; }
      var tc = U2C.timeChart(box, LIVE_TAB.chartSpec(key, s, ST.names));
      ST.chart.tc = tc; ST.chart.obj = tc; ST.chart.series = true; ST.chart.day = s.day;
      ST.chart.last = s.points.length ? s.points[s.points.length - 1][0] : 0;
      info.textContent = s.points.length + ' values of ' + key + ' for ' + coin + ' on ' + s.day + ' (UTC), as the live layer stored them; it grows each minute · from '
        + (s.read_from || []).map(function (p) { return p.split('/').slice(-3).join('/'); }).join(', ');
    });
  }
  function growChart() {
    var c = ST && ST.chart; if (!c || !c.series) return;
    if (!document.getElementById('drawer').classList.contains('open')) { c.obj.remove(); ST.chart = null; return; }   // closed: no more asks
    fetch('/api/livelayerseries/?c=' + encodeURIComponent(c.coin) + '&m=' + encodeURIComponent(c.key) + '&since=' + c.last).then(function (r) { return r.json(); }).then(function (s) {
      if (!ST || ST.chart !== c) return;
      if (s.day !== c.day) { c.obj.remove(); var d = c.info.parentNode; c.info.remove(); d.querySelector('#ll-chart').remove(); chartOf(d, c.coin, c.key); return; }
      c.tc.grow(c.key, s.points);                                     // the kit skips a second at or before the last drawn one
      if (s.points.length) c.last = s.points[s.points.length - 1][0];
    });
  }
  function openCoin(coin, key) {
    var lat = ST.latest[coin] || {};
    key = key || (lat['PRICE.px'] ? 'PRICE.px' : Object.keys(lat)[0]);
    ST.dcoin = coin; ST.dcells = {};
    U2.drawer.open(function (d) {
      d.append(el('h3', null, coin + ': every metric of the live layer, newest value'));
      var pick = el('div'); d.append(pick);
      var holder = el('div'); d.append(holder);
      function show(k) { if (ST.chart && ST.chart.obj) ST.chart.obj.remove(); ST.chart = null; holder.innerHTML = ''; holder.append(el('div', null, (ST.names[k] || {}).name || k)); chartOf(holder, coin, k); holder.scrollIntoView({ block: 'start' }); }
      ST.groups.forEach(function (g) {                                     // V2.23 (refactor R5): one kit table per group
        if (g.id === 'now') return;                                          // the recorder's columns are not the layer's metrics
        var host = el('div'); d.append(host);
        U2C.table(host, { title: g.label, read_from: ST.readFrom, maxH: 0,
          columns: [{ key: 'metric', name: 'metric', node: function (r) {
                       var a = el('a', null, r.metric), n = ST.names[r.k] || {};
                       a.href = 'javascript:void(0)'; a.title = r.k + (n.unit ? ' \u00b7 ' + n.unit : '') + '\n' + (n.meaning || '') + (n.read_as ? '\n' + n.read_as : '') + '\nclick: its chart';
                       a.onclick = function () { show(r.k); }; return a; } },
                    { key: 'value', name: 'value', kind: 'number' }, { key: 'asof', name: 'as of', unit: 'UTC', kind: 'time' },
                    { key: 'from', name: 'name from', cell_class: function () { return 'src'; } }],
          rows: g.keys.map(function (k) {
            var x = lat[k], n = ST.names[k] || {};
            return { k: k, metric: n.name || k, value: LIVE_TAB.cellValue(x), asof: x ? hms(x[0]) : { word: 'NOT_YET', show: 'not yet', why: 'no value yet' },
                     from: n.source || { word: 'HAVE', show: 'not named', why: 'no name source for ' + k } };
          }),
          cell_ref: function (td, r, key) {
            if (key === 'value') { (ST.dcells[r.k] = ST.dcells[r.k] || [])[0] = td; var x = lat[r.k]; if (x && x[1] != null) cellText(td, x, (ST.names[r.k] || {}).unit); }
            if (key === 'asof') (ST.dcells[r.k] = ST.dcells[r.k] || [])[1] = td;
          } });
      });
      show(key);
    });
  }

  // ---------------------------------------------------------------- the fast lane
  function fastVal(c, k) {
    var f = ST.fast || {}, p = (f.price || {})[c], q = (f.liq || {})[c];
    if (k === 'NOW.price') return p && p[0] != null ? p[0] : -Infinity;
    if (k === 'NOW.age') return p ? -p[1] : -Infinity;
    return q && q[1] != null ? q[1] : -Infinity;
  }
  function fastCells() {
    var f = ST.fast || {}, nowMs = Date.now();
    ST.coins.forEach(function (c) {
      var tp = ST.cells[c + '|NOW.price'], ta = ST.cells[c + '|NOW.age'], tl = ST.cells[c + '|NOW.liq'];
      var p = (f.price || {})[c], q = (f.liq || {})[c];
      if (tp) {
        var old = ST.prev[c], arrow = !p || old == null || p[0] === old ? '' : (p[0] > old ? '▲ ' : '▼ ');
        tp.className = 'num'; tp.textContent = p ? arrow + fmt(p[0], 'price') : '';
        if (!p) tp.append(U2C.wordChip({ word: 'NOT_YET', show: 'not read yet', why: 'no trade of this coin read from the recorder yet (every 3 s)' }));   // V2.23: a named word
        tp.title = p ? 'trade at ' + hms(p[1] * 1000) + ' UTC, from the recorder' : 'no trade read yet';
      }
      if (ta) { ta.className = 'num'; ta.textContent = p ? Math.max(0, (nowMs - p[1]) / 1000).toFixed(0) + ' s' : ''; if (!p) ta.append(U2C.wordChip({ word: 'NOT_YET', show: 'not read yet', why: 'no trade read yet' })); }
      if (tl) {
        tl.className = 'num';
        tl.textContent = q ? (q[0] === 'SELL' ? '▼ longs ' : '▲ shorts ') + usd(q[1]) + ' · ' + age(q[2] * 1000) + ' ago' : '';
        if (!q) tl.append(U2C.wordChip({ word: 'HAVE', show: 'none', why: 'no liquidation of this coin read since the page opened the hour' }));
        tl.title = q ? (q[0] === 'SELL' ? 'longs forced (a SELL order)' : 'shorts forced (a BUY order)') + ' at ' + hms(q[2] * 1000) + ' UTC' : 'no liquidation of this coin read since the page opened the hour';
      }
    });
  }
  function fastPoll() {
    if (!ST || location.pathname.indexOf('/livelayer/') !== 0) return;
    if (document.hidden || !ST.on.now) { ST.ftimer = setTimeout(fastPoll, FAST_MS); return; }
    fetch('/api/livelayerfast/').then(function (r) { return r.json(); }).then(function (f) {
      if (!ST) return;
      Object.keys(ST.fast.price || {}).forEach(function (c) { ST.prev[c] = ST.fast.price[c][0]; });
      ST.fast = f; fastCells();
      ST.fastNote.textContent = f.err ? '⚠ prices: ' + f.err : '';
    }).catch(function () { }).then(function () { if (ST) { clearTimeout(ST.ftimer); ST.ftimer = setTimeout(fastPoll, FAST_MS); } });
  }

  // ---------------------------------------------------------------- the loop
  function apply(p) {
    var n = patchTable(p.latest || {});
    var newCoins = (p.coins || []).join() !== ST.coins.join() || JSON.stringify(p.groups.map(function (g) { return g.keys; })) !== JSON.stringify(ST.groups.slice(1).map(function (g) { return g.keys; }));
    ST.latest = p.latest || {}; ST.names = Object.assign({}, p.names || {}, NOWN); ST.snap = p.snap_id;
    if (newCoins) { var on = ST.on; ST.coins = p.coins || []; ST.groups = [NOWG].concat(p.groups || []); ST.groups.forEach(function (g) { if (!(g.id in on)) on[g.id] = true; }); controls(ST.ctlBox); drawTable(); }
    head(p, ST.headBox); firesCard(p, ST.fireBox); growChart();
    if (ST.dcoin && document.getElementById('drawer').classList.contains('open')) {           // the open coin's list moves too
      Object.keys(ST.dcells || {}).forEach(function (k) { var x = (ST.latest[ST.dcoin] || {})[k], c = ST.dcells[k]; cellText(c[0], x, (ST.names[k] || {}).unit); c[1].textContent = x ? hms(x[0]) : ''; });
    }
    ST.note.textContent = 'Prices: every 3 s, from the recorder. Everything else: once a minute, from the live layer (' + n + ' values changed at ' + new Date().toISOString().slice(11, 19) + ' UTC). Click a coin for all its numbers and a chart.';
  }
  function poll() {
    if (!ST || location.pathname.indexOf('/livelayer/') !== 0) { ST = null; return; }
    if (document.hidden) { ST.timer = setTimeout(poll, POLL_MS); return; }          // a hidden tab asks for nothing
    fetch('/api/livelayer/?v=' + encodeURIComponent(ST.snap || '')).then(function (r) { return r.json(); }).then(function (p) {
      if (!ST) return;
      if (p.same) { var c = ST.headBox.querySelector('div'); if (c && ST.lastP) head(ST.lastP, ST.headBox); }
      else if (p.latest) { ST.lastP = p; apply(p); }
      else if (p.card) { ST.headBox.prepend(el('div', 'll-bad', p.card.word + ': ' + p.card.why)); }
    }).catch(function (e) { if (ST) ST.note.textContent = 'the last check failed: ' + e + ' (trying again)'; })
      .then(function () { if (ST) { clearTimeout(ST.timer); ST.timer = setTimeout(poll, POLL_MS); } });
  }

  function render(p, m) {
    if (ST && ST.timer) clearTimeout(ST.timer); if (ST && ST.ftimer) clearTimeout(ST.ftimer);
    css(); m.innerHTML = '';
    var root = el('div'); root.id = 'll-root'; m.append(root);
    var sub = el('div', 'sub', 'Every coin, every number and every alarm of the live layer, as it runs, in one table. '); sub.title = p._sub || '';
    var go = el('a', null, '← back to the chart'); go.href = '/live/'; go.style.fontWeight = '600'; sub.append(go);
    root.append(el('h2', null, 'Live table'), sub);
    if (p.card) { root.append(el('div', 'card', p.card.word + ': ' + p.card.why)); return; }
    ST = { snap: p.snap_id, latest: p.latest || {}, names: Object.assign({}, p.names || {}, NOWN), coins: p.coins || [], groups: [NOWG].concat(p.groups || []), on: {}, fast: { price: {}, liq: {} }, prev: {}, seen: {}, newKeys: {},
           unread: 0, newList: [], first: true, readFrom: p.read_from, lastP: p };
    ST.groups.forEach(function (g) { ST.on[g.id] = true; });
    ST.headBox = el('div', 'card'); ST.fireBox = el('div'); ST.ctlBox = el('div'); ST.tableBox = el('div', 'card'); ST.note = el('div', 'src'); ST.fastNote = el('div', 'src');
    root.append(ST.headBox, ST.fireBox, ST.ctlBox, ST.note, ST.fastNote, ST.tableBox);
    head(p, ST.headBox); firesCard(p, ST.fireBox); ST.first = false; controls(ST.ctlBox); drawTable();
    ST.note.textContent = 'Prices: every 3 s, from the recorder. Everything else: once a minute, from the live layer. Click a coin for all its numbers and a chart.';
    ST.timer = setTimeout(poll, POLL_MS); fastPoll();
  }
  U2.register('/livelayer/', render);
})();
