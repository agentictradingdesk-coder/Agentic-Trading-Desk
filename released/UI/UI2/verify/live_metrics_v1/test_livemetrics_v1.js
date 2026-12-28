/* test_livemetrics_v1.js (UI2 V2.35, UI seat, 2 Nov 2026): the Live metrics tab's specs drawn by the real kit, planted rows. M1 LATE in word, symbol and tone; M2 no cadence is a named word, never late;
   M3 cadence words; M4 a row click picks the code; M5 per coin: value, NaN, stale; M6 the head line counts; M7 empty table says so.
   USE: node test_livemetrics_v1.js <static/u2chart.js> <static/livemetrics.js>     exit 0 = every test PASS */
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
var T = window.U2M;
var late = { code: 'F5', name: 'five', cadence_s: 5, state: 'LATE', age_s: 9.5, newest_as_of_us: 1000000, coins: 2, coins_late: 1, missed: 3, seen_every_s: 5, delay_p50_s: .5, delay_max_s: 2, compute_ms: null };
var noc = { code: 'X', name: '', cadence_s: null, state: 'NO_CADENCE', age_s: 1, newest_as_of_us: 1000000, coins: 1, coins_late: 0, missed: null, seen_every_s: 3, delay_p50_s: .5, delay_max_s: 2, compute_ms: 12 };
t('M1 LATE in word, symbol and tone', function () { var s = T.codeSpec([late]), r = s.rows[0], c = s.columns.filter(function (x) { return x.key === 'st'; })[0]; eq(r.st, '⚠ LATE'); eq(c.tone(r), 'crit'); eq(r.compute.show, 'see compute table'); ok(!s.columns.some(function (x) { return /within/.test(x.name); })); var h = new Node('div'); window.U2C.table(h, s); ok(/LATE/.test(h.text()), 'drawn'); });
t('M2 no cadence: a named word, never late', function () { var s = T.codeSpec([noc]), r = s.rows[0]; eq(r.compute, 12); eq(r.cad.show, 'not listed'); eq(r.st.show, 'not judged'); eq(r.missed.word, 'HAVE'); eq(r.coins_late.word, 'HAVE'); });
t('M3 cadence words', function () { eq(T.cadenceWords(5), '5 s'); eq(T.cadenceWords(30), '30 s'); eq(T.cadenceWords(60), '1 min'); });
t('M4 a row click picks the code', function () { var g = []; var s = T.codeSpec([late], '', function (c) { g.push(c); }); s.on_row(s.rows[0]); eq(g, ['F5']); });
t('M5 per coin', function () { var r = T.coinSpec('F5', [{ coin: 'BTC', side: 1, setting: '', value: null, as_of_us: 1000000, age_s: 1, delay_s: .1, stale: true, state: 'ON_TIME' }]).rows[0]; eq(r.value.word, 'ABSENT'); eq(r.dir, '▲ up'); eq(r.data, '⚠ stale'); eq(r.st, '✓ on time'); });
t('M6 head line', function () { ok(/^2 late · 3 on time · 1 with no cadence/.test(T.headWords({ late: 2, on_time: 3, no_cadence: 1, tail_bytes: 4e6 }))); });
t('M7 empty', function () { var h = new Node('div'); window.U2C.table(h, T.codeSpec([])); ok(/No metric/.test(h.text()), h.text()); });
t('M9 no TEST label (V2.48): the inputs table, its words, compute tables', function () { ok(!/TEST/.test(T.codeSpec([], '', null, true).title)); eq(T.codeSpec([], '', null, true).title, ''); /* V2.63: no title on the inputs table */ ok(!/TEST/.test(T.codeSpec([]).title)); ok(/^LIVE4 inputs, top 52 coins/.test(T.inputWords({ late: 1, on_time: 2, missed: 3 }))); ok(!/TEST/.test(T.clockSpec([]).title)); ok(!/TEST/.test(T.computeSpec([]).title)); var c = T.clockSpec([{ clock: '1 min tick', newest_ms: 1, median_ms: 1, worst_ms: 1, over_100ms: 0, over_1s: 2, n: 3 }]); eq(c.columns.filter(function (x) { return x.key === 'over_1s'; })[0].tone(c.rows[0]), 'crit'); });
t('M10 an empty value names its reason; the hover counts them', function () { var r = T.coinSpec('D', [{ coin: 'BTC', side: 0, setting: '', value: null, empty_reason: 'BOOK_HOLE', as_of_us: 1, age_s: 1, delay_s: 1, stale: false, state: 'ON_TIME' }]).rows[0]; eq(r.value.show, 'BOOK_HOLE'); var s = T.codeSpec([{ code: 'D', cadence_s: 60, state: 'ON_TIME', empty: 2, empty_why: { NO_FILE: 2 } }]); eq(s.rows[0].empty, 2); eq(s.row_title(s.rows[0]), 'D\nempty: NO_FILE 2'); });   // V2.62: the code leads the hover
t('M8 sort and filter survive a redraw', function () { var v = { filters: { nm: 'five' }, sortKey: 'age_s', sortDir: -1 }, s = T.keep(T.codeSpec([late, noc]), v); eq(s.sortKey, 'age_s'); var h = new Node('div'); window.U2C.table(h, s); var x = h.text(); ok(/five/.test(x) && /showing 1 of 2 rows/.test(x), 'filtered: ' + x.slice(200, 700)); s.onsort('coins', 1); eq(v.sortKey, 'coins'); s.onfilter({ nm: 'five' }); eq(v.filters.nm, 'five'); });
t('M11 V2.62 : no metric code column, the name in words, no name said', function () { var s = T.codeSpec([{ code: 'A1.S03', name: 'ef_liq_long_30s', cadence_s: 30, state: 'ON_TIME' }, noc]); ok(!s.columns.some(function (c) { return c.key === 'code'; })); eq(s.columns[0].key, 'nm'); eq(s.rows[0].nm, 'ef liq long 30s'); eq(s.rows[1].nm.show, 'no name'); var h = new Node('div'); window.U2C.table(h, s); ok(!/A1\.S03/.test(h.text()), 'no code drawn'); eq(T.coinSpec('A1.S03', [], '', 'ef_liq_long_30s').title, 'ef liq long 30s: newest value per coin'); });
res.forEach(function (x) { console.log(x); });
var bad = res.filter(function (x) { return x.indexOf('FAIL') === 0; }).length;
console.log('LIVE METRICS PAGE ' + (bad ? 'FAIL' : 'PASS') + ' ' + n + ' of ' + res.length);
process.exit(bad ? 3 : 0);
