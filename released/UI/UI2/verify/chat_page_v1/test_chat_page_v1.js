/* test_chat_page_v1.js (UI seat, 4 Nov 2026; UI2 V2.45, V2.46 same-origin): the Chat tab's page (static/chat.js) on the real kit with a scripted runner (a fake fetch). Planted only; no network, no store. V2.46: every call goes to /chatrun/... on the page's own address (the pane reaches only that port); a failed call is SAID in the thread (P8).
   P1 the stream parser: chunks split anywhere, a broken line skipped, the unfinished rest kept   P2 the words: window, model, links, a chat id only in its own shape
   P3 an empty chat: the greeting, the window and model words, the side bar (New chat and the saved chats, the open one marked)   P4 a send: the message and the answer stream in, the box
   goes back to Send   P5 a refused send (still answering) says so in the thread   P6 no runner: what it shows and why, no composer   P7 the page draws nothing of its own (no svg, no style)
   USE: node test_chat_page_v1.js <static/u2chart.js> <static/chat.js>     exit 0 = every test PASS */
var fs = require('fs');
var kitSrc = fs.readFileSync(process.argv[2], 'utf8'), pageSrc = fs.readFileSync(process.argv[3], 'utf8');
var res = [], n = 0;
function t(name, fn) { return Promise.resolve().then(fn).then(function () { res.push('PASS ' + name); n++; }, function (e) { res.push('FAIL ' + name + ' ' + (e && e.message)); }); }
function eq(x, y, m) { if (JSON.stringify(x) !== JSON.stringify(y)) throw new Error((m || '') + ' ' + JSON.stringify(x) + ' != ' + JSON.stringify(y)); }
function ok(c, m) { if (!c) throw new Error(m || 'not true'); }
function tick() { return new Promise(function (r) { setTimeout(r, 20); }); }

function Node(tag) { this.tagName = tag; this.children = []; this.style = {}; this.attrs = {}; this.textContent = ''; this.className = ''; this.title = ''; this.handlers = {}; this.value = ''; this.href = ''; }
Node.prototype.append = function () { for (var i = 0; i < arguments.length; i++) { var c = arguments[i]; if (typeof c === 'string') c = { text: c, children: [], isText: true }; else if (c) c.parentNode = this; this.children.push(c); } };
Node.prototype.appendChild = function (c) { this.append(c); return c; };
Node.prototype.replaceChildren = function () { this.children = []; this.append.apply(this, arguments); };
Node.prototype.setAttribute = function (k, v) { this.attrs[k] = String(v); };
Node.prototype.getAttribute = function (k) { return this.attrs[k]; };
Node.prototype.addEventListener = function (k, f) { this.handlers[k] = f; };
Node.prototype.focus = function () {};
Node.prototype.text = function () { return [this.textContent].concat(this.children.map(function (c) { return c.isText ? c.text : c.text ? c.text() : ''; })).join(''); };
Node.prototype.find = function (pred) { var out = []; (function walk(x) { if (!x.isText && pred(x)) out.push(x); x.children.forEach(function (c) { if (c && c.children) walk(c); }); })(this); return out; };
function cls(h, c) { return h.find(function (x) { return (' ' + x.className + ' ').indexOf(' ' + c + ' ') >= 0; }); }
var head = new Node('head'), aside = new Node('aside');
global.document = { createElement: function (x) { return new Node(x); }, createElementNS: function (ns, x) { return new Node(x); }, head: head, body: new Node('body'),
  getElementById: function (id) { return head.find(function (x) { return x.id === id; })[0] || null; }, querySelector: function (q) { return q === 'aside' ? aside : null; } };
global.window = global; global.innerHeight = 800; global.scrollY = 0; global.scrollTo = function () {};
global.addEventListener = function () {}; global.requestAnimationFrame = function (f) { f(); return 1; }; global.cancelAnimationFrame = function () {};
global.location = { href: 'http://x/chat/', pathname: '/chat/', search: '', hash: '', origin: 'http://x' };
global.history = { pushState: function (a, b, u) { location.hash = u.split('#')[1] ? '#' + u.split('#')[1] : ''; }, replaceState: function (a, b, u) { location.hash = u.split('#')[1] ? '#' + u.split('#')[1] : ''; } };
global.U2 = { register: function () {}, load: function () { global.reloaded = true; } };
new Function(kitSrc)();
new Function(pageSrc)();
var H = window.U2CH, CID = 'c20261104090000ab12';

function stream(chunks) { var i = 0; return { getReader: function () { return { read: function () { return Promise.resolve(i < chunks.length ? { done: false, value: Buffer.from(chunks[i++]) } : { done: true }); } }; } }; }
function runner(o) {                                                   // a scripted runner: what it answers, in order of asking
  var log = [];
  global.fetch = function (url, init) {
    if (o.down) return Promise.reject(new TypeError('Failed to fetch'));
    ok(url.indexOf('/chatrun/') === 0, 'same-origin /chatrun, not a port: ' + url);
    var path = url.replace('/chatrun', '').replace(/^\/send\?.*/, '/send'); log.push((path === '/send' ? 'SEND ' : 'GET ') + url.replace('/chatrun', ''));
    if (init && init.headers) ok(init.headers['X-UC-Token'] === 'tk', 'token sent');
    var j;
    if (path === '/state') j = { ok: true, claude: true, model: 'opus', day_from: '20250901', day_to: '20260930' };
    else if (path === '/chats') j = { ok: true, chats: o.chats || [] };
    else if (path === '/send') j = o.send || { ok: true, chat: CID };
    else if (path.indexOf('/events/') === 0) return Promise.resolve({ body: stream(o.stream || []) });
    else if (path.indexOf('/chat/') === 0) j = { ok: true, busy: false, events: o.saved || [] };
    else j = { ok: true };
    return Promise.resolve({ status: 200, json: function () { return Promise.resolve(JSON.parse(JSON.stringify(j))); } });
  };
  return log;
}
function sse(list) { return list.map(function (e) { return 'data: ' + JSON.stringify(e) + '\n\n'; }).join(''); }
function fresh(o) { var m = new Node('main'); aside.children = []; global.location.hash = ''; var log = runner(o); H.page({ runner: { up: true, port: 8764, token: 'tk' } }, m); return { m: m, log: log }; }

var p = Promise.resolve();
p = p.then(function () { return t('P1 the stream parser: split chunks, a broken line skipped, the rest kept', function () {
  var a = H.parseSse('data: {"n":1}\n\ndata: {"n":'); eq(a.events, [{ n: 1 }]); eq(a.rest, 'data: {"n":');
  var b = H.parseSse(a.rest + '2}\n\ndata: {bad\n\n: keep-alive\n\n'); eq(b.events, [{ n: 2 }]); eq(b.rest, '');
}); });
p = p.then(function () { return t('P2 the words and links', function () {
  eq(H.hintWords({ day_from: '20250901', day_to: '20260930' }), 'Read-only · 2025-09-01 to 2026-09-30'); eq(H.hintWords(null), 'Read-only'); eq(H.modelWords({ model: 'opus' }), 'Opus');
  eq(H.chatHref(''), '/chat/'); eq(H.chatHref(CID), '/chat/#' + CID);
  eq(H.chatIdOf('#' + CID), CID); eq(H.chatIdOf('#../x'), ''); eq(H.chatIdOf(''), ''); eq(H.chatIdOf('#c1'), '');
}); });
p = p.then(function () { return t('P3 an empty chat: greeting, window and model words, the side bar', function () {
  var f = fresh({ chats: [{ id: CID, title: 'Heat vs size', updated: 1 }, { id: 'c20261103100000cd34', title: 'Alarm A02', updated: 0 }] });
  return tick().then(function () {
    var txt = f.m.text(); ok(txt.indexOf('Hey there') >= 0, txt); ok(txt.indexOf('Read-only · 2025-09-01 to 2026-09-30') >= 0 && txt.indexOf('Opus') >= 0, txt);
    eq(aside.find(function (x) { return x.tagName === 'a'; }).map(function (a) { return a.text(); }), ['＋ New chat', 'Heat vs size', 'Alarm A02']);
    eq(aside.find(function (x) { return x.tagName === 'a'; })[1].href, '/chat/#' + CID);
  });
}); });
p = p.then(function () { return t('P4 a send: the message and the answer stream in, the box returns to Send', function () {
  var ev = [{ k: 'user', t: 'How many?', n: 1 }, { k: 'start', n: 2 }, { k: 'text', t: 'Two hundred.', n: 3 }, { k: 'done', text: 'Two hundred.', n: 4 }];
  var f = fresh({ stream: [sse(ev.slice(0, 2)), sse(ev.slice(2))], saved: ev });
  return tick().then(function () {
    var ta = f.m.find(function (x) { return x.tagName === 'textarea'; })[0]; ta.value = 'How many?'; ta.handlers.keydown({ key: 'Enter', shiftKey: false, preventDefault: function () {} });
    return tick().then(tick);
  }).then(function () {
    var txt = f.m.text(); ok(txt.indexOf('How many?') >= 0 && txt.indexOf('Two hundred.') >= 0, txt);
    eq(f.m.find(function (x) { return x.tagName === 'button' && x.className.indexOf('chat-send') >= 0; })[0].getAttribute('aria-label'), 'Send');
    ok(f.log.indexOf('SEND /send?chat=&text=How%20many%3F') >= 0 && f.log.indexOf('GET /events/' + CID + '?since=0') >= 0, f.log.join(' | ')); eq(location.hash, '#' + CID);
  });
}); });
p = p.then(function () { return t('P5 a refused send says so in the thread', function () {
  var f = fresh({ send: { ok: false, why: 'this chat is still answering' } });
  return tick().then(function () {
    var ta = f.m.find(function (x) { return x.tagName === 'textarea'; })[0]; ta.value = 'again'; ta.handlers.keydown({ key: 'Enter', shiftKey: false, preventDefault: function () {} }); return tick().then(tick);
  }).then(function () { ok(f.m.text().indexOf('⚠ this chat is still answering') >= 0, f.m.text()); });
}); });
p = p.then(function () { return t('P6 no runner: what it shows and why, no composer', function () {
  var m = new Node('main'); H.page({ word: 'NOT_YET', show: 'chat runner not running', why: 'ANTHROPIC_API_KEY is set: refused' }, m);
  ok(m.text().indexOf('chat runner not running') >= 0 && m.text().indexOf('ANTHROPIC_API_KEY is set') >= 0, m.text()); eq(m.find(function (x) { return x.tagName === 'textarea'; }).length, 0);
}); });
p = p.then(function () { return t('P7 the page draws nothing of its own', function () {
  ok(!/createElementNS|<svg|<style|createElement\('style'\)|\.style\./.test(pageSrc), 'svg or style in chat.js');
}); });
p = p.then(function () { return t('P8 (V2.46) a call that fails is SAID in the thread, the question stays in the box; sendPath encodes', function () {
  eq(H.sendPath('', 'a&b c?'), '/send?chat=&text=a%26b%20c%3F'); eq(H.sendPath(CID, 'x'), '/send?chat=' + CID + '&text=x');
  var f = fresh({ down: true });
  return tick().then(function () {
    ok(f.m.text().indexOf('⚠ The chat did not answer: Failed to fetch') >= 0, f.m.text());
    var ta = f.m.find(function (x) { return x.tagName === 'textarea'; })[0]; ta.value = 'my question'; ta.handlers.keydown({ key: 'Enter', shiftKey: false, preventDefault: function () {} }); return tick().then(tick);
  }).then(function () {
    var ta = f.m.find(function (x) { return x.tagName === 'textarea'; })[0];
    eq(ta.value, 'my question'); ok(f.m.text().split('The chat did not answer').length >= 3, 'said again for the send: ' + f.m.text());
    eq(f.m.find(function (x) { return x.tagName === 'button' && x.className.indexOf('chat-send') >= 0; })[0].getAttribute('aria-label'), 'Send');
  });
}); });
p.then(function () { console.log(res.join('\n')); console.log(n + '/' + res.length + ' PASS'); process.exit(n === res.length ? 0 : 1); });
