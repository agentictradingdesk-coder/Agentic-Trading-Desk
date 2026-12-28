/* static/chat.js -- THE CHAT TAB (UI2 V2.45, UI seat, 4 Nov 2026; look approved 08:29Z). U2CH: the pure parts (the stream parser, the hint words, the chat link), then the page.
   The page draws nothing itself: the thread and the composer are the kit's (U2C.chatThread, U2C.chatComposer). V2.46:
   the built-in browser can reach this UI's own port only, so every call goes to /chatrun/... on THIS address with the token the reader gave; the server hands it to the chat runner
   (UI_CHAT) and streams the answer back (code/u2_chatrun.py). A send is a GET here because this server is GET-only. A call that fails is SAID in the thread, never silent.
   The side bar is the shell's own, with this tab's recent chats added under the pages. */
var U2CH = window.U2CH = (function () {
  var GREETING = 'Hey there';
  function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  /* a stream text -> the events in it and the unfinished rest, which waits for the next chunk */
  function parseSse(buf) {
    var parts = String(buf).split('\n\n'), rest = parts.pop(), out = [];
    parts.forEach(function (p) { p.split('\n').forEach(function (l) { if (l.indexOf('data: ') === 0) { try { out.push(JSON.parse(l.slice(6))); } catch (e) { /* a broken line is skipped */ } } }); });
    return { events: out, rest: rest };
  }
  function day(d) { return String(d).slice(0, 4) + '-' + String(d).slice(4, 6) + '-' + String(d).slice(6, 8); }
  function hintWords(st) { return st && st.day_from ? 'Read-only · ' + day(st.day_from) + ' to ' + day(st.day_to) : 'Read-only'; }
  function modelWords(st) { return st && st.model ? st.model.charAt(0).toUpperCase() + st.model.slice(1) : ''; }
  function chatHref(id) { return id ? '/chat/#' + id : '/chat/'; }
  function chatIdOf(hash) { return /^#c\d{14}[0-9a-f]{4}$/.test(hash || '') ? hash.slice(1) : ''; }
  function sendPath(chat, text) { return '/send?chat=' + encodeURIComponent(chat || '') + '&text=' + encodeURIComponent(text); }
  function words(e) { return String(e && e.message ? e.message : e); }
  function api(R, path) {
    return fetch('/chatrun' + path, { headers: { 'X-UC-Token': R.token } })
      .then(function (r) { return r.json().then(function (j) { j.status = r.status; return j; }); });
  }
  /* the events of a running chat from n on, to onEvents(list); resolves when the stream ends */
  function follow(R, id, since, onEvents, signal) {
    return fetch('/chatrun/events/' + id + '?since=' + since, { headers: { 'X-UC-Token': R.token }, signal: signal }).then(function (r) {
      var rd = r.body.getReader(), dec = new TextDecoder(), buf = '';
      function pump() {
        return rd.read().then(function (x) {
          if (x.done) return;
          var p = parseSse(buf + dec.decode(x.value, { stream: true })); buf = p.rest;
          if (p.events.length) onEvents(p.events);
          return pump();
        });
      }
      return pump();
    });
  }
  function page(p, m) {
    m.textContent = '';
    if (p.word || !p.runner) {                                          // no runner yet: its word, then ask again
      var h = el('div'); m.append(h); U2C.notDrawn(h, p, { title: 'Chat', note: p.why || '' });
      setTimeout(function () { if (location.pathname === '/chat/') U2.load(); }, 3000); return;
    }
    var R = p.runner, events = [], chat = '', busy = false, tick = 0, ctl = null;
    var main = el('div', 'chat-main'), thread = el('div', 'chat-thread'), dock = el('div');
    main.append(thread, dock); m.append(main);
    var side = el('div'); document.querySelector('aside').append(side);
    var comp = U2C.chatComposer(dock, { hint: '', model: '', onsend: send, onstop: function () { if (chat) api(R, '/stop/' + chat).catch(fail); } });
    function draw() {
      cancelAnimationFrame(tick);
      tick = requestAnimationFrame(function () {
        var near = window.innerHeight + window.scrollY >= document.body.scrollHeight - 80;
        U2C.chatThread(thread, events, { greeting: GREETING });
        comp.set(busy); if (near && events.length) window.scrollTo(0, document.body.scrollHeight);
      });
    }
    function fail(e) { events = events.concat([{ k: 'error', t: 'The chat did not answer: ' + words(e) }]); busy = false; draw(); }
    function chats() {
      api(R, '/chats').then(function (j) {
        side.textContent = '';
        var n = el('a', null, '＋ New chat'); n.href = chatHref(''); n.onclick = function (e) { e.preventDefault(); history.pushState(null, '', chatHref('')); open(''); }; side.append(n);
        (j.chats || []).forEach(function (c) {
          var a = el('a', chat === c.id ? 'here' : null, c.title); a.href = chatHref(c.id); a.title = c.title;
          a.onclick = function (e) { e.preventDefault(); history.pushState(null, '', chatHref(c.id)); open(c.id); }; side.append(a);
        });
      }).catch(function () { /* the side list stays as it was; the thread says what failed */ });
    }
    function lastN() { return events.length ? events[events.length - 1].n || 0 : 0; }
    function run(id) {                                                  // follow chat id from the last event we hold, until its turn ends
      busy = true; draw(); ctl = new AbortController();
      follow(R, id, lastN(), function (list) { if (chat === id) { events = events.concat(list); draw(); } }, ctl.signal).catch(function () { /* the stream broke or was left: the saved events are read below */ })
        .then(function () { return chat === id ? api(R, '/chat/' + id) : null; })
        .then(function (j) { if (!j || chat !== id) return; events = j.events || events; busy = !!j.busy; if (busy) return run(id); draw(); chats(); })
        .catch(fail);
    }
    function open(id) {
      if (ctl) ctl.abort();
      chat = id; events = []; busy = false; draw(); chats();
      if (!id) return;
      api(R, '/chat/' + id).then(function (j) { if (chat !== id) return; events = j.events || []; draw(); if (j.busy) run(id); }).catch(fail);
    }
    function send(text) {
      api(R, sendPath(chat, text)).then(function (j) {
        if (!j.ok) { events = events.concat([{ k: 'error', t: j.why || 'The message was not sent.' }]); comp.ta.value = text; draw(); return; }
        if (!chat) { chat = j.chat; history.replaceState(null, '', chatHref(chat)); }
        run(chat);
      }).catch(function (e) { comp.ta.value = text; fail(e); });
    }
    api(R, '/state').then(function (s) { comp.words(hintWords(s), modelWords(s));
      if (!s.claude) { events = [{ k: 'error', t: 'Claude Code was not found on this Mac.' }]; draw(); } }).catch(fail);
    window.addEventListener('hashchange', function () { open(chatIdOf(location.hash)); });
    open(chatIdOf(location.hash)); comp.focus();
  }
  return { sendPath: sendPath, parseSse: parseSse, hintWords: hintWords, modelWords: modelWords, chatHref: chatHref, chatIdOf: chatIdOf, follow: follow, page: page, GREETING: GREETING };
})();
U2.register('/chat/', U2CH.page);
