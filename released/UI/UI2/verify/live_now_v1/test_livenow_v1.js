/* test_livenow_v1.js (UI2 V2.38, UI seat, 3 Nov 2026): the Live tab's new-metrics specs drawn by the real kit, planted rows. G1 group rows, late tone, the open mark; G2 a click picks;
   G3 metric rows: name, value, empty reason, LATE word and tone; G4 strip words, TEST, counts; G5 compute words per store; G6 empty tables say so.
   USE: node test_livenow_v1.js <static/u2chart.js> <static/livenow.js>     exit 0 = every test PASS */
var fs = require('fs');
var path = process.argv[2], tPath = process.argv[3];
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
new Function(fs.readFileSync(tPath, 'utf8'))();
var T = window.U2N;
t('G1 group rows', function () { var h0 = new Node('div'); ok(!window.U2C.table(h0, T.groupSpec('x', [{ group: 'C1', n: 1, late: 0, empty: 0 }])).refused, 'drawn'); var s = T.groupSpec('x', [{ group: 'C1', n: 3, late: 1, empty: 0 }, { group: 'E2', n: 2, late: 0, empty: 1 }], '', null, 'E2'); eq(s.rows[0].pick, '▸'); eq(s.rows[1].pick, '▾'); eq(s.columns.filter(function (c) { return c.key === 'late'; })[0].tone(s.rows[0]), 'crit'); });
t('G2 a click picks the group', function () { var g = []; var s = T.groupSpec('x', [{ group: 'C1', n: 1, late: 0, empty: 0 }], '', function (x) { g.push(x); }); s.on_row(s.rows[0]); eq(g, ['C1']); });
t('G3 metric rows', function () { var s = T.metricSpec('x', [{ code: 'D2.S01', name: 'd2', value: null, empty_reason: 'BOOK_HOLE', cadence_s: 60, state: 'LATE', since_arrival_s: 70, as_of_us: 1000000, delay_s: 2 }, { code: 'A', name: '', value: 1.5, cadence_s: 5, state: 'ON_TIME' }, { code: 'W', name: 'w', value: 'LONGS_PAY', cadence_s: 60, state: 'ON_TIME' }]), r = s.rows[0];
  eq(r.value.show, 'BOOK_HOLE'); eq(r.st, '⚠ LATE'); eq(s.columns.filter(function (c) { return c.key === 'st'; })[0].tone(r), 'crit'); eq(r.cad, '1 min'); eq(s.rows[1].name.show, 'no name'); eq(s.rows[1].st, '✓ on time'); var h = new Node('div'); window.U2C.table(h, s); ok(/BOOK.HOLE|BOOK_HOLE/.test(h.text()), h.text().slice(0, 200)); ok(/LONGS.PAY/.test(h.text()), 'the word drawn'); });
t('G4 strip words', function () { eq(T.stripWords({ coin: 'BTC', coin_rows: [1, 2], coin_late: 1, market_rows: [1], market_late: 0 }), 'New live metrics: BTC 2 (1 late) · market 1 (0 late) · below the chart'); ok(/not read yet/.test(T.stripWords(null))); });
t('G5 compute words', function () { ok(/coin 1 ms now, worst 2 ms, 1 of 3 over 1 s/.test(T.computeWords({ stores: { coin: { clocks: [{ clock: '1 min tick', newest_ms: 1, worst_ms: 2, over_1s: 1, n: 3 }] } } }))); });
t('G7 gaps words', function () { eq(T.gapWords({ rows: [] }), 'Gaps today: none written'); ok(/^Gaps today \(no value, never backfilled\): 11:41 to 12:16 UTC, 36 min \(runner WATCHDOG killed/.test(T.gapWords({ rows: [{ from_utc: '2026-11-03T11:41:00Z', to_utc: '2026-11-03T12:16:00Z', minutes: '36', cause: 'runner WATCHDOG killed job 1 at 2 s' }] }))); });
t('G6 empty', function () { var h = new Node('div'); window.U2C.table(h, T.groupSpec('x', [])); ok(/No new live metric/.test(h.text()), h.text().slice(0, 300)); });
res.forEach(function (x) { console.log(x); });
var bad = res.filter(function (x) { return x.indexOf('FAIL') === 0; }).length;
console.log('LIVE NOW PAGE ' + (bad ? 'FAIL' : 'PASS') + ' ' + n + ' of ' + res.length);
process.exit(bad ? 3 : 0);
