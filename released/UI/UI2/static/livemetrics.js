/* static/livemetrics.js -- THE LIVE METRICS TAB (UI2 V2.35, UI seat, 2 Nov 2026). U2M: pure specs for the kit's one table (verify/live_metrics_v1), then the page.
   Every number comes from the server's reader; a late value says so in a word and a symbol, not by colour alone. */
var U2M = window.U2M = (function () {
  function none(why, show) { return { word: 'HAVE', show: show || 'none', why: why }; }
  function hms(us) { return us == null ? '' : new Date(Number(us) / 1000).toISOString().slice(11, 19); }
  function cadenceWords(s) { return s == null ? none('METRICS_V1 does not list this code: no cadence is known, so it is never called late', 'not listed') : s >= 60 ? (s / 60) + ' min' : s + ' s'; }
  function stateWords(st) { return st === 'LATE' ? '⚠ LATE' : st === 'ON_TIME' ? '✓ on time' : none('no cadence to judge it by', 'not judged'); }
  function tone(st) { return st === 'LATE' ? 'crit' : null; }
  function codeSpec(rows, from, onCode, test) {
    return { title: test ? '' : 'Live layer metrics',   /* V2.63: no title band on the tab */ read_from: from || '', maxH: 0,
      none: { word: 'NOT_YET', show: 'no metrics', why: 'No metric in the part of the export that was read.' },
      columns: [{ key: 'nm', name: 'name', filter: true },   /* V2.62: no metric column, the name in words; the code only in the hover */ { key: 'cad', name: 'cadence', order: 'cadence_s' }, { key: 'st', name: 'now', tone: function (r) { return tone(r.state); }, order: 'state' },
                { key: 'since_arrival_s', name: 'since last arrival', unit: 's', kind: 'number', digits: 1 }, { key: 'age_s', name: 'age of newest', unit: 's', kind: 'number', digits: 1 }, { key: 'at', name: 'newest', unit: 'UTC', order: 'newest_as_of_us' }, { key: 'coins', name: 'coins', kind: 'number', digits: 0 }, { key: 'coins_late', name: 'coins late', kind: 'number', digits: 0 },
                { key: 'missed', name: 'missed ticks', kind: 'number', digits: 0 }, { key: 'seen_every_s', name: 'seen every', unit: 's', kind: 'number', digits: 1 }, { key: 'delay_p50_s', name: 'known after, median', unit: 's', kind: 'number', digits: 2 }, { key: 'delay_max_s', name: 'known after, worst', unit: 's', kind: 'number', digits: 2 }, { key: 'empty', name: 'empty values', kind: 'number', digits: 0 }/* V2.65: no compute column */],
      rows: (rows || []).map(function (r) {
        return { code: r.code, nm: r.name ? String(r.name).replace(/_/g, ' ') : none('no name in METRICS_V1 or the context list: ' + r.code, 'no name'), cad: cadenceWords(r.cadence_s), cadence_s: r.cadence_s, st: stateWords(r.state), state: r.state, since_arrival_s: r.since_arrival_s, age_s: r.age_s, at: hms(r.newest_as_of_us), newest_as_of_us: r.newest_as_of_us,
          coins: r.coins, coins_late: r.cadence_s == null ? none('not judged') : r.coins_late, missed: r.missed == null ? none('not judged') : r.missed, seen_every_s: r.seen_every_s == null ? none('one value only in the part read', 'once') : r.seen_every_s,
          delay_p50_s: r.delay_p50_s, delay_max_s: r.delay_max_s, empty: r.empty, _why: Object.keys(r.empty_why || {}).map(function (k) { return k + ' ' + r.empty_why[k]; }).join(', '), compute_ms: r.compute_ms, compute: r.compute_ms == null ? { word: 'HAVE', show: 'see compute table', why: 'compute time is published per producer, not per metric' } : r.compute_ms };
      }), row_title: function (r) { return r.code + (r._why ? '\nempty: ' + r._why : ''); }, on_row: onCode ? function (r) { onCode(r.code); } : null };
  }
  function coinSpec(code, rows, from, nm) {
    return { title: (nm ? String(nm).replace(/_/g, ' ') : code) + ': newest value per coin', read_from: from || '', maxH: 0,
      none: { word: 'HAVE', show: 'none', why: 'No value of this metric in the part of the export that was read.' },
      columns: [{ key: 'coin', name: 'coin', filter: true }, { key: 'dir', name: 'side' }, { key: 'setting', name: 'setting' }, { key: 'value', name: 'value', kind: 'number' }, { key: 'at', name: 'as of', unit: 'UTC', order: 'as_of_us' }, { key: 'age_s', name: 'age', unit: 's', kind: 'number', digits: 1 },
                { key: 'delay_s', name: 'known after', unit: 's', kind: 'number', digits: 2 }, { key: 'st', name: 'now', tone: function (r) { return tone(r.state); }, order: 'state' }, { key: 'data', name: 'input' }],
      rows: (rows || []).map(function (r) {
        return { coin: r.coin, dir: r.side === 1 ? '▲ up' : r.side === -1 ? '▼ down' : none('no side'), setting: r.setting || none('no setting'), value: r.value == null ? { word: 'ABSENT', show: r.empty_reason || 'no value', why: r.empty_reason ? 'the producer says ' + r.empty_reason : 'the export wrote NaN' } : r.value, at: hms(r.as_of_us), as_of_us: r.as_of_us, age_s: r.age_s, delay_s: r.delay_s,
          st: stateWords(r.state), state: r.state, data: r.stale ? '⚠ stale' : none('its input stream was not behind') };
      }) };
  }
  function computeSpec(rows, from) {
    return { title: 'Compute time per tick, by producer', read_from: from || '', maxH: 0, none: { word: 'NOT_YET', show: 'none', why: 'No compute time file yet.' },
      columns: [{ key: 'producer', name: 'producer' }, { key: 'newest_ms', name: 'newest', unit: 'ms', kind: 'number', digits: 1 }, { key: 'median_ms', name: 'median', unit: 'ms', kind: 'number', digits: 1 }, { key: 'worst_ms', name: 'worst', unit: 'ms', kind: 'number', digits: 1 }, { key: 'n', name: 'ticks read', kind: 'number', digits: 0 }],
      rows: rows || [] };
  }
  function clockSpec(rows, from) {
    return { title: 'All producers of one tick together (target under 100 ms, ceiling 1 s)', read_from: from || '', maxH: 0, none: { word: 'NOT_YET', show: 'none', why: 'No compute time file yet.' },
      columns: [{ key: 'clock', name: 'tick' }, { key: 'newest_ms', name: 'newest', unit: 'ms', kind: 'number', digits: 1 }, { key: 'median_ms', name: 'median', unit: 'ms', kind: 'number', digits: 1 }, { key: 'worst_ms', name: 'worst', unit: 'ms', kind: 'number', digits: 1 }, { key: 'over_100ms', name: 'over 100 ms', kind: 'number', digits: 0 }, { key: 'over_1s', name: 'over 1 s', kind: 'number', digits: 0, tone: function (r) { return r.over_1s ? 'crit' : null; } }, { key: 'n', name: 'ticks read', kind: 'number', digits: 0 }],
      rows: rows || [] };
  }
  function inputWords(i) { return 'LIVE4 inputs, top 52 coins. ' + i.late + ' late · ' + i.on_time + ' on time · ' + i.missed + ' missed ticks in the part read. A restart stops it for a few minutes.'; }
  function headWords(p) { return p.late + ' late · ' + p.on_time + ' on time · ' + p.no_cadence + ' with no cadence listed · read the last ' + (p.tail_bytes / 1e6) + ' MB of the export; a metric with no value there is not listed'; }
  function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  var TIMER = null, CODE = null, STORE = null, VIEW = { a: {}, b: {}, i: {} };
  function keep(spec, v) {                                            // the reader's sort and filters survive the 5 s redraw
    spec.sortKey = v.sortKey; spec.sortDir = v.sortDir; spec.filters = v.filters || {};
    spec.onsort = function (k, d) { v.sortKey = k; v.sortDir = d; }; spec.onfilter = function (f) { v.filters = f; };
    return spec;
  }
  function swap(host, spec) { var w = el('div'); U2C.table(w, spec); host.replaceChildren(w); }   // drawn first, so the page keeps its scroll
  function page(p, m) {
    m.textContent = ''; m.className = 'lm-main';                     // V2.64: full width
    m.append(el('h1', null, 'Live metrics'), el('div', 'sub', p._sub || ''));
    var head = el('div', 'stat'), ct = el('div', 'note', 'Compute time per tick of the live layer: not published yet.'), ib = el('div', 'card'), itx = el('div', 'stat'), ii = el('div'), ic = el('div'), ip = el('div'), a = el('div', 'card'), b = el('div', 'card');
    ib.append(itx, ii, ic, ip);   // V2.48: no TEST label
    m.append(ib, b, head, ct, a);
    function pick(c) { CODE = c; STORE = null; ask(); }
    function pickI(c) { CODE = c; STORE = 'inputs'; ask(); }
    function draw(x) {
      head.textContent = headWords(x);
      (x.cards || []).forEach(function (c) { head.append(' ', U2C.wordChip(c)); });
      var I = x.inputs;
      if (!I) ib.hidden = true;
      else {
        ib.hidden = false;
        itx.textContent = I.card ? (I.card.show || I.card.word) + ': ' + I.card.why : '';   /* V2.63: no 'LIVE4 inputs, top 52 coins ...' line; a card still says why */
        var rf = (I.read_from || []).join(' '), tk = I.ticks || {};
        swap(ii, keep(codeSpec(I.codes, rf, pickI, true), VIEW.i));
        swap(ic, clockSpec(tk.clocks, tk.read_from)); swap(ip, computeSpec(tk.producers, tk.read_from));
      }
      swap(a, keep(codeSpec(x.codes, (x.read_from || []).join(' '), pick), VIEW.a));
      if (x.code) swap(b, keep(coinSpec(x.code, x.coins, (x.read_from || []).join(' '), x.code_name), VIEW.b)); else b.replaceChildren(el('div', 'note', 'Click a metric to see its newest value per coin.'));
    }
    function ask() { fetch('/api/livemetrics/' + (CODE ? '?code=' + encodeURIComponent(CODE) + (STORE ? '&store=' + STORE : '') : '')).then(function (r) { return r.json(); }).then(draw).catch(function () { }); }
    draw(p);
    if (TIMER) clearInterval(TIMER);
    TIMER = setInterval(function () { if (location.pathname.indexOf('/livemetrics/') !== 0) { clearInterval(TIMER); return; } if (!document.hidden) ask(); }, 5000);
  }
  return { keep: keep, computeSpec: computeSpec, clockSpec: clockSpec, inputWords: inputWords, codeSpec: codeSpec, coinSpec: coinSpec, cadenceWords: cadenceWords, stateWords: stateWords, headWords: headWords, page: page };
})();
if (window.U2) U2.register('/livemetrics/', U2M.page);
