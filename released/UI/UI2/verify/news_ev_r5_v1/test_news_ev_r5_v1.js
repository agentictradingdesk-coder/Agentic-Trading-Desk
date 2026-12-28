/* test_news_ev_r5_v1.js (UI seat, 31 Oct 2026; UI2 V2.24, refactor R5, the last News table):
   the event drawer's fields, NEWS_CAL.evFields drawn by the real kit (U2C.table) in a stand-in page. Planted events only; no store.
   E1 the same 7 fields in the same order, plain heads   E2 the same words as the old hand table, field by field
   E3 an empty field wears a named word (was a blank)    E4 drawn by the kit: 7 rows, the field cell muted, the source on hover, kept order
   USE: node test_news_ev_r5_v1.js <static/u2chart.js> <static/news.js>     exit 0 = every test PASS */
var fs = require('fs');
var path = process.argv[2], newsPath = process.argv[3];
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

var N = require(require('path').resolve(newsPath));
var EV = [
  { event_id: 'e1', name: 'CPI', impact: 'P1', stream: 'TRADFI', coin: 'MARKET', status: 'scheduled', source: 'bls', trust: 'A', known_since_utc: 1793440800000000, time_utc: 1793480000000000 },
  { event_id: 'e2', name: 'ETH upgrade', impact: 'P2', stream: 'CRYPTO', coin: 'ETH', status: 'confirmed', source: 'blog', trust: 'B' },
  { name: 'Unlock', impact: 'P3', stream: 'CRYPTO', coin: '', status: '', source: '', trust: '' }
];
/* the old hand table's words (news.js V2.23, evDetail), kept here to prove the same words */
function oldWords(r) {
  function imp(r) { return r.impact === 'P1' ? '⚑ ' : r.impact === 'P2' ? '● ' : '○ '; }
  return [['impact', imp(r) + (r.impact === 'P1' ? 'P1, high: alert 30 min before and at the time' : r.impact === 'P2' ? 'P2, medium: a mark at the time' : (r.impact || ''))],
   ['kind', r.stream === 'TRADFI' ? 'macro (traditional markets)' : 'crypto'], ['coin', r.coin === 'MARKET' ? 'the whole market' : (r.coin || '')],
   ['status', r.status || ''], ['source', (r.source || '') + ' · trust ' + (r.trust || '')],
   ['known since', r.known_since_utc ? new Date(Number(r.known_since_utc) / 1000).toISOString().slice(0, 16).replace('T', ' ') + ' UTC' : 'fixed schedule'],
   ['event id', r.event_id || '']];
}
function rowsOf(host) { var tb = host.find(function (x) { return x.tagName === 'tbody'; })[0]; return tb ? tb.children.filter(function (x) { return x.tagName === 'tr'; }) : []; }
function cellText(td) { return td.text().replace(/\s+/g, ' ').trim(); }

t('E1 the same 7 fields in the same order, plain heads', function () {
  var S = N.evFields(EV[0], '/x/news/calendar.json'), M = U.tableModel(S);
  ok(!M.refused, JSON.stringify(M.refused));
  eq(M.heads, ['field', 'value']);
  eq(S.rows.map(function (r) { return r.field; }), ['impact', 'kind', 'coin', 'status', 'source', 'known since', 'event id']);
  eq(S.sortKey, null);
});
t('E2 the same words as the old hand table, field by field', function () {
  EV.forEach(function (r) {
    var M = U.tableModel(N.evFields(r, 'f')), o = oldWords(r);
    M.rows.forEach(function (mr, i) {
      eq(mr.cells[0].text, o[i][0], 'field ' + i);
      if (o[i][1] !== '') eq(mr.cells[1].text, o[i][1], (r.event_id || 'e3') + ' ' + o[i][0]);
    });
  });
});
t('E3 an empty field wears a named word (was a blank)', function () {
  var M = U.tableModel(N.evFields(EV[2], 'f'));
  eq([M.rows[2].cells[1].word.show, M.rows[3].cells[1].word.show, M.rows[6].cells[1].word.show], ['no coin', 'no status', 'no id']);
  eq(M.rows[4].cells[1].text, ' · trust ');
  ok(!M.rows[0].cells[1].word && !M.rows[5].cells[1].word, 'impact and known since are never empty');
  eq(U.tableModel(N.evFields(EV[1], 'f')).rows[5].cells[1].text, 'fixed schedule');
});
t('E4 drawn by the kit: 7 rows, the field cell muted, the source on hover, the order kept', function () {
  var host = new Node('div'); var out = U.table(host, N.evFields(EV[0], '/x/news/calendar.json'));
  ok(!out || !out.refused, 'drawn');
  var rs = rowsOf(host);
  eq(rs.length, 7);
  eq(rs.map(function (r) { return cellText(r.children[0]); }), ['impact', 'kind', 'coin', 'status', 'source', 'known since', 'event id']);
  ok(/(^| )src( |$)/.test(rs[0].children[0].className), 'field cell muted: ' + rs[0].children[0].className);
  ok(!/(^| )src( |$)/.test(rs[0].children[1].className), 'value cell not muted');
  ok(/from \/x\/news\/calendar\.json$/.test(rs[1].children[1].title), rs[1].children[1].title);
  eq(cellText(rs[2].children[1]), 'the whole market');
});

res.forEach(function (l) { console.log(l); });
console.log('TESTS ' + n + ' of ' + res.length + ' PASS (' + newsPath + ')');
process.exit(n === res.length ? 0 : 1);
