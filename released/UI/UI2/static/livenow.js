/* static/livenow.js -- THE NEW LIVE METRICS ON THE LIVE TAB (UI2 V2.38, UI seat, 3 Nov 2026). U2N: pure specs for the kit's one table (verify/live_now_v1), then the section. A one-line strip under the Live tab's heading says what
   there is and links down; under the chart, this coin's metrics and the market's, each grouped: a group's row opens its metrics. Everything is TEST while
   LIVE4's trial runs. Nothing computed here: values, ages and late flags come from /api/livenow/. The chart is not touched. */
var U2N = window.U2N = (function () {
  function none(why, show) { return { word: 'HAVE', show: show || 'none', why: why }; }
  function hms(us) { return us == null ? '' : new Date(Number(us) / 1000).toISOString().slice(11, 19); }
  function cad(s) { return s == null ? none('no cadence known for this code', 'not listed') : s >= 60 ? (s / 60) + ' min' : s + ' s'; }
  function stateWords(st) { return st === 'LATE' ? '⚠ LATE' : st === 'ON_TIME' ? '✓ on time' : none('no cadence to judge it by', 'not judged'); }
  function tone(st) { return st === 'LATE' ? 'crit' : null; }
  function groupSpec(title, groups, from, onGroup, picked) {
    return { title: title, read_from: from || '', maxH: 0, none: { word: 'NOT_YET', show: 'none', why: 'No new live metric here in the part of the files read.' },
      columns: [{ key: 'pick', name: 'open' }, { key: 'group', name: 'group' }, { key: 'n', name: 'metrics', kind: 'number', digits: 0 }, { key: 'late', name: 'late', kind: 'number', digits: 0, tone: function (r) { return r.late ? 'crit' : null; } }, { key: 'empty', name: 'empty values', kind: 'number', digits: 0 }],
      rows: (groups || []).map(function (g) { return { pick: g.group === picked ? '▾' : '▸', group: g.group, n: g.n, late: g.late, empty: g.empty }; }),
      on_row: onGroup ? function (r) { onGroup(r.group); } : null };
  }
  function metricSpec(title, rows, from) {
    return { title: title, read_from: from || '', maxH: 0, none: { word: 'HAVE', show: 'none', why: 'No metric in this group.' },
      columns: [{ key: 'name', name: 'name' }, { key: 'code', name: 'code' }, { key: 'value', name: 'value', kind: 'number', node: function (r) { return typeof r._word === 'string' ? el('span', null, r._word) : null; } }, { key: 'cad', name: 'cadence', order: 'cadence_s' },
                { key: 'st', name: 'now', tone: function (r) { return tone(r.state); }, order: 'state' }, { key: 'since_arrival_s', name: 'since last arrival', unit: 's', kind: 'number', digits: 1 },
                { key: 'at', name: 'as of', unit: 'UTC', order: 'as_of_us' }, { key: 'delay_s', name: 'known after', unit: 's', kind: 'number', digits: 2 }],
      rows: (rows || []).map(function (r) {
        return { name: r.name || none('no name in the register or the context list', 'no name'), code: r.code, value: typeof r.value === 'string' ? 0 : r.value == null ? { word: 'ABSENT', show: r.empty_reason || 'no value', why: r.empty_reason ? 'the producer says ' + r.empty_reason : 'NaN in the file' } : r.value,
          _word: typeof r.value === 'string' ? r.value : null, cad: cad(r.cadence_s), cadence_s: r.cadence_s, st: stateWords(r.state), state: r.state, since_arrival_s: r.since_arrival_s, at: hms(r.as_of_us), as_of_us: r.as_of_us, delay_s: r.delay_s };
      }) };
  }
  function stripWords(a) {
    if (!a || a.card) return 'New live metrics: ' + ((a && a.card && (a.card.show || a.card.word)) || 'not read yet');
    return 'New live metrics: ' + a.coin + ' ' + nOf(a, 'coin') + ' (' + a.coin_late + ' late) · market ' + nOf(a, 'market') + ' (' + a.market_late + ' late) · below the chart';
  }
  function gapWords(g) {                                              // V2.44: the minutes Live/live_inputs wrote nothing today, and why
    var rows = (g && g.rows) || [];
    if (!rows.length) return 'Gaps today: none written';
    return 'Gaps today (no value, never backfilled): ' + rows.map(function (r) { return String(r.from_utc || '').slice(11, 16) + ' to ' + String(r.to_utc || '').slice(11, 16) + ' UTC, ' + r.minutes + ' min (' + String(r.cause || '').split(' ').slice(0, 6).join(' ') + ')'; }).join(' · ');
  }
  function computeWords(a) {
    var out = [];
    Object.keys((a && a.stores) || {}).sort().forEach(function (k) {
      var c = (a.stores[k].clocks || []).filter(function (x) { return x.clock === '1 min tick'; })[0];
      if (c) out.push(k + ' ' + c.newest_ms + ' ms now, worst ' + c.worst_ms + ' ms, ' + c.over_1s + ' of ' + c.n + ' over 1 s');
    });
    return out.length ? 'Compute per 1 min tick (this hour): ' + out.join(' · ') : 'Compute per tick: not read';
  }
  var EVERY_MS = 30000;
  function nOf(a, k) { var n = a && a[k + '_n']; return n != null ? n : ((a && a[k + '_rows']) || []).length; }
  function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function swap(host, spec) { var w = el('div'); U2C.table(w, spec); host.replaceChildren(w); }
  function section(host, strip, coin, isHere) {
    var box = el('div', 'card'); box.id = 'u2n-new'; host.append(box);
    var head = el('div', 'stat'), gapl = el('div', 'note'), comp = el('div', 'note'), cg = el('div'), cm = el('div'), mg = el('div'), mm = el('div');
    var band = el('div'); band.append(el('b', null, 'New live metrics of Live/live_inputs.'));   // V2.48: no TEST label
    box.append(band, head, gapl, comp, cg, cm, mg, mm);
    var S = { c: null, m: null }, last = null;
    function draw(a) {
      last = a;
      if (strip) { strip.textContent = stripWords(a); }
      if (a.card) { head.textContent = (a.card.show || a.card.word) + ': ' + a.card.why; return; }
      var from = Object.keys(a.stores).map(function (k) { return (a.stores[k].read_from || []).join(' '); }).join(' ');
      head.textContent = a.coin + ': ' + nOf(a, 'coin') + ' metrics, ' + a.coin_late + ' late · market: ' + nOf(a, 'market') + ' metrics, ' + a.market_late + ' late · late = no new value a cadence + ' + a.allow_s + ' s after the last one';
      comp.textContent = computeWords(a);
      gapl.textContent = gapWords(a.gaps); gapl.title = ((a.gaps || {}).rows || []).map(function (r) { return r.cause; }).join('\n');
      swap(cg, groupSpec('This coin, ' + a.coin + ', by group (click a group)', a.coin_groups, from, function (g) { S.c = S.c === g ? null : g; draw(last); ask(); }, S.c));
      if (S.c) swap(cm, metricSpec(a.coin + ' · ' + S.c, a.coin_rows.filter(function (r) { return r.group === S.c; }), from)); else cm.replaceChildren();
      swap(mg, groupSpec('The market, by group (click a group)', a.market_groups, from, function (g) { S.m = S.m === g ? null : g; draw(last); ask(); }, S.m));
      if (S.m) swap(mm, metricSpec('Market · ' + S.m, a.market_rows.filter(function (r) { return r.group === S.m; }), from)); else mm.replaceChildren();
    }
    /* V2.48 (the lighter Live tab): only the rows of the open groups come (open=1; the counts stay), every 30 s, never while the
       tab is hidden; a group opened asks at once. Before: every row of every group (0.6 MB) every 5 s. */
    function ask() { fetch('/api/livenow/?coin=' + encodeURIComponent(coin) + '&open=1&cg=' + encodeURIComponent(S.c || '') + '&mg=' + encodeURIComponent(S.m || ''))
      .then(function (r) { return r.json(); }).then(draw).catch(function () { }); }
    ask();
    (function tick() { setTimeout(function () { if (!isHere()) return; if (!document.hidden) ask(); tick(); }, EVERY_MS); })();
  }
  return { nOf: nOf, EVERY_MS: EVERY_MS, gapWords: gapWords, groupSpec: groupSpec, metricSpec: metricSpec, stripWords: stripWords, computeWords: computeWords, section: section };
})();
