/* test_day_route_v1.js (UI seat, 31 Oct 2026; UI2 V2.26, refactor R5): the Day tab's
   route after the old page (page, chart, byChart and their helpers; off since V1.50 RIDER 3, 5 Oct) left static/dayone.js for
   team/UI/retired/ui2_home_v226/. USE: node test_day_route_v1.js <static/dayone.js>     exit 0 = every test PASS
   D1 the old page is out: no page(), chart(), byChart() or passes() defined, and dayRoute never calls page(
   D2 mode L0B goes to pageL0B with the same payload and host
   D3 a light answer (part=series, fire, parts) says what it is in one line and draws no page
   D4 a face that threw: its own card through U2C.nothingHere; an answer with no mode: a BREAK that names the missing mode
   D5 no hand table, no hand svg and no direct chart library call left in the file (its G14 row 0 0 0) */
var fs = require('fs');
var src = fs.readFileSync(process.argv[2], 'utf8');
var res = [], n = 0;
function t(name, fn) { try { fn(); res.push('PASS ' + name); n++; } catch (e) { res.push('FAIL ' + name + ' ' + (e && e.message)); } }
function eq(x, y, m) { if (JSON.stringify(x) !== JSON.stringify(y)) throw new Error((m || '') + ' ' + JSON.stringify(x) + ' != ' + JSON.stringify(y)); }
function ok(c, m) { if (!c) throw new Error(m || 'not true'); }
var i = src.indexOf('function notL0B('), j = src.indexOf("U2.register('/day/', dayRoute);");
if (i < 0 || j < i) { console.log('FAIL no notL0B and dayRoute before the register lines in ' + process.argv[2]); process.exit(1); }
function Node(tag, cls, text) { this.tagName = tag; this.className = cls || ''; this.textContent = text || ''; this.children = []; }
Node.prototype.append = function () { for (var k = 0; k < arguments.length; k++) this.children.push(arguments[k]); };
var CALLS = [];
var env = {
  el: function (tag, cls, text) { return new Node(tag, cls, text); },
  U2C: { nothingHere: function (host, card, o) { CALLS.push(['nothingHere', card, o && o.lead]); host.append(new Node('div', 'nothing', card.word)); } },
  pageL0B: function (p, m) { CALLS.push(['pageL0B', p, m]); return 'drawn'; },
  location: { pathname: '/day/' }
};
var R = new Function('el', 'U2C', 'pageL0B', 'location', src.slice(i, j) + '\nreturn { route: dayRoute, notL0B: notL0B };')(env.el, env.U2C, env.pageL0B, env.location);
function run(p) { CALLS = []; var m = new Node('div'); var r = R.route(p, m); return { m: m, r: r, calls: CALLS }; }

t('D1 the old page is out', function () {
  ['function page(', 'function chart(', 'function byChart(', 'function passes(', 'function isAllLaws(', 'function noDraw('].forEach(function (s) {
    ok(src.indexOf(s) < 0, s + ' is still in the file');
  });
  var body = src.slice(src.indexOf('function dayRoute('), j);
  ok(!/\bpage\(/.test(body), 'dayRoute still calls page(');
});
t('D2 mode L0B goes to pageL0B with the same payload and host', function () {
  var p = { mode: 'L0B', day: '20261030' }, x = run(p);
  eq(x.calls.length, 1); eq(x.calls[0][0], 'pageL0B'); ok(x.calls[0][1] === p && x.calls[0][2] === x.m, 'same payload and host'); eq(x.r, 'drawn');
  eq(x.m.children.length, 0);
});
t('D3 a light answer says what it is and draws no page', function () {
  [['L0B_SERIES', 'part=series'], ['L0B_FIRE', 'part=fire'], ['L0B_PARTS', 'part=parts']].forEach(function (c) {
    var x = run({ mode: c[0] });
    eq(x.calls.length, 0, c[0] + ' calls');
    eq(x.m.children.map(function (k) { return k.tagName; }), ['h1', 'div'], c[0]);
    ok(x.m.children[1].textContent.indexOf(c[1]) >= 0 && /open the Day tab without part= to see the day\.$/.test(x.m.children[1].textContent), x.m.children[1].textContent);
  });
});
t('D4 a face that threw shows its own card; no mode: a BREAK naming it', function () {
  var card = { word: 'BREAK', show: 'BREAK<FACE-THREW: KeyError>', why: 'the face for /day/ raised KeyError', read_from: '/day/' };
  var x = run({ card: card, traceback: [] });
  eq(x.calls.length, 1); eq(x.calls[0][0], 'nothingHere'); ok(x.calls[0][1] === card, 'its own card'); eq(x.calls[0][2], 'The Day tab has no page for this answer.');
  eq(x.m.children[0].tagName, 'h1');
  var y = run({ title: 'Day' });
  eq(y.calls[0][1].word, 'BREAK'); ok(/without its mode \(L0B\): mode none$/.test(y.calls[0][1].why), y.calls[0][1].why); eq(y.calls[0][1].read_from, '/api/day/');
  var z = run(null); eq(z.calls[0][1].word, 'BREAK');
  var w = run({ mode: 'OLD' }); ok(/mode OLD$/.test(w.calls[0][1].why), w.calls[0][1].why);
});
t('D5 no hand table, svg or chart library call left', function () {
  var tb = (src.match(/el\(\s*['"]table['"]|createElement\(\s*['"]table['"]|<table\b/gi) || []).length;
  var sv = (src.match(/createElementNS\(|<svg\b|<path\b|<polyline\b|<rect\b/g) || []).length;
  var lw = (src.match(/LightweightCharts\.|createChart\(/g) || []).length;
  eq([tb, sv, lw], [0, 0, 0]);
});
res.forEach(function (l) { console.log(l); });
console.log('TESTS ' + n + ' of ' + res.length + ' PASS (' + process.argv[2] + ')');
process.exit(n === res.length ? 0 : 1);
