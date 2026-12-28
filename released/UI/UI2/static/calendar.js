/* static/calendar.js -- THE CALENDAR FACE (owner order 20260822).
   A READING face: it counts, filters and sorts. It does not rank, score, or invent an
   "importance" -- that is the owner's ruling and would arrive as a COLUMN.
   NO CONDUCTOR: this order forbids it and nothing here reads it.
   A FACE COMPOSES AND NEVER DRAWS: every mark below is a canonical library function. */
(function () {
var el = U2.el;
var vv = U2C.unwrap, isWord = U2C.isWord;
var put = U2C.put, wordChip = U2C.wordChip, chip = U2C.chip;

function goto_(patch) {
  var u = new URL(location.href);
  Object.keys(patch).forEach(function (k) {
    if (patch[k] == null || patch[k] === '') u.searchParams.delete(k);
    else u.searchParams.set(k, patch[k]);
  });
  location.href = u.toString();
}

var CSS = "\
#main.cal{--card:#121a29;--line:#22304a;--ink:#dfe7f4;--dim:#8494ad;--blue:#5b9dff;\
 --bleed:#d95926;--amber:#e0a63c;background:#0d1320;color:var(--ink);\
 font:14px/1.45 -apple-system,'Segoe UI',Roboto,sans-serif;padding:18px 22px 40px;\
 max-width:1320px;margin:0 auto}\
#main.cal .card{background:var(--card);border:1px solid var(--line);border-radius:10px;\
 padding:14px 16px;margin-bottom:14px}\
#main.cal .bar{display:flex;align-items:center;gap:13px;flex-wrap:wrap}\
#main.cal .cols{display:grid;grid-template-columns:360px 1fr;gap:14px;align-items:start}\
#main.cal table{width:100%;border-collapse:collapse;font:12px ui-monospace,monospace}\
#main.cal th{color:var(--dim);font-weight:500;text-align:left;font-size:10px;\
 letter-spacing:.09em;padding:6px 10px;border-bottom:1px solid var(--line)}\
#main.cal td{padding:6px 10px;border-bottom:1px solid rgba(34,48,74,.5)}\
#main.cal .ctx{color:var(--dim);font-size:11.5px}\
#main.cal .tag{border:1px solid var(--line);border-radius:999px;padding:2px 9px;\
 font-size:11px;color:var(--dim);white-space:nowrap}\
#main.cal .dayonly{color:var(--amber)}\
#main.cal h3{font-size:11px;letter-spacing:.1em;color:var(--dim);font-weight:500;\
 margin-bottom:10px}\
#main.cal .scroll{max-height:520px;overflow:auto;border:1px solid var(--line);\
 border-radius:8px}\
#main.cal .scroll th{position:sticky;top:0;background:#0f1626;z-index:2}";

/* ── THE THREE READINGS THAT SIT WITH A TABLE. They are built here and on the Day page
   from the SAME read-path fields, so the two faces cannot say different things about one
   day. Every number is the store's own; none is computed on the glass. */

function page(p, m) {
  if (!document.getElementById('cal-css')) {
    var st = el('style'); st.id = 'cal-css'; st.textContent = CSS; document.head.append(st);
  }
  m.className = 'cal';
  m.append(el('h1', null, p.title || 'Calendar'));
  if (p._sub) m.append(el('div', 'sub', p._sub));
  if (p.card) { var c0 = el('div', 'card'); c0.append(U2.sc.wordline(p.card)); m.append(c0); return; }

  U2C.controlCSS('#main.cal');
  var V = p.vocab || {}, M = p.month || {};

  /* ── the controls: month, type, source. All canonical. ── */
  var c1 = el('div', 'card');
  var r1 = el('div', 'bar');
  r1.append(el('span', 'tag', vv(V.n_events) + ' events'),
            el('span', 'tag', vv(V.n_days) + ' days'),
            el('span', 'tag', (vv(V.types) || []).length + ' types'),
            el('span', 'tag', (vv(V.sources) || []).length + ' sources'));
  var byc = vv(V.by_confidence) || {};
  var ctag = el('span', 'tag');
  ctag.textContent = 'EXACT ' + (byc.EXACT || 0) + ' · SCHEDULED ' + (byc.SCHEDULED || 0) +
                     ' · DAY ONLY ' + (byc['DATE-ONLY'] || 0);
  ctag.title = V.time_law || ''; ctag.style.cursor = 'help';
  r1.append(ctag);
  /* AND WHAT THE NEWS STORE HOLDS -- said separately, because the two stores DO NOT SHARE
     A TIME VOCABULARY. The calendar says EXACT / SCHEDULED / DATE-ONLY; the news says
     STAMP-15MIN, PUBLISHER, DATE-ONLY, URL-DATE-ONLY and one row with no word at all.
     One combined chip would invent a vocabulary neither store uses. */
  var NV0 = p.news_vocab || {};
  if (!NV0.card) {
    r1.append(el('span', 'tag', vv(NV0.n_items) + ' news items'),
              el('span', 'tag', vv(NV0.n_days) + ' built days'),
              el('span', 'tag', vv(NV0.n_outlets) + ' outlets'));
    var nbc = vv(NV0.by_confidence) || {}, ntag = el('span', 'tag');
    var win = 0, dso = 0, ins = 0, non = 0;
    Object.keys(nbc).forEach(function (k) {
      var u = k.toUpperCase();
      if (/^STAMP-\d+MIN$/.test(u)) win += nbc[k];
      else if (/DATE-ONLY$/.test(u)) dso += nbc[k];
      else if (u === 'PUBLISHER' || u === 'EXACT' || u === 'SCHEDULED') ins += nbc[k];
      else non += nbc[k];
    });
    ntag.textContent = 'NEWS: ' + ins + ' instants · ' + win + ' 15-min windows · ' +
                       dso + ' day only' + (non ? ' · ' + non + ' no word' : '');
    ntag.title = NV0.time_law || ''; ntag.style.cursor = 'help';
    r1.append(ntag);
  }
  c1.append(r1);

  var r2 = el('div', 'bar'); r2.style.marginTop = '10px';
  /* THE TYPE LIST IS READ FROM THE STORE EVERY RENDER -- the order is explicit that it
     grows, so nothing here is written down. */
  U2C.dropdown(r2, {
    label: 'type', value: p.type || '',
    items: [{ value: '', label: 'every type' }].concat(
      (vv(V.types) || []).map(function (t) {
        return { value: t, label: t + '  (' + ((vv(V.by_type) || {})[t] || 0) + ')' }; })),
    why: 'the types this store actually holds, counted from the file at this render',
    onchange: function (v) { goto_({ type: v }); }
  });
  U2C.dropdown(r2, {
    label: 'source', value: p.source || '',
    items: [{ value: '', label: 'every source' }].concat(
      (vv(V.sources) || []).map(function (t) {
        return { value: t, label: t + '  (' + ((vv(V.by_source) || {})[t] || 0) + ')' }; })),
    why: 'the sources this store actually holds',
    onchange: function (v) { goto_({ source: v }); }
  });
  if (p.type || p.source) {
    var clr = chip('clear filters', false);
    clr.onclick = function () { goto_({ type: null, source: null }); };
    r2.append(clr);
  }
  var kept = el('span', 'ctx');
  kept.textContent = vv(M.n_kept) + ' events kept · ' + vv(M.n_month) + ' this month';
  r2.append(kept);
  c1.append(r2);
  m.append(c1);

  /* ── the month and the day, side by side ── */
  var cols = el('div', 'cols');

  var cm = el('div', 'card');
  cm.append(el('h3', null, 'MONTH'));
  U2C.monthGrid(cm, {
    ym: p.ym, counts: vv(M.counts) || {}, here: p.day || null,
    months: vv(M.months) || [],
    onmonth: function (ym) { goto_({ ym: ym, d: null }); },
    onpick: function (d) { goto_({ ym: d.slice(0, 6), d: d }); }
  });
  var mn = el('div', 'ctx'); mn.style.marginTop = '8px';
  mn.textContent = 'a number is how many events that day holds · click a day to read it';
  cm.append(mn);
  cols.append(cm);

  var cd = el('div', 'card');
  var D = p.day_events, N = p.day_news, COV = p.news_coverage || {};
  if (!p.day) {
    cd.append(el('h3', null, 'EVENTS AND NEWS'));
    var pick = el('div', 'ctx'); pick.textContent = 'pick a day in the month beside this.';
    cd.append(pick);
  } else if (D && D.card) {
    cd.append(el('h3', null, 'EVENTS ON ' + p.day));
    U2C.nothingHere(cd, D.card, { lead: 'The calendar store could not be read.' });
  } else {
    cd.append(el('h3', null, p.day));

    /* ── TABLE 1: THE DAY'S EVENTS ── canonical shape, shared with the Day page. */
    U2C.eventsTable(cd, D || {}, {
      title: 'scheduled events',
    });

    /* ── TABLE 2: THE DAY'S NEWS ── same function the Day page calls.
       THE FILTERS ARE THE NEWS STORE'S OWN WORDS. The two stores share no vocabulary, so
       one filter box across both would blank a table the moment a reader picked a word the
       other store has never heard of. */
    var nb = el('div'); nb.style.marginTop = '22px';
    var nr = el('div', 'bar'); nr.style.marginBottom = '2px';
    var NV = p.news_vocab || {};
    U2C.dropdown(nr, {
      label: 'meaning', value: p.meaning || '',
      items: [{ value: '', label: 'every meaning' }].concat(
        (vv(NV.meanings) || []).map(function (t) {
          return { value: t, label: t + '  (' + ((vv(NV.by_meaning) || {})[t] || 0) + ')' }; })),
      why: 'the meanings the news store actually holds, counted from the files at this render',
      onchange: function (v) { goto_({ meaning: v }); }
    });
    U2C.dropdown(nr, {
      label: 'tier', value: p.tier || '',
      items: [{ value: '', label: 'every tier' }].concat(
        (vv(NV.tiers) || []).map(function (t) { return { value: t, label: 'tier ' + t }; })),
      why: 'the tiers the news store actually holds',
      onchange: function (v) { goto_({ tier: v }); }
    });
    U2C.dropdown(nr, {
      label: 'source', value: p.nsource || '',
      items: [{ value: '', label: 'every source' }].concat(
        (vv(NV.sources) || []).map(function (t) {
          return { value: t, label: t + '  (' + ((vv(NV.by_source) || {})[t] || 0) + ')' }; })),
      why: 'the news sources this store actually holds',
      onchange: function (v) { goto_({ nsource: v }); }
    });
    if (p.meaning || p.tier || p.nsource) {
      var nclr = chip('clear news filters', false);
      nclr.onclick = function () { goto_({ meaning: null, tier: null, nsource: null }); };
      nr.append(nclr);
    }
    nb.append(nr);
    /* A DAY THE STORE NEVER BUILT is a different absence from a day it built and found
       nothing in -- and both are SENTENCES, not bare chips. */
    if (N && N.card) {
      var nt = el('div', 'dtab');
      nt.append(el('div', 'dtab-h', 'news'));
      U2C.nothingHere(nt, N.card, { lead: 'No news was captured for this day.' });
      nb.append(nt);
    } else {
      U2C.newsTable(nb, N || {}, {
        title: 'news',
        head: U2C.coverageChips(COV, { filtered: !!(p.meaning || p.tier || p.nsource) }),
        });
    }
    cd.append(nb);
  }
  cols.append(cd);
  m.append(cols);

  m.append(el('div', 'ctx', 'read from ' + (V.read_from || '') +
              ' · rendered in ' + p._ms + ' ms from disk'));
}
U2.register('/calendar/', page);
})();
