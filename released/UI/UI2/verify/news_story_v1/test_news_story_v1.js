/* test_news_story_v1.js (UI seat, 31 Oct 2026; UI2 V2.17, refactor R5, the News tab first): the News
   tab's story table, NEWS_CAL.storySpec drawn by the real kit (U2C.table) in a stand-in page. Planted stories only; no store.
   N1 the same 7 columns, plain names and units   N2 P1/P2 keep symbol and word, colour by tone   N3 NEW marker and row highlight
   N4 empty values are named words   N5 the row hover keeps rule, stream, story, spread   N6 drawn: link, tone, hover, source, sorts
   USE: node test_news_story_v1.js <static/u2chart.js> <static/news.js>     exit 0 = every test PASS */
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
var STORIES = [
  { cluster_id: 'c1', known_at_utc: 1793440800000000, level: 'P1', coin: 'BTC', kind_word: 'hack', title: 'Exchange halts', url: 'https://example.org/a', n_sources: 3, source: 'wire', trust: 'A', rule: 'R7', stream: 'CRYPTO', spread_min: 2 },
  { cluster_id: 'c2', known_at_utc: 1793440900000000, level: 'P2', coin: '', kind_word: 'macro', title: 'Fed speaks', n_sources: 1, source: 'news', trust: 'B', rule: 'R2', stream: 'TRADFI', spread_min: '' },
  { cluster_id: 'c3', known_at_utc: 1793440700000000, level: 'P3', coin: 'ETH', title: 'Upgrade date', source: 'blog', trust: 'C' }
];
function rowsOf(host) { var tb = host.find(function (x) { return x.tagName === 'tbody'; })[0]; return tb ? tb.children.filter(function (x) { return x.tagName === 'tr'; }) : []; }
function cellText(td) { return td.text().replace(/\s+/g, ' ').trim(); }
function drawn(spec) { var host = new Node('div'); var out = U.table(host, spec); return { host: host, out: out }; }

t('N1 the 7 columns, plain names and units', function () {
  var M = U.tableModel(N.storySpec(STORIES, {}, '/x/news/now.json'));
  ok(!M.refused, JSON.stringify(M.refused));
  eq(M.heads, ['seen (UTC)', 'level', 'coin', 'kind', 'story', 'how many (sources)', 'from']);
});
t('N2 level: symbol and word kept, colour by tone', function () {
  var S = N.storySpec(STORIES, {}, 'f'), M = U.tableModel(S);
  eq(M.rows.map(function (r) { return [r.cells[1].text, r.cells[1].tone || null]; }), [['⚑ P1 alert', 'crit'], ['● P2', 'warn'], ['○ P3', null]]);
});
t('N3 NEW marker and row highlight for a story seen for the first time', function () {
  var S = N.storySpec(STORIES, { c2: 1 }, 'f');
  eq(S.rows.map(function (r) { return r.seen; }), ['10:00:00', '\u2691 NEW 10:01:40', '09:58:20']);
  ok(S.rows[1].seen.indexOf('⚑ NEW ') === 0 && S.rows[0].seen.indexOf('NEW') < 0, 'NEW only on c2');
  eq([S.row_class(S.rows[0]), S.row_class(S.rows[1])], [null, 'new']);
});
t('N4 empty and missing values are named words', function () {
  var M = U.tableModel(N.storySpec(STORIES, {}, 'f'));
  eq(M.rows[1].cells[2].word.show, 'no coin'); eq(M.rows[2].cells[3].word.show, 'NO-FIELD<kind_word>');
  eq(M.rows[2].cells[5].text, '1');
});
t('N5 the row hover keeps rule, stream, story and spread', function () {
  var S = N.storySpec(STORIES, {}, 'f');
  eq(S.row_title(S.rows[0]), 'rule R7 · stream CRYPTO · story c1 · spread 2 min');
  eq(S.row_title(S.rows[1]), 'rule R2 · stream TRADFI · story c2');
});
t('N6 drawn by the kit: link, tone, hover, source, sort by time and by level', function () {
  var d = drawn(N.storySpec(STORIES, { c1: 1 }, '/x/news/now.json'));
  var rs = rowsOf(d.host);
  var a = rs[0].children[4].find(function (x) { return x.tagName === 'a'; })[0];
  ok(a && a.href === 'https://example.org/a', 'story link');
  eq(rs[0].children[1].style.color, 'var(--crit)'); eq(rs[0].className, 'new'); ok(/spread 2 min/.test(rs[0].title), 'row hover');
  ok(/from \/x\/news\/now\.json$/.test(rs[0].children[0].title), rs[0].children[0].title);
  var byTime = N.storySpec(STORIES, {}, 'f'); byTime.sortKey = 'seen'; byTime.sortDir = -1;
  eq(rowsOf(drawn(byTime).host).map(function (r) { return cellText(r.children[4]); }), ['Fed speaks', 'Exchange halts', 'Upgrade date']);
  var newUp = N.storySpec(STORIES, { c3: 1 }, 'f'); newUp.sortKey = 'seen'; newUp.sortDir = 1;   /* "\u2691 NEW 09:58:20" is the earliest: sorted by the stored time, not the printed text */
  eq(rowsOf(drawn(newUp).host).map(function (r) { return cellText(r.children[4]); }), ['Upgrade date', 'Exchange halts', 'Fed speaks']);
  var byLv = N.storySpec(STORIES, {}, 'f'); byLv.sortKey = 'level_word'; byLv.sortDir = 1;
  eq(rowsOf(drawn(byLv).host).map(function (r) { return cellText(r.children[1]); }), ['⚑ P1 alert', '● P2', '○ P3']);
});

res.forEach(function (l) { console.log(l); });
console.log('TESTS ' + n + ' of ' + res.length + ' PASS (' + newsPath + ')');
process.exit(n === res.length ? 0 : 1);
