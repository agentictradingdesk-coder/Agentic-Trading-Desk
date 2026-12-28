/* test_crew_page_v1.js (UI2 V2.55, Scribe, 8 Dec 2026): the Crew tab's specs and page drawn by the real kit, planted feed.
   V2.56, the board:
   W1 each state to its column (Waiting, Working with blocked and stuck, Done today with failed, Needs you); an unknown state kept in Working and said
   W2 a card: name (You for the owner), initial, time in the feed's zone, the task, chips (tag, from, times, open for); closed cards have no "open"
   W3 messages as stored, newest first, from -> to  W4 the feed's age: fresh vs old (a warning)
   W5 the page: a card when the feed could not be read; else four columns with counts, an empty column says so, the messages section
   USE: node test_crew_page_v1.js <static/u2chart.js> <static/crew.js>     exit 0 = every test PASS */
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
global.location = { href: 'http://x/crew/', pathname: '/crew/', search: '', origin: 'http://x' };
global.setTimeout = function () { return 0; }; global.clearTimeout = function () {};
new Function(fs.readFileSync(tPath, 'utf8'))();
var W = window.U2W;
var open = [{ agent: 'owner', state: 'needs you', what: 'Keeper wrote to you: x', since: '2026-12-08T10:00:00Z', from: 'Keeper', times: 3 },
            { agent: 'tester', state: 'working', what: 'build y: step T2', since: '2026-12-08T15:00:00Z', from: 'lab owner', step_since: '2026-12-08T15:30:00Z' }];
var closed = [{ agent: 'scribe', state: 'done', what: 'hourly check', since: '2026-12-08T14:02:00Z', from: '' }, { agent: 'baker', state: 'failed', what: 'build', since: '2026-12-08T13:00:00Z' }];
var msgs = [{ time: '2026-12-08T15:50:20Z', from: 'Keeper', to: 'Tester5', subject: 'your open steps', id: 'a' }, { time: '2026-12-08T15:50:19Z', from: 'Labowner', to: 'Maestro', subject: 'T3', id: 'b' }];
var NOW = Date.parse('2026-12-08T16:00:00Z');
var P = { zone: 'Europe/Berlin', open: open.concat([{ agent: 'lab owner', state: 'case', what: 'k', since: '' }, { agent: 'x', state: 'blocked', what: 'b', since: '' }]),
  closed: closed, other: [{ agent: 'z', state: 'odd', what: 'o', since: '' }], messages: msgs };
t('W1 columns', function () {
  var b = W.board(P, NOW);
  eq(b.waiting.length, 0); eq(b.working.map(function (c) { return c.ask; }), ['build y: step T2', 'k', 'b', 'o']); eq(b.needs.length, 1);
  eq(b.done.map(function (c) { return c.ask; }), ['hourly check', 'build']);
  ok(b.working[3].chips.some(function (x) { return x.text === 'state: odd' && x.warn; }), 'unknown state said');
  ok(b.working[1].chips[0].text === 'stuck' && b.working[2].chips[0].text === 'blocked' && b.done[1].chips[0].text === 'failed');
});
t('W2 a card', function () {
  var c = W.cardOf(open[0], 'Europe/Berlin', NOW);
  eq([c.name, c.av, c.time, c.need], ['You', 'Y', '11:00', true]); eq(c.chips.map(function (x) { return x.text; }), ['from Keeper', '3 times', 'open 6.0 h']);
  var w = W.cardOf(open[1], 'Europe/Berlin', NOW); eq([w.name, w.av, w.time, w.run], ['Tester', 'T', '16:00', true]); ok(/this step since 16:30/.test(w.hover));
  var d = W.cardOf(closed[0], 'Europe/Berlin', NOW); ok(!d.chips.some(function (x) { return /^open/.test(x.text); }), 'closed has no open chip');
});
t('W3 messages', function () {
  eq(W.messages(P).map(function (r) { return r.time + ' ' + r.from + '>' + r.to + ' ' + r.subject; }), ['16:50 Keeper>Tester5 your open steps', '16:50 Labowner>Maestro T3']);
});
t('W4 feed age', function () {
  ok(/updated 16:59/.test(W.feedWords({ drawn: '2026-12-08T15:59:00Z', age_s: 42, old: false, zone: 'Europe/Berlin' })));
  ok(/^⚠ .*10 min/.test(W.feedWords({ drawn: '2026-12-08T15:50:00Z', age_s: 600, old: true, zone: 'Europe/Berlin' })));
});
t('W5 the page', function () {
  var m = new Node('main');
  W.page({ _sub: 's', card: { word: 'NOT_YET', why: 'the crew tick has not written its feed yet' } }, m);
  ok(/could not be read/.test(m.text()) && /not written its feed/.test(m.text()), m.text());
  m = new Node('main');
  W.page({ _sub: 's', zone: 'Europe/Berlin', drawn: '2026-12-08T15:59:00Z', age_s: 5, old: false, open: open, closed: closed, messages: msgs, read_from: 'f' }, m);
  var x = m.text();
  ok(/Waiting\s+0/.test(x) && /Nothing waiting/.test(x) && /Working\s+1/.test(x) && /Done today\s+2/.test(x) && /Needs you\s+1/.test(x), x);
  ok(/hourly check/.test(x) && /your open steps/.test(x) && /Messages · 2, since /.test(x) && /Keeper → Tester5/.test(x), x);
  eq(m.className, 'kb-main');
});
console.log(res.join('\n')); console.log(n + ' of ' + res.length + ' PASS'); process.exit(n === res.length ? 0 : 3);
