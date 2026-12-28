/* test_day_about_r5_v1.js (UI seat, 31 Oct 2026; UI2 V2.25, refactor R5, the Day tab's live table): the clicked metric's about table, d0bAboutSpec (static/dayone.js) drawn by the real kit (U2C.table) in a stand-in page.
   Planted metrics only; no store.
   A1 the rows in the same order, plain heads, no sort   A2 the same words as the old hand table, row by row (3 planted metrics)
   A3 an empty value wears a named word (was a blank)   A4 drawn by the kit: the field cell muted (u), the clock's reason on the row's
   hover, the catalogue file on the value's hover
   USE: node test_day_about_r5_v1.js <static/u2chart.js> <static/dayone.js>     exit 0 = every test PASS */
var fs = require('fs');
var path = process.argv[2], dayPath = process.argv[3];
var src = fs.readFileSync(path, 'utf8'), day = fs.readFileSync(dayPath, 'utf8');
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
var i = day.indexOf('function d0bAboutSpec('), j = day.indexOf('function d0bDay0(D)');
if (i < 0 || j < 0 || j < i) { console.log('FAIL no d0bAboutSpec in ' + dayPath); process.exit(1); }
var d0bAboutSpec = new Function(day.slice(i, j) + '\nreturn d0bAboutSpec;')();
/* the old hand table's rows (dayone.js V2.24, drawAbout), kept here to prove the same words */
function oldRows(it, cols, lab, ck) {
  var out = [];
  (cols.length && it.cells ? cols : []).forEach(function (c, k) { out.push([c, it.cells[k] || '']); });
  if (!cols.length || !it.cells) out.push(['words', it.label || '']);
  out.push(['unit', it.unit || '']);
  if (lab) [['code', (it.code || '') + ' · part ' + (it.part || '')], ['may', it.use_may || ''], ['never', it.use_never || '']].forEach(function (q) { out.push(q); });
  if (ck.ruled) out.push(['clock ruled', ck.ruled]);
  if (ck.built) out.push(['clock built', ck.built]);
  return out;
}
var M1 = { it: { code: 'L0B.spread_bp', part: 'L0B', cells: ['spread', 'bp', '1 min'], unit: 'bp', use_may: 'compare coins', use_never: 'as a price' },
           cols: ['name', 'unit', 'clock'], lab: true, ck: { ruled: '1 min', why: 'the producer stamps each minute', from: '/planted/clock.tsv', built: '1 min' } };
var M2 = { it: { label: 'depth at 10 bp', unit: '' }, cols: [], lab: false, ck: {} };
var M3 = { it: { code: 'X.q', part: '', cells: ['q', ''], unit: 'n', use_may: '', use_never: 'alone' }, cols: ['name', 'unit'], lab: true, ck: { built: '5 min' } };
function spec(m, rf) { return d0bAboutSpec(m.it, m.cols, m.lab, m.ck, rf); }
function rowsOf(host) { var tb = host.find(function (x) { return x.tagName === 'tbody'; })[0]; return tb ? tb.children.filter(function (x) { return x.tagName === 'tr'; }) : []; }
function cellText(td) { return td.text().replace(/\s+/g, ' ').trim(); }

t('A1 the rows in the same order, plain heads, no sort', function () {
  var S = spec(M1, '/planted/METRICS_V1.tsv'), Mo = U.tableModel(S);
  ok(!Mo.refused, JSON.stringify(Mo.refused));
  eq(Mo.heads, ['field', 'value']); eq(S.sortKey, null);
  eq(S.rows.map(function (r) { return r.field; }), ['name', 'unit', 'clock', 'unit', 'code', 'may', 'never', 'clock ruled', 'clock built']);
  eq(spec(M2, 'f').rows.map(function (r) { return r.field; }), ['words', 'unit']);
});
t('A2 the same words as the old hand table, row by row', function () {
  [M1, M2, M3].forEach(function (m, q) {
    var Mo = U.tableModel(spec(m, 'f')), o = oldRows(m.it, m.cols, m.lab, m.ck);
    eq(Mo.rows.length, o.length, 'metric ' + q + ' rows');
    Mo.rows.forEach(function (mr, k) {
      eq(mr.cells[0].text, o[k][0], 'metric ' + q + ' field ' + k);
      if (o[k][1] !== '') eq(mr.cells[1].text, o[k][1], 'metric ' + q + ' ' + o[k][0]);
    });
  });
});
t('A3 an empty value wears a named word (was a blank)', function () {
  var Mo = U.tableModel(spec(M3, 'f'));
  eq(Mo.rows.map(function (mr) { return mr.cells[1].word ? mr.cells[1].word.show : mr.cells[1].text; }), ['q', 'none', 'n', 'X.q · part ', 'none', 'alone', '5 min']);
  eq(Mo.rows[1].cells[1].word.why, 'the catalogue gives this metric no unit');
  eq(U.tableModel(spec(M2, 'f')).rows[1].cells[1].word.show, 'none');
});
t('A4 drawn by the kit: the field cell muted, the clock reason on the row, the catalogue on the value', function () {
  var host = new Node('div'); var out = U.table(host, spec(M1, '/planted/METRICS_V1.tsv'));
  ok(!out || !out.refused, 'drawn');
  var rs = rowsOf(host);
  eq(rs.length, 9);
  eq(rs.map(function (r) { return cellText(r.children[0]); }), ['name', 'unit', 'clock', 'unit', 'code', 'may', 'never', 'clock ruled', 'clock built']);
  ok(/(^| )u( |$)/.test(rs[0].children[0].className), 'field cell muted: ' + rs[0].children[0].className);
  ok(!/(^| )u( |$)/.test(rs[0].children[1].className), 'value cell not muted');
  eq(rs[7].title, 'the producer stamps each minute\n/planted/clock.tsv');
  ok(!rs[6].title, 'no hover on a row without a reason: ' + rs[6].title);
  ok(/from \/planted\/METRICS_V1\.tsv$/.test(rs[4].children[1].title), rs[4].children[1].title);
});

res.forEach(function (l) { console.log(l); });
console.log('TESTS ' + n + ' of ' + res.length + ' PASS (' + dayPath + ')');
process.exit(n === res.length ? 0 : 1);
