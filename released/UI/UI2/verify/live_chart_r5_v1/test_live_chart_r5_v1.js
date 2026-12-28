/* test_live_chart_r5_v1.js (UI seat, 31 Oct 2026; UI2 V2.27, refactor R5, the charts): the
   Live tab's coin metric chart on the kit's one time chart. LIVE_TAB.chartSpec (static/livelayer.js) with the real kit (U2C.timePoints)
   in a stand-in page. Planted points only; no store.
   L1 the spec: the metric's plain name and unit, time in microseconds with seconds, the tape's ink, the files on the hover
   L2 the kit places the stored points: a null value breaks the line (counted), two rows in one second keep the later one (counted)
   L3 a metric without a name keeps its code as the name; an answer without points draws nothing (the kit's ABSENT)
   L4 the tab draws through U2C.timeChart and grows through its grow(); it calls the chart library nowhere itself (G14 lwc 0)
   USE: node test_live_chart_r5_v1.js <static/u2chart.js> <static/livelayer.js>     exit 0 = every test PASS */
var fs = require('fs');
var path = process.argv[2], livePath = process.argv[3];
var src = fs.readFileSync(path, 'utf8'), live = fs.readFileSync(livePath, 'utf8');
var res = [], n = 0;
function t(name, fn) { try { fn(); res.push('PASS ' + name); n++; } catch (e) { res.push('FAIL ' + name + ' ' + (e && e.message)); } }
function eq(x, y, m) { if (JSON.stringify(x) !== JSON.stringify(y)) throw new Error((m || '') + ' ' + JSON.stringify(x) + ' != ' + JSON.stringify(y)); }
function ok(c, m) { if (!c) throw new Error(m || 'not true'); }
function Node(tag) {
  this.tagName = tag; this.children = []; this.style = {}; this.attrs = {}; this.textContent = ''; this.className = ''; this.title = '';
}
Node.prototype.append = function () { for (var i = 0; i < arguments.length; i++) { var c = arguments[i]; if (c && typeof c === 'object') c.parentNode = this; this.children.push(c); } };
Node.prototype.appendChild = function (c) { this.append(c); return c; };
Node.prototype.setAttribute = function (k, v) { this.attrs[k] = String(v); };
Node.prototype.getAttribute = function (k) { return this.attrs[k]; };
Node.prototype.addEventListener = function () {};
Node.prototype.text = function () { return [this.textContent].concat(this.children.map(function (c) { return c && c.text ? c.text() : ''; })).join(' '); };
Node.prototype.find = function (pred) { var out = []; (function walk(x) { if (pred(x)) out.push(x); x.children.forEach(function (c) { if (c && c.children) walk(c); }); })(this); return out; };
var head = new Node('head');
global.document = { createElement: function (t) { return new Node(t); }, createElementNS: function (ns, t) { return new Node(t); }, head: head, body: new Node('body'),
  getElementById: function (id) { return head.find(function (x) { return x.id === id; })[0] || null; } };
global.window = global;
global.location = { href: 'http://x/day/', pathname: '/day/', search: '', origin: 'http://x' };
new Function(src)();
var U = window.U2C;
var LT = require(require('path').resolve(livePath));
var US = 1793450000000000, NAMES = { 'PRICE.px': { name: 'price', unit: 'USD' } };
var ANS = { points: [[US, 100.5], [US + 60e6, null], [US + 120e6, 101.25], [US + 120.4e6, 101.5], [US + 180e6, 102]], day: '20261031',
            read_from: ['/planted/day=20261031/PRICE/index.json', '/planted/day=20261031/PRICE/v.bin'] };
t('L1 the spec: plain name and unit, microseconds with seconds, the tape ink, the files on the hover', function () {
  var S = LT.chartSpec('PRICE.px', ANS, NAMES);
  eq([S.time, S.seconds, S.height, S.series.length], ['us', true, 320, 1]);
  var s = S.series[0];
  eq([s.id, s.name, s.unit, s.kind, s.role], ['PRICE.px', 'price', 'USD', 'line', 'tape']);
  ok(s.points === ANS.points, 'the stored points, as answered');
  eq(s.prov, { read_from: '/planted/day=20261031/PRICE/index.json, /planted/day=20261031/PRICE/v.bin' });
  ok(!('color' in s) && !('colour' in s), 'no colour of its own: the kit inks by role');
});
t('L2 the kit places the stored points: a null breaks the line, one second keeps the later row', function () {
  var P = U.timePoints(LT.chartSpec('PRICE.px', ANS, NAMES).series[0].points, { time: 'us', kind: 'line' });
  ok(!P.refused, JSON.stringify(P.refused));
  eq([P.drawn, P.gaps, P.sameSecond], [3, 1, 1]);
  eq(P.data.map(function (d) { return d.value === undefined ? null : d.value; }), [100.5, null, 101.5, 102]);
});
t('L3 no name keeps the code; no points draws nothing', function () {
  var S = LT.chartSpec('FLOW.cvd', { points: [], read_from: [] }, NAMES);
  eq([S.series[0].name, S.series[0].unit, S.series[0].prov.read_from], ['FLOW.cvd', '', '']);
  var P = U.timePoints(S.series[0].points, { time: 'us' }); eq(P.drawn, 0);
  eq(LT.chartSpec('X', null, null).series[0].points, []);
});
t('L4 drawn through U2C.timeChart, grown through grow(); no chart library call of its own', function () {
  ok(live.indexOf('U2C.timeChart(box, LIVE_TAB.chartSpec(key, s, ST.names))') >= 0, 'chartOf does not hand the spec to U2C.timeChart');
  ok(live.indexOf('c.tc.grow(c.key, s.points)') >= 0, 'growChart does not grow through the kit');
  eq((live.match(/LightweightCharts\.|createChart\(/g) || []).length, 0, 'chart library calls');
  ok(!/function loadLib\(|function toPts\(/.test(live), 'the old library loader or point maker is still here');
});
res.forEach(function (l) { console.log(l); });
console.log('TESTS ' + n + ' of ' + res.length + ' PASS (' + livePath + ')');
process.exit(n === res.length ? 0 : 1);
