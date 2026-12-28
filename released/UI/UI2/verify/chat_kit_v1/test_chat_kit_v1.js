/* test_chat_kit_v1.js (UI seat, 4 Nov 2026; UI2 V2.45, V2.46): the chat's two kit functions U2C.chatThread and U2C.chatComposer drawn by the real kit in a stand-in page.
   Planted events only; no runner, no store.
   K1 an empty chat shows the greeting and the trading logo (V2.46)   K2 a turn: his message, the folded steps (closed, a click opens), Claude's text   K3 a result text is shown once:
   only when nothing streamed   K4 the live dot while a turn runs, gone when it ends; Thinking while only his message is there   K5 an error says so with a symbol, not colour alone
   K6 the text: code, bold, list, fence; markup stays text   K7 the composer: Enter sends the trimmed text, Shift+Enter does not, empty says so, busy = Stop   K8 no innerHTML in the chat code   K9 (V2.46) the Send button carries the trend arrow, Stop the square, and the layout is full width with a centered column
   USE: node test_chat_kit_v1.js <static/u2chart.js>     exit 0 = every test PASS */
var fs = require('fs');
var src = fs.readFileSync(process.argv[2], 'utf8');
var res = [], n = 0;
function t(name, fn) { try { fn(); res.push('PASS ' + name); n++; } catch (e) { res.push('FAIL ' + name + ' ' + (e && e.message)); } }
function eq(x, y, m) { if (JSON.stringify(x) !== JSON.stringify(y)) throw new Error((m || '') + ' ' + JSON.stringify(x) + ' != ' + JSON.stringify(y)); }
function ok(c, m) { if (!c) throw new Error(m || 'not true'); }

function Node(tag) { this.tagName = tag; this.children = []; this.style = {}; this.attrs = {}; this.textContent = ''; this.className = ''; this.title = ''; this.handlers = {}; this.value = ''; }
Node.prototype.append = function () { for (var i = 0; i < arguments.length; i++) { var c = arguments[i]; if (typeof c === 'string') c = { text: c, children: [], isText: true }; else if (c) c.parentNode = this; this.children.push(c); } };
Node.prototype.appendChild = function (c) { this.append(c); return c; };
Node.prototype.replaceChildren = function () { this.children = []; this.append.apply(this, arguments); };
Node.prototype.setAttribute = function (k, v) { this.attrs[k] = String(v); };
Node.prototype.getAttribute = function (k) { return this.attrs[k]; };
Node.prototype.addEventListener = function (k, f) { this.handlers[k] = f; };
Node.prototype.focus = function () { this.focused = true; };
Node.prototype.text = function () { return [this.textContent].concat(this.children.map(function (c) { return c.isText ? c.text : c.text ? c.text() : ''; })).join(''); };
Node.prototype.find = function (pred) { var out = []; (function walk(x) { if (!x.isText && pred(x)) out.push(x); x.children.forEach(function (c) { if (c && c.children) walk(c); }); })(this); return out; };
function cls(host, c) { return host.find(function (x) { return (' ' + x.className + ' ').indexOf(' ' + c + ' ') >= 0; }); }
var head = new Node('head');
global.document = { createElement: function (t) { return new Node(t); }, createElementNS: function (ns, t) { return new Node(t); }, head: head, body: new Node('body'),
  getElementById: function (id) { return head.find(function (x) { return x.id === id; })[0] || null; } };
global.window = global;
global.location = { href: 'http://x/chat/', pathname: '/chat/', search: '', origin: 'http://x' };
new Function(src)();
var U = window.U2C;
function host() { return new Node('div'); }

var TURN = [{ k: 'user', t: 'How many bursts?' }, { k: 'start' }, { k: 'text', t: 'Let me ' }, { k: 'tool', id: 'a', name: 'Bash', line: 'Ran ls /x' }, { k: 'tool_done', id: 'a', ok: true },
  { k: 'tool', id: 'b', name: 'Read', line: 'Read /x/y.md' }, { k: 'tool_done', id: 'b', ok: true }, { k: 'text', t: 'There were 212.' }, { k: 'done', text: 'Let me There were 212.' }];

t('K1 an empty chat shows the greeting and the trading logo', function () {
  var h = host(), m = U.chatThread(h, [], { greeting: 'Hey there' });
  eq(m.blocks.length, 0); ok(h.text().indexOf('Hey there') >= 0);
  eq(h.find(function (x) { return x.tagName === 'rect'; }).length, 3, 'three candle bodies'); eq(h.find(function (x) { return x.tagName === 'line'; }).length, 3, 'three wicks');
  ok(h.find(function (x) { return x.attrs && x.attrs.stroke === '#d95926'; }).length === 0, 'no orange (the lost-money signal) in the logo');
});
t('K2 a turn: his message, folded steps closed, Claude text; a click opens the steps', function () {
  var h = host(), m = U.chatThread(h, TURN);
  eq(m.blocks.map(function (b) { return b.kind; }), ['user', 'answer', 'steps', 'answer']);
  eq(m.blocks[2].lines, ['Ran ls /x', 'Read /x/y.md']);
  ok(cls(h, 'chat-user')[0].text().indexOf('How many bursts?') >= 0);
  var st = cls(h, 'chat-steps')[0], btn = st.find(function (x) { return x.tagName === 'button'; })[0];
  ok(btn.text().indexOf('2 steps: Read /x/y.md') >= 0, btn.text()); eq(btn.getAttribute('aria-expanded'), 'false'); ok(st.className.indexOf('open') < 0);
  btn.handlers.click(); ok(st.className.indexOf('open') >= 0); eq(btn.getAttribute('aria-expanded'), 'true'); btn.handlers.click(); ok(st.className.indexOf('open') < 0);
});
t('K3 a result text is shown once: only when nothing streamed', function () {
  eq(U.chatThread(host(), TURN).blocks.filter(function (b) { return b.kind === 'answer'; }).map(function (b) { return b.text; }), ['Let me ', 'There were 212.']);
  var m = U.chatThread(host(), [{ k: 'user', t: 'q' }, { k: 'done', text: 'Only the result' }]);
  eq(m.blocks.map(function (b) { return b.text; }), ['q', 'Only the result']);
});
t('K4 the live dot while a turn runs, gone when it ends', function () {
  var run = TURN.slice(0, 5), h = host(), m = U.chatThread(h, run);
  ok(m.live); eq(cls(h, 'chat-dot').length, 1);
  h = host(); m = U.chatThread(h, TURN); ok(!m.live); eq(cls(h, 'chat-dot').length, 0);
  h = host(); m = U.chatThread(h, [{ k: 'user', t: 'q' }]); ok(m.live); ok(h.text().indexOf('Thinking') >= 0); eq(cls(h, 'chat-dot').length, 1);
});
t('K5 an error says so with a symbol, not colour alone', function () {
  var h = host(), m = U.chatThread(h, [{ k: 'user', t: 'q' }, { k: 'error', t: 'Not logged in' }]);
  ok(!m.live); ok(cls(h, 'chat-err')[0].text().indexOf('⚠ Not logged in') === 0);
});
t('K6 the text: code, bold, list, fence; markup stays text', function () {
  var h = host();
  U.chatThread(h, [{ k: 'text', t: 'Use `ls` and **this**.\n\n- one\n- two\n\n```\nprint(1)\n```\n\n<script>x</script>' }]);
  eq(h.find(function (x) { return x.tagName === 'code'; })[0].text(), 'ls'); eq(h.find(function (x) { return x.tagName === 'b'; })[0].text(), 'this');
  eq(h.find(function (x) { return x.tagName === 'li'; }).map(function (x) { return x.text(); }), ['one', 'two']);
  eq(h.find(function (x) { return x.tagName === 'pre'; })[0].text(), 'print(1)');
  ok(h.text().indexOf('<script>x</script>') >= 0 && !h.find(function (x) { return x.tagName === 'script'; }).length);
});
t('K7 the composer: Enter sends the trimmed text, Shift+Enter does not, empty says so, busy = Stop', function () {
  var sent = [], stops = 0, h = host(), c = U.chatComposer(h, { hint: 'Read-only', model: 'Opus', onsend: function (v) { sent.push(v); }, onstop: function () { stops++; } });
  var key = function (o) { var pd = 0; o.preventDefault = function () { pd++; }; c.ta.handlers.keydown(o); return pd; };
  c.ta.value = '  hello  '; eq(key({ key: 'Enter', shiftKey: true }), 0); eq(sent, []);
  eq(key({ key: 'Enter', shiftKey: false }), 1); eq(sent, ['hello']); eq(c.ta.value, '');
  c.send.handlers.click(); ok(h.text().indexOf('Write a question first') >= 0); eq(sent.length, 1);
  c.set(true); eq(c.send.getAttribute('aria-label'), 'Stop'); c.ta.value = 'x'; key({ key: 'Enter' }); eq(sent.length, 1, 'no send while busy'); c.send.handlers.click(); eq(stops, 1);
  c.set(false); eq(c.send.getAttribute('aria-label'), 'Send'); ok(h.text().indexOf('Opus') >= 0);
  c.words('Read-only · 2025-09-01 to 2026-09-30', 'Sonnet'); ok(h.text().indexOf('2026-09-30') >= 0 && h.text().indexOf('Sonnet') >= 0 && h.text().indexOf('Opus') < 0);
});
t('K8 no innerHTML in the chat code', function () {
  var a = src.indexOf('function chatCSS'), b = src.indexOf('function chatComposer'); b = src.indexOf('\n}\n', b);
  ok(a > 0 && b > a); ok(src.slice(a, b).indexOf('innerHTML') < 0);
});
t('K9 Send = the trend arrow, Stop = the square; full width, centered column', function () {
  var h = host(), c = U.chatComposer(h, {});
  ok(c.send.find(function (x) { return x.tagName === 'polyline'; }).length === 2, 'trend line + head'); ok(c.send.text().indexOf('↑') < 0, 'no plain arrow');
  c.set(true); eq(c.send.text(), '■'); eq(c.send.find(function (x) { return x.tagName === 'polyline'; }).length, 0);
  c.set(false); ok(c.send.find(function (x) { return x.tagName === 'polyline'; }).length === 2, 'arrow back');
  var css = head.find(function (x) { return x.id === 'u2c-chat'; })[0].textContent;
  ok(css.indexOf('main:has(.chat-main){max-width:none') >= 0, 'page full width'); ok(/\.chat-wrap\{[^}]*margin:0 auto/.test(css), 'column centered'); ok(css.indexOf('text-align:center') >= 0, 'greeting centered');
});
console.log(res.join('\n')); console.log(n + '/' + res.length + ' PASS'); process.exit(n === res.length ? 0 : 1);
