/* test_shapes_v2.js (UI2 V2.31: v1's 16 + W1 inkWord; v1 in verify/archive. V1: UI seat, 31 Oct 2026; UI2 V2.29, refactor R5 finished; LIVE4 review UI-142041 must-fix 1): the kit's shapes of a
   report page, U2C.heatGrid, shadeScale, shadeSwatch, treemap, meter and columns (static/u2chart.js), in a stand-in page. Planted values only.
   H1 the shade: alpha = floor + (1 - floor) * curve(|v| / max), side by inkBy or the row's role; no value = none; counts
   H2 refusals: no scale, a role that is not the kit's: BREAK and why, nothing drawn
   H3 the flat grid: a head row, the marked column, the row's link, the template
   H4 within and zero: the faint ink, no side; none 'soft'
   H5 the scale strip: five stops of the role from the floor; a role not the kit's refuses   H6 swatches by role or by value
   T1 the tile map: areas as the weights (the group's weight is the page's), places in %, too small listed, group names by size, refusals
   M1 fill   M2 signed (v and max, or f and side)   M3 mark (v on lo..hi, the track's two inks, opacity)   M4 parts   M5 flow   M6 unknown kind
   C1 columns: height |v| / max, the least height, whole percents, side by sign or role, behind, spans, a button with its attributes
   C2 halves: a top and a bottom share, the dot where none   K1 every ink a shape sets is one of the kit's (no green, no red, no page colour)
   W1 inkWord: a word in a kit role's ink at a strength; a role that is not the kit's refuses
   USE: node test_shapes_v2.js <static/u2chart.js>     exit 0 = every test PASS */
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
var U = window.U2C, P = U.palette();
function rgb(hex) { var h = hex.replace('#', ''); return [0, 2, 4].map(function (i) { return parseInt(h.substr(i, 2), 16); }).join(','); }
function kids(n) { return n.children.filter(function (c) { return c && c.tagName; }); }
function cls(n, c) { return n.find(function (x) { return (' ' + x.className + ' ').indexOf(' ' + c + ' ') >= 0; }); }
var INKS = []; function seen(x) { INKS.push(x); return x; }
t('H1 the shade', function () {
  var g = U.heatGrid({ scale: { max: 100, curve: 'sqrt', floor: 0.1 }, rows: [{ label: 'A', cells: [100, 25, -100, null, 0] }, { label: 'B', role: 'bleed', cells: [4] }],
                       tip: function (r, c, v) { return r + ':' + c + ':' + v; } });
  var c = cls(g, 'u2-heat-cell').map(function (x) { return seen(x.style.background); });
  eq(c, ['rgba(' + rgb(P.money) + ',1.000)', 'rgba(' + rgb(P.money) + ',0.550)', 'rgba(' + rgb(P.bleed) + ',1.000)', 'transparent', 'rgba(' + rgb(P.money) + ',0.100)', 'rgba(' + rgb(P.bleed) + ',0.280)']);
  eq(g.counts, { cells: 6, drawn: 5, empty: 1, flat: 0 }); eq(cls(g, 'u2-heat-cell')[1].title, '0:1:25');
  var L = U.heatGrid({ scale: { max: 4, curve: 'linear', floor: 0 }, inkBy: function () { return 'mark'; }, rows: [{ cells: [1] }] });
  eq(cls(L, 'u2-heat-cell')[0].style.background, 'rgba(' + rgb(P.mark) + ',0.250)');
});
t('H2 refusals', function () {
  [U.heatGrid({ rows: [] }), U.heatGrid({ scale: { max: 0 }, rows: [] }), U.heatGrid({ scale: { max: 1, curve: 'log' }, rows: [] }),
   U.heatGrid({ scale: { max: 1 }, inkBy: function () { return 'green'; }, rows: [{ cells: [1] }] }), U.heatGrid({ scale: { max: 1 }, rows: [{ role: '#26a69a', cells: [1] }] })]
    .forEach(function (g, i) { eq([g.getAttribute('data-word'), cls(g, 'u2-heat-cell').length], ['BREAK', 0], 'case ' + i); });
  ok(/answered "green"/.test(U.heatGrid({ scale: { max: 1 }, inkBy: function () { return 'green'; }, rows: [{ cells: [1] }] }).text()));
});
t('H3 the flat grid', function () {
  var g = U.heatGrid({ flat: true, columns: '56px repeat(2,1fr)', head: ['14', '15'], mark: 1, cls: { grid: 'g14', head: 'dh', label: 'rl', cell: 'gc', cellTag: 'span', mark: 'rep' },
                       scale: { max: 1 }, rows: [{ label: 'BTC', href: '#coin=BTC', cells: [0.5, 1] }] });
  var k = kids(g); eq(k.map(function (x) { return x.tagName + '.' + x.className; }), ['span.', 'span.dh', 'span.dh rep', 'a.rl', 'span.gc', 'span.gc rep']);
  eq([k[3].getAttribute('href'), k[3].textContent, g.style.gridTemplateColumns, g.getAttribute('data-kind')], ['#coin=BTC', 'BTC', '56px repeat(2,1fr)', 'heatGrid']);
});
t('H4 within and zero', function () {
  var g = U.heatGrid({ scale: { max: 1 }, within: 0.1, zero: true, none: 'soft', rows: [{ cells: [0.05, -0.05, 0, null, 0.5] }] });
  eq(cls(g, 'u2-heat-cell').map(function (x) { return seen(x.style.background); }).slice(0, 4), [P.faint, P.faint, P.faint, P.soft]);
  eq(g.counts.flat, 3);
  var z = U.heatGrid({ scale: { max: 1, floor: 0.2 }, rows: [{ cells: [0] }] }); eq(cls(z, 'u2-heat-cell')[0].style.background, 'rgba(' + rgb(P.money) + ',0.200)', 'zero is a value unless the spec says zero');
});
t('H5 the scale strip', function () {
  var s = U.shadeScale({ title: 'Scale', scale: { curve: 'sqrt', floor: 0.08 }, sides: [{ role: 'money', lo: '$0', hi: '$9', text: 'above' }], note: 'n' });
  var bar = cls(s, 'bar')[0]; eq(bar.style.background.split(',rgba').length, 6, 'five stops');
  ok(bar.style.background.indexOf('rgba(' + rgb(P.money) + ',0.080) 0%') >= 0 && bar.style.background.indexOf('rgba(' + rgb(P.money) + ',1.000) 100%') >= 0, bar.style.background);
  eq(kids(s).map(function (x) { return x.textContent; }), ['Scale', '$0', '', '$9', 'above', 'n']);
  eq(U.shadeScale({ sides: [{ role: 'red' }] }).getAttribute('data-word'), 'BREAK');
});
t('H6 swatches', function () {
  eq(U.shadeSwatch({ role: 'bleed', f: 0.9 }).style.background, 'rgba(' + rgb(P.bleed) + ',0.900)');
  eq(U.shadeSwatch({ v: -0.05, spec: { scale: { max: 0.05, curve: 'sqrt', floor: 0.4 } } }, 'sw').style.background, 'rgba(' + rgb(P.bleed) + ',1.000)');
  eq(U.shadeSwatch({ role: 'green' }).getAttribute('data-word'), 'BREAK');
});
t('T1 the tile map', function () {
  var m = U.treemap({ W: 100, H: 50, ink: { scale: { max: 0.05, curve: 'sqrt', floor: 0.4 }, within: 0.0025 }, groupMin: [30, 20],
    groups: [{ name: 'Majors', w: 30, items: [{ key: 'BTC', w: 20, v: 0.05, href: '#coin=BTC', data: { coin: 'BTC' }, tip: 'BTC tip' }, { key: 'ETH', w: 10, v: -0.01 }] },
             { name: 'Small', w: 3, items: [{ key: 'X', w: 3, v: 0.001 }] }],
    content: function (t, T) { return T.w * T.h > 1000 ? '<b>' + t.key + '</b>' : null; } });
  var tiles = cls(m, 'u2-tile'), area = function (x) { return parseFloat(x.style.width) * parseFloat(x.style.height); };
  eq(tiles.length, 3); ok(Math.abs(area(tiles[0]) / area(tiles[1]) - 2) < 1e-6, 'BTC twice ETH'); ok(Math.abs(tiles.reduce(function (a, x) { return a + area(x); }, 0) - 10000) < 1e-3, 'the whole map');
  eq([tiles[0].getAttribute('href'), tiles[0].getAttribute('data-coin'), tiles[0].title, tiles[0].innerHTML], ['#coin=BTC', 'BTC', 'BTC tip', '<b>BTC</b>']);
  eq([seen(tiles[0].style.background), seen(tiles[2].style.background)], ['rgba(' + rgb(P.money) + ',1.000)', P.faint]);
  eq(m.small, ['X']); eq(cls(m, 'u2-tile-group').map(function (x) { return x.text().trim(); }), ['Majors']);
  eq(U.treemap({ ink: { scale: { max: 1 } }, groups: [{ name: 'g', items: [{ key: 'a', w: 1 }] }] }).getAttribute('data-word'), 'BREAK', 'no group weight');
  eq(U.treemap({ ink: { scale: { max: 1 } }, groups: [{ name: 'g', w: 1, items: [{ key: 'a', w: 0 }] }] }).getAttribute('data-word'), 'BREAK', 'a tile of no weight');
});
t('M1 fill', function () {
  var f = U.meter({ kind: 'fill', v: 25, max: 100, role: 'money', track: { role: 'bleed', f: 0.13 }, height: 12, cls: { track: 'bar' } });
  var i = kids(f)[0]; eq([f.className, i.style.width, seen(i.style.background), seen(f.style.background), f.style.height], ['bar', '25.00%', P.money, 'rgba(' + rgb(P.bleed) + ',0.130)', '12px']);
  eq(kids(U.meter({ kind: 'fill', f: 1.7, role: 'bleed' }))[0].style.width, '100.00%'); eq(kids(U.meter({ kind: 'fill', v: null, max: 1, role: 'money' })).length, 0);
  eq(U.meter({ kind: 'fill', f: 1, role: '#ef5350' }).getAttribute('data-word'), 'BREAK');
});
t('M2 signed', function () {
  var a = U.meter({ kind: 'signed', v: -50, max: 100, cls: { track: 'cb', mid: 'mid' } }), k = kids(a);
  eq([k[0].className, k[1].className, k[1].style.right, k[1].style.left, k[1].style.width, seen(k[1].style.background)], ['mid', 'down', '50%', undefined, '25.00%', P.bleed]);
  var b = kids(U.meter({ kind: 'signed', f: 0.4, side: 'up' }))[1]; eq([b.style.left, b.style.width, b.style.background], ['50%', '20.00%', P.money]);
  eq(kids(U.meter({ kind: 'signed', v: 5, max: 0 })).length, 1, 'no scale: the rule only');
});
t('M3 mark', function () {
  var g = U.meter({ kind: 'mark', v: 0.5, lo: -1, hi: 1, mid: true, track: { from: 'bleed', to: 'money', f: 1 }, cls: { track: 'gtrack', mid: 'gmid', mark: 'gmk' } });
  eq(cls(g, 'gmk')[0].style.left, '75.00%'); eq(cls(g, 'gmid').length, 1);
  eq(g.style.backgroundImage, 'linear-gradient(90deg,rgba(' + rgb(P.bleed) + ',1.000),transparent 50%,rgba(' + rgb(P.money) + ',1.000))');
  var e = U.meter({ kind: 'mark', v: null, lo: 0, hi: 1, opacity: 0.45, track: { f: 0.13 } }); eq([cls(e, 'gmk').length, e.style.opacity], [0, '0.45']);
  eq(U.meter({ kind: 'mark', pos: 0.2, track: { from: 'red' } }).getAttribute('data-word'), 'BREAK');
});
t('M4 parts', function () {
  var s = U.meter({ kind: 'parts', parts: [{ n: 3, role: 'money', html: '▲ 3', tip: 'new longs: 3' }, { n: 0, role: 'bleed' }, { n: 1, role: 'faint', textInk: 'ink', html: '1' }] });
  var k = kids(s); eq(k.map(function (x) { return [x.style.flex, seen(x.style.background), x.innerHTML, x.title, x.style.color]; }),
    [['3 1 0', 'rgba(' + rgb(P.money) + ',1.000)', '▲ 3', 'new longs: 3', undefined], ['1 1 0', 'rgba(' + rgb(P.faint) + ',1.000)', '1', '', P.ink]]);
  eq(U.meter({ kind: 'parts', parts: [{ n: 1, role: 'up2' }] }).getAttribute('data-word'), 'BREAK');
});
t('M5 flow', function () {
  var f = U.meter({ kind: 'flow', lo: -50, hi: 50, segs: [{ a: 0, b: 50, tip: 'large' }, { a: 50, b: -50 }], marks: [{ at: 0, cls: 'z' }, { at: -50, cls: 'n' }] });
  var i = f.children.filter(function (x) { return x.tagName === 'i'; }), b = f.children.filter(function (x) { return x.tagName === 'b'; });
  eq(i.map(function (x) { return [x.className, x.style.top, x.style.left, x.style.width, seen(x.style.background)]; }), [['up', '2px', '50.00%', '50.00', P.money].map(function (v, j) { return j === 3 ? '50.00%' : v; }), ['down', '14px', '0.00%', '100.00%', P.bleed]]);
  eq(b.map(function (x) { return [x.className, x.style.left]; }), [['z', '50.00%'], ['n', '0.00%']]);
  eq(U.meter({ kind: 'flow', segs: [] }).getAttribute('data-word'), 'BREAK');
});
t('M6 unknown kind', function () { ok(/not fill, signed, mark, parts or flow/.test(U.meter({ kind: 'pie' }).text())); });
t('C1 columns', function () {
  var c = U.columns({ max: 200, min: 2, round: true, cls: { wrap: 'sess', col: 'sc', top: 'sv', box: 'sbox', label: 'sl' },
    cols: [{ top: '+1%', v: 100, label: 'Asia<span>0-8</span>' }, { v: -1 }, { v: 0 }, { v: null, top: 'No data' }, { v: 50, behind: { v: -100, tip: 'median' }, role: 'mark' }] });
  var bars = c.find(function (x) { return x.tagName === 'i'; });
  eq(bars.map(function (x) { return [x.style.height, x.className, seen(x.style.background)]; }),
     [['50%', 'up', 'rgba(' + rgb(P.money) + ',1.000)'], ['2%', 'down', 'rgba(' + rgb(P.bleed) + ',1.000)'], ['0%', 'up', 'rgba(' + rgb(P.money) + ',1.000)'], ['0%', 'up', 'rgba(' + rgb(P.money) + ',1.000)'], ['25%', 'up', 'rgba(' + rgb(P.mark) + ',1.000)']]);
  var em = c.find(function (x) { return x.tagName === 'em'; })[0]; eq([em.style.height, seen(em.style.borderColor), em.className, em.title], ['50%', 'rgba(' + rgb(P.bleed) + ',1.000)', 'down', 'median']);
  eq(cls(c, 'sl')[0].innerHTML, 'Asia<span>0-8</span>'); eq(cls(c, 'sv')[0].innerHTML, '+1%');
  var b = U.columns({ span: true, max: 3, min: 3, cols: [{ tag: 'button', attrs: { 'data-i': 2 }, v: 0.01, tip: 'A, B', top: '1', label: 'x' }] }), btn = kids(b)[0];
  eq([btn.tagName, btn.getAttribute('type'), btn.getAttribute('data-i'), btn.title, kids(btn).map(function (x) { return x.tagName; })], ['button', 'button', '2', 'A, B', ['span', 'span', 'span']]);
  eq(btn.find(function (x) { return x.tagName === 'i'; })[0].style.height, '3%', 'the least height');
});
t('C2 halves', function () {
  var c = U.columns({ cls: { wrap: 'liq', col: 'col', half: 'h' }, cols: [{ tip: '00:00', halves: [{ f: 0.5, role: 'money' }, { f: null, role: 'bleed' }] }] });
  var col = kids(c)[0], hv = kids(col);
  eq([col.title, hv.map(function (x) { return x.className; })], ['00:00', ['h tp', 'h bt']]);
  eq([kids(hv[0])[0].style.height, seen(kids(hv[0])[0].style.background), kids(hv[1])[0].className], ['50.0%', 'rgba(' + rgb(P.money) + ',1.000)', 'nd']);
  eq(U.columns({ cols: [{ halves: [{ f: 1, role: 'green' }] }] }).getAttribute('data-word'), 'BREAK');
});
t('W1 inkWord', function () {
  var w = U.inkWord({ role: 'money', f: 0.55, text: '▲', cls: 'g' });
  eq([w.tagName, w.className, w.textContent, seen(w.style.color), w.getAttribute('data-kind')], ['span', 'g', '▲', 'rgba(' + rgb(P.money) + ',0.550)', 'inkWord']);
  eq(U.inkWord({ role: 'faint', text: 'x' }).style.color, 'rgba(' + rgb(P.faint) + ',1.000)');
  eq(U.inkWord({ role: 'var(--up)', text: 'x' }).getAttribute('data-word'), 'BREAK');
});
t('K1 every ink a shape sets is the kit\'s', function () {
  var ok1 = Object.keys(P).map(function (k) { return P[k]; }), trip = ok1.map(function (h) { return h.charAt(0) === '#' ? rgb(h) : null; });
  INKS.forEach(function (x) { if (x === 'transparent' || ok1.indexOf(x) >= 0) return; var m = /^rgba\((\d+,\d+,\d+),/.exec(x); ok(m && trip.indexOf(m[1]) >= 0, 'not a kit ink: ' + x); });
  ok(INKS.length > 20, 'inks seen: ' + INKS.length);
});
res.forEach(function (l) { console.log(l); });
console.log('TESTS ' + n + ' of ' + res.length + ' PASS (' + path + ')');
process.exit(n === res.length ? 0 : 1);
