/* test_table_v2.js (UI seat, 31 Oct 2026; UI2 V2.17: test_table_v1.js's 13 tests unchanged + T14-T16 for the R5 options): the kit's one table.
   USE: node test_table_v2.js <static/u2chart.js>     exit 0 = every test PASS
   The kit is loaded whole with a stand-in page (createElement and friends, as test_timechart_v1.js). Planted rows only; no store.
   T1  heads: the plain name and the unit
   T2  numbers as stored; digits only when asked; the minus is U+2212
   T3  empty: null, '' and NaN print ABSENT; a row without the field NO-FIELD<key>; a word of the read path is kept as it is
   T4  a text in a number column, or a value with parts, is BREAK (never a guess)
   T5  provenance on the hover: the cell's read_from, else the row's, else the table's
   T6  sort values: numbers, lower-case text, times as stored; a word has none
   T7  the words are counted per column, by name
   T8  refusals: no columns, no key, a key twice, an unknown kind, no plain name, a code name as the head, a row not a record
   T9  drawn: th = heads, a number cell right-aligned with its hover, a word as a chip with its name, the footer's word counts
   T10 drawn sort: sortKey on a number column, both directions: values in order, words last both times
   T11 a refused spec prints nothingHere with the BREAK; no rows print the HAVE sentence
   T12 a link column draws a link to the row's url
   T13 the exports and the closed word set: table and tableModel exported; every word the table makes is one of the 4 classes
   T14 tone: crit and warn give the shell's colour and weight on the cell; an unknown tone draws plain; a word keeps its chip
   T15 order: a column sorts on another stored field (the time behind its printed text), words and missing values last
   T16 row_class and row_title reach the drawn rows and survive a sort; a table without them draws rows with no class */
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

var COLS = [{ key: 'coin', name: 'coin' }, { key: 'px', name: 'price', unit: 'USD', kind: 'number' },
            { key: 'chg', name: 'change', unit: '%', kind: 'number', digits: 2 }, { key: 'at', name: 'time', unit: 'UTC', kind: 'time' }];
var ROWS = [
  { coin: 'BTC', px: 69012.5, chg: -1.234, at: '10:01:00', read_from: 'row BTC' },
  { coin: 'eth', px: { v: 2500.25, read_from: 'cell ETH px' }, chg: 0.5, at: '10:02:00' },
  { coin: 'SOL', px: null, chg: '', at: '10:03:00' },
  { coin: 'HYPE', px: { word: 'NOT_YET', show: 'NOT-YET<px>', why: 'no save yet' }, at: '10:04:00' },
  { coin: 'XRP', px: NaN, chg: 3, at: '10:00:00' }
];
function model() { return U.tableModel({ columns: COLS, rows: ROWS, read_from: 'the table store' }); }
function cell(M, r, c) { return M.rows[r].cells[c]; }
function drawn(spec) { var host = new Node('div'); var out = U.table(host, spec); return { host: host, out: out }; }
function rowsOf(host) { var tb = host.find(function (x) { return x.tagName === 'tbody'; })[0]; return tb ? tb.children.filter(function (x) { return x.tagName === 'tr'; }) : []; }
function cellText(td) { return td.text().replace(/\s+/g, ' ').trim(); }

t('T1 heads: plain name and unit', function () {
  eq(model().heads, ['coin', 'price (USD)', 'change (%)', 'time (UTC)']);
});
t('T2 numbers as stored, digits when asked, U+2212 minus', function () {
  var M = model();
  eq(cell(M, 0, 1).text, '69012.5'); eq(cell(M, 1, 1).text, '2500.25');
  eq(cell(M, 0, 2).text, '−1.23'); eq(cell(M, 1, 2).text, '0.50');
  var M2 = U.tableModel({ columns: [{ key: 'x', name: 'x', kind: 'number' }], rows: [{ x: -0.1 }, { x: '7' }, { x: 1e-7 }] });
  eq(M2.rows.map(function (r) { return r.cells[0].text; }), ['−0.1', '7', '1e-7']);
});
t('T3 empty words: ABSENT, NO-FIELD<key>, the read path word kept', function () {
  var M = model();
  eq(cell(M, 2, 1).word.word, 'ABSENT'); eq(cell(M, 2, 2).word.word, 'ABSENT'); eq(cell(M, 4, 1).word.word, 'ABSENT');
  eq(cell(M, 3, 2).word.show, 'NO-FIELD<chg>'); eq(cell(M, 3, 2).word.word, 'ABSENT');
  eq(cell(M, 3, 1).word, ROWS[3].px);
  ok(cell(M, 2, 1).text === undefined, 'a word has no text');
});
t('T4 a text in a number column or a value with parts is BREAK', function () {
  var M = U.tableModel({ columns: [{ key: 'x', name: 'x', kind: 'number' }, { key: 'y', name: 'y' }], rows: [{ x: '12abc', y: { a: 1 } }, { x: ' ', y: 'ok' }] });
  eq(M.rows[0].cells[0].word.word, 'BREAK'); eq(M.rows[0].cells[1].word.word, 'BREAK'); eq(M.rows[1].cells[0].word.word, 'BREAK');
});
t('T5 provenance: cell, else row, else table', function () {
  var M = model();
  ok(/from cell ETH px$/.test(cell(M, 1, 1).title), cell(M, 1, 1).title);
  ok(/from row BTC$/.test(cell(M, 0, 1).title), cell(M, 0, 1).title);
  ok(/from the table store$/.test(cell(M, 1, 2).title), cell(M, 1, 2).title);
  ok(cell(M, 0, 1).title.indexOf('price (USD): 69012.5') === 0, cell(M, 0, 1).title);
  eq(cell(M, 2, 1).word.read_from, 'the table store');
});
t('T6 sort values', function () {
  var M = model();
  eq(cell(M, 0, 1).sortv, 69012.5); eq(cell(M, 1, 0).sortv, 'eth'); eq(cell(M, 0, 3).sortv, '10:01:00'); eq(cell(M, 2, 1).sortv, null);
});
t('T7 words counted per column, by name', function () {
  eq(model().words, { px: { 'ABSENT': 2, 'NOT-YET<px>': 1 }, chg: { 'ABSENT': 1, 'NO-FIELD<chg>': 1 } });
});
t('T8 refusals', function () {
  var bad = [
    [{ columns: [] }, 'no columns'], [{ columns: [{ name: 'a' }] }, 'without a key'],
    [{ columns: [{ key: 'a', name: 'a' }, { key: 'a', name: 'b' }] }, 'twice'],
    [{ columns: [{ key: 'a', name: 'a', kind: 'pie' }] }, 'unknown kind'], [{ columns: [{ key: 'a' }] }, 'no plain name'],
    [{ columns: [{ key: 'C0.S_up', name: 'C0.S_up' }] }, 'code name'],
    [{ columns: [{ key: 'a', name: 'a' }], rows: [1] }, 'not a record'], [{ columns: [{ key: 'a', name: 'a' }], rows: {} }, 'not a list']
  ];
  bad.forEach(function (b) {
    var M = U.tableModel(b[0]);
    ok(M.refused && M.refused.word === 'BREAK' && M.refused.why.indexOf(b[1]) >= 0, b[1] + ': ' + JSON.stringify(M.refused));
  });
  ok(!U.tableModel({ columns: [{ key: 'C0.S_up', name: 'C0 rise score' }], rows: [] }).refused, 'a plain name for a code key is fine');
});
t('T9 drawn: heads, number cell, word chip, footer counts', function () {
  var d = drawn({ title: 'coins', columns: COLS, rows: ROWS, read_from: 'the table store' });
  var ths = d.host.find(function (x) { return x.tagName === 'th'; }).map(function (x) { return cellText(x); });
  eq(ths.slice(0, 4), ['coin', 'price (USD)', 'change (%)', 'time (UTC)']);
  var r0 = rowsOf(d.host)[0].children;
  ok(/(^| )num( |$)/.test(r0[1].className), 'number cell class ' + r0[1].className);
  eq(r0[1].textContent, '69012.5'); ok(/from row BTC$/.test(r0[1].title), r0[1].title);
  var r3 = rowsOf(d.host)[3].children;
  var chip = r3[1].find(function (x) { return x.className === 'chip'; })[0];
  ok(chip && chip.textContent === 'NOT-YET<px>', 'the word chip prints its name: ' + (chip && chip.textContent));
  var foot = d.host.find(function (x) { return x.className === 'dtab-foot'; })[0];
  ok(foot && /empty cells by column: /.test(cellText(foot)) && /price 2 ABSENT, 1 NOT-YET<px>/.test(cellText(foot)) &&
     /change 1 ABSENT, 1 NO-FIELD<chg>/.test(cellText(foot)), foot && cellText(foot));
});
t('T10 drawn sort: values in order, words last, both directions', function () {
  var up = rowsOf(drawn({ columns: COLS, rows: ROWS, sortKey: 'px', sortDir: 1 }).host).map(function (r) { return cellText(r.children[0]); });
  var dn = rowsOf(drawn({ columns: COLS, rows: ROWS, sortKey: 'px', sortDir: -1 }).host).map(function (r) { return cellText(r.children[0]); });
  eq(up.slice(0, 2), ['eth', 'BTC']); eq(dn.slice(0, 2), ['BTC', 'eth']);
  eq(up.slice(2).sort(), ['HYPE', 'SOL', 'XRP']); eq(dn.slice(2).sort(), ['HYPE', 'SOL', 'XRP']);
});
t('T11 refused spec and no rows', function () {
  var d = drawn({ columns: [{ key: 'C0.S_up', name: 'C0.S_up' }], rows: [] });
  ok(d.out.refused && /cannot be drawn/.test(cellText(d.host)) && /code name/.test(cellText(d.host)), cellText(d.host));
  var e = drawn({ columns: COLS, rows: [] });
  ok(/the store holds no row for this table/.test(cellText(e.host)), cellText(e.host));
});
t('T12 link column', function () {
  var d = drawn({ columns: [{ key: 'title', name: 'headline', kind: 'link', url: 'url' }], rows: [{ title: 'Fed holds', url: 'https://x/1' }, { title: 'No link' }] });
  var rs = rowsOf(d.host);
  var a = rs[0].children[0].find(function (x) { return x.tagName === 'a'; })[0];
  ok(a && a.href === 'https://x/1' && a.textContent === 'Fed holds', 'the link');
  eq(rs[1].children[0].textContent, 'No link');
});
t('T13 exports and the closed word set', function () {
  ok(typeof U.table === 'function' && typeof U.tableModel === 'function', 'exported');
  var M = model(), cls = {};
  M.rows.forEach(function (r) { r.cells.forEach(function (c) { if (c.word) cls[c.word.word] = 1; }); });
  Object.keys(cls).forEach(function (w) { ok(['ABSENT', 'NOT_YET', 'BREAK', 'HAVE'].indexOf(w) >= 0, 'word class ' + w); });
});

t('T14 tone', function () {
  var cols = [{ key: 'lv', name: 'level', tone: function (r) { return r.t; } }];
  var d = drawn({ columns: cols, rows: [{ lv: '⚑ P1 alert', t: 'crit' }, { lv: '● P2', t: 'warn' }, { lv: 'x', t: 'pink' }, { lv: null, t: 'crit' }] });
  var rs = rowsOf(d.host);
  eq([rs[0].children[0].style.color, rs[0].children[0].style.fontWeight], ['var(--crit)', 700]);
  eq([rs[1].children[0].style.color, rs[1].children[0].style.fontWeight], ['var(--warn)', 600]);
  ok(!rs[2].children[0].style.color, 'unknown tone draws plain');
  ok(rs[3].children[0].find(function (x) { return x.className === 'chip'; }).length === 1, 'a word keeps its chip');
  eq(U.tableModel({ columns: cols, rows: [{ lv: 'a', t: 'crit' }] }).rows[0].cells[0].tone, 'crit');
});
t('T15 order on another field', function () {
  var cols = [{ key: 'seen', name: 'seen', unit: 'UTC', kind: 'time', order: 'us' }];
  var rows = [{ seen: '⚑ NEW 12:00:05', us: 300 }, { seen: '11:59:59', us: 100 }, { seen: '12:00:01', us: 200 }, { seen: '12:01:00' }];
  var up = rowsOf(drawn({ columns: cols, rows: rows, sortKey: 'seen', sortDir: 1 }).host).map(function (r) { return cellText(r.children[0]); });
  var dn = rowsOf(drawn({ columns: cols, rows: rows, sortKey: 'seen', sortDir: -1 }).host).map(function (r) { return cellText(r.children[0]); });
  eq(up, ['11:59:59', '12:00:01', '⚑ NEW 12:00:05', '12:01:00']); eq(dn, ['⚑ NEW 12:00:05', '12:00:01', '11:59:59', '12:01:00']);
});
t('T16 row class and row title', function () {
  var spec = { columns: [{ key: 'a', name: 'a', kind: 'number' }], rows: [{ a: 2, n: 1 }, { a: 1 }],
               row_class: function (r) { return r.n ? 'new' : null; }, row_title: function (r) { return 'rule ' + r.a; }, sortKey: 'a', sortDir: 1 };
  var rs = rowsOf(drawn(spec).host);
  eq(rs.map(function (r) { return [r.className, r.title]; }), [['', 'rule 1'], ['new', 'rule 2']]);
  var plain = rowsOf(drawn({ columns: spec.columns, rows: spec.rows }).host);
  eq(plain.map(function (r) { return [r.className, r.title]; }), [['', ''], ['', '']]);
});

res.forEach(function (l) { console.log(l); });
var total = res.length;
console.log('TESTS ' + n + ' of ' + total + ' PASS (' + path + ')');
process.exit(n === total ? 0 : 1);
