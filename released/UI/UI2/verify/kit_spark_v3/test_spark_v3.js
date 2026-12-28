/* test_spark_v3.js (UI seat, 31 Oct 2026; UI2 V2.29 = v2's S1-S7 + S8-S10 for LIVE4's review UI-142041 item 5; v2 in verify/archive. V2.28 = V2.27's 6 tests + S7, refactor R5, the charts): the kit's
   spark line, U2C.spark (static/u2chart.js), in a stand-in page. Planted values only.
   S1 a null breaks the line (two pieces, never joined); counts rows, drawn and gaps   S2 the run's own scale: lowest at the bottom,
   highest at the top, first at the left, newest at the right   S3 the newest row wears a dot when it holds a value: ink, mark when hot,
   none when it is empty   S4 a word, '' or text is a row without a value   S5 the svg: the given height, stretched to the box's width,
   the kit's tape ink, no colour of the face's unless asked   S6 the why on the hover of the line and the dot   S7 (V2.28) several runs on ONE scale, each in its role's ink with its own newest dot
   S8 a shorter run ends at the newest row (right-aligned)   S9 a run's role must be the kit's (else BREAK, nothing drawn)   S10 a dash per run
   USE: node test_spark_v3.js <static/u2chart.js>     exit 0 = every test PASS */
var fs = require('fs');
var path = process.argv[2];
var src = fs.readFileSync(path, 'utf8');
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
function all(svg, tag) { return svg.find(function (x) { return x.tagName === tag; }); }
function pts(pl) { return pl.getAttribute('points').split(' ').map(function (p) { return p.split(',').map(Number); }); }
var V = [3, 4, 5, null, 7, 6, 8];
t('S1 a null breaks the line; counts rows, drawn and gaps', function () {
  var s = U.spark(V), pl = all(s, 'polyline');
  eq(pl.length, 2); eq(pl.map(function (x) { return pts(x).length; }), [3, 3]);
  eq(s.counts, { rows: 7, drawn: 6, gaps: 1 });
});
t('S2 the run\'s own scale: lowest at the bottom, highest at the top, first left, newest right', function () {
  var s = U.spark([10, 20, 15], { w: 200, h: 34 }), p = pts(all(s, 'polyline')[0]);
  eq(p[0], [3, 31]); eq(p[1][1], 3); eq(p[2][0], 196);
  ok(Math.abs(p[2][1] - 17) < 0.11, 'the middle value in the middle: ' + p[2][1]);
});
t('S3 the newest row wears a dot when it holds a value: ink, mark when hot, none when empty', function () {
  var d = all(U.spark(V), 'circle'); eq(d.length, 1); eq(d[0].getAttribute('fill'), U.palette().ink);
  eq([Number(d[0].getAttribute('cx')), Number(d[0].getAttribute('cy'))], [196, 3]);
  eq(all(U.spark(V, { hot: true }), 'circle')[0].getAttribute('fill'), U.palette().mark);
  eq(all(U.spark([1, 2, null]), 'circle').length, 0);
});
t('S4 a word, an empty string or text is a row without a value', function () {
  var s = U.spark([1, { word: 'ABSENT', why: 'x' }, '', 'abc', { v: 5, read_from: 'f' }, 2]);
  eq(s.counts, { rows: 6, drawn: 3, gaps: 3 });
  eq(all(s, 'polyline').length, 2);
});
t('S5 the svg: the given height, stretched to its box, the tape ink, no colour of its own unless asked', function () {
  var s = U.spark(V, { h: 22 });
  eq([s.getAttribute('viewBox'), s.getAttribute('preserveAspectRatio'), s.style.height, s.style.width], ['0 0 200 22', 'none', '22px', '100%']);
  eq(all(s, 'polyline')[0].getAttribute('stroke'), U.palette().tape);
  eq(all(U.spark(V, { colour: '#123456' }), 'polyline')[0].getAttribute('stroke'), '#123456');
  eq(U.spark([]).counts, { rows: 0, drawn: 0, gaps: 0 });
  var one = U.spark([4]); eq(one.counts.drawn, 1); eq(all(one, 'circle').length, 1);
});
t('S6 the why on the hover of the line and the dot', function () {
  var s = U.spark(V, { why: { read_from: '/planted/INTEL_20261030.json' } });
  var tl = all(s, 'title').map(function (x) { return x.textContent; });
  eq(tl, ['from /planted/INTEL_20261030.json', 'from /planted/INTEL_20261030.json', 'from /planted/INTEL_20261030.json']);
});
t('S7 several runs on one scale, each in its role\'s ink with its own newest dot', function () {
  var s = U.spark(null, { series: [{ values: [1, 2, 3, 4], role: 'bleed' }, { values: [8, null, 6, 5], role: 'money' }] });
  var pl = all(s, 'polyline'); eq(pl.length, 3);
  eq(pl.map(function (x) { return x.getAttribute('stroke'); }), [U.palette().bleed, U.palette().money, U.palette().money]);
  var p0 = pts(pl[0]); eq(p0[0][1], 31); ok(p0[3][1] > 3, 'the shared scale: 4 is not the top when the other run reaches 8');
  eq(pts(pl[1])[0][1], 3);
  var d = all(s, 'circle'); eq(d.map(function (x) { return x.getAttribute('fill'); }), [U.palette().bleed, U.palette().money]);
  eq(s.counts, { rows: 4, drawn: 4, gaps: 0, series: [{ rows: 4, drawn: 4, gaps: 0 }, { rows: 4, drawn: 3, gaps: 1 }] });
  eq(U.spark([1, 2], { series: [] }).counts, { rows: 2, drawn: 2, gaps: 0 });
});
t('S8 a shorter run ends at the newest row', function () {
  var s = U.spark(null, { series: [{ values: [1, 2, 3, 4], role: 'bleed' }, { values: [5, 6], role: 'money' }] });
  var pl = all(s, 'polyline'), a = pts(pl[0]), b = pts(pl[1]);
  eq(b[b.length - 1][0], a[a.length - 1][0], 'both runs end at the right edge'); eq(b[0][0], a[2][0], 'the 2-row run starts at the 3rd place');
  var d = all(s, 'circle'); eq(d.length, 2);
});
t('S9 a run\'s role must be the kit\'s', function () {
  var s = U.spark(null, { series: [{ values: [1, 2], role: 'money' }, { values: [3, 4], role: 'page' }] });
  eq([s.getAttribute('data-word'), all(s, 'polyline').length, s.counts.refused], ['BREAK', 0, 'BREAK']);
  ok(/role "page"/.test(s.text()), s.text());
});
t('S10 a dash per run', function () {
  var s = U.spark(null, { series: [{ values: [1, 2], role: 'money' }, { values: [3, 4], role: 'bleed', dash: '3 2' }] });
  eq(all(s, 'polyline').map(function (x) { return x.getAttribute('stroke-dasharray') || null; }), [null, '3 2']);
});
res.forEach(function (l) { console.log(l); });
console.log('TESTS ' + n + ' of ' + res.length + ' PASS (' + path + ')');
process.exit(n === res.length ? 0 : 1);
