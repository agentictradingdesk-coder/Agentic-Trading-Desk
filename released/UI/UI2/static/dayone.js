/* static/dayone.js -- THE ONE-CHART DAY PAGE (UIM6).
   VISUAL SPEC: work/mockups/MOCK_DAY_ONE_CHART_V2.html, sha16 d154565de144f941.

   THIS FACE COMPOSES; IT DOES NOT DRAW. Every chart element and every printed value comes
   from a NAMED function in U2C (static/u2chart.js), documented in CHART_CANON_V1.md.
   .

   THE OWNER'S LAW: charts and tables, never paragraphs.
   The kit carries F3880 (no green/red, a glyph beside every colour), G3 (absences wear a
   word) and F7058 R6 (place and filter; never compute) so this file does not restate them. */
(function () {
var el = U2.el, sc = U2.sc;

/* the canon, aliased for reading. NOTHING below builds an element by hand. */
var vv = U2C.unwrap, isWord = U2C.isWord;
var hh = U2C.clock, pp = U2C.pp;
var put = U2C.put, wordChip = U2C.wordChip, cell = U2C.cell, money = U2C.moneyCell;
var chip = U2C.chip;

function readWin() { return U2C.winRead([0, 1440]); }

/* ── the mock's own palette and rules, scoped to this page so no other face shifts ── */
var CSS = "\
#main.dayone{--card:#121a29;--line:#22304a;--ink:#dfe7f4;--dim:#8494ad;--blue:#5b9dff;--bleed:#d95926;--amber:#e0a63c;\
 background:#0d1320;color:var(--ink);font:14px/1.45 -apple-system,'Segoe UI',Roboto,sans-serif;padding:18px 22px 40px;\
 max-width:1320px;margin:0 auto}\
#main.dayone .scroll{max-height:400px;overflow:auto;border:1px solid var(--line);border-radius:8px}\
#main.dayone .scroll.short{max-height:232px}\
#main.dayone .scroll table{font-size:13px}\
#main.dayone .scroll th{position:sticky;top:0;background:#0f1626;z-index:2}\
#main.dayone .sev{border-radius:999px;padding:1px 7px;font-size:11px;border:1px solid var(--line);white-space:nowrap}\
#main.dayone .card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin-bottom:14px}\
#main.dayone .row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}\
/* THE CONTROL BAR: one height, one radius, one border, three groups. */\
#main.dayone .bar{display:flex;align-items:center;gap:13px;flex-wrap:wrap}\
#main.dayone .bar + div > .bar{margin-top:10px}\
#main.dayone .grp{display:flex;align-items:center;gap:8px}\
#main.dayone .divr{width:1px;height:22px;background:var(--line)}\
#main.dayone .spring{flex:1}\
#main.dayone .stat{color:var(--dim);font-size:11.5px;letter-spacing:.3px;font-variant-numeric:tabular-nums}\
#main.dayone .stat b{color:var(--ink)}\
#main.dayone .era{height:30px;display:inline-flex;align-items:center;padding:0 11px;\
 border-radius:8px;border:1px solid var(--line);color:var(--dim);font-size:11.5px;letter-spacing:.4px}\
#main.dayone .census{display:flex;flex-wrap:wrap;gap:.45em;align-items:center;margin:.5em 0;}\
#main.dayone .census .tag.ok{border-color:rgba(57,135,229,.45);color:var(--good);background:rgba(57,135,229,.10);}\
#main.dayone .census .tag.warn{border-color:rgba(224,166,60,.5);color:var(--warn);background:rgba(224,166,60,.10);}\
#main.dayone .census .tag.bad{border-color:rgba(217,89,38,.55);color:var(--crit);background:rgba(217,89,38,.12);}\
#main.dayone .census .tag.muted{color:var(--muted);opacity:.9;}\
#main.dayone .tag{height:30px;display:inline-flex;align-items:center;padding:0 11px;\
 border-radius:8px;border:1px dashed var(--line);color:var(--faint);font-size:12px;cursor:help}\
#main.dayone{--faint:#4d5b74}\
#main.dayone .chip{border:1px solid var(--line);border-radius:999px;padding:4px 12px;color:var(--dim);cursor:pointer;font-size:13px;background:#0f1626}\
#main.dayone .chip.on{color:var(--ink);border-color:var(--blue);background:#14203a}\
#main.dayone .chip.jump{border-color:#39476a;color:#aebcd6}\
#main.dayone .chip.off{cursor:not-allowed;opacity:.75}\
#main.dayone .datebox{border:1px solid #33507f;background:#14203a;border-radius:8px;height:30px;\
 display:inline-flex;align-items:center;padding:0 12px;font-weight:600;cursor:pointer;position:relative}\
#main.dayone h1{font-size:19px;margin:0 0 2px}\
#main.dayone .sub{color:var(--dim);font-size:12.5px;margin-bottom:14px}\
#main.dayone table{border-collapse:collapse;width:100%;font-size:13.5px}\
#main.dayone td,#main.dayone th{padding:5px 10px;border-bottom:1px solid var(--line);text-align:left}\
#main.dayone th{color:var(--dim);font-weight:600;font-size:11.5px;letter-spacing:.6px;text-transform:uppercase;cursor:pointer;background:none;position:static}\
#main.dayone .num{font-variant-numeric:tabular-nums}\
#main.dayone .pos{color:var(--blue)}#main.dayone .neg{color:var(--bleed)}#main.dayone .dim2{color:var(--dim)}\
#main.dayone .cols{display:grid;grid-template-columns:1.1fr .9fr;gap:14px}\
@media(max-width:900px){#main.dayone .cols{grid-template-columns:1fr}}\
#main.dayone .ctx{color:var(--dim);font-size:12.5px}#main.dayone .ctx b{color:var(--ink)}\
#main.dayone .leg{display:flex;gap:16px;color:var(--dim);font-size:12px;margin-top:6px;flex-wrap:wrap}\
#main.dayone svg text{font:11px -apple-system,'Segoe UI',sans-serif;fill:var(--dim)}\
#main.dayone .fgroup{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-right:10px}\
#main.dayone .flab{font-size:11px;color:var(--dim);text-transform:uppercase;letter-spacing:.5px}\
#main.dayone tr.lit{outline:1.5px solid var(--blue)}\
#main.dayone .cal{position:absolute;top:34px;left:0;z-index:20;background:#0f1626;border:1px solid var(--blue);\
 border-radius:10px;padding:10px;width:250px;box-shadow:0 10px 30px rgba(0,0,0,.5)}\
#main.dayone .cal .g{display:grid;grid-template-columns:repeat(7,1fr);gap:2px;margin-top:6px}\
#main.dayone .cal .d{text-align:center;padding:5px 0;border-radius:6px;font-size:12px;color:#3f4c63;position:relative}\
#main.dayone .cal .d.has{color:var(--ink);cursor:pointer;background:#14203a}\
#main.dayone .cal .d.has:hover{outline:1px solid var(--blue)}\
#main.dayone .cal .d.sel{background:var(--blue);color:#07101f;font-weight:700}\
#main.dayone .cal .d.has:after{content:'';position:absolute;left:50%;bottom:2px;width:4px;height:4px;margin-left:-2px;border-radius:50%;background:var(--blue)}\
#main.dayone .cal .d.sel:after{background:#07101f}\
#main.dayone .cal .hd{display:flex;justify-content:space-between;align-items:center;font-size:12.5px}\
#main.dayone .cal .hd button{background:#14203a;color:var(--ink);border:1px solid var(--line);border-radius:6px;cursor:pointer;padding:2px 8px}\
#main.dayone .wk{display:grid;grid-template-columns:repeat(7,1fr);gap:2px;font-size:10px;color:var(--dim);text-align:center;margin-top:6px}";

/* ════════════════════════════════════════════════════════ THE CHART
   THIS FACE COMPOSES. IT DOES NOT DRAW. Every element comes from a named function in U2C
   (static/u2chart.js), documented in CHART_CANON_V1.md. C20 refuses if this file builds an
   element itself; C21 refuses if the kit and the manual disagree.

   ── THIS PAGE'S GEOMETRY, ONE PLACE ───────────────────────────────────────────────────
   No overview strip and no zoom buttons: the AXES are the control (owner ruling 20260821),
   so the height they used to take goes to the tape. Check C13 measures the rendered card
   against the viewport with a poison that restores the old geometry. */
var W = 1180, H = 430, L = 52, Rr = 56;
var T = 30, TB = 250;           /* the tape band */
var TAX0 = 252, TAX1 = 274;     /* the time-axis strip: drag it sideways */
var AXIS = 265, DKL = 244;      /* tick labels, dark-window labels */
var DAY_MIN = 1440, MIN_SPAN = 5;
/* THE GRAINS AND THEIR SPELLING LIVE IN THE KIT (U2C.grains / U2C.grainLabel /
   U2C.grainControl), not here. This face keeps no list of its own -- a second copy of the
   grain table is the same fork as a second copy of the palette. */
var GRAINS = U2C.grains(), grainLabel = U2C.grainLabel;

var G = U2C.glyphs();

/* ══════════════════════════════════════════════════════════════════════════════════════
   THE DAY TAB ON THE LAYER 0B BUILD (contract V1.50 RIDERS 2 and 3; the UI lane, 5 Oct 2026).
   .
   REWORKED 20261005 08:5xZ, THE COMBINED SCREEN (then "yes"):
   - LEFT, THE EXPLORER (U2C.pickTree): family, producer, metric. + pins a metric; its name LOOKS at it without pinning.
   - MIDDLE, THE SETS (round 12: the search is the explorer's own box, no second box): the pinned metrics are a set; the opening picks of RIDER 2 are the first
     set, read-only; the owner's own sets are kept in this browser (U2C.prefSave) and the current one rides on the address
     (m=, set=). An edit made while the opening picks show is kept as the set 'My view'.
   - THE CHART: the price (the build's C13, as before) and under it ONE BAND PER PINNED METRIC, each on its own ruler
     (U2C.seriesBands, one group per metric), the value at the cursor printed on each band (atLabel), one crosshair over all.
     A looked-at metric draws first, its title saying so. Pinning or looking fetches only that metric (part=series, through
     U2C.refetch's own lane), never the page.
   - RIGHT, THE VALUES AND ABOUT: every pin's stored value at the cursor (the window's end when the pointer is away), and the
     clicked metric's meaning (the producer registry's line, its card's 'What it is.'), its settings row and its sources.
   RIDER 3, ONE SOURCE: the payload is u2_read.l0b_day_page (mode L0B). This composes the canon and draws nothing itself; it
   computes nothing: every value is a stored string placed on the minute its as_of_us names.
   THE OLD PAGE (page, chart, byChart and their panels: trades, strategy, storms, model, conductor, exit model, running P&L, money
   by hour), off since RIDER 3 until the build carries the fires, MOVED OUT WHOLE in UI2 V2.26 to team/UI/retired/ui2_home_v226/ (never deleted): rebuild its panels on the kit when the fires come.
   ══════════════════════════════════════════════════════════════════════════════════════ */
var D0B_Y0 = 284;                              /* the first metric band, under the price's axis strip */
var D0B_ROWH = { S: 46, M: 72, L: 112 };       /* one band's height for each density */
var D0B_OPEN = 'opening picks';                /* RIDER 2's opening picks: the first set, read-only */
var D0B_SETKEY = 'day_sets_v1';                /* the owner's own sets, in this browser (U2C.prefSave) */
var D0B_RESIZE = null;                         /* the one resize listener of this face, replaced on each page */
var D0B_LIVE = null;                           /* round L3 (LIVE4): the one live timer of this face */
var D0B_FAST = null;
var D0B_LIVE_PAGE = false;                      /* UI 23 Oct 2026: set by the page; d0bRowAt's open-minute rule is the live page's only */                           /* UI 22 Oct 2026: the 3 s price timer of the live chart */
var D0B_KEYS = null;                           /* round 14: the one keydown listener of this face, replaced on each page */
var D0B_TREEKEY = 'day_tree_w_v1';             /* the explorer's width, set by dragging its edge, in this browser */
var D0B_TREE_W = 400;                          /* the explorer's widest opening width when none is kept (the owner: wider) */
var D0B_CHART_MIN = 560;                       /* the chart's narrowest drawing; the middle column opens at 600 px */
/* THE CLICKED METRIC'S ABOUT TABLE (UI2 V2.25, refactor R5): drawn by the kit's one table
   (was a hand table): the same rows in the same order with the same words (the card's columns or its words, the unit; for lab_days the
   code and part, may, never; the clock ruled with its reason on the row's hover, the clock built); an empty value wears a named word.
   Pure: the metric in, the U2C.table spec out (verify/day_about_r5_v1). */
function d0bAboutSpec(it, cols, lab, ck, readFrom) {
  var rows = [];
  ck = ck || {};
  function add(f, v, title) {
    rows.push({ field: f, value: (v === '' || v == null) ? { word: 'HAVE', show: 'none', why: 'the catalogue gives this metric no ' + f } : v,
                _title: title || null });
  }
  if (cols.length && it.cells) cols.forEach(function (c, k) { add(c, it.cells[k]); });
  else add('words', it.label);
  add('unit', it.unit);
  if (lab) { add('code', (it.code || '') + ' \u00b7 part ' + (it.part || '')); add('may', it.use_may); add('never', it.use_never); }
  if (ck.ruled) add('clock ruled', ck.ruled, ck.why + '\n' + ck.from);
  if (ck.built) add('clock built', ck.built);
  return { read_from: readFrom || '', maxH: 0, sortKey: null,
           columns: [{ key: 'field', name: 'field', cell_class: function () { return 'u'; } }, { key: 'value', name: 'value', wrap: true }],
           rows: rows, row_title: function (r) { return r._title; } };
}
function d0bDay0(D) { return Date.UTC(+D.slice(0, 4), +D.slice(4, 6) - 1, +D.slice(6, 8)) * 1000; }
function d0bUs(s) {
  var n = Number(s);
  return (s === '' || !isFinite(n)) ? String(s) : U2C.utcTime(n / 1e6, { date: true, ms: true }) + ' UTC';
}
function d0bShort(t) { t = String(t); return t.length > 9 ? t.slice(0, 8) + '…' : t; }
/* ONE STORED SERIES PLACED ON THE DAY'S MINUTE AXIS: the points line() takes, the minute-indexed array priceTape takes, the
   stored word at each EMPTY minute, and the three lanes beside a line. A placement, as utcTime is a format: nothing changes. */
/* V2.59: Live has no venue archive for the open day, so its candles are the live price
   itself, one a minute: high, low and close of the minute as drawn on the line, open = the previous minute's close (the first: its close) */
function d0bLiveCandles(pC, pH, pL, sC) {
  if (!pC || !pH || !pL) return null;
  var bars = [], prev = null;
  for (var x = 0; x < pC.arr.length; x++) {
    var c = pC.arr[x];
    if (c == null) continue;
    var h = pH.arr[x], l = pL.arr[x];
    bars.push({ m: x, o: prev == null ? c : prev, h: Math.max(h == null ? c : h, c, prev == null ? c : prev), l: Math.min(l == null ? c : l, c, prev == null ? c : prev), c: c });
    prev = c;
  }
  return { bars: bars, read_from: 'the live price as drawn (close, high, low of each minute; open = the previous close)' + (sC ? '\nfrom ' + sC.read_from : '') };
}
function d0bPlace(s, D) {
  var d0 = d0bDay0(D), v = s.v || [], byX = {}, pts = [], words = [], empt = [], stal = [], odd = [], ev = [];
  var arr = [], gapw = [];
  for (var i = 0; i < DAY_MIN; i++) { arr.push(null); gapw.push(null); }
  for (var k = 0; k < v.length; k++) {
    var x = (Number(s.as_of_us[k]) - d0) / 6e7, xi = Math.round(x), raw = v[k], y = null, bad = null;
    /* AT ITS OWN CLOCK (1b): only a row exactly at a minute end is that minute's row; a row at its own time (a fire's) is kept
       apart, so a fire at 06:10:20 never stands for the minute 06:10 (it was rounded onto it: a value from after the minute end) */
    if (x === xi) byX[xi] = k; else ev.push([x, k]);
    /* a word series (draw tags) holds words by its kind: they are its strip, never a not-a-number mark */
    if (raw !== '') { y = Number(raw); if (!isFinite(y)) { if (s.draw !== 'tags') bad = '△ ' + raw; y = null; } }
    pts.push({ x: x, y: y });
    words.push({ x: x, w: raw === '' ? null : raw });
    empt.push({ x: x, w: raw === '' ? ('∅ ' + ((s.empty_reason || [])[k] || 'EMPTY<no reason stored>')) : null });
    stal.push({ x: x, w: (s.stale || [])[k] === '1' ? '◌ STALE' : null });
    odd.push({ x: x, w: bad });
    if (x === xi && xi >= 0 && xi < DAY_MIN) {
      arr[xi] = y;
      if (raw === '') gapw[xi] = (s.empty_reason || [])[k] || 'EMPTY';
    }
  }
  return { pts: pts, words: words, lanes: { empt: empt, stal: stal, odd: odd }, byX: byX, arr: arr, gapw: gapw, ev: ev, d0: d0 };
}
/* THE ROW OF A MINUTE (1b): the row at that minute end; with none there, for rows at their own times, the row in force at that
   minute end (UI_DATA_INTERFACE_V2.md section 4, "what was known at a moment t": the latest as_of_us <= t among the rows known by
   t); else none */
function d0bRowAt(s, pl, m) {
  if (m == null || !pl) return null;
  var k = pl.byX[m];
  if (k != null) return k;
  /* UI 23 Oct 2026 (LAB1 MUST 16:22:38Z): past a series' last minute-end row (the live page's open minute, not written yet) the newest
     row known by then is shown, with its own time, never 'no row' */
  if (pl._lastX == null) { pl._lastX = -1; for (var kx in pl.byX) { if (+kx > pl._lastX) pl._lastX = +kx; } }
  if (D0B_LIVE_PAGE && pl._lastX >= 0 && m > pl._lastX && (pl.ev || []).length === 0) return pl.byX[pl._lastX];   /* the live page only */
  var ev = pl.ev || [], t = pl.d0 + m * 6e7, best = null;
  for (var i = 0; i < ev.length; i++) {
    var kk = ev[i][1];
    if (Number(s.as_of_us[kk]) <= t && Number(s.known_at_us[kk]) <= t) best = kk;
  }
  return best;
}
function d0bAt(s, pl) {
  return function (m) {
    var k = d0bRowAt(s, pl, m);
    if (k == null) return { text: 'no row' };
    /* V2.116: on a phone the note is shorter, 'row hh:mm:ss', so the value fits the chart's width */
    var raw = s.v[k], own = pl.byX[m] !== k ? (window.innerWidth <= 760 ? ' (row ' + d0bUs(s.as_of_us[k]).slice(11, 19) + ')'
                                                : ' (its row of ' + d0bUs(s.as_of_us[k]).slice(11, 23) + ')') : '';
    if (raw === '') return { text: '∅ ' + ((s.empty_reason || [])[k] || 'EMPTY') + own };
    return { text: raw + own, glyph: (s.stale || [])[k] === '1' ? '◌' : '' };
  };
}
/* ITS CLOCK (1b; UI_DATA_INTERFACE_V2.md section 3.2): built = where its rows stand (each minute end, or at their own times);
   ruled = the list of record's clock_needed (METRIC_CLOCK_FIFTHS_V2.tsv); a name ruled other than it is built says so */
function d0bClock(s, it) {
  var c = (s && s.clock) || {}, ruled = c.ruled || (it && it.clk) || '';
  var built = (s && s.n_grid != null) ? (s.n_grid ? 'each minute end' + (s.n_event ? ', and ' + s.n_event + ' rows at their own times' : '') :
              'at its own times (' + s.n_event + ' rows)') : '';
  var say = ruled === 'STEP_5S' ? 'ruled every 5 s' : ruled === 'STEP_30S' ? 'ruled every 30 s' :
            /^AT_TIMES/.test(ruled) ? 'ruled ' + ruled.replace(/^AT_TIMES /, 'at ') :
            (ruled === 'ONCE_A_DAY' && s && s.n_grid > 1) ? 'ruled once a day' : '';
  return { ruled: ruled, built: built, say: say, why: c.why || '', from: c.from || '' };
}
/* TRUTH_PATH (UI_DATA_INTERFACE_V2.md section 7.4): each fire's M rows (STEP:M0 to M<W>) as one line over [e, e + W], never one
   line across two fires; its last H (the highest) and last L (the lowest) as marks in a lane under the band. The first line reads
   the metric out (the row in force); the others are drawn and quiet. */
function d0bPathItems(s, pl, ink, base) {
  var by = {}, order = [];
  for (var k = 0; k < (s.v || []).length; k++) {
    var fl = (s.flags || [])[k] || '', m = /(?:^|,)FIRE:([^,]+),STEP:([A-Z]+)(\d*)/.exec(fl);
    if (!m) continue;
    var f = m[1], st = m[2], j = m[3] === '' ? -1 : Number(m[3]), at = /(?:^|,)AT:(\d+)(?=,|$)/.exec(fl);
    if (!by[f]) { by[f] = { m: [], h: null, l: null }; order.push(f); }
    /* TRUTH_PATH edition 4 (CARD_TRUTH_PATH_V4 rule 17; hb/TP3.txt 15:05:28Z; the JUDGE, FOR UI 15:13:48Z): every row stands at
       e + W, when it is known, and a point's own moment is in its flags, AT:<us>, their third field: drawn there, never at its
       as_of_us. A row with no AT (edition 3) stands at its as_of_us, as before. The value in force at a minute still reads
       as_of_us and known_at_us (UI_DATA_INTERFACE_V2.md section 4). */
    var x = (Number(at ? at[1] : s.as_of_us[k]) - pl.d0) / 6e7, y = s.v[k] === '' ? null : Number(s.v[k]);
    if (st === 'M') by[f].m.push({ x: x, y: y, j: j });
    else if (st === 'H' && (!by[f].h || j > by[f].h.j)) by[f].h = { x: x, v: s.v[k], j: j };
    else if (st === 'L' && (!by[f].l || j > by[f].l.j)) by[f].l = { x: x, v: s.v[k], j: j };
  }
  if (!order.length) return [base];
  var items = [], marks = [];
  order.forEach(function (f, i) {
    var q = by[f];
    q.m.sort(function (a, b) { return a.j - b.j; });
    items.push({ label: f, short: f, draw: 'line', pts: q.m.map(function (r) { return { x: r.x, y: r.y }; }), ink: ink,
                 why: 'TRUTH_PATH ' + s.name + ' of fire ' + f + ': its ' + q.m.length + ' M rows, one line over [e, e + W] (section 7.4)\n' +
                      (s.read_from || ''), words: [], lanes: {}, quiet: i > 0, at: i === 0 ? base.at : null });
    if (q.h) marks.push({ x: q.h.x, w: '▲ ' + q.h.v });
    if (q.l) marks.push({ x: q.l.x, w: '▼ ' + q.l.v });
  });
  marks.sort(function (a, b) { return a.x - b.x; });
  items.push({ label: 'last H and last L', short: 'high ▲ low ▼', draw: 'tags', pts: [], ink: ink, words: marks, lanes: {}, quiet: true,
               why: 'each fire\'s last H (its highest) and last L (its lowest), as stored (section 7.4)' });
  return items;
}
/* THE DAY'S HEALTH OF A SERIES (round 5, 6 Oct 2026: the state beside each value): the HEALTH state of its
   setting on its coin, as stored (u2_read l0b_health_of); a glyph marks a state that is not OK (F3880), the words say it. */
function d0bHealthState(s) {
  var h = (s || {}).health;
  if (!h) return { word: 'NO HEALTH', ok: null, say: 'no HEALTH in this answer' };
  if (U2C.isWord(h)) return { word: 'no health row', ok: null, say: (h.show || h.word) + ': ' + (h.why || '') + '\n' + (h.read_from || '') };
  var w = U2C.isWord(h.state) ? (h.state.show || h.state.word) : vv(h.state), rows = h.rows || {};
  /* the hover reads in the order a trader checks: the state, the counts, WHY rows are EMPTY (the reasons with a count first,
     the reasons at 0 named after them: none dropped), the HEALTH row's own stamps, the rule, the address (edition 2) */
  var core = [], emp = [], none = [];
  Object.keys(rows).forEach(function (k) {
    if (k.indexOf('_off') >= 0) return;
    if (k.indexOf('empty.') !== 0) core.push(k + ' ' + rows[k]);
    else if (String(rows[k]) === '0') none.push(k.slice(6));
    else emp.push(k.slice(6) + ' ' + rows[k]);
  });
  return { word: w, ok: w === 'OK', say: 'HEALTH ' + h.key + ' on this coin, the whole day: ' + w + (h.flags ? ' · flags ' + h.flags : '') +
           '\n' + core.join(' · ') +
           '\nEMPTY rows by reason: ' + (emp.length ? emp.join(' · ') : 'none') + (none.length ? '   (0: ' + none.join(', ') + ')' : '') +
           '\nthe HEALTH row: as of ' + d0bUs(h.as_of_us) + ' · known at ' + d0bUs(h.known_at_us) + ' · stale ' + (h.stale == null ? '' : h.stale) +
           '\nread it: ' + (h.read || '') + '\nfrom ' + (h.read_from || '') };
}
function d0bHealthMark(s) {
  var q = d0bHealthState(s);
  return q.ok === false ? (q.word === 'STOPPED' ? '✕ STOPPED · ' : '◆ ' + q.word + ' · ') : '';
}
/* A KNOWN FAULT BESIDE ITS NAME (NAUTILUS, 6 Oct 2026): the reader's it.known (its words and its source), marked beside the name in the
   values, the chart's title and its key, its words in the hover; the values print as stored */
function d0bKnownMark(it) { return it && it.known ? '△ known fault · ' : ''; }
function d0bKnownSay(it) { return it && it.known ? '\nknown fault: ' + it.known.text + ' (' + it.known.from + ')' : ''; }
/* THE FIFTH OF A VALUE (round 6, 6 Oct 2026; UI_DATA_INTERFACE_V2.md section 5, rule 16):
   the page classes each value itself against its metric's cut rows (14-day window), as stored, and never recomputes a cut.
   {f: -5..5 or null, word, why, empty: v empty, mixed: a cut row flagged EDITIONS_MIXED, card: no cuts here}. */
/* THE FIFTHS' WINDOW (1b; UI_DATA_INTERFACE_V2.md section 5: "14 days by default; 7, 30, 60, 90 and 200 beside (the window dial).
   On the July days only 7 and 14 fill"; a coin's |min_count_off| is the 2,016 floor, switched off) */
var D0B_FW = '';
var D0B_FWS = [['', '14 d'], ['w7_off', '7 d'], ['w30_off', '30 d'], ['w60_off', '60 d'], ['w90_off', '90 d'], ['w200_off', '200 d'],
               ['min_count_off', '14 d, floor 2,016 (off)']];
/* DAYSTALE V2 (UI, 30 Oct 2026; to grey cells): a band whose PCT cut row lab3 refused (the server's
   u2_lab3day.pct_word: '<the table>: <WORD>[, being rebuilt]: <lab3 sentence>' in pct_from, pct null) -> its WORD, else ''. The band itself
   stays (BAND part, as stored); only the cuts are missing, so the cell is greyed and says why */
var D0B_PCT_WORDS = ['STALE_INPUT', 'NOT_BUILT', 'DUPLICATE', 'BLOCK_CHANGED', 'REFUSED', 'WRONG_KIND', 'BAD_BINS'];
function d0bPctRefused(F) {
  if (!F || !F.band || F.pct != null) return '';
  var h = String(F.pct_from || '').split(': '), w = h.length > 1 ? h[1].split(',')[0] : '';
  return D0B_PCT_WORDS.indexOf(w) >= 0 ? w : '';
}
/* DROP V1 BEGIN (UI, 31 Oct 2026; LAYERS 03:19:13Z FOR UI: "show the Y3 parts as absent from 31 Oct, not as a failed build"): the server's
   p.dropped (u2_lab3day.dropped_of: the producers dropped by the owner's ruling, in force on the day) splits a list of ids into the
   dropped ones (absent by design) and the others (still said missing); d0bDropLine is the one plain line for them */
function d0bDropRows(dropped) { return (dropped && Array.isArray(dropped.v)) ? dropped.v : []; }
function d0bDropSplit(ids, dropped) {
  var prods = d0bDropRows(dropped).map(function (r) { return r.producer; }), out = { dropped: [], other: [] };
  (ids || []).forEach(function (id) {
    var i = String(id).indexOf(':'), code = i > 0 ? String(id).slice(0, i) + '.' + String(id).slice(i + 1) : '';
    var hit = !!code && prods.some(function (p) { return code.indexOf(p + '.') === 0 || code.indexOf('TAIL.' + p + '.') === 0; });
    out[hit ? 'dropped' : 'other'].push(id);
  });
  return out;
}
function d0bDropLine(dropped) {
  return d0bDropRows(dropped).map(function (r) {
    return r.producer + ' dropped from ' + r.from_text + ' by the owner\'s ruling (' + (r.parts || []).join(', ') + (r.fires ? ', the engine fires' : '') +
           ' not built by design, not a failed build)';
  }).join('; ');
}
/* DROP V1 END */
function d0bPctShort(w) { return w === 'STALE_INPUT' ? 'PCT stale' : 'PCT ' + w; }   /* short: the values panel is narrow; the hover says it all */
function d0bFwLabel(w) { for (var i = 0; i < D0B_FWS.length; i++) if (D0B_FWS[i][0] === w) return D0B_FWS[i][1]; return w; }
function d0bFifth(s, k) {
  var F = (s || {}).fifths;
  if (!F) return { f: null, word: 'no FIFTHS', why: 'no FIFTHS in this answer', card: true };
  if (U2C.isWord(F)) return { f: null, word: F.show || F.word, why: (F.why || '') + '\n' + (F.read_from || ''), card: true };
  if (F.band) {                   /* 6.2 (UI, 21 Oct 2026): the BAND p of lab_days (lab3.tb), as stored; the shade is the colour only */
    var bv = k == null ? null : (s.v || [])[k];
    if (bv == null) return { f: null, word: 'no row', why: 'no stored row at this minute', band: true };
    var bg = F.grades[k], bw = (F.grade_why || [])[k] || '';
    if (bg == null) return { f: null, word: bv === '' ? 'none: v empty' : '∅ ' + (bw || 'no band'), band: true, empty: bv === '',
                             why: (bv === '' ? 'v is empty: no band' : 'no band: ' + bw) + ' (' + (F.scale || '') + ')' };
    var ba = Math.abs(bg), sh = ba === 0 ? 1 : ba <= 6 ? 2 : ba <= 12 ? 3 : ba <= 18 ? 4 : 5;
    return { f: bg < 0 ? -sh : sh, word: (bg < 0 ? '−' : '') + ba, band: true,
             why: 'band ' + bg + ' (' + (F.scale || '') + '); its shade ' + sh + ' of 5 is the colour only' };
  }
  if (F.grades) {                 /* LIVE4, 12 Oct 2026: FIFTHS editions 8 to 11 (c1..c4, each sign its own), graded by the server with
                                     fifths_rule_v2 by prod_FIFTHS_v11.fifth_row's steps: 0 the none value, 1 to 5, the minus kept */
    if (D0B_FW) return { f: null, word: '14 d only', why: 'the server grades the 14-day window (FIFTHS editions 8 to 11); the cut rows of ' +
                         d0bFwLabel(D0B_FW) + ' print in the hover', card: true };
    var gv = k == null ? null : (s.v || [])[k];
    if (gv == null) return { f: null, word: 'no row', why: 'no stored row at this minute' };
    var g = F.grades[k], gy = (F.grade_why || [])[k] || '';
    var mx = Object.keys(F.cuts || {}).some(function (x) { return String((F.cuts[x] || [])[5] || '').indexOf('EDITIONS_MIXED') >= 0; });
    if (g == null) return { f: null, word: gv === '' ? 'none: v empty' : (gy === 'NOT_A_NUMBER' ? 'NOT_A_NUMBER' : '∅ ' + (gy || 'no fifth')),
                            why: (gv === '' ? 'v is empty (' + (gy || 'no reason stored') + '): no fifth' : 'no fifth: ' + gy) + ' (' + (F.scale || '') + ')',
                            empty: gv === '', mixed: mx };
    return { f: g, word: g === 0 ? 'none' : (g < 0 ? '−' : '') + Math.abs(g),
             why: (g === 0 ? 'v ' + gv + ' is the none value' : '|v| ' + Math.abs(Number(gv)) + ': grade ' + g + (g < 0 ? ' (v < 0)' : '')) +
                  ' (' + (F.scale || '') + '; graded by the server)', mixed: mx };
  }
  var c0 = F.cuts || {}, c = D0B_FW ? ((F.windows || {})[D0B_FW] || null) : c0;
  if (!c) return { f: null, word: 'no ' + d0bFwLabel(D0B_FW) + ' rows', why: 'the coin view holds no FIFTHS rows of ' + F.key + ' for the window ' +
                   d0bFwLabel(D0B_FW) };
  if (!c.none && c0.none) { var cc = {}; Object.keys(c).forEach(function (x) { cc[x] = c[x]; }); cc.none = c0.none; c = cc; }
  var mixed = Object.keys(c).some(function (x) { return String(c[x][5] || '').indexOf('EDITIONS_MIXED') >= 0; });
  var v = k == null ? null : (s.v || [])[k];
  if (v == null) return { f: null, word: 'no row', why: 'no stored row at this minute', mixed: mixed };
  if (v === '') return { f: null, word: 'none: v empty', why: 'v is empty (' + ((s.empty_reason || [])[k] || 'no reason stored') + '): no fifth', empty: true, mixed: mixed };
  var x = Number(v);
  if (String(v).trim() === '' || !isFinite(x)) return { f: null, word: 'NOT_A_NUMBER', why: 'v is not a number: no fifth', mixed: mixed };
  if (c.none && c.none[0] !== '' && x === Number(c.none[0])) return { f: 1, word: '1', why: 'v equals the none value ' + c.none[0], mixed: mixed };
  var qs = ['q1', 'q2', 'q3'];
  for (var i = 0; i < 3; i++) {
    var q = c[qs[i]];
    if (!q) return { f: null, word: 'no ' + qs[i], why: 'no ' + qs[i] + ' row: no fifth', mixed: mixed };
    if (q[0] === '') return { f: null, word: '∅ ' + (q[1] || 'EMPTY'), why: qs[i] + ' is empty (' + (q[1] || 'no reason stored') + '): no fifth', mixed: mixed };
  }
  var a = Math.abs(x), f = a <= Number(c.q1[0]) ? 2 : a <= Number(c.q2[0]) ? 3 : a <= Number(c.q3[0]) ? 4 : 5;
  var at = f === 2 ? '<= q1 ' + c.q1[0] : f === 3 ? '<= q2 ' + c.q2[0] : f === 4 ? '<= q3 ' + c.q3[0] : '> q3 ' + c.q3[0];
  return { f: x < 0 ? -f : f, word: (x < 0 ? '−' : '') + f, why: '|v| ' + a + ' ' + at + (x < 0 ? ', v < 0' : ''), mixed: mixed };
}
/* the hover of a fifth: the fifth and why, v and the cut rows as stored, the stamps (rule 6: known at the later of v's and the
   cut rows', stale v's, flags v's and the cut rows'), the rule, the cuts' chip, the rows' address, the list's word */
/* EACH LINE'S FIFTHS, A LANE UNDER ITS BAND (round 13, 6 Oct 2026; his pick "Fifth bands behind lines"). Minute by minute, the fifth of each stored minute row, classed
   by d0bFifth against the series' own cut rows of the window the fifths menu picks (rule 16: the none value fifth 1; |v| <= q1
   fifth 2, <= q2 fifth 3, <= q3 fifth 4, above fifth 5; the sign kept), as runs of one fifth; a minute with no row or no fifth
   ends a run. null: no fifths for this metric (the list says NO, or no FIFTHS here); {none}: the window holds no cut rows. The
   classing is the tags' own; nothing else is computed. */
function d0bFifthRuns(s, pl) {
  var F = s && s.fifths;
  if (!F || U2C.isWord(F)) return null;
  var c = D0B_FW ? ((F.windows || {})[D0B_FW] || null) : (F.cuts || null), wl = d0bFwLabel(D0B_FW);
  if (F.grades && D0B_FW) return { none: 'the server grades the 14 d window only (FIFTHS editions 8 to 11)' };   /* LIVE4 12 Oct */
  if (!F.grades && (!c || !c.q3 || c.q3[0] === '')) return { none: 'no ' + wl + ' fifths' + (c && c.q3 && c.q3[1] ? ' (' + c.q3[1] + ')' : '') };
  var runs = [], cur = null;
  for (var m = 0; m < DAY_MIN; m++) {
    var k = (pl.byX || {})[m], fq = k == null ? null : d0bFifth(s, k), f = fq ? fq.f : null;
    if (f == null) { cur = null; continue; }
    if (cur && cur.f === f && cur.x1 === m - 1 && (!F.band || cur.w === fq.word)) { cur.x1 = m; continue; }   /* a band: one cell per band number */
    cur = { x0: m, x1: m, f: f, w: fq.word };
    runs.push(cur);
  }
  var BL = 'shade 1 = band 0 (the none value) · 2 = band 1 to 6 · 3 = 7 to 12 · 4 = 13 to 18 · 5 = 19 to 24 (the top 0.1 percent) · minus = the minus side · no shade = no band';
  runs.forEach(function (r) { r.why = F.band ? ('band ' + r.w + ' (shade ' + Math.abs(r.f) + ' of 5) of ' + F.key + ' · ' + hh(r.x0) + ' to ' + hh(r.x1 + 1) + ' UTC\n' + BL)
                                             : ('fifth ' + r.f + ' of ' + F.key + ' (' + wl + ') · ' + hh(r.x0) + ' to ' + hh(r.x1 + 1) + ' UTC'); });
  var pw = d0bPctRefused(F);
  if (F.band) return { runs: runs, label: 'band ' + (F.window || '') + ' d · shade 1-5' + (pw ? ' · ' + d0bPctShort(pw) : ''), band: true, stale: pw,   /* LAB1 MUST 16:22:38Z: the number on hover, a legend */
    why: (pw ? 'PCT CUTS REFUSED (' + pw + '): ' + F.pct_from + '\n' : '') + 'the BAND p of ' + F.key + ' (' + (F.scale || '') + '), as stored (' + (F.graded_by || '') + ')\nLEGEND: ' + BL + '\nfrom ' + (F.read_from || '') };
  if (F.grades) return { runs: runs, label: 'fifth ' + wl,   /* LIVE4 12 Oct: the server's grades (FIFTHS editions 8 to 11) */
    why: 'the grades of ' + F.key + ', window 14 d (' + (F.scale || '') + '; ' + (F.graded_by || 'graded by the server') + '): 0 the none ' +
         'value, 1 to 5 by the cuts c1..c4 (each sign its own when signed), the minus kept; the darker, the higher\nfrom ' + (F.chip || F.read_from || '') };
  return { runs: runs, label: 'fifth ' + wl,
           why: 'the fifths of ' + F.key + ', window ' + wl + ' (rule 16, UI_DATA_INTERFACE_V2.md section 5): the none value fifth 1, ' +
                '|v| <= q1 ' + c.q1[0] + ' fifth 2, <= q2 ' + c.q2[0] + ' fifth 3, <= q3 ' + c.q3[0] + ' fifth 4, above fifth 5 (the sign kept); ' +
                'the darker, the higher\nfrom ' + (F.chip || F.read_from || '') };
}
function d0bFifthSay(s, k, q) {
  var F = (s || {}).fifths;
  var LS = s && s.levels_scale;
  if (F && F.band) {              /* 6.2 (UI, 21 Oct 2026): the band, its PCT cut row as stored, and where both were read */
    var cu = F.pct || {}, cl = Object.keys(cu).map(function (x) { return x + ' ' + cu[x]; });
    return 'BAND of ' + F.key + ' on this coin: ' + q.word + ' (' + q.why + ')\nv ' + (k == null ? 'no row' : (s.v || [])[k]) +
           '\nits PCT cut row, window ' + (F.window || '') + ' d: ' + (cl.length ? cl.join(' · ') : 'none') +
           '\nfrom ' + (F.read_from || '') + '\ncuts from ' + (F.pct_from || '');
  }
  if (LS && !U2C.isWord(LS)) {
    var lr = LS.rows || {}, lp = Object.keys(lr).map(function (x) { return x + ' ' + (lr[x][0] !== '' ? lr[x][0] : '∅ ' + (lr[x][1] || 'EMPTY')); });
    var l0 = lr[Object.keys(lr)[0]] || [];
    return 'LEVELS ' + LS.key + ': this value IS a fifth (1 to 5, the sign kept), read against its own scale; FIFTHS never cuts it ' +
           'again (' + (F && F.why ? F.why.replace(/^no fifth for [^:]+: /, '') : 'the list says fifths NO') + ')\nits scale, once a day: ' +
           lp.join(' · ') + '\nas of ' + d0bUs(l0[2]) + ' · known at ' + d0bUs(l0[3]) + '\nfrom ' + (LS.read_from || '') +
           '\nUI_DATA_INTERFACE_V2.md section 7.6';
  }
  if (!F || U2C.isWord(F)) return 'FIFTH: ' + q.word + '\n' + q.why;
  var c = (D0B_FW && (F.windows || {})[D0B_FW]) || (D0B_FW ? {} : F.cuts) || {}, parts = [], kn = k == null ? '' : (s.known_at_us || [])[k], fl = [];
  if (k != null && (s.flags || [])[k]) fl.push('v: ' + s.flags[k]);
  Object.keys(c).forEach(function (x) {
    parts.push(x + ' ' + (c[x][0] !== '' ? c[x][0] : '∅ ' + (c[x][1] || 'EMPTY')));
    if (Number(c[x][3]) > Number(kn || 0)) kn = c[x][3];
    if (c[x][5]) fl.push(x + ': ' + c[x][5]);
  });
  var v = k == null ? null : (s.v || [])[k];
  return 'FIFTH of ' + F.key + ' on this coin, window ' + d0bFwLabel(D0B_FW) + (D0B_FW && !(c || {}).none && (F.cuts || {}).none ?
         ' (no none row of its own: the 14-day none value)' : '') + ': ' + q.word + ' (' + q.why + ')' +
         '\nv ' + (v == null ? 'no row' : v === '' ? '∅ ' + ((s.empty_reason || [])[k] || 'EMPTY') : v) + ' · ' + parts.join(' · ') +
         '\nknown at ' + d0bUs(kn) + ' (the later of v\'s and the cut rows\') · stale ' + (k == null ? '' : (s.stale || [])[k]) +
         ' (v\'s) · flags ' + (fl.length ? fl.join('; ') : 'none') +
         '\nthe rule: ' + F.rule + '\nthe cuts: ' + F.chip + (F.other_windows && F.other_windows.length ? '; other windows in the file: ' +
         F.other_windows.join(', ') : '') + '\nfrom ' + F.read_from + '\nthe list: ' + F.list + ' (' + F.list_from + ')';
}
/* A METRIC'S OTHER VERSIONS (1b, 6 Oct 2026): a name with an _off part is a version
   of the metric named by its other parts (S12.arrival_off of S12; LEVELS A1.S01.w7_off of A1.S01), built only to compare. It
   lives inside that metric, never as a switch over the whole list; a version whose metric is not in the view stays listed. */
function d0bBaseOf(name) { return String(name).split('.').filter(function (x) { return !/_off$/.test(x); }).join('.'); }
function d0bVersions(names) {
  var ids = {}, of = {}, based = {};
  (names || []).forEach(function (it) { if (!it.sw) ids[it.id] = 1; });
  (names || []).forEach(function (it) {
    if (!it.sw) return;
    var b = it.p + ':' + d0bBaseOf(it.name) + (it.market ? '@MARKET' : '');
    if (ids[b]) { (of[b] = of[b] || []).push(it); based[it.id] = b; }
  });
  return { of: of, based: based };
}
function d0bChip(s, p) {
  return 'file ' + (s.file || '') + '\nsha16 ' + (s.sha16 || '') + '\nproducer edition ' + (s.edition || '?') + ' ' +
         (s.edition_sha16 || '') + ' (from its banner: ' + (vv(s.banner) || '') + ')\ncontract ' +
         String(vv(p.heading) || '').slice(0, 64) + ' + RIDERS 2 and 3 (' + ((p.rider2 || {}).read_from || '') + ')\n' +
         (s.read_from || '') + '\n' + (s.draw_why || '');
}
/* THE FAMILY OF A PRODUCER, BY ITS CODE: the letter of a lettered code (A1 to A, C13 to C), else the part before its first '_'
   (COIN_C1 to COIN, SHAPE_BURST to SHAPE), else the code (HEALTH). A grouping of names for the tree, never of values; the
   record names no families yet, so the tree shows the key and its first producers' names. */
function d0bFam(P) { var mm = /^([A-Z])\d/.exec(String(P)); return mm ? mm[1] : String(P).split('_')[0]; }
var D0B_CSS = "\
#main.dayone.d0b-wide{max-width:none}\
#main.dayone .d0b-note{color:var(--dim);font-size:11.5px;margin:6px 0 2px 0;line-height:1.5}\
#main.dayone .d0b-note b{color:var(--ink)}\
#main.dayone .d0b-notep{white-space:pre-line;overflow-wrap:anywhere}\
#main.dayone .d0b-warn{color:var(--amber)}\
#main.dayone .d0b-warn .dd-l,#main.dayone .d0b-warn .dd-s{color:var(--amber)}\
#main.dayone .d0b-warn .dd-s{max-width:220px}\
#main.dayone a.chip{text-decoration:none}\
#main.dayone .d0b-cols{display:flex;gap:14px;align-items:flex-start;margin-top:14px}\
#main.dayone .d0b-left{flex:0 0 var(--d0b-tree-w,400px);width:var(--d0b-tree-w,400px);box-sizing:border-box;min-width:0;margin:0}\
#main.dayone .d0b-rest{flex:1 1 0;min-width:0;display:flex;flex-wrap:wrap;gap:14px;align-items:flex-start}\
#main.dayone .d0b-mid{flex:999 1 600px;min-width:0;display:flex;flex-direction:column;gap:14px}\
@media(max-width:1150px){#main.dayone .d0b-cols{flex-direction:column;align-items:stretch}#main.dayone .d0b-left{flex:none;width:auto}#main.dayone .d0b-cols > .redge{display:none}#main.dayone .d0b-left .ptree-list{max-height:380px !important}}\
#main.dayone .d0b-mid > .card{margin:0}\
#main.dayone .dtab-scroll{contain:inline-size}\
#main.dayone .d0b-f{display:inline-block;margin-left:8px;padding:0 5px;border:1px solid var(--line);border-radius:4px;font:10.5px ui-monospace,monospace;line-height:16px;vertical-align:1px;color:var(--dim);white-space:nowrap}\
#main.dayone .dtab-t .d0b-f{margin-left:0}\
#main.dayone .d0b-f1{opacity:.75}\
#main.dayone .d0b-f3{color:var(--ink)}\
#main.dayone .d0b-f4{color:var(--ink);border-color:var(--dim)}\
#main.dayone .d0b-f5{color:var(--ink);border-color:var(--ink);font-weight:600}\
#main.dayone .d0b-fx{opacity:.7}\
#main.dayone .d0b-fstale{background:rgba(255,255,255,.09);color:var(--muted);border-style:dashed;border-color:var(--muted);font-weight:400;opacity:1}\
#main.dayone .d0b-right{flex:1 1 260px;max-width:330px;min-width:0;margin:0;display:flex;flex-direction:column;gap:12px}\
#main.dayone .d0b-h{font:11px ui-monospace,monospace;letter-spacing:.06em;color:var(--dim);text-transform:uppercase}\
#main.dayone .d0b-cal{position:relative;display:inline-block}\
#main.dayone .d0b-calp{position:absolute;z-index:60;top:calc(100% + 4px);left:0;width:276px;padding:10px;background:var(--card2,#161b22);color:var(--ink);border:1px solid rgba(255,255,255,.18);border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.25)}\
#main.dayone .d0b-calh{display:flex;gap:6px;align-items:center;margin-bottom:8px}\
#main.dayone .d0b-calh .d0b-cals{flex:1 1 auto;min-width:0;font-size:13px;padding:3px 4px;background:var(--page,#0e1116);color:var(--ink);border:1px solid rgba(255,255,255,.18);border-radius:5px}\
#main.dayone .d0b-calx{white-space:nowrap;background:var(--page,#0e1116);color:var(--ink);border:1px solid rgba(255,255,255,.18);border-radius:5px;padding:3px 9px;cursor:pointer;font-size:13px}\
#main.dayone .d0b-calx:disabled{opacity:.45;cursor:default}\
#main.dayone .d0b-calg{display:grid;grid-template-columns:repeat(7,1fr);gap:3px}\
#main.dayone .d0b-calw{font-size:10px;color:var(--dim);text-align:center;text-transform:uppercase}\
#main.dayone .d0b-cald{font-size:12px;padding:6px 0;border:1px solid transparent;border-radius:5px;background:transparent;color:var(--ink);cursor:pointer}\
#main.dayone .d0b-cald.ok{background:rgba(57,135,229,.18);border-color:rgba(57,135,229,.5)}\
#main.dayone .d0b-cald.ok:hover{background:#3987e5;color:#fff}\
#main.dayone .d0b-cald.none{color:var(--dim);opacity:.45;cursor:default}\
#main.dayone .d0b-cald.bld{color:var(--dim);opacity:.8;cursor:not-allowed;text-decoration:underline dotted}\
#main.dayone .d0b-cald.sel{background:#3987e5;color:#fff;border-color:#3987e5;opacity:1}\
#main.dayone .d0b-calf{display:flex;gap:8px;align-items:center;margin-top:8px}\
#main.dayone .d0b-calnote{font-size:10px;color:var(--dim)}\
#main.dayone .ptree-nm{grid-template-columns:minmax(0,1fr) !important}\
#main.dayone .ptree-nm .ptree-iw{padding-top:2px}\
#main.dayone .ptree-f{flex-wrap:wrap}\
#main.dayone .ptree-f .ptree-n{order:2;margin-left:auto}\
#main.dayone .ptree-f .ptree-h{order:3;flex:1 1 100%;padding-left:25px}\
#main.dayone .d0b-vl{padding:5px 0 6px;border-bottom:1px solid var(--line)}\
#main.dayone .d0b-vr{display:flex;align-items:flex-start;gap:6px;min-width:0}\
#main.dayone .d0b-vr .spring{flex:1 1 auto}\
#main.dayone .d0b-vsp{display:inline-block;width:20px}\
#main.dayone .d0b-vr button{background:none;border:0;padding:0;color:var(--ink);font:inherit;text-align:left;cursor:pointer}\
#main.dayone .d0b-vr button.k{font:11.5px ui-monospace,monospace;line-height:1.4;overflow-wrap:anywhere;min-width:0;flex:0 1 auto}\
#main.dayone .d0b-vr button.k .kw{display:block;font:11.5px/1.4 system-ui,-apple-system,'Segoe UI',sans-serif;color:var(--dim)}\
#main.dayone .d0b-vr button.x{flex:none;color:var(--dim);border:1px solid var(--line);border-radius:5px;padding:1px 7px;font-size:11px}\
#main.dayone .d0b-vv{padding-left:26px;overflow-wrap:anywhere}\
#main.dayone .d0b-vv b{font:600 13px ui-monospace,monospace;color:var(--ink)}\
#main.dayone .d0b-vv span{font-size:11px;color:var(--dim);margin-left:6px}\
#main.dayone .d0b-vt{width:100%;border-collapse:collapse;font-size:12px}\
#main.dayone .d0b-vt td{padding:3px 6px 3px 0;border:0;height:auto;vertical-align:baseline}\
#main.dayone .d0b-vt td.u{color:var(--dim);font-size:11px;white-space:nowrap}\
#main.dayone .d0b-vt .dtab{margin-top:0}\
#main.dayone .d0b-vt .dtab-scroll{border:0;border-radius:0;padding:0}\
#main.dayone .d0b-vt .dtab-t{font:inherit;font-size:12px;table-layout:auto}\
#main.dayone .d0b-vt .dtab-t th{padding:0 6px 4px 0}\
#main.dayone .d0b-vt .dtab-t td{padding:3px 6px 3px 0;border:0;vertical-align:baseline;white-space:normal}\
#main.dayone .d0b-vt .dtab-t td.u{color:var(--dim);font-size:11px;white-space:nowrap}\
#main.dayone .d0b-vt .dtab-foot{margin-top:4px}\
#main.dayone .d0b-about p{margin:0;font-size:12.5px;line-height:1.5;color:var(--ink);white-space:pre-line}\
#main.dayone .d0b-about .m{font-weight:600;font-size:13px;color:var(--ink)}\
#main.dayone .d0b-about .s{font:11px ui-monospace,monospace;color:var(--dim);line-height:1.5;overflow-wrap:anywhere}\
#main.dayone .d0b-look{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:12px;color:var(--ink);padding:6px 10px;border:1px dashed var(--amber);border-radius:8px}";

function pageL0B(p, m) {
  if (!document.getElementById('dayone-css')) {
    var s0 = el('style'); s0.id = 'dayone-css'; s0.textContent = CSS; document.head.append(s0);
  }
  if (!document.getElementById('dayone-l0b-css2')) {
    var s1 = el('style'); s1.id = 'dayone-l0b-css2'; s1.textContent = D0B_CSS; document.head.append(s1);
  }
  U2C.controlCSS('#main.dayone');
  m.className = 'dayone d0b-wide';
  /* THE ): a name made of letters
     joined by low dashes is shown with spaces. Text only; a text with a slash (a path) and every stored value stay as they are. */
  (function () {
    var busy = false, pend = false, re = /\b[A-Za-z]+(?:_[A-Za-z]+)+\b/g;
    function fix(s) { return s.indexOf('/') >= 0 ? s : s.replace(re, function (w) { return w.replace(/_/g, ' '); }); }
    function pass() {
      busy = true;
      var w = document.createTreeWalker(m, NodeFilter.SHOW_TEXT, null), n, list = [];
      while ((n = w.nextNode())) { if (n.nodeValue.indexOf('_') >= 0) list.push(n); }
      list.forEach(function (t) { var v = fix(t.nodeValue); if (v !== t.nodeValue) t.nodeValue = v; });
      m.querySelectorAll('[title*="_"]').forEach(function (e) { var a = e.getAttribute('title'), v = fix(a); if (v !== a) e.setAttribute('title', v); });
      busy = false;
    }
    new MutationObserver(function () {
      if (busy || pend) return;
      pend = true;
      requestAnimationFrame(function () { pend = false; pass(); });
    }).observe(m, { childList: true, subtree: true, characterData: true });
  })();
  var PAL = U2C.palette();
  /* THE FIFTH'S BADGE (round 6): 'fifth n' beside a value in the values panel (nothing for a metric with no cuts here, nor for an
     empty value, which already prints its reason); in the minute table (all) every row says its fifth or why none */
  function fbadge(s, k, all) {
    var q = d0bFifth(s, k);
    if (s && s.levels_scale && !U2C.isWord(s.levels_scale) && !q.empty) {
      var lb = el('span', 'd0b-f d0b-fx', 'is a fifth');
      lb.title = d0bFifthSay(s, k, q);
      return lb;
    }
    if (!all && (q.card || q.empty)) return null;
    var pw = q.band ? d0bPctRefused((s || {}).fifths) : '';
    var b = el('span', 'd0b-f ' + (q.f == null ? 'd0b-fx' : 'd0b-f' + Math.abs(q.f)) + (pw ? ' d0b-fstale' : ''),
               (all ? '' : (q.band ? 'band ' : 'fifth ')) + q.word + (D0B_FW && q.f != null && !all ? ' · ' + d0bFwLabel(D0B_FW) : '') +
               (pw ? ' · ' + d0bPctShort(pw) : ''));
    b.title = (pw ? 'PCT CUTS REFUSED (' + pw + '): ' + s.fifths.pct_from + '\n\n' : '') + d0bFifthSay(s, k, q);
    if (q.mixed) { b.style.borderColor = PAL.mark; b.style.color = PAL.mark; }
    return b;
  }
  var S = { win: readWin(), vscale: null, pin: null,
            grain: (function () { var g = parseInt(U2C.addrRead('grain', '1'), 10);
                                  for (var i = 0; i < GRAINS.length; i++) if (GRAINS[i].v === g) return g; return 1; })(),
            mid: U2C.addrRead('mid', '') === '1', lcandles: U2C.addrRead('lc', '') === '1', off: U2C.addrRead('off', '') === '1',
            rowh: D0B_ROWH[U2C.addrRead('rowh', 'M')] ? U2C.addrRead('rowh', 'M') : 'M',
            look: null, focus: null, open: { f: {}, p: {} }, fire: U2C.addrRead('fire', '') || null, fireP: '*' };
  var chartCard = null, chartHost = null, winHost = null, msg = null, pinHost = null, noteHost = null, lookHost = null;
  var fireHost = null, FIRE = null, FMARKS = [];
  var treeHost = null, searchHost = null, setsHost = null, valHost = null, aboutHost = null;
  var TREE = null, SEARCH = null, SB = null, PRICE = null, VALCELLS = [], PINLIST = [], EDGE = null, ONPRICE = [], G0LAST = [];
  var SER = {}, NAMES = {}, PW = {}, PINS = [], SETS = null, ACTIVE = null;
  var LIVESTAT = null;                           // round L3: the live line, redrawn each minute
  D0B_LIVE_PAGE = !!p.live;
  if (p.live) {                                  /* UI 23 Oct 2026: a saved zoom that misses the live day's data (yesterday's window kept in the
                                                    address over midnight showed an empty chart) goes back to following the live minute */
    var LW0 = d0bLiveWin(), W0 = S.win;
    /* UI 23 Oct 2026 16:2xZ (the owner: the chart ended hours before the newest minute): a live page OPENS on the live minute whenever its
       saved window does not reach it (a zoom into the past stays only while the page is open) */
    if (!U2C.addrRead('win', '') || !W0 || W0[1] < LW0[1] - 1 || W0[0] >= LW0[1]) { S.follow = true; S.win = LW0; }
  }

  function said(x) { return (x && !U2C.isWord(x) && vv(x) != null) ? String(vv(x)) : ''; }
  function absorb(list) { (list || []).forEach(function (s) { if (s && s.id) SER[s.id] = s; }); }
  /* ── ROUND L3 (LIVE4 for the JUDGE, 7 Oct 2026): THE LIVE DAY ON THIS PAGE. The payload is the Day tab's own (u2_read live_day_page, mode L0B) with a
     live line (p.live). Every minute the page asks for the pinned series and the price again (part=series) and draws the
     chart in place, nothing else moved. The window follows the newest minute until the reader moves it, and keeps following
     while its right edge stands at the newest minute. Nothing is computed: the values are the files' rows, as stored. ── */
  function d0bLiveMin() {
    var L = p.live || {}, k = (L.minute == null || L.minute === '') ? NaN : Number(L.minute);
    return isFinite(k) ? k : null;
  }
  function d0bLiveWin() {                         /* UI 22 Oct 2026: a live day that starts late (the live layer's start) opens at its first value */
    var k = d0bLiveMin(), a = Math.max(0, Number((p.live || {}).win_from) || 0);
    return k == null ? [a, DAY_MIN] : [a, Math.min(DAY_MIN, Math.max(a + MIN_SPAN, k + 1))];
  }
  function d0bLiveWord(h) {
    h = String(h || '');
    return h === 'LIVE' ? 'live day' : h.indexOf('TEST ') === 0 ? 'test run ' + h.slice(5) :
           h.indexOf('REPLAY ') === 0 ? 'replay ' + h.slice(7) : h;
  }
  function d0bLiveRun(g) {
    var L = p.live || {}, hs = L.homes || [];
    if (!hs.length) return;
    U2C.dropdown(g, { label: 'run', value: L.home || '',
      why: 'where the live values come from: the live day (the live layer on the live journal, sealed at 00:00 UTC), a test run ' +
           'of the live layer, or a replay of a closed day\n' + (L.home_path || ''),
      items: hs.map(function (h) { return { value: h.home, label: d0bLiveWord(h.home),
                                            title: h.home + ': ' + (h.words || '') + ' · days ' + (h.days || []).join(', ') }; }),
      onchange: function (v) { if (v && v !== L.home) go({ h: v, day: null }); } });
  }
  /* LIVE4, 12 Oct 2026: a live day run in groups (driver v123) shows each group's newest minute beside the day's newest */
  function d0bLiveGroups(L) {
    var gs = L.groups || [];
    if (gs.length < 2) return '';
    return ' · groups ' + gs.map(function (g) {
      var m = /_(g[A-Z0-9]+)\.tsv$/.exec(g.file || ''), t = g.T_us ? new Date(Number(g.T_us) / 1000).toISOString().slice(11, 16) : '?';
      return (m ? m[1] : (g.file || '?')) + ' ' + t;
    }).join(' ');
  }
  function d0bLiveStat(st, pl) {
    var L = pl.live || {}, fd = L.feed || {};
    st.textContent = '';
    if (L.card) {
      st.append(el('b', null, '● LIVE'), ' · ' + (L.card.show || L.card.word));
      st.title = (L.card.why || '') + '\n' + (L.card.read_from || '');
      return;
    }
    var T = L.T_us ? new Date(Number(L.T_us) / 1000).toISOString().slice(11, 16) : '?';
    var fw = fd.utc ? (fd.red ? 'red' : fd.stall_red ? 'stall_red' : fd.lag_red ? 'lag_red' : fd.stale ? 'stale' : 'green') : '';
    st.append(el('b', null, '● LIVE'), ' · ' + d0bLiveWord(L.home) + ' · newest minute ', el('b', null, T + ' UTC'),
              ' · ' + (L.producers || []).length + ' producers' + d0bLiveGroups(L) +
              (fw ? ' · feed ' + fw + ' at ' + String(fd.utc).slice(11, 16) + ' UTC' : ''));
    st.title = (L.home || '') + ': ' + (L.home_words || '') + '\nthe newest minute: TIMING row ' + L.minute + ', minute end ' +
      L.T_us + ' (microseconds)\nthe layer wrote it ' + L.late_ms + ' ms after the minute end (its LATE row, as stored)\nfrom ' +
      (L.timing_from || '') + (fd.read_from ? '\nthe feed: its newest minute row ' + fd.utc + ', ' + (fd.version || '') +
      '\nfrom ' + fd.read_from : '') + '\nread again every ' + (L.every_s || 60) + ' s';
  }
  function d0bLiveFollow(k0, k1) {
    if (k0 == null || k1 == null || !(k1 > k0)) return;
    if (S.follow) { S.win = d0bLiveWin(); return; }
    if (S.win[1] >= k0 + 1) {
      var d = k1 - k0, a = S.win[0] + d, b = S.win[1] + d;
      if (b > DAY_MIN) { a = Math.max(0, a - (b - DAY_MIN)); b = DAY_MIN; }
      S.win = [a, b];
    }
  }
  /* V2.48 (UI seat, 27 Nov 2026; to the lighter Live tab): the page asks only for the rows from 10 min before the
     live layer's newest minute (since); the server cuts every series there (u2_livechart.tail_rows) and the page puts its own older rows in
     front. A full ask every 30 min, and whenever a pinned series is not kept yet, catches any row that came more than 10 min late. Before: the
     whole day of every pinned series (3 to 8 MB) every 20 s. */
  var D0B_FULL_AT = 0, D0B_FULL_MS = 30 * 60 * 1000, D0B_BACK_US = 10 * 60 * 1e6;
  function d0bSince(ids) {                        /* the live layer's newest minute less 10 min; '' = ask the whole day */
    if (!D0B_FULL_AT || Date.now() - D0B_FULL_AT > D0B_FULL_MS) return '';
    for (var i = 0; i < ids.length; i++) if (!SER[ids[i]]) return '';
    var T = Number((p.live || {}).T_us);
    return T > D0B_BACK_US ? String(T - D0B_BACK_US) : '';
  }
  function d0bMergeTail(old, neu, since) {
    if (!neu || !neu.tail_since || !old || !old.as_of_us || !neu.as_of_us) return neu;
    var cut = Number(since), n = neu.as_of_us.length, keep = [], out = {}, k;
    /* V2.54 (Safari profile 27 Nov 15:25-15:49Z: WebKit's heap grew 107 -> 319 MB, graphics flat): when the rows at or after since are the
       tail of the kept arrays (the usual case), cut them off and append the new rows IN PLACE, so no whole-day array is copied each ask */
    var m = old.as_of_us.length, f = m;
    while (f > 0 && Number(old.as_of_us[f - 1]) >= cut) f--;
    var suffix = true;
    for (var q = 0; q < f; q++) if (Number(old.as_of_us[q]) >= cut) { suffix = false; break; }
    if (suffix) {
      for (k in neu) {
        if (!Object.prototype.hasOwnProperty.call(neu, k) || k === 'tail_since' || k === 'tail_rows') continue;
        var nv = neu[k], ov = old[k];
        if (Array.isArray(nv) && nv.length === n && Array.isArray(ov) && ov.length === m) {
          ov.length = f;
          for (var r = 0; r < n; r++) ov.push(nv[r]);
        } else old[k] = nv;
      }
      old.rows = old.as_of_us.length;
      return old;
    }
    for (var i = 0; i < old.as_of_us.length; i++) if (Number(old.as_of_us[i]) < cut) keep.push(i);
    for (k in neu) {
      if (!Object.prototype.hasOwnProperty.call(neu, k)) continue;
      var v = neu[k], o = old[k];
      out[k] = (Array.isArray(v) && v.length === n && Array.isArray(o) && o.length === old.as_of_us.length) ? keep.map(function (j) { return o[j]; }).concat(v) : v;
    }
    out.rows = out.as_of_us.length; delete out.tail_since; delete out.tail_rows;
    return out;
  }
  function d0bSig(ids) {                         /* rows, last time and last value of each pinned series and price role */
    var out = [];
    function one(x) { var a = x && x.as_of_us, v = x && x.v; out.push(a ? a.length + ':' + a[a.length - 1] + ':' + (v ? v[v.length - 1] : '') : '-'); }
    (ids || []).forEach(function (id) { one(SER[id]); });
    ((p.price || {}).series || []).forEach(one);
    return out.join('|');
  }
  function d0bMergePrice(oldP, neuP, since) {
    var byId = {};
    ((oldP || {}).series || []).forEach(function (x) { if (x && x.id) byId[x.id] = x; });
    var out = {}, k;
    for (k in neuP) if (Object.prototype.hasOwnProperty.call(neuP, k)) out[k] = neuP[k];
    out.series = (neuP.series || []).map(function (x) { return x && x.id ? d0bMergeTail(byId[x.id], x, since) : x; });
    return out;
  }
  function d0bLiveTick() {
    if (D0B_LIVE) clearTimeout(D0B_LIVE);
    var me = p;
    D0B_LIVE = setTimeout(function () {
      if (me !== p || !p.live || location.pathname.indexOf('/live/') !== 0) return;
      if (document.hidden) { d0bLiveTick(); return; }      /* V2.48: nothing asked while the tab is hidden */
      var ids = PINS.map(function (x) { return x.id; });
      if (S.look && ids.indexOf(S.look) < 0) ids.push(S.look);
      var since = d0bSince(ids), extra = { part: 'series', m: ids.join(',') };
      if (since) extra.since = since;
      U2C.refetch({}, { lane: 'live', extra: extra,
        onpayload: function (np) {
          if (me !== p) return;
          if (np && np.mode === 'L0B_SERIES' && np.live) {
            if (np.day !== p.day) { location.reload(); return; }   /* V2.48: a new UTC day reloads the page once (memory back to the start) */
            var k0 = d0bLiveMin();
            p.live = np.live;
            var sig0 = d0bSig(ids);                 /* V2.54: the chart is drawn again only when a row came or changed */
            if (np.price) p.price = np.since ? d0bMergePrice(p.price, np.price, np.since) : np.price;
            if (np.strip) p.strip = np.strip;     /* LIVE4, 12 Oct 2026: the live strip and fires, read again each minute */
            if (np.fires) p.fires = np.fires;
            if (np.since) (np.series || []).forEach(function (x) { if (x && x.id) SER[x.id] = d0bMergeTail(SER[x.id], x, np.since); });
            else { absorb(np.series); D0B_FULL_AT = Date.now(); }
            d0bLiveFollow(k0, d0bLiveMin());
            if (LIVESTAT) d0bLiveStat(LIVESTAT, p);
            if (!np.since || d0bSig(ids) !== sig0 || d0bLiveMin() !== k0) drawChart();
          }
          d0bLiveTick();
        },
        onerror: function (card) { if (msg) { msg.textContent = ''; msg.append(U2C.wordChip(card)); } d0bLiveTick(); } });
    }, ((p.live && p.live.every_s) || 60) * 1000);
  }
  /* THE PRICE EVERY 3 s (UI 22 Oct 2026): between
     the live layer's saves (once a minute) the open minute's close, high and low follow the recorder's last trade of the coin
     (/api/livelayerfast/, read every 3 s); the point is the open minute's, flagged OPEN_MINUTE, and the next save replaces it with the
     live layer's own. Only on /live/, only while the tab is visible. */
  var D0B_PX_LAST = null, D0B_PX_AT = 0, D0B_PX_MS = 15000;
  function d0bPriceTick() {
    if (D0B_FAST) clearTimeout(D0B_FAST);
    var me = p;
    D0B_FAST = setTimeout(function () {
      if (me !== p || !p.live || location.pathname.indexOf('/live/') !== 0) return;
      if (document.hidden) { d0bPriceTick(); return; }
      fetch('/api/livelayerfast/').then(function (r) { return r.json(); }).then(function (f) {
        if (me !== p) return;
        var x = ((f || {}).price || {})[p.coin];
        if (x && x[0] != null) {
          var pr = p.price || {}, roles = pr.roles || {}, byId = {};
          (pr.series || []).forEach(function (s) { byId[s.id] = s; });
          var d0 = d0bDay0(p.day), tu = Number(x[1]) * 1000, m = Math.ceil((tu - d0) / 6e7), te = String(d0 + m * 6e7), px = Number(x[0]);
          if (m > 0 && m <= DAY_MIN) {
            [['close', roles.close], ['high', roles.high], ['low', roles.low]].forEach(function (rr) {
              var s = byId[rr[1]]; if (!s || !s.v) return;
              var n = s.as_of_us.length, lastT = n ? Number(s.as_of_us[n - 1]) : 0;
              if (Number(te) < lastT) return;
              if (Number(te) === lastT) {
                var old = Number(s.v[n - 1]);
                s.v[n - 1] = String(rr[0] === 'high' ? Math.max(old, px) : rr[0] === 'low' ? Math.min(old, px) : px);
                s.flags[n - 1] = 'OPEN_MINUTE';
              } else {
                s.v.push(String(px)); s.as_of_us.push(te); s.known_at_us.push(''); s.stale.push('0'); s.empty_reason.push(''); s.flags.push('OPEN_MINUTE');
              }
            });
            var k0 = d0bLiveMin();
            var newMin = (k0 == null || m - 1 > k0);
            if (newMin) { p.live.minute = m - 1; d0bLiveFollow(k0, m - 1); }
            /* V2.48: the chart is drawn again on a new minute, else at most every 15 s and only when the price moved (before: every 3 s) */
            if (newMin || (px !== D0B_PX_LAST && Date.now() - D0B_PX_AT >= D0B_PX_MS)) { D0B_PX_LAST = px; D0B_PX_AT = Date.now(); drawChart(); }
          }
        }
      }).catch(function () { }).then(function () { if (me === p) d0bPriceTick(); });
    }, 3000);
  }
  function colsOf(P) { var w = PW[P] || {}; return (w.settings && !U2C.isWord(w.settings) && w.settings.cols) || []; }
  function wordsOf(it) { return (it.cells && it.cells.length) ? it.cells.filter(function (c) { return c !== ''; }).join(' · ') : (it.label || ''); }
  function d0bShare(pl) {                               /* round (b): the words every named line shares make the chart title, the others name each line */
    var re = /[^\s,:()]+/g;
    var cnt = pl.map(function (t) { var c = {}; (t.match(re) || []).forEach(function (w) { w = w.toLowerCase(); c[w] = (c[w] || 0) + 1; }); return c; });
    var tidy = function (q) { return q.replace(/\(\s*\)/g, '').replace(/\s+/g, ' ').replace(/\s+([,:)])/g, '$1').replace(/([,:(])\s*([,:)])/g, '$2').replace(/^[\s,:)]+|[\s,:(]+$/g, ''); };
    var part = function (t, keep) { var seen = {}; return tidy(t.replace(re, function (w) { var k = w.toLowerCase(); seen[k] = (seen[k] || 0) + 1;
      var isC = cnt.every(function (c) { return (c[k] || 0) >= seen[k]; }); return isC === keep ? w : ''; })); };
    var ti = part(pl[0], true);
    return { title: ti.charAt(0).toUpperCase() + ti.slice(1), owns: pl.map(function (t) { return part(t, false); }) };
  }
  function pairsOf(it) {
    if (it.nnamed && it.nmean) return it.nmean;          /* round (b): a named metric's hover is its plain sentence */
    var cols = colsOf(it.p);
    return (it.cells && cols.length) ? cols.map(function (c, k) { return c + ' ' + (it.cells[k] || ''); }).join(' · ') : (it.label || '');
  }
  function pnameOf(P) { return said((PW[P] || {}).name) || P; }
  function codeOf(id) { var it = NAMES[id]; return it ? (it.nnamed ? '' : it.p + ' · ') + (it.plain || it.name) : id; }
  /* ROUND 11 (6 Oct 2026; the owner's pick "Short titles, short numbers"): a metric's SHORT WORDS, the settings a trader reads
     first, found by the producer's own setting columns (colsOf): the side, the quantity, the kind, the measure, the form, the
     level, the venue, the value, then the window as 5 s, 1 min, 4 h; at most three, none longer than 24 characters. The scope,
     the window's end, the aggregate, the contracts, the stream, the decimals and the rest stay in the hover (pairsOf). A producer
     with no columns: its first two cells. A format of the stored settings, never a value. */
  var D0B_KEYCOLS = ['side', 'quantity', 'kind', 'measure', 'form', 'level', 'venue', 'value', 'window_s', 'window_min', 'window',
                     'window_trades', 'distance_pct', 'swing_x'];
  function d0bSpan(v, inMin) {
    var n = Number(v);
    if (String(v).trim() === '' || !isFinite(n) || n <= 0) return String(v);
    var s = inMin ? n * 60 : n;
    return s % 3600 === 0 ? (s / 3600) + ' h' : s % 60 === 0 ? (s / 60) + ' min' : s + ' s';
  }
  function shortWords(it) {
    var cols = colsOf(it.p), cells = it.cells || [];
    if (!cols.length) return cells.filter(function (c) { return c !== ''; }).slice(0, 2).join(' · ');
    var out = [];
    /* NAUTILUS (6 Oct 2026): a waiting name (its producer not yet in the catalogue) reads its name and family first */
    (it.waiting ? ['name', 'family'].concat(D0B_KEYCOLS) : D0B_KEYCOLS).forEach(function (c) {
      var k = cols.indexOf(c), v = k < 0 || cells[k] == null ? '' : String(cells[k]);
      if (!v || v.length > 24) return;
      if ((c === 'window_s' || c === 'window_min') && !(Number(v) > 0)) return;          // a window of 0: the value in force
      if (c === 'window_s') v = d0bSpan(v, false);
      else if (c === 'window_min') v = d0bSpan(v, true);
      else if (c === 'window_trades') v = v + ' trades';
      else if (c === 'distance_pct') v = v + ' %';
      else if (c === 'swing_x') v = 'swing ' + v;
      out.push(v);
    });
    return out.slice(0, 3).join(' · ');
  }
  /* ROUND 16 (6 Oct 2026): each
     metric's PLAIN NAME, its own settings' words (shortWords; with none, its first two short cells), told apart from its
     producer's other names on this coin: when two read the same, their unit when the units differ; then the cells that differ,
     at most two, read in the order of the short words' columns (never old names, notes or steps); the code only when nothing
     else tells them apart. A version (an _off name) reads as its metric's plain name and its kind. The code (S01) stays in every
     hover, the About's head and the search. A format of the stored settings, never a value. */
  var D0B_PLAIN_SKIP = ['old_names', 'note', 'step_s', 'rule_sha16', 'inputs', 'sources', 'formula', 'what_it_answers'];
  function d0bPlainNames(list) {
    var byP = {}, vers = [];
    list.forEach(function (it) {
      if (it.nnamed) return;                              /* named by the registers on the server (UI_NAMES, UI_WORDS): kept as it is */
      if (it.sw) { vers.push(it); return; }
      var k = it.p + (it.market ? '@M' : '');
      (byP[k] = byP[k] || []).push(it);
    });
    function groups(L) { var g = {}; L.forEach(function (it) { (g[it.plain] = g[it.plain] || []).push(it); }); return g; }
    function shortCell(v) { v = String(v == null ? '' : v); return v.length > 24 ? '' : v; }
    Object.keys(byP).forEach(function (k) {
      var L = byP[k], cols = colsOf(L[0].p), order = [], G;
      D0B_KEYCOLS.concat(cols).forEach(function (c) {
        var i = cols.indexOf(c);
        if (i >= 0 && order.indexOf(i) < 0 && D0B_PLAIN_SKIP.indexOf(c) < 0) order.push(i);
      });
      L.forEach(function (it) {
        var w = shortWords(it);
        if (!w) w = order.map(function (i) { return shortCell((it.cells || [])[i]); }).filter(function (x) { return x !== ''; }).slice(0, 2).join(' · ');
        it.plain = w;
      });
      G = groups(L);
      Object.keys(G).forEach(function (w) {               // the unit, when it tells them apart
        var g = G[w], us = {};
        if (g.length < 2) return;
        g.forEach(function (it) { us[it.unit || ''] = 1; });
        if (Object.keys(us).length > 1) g.forEach(function (it) { if (it.unit) it.plain = (w ? w + ' ' : '') + '(' + it.unit + ')'; });
      });
      G = groups(L);
      Object.keys(G).forEach(function (w) {               // then the cells that differ among them, at most two
        var g = G[w], dif = [];
        if (g.length < 2) return;
        order.forEach(function (i) {
          if (dif.length >= 3) return;
          var v0 = shortCell((g[0].cells || [])[i]);
          if (g.some(function (it) { return shortCell((it.cells || [])[i]) !== v0; })) dif.push(i);
        });
        g.forEach(function (it) {
          var add = dif.map(function (i) { return shortCell((it.cells || [])[i]); }).filter(function (x) { return x !== ''; }).join(' · ');
          if (add) it.plain = (w ? w + ' · ' : '') + add;
        });
      });
      G = groups(L);
      Object.keys(G).forEach(function (w) {               // the name's part after its setting (long, coverage); the code last
        var g = G[w], seen = {}, ok = true;
        if (g.length < 2 && w) return;
        g.forEach(function (it) {
          var sfx = String(it.name).replace(/^S\d+[.:|]?/, '');
          it.plain = sfx === '' && w ? w : (w ? w + ' · ' : '') + (sfx && sfx !== it.name ? sfx.toLowerCase() : it.name);
          if (seen[it.plain]) ok = false;
          seen[it.plain] = 1;
        });
        if (!ok) g.forEach(function (it) { it.plain = (w ? w + ' · ' : '') + it.name; });
      });
    });
    vers.forEach(function (it) {
      var base = NAMES[it.p + ':' + d0bBaseOf(it.name) + (it.market ? '@MARKET' : '')];
      it.plain = (base && base.plain ? base.plain : d0bBaseOf(it.name)) + ' · ' + ((it.vk || [])[1] || 'another version');
    });
  }
  /* a producer's name in capitals prints in sentence case, its parentheses kept (SIGNED TAKER FLOW (CVD): Signed taker flow
     (CVD)); a code or a name in its own case prints as it is */
  function plainName(P) {
    var n = String(pnameOf(P));
    if (n === P || n !== n.toUpperCase()) return n;
    var w = n.toLowerCase().replace(/\(([^)]*)\)/g, function (m0, x) { return '(' + x.toUpperCase() + ')'; });
    return w.charAt(0).toUpperCase() + w.slice(1);
  }
  function inkOf(c) { return U2C.seriesInk(c); }

  /* ── THE SETS: the opening picks (RIDER 2, read-only) and the owner's own, kept in this browser ── */
  function loadSets() {
    var st = U2C.prefRead(D0B_SETKEY, null);
    if (!st || !st.by || !st.order) st = { order: [], by: {} };
    st.order = st.order.filter(function (n) { return n !== D0B_OPEN && st.by[n]; });
    return st;
  }
  function saveSets() { U2C.prefSave(D0B_SETKEY, SETS); }
  function asPins(ids) { return (ids || []).map(function (id, k) { return { id: id, c: k }; }); }
  function freeInk() {
    var used = PINS.map(function (x) { return x.c; }), c = 0;
    while (used.indexOf(c) >= 0) c++;
    return c;
  }
  function newName() {
    if (!SETS.by['My view']) return 'My view';
    var n = SETS.order.length + 1, name = 'Set ' + n;
    while (SETS.by[name]) { n++; name = 'Set ' + n; }
    return name;
  }
  function keepPins() {
    /* an edit made while the opening picks (or an address with no set) show is kept as a NEW set of the owner's ('My view' the
       first time), so the opening picks stay as RIDER 2 wrote them and no set of his is written over */
    if (!ACTIVE || ACTIVE === D0B_OPEN) {
      ACTIVE = newName();
      SETS.order.push(ACTIVE);
      S.missing = [];
    }
    /* a pin of this set that the coin or day on screen does not have stays in the set, unseen, never dropped */
    var old = SETS.by[ACTIVE] || [], away = [];
    (S.missing || []).forEach(function (id) {
      if (pinned(id)) return;
      var o2 = old.filter(function (x) { return x.id === id; })[0];
      away.push({ id: id, c: o2 ? o2.c : 0 });
    });
    SETS.by[ACTIVE] = PINS.map(function (x) { return x.j ? { id: x.id, c: x.c, j: x.j } : { id: x.id, c: x.c }; }).concat(away);
    saveSets();
    U2C.addrSave('set', ACTIVE);
    U2C.addrSave('m', PINS.length ? PINS.map(function (x) { return x.id; }).join(',') : '-');
    U2C.addrSave('j', d0bJoinsOut(PINS));                      // round 17: the joins on the address
  }

  function setup() {
    SER = {}; NAMES = {}; PW = p.pwords || {}; D0B_FULL_AT = Date.now();   /* V2.48: a whole page is a full ask */
    absorb(p.series); absorb((p.price || {}).series);
    (p.names || []).forEach(function (it) { NAMES[it.id] = it; });
    d0bPlainNames(p.names || []);                      // round 16: the plain names
    SETS = loadSets();
    S.missing = [];
    var want = U2C.addrRead('set', '');
    ACTIVE = (want && SETS.by[want]) ? want : (p.pick_from && String(p.pick_from).indexOf('RIDER 2') === 0 ? D0B_OPEN : null);
    var saved = ACTIVE && ACTIVE !== D0B_OPEN ? SETS.by[ACTIVE] : null;
    PINS = (p.selected || []).map(function (id, k) {
      var hit = (saved || []).filter(function (x) { return x.id === id; })[0];
      return { id: id, c: hit ? hit.c : k, j: hit && hit.j ? hit.j : null };
    });
    d0bJoinsIn(PINS, U2C.addrRead('j', ''));                   // round 17: the address's joins, when it has them
    S.open = U2C.prefRead('day_tree_open_v1', null) || { f: {}, p: {} };
  }

  function go(patch) {
    U2C.refetch(patch, {
      busy: chartCard,
      onpayload: function (np) { if (np && np.mode === 'L0B') { p = np; setup(); render(); d0bLiveExtras(); } },
      onerror: function (card) { if (msg) { msg.textContent = ''; msg.append(U2C.wordChip(card)); } }
    });
  }
  /* ONLY THE METRICS NOT YET HERE ARE ASKED FOR (part=series), in the canon's own lane, so a pin never reloads the page */
  function ensure(ids, then) {
    var need = ids.filter(function (id) { return id && !SER[id]; });
    if (!need.length) { then(); return; }
    U2C.refetch({}, {
      lane: 'series', extra: { part: 'series', m: need.join(',') }, busy: chartCard,
      onpayload: function (np) {
        absorb(np && np.series);
        need.forEach(function (id) {
          if (!SER[id]) SER[id] = { id: id, card: { word: 'ABSENT', why: 'the server sent no series for ' + id, read_from: '' } };
        });
        then();
      },
      onerror: function (card) { if (msg) { msg.textContent = ''; msg.append(U2C.wordChip(card)); } }
    });
  }
  function pinned(id) { return PINS.some(function (x) { return x.id === id; }); }
  function togglePin(id) {
    if (pinned(id)) {
      PINS = PINS.filter(function (x) { return x.id !== id; });
      keepPins(); refresh();
      return;
    }
    PINS.push({ id: id, c: freeInk() });
    if (S.look === id) S.look = null;
    S.focus = id;
    keepPins();
    ensure([id], refresh);
  }
  function look(id) {
    S.focus = id;
    if (pinned(id)) { S.look = null; refresh(); return; }
    S.look = (S.look === id) ? null : id;
    ensure(S.look ? [S.look] : [], refresh);
  }
  function movePin(id, dir) {
    var k = -1;
    PINS.forEach(function (x, i) { if (x.id === id) k = i; });
    var j = k + dir;
    if (k < 0 || j < 0 || j >= PINS.length) return;
    var t = PINS[k]; PINS[k] = PINS[j]; PINS[j] = t;
    keepPins(); refresh();
  }
  /* ROUND 15 (6 Oct 2026): a chart dropped before another moves its pins as
     one block before that chart's (null: to the end); the order is the pins' order, kept in the address and the sets as the
     up arrow keeps it; the lines on the price keep their places among the others */
  /* THE OWNER 7 Oct 2026 16:10: the remove button under a chart's grip takes every line of that chart off in one click */
  function removeGroup(key) {
    var g = null;
    G0LAST.forEach(function (x) { if (x.key === key) g = x; });
    if (!g) return;
    var ids = {};
    (g.members || []).forEach(function (mb) { ids[mb.id] = 1; });
    if (S.look && ids[S.look]) S.look = null;
    PINS = PINS.filter(function (x) { return !ids[x.id]; });
    keepPins(); refresh();
  }
  function reorderGroups(key, before) {
    var gs = G0LAST.slice(), from = -1, at;
    gs.forEach(function (g, i) { if (g.key === key) from = i; });
    if (from < 0) return;
    var g = gs.splice(from, 1)[0];
    at = gs.length;
    gs.forEach(function (x, i) { if (x.key === before) at = i; });
    gs.splice(at, 0, g);
    var order = [], seen = {}, byId = {};
    PINS.forEach(function (x) { byId[x.id] = x; });
    gs.forEach(function (x) { (x.members || []).forEach(function (m) { if (byId[m.id] && !seen[m.id]) { seen[m.id] = 1; order.push(m.id); } }); });
    PINS = order.map(function (id) { return byId[id]; }).concat(PINS.filter(function (x) { return !seen[x.id]; }));
    keepPins(); refresh();
  }
  /* ROUND 17 (6 Oct 2026; the owner's pick "By hand, same unit"): CHARTS JOINED BY HAND. A chart dropped onto another joins it:
     every pin of both carries one join (j), and joined pins share one chart whatever their producer. One unit only, and lines or
     steps only (a tag strip or a path keeps its own chart): else a note says why and nothing joins. The joined chart stands where
     the target stood. The joins are kept in the set and on the address (j=: each joined chart's ids, joined by ~). */
  function joinGroups(key, target) {
    var gA = null, gB = null;
    G0LAST.forEach(function (g) { if (g.key === key) gA = g; if (g.key === target) gB = g; });
    if (!gA || !gB || gA === gB) return;
    var ms = gA.members.concat(gB.members), uA = gA.members[0].it.unit || '', uB = gB.members[0].it.unit || '';
    if (uA !== uB) {
      S.joinNote = '△ not joined: one chart is in ' + (uA || 'no unit') + ', the other in ' + (uB || 'no unit') + '; a chart holds one unit';
      refresh(); return;
    }
    if (ms.some(function (m) { return m.s.draw !== 'line' && m.s.draw !== 'steps'; })) {
      S.joinNote = '△ not joined: a tag strip or a path keeps its own chart'; refresh(); return;
    }
    if (ms.some(function (m) { return !pinned(m.id); })) { S.joinNote = '△ not joined: pin the metric you are looking at first'; refresh(); return; }
    var jid = null, used = {};
    PINS.forEach(function (x) { if (x.j) used[x.j] = 1; });
    ms.forEach(function (m) { var q = PINS.filter(function (x) { return x.id === m.id; })[0]; if (q && q.j && !jid) jid = q.j; });
    if (!jid) { var n = 1; while (used['j' + n]) n++; jid = 'j' + n; }
    var aIds = gA.members.map(function (m) { return m.id; }), bIds = gB.members.map(function (m) { return m.id; });
    PINS.forEach(function (x) { if (aIds.indexOf(x.id) >= 0 || bIds.indexOf(x.id) >= 0) x.j = jid; });
    var moving = PINS.filter(function (x) { return aIds.indexOf(x.id) >= 0; }), rest = PINS.filter(function (x) { return aIds.indexOf(x.id) < 0; }), at = -1;
    rest.forEach(function (x, i) { if (bIds.indexOf(x.id) >= 0) at = i; });
    PINS = rest.slice(0, at + 1).concat(moving, rest.slice(at + 1));
    keepPins(); refresh();
  }
  function unjoin(id) {
    var q = PINS.filter(function (x) { return x.id === id; })[0];
    if (!q || !q.j) return;
    var jid = q.j;
    q.j = null;
    var left = PINS.filter(function (x) { return x.j === jid; });
    if (left.length === 1) left[0].j = null;
    keepPins(); refresh();
  }
  function d0bJoinsOut(pins) {
    var by = {}, order = [];
    pins.forEach(function (x) { if (!x.j) return; if (!by[x.j]) { by[x.j] = []; order.push(x.j); } by[x.j].push(x.id); });
    var out = order.filter(function (j) { return by[j].length > 1; }).map(function (j) { return by[j].join('~'); });
    return out.length ? out.join(',') : null;
  }
  function d0bJoinsIn(pins, txt) {
    if (!txt) return;
    pins.forEach(function (x) { x.j = null; });
    String(txt).split(',').forEach(function (grp, n) {
      var ids = grp.split('~');
      if (ids.length < 2) return;
      pins.forEach(function (x) { if (ids.indexOf(x.id) >= 0) x.j = 'j' + (n + 1); });
    });
  }
  function useSet(name) {
    ACTIVE = name;
    var src = name === D0B_OPEN ? asPins(p.defaults || []) : (SETS.by[name] || []).map(function (x) { return { id: x.id, c: x.c, j: x.j || null }; });
    PINS = src.filter(function (x) { return !!NAMES[x.id]; });
    S.missing = src.filter(function (x) { return !NAMES[x.id]; }).map(function (x) { return x.id; });
    U2C.addrSave('set', name === D0B_OPEN ? null : name);
    U2C.addrSave('m', name === D0B_OPEN ? null : (PINS.length ? PINS.map(function (x) { return x.id; }).join(',') : '-'));
    ensure(PINS.map(function (x) { return x.id; }), refresh);
  }
  function refresh() {
    var ids = PINS.map(function (x) { return x.id; }), inks = {};
    PINS.forEach(function (x) { inks[x.id] = inkOf(x.c); });
    if (TREE) TREE.set({ chosen: ids, inks: inks, looking: S.look });
    if (SEARCH) SEARCH.set({ chosen: ids, looking: S.look });
    drawSets(); drawLook(); drawChart(); drawAbout();
  }

  /* THE COIN'S CLASS (round 2, 6 Oct 2026; board 15o, the owner: OP is listed apart as 'fired, off roster', never with the
     roster coins). The server places every coin of the coin view in one class (u2_read l0b_coin_classes: MARKET, the roster of
     record of the week, fired off roster, the streams of STREAM_HEALTH); this only reads that placement and its words. */
  function d0bCoinGroup(classes) {
    var K = (classes && !U2C.isWord(classes)) ? (vv(classes) || null) : null;
    return function (c) {
      if (!K) return null;
      var order = ['market', 'roster', 'off_roster', 'streams', 'unplaced'];
      for (var i = 0; i < order.length; i++) {
        var k = order[i];
        if ((K[k] || []).indexOf(c) < 0) continue;
        var w = (K.words || {})[k] || [k, ''];
        var lab = k === 'roster' ? w[0] + ' · ' + (K.roster || []).length + ' coins' : w[0];
        var src = k === 'streams' ? (K.streams_from || '') : (K.roster_from || '');
        return { key: k, label: lab, why: w[1] + (src ? '\n' + src : ''), apart: k === 'off_roster' || k === 'streams' || k === 'unplaced',
                 glyph: k === 'off_roster' ? '⚑' : (k === 'streams' ? '≋' : '?') };
      }
      return null;
    };
  }

  function render() {
    m.textContent = '';
    if (!p.live) m.append(el('h1', null, 'Day'));       /* V2.61: Live has no heading and no sub line */
    if (!p.live) m.append(el('div', 'sub', p.sub_line || ('the layer 0B build only (V1.50 RIDER 3): the price is C13, the metrics are the build\'s, every ' +
                             'value as stored, with its file and sha16. Old runs off until the build carries the fires.')));
    var c1 = el('div', 'card'); m.append(c1);
    var r1 = el('div', 'bar'), g1 = el('span', 'grp');
    var dl = U2C.isWord(p.days) ? [] : (vv(p.days) || []);
    if (p.live) d0bLiveRun(g1);                  // round L3: which live run (the live day, a test run, a replay)
    U2C.dayStepper(g1, { days: dl.map(function (d) { return d.day; }), day: p.day, onpick: function (d) { go({ day: d }); } });
    /* ROUND 9 (6 Oct 2026): the days still building sit in the day list, greyed, each saying why on
       its hover (they were a line of their own under the header) */
    var bdl = U2C.isWord(p.days_building) ? [] : (vv(p.days_building) || []);
    /* THE OWNER 8 Oct 2026 06:49: a calendar to pick the day, with a year list and a month list. Built from the day lists the payload gives; nothing is computed about the data. */
    var d0bCal = function (host, o) {
      var MN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
      var days = o.days || [], bld = o.building || [], sealed = {}, build = {}, all = [];
      days.forEach(function (d) { sealed[d.day] = d; all.push(d.day); });
      bld.forEach(function (d) { build[d.day] = d; all.push(d.day); });
      var cur = String(o.day || ''), here = /^\d{8}$/.test(cur) ? cur : '';
      all.sort();
      var y0 = +(all[0] || cur || '20260101').slice(0, 4), y1 = +(all[all.length - 1] || cur || '20261231').slice(0, 4);
      var vy = +(here.slice(0, 4) || y1), vm = +(here.slice(4, 6) || 12) - 1;
      function nice(k) { var t = new Date(Date.UTC(+k.slice(0, 4), +k.slice(4, 6) - 1, +k.slice(6, 8)));
        return ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][t.getUTCDay()] + ' ' + (+k.slice(6, 8)) + ' ' + MN[+k.slice(4, 6) - 1].slice(0, 3) + ' ' + k.slice(0, 4); }
      var wrap = document.createElement('span'); wrap.className = 'd0b-cal';
      var btn = document.createElement('button'); btn.type = 'button'; btn.className = 'chip d0b-calb';
      btn.textContent = (here ? nice(here) : 'pick a day') + ' ▾'; btn.title = o.why || '';
      var pop = document.createElement('div'); pop.className = 'd0b-calp'; pop.style.display = 'none';
      wrap.appendChild(btn); wrap.appendChild(pop); host.appendChild(wrap);
      var open = false;
      function mk(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
      function shut() { open = false; pop.style.display = 'none'; document.removeEventListener('mousedown', away, true); document.removeEventListener('keydown', esc, true); }
      function away(e) { if (!wrap.contains(e.target)) shut(); }
      function esc(e) { if (e.key === 'Escape') shut(); }
      function move(n) { var t = vy * 12 + vm + n; if (t < y0 * 12 || t > y1 * 12 + 11) return; vy = Math.floor(t / 12); vm = t % 12; draw(); }
      function draw() {
        pop.textContent = '';
        var hd = mk('div', 'd0b-calh');
        var pv = mk('button', 'd0b-calx', '‹'); pv.type = 'button'; pv.title = 'previous month'; pv.onclick = function () { move(-1); };
        var ms = mk('select', 'd0b-cals'); MN.forEach(function (m, i) { var op = mk('option', null, m); op.value = i; if (i === vm) op.selected = true; ms.appendChild(op); });
        ms.onchange = function () { vm = +ms.value; draw(); };
        var ys = mk('select', 'd0b-cals'); for (var y = y1; y >= y0; y--) { var oy = mk('option', null, String(y)); oy.value = y; if (y === vy) oy.selected = true; ys.appendChild(oy); }
        ys.onchange = function () { vy = +ys.value; draw(); };
        var nx = mk('button', 'd0b-calx', '›'); nx.type = 'button'; nx.title = 'next month'; nx.onclick = function () { move(1); };
        hd.appendChild(pv); hd.appendChild(ms); hd.appendChild(ys); hd.appendChild(nx); pop.appendChild(hd);
        var g = mk('div', 'd0b-calg');
        ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].forEach(function (d) { g.appendChild(mk('span', 'd0b-calw', d)); });
        var lead = (new Date(Date.UTC(vy, vm, 1)).getUTCDay() + 6) % 7, dim = new Date(Date.UTC(vy, vm + 1, 0)).getUTCDate();
        for (var i = 0; i < lead; i++) g.appendChild(mk('span'));
        for (var d = 1; d <= dim; d++) {
          var k = String(vy) + ('0' + (vm + 1)).slice(-2) + ('0' + d).slice(-2), s = sealed[k], b = build[k];
          var c = mk('button', 'd0b-cald' + (s ? ' ok' : b ? ' bld' : ' none') + (k === here ? ' sel' : ''), String(d)); c.type = 'button';
          if (s) { c.title = s.home === 'lab_days' ? (k + ' · lab_days ' + (s.folder || '')) : ('final folder ' + (s.folder || '?') + ' (the newest sealed of ' + (s.versions || []).join(', ') + ') · ' + (s.manifest || 'no MANIFEST'));
            (function (kk) { c.onclick = function () { shut(); o.onpick(kk); }; })(k); }
          else { c.disabled = true; c.title = b ? (k + ' · building, not sealed, not drawn: ' + (b.why || '')) : (k + ' · no data'); }
          g.appendChild(c);
        }
        pop.appendChild(g);
        var ft = mk('div', 'd0b-calf'), last = days.length ? days.map(function (d) { return d.day; }).sort().pop() : '';
        var lb = mk('button', 'd0b-calx', 'latest day'); lb.type = 'button'; lb.disabled = !last;
        lb.onclick = function () { shut(); o.onpick(last); };
        ft.appendChild(lb); if (bld.length) ft.appendChild(mk('span', 'd0b-calnote', 'dotted: building, not sealed')); pop.appendChild(ft);
      }
      btn.onclick = function () { if (open) { shut(); return; } open = true; if (here) { vy = +here.slice(0, 4); vm = +here.slice(4, 6) - 1; } draw(); pop.style.display = 'block';
        document.addEventListener('mousedown', away, true); document.addEventListener('keydown', esc, true); };
    };
    d0bCal(g1, { day: p.day, days: dl, building: bdl, why: ((p.days || {}).read_from || '') + (bdl.length ? '\nnot sealed, not drawn: ' + ((p.days_building || {}).read_from || '') : ''),
      onpick: function (d) { go({ day: d }); } });
    var cl = U2C.isWord(p.coins) ? [] : (vv(p.coins) || []);
    var CG = d0bCoinGroup((p.coins || {}).classes);
    U2C.dropdown(g1, { label: 'coin', value: p.coin,
      why: ((p.coins || {}).read_from || '') + '\n' + (((p.coins || {}).classes || {}).read_from || ''),
      items: cl.map(function (c) { var g = CG(c); return g ? { value: c, label: c, group: g.label, groupWhy: g.why, title: g.label } : { value: c, label: c }; }),
      onchange: function (c) { go({ coin: c }); } });
    var pgc = CG(p.coin);
    if (pgc && pgc.apart) {
      var ctag = el('span', 'stat'); ctag.append(el('b', null, pgc.glyph + ' ' + pgc.label)); ctag.title = pgc.why; g1.append(ctag);
    }
    r1.append(g1, el('span', 'divr'));
    var LG = p.ledger || {};
    if (LG.state) {
      var st = el('span', 'stat');
      var vd = vv(LG.verdicts) || {};
      var SL = LG.seal || {}, SP = U2C.isWord(SL) ? null : (SL.parts || {});
      st.append(el('b', null, SP && SP.sealed ? 'SEALED' : 'SEAL NOT READ'), ' · folder ', el('b', null, vv(LG.folder) || '?'),
                ' · producers ', cell(LG.n_in), ' of ' + (vv(LG.producers_of_day) || vv(LG.roster) || []).length + ' · ' +
                Object.keys(vd).map(function (k) { return k + ' ' + vd[k]; }).join(' · '));
      st.title = 'the final folder: ' + ((LG.folder || {}).read_from || '') + '\n' +
        (SP && SP.sealed ? 'sealed ' + SP.sealed + ' · ' + SP.files + ' files · ' + SP.bytes + ' bytes · editions ' +
          SP.editions_sha16 + ' · plan ' + SP.plan_sha16 + ' · command ' + SP.command_sha16 + '\n' + vv(SL.banner) + '\n' +
          (SL.read_from || '') : 'the seal: ' + (SL.show || SL.word || '') + ' ' + (SL.why || '')) + '\n' +
        ((LG.n_in || {}).fold || '') + '\n' + ((LG.verdicts || {}).fold || '') + '\nfrom ' + (LG.from || '');
      if (LG.source === 'lab_days') {     /* 6.2 (UI, 21 Oct 2026): lab_days has parts, not a SEAL: each part's index.json is written last */
        st.textContent = '';
        st.append(el('b', null, 'PARTS ' + (LG.parts || []).length), ' · folder ', el('b', null, vv(LG.folder) || '?'),
                  ' · coins ' + (vv(LG.roster) || []).length);
        if (d0bDropRows(p.dropped).length) st.append(' · ' + d0bDropRows(p.dropped).map(function (r) {   /* DROP V1 */
          return r.producer + ' dropped from ' + r.from_text; }).join(' · '));
        st.title = 'lab_days ' + (LG.from || '') + '\n' + (LG.parts || []).map(function (x) {
          return x.part + ' · ' + x.kind + ' · ' + x.codes + ' codes · ' + x.coins + ' coins · built ' + x.built_utc + ' · ' + x.sha16; }).join('\n') +
          '\n' + ((LG.seal || {}).why || '') + (d0bDropRows(p.dropped).length ? '\n' + d0bDropLine(p.dropped) + '\nfrom ' + p.dropped.read_from : '');
      }
      if (!p.live) r1.append(st);                       /* V2.61: not on Live */
      if (p.live) { LIVESTAT = st; d0bLiveStat(st, p); }
      /* ROUND 9 (6 Oct 2026): nothing when every
         HEALTH state of the coin is OK; else one list in the amber, '<n> of <N> metrics not OK', the metrics under their
         state, and picking one pins it (or brings it up when pinned). A stream id or a fired coin off the roster has no HEALTH
         (its view holds none): nothing. A day without HEALTH still says so: a missing check is not an all clear. The words:
         CARD_HEALTH_V5.md line 113; the reading: its line 132 (UI_DATA_INTERFACE_V2.md section 6.2). */
      var HD = p.health_day, hcls = pgc ? pgc.key : '';
      if (HD && !p.live && hcls !== 'streams' && hcls !== 'off_roster') {   /* V2.61: no HEALTH line on Live */
        if (U2C.isWord(HD)) {
          var hs = el('span', 'stat'); hs.append('HEALTH ' + p.coin + ': ' + (HD.show || HD.word));
          hs.title = (HD.why || '') + '\n' + (HD.read_from || ''); r1.append(hs);
        } else {
          var hv = vv(HD) || {}, hst = hv.states || {}, hbad = hv.not_ok || [], hn = 0, hby = {};
          Object.keys(hst).forEach(function (k) { hn += hst[k]; });
          hbad.forEach(function (b) { hby[b[1]] = (hby[b[1]] || 0) + 1; });
          if (hbad.length) {
            var hitems = [{ value: '', label: hbad.length + ' of ' + hn + ' metrics not OK' }];
            hbad.forEach(function (b) {
              var hk = String(b[0]), hp = hk.split('.')[0], id = hk.replace('.', ':'), it = NAMES[id];
              var pn = pnameOf(hp), cl = it ? (it.cells || []).slice(0, 2).join(' ') : '';
              hitems.push({ value: it ? id : '#' + hk, disabled: !it, group: b[1] + ' · ' + hby[b[1]],
                            label: hp + ' · ' + (it ? (it.plain || it.name) : hk.split('.').slice(1).join('.')) + (pn !== hp ? ' · ' + String(pn).toLowerCase() : '') +
                                   (b[2] ? ' · ' + b[2] : ''),
                            title: (it ? '' : 'not in this coin view: ') + hk + ' ' + b[1] + (b[2] ? ' (' + b[2] + ')' : '') });
            });
            var hsel = U2C.dropdown(r1, { label: 'HEALTH', value: '', items: hitems,
              why: 'OK: like a normal day of that metric · STALE: more minute ends without a fresh value than any normal day ' +
                   'measured for it · STOPPED: no value all day, or 0 all day where the coin\'s own 14 days are mostly non-zero ' +
                   '(CARD_HEALTH_V5.md line 113)\nread it: ' + (hv.read || '') + '\nthe day: ' +
                   Object.keys(hst).map(function (k) { return hst[k] + ' ' + k; }).join(' · ') + '\n' + (HD.fold || '') +
                   '\nfrom ' + (HD.read_from || '') + '\npick one to pin it',
              onchange: function (id) {
                if (hsel) hsel.value = '';
                if (!id || id.charAt(0) === '#') return;
                if (pinned(id)) { S.focus = id; refresh(); } else togglePin(id);
              } });
            hsel.parentNode.classList.add('d0b-warn');
          }
        }
      }
      /* THE DAY'S FIRES (round 7): how many and on which coins, and the list by coin; picking one opens its coin with the fire */
      var FL = p.live ? null : p.fires;                /* V2.61: no FIRES line on Live; the fire marks stay on the price */
      if (FL) {
        var fs = el('span', 'stat');
        if (U2C.isWord(FL)) {
          fs.append('FIRES: ' + (FL.show || FL.word)); fs.title = (FL.why || '') + '\n' + (FL.read_from || ''); r1.append(fs);
        } else {
          var fl = vv(FL) || [], byc = {}, fcs = [];
          fl.forEach(function (f) { if (!(f.coin in byc)) { byc[f.coin] = 0; fcs.push(f.coin); } byc[f.coin]++; });
          var mine = byc[p.coin] || 0;
          fs.append((mine ? '⚑ ' : '') + 'FIRES ' + fl.length + ' on ' + fcs.length + ' coins · ' + p.coin + ' ' + mine);
          fs.title = 'the engine\'s recorded CUSUM EXHAUSTION triggers of the day, one entry per fire id (UI_DATA_INTERFACE_V2.md ' +
                     'sections 7.1 and 7.2)\n' + fcs.map(function (c) { return c + ' ' + byc[c]; }).join(' · ') + '\n' +
                     (FL.fold || '') + '\nfrom ' + (FL.read_from || '') + ((FL.notes || []).length ? '\n' + FL.notes.join('\n') : '');
          r1.append(fs);
          if (FL.n_no_fid) {
            var nf = el('span', 'stat', 'NO_FID ' + FL.n_no_fid); nf.style.color = PAL.bleed;
            nf.title = 'rows of a fire file with no fid, neither a switched-off position nor a MARKET row (none expected; section 7.2):\n' + (FL.no_fid || []).join('\n');
            r1.append(nf);
          }
          fcs.sort(function (a, b) { return a === p.coin ? -1 : b === p.coin ? 1 : (a < b ? -1 : a > b ? 1 : 0); });
          var fitems = [{ value: '', label: 'the day\'s fires (' + fl.length + ')' }];
          fcs.forEach(function (c) {
            fl.forEach(function (f) {
              if (f.coin === c) fitems.push({ value: f.fid, label: f.label, group: c + ' (' + byc[c] + ')',
                                              title: 'fid ' + f.fid + ' · its moment: ' + f.t_from + ' · in ' + f.files.join(', ') });
            });
          });
          U2C.dropdown(r1, { label: 'fire', value: S.fire || '', items: fitems,
            why: 'pick a fire: its coin opens with the minute before the fire pinned and every producer\'s row of that fire under the chart',
            onchange: function (fid) {
              var f = fl.filter(function (x) { return x.fid === fid; })[0];
              if (!f) return;
              if (f.coin === p.coin) openFire(fid);
              else { S.fire = fid; FIRE = null; S.pin = null; go({ coin: f.coin, fire: fid }); }
            } });
        }
      }
      var lk = el('a', 'chip jump', 'the ledger ↗');
      lk.href = LG.href || '/l0b/';
      lk.title = 'the day\'s producers: their ledger lines, banners, verdicts and the read path (the ledger view, /l0b/)';
      if (LG.source === 'lab_days') { lk.textContent = 'the parts ↗'; lk.title = 'the day\'s parts: each part\'s index.json (part, kind, codes, coins, built, sha16), as JSON'; }
      if (p.live) { lk.textContent = '▦ table view: every coin ↗'; lk.title = 'every coin and every value of the live layer in one table, the price every 3 s (/livelayer/)'; }
      r1.append(lk);
    }
    var r1s = el('span', 'spring'); r1.append(r1s);
    r1.append(el('span', 'era', (vv(LG.eras) || []).map(function (e) { return e.era; }).join(' · ') || 'ERA ?'),
              el('span', 'era', 'PAPER F258'));
    c1.append(r1);
    /* ROUND 9: the days still building are in the day list (greyed, each saying why), no longer a line here */
    var CKs = ((p.coins || {}).classes && !U2C.isWord(p.coins.classes)) ? (vv(p.coins.classes) || {}) : {};
    if ((CKs.roster_absent || []).length) {
      var ra = el('div', 'd0b-note');
      ra.append('roster coins with no coin view on this day: ' + CKs.roster_absent.join(' · '));
      ra.title = CKs.roster_from || '';
      c1.append(ra);
    }
    if (p.card) { c1.append(sc.wordline(p.card)); return; }
    var r2 = el(p.live ? 'span' : 'div', p.live ? null : 'bar');   /* V2.62: on Live the price controls sit in the first line */
    if (p.live) { r2.style.display = 'contents'; r1.insertBefore(r2, r1s); } else { r2.style.marginTop = '10px'; c1.append(r2); }
    /* THE PRICE'S OWN CONTROLS, redrawn in place when one is pressed (the tree, the search and the sets keep their state) */
    function drawPriceBar() {
      r2.textContent = '';
      var candlesOn = p.live ? !!S.lcandles : !!(p.candles && !U2C.isWord(p.candles) && p.candles.bars);
      S.mid = false;                                     /* V2.59: close + range only */
      U2C.segmented(r2, [
        { label: 'off', on: !candlesOn, why: p.live ? 'the price as a line with the minute\'s range' : 'the venue candles are a second tape from another source, off by default',
          onclick: function () { if (p.live) { S.lcandles = false; U2C.addrSave('lc', null); drawPriceBar(); drawChart(); } else go({ candles: null }); } },
        { label: 'on', on: candlesOn, why: p.live ? 'one candle a minute from the live price: high, low and close of the minute as drawn, open = the previous minute\'s close' : 'the venue archive\'s 1m OHLC as a second tape behind C13',
          onclick: function () { if (p.live) { S.lcandles = true; U2C.addrSave('lc', 1); drawPriceBar(); drawChart(); } else go({ candles: 1 }); } }], { label: p.live ? 'candles' : 'venue candles' });
      if (candlesOn) U2C.grainControl(r2, { value: S.grain,   /* V2.61 */
        absent: candlesOn ? null : { word: 'NOT_YET', why: 'the grain folds the venue candles (open first, high max, low min, close ' +
          'last); they are off. The C13 line and every metric line stay one point per stored minute at every grain.' },
        onchange: function (g) { S.grain = g; drawChart(); } });
      D0B_FW = p.live ? '' : (U2C.addrRead('fw', D0B_FW) || '');   /* V2.59: Live has the 14 d fifths only, no choice */
      if (!p.live) U2C.dropdown(r2, { label: p.source === 'lab_days' ? 'band window' : 'fifths', value: D0B_FW,
        why: 'the window the fifth badges are read against (UI_DATA_INTERFACE_V2.md section 5): 14 days by default; the others are ' +
             'switched off, built beside to compare; on the July days only 7 and 14 fill (the others print NOT_FILLED)',
        items: D0B_FWS.map(function (w) { return { value: w[0], label: w[1] }; }),
        onchange: function (v) { D0B_FW = v; U2C.addrSave('fw', v || null); drawChart(); } });   // round 13: the lanes change too
      winHost = el('span', 'stat'); if (p.live) r2.append(winHost); else r2.append(el('span', 'spring'), winHost);
    }
    drawPriceBar();
    if (U2C.isWord(p.candles) && p.candles.word !== 'NOT_YET') { var cw = el('div', 'd0b-note'); cw.append('venue candles ', U2C.wordChip(p.candles)); c1.append(cw); }
    msg = el('div'); c1.append(msg);

    var cols = el('div', 'd0b-cols'); m.append(cols);
    var left = el('div', 'card d0b-left'); cols.append(left);
    treeHost = el('div'); left.append(treeHost);
    /* THE EXPLORER'S EDGE (canon resizeEdge). Dragged, or the arrow keys on it; the width is kept in this browser, and the
       chart beside it is drawn again to the room left. */
    /* it opens as wide as leaves the middle column its 600 px and the values column its 260 px beside it (the gaps 14 + 14 +
       14 px), between 280 px and 400 px; a drag may take it to 760 px while the middle column keeps 600 px (the values column
       then goes under the chart, the reader's choice) */
    EDGE = U2C.resizeEdge(cols, { key: D0B_TREEKEY, min: 260,
      dflt: function () { return Math.max(280, Math.min(D0B_TREE_W, (cols.clientWidth || 1200) - 902)); },
      max: function () { return Math.min(760, (cols.clientWidth || 1200) - 628); },
      label: 'drag to widen or narrow the explorer',
      onset: function (w) { cols.style.setProperty('--d0b-tree-w', w + 'px'); U2C.raf(drawChart); },
      onend: function () { U2C.raf(drawChart); } });
    var rest = el('div', 'd0b-rest'); cols.append(rest);
    var mid = el('div', 'd0b-mid'); rest.append(mid);
    var sCard = el('div', 'card'); mid.append(sCard);
    searchHost = el('div'); sCard.append(searchHost);
    setsHost = el('div'); setsHost.style.marginTop = '10px'; sCard.append(setsHost);
    chartCard = el('div', 'card'); mid.append(chartCard);
    lookHost = el('div'); chartCard.append(lookHost);
    chartHost = el('div'); chartCard.append(chartHost);
    noteHost = el('div'); chartCard.append(noteHost);
    pinHost = el('div'); chartCard.append(pinHost);
    fireHost = el('div'); fireHost.style.marginTop = '14px'; chartCard.append(fireHost);
    var right = el('div', 'card d0b-right'); rest.append(right);
    valHost = el('div'); right.append(valHost);
    aboutHost = el('div', 'd0b-about'); right.append(aboutHost);
    drawTree(); drawSearch(); drawSets(); drawLook(); drawChart(); drawAbout(); drawFire();
    if (D0B_RESIZE) window.removeEventListener('resize', D0B_RESIZE);
    D0B_RESIZE = function () { if (EDGE) EDGE.fit(); U2C.raf(drawChart); };
    window.addEventListener('resize', D0B_RESIZE);
    /* ROUND 14 (6 Oct 2026; the owner's pick "Keyboard keys"): / the search box; arrows the pinned minute (Shift: ten); [ ] the
       previous or next fire of this coin; Esc empties the search, else closes the minute. Never while typing in a box or a list,
       never with Ctrl, Cmd or Alt, never over a focused chart (its own arrows pan and zoom). */
    if (D0B_KEYS) document.removeEventListener('keydown', D0B_KEYS);
    D0B_KEYS = function (ev) {
      if (!m.isConnected || ev.ctrlKey || ev.metaKey || ev.altKey) return;
      var t = ev.target, tag = String((t && t.tagName) || '').toLowerCase();
      var q = (TREE && TREE.el) ? TREE.el.querySelector('.ptree-q') : null;
      if (ev.key === 'Escape' && q && t === q) {
        if (q.value) { q.value = ''; q.dispatchEvent(new Event('input')); }
        q.blur(); ev.preventDefault(); return;
      }
      if (tag === 'input' || tag === 'select' || tag === 'textarea' || (t && t.isContentEditable)) return;
      if (t && t.closest && t.closest('svg')) return;
      if (ev.key === '/') { if (q) { q.focus(); q.select(); ev.preventDefault(); } return; }
      if (ev.key === 'ArrowLeft' || ev.key === 'ArrowRight') {
        var st = (ev.shiftKey ? 10 : 1) * (ev.key === 'ArrowLeft' ? -1 : 1);
        S.pin = Math.max(0, Math.min(DAY_MIN - 1, (S.pin == null ? lastMin() : S.pin) + st));
        U2C.raf(drawPin); ev.preventDefault(); return;
      }
      if (ev.key === '[' || ev.key === ']') {
        var fs = fireList().filter(function (f) { return f.coin === p.coin; })
          .sort(function (a, b) { return Number(a.t_us) - Number(b.t_us); });
        if (!fs.length) return;
        var i = -1;
        fs.forEach(function (f, k) { if (f.fid === S.fire) i = k; });
        var j = ev.key === ']' ? (i < 0 ? 0 : Math.min(fs.length - 1, i + 1)) : (i < 0 ? fs.length - 1 : Math.max(0, i - 1));
        openFire(fs[j].fid); ev.preventDefault(); return;
      }
      if (ev.key === 'Escape' && S.pin != null) { S.pin = null; U2C.raf(drawPin); ev.preventDefault(); }
    };
    document.addEventListener('keydown', D0B_KEYS);
    if (p.live) { d0bLiveTick(); d0bPriceTick(); }   // round L3: the minute tick; UI 22 Oct: the 3 s price
  }

  /* ── THE EXPLORER: family, producer, metric ── */
  function drawTree() {
    if (!treeHost) return;
    treeHost.textContent = '';
    var byP = {}, seenP = [], VERS = d0bVersions(p.names), PofK = {};
    (p.names || []).forEach(function (it) {
      if (it.sw && VERS.based[it.id]) return;          /* a version of a listed metric: inside that metric (its About) */
      var base = String(it.p).replace(/^NEW\./, '');   /* V2.59: a new live metric sits with its producer's other values */
      var pk = (it.market ? base + '@MARKET' : base) + (it.nnamed ? '|' + it.ngroup : '');   /* a producer's metrics, apart by their group */
      if (!byP[pk]) { byP[pk] = []; seenP.push(pk); }
      if (!PofK[pk] || /^NEW\./.test(PofK[pk])) PofK[pk] = it.p;   /* the producer's own words first, else the new metrics' */
      byP[pk].push(it);
    });
    var NG = p.name_groups || [], NGI = {};
    NG.forEach(function (g, i) { NGI[g.id] = { g: g, i: i }; });
    var fams = [], byF = {}, usedK = {};
    seenP.forEach(function (PK) {
      var bits = PK.split('|'), PM = bits[0], gi = NGI[bits[1] || ''], mkt = PM.indexOf('@MARKET') > 0, P = PofK[PK];
      var f = gi ? gi.g.title : 'Other metrics';
      if (!byF[f]) { byF[f] = { key: f, producers: [], names: [], ord: gi ? gi.i : 99, one: gi ? gi.g.one_line : '' }; fams.push(byF[f]); }
      var w = PW[P] || {}, nm = plainName(P) + (mkt ? ' (market-wide)' : ''), mean = said(w.meaning);
      var shown = nm;                                    /* UI 22 Oct: the group shows its plain name; the key alone stays unique */
      if (usedK[nm]) { usedK[nm]++; nm += new Array(usedK[shown] + 1).join('\u200b'); } else { usedK[nm] = 1; }   /* unique by unseen marks, never a (2) */
      byF[f].names.push(shown);
      byF[f].producers.push({ key: nm, label: '', why: (mean || nm) + (mkt ? '\nthe market\'s rows; a pin draws under ' + p.coin + '\'s price on the same time axis' : ''),
        items: byP[PK].map(function (it) {
          var nv = (VERS.of[it.id] || []).length, named = !!it.nnamed;
          var words = (named ? it.nmean : (it.vk ? '[' + it.vk[1] + '] ' : '') + wordsOf(it)) || '';
          if (nv) words += (words ? ' · ' : '') + '+' + nv + ' other version' + (nv > 1 ? 's' : '');
          return { value: it.id, code: (it.market ? 'Market-wide · ' : '') + (it.plain || it.name), name: it.plain || it.name, words: words,
                   why: named ? it.nmean : it.p + ' ' + it.name + ': ' + pairsOf(it),
                   hay: (named ? (it.plain + ' ' + it.nmean + ' ' + String(it.nsyn || '').replace(/;/g, ' ') + ' ' + f + ' ' + nm + ' ' + mean)
                               : (it.id + ' ' + it.p + ' ' + it.name + ' ' + nm + ' ' + mean + ' ' + words + ' ' + (it.label || '') + ' ' +
                                  (it.unit || '') + ' ' + (it.group_label || '') + ' ' + colsOf(P).join(' '))).toLowerCase() };
        }) });
    });
    fams.sort(function (a, b) { return a.ord - b.ord; });
    fams.forEach(function (fa) { fa.hint = fa.names.slice(0, 3).join(' · ').toLowerCase(); fa.why = (fa.one ? fa.one + '\n' : '') + fa.names.join('\n'); });
    var nAll = 0;
    fams.forEach(function (fa) { fa.producers.forEach(function (pr) { nAll += pr.items.length; }); });
    var nMkt = 0, nMktP = 0;
    fams.forEach(function (fa) { if (fa.key === 'MARKET-WIDE') fa.producers.forEach(function (pr) { nMkt += pr.items.length; nMktP++; }); });
    /* 1b (6 Oct 2026): no switch over the
       list; one line says where every producer of the day is (u2_read l0b_producers_where), the rows that describe the metrics
       on its hover */
    var NM = U2C.isWord(p.not_metrics) ? null : vv(p.not_metrics), RW = vv(p.role_words) || {}, nmSay = '';
    if (NM && Object.keys(NM).length) {
      nmSay = 'rows of this view that describe the metrics, not listed: ' + Object.keys(NM).map(function (r) {
        var t = 0; Object.keys(NM[r]).forEach(function (P) { t += NM[r][P]; });
        return t.toLocaleString('en-US') + ' ' + ((RW[r] || [r])[0]);
      }).join(' · ') + ' (fifths and HEALTH print beside each value)\n' + ((p.not_metrics || {}).read_from || '');
    }
    var PWH = (p.producers_where && !U2C.isWord(p.producers_where)) ? vv(p.producers_where) : null;
    /* ROUND 9 (6 Oct 2026): no line
       and no counts over the list. One amber line only when a producer of the day's ledger has no rows for a roster coin: not in
       its view, not on MARKET, not a fire-only producer, not beside each value (u2_read l0b_producers_where, 'other'). A stream id
       or a fired coin off the roster says in one plain line why its list is short. The name-by-name proof of 20 and 21 Jul:
       registers/UI_EVERY_METRIC_V1.md. */
    if (PWH) {
      var pl = null;
      if (PWH.coin_class === 'off_roster' || PWH.coin_class === 'streams') {
        pl = el('div', 'd0b-note');
        pl.append(PWH.coin_class === 'streams' ? p.coin + ' is a stream: its list holds its stream health rows only.' :
                  p.coin + ' is off the roster: its list holds the rows of its fires only.');
      } else if (PWH.coin_class === 'roster' && PWH.other.length) {
        pl = el('div', 'd0b-note d0b-warn');
        pl.append('◆ no ' + p.coin + ' rows today from ' + PWH.other.length + ' producer' + (PWH.other.length === 1 ? '' : 's') + ': ' +
                  PWH.other.join(', '));
      }
      if (pl) {
        pl.title = 'the check: every producer of the day\'s ledger has ' + p.coin + ' rows, or is market-wide, or writes at fires ' +
          'only, or prints beside each value\nwith ' + p.coin + ' rows: ' + PWH.listed.join(', ') +
          (PWH.market.length ? '\non coin MARKET: ' + PWH.market.join(', ') : '') +
          (PWH.fired_only.length ? '\nonly at fires (the fire files, UI_DATA_INTERFACE_V2.md section 7.1): ' + PWH.fired_only.join(', ') : '') +
          (PWH.beside.length ? '\nbeside each value: ' + PWH.beside.join(', ') : '') +
          (PWH.other.length ? '\nno rows here: ' + PWH.other.join(', ') : '') +
          (nmSay ? '\n' + nmSay : '') + '\nfrom ' + ((p.producers_where || {}).read_from || '');
        treeHost.append(pl);
      }
    }
    var inks = {};
    PINS.forEach(function (x) { inks[x.id] = inkOf(x.c); });
    TREE = U2C.pickTree(treeHost, {
      families: fams, chosen: PINS.map(function (x) { return x.id; }), inks: inks, looking: S.look, open: S.open,
      placeholder: 'search all metrics: long liq 60, taker buy, vpin, funding …', maxH: 1100,
      onpin: togglePin, onlook: look,
      onopen: function (o2) { S.open = o2; U2C.prefSave('day_tree_open_v1', o2); }
    });
    var tq = TREE.el.querySelector('.ptree-q');           // round 12: what a typed word must match, on the box's hover
    if (tq) tq.title = 'every typed word must appear in the metric\'s name, meaning, group or what a trader calls it; ' +
                       'a group or heading with a match opens; + pins; the key / jumps here, Esc empties it';
  }

  /* ── THE SEARCH ── */
  function drawSearch() {
    /* ROUND 12 (6 Oct 2026; his pick "One search
       box"): the metric list's own box is the one search. It reads the same words this box read (the code, the producer and its
       name, the meaning, the settings and their columns, the unit, the scale group), opens every family and producer holding a
       match, and pins from the row; this second box is gone. */
    if (searchHost) searchHost.textContent = '';
    SEARCH = null;
  }

  /* ── THE SETS AND THE DENSITY ── */
  function drawSets() {
    if (!setsHost) return;
    setsHost.textContent = '';
    var bar = el('div', 'bar');
    var items = [{ label: D0B_OPEN + ' · ' + (p.defaults || []).length, on: ACTIVE === D0B_OPEN,
                   why: 'V1.50 RIDER 2: ' + String((vv(p.default_spec) || {}).groups || '') + ', the first ' + ((vv(p.default_spec) || {}).n || '') +
                        ' names of each in the catalogue\'s order (read-only)\n' + ((p.default_spec || {}).read_from || ''),
                   onclick: function () { useSet(D0B_OPEN); } }];
    SETS.order.forEach(function (name) {
      items.push({ label: name + ' · ' + (SETS.by[name] || []).length, on: ACTIVE === name,
                   why: 'your set, kept in this browser', onclick: function () { useSet(name); } });
    });
    U2C.segmented(bar, items, { label: 'sets' });
    var save = el('a', 'chip jump', '+ save as a new set');
    save.title = 'keep the pins you see as a new set of your own';
    save.onclick = function () {
      var n = SETS.order.length + 1, name = 'Set ' + n;
      while (SETS.by[name]) { n++; name = 'Set ' + n; }
      SETS.order.push(name);
      SETS.by[name] = [];
      ACTIVE = name;
      S.missing = [];
      keepPins(); drawSets();
    };
    bar.append(save);
    if (ACTIVE && ACTIVE !== D0B_OPEN) {
      var del = el('a', 'chip jump', 'delete this set');
      del.title = 'forget the set ' + ACTIVE + ' in this browser and go back to the opening picks';
      del.onclick = function () {
        SETS.order = SETS.order.filter(function (n) { return n !== ACTIVE; });
        delete SETS.by[ACTIVE];
        saveSets();
        useSet(D0B_OPEN);
      };
      bar.append(del);
    }
    var clr = el('a', 'chip jump', 'clear');
    clr.title = 'unpin everything (kept as an empty set of your own)';
    clr.onclick = function () { PINS = []; S.look = null; keepPins(); refresh(); };
    bar.append(clr, el('span', 'spring'));
    U2C.segmented(bar, ['S', 'M', 'L'].map(function (k) {
      return { label: k, on: S.rowh === k, why: 'each band ' + D0B_ROWH[k] + ' px high',
               onclick: function () { S.rowh = k; U2C.addrSave('rowh', k === 'M' ? null : k); drawSets(); drawChart(); } };
    }), { label: 'band height' });
    setsHost.append(bar);
  }

  /* ── THE LOOK: a metric shown without pinning ── */
  function drawLook() {
    if (!lookHost) return;
    lookHost.textContent = '';
    if (!S.look) return;
    var box = el('div', 'd0b-look');
    box.append(el('span', null, 'Looking at ' + codeOf(S.look) + ' (not pinned): it draws first, under the price.'));
    var pn = el('a', 'chip jump', '+ pin it');
    pn.onclick = function () { togglePin(S.look); };
    var x = el('a', 'chip jump', 'stop looking');
    x.onclick = function () { S.look = null; refresh(); };
    box.append(pn, x);
    lookHost.append(box);
    lookHost.style.marginBottom = '8px';
  }

  /* THE STREAM STRIP (round 4, 6 Oct 2026; open choice 1 = A, "own strip row"
     UI_DATA_INTERFACE_V2.md section 6.1). The server's runs of STREAM_HEALTH (u2_read l0b_strip) placed on the minute axis, each
     run classed by the data map's own reading of its word: S01 ALIVE calm, QUIET muted, DOWN the alarm, empty hatched; S05 (the
     streams DOWN) and S06 (the coins short of trades) calm at 0 and the alarm above 0. The title is the day's stream verdict: its
     numbers are display counts and sums over the stored rows (minutes with S05 above 0; minutes with S06 above 0, the sum of S06
     over them in coin-minutes and of S08 in trades short). */
  var STRIP = null;
  function d0bStrip() {
    var st = p.strip;
    if (!st) return null;
    if (U2C.isWord(st)) return { card: st, rows: [], title: 'STREAMS' };
    var d0 = d0bDay0(p.day), TH = vv(st.settings) || {}, ex = st.extra || {};
    function runsOf(w, clsOf) {
      return (vv(w) || []).map(function (r) {
        return { x0: (Number(r[0]) - d0) / 6e7, x1: (Number(r[1]) - d0) / 6e7, n: r[2], w: r[3], st: r[4], er: r[5], fl: r[6],
                 cls: clsOf(r), word: r[3] === '' ? '∅ ' + (r[5] || 'EMPTY') : r[3] };
      });
    }
    function s01(r) { return r[3] === '' ? 'empty' : r[3] === 'ALIVE' ? 'calm' : r[3] === 'QUIET' ? 'muted' : r[3] === 'DOWN' ? 'alarm' : 'other'; }
    function cnt(r) { return r[3] === '' ? 'empty' : r[3] === '0' ? 'calm' : 'alarm'; }
    function at(runs, x) {
      for (var i = 0; i < (runs || []).length; i++) if (x >= runs[i].x0 - 1e-9 && x <= runs[i].x1 + 1e-9) return runs[i];
      return null;
    }
    var rows = [], streams = vv(st.streams) || [];
    var r05 = ex['S05:MARKET'] ? runsOf(ex['S05:MARKET'], cnt) : null;
    if (r05) rows.push({ key: 'S05', label: 'down', runs: r05,
      why: 'S05: how many streams are DOWN at the minute end (MARKET)\nfrom ' + ex['S05:MARKET'].read_from });
    streams.forEach(function (c) {
      var w = (st.rows || {})[c];
      if (!w) return;
      var al = (TH.alive_s || {})[c], dn = (TH.down_s || {})[c];
      rows.push({ key: c, label: d0bShort(c), runs: runsOf(w, s01),
        why: c + ' (S01): ALIVE = a row in the last ' + (al || '?') + ' s; otherwise QUIET while the silence is at most ' +
             (dn || '?') + ' s (the stream\'s DOWN threshold) and DOWN beyond it; empty = no file of the stream (its reason)\nfrom ' +
             w.read_from + '\nthresholds from ' +
             ((st.settings || {}).read_from || '') });
    });
    var r06 = ex['S06:trades'] ? runsOf(ex['S06:trades'], cnt) : null;
    var r07 = ex['S07:trades'] ? runsOf(ex['S07:trades'], function () { return 'other'; }) : [];
    var r08 = ex['S08:trades'] ? runsOf(ex['S08:trades'], cnt) : [];
    if (r06) {
      r06.forEach(function (u) {
        if (u.cls !== 'alarm') return;
        var s07 = at(r07, u.x0), s08 = at(r08, u.x0);
        u.why = u.w + ' roster coins short of trades in the minute closed 60 s before (S06)' +
                (s08 ? '; ' + s08.w + ' trades short (S08)' : '') + (s07 ? '\ncoins (S07): ' + s07.w : '');
      });
      rows.push({ key: 'S06', label: 'complete', runs: r06,
        why: 'trades complete (S06 to S08; open choice 1 A): the roster coins whose recorded trades in the minute closed at ' +
             'e - 60 s are fewer than Binance\'s 1-minute candle count; 0 calm, above 0 the alarm\nfrom ' + ex['S06:trades'].read_from });
    }
    function sumRuns(runs, val) { var t = 0; (runs || []).forEach(function (u) { if (u.cls === 'alarm') t += val(u); }); return t; }
    var downMin = sumRuns(r05, function (u) { return u.n; }), shortMin = sumRuns(r06, function (u) { return u.n; });
    var coinMin = sumRuns(r06, function (u) { return Number(u.w) * u.n; });
    var tradesShort = sumRuns(r08, function (u) { return Number(u.w) * u.n; });
    var emptyMin = 0;
    rows.forEach(function (r) {
      if (r.key === 'S05' || r.key === 'S06') return;
      (r.runs || []).forEach(function (u) { if (u.cls === 'empty') emptyMin += u.n; });
    });
    /* ROUND 9 (6 Oct 2026; only what is wrong): the strip draws only the rows with a DOWN, short or
       no-file run, and its title names only those; a day with none draws no strip. Every row stays in 'all' for the readout
       under the chart (the streams at a minute). */
    function emp(runs) { var t = 0; (runs || []).forEach(function (u) { if (u.cls === 'empty') t += u.n; }); return t; }
    var bad = [];
    if (!r05) bad.push('DOWN count: no row');
    else if (downMin) bad.push('DOWN ' + downMin + ' min');
    if (r05 && emp(r05)) bad.push('DOWN count: no row at ' + emp(r05) + ' min');
    if (emptyMin) bad.push(emptyMin + ' stream-min with no file');
    if (!r06) bad.push('trades complete: no row');
    else if (shortMin) bad.push('trades complete: ' + shortMin + ' min short (' + coinMin + ' coin-min, ' +
                                tradesShort.toLocaleString('en-US') + ' trades)');
    if (r06 && emp(r06)) bad.push('trades complete: no row at ' + emp(r06) + ' min');
    var shown = rows.filter(function (r) {
      return (r.runs || []).some(function (u) { return u.cls === 'alarm' || u.cls === 'empty'; });
    });
    return { rows: shown, all: rows, bad: bad.length, title: 'STREAMS · ' + (bad.length ? bad.join(' · ') : 'nothing wrong'),
             legend: '▬ alive  ░ quiet  █ down or short  ▨ no file', nStreams: streams.length, at: at };
  }

  /* ROUND 10 (6 Oct 2026; his pick "group charts"; contract V1.50 RIDER 2:
     "one band per scale group stacked under the price"): pinned numbers drawn as a line or steps share one band, one ruler,
     when they share the producer, the catalogue's scale group (outside the catalogue: the list's unit) and the unit, coin and
     MARKET apart: long and short liquidation dollars, buy and sell taker flow, long and short open interest change. A number
     with no unit, a word, a tag strip, a path and the metric looked at keep a band of their own: two units never share one
     ruler. A price of the coin (the catalogue's scale group PRICE: the mid, the microprice, the depth-weighted mid) is drawn on
     the price itself, a line in its own ink, keyed above the chart. A shared band's title holds the settings its metrics share;
     its key names each line by what differs (S01 long, S02 short), its HEALTH mark and its ruled clock (◷) first. */
  function d0bBandKey(it, s) {
    if (!it || !it.unit || (s.draw !== 'line' && s.draw !== 'steps')) return null;
    /* NAUTILUS (6 Oct 2026): a name with no catalogue scale group but a family (its names file's) shares a chart with the names
       of its producer, family and unit (bands with bands, key levels with key levels), never only by its unit */
    var g = (it.group && it.group !== 'NOT-IN-CATALOGUE') ? it.group : (it.family ? 'family ' + it.family : 'unit ' + it.unit);
    return (it.market ? 'MARKET|' : 'COIN|') + it.p + '|' + g + '|' + it.unit;
  }
  function d0bOnPriceKey() {
    var d = el('div', 'd0b-note');
    d.append('on the price: ');
    ONPRICE.forEach(function (x, i) {
      var sp = el('span', null, (i ? '  ·  ' : '') + '━ ' + (x.it.nnamed ? '' : x.s.p + ' · ') + (x.it.plain || x.s.name));
      sp.style.color = (x.ink && x.ink.ink) || ''; sp.title = 'drawn on the price, on its ruler (round 10: a price of the coin, ' +
        (x.it.price_by || 'the catalogue\'s scale group PRICE') + ')\n' + (x.why || '');
      d.append(sp);
    });
    return d;
  }
  function groupsOf() {
    var list = [], H = D0B_ROWH[S.rowh] || 72;
    if (S.look && !pinned(S.look)) list.push({ id: S.look, ink: { ink: PAL.dim, dash: '4 3' }, look: true });
    PINS.forEach(function (x) { list.push({ id: x.id, ink: inkOf(x.c), look: false, j: x.j || null }); });
    var groups = [], gone = [], byKey = {};
    PINLIST = []; ONPRICE = [];
    list.forEach(function (x) {
      var s = SER[x.id], it = NAMES[x.id] || { p: x.id.split(':')[0], name: x.id.split(':')[1] || x.id };
      if (!s || s.card || !s.v) { gone.push({ id: x.id, card: (s && s.card) || { word: 'NOT_YET', show: 'LOADING', why: 'asked for, not here yet' } }); return; }
      var pl = d0bPlace(s, p.day);
      var item = { label: (it.nnamed ? '' : s.p + ' · ') + (it.plain || s.name), short: d0bShort(it.plain || (s.p + ' ' + s.name)), draw: s.draw, pts: pl.pts, ink: x.ink,
                   why: d0bChip(s, p), words: pl.words, lanes: pl.lanes, at: d0bAt(s, pl), s: s, it: it, pl: pl };
      PINLIST.push(item);
      var ck = d0bClock(s, it);
      if (!x.look && !it.market && it.group === 'PRICE' && (s.draw === 'line' || s.draw === 'steps')) { ONPRICE.push(item); return; }
      var bk = x.look ? null : (x.j ? 'J|' + x.j : d0bBandKey(it, s));    // round 17: joined by hand, one chart
      if (bk && byKey[bk]) { byKey[bk].items.push(item); byKey[bk].members.push({ s: s, it: it, ck: ck, id: x.id }); return; }
      var g1 = { key: bk || x.id, move: !x.look, members: [{ s: s, it: it, ck: ck, id: x.id }], unit: it.unit || '', items: s.draw === 'paths' ? d0bPathItems(s, pl, x.ink, item) : [item],
                    title: (x.look ? 'LOOKING, NOT PINNED · ' : '') + d0bHealthMark(s) + d0bKnownMark(it) + (ck.say ? '◷ ' : '') + (it.market ? 'MARKET · ' : '') + [(!it.nnamed && plainName(it.p) !== it.p) ? plainName(it.p) : '', it.plain || shortWords(it), it.nnamed ? '' : it.p].filter(function (w) { return w; }).join(' · '),
                    why: pairsOf(it) + d0bKnownSay(it) + '\nunit ' + (it.unit || '') + '\none band per metric, its own ruler\nfrom ' + (s.read_from || '') +
                         '\n' + d0bHealthState(s).say + '\nclock: built ' + (ck.built || '?') + '; ruled ' +
                         (ck.ruled || 'not in the list of record') + (ck.why ? ' (' + ck.why + ')' : '') + (ck.from ? '\nfrom ' + ck.from : '') };
      if (bk) byKey[bk] = g1;
      groups.push(g1);
    });
    groups.forEach(function (g) {
      if (g.members.length < 2) return;
      var cs = g.members.map(function (m) { return m.it.cells || []; });
      var n = Math.max.apply(null, cs.map(function (c) { return c.length; })), same = [], diff = [];
      for (var i = 0; i < n; i++) {
        var v0 = cs[0][i];
        if (cs.every(function (c) { return c[i] === v0; })) { if (v0) same.push(v0); } else diff.push(i);
      }
      var m0 = g.members[0], P = m0.it.p, joined = String(g.key).indexOf('J|') === 0, jps = [];
      g.members.forEach(function (m) { if (jps.indexOf(m.it.p) < 0) jps.push(m.it.p); });
      /* ROUND 11: the short words its lines share go in the title, the others name each line in the key (when the short words do
         not tell two lines apart, the cells that differ, as in round 10); the whole settings stay in the hover */
      var swl = g.members.map(function (m) { var w = shortWords(m.it); return w ? w.split(' · ') : []; });
      var allN = !joined && g.members.every(function (m) { return m.it.nnamed; }), sh = allN ? d0bShare(g.members.map(function (m) { return m.it.plain || ''; })) : null;
      var common = swl[0].filter(function (w) { return swl.every(function (l) { return l.indexOf(w) >= 0; }); });
      g.title = (m0.it.market ? 'MARKET · ' : '') + (joined ? ['joined: ' + jps.map(function (q) { return plainName(q); }).join(' + ')] :
                allN ? [(sh && sh.title) || plainName(P)] : [plainName(P) !== P ? plainName(P) : ''].concat(common, [P])).filter(function (w) { return w; }).join(' · ');
      g.members.forEach(function (m, j) {
        var own = swl[j].filter(function (w) { return common.indexOf(w) < 0; });
        if (allN && sh && sh.title && sh.owns[j]) own = [sh.owns[j]];
        if (!own.length) own = diff.map(function (i) { return (m.it.cells || [])[i] || ''; }).filter(function (w) { return w && w.length <= 14; });
        g.items[j].own = joined ? (jps.length > 1 ? (m.it.nnamed ? plainName(m.it.p) : m.it.p) + ' ' : '') + (m.it.plain || m.it.name) : (own.length ? own.join(' ') : (m.it.plain || m.it.name));
        g.items[j].legend = d0bHealthMark(m.s) + d0bKnownMark(m.it) + (m.ck.say ? '◷ ' : '') + g.items[j].own;
      });
      g.why = joined ? g.members.length + ' metrics joined by you on one ruler (round 17: one unit, ' + (m0.it.unit || '') + '; drag a ' +
              'chart onto another to join it, the values\' ⊟ takes a line out)\n' + g.members.map(function (m) {
                return (m.it.nnamed ? '' : m.it.p + ' ' + m.it.name + ' · ') + (m.it.plain || '') + '\n  from ' + (m.s.read_from || ''); }).join('\n') :
              g.members.length + ' metrics of ' + P + ' on one ruler (round 10: the same producer, scale group ' +
              (m0.it.group_label || m0.it.group || '') + ', unit ' + (m0.it.unit || '') + '), each line in its own ink, keyed under the ' +
              'title\n' + g.members.map(function (m) {
                return (m.it.nnamed ? (m.it.plain || '') : m.it.p + ' ' + m.it.name + ' · ' + wordsOf(m.it)) + d0bKnownSay(m.it) + '\n  ' + d0bHealthState(m.s).say + (m.ck.say ? ' · ' + m.ck.say : '') +
                       '\n  from ' + (m.s.read_from || '');
              }).join('\n');
    });
    groups.forEach(function (g) {                  // round 13: each line's fifths, a lane under its band, of the menu's window
      if (g.members.length === 1 && g.members[0].s.draw === 'paths') return;
      var one = g.members.length === 1;
      g.items.forEach(function (item) {
        if (!item.s || item.quiet || (item.draw !== 'line' && item.draw !== 'steps')) return;
        var fr = d0bFifthRuns(item.s, item.pl);
        if (!fr) return;
        if (fr.none) { if (one) g.title += ' · ' + fr.none; else item.legend = (item.legend || item.label) + ' · ' + fr.none; return; }
        item.fifthRuns = fr.runs; var flo = item.own || (item.it && item.it.plain) || item.s.name, fln = (fr.band ? 'band ' : 'fifth ') + flo;
        item.fifthLabel = one ? fr.label : (fln.length <= 9 ? fln : (flo.length > 8 ? flo.slice(0, 7) + '…' : flo)); item.fwhy = fr.why;
        g.why = (g.why || '') + '\n' + fr.why;
      });
    });
    return { groups: groups, gone: gone, H: H };
  }

  function drawChart() {
    if (!chartHost) return;
    chartHost.textContent = '';
    /* V2.116: on a phone (760 px or narrower) the chart is drawn at the width it is shown at, so its words keep their size;
       the 560 px floor stays for wider screens, where a narrower drawing would crowd the middle column. */
    var w = Math.max(window.innerWidth <= 760 ? 0 : D0B_CHART_MIN, Math.round(chartHost.clientWidth || W));
    var pr = p.price || {}, roles = pr.roles || {}, byId = {};
    (pr.series || []).forEach(function (s) { byId[s.id] = s; });
    var sC = byId[roles.close], sH = byId[roles.high], sL = byId[roles.low], sM = byId[roles.mid];
    function placed(s) { return (s && s.v) ? d0bPlace(s, p.day) : null; }
    var pC = placed(sC), pH = placed(sH), pL = placed(sL), pM = placed(sM);
    PRICE = { list: [['close', sC, pC], ['high', sH, pH], ['low', sL, pL], ['mid', sM, pM]] };
    var G0 = groupsOf();
    STRIP = d0bStrip();
    var SHOWS = !!(STRIP && (STRIP.card || STRIP.bad || STRIP.rows.length));       // round 9: no strip when nothing is wrong
    var stripO = SHOWS ? { y: D0B_Y0, title: STRIP.title, legend: STRIP.card ? null : STRIP.legend, card: STRIP.card,
                           rowH: 8, gap: 2 } : null;
    var Y0 = SHOWS ? U2C.streamStrip(null, STRIP.rows, stripO).y : D0B_Y0;
    /* V2.116: a phone-wide chart puts each chart's value on its own line under its title (U2C seriesBands o.valueBelow) */
    var NARROW = w < 480, BANDO = NARROW ? { titleH: 28, valueBelow: true } : {};
    var meas = U2C.seriesBands(null, G0.groups, Object.assign({ y: Y0, bandH: G0.H }, BANDO));
    var HH = meas.y + 40;
    var ch = U2C.frame({ w: w, h: HH, left: L, right: Rr, domain: [0, DAY_MIN], win: S.win, minSpan: MIN_SPAN });
    S.win = ch.win;
    var tb = U2C.band(ch, 'tape', T, TB);
    var cdo = p.live ? (S.lcandles ? d0bLiveCandles(pC, pH, pL, sC) : null) : p.candles, haveC = !!(cdo && !U2C.isWord(cdo) && cdo.bars);
    var buck = { bars: [], grain: 1, fold: '' };
    if (haveC) {
      buck = U2C.bucket((vv(cdo.bars) || []).map(function (b) { return { x: b.m, o: b.o, h: b.h, l: b.l, c: b.c }; }),
                        S.grain, { read_from: cdo.read_from });
    }
    var pcard = pC ? null : ((sC && sC.card) || (pr.card) ||
      { word: 'ABSENT', why: 'no C13 close for ' + p.coin + ' in this day\'s coin view', read_from: (p.view || {}).file || '' });
    U2C.priceTape(tb, {
      mids: pC ? pC.arr : [], card: pcard,
      range: (pH && pL) ? { lo: pL.arr, hi: pH.arr,
        why: 'the minute\'s high and low, ' + sH.p + ' ' + sH.name + ' and ' + sL.name + ' as stored (V1.50 RIDER 3)\nfrom ' +
             sH.read_from + '\nfrom ' + sL.read_from } : null,
      lines: ((S.mid && pM) ? [{ mids: pM.arr, colour: PAL.dim, dash: '4 3', width: 1.1,
        why: 'the mid, ' + sM.p + ' ' + sM.name + ' as stored (V1.50 RIDER 3)\nfrom ' + sM.read_from }] : []).concat(
        ONPRICE.map(function (x) {          // round 10: a pinned price of the coin, on the price's own ruler
          return { mids: x.pl.arr, colour: (x.ink && x.ink.ink) || PAL.ink, dash: (x.ink && x.ink.dash) || null, width: 1.3,
                   why: x.s.p + ' ' + x.s.name + ', pinned, drawn on the price (' + (x.it.price_by || 'round 10: the catalogue\'s scale group PRICE') + ')\n' + (x.why || '') };
        })),
      gapWords: pC ? pC.gapw : null,
      bars: buck.bars || [], grain: buck.grain, barsWhy: (haveC ? cdo.read_from : '') + '\n' + (buck.fold || ''),
      midsNote: 'THE PRICE: ' + (sC ? sC.p + ' ' + sC.name : 'C13') + ', the close (the window\'s last trade), as stored ' +
                '(V1.50 RIDER 3)\nfrom ' + (sC ? sC.read_from : ''),
      vscale: S.vscale, gapLabelY: DKL, name: S.vscale ? 'price · dragged' : 'price'
    });
    FMARKS = fireMarks();
    if (FMARKS.length) U2C.pins(tb, FMARKS, { glyph: '⚑', colour: PAL.ink, dash: '3 3' });
    U2C.timeAxis(ch, { y: AXIS, tickY: TB });
    if (SHOWS) U2C.streamStrip(ch, STRIP.rows, stripO);
    G0LAST = G0.groups;                              // round 15: the groups as drawn, for a drag
    SB = U2C.seriesBands(ch, G0.groups, Object.assign({ y: Y0, bandH: G0.H, atLabel: true, reorder: reorderGroups, remove: removeGroup, merge: joinGroups }, BANDO));
    if (G0.groups.length) U2C.timeAxis(ch, { y: SB.y + 24, tickY: SB.y + 10 });
    U2C.crosshair(ch, {
      plot: [T, Math.max(TB, SB.y)], timeAxisY: AXIS, valueAxisX: w - Rr,
      bands: [{ band: tb }].concat(SB.bands.map(function (b) { return { band: b.band, unit: b.unit }; })),
      onmove: function (mm) { S.at = mm; SB.show(mm); drawValues(); },
      onleave: function () { S.at = null; SB.show(null); drawValues(); },
      why: 'one hover across the price and every band: each value at this minute, as stored, printed on its band and in the ' +
           'panel on the right' });
    U2C.attachAxes(ch, {
      plot: [T, Math.max(TB, SB.y)], timeAxis: [TAX0, TAX1], valueAxis: [w - Rr, w, T, TB], valueBand: tb, minSpan: MIN_SPAN,
      onwin: function (wn) { S.win = wn; S.follow = false; U2C.raf(drawChart); },
      onscale: function (r) { S.vscale = r; U2C.raf(drawChart); } });
    var down = null;
    ch.svg.addEventListener('pointerdown', function (ev) { down = [ev.clientX, ev.clientY]; });
    ch.svg.addEventListener('click', function (ev) {
      if (down && Math.abs(ev.clientX - down[0]) + Math.abs(ev.clientY - down[1]) > 4) return;
      var rc = ch.svg.getBoundingClientRect(), x = (ev.clientX - rc.left) * (ch.W / rc.width);
      if (x < ch.L || x > ch.W - ch.R) return;
      var fm = null;
      FMARKS.forEach(function (m) { var dx = Math.abs(ch.X(m.x) - x); if (dx <= 6 && (!fm || dx < fm.dx)) fm = { dx: dx, m: m }; });
      if (fm) { openFire(fm.m.fids[0]); return; }
      S.pin = Math.max(0, Math.min(DAY_MIN - 1, Math.round(ch.xToVal(x))));
      U2C.raf(drawPin);
    });
    if (ONPRICE.length) chartHost.append(d0bOnPriceKey());       // round 10: the key of the lines drawn on the price
    chartHost.append(ch.svg);
    if (winHost) U2C.windowLabel(winHost, ch, {});
    SB.show(S.at);
    noteHost.textContent = '';
    var notes = [];
    if (G0.gone.length && !p.live) notes.push('△ pinned and not drawn: ' + G0.gone.map(function (g) { return g.id + ' ' + (g.card.show || g.card.word || ''); }).join(', '));
    var DSP = d0bDropSplit(S.missing || [], p.dropped), DIDS = (p.dropped_ids || []).concat(DSP.dropped);   /* DROP V1 */
    if (DIDS.length) notes.push('○ ' + d0bDropLine(p.dropped) + ': ' + DIDS.join(', '));
    if ((p.unknown || []).length) notes.push('△ asked on the address and not among ' + p.coin + '\'s names: ' + p.unknown.join(', '));
    if (DSP.other.length) notes.push('△ in the set ' + ACTIVE + ' and not among ' + p.coin + '\'s names on ' + p.day + ': ' + DSP.other.join(', '));
    if (S.joinNote) { notes.push(S.joinNote); S.joinNote = ''; }
    if ((p.not_sent || []).length) notes.push('△ ' + p.not_sent.length + ' more names picked than one answer carries; not drawn: ' + p.not_sent.join(', '));
    if (!G0.groups.length && !G0.gone.length && !ONPRICE.length) notes.push('Nothing pinned: search above, or open the tree on the left and press + beside a metric.');
    notes.forEach(function (t) { noteHost.append(el('div', 'd0b-note' + (t.charAt(0) === '△' ? ' d0b-warn' : ''), t)); });
    drawValues();
    drawPin();
  }

  /* ── THE VALUES AT THE CURSOR (the window's end when the pointer is away) ── */
  /* the last stored minute inside the window: its end is exclusive (24:00 is 1440, the last row is 23:59) */
  function lastMin() {                           // round L3: on a live day, never past the newest minute
    var e = Math.max(0, Math.min(DAY_MIN - 1, Math.ceil(S.win[1]) - 1)), k = p.live ? d0bLiveMin() : null;
    return k == null ? e : Math.max(0, Math.min(e, k));
  }
  function drawValues() {
    if (!valHost) return;
    var mm = S.at == null ? lastMin() : S.at;
    valHost.textContent = '';
    valHost.append(el('div', 'd0b-h', (S.at == null ? 'values at ' + hh(mm) + ' (window end)' : 'values at ' + hh(mm) + ' UTC') + ' · as stored'));
    function row(sw, name, nameWhy, onName, val, unit, acts, why) {
      var box = el('div', 'd0b-vl'), top = el('div', 'd0b-vr');
      if (sw) top.append(sw); else top.append(el('span', 'd0b-vsp'));
      var nb = el('button', 'k');
      if (Array.isArray(name)) { nb.append(el('span', null, name[0])); if (name[1]) nb.append(el('span', 'kw', name[1])); }
      else nb.textContent = name;
      nb.title = nameWhy || '';
      if (onName) nb.onclick = onName;
      top.append(nb, el('span', 'spring'));
      (acts || []).forEach(function (a) { top.append(a); });
      var vv2 = el('div', 'd0b-vv');
      vv2.append(el('b', null, val), el('span', null, unit || ''));
      vv2.title = val + (unit ? ' ' + unit : '');
      box.append(top, vv2);
      box.title = why || '';
      return box;
    }
    /* one HEALTH chip for every row of the panel, the price rows included (edition 2) */
    function hchip(s) {
      var hq = d0bHealthState(s), hc = el('span', 'stat', (hq.ok === false ? (hq.word === 'STOPPED' ? '✕ ' : '◆ ') : '') + hq.word);
      hc.title = hq.say;
      if (hq.ok === false) hc.style.color = PAL.mark;
      return hc;
    }
    PRICE.list.forEach(function (q) {
      if (!q[1] || !q[2] || (q[0] === 'mid' && !S.mid)) return;
      var r = d0bAt(q[1], q[2])(mm);
      valHost.append(row(q[0] === 'close' ? U2C.seriesSwatch({ ink: PAL.tape }, 14) : null, (plainName(q[1].p) !== q[1].p ? plainName(q[1].p) : q[1].p) + ' · ' + q[0],
                         'the price, as stored', null, (r.glyph ? r.glyph + ' ' : '') + r.text, 'price', [hchip(q[1])], q[1].read_from || ''));
    });
    if (STRIP && !STRIP.card && (STRIP.all || []).length) {
      var nc = [], d5 = null, d6 = null;
      STRIP.all.forEach(function (r) {
        var u = STRIP.at(r.runs, mm);
        if (r.key === 'S05') d5 = u;
        else if (r.key === 'S06') d6 = u;
        else if (!u || u.cls !== 'calm') nc.push(r.key + ' ' + (u ? u.word : 'no row'));
      });
      var sln = el('div', 'd0b-note');
      sln.append('streams at ' + hh(mm) + ': ' + (nc.length ? nc.join(' · ') : 'all ' + STRIP.nStreams + ' ALIVE') + ' · DOWN ' +
                 (d5 ? d5.word : 'no row') + ' · trades complete: ' + (d6 ? (d6.cls === 'calm' ? 'yes' : d6.word + ' coins short') : 'no row'));
      sln.title = (d6 && d6.why ? d6.why + '\n' : '') + 'STREAM_HEALTH at the minute end ' + hh(mm) + ' UTC, as stored (the strip ' +
                  'under the price); the stream\'s own coin view (coin = the stream id) holds every stamp';
      valHost.append(sln);
    }
    PINLIST.forEach(function (x) {
      var r = x.at(mm), id = x.s.id, nm = (x.s.market ? 'MARKET · ' : '') + (x.it.nnamed ? '' : x.s.p + ' · ') + (x.it.plain || x.s.name), acts = [];
      if (pinned(id)) {
        var up = el('button', 'x', '↑'); up.title = 'move up'; up.setAttribute('aria-label', 'move ' + nm + ' up');
        up.onclick = function () { movePin(id, -1); };
        var rm = el('button', 'x', '✕'); rm.title = 'unpin'; rm.setAttribute('aria-label', 'unpin ' + nm);
        rm.onclick = function () { togglePin(id); };
        acts.push(up, rm);
        var pj = (PINS.filter(function (q) { return q.id === id; })[0] || {}).j;
        if (pj) {                                      // round 17: take a line out of its joined chart
          var ap = el('button', 'x', '⊟'); ap.title = 'take it out of the joined chart'; ap.setAttribute('aria-label', 'take ' + nm + ' apart');
          ap.onclick = function () { unjoin(id); };
          acts.splice(1, 0, ap);
        }
      } else {
        var pn = el('button', 'x', '+ pin'); pn.title = 'pin it'; pn.setAttribute('aria-label', 'pin ' + nm);
        pn.onclick = function () { togglePin(id); };
        acts.push(pn);
      }
      acts.unshift(hchip(x.s));
      var vbox = row(U2C.seriesSwatch(x.ink, 14), [nm, d0bKnownMark(x.it) + (plainName(x.s.p) !== x.s.p ? plainName(x.s.p) : '')], 'about ' + nm + ': ' + pairsOf(x.it) + d0bKnownSay(x.it),
                     function () { S.focus = id; drawAbout(); }, (r.glyph ? r.glyph + ' ' : '') + r.text, x.it.unit || '', acts,
                     d0bChip(x.s, p));
      var fb = fbadge(x.s, x.pl ? d0bRowAt(x.s, x.pl, mm) : null, false);
      if (fb) vbox.querySelector('.d0b-vv').append(fb);
      valHost.append(vbox);
    });
  }

  /* ── ABOUT THE CLICKED METRIC: the registry's line, the card's paragraph, the settings row, the sources ── */
  function drawAbout() {
    if (!aboutHost) return;
    aboutHost.textContent = '';
    var id = (S.focus && NAMES[S.focus]) ? S.focus : (S.look || (PINS[0] || {}).id);
    if (!id || !NAMES[id]) return;
    var it = NAMES[id], w = PW[it.p] || {}, cols = colsOf(it.p);
    aboutHost.style.borderTop = '1px solid var(--line)';
    aboutHost.style.paddingTop = '12px';
    aboutHost.append(el('div', 'd0b-h', 'about ' + (it.market ? 'MARKET · ' : '') + (it.nnamed ? '' : it.p + ' · ') + (it.plain || it.name) + (it.plain && !it.nnamed ? ' (' + it.name + ')' : '')));
    if (p.source === 'lab_days' || p.names_from === 'METRICS') {      /* 6.2, 6.2b (UI, 21 Oct 2026): the code's own words, METRICS_V1 */
      aboutHost.append(el('div', 'm', it.nmean || it.code || ''));
      aboutHost.append(el('p', null, 'read it: ' + (it.note || '-')));
    } else {
    aboutHost.append(el('div', 'm', said(w.meaning) || pnameOf(it.p)));
    var what = said(w.what);
    aboutHost.append(el('p', null, what || ('no meaning to print: ' + ((w.what || {}).show || (w.what || {}).why || 'not in the payload'))));
    }
    var t = el('div', 'd0b-vt');                                   /* V2.25 (R5): the kit's one table, d0bAboutSpec */
    U2C.table(t, d0bAboutSpec(it, cols, p.source === 'lab_days' || p.names_from === 'METRICS', d0bClock(SER[id], it), (p.catalogue || {}).read_from));
    aboutHost.append(t);
    if (it.note && p.source !== 'lab_days' && p.names_from !== 'METRICS') aboutHost.append(el('p', 'd0b-notep', 'Note: ' + it.note));    /* NAUTILUS: one fact a line, addresses wrapped */
    /* 1b: a metric's other versions, inside it; a version says which metric it varies */
    var VA = d0bVersions(p.names);
    if (it.sw && VA.based[it.id]) {
      var bi = VA.based[it.id], bnote = el('div', 'd0b-note');
      bnote.append('another version of ' + codeOf(bi) + ' (' + ((it.vk || [])[1] || 'one setting changed') + '), built only to compare. ');
      var back = el('a', 'chip jump', 'open ' + codeOf(bi));
      back.onclick = function () { S.focus = bi; drawAbout(); };
      bnote.append(back);
      aboutHost.append(bnote);
    }
    var vers = VA.of[it.id] || [];
    if (vers.length) {
      aboutHost.append(el('div', 'd0b-h', 'other versions (' + vers.length + ')'));
      aboutHost.append(el('div', 'd0b-note', 'the same metric with one setting changed, built only to compare (the data marks them _off); ' +
                                             'pin one to see it beside this one'));
      vers.forEach(function (v) {
        var r = el('div', 'd0b-vr');
        r.append(el('span', null, v.name + ' · ' + ((v.vk || [])[1] || '')), el('span', 'spring'));
        var b = el('button', 'x', pinned(v.id) ? '✕' : '+ pin');
        b.title = pinned(v.id) ? 'unpin ' + codeOf(v.id) : 'pin ' + codeOf(v.id) + ' beside ' + codeOf(it.id);
        b.onclick = function () { togglePin(v.id); };
        r.append(b);
        aboutHost.append(r);
      });
    }
    var wf = w.what || {}, sf = w.settings || {}, s = SER[id];
    var src = [wf.file ? 'card ' + wf.file + ' line ' + wf.line + ' (sha16 ' + wf.sha16 + ')' : '',
               sf.file ? 'settings ' + sf.file + ' (sha16 ' + sf.sha16 + ')' : '',
               (w.name || {}).file ? 'name ' + w.name.file + ' (sha16 ' + w.name.sha16 + ')' : '',
               s && s.file ? 'values ' + String(s.file).split('/').pop() + ' (sha16 ' + s.sha16 + '), edition ' + (s.edition || '?') : ''].filter(Boolean);
    aboutHost.append(el('div', 's', src.join('\n')));
  }

  /* ── THE FIRES OF THIS COIN (round 7; UI_DATA_INTERFACE_V2.md section 7.2): one mark per fire moment on the price, the count
     when two fires share it (they stay two); a click on a mark, or a pick in the header, opens the fire: the last minute end
     before it pinned (what was known at the fire) and every producer's row of that fire under the chart, joined by the fid ── */
  function fireList() { var FL = p.fires; return (FL && !U2C.isWord(FL)) ? (vv(FL) || []) : []; }
  function fireX(f) { return (Number(f.t_us) - d0bDay0(p.day)) / 6e7; }
  function fireMarks() {
    var at = {}, order = [];
    fireList().forEach(function (f) {
      if (f.coin !== p.coin) return;
      if (!(f.t_us in at)) { at[f.t_us] = []; order.push(f.t_us); }
      at[f.t_us].push(f);
    });
    return order.map(function (t) {
      var fs = at[t], f0 = fs[0], hm = (f0.label.split(' ')[1] || '').slice(0, 8);
      return { x: fireX(f0), fids: fs.map(function (f) { return f.fid; }), label: hm + (fs.length > 1 ? ' ×' + fs.length : ''),
               why: fs.map(function (f) { return f.label + ' · fid ' + f.fid; }).join('\n') + '\nits moment: ' + f0.t_from +
                    '\nclick: the last minute end before the fire pinned, and every producer\'s row of ' +
                    (fs.length > 1 ? 'the first of the two' : 'this fire') + ' under the chart' };
    });
  }
  function openFire(fid) {
    var f = fireList().filter(function (x) { return x.fid === fid; })[0];
    S.fire = fid; FIRE = null; S.fireP = '*';
    U2C.addrSave('fire', fid);
    if (f && f.coin === p.coin) { S.pin = Math.max(0, Math.min(DAY_MIN - 1, Math.floor(fireX(f)))); U2C.raf(drawPin); }
    drawFire();
  }
  function loadFire() {
    var want = S.fire;
    U2C.refetch({}, {
      lane: 'fire', extra: { part: 'fire', fid: want }, busy: fireHost,
      onpayload: function (q) {
        if (S.fire !== want) return;
        FIRE = (q && q.mode === 'L0B_FIRE') ? q : { fid: want, card: { word: 'BREAK', why: 'the server answered without the fire', read_from: '' } };
        drawFire();
      },
      onerror: function (card) { if (S.fire !== want) return; FIRE = { fid: want, card: card }; drawFire(); }
    });
  }
  function drawFire() {
    if (!fireHost) return;
    fireHost.textContent = '';
    var list = fireList(), mine = list.filter(function (f) { return f.coin === p.coin; }), ent = null;
    if (S.fire) {
      ent = list.filter(function (f) { return f.fid === S.fire; })[0] || null;
      if (!ent || ent.coin !== p.coin) { S.fire = null; FIRE = null; ent = null; U2C.addrSave('fire', ''); }
      else if (S.pin == null) { S.pin = Math.max(0, Math.min(DAY_MIN - 1, Math.floor(fireX(ent)))); U2C.raf(drawPin); }
    }
    if (!S.fire) {
      if (mine.length && !p.live) fireHost.append(el('div', 'd0b-note', '⚑ ' + mine.length + ' fire' + (mine.length > 1 ? 's' : '') + ' of ' +
        p.coin + ' this day, dashed on the price: click one (or pick it in the header) to see every producer\'s row of that fire, ' +
        'joined by its fire id.'));
      return;
    }
    var fresh = FIRE && FIRE.fid === S.fire && (FIRE.card || (FIRE.coin === p.coin && FIRE.day === p.day));
    if (!fresh) { fireHost.append(el('div', 'd0b-note', 'reading every row of ' + S.fire + ' from the coin view ...')); loadFire(); return; }
    var head = el('div', 'dtab-h', 'FIRE ' + ent.label + ' · fid ' + ent.fid);
    head.style.textTransform = 'none';                         /* the fid prints as stored (ETH_..._w40, never _W40) */
    head.title = 'its moment: ' + ent.t_from + '\nin the fire files ' + ent.files.join(', ') + ' (' + ent.rows + ' rows)\nfrom ' +
                 ((p.fires || {}).read_from || '');
    fireHost.append(head);
    var twins = list.filter(function (f) { return f.coin === ent.coin && f.t_us === ent.t_us && f.fid !== ent.fid; });
    if (twins.length) {
      var tw = el('div', 'd0b-note');
      tw.append('two fires at this moment, kept apart (never merged): ');
      twins.forEach(function (f) { var a = el('a', 'chip jump', f.fid); a.onclick = function () { openFire(f.fid); }; tw.append(a); });
      fireHost.append(tw);
    }
    if (FIRE.card) { fireHost.append(U2C.wordChip(FIRE.card)); return; }
    var R = FIRE.rows;
    if (!R || U2C.isWord(R)) { fireHost.append(U2C.wordChip(R || { word: 'ABSENT', why: 'no rows in the answer', read_from: '' })); return; }
    var rows = vv(R) || [], byp = {}, order = [];
    rows.forEach(function (r) { if (!(r[0] in byp)) { byp[r[0]] = 0; order.push(r[0]); } byp[r[0]]++; });
    var nPath = byp.TRUTH_PATH || 0;
    if (S.fireP !== '*' && !byp[S.fireP]) S.fireP = '*';
    var chips = el('div', 'dtab-note');
    function pick(key, label, title) {
      var c = U2C.chip(label, S.fireP === key); c.title = title; c.style.cursor = 'pointer';
      c.onclick = function () { S.fireP = key; drawFire(); };
      chips.append(c);
    }
    pick('*', 'every producer but the path (' + (rows.length - nPath) + ')', 'every row of this fire but the points of TRUTH_PATH\'s path');
    order.forEach(function (P) { pick(P, P + ' ' + byp[P], P + ': its rows of this fire, as stored'); });
    fireHost.append(chips);
    var shown = rows.filter(function (r) { return S.fireP === '*' ? r[0] !== 'TRUTH_PATH' : r[0] === S.fireP; });
    U2C.dataTable(fireHost, {
      title: 'EVERY ROW OF THIS FIRE IN ' + p.coin + '\'S COIN VIEW, JOINED BY ITS FIRE ID ALONE (as stored)',
      rows: shown, maxH: 420, minW: 1380,
      cols: [
        { head: 'PRODUCER', width: '130px', render: function (td, r) { td.textContent = r[0]; } },
        { head: 'NAME', width: '190px', render: function (td, r) { td.textContent = r[1]; td.title = r[1]; } },
        { head: 'VALUE AS STORED', width: '170px', render: function (td, r) {
            if (r[3] === '') td.append(U2C.wordChip({ word: 'ABSENT', show: 'EMPTY<' + (r[6] || '') + '>',
              why: 'the producer could not give this value; its empty_reason, as stored', read_from: R.read_from || '' }));
            else { td.textContent = r[3]; td.title = r[3]; } } },
        { head: 'AS OF (UTC)', width: '200px', render: function (td, r) { td.textContent = d0bUs(r[2]); td.title = 'as_of_us ' + r[2] + ' as stored'; } },
        /* TRUTH_PATH edition 4 (FOR UI 15:13:48Z): a row's own moment, AT:<us> in its flags (ENTRY, FILLED and every point), its
           as_of_us being when it is known (e + W); a row with no AT stands at its as_of_us */
        { head: 'AT (UTC)', width: '200px', render: function (td, r) {
            var a = /(?:^|,)AT:(\d+)(?=,|$)/.exec(r[7] || '');
            td.textContent = a ? d0bUs(a[1]) : '';
            td.title = a ? 'its own moment: AT:' + a[1] + ' in its flags (TRUTH_PATH edition 4: the row stands at e + W, when it is known)'
                         : 'no AT in its flags: the row stands at its as_of_us'; } },
        { head: 'KNOWN AT (UTC)', width: '200px', render: function (td, r) { td.textContent = d0bUs(r[4]); td.title = 'known_at_us ' + r[4] + ' as stored'; } },
        { head: 'STALE', width: '60px', render: function (td, r) { td.textContent = r[5] === '1' ? '◌ 1' : r[5]; } },
        { head: 'FLAGS', width: '230px', wrap: true, render: function (td, r) { td.textContent = r[7]; } }
      ],
      none: { word: 'ABSENT', why: 'no row of this producer carries the fire id', read_from: R.read_from || '' }
    });
    fireHost.append(el('div', 'dtab-foot', rows.length + ' rows of ' + order.length + ' producers carry fid=' + ent.fid + ' · read: ' +
                       (R.read || '') + ' · from ' + (R.read_from || '')));
    var cl = el('a', 'chip jump', 'close');
    cl.onclick = function () { S.fire = null; FIRE = null; U2C.addrSave('fire', ''); drawFire(); };
    fireHost.append(cl);
  }

  function drawPin() {
    if (!pinHost) return;
    pinHost.textContent = '';
    if (S.pin == null) {
      if (p.live) return;                                /* V2.59: no help text on Live */
      pinHost.append(el('div', 'd0b-note', 'Click the chart to read the price and every pinned value at that minute, as stored: ' +
                                           'its day HEALTH, when it was known, its stale mark, flags, EMPTY reason, file, sha16 and edition. ' +
                                           'Keys: / search · ← → a minute (Shift: ten) · [ ] the previous or next fire · Esc closes. Drag a chart by ⠿ or its title to move it; drop it on another chart of the same unit to join them.'));
      return;
    }
    var mm = S.pin, rows = [];
    PRICE.list.forEach(function (q) { if (q[1] && q[2]) rows.push({ s: q[1], pl: q[2], ink: q[0] === 'close' ? { ink: PAL.tape, dash: '' } : null, role: q[0] }); });
    PINLIST.forEach(function (x) { rows.push({ s: x.s, pl: x.pl, ink: x.ink, role: '' }); });
    U2C.dataTable(pinHost, {
      title: 'THE PRICE AND EVERY PINNED VALUE AT ' + hh(mm) + ' UTC, ' + p.day + ', ' + p.coin + ' (as stored)',
      rows: rows, maxH: 420, minW: 1180,
      cols: [
        { head: 'NAME', width: '150px', render: function (td, r) { if (r.ink) td.append(U2C.seriesSwatch(r.ink)); td.append((r.s.market ? 'MARKET · ' : '') + r.s.p + ' · ' + (r.role || ((NAMES[r.s.id] || {}).plain || r.s.name))); td.title = r.s.p + ' ' + r.s.name; } },
        { head: 'VALUE AS STORED', width: '160px', render: function (td, r) {
            var k = d0bRowAt(r.s, r.pl, mm);
            if (k == null) { td.append(U2C.wordChip({ word: 'ABSENT', show: 'NO-ROW', why: 'the file holds no row of this name at this minute', read_from: r.s.read_from })); return; }
            var raw = r.s.v[k];
            if (raw === '') td.append(U2C.wordChip({ word: 'ABSENT', show: 'EMPTY<' + ((r.s.empty_reason || [])[k] || '') + '>', why: 'the producer could not give this value; its empty_reason, as stored', read_from: r.s.read_from }));
            else td.textContent = raw;
            td.title = r.s.read_from + ' [as_of_us ' + r.s.as_of_us[k] + ']'; } },
        { head: 'HEALTH (DAY)', width: '120px', render: function (td, r) {
            var hq = d0bHealthState(r.s);
            td.textContent = (hq.ok === false ? (hq.word === 'STOPPED' ? '✕ ' : '◆ ') : '') + hq.word;
            if (hq.ok === false) td.style.color = PAL.mark;
            td.title = hq.say; } },
        { head: p.source === 'lab_days' ? 'BAND' : 'FIFTH (' + d0bFwLabel(D0B_FW).toUpperCase() + ')', width: '120px', render: function (td, r) {
            var b = fbadge(r.s, d0bRowAt(r.s, r.pl, mm), true);
            if (b) { td.append(b); td.title = b.title; } } },
        { head: 'AS OF (UTC)', width: '200px', render: function (td, r) { var k = d0bRowAt(r.s, r.pl, mm); if (k == null) return; td.textContent = d0bUs(r.s.as_of_us[k]); td.title = 'as_of_us ' + r.s.as_of_us[k] + ' as stored'; } },
        { head: 'KNOWN AT (UTC)', width: '200px', render: function (td, r) { var k = d0bRowAt(r.s, r.pl, mm); if (k == null) return; td.textContent = d0bUs(r.s.known_at_us[k]); td.title = 'known_at_us ' + r.s.known_at_us[k] + ' as stored'; } },
        { head: 'STALE', width: '60px', render: function (td, r) { var k = d0bRowAt(r.s, r.pl, mm); if (k == null) return; td.textContent = r.s.stale[k] === '1' ? '◌ 1' : r.s.stale[k]; } },
        { head: 'FLAGS', width: '160px', wrap: true, render: function (td, r) { var k = d0bRowAt(r.s, r.pl, mm); if (k == null) return; td.textContent = r.s.flags[k]; } },
        { head: 'FILE · SHA16', width: '230px', render: function (td, r) { td.textContent = String(r.s.file || '').split('/').pop() + ' @' + r.s.sha16; td.title = d0bChip(r.s, p); } },
        { head: 'EDITION', width: '180px', render: function (td, r) { td.textContent = r.s.edition + ' ' + r.s.edition_sha16; td.title = 'from the producer file\'s banner: ' + (vv(r.s.banner) || ''); } },
        { head: 'CONTRACT', width: '110px', render: function (td) { td.textContent = 'V1.50 R2 R3'; td.title = String(vv(p.heading) || '') + '\n' + ((p.rider2 || {}).read_from || '') + '\n' + ((p.rider3 || {}).read_from || ''); } }
      ],
      none: { word: 'ABSENT', why: 'nothing is pinned', read_from: '' }
    });
    var cl = el('a', 'chip jump', 'close'); cl.onclick = function () { S.pin = null; U2C.raf(drawPin); }; pinHost.append(cl);
  }

  /* V2.38 (the new live metrics on the Live tab): the section under the Live chart; static/livenow.js draws it. */
  function d0bLiveExtras() {
    if (!p.live) return;
    var me = p, coin = p.coin, strip = null, nhost = el('div'); m.append(nhost);
    var here = function () { return me === p && location.pathname.indexOf('/live/') === 0; };
    var startN = function () { U2N.section(nhost, strip, coin, here); };
    if (window.U2N) startN(); else { var sn = document.createElement('script'); sn.src = '/static/livenow.js'; sn.onload = startN; document.body.append(sn); }
  }
  setup();
  render();
  d0bLiveExtras();
}
/* THE ROUTE'S RENDERER: the layer 0B payload (mode L0B) is drawn by pageL0B; a light answer (part=series, part=fire, part=parts) is
   never a page of its own, and says so if an address asks for it. UI2 V2.26: the old page
   left this file (team/UI/retired/ui2_home_v226/); any other answer (a face that threw: its BREAK card) is shown as its word. */
function notL0B(p, m) {
  m.textContent = '';
  m.append(el('h1', null, 'Day'));
  U2C.nothingHere(m, (p && p.card) || { word: 'BREAK', why: 'the server answered the Day tab without its mode (L0B): mode ' +
                                        String((p && p.mode) || 'none'), read_from: '/api' + location.pathname },
                  { lead: 'The Day tab has no page for this answer.' });
}
function dayRoute(p, m) {
  var LIGHT = { L0B_SERIES: 'this address asks for the series only (part=series), the light answer the Day tab uses when you pin a metric',
                L0B_FIRE: 'this address asks for one fire\'s rows only (part=fire), the light answer the Day tab uses when you open a fire',
                L0B_PARTS: 'this address asks for the list of parts only (part=parts), the light answer the Day tab reads for its parts' };
  if (p && LIGHT[p.mode]) {
    m.textContent = '';
    m.append(el('h1', null, 'Day'));
    m.append(el('div', 'sub', LIGHT[p.mode] + '; open the Day tab without part= to see the day.'));
    return;
  }
  if (p && p.mode === 'L0B') return pageL0B(p, m);
  notL0B(p, m);
}
U2.register('/day/', dayRoute);
U2.register('/replay/', dayRoute);
U2.register('/live/', dayRoute);                 // round L3 (LIVE4): the Live tab is this page on the live day
})();
