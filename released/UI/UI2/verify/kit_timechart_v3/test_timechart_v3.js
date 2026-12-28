/* test_timechart_v3.js (UI seat, 31 Oct 2026; UI2 V2.29 = v2's K1-K25 + K26-K31 for LIVE4's review UI-142041; v2 is in verify/archive):
   (V2.28: v1's K1-K15 + K16-K25 for what the kit learned for the market page's charts) the kit's time chart, U2C.timePoints / timeChart / chartLib.
   USE: node test_timechart_v3.js <static/u2chart.js>     exit 0 = every test PASS
   The kit is loaded whole with a stand-in page (createElement and friends) and a stand-in chart library that records every call,
   so the tests see exactly what the kit asks of Lightweight Charts. Planted data only; no store is read.
   K1  values kept exactly; null, '' and a word become whitespace (the line breaks), never a guessed value
   K2  time units: us and ms floor to the second, s stays
   K3  two rows in one second: the later is drawn and counted
   K4  a row back in time refuses the series (BREAK), nothing sorted, nothing drawn
   K5  candles: a whole row is a candle, a row missing a price is whitespace
   K6  a series with its own colour refuses the chart: BREAK card, the library never asked
   K7  no drawable value anywhere: the ABSENT card (or the spec's own), the library never asked
   K8  kinds and inks: line, step, histogram, candles; inks only from the palette or the series ramp
   K9  panes: each series in its pane, stretch factors applied, fitContent called
   K10 the readout: UTC time, stored value with dp and unit, "no stored value" on whitespace
   K11 grow: newer rows drawn with update(); older or equal rows skipped and counted
   K12 the library is loaded once from the versioned file, a failed load prints BREAK; the chart sheet is injected once
   K13 remove() removes the chart
   K14 refusals: unknown kind, unknown role, missing or repeated id
   K16 fmt prints the stored value (readout and price scale)   K17 scale left: its own scale, shown; an unknown scale refuses
   K18 inkBy: an ink per point by role; a non-role refuses the series   K19 width, marker false, read false, legend false
   K20 readLabel, readExtra, readLast   K21 fixed and rightOffset reach the library
   K22 pane titles at each pane's top; edge names at the last value, nudged apart   K23 the ladder: one bar per level and side
   K24 ref: a faint dashed rule at the level, no label; none without ref   K25 range: the scale reaches lo..hi; edgeName as a text
   K26 grow keeps the series' inkBy (must-fix 2)   K27 grow moves the last row the readout shows (readLast follows the new row)
   K28 grow moves an edge name to the grown last value   K29 inkBy without a role refuses (its legend swatch had no role, item 4)
   K30 a series index that is not a whole number (NaN, 1.5) refuses with BREAK, never throws (item 6)
   K31 a refused series keeps its word in the readout (item 3)
   K15 the break is real: the last point before a gap leaves on no ink (the library alone joins across whitespace, measured on
       5.2.1), a lone value is drawn as a dot, histograms and candles need no such help; the note counts each kind of absence */
var fs = require('fs');
var path = process.argv[2];
var src = fs.readFileSync(path, 'utf8');
var res = [], n = 0;
function t(name, fn) { try { fn(); res.push('PASS ' + name); n++; } catch (e) { res.push('FAIL ' + name + ' ' + (e && e.message)); } }
function eq(x, y, m) { if (JSON.stringify(x) !== JSON.stringify(y)) throw new Error((m || '') + ' ' + JSON.stringify(x) + ' != ' + JSON.stringify(y)); }
function ok(c, m) { if (!c) throw new Error(m || 'not true'); }

/* ── a stand-in page: enough of the DOM for the kit's el / legend / nothingHere / swatch ── */
function Node(tag) {
  this.tagName = tag; this.children = []; this.style = {}; this.attrs = {}; this.textContent = ''; this.className = ''; this.title = '';
}
Node.prototype.append = function () { for (var i = 0; i < arguments.length; i++) { var c = arguments[i]; if (c && typeof c === 'object') c.parentNode = this; this.children.push(c); } };
Node.prototype.appendChild = function (c) { this.append(c); return c; };
Node.prototype.setAttribute = function (k, v) { this.attrs[k] = String(v); };
Node.prototype.getAttribute = function (k) { return this.attrs[k]; };
Node.prototype.addEventListener = function () {};
Node.prototype.getBoundingClientRect = function () { return { top: 0, left: 0, width: 600, height: 300 }; };
Node.prototype.text = function () { return [this.textContent].concat(this.children.map(function (c) { return c && c.text ? c.text() : ''; })).join(' '); };
Node.prototype.find = function (pred) { var out = []; (function walk(x) { if (pred(x)) out.push(x); x.children.forEach(function (c) { if (c && c.children) walk(c); }); })(this); return out; };
var head = new Node('head');
global.document = { createElement: function (t) { return new Node(t); }, createElementNS: function (ns, t) { return new Node(t); }, head: head, body: new Node('body'),
  getElementById: function (id) { return head.find(function (x) { return x.id === id; })[0] || null; } };
global.window = global;
global.location = { href: 'http://x/day/', pathname: '/day/', search: '', origin: 'http://x' };
new Function(src)();                                          /* defines window.U2C */
var U = window.U2C, PAL = U.palette();

/* ── a stand-in chart library that records what the kit asks ── */
function fakeLib() {
  var L = { LineSeries: 'Line', HistogramSeries: 'Histogram', CandlestickSeries: 'Candlestick', charts: [] };
  L.createChart = function (box, opts) {
    var ch = { box: box, opts: opts, series: [], stretch: {}, fitted: 0, removed: false, scales: {}, sized: [] };
    ch.addSeries = function (type, o, pane) { var s = { type: type, o: o, pane: pane, data: null, updates: [] };
      s.setData = function (d) { s.data = d; }; s.update = function (p) { s.updates.push(p); };
      s.priceToCoordinate = function (v) { return 200 - v; };               /* a stand-in scale: y = 200 - value */
      s.lines = []; s.createPriceLine = function (o) { s.lines.push(o); };
      ch.series.push(s); return s; };
    ch.timeScale = function () { return { fitContent: function () { ch.fitted++; }, timeToCoordinate: function (t) { return t / 3600 * 10; },
                                          subscribeSizeChange: function (f) { ch.sized.push(f); } }; };
    ch.panes = function () { return [0, 1, 2, 3].map(function (i) { return { setStretchFactor: function (f) { ch.stretch[i] = f; },
      getHTMLElement: function () { return { getBoundingClientRect: function () { return { top: 100 * i }; } }; } }; }); };
    ch.priceScale = function (id, pane) { var k = id + ':' + (pane == null ? '' : pane); ch.scales[k] = ch.scales[k] || { o: null };
      return { applyOptions: function (o) { ch.scales[k].o = o; }, width: function () { return id === 'left' ? 40 : 60; } }; };
    ch.paneSize = function () { return { width: 500, height: 300 }; };
    ch.subscribeCrosshairMove = function (f) { ch.cross = f; };
    ch.remove = function () { ch.removed = true; };
    L.charts.push(ch); return ch;
  };
  return L;
}
function withLib(fn) { window.LightweightCharts = fakeLib(); try { return fn(window.LightweightCharts); } finally { delete window.LightweightCharts; } }
var W = function (w) { return { word: w, why: 'planted' }; };

t('K1 values kept, absences break the line', function () {
  var P = U.timePoints([{ t: 10, v: 1.5 }, { t: 11, v: null }, { t: 12, v: '' }, { t: 13, v: W('NOT_YET') }, { t: 14, v: { v: 2.25 } }, [15, '3']]);
  eq(P.data, [{ time: 10, value: 1.5, color: 'rgba(0,0,0,0)' }, { time: 11 }, { time: 12 }, { time: 13 }, { time: 14, value: 2.25 }, { time: 15, value: 3 }]);
  eq([P.drawn, P.gaps, P.words, P.alone, P.refused], [3, 2, { NOT_YET: 1 }, 1, null], 'the word is counted apart from the gaps');
  var Q = U.timePoints([[1, 'x']]); eq([Q.data, Q.words, Q.gaps], [[{ time: 1 }], { BREAK: 1 }, 0], 'a non-number is a BREAK word, never a 0');
});
t('K2 time units', function () {
  eq(U.timePoints([[1700000000123456, 1]], { time: 'us' }).data[0].time, 1700000000);
  eq(U.timePoints([[1700000000999, 1]], { time: 'ms' }).data[0].time, 1700000000);
  eq(U.timePoints([[1700000000, 1]]).data[0].time, 1700000000);
  eq(U.timePoints([[1, 1]], { time: 'h' }).refused.word, 'BREAK');
});
t('K3 one point per second, the later drawn', function () {
  var P = U.timePoints([[1000000, 1], [1500000, 2], [2000000, 3]], { time: 'us' });
  eq([P.data, P.sameSecond], [[{ time: 1, value: 2 }, { time: 2, value: 3 }], 1]);
});
t('K4 back in time refuses, never sorts', function () {
  var P = U.timePoints([[5, 1], [4, 2], [6, 3]]);
  eq([P.refused.word, P.data, P.drawn], ['BREAK', [], 0]); ok(/never sorts/.test(P.refused.why));
  var Q = U.timePoints([[1, 1], ['?', 2]]); eq(Q.refused.word, 'BREAK', 'a row without a time');
});
t('K5 candles', function () {
  var P = U.timePoints([{ t: 1, o: 1, h: 3, l: 0.5, c: 2 }, { t: 2, o: 2, h: 3, l: 1, c: null }, [3, 2, 4, 1, 3]], { kind: 'candles' });
  eq(P.data, [{ time: 1, open: 1, high: 3, low: 0.5, close: 2 }, { time: 2 }, { time: 3, open: 2, high: 4, low: 1, close: 3 }]);
  eq([P.drawn, P.gaps], [2, 1]);
});
t('K6 own colour refused', function () {
  withLib(function (L) {
    var host = new Node('div');
    var H = U.timeChart(host, { series: [{ id: 'a', name: 'A', role: 'tape', color: '#00ff00', points: [[1, 1]] }] });
    eq([L.charts.length, H.counts.refused], [0, 1]); ok(/own colour/.test(host.text()), 'the card says why');
  });
});
t('K7 nothing to draw: the word, no chart', function () {
  withLib(function (L) {
    var host = new Node('div');
    U.timeChart(host, { series: [{ id: 'a', points: [[1, null], [2, W('ABSENT')]] }] });
    eq(L.charts.length, 0); ok(/no stored value/.test(host.text()));
    var h2 = new Node('div'); U.timeChart(h2, { series: [], empty: { word: 'NOT_YET', why: 'the day has not started.' } });
    ok(/has not started/.test(h2.text()), 'the spec\'s own empty word');
  });
});
t('K8 kinds and inks', function () {
  withLib(function (L) {
    var host = new Node('div');
    U.timeChart(host, { series: [
      { id: 'l', kind: 'line', role: 'tape', points: [[1, 1], [2, 2]] }, { id: 's', kind: 'step', role: 1, points: [[1, 1]] },
      { id: 'h', kind: 'histogram', role: 'dim', signed: true, points: [[1, -1], [2, 2]] },
      { id: 'c', kind: 'candles', role: 'tape', points: [[1, 1, 2, 0, 1.5]] }] });
    var S = L.charts[0].series;
    eq(S.map(function (s) { return s.type; }), ['Line', 'Line', 'Histogram', 'Candlestick']);
    eq([S[0].o.color, S[0].o.lineType, S[0].o.lineStyle], [PAL.tape, 0, 0]);
    eq([S[1].o.lineType, S[1].o.lineStyle], [1, 2], 'step, and the ramp\'s dash 6 3 as dashed');
    eq(S[2].data.map(function (p) { return p.color; }), [PAL.bleed, PAL.money], 'signed bars');
    eq([S[3].o.upColor, S[3].o.downColor], [PAL.money, PAL.bleed]);
    var inks = {}; Object.keys(PAL).forEach(function (k) { inks[PAL[k]] = 1; });
    for (var i = 0; i < 8; i++) inks[U.seriesInk(i).ink] = 1;
    S.forEach(function (s) { ['color', 'upColor', 'downColor'].forEach(function (k) { if (s.o[k]) ok(inks[s.o[k]], s.o[k] + ' is not a kit ink'); }); });
    var lo = L.charts[0].opts; ok(inks[lo.layout.background.color] && inks[lo.layout.textColor], 'the frame inks are the palette\'s');
  });
});
t('K9 panes', function () {
  withLib(function (L) {
    U.timeChart(new Node('div'), { panes: [4, 1], series: [{ id: 'p', points: [[1, 1]] }, { id: 'v', kind: 'histogram', pane: 1, points: [[1, 5]] }] });
    var C = L.charts[0]; eq([C.series[0].pane, C.series[1].pane, C.stretch, C.fitted], [0, 1, { 0: 4, 1: 1 }, 1]);
  });
});
t('K10 the readout', function () {
  withLib(function (L) {
    var host = new Node('div');
    U.timeChart(host, { series: [{ id: 'a', name: 'BTC close', unit: 'USD', dp: 1, points: [[3600, 70000.04]], prov: { fold: 'the close', read_from: 'lab_days/x' } },
                                 { id: 'b', name: 'gap', points: [[3600, null], [3601, 1]] }] });
    var C = L.charts[0], read = host.find(function (x) { return x.className === 'tchart-read'; })[0];
    var sd = new Map(); sd.set(C.series[0], { time: 3600, value: 70000.04 }); sd.set(C.series[1], { time: 3600 });
    C.cross({ time: 3600, seriesData: sd });
    eq(read.textContent, '01:00:00 · BTC close 70000.0 USD · gap no stored value');
    var sd2 = new Map(); sd2.set(C.series[0], { time: 3600, value: -2.5 }); sd2.set(C.series[1], { time: 3600, value: -7 }); C.cross({ time: 3600, seriesData: sd2 });
    eq(read.textContent, '01:00:00 · BTC close \u22122.5 USD · gap \u22127', 'the minus is U+2212');
    ok(/the close · from lab_days\/x/.test(read.title), 'where it came from, on hover');
    C.cross({}); ok(/point at the chart/.test(read.textContent));
  });
});
t('K11 grow', function () {
  withLib(function (L) {
    var H = U.timeChart(new Node('div'), { series: [{ id: 'a', points: [[10, 1], [11, 2]] }] });
    eq(H.grow('a', [[11, 9], [12, 3], [13, null]]), { drawn: 2, skipped: 1 });
    eq(L.charts[0].series[0].updates, [{ time: 12, value: 3, color: 'rgba(0,0,0,0)' }, { time: 13 }]);
    eq(H.grow('zz', [[1, 1]]), { drawn: 0, skipped: 1 });
  });
});
t('K12 the library, once, from the versioned file', function () {
  eq(head.children.filter(function (x) { return x.id === 'u2c-tchart-css'; }).length, 1, 'the chart sheet, injected once for all the charts above');
  ok(/\.tchart-box td,\.tchart-box th\{padding:0;height:auto/.test(head.children.filter(function (x) { return x.id === 'u2c-tchart-css'; })[0].textContent), 'it zeroes the page table style');
  head.children = []; delete window.LightweightCharts;
  var got = [];
  U.chartLib(function (LC, w) { got.push(w && w.word); }); U.chartLib(function (LC, w) { got.push(w && w.word); });
  eq(head.children.length, 1, 'one script tag'); eq(head.children[0].src, '/static/lightweight-charts-5.2.1.standalone.production.js');
  head.children[0].onerror(); eq(got, ['BREAK', 'BREAK']);
  head.children = [];
  var host = new Node('div'); U.timeChart(host, { series: [{ id: 'a', points: [[1, 1]] }] });
  var sc = head.children.filter(function (x) { return x.tagName === 'script'; }); eq(sc.length, 1);
  sc[0].onerror(); ok(/did not load/.test(host.text()), 'the chart box says BREAK');
  head.children = [];
});
t('K13 remove', function () {
  withLib(function (L) { var H = U.timeChart(new Node('div'), { series: [{ id: 'a', points: [[1, 1]] }] }); H.remove(); ok(L.charts[0].removed); eq(H.chart(), null); });
});
t('K14 refusals', function () {
  withLib(function (L) {
    [[{ id: 'a', kind: 'area', points: [[1, 1]] }], [{ id: 'a', role: 'green', points: [[1, 1]] }], [{ points: [[1, 1]] }],
     [{ id: 'a', points: [[1, 1]] }, { id: 'a', points: [[1, 1]] }]].forEach(function (ss, i) {
      var host = new Node('div'), H = U.timeChart(host, { series: ss });
      eq(H.counts.refused, 1, 'case ' + i); ok([/kind "area"/, /role "green"/, /needs its own id/, /needs its own id/][i].test(host.text()), 'case ' + i + ' says why');
    });
    eq(L.charts.length, 0, 'no chart for a refused spec');
    var host = new Node('div'), H = U.timeChart(host, { series: [{ id: 'ok', points: [[1, 1]] }, { id: 'bad', points: [[2, 1], [1, 1]] }] });
    eq([L.charts.length, L.charts[0].series.length, H.counts.refused], [1, 1, 1], 'one refused series, the other drawn');
    ok(/bad: BREAK/.test(host.text()), 'the legend names the refused series with its word');
  });
});

t('K15 the break is real', function () {
  var P = U.timePoints([[1, 1], [2, 2], [3, null], [4, 4], [5, null], [6, 6], [7, 7]]);
  eq(P.data.map(function (p) { return p.color || ''; }), ['', 'rgba(0,0,0,0)', '', 'rgba(0,0,0,0)', '', '', ''], 'only the points that leave into a gap');
  eq(P.alone, 1, 'the 4 stands alone');
  var S = U.timePoints([[1, 1], [2, null], [3, 3]], { kind: 'step' }); eq(S.data[0].color, 'rgba(0,0,0,0)', 'steps break too');
  var Hh = U.timePoints([[1, 1], [2, null], [3, 3]], { kind: 'histogram' }); ok(!Hh.data[0].color, 'a bar needs no help');
  withLib(function (L) {
    var host = new Node('div');
    U.timeChart(host, { series: [{ id: 'a', points: [[1, 1], [2, null], [3, 3], [4, null], [5, { word: 'NOT_YET' }], [6, 6], [6, 7]] }] });
    var o = L.charts[0].series[0].o; eq([o.pointMarkersVisible, o.pointMarkersRadius], [true, 2], 'lone values shown as dots');
    var note = host.find(function (x) { return x.className === 'tchart-note'; })[0].textContent;
    eq(note, '2 rows without a value (the line breaks there) · 1 row NOT_YET (the line breaks there) · 2 rows standing alone between breaks (drawn as dots) · 1 row shared a second with the next (the later one is drawn)');
  });
});

function chartOf(spec) { var host = new Node('div'); var H = withLib(function (L) { var h = U.timeChart(host, spec); return { h: h, C: L.charts[0] }; }); H.host = host; return H; }
function readOf(host) { return host.find(function (x) { return x.className === 'tchart-read'; })[0]; }
function overOf(host) { return host.find(function (x) { return x.className === 'tchart-over'; })[0]; }
t('K16 fmt prints the stored value in the readout and on the price scale', function () {
  var pct = function (v) { return (v * 100).toFixed(1) + '%'; };
  var x = chartOf({ series: [{ id: 'p', name: 'path', fmt: pct, points: [[0, 0.0123], [3600, -0.004]] }] });
  eq(x.C.series[0].o.priceFormat.type, 'custom'); eq(x.C.series[0].o.priceFormat.formatter(0.5), '50.0%');
  var sd = new Map(); sd.set(x.C.series[0], { time: 0, value: 0.0123 }); x.C.cross({ time: 0, seriesData: sd });
  eq(readOf(x.host).textContent, '00:00:00 · path 1.2%');
  eq(x.C.series[0].data[0].value, 0.0123, 'the stored value is drawn as stored; fmt only prints it');
});
t('K17 scale left: its own scale, shown; an unknown scale refuses', function () {
  var x = chartOf({ series: [{ id: 'a', points: [[0, 1]] }, { id: 'b', scale: 'left', pane: 1, points: [[0, 2]] }] });
  eq([x.C.series[0].o.priceScaleId, x.C.series[1].o.priceScaleId], [undefined, 'left']);
  eq(x.C.scales['left:1'].o, { visible: true, borderColor: PAL.line });
  eq([x.C.opts.leftPriceScale.visible, chartOf({ series: [{ id: 'a', points: [[0, 1]] }] }).C.opts.leftPriceScale.visible], [true, false], 'the chart shows its left scale only when a series rides it');
  var host = new Node('div'); var h = withLib(function (L) { var r = U.timeChart(host, { series: [{ id: 'a', scale: 'middle', points: [[0, 1]] }] }); eq(L.charts.length, 0); return r; });
  eq(h.counts.refused, 1); ok(/scale "middle"/.test(host.text()), host.text());
});
t('K18 inkBy: an ink per point by role; a non-role refuses the series', function () {
  var P = U.timePoints([[0, 2], [1, -1], [2, null]], { kind: 'histogram', inkBy: function (v) { return v >= 0 ? 'dim' : 'mark'; } });
  eq(P.data, [{ time: 0, value: 2, color: PAL.dim }, { time: 1, value: -1, color: PAL.mark }, { time: 2 }]);
  var Q = U.timePoints([[0, 2]], { kind: 'histogram', inkBy: function () { return '#00ff00'; } });
  eq([Q.refused && Q.refused.word, Q.data.length], ['BREAK', 0]);
});
t('K19 width, marker false, read false', function () {
  var x = chartOf({ series: [{ id: 'm', name: 'median', width: 3, points: [[0, 1]] }, { id: 'c', name: 'XRP', width: 1, role: 'dim', marker: false, read: false, points: [[0, 2]] }] });
  eq([x.C.series[0].o.lineWidth, x.C.series[1].o.lineWidth, x.C.series[1].o.crosshairMarkerVisible], [3, 1, false]);
  var sd = new Map(); sd.set(x.C.series[0], { time: 0, value: 1 }); sd.set(x.C.series[1], { time: 0, value: 2 }); x.C.cross({ time: 0, seriesData: sd });
  eq(readOf(x.host).textContent, '00:00:00 · median 1');
  eq(chartOf({ series: [{ id: 'w', width: 9, points: [[0, 1]] }] }).C.series[0].o.lineWidth, 4);
  var lg = chartOf({ series: [{ id: 'm', name: 'median', points: [[0, 1]] }, { id: 'c', name: 'XRP', legend: false, points: [[0, 2]] }] });
  ok(lg.host.text().indexOf('median') >= 0 && lg.host.text().indexOf('XRP') < 0, 'legend false: not named in the legend: ' + lg.host.text());
});
t('K20 readLabel, readExtra, readLast', function () {
  var x = chartOf({ readLast: true, readLabel: function (t) { return 'hour ' + (t / 3600); }, readExtra: function (t) { return t === 7200 ? 'top: BTC $1M' : ''; },
                    series: [{ id: 'a', name: 'a', points: [[0, 1], [3600, 2], [7200, 3], [10800, null]] }] });
  var r = readOf(x.host); eq(r.textContent.split('top')[0], 'hour 2 · a 3', 'away from the chart: the last stored row');
  ok(r.text().indexOf('top: BTC $1M') >= 0, 'the page\'s extra line: ' + r.text());
  var sd = new Map(); sd.set(x.C.series[0], { time: 3600, value: 2 }); x.C.cross({ time: 3600, seriesData: sd });
  eq(r.textContent, 'hour 1 · a 2', 'no extra line when the page has none for that time');
  x.C.cross({}); ok(/^hour 2/.test(r.textContent), 'back to the last row');
});
t('K21 fixed and rightOffset reach the library', function () {
  var x = chartOf({ fixed: true, rightOffset: 7, series: [{ id: 'a', points: [[0, 1]] }] });
  eq([x.C.opts.handleScroll, x.C.opts.handleScale, x.C.opts.timeScale.rightOffset], [false, false, 7]);
  var y = chartOf({ series: [{ id: 'a', points: [[0, 1]] }] });
  eq([y.C.opts.handleScroll, y.C.opts.handleScale, y.C.opts.timeScale.rightOffset], [true, true, 0], 'a chart before V2.28 scrolls and zooms as before');
});
t('K22 pane titles at each pane\'s top; edge names at the last value, nudged apart', function () {
  var x = chartOf({ paneTitles: ['every coin', 'forced orders'], series: [{ id: 'a', name: 'BTC', edgeName: true, role: 'money', points: [[0, 1], [3600, 50]] },
                    { id: 'b', name: 'ETH', edgeName: true, role: 'bleed', points: [[0, 2], [3600, 45]] }, { id: 'c', name: 'XRP', points: [[0, 3]] }] });
  x.h.overlay();
  var ov = overOf(x.host), pt = ov.find(function (n) { return n.className === 'tchart-pt'; }), en = ov.find(function (n) { return n.className === 'tchart-edge'; });
  eq(pt.map(function (n) { return [n.textContent, n.style.cssText.match(/top:(\d+)px/)[1]]; }), [['every coin', '3'], ['forced orders', '103']]);
  eq(en.map(function (n) { return n.textContent; }), ['BTC', 'ETH'], 'top first: BTC at y 150, ETH at 155 nudged to 162');
  eq(en.map(function (n) { return n.style.cssText.match(/top:(-?\d+)px/)[1]; }), ['143', '155']);
  ok(en[0].style.cssText.indexOf('color:' + PAL.money) >= 0 && /right:64px/.test(en[0].style.cssText), en[0].style.cssText);
});
t('K23 the ladder: one bar per level and side, length by amount, up in money, down in bleed', function () {
  var x = chartOf({ ladder: { series: 'c', last: 100, pct: [1, 5], up: [2e6, 4e6], down: [1e6, null], fmt: function (v) { return '$' + v / 1e6 + 'M'; }, title: 'if price moves (estimated)' },
                    series: [{ id: 'c', kind: 'candles', points: [[0, 99, 101, 98, 100], [3600, 100, 102, 99, 100]] }] });
  x.h.overlay();
  var lb = overOf(x.host).find(function (n) { return /^tchart-lb /.test(n.className); });
  eq(lb.map(function (b) { return b.getAttribute('data-k'); }), ['up1', 'down1', 'up5']);
  eq(lb.map(function (b) { return b.text().replace(/\s+/g, ' ').trim(); }), ['+1% $2M', '−1% $1M', '+5% $4M']);
  eq(lb.map(function (b) { return b.style.cssText.match(/top:(-?[\d.]+)px/)[1]; }), ['93', '95', '89'], 'at the price of each level (y = 200 - price)');
  var bars = lb.map(function (b) { return b.children[0].style.cssText; });
  ok(/width:50\.0%/.test(bars[0]) && /width:25\.0%/.test(bars[1]) && /width:100\.0%/.test(bars[2]), bars.join(' | '));
  ok(bars[0].indexOf(PAL.money) >= 0 && bars[1].indexOf(PAL.bleed) >= 0, 'up money, down bleed');
  ok(overOf(x.host).text().indexOf('if price moves (estimated)') >= 0 && overOf(x.host).text().indexOf('close') >= 0, 'title and close mark');
});

t('K24 ref: a faint dashed rule at the level, no label; none without ref', function () {
  var x = chartOf({ series: [{ id: 'a', ref: 0, points: [[0, 1], [3600, -1]] }, { id: 'b', points: [[0, 2]] }, { id: 'c', ref: 'x', points: [[0, 2]] }] });
  eq(x.C.series[0].lines, [{ price: 0, color: PAL.faint, lineWidth: 1, lineStyle: 2, axisLabelVisible: false, title: '' }]);
  eq([x.C.series[1].lines.length, x.C.series[2].lines.length], [0, 0]);
});

t('K25 range: the scale reaches at least lo..hi; edgeName may be the page\'s text', function () {
  var x = chartOf({ series: [{ id: 'c', kind: 'candles', range: [90, 110], points: [[0, 99, 101, 98, 100]] }, { id: 'l', name: 'BTC', edgeName: 'BTC +1.2%', points: [[0, 5]] }] });
  var ap = x.C.series[0].o.autoscaleInfoProvider; ok(typeof ap === 'function', 'a provider');
  eq(ap(function () { return { priceRange: { minValue: 98, maxValue: 101 } }; }).priceRange, { minValue: 90, maxValue: 110 });
  eq(ap(function () { return { priceRange: { minValue: 80, maxValue: 120 } }; }).priceRange, { minValue: 80, maxValue: 120 }, 'never narrower than the data');
  eq(x.C.series[1].o.autoscaleInfoProvider, undefined);
  x.h.overlay(); eq(overOf(x.host).find(function (n) { return n.className === 'tchart-edge'; }).map(function (n) { return n.textContent; }), ['BTC +1.2%']);
});

t('K26 grow keeps the series\' inkBy', function () {
  withLib(function (L) {
    var H = U.timeChart(new Node('div'), { series: [{ id: 'f', kind: 'histogram', role: 'dim', inkBy: function (v) { return v >= 0 ? 'dim' : 'mark'; }, points: [[0, 1]] }] });
    H.grow('f', [[1, -2], [2, 3]]);
    eq(L.charts[0].series[0].updates, [{ time: 1, value: -2, color: PAL.mark }, { time: 2, value: 3, color: PAL.dim }]);
  });
});
t('K27 grow moves the last row the readout shows', function () {
  var x = chartOf({ readLast: true, readLabel: function (t) { return 'h' + t; }, series: [{ id: 'a', name: 'a', points: [[0, 1], [1, 2]] }] });
  eq(readOf(x.host).textContent, 'h1 · a 2');
  x.h.grow('a', [[2, 5]]); eq(readOf(x.host).textContent, 'h2 · a 5', 'the grown row is the last row');
  eq(x.h.lastT, 2);
  var sd = new Map(); sd.set(x.C.series[0], { time: 0, value: 1 }); x.C.cross({ time: 0, seriesData: sd });
  x.h.grow('a', [[3, 6]]); eq(readOf(x.host).textContent, 'h0 · a 1', 'the pointer is on the chart: its reading stays');
  x.C.cross({}); eq(readOf(x.host).textContent, 'h3 · a 6');
});
t('K28 grow moves an edge name to the grown last value', function () {
  var x = chartOf({ series: [{ id: 'a', name: 'BTC', edgeName: true, role: 'money', points: [[0, 1], [3600, 50]] }] });
  x.h.overlay(); var en = function () { return overOf(x.host).find(function (n) { return n.className === 'tchart-edge'; }); };
  eq(en()[0].style.cssText.match(/top:(-?\d+)px/)[1], '143');
  x.h.grow('a', [[7200, 100]]);
  var e2 = en(); eq(e2[e2.length - 1].style.cssText.match(/top:(-?\d+)px/)[1], '93', 'at the grown value 100 (y 100), not the first draw\'s 50 (the stand-in page keeps old children: the newest is last)');
});
t('K29 inkBy without a role refuses', function () {
  withLib(function (L) {
    var host = new Node('div'), H = U.timeChart(host, { series: [{ id: 'f', kind: 'histogram', inkBy: function () { return 'dim'; }, points: [[0, 1]] }] });
    eq([H.counts.refused, L.charts.length], [1, 0]); ok(/must name the role/.test(host.text()), host.text());
  });
});
t('K30 a series index that is not a whole number refuses, never throws', function () {
  withLib(function (L) {
    [NaN, 1.5, Infinity].forEach(function (r) {
      var host = new Node('div'), H = U.timeChart(host, { series: [{ id: 'a', role: r, points: [[0, 1]] }] });
      eq(H.counts.refused, 1, 'role ' + r); ok(/BREAK|names role/.test(host.text()), host.text());
    });
    var P = U.timePoints([[0, 1]], { kind: 'histogram', inkBy: function () { return 0.5; } });
    eq(P.refused && P.refused.word, 'BREAK');
  });
});
t('K31 a refused series keeps its word in the readout', function () {
  var x = chartOf({ readLast: true, readLabel: function (t) { return 'h' + t; }, series: [{ id: 'a', name: 'a', points: [[0, 1]] }, { id: 'b', name: 'b', points: [[5, 1], [4, 2]] }] });
  eq(readOf(x.host).textContent, 'h0 · a 1 · b BREAK');
});
res.forEach(function (r) { console.log(r); });
console.log('TESTS ' + n + ' of ' + res.length + ' PASS (' + path + ')');
process.exit(n === res.length ? 0 : 1);
