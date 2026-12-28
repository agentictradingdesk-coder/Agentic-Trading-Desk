/* static/u2chart.js -- U2C, THE CANONICAL CHART KIT for every UI2 face.
   .

   THE MANUAL IS ui2_20260817/CHART_CANON_V1.md. It is not a README: a check in
   verify/verify_uim6.py refuses when an export here has no entry there, or an entry there
   names no export here. The manual cannot drift from this file without the sweep failing.

   THE RULE FOR EVERY FACE: a face COMPOSES these functions. A face that calls
   createElementNS itself has left the canon, and a check measures that too.

   WHAT EACH FUNCTION CARRIES, so a caller never has to remember it:
     F3880  blue = money, orange = bleed, amber = a mark. NO green, NO red, ever, and a
            GLYPH rides beside every colour so the chart reads in greyscale.
     G3     an absence wears one of four words -- ABSENT / NOT_YET / BREAK / HAVE.
     R6     these functions PLACE and FILTER stored values. Not one of them sums, averages,
            interpolates, re-buckets or fills. line() BREAKS on a missing value; it never
            bridges one. Zoom changes WHICH stored rows are drawn, never their grain.
     prov   every drawn thing can be asked where it came from: why() puts the fold sentence
            and the store path on the element itself.
     count  every draw stamps data-kind and tallies into ch.counts, so a check can measure
            any chart built from this kit without knowing anything about the face. */
window.U2C = (function () {
'use strict';
var NS = 'http://www.w3.org/2000/svg';

/* ── THE PALETTE AND THE GLYPHS: one place, so no face invents a colour (F3880) ── */
var PAL = {
  page: '#0d1320', card: '#121a29', line: '#22304a', soft: '#1a2436',
  ink: '#dfe7f4', dim: '#8494ad', faint: '#4d5b74', ghost: '#55637d',
  money: '#5b9dff',   /* made money */
  bleed: '#d95926',   /* lost money */
  mark: '#e0a63c',    /* a marked span: an episode, a disagreement, a gate word */
  tape: '#9fb2cf',    /* the store of record's own line */
  gap: '#5a6a85'      /* where the store has no row */
};
/* ── NAMING SEVERAL SERIES AT ONCE, WITHOUT BREAKING THE COLOUR LAW. ──
   F3880 says the owner is
   colour-blind and that a GLYPH OR SHAPE must carry the fact while colour only agrees.
   Two collisions had to be resolved rather than papered over:

   (1) BLUE IS MONEY AND ORANGE IS BLEED on every other chart in this program. A model line
       in blue or orange would be read as profit or loss. So this ramp deliberately avoids
       both of those hues: on an overlay these colours name MODELS, not money, and the
       money sign is carried by the ▲▼ in the readout, as everywhere else.
   (2) COLOUR ALONE CANNOT CARRY IDENTITY. Every entry pairs its hue with its own DASH, so
       the eight series are told apart in greyscale, in a screenshot, and by a reader who
       sees no colour at all. The legend swatch draws both.

   The hues are the colour-blind-safe qualitative set with the greens and the pure reds
   removed -- the pairs that deuteranopia and protanopia collapse. */
var SERIES = [
  { ink: '#56b4e9', dash: '' },        /* sky        */
  { ink: '#f0e442', dash: '6 3' },     /* yellow     */
  { ink: '#cc79a7', dash: '2 3' },     /* purple     */
  { ink: '#4fd8e8', dash: '9 3 2 3' }, /* cyan       */
  { ink: '#b79ced', dash: '1 3' },     /* lavender   */
  { ink: '#c89f6a', dash: '10 4' },    /* tan        */
  { ink: '#9fb2cf', dash: '4 2 1 2' }, /* slate      */
  { ink: '#e87dbe', dash: '14 4' }     /* magenta    */
];
function seriesInk(i) { return SERIES[((i % SERIES.length) + SERIES.length) % SERIES.length]; }

/* THE SWATCH ITSELF, SO NO FACE DRAWS ONE. It was hand-rolled in a face within minutes of
   the ramp landing -- three createElementNS calls in a table cell -- and C20 caught it on
   the next run. A chip, a legend and a table row all need the same little line; they all
   get it here. `k` is an index or a {ink,dash}. */
function seriesSwatch(k, w) {
  var s = typeof k === 'number' ? seriesInk(k) : (k || {});
  var W = w || 22;
  var sw = svgEl('svg', { viewBox: '0 0 ' + W + ' 10', width: W, height: 10 });
  sw.style.verticalAlign = 'middle'; sw.style.marginRight = '6px';
  var ln = svgEl('line', { x1: 0, y1: 5, x2: W, y2: 5,
                           stroke: s.ink || PAL.ink, 'stroke-width': 2 });
  if (s.dash) ln.setAttribute('stroke-dasharray', s.dash);
  sw.append(ln);
  return sw;
}

var GLYPH = { up: '▲', down: '▼', exit: '○', pin: '📌', storm: '⚡',
              squeeze: '⇅', cascade: '⇊', quiet: '·', carry: '↩' };
function palette() { return PAL; }
function glyphs() { return GLYPH; }
function moneyColour(v) { return Number(v) >= 0 ? PAL.money : PAL.bleed; }
function moneyGlyph(v) { return Number(v) >= 0 ? GLYPH.up : GLYPH.down; }

/* ── THE SMALL PRIMITIVES every other function is built from ── */
function svgEl(name, attrs) {
  var e = document.createElementNS(NS, name);
  if (attrs) Object.keys(attrs).forEach(function (k) {
    if (attrs[k] != null) e.setAttribute(k, attrs[k]); });
  return e;
}
function svgText(attrs, s) { var e = svgEl('text', attrs); e.textContent = s == null ? '' : String(s); return e; }
/* PROVENANCE. Nothing is drawn without a way to ask where it came from. */
function why(node, w, extra) {
  var bits = [];
  if (typeof w === 'string') bits.push(w);
  else if (w && typeof w === 'object') {
    if (w.fold) bits.push(w.fold);
    if (w.word) bits.push(w.word + (w.why ? ' — ' + w.why : ''));
    if (w.read_from) bits.push('from ' + w.read_from);
  }
  if (extra) bits.unshift(extra);
  if (!bits.length) return node;
  var t = svgEl('title'); t.textContent = bits.join('\n'); node.append(t);
  return node;
}
function unwrap(w) { return (w && typeof w === 'object' && 'v' in w) ? w.v : w; }
function isWord(w) { return !!(w && typeof w === 'object' && 'word' in w); }

/* ── THE FORMATTERS: printed the right way, once, everywhere ── */
function clock(m) {
  m = Math.max(0, Math.min(1439, m | 0));
  return String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');
}
function clockEnd(m) { return m >= 1440 ? '24:00' : clock(m); }
/* the program's minus sign is U+2212, not a hyphen: a hyphen reads as a dash in a table */
function pp(v, dp) {
  var n = Number(v);
  if (isNaN(n)) return String(v == null ? '' : v);
  return (n >= 0 ? '+' : '−') + Math.abs(n).toFixed(dp == null ? 2 : dp);
}
function el(tag, cls, text) {
  var e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
}
/* THE ONE WAY a payload value reaches an HTML cell. Never textContent a payload blind:
   that is how "[object Object]" and "undefined" have reached this program's faces three
   times between them. */
function put(host, w, title) {
  if (w == null) return host;
  if (isWord(w)) { host.append(wordChip(w)); return host; }
  if (typeof w === 'object' && 'v' in w) {
    var v = w.v;
    if (v != null && typeof v === 'object') { host.append(el('span', null, JSON.stringify(v))); return host; }
    if (v == null) { host.append(wordChip({ word: 'ABSENT',
      why: 'the store carries no value in this field', read_from: w.read_from || '' })); return host; }
    host.textContent = String(v);
    host.title = (title ? title + ' — ' : '') + (w.fold ? w.fold + ' — ' : '') +
                 'from ' + (w.read_from || '');
    return host;
  }
  if (typeof w === 'object') { host.append(el('span', null, JSON.stringify(w))); return host; }
  host.textContent = String(w); if (title) host.title = title;
  return host;
}
/* an absence as a CHIP: the word on the face, the sentence on hover (G3 + no paragraphs) */
/* ══════════════════════════════════════════════════════════════════════════════════════
   nothingHere -- A MEASURED NOTHING, SAID IN A SENTENCE.
   wordChip prints the WORD with its reason on hover, which is right when a reader needs to
   know a value is absent. It is NOT right when the answer itself is "nothing", because a
   bare HAVE tells a human nothing at all -- the sentence IS the answer and belongs on the
   glass, not one hover away. Rule 20260822: a day with no events says "no
   scheduled events on this day", because a day with nothing scheduled is a FACT and an
   empty space is an unanswered question.
   `w` is an absence card; `o.lead` overrides the sentence.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function nothingHere(host, w, o) {
  o = o || {};
  var box = el('div', 'nothing');
  var line = el('div', null, o.lead || (w && w.why ? String(w.why).split('.')[0] + '.' : '—'));
  line.style.cssText = 'color:' + PAL.ink + ';font-size:13px;margin-bottom:4px';
  box.append(line);
  var sub = el('div', null, (w && w.why) || '');
  sub.style.cssText = 'color:' + PAL.dim + ';font-size:11.5px;max-width:62ch';
  box.append(sub);
  if (w && w.read_from) {
    var src = el('div', null, 'read from ' + w.read_from);
    src.style.cssText = 'color:' + PAL.faint + ';font-size:10.5px;margin-top:4px';
    box.append(src);
  }
  host.append(box);
  return box;
}

function wordChip(w) {
  if (!w || !w.word) { var e = el('span'); e.textContent = '—'; return e; }
  /* ── THE NAMED REASON WINS OVER THE CLASS WORD. ──
     `word` is the CLASS and the vocabulary is closed to four, so a face can always reason
     about an absence it has never met. `show` is what this absence is CALLED --
     NOT-STATED, NO-COLUMN<best_day>, NO-CROWNED-RULE. Printing the class where a name
     exists puts four identical ABSENTs on one row of a table whose whole job is telling
     them apart: one means "no take_law column in the file", another means "no best_day
     column", and the reader was shown the same word for both (F6329, third time on this
     glass). The class still rides on the hover, because a reader who needs it needs it. */
  var c = el('span', 'chip'); c.textContent = w.show || w.word;
  c.style.borderColor = PAL.mark; c.style.color = PAL.mark; c.style.cursor = 'help';
  c.title = (w.show ? (w.word + ' — ') : '') + (w.why || '')
          + (w.read_from ? '  —  ' + w.read_from : '');
  return c;
}
/* ── notDrawn: THE CANONICAL EMPTY STATE. A PANE THAT DRAWS NOTHING, AND WHY. ──
   Added UIM65 (§V1.13A; DAYOPS NOTE_UI_PITDRAW f6dadd67ca6e698b §1).

   THE LAW IT EXISTS TO KEEP: "when the pit chip says NOT_YET, the pit line renders NO chart,
   NO coin P&L, NO running result -- the chip is the whole answer. A fallback to canonical
   rows under any aggregation is indistinguishable from evidence and must never happen."

   Every face has the same moment: a selection the STORE cannot answer for. Before this, each
   one hand-rolled its own div and its own sentence, and the Day page drew a full chart from
   canonical rows under a pit label because the empty state was a thing you had to remember
   to build. It is now a function you CALL, so the shape, the word and the hover are the same
   everywhere and a face composes it rather than drawing one (F7502).

   `card` is a stored absence -- {word, show, why, read_from} -- printed by wordChip, so the
   closed class rides on the hover and the NAMED reason is what the reader sees. `o.title` is
   the pane's own heading; `o.note` is one sentence about what is NOT being drawn in its
   place. Returns the host. */
function notDrawn(host, card, o) {
  o = o || {};
  host = host || el('div');
  var head = el('div', 'bar');
  if (o.title) { head.append(el('h3', null, o.title)); }
  head.append(wordChip(card || { word: 'ABSENT' }));
  host.append(head);
  if (o.note) {
    var n = el('div', 'ctx');
    n.textContent = o.note;
    n.style.margin = '8px 0 4px';
    host.append(n);
  }
  return host;
}

/* a stored value as an inline node: the number when there is one, the WORD when there is
   not. Sentences are BUILT from these, never string-concatenated. */
function cell(w, fmt) {
  if (isWord(w)) return wordChip(w);
  var v = unwrap(w);
  if (v == null || v === '') return wordChip({ word: 'ABSENT',
    why: 'the store carries no value in this field', read_from: (w && w.read_from) || '' });
  var s = el('span'); s.textContent = fmt ? fmt(v) : String(v);
  if (w && w.read_from) {
    s.title = (w.fold ? w.fold + ' — ' : '') + 'from ' + w.read_from; s.style.cursor = 'help';
  }
  return s;
}
/* one money cell: the GLYPH is what makes it readable without colour (F3880) */
function moneyCell(td, w, dp) {
  if (isWord(w)) { td.append(wordChip(w)); return td; }
  var n = Number(unwrap(w));
  if (isNaN(n)) { td.textContent = String(unwrap(w) == null ? '' : unwrap(w)); return td; }
  td.className = (td.className ? td.className + ' ' : '') + 'num ' + (n >= 0 ? 'pos' : 'neg');
  td.textContent = moneyGlyph(n) + ' ' + pp(n, dp);
  if (w && w.read_from) td.title = (w.fold ? w.fold + ' — ' : '') + 'from ' + w.read_from;
  return td;
}
/* a chip: the one control shape on every face */
function chip(txt, on, cls) {
  var c = el('span', 'chip' + (on ? ' on' : '') + (cls ? ' ' + cls : ''));
  c.textContent = txt; return c;
}
/* ══ standInOffer(host, offer, onpick) · §V1.41 ═══════════════════════════════════════
   THE DOOR OUT OF A REFUSAL, AND IT HAS TO LOOK LIKE A DOOR.

    The
   buttons WERE on his screen and the click path WORKED -- proved through the real server,
   30 days and real money on the far side of it. They just looked like every other status
   chip on the page, and this page is COVERED in status chips. A control a reader cannot
   tell from a label is not a control.

   So an offer is drawn as a raised, accented, arrowed control with a lead sentence in
   plain words beside it, and it lives in the KIT so the Day page and the Models page
   cannot drift into two different-looking doors out of the same refusal.

   IT IS STILL NOT A FALLBACK. Nothing is read until one is pressed; the press goes on the
   ADDRESS; from then on every number wears STAND-IN. */
function standInOffer(host, offer, onpick) {
  if (!offer || !(offer.offers || []).length) return null;
  var box = el('div');
  box.style.cssText = 'margin:.5em 0;padding:.6em .8em;border:1px solid rgba(57,135,229,.45);'
                    + 'border-radius:8px;background:rgba(57,135,229,.07)';
  var lead = el('div', null,
    'This line has no address in the register yet, so nothing is loaded automatically. '
    + 'These are the finished runs on disk — press one to read it:');
  lead.style.cssText = 'font-size:12.5px;color:var(--ink2);margin-bottom:.45em';
  box.append(lead);
  (offer.offers || []).forEach(function (o) {
    var b = el('button', null, '▸  read ' + o.id + '  ·  ' + o.n_days + ' days');
    b.type = 'button';
    b.style.cssText = 'display:inline-flex;align-items:center;border:1px solid var(--accent);'
                    + 'border-radius:6px;padding:.42em 1.05em;margin:.15em .45em .15em 0;'
                    + 'color:#fff;background:rgba(57,135,229,.22);cursor:pointer;'
                    + 'font:600 12.5px inherit';
    b.onmouseenter = function () { b.style.background = 'rgba(57,135,229,.38)'; };
    b.onmouseleave = function () { b.style.background = 'rgba(57,135,229,.22)'; };
    b.title = 'READ THIS RUN, ON PURPOSE.\n\n' + o.home + '\n\n' + (offer.law || '');
    b.onclick = function () { onpick(o); };
    box.append(b);
  });
  var foot = el('div', null,
    'Whichever you press, every number on the page will be marked STAND-IN until the '
    + 'walk writes into the registered home.');
  foot.style.cssText = 'font-size:11px;color:var(--ink3,#8494ad);margin-top:.4em';
  box.append(foot);
  host.append(box);
  return box;
}
/* ══ factLine(host, groups, o) · §V1.42 ═══════════════════════════════════════════════
   ONE OR TWO NAMED LINES OF FACTS, WHERE TWENTY PILLS USED TO SIT.

   

   HE IS DESCRIBING A SHAPE COLLISION, NOT A TASTE. `.chip` is this program's CONTROL
   shape -- a rounded, bordered, cursor:pointer pill, and the reader has learned that a
   pill is something you press. The Day header had grown to thirteen of them on his own
   screen and three could be pressed. So the reader scans a row of identical lozenges
   hunting for the live ones, and the live ones LOSE, because they are outnumbered by
   labels wearing their clothes. That is the same defect standInOffer was minted for one
   sitting ago ("a control a reader cannot tell from a label is not a control") -- seen
   from the other side: A LABEL A READER CANNOT TELL FROM A CONTROL IS NOT A LABEL EITHER.

   THE RULE THIS FUNCTION FIXES IN ONE PLACE:
     A THING YOU CAN PRESS IS A PILL. A THING THAT ONLY STATES A FACT IS TEXT.

   And it is TEXT WITH A NAME, not a bare value: `money MONEY_20260827.csv` reads without
   a legend, `MONEY_20260827.csv` alone does not. The name is faint, the value is bright,
   and one glance separates them -- which is the whole of what the pill was doing here.

   "ONE OR 2" IS DECIDED BY THE CONTENT, NOT BY THE CALLER, and that is measured, not a
   preference. The first cut always drew one line per group; on the COIN view -- which
   carries only five facts -- those five had been sharing a wrapped row with the line
   selector, so giving them two rows of their own made that header 42px TALLER while
   removing every fake control from it. A compaction that can grow the page is not
   finished. So: few facts, ONE line with each group named inline; many facts, one line
   per group, never more than the caller passed.

   NOTHING IS LOST, WHICH IS THE PRICE OF ADMISSION:
     · G3 -- an absence still wears its NAMED word ON THE FACE (never a blank, never a
       zero), as `△ NO-DIAL-SET`, with the closed class on the hover, exactly as wordChip
       would have printed it inside a pill. The gate counts these words before and after.
     · F3880 -- the glyph rides in front of the colour, so every warning reads in
       greyscale. No fact here is carried by colour alone.
     · The hover keeps the FULL sentence, path and provenance the pill carried. Compaction
       moves detail to the hover; it does not delete it.

   IT LIVES IN THE KIT SO IT CANNOT DRIFT (F7502, CHART_CANON rule 1: a face composes, a
   face does not draw). The Day page and the Models page had already grown two different
   ways of drawing "a label and its value"; a third would have been written the next time
   somebody needed one.

   groups: [{ name, items: [{ name, value, card, why, warn }] }]
     value  a printable fact. A stored word here is treated as `card`.
     card   a stored absence {word, show, why, read_from} -- printed by its NAME.
     why    the full sentence, on hover. An item's own `why` wins over its card's.
     warn   mark this fact for attention: glyph + mark ink (never ink alone).
   o.oneLineUpTo  fold every group onto ONE line at or below this many live items (8).
   o.sep          the separator between facts, default '  ·  '.
   Returns the lines drawn, [] when every group was empty -- an empty line is never
   appended, so nothing below it shifts up into a gap. */
function factLine(host, groups, o) {
  o = o || {};
  var live = [];
  (groups || []).forEach(function (g) {
    if (!g) return;
    var keep = [];
    (g.items || []).forEach(function (it) {
      if (!it) return;
      if (it.card || isWord(it.value) || (it.value != null && it.value !== '')) keep.push(it);
    });
    if (keep.length) live.push({ name: g.name, items: keep });
  });
  if (!live.length) return [];
  var total = live.reduce(function (a, g) { return a + g.items.length; }, 0);
  var fold = total <= (o.oneLineUpTo == null ? 8 : o.oneLineUpTo);

  function newLine() {
    var b = el('div', 'factline');
    b.style.cssText = 'display:block;font-size:11.5px;line-height:1.7;'
                    + 'letter-spacing:.2px;margin:.15em 0 0;'
                    + 'font-variant-numeric:tabular-nums;color:' + PAL.dim;
    return b;
  }
  function name(txt, lead) {
    var n = el('span', null, txt);
    n.style.cssText = 'text-transform:uppercase;letter-spacing:.65px;font-size:10.5px;'
                    + (lead ? '' : 'margin-left:.9em;') + 'margin-right:.7em;color:' + PAL.faint;
    return n;
  }
  function sep(box) {
    var d = el('span', null, o.sep || '  ·  ');
    d.style.color = PAL.faint;
    box.append(d);
  }
  function fact(box, it) {
    /* THE NAME AND ITS VALUE ARE ONE UNBREAKABLE UNIT (UIM62's orphan lesson): a wrapping
       line that puts `money` at the end of one row and its filename at the start of the
       next has produced two facts out of one. */
    var g = el('span');
    g.style.cssText = 'white-space:nowrap';
    var k = el('span', null, it.name + ' ');
    k.style.color = PAL.faint;
    g.append(k);
    var card = it.card || (isWord(it.value) ? it.value : null);
    var v = el('span'), why;
    if (card) {
      /* ══ A CARD WITH NO WORD IS THE `undefined` BUG, AND IT ALMOST SHIPPED. ═══════════
         The first cut printed '△ ' + (card.show || card.word) unguarded, so a malformed
         card -- one carrying a `why` and no word at all -- rendered `△ undefined` on the
         glass. That is the exact family this kit's own `put()` was written against:
         "never textContent a payload blind: that is how '[object Object]' and 'undefined'
         have reached this program's faces three times between them." Caught by C23's
         control case, which exists precisely to be the malformed one.
         THE ANSWER IS wordChip's ANSWER, not a new one. wordChip has answered this
         question since it was written -- a wordless card is an em dash, plainly, with no
         warning ink, because there is no word to shout. A second answer here would be the
         drift this manual exists to stop. */
      var _cw = card.show || card.word;
      v.textContent = _cw ? ('\u25B3 ' + _cw) : '\u2014';
      if (_cw) v.style.color = PAL.mark;
      /* AN ITEM'S OWN `why` WINS OVER THE CARD'S. A face that has a richer sentence for
         this one absence -- the pit line's verbatim i_of_K, say -- used to set it straight
         onto the chip node it had just drawn. It hands it over instead, and the override
         has to survive the handover or the compaction quietly loses a sentence. */
      why = it.why || ((card.show ? card.word + ' — ' : '') + (card.why || '')
          + (card.read_from ? '\n\n' + card.read_from : ''));
    } else {
      v.textContent = (it.warn ? '△ ' : '') + String(it.value);
      v.style.color = it.warn ? PAL.mark : PAL.ink;
      why = it.why || '';
    }
    g.append(v);
    if (why) { g.title = why; g.style.cursor = 'help'; }
    box.append(g);
  }

  var out = [];
  if (fold) {
    var one = newLine();
    live.forEach(function (g, gi) {
      if (g.name) one.append(name(g.name, gi === 0));
      g.items.forEach(function (it, i) { if (i) sep(one); fact(one, it); });
    });
    out.push(one);
  } else {
    live.forEach(function (g) {
      var b = newLine();
      if (g.name) b.append(name(g.name, true));
      g.items.forEach(function (it, i) { if (i) sep(b); fact(b, it); });
      out.push(b);
    });
  }
  if (host && host.append) out.forEach(function (b) { host.append(b); });
  return out;
}

/* a legend: SHORT on the face, long on hover. It sits between a chart and the tables
   under it, so every line it grows is a line of table the reader cannot see. */
function legend(host, items) {
  var lg = el('div', 'leg');
  (items || []).forEach(function (a) {
    var row = el('span', 'leg-i');
    /* ── THE SWATCH DRAWS THE ACTUAL LINE (amendment, 20260823). ──
        -- of a chart whose legend named both in words directly underneath. Words did
       not answer it, because the reader's question was about a PICTURE. A fourth element,
       a[3], is the dash pattern: the swatch then draws the same stroke the series drew, so
       the legend shows what it is talking about instead of describing it. */
    if (a[3] !== undefined) row.append(seriesSwatch({ ink: a[1], dash: a[3] }, 26));
    var sp = el('span'); sp.textContent = a[0];
    if (a[1]) sp.style.color = a[1];
    row.append(sp);
    if (a[2]) { row.title = a[2]; row.style.cursor = 'help'; }
    lg.append(row);
  });
  host.append(lg); return lg;
}

/* ── THE WINDOW: a filter on which stored rows are drawn, and nothing else ────────────
   It travels on the address so a view can be shared, linked and shot. */
function winRead(domain, key) {
  var m = /^(-?\d+)-(-?\d+)$/.exec(new URL(location.href).searchParams.get(key || 'win') || '');
  return m ? winClamp([+m[1], +m[2]], domain) : [domain[0], domain[1]];
}
function winClamp(w, domain, minSpan) {
  var d0 = domain[0], d1 = domain[1], ms = minSpan || Math.max(1, Math.round((d1 - d0) / 288));
  var a = Math.round(w[0]), b = Math.round(w[1]);
  if (!(a >= d0)) a = d0;
  if (!(b > a)) b = a + ms;
  if (b - a < ms) b = a + ms;
  if (b > d1) { b = d1; a = Math.min(a, d1 - ms); }
  if (a < d0) { a = d0; b = Math.max(d0 + ms, Math.min(d1, b)); }
  return [a, b];
}
function winSave(w, domain, key) {
  try {
    var u = new URL(location.href);
    if (w[0] <= domain[0] && w[1] >= domain[1]) u.searchParams.delete(key || 'win');
    else u.searchParams.set(key || 'win', w[0] + '-' + w[1]);
    history.replaceState(null, '', u.toString());
  } catch (e) { /* a face never dies for a URL */ }
}
/* ONE MORE PIECE OF STATE ON THE ADDRESS, and it is a replaceState -- NEVER a navigation.
   winSave does this for the window; anything else a face wants to make shareable (the
   candle grain, a chosen tape) goes through here rather than through a hand-rolled
   history call inside a face. A face that touches history itself has left the canon the
   same way a face that touches createElementNS has. */
function addrSave(key, value) {
  try {
    var u = new URL(location.href);
    if (value == null || value === '') u.searchParams.delete(key);
    else u.searchParams.set(key, String(value));
    history.replaceState(null, '', u.toString());
  } catch (e) { /* an address that cannot be written is not a reason to lose the picture */ }
}
function addrRead(key, dflt) {
  try { var v = new URL(location.href).searchParams.get(key); return v == null ? dflt : v; }
  catch (e) { return dflt; }
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   REFETCH -- CHANGE WHAT THE PAGE SHOWS WITHOUT NAVIGATING TO IT.
   

   WHAT IT REPLACES: a control that needed different DATA used to assign location.href.
   That is a full browser navigation -- the page goes white, THE SCROLL JUMPS TO THE TOP,
   every script re-runs, and the reader loses their place and their zoom. It looked like a
   refresh because it WAS one.

   WHAT THIS DOES INSTEAD: writes the new view onto the address with replaceState (so the
   view stays shareable, linkable and shootable exactly as before), fetches the SAME route's
   payload, and hands it back. The face then redraws the chart and, if it needs to, its
   tables. Nothing else on the page is touched.

   THE STALE-RESPONSE GUARD IS NOT OPTIONAL AND IS THE REASON THIS IS A CANONICAL FUNCTION
   RATHER THAN FOUR LINES IN A FACE. Two quick picks fire two fetches, and the SLOWER one
   can land last and paint the view the reader did NOT choose -- a bug that is invisible on
   a fast machine and permanent on a slow one. Every call takes a sequence number; a late
   arrival is dropped and never drawn.

   AND A FAILED FETCH NEVER BLANKS THE PICTURE. The old view stays on screen and the face
   is handed a WORD saying so (G3) -- an empty chart would claim the store is empty, which
   is the F6329 defect in a picture.

   `refetch(patch, {onpayload, onerror, busy})` -- and it NEVER navigates.
   ══════════════════════════════════════════════════════════════════════════════════════ */
/* ══════════════════════════════════════════════════════════════════════════════════════
   raf(fn) -- ONE RUN PER ANIMATION FRAME, however many times it is asked.
   THE DEFECT THIS EXISTS TO KILL: a drag fires pointermove 60-120 times a second, and the
   handler rebuilt the whole page region every single time. On a 1,440-bar day that was
   ~8,000 DOM nodes built and thrown away per event -- roughly a million node creations a
   second. The browser does not survive that; it does not go slow, IT DIES, and the tab
   comes back as "this page keeps crashing" with no error in the console to explain it.
   Coalescing to a frame is not an optimisation here, it is the difference between a chart
   that works and a tab that crashes. Falls back to a timer where rAF does not exist so the
   headless gates can drive it. */
function raf(fn) {
  if (fn._u2cq) return;                       /* already booked for the next frame */
  fn._u2cq = true;
  var run = function () { fn._u2cq = false; fn(); };
  if (typeof requestAnimationFrame === 'function') requestAnimationFrame(run);
  else setTimeout(run, 16);
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   repaint(map) -- NAMED PAINT REGIONS, so a knob repaints WHAT IT CHANGED and nothing else.
   

       var paint = U2C.repaint({ chart: drawChart, table: drawTable, ... });
       paint('chart')            // a zoom or a pan: only the picture moved
       paint('chart', 'table')   // a filter: the picture and the rows it lists
       paint()                   // a new payload: everything

   Every call is COALESCED THROUGH raf, so a hundred pointer events in a second produce at
   most one repaint per frame, and asking for the same region twice before the frame runs
   paints it once. Regions run in the order they were declared, so a face cannot get a
   half-built page by asking in the wrong order.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function repaint(map) {
  var order = Object.keys(map || {}), want = {}, n = 0;
  var flush = function () {
    var todo = want; want = {}; n = 0;
    order.forEach(function (k) { if (todo[k] && map[k]) map[k](); });
  };
  var ask = function () {
    var names = Array.prototype.slice.call(arguments);
    if (!names.length) names = order;                       /* no argument = everything */
    names.forEach(function (k) { if (!want[k]) { want[k] = true; n++; } });
    if (n) raf(flush);
    return ask;
  };
  ask.now = function () { flush(); return ask; };           /* when a frame is too late */
  ask.regions = order.slice();
  return ask;
}

var _RQSEQ = 0, _RQLANE = {};
/* AMENDED 20261005 (the UI lane): two optional inputs.
   `o.extra` {k: v} goes on the FETCHED url only, never on the address (a pin or a look asks the server for one metric's
   series, part=series, without the page's whole payload; v null drops a key). `o.lane` gives a call its own stale-response
   guard, so a series fetch never drops a page fetch and a page fetch never drops a series fetch; inside one lane the newest
   call still wins, as before. Without them the function is the function it was. */
function refetch(patch, o) {
  o = o || {};
  Object.keys(patch || {}).forEach(function (k) { addrSave(k, patch[k]); });
  var lane = o.lane ? String(o.lane) : '';
  var seq = lane ? (_RQLANE[lane] = (_RQLANE[lane] || 0) + 1) : ++_RQSEQ;
  var latest = function () { return lane ? _RQLANE[lane] : _RQSEQ; };
  var url = '/api' + location.pathname + location.search;
  if (o.extra) {
    try {
      var u = new URL(url, location.origin);
      Object.keys(o.extra).forEach(function (k) {
        if (o.extra[k] == null) u.searchParams.delete(k); else u.searchParams.set(k, String(o.extra[k])); });
      url = u.pathname + u.search;
    } catch (e) { /* an extra that cannot be written leaves the plain address */ }
  }
  if (o.busy) busy(o.busy, true);
  return Promise.resolve()
    .then(function () { return fetch(url); })
    .then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status + ' from ' + url);
      return r.json(); })
    .then(function (p) {
      if (seq !== latest()) return;                  /* a newer pick in this lane already won: drop this */
      if (o.busy) busy(o.busy, false);
      if (o.onpayload) o.onpayload(p, url); })
    .catch(function (e) {
      if (seq !== latest()) return;
      if (o.busy) busy(o.busy, false);
      var card = { word: 'BREAK', read_from: url,
        why: 'this view was asked for and the server did not answer (' +
             ((e && e.message) || e) + '). NOTHING ON SCREEN WAS CHANGED: what you are ' +
             'looking at is the view that loaded last, not the one you just picked.' };
      if (o.onerror) o.onerror(card); });
}

/* THE ONE BUSY LOOK, so no face invents a spinner. It DIMS and stops taking clicks; it does
   NOT blank -- blanking is precisely what made the old navigation feel like a page refresh,
   and a reader who can still see the last picture has not lost their place. */
function busy(node, on) {
  if (!node) return node;
  if (on) {
    node.setAttribute('data-busy', '1');
    node.style.opacity = '.45'; node.style.pointerEvents = 'none';
  } else {
    node.removeAttribute('data-busy');
    node.style.opacity = ''; node.style.pointerEvents = '';
  }
  return node;
}

function winLabel(w, domain) {
  return clock(w[0]) + '–' + clockEnd(w[1]) + '  ·  ' + (w[1] - w[0]) +
         ' of ' + (domain[1] - domain[0]) + ' min';
}
/* the tick step that keeps an axis from crowding: the same stored rows, labelled coarser
   or finer as the window allows. Never a change of grain. */
function tickStep(span, maxTicks) {
  var steps = [1, 2, 5, 10, 15, 30, 60, 120, 180, 360, 720, 1440];
  for (var i = 0; i < steps.length; i++) if (span / steps[i] <= (maxTicks || 9)) return steps[i];
  return steps[steps.length - 1];
}

/* ── THE FRAME: every chart starts here ─────────────────────────────────────────────
   frame() returns the chart object every other function takes as its first argument. */
var _uid = 0;
/* the pointer's last CLIENT position, module-wide: a redraw replaces the svg and the
   crosshair has to come back where the pointer actually is (crosshair(), note 2). */
var _XHC = null;
/* THE ROOM A VALUE AXIS NEEDS, in one place. Seven glyphs of money plus a little air:
   every caller that draws one asks for the same width, so no chart gets a gutter that
   happens to fit its own numbers and clips the next seat's. */
var AXIS_W = 52;

function frame(o) {
  o = o || {};
  var ch = {
    W: o.w || 1180, H: o.h || 400, L: o.left == null ? 50 : o.left,
    /* A CALLER THAT WILL DRAW A VALUE AXIS RESERVES ITS ROOM (AXIS_W) rather than guessing.
       Every chart on this page passed right:14, which fits "9.9" and clips "+170.75". */
    R: o.valueAxis ? Math.max(o.right == null ? 0 : o.right, AXIS_W)
                   : (o.right == null ? 15 : o.right),
    domain: o.domain || [0, 1440],
    win: null, counts: {}, bands: {}, id: 'u2c' + (++_uid)
  };
  ch.win = winClamp(o.win || ch.domain, ch.domain, o.minSpan);
  ch.svg = svgEl('svg', { viewBox: '0 0 ' + ch.W + ' ' + ch.H, tabindex: '0',
                          'data-u2c': '1' });
  ch.svg.style.width = '100%'; ch.svg.style.height = 'auto';
  ch.svg.style.outline = 'none'; ch.svg.style.touchAction = 'none';
  var defs = svgEl('defs');
  defs.innerHTML =
    '<pattern id="' + ch.id + '-hatch" width="7" height="7" patternTransform="rotate(45)" ' +
    'patternUnits="userSpaceOnUse"><line x1="0" y1="0" x2="0" y2="7" stroke="' + PAL.bleed +
    '" stroke-width="2.2" opacity=".5"/></pattern>' +
    /* A SECOND HATCH, LEANING THE OTHER WAY. The v1.2 block and the v1.3-only block must be
       told apart by a reader who cannot use colour (F3880), so the two differ by ANGLE:
       v1.2 keeps the dashed outline it has always had, v1.3-only wears this mirrored hatch.
       Two hues that lean the same way would be one mark to half the people looking. */
    '<pattern id="' + ch.id + '-hatch13" width="6" height="6" patternTransform="rotate(-45)" ' +
    'patternUnits="userSpaceOnUse"><line x1="0" y1="0" x2="0" y2="6" stroke="' + PAL.mark +
    '" stroke-width="1.8" opacity=".85"/></pattern>' +
    '<clipPath id="' + ch.id + '-clip"><rect x="' + (ch.L - 1) + '" y="0" width="' +
    (ch.W - ch.L - ch.R + 2) + '" height="' + ch.H + '"/></clipPath>';
  ch.svg.append(defs);
  ch.hatch = 'url(#' + ch.id + '-hatch)';
  ch.hatch13 = 'url(#' + ch.id + '-hatch13)';
  /* THREE LAYERS. Paint order is a property of WHAT a thing is, not of when a face
     happened to call it: rules and washes behind, series in the clipped plot, labels and
     axes in front. Getting this wrong once painted a zero rule over the P&L line it was
     supposed to sit behind. */
  ch.backLayer = svgEl('g'); ch.svg.append(ch.backLayer);
  ch.plot = svgEl('g', { 'clip-path': 'url(#' + ch.id + '-clip)' });
  ch.svg.append(ch.plot);
  ch.frontLayer = svgEl('g'); ch.svg.append(ch.frontLayer);
  /* X maps a DOMAIN position to the frame, through the window. OX ignores the window --
     it is the whole-domain axis the overview and any always-whole-day strip stands on. */
  ch.X = function (v) { return ch.L + (v - ch.win[0]) / (ch.win[1] - ch.win[0]) * (ch.W - ch.L - ch.R); };
  ch.OX = function (v) { return ch.L + (v - ch.domain[0]) / (ch.domain[1] - ch.domain[0]) * (ch.W - ch.L - ch.R); };
  ch.xToVal = function (x) { return ch.win[0] + (x - ch.L) / (ch.W - ch.L - ch.R) * (ch.win[1] - ch.win[0]); };
  ch.xToDomain = function (x) { return ch.domain[0] + (x - ch.L) / (ch.W - ch.L - ch.R) * (ch.domain[1] - ch.domain[0]); };
  ch.span = function () { return ch.win[1] - ch.win[0]; };
  ch.pxPer = function () { return (ch.W - ch.L - ch.R) / ch.span(); };
  ch.tally = function (kind, n) { ch.counts[kind] = (ch.counts[kind] || 0) + (n || 1); };
  ch.add = function (node, kind) { if (kind) { node.setAttribute('data-kind', kind); ch.tally(kind); }
    ch.frontLayer.append(node); return node; };
  ch.back = function (node, kind) { if (kind) { node.setAttribute('data-kind', kind); ch.tally(kind); }
    ch.backLayer.append(node); return node; };
  ch.clip = function (node, kind) { if (kind) { node.setAttribute('data-kind', kind); ch.tally(kind); }
    ch.plot.append(node); return node; };
  return ch;
}
/* a named horizontal band. Everything drawn is drawn INTO a band, so no y is ever loose. */
function band(ch, name, y0, y1) {
  var bd = { ch: ch, name: name, y0: y0, y1: y1, lo: 0, hi: 1,
             Y: function (v) { return y0 + (1 - v) * (y1 - y0); },
             toVal: function (y) { return 1 - (y - y0) / ((y1 - y0) || 1); } };
  ch.bands[name] = bd; return bd;
}
/* the band's value scale, from the visible slice's own stored min and max. Two permitted
   folds and a pad -- never a smoothing, and never a scale invented from nothing. */
function scale(bd, lo, hi, padFrac) {
  if (lo == null || hi == null || !isFinite(lo) || !isFinite(hi)) { lo = 0; hi = 1; }
  var pad = (hi - lo) * (padFrac == null ? 0 : padFrac) || 0;
  bd.lo = lo - pad; bd.hi = hi + pad;
  if (bd.hi === bd.lo) bd.hi = bd.lo + 1;
  bd.Y = function (v) { return bd.y0 + (bd.hi - v) / (bd.hi - bd.lo) * (bd.y1 - bd.y0); };
  /* THE INVERSE OF Y. The crosshair prints the value under the pointer and it must be
     THIS BAND'S OWN arithmetic -- a second copy of this formula anywhere else is a fork
     waiting to drift out of step with the scale it claims to read. */
  bd.toVal = function (y) {
    return bd.hi - (y - bd.y0) / ((bd.y1 - bd.y0) || 1) * (bd.hi - bd.lo); };
  return bd;
}
/* the min and max of a list of stored numbers, nulls skipped. The only reduction in this
   kit, and it is the two folds R6 permits. */
function extent(values) {
  var lo = null, hi = null;
  (values || []).forEach(function (v) {
    if (v == null || !isFinite(v)) return;
    if (lo == null || v < lo) lo = v;
    if (hi == null || v > hi) hi = v;
  });
  return [lo, hi];
}
/* a minute-indexed array (nulls = the store has no row) into the point list line() takes */
function fromIndex(arr, from) {
  var out = [], base = from || 0;
  (arr || []).forEach(function (v, i) { out.push({ x: base + i, y: v }); });
  return out;
}

/* ── THE GRID AND ITS TICKS ─────────────────────────────────────────────────────────
   .
   A gridline is a PLACEMENT decision about where to put a line, never a change to a
   stored value: niceTicks picks round levels off a fixed ladder so the labels read, and
   the series is untouched underneath. */
function niceTicks(lo, hi, n) {
  var span = hi - lo;
  if (!(span > 0) || !isFinite(span)) return [lo];
  var raw = span / (n || 5);
  var mag = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10));
  var norm = raw / mag, step;
  if (norm <= 1) step = 1; else if (norm <= 2) step = 2;
  else if (norm <= 2.5) step = 2.5; else if (norm <= 5) step = 5; else step = 10;
  step *= mag;
  var out = [], t = Math.ceil(lo / step) * step, guard = 0;
  for (; t <= hi + step * 1e-9 && guard < 200; t += step, guard++) out.push(+t.toFixed(10));
  return out;
}
function grid(bd, o) {
  o = o || {};
  var ch = bd.ch, n = 0, col = o.colour || PAL.soft;
  var vals = o.values || niceTicks(bd.lo, bd.hi, o.rows || 5);
  vals.forEach(function (v) {
    var y = bd.Y(v);
    if (y < bd.y0 - 0.5 || y > bd.y1 + 0.5) return;
    ch.back(svgEl('line', { x1: ch.L, y1: y, x2: ch.W - ch.R, y2: y, stroke: col,
                            'stroke-width': .8 }), 'gridline'); n++;
  });
  if (o.times !== false) {
    var step = tickStep(ch.span(), o.maxTicks);
    for (var t = Math.ceil(ch.win[0] / step) * step; t <= ch.win[1]; t += step) {
      var x = ch.X(t);
      if (x < ch.L || x > ch.W - ch.R) continue;
      ch.back(svgEl('line', { x1: x, y1: bd.y0, x2: x, y2: bd.y1, stroke: col,
                              'stroke-width': .8 }), 'gridline'); n++;
    }
  }
  return { drawn: n, values: vals };
}

/* ── AXES AND SCALES ───────────────────────────────────────────────────────────────── */
function timeAxis(ch, o) {
  o = o || {};
  /* V2.116: a chart drawn narrower than 480 px (a phone) gets at most 4 time labels, so they never run into each other */
  var step = tickStep(ch.span(), o.maxTicks || (ch.W < 480 ? 4 : null)), first = Math.ceil(ch.win[0] / step) * step, n = 0;
  for (var t = first; t <= ch.win[1]; t += step) {
    var x = ch.X(t);
    if (x < ch.L - 1 || x > ch.W - ch.R + 1) continue;
    if (o.tickY != null) ch.clip(svgEl('line', { x1: x, y1: o.tickY, x2: x, y2: o.tickY + 4,
                                                 stroke: PAL.line }), 'tick');
    ch.add(svgText({ x: Math.min(x, ch.W - 46), y: o.y,
                     'text-anchor': t === first ? 'start' : 'middle', fill: PAL.dim },
                   (o.fmt || clockEnd)(t)), 'axislabel');
    n++;
  }
  return n;
}
/* the visible value range, named, each label on its own backing so nothing runs under it */
function valueScale(bd, o) {
  o = o || {};
  var ch = bd.ch, dp = o.dp == null ? ((bd.hi - bd.lo) < 1 ? 4 : 2) : o.dp;
  var n = 0;
  /* ── THE LABEL ENDS AT THE EDGE AND GROWS INWARD, ALWAYS. ──
     
     It was start-anchored at the plot's right edge and ran OUTWARD into a 14px margin, so
     "+170.75" needed 45px, got 10, and the viewBox cut the rest. Anchored at the far edge
     instead it can never be clipped: a long number eats into the gutter it was given, and
     if the gutter is short it overlaps the plot -- which is visible and fixable, where a
     silent truncation is neither. AXIS_W is what to reserve; frame({valueAxis:true}) does. */
  function lab(txt, yy, col) {
    var t = String(txt);
    ch.add(svgText({ x: ch.W - 3, y: yy, 'text-anchor': 'end', fill: col,
                     style: 'font:10.5px sans-serif' }, t), 'scalelabel');
    n++;
  }
  /* a number at EVERY gridline, in the gutter to the right of the plot -- so nothing on
     the chart runs under a label and no label needs a patch of background to survive. */
  /* AMENDED 20261006 (the UI lane, round 11; the owner's pick "Short titles, short numbers"): o.compact prints a tick of 1,000 or
     more as k, M or B with the decimals its gridline step needs (1M, 500k, 12.5k, 1.00025M: never two gridlines alike, never a
     rounded gridline); smaller ticks as before. A format of the gridline's own number, never a stored value. */
  var tstep = (o.ticks && o.ticks.length > 1) ? Math.abs(o.ticks[1] - o.ticks[0]) : 0;
  function cnum(v) {
    var a = Math.abs(v), u = a >= 1e9 ? [1e9, 'B'] : a >= 1e6 ? [1e6, 'M'] : a >= 1e3 ? [1e3, 'k'] : null;
    if (!u) return Number(v).toFixed(dp);
    var st = tstep / u[0], d = 0;
    while (d < 9 && st > 0 && Math.abs(Math.round(st * Math.pow(10, d)) - st * Math.pow(10, d)) > 1e-6) d++;
    return String(Number((v / u[0]).toFixed(d))) + u[1];
  }
  if (o.ticks) {
    o.ticks.forEach(function (v) {
      var y = bd.Y(v);
      if (y < bd.y0 - 0.5 || y > bd.y1 + 0.5) return;
      lab(o.compact ? cnum(v) : Number(v).toFixed(dp), y + 3.5, PAL.dim);
    });
  } else {
    lab(Number(bd.hi).toFixed(dp), bd.y0 + (o.inset == null ? 10 : o.inset), PAL.dim);
    lab(Number(bd.lo).toFixed(dp), bd.y1 - 2, PAL.dim);
  }
  if (o.name) ch.add(svgText({ x: ch.W - 2, y: bd.y1 + 12, 'text-anchor': 'end',
    fill: PAL.faint, style: 'font:9px sans-serif' }, o.name), 'note');
  return n;
}
function zeroRule(bd, v) {
  var ch = bd.ch;
  return ch.back(svgEl('line', { x1: ch.L, y1: bd.Y(v || 0), x2: ch.W - ch.R, y2: bd.Y(v || 0),
                                stroke: PAL.line, 'stroke-dasharray': '3 4' }), 'zerorule');
}
function title(ch, x, y, text, colour) {
  return ch.add(svgText({ x: x, y: y, fill: colour || PAL.ink, 'font-weight': '600' }, text), 'title');
}
function note(ch, x, y, text, o) {
  o = o || {};
  var n = svgText({ x: x, y: y, fill: o.colour || PAL.dim, 'text-anchor': o.anchor,
                    style: o.small ? 'font:10px sans-serif' : null,
                    'font-weight': o.bold ? '700' : null }, text);
  if (o.why) why(n, o.why);
  return ch.add(n, 'note');
}

/* ── THE SERIES: the things we print ────────────────────────────────────────────────── */
/* A LINE THAT BREAKS. A null y is a minute the store has no row for; the line STOPS and
   starts again after it. It is never bridged, at any zoom. This is the one function that
   carries the no-interpolation law, which is why no face may draw a polyline itself. */
function line(bd, points, o) {
  o = o || {};
  var ch = bd.ch, seg = [], segs = [], drawn = 0;
  var dotsOn = o.dots !== false && ch.pxPer() >= (o.dotAt || 9);
  /* WALK ONLY THE WINDOW'S OWN ROWS, plus one either side so the line enters and leaves
     the frame instead of stopping short of it. Drawing the whole domain and leaning on the
     clip would put thousands of invisible points in the DOM and, worse, would make "how
     many rows are drawn" unmeasurable -- which is the number C19 uses to prove nothing was
     merged. Points are expected in x order. */
  var lo = ch.win[0] - 1, hi = ch.win[1] + 1;
  (points || []).forEach(function (pt) {
    if (pt.x < lo || pt.x > hi) return;
    if (pt.y == null) { if (seg.length) segs.push(seg); seg = []; return; }
    seg.push(ch.X(pt.x).toFixed(1) + ',' + bd.Y(pt.y).toFixed(1)); drawn++;
  });
  if (seg.length) segs.push(seg);
  segs.forEach(function (s) {
    var pl = svgEl('polyline', { points: s.join(' '), fill: 'none',
                                 stroke: o.colour || PAL.tape,
                                 'stroke-width': o.width || (dotsOn ? 1.7 : 1.4),
                                 'stroke-dasharray': o.dash || null });
    why(pl, o.why); ch.clip(pl, 'line');
  });
  /* when the window is open enough that one stored row is several pixels wide, the rows
     are shown AS rows. That is the honest picture of what the store holds. */
  if (dotsOn) {
    (points || []).forEach(function (pt) {
      if (pt.y == null || pt.x < lo || pt.x > hi) return;
      ch.clip(svgEl('circle', { cx: ch.X(pt.x), cy: bd.Y(pt.y), r: o.dotR || 1.8,
                                fill: o.colour || PAL.tape }), 'dot');
    });
  }
  return { drawn: drawn, segments: segs.length };
}
/* A SPARK LINE (UI2 V2.27, refactor R5, the charts). A short run of stored values
   oldest first (one a day, one a minute), each at its own place on the run's own lowest-to-highest scale, drawn by line(): a null is a
   row the store does not have, so the line BREAKS there. The newest row, when it holds a value, wears a dot (mark's ink when o.hot). No axis and no
   label: the tile around it names the series and its span. Returns the svg for the caller to place, with .counts {rows, drawn, gaps}.
   o: {w, h, hot, why, colour}. The svg keeps the given height and stretches to its box's width (preserveAspectRatio none).
   V2.28: o.series [{values, role}] draws several runs on ONE shared scale (longs and shorts), each in its role's ink with its own newest
   dot; .counts then names the first run and .counts.series each run. */
function spark(values, o) {
  o = o || {};
  function norm(vs) { return (vs || []).map(function (x) { x = unwrap(x); return (x == null || x === '' || !isFinite(Number(x))) ? null : Number(x); }); }
  var S = Array.isArray(o.series) && o.series.length ? o.series.map(function (x) { return { v: norm(x.values), role: x.role, dash: x.dash }; })
                                                     : [{ v: norm(values), role: null }];
  var badRole = S.filter(function (x) { return x.role != null && !TC_ROLE[x.role]; })[0];
  if (badRole) { var rb = el('div', 'spark-break'); rb.setAttribute('data-kind', 'spark'); rb.setAttribute('data-word', 'BREAK');
    nothingHere(rb, { word: 'BREAK', why: 'a spark run names role "' + badRole.role + '"; the roles are tape, money, bleed, mark, ink and dim.' });
    rb.counts = { rows: 0, drawn: 0, gaps: 0, refused: 'BREAK' }; return rb; }
  var n = 0, all = [];
  S.forEach(function (x) { n = Math.max(n, x.v.length); all = all.concat(x.v); });
  var w = o.w || 200, h = o.h || 34;
  var ch = frame({ w: w, h: h, left: 3, right: 4, domain: [0, Math.max(1, n - 1)] });
  ch.svg.setAttribute('preserveAspectRatio', 'none'); ch.svg.style.height = h + 'px'; ch.svg.setAttribute('data-kind', 'spark');
  var bd = band(ch, 'spark', 3, h - 3), ex = extent(all);
  scale(bd, ex[0], ex[1]);
  var counts = [];
  S.forEach(function (x) {
    var ink = x.role != null && PAL[x.role] ? PAL[x.role] : (o.colour || PAL.tape);
    var off = n - x.v.length;                                /* a shorter run ends at the newest row, as its rows do */
    var pts = x.v.map(function (y, i) { return { x: n > 1 ? i + off : 0.5, y: y }; });
    var L = line(bd, pts, { dots: false, colour: ink, width: 1.4, why: o.why, dash: S.length > 1 && x.dash ? x.dash : null });
    var last = -1; x.v.forEach(function (y, i) { if (y != null) last = i; });
    if (last >= 0 && last === x.v.length - 1) {
      var fill = S.length > 1 ? ink : (o.hot ? PAL.mark : PAL.ink);
      var d = svgEl('circle', { cx: ch.X(pts[last].x), cy: bd.Y(x.v[last]), r: 2.6, fill: fill });
      why(d, o.why); ch.clip(d, 'newest');
    }
    counts.push({ rows: x.v.length, drawn: L.drawn, gaps: x.v.length - L.drawn });
  });
  ch.svg.counts = { rows: counts[0].rows, drawn: counts[0].drawn, gaps: counts[0].gaps };
  if (S.length > 1) ch.svg.counts.series = counts;
  return ch.svg;
}
/* A CUMULATIVE SERIES HOLDS, THEN JUMPS. A straight segment between two booked points
   says the money accrued gradually between them. It did not. step() is the only lawful
   way to draw a running total on this platform. */
function step(bd, points, o) {
  o = o || {};
  var ch = bd.ch, w0 = ch.win[0], w1 = ch.win[1];
  var start = o.start == null ? 0 : o.start, prev = start, end = start, n = 0;
  (points || []).forEach(function (pt) { if (pt.x <= w0) { prev = pt.y; start = pt.y; } });
  var d = 'M' + ch.X(w0) + ',' + bd.Y(start);
  (points || []).forEach(function (pt) {
    if (pt.x < w0 || pt.x > w1) { if (pt.x <= w1) end = pt.y; return; }
    d += ' L' + ch.X(pt.x).toFixed(1) + ',' + bd.Y(prev).toFixed(1) +
         ' L' + ch.X(pt.x).toFixed(1) + ',' + bd.Y(pt.y).toFixed(1);
    prev = pt.y; end = pt.y; n++;
  });
  d += ' L' + ch.X(w1) + ',' + bd.Y(end);
  /* A SECOND running total on one band must not read as one series with the first, so
     step() takes a dash. Added 20260822 for the conductor's twin line -- in the kit, not
     in the face, so the next twin anywhere gets it for free. */
  var pa = svgEl('path', { d: d, fill: 'none', stroke: o.colour || moneyColour(end),
                           'stroke-dasharray': o.dash || null,
                           'stroke-width': o.width || 1.7 });
  why(pa, o.why); ch.clip(pa, 'step');
  return { drawn: n, last: end };
}
/* ONE BODY PER STORED ROW, at every zoom. Grouping bars into a coarser candle is
   re-bucketing and this platform does not do it, so this function cannot. */
function candles(bd, bars, o) {
  o = o || {};
  /* GRAIN (owner, 20260821). A body is as wide as the stretch of time it stands for: one
     minute at grain 1, sixty at grain 60. The bucketing itself is bucket()'s job and its
     four folds are all in R6's permitted list -- this function only DRAWS what it is
     handed, and refuses to invent a bar that bucket() did not emit. */
  var G = Math.max(1, Math.round(o.grain || 1));
  var ch = bd.ch, slot = ch.pxPer() * G, bw = Math.max(0.7, slot * 0.62);
  var drawn = 0, offScale = 0, partial = 0, marked = o.marked || {};
  var hoverable = bw >= 2;
  (bars || []).forEach(function (b) {
    var bEnd = b.x1 == null ? b.x : b.x1;
    if (bEnd < ch.win[0] - 1 || b.x > ch.win[1]) return;
    if (b.h > bd.hi || b.l < bd.lo) { offScale++; return; }
    var up = b.c >= b.o, x = ch.X(b.x) + slot / 2, col = up ? PAL.money : PAL.bleed;
    ch.clip(svgEl('line', { x1: x, y1: bd.Y(b.h), x2: x, y2: bd.Y(b.l), stroke: col,
                            'stroke-width': Math.min(1.2, .5 + slot / 20), opacity: .7 }), 'wick');
    var yo = bd.Y(Math.max(b.o, b.c));
    /* A PARTIAL BUCKET IS DRAWN DASHED AND SAYS SO. The old refusal to group bars was
       right about one thing: a fat candle must never swallow a dark minute. bucket()
       drops an empty bucket entirely so the hatch below survives; a bucket that holds
       SOME of its minutes is drawn as the incomplete thing it is, not as a whole bar. */
    var isPart = !!b.partial;
    /* THE FILL IS A FLAT COLOUR, AND THAT IS A CORRECTION, NOT A SHORTCUT.
       This used to fill every DOWN body with ch.hatch. Two things were wrong with it.
       ONE, MEANING: the hatch is the kit's word for WHERE THE STORE HAS NO ROW -- that is
       what gaps() draws and what the manual says it means. Using the same texture for
       "this bar closed lower" gives one picture two meanings, which is the F6329 defect
       drawn instead of written. TWO, COST: a rotated <pattern> fill is rasterised per
       node, and a full day is ~600 of them; rebuilt on every frame of a drag it is one of
       the three things that was killing the tab. Colour still carries the direction
       (blue = up, orange = down, F3880, never green/red) and the wick and outline agree. */
    var body = svgEl('rect', { x: x - bw / 2, y: yo, width: bw,
                               height: Math.max(.8, bd.Y(Math.min(b.o, b.c)) - yo),
                               fill: up ? 'rgba(91,157,255,.40)' : 'rgba(217,89,38,.42)',
                               stroke: col, 'stroke-width': isPart ? .8 : .4,
                               'stroke-dasharray': isPart ? '2 1.5' : null,
                               opacity: .85 });
    if (isPart) partial++;
    /* PROVENANCE PER BODY ONLY WHILE A BODY CAN BE POINTED AT. Below ~2px a body cannot be
       hovered -- the pointer cannot land on it -- so a <title> there is a hover phrase no
       human can ever reach: the "check that cannot fail" family, in a picture. It also cost
       a full day 1,500 extra elements holding a quarter of a megabyte of text, rebuilt on
       every frame of a drag. The series keeps its provenance either way: hoverable() is
       false only when the window is too wide to read a body, and the window chip says so
       and tells the reader to open it or coarsen the grain. */
    if (bw >= 2) {
      var stamp = G === 1 ? clock(b.x)
                : clock(b.x) + '–' + clockEnd(bEnd) + '  ·  ' + (b.n == null ? '?' : b.n) +
                  ' of ' + G + ' stored minute(s)' + (isPart ? '  ·  PARTIAL BUCKET' : '');
      why(body, o.why, stamp + '\nO ' + b.o + '  H ' + b.h + '  L ' + b.l + '  C ' + b.c);
    }
    ch.clip(body, 'candle');
    if (marked[b.x]) ch.clip(svgEl('rect', { x: x - bw / 2 - 1.5, y: bd.y0, width: bw + 3,
      height: bd.y1 - bd.y0, fill: 'none', stroke: PAL.mark, 'stroke-width': 1,
      'stroke-dasharray': '2 2' }), 'candlemark');
    drawn++;
  });
  return { drawn: drawn, offScale: offScale, partial: partial, grain: G,
           bodyPx: bw, hoverable: hoverable };
}
/* A BAR STRIP on a band. axis:'window' moves with the zoom; axis:'domain' stays on the
   whole day and DIMS what the window does not cover -- which is right for any series
   whose grain is coarser than the zoom (an hour bar stretched across a one-hour window
   is one bar the width of the chart, and says nothing). */
function bars(bd, items, o) {
  o = o || {};
  var ch = bd.ch, mapX = o.axis === 'domain' ? ch.OX : ch.X;
  var vals = (items || []).map(function (it) { return Math.abs(Number(it.v) || 0); });
  var maxAbs = Math.max.apply(null, vals.concat([o.floor || 0.001]));
  var drawn = 0;
  (items || []).forEach(function (it) {
    var x0 = mapX(it.x0), x1 = mapX(it.x1);
    if (o.axis !== 'domain' && (it.x1 < ch.win[0] || it.x0 > ch.win[1])) return;
    var v = Number(it.v) || 0, up = v >= 0;
    var inWin = it.x1 > ch.win[0] && it.x0 < ch.win[1];
    var h = Math.abs(v) / maxAbs * (o.cap || 24);
    var r = svgEl('rect', { x: x0, y: up ? o.base - h : o.base,
                            width: Math.max(2, (x1 - x0) * (o.fill || .64)),
                            height: Math.max(v === 0 ? 0.6 : 2, h),
                            fill: moneyColour(v), opacity: inWin ? (up ? 1 : .85) : .30 });
    /* ── A BAR'S NATURE, CARRIED BY ITS OUTLINE (amendment, 20260823). ──
       A day the model's fit had ALREADY SEEN and a day it had not are the same number and
       a different FACT, so they must not look the same. `it.dash` draws the seen ones
       hollow: visible without colour (F3880) and unmistakable in a screenshot. That the
       two are never SUMMED is the read path's law; this is only how the eye is told. */
    if (it.dash) {
      r.setAttribute('stroke', moneyColour(v));
      r.setAttribute('stroke-dasharray', '2 2');
      r.setAttribute('stroke-width', '1');
      r.setAttribute('fill', 'none');
    }
    why(r, it.why, (it.label || '') + '  ' + moneyGlyph(v) + ' ' + pp(v) +
        (it.dash ? '  ·  the fit had already seen this day' : '') +
        (o.axis === 'domain' ? (inWin ? '  ·  inside the window' : '  ·  outside the window') : ''));
    /* A BAR CAN BE A DOOR (amendment): the owner asked that clicking a day open that day. */
    if (o.onpick && it.key != null) {
      r.style.cursor = 'pointer';
      r.addEventListener('click', (function (k) { return function () { o.onpick(k); }; })(it.key));
    }
    (o.axis === 'domain' ? ch.add : ch.clip)(r, 'bar');
    drawn++;
  });
  if (o.axis === 'domain' && ch.span() < (ch.domain[1] - ch.domain[0])) {
    ch.add(svgEl('rect', { x: ch.OX(ch.win[0]), y: o.base - (o.cap || 24) - 4,
                           width: Math.max(3, ch.OX(ch.win[1]) - ch.OX(ch.win[0])),
                           height: (o.cap || 24) * 2 + 8, fill: 'none', stroke: PAL.money,
                           'stroke-width': 1, 'stroke-dasharray': '3 3', opacity: .8 }), 'winbox');
  }
  /* A BAND THAT DREW VALUES DECLARES THE RULER IT DREW THEM WITH, so the crosshair can
     read this band too. bars() lays its own bars out from base/cap rather than from bd.Y,
     so only the INVERSE is set here -- touching bd.Y would move bars already drawn. */
  bd.lo = -maxAbs; bd.hi = maxAbs;
  bd.toVal = (function (base, cap, mx) {
    return function (y) { return (base - y) / (cap || 1) * mx; };
  })(o.base, (o.cap || 24), maxAbs);
  return { drawn: drawn, maxAbs: maxAbs };
}
/* A MARKED SPAN: a wash for its extent and a RIBBON along the top for its weight, so the
   span reads in greyscale and never swallows the line under it. */
function zones(bd, items, o) {
  o = o || {};
  var ch = bd.ch, rib = o.ribbon == null ? 0 : o.ribbon, drawn = 0;
  /* ── THE WASH MUST NOT COMPOUND. ──
     

     IT INDICATED NOTHING, AND IT WAS LYING. Each window was painted as its own translucent
     rectangle, so wherever windows OVERLAPPED the alpha stacked. Measured on 20260820: 44
     windows, overlapping up to SIXTEEN deep, so a 0.06 wash compounded to 0.63 -- ten times
     the intensity of a single storm. The eye reads "darker = worse"; the picture actually
     said "more episodes overlap here", which is a COUNT, not a severity. And it inverted
     the fact it was nearest to: one SEVERE window (0.10) rendered LIGHTER than three
     overlapping SMALL ones (0.169).

     So the wash is painted ONCE per covered stretch, at one opacity, from the union of the
     windows. Severity keeps riding the RIBBON, where weight belongs and where one episode
     is one mark. Colour never carries a fact by accident again here (F3880). */
  if (o.flatWash !== false && (items || []).length > 1) {
    var iv = (items || []).map(function (z) {
      return [Math.max(ch.win[0], z.x0),
              Math.min(ch.win[1], z.x1 == null ? ch.domain[1] : z.x1)];
    }).filter(function (v) { return v[1] > v[0]; }).sort(function (a, b) { return a[0] - b[0]; });
    var merged = [];
    iv.forEach(function (v) {
      var last = merged[merged.length - 1];
      if (last && v[0] <= last[1]) { last[1] = Math.max(last[1], v[1]); }
      else { merged.push([v[0], v[1]]); }
    });
    var flat = o.wash == null ? 0.07 : o.wash;
    merged.forEach(function (v) {
      var fx = ch.X(v[0]), fw = Math.max(2, ch.X(v[1]) - fx);
      var fr = svgEl('rect', { x: fx, y: bd.y0 + rib, width: fw,
                               height: bd.y1 - bd.y0 - rib,
                               fill: o.colour || PAL.mark, opacity: flat });
      why(fr, o.washWhy || ('a stretch the conductor called weather. It is ONE wash however '
                            + 'many episodes overlap here — the depth of the colour is not a '
                            + 'severity, and severity rides the ribbon above.'));
      ch.clip(fr, 'zonewash');
    });
  }
  (items || []).forEach(function (z) {
    if (z.x1 < ch.win[0] || z.x0 > ch.win[1]) return;
    var x0 = ch.X(z.x0), wid = Math.max(2, ch.X(z.x1) - x0);
    var wash = z.wash == null ? .05 : z.wash, ribo = z.weight == null ? .6 : z.weight;
    var g = svgEl('g');
    /* the per-item wash only when there is no flat one -- otherwise they stack again, which
       is the whole defect. A LIT zone still gets its own, because a reader asked for it. */
    if (z.lit || o.flatWash === false || (items || []).length <= 1) {
      g.append(svgEl('rect', { x: x0, y: bd.y0 + rib, width: wid, height: bd.y1 - bd.y0 - rib,
                               fill: o.colour || PAL.mark, opacity: z.lit ? .22 : wash }));
    }
    /* the ribbon is only a ribbon when it has height. A zero-height one would still be
       counted by anything measuring bands, and the price-band wash calls this with 0. */
    if (rib > 0) g.append(svgEl('rect', { x: x0, y: bd.y0, width: wid, height: rib,
                             'data-band': '1',
                             fill: o.colour || PAL.mark, opacity: z.lit ? 1 : ribo }));
    if (z.broken) g.append(svgEl('line', { x1: x0, y1: bd.y0 + rib / 2, x2: x0 + wid,
      y2: bd.y0 + rib / 2, stroke: PAL.card, 'stroke-width': 2.4, 'stroke-dasharray': '3 3' }));
    if (z.glyph && (z.heavy || z.lit)) {
      g.append(svgText({ x: x0 + wid / 2 - 4, y: bd.y0 + rib + 12, fill: o.colour || PAL.mark,
                         opacity: z.lit ? 1 : .8 }, z.glyph));
    }
    why(g, z.why); ch.clip(g, 'zone'); drawn++;
    if (z.lit && z.label) {
      ch.add(svgText({ x: Math.min(Math.max(ch.L + 4, x0 + wid + 6), ch.W - 250),
                       y: bd.y0 + 26, fill: o.colour || PAL.mark, 'font-weight': '700' },
                     z.label), 'zonelabel');
    }
  });
  return { drawn: drawn };
}
/* WHERE THE STORE HAS NO ROW. Hatched, named, and never filled -- the visual half of G3. */
function gaps(bd, runs, o) {
  o = o || {};
  var ch = bd.ch, drawn = 0;
  (runs || []).forEach(function (r) {
    if (r.x1 + 1 < ch.win[0] || r.x0 > ch.win[1]) return;
    var w = Math.max(2, ch.X(r.x1 + 1) - ch.X(r.x0));
    var rc = svgEl('rect', { x: ch.X(r.x0), y: bd.y0, width: w, height: bd.y1 - bd.y0,
                             fill: PAL.gap, opacity: '.25' });
    /* A RUN MAY CARRY THE STORE'S OWN WORD (improved 20261005, the UI lane; contract V1.50 RIDER 3: "an empty minute a gap
       with C13's reason"). A row that exists with an EMPTY value is not a missing row: its hover and its label say the word
       the producer wrote, not the generic DARK sentence. A run without a word is drawn exactly as before. */
    if (r.word) {
      why(rc, o.why, 'EMPTY ' + clock(r.x0) + '–' + clock(r.x1) + ' UTC — the store wrote these minutes with no value and ' +
          'its own word: ' + r.word + '. The line breaks; nothing is interpolated, at any zoom.');
    } else {
      why(rc, o.why, 'DARK ' + clock(r.x0) + '–' + clock(r.x1) +
          ' — the store of record has no row for these minutes. The line breaks; nothing is ' +
          'interpolated, at any zoom.');
    }
    ch.clip(rc, 'gap');
    if (o.labelY != null) {
      var span = r.x0 === r.x1 ? (clock(r.x0) + ' (1 min)') : (clock(r.x0) + '–' + clock(r.x1));
      /* V2.116: under 480 px wide (a phone) a gap label within 150 px of the one before it on the same line is left out, so the
         labels never print over each other; the break in the line still shows every gap */
      var glx = Math.min(Math.max(ch.L, ch.X(r.x0) - 40), ch.W - 150), gl = ch._gapLX || (ch._gapLX = {});
      if (!(ch.W < 480 && gl[o.labelY] != null && Math.abs(glx - gl[o.labelY]) < 150)) {
        gl[o.labelY] = glx;
        ch.add(svgText({ x: glx, y: o.labelY,
                         fill: PAL.dim },
                       r.word ? ('∅ ' + r.word + ' ' + span) : ('dark ' + span)), 'gaplabel');
      }
    }
    drawn++;
  });
  return { drawn: drawn };
}
/* the gap runs a minute-indexed array implies -- so no face has to find them by hand.
   IMPROVED 20261005 (the UI lane, V1.50 RIDER 3): `words`, when given, is the store's own word for each missing index (an EMPTY
   value's reason, same index as `arr`); a run then also ends where the word changes and carries it as `word`, for gaps() to
   print. Without `words` the runs are exactly what they were. */
function gapRuns(arr, words) {
  var runs = [], st = null, sw = null, n = (arr || []).length;
  function end(i) { runs.push(words ? { x0: st, x1: i, word: sw || null } : { x0: st, x1: i }); st = null; sw = null; }
  (arr || []).forEach(function (x, i) {
    var w = (x == null && words) ? (words[i] == null ? '' : String(words[i])) : null;
    if (x == null && st != null && words && w !== sw) end(i - 1);
    if (x == null && st == null) { st = i; sw = w; }
    if (x != null && st != null) end(i - 1);
  });
  if (st != null) end(n - 1);
  return runs;
}
/* AN EVENT PIN: a dashed rule at a stored stamp, with its own short label. */
function pins(bd, items, o) {
  o = o || {};
  /* AMENDED 20261006 (the UI lane, round 7: the fires on the Day tab): o.glyph, o.colour, o.dash and o.width, and the label
     carries the pin's hover too; without them a pin is the pin it was */
  var ch = bd.ch, drawn = 0, col = o.colour || PAL.dim, gl = o.glyph == null ? GLYPH.pin : o.glyph;
  (items || []).forEach(function (n, i) {
    if (n.x < ch.win[0] || n.x > ch.win[1]) return;
    var ln = svgEl('line', { x1: ch.X(n.x), y1: bd.y0, x2: ch.X(n.x), y2: bd.y1,
                             stroke: col, 'stroke-width': o.width || 1, 'stroke-dasharray': o.dash || '2 4' });
    why(ln, n.why); ch.clip(ln, 'pin');
    /* V2.116: under 480 px wide (a phone) the pin keeps its line and drops its label: 210 px of label cannot sit beside each
       pin there, and the labels piled on one another; the same moments are listed in words under the chart */
    if (n.label && ch.W >= 480) {
      var tx = svgText({ x: Math.min(ch.X(n.x) + 6, ch.W - 210), y: bd.y0 + 24 + (i % 2) * 13, fill: col },
                       (gl ? gl + ' ' : '') + n.label);
      why(tx, n.why); ch.clip(tx, 'pinlabel');
    }
    drawn++;
  });
  return { drawn: drawn };
}
/* A TRADE ON THE TAPE: an entry glyph, an exit ring and a DASHED leg between them. The
   leg is dashed so a position held across the window never reads as a price line. */
function trades(bd, items, o) {
  o = o || {};
  var ch = bd.ch, drawn = 0, hidden = 0, blocked = 0;
  (items || []).forEach(function (t) {
    var lit = !!t.lit;
    var last = t.x1 == null ? t.x0 : Math.max(t.x0, t.x1);
    var firstV = t.x1 == null ? t.x0 : Math.min(t.x0, t.x1);
    if (last < ch.win[0] || firstV > ch.win[1]) { hidden++; if (!lit) return; }
    var col = moneyColour(t.v), g = svgEl('g', { 'font-weight': '700' });
    /* A BLOCKED TRADE RINGS. Owner directive 20260822: a gate that stopped a trade has to
       be VISIBLE on the mark it stopped, not only in a table. The ring is PAL.mark -- the
       kit's existing word-colour for a gate word -- and it is a RING, a shape, so it reads
       in greyscale exactly as F3880 requires; the colour only agrees with it. The reason
       rides the mark's own hover, so no ring is a mystery. */
    if (t.blocked) {
      var br = svgEl('circle', { cx: ch.X(t.x0), cy: bd.Y(t.y0), r: 8.5, fill: 'none',
                                 stroke: PAL.mark, 'stroke-width': 1.4,
                                 'stroke-dasharray': '3 2', opacity: .95 });
      ch.clip(br, 'blockring');
    }
    g.append(svgText({ x: ch.X(t.x0) - 4, y: bd.Y(t.y0) + (t.up ? 12 : -4), fill: col },
                     t.up ? GLYPH.up : GLYPH.down));
    if (t.x1 != null && t.y1 != null) {
      g.append(svgEl('circle', { cx: ch.X(t.x1), cy: bd.Y(t.y1), r: lit ? 6 : 4, fill: 'none',
                                 stroke: col, 'stroke-width': lit ? 2.4 : 1.6 }));
      g.append(svgEl('line', { x1: ch.X(t.x0), y1: bd.Y(t.y0), x2: ch.X(t.x1), y2: bd.Y(t.y1),
                               stroke: col, 'stroke-dasharray': lit ? '5 3' : '3 3',
                               'stroke-width': lit ? 1.6 : .7, opacity: lit ? .9 : .35 }));
    }
    if (lit && t.label) {
      g.append(svgText({ x: Math.min(Math.max(ch.L + 4, ch.X(t.x0) + 8), ch.W - 260),
                         y: Math.max(bd.y0 + 12, bd.Y(t.y0) - 10), fill: col }, t.label));
    }
    why(g, t.why); ch.clip(g, 'trade'); drawn++; if (t.blocked) blocked++;
  });
  return { drawn: drawn, hidden: hidden, blocked: blocked };
}

/* ── THE OVERVIEW: the whole domain, always, with the window drawn ON it ─────────────
   A zoomed chart with no map is a worse chart, not a better one. What is off-window is
   veiled; the window itself is a plain box with two handles, so it is never mistaken for
   one more marked span. */
function overview(ch, o) {
  o = o || {};
  var y = o.y, h = o.h || 20, d0 = ch.domain[0], d1 = ch.domain[1];
  ch.add(svgEl('rect', { x: ch.L, y: y, width: ch.W - ch.L - ch.R, height: h,
                         fill: '#0f1626', stroke: PAL.line, 'stroke-width': .8 }), 'overview');
  (o.zones || []).forEach(function (z) {
    ch.add(svgEl('rect', { x: ch.OX(z.x0), y: y, width: Math.max(1, ch.OX(z.x1) - ch.OX(z.x0)),
                           height: h, fill: o.zoneColour || PAL.mark,
                           opacity: z.heavy ? .5 : .25 }), 'overviewzone');
  });
  if (o.series && o.series.length) {
    var ex = extent(o.series.map(function (pt) { return pt.y; }));
    var lo = ex[0], sp = (ex[1] - ex[0]) || 1, seg = [], segs = [];
    o.series.forEach(function (pt) {
      if (pt.y == null) { if (seg.length) segs.push(seg); seg = []; return; }
      seg.push(ch.OX(pt.x).toFixed(1) + ',' + (y + h - 2 - (pt.y - lo) / sp * (h - 4)).toFixed(1));
    });
    if (seg.length) segs.push(seg);
    segs.forEach(function (s) {
      ch.add(svgEl('polyline', { points: s.join(' '), fill: 'none', stroke: '#93a6c4',
                                 'stroke-width': 1, opacity: .95 }), 'overviewline');
    });
  }
  (o.ticks || []).forEach(function (m) {
    ch.add(svgEl('line', { x1: ch.OX(m), y1: y, x2: ch.OX(m), y2: y + h, stroke: PAL.line,
                           'stroke-width': .8 }));
  });
  if (ch.span() < (d1 - d0)) {
    ch.add(svgEl('rect', { x: ch.L, y: y, width: Math.max(0, ch.OX(ch.win[0]) - ch.L),
                           height: h, fill: PAL.page, opacity: .68 }), 'veil');
    ch.add(svgEl('rect', { x: ch.OX(ch.win[1]), y: y,
                           width: Math.max(0, ch.W - ch.R - ch.OX(ch.win[1])), height: h,
                           fill: PAL.page, opacity: .68 }), 'veil');
  }
  var box = svgEl('rect', { x: ch.OX(ch.win[0]), y: y - 2,
                            width: Math.max(3, ch.OX(ch.win[1]) - ch.OX(ch.win[0])),
                            height: h + 4, fill: 'none', stroke: PAL.money, 'stroke-width': 1.6 });
  why(box, 'the window on the whole day — drag me to move it, drag the strip to draw a new one');
  ch.add(box, 'winbox');
  [ch.OX(ch.win[0]), ch.OX(ch.win[1])].forEach(function (hx) {
    ch.add(svgEl('rect', { x: hx - 1.2, y: y - 4, width: 2.4, height: h + 8, fill: PAL.money }));
  });
  if (o.label) ch.add(svgText({ x: ch.L - 4, y: y + h - 6, 'text-anchor': 'end',
    fill: PAL.faint, style: 'font:9px sans-serif' }, o.label), 'note');
  ch.overviewRect = { y: y, h: h };
  return ch.overviewRect;
}

/* ── THE AXES ARE THE CONTROL ────────────────────────────────────────────────────────
   .

   So there are no buttons. The model is the one every price chart uses:

     drag INSIDE the chart      pan the time window
     drag ON the time axis      stretch or squeeze TIME about the middle
     drag ON the value axis     stretch or squeeze the VALUE scale
     wheel over the chart       zoom time about the cursor
     double-click               back to the whole domain and an automatic value scale

   THE BUG THIS REPLACES, named because it is the reason the owner said none of it worked:
   the old handler assigned a NEW window array to the chart object while the face still
   held the OLD one, so a drag rewrote the address and redrew exactly the same picture.
   Two things stop that returning. (1) apply() MUTATES the window array in place, so every
   holder of it sees the change, AND passes the window to onwin(). (2) the drag listens on
   the WINDOW, not on the svg -- a redraw mid-drag replaces the svg, and a handler bound to
   a replaced element is a handler that stops firing. Check C22 drives a real drag and a
   real wheel and refuses unless the DRAWN window moves. */
var DRAG = null;                     /* one drag at a time, across the whole document */
var DRAGBOUND = false;

function _pt(ch, ev) {
  var r = ch.svg.getBoundingClientRect();
  return { x: (ev.clientX - r.left) * (ch.W / r.width),
           y: (ev.clientY - r.top) * (ch.H / r.height),
           cx: ev.clientX, cy: ev.clientY, rw: r.width, rh: r.height };
}
function _applyWin(o, a, b, domain, minSpan) {
  var w = winClamp([a, b], domain, minSpan);
  if (o.win) { o.win.length = 0; o.win.push(w[0], w[1]); }   /* mutate in place */
  /* BOTH HALVES ARE COALESCED TO A FRAME, and both had to be.
     (1) the redraw, because a drag fires 60-120 times a second and each one rebuilt
         thousands of nodes -- the crash described on raf().
     (2) winSave, because it is a history.replaceState and the browser REFUSES more than
         about a hundred of those in ten seconds. A drag blew through that in under two,
         and the throw landed inside a pointer handler where nothing was watching. */
  o._pending = w;
  if (!o._flush) o._flush = function () {
    var ww = o._pending; if (!ww) return;
    winSave(ww, o._domain || domain, o.key);
    if (o.onwin) o.onwin(ww);
  };
  o._domain = domain;
  raf(o._flush);
}
function _bindOnce() {
  if (DRAGBOUND) return;
  DRAGBOUND = true;
  window.addEventListener('pointermove', function (ev) {
    if (!DRAG) return;
    ev.preventDefault();
    var d = DRAG, dx = ev.clientX - d.cx, dy = ev.clientY - d.cy;
    if (d.mode === 'pan') {
      var perPx = d.span / d.plotW;
      var shift = -dx * perPx;
      _applyWin(d.o, d.w0 + shift, d.w1 + shift, d.domain, d.minSpan);
    } else if (d.mode === 'scaleT') {
      /* drag right = stretch time (fewer minutes on screen); left = squeeze */
      var f = Math.max(0.05, Math.min(20, 1 - dx / 260));
      var mid = (d.w0 + d.w1) / 2, ns = Math.max(d.minSpan, d.span * f);
      _applyWin(d.o, mid - ns / 2, mid + ns / 2, d.domain, d.minSpan);
    } else if (d.mode === 'scaleV') {
      /* drag down = squeeze the value scale (more range); up = stretch */
      var g = Math.max(0.05, Math.min(20, 1 + dy / 220));
      var vmid = (d.lo + d.hi) / 2, half = (d.hi - d.lo) / 2 * g;
      if (d.o.onscale) d.o.onscale([vmid - half, vmid + half]);
    }
  }, { passive: false });
  var end = function () { if (DRAG) { document.body.style.cursor = ''; DRAG = null; } };
  window.addEventListener('pointerup', end);
  window.addEventListener('pointercancel', end);
}
/* the grab strips, drawn faintly so the axes LOOK draggable rather than being a secret */
function axisHandles(ch, o) {
  o = o || {};
  if (o.timeAxis) {
    var t = ch.add(svgEl('rect', { x: ch.L, y: o.timeAxis[0], width: ch.W - ch.L - ch.R,
                                   height: o.timeAxis[1] - o.timeAxis[0], fill: PAL.ink,
                                   opacity: 0.001 }), 'timeaxishit');
    t.style.cursor = 'ew-resize';
    why(t, 'drag me sideways to stretch or squeeze TIME · double-click resets');
  }
  if (o.valueAxis) {
    var v = ch.add(svgEl('rect', { x: o.valueAxis[0], y: o.valueAxis[2],
                                   width: o.valueAxis[1] - o.valueAxis[0],
                                   height: o.valueAxis[3] - o.valueAxis[2], fill: PAL.ink,
                                   opacity: 0.001 }), 'valueaxishit');
    v.style.cursor = 'ns-resize';
    why(v, 'drag me up or down to stretch or squeeze the PRICE scale · double-click resets');
  }
}
/* the one interaction function. Every chart in this platform gets its axes from here. */
function attachAxes(ch, o) {
  o = o || {};
  o.win = ch.win;
  _bindOnce();
  var plot = o.plot || [0, ch.H];
  var tax = o.timeAxis, vax = o.valueAxis, bd = o.valueBand;
  ch.svg.style.cursor = 'crosshair'; ch.svg.style.userSelect = 'none';
  ch.svg.addEventListener('pointerdown', function (ev) {
    var q = _pt(ch, ev);
    var onT = tax && q.y >= tax[0] && q.y <= tax[1] && q.x >= ch.L && q.x <= ch.W - ch.R;
    var onV = vax && q.x >= vax[0] && q.x <= vax[1] && q.y >= vax[2] && q.y <= vax[3];
    var inPlot = q.y >= plot[0] && q.y <= plot[1] && q.x >= ch.L && q.x <= ch.W - ch.R;
    if (!onT && !onV && !inPlot) return;
    /* NOT preventDefault: calling it here suppresses the compatibility mouse events the
       browser generates afterwards, and dblclick is one of them -- so "double-click
       resets" silently stopped working. Selection is killed with user-select instead. */
    DRAG = { mode: onT ? 'scaleT' : (onV ? 'scaleV' : 'pan'),
             cx: ev.clientX, cy: ev.clientY,
             w0: ch.win[0], w1: ch.win[1], span: ch.span(),
             lo: bd ? bd.lo : 0, hi: bd ? bd.hi : 1,
             domain: ch.domain, minSpan: o.minSpan,
             plotW: q.rw * ((ch.W - ch.L - ch.R) / ch.W), o: o };
    document.body.style.cursor = onT ? 'ew-resize' : (onV ? 'ns-resize' : 'grabbing');
  });
  ch.svg.addEventListener('wheel', function (ev) {
    var q = _pt(ch, ev);
    if (!(q.y >= plot[0] - 4 && q.y <= (tax ? tax[1] : plot[1]) + 4)) return;
    ev.preventDefault();
    var at = Math.max(ch.win[0], Math.min(ch.win[1], ch.xToVal(q.x)));
    var f = ev.deltaY > 0 ? 1.25 : 0.8, sp = ch.span();
    var ns = Math.max(o.minSpan || 1, Math.min(ch.domain[1] - ch.domain[0], sp * f));
    var frac = (at - ch.win[0]) / sp;
    _applyWin(o, at - frac * ns, at + (1 - frac) * ns, ch.domain, o.minSpan);
  }, { passive: false });
  ch.svg.addEventListener('dblclick', function (ev) {
    ev.preventDefault();
    if (o.onscale) o.onscale(null);
    _applyWin(o, ch.domain[0], ch.domain[1], ch.domain, o.minSpan);
  });
  ch.svg.addEventListener('keydown', function (ev) {
    var sp = ch.span(), w = ch.win, k = ev.key, A = function (a, b) { _applyWin(o, a, b, ch.domain, o.minSpan); };
    if (k === 'ArrowLeft') A(w[0] - sp * .25, w[1] - sp * .25);
    else if (k === 'ArrowRight') A(w[0] + sp * .25, w[1] + sp * .25);
    else if (k === '+' || k === '=') A(w[0] + sp * .15, w[1] - sp * .15);
    else if (k === '-' || k === '_') A(w[0] - sp * .25, w[1] + sp * .25);
    else if (k === '0' || k === 'Escape') { if (o.onscale) o.onscale(null); A(ch.domain[0], ch.domain[1]); }
    else return;
    ev.preventDefault();
  });
  axisHandles(ch, { timeAxis: tax, valueAxis: vax });
}
/* what the window is showing, said in numbers, plus a chip for anything it HIDES. A
   window that narrows what is on screen without saying so is a silent filter. */
function windowLabel(host, ch, o) {
  o = o || {};
  host.textContent = '';
  host.append(el('b', null, clock(ch.win[0]) + '–' + clockEnd(ch.win[1])));
  host.append(' · ' + ch.span() + ' of ' + (ch.domain[1] - ch.domain[0]) + ' min');
  if (o.drawn != null) host.append(' · ' + o.drawn + ' rows');
  host.title = 'the window is a FILTER on which stored rows are drawn. One drawn point is ' +
               'always one row of the store: nothing is merged, smoothed or filled at any ' +
               'zoom, and a gap stays a break. The window travels on the address (?win=).';
  /* ══ §V1.42 · WHAT THE WINDOW HIDES IS A FACT, SO IT IS TEXT. ═══════════════════════
     These were `.chip`s -- three amber lozenges reading `12 coin lane(s) not drawn`,
     `130 ghosted`, `8 blocked by conductor v1.2 + v1.3`, sitting in a header the owner had
     just said was too busy. NONE of them can be pressed. They are the window's own census
     and they belong exactly where they are, BESIDE the window they describe, so they stay
     on this line and lose the pill instead of moving away from their subject.
     THE GLYPH IS NOT DECORATION (F3880): it is what makes each one read as a warning
     without the amber, and the amber is what this reader does not get. */
  (o.hides || []).forEach(function (h) {
    if (!h[0]) return;
    var c = el('span');
    c.style.cssText = 'margin-left:11px;white-space:nowrap;cursor:help;color:' + PAL.mark;
    c.textContent = '\u25B3 ' + h[1]; c.title = h[2]; host.append(c);
  });
  return host;
}
/* a band that cannot draw wears its WORD across itself, never an empty box (G3) */
function absentBand(bd, w) {
  var ch = bd.ch;
  /* AMENDED 20261006 (the UI lane): the sentence fits its band (cut with an ellipsis at the plot's width, whole on hover) and a
     colon joins the word and its reason; it ran off the band's right edge on a narrow page */
  var s = (w && w.word ? w.word : 'ABSENT') + ': ' + ((w && w.why) || ''),
      maxC = Math.max(24, Math.floor((ch.W - ch.R - ch.L) / 6.4));
  if (s.length > maxC) s = s.slice(0, maxC - 1) + '…';
  var t = svgText({ x: ch.L, y: (bd.y0 + bd.y1) / 2, fill: PAL.dim }, s);
  why(t, w); return ch.add(t, 'absent');
}
/* a lane's name, printed in the gutter, so no strip on a chart is a mystery. about an unlabelled one; every lane wears its name. */
function laneLabel(ch, bd, text, o) {
  o = o || {};
  return ch.add(svgText({ x: ch.L - 6, y: (bd.y0 + bd.y1) / 2 + 3, 'text-anchor': 'end',
                          fill: o.colour || PAL.faint, style: 'font:9.5px sans-serif' },
                        text), 'lanelabel');
}

/* ── THE CONTROLS: two shapes, and no third ─────────────────────────────────────────
    A control is either a SEGMENTED
   choice (two or three exclusive options, always visible) or a DROPDOWN (four or more,
   or a list that grows with the data). Nothing else goes above a chart. */
function segmented(host, items, o) {
  o = o || {};
  var wrap = el('span', 'seg');
  (items || []).forEach(function (it) {
    var b = el('button', 'seg-b' + (it.on ? ' on' : '') + (it.off ? ' dis' : ''));
    b.textContent = it.label;
    if (it.why) { b.title = it.why; }
    if (it.off) b.disabled = true;
    else if (it.onclick) b.onclick = it.onclick;
    wrap.append(b);
  });
  /* ── A LABEL AND THE CONTROL IT NAMES ARE ONE THING, AND MUST WRAP AS ONE (UIM62). ──
     They were two siblings appended into a `flex-wrap: wrap` bar, so when a header ran out
     of room the line broke BETWEEN them: "CONDUCTOR" stranded at the end of one row with
     its off/v1.2/v1.3/both segment on the next, and "COINS" orphaned above top 9 | all 16.
     A label with no control under it reads as a heading for whatever happens to follow --
     
     One inline-flex box around the pair makes the break impossible rather than unlikely. */
  if (o.label) {
    var pair = el('span', 'ctlpair');
    pair.append(el('span', 'flab', o.label), wrap);
    host.append(pair);
  } else {
    host.append(wrap);
  }
  return wrap;
}
/* ── GROUPS, ADDED 20260901 (UIM69, contract §V1.23). ──
   The third dial has to offer two KINDS of thing at once -- the fixed exit policies, and
   beneath them the policy pickers -- and the contract says the group label is where
   "measurement only" is stated, so nobody reads a picker as routed money. A group label is
   therefore not decoration here: it carries a law, and it has to be a real <optgroup> so it
   is unpickable and stays attached to its own rows when the list is scrolled.
   Built into the canonical control rather than into the face, because the second dial that
   wants a group would otherwise hand-roll a second one that drifts (the same reason
   `chartDials` exists at all). An item with no `group` renders exactly as before, at the
   top level -- every existing caller is untouched.
   `it.title` puts the item's own sentence on the option: what a seat is, or why it cannot
   be chosen. G3 again -- a disabled row that does not say why is a row that reads as a bug. */
function dropdown(host, o) {
  o = o || {};
  var wrap = el('span', 'dd');
  var sel = el('select', 'dd-s');
  var groups = {};
  (o.items || []).forEach(function (it) {
    var op = document.createElement('option');
    op.value = it.value; op.textContent = it.label;
    if (it.value === o.value) op.selected = true;
    if (it.disabled) op.disabled = true;
    if (it.title) op.title = it.title;
    if (it.group) {
      var g = groups[it.group];
      if (!g) {
        g = document.createElement('optgroup');
        g.label = it.group;
        if (it.groupWhy) g.title = it.groupWhy;
        groups[it.group] = g;
        sel.append(g);
      }
      g.append(op);
      return;
    }
    sel.append(op);
  });
  if (o.why) sel.title = o.why;
  if (o.onchange) sel.onchange = function () { o.onchange(sel.value); };
  if (o.label) wrap.append(el('span', 'dd-l', o.label));
  wrap.append(sel); host.append(wrap);
  return sel;
}
/* the CSS the two controls need, injected once, so a face never restyles them */
/* ══════════════════════════════════════════════════════════════════════════════════════
   modelPicker -- CHOOSE A MODEL AND SEE WHAT IT TOOK.
   

   A plain dropdown is not enough for this, and the reason is G3. A model seat that COULD
   NOT SCORE the day (an owed fit, a pointer to a definition the store cannot express) has
   an empty pick set, and an empty pick set offered as a normal choice reads as "this model
   took nothing" -- a zero standing in for an absence, which is the F6329 defect. So a seat
   whose status is not OK renders DISABLED, wearing its own status word, and cannot be
   chosen. A model that cannot answer says so instead of answering nothing.

   Each usable seat carries its take count in the label and its take_law on hover, so the
   rule that produced the picks is always one hover away from the picks themselves.

   `{seats:[{seat,status,usable,n_take,n_scored,take_law,group,kind}], value, label,
     none, onchange}` -> the chosen seat name, or '' for none.
   ══════════════════════════════════════════════════════════════════════════════════════ */
/* ── CHOOSE SEVERAL, NOT ONE. ──
   
   A dropdown answers "which one"; this answers "which of these". Each chosen item wears
   its own ink AND its own dash in the chip, so the chip and the line it produced are the
   same thing to look at. An item that cannot answer renders disabled with its word, the
   same law modelPicker obeys -- a seat that carried no number must not be silently
   selectable and then silently absent from the picture.

   `o` {items:[{value,label,disabled,why}], value:[chosen], max, onchange(list), why} */
/* ── ONE DIAL THAT PICKS SEVERAL, IN THE SPACE OF A DROPDOWN (improved 20261005, the UI lane). `o.compact` draws the closed control the way dropdown() does --
   its label, and how many of its items are chosen -- and opens a panel of the items, one row each: the swatch of its line when
   chosen (the same seriesInk index the chips use, so the row and the line it drew are one thing to look at), its label, a dim
   second word (`sub`), its sentence on hover. A click toggles a row in the panel; when the panel closes (a click outside, the
   control again, or Escape) onchange gets the whole chosen list once, as the chips do, so ticking three rows is one repaint.
   Items carrying a `group` get a small heading row; a long list scrolls (o.maxH). Without `compact` nothing changes.
   IMPROVED AGAIN 20261005. Three inputs, each optional, each
   printed as the caller hands it (words from a store, never made here):
   - `o.title`, the set's readable name, printed in the closed control between the label and the count, inside the button, so a
     click on the name opens the panel too;
   - `o.head` {title, text, from}, printed at the top of the open panel: a title line, a paragraph (its own line breaks kept),
     and where the words came from;
   - `o.columns` [header], the items as ONE TABLE under the head: the swatch, the item's label (under `o.nameHead`), one cell per
     column from `it.cells` (an item with no cells gets `it.text` across the columns), `it.sub` (under `o.subHead`), and the
     item's `note` as a dim line under its row; the group headings span the table. A click on a row or its note toggles it.
   A repaint keeps the panel's scroll, so ticking a row far down the list no longer throws the reader back to the top; the
   panel is placed inside the page (shifted left when it would run off the right edge, never past the left one). ── */
function _mpCompact(host, o) {
  var chosen = (o.value || []).slice(), items = o.items || [], changed = false;
  var wrap = el('span', 'dd mpc');
  if (o.label) wrap.append(el('span', 'dd-l', o.label));
  function count() {
    var n = items.filter(function (it) { return chosen.indexOf(it.value) >= 0; }).length;
    return (n ? n + ' of ' : '') + items.length + (o.unit ? ' ' + o.unit : '') + ' ▾';
  }
  var btn = el('button', 'dd-s mpc-b' + (o.title ? ' mpc-tb' : '')), cnt = null;
  if (o.title) {
    btn.append(el('span', 'mpc-n', o.title));
    cnt = el('span', 'mpc-c', count());
    btn.append(cnt);
  } else btn.textContent = count();
  function recount() { if (cnt) cnt.textContent = count(); else btn.textContent = count(); }
  btn.title = o.why || '';
  wrap.append(btn);
  var panel = null;
  function close() {
    if (!panel) return;
    panel.remove(); panel = null;
    document.removeEventListener('pointerdown', outside, true);
    document.removeEventListener('keydown', esc, true);
    recount();
    if (changed && o.onchange) { changed = false; o.onchange(chosen.slice()); }
  }
  function outside(ev) { if (panel && !wrap.contains(ev.target)) close(); }
  function esc(ev) { if (ev.key === 'Escape') close(); }
  function toggle(it) {
    var i = chosen.indexOf(it.value);
    if (i >= 0) chosen.splice(i, 1);
    else if (!o.max || chosen.length < o.max) chosen.push(it.value);
    else return;
    changed = true;
    paint();
  }
  function mark(it) {
    var i = chosen.indexOf(it.value);
    return i >= 0 ? seriesSwatch(seriesInk(i)) : el('span', 'mpc-x');
  }
  function rowFor(it) {
    var on = chosen.indexOf(it.value) >= 0;
    var row = el('div', 'mpc-r' + (on ? ' on' : '') + (it.disabled ? ' dis' : ''));
    row.append(mark(it));
    row.append(el('span', null, it.label));
    if (it.sub) row.append(el('span', 'mpc-s', it.sub));
    row.title = it.why || (it.disabled ? 'this item cannot answer' : 'click to add or remove it');
    if (!it.disabled) row.onclick = function () { toggle(it); };
    return row;
  }
  function headFor() {
    var h = el('div', 'mpc-h');
    if (o.head.title) h.append(el('div', 'mpc-ht', o.head.title));
    if (o.head.text) h.append(el('div', 'mpc-hx', o.head.text));
    if (o.head.from) h.append(el('div', 'mpc-hf', o.head.from));
    return h;
  }
  function tableFor() {
    var cols = o.columns, n = cols.length + 3;
    var t = el('table', 'mpc-t'), th = el('thead'), hr = el('tr');
    [''].concat([o.nameHead || ''], cols, [o.subHead || '']).forEach(function (h) { hr.append(el('th', null, h)); });
    th.append(hr);
    t.append(th);
    var tb = el('tbody'), lastG = null;
    items.forEach(function (it) {
      if (it.group && it.group !== lastG) {
        lastG = it.group;
        var gr = el('tr', 'mpc-gr'), gd = el('td', null, it.group);
        gd.colSpan = n;
        gr.append(gd);
        tb.append(gr);
      }
      var on = chosen.indexOf(it.value) >= 0;
      var tr = el('tr', 'mpc-tr' + (on ? ' on' : '') + (it.disabled ? ' dis' : ''));
      var t0 = el('td', 'mpc-m');
      t0.append(mark(it));
      tr.append(t0, el('td', 'mpc-k', it.label));
      if (it.cells) {
        cols.forEach(function (c, i) { tr.append(el('td', null, it.cells[i] == null ? '' : String(it.cells[i]))); });
      } else {
        var sp = el('td', 'mpc-sp', it.text || '');
        sp.colSpan = cols.length;
        tr.append(sp);
      }
      tr.append(el('td', 'mpc-s', it.sub || ''));
      tr.title = it.why || (it.disabled ? 'this item cannot answer' : 'click to add or remove it');
      if (!it.disabled) tr.onclick = function () { toggle(it); };
      tb.append(tr);
      if (it.note) {
        var nr = el('tr', 'mpc-nt' + (on ? ' on' : '')), nd = el('td', null, it.note);
        nd.colSpan = n - 2;
        nr.append(el('td'), el('td'), nd);
        nr.title = tr.title;
        if (!it.disabled) nr.onclick = function () { toggle(it); };
        tb.append(nr);
      }
    });
    t.append(tb);
    return t;
  }
  function paint() {
    var keep = panel.scrollTop;
    panel.textContent = '';
    if (o.head) panel.append(headFor());
    if (o.columns && o.columns.length) panel.append(tableFor());
    else {
      var lastG = null;
      items.forEach(function (it) {
        if (it.group && it.group !== lastG) { lastG = it.group; panel.append(el('div', 'mpc-g', it.group)); }
        panel.append(rowFor(it));
      });
    }
    panel.scrollTop = keep;
    recount();
  }
  btn.onclick = function (ev) {
    ev.preventDefault();
    if (panel) { close(); return; }
    panel = el('div', 'mpc-p' + ((o.head || (o.columns && o.columns.length)) ? ' mpc-wide' : ''));
    if (o.maxH) panel.style.maxHeight = (typeof o.maxH === 'number' ? o.maxH + 'px' : o.maxH);
    paint();
    wrap.append(panel);
    /* the panel stays inside the page: shifted left by what would run off the right edge, never past the left edge
       (placement only) */
    var vw = window.innerWidth || document.documentElement.clientWidth;
    var rc = panel.getBoundingClientRect(), wl = wrap.getBoundingClientRect().left;
    if (rc.right > vw - 8) panel.style.left = Math.max(8 - wl, -(rc.right - (vw - 8))) + 'px';
    document.addEventListener('pointerdown', outside, true);
    document.addEventListener('keydown', esc, true);
  };
  host.append(wrap);
  return wrap;
}
function multiPick(host, o) {
  o = o || {};
  if (o.compact) return _mpCompact(host, o);
  var chosen = (o.value || []).slice();
  var wrap = el('div', 'mpick');
  if (o.label) wrap.append(el('span', 'flab', o.label));
  /* ── GROUPED BY THE STORE'S OWN FAMILY. Twenty-nine chips in one wrapped block is a wall
     scan. The family is the one the PRODUCER declares -- MODEL / BENCH / CARD, straight
     off the score file's own `group` column -- because a grouping the UI invents is a
     claim about the seats that nobody made. Items with no family fall into one unnamed
     block rather than disappearing. */
  var groups = [], byName = {};
  (o.items || []).forEach(function (it) {
    var g = it.group || '';
    if (!byName[g]) { byName[g] = { name: g, items: [] }; groups.push(byName[g]); }
    byName[g].items.push(it);
  });
  var box = el('div', 'mpick-b');
  function chipFor(it) {
    var on = chosen.indexOf(it.value) >= 0;
    var b = el('button', 'mp' + (on ? ' on' : '') + (it.disabled ? ' dis' : ''));
    if (on) {
      var k = seriesInk(chosen.indexOf(it.value));
      b.append(seriesSwatch(k));
      b.style.borderColor = k.ink;
    }
    b.append(el('span', null, it.label));
    b.title = it.why || (it.disabled ? 'this seat carried no number on any day'
                                     : 'click to add or remove this model');
    if (it.disabled) { b.disabled = true; }
    else {
      b.onclick = function () {
        var i = chosen.indexOf(it.value);
        if (i >= 0) chosen.splice(i, 1);
        else if (!o.max || chosen.length < o.max) chosen.push(it.value);
        else return;
        if (o.onchange) o.onchange(chosen.slice());
      };
    }
    return b;
  }
  if (groups.length > 1) {
    groups.forEach(function (g) {
      var row = el('div', 'mpick-g');
      var lab = el('span', 'mpick-gl', g.name || 'other');
      lab.title = 'the family the score file itself declares for these seats';
      row.append(lab);
      var inner = el('span', 'mpick-gi');
      g.items.forEach(function (it) { inner.append(chipFor(it)); });
      row.append(inner);
      box.append(row);
    });
  } else {
    (o.items || []).forEach(function (it) { box.append(chipFor(it)); });
  }
  wrap.append(box);
  if (o.max) {
    var n = el('div', 'mpick-n', chosen.length + ' of at most ' + o.max
              + ' — the ramp holds ' + o.max + ' tellable-apart series');
    wrap.append(n);
  }
  host.append(wrap);
  return wrap;
}

function modelPicker(host, o) {
  o = o || {};
  var seats = o.seats || [];
  var items = [{ value: '', label: o.none || 'no model overlay' }];
  var nOff = 0;
  seats.forEach(function (s) {
    var name = unwrap(s.seat), ok = !!unwrap(s.usable);
    var nt = unwrap(s.n_take), ns = unwrap(s.n_scored);
    /* ── THE PLAIN NAME RENDERS FIRST (amendment, 20260823). ──
       This listed the raw seat id -- CARD-M1__m075_b060 -- which is the exact thing the
       owner could not read (an id is not a name). The plain name leads and the id stays beside it, because he may need to
       quote the id back to the seat that made the number. A seat with no plain name keeps
       its id and loses nothing. */
    var plain = unwrap(s.label) || unwrap(s.name) || null;
    /* a seat whose plain name IS its id prints it once, not twice: "CLOCK-ONLY
       (CLOCK-ONLY)" is noise dressed as provenance. */
    var head = (plain && plain !== name) ? (plain + '   (' + name + ')') : name;
    if (!ok) nOff++;
    items.push({
      value: name,
      label: head + (ok ? (nt == null ? '' : ('  ·  took ' + nt + ' of ' + ns))
                        : ('  ·  ' + String(unwrap(s.status) || 'CANNOT SCORE').split('<')[0])),
      disabled: !ok
    });
  });
  var sel = dropdown(host, {
    label: o.label || 'model',
    value: o.value || '',
    items: items,
    why: (o.why || '') + (nOff ? ('\n\n' + nOff + ' seat(s) are disabled because the store '
          + 'says they could not score this day -- an owed fit, or a pointer to a definition '
          + 'the store cannot express. A seat that cannot answer says so rather than '
          + 'answering nothing.') : ''),
    onchange: o.onchange
  });
  /* the chosen seat's own law, beside the control, never only on hover */
  var chosen = null;
  seats.forEach(function (s) { if (unwrap(s.seat) === o.value) chosen = s; });
  if (chosen) {
    /* ── THIS CHIP WAS THE MISLABEL DAYOPS CAUGHT (20260823). ──
       It printed the FLEET row's own `take_law` string -- always "take_rate (top 14 of 70)"
       -- while the page's numbers followed whichever law the reader had selected. Switching
       to the threshold changed every figure and not one word. A caller that wants a law
       named must pass the law it is ACTUALLY SHOWING, from the same row as the numbers. */
    if (o.lawWord) {
      var law = el('span', 'tag', String(o.lawWord));
      law.title = o.lawWhy || ('the take law these numbers were read under, from the same '
                + 'row of the truth file as the numbers themselves');
      law.style.cursor = 'help';
      host.append(law);
    }
  }
  return sel;
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   lensToggle -- AN OVERLAY YOU SWITCH ON, WITH ITS READING BESIDE IT.
   

   A lens is not a filter and it is not a model picker: it is ONE overlay that is either on
   or off, and when it is on it owes the reader a NUMBER saying what it did. So this control
   is a two-state segmented choice with a reading line welded to it -- you cannot switch a
   lens on in this kit and forget to say what it found.

   AND A LENS WITH NOTHING TO SHOW MUST NOT LOOK LIKE A LENS THAT FOUND NOTHING. When the
   caller passes `absent`, the control renders as a DISABLED tag wearing the word and its
   reason, and cannot be switched on -- the same G3 law that disables an unscorable model
   seat. An empty overlay would read as "the conductor did nothing today", which is a zero
   standing in for an absence: the F6329 defect, drawn.

   `{name, on, absent, reading, why, onchange}` -> the new on/off state.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function lensToggle(host, o) {
  o = o || {};
  var name = o.name || 'LENS';
  if (o.absent) {
    var card = o.absent;
    var tag = el('span', 'tag', name + ' · ' + (card.word || 'ABSENT'));
    tag.title = (card.why || '') + (card.read_from ? ('\n\nfrom ' + card.read_from) : '');
    tag.style.cursor = 'help';
    host.append(tag);
    return false;
  }
  segmented(host, [
    { label: name + ' off', on: !o.on,
      why: o.why || ('turn the ' + name + ' lens off'),
      onclick: function () { if (o.onchange) o.onchange(false); } },
    { label: name + ' on', on: !!o.on,
      why: o.why || ('turn the ' + name + ' lens on'),
      onclick: function () { if (o.onchange) o.onchange(true); } }
  ], {});
  /* THE READING IS PART OF THE CONTROL, not an optional extra a face may forget */
  if (o.on) {
    var rd = el('span', 'stat', String(o.reading == null ? '' : o.reading));
    if (o.readingWhy) { rd.title = o.readingWhy; rd.style.cursor = 'help'; }
    host.append(rd);
  }
  return !!o.on;
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   monthGrid -- A MONTH, AS A GRID, WITH A COUNT IN EACH DAY.
   .

   WHY THIS IS NOT AN EXISTING FUNCTION: dayStrip lays an ERA out as one long strip -- right
   for "which of these 32 days carry a thing", wrong for browsing a year. A month is a
   calendar shape: seven columns, weeks as rows, and the day number where the eye expects it.

   WHAT IT REFUSES TO DO: it prints a COUNT and nothing else. No heat, no ranking, no
   "importance" -- the order is explicit that importance is the owner's ruling and arrives as
   a column, never as this face's judgement. A day with no events is drawn EMPTY and a day
   outside the store is drawn FAINT, and those are two different things.

   `o` {ym:'YYYYMM', counts:{'YYYYMMDD':n}, here, months:[...], onpick, onmonth, dim}
   ══════════════════════════════════════════════════════════════════════════════════════ */
var MG_MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
              'August', 'September', 'October', 'November', 'December'];
/* ── STEP A DAY AT A TIME. ──
   

   IT STEPS THROUGH THE DAYS THAT EXIST, NOT THROUGH THE CALENDAR. A day+1 arrow would walk
   onto a Sunday the store never built and hand the reader an empty page; this moves to the
   next day the LIST holds, so every press lands on a day with something on it.

   AND THE ENDS SAY SO. At the first or last day the arrow is disabled and wears the reason
   on its hover -- an arrow that silently does nothing is a control that looks broken.

   `o` {days:[...], day, onpick(day), label} → {prev, next} (the day either side, or null). */
function dayStepper(host, o) {
  o = o || {};
  /* THE LIST MAY ARRIVE AS A CARD, because in this store almost everything does
     ({v:[...], read_from:...}). A card handed straight to indexOf returns -1 and BOTH
     arrows die wearing "this day is not in the list" -- a true sentence about a caller
     bug, printed as if it were a fact about the day. The kit unwraps so that whole
     class of silent death cannot be written. */
  var days = unwrap(o.days);
  if (!Array.isArray(days)) days = [];
  var cur = unwrap(o.day);
  var i = days.indexOf(cur);
  var prev = (i > 0) ? days[i - 1] : null;
  var next = (i >= 0 && i < days.length - 1) ? days[i + 1] : null;
  function arm(txt, to, why) {
    var b = el('button', 'stepb' + (to ? '' : ' dis'), txt);
    b.title = why;
    if (to) {
      b.onclick = function () { if (o.onpick) o.onpick(to); };
    } else {
      b.disabled = true;
    }
    return b;
  }
  /* The bordered box holds the two arrows and NOTHING else -- the counter is its
     neighbour, not its tenant, so the box reads as one two-celled control. */
  var wrap = el('span', 'stepwrap'), box = el('span', 'step');
  wrap.append(box);                       /* in ORDER -- no insertBefore, which the gate's
                                             DOM stub does not have and which this needs
                                             no more than a straight append does */
  box.append(arm('‹', prev, prev
      ? ('the day before this one that the store holds: ' + prev)
      : (i < 0 ? 'this day is not in the list, so there is nothing to step to'
               : 'this is the first day the store holds — there is nothing before it')));
  box.append(arm('›', next, next
      ? ('the next day the store holds: ' + next)
      : (i < 0 ? 'this day is not in the list, so there is nothing to step to'
               : 'this is the last day the store holds — there is nothing after it')));
  if (o.label !== false && i >= 0) {
    var n = el('span', 'step-n', (i + 1) + ' of ' + days.length);
    n.title = 'the days this store holds, in order. The arrows step through THESE, not '
            + 'through the calendar — a day+1 arrow would walk onto a day nobody built.';
    wrap.append(n);
  }
  if (host) host.append(wrap);
  return { prev: prev, next: next, node: wrap };
}

function monthGrid(host, o) {
  o = o || {};
  var ym = String(o.ym || '');
  var y = +ym.slice(0, 4), mo = +ym.slice(4, 6) - 1;
  var counts = o.counts || {}, months = o.months || [];
  var wrap = el('div', 'mgrid');
  var head = el('div', 'mg-head');
  function step(d) {
    var i = months.indexOf(ym);
    if (i < 0) return null;
    var j = i + d;
    return (j >= 0 && j < months.length) ? months[j] : null;
  }
  var prev = step(-1), next = step(1);
  var bp = el('button', 'seg-b' + (prev ? '' : ' dis'), '‹');
  if (prev && o.onmonth) bp.onclick = function () { o.onmonth(prev); };
  var bn = el('button', 'seg-b' + (next ? '' : ' dis'), '›');
  if (next && o.onmonth) bn.onclick = function () { o.onmonth(next); };
  head.append(bp, el('span', 'mg-title',
                     (isFinite(mo) ? MG_MON[mo] : '?') + ' ' + (isFinite(y) ? y : '?')), bn);
  wrap.append(head);
  var wk = el('div', 'mg-wk');
  ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].forEach(function (d) {
    wk.append(el('span', null, d)); });
  wrap.append(wk);
  var g = el('div', 'mg-g');
  var first = new Date(Date.UTC(y, mo, 1));
  var lead = (first.getUTCDay() + 6) % 7;
  for (var i = 0; i < lead; i++) g.append(el('div', 'mg-d mg-out', ''));
  var dim = new Date(Date.UTC(y, mo + 1, 0)).getUTCDate();
  var drawn = 0, withAny = 0;
  for (var dd = 1; dd <= dim; dd++) {
    var key = String(y) + String(mo + 1).padStart(2, '0') + String(dd).padStart(2, '0');
    var n = counts[key] || 0;
    var outside = !!(o.dim && o.dim.indexOf(key) < 0);
    var cell = el('div', 'mg-d' + (n ? ' has' : '') + (key === o.here ? ' sel' : '') +
                          (outside ? ' mg-faint' : ''));
    cell.append(el('span', 'mg-n', String(dd)));
    if (n) {
      cell.append(el('span', 'mg-c', String(n)));
      withAny++;
    }
    cell.title = key + ' — ' + (n ? (n + ' event' + (n === 1 ? '' : 's')) : 'no events');
    if (o.onpick) { cell.style.cursor = 'pointer';
      (function (k) { cell.onclick = function () { o.onpick(k); }; })(key); }
    g.append(cell); drawn++;
  }
  wrap.append(g);
  host.append(wrap);
  return { days: drawn, withAny: withAny, prev: prev, next: next };
}

function controlCSS(scope) {
  var id = 'u2c-controls';
  /* IT RETURNS A STRING ON EVERY PATH (UIM59). It used to `return;` -- undefined -- when
     the stylesheet was already injected, and a face doing the obvious
     `st.textContent = U2C.controlCSS() + myCSS` then got the literal characters
     "undefined" glued to the front of its first rule. `undefined.ml-owed{...}` is a
     selector that matches nothing, so exactly ONE rule silently died: the metalabels OWED
     box lost its border while every rule after it worked perfectly. A bordered box and an
     unbordered one are hard to tell apart in a screenshot when you are not looking for it,
     and nothing anywhere throws. '' is the honest empty value for a function whose job is
     to return CSS. */
  if (document.getElementById(id)) return '';
  var st = el('style'); st.id = id;
  /* THE MONTH GRID'S OWN STYLING LIVES HERE, with the other controls, so no face
     restyles a calendar and every page's month looks like the same month. */
  var MG = (scope || '') + " .mgrid{display:inline-block;min-width:330px}" +
    (scope || '') + " .mg-head{display:flex;align-items:center;gap:10px;margin-bottom:8px}" +
    (scope || '') + " .mg-title{font:13px ui-monospace,monospace;color:" + PAL.ink + "}" +
    (scope || '') + " .mg-wk{display:grid;grid-template-columns:repeat(7,1fr);gap:3px;" +
      "font:10px ui-monospace,monospace;color:" + PAL.faint + ";margin-bottom:3px}" +
    (scope || '') + " .mg-wk span{text-align:center}" +
    (scope || '') + " .mg-g{display:grid;grid-template-columns:repeat(7,1fr);gap:3px}" +
    (scope || '') + " .mg-d{position:relative;height:42px;border:1px solid " + PAL.line +
      ";border-radius:6px;background:#0f1626}" +
    (scope || '') + " .mg-d.mg-out{border:0;background:none}" +
    (scope || '') + " .mg-d.mg-faint{opacity:.35}" +
    (scope || '') + " .mg-d.has{border-color:" + PAL.money + "}" +
    (scope || '') + " .mg-d.sel{box-shadow:0 0 0 1.5px " + PAL.ink + " inset}" +
    (scope || '') + " .mg-n{position:absolute;top:3px;left:5px;font:10px ui-monospace," +
      "monospace;color:" + PAL.faint + "}" +
    (scope || '') + " .mg-c{position:absolute;bottom:4px;right:6px;font:13px ui-monospace," +
      "monospace;color:" + PAL.money + "}";
  /* THE TABLE'S OWN STYLING LIVES HERE TOO, for the same reason: four tables across two
     faces must look like four of the same table, and they cannot if each face styles its
     own. A window and an instant are told apart by SHAPE here, never by hue (F3880). */
  var DT = (scope || '') + " .ctlpair{display:inline-flex;align-items:center;gap:8px;white-space:nowrap}" +
    (scope || '') + " .dtab{margin-top:14px}" +
    (scope || '') + " .dtab-h{font:11px ui-monospace,monospace;letter-spacing:.6px;" +
      "text-transform:uppercase;color:" + PAL.faint + ";margin-bottom:7px}" +
    (scope || '') + " .dtab-note{display:flex;flex-wrap:wrap;gap:7px;align-items:center;" +
      "margin-bottom:8px}" +
    (scope || '') + " .dtab-frow th{padding-top:0;padding-bottom:6px;font-weight:400}" +
    (scope || '') + " .dtab-frow .dd{padding:1px 4px 1px 6px}" +
    (scope || '') + " .dtab-frow .dd-s{font-size:10.5px;padding:2px 1px}" +
    (scope || '') + " .dtab-filt{color:" + PAL.mark + "}" +
    (scope || '') + " .dtab-clr{margin-left:9px;background:none;border:1px solid " + PAL.line +
      ";border-radius:5px;color:" + PAL.dim + ";font:inherit;font-size:10.5px;padding:1px 7px;" +
      "cursor:pointer}" +
    (scope || '') + " .dtab-clr:hover{color:" + PAL.ink + "}" +
    (scope || '') + " .dtab-t{width:100%;border-collapse:collapse;font:12.5px ui-monospace," +
      "monospace;table-layout:fixed}" +
    (scope || '') + " .dtab-t th{text-align:left;font-weight:400;font-size:10.5px;" +
      "letter-spacing:.5px;text-transform:uppercase;color:" + PAL.faint + ";padding:0 10px 7px 0;" +
      /* A HEAD CLIPS LIKE A CELL (UIM59). `td` below already carried
         overflow/ellipsis/nowrap and `th` did not, so on a wide table two long
         column names ran together into one unreadable word --
         RIDE_LONG_REF_NET_PRIDE_SHORT_REF_NET_OFFER_CLASS on the metalabels tab.
         The name belongs to the producer: it must stay readable or be VISIBLY cut,
         never silently merged with its neighbour. */
      "overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" +
      "border-bottom:1px solid " + PAL.line + "}" +
    (scope || '') + " .dtab-t td{padding:7px 10px 7px 0;border-bottom:1px solid #131c2e;" +
      "color:" + PAL.ink + ";vertical-align:top;overflow:hidden;text-overflow:ellipsis;" +
      "white-space:nowrap}" +
    (scope || '') + " .dtab-t td.wrap{white-space:normal;overflow:visible}" +
    /* §V1.36 RIDER: the STATS sub-row. Muted, one line, and it does NOT get the row hover
       -- it is a continuation of the row above, not a row of its own to be read as data. */
    (scope || '') + " .dtab-t tr.dtab-sub td{color:" + PAL.dim + ";font-size:11px;" +
      "padding-top:0;padding-bottom:8px;white-space:normal;border-bottom:1px solid "
      + PAL.line + "}" +
    (scope || '') + " .dtab-t tr.dtab-sub:hover td{background:transparent}" +
    /* §V1.36: a tag is small, muted and inline -- the opposite of the pills the owner
       called "big junk". It never sits inside a money cell. */
    (scope || '') + " .dtab-t .mtag{display:inline-block;font-size:10px;line-height:14px;" +
      "padding:0 5px;margin-right:3px;border:1px solid " + PAL.line + ";border-radius:3px;"
      + "color:" + PAL.dim + ";max-width:120px;overflow:hidden;text-overflow:ellipsis;" +
      "white-space:nowrap;vertical-align:middle}" +
    (scope || '') + " .dtab-t .mgap{color:" + PAL.dim + ";font-variant-numeric:tabular-nums}" +
    (scope || '') + " .dtab-t tr:hover td{background:#0e1729}" +
    (scope || '') + " .dtab-t .tc-exact{color:" + PAL.ink + "}" +
    (scope || '') + " .dtab-t .tc-win{color:" + PAL.dim + "}" +
    (scope || '') + " .dtab-scroll{overflow:auto;border:1px solid " + PAL.line +
      ";border-radius:8px;padding:0 12px}" +
    (scope || '') + " .dtab-scroll thead th{position:sticky;top:0;background:#0f1626;z-index:2;" +
      "padding-top:9px}" +
    (scope || '') + " .dtab-foot{margin-top:8px;font:11px ui-monospace,monospace;color:" +
      PAL.faint + "}" +
    (scope || '') + " .twt{display:grid;grid-template-columns:1fr 1fr;gap:14px}" +
    (scope || '') + " .twt-c{border:1px solid " + PAL.line + ";border-radius:9px;padding:11px 13px}" +
    (scope || '') + " .twt-h{font:11px ui-monospace,monospace;letter-spacing:.6px;" +
      "text-transform:uppercase;color:" + PAL.faint + ";margin-bottom:9px}" +
    (scope || '') + " .twt-r{display:flex;justify-content:space-between;gap:12px;" +
      "font:12.5px ui-monospace,monospace;padding:3px 0}" +
    (scope || '') + " .twt-l{color:" + PAL.dim + "}" +
    (scope || '') + " .twt-v{color:" + PAL.ink + ";text-align:right}" +
    (scope || '') + " .twt-n{grid-column:1/-1;font:11px ui-monospace,monospace;color:" +
      PAL.faint + ";padding-top:2px}" +
    /* the legend ran its items together into one unreadable string on any face that had
       not styled .leg itself -- which is every face that uses the kit correctly. */
    (scope || '') + " .leg{display:flex;flex-wrap:wrap;gap:18px;align-items:center;" +
      "font:11.5px ui-monospace,monospace;margin-top:7px}" +
    (scope || '') + " .leg-i{display:inline-flex;align-items:center}" +
    (scope || '') + " .mpick{display:block}" +
    (scope || '') + " .mpick-b{display:flex;flex-wrap:wrap;gap:6px;margin-top:5px}" +
    (scope || '') + " .mpick-g{display:flex;align-items:baseline;gap:9px;width:100%;" +
      "margin-bottom:5px}" +
    (scope || '') + " .mpick-gl{flex:0 0 58px;font:10px ui-monospace,monospace;" +
      "letter-spacing:.08em;color:" + PAL.faint + ";text-transform:uppercase;cursor:help}" +
    (scope || '') + " .mpick-gi{display:flex;flex-wrap:wrap;gap:6px}" +
    (scope || '') + " .mp{display:inline-flex;align-items:center;background:#0f1626;" +
      "border:1px solid " + PAL.line + ";border-radius:8px;color:" + PAL.dim +
      ";font:inherit;font-size:12px;padding:4px 10px;cursor:pointer}" +
    (scope || '') + " .mp.on{color:" + PAL.ink + ";background:#16233d}" +
    (scope || '') + " .mp.dis{opacity:.4;cursor:not-allowed}" +
    (scope || '') + " .mp:hover:not(.dis):not(.on){color:" + PAL.ink + "}" +
    (scope || '') + " .mpc{position:relative}" +
    (scope || '') + " .mpc-b{white-space:nowrap}" +
    (scope || '') + " .mpc-p{position:absolute;top:100%;left:0;z-index:30;min-width:280px;max-width:560px;" +
      "max-height:380px;overflow:auto;margin-top:4px;padding:6px;background:#0f1626;border:1px solid " + PAL.line +
      ";border-radius:8px;box-shadow:0 10px 30px rgba(0,0,0,.5)}" +
    (scope || '') + " .mpc-g{font:10px ui-monospace,monospace;letter-spacing:.08em;text-transform:uppercase;" +
      "color:" + PAL.faint + ";padding:6px 6px 2px}" +
    (scope || '') + " .mpc-r{display:flex;align-items:center;gap:6px;padding:3px 6px;border-radius:5px;" +
      "cursor:pointer;font-size:12px;color:" + PAL.dim + ";white-space:nowrap}" +
    (scope || '') + " .mpc-r:hover{background:#16233d;color:" + PAL.ink + "}" +
    (scope || '') + " .mpc-r.on{color:" + PAL.ink + "}" +
    (scope || '') + " .mpc-r.dis{opacity:.4;cursor:not-allowed}" +
    (scope || '') + " .mpc-x{display:inline-block;width:22px;height:10px;margin-right:6px;border:1px dashed " +
      PAL.line + ";border-radius:2px}" +
    (scope || '') + " .mpc-s{color:" + PAL.faint + ";font-size:11px;overflow:hidden;text-overflow:ellipsis;" +
      "max-width:320px}" +
    /* 20261005, the compact multiPick's name, head and table (o.title, o.head, o.columns): one look for every face's dials */
    (scope || '') + " .mpc-b.mpc-tb{display:inline-flex;align-items:baseline;justify-content:space-between;gap:10px;" +
      "min-width:0;text-align:left}" +
    (scope || '') + " .mpc-n{color:" + PAL.ink + ";font-size:11.5px;letter-spacing:.3px;overflow:hidden;" +
      "text-overflow:ellipsis;white-space:nowrap;min-width:0}" +
    (scope || '') + " .mpc-c{color:" + PAL.dim + ";font-size:11.5px;white-space:nowrap;flex:none}" +
    (scope || '') + " .mpc-p.mpc-wide{width:max-content;min-width:520px;max-width:min(940px,94vw)}" +
    (scope || '') + " .mpc-h{padding:4px 6px 9px;margin-bottom:4px;border-bottom:1px solid " + PAL.line +
      ";white-space:normal}" +
    (scope || '') + " .mpc-ht{font:11px ui-monospace,monospace;letter-spacing:.06em;color:" + PAL.ink +
      ";margin-bottom:5px}" +
    (scope || '') + " .mpc-hx{font-size:12.5px;line-height:1.5;color:" + PAL.ink + ";white-space:pre-line}" +
    (scope || '') + " .mpc-hf{font:10px ui-monospace,monospace;color:" + PAL.faint + ";margin-top:6px;" +
      "white-space:pre-line;word-break:break-all}" +
    (scope || '') + " .mpc-t{border-collapse:collapse;font-size:12px;width:100%}" +
    /* the page's own table rules (a 36 px row, a rule under every cell, capital heads) do not reach the dial's table:
       its heads print as stored and its rows sit close, one faint rule above each item */
    (scope || '') + " .mpc-t th{position:sticky;top:-6px;z-index:1;background:#0f1626;text-align:left;" +
      "font:10px ui-monospace,monospace;letter-spacing:.04em;font-weight:400;text-transform:none;color:" + PAL.faint +
      ";padding:6px 10px 4px 0;white-space:nowrap;border-bottom:1px solid " + PAL.line + "}" +
    (scope || '') + " .mpc-t td{padding:4px 10px 4px 0;height:auto;border:0;color:" + PAL.dim +
      ";vertical-align:baseline;line-height:1.35}" +
    (scope || '') + " .mpc-t tr.mpc-tr td{border-top:1px solid #131c2e}" +
    (scope || '') + " .mpc-t td.mpc-m{width:28px;vertical-align:middle}" +
    (scope || '') + " .mpc-t td.mpc-k{white-space:nowrap}" +
    (scope || '') + " .mpc-t td.mpc-s{color:" + PAL.faint + ";font-size:11px;max-width:200px}" +
    (scope || '') + " .mpc-t tr.mpc-tr{cursor:pointer}" +
    (scope || '') + " .mpc-t tr.mpc-nt{cursor:pointer}" +
    (scope || '') + " .mpc-t tr.mpc-tr:hover td{background:#16233d;color:" + PAL.ink + "}" +
    (scope || '') + " .mpc-t tr.mpc-tr.on td{color:" + PAL.ink + "}" +
    (scope || '') + " .mpc-t tr.mpc-tr.dis{opacity:.4;cursor:not-allowed}" +
    (scope || '') + " .mpc-t tr.mpc-gr td{font:10px ui-monospace,monospace;letter-spacing:.08em;" +
      "text-transform:uppercase;color:" + PAL.faint + ";padding:10px 0 3px}" +
    (scope || '') + " .mpc-t tr.mpc-nt td{font-size:11px;color:" + PAL.faint + ";padding:0 10px 6px 0;border:0}" +
    /* 20261005, the explorer tree and the search (pickTree, searchPick): one look for every face that lists metrics */
    (scope || '') + " .ptree{display:flex;flex-direction:column;gap:6px;min-width:0}" +
    (scope || '') + " .ptree-l{font:11px ui-monospace,monospace;letter-spacing:.06em;color:" + PAL.dim + ";text-transform:uppercase}" +
    (scope || '') + " .ptree-q{box-sizing:border-box;width:100%;height:34px;padding:0 10px;border-radius:8px;border:1px solid " +
      PAL.line + ";background:#0f1626;color:" + PAL.ink + ";font:inherit;font-size:13px;outline:none}" +
    (scope || '') + " .ptree-list{display:flex;flex-direction:column;gap:1px;overflow-y:auto;padding-right:2px}" +
    (scope || '') + " .ptree-f{display:flex;align-items:baseline;gap:7px;width:100%;padding:7px 6px;border:0;border-radius:6px;" +
      "background:none;color:" + PAL.ink + ";font:inherit;text-align:left;cursor:pointer}" +
    (scope || '') + " .ptree-p{display:flex;align-items:baseline;gap:7px;width:100%;padding:5px 6px 5px 16px;border:0;" +
      "border-radius:6px;background:none;color:" + PAL.ink + ";font:inherit;text-align:left;cursor:pointer}" +
    (scope || '') + " .ptree-f.open{background:#141e33}" +
    (scope || '') + " .ptree-p.open{background:#16213a}" +
    (scope || '') + " .ptree-f:hover{background:#16233d}" +
    (scope || '') + " .ptree-p:hover{background:#16233d}" +
    (scope || '') + " .ptree-c{width:10px;font-size:10px;color:" + PAL.dim + ";flex:none}" +
    (scope || '') + " .ptree-k{font:600 12px ui-monospace,monospace;color:" + PAL.ink + ";flex:none;min-width:18px}" +
    (scope || '') + " .ptree-p .ptree-k{font-weight:400;color:" + PAL.dim + ";min-width:30px}" +
    (scope || '') + " .ptree-h{font-size:11.5px;color:" + PAL.dim + ";flex:1 1 auto;min-width:0;line-height:1.35;" +
      "overflow-wrap:anywhere}" +
    (scope || '') + " .ptree-p .ptree-h{color:" + PAL.ink + ";letter-spacing:.03em}" +
    (scope || '') + " .ptree-n{font-size:11px;color:" + PAL.dim + ";flex:none;white-space:nowrap}" +
    (scope || '') + " .ptree-i{display:grid;grid-template-columns:28px minmax(0,1fr);gap:4px;align-items:start;padding-left:24px}" +
    (scope || '') + " .ptree-pin{width:26px;height:22px;padding:0;border-radius:5px;border:1px solid " + PAL.line +
      ";background:none;color:" + PAL.dim + ";font:inherit;font-size:12px;line-height:1;cursor:pointer;display:flex;" +
      "align-items:center;justify-content:center}" +
    (scope || '') + " .ptree-pin svg{margin-right:0 !important}" +
    (scope || '') + " .ptree-i.on .ptree-pin{border-color:#3987e5;background:#1a2a47;color:" + PAL.ink + "}" +
    (scope || '') + " .ptree-nm{display:grid;grid-template-columns:44px minmax(0,1fr);gap:6px;align-items:baseline;width:100%;" +
      "padding:4px;border:0;border-radius:5px;background:none;color:" + PAL.ink + ";font:inherit;text-align:left;cursor:pointer}" +
    (scope || '') + " .ptree-nm:hover{background:#16233d}" +
    (scope || '') + " .ptree-i.look .ptree-nm{background:#1a2a47;outline:1px dashed " + PAL.mark + "}" +
    (scope || '') + " .ptree-in{font:11.5px ui-monospace,monospace;color:" + PAL.ink + ";overflow-wrap:anywhere}" +
    (scope || '') + " .ptree-iw{font-size:11.5px;color:" + PAL.dim + ";line-height:1.4;overflow-wrap:anywhere}" +
    (scope || '') + " .ptree-none{font-size:12px;color:" + PAL.dim + ";padding:6px 2px}" +
    (scope || '') + " .spick{display:flex;flex-direction:column;gap:6px;min-width:0}" +
    (scope || '') + " .spick-l{font:11px ui-monospace,monospace;letter-spacing:.06em;color:" + PAL.dim + ";text-transform:uppercase}" +
    (scope || '') + " .spick-q{box-sizing:border-box;width:100%;height:40px;padding:0 12px;border-radius:9px;border:1px solid " +
      PAL.line + ";background:#0f1626;color:" + PAL.ink + ";font:inherit;font-size:14.5px;outline:none}" +
    (scope || '') + " .spick-r{display:flex;flex-direction:column;gap:4px}" +
    (scope || '') + " .spick-n{font-size:12px;color:" + PAL.dim + ";padding:2px}" +
    (scope || '') + " .spick-i{display:grid;grid-template-columns:minmax(0,1fr) 88px;gap:6px}" +
    (scope || '') + " .spick-lk{display:grid;grid-template-columns:78px minmax(0,200px) minmax(0,1fr);gap:10px;align-items:baseline;" +
      "min-width:0;padding:7px 10px;border-radius:8px;border:1px solid " + PAL.line + ";background:#0f1626;color:" + PAL.ink +
      ";font:inherit;text-align:left;cursor:pointer}" +
    (scope || '') + " .spick-lk:hover{border-color:#2c3d5c}" +
    (scope || '') + " .spick-i.look .spick-lk{border-color:" + PAL.mark + ";border-style:dashed}" +
    (scope || '') + " .spick-c{font:12.5px ui-monospace,monospace;color:" + PAL.ink + "}" +
    (scope || '') + " .spick-t{font-size:11px;letter-spacing:.04em;color:" + PAL.dim + ";line-height:1.35;" +
      "overflow-wrap:anywhere}" +
    (scope || '') + " .spick-w{font-size:12.5px;color:" + PAL.ink + ";line-height:1.4;overflow-wrap:anywhere}" +
    (scope || '') + " .spick-pin{border-radius:8px;border:1px solid " + PAL.line + ";background:#1a2436;color:#86b6ef;font:inherit;" +
      "font-size:12.5px;cursor:pointer}" +
    (scope || '') + " .spick-i.on .spick-pin{color:#5fc7a0;border-color:#2c5a4a}" +
    /* 20261005, resizeEdge: the draggable edge between two boxes, a line and a grip that turn blue under the pointer */
    (scope || '') + " .redge{flex:none;align-self:stretch;width:14px;margin:0 -7px;cursor:col-resize;position:relative;" +
      "touch-action:none;outline:none;z-index:1}" +
    (scope || '') + " .redge::after{content:'';position:absolute;top:10px;bottom:10px;left:6px;width:2px;border-radius:2px;" +
      "background:" + PAL.line + "}" +
    (scope || '') + " .redge::before{content:'';position:absolute;top:22px;left:2px;width:8px;height:34px;border-radius:5px;" +
      "border:1px solid " + PAL.line + ";background:#0f1626;z-index:1}" +
    (scope || '') + " .redge:hover::after{background:#3987e5}" +
    (scope || '') + " .redge:hover::before{border-color:#3987e5}" +
    (scope || '') + " .redge.on::after{background:#3987e5}" +
    (scope || '') + " .redge.on::before{border-color:#3987e5;background:#1a2a47}" +
    (scope || '') + " .redge:focus-visible::before{border-color:#3987e5;box-shadow:0 0 0 2px rgba(57,135,229,.35)}" +
    (scope || '') + " .mpick-n{font:10.5px ui-monospace,monospace;color:" + PAL.faint +
      ";margin-top:5px}";
  st.textContent = DT + MG + (scope || '') + " .seg{display:inline-flex;border:1px solid " + PAL.line +
    ";border-radius:8px;overflow:hidden;background:#0f1626}" +
    (scope || '') + " .seg-b{background:none;border:0;border-right:1px solid " + PAL.line +
    ";color:" + PAL.dim + ";font:inherit;font-size:12.5px;padding:5px 12px;cursor:pointer}" +
    (scope || '') + " .seg-b:last-child{border-right:0}" +
    (scope || '') + " .seg-b.on{background:#16233d;color:" + PAL.ink + "}" +
    (scope || '') + " .seg-b.dis{opacity:.45;cursor:not-allowed}" +
    (scope || '') + " .seg-b:hover:not(.dis):not(.on){color:" + PAL.ink + "}" +
    (scope || '') + " .dd{display:inline-flex;align-items:center;gap:6px;border:1px solid " +
    PAL.line + ";border-radius:8px;background:#0f1626;padding:2px 8px 2px 10px}" +
    (scope || '') + " .dd-l{color:" + PAL.faint + ";font-size:11px;text-transform:uppercase;letter-spacing:.5px}" +
    (scope || '') + " .dd-s{background:none;border:0;color:" + PAL.ink +
    ";font:inherit;font-size:12.5px;padding:4px 2px;cursor:pointer;outline:none}" +
    (scope || '') + " .dd-s option{background:#0f1626;color:" + PAL.ink + "}" +
    /* THE STEPPER wears the segmented control's own skin, because it IS one: two cells in
       one bordered box. It sits next to the day dropdown and must not read as a stray pair
       of browser buttons -- which is exactly what it looked like unstyled. The disabled end
       keeps its arrow VISIBLE and dims it: a vanished arrow says "no such control", a dim
       one says "you are at the end", and only the second is true (F6329, on the glass). */
    (scope || '') + " .stepwrap{display:inline-flex;align-items:center}" +
    (scope || '') + " .step{display:inline-flex;border:1px solid " + PAL.line +
    ";border-radius:8px;overflow:hidden;background:#0f1626}" +
    (scope || '') + " .stepb{background:none;border:0;border-right:1px solid " + PAL.line +
    ";color:" + PAL.dim + ";font:inherit;font-size:13px;line-height:1;padding:5px 11px;" +
    "cursor:pointer}" +
    (scope || '') + " .stepb:last-child{border-right:0}" +
    (scope || '') + " .stepb.dis{opacity:.35;cursor:not-allowed}" +
    (scope || '') + " .stepb:hover:not(.dis){color:" + PAL.ink + ";background:#16233d}" +
    (scope || '') + " .step-n{margin-left:9px;font:11px ui-monospace,monospace;color:" +
    PAL.faint + ";white-space:nowrap;cursor:help}" +
    (scope || '') + " .ovl{margin:10px 0 4px;padding:10px 12px;border:1px solid " +
    PAL.line + ";border-radius:10px;background:#0f1626}" +
    (scope || '') + " .ovl h3{margin:0 0 6px}" +
    (scope || '') + " .foldm{color:" + PAL.mark + ";font-size:11px;margin-left:3px;" +
    "cursor:help}" +
    (scope || '') + " .dials{display:flex;flex-wrap:wrap;align-items:center;gap:10px;" +
    "margin:2px 0 12px}" +
    (scope || '') + " .dials-n{flex-basis:100%;font:10.5px ui-monospace,monospace;color:" +
    PAL.faint + "}" +
    (scope || '') + " .gateh{font:11px ui-monospace,monospace;letter-spacing:.08em;" +
    "text-transform:uppercase;color:" + PAL.mark + ";margin:14px 0 4px;padding-top:10px;" +
    "border-top:1px solid " + PAL.line + ";cursor:help}" +
    (scope || '') + " .lcnt{display:inline-flex;align-items:center;gap:7px;flex-wrap:wrap}" +
    (scope || '') + " .lcnt-i{display:inline-flex;align-items:center;gap:5px}" +
    (scope || '') + " .lcnt-l{font:10.5px ui-monospace,monospace;color:" + PAL.faint + "}" +
    (scope || '') + " .lcnt-n{font:12px ui-monospace,monospace;color:" + PAL.ink + "}" +
    (scope || '') + " .lcnt-s{color:" + PAL.line + "}" +
    (scope || '') + " .lcnt-m{display:inline-block;width:13px;height:9px;border-radius:2px}" +
    (scope || '') + " .lcnt-dash{border:1.3px dashed " + PAL.mark + "}" +
    (scope || '') + " .lcnt-hatch{border:1px solid " + PAL.mark + ";background:" +
    "repeating-linear-gradient(-45deg," + PAL.mark + " 0 1.5px,transparent 1.5px 4px)}";
  document.head.append(st);
  return '';            /* EVERY PATH RETURNS A STRING: the first call fell off the end (20261005) */
}


/* ══════════════════════════════════════════════════════════════════════════════════════
   GRAIN -- 1m · 5m · 15m · 1h · 4h.  

   ONE BUCKET IS FOUR STORED VALUES, SELECTED -- NEVER COMPUTED:
       open  = FIRST stored row's open        high = MAX  of the stored highs
       close = LAST  stored row's close       low  = MIN  of the stored lows
   All four are in R6's permitted fold list (first|last|max|min|sum|count), and every one
   of them is a number that is ON DISK in some row. Nothing is averaged, divided,
   interpolated or filled. NO NUMBER IS MINTED -- which is the thing R6 actually guards.

   AND THE OLD REFUSAL WAS RIGHT ABOUT ONE THING, so it is kept: a fat candle must never
   swallow a dark minute. Therefore --
     · a bucket holding NO stored row is NOT EMITTED AT ALL, so the gap hatching under the
       tape survives unchanged at every grain;
     · a bucket holding FEWER rows than its grain comes back wearing `partial` and its own
       count, and candles() draws it dashed rather than as a whole bar.
   Grain 1 is the identity: same array, same rows, nothing touched.
   ══════════════════════════════════════════════════════════════════════════════════════ */
/* THE ONE GRAIN TABLE, so no face writes its own list of candle sizes -- the same reason
   palette() and glyphs() exist. A face that wants a different set passes `items`; it does
   not fork this. */
var GRAINS = [{ v: 1, label: '1m' }, { v: 5, label: '5m' }, { v: 15, label: '15m' },
              { v: 60, label: '1h' }, { v: 240, label: '4h' }];
function grains() { return GRAINS.slice(); }

/* THE ONE PLACE A GRAIN IS SPELLED. "60" prints as "1h" on the control, in the window
   chips, in a hover sentence and in a report -- from here, once. */
function grainLabel(g) {
  g = Math.max(1, Math.round(g || 1));
  for (var i = 0; i < GRAINS.length; i++) if (GRAINS[i].v === g) return GRAINS[i].label;
  return g % 60 === 0 ? (g / 60) + 'h' : g + 'm';
}

/* THE WHOLE GRAIN CHOOSER IN ONE CALL. Owner ruling, 20260821: the new features have to be
   canonical functions a later face can reuse -- so a face asks for a grain control, it does
   not assemble one out of a dropdown and a list it keeps its own copy of. Five options, so
   by the controls rule this is a dropdown and never a row of loose pills. It carries its own
   law sentence on hover, writes the grain to the address itself (replaceState, never a
   navigation), and renders a DISABLED tag rather than vanishing when there is nothing to
   group -- "a thing that is not ready still says so".
   `{value, items, key, absent, why, onchange}` -> the chosen grain in minutes. */
function grainControl(host, o) {
  o = o || {};
  var items = o.items || GRAINS, cur = Math.max(1, Math.round(o.value || 1));
  if (o.absent) {                       /* no bars to group: say so, do not hide */
    var tag = el('span', 'tag', 'grain · ' + (isWord(o.absent) ? o.absent.word : String(o.absent)));
    tag.title = (isWord(o.absent) ? (o.absent.why || '') : String(o.absent));
    host.append(tag);
    return cur;
  }
  dropdown(host, {
    label: o.label || 'grain',
    value: String(cur),
    items: items.map(function (g) { return { value: String(g.v), label: g.label }; }),
    why: o.why || GRAIN_LAW,
    onchange: function (v) {
      var g = parseInt(v, 10) || 1;
      if (o.key !== null) addrSave(o.key || 'grain', g === 1 ? null : g);
      if (o.onchange) o.onchange(g);
    }
  });
  return cur;
}
/* the sentence the grain control and the bucket fold both quote, written once */
var GRAIN_LAW =
  'minutes per candle body. open = FIRST stored open · high = MAX stored high · low = MIN ' +
  'stored low · close = LAST stored close, over the stored rows inside each bucket. Four ' +
  'permitted folds (F7058 R6) — every number drawn is a number on disk; nothing is ' +
  'averaged, divided, interpolated or filled. A bucket holding NO stored row is not drawn ' +
  'at any grain, so a dark minute stays dark; a bucket holding only some of its minutes is ' +
  'drawn dashed and says so on hover.';

function bucket(bars, grain, o) {
  o = o || {};
  var g = Math.max(1, Math.round(grain || 1));
  var src = bars || [], rel = o.read_from || '';
  if (g === 1) {
    return { bars: src.slice(), grain: 1, source_n: src.length, emitted: src.length,
             empty: 0, partial: 0, read_from: rel,
             fold: 'grain 1 minute: one body per stored row, placed as-is. No grouping ' +
                   'of any kind.' };
  }
  var by = {}, kept = 0;
  src.forEach(function (b) {
    if (b == null || b.x == null || !isFinite(b.x)) return;
    if (b.o == null || b.h == null || b.l == null || b.c == null) return;
    var k = Math.floor(b.x / g) * g;
    (by[k] = by[k] || []).push(b); kept++;
  });
  var keys = Object.keys(by).map(Number).sort(function (a, b2) { return a - b2; });
  var out = [], nPart = 0;
  keys.forEach(function (k) {
    var rows = by[k].slice().sort(function (a, b2) { return a.x - b2.x; });
    var hi = rows[0].h, lo = rows[0].l;                 /* MAX and MIN -- two permitted folds */
    rows.forEach(function (r) { if (r.h > hi) hi = r.h; if (r.l < lo) lo = r.l; });
    var part = rows.length < g;
    if (part) nPart++;
    out.push({ x: k, x1: k + g, n: rows.length, span: g, partial: part,
               o: rows[0].o,                            /* FIRST */
               h: hi,                                   /* MAX   */
               l: lo,                                   /* MIN   */
               c: rows[rows.length - 1].c,              /* LAST  */
               first_x: rows[0].x, last_x: rows[rows.length - 1].x });
  });
  /* how many bucket slots the source spans, so "empty" is a COUNT and not a guess */
  var slots = 0;
  if (keys.length) slots = Math.floor(keys[keys.length - 1] / g) - Math.floor(keys[0] / g) + 1;
  return { bars: out, grain: g, source_n: src.length, kept: kept, emitted: out.length,
           empty: Math.max(0, slots - out.length), partial: nPart, read_from: rel,
           fold: 'grain ' + g + ' minutes: open = FIRST stored open, high = MAX stored ' +
                 'high, low = MIN stored low, close = LAST stored close, over the stored ' +
                 'rows inside each bucket. Four permitted folds (F7058 R6); every number ' +
                 'printed is a number on disk. A bucket with no stored row is not drawn, ' +
                 'so a dark minute stays dark at every grain. ' + out.length +
                 ' bucket(s) from ' + kept + ' stored row(s); ' + nPart + ' partial.' };
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   THE CROSSHAIR.  

   Two rules follow the pointer and BOTH AXES GET A READOUT: the clock on the time axis,
   the value in the price gutter. THE TIME READOUT SNAPS TO THE STORED MINUTE under the
   pointer, so the number it prints names a ROW rather than a pixel.

   THREE THINGS IN HERE ARE LOAD-BEARING AND ALL THREE ARE SCAR TISSUE:
   (1) every mark is pointer-events:none, or the crosshair eats the drags of the chart it
       is drawn on -- attachAxes listens on the svg and a child that swallows the pointer
       kills pan, stretch and double-click at once.
   (2) the last pointer position is remembered at MODULE level and redrawn on attach. A
       redraw REPLACES the svg, and a crosshair bound to a replaced element vanishes in the
       middle of a gesture -- the same scar that made attachAxes bind its drag on `window`.
   (3) the price is read through bd.toVal(), the band's OWN inverse. A second copy of that
       formula here would be a fork that drifts the day someone pads a scale.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function crosshair(ch, o) {
  o = o || {};
  /* ── ONE CROSSHAIR, EVERY BAND IT CROSSES.
     A chart is a STACK of bands -- price, running P&L, money by hour -- and each has its
     own scale. A crosshair that knows one band goes blind the moment the pointer leaves it,
     which is what made the P&L band silent. It now carries a LIST and reads the band the
     pointer is actually inside, through THAT band's own toVal. One rule, many rulers. ── */
  var bands = o.bands || (o.band ? [{ band: o.band, name: o.name, dp: o.dp }] : []);
  var bd = o.band || (bands[0] && bands[0].band), plot = o.plot || [0, ch.H];
  var tY = o.timeAxisY == null ? plot[1] + 12 : o.timeAxisY;
  var vx = o.valueAxisX == null ? ch.W - ch.R : o.valueAxisX;
  var g = svgEl('g', { 'data-kind': 'crosshair' });
  var rg = svgEl('g', { 'data-kind': 'readout' });
  g.style.pointerEvents = 'none';                                   /* (1) */
  g.style.display = 'none';
  ch.frontLayer.append(g);
  g.append(rg);
  ch.tally('crosshair');
  var DASH = '3 3';
  var vline = svgEl('line', { stroke: PAL.dim, 'stroke-width': .7, 'stroke-dasharray': DASH, opacity: .9 });
  var hline = svgEl('line', { stroke: PAL.dim, 'stroke-width': .7, 'stroke-dasharray': DASH, opacity: .9 });
  var tBox = svgEl('rect', { rx: 2, fill: PAL.card, stroke: PAL.dim, 'stroke-width': .6 });
  var tTxt = svgText({ 'text-anchor': 'middle', fill: PAL.ink, style: 'font:10.5px sans-serif' }, '');
  var vBox = svgEl('rect', { rx: 2, fill: PAL.card, stroke: PAL.dim, 'stroke-width': .6 });
  var vTxt = svgText({ 'text-anchor': 'start', fill: PAL.ink, style: 'font:10.5px sans-serif' }, '');
  g.append(vline, hline, tBox, tTxt, vBox, vTxt);
  why(g, o.why, 'crosshair: the clock is the STORED MINUTE under the pointer; the price is ' +
                'this band’s own scale read backwards. Neither is a new number.');

  /* AMENDED 20261005 (the UI lane, the combined Day tab): o.onmove(m) hears the stored minute the rule snapped to, on every
     move, and o.onleave() hears the rule go away, once; so a panel beside the chart (the values of every pin at the
     cursor, the value printed on each band) follows the same minute as the crosshair without a second copy of its snap. */
  var shownX = false;
  function hide() { g.style.display = 'none'; if (shownX) { shownX = false; if (o.onleave) o.onleave(); } }
  function at(px, py) {
    if (px < ch.L || px > ch.W - ch.R || py < plot[0] || py > plot[1]) { hide(); return; }
    /* SNAP TO A STORED ROW -- placement, not arithmetic */
    var m = Math.round(ch.xToVal(px));
    if (m < ch.win[0]) m = Math.ceil(ch.win[0]);
    if (m > ch.win[1]) m = Math.floor(ch.win[1]);
    shownX = true;
    if (o.onmove) o.onmove(m);
    var sx = ch.X(m);
    if (!isFinite(sx) || sx < ch.L || sx > ch.W - ch.R) sx = px;
    g.style.display = '';
    vline.setAttribute('x1', sx); vline.setAttribute('x2', sx);
    vline.setAttribute('y1', plot[0]); vline.setAttribute('y2', plot[1]);
    hline.setAttribute('x1', ch.L); hline.setAttribute('x2', ch.W - ch.R);
    hline.setAttribute('y1', py); hline.setAttribute('y2', py);
    /* the clock, ON the time axis */
    var lbl = (o.fmtT || clock)(m), w = lbl.length * 6.1 + 9;
    var bx = Math.max(ch.L, Math.min(ch.W - ch.R - w, sx - w / 2));
    tBox.setAttribute('x', bx); tBox.setAttribute('y', tY - 10);
    tBox.setAttribute('width', w); tBox.setAttribute('height', 14);
    tTxt.setAttribute('x', bx + w / 2); tTxt.setAttribute('y', tY);
    tTxt.textContent = lbl;
    /* the value, IN the gutter -- from whichever band the pointer is inside */
    var hit = null;
    for (var bi = 0; bi < bands.length; bi++) {
      var cand = bands[bi] && bands[bi].band;
      if (cand && cand.toVal && py >= cand.y0 && py <= cand.y1) { hit = bands[bi]; break; }
    }
    if (hit) {
      var hbd = hit.band;
      var dp = hit.dp == null ? (o.dp == null ? ((hbd.hi - hbd.lo) < 1 ? 4 : 2) : o.dp) : hit.dp;
      var vv = hbd.toVal(py);
      var fmt = hit.fmt || o.fmtV || function (x) { return Number(x).toFixed(dp); };
      var vl = fmt(vv) + (hit.unit ? (' ' + hit.unit) : '');
      var vw = vl.length * 6.1 + 9;
      vBox.setAttribute('x', vx + 2); vBox.setAttribute('y', py - 7);
      vBox.setAttribute('width', vw); vBox.setAttribute('height', 14);
      vTxt.setAttribute('x', vx + 6); vTxt.setAttribute('y', py + 3.5);
      vTxt.textContent = vl;
      vBox.style.display = ''; vTxt.style.display = '';
    } else { vBox.style.display = 'none'; vTxt.style.display = 'none'; }
    /* ── THE READOUT: EVERY SERIES AT THIS POINT, IN ONE PANEL. ──
        With one line the gutter chip was enough
       with several, a reader would have to hover each line in turn and hold four numbers
       in their head to compare them -- which is the comparison the overlay exists to make.
       o.readout(x) returns [{ink, dash, label, text, glyph}] and this draws them as one
       panel beside the rule, flipping to the other side when it would run off the edge. */
    /* A BAND MAY OWN ITS READOUT. One crosshair crosses a STACK of bands, and the series
       whose values the reader wants belong to ONE of them. A single chart-wide readout
       either follows the pointer into bands that know nothing about it, or -- as here --
       never gets attached at all because no one band could claim it. `bands[i].readout`
       lets the band that HOLDS the lines answer for them, and o.readout still serves the
       chart that is all one panel. */
    var ro = (hit && hit.readout) || o.readout;
    if (ro) {
      var list = ro(m) || [];
      while (rg.firstChild) rg.removeChild(rg.firstChild);
      if (!list.length) { rg.style.display = 'none'; return; }
      rg.style.display = '';
      /* An entry that carries ONLY a head is the panel's title, not a series. It used to
         be drawn as both, which printed a nameless row with an em dash under every title. */
      var head = (list[0] && list[0].head && list[0].label == null) ? list[0].head : null;
      if (head) list = list.slice(1);
      if (!list.length && !head) { rg.style.display = 'none'; return; }
      var PADX = 9, ROW = 15, HEAD = head ? 17 : 0;
      /* A ROW MAY CARRY A SECOND VALUE. On a running chart the reader needs BOTH what a
         line did on the hovered day and where it has got to — a cumulative cannot answer
         the first, and on a step line they are never the same question. `sub` is that
         second number, printed dimmer after the first so the pair reads as one row. */
      /* THE WIDTH IS MEASURED PART BY PART, NOT GUESSED FROM A CHARACTER TOTAL. Summing
         the lengths and multiplying by one factor undercounts, because the swatch, the
         arrow and the gaps are not characters -- and the label then ran into the number.
         Monospace here, so a per-part count is exact. */
      var CW = 6.6, wid = 0;
      list.forEach(function (r) {
        var w = (r.ink ? 22 : 0)
              + String(r.label || '').length * CW
              + 14
              + (String(r.glyph || '').length ? 14 : 0)
              + String(r.text == null ? '—' : r.text).length * CW;
        if (r.sub != null) w += 14 + String(r.sub).length * CW;
        wid = Math.max(wid, w);
      });
      wid = Math.max(140, Math.max(wid + PADX * 2, head ? head.length * CW + PADX * 2 : 0));
      var hgt = list.length * ROW + HEAD + 10;
      var flip = (sx + 14 + wid) > (ch.W - ch.R);
      var bx2 = flip ? (sx - 14 - wid) : (sx + 14);
      var by = Math.max(plot[0] + 2, Math.min(plot[1] - hgt - 2, py - hgt / 2));
      /* ── AND IT KEEPS OFF THE PERMANENT LABELS. ──
         The end labels were just placed so they cannot cover each other; a panel that then
         parks on top of them re-creates the same fault one layer up. The band hands over
         the ground its labels occupy and the panel goes round it -- first to the other
         side, and if neither side is clear, above or below, whichever is roomier. */
      var av = hit && (typeof hit.avoid === 'function' ? hit.avoid() : hit.avoid);
      if (av) {
        var over = function (x, y) {
          return !(x + wid < av.x0 || x > av.x1 || y + hgt < av.y0 || y > av.y1); };
        if (over(bx2, by)) {
          var alt = flip ? (sx + 14) : (sx - 14 - wid);
          if (alt >= ch.L && alt + wid <= ch.W - ch.R && !over(alt, by)) { bx2 = alt; }
          else {
            var up = av.y0 - hgt - 4, dn = av.y1 + 4;
            var upOK = up >= plot[0] + 2, dnOK = dn + hgt <= plot[1] - 2;
            if (upOK && (!dnOK || (py - av.y0) < (av.y1 - py))) by = up;
            else if (dnOK) by = dn;
          }
        }
      }
      rg.append(svgEl('rect', { x: bx2, y: by, width: wid, height: hgt, rx: 6,
                                fill: PAL.card, stroke: PAL.line, opacity: .97 }));
      if (head) {
        rg.append(svgText({ x: bx2 + PADX, y: by + 13, fill: PAL.faint,
                            style: 'font:10.5px ui-monospace,monospace' }, head));
      }
      list.forEach(function (r, i) {
        var yy = by + HEAD + 12 + i * ROW;
        if (r.ink) {
          var sl = svgEl('line', { x1: bx2 + PADX, y1: yy - 4, x2: bx2 + PADX + 16, y2: yy - 4,
                                   stroke: r.ink, 'stroke-width': 2 });
          if (r.dash) sl.setAttribute('stroke-dasharray', r.dash);
          rg.append(sl);
        }
        rg.append(svgText({ x: bx2 + PADX + (r.ink ? 22 : 0), y: yy, fill: PAL.dim,
                            style: 'font:11px ui-monospace,monospace' }, r.label || ''));
        var subW = 0;
        if (r.sub != null) {
          var st = String(r.sub);
          subW = st.length * 6.6 + 10;
          rg.append(svgText({ x: bx2 + wid - PADX, y: yy, fill: r.subColour || PAL.dim,
                              'text-anchor': 'end',
                              style: 'font:11.5px ui-monospace,monospace' }, st));
          rg.append(svgText({ x: bx2 + wid - PADX - subW + 3, y: yy, fill: PAL.faint,
                              'text-anchor': 'end',
                              style: 'font:10px ui-monospace,monospace' }, '\u2192'));
        }
        rg.append(svgText({ x: bx2 + wid - PADX - subW - (r.sub != null ? 9 : 0), y: yy,
                            fill: r.colour || PAL.ink, 'text-anchor': 'end',
                            style: 'font:11.5px ui-monospace,monospace' },
                          (r.glyph ? r.glyph + ' ' : '') + (r.text == null ? '—' : r.text)));
      });
    } else { rg.style.display = 'none'; }
  }
  function fromClient(cx, cy) {
    var r = ch.svg.getBoundingClientRect();
    if (!r.width || !r.height) { hide(); return; }
    if (cx < r.left || cx > r.right || cy < r.top || cy > r.bottom) { hide(); return; }
    at((cx - r.left) * (ch.W / r.width), (cy - r.top) * (ch.H / r.height));
  }
  ch.svg.addEventListener('pointermove', function (ev) {
    _XHC = { cx: ev.clientX, cy: ev.clientY };
    fromClient(ev.clientX, ev.clientY);
  });
  ch.svg.addEventListener('pointerleave', function () { _XHC = null; hide(); });
  if (_XHC) fromClient(_XHC.cx, _XHC.cy);                            /* (2) */
  return { move: fromClient, hide: hide };
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   dayStrip -- WHICH DAYS CARRY THIS THING, AS A PICTURE.
   Built for the models panel (owner, 20260821) but deliberately general: any store that
   covers SOME of an era's days needs this, and every one of them otherwise ends up
   printing a bare word on an empty day, which reads as a broken page rather than as a
   measurement. This lane has already paid for that once -- F7474, where a gate this seat
   invented cost the owner a pane he had asked for.

   One column per day, one cell per KIND of evidence. A cell is FILLED when that day
   carries that kind and HOLLOW when it does not, so the strip reads in greyscale with no
   colour doing any work (F3880) -- colour only agrees with the shape, it never carries the
   fact alone. The current day wears a ring. Every cell hovers its own sentence, and a day
   is clickable when the caller passes onpick.

   `items`  [{day, marks:{key:bool}, here}]
   `o`      {marks:[{key,label}], onpick, why, height}
   ══════════════════════════════════════════════════════════════════════════════════════ */
function dayStrip(host, items, o) {
  o = o || {};
  items = items || [];
  var kinds = o.marks || [{ key: 'has', label: 'has' }];
  var n = items.length || 1;
  var CW = 100 / n;                                   /* per-day column, in percent of W */
  var W = 1180, LAB = 46, cellH = 13, gap = 3;
  var H = kinds.length * (cellH + gap) + 20;
  var svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, 'data-kind': 'daystrip' });
  svg.style.width = '100%'; svg.style.height = 'auto'; svg.style.display = 'block';
  var plotW = W - LAB - 4;
  var colW = plotW / n;
  kinds.forEach(function (k, ki) {
    var y = ki * (cellH + gap) + 2;
    svg.append(svgText({ x: 0, y: y + cellH - 3, fill: PAL.dim,
                         style: 'font:10px sans-serif' }, k.label));
    items.forEach(function (it, i) {
      var on = !!(it.marks || {})[k.key];
      var x = LAB + i * colW;
      var cell = svgEl('rect', {
        x: x + 0.6, y: y, width: Math.max(1.5, colW - 1.2), height: cellH, rx: 2,
        fill: on ? PAL.money : 'none',
        stroke: on ? PAL.money : PAL.faint,
        'stroke-width': on ? 0 : 0.8,
        opacity: on ? 0.85 : 1 });
      why(cell, (o.why || ''), it.day + '  ·  ' + k.label + '  ·  ' +
          (on ? 'HAS ROWS' : 'no rows on this day'));
      if (o.onpick) { cell.style.cursor = 'pointer';
        (function (d) { cell.onclick = function () { o.onpick(d); }; })(it.day); }
      svg.append(cell);
    });
  });
  /* the day in view wears a ring across every lane, so "you are here" needs no colour */
  items.forEach(function (it, i) {
    if (!it.here) return;
    var x = LAB + i * colW;
    svg.append(svgEl('rect', { x: x - 0.4, y: -0.5, width: Math.max(2.5, colW), rx: 3,
                               height: kinds.length * (cellH + gap) + 1,
                               fill: 'none', stroke: PAL.ink, 'stroke-width': 1.2 }));
  });
  /* first and last day named, so the strip says WHEN without a label per column */
  if (items.length) {
    svg.append(svgText({ x: LAB, y: H - 4, fill: PAL.dim, style: 'font:10px sans-serif' },
                       items[0].day));
    svg.append(svgText({ x: W - 4, y: H - 4, fill: PAL.dim, 'text-anchor': 'end',
                        style: 'font:10px sans-serif' }, items[items.length - 1].day));
  }
  host.append(svg);
  return svg;
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   spanLanes -- THE POSITIONS BAND. One labelled lane per key, each position an
   entry->exit SPAN on the day's shared clock.
   

   WHY THIS IS NOT AN EXISTING FUNCTION: zones() washes a whole band; trades() marks points
   against a PRICE scale; bars() is one series on one baseline. None of them draws a
   lane-per-key grid of time spans, which is the whole shape of this view.

   THE LAWS IT CARRIES SO NO FACE HAS TO REMEMBER THEM:
   · A SPAN NEVER LEAVES ITS LANE. Every span is clipped to its own lane's y-range by
     construction -- a lane is where a coin's story is, and a span in the wrong lane is a
     lie about which coin traded.
   · BLUE MADE / ORANGE LOST, with the side GLYPH inside the span, so the band reads in
     greyscale (F3880) -- colour only agrees with the glyph.
   · A BLOCKED span is OUTLINED AND DASHED and carries the ⊘ glyph: the conductor's ring
     law, the same one trades() uses, so one page never has two ways of saying "blocked".
   · A GHOSTED span (a position the selection did not take) is DRAWN FAINT, NEVER HIDDEN --
     a model that hides what it passed on cannot be judged.
   · It draws into a frame(), so it inherits the clock, the window, the zoom and the
     crosshair with no extra work.

   `lanes` [{label, sub, value, spans:[{x0,x1,up,net,blocked,ghost,label,why}]}]
   `o` {y0, laneH, labelW, onpick, fmt}  ->  {lanes, spans, blocked, ghosted}
   ══════════════════════════════════════════════════════════════════════════════════════ */
function spanLanes(ch, lanes, o) {
  o = o || {};
  var laneH = o.laneH == null ? 22 : o.laneH;
  var labelW = o.labelW == null ? 148 : o.labelW;
  var y = o.y0 == null ? 30 : o.y0;
  var nS = 0, nB = 0, nG = 0;
  (lanes || []).forEach(function (L, li) {
    var top = y + li * laneH, mid = top + laneH / 2;
    /* the lane's own rule, so the eye can follow one coin across the day */
    ch.back(svgEl('line', { x1: ch.L, y1: top, x2: ch.W - ch.R, y2: top,
                            stroke: PAL.line, 'stroke-width': .6, opacity: .55 }), 'lanerule');
    /* the label column: name, count, and the lane's own money */
    var lab = svgText({ x: 2, y: mid + 3.5, fill: PAL.dim,
                        style: 'font:11px ui-monospace,monospace' }, String(L.label));
    ch.add(lab, 'lanelabel');
    if (L.sub != null) {
      ch.add(svgText({ x: 2 + labelW * 0.42, y: mid + 3.5, fill: PAL.faint,
                       style: 'font:10.5px ui-monospace,monospace' }, String(L.sub)), 'lanesub');
    }
    if (L.value != null && L.value !== '') {
      /* a lane value that is not a number is a WORD, and a word is never money-coloured --
         colouring an absence blue or orange would claim it made or lost something. */
      var isNum = typeof L.valueNum === 'number' && isFinite(L.valueNum) &&
                  String(L.value).search(/[0-9]/) >= 0;
      var vn = svgText({ x: ch.L - 6, y: mid + 3.5, 'text-anchor': 'end',
                         fill: isNum ? moneyColour(L.valueNum) : PAL.dim,
                         style: 'font:11px ui-monospace,monospace' },
                       String(L.value));
      if (L.valueWhy) why(vn, L.valueWhy);
      ch.add(vn, 'lanevalue');
    }
    (L.spans || []).forEach(function (sp) {
      var a = ch.X(sp.x0), b = ch.X(sp.x1 == null ? sp.x0 : sp.x1);
      if (b < ch.L - 2 || a > ch.W - ch.R + 2) return;
      var x = Math.max(ch.L, Math.min(a, b)), w = Math.max(2, Math.abs(b - a));
      if (x + w > ch.W - ch.R) w = Math.max(2, (ch.W - ch.R) - x);
      var net = (typeof sp.net === 'number' && isFinite(sp.net)) ? sp.net : null;
      var made = (net == null ? 0 : net) >= 0;
      var col = sp.blocked ? PAL.mark : (made ? PAL.money : PAL.bleed);
      /* ── WHICH CONDUCTOR BLOCKED IT, IN THE MARK ITSELF (owner, 20260823). ──
         `blockedBy` is 'v12' | 'v13' | 'both'. v1.2 keeps the dashed outline it has always
         had; a block only v1.3 makes wears the MIRRORED HATCH, so the two lean opposite
         ways and are told apart without colour (F3880). A span both blocked wears both
         marks -- it is not a third category and must not be drawn as one. */
      var by = sp.blockedBy || (sp.blocked ? 'v12' : null);
      var v13only = by === 'v13';
      var g = svgEl('g');
      /* ── A GHOST IS A DIFFERENT SHAPE, NOT A DIMMER COLOUR. ──
          It was drawn at opacity .22 and nothing else -- a BRIGHTNESS
         difference, which is the one channel F3880 says may never carry a meaning alone.
         A TAKEN position is a SOLID BAR filling its lane. A GHOST is a THIN HOLLOW RAIL on
         the lane's midline wearing ○: half the height, no fill, and NO MONEY COLOUR --
         colouring it blue claimed this selection made money it never took. The two are
         told apart at a glance, in greyscale, and the ghost is still drawn, never hidden. */
      var GH = !!sp.ghost;
      var r = svgEl('rect', {
        x: x, y: GH ? mid - 2.5 : top + 4, width: w, height: GH ? 5 : laneH - 9,
        rx: GH ? 1 : 3,
        fill: GH ? 'none'
                 : (sp.blocked ? (v13only || by === 'both' ? ch.hatch13 : 'none') : col),
        stroke: GH ? PAL.ghost : (sp.blocked ? col : 'none'),
        'stroke-width': GH ? 1 : (sp.blocked ? 1.4 : 0),
        'stroke-dasharray': (!GH && sp.blocked && by !== 'v13') ? '3 2' : null,
        opacity: GH ? 0.75 : (sp.blocked ? 0.95 : 0.85) });
      g.append(r);
      /* the glyph rides INSIDE the span, so direction survives greyscale. The ghost's rides
         ABOVE its rail -- the rail is 5px and text inside it would sit on the line. */
      if (GH) {
        if (w >= 10) {
          g.append(svgText({ x: x + 1, y: mid - 4, fill: PAL.ghost,
                             style: 'font:8px ui-monospace,monospace' },
                           '○' + (sp.up ? GLYPH.up : GLYPH.down)));
        }
      } else if (w >= 14) {
        g.append(svgText({ x: x + 3, y: top + laneH - 7,
                           fill: sp.blocked ? col : PAL.page,
                           style: 'font:9px ui-monospace,monospace;font-weight:700' },
                         (sp.blocked ? '⊘' : '') + (sp.up ? GLYPH.up : GLYPH.down)));
      }
      /* WHERE THE CROWNED RULE PUT IT OUT. The span already ENDS at the book's exit_minute;
         this names the reason at that end, so a TIME exit and a LOSS_STOP are not one
         picture. A word, not a colour. */
      if (sp.endMark && w >= 10) {
        g.append(svgText({ x: x + w - 2, y: top + 8.5, 'text-anchor': 'end', fill: PAL.faint,
                           style: 'font:8.5px ui-monospace,monospace' }, sp.endMark));
      }
      /* ── UIM72 · WHICH TAKE LAWS CLAIMED THIS POSITION. ──────────────────────────────
         Drawn only when the face asks (TAKE LAW = all), where a span is lit because ANY law
         took it and the reader has to be able to see WHICH. Three slots, one initial per law
         that took it and a middle dot where it did not: `OKP`, `O K ·`, `· · P`.
         A WORD, NEVER A COLOUR OR A BRIGHTNESS -- the owner is colour-blind (F3880), three
         populations cannot be three hues, and the same reasoning already put `endMark` and
         the `⊘` glyph on these spans. It rides at the span's START so it cannot collide with
         `endMark` at the other end. */
      /* ── §V1.25 · THE ACT MARK. ──────────────────────────────────────────────────
         A stall act belongs to a POSITION, not to a minute this page is allowed to know:
         the store keeps minutes ELAPSED FROM ENTRY and placing one on the day clock would
         be entry + m, the addition the carve-out bans and that this lane has refused twice
         before. So the mark rides the span itself -- which the trades store already placed
         -- as a count and a glyph, and the elapsed minute goes on the hover. A WORD, never
         a colour (F3880). */
      if (sp.nActs && w >= 8) {
        g.append(svgText({ x: x + w / 2, y: top + laneH - 6, 'text-anchor': 'middle',
                           fill: PAL.mark,
                           style: 'font:9px ui-monospace,monospace;font-weight:700' },
                         '\u2691' + (sp.nActs > 1 ? String(sp.nActs) : '')));
      }
      if (sp.lawMark && w >= 26) {
        g.append(svgText({ x: x + 3, y: top + 8.5, fill: PAL.faint,
                           style: 'font:8.5px ui-monospace,monospace;letter-spacing:.5px' },
                         sp.lawMark));
      }
      why(g, sp.why, (sp.label || '') +
          (by === 'v13' ? '\n▨ conductor v1.3 blocked this and v1.2 did NOT' :
           by === 'both' ? '\n⊘▨ BOTH conductors blocked this' :
           sp.blocked ? '\n⊘ the conductor would have BLOCKED this position' : '') +
          (sp.ghost ? '\nghosted: this selection did not take it — drawn, never hidden' : ''));
      if (o.onpick && !sp.ghost) {
        g.style.cursor = 'pointer';
        (function (q) { g.onclick = function () { o.onpick(q); }; })(sp);
      }
      ch.clip(g, 'span');
      nS++; if (sp.blocked) nB++; if (sp.ghost) nG++;
    });
  });
  return { lanes: (lanes || []).length, spans: nS, blocked: nB, ghosted: nG,
           height: (lanes || []).length * laneH };
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   pairedBars -- TWO SERIES PER SLOT ON ONE BASELINE: solid and outline.
   The mock's money-by-hour: "solid = as booked · outline = under conductor". bars() draws
   ONE series, so this is a missing capability and not a restyle. The pair shares one
   baseline and one scale or the comparison is a lie; outline-vs-solid carries the
   difference as a SHAPE, so it survives greyscale (F3880).
   `items` [{x0,x1,a,b,label,why}] · `o` {base, cap, why}
   ══════════════════════════════════════════════════════════════════════════════════════ */
function pairedBars(bd, items, o) {
  o = o || {};
  var ch = bd.ch, base = o.base == null ? (bd.y0 + bd.y1) / 2 : o.base;
  var cap = o.cap == null ? (bd.y1 - bd.y0) / 2 : o.cap;
  var vals = [];
  (items || []).forEach(function (it) {
    if (typeof it.a === 'number' && isFinite(it.a)) vals.push(Math.abs(it.a));
    if (typeof it.b === 'number' && isFinite(it.b)) vals.push(Math.abs(it.b));
  });
  var mx = vals.length ? Math.max.apply(null, vals) : 1;
  if (!(mx > 0)) mx = 1;
  var n = 0;
  (items || []).forEach(function (it) {
    var x0 = ch.OX(it.x0), x1 = ch.OX(it.x1), w = Math.max(2, x1 - x0);
    var half = Math.max(1.5, (w - 3) / 2);
    function draw(v, outline, dx) {
      /* A NON-NUMBER IS AN ABSENCE, NOT A ZERO-HEIGHT BAR. An hour with no money comes back
         from the read path as an absence CARD, and Math.abs(card) is NaN -- which the
         browser rejects with "<rect> attribute height: Expected length, NaN" seventeen
         times per render. A bar with nothing to draw draws nothing; the hour is simply
         empty, and empty is not zero. */
      if (v == null || typeof v !== 'number' || !isFinite(v)) return;
      var h = Math.min(cap, Math.abs(v) / mx * cap);
      var col = moneyColour(v);
      var node = svgEl('rect', {
        x: x0 + 1 + dx, y: v >= 0 ? base - h : base, width: half,
        height: Math.max(1, h), rx: 1,
        fill: outline ? 'none' : col,
        stroke: outline ? col : 'none', 'stroke-width': outline ? 1 : 0,
        opacity: outline ? 1 : .85 });
      why(node, o.why, (it.label || '') + (outline ? '  · under conductor ' : '  · as booked ')
          + pp(v));
      ch.clip(node, outline ? 'barpair-outline' : 'barpair-solid');
      n++;
    }
    draw(it.a, false, 0);
    draw(it.b, true, half + 1);
  });
  /* same law as bars(): the band says what ruler it drew with, so the crosshair can read
     it without a second copy of this arithmetic living anywhere else. */
  bd.lo = -mx; bd.hi = mx;
  bd.toVal = (function (b, c, m) {
    return function (y) { return (b - y) / (c || 1) * m; };
  })(base, cap, mx);
  return { drawn: n, max: mx };
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   twinSteps -- TWO RUNNING TOTALS ON ONE BAND, LABELLED, NEVER BLENDED.
   Two step() calls would fit, but the PAIR carries a law that is easy to break by hand:
   ONE shared scale (or the eye compares two different rulers), TWO labels (or the reader
   cannot tell which line is which), and NEVER a third line adding them together (F978).
   Minting it once means the law travels with the shape.
   `a`/`b` {points, label, colour, dash, why} · `o` {pad}  ->  {a, b, lo, hi}
   ══════════════════════════════════════════════════════════════════════════════════════ */
/* ══════════════════════════════════════════════════════════════════════════════════════
   stepAt -- WHAT A STEP LINE READS AT A MINUTE.
   The value IN FORCE at m is the LAST stored point at or before m. That is a `last` fold
   (F7058 R6), not an interpolation: a running total does not drift between two takes, it
   holds flat until the next one, and a reader who hovers between takes must be told the
   number that is actually standing there.
   Before the first point the line HAS NOT STARTED. That is an absence, so this returns
   null and the caller prints a WORD -- never a zero, which would claim the seat was flat
   when in truth it had not traded yet (F6329).
   -> {m, v} the point in force, or null
   ══════════════════════════════════════════════════════════════════════════════════════ */
function stepAt(points, m) {
  var pts = points || [], bestX = null, bestV = null;
  for (var i = 0; i < pts.length; i++) {
    var x = pts[i].m == null ? pts[i].x : pts[i].m;
    if (typeof x !== 'number' || x > m) continue;
    if (bestX === null || x >= bestX) {
      bestX = x; bestV = pts[i].cum == null ? pts[i].y : pts[i].cum;
    }
  }
  if (bestX === null) return null;
  return { m: bestX, v: bestV };
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   endLabels -- THE NAME AT THE END OF A LINE, WHICH CANNOT COVER ANOTHER ONE.
   

   THE OLD PLACEMENT WAS A GUESS, AND THE GUESS HAD A CONDITION NOBODY CHECKED. Each label
   sat at its own line's end nudged by a fixed -4 or +11 px, which reads cleanly only while
   the two lines end far apart. On 20260806 · CARD-M2__m065_b060 they end 0.41 pp apart --
   5.7 px at that band's scale -- so two 10.5 px labels were handed 9 px of room and printed
   straight through each other.

   THIS PLACES THEM AS A SET, NOT ONE AT A TIME. Each label starts at its own line's end,
   the set is pushed apart to a readable row, and the whole stack is clamped inside the
   band -- a label outside its band is a label sitting on somebody else's picture.

   AND A LABEL THAT HAD TO MOVE SAYS SO. It grows a LEADER back to its line's true height,
   drawn in that line's OWN DASH, so a moved label still points at the thing it names and
   the tie is carried by SHAPE. Colour only agrees with it (F3880).
   `items` [{y, text, ink, dash, prefer:'up'|'down'}] -> the placed rows
   ══════════════════════════════════════════════════════════════════════════════════════ */
function endLabels(bd, items, o) {
  o = o || {};
  var ch = bd.ch, ROW = o.row || 13, FS = o.size || 10.5;
  var X = o.x == null ? (ch.W - ch.R - 9) : o.x;
  var list = (items || []).filter(function (it) {
    return it && it.text != null && typeof it.y === 'number' && isFinite(it.y); });
  if (!list.length) return [];
  list.forEach(function (it) {
    it.trueY = bd.Y(it.y);
    it.want = it.trueY + (it.prefer === 'up' ? -4 : 11);
    it.at = it.want;
  });
  list.sort(function (p, q) { return p.at - q.at; });
  for (var i = 1; i < list.length; i++) {
    if (list[i].at - list[i - 1].at < ROW) list[i].at = list[i - 1].at + ROW;
  }
  var over = list[list.length - 1].at - (bd.y1 - 2);
  if (over > 0) list.forEach(function (it) { it.at -= over; });
  var under = (bd.y0 + FS) - list[0].at;
  if (under > 0) list.forEach(function (it) { it.at += under; });
  /* THE GROUND THESE LABELS OCCUPY, so a panel drawn later can keep off it. A tooltip that
     lands on the permanent labels is the SAME complaint the placement above just answered,
     moved one layer up -- and a fix that re-creates the fault it fixes is not a fix. */
  var wide = 0;
  list.forEach(function (it) { wide = Math.max(wide, String(it.text).length * FS * 0.62); });
  var zone = { x0: X - wide - 4, x1: X + 10,
               y0: list[0].at - FS - 2, y1: list[list.length - 1].at + 4 };
  list.forEach(function (it) {
    it.moved = Math.abs(it.at - it.want) > 1;
    if (it.moved) {
      var ld = svgEl('path', {
        d: 'M' + (X + 2) + ',' + it.at.toFixed(1) + 'H' + (X + 6) +
           'V' + it.trueY.toFixed(1) + 'H' + (X + 9),
        fill: 'none', stroke: it.ink, 'stroke-width': 1, opacity: .9 });
      if (it.dash) ld.setAttribute('stroke-dasharray', it.dash);
      ch.add(ld, 'endleader');
    }
    /* A LABEL THAT DISAGREED WITH ITS OWN LINE SAYS SO, IN INK AND IN WORDS (owner
       ruling 20260906; F3880 -- the glyph carries it, the colour only repeats it). */
    var tx = svgText({ x: X, y: it.at, 'text-anchor': 'end',
                       fill: (it.disagree ? '#e0a63c' : it.ink),
                       style: 'font:' + FS + 'px ui-monospace,monospace' }, it.text);
    if (it.why) {
      var ti = svgEl('title'); ti.textContent = it.why; tx.appendChild(ti);
      tx.style.cursor = 'help';
    }
    ch.add(tx, 'twinlabel' + (it.disagree ? ' disagree' : ''));
  });
  return { rows: list, zone: zone };
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   stepFamily -- N RUNNING LINES ON ONE SCALE, NONE OF THEM BLENDED.
   

   TWO WAS NEVER THE NUMBER, IT WAS THE NUMBER WE HAPPENED TO HAVE. `twinSteps` hard-wired
   a pair, so when a third conductor arrived the page drew two lines and called one of them
   "under the conductor" -- a label that was unambiguous only while there was exactly one.
   This takes a LIST, and every line carries its own name, so a third reading cannot be
   silently dropped and no line can be nameless.

   THE LABEL PRINTS `endValue` WHEN THE CALLER HAS ONE **AND IT AGREES WITH THE LINE**.
   The line's own last cumulative and the file's row can differ in the last decimal
   (-12.255 rounds to -12.26; the file says -12.25), and this chart's title promises THE
   FILE'S ROW -- so the stored number wins inside that rounding allowance (0.011) and the
   LINE still draws the path it summed. OUTSIDE it, `endValue` is a DIFFERENT QUANTITY, not
   a rounding: the drawn end is printed instead and the mark wears DISAGREE. Owner ruling
   20260906 -- one function draws these lines so that a label and its line can never again
   come from two folds.
   `series` [{points, label, colour, dash, width, up, why, endValue}] -> {lines, labels, zone}
   ══════════════════════════════════════════════════════════════════════════════════════ */
function stepFamily(bd, series, o) {
  o = o || {};
  var list = (series || []).filter(function (s) { return s && (s.points || []).length; });
  var all = [];
  list.forEach(function (s) {
    (s.points || []).forEach(function (pt) { all.push(pt.cum == null ? pt.y : pt.cum); });
  });
  var ex = extent(all.concat([0]));
  scale(bd, Math.min(0, ex[0]), Math.max(0, ex[1]), o.pad == null ? 0.08 : o.pad);
  zeroRule(bd, 0);
  var out = [], marks = [];
  list.forEach(function (s, i) {
    var pts = s.points.map(function (pt) {
      return { x: pt.m == null ? pt.x : pt.m, y: pt.cum == null ? pt.y : pt.cum }; });
    var res = step(bd, pts, { colour: s.colour || PAL.tape, dash: s.dash || null,
                              width: s.width || 1.7,
                              why: (s.label || '') + '\n' + (s.why || '') });
    if (s.label) {
      /* ══ THE LABEL AT THE END OF A LINE IS THE END OF THAT LINE. ══════════════════
         

         HE IS RIGHT AND THIS IS THE PLACE. Every running line on this platform is drawn
         here, so this is the one function where a label can be checked against the line it
         is printed on -- and until now it was the one place where it could not. The mark
         was PLACED at `res.last` (the drawn end) and its TEXT was `endValue` (whatever the
         caller handed over), with nothing between them. A caller that picked its series
         and its end value as two separate expressions could pair a leg-level curve with a
         positions-once number and the picture would look perfectly well made.

         WHAT IT COST, MEASURED 20260906 (the owner found it by eye first): a curve ending
         -2.402 labelled +2.04 -- the wrong SIGN -- and beside it one ending +1.566
         labelled +3.39. Two folds over two populations with one arrow between them.

         SO `endValue` IS NOW AN ASSERTION, NOT A SUBSTITUTE. It still WINS when it agrees,
         because this chart's titles promise THE FILE'S ROW and the file's rounding is the
         number of record (-12.255 sums to -12.26; the file says -12.25). When it does NOT
         agree, the number that is printed is the one the line actually reaches, and the
         disagreement is SHOWN rather than resolved in the caller's favour -- an absence,
         and a defect, both wear words on this platform (G3). No face can opt out of this,
         and a face that stops passing `endValue` gets the drawn end, which is never wrong. */
      var _end = res.last, _txt, _why = s.why || '', _dis = false;
      if (s.endValue == null || res.last == null) {
        _txt = pp(s.endValue == null ? res.last : s.endValue);
      } else {
        var _d = Math.abs(Number(s.endValue) - Number(res.last));
        /* the rounding allowance, and NOTHING wider: the file's row and the summed path
           may differ in the last decimal and may not differ in quantity. */
        if (isFinite(_d) && _d <= 0.011) {
          _txt = pp(s.endValue);
        } else {
          _dis = true;
          _txt = pp(res.last) + '  \u25B3 DISAGREE';
          _why = 'THE LABEL AND THE LINE DID NOT AGREE, SO THE LINE WINS.\n\n'
               + 'this line ends at ' + pp(res.last) + ' and the caller handed over '
               + pp(s.endValue) + ' as its end. The number shown is the one the drawn '
               + 'line actually reaches.\n\nTHAT GAP IS A DEFECT, not a rounding '
               + 'difference: the two are folds over different populations (a LEG-level '
               + 'curve carries the whole position once per strategy that closed it, a '
               + 'positions-once row carries it once). Report it against the face that '
               + 'composed this chart.\n\n' + (s.why || '');
        }
      }
      marks.push({ y: res.last, text: s.label + ' ' + _txt,
                   ink: s.colour || PAL.tape, dash: s.dash || null,
                   disagree: _dis, why: _why,
                   prefer: s.up ? 'up' : 'down' });
      if (_dis) { out.disagreed = (out.disagreed || 0) + 1; }
    }
    out.push(res);
  });
  var placed = endLabels(bd, marks, o.labels || {});
  return { lines: out, labels: placed.rows, zone: placed.zone, lo: bd.lo, hi: bd.hi };
}

/* twinSteps -- THE PAIR, kept because a dozen callers say it and the pair is still the
   common case. It is stepFamily with two, and nothing more: one implementation, so a fix
   to line placement cannot land on one shape and miss the other. */
function twinSteps(bd, a, b, o) {
  o = o || {};
  var f = stepFamily(bd, [a, b], o);
  var idx = 0, out = {};
  out.a = a && (a.points || []).length ? f.lines[idx++] : null;
  out.b = b && (b.points || []).length ? f.lines[idx++] : null;
  out.labels = f.labels; out.labelZone = f.zone;
  out.lo = f.lo; out.hi = f.hi;
  return out;
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   bySelect -- THE BY DIAL: a mode, and the picker that mode needs.
   segmented() and dropdown() both exist; what does not exist is the PAIR, where choosing a
   mode changes which picker stands beside it and a mode with nothing to pick says so
   instead of offering an empty list. Minted once so no face rebuilds it, and so "COIN |
   STRATEGY | MODEL" is spelled the same way everywhere.
   `o` {mode, modes:[{value,label,items,none}], value, onmode, onkey}
   ══════════════════════════════════════════════════════════════════════════════════════ */
/* ══════════════════════════════════════════════════════════════════════════════════════
   chartDials -- THE DIALS THAT DECIDE WHAT A CHART DRAWS, IN ONE CONTROL.
   

   THE THREE DIALS ARE ONE THING, NOT THREE. Take law chooses WHICH TRADES; the conductor
   chooses WHICH GATE those trades are read through; the exit model chooses WHICH BOOK
   closed them. A reader turning any of them is asking the same kind of question, and two
   faces spelling that question differently is how "conductor on" on one page comes to mean
   something subtly different from "conductor on" on the other.

   SO THE WORDS LIVE HERE, ONCE. Every hover below is the sentence BOTH pages say. A face
   supplies only what it HAS -- omit a dial and it is not drawn, rather than drawn empty.

   AND THESE DRIVE THE PICTURE, NOT THE PAGE. The owner's ruling of 20260823 is that a
   summary table shows every combination unconditionally and the dials move the CHART: so
   this control belongs beside the chart it steers, and `note` says so on the glass.
   `o` {law:{value,items,onpick}, cv:{value,onpick}, exit:{value,items,onpick}, note}
   ══════════════════════════════════════════════════════════════════════════════════════ */
/* ══ THE CENSUS STRIP — JOB 8. "PRINT IT, DO NOT MAKE HIM TRUST IT." ═══════════════════
   The owner's reason for every order in this build is that he must be able to SEE that
   the models are all there. A page rendering 25 of 29 looks exactly like a page rendering
   29 of 29 unless it says which — so it says which, and it NAMES the ones it is not
   drawing with the producer's own word for why.
   ONE renderer, in the shared file, used by BOTH pages: two hand-written strips are two
   strips that disagree the first time one of them is edited. */
/* ══ WHICH RUN BUILT THIS DAY — §V1.18 ═══════════════════════════════════════════════════
   The LINE control picks a HOME (standing / pit). It says NOTHING about which RUN last
   wrote that home, and a new walk re-walks the same homes under the same seat names. So a
   picker can offer one run's days beside another's and look identical either way — which is
   exactly what 
   Nothing here is derived. The run's id and span are DECLARED values; the day's seal is the
   day's own; and the join between them is LABELLED a join, because no file yet says which
   run sealed a given day (V1.18 §3, owed from the producer). */
function runStrip(host, run, span) {
  if (!run && !span) return null;
  var box = el('div', 'ctx census');
  box.append(el('span', 'flab', 'RUN · '));
  var rec = (run && run.run) || null;
  var id = rec && rec.runid ? unwrap(rec.runid) : null;
  if (run && run.scope === 'IN_RUN') {
    var t = el('span', 'tag ok', id ? id : 'SEALED');
    t.title = 'THIS DAY WAS SEALED BY THIS RUN.\n\nsealed at '
            + (run.sealed_at ? unwrap(run.sealed_at) : '?')
            + (run.gate ? ('\ngate ' + unwrap(run.gate)) : '')
            + (run.seal ? ' · seal ' + unwrap(run.seal) : '')
            + (rec && rec.join_law ? ('\n\n' + rec.join_law) : '')
            + '\n\nread from ' + (run.read_from || '');
    t.style.cursor = 'help';
    box.append(t);
    if (run.sealed_at) {
      box.append(el('span', 'tag muted', 'sealed ' + String(unwrap(run.sealed_at)).replace('T',' ')));
    }
  } else if (run && run.card) {
    box.append(wordChip(run.card));
  }
  if (span && !span.card) {
    var mixed = !!span.mixed;
    var sp = el('span', 'tag' + (mixed ? ' warn' : ' ok'), span.says || '');
    sp.title = (span.law || '')
             + (span.says_before ? ('\n\n' + span.says_before) : '')
             + (span.first ? ('\n\nthis run\'s days here: ' + span.first + ' … ' + span.last) : '')
             + '\n\nread from ' + (span.read_from || '');
    sp.style.cursor = 'help';
    box.append(sp);
    if (mixed && span.says_before) {
      var b = el('span', 'tag warn', span.says_before);
      b.title = 'These days still carry the bytes the PREVIOUS run left in these homes. '
              + 'They are not part of the run above and they are not a hole — they are '
              + 'where this run has not reached.';
      b.style.cursor = 'help';
      box.append(b);
    }
  }
  if (host) host.append(box);
  return box;
}

function censusStrip(host, cen, xcen) {
  if (!cen && !xcen) return null;
  var box = el('div', 'ctx census');
  if (cen) {
    if (cen.card) { box.append(wordChip(cen.card)); }
    else {
      var full = (cen.n_missing === 0);
      var tag = el('span', 'tag' + (full ? ' ok' : ' warn'), cen.says);
      /* THESE ARE HTML SPANS, NOT SVG NODES, so the hover is `.title` -- `why()` appends an
         SVG <title> child, which renders nothing at all on an HTML element. A provenance
         line nobody can read is the same as no provenance line. */
      tag.title = 'ENTRY MODELS ON THE GLASS\n\n' + (cen.law || '')
                + '\n\nread from ' + (cen.read_from || '');
      tag.style.cursor = 'help';
      box.append(tag);
      (cen.missing || []).forEach(function (m) {
        var c = el('span', 'tag ' + (m.kind === 'DEFECT' ? 'bad' : 'muted'),
                   m.seat + ' · ' + m.word);
        c.title = m.kind + '\n\n' + m.why;
        c.style.cursor = 'help';
        box.append(c);
      });
    }
  }
  if (xcen) {
    if (xcen.card) { box.append(wordChip(xcen.card)); }
    else {
      var xt = el('span', 'tag' + (xcen.complete ? ' ok' : ' warn'), xcen.says);
      xt.title = 'EVERY TRADE, EVERY EXIT MODEL\n\n' + (xcen.says_full || '')
               + '\n\n' + (xcen.law || '') + '\n\nread from ' + (xcen.read_from || '');
      xt.style.cursor = 'help';
      box.append(xt);
    }
  }
  if (host) host.append(box);
  return box;
}

function chartDials(host, o) {
  o = o || {};
  var bar = el('div', 'dials');
  if (o.law) {
    /* THE FALLBACK SENTENCES, used when a caller has nothing better. UIM72: a caller that
       DOES know more -- the day's own per-seat counts, the store's own words for each
       column -- passes `says`, and those win. A generic sentence about "the k best-scoring
       candidates" is true of the law and says nothing about the seat in front of you, and
       on a rule seat it is worse than nothing because that seat has no k at all. */
    var LAWSAY = {
      OWN: 'the seat’s own take decision',
      TOPK: 'the top-k law: the k best-scoring candidates of the day',
      P060: 'the threshold law: every candidate scoring above 0.60'
    };
    var SAYS = o.law.says || {};
    segmented(bar, (o.law.items || ['OWN', 'TOPK', 'P060']).map(function (L) {
      return { label: L, on: o.law.value === L,
               why: (SAYS[L] || LAWSAY[L] || L) + '\n\nTHE LAW CHOOSES DIFFERENT TRADES, '
                  + 'not a different arithmetic. Two laws over one day are two POPULATIONS, '
                  + 'and that is why they are never added.',
               onclick: (function (v) {
                 return function () { if (o.law.onpick) o.law.onpick(v); }; })(L) };
    }), { label: o.law.label || 'take law' });
    /* ── AND WHEN TWO LAWS PICKED THE SAME TRADES, THE DIAL SAYS SO. ──
       Measured across every FLEET day on disk, `take` and `take_rate` select the identical
       set on all 112 fitted seat-days: OWN and TOPK are the same population. A control that
       provably changes nothing, with nothing on the glass saying why, reads as broken -- so
       the face hands in the finding FROM THE DAY'S OWN ROWS and it is printed beside the
       segments rather than remembered from a measurement taken once. */
    if (o.law.note) {
      var ln = el('span', 'tag', 'same set');
      ln.title = o.law.note;
      ln.style.cursor = 'help';
      bar.append(ln);
    }
  }
  if (o.cv) {
    var CW = 'the conductor is a gate that sits AFTER the model: it can stop a position the '
           + 'model wanted. What it stopped is a separate sum and is shown either way — it '
           + 'is never the total with the passed part taken off (subtraction is not a fold).';
    segmented(bar, [
      { label: 'off', on: o.cv.value === 'off',
        why: CW + '\n\nOFF = the RAW row: what the seat itself did.',
        onclick: function () { if (o.cv.onpick) o.cv.onpick('off'); } },
      { label: 'v1.2', on: o.cv.value === 'v12',
        why: CW + '\n\nv1.2 = the COND row (canon_v12b), the baseline conductor.',
        onclick: function () { if (o.cv.onpick) o.cv.onpick('v12'); } },
      { label: 'v1.3', on: o.cv.value === 'v13',
        why: CW + '\n\nv1.3 = the COND13 row, candidate seat GATE-50/3.',
        onclick: function () { if (o.cv.onpick) o.cv.onpick('v13'); } },
      { label: 'both', on: o.cv.value === 'both',
        why: 'BOTH conductors drawn at once, each as its own line and its own count. They '
           + 'are two readings of the same days — never summed, and no mark on the chart '
           + 'spans them.',
        onclick: function () { if (o.cv.onpick) o.cv.onpick('both'); } }
    ], { label: o.cv.label || 'conductor' });
  }

  if (o.exit) {
    dropdown(bar, {
      label: o.exit.label || 'exit model',
      value: o.exit.value || '',
      items: [{ value: '', label: 'booked (settlement)' }].concat(
        (o.exit.items || []).map(function (x) {
          return (x && typeof x === 'object') ? x : { value: x, label: x }; })),
      why: 'booked = the settlement outcome. Any other seat reads the pair through the '
         + 'JOINT ledger at the grain (entry seat × exit seat × gate × era), and on the Day '
         + 'page redraws every span to END where that seat’s crowned rule closed it.',
      onchange: function (v) { if (o.exit.onpick) o.exit.onpick(v || null); }
    });
  }
  /* ── THE COINS DIAL. The count is on
     the dial itself, so the choice is never between two unlabelled words. */
  if (o.coins) {
    var CN = o.coins.all == null ? '' : String(o.coins.all);
    segmented(bar, [
      { label: 'top ' + (o.coins.shown == null ? '9' : o.coins.shown),
        on: o.coins.value !== 'all',
        why: 'the lanes that fit, and never a lane this selection took money on: coins it '
           + 'TOOK come first by their own money, coins it only SAW and passed on come '
           + 'after. What is cut is named on the chart.',
        onclick: function () { if (o.coins.onpick) o.coins.onpick('top'); } },
      { label: 'all' + (CN ? (' ' + CN) : ''), on: o.coins.value === 'all',
        why: 'every coin this day put on the tape, including the ones this selection took '
           + 'nothing on. Their lanes are all ghost -- thin hollow rails -- because a '
           + 'selection that hides what it passed on cannot be judged.',
        onclick: function () { if (o.coins.onpick) o.coins.onpick('all'); } }
    ], { label: o.coins.label || 'coins' });
  }
  if (o.note !== false) {
    var n = el('div', 'dials-n', o.note ||
      'these dials draw the CHART — the table above shows every combination either way');
    bar.append(n);
  }
  if (host) host.append(bar);
  return bar;
}

function bySelect(host, o) {
  o = o || {};
  var modes = o.modes || [];
  host.append(el('span', 'flab', o.label || 'BY'));
  segmented(host, modes.map(function (m) {
    return { label: m.label, on: m.value === o.mode,
             why: m.why || ('show the day by ' + m.label.toLowerCase()),
             onclick: function () { if (o.onmode) o.onmode(m.value); } };
  }), {});
  var cur = null;
  modes.forEach(function (m) { if (m.value === o.mode) cur = m; });
  if (cur && cur.items) {
    /* THE SEGMENT'S NAME AND THE PICKER'S NAME ARE NOT ALWAYS THE SAME WORD. The dial says
       MODEL because that is the mode; the picker beside it may need to say ENTRY MODEL,
       because a second picker (the exit policy) stands next to it. `pickerLabel` keeps the
       dial's own spelling stable while the picker says what it picks. */
    var plab = cur.pickerLabel || cur.label;
    if (!cur.items.length) {
      var t = el('span', 'tag', plab + ' · ' + (cur.none || 'ABSENT'));
      t.title = cur.noneWhy || 'nothing of this kind exists on this day';
      t.style.cursor = 'help';
      host.append(t);
    } else {
      dropdown(host, {
        label: plab, value: o.value || '',
        /* AN ITEM MAY BE A BARE ID OR A NAMED ONE. A list of machine ids is a list nobody
           can read; a list of friendly words with no id is a list nobody can trade back to
           the other seats. So an item may carry {value,label,why} and the caller decides —
           the kit never invents the words. */
        items: [{ value: '', label: 'pick one' }].concat(
          cur.items.map(function (k) {
            return (k && typeof k === 'object')
              ? { value: k.value, label: k.label, disabled: k.disabled }
              : { value: k, label: k };
          })),
        why: cur.why || '',
        onchange: function (v) { if (o.onkey) o.onkey(v); }
      });
    }
  }
  return o.mode;
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   THE NEWS AND CALENDAR TABLES. Owner directive 20260822: the calendar/news tab and the
   day page BOTH show the day's events and the day's news, in the SAME SHAPES.

   "Same shapes" is a law, not a coincidence, so there is ONE table function and all four
   tables come from it. Before this, the calendar face built its own <td>s by hand -- which
   was fine while there was one table, and becomes a fork the moment there are four. A
   column added to the news on one face and forgotten on the other is exactly the drift
   F7502 exists to stop.
   ══════════════════════════════════════════════════════════════════════════════════════ */

/* ── ONE TIME CELL, AND IT IS THE WHOLE LAW ON THE GLASS. ──
   The store's own confidence word decides what a reader is allowed to see, and the read
   path has already applied it: a row arrives with a MINUTE, a WINDOW, or a WORD, never
   with a choice for the face to make. This renders those three and refuses to invent a
   fourth. The three are visibly different WITHOUT COLOUR (F3880) -- a minute is digits, a
   window carries an en-dash between two of them, a word is a chip in the gate colour --
   because the owner reads shape, not hue.

   Why this is not decoration: 85.7% of the news store is a QUARTER-HOUR bucket and 11.7%
   has no minute at all. Printing a bucket's lower edge as an instant would fabricate
   precision on sixteen thousand rows, and printing a date-only row at the midnight its own
   file stamps would fabricate a time on two thousand more. */
function timeCell(td, w) {
  var v = unwrap(w);
  if (isWord(w) || v == null || v === '') {
    var c = wordChip(isWord(w) ? w : { word: 'HAVE',
      why: 'no time is shown because nothing in the store declares one', read_from: '' });
    /* THE WORD THE READ PATH CHOSE IS WHAT THE READER SEES. `HAVE` is the F6329 CLASS of
       the absence -- correct for a check, meaningless in a table. `show` carries the human
       word ("day only" / "no time") and the class stays on the card for the checks.
       This shipped once printing HAVE in every date-only row and a browser caught it. */
    if (w && w.show) c.textContent = w.show;
    td.append(c); td.className = 'tc-word';
    return td;
  }
  var s = String(v);
  var isWin = s.indexOf('–') > 0;         /* an en-dash, put there by the read path */
  var n = el('span', isWin ? 'tc-win' : 'tc-exact');
  n.textContent = s;
  n.title = (w.fold ? w.fold + ' — ' : '') + 'from ' + (w.read_from || 'the store');
  n.style.cursor = 'help';
  td.append(n);
  if (isWin) {
    /* THE GLYPH CARRIES THE FACT: a bucket wears a bracket, so a window can never be
       skim-read as a published instant even in a screenshot with no colour at all. */
    var g = el('span', null, ' ⧼'); g.style.color = PAL.faint; g.style.fontSize = '10px';
    g.title = 'a bucket the source published in, not an instant';
    td.append(g);
  }
  return td;
}

/* ── HOW MANY CARRIED ONE STORY. ──
   Rows sharing a cluster_id are ONE story. The count of copies and the count of DISTINCT
   OUTLETS are different numbers and the difference matters: on 20260820 one story carries
   x109 from a SINGLE outlet's feed, and another carries x61 from 61 different newsrooms.
   Printing "x109" beside a list of outlets would let the first read as the second. So both
   numbers are here, and when they disagree the cell says which is which. */
function carriers(td, nw, outw, listw) {
  var n = unwrap(nw), no = unwrap(outw), list = unwrap(listw) || [];
  if (n == null) { td.append(wordChip(nw)); return td; }
  if (n <= 1) {
    var one = el('span', null, list[0] || '—');
    one.style.color = PAL.dim; one.style.fontSize = '11.5px';
    td.append(one); return td;
  }
  var c = el('span', 'chip'); c.textContent = '×' + n;
  c.style.borderColor = PAL.dim; c.style.color = PAL.ink; c.style.cursor = 'help';
  c.title = (no === 1
    ? n + ' stored copies, ALL from one outlet (' + (list[0] || '?') + ') — one feed '
      + 'repeating, not ' + n + ' newsrooms'
    : n + ' stored copies across ' + no + ' distinct outlets: ' + list.join(', '))
    + '  —  ' + ((nw && nw.read_from) || '');
  td.append(c);
  var tail = el('span', null, ' ' + (no === 1
    ? (list[0] || '') + ' (one outlet)'
    : list.slice(0, 2).join(', ') + (no > 2 ? ' +' + (no - 2) + ' more' : '')));
  tail.style.color = PAL.dim; tail.style.fontSize = '11.5px';
  td.append(tail);
  return td;
}

/* ── ONE TABLE. ──
   o.cols   [{key, head, render(td,row), width, wrap}]  -- render defaults to cell()
   o.rows   the read path's rows, already sorted and folded THERE
   o.none   a word-card: when there are no rows this becomes a SENTENCE on the glass, not
            an empty grid the reader has to interpret (F7227/F7319 -- a stated absence is a
            fact, an empty space is an unanswered question)
   o.head   an optional line of chips above the table saying what was read and what was not
   It sorts nothing and folds nothing: the read path did both, so the glass cannot disagree
   with the store about what it holds. */

/* ── §V1.10 · THE UNFINGERPRINTED CHIP ────────────────────────────────────────────────
   A strategy-day net with no POPULATION beside it is not one number with a caveat: it is
   ONE OF THREE, and the reader cannot tell which. The contract's own measured example --
   SL3_2h on 20260823 -- is +9.764 fire-day (n=39), +11.520 resolution (n=39) and +11.490
   fired-and-resolved (n=38): a 1.76pp spread on ONE strategy-day, made of HYPE at -1.726
   crossing midnight and TAO at +0.03 fired the day before.

   So this chip is not a placeholder for missing decoration. It is the difference between a
   number a reader can act on and a number that is three numbers. It rides BESIDE the net,
   never instead of it: the number is real and stays on the glass -- what is missing is the
   population it belongs to.

   `fp` is the reader's own block (`u2_read.fingerprint`). FINGERPRINTED renders the four
   fields; anything else renders the word and the producer's missing list on hover. The chip
   CLEARS ITSELF the day the producer emits the fields, because the reader measures the
   surface's header rather than remembering an answer. ─────────────────────────────────── */
/* §V1.42 · `o.as === 'fact'` returns the FACT-LINE ITEM instead of the chip, so a header
   that compacts its status pills into a named line keeps ONE definition of what an
   unfingerprinted net is called. Building that item in the face instead would have put a
   second spelling of this rule on the glass, which is the drift this manual exists to
   stop. Same data, same words, same hover -- a different shape. */
function fingerprintChip(fp, o) {
  if (!fp) return null;
  if ((o || {}).as === 'fact') {
    if (fp.state === 'FINGERPRINTED') {
      return { name: 'population', value: (unwrap(fp.bucket) || 'stated'),
               why: 'this net carries its own population: '
                  + (unwrap(fp.fields) || []).join(' · ') };
    }
    var _miss = unwrap(fp.missing) || [];
    return { name: 'population', value: 'UNFINGERPRINTED', warn: true,
             why: ((fp.card && fp.card.why) || '')
                + (_miss.length ? ('\n\nmissing: ' + _miss.join(', ')) : '')
                + (fp.read_from ? ('\n\n' + fp.read_from) : '') };
  }
  if (fp.state === 'FINGERPRINTED') {
    var okc = el('span', 'chip');
    okc.textContent = 'population ' + (unwrap(fp.bucket) || 'stated');
    okc.title = 'this net carries its own population: ' +
                (unwrap(fp.fields) || []).join(' · ');
    okc.style.borderColor = PAL.dim; okc.style.color = PAL.dim;
    return okc;
  }
  var c = el('span', 'chip');
  c.textContent = 'UNFINGERPRINTED';
  var miss = unwrap(fp.missing) || [];
  c.title = ((fp.card && fp.card.why) || '') +
            (miss.length ? ('\n\nmissing: ' + miss.join(', ')) : '') +
            (fp.read_from ? ('\n\n' + fp.read_from) : '');
  /* THE MARK COLOUR, NOT THE BLEED COLOUR (F3880). This is a MISSING LABEL, not lost
     money, and the two must never be told apart by hue alone anyway -- the word carries it. */
  c.style.borderColor = PAL.mark; c.style.color = PAL.mark;
  c.style.cursor = 'help';
  return c;
}

function dataTable(host, o) {
  o = o || {};
  var box = el('div', 'dtab');
  if (o.title) {
    var h = el('div', 'dtab-h', o.title); box.append(h);
  }
  if (o.head && o.head.length) {
    var hd = el('div', 'dtab-note');
    o.head.forEach(function (c) { hd.append(c); });
    box.append(hd);
  }
  /* ══ THE TABLE REPAINTS ITSELF. IT NEVER ASKS THE PAGE TO RE-RENDER. ══
     

     He is right, and it is the whole bug. `onfilter` handed the choice back to the face,
     the face called render(), and render() rebuilt the ENTIRE page — chart, cards, the
     table, and the very <select> the pointer was still inside. That is the reload he kept
     seeing, and it is why the choice never survived: the control was destroyed by the act
     of using it. Two rounds of chasing event ordering and browser quirks were both wrong;
     the control was fine, the redraw was the defect.

     So sorting and filtering are now the TABLE'S OWN view state, and they repaint only
     this box. The read path is untouched — no fetch, no payload, nothing above it moves.
     `onsort`/`onfilter` remain as NOTIFICATIONS for a caller that wants to remember the
     choice; they are never the redraw mechanism, and a caller that re-renders on them
     would put the reload straight back. */
  var view = { sortKey: o.sortKey || null, sortDir: o.sortDir || 1,
               filters: o.filters || {} };
  var pane = el('div'); box.append(pane);
  function paint() {
    pane.textContent = '';
    var rows = o.rows || [];
    /* ══ PER-COLUMN FILTERS (amendment, 20260824). ══
       

       A column marked `filter: true` gets a picker in its head, and the choices are the
       DISTINCT VALUES THE ROWS THEMSELVES CARRY — never a list written down here. A face that
       types its own options is a face that goes stale the day the store gains a word, and a
       picker offering something the data does not contain is a control that does nothing.

       FILTERING IS SELECTION, NEVER ARITHMETIC: it hides rows, it never folds the ones left.
       The footer counts what is shown against what exists, so a filtered table can never be
       mistaken for the whole (F7058 R6 — nothing here is recomputed from a subset). */
    var filters = view.filters;
    var allRows = rows;
    (o.cols || []).forEach(function (c) {
      if (!c.filter || !c.sort) return;
      var want = filters[c.sort];
      if (want == null || want === '') return;
      rows = rows.filter(function (r) {
        return String(c.filterValue ? c.filterValue(r) : (c.value ? c.value(r) : '')) === want;
      });
    });
    /* ── AND THE ORDER ITSELF (amendment, 20260823). dataTable already drew the sort heads
       while each face wrote its own comparator -- half-canonical, which is the state a
       column drifts from. `col.value(row)` says what a column sorts ON; missing values sink
       to the bottom in BOTH directions, because a row with no number is not the smallest
       number, it is a row with no number. */
    /* ── A SUNK ROW SORTS BELOW EVERY OTHER, IN BOTH DIRECTIONS (§V1.32). ──
       The kit already sinks a row with NO NUMBER, "because a row with no number is not the
       smallest number, it is a row with no number". §V1.32 asks for the same shape for a
       row that HAS a number the reader must not rank on yet: policy-sim money wears
       TWO-TAPES<F8707> and "does not compete for the top until F8707 clears". So `o.sink`
       is a predicate, applied BEFORE the key and in both directions, and the caller draws
       the divider that names why. Nothing is hidden: a sunk row keeps its place in the
       table, its number, its filters and its chip -- it stops competing, which is a
       different thing from being dropped. */
    var sink = o.sink || null;
    if (view.sortKey || sink) {
      var sc = (o.cols || []).filter(function (c) { return c.sort === view.sortKey; })[0];
      var dir = view.sortDir || 1;
      rows = rows.slice().sort(function (a, b) {
        if (sink) {
          var sa = !!sink(a), sb = !!sink(b);
          if (sa !== sb) return sa ? 1 : -1;
        }
        if (!sc || !sc.value) return 0;
        var x = sc.value(a), y = sc.value(b);
        var xa = (x == null), ya = (y == null);
        if (xa || ya) return xa && ya ? 0 : (xa ? 1 : -1);
        return (x < y ? -1 : x > y ? 1 : 0) * dir;
      });
    }
    if (!rows.length) {
      /* an empty view still belongs to paint(): it must be replaceable the moment a filter
         is cleared, so it renders into the pane and returns from PAINT, not from dataTable */
      nothingHere(pane, o.none, { lead: o.noneLead });
      return;
    }
  /* A LONG TABLE SCROLLS INSIDE ITS OWN BOX -- it is never TRUNCATED. 805 stories on a
     weekday is a forty-thousand-pixel page otherwise. Every row stays in the DOM and the
     footer states the full count, so this is a viewport and not a silent cap. */
  var wrap = el('div', 'dtab-scroll');
  if (o.maxH !== 0) wrap.style.maxHeight = (o.maxH || 520) + 'px';
  var t = el('table', 'dtab-t'), thead = el('thead'), tr = el('tr');
  /* ── A WIDE TABLE IS A REAL SHAPE, AND `table-layout:fixed` CANNOT DRAW ONE (UIM59).
     `.dtab-t` is `width:100%; table-layout:fixed`, which is right for the five- and
     eight-column tables this kit was built for and SILENTLY DESTROYS a thirty-column one:
     each column gets ~3% of the box, `td` carries 10px of right padding alone, and
     `overflow:hidden;text-overflow:ellipsis` clips every cell to NOTHING. The metalabels
     table rendered 1,230 correct `<td>`s that a reader saw as empty stripes -- the DOM was
     perfect and the picture was blank, which is why it took PIXELS to find (G9).
     `o.minW` is opt-in and changes nothing for any caller that does not pass it: the table
     is allowed to be wider than its box, and `.dtab-scroll` (already `overflow:auto`)
     becomes the horizontal viewport it always could have been. */
  if (o.minW) {
    t.style.minWidth = (typeof o.minW === 'number' ? o.minW + 'px' : o.minW);
    /* AND THE SCROLLBAR IS ALWAYS THERE, NOT ONLY WHEN THE BROWSER FEELS LIKE IT (UIM60).
       `.dtab-scroll` is `overflow:auto`, so a table 200px wider than its box gets a bar
       that overlay-scrollbar platforms HIDE UNTIL YOU SCROLL -- and a table whose last
       columns are past the right edge with no bar in sight does not look cut, it looks
       FINISHED. The owner read a 9-column table as 7 columns for exactly this reason: the
       DOM was complete and the picture said the store had fewer fields than it has.
       An explicit `scroll` on the wide case makes the cut visible before it misleads. */
    wrap.style.overflowX = 'scroll';
  }
  /* ── SORTABLE HEADS (amendment, 20260823). Sorting REORDERS what the read path already
     gave; it never folds, filters or recomputes. The arrow says which way, so a reader is
     never looking at an order the page has not declared. */
  var sortKey = o.sortKey || null, sortDir = o.sortDir || 1;
  /* V2.22 (refactor R5): a row of GROUP HEADS above the heads, `o.groups` [{head, span}] (the Live table's metric groups); the
     spans must add up to the columns, else no group row is drawn (a group row that does not line up names the wrong columns). */
  if (o.groups && o.groups.length) {
    var gsum = o.groups.reduce(function (a, g) { return a + (g.span || 1); }, 0);
    if (gsum === (o.cols || []).length) {
      var gtr = el('tr', 'dtab-groups');
      o.groups.forEach(function (g) { var gth = el('th', 'g', g.head || ''); gth.colSpan = g.span || 1; gtr.append(gth); });
      thead.append(gtr);
    }
  }
  (o.cols || []).forEach(function (c, ci) {
    var th = el('th', null, c.head);
    if (c.width) th.style.width = c.width;
    /* sorting no longer needs the caller's permission: the table sorts itself */
    if (c.sort) {
      th.style.cursor = 'pointer';
      th.title = (c.title ? c.title + '\n' : '') + 'sort by ' + c.head.toLowerCase();   /* V2.23: a head may carry its meaning (c.title) */
      if (sortKey === c.sort) {
        th.append(el('span', null, sortDir > 0 ? ' \u25b4' : ' \u25be'));
        th.style.color = PAL.ink;
      }
      th.addEventListener('click', (function (k) {
        return function () {
          view.sortDir = (view.sortKey === k) ? -view.sortDir : 1;
          view.sortKey = k;
          paint();
          if (o.onsort) o.onsort(view.sortKey, view.sortDir);
        };
      })(c.sort));
    }
    tr.append(th);
  });
  thead.append(tr);
  /* ══ THE FILTERS GET THEIR OWN ROW, NOT A CONTROL INSIDE A SORTABLE HEAD. ══
     

     The picker sat INSIDE the <th>, which carries the sort click. Stopping propagation on
     the select's own click was enough in headless Chromium — it is not enough everywhere,
     because opening a native select is a mousedown and the head's click can still land on
     the mouseup that closes it. The head then re-renders, the select is destroyed
     mid-interaction, and the choice is lost every time.

     A separate row has no sort handler on it, so there is nothing to race. The lesson is
     the one this lane keeps relearning: a synthetic `change` event is not a click, and a
     control nested in another control's hit area is a bug waiting for a different browser. */
  var anyFilter = (o.cols || []).some(function (c) { return c.filter && c.sort; });
  if (anyFilter) {
    var ftr = el('tr', 'dtab-frow');
    (o.cols || []).forEach(function (c) {
      var fth = el('th');
      if (!(c.filter && c.sort)) { ftr.append(fth); return; }
      var seen = [], seenSet = {};
      allRows.forEach(function (r) {
        var v = String(c.filterValue ? c.filterValue(r) : (c.value ? c.value(r) : ''));
        if (v !== '' && !seenSet[v]) { seenSet[v] = 1; seen.push(v); }
      });
      /* ── THE PICKER IS `dropdown`, THE KIT'S ONE PICKER. ──
         The first cut hand-rolled a <select> here — a SECOND way to make a control, which
         is the fork this canon exists to stop. It worked in headless Chromium and did
         nothing at all in the owner's browser, and I could not see that because I was
         testing the shape I had invented instead of the one the program uses. dropdown()
         builds its options with `op.selected` rather than a post-hoc `.value`, and binds
         `onchange` as a property — the pattern every other picker on these pages already
         proves. Reusing it removes the difference rather than explaining it. */
      dropdown(fth, {
        value: filters[c.sort] || '',
        items: [{ value: '', label: 'all' }].concat(seen.map(function (v) {
          return { value: v, label: (c.filterLabel ? c.filterLabel(v) : v) };
        })),
        why: 'show only these rows. The choices are the values these rows carry — nothing '
           + 'is listed that the data does not contain. Filtering HIDES rows; it never '
           + 'folds the ones left, and the footer counts what is shown against what exists.',
        onchange: (function (key) {
          return function (v) {
            /* REPAINT THIS TABLE, and nothing else. The face is told afterwards so it can
               remember the choice, but it is never asked to redraw — that was the reload. */
            view.filters[key] = v || null;
            paint();
            if (o.onfilter) o.onfilter(view.filters);
          };
        })(c.sort)
      });
      ftr.append(fth);
    });
    thead.append(ftr);
  }
  t.append(thead);
  var tb = el('tbody');
  rows.forEach(function (r) {
    var line = el('tr');
    /* V2.17 (refactor R5, U2C.table): a row may carry a class and a hover of its own (o.rowClass, o.rowTitle; both optional, so
       every other caller draws as before); a sort repaints, so the row keeps them because paint() asks again */
    if (o.rowClass) { var rcl = o.rowClass(r); if (rcl) line.className = rcl; }
    if (o.rowTitle) { var rtt = o.rowTitle(r); if (rtt) line.title = rtt; }
    /* V2.22 (refactor R5): a row may open something (o.rowClick: a coin's drawer); a click on a link or a control inside the row
       stays that control's (the rule of the stats sub-row below). A table with stats sub-rows keeps their click instead. */
    if (o.rowClick && !o.substats) {
      line.style.cursor = 'pointer';
      line.addEventListener('click', (function (row, ln) {
        return function (ev) {
          var n = ev && ev.target;
          while (n && n !== ln) {
            var tg = (n.tagName || '').toUpperCase();
            if (tg === 'SELECT' || tg === 'BUTTON' || tg === 'A' || tg === 'INPUT') return;
            n = n.parentNode;
          }
          o.rowClick(row, ev);
        };
      })(r, line));
    }
    (o.cols || []).forEach(function (c) {
      var td = el('td');
      if (c.wrap) td.className = 'wrap';
      if (c.render) c.render(td, r); else td.append(cell(r[c.key]));
      line.append(td);
    });
    tb.append(line);
    /* ══ THE STATS SUB-ROW (§V1.36 RIDER, UIM79). ══════════════════════════════════
        A column that has scrolled off the right edge is not on the page: the
       reader cannot see it, cannot sort by what he cannot see, and does not know it is
       there. The rider's answer is not a wider table -- it is that everything the face
       does not show gets a home UNDER the row, one line, opened by clicking the row and
       closed by default.

       IT IS A SECOND <tr> AND NOT A TOOLTIP. A hover is gone the moment you look away and
       cannot be read beside the row above it; this is a real row a reader can leave open
       while he reads down the table. `o.substats(r)` returns the line's content, or
       nothing at all -- a row with no stats simply does not open. */
    if (o.substats) {
      var sub = o.substats(r);
      if (sub) {
        var srow = el('tr', 'dtab-sub');
        var scell = el('td');
        scell.colSpan = (o.cols || []).length;
        scell.append(sub);
        srow.append(scell);
        srow.hidden = true;
        tb.append(srow);
        line.style.cursor = 'pointer';
        line.title = (line.title ? line.title + '  ' : '') + 'click for this row\'s stats';
        (function (sr) {
          line.addEventListener('click', function (ev) {
            /* A CLICK ON A CONTROL INSIDE THE ROW IS NOT A CLICK ON THE ROW. The kit has
               learnt this once already, in the filter row: a control nested in another
               control's hit area is a bug waiting for a different browser. */
            var n = ev.target;
            while (n && n !== line) {
              var tag = (n.tagName || '').toUpperCase();
              if (tag === 'SELECT' || tag === 'BUTTON' || tag === 'A' || tag === 'INPUT') {
                return;
              }
              n = n.parentNode;
            }
            sr.hidden = !sr.hidden;
          });
        })(srow);
      }
    }
  });
  t.append(tb); wrap.append(t); pane.append(wrap);
  /* ── A FILTERED TABLE SAYS SO, AND SAYS WHAT IT HID. ──
     Without this line a filtered view and the whole table look identical, and a reader who
     forgot a picker was set is reading a subset as a total. */
  if (rows.length !== allRows.length) {
    var fn = el('div', 'dtab-foot');
    var on = [];
    (o.cols || []).forEach(function (c) {
      if (c.filter && c.sort && filters[c.sort]) {
        /* the SPOKEN word, the same one the picker offered -- naming the raw value here
           would make the footer disagree with the control that set it */
        on.push(c.head.toLowerCase() + ' = '
                + (c.filterLabel ? c.filterLabel(filters[c.sort]) : filters[c.sort]));
      }
    });
    fn.append(el('span', 'dtab-filt',
      'showing ' + rows.length + ' of ' + allRows.length + ' rows — ' + on.join(' · ')));
    var clr = el('button', 'dtab-clr', 'clear');
    clr.onclick = function () {
      view.filters = {}; paint(); if (o.onfilter) o.onfilter(view.filters); };
    clr.title = 'drop every column filter and show all ' + allRows.length + ' rows';
    fn.append(clr);
    pane.append(fn);
  }
  if (o.foot) {
    var f = el('div', 'dtab-foot');
    /* el(), NEVER a raw DOM constructor. The kit has one node-making helper for the same
       reason a face has one drawing path: createTextNode here broke the headless gate the
       moment it ran, because the kit had reached past its own primitive. */
    (Array.isArray(o.foot) ? o.foot : [o.foot]).forEach(function (n) {
      f.append(typeof n === 'string' ? el('span', null, n) : n);
    });
    pane.append(f);
  }
  }
  paint();
  host.append(box);
  return box;
}

/* ── THE TWO TABLES THEMSELVES, NOT JUST THE TABLE CHROME. ──
   I first shipped `dataTable` alone and let each face declare its own columns. That is
   still a fork: a column added to the news on the calendar tab and forgotten on the Day
   page is precisely the drift the canon exists to stop, and the order asks for the SAME
   SHAPES on both faces in so many words. So the COLUMNS are canonical too, and there is
   exactly one definition of what an events table is and what a news table is. Change one
   here and all four change. */

/* ── WHY A DAY IS AS THICK OR AS THIN AS IT IS. ──
   The builder's own coverage counts, beside the table they explain. NOT MINE: this reads
   what ran, it does not recount it.

   THIS IS CANONICAL BECAUSE IT ALREADY DRIFTED. I wrote it twice -- once per face -- and
   within the same sitting a one-word grammar fix ("1 sources answered") landed on one face
   and not the other. Two faces stating the same day's coverage in two different sentences
   is the drift the canon exists to stop, and a table function alone does not stop it.

   WHAT IT IS FOR: measured over the 32 built days, weekdays carry 439-1,388 items and
   weekends 150-310, and three weekend days carry NO venue notice at all because the
   exchanges post nothing. A quiet Sunday with no explanation reads as a broken pipeline.
   Separately, recent days carry far more than old ones because live feeds hold only a day
   or two -- 20260720 answered with 5 sources, 20260820 with 18 -- so an OLD day must not
   be mistaken for a QUIET one either. */
function coverageChips(COV, o) {
  o = o || {};
  if (!COV || COV.card) {
    return [wordChip((COV && COV.card) || { word: 'ABSENT',
      why: 'no coverage file was built for this day, so what ran cannot be stated' })];
  }
  var out = [];
  function tag(txt, hint) {
    var c = chip(txt, false);
    if (hint) { c.title = hint; c.style.cursor = 'help'; }
    return c;
  }
  var ns = unwrap(COV.n_sources);
  out.push(tag(ns + (ns === 1 ? ' source answered' : ' sources answered'),
    'the distinct sources that returned anything for this day, from the builder\'s own '
    + 'coverage file. Recent days carry far more than old ones because live feeds hold '
    + 'only a day or two: 20260720 has 5, 20260820 has 18. An old day is not a quiet day.'));
  out.push(tag(unwrap(COV.n_exact) + ' with a published instant',
    'items whose source published an actual minute. The rest carry a 15-minute bucket or '
    + 'no time at all -- 20260720 has 13 of these, 20260820 has 73.'));
  var bm = unwrap(COV.by_meaning) || {};
  out.push(tag('venue ' + (bm.VENUE || 0) + ' · policy ' + (bm.POLICY || 0),
    'exchange notices and regulator releases. A weekend genuinely carries almost none: the '
    + 'exchanges and the agencies post nothing, so a zero here is the world being quiet and '
    + 'not the pipeline being broken.'));
  if (unwrap(COV.minutes_with_news) != null) {
    out.push(tag(unwrap(COV.minutes_with_news) + ' minutes carried news',
      'minutes of the 1,440 in this day with at least one item'));
  }
  /* SAY WHAT THESE COUNTS ARE COUNTING. They are the WHOLE DAY's. A day-wide number
     sitting silently over a filtered table is the page saying one thing and showing
     another -- the same defect as a day-wide "blocked 45" over a twelve-mark tape. */
  if (o.filtered) {
    var f = tag('these counts are the WHOLE day',
      'the coverage file counts everything that ran on this day. The table below is '
      + 'filtered, so it shows fewer. Clear the filters to compare like with like.');
    f.style.borderStyle = 'dashed';
    out.push(f);
  }
  return out;
}

/* ── THE READING THAT SITS UNDER EACH TABLE. ──
   It is built from the read path's own counts, by the table, so the two faces cannot say
   different things about one day. Both faces used to carry a copy of this sentence; while
   de-duplicating the coverage chips I deleted one copy by accident, and the browser preview
   -- which built its own footer -- did not notice. The headless gate, which loads the real
   face, did. A sentence with two homes has no home. */
function tableFoot(txt, hint) {
  var n = el('span', null, txt);
  if (hint) { n.title = hint; n.style.cursor = 'help'; }
  return n;
}

function eventsFoot(D) {
  if (!D || !D.n) return null;
  return [tableFoot(unwrap(D.n) + ' events · ' + unwrap(D.n_dateonly)
    + ' with no published time',
    'the source published a DAY and not a minute for those, so no time is shown. '
    + 'They are not midnight.')];
}

function newsFoot(D) {
  if (!D || !D.n) return null;
  var t = unwrap(D.n) + ' stories from ' + unwrap(D.n_items) + ' stored items';
  if (unwrap(D.collapsed)) {
    t += ' · ' + unwrap(D.collapsed) + ' repeat copies folded into their story';
  }
  t += ' · ' + unwrap(D.n_exact) + ' published an instant, ' + unwrap(D.n_window)
     + ' a 15-minute window, ' + unwrap(D.n_dayonly) + ' no time at all';
  return [tableFoot(t,
    'one line per STORY, not per copy: rows sharing a cluster_id are one story')];
}

/* ── TWO SETS OF READINGS THAT MUST NEVER BE ADDED. ──
   

   THIS IS NOT A LAYOUT HELPER. It is the shape that makes blending impossible to do by
   accident: two columns, each with its own heading and its own readings, and NO ROW that
   spans both. There is nowhere on it to put a combined figure. A face that wanted one
   would have to build a different thing, which is the point.

   Why it matters on this page, measured: TRY1-A is +93.8 pp across 24 days its fit had
   already seen, and -11.5 pp across the 8 it had not. One number for that seat would be
   +82 pp and would be a lie about every future day.

   `sides` [{head, why, readings:[{label, node|text, hint}]}] -> the box. */
/* ══════════════════════════════════════════════════════════════════════════════════════
   moneyTaken -- MONEY, OR THE WORD THE STORE PUT ON THE ROW.
    -- and then: "you should just wire things to the UI never infer anything."

   THIS FUNCTION USED TO INFER, AND IT NO LONGER DOES. Its first version compared `n_takes`
   against `n_traded` to work out which of four things a 0.00 meant, because no column said.
   That reading was right -- it was checked against 7,596 day rows -- and it was still this
   lane deciding what a row MEANT, which is the one thing the ruling forbids.

   MODEL_MATRIX (contract V1.5) carries `outcome_word`, written by the generator from its
   own counts at write time: TRADED | TOOK_NOTHING | ALL_BLOCKED | FLAT | NO_ROW. So this
   reads the word. TRADED and FLAT print the money -- FLAT included, because a seat that
   traded and came out level made exactly 0.00 and that IS the number. Everything else wears
   its word.

   The count comparison is gone from here. If it ever comes back, the gate that measured the
   four populations is still in the suite to say so.
   `pp` a stored card · `o` {outcome, show, dp, saved, taxed, src}
   ══════════════════════════════════════════════════════════════════════════════════════ */
/* pp, or an em dash. Lives beside moneyTaken because it is the only caller, and because
   the last rewrite of that function deleted it and left the call behind. */
function pp0(v) { return (v == null) ? '—' : pp(v); }

function moneyTaken(td, pp, takes, o) {
  o = o || {};
  var w = (o.outcome || '').toUpperCase();
  if (w && w !== 'TRADED' && w !== 'FLAT') {
    var sv = unwrap(o.saved), tx = unwrap(o.taxed);
    td.append(wordChip({
      word: 'HAVE', show: o.show || w,
      why: 'outcome_word on this row is ' + w + ' — the generator\'s own word, written from '
         + 'its counts when the row was made. This page does not work out what a 0.00 means; '
         + 'it prints what the row says.'
         + ((sv != null || tx != null)
            ? ('\n\nWhat the skip was worth, from the same row: saved ' + pp0(sv)
               + ' / cost ' + pp0(tx) + ' pp.') : ''),
      read_from: o.src || (pp && pp.read_from) || '' }));
    return td;
  }
  moneyCell(td, pp, o.dp == null ? 2 : o.dp);
  return td;
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   labelledCounts -- TWO OR MORE COUNTS THAT CANNOT BE READ AS ONE.
   

   THE SHAPE IS THE GUARANTEE, NOT THE DISCIPLINE. "41 blocked" beside "68 blocked" invites
   the eye to add them, and the two conductors did not block 109 positions between them --
   they are two RULINGS ON THE SAME DAY, and 27 of v1.3's blocks are v1.2's blocks again.
   So every count here carries its own label, glued to it, and there is no slot in this
   control where a total could be put. A face that wanted to merge them would have to build
   a different control, which is the point (F978, the same law that keeps two fee bases
   apart).

   Each item may name its own MARK, so the reader can tie a count to the glyph it counts:
   'dash' draws the dashed outline, 'hatch' the mirrored hatch, none draws no swatch.
   `items` [{label, n, mark, ink, why}] · `o` {sep, unit}
   ══════════════════════════════════════════════════════════════════════════════════════ */
function labelledCounts(host, items, o) {
  o = o || {};
  var wrap = el('span', 'lcnt');
  (items || []).forEach(function (it, i) {
    if (i) wrap.append(el('span', 'lcnt-s', o.sep || '·'));
    var cell = el('span', 'lcnt-i');
    if (it.mark) {
      var sw = el('span', 'lcnt-m ' + (it.mark === 'hatch' ? 'lcnt-hatch' : 'lcnt-dash'));
      if (it.ink) {
        sw.style.borderColor = it.ink;
        if (it.mark === 'hatch') sw.style.background =
          'repeating-linear-gradient(-45deg,' + it.ink + ' 0 1.5px,transparent 1.5px 4px)';
      }
      cell.append(sw);
    }
    cell.append(el('span', 'lcnt-l', it.label));
    /* A COUNT THAT IS ABSENT WEARS ITS WORD, NOT A DASH. On 20260823 the v1.3 walk has not
       run, so the chip read "v1.3 blocked —" — a dash where a reason belongs, which is the
       one thing an absence may never be (F6329). The caller passes the card and it prints. */
    var v;
    if (it.n == null && it.card) {
      v = el('span', 'lcnt-n'); v.append(wordChip(it.card));
    } else {
      v = el('span', 'lcnt-n', (it.n == null ? '—' : String(it.n))
                               + (o.unit ? (' ' + o.unit) : ''));
    }
    if (it.ink) v.style.color = it.ink;
    cell.append(v);
    if (it.why) { cell.title = it.why; cell.style.cursor = 'help'; }
    wrap.append(cell);
  });
  if (host) host.append(wrap);
  return wrap;
}

function twinTotals(host, sides, o) {
  o = o || {};
  var box = el('div', 'twt');
  (sides || []).forEach(function (sd) {
    var col = el('div', 'twt-c');
    var h = el('div', 'twt-h', sd.head);
    if (sd.why) { h.title = sd.why; h.style.cursor = 'help'; }
    col.append(h);
    (sd.readings || []).forEach(function (r) {
      var line = el('div', 'twt-r');
      line.append(el('span', 'twt-l', r.label));
      var v = el('span', 'twt-v');
      if (r.node) v.append(r.node); else v.textContent = r.text == null ? '—' : String(r.text);
      if (r.hint) { v.title = r.hint; v.style.cursor = 'help'; }
      line.append(v);
      col.append(line);
    });
    box.append(col);
  });
  if (o.note) box.append(el('div', 'twt-n', o.note));
  host.append(box);
  return box;
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   dayTape -- ONE DAY'S POSITIONS, AS THE DAY VIEW DRAWS THEM.
   

   THIS IS AN EXTRACTION, NOT AN INVENTION. The Day face had ninety lines that turned a
   dayone_by block into a positions band; the Models page now needs the same picture of the
   same block. Copying those lines would have been the fork this canon exists to stop -- a
   span rendered one way on one page and another way on the other, drifting the first time
   either is touched. So the composition moved here and BOTH faces call it.

   Every hard-won detail travels with it:
     · a lane whose money is an ABSENCE wears the WORD, never the card object (that printed
       "[object Object]" on the glass three times before it was fixed)
     · a lane that took NOTHING says "— none", not NOT_YET: nothing is owed, the selection
       looked and passed, and the faint spans are the proof
     · a blocked span is a DASHED OUTLINE with a ⊘, so the block reads without colour
     · lanes are sorted by their own money and the ones that do not fit are COUNTED OUT
       LOUD rather than silently dropped

   `B`  a dayone_by block · `o` {y0, laneH, lanes, labelW, axisY, condOn, storms, onpick,
                                 hh, why} → {res, shown, hidden, band}
   ══════════════════════════════════════════════════════════════════════════════════════ */
/* ══════════════════════════════════════════════════════════════════════════════════════
   priceTape -- ONE COIN'S PRICE THROUGH A DAY, WITH ITS TRADES ON IT.
   

   THE SECOND EXTRACTION, FOR THE SAME REASON AS THE FIRST. The Day face already drew this
   band; the Models page now needs the same picture of the same store. `dayTape` moved the
   POSITIONS band here last order and this moves the PRICE band, so neither picture has two
   implementations to drift apart.

   WHAT IT DRAWS, AND NOTHING ELSE: the stored mids (or the bucketed candles), the gaps
   where the store has no row, and the trade marks. Storms, news pins and the running P&L
   are the Day page's own furniture and stay there -- this is the tape, and a function that
   quietly grew a fourth concern would be a page pretending to be a primitive.

   ONE DRAWN POINT IS ONE STORED ROW. A gap is drawn as a gap; it is never bridged.

   `o` {mids, card, bars, grain, marks, vscale, rows, name, tradeOpts} → {gr, tres, cres}
   ══════════════════════════════════════════════════════════════════════════════════════ */
function priceTape(bd, o) {
  o = o || {};
  var ch = bd.ch, mids = o.mids || [];
  /* AN ABSENT TAPE STILL RETURNS A SHAPE. Handing back nulls made the caller crash on
     `.drawn` the first time a coin had no price -- an absence that breaks the reader is
     worse than the absence. The band wears its word and the counts are honest zeroes. */
  var NONE = { gr: null, tres: { drawn: 0, lit: 0, blocked: 0 },
               cres: { drawn: 0, offScale: 0, partial: 0, grain: 1 }, absent: true };
  if (o.card) { absentBand(bd, o.card); return NONE; }
  var w0 = ch.win[0], w1 = ch.win[1];
  var i0 = Math.max(0, Math.floor(w0)), i1 = Math.min(mids.length - 1, Math.ceil(w1));
  var vis = [];
  for (var vi = i0; vi <= i1; vi++) if (mids[vi] != null) vis.push(mids[vi]);
  /* THE STORED RANGE AND THE EXTRA STORED LINES SIT ON THE SAME RULER (improved 20261005, the UI lane; contract V1.50 RIDER 3:
     "S01 (the close) as the line, S02 and S03 (the minute's high and low) as its range band, S05 (the mid) pickable beside").
     o.range {lo, hi, why}: two minute-indexed series the STORE wrote, shaded between by rangeBand (a minute where either edge is
     missing breaks the band); o.lines [{mids, colour, dash, width, why}]: more stored series drawn by line() on this band. Both
     are counted into the window's min and max so nothing they hold is drawn off the band. Without them nothing changes. */
  var rg = o.range || null, extra = o.lines || [];
  function seen(arr) { for (var k = i0; k <= Math.min((arr || []).length - 1, i1); k++) if (arr[k] != null) vis.push(arr[k]); }
  if (rg) { seen(rg.lo); seen(rg.hi); }
  extra.forEach(function (x) { seen(x.mids); });
  var bars = o.bars || [];
  bars.forEach(function (b) { if (b.m >= i0 && b.m <= i1) { vis.push(b.h); vis.push(b.l); } });
  if (!vis.length) {
    absentBand(bd, o.card || { word: 'HAVE',
      why: 'the store carries no price for this coin inside this window' });
    return NONE;
  }
  var ex = extent(vis);
  /* A CALLER MAY HAVE SET THE RULER ALREADY -- it must, if anything drew on this band
     before this call. Passing it back in says "use this one", and no second scale is
     computed on top of it. */
  if (o.vscale) scale(bd, o.vscale[0], o.vscale[1], 0);
  else scale(bd, ex[0], ex[1], 0.08);
  var gr = grid(bd, { rows: o.rows == null ? 5 : o.rows });
  /* o.gapWords: the store's own word for each missing minute (an EMPTY value's reason), printed at its gap (gapRuns, gaps). */
  gaps(bd, gapRuns(mids, o.gapWords), { labelY: o.gapLabelY, why: o.midsNote });
  if (rg) rangeBand(bd, fromIndex(rg.lo), fromIndex(rg.hi), { why: rg.why, opacity: rg.opacity == null ? 0.2 : rg.opacity });
  /* CANDLES ARE THE PRIMARY SERIES WHEN THEY ARE ASKED FOR, and the store-of-record line
     drops to a GHOST behind them rather than disappearing -- the line is the loader of
     record and hiding it would hide what the candles were built from. The caller does its
     own bucketing (the grain is its state, and bucket()'s four folds are its business) and
     hands the bars in; this only draws them. */
  var cres = null;
  if (bars.length) {
    cres = candles(bd, bars, { grain: o.grain || 1, marked: o.marked || {}, why: o.barsWhy });
  }
  line(bd, fromIndex(mids), {
    why: o.midsNote,
    width: (o.lineOpts && o.lineOpts.width) != null ? o.lineOpts.width
           : (bars.length ? 0.7 : 1.4),
    dots: (o.lineOpts && o.lineOpts.dots) != null ? o.lineOpts.dots : !bars.length,
    dotAt: (o.lineOpts && o.lineOpts.dotAt) || 9
  });
  extra.forEach(function (x) {
    line(bd, fromIndex(x.mids), { colour: x.colour, dash: x.dash, width: x.width || 1.1, why: x.why, dots: false });
  });
  var tres = trades(bd, o.marks || [], o.tradeOpts || {});
  valueScale(bd, { ticks: gr.values, name: o.name || 'price' });
  return { gr: gr, tres: tres, cres: cres };
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   selectionChart -- THE WHOLE BY-SELECTION CHART, NOT A PIECE OF IT.
   

   HE IS RIGHT, AND THIS IS THE CORRECTION. `dayTape` extracted the LANE BAND only, and the
   Models page then hand-built a frame, an axis and a caption around it. That is the fork
   with extra steps: the two charts LOOKED alike and were not the same thing, so the Day
   page's zoom, its twin P&L, its money-by-hour and its window label never reached the
   Models page — and the next change to either would have widened the gap.

   THE UNIT OF REUSE IS THE WHOLE CHART. This composes, in one place:
     · the storm wash (conductor windows), behind everything
     · the positions band (dayTape), lanes sorted by their own money, the rest counted
     · the twin P&L — as booked and under the conductor, one scale, NEVER blended
     · money by hour, paired the same way
     · the time axis, the drag/stretch handles, and the crosshair across EVERY band
   so a caller gets the same picture and the same gestures, or it gets neither.

   `o` {y0, laneH, lanes, labelW, w, h, right, minSpan, domain, condOn, storms, hh,
        onpick, onwin, bands:{axisY, runTop, runBot, hourTop, hourBot}, twinLabels}
   → {svg, res, shown, hidden, twin, hours, win, counts}
   ══════════════════════════════════════════════════════════════════════════════════════ */
/* ── THE SELECTION'S OWN TRADE TABLE. ──
   The other half of "different charts that you hand built": the Day page listed the
   selection's trades under its band and the Models page listed nothing. Same block, same
   columns, one function — and the row click means the same thing on both pages because the
   caller says what it means.

   A BLOCKED ROW WEARS A ⊘ AND A WASH; A GHOSTED ROW IS FAINT AND NOT CLICKABLE — drawn,
   never hidden, because a selection that hides what it passed on cannot be judged.

   `o` {condOn, exitKey, hh, onpick(row), none} → the table node. */
/* ── A READING THAT NAMES ITS OWN RULER. ──
   

   NEITHER NUMBER WAS WRONG AND THE PAGE NEVER SAID WHICH WAS WHICH. Measured on that seat
   and that day: -55.47 is 70 POSITIONS priced by the settlement store's net9_pp; -190.25 is
   the 216 LEGS those same positions carry -- 3.09 each, across five strategy families --
   summed with the trade store's leg-level net_pct. Two populations, two recipes, one page,
   no label. That is the F978/F6879 defect: two rulers printed side by side as if they were
   one, and a reader can only conclude the page is contradicting itself.

   A number on this glass now says WHAT IT COUNTED and WHAT ELSE THERE IS TO COUNT. It is a
   function and not a sentence typed three times, because this is the third place that
   explanation was needed and the first two drifted. */
function ruler(host, o) {
  o = o || {};
  var c = chip(o.n + ' ' + (o.unit || 'rows') + (o.recipe ? (' · ' + o.recipe) : ''), false);
  c.title = 'THIS number counts ' + o.n + ' ' + (o.unit || 'rows')
          + (o.store ? (', from ' + o.store) : '') + '.'
          + (o.other ? ('\n\nThe other figure on this page counts ' + o.other
                        + ' — a different population and a different recipe. They are NOT '
                        + 'the same quantity and are never added (F978). Neither is wrong; '
                        + 'they answer different questions.') : '')
          + (o.why ? ('\n\n' + o.why) : '');
  c.style.cursor = 'help';
  if (host) host.append(c);
  return c;
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   comboPanel -- EVERY OVERLAY ON ONE ENTRY SEAT, RANKED ON THE STORE'S OWN `delta`.
   §V1.24 + §V1.27. The clause fixes the shape: "The headline is `delta` with `n_priced of
   n_takes` beside it, `rescue` and `truncation` underneath as its two halves, and the four
   ruler rows as reference lines on the same axis. Sorting the overlay list sorts on
   `delta`."

   `n_priced` RIDES BESIDE THE NUMBER, NEVER BEHIND A HOVER -- the clause says so in as many
   words, and it is the whole reason two overlays' deltas are comparable at all: they are on
   the same takes. A delta with its denominator hidden is the defect this page keeps finding
   in other shapes.

   `NA` IS PRINTED AS `NA`. A cut is an XSEAT act, so `n_cut` is the literal string on every
   other kind, and NA is not 0 (V1.24).

   THE TWO XS ROWS ARE TWO ROWS. They are two money faces of the same acts, ranked separately
   on their own deltas, and nothing in this function adds them.

   THE RULERS ARE DRAWN APART FROM THE RANKING. They are reference lines, not candidates:
   RULER-CEILING is hindsight and NOT INVESTABLE (its own overlay_kind says so), and a ceiling
   sitting at the top of a ranked list reads as the thing that won.
   `P` the payload's combo_panel · `o` {onpick, max}  ->  the panel node.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function comboPanel(host, P, o) {
  o = o || {};
  var box = el('div', 'ctx');
  if (!P) return null;
  if (P.card) { box.append(wordChip(P.card)); if (host) host.append(box); return box; }
  var rows = (P.rows || []).slice(0, o.max == null ? 14 : o.max);
  function moneyCell(td, w, extra) {
    var v = unwrap(w);
    if (v == null) {
      td.textContent = '—';
      td.title = 'this overlay priced none of these takes, so the money columns are EMPTY. '
               + 'An empty sum is not a zero (V1.24).';
      td.style.cursor = 'help';
      return;
    }
    td.className = 'num';
    td.textContent = pp(v);
    td.style.color = moneyColour(v);
    td.title = (extra || '') + '\nread from ' + ((w || {}).read_from || '');
    td.style.cursor = 'help';
  }
  function cols(withKind) {
    return [
      { head: 'OVERLAY', width: '30%', render: function (td, r) {
          var k = unwrap(r.dial_key);
          td.textContent = unwrap(r.overlay);
          td.title = unwrap(r.overlay_kind)
                   + (k ? ('\n\nselect it in the third dial as: ' + k)
                        : '\n\nTHE THIRD DIAL DOES NOT OFFER THIS ROW. The panel lists what '
                          + 'the STORE holds; the dial offers what the day\'s own stores '
                          + 'hold, and for the fixed policies those are two different sets.');
          td.style.cursor = 'help';
          if (!k) td.style.opacity = '.72';
        } },
      { head: 'KIND', width: '9%', render: function (td, r) {
          td.textContent = unwrap(r.kind);
          td.title = unwrap(r.overlay_kind); td.style.cursor = 'help'; } },
      { head: 'DELTA pp', width: '12%', sort: 'delta',
        value: function (r) { return unwrap(r.delta); },
        render: function (td, r) {
          moneyCell(td, r.delta, 'delta = combo_net − settle_priced, SAME TAKES BOTH SIDES'); } },
      { head: 'PRICED', width: '11%', render: function (td, r) {
          var np = unwrap(r.n_priced), nt = unwrap(r.n_takes);
          td.className = 'num';
          td.textContent = (np == null ? '—' : np) + ' of ' + (nt == null ? '—' : nt);
          td.title = 'THE DENOMINATOR OF EVERY MONEY COLUMN ON THIS ROW, and it rides beside '
                   + 'the number rather than behind this hover because two overlays\' deltas '
                   + 'are only comparable on the same takes.'
                   + (unwrap(r.n_unpriced) ? ('\n' + unwrap(r.n_unpriced)
                        + ' take(s) this overlay prices no row for, excluded from BOTH sides')
                      : '');
          td.style.cursor = 'help'; } },
      { head: 'RESCUE', width: '11%', render: function (td, r) {
          moneyCell(td, r.rescue, 'the delta on takes the book settled NEGATIVE'); } },
      { head: 'TRUNCATION', width: '12%', render: function (td, r) {
          moneyCell(td, r.truncation, 'the delta on takes the book settled POSITIVE'); } },
      { head: 'n_cut', width: '8%', render: function (td, r) {
          var v = unwrap(r.n_cut);
          td.className = 'num'; td.textContent = (v === '' || v == null) ? '—' : v;
          td.title = (String(v) === 'NA')
            ? 'NA — a cut is an XSEAT act, so this overlay has none. NA IS NOT 0.'
            : 'priced takes this overlay CUT';
          td.style.cursor = 'help'; } }
    ];
  }
  var t1 = el('div', 'ctx');
  t1.append(el('span', 'flab', 'COMBO · ' + unwrap(P.seat) + ' · every overlay, ranked on '
                             + 'the store\'s own delta'));
  box.append(t1);
  dataTable(box, { rows: rows, cols: cols(true), maxH: o.maxH == null ? 330 : o.maxH,
                   onsort: o.onsort });
  if ((P.rows || []).length > rows.length) {
    var more = el('div', 'ctx');
    more.textContent = (P.rows.length - rows.length) + ' further overlay(s) not shown — the '
                     + 'cut is this panel\'s, and it is stated rather than silent.';
    box.append(more);
  }
  if ((P.rulers || []).length) {
    var t2 = el('div', 'ctx');
    var rl = el('span', 'flab', 'REFERENCE LINES — not candidates, not ranked with them');
    rl.title = unwrap(P.ruler_law) || ''; rl.style.cursor = 'help';
    t2.append(rl);
    box.append(t2);
    dataTable(box, { rows: P.rulers, cols: cols(false), maxH: 150 });
  }
  var law = el('div', 'ctx');
  law.textContent = 'delta is READ from ' + (P.read_from || '') + ' — this page computes none '
                  + 'of it. Two XS rows = two money faces, never summed.';
  law.title = (unwrap(P.law) || '') + '\n\n' + (unwrap(P.sort_law) || '')
            + '\n\n' + (unwrap(P.faces_law) || '')
            + (P.basis ? ('\n\nBASIS, from the store\'s banner: ' + P.basis) : '');
  law.style.cursor = 'help';
  box.append(law);
  if (host) host.append(box);
  return box;
}

function byTradesTable(host, B, o) {
  o = o || {};
  var T = (B || {}).table || {}, rows = T.rows || [];
  var hh = o.hh || clock;
  if (!rows.length) {
    nothingHere(host, o.none || { word: 'HAVE',
      why: 'this selection opened no position on this day', read_from: T.read_from || '' },
      { lead: 'No positions on this day.' });
    return null;
  }
  var xOn = !!o.exitKey;
  var cols = [
    { head: 'IN', width: '7%', render: function (td, r) {
        td.className = 'num'; td.textContent = hh(unwrap(r.entry_m)); } },
    { head: 'COIN', width: '9%', render: function (td, r) { put(td, r.coin); } },
    { head: 'SIDE', width: '9%', render: function (td, r) {
        td.textContent = unwrap(r.up) ? (GLYPH.up + ' long') : (GLYPH.down + ' short'); } },
    { head: 'OUT', width: '8%', render: function (td, r) {
        td.className = 'num';
        td.textContent = hh(unwrap(r.exit_m)) + ' ' + (GLYPH.exit || '○'); } },
    { head: 'NET pp', width: '11%', sort: 'net',
      value: function (r) { return isWord(r.net) ? null : unwrap(r.net); },
      render: function (td, r) {
        moneyCell(td, r.net, 2);
        if (o.condOn && unwrap(r.blocked)) {
          var b = el('span', null, ' ⊘');
          b.title = 'the conductor would have blocked this';
          td.append(b);
        } } },
    { head: 'STRATEGY', width: '14%', render: function (td, r) { put(td, r.family); } },
    { head: 'MODEL', width: '14%', render: function (td, r) { put(td, r.model); } }
  ];
  /* ── UIM72 · WHICH TAKE LAWS CLAIMED THE ROW, when all three are drawn at once. ──
     The band shows the code on the span; the table shows it as a column, because a reader
     scanning rows should not have to hover thirty bars to find the trades only P060 took.
     Same three slots, same initials, and it is the READER's string -- this cell formats
     nothing and decides nothing. */
  if (o.lawMarks) {
    cols.splice(cols.length - 1, 0, { head: 'TAKE LAW', width: '9%',
      render: function (td, r) {
        var m = unwrap(r.law_mark);
        if (m == null) {
          td.textContent = '—';
          td.title = 'this seat carries no take-law cells on this day';
          return;
        }
        td.textContent = m;
        td.style.fontFamily = 'ui-monospace,monospace';
        var ls = unwrap(r.laws) || [];
        td.title = 'O = OWN · K = TOPK · P = P060 · · = that law did not take it.\n\n'
                 + (ls.length ? ('TAKEN BY: ' + ls.join(' + '))
                              : 'NO LAW TOOK THIS POSITION — it is drawn ghosted.')
                 + '\n\nThree DECLARED columns of the same FLEET row (take / take_rate / '
                 + 'take_p060). Three populations, never added.';
        td.style.cursor = 'help';
      } });
  }
  if (xOn) {
    /* ── §V1.23 · ONE COLUMN, TWO KINDS OF THING IN THE THIRD DIAL. ──
       A FIXED POLICY says what IT would have made, why it left and how long it held. A
       PICKER says what the policy IT CHOSE FOR THIS TRADE made, and the pick itself is the
       thing worth reading -- the contract's C: "Hover on a trade shows PPICK_TRADES.pick
       verbatim". The cell switches on `pol_kind`, which the READER declares, and never on
       the shape of a value: guessing "no hold minutes, so it must be a picker" is how a
       store that stops writing one column silently changes what a column means.
       AND THE OLD EMPTY TEST WAS A BUG WAITING FOR THIS: it keyed on `pol_hold_min == null`
       and drew an em-dash, so a picker -- which HAS money and no hold, by design -- would
       have rendered as "this policy has no row for this position" on every priced trade. */
    var xKind = String(o.exitKind || '');
    /* §V1.25: the column heads the question it is answering. A PPX cell and a stall-act
       cell are not "exit policy" numbers and a heading that said so would be the same
       one-heading-two-meanings defect the picker column was split to avoid. */
    var XHEAD = { picker: 'PICKER', ppx: 'PPX', xs: 'STALL ACTS' };
    /* §V1.24 RIDER: a roster policy has no per-trade store, so this column is empty BY
       CONSTRUCTION. The head says so once; 197 blank cells say nothing at all. */
    var XNONE = o.seriesCard || null;
    cols.push({ head: (XHEAD[xKind] || 'EXIT POLICY')
                      + (XNONE ? ('  ·  ' + (XNONE.show || XNONE.word)) : ''),
                headWhy: XNONE ? (XNONE.why || '') : null, wrap: true,
      render: function (td, r) {
        var money = unwrap(r.pol_exit_pp);
        var kind = unwrap(r.pol_kind) || xKind;
        if (money == null) {
          td.textContent = '—';
          td.title = (kind === 'picker'
            ? String(o.exitKey) + ' has no row for this position in PPICK_TRADES — it '
              + 'priced the trades the day tool could read at the floor, and this is not '
              + 'one of them. It is NOT a zero and it is not in the total beside the dial.'
            : 'this policy has no row for this position');
          td.style.cursor = 'help';
          return;
        }
        /* ── §V1.25 · XS IS TWO FACES AND NEVER ONE NUMBER. ──
           Every other thing this column can hold re-prices a book, so it has one number.
           A stall-insurance seat has CUT and TIGHTEN -- two readings of the same acts --
           and the contract says both are shown and never blended. There is no sum here
           because there is no sum in the store. */
        if (kind === 'xs') {
          var acts = unwrap(r.acts) || [];
          if (!acts.length) {
            td.textContent = '\u2014';
            td.title = 'this seat took no act on this position';
            return;
          }
          var cut = 0, tig = 0;
          acts.forEach(function (a) {
            cut += (+a.cut_delta || 0); tig += (+a.tighten_delta || 0); });
          td.textContent = acts.length + '\u2691  cut ' + pp(cut) + ' / tight ' + pp(tig);
          td.title = 'STALL INSURANCE \u00b7 ' + String(o.exitKey) + '\n\n'
                   + acts.map(function (a) {
                       return '  ' + a.ev + ' at +' + a.m_elapsed + 'm from entry  \u00b7  cut '
                            + pp(a.cut_delta) + '  \u00b7  tighten ' + pp(a.tighten_delta); })
                       .join('\n')
                   + '\n\nTWO MONEY FACES OF THE SAME ACTS, never added: cut = leaving at '
                   + 'the act, tighten = a 1.0 trail on the remaining curve.'
                   + '\n\nTHE MINUTE IS ELAPSED FROM ENTRY, not a minute of the day, so no '
                   + 'mark is placed on the day clock \u2014 that would be entry + m, the '
                   + 'addition the counting carve-out bans.';
          td.style.cursor = 'help';
          return;
        }
        if (kind === 'picker' || kind === 'ppx') {
          /* THE PICK IS THE POINT, so it is in the cell and not only on the hover. A seat
             whose per-trade policy NO FILE NAMES prints the money and says so rather than
             printing an empty half-cell: PP-HINDSIGHT-BEST is the per-trade ceiling and the
             store records what the best MADE, never which rule it was. An em-dash there
             would read as "no pick", which is a claim about the seat; the word is a claim
             about the store, and only one of them is true. */
          var pick = unwrap(r.pol_pick);
          td.textContent = pp(money) + ' · ' + (pick || 'NO-PICK-COLUMN-FOR-THIS-SEAT');
          td.title = (kind === 'ppx' ? 'PPX MODEL \u00b7 ' : 'PICKER \u00b7 ')
                   + String(o.exitKey)
                   + (pick ? ('\n\nIT CHOSE: ' + pick)
                           : ('\n\nTHIS SEAT HAS NO PER-TRADE POLICY IN THE STORE. It is a '
                              + 'ruler: the file records what it MADE on each trade and '
                              + 'never which rule that was, so no policy is named here and '
                              + 'none is guessed.'))
                   + '\nIT MADE: ' + pp(money) + ' pp on this position.\n\n'
                   + 'READ from PPICK_TRADES. The money is the chosen policy\'s own '
                   + 'net_pp_9bp, priced once by the one grader and stored — this page never '
                   + 're-prices a pick, and never opens the grid.'
                   + '\n\nMEASUREMENT ONLY: no picker routes money.'
                   + '\n\nNO HOLDING TIME IS SHOWN because this store carries none, and '
                   + 'one is not invented from the policy\'s name.';
          td.style.cursor = 'help';
          return;
        }
        var hm = unwrap(r.pol_hold_min);
        td.textContent = pp(money) + ' · ' + (unwrap(r.pol_exit_word) || '')
                       + (hm == null ? '' : (' · ' + Number(hm).toFixed(0) + 'm'));
        td.title = 'what ' + String(o.exitKey).replace(/^EXIT\//, '') + ' would have made on '
                 + 'this position, why it left, and how long it held. The held-minutes are '
                 + 'the store\'s own; the exit is NOT placed on the day clock because the '
                 + 'store keeps elapsed minutes, not a clock time.';
        td.style.cursor = 'help';
      } });
  }
  cols.push({ head: 'CONDUCTOR', width: '18%', wrap: true, render: function (td, r) {
    if (!o.condOn) { td.textContent = '—'; td.title = 'the conductor lens is off'; return; }
    if (unwrap(r.blocked)) {
      td.textContent = 'BLOCK · ' + (unwrap(r.reason) || '')
                     + ' (' + (unwrap(r.posture) || '') + ')';
      td.style.color = PAL.mark;
    } else {
      td.textContent = 'pass · ' + (unwrap(r.posture) || '');
      td.style.opacity = '.7';
    }
  } });
  var box = dataTable(host, {
    title: o.title, rows: rows, cols: cols, maxH: o.maxH == null ? 460 : o.maxH,
    sortKey: o.sortKey, sortDir: o.sortDir, onsort: o.onsort,
    foot: o.foot
  });
  /* the row's own nature, applied after the table is built: a blocked row is washed, a
     ghosted row is faint and takes no click. */
  var trs = box.querySelectorAll ? box.querySelectorAll('tbody tr') : [];
  for (var i = 0; i < trs.length; i++) {
    var r = rows[i];
    if (o.condOn && unwrap(r.blocked)) trs[i].style.background = 'rgba(224,166,60,.045)';
    if (unwrap(r.ghost)) { trs[i].style.opacity = '.45'; continue; }
    if (o.onpick) {
      trs[i].style.cursor = 'pointer';
      (function (rr, tr) { tr.onclick = function () { o.onpick(rr); }; })(r, trs[i]);
    }
  }
  return box;
}

function selectionChart(host, B, o) {
  o = o || {};
  var DOM = o.domain || [0, 1440];
  var LW = o.labelW || 148, Y0 = o.y0 == null ? 18 : o.y0;
  /* ── HOW MANY LANES, AND HOW TALL. ──
     
     Nine was the mock's number and it was hard-coded on both pages. It now follows the
     data under two laws:
       · `lanes: 'all'`  -- every coin the day put on this tape (the coins dial)
       · otherwise       -- at least `o.lanes` (9), RAISED to fit every lane the selection
                            TOOK something on, so the cut can only ever drop coins it took
                            nothing on (see laneOrder)
     The lane HEIGHT then compacts in steps so the card does not grow with the count: at 9
     lanes the band is the mock's own 198px, and at 11 -- the tallest a raised cut has
     produced on any measured day -- it is still 198px. Only 'all' can push past it, and
     that is a reader asking for it. */
  var LO0 = laneOrder(B);
  var NL = (o.lanes === 'all') ? Math.max(1, LO0.all)
         : Math.max(o.lanes || 9, LO0.took, 1);
  var LH = o.laneH || (NL <= 9 ? 22 : NL <= 12 ? 18 : 16);
  /* THE MOCK'S SPACING, EXPRESSED AS OFFSETS FROM THE TAPE'S BOTTOM rather than as six
     magic numbers in one face. At 9 lanes of 22 this reproduces MOCK_DAY_BY_STRATEGY_V1
     exactly -- 232 / 270 / 344 / 368 / 416 / 430 -- and it keeps reproducing it when the
     lane count moves. Before this the Day page passed those six pixels in and the Models
     page did not, so the same canonical chart had two different spacings. */
  var g = o.bands || {};
  var TB0 = Y0 + NL * LH;
  var AX = g.axisY == null ? TB0 + 16 : g.axisY;
  var RT = g.runTop == null ? AX + 38 : g.runTop;
  var RB = g.runBot == null ? RT + 74 : g.runBot;
  var HT = g.hourTop == null ? RB + 24 : g.hourTop;
  var HB = g.hourBot == null ? HT + 48 : g.hourBot;
  var W = o.w || 1180, R = o.right == null ? 15 : o.right;
  var ch = frame({ w: W, h: o.h || (HB + 14), left: LW, right: R,
                   domain: DOM, win: o.win || DOM, minSpan: o.minSpan || 5 });
  var tape = dayTape(ch, B, {
    y0: Y0, laneH: LH, lanes: NL, labelW: LW, axisY: AX,
    condOn: o.condOn, storms: o.storms, hh: o.hh, onpick: o.onpick,
    exitBy: o.exitBy, exitName: o.exitName, exitWords: o.exitWords, onceBy: o.onceBy,
    blockBy: o.blockBy
  });
  /* ── THE TWIN P&L. Two running totals, one scale, two labels, never blended. */
  var lab = o.twinLabels || {};
  title(ch, LW, RT - 8, lab.title || 'RUNNING P&L (pp) — TWO LINES, NEVER BLENDED');
  var rb = band(ch, 'selrun', RT, RB);
  grid(rb, { rows: 2, times: false });
  /* ── THE RUNNING LINE IS THE CALLER'S WHEN IT HANDS ONE OVER. ──
     The block's own `running` is LEG-LEVEL, and a leg carries the whole position's outcome,
     so summing legs counts the same capital once per strategy that closed it. A caller with
     a positions-once series passes it here and the picture stops disagreeing with itself. */
  /* ── WHEN THE CALLER OWNS THE SERIES, A NULL MEANS NO LINE. ──
     `cd` used to fall back to the block's own conductor running line whenever `runB` was
     absent. That fallback is how selecting v1.3 ALONE still drew a v1.2 line: the face
     correctly passed null, and the kit quietly supplied a different series under the same
     label. A fallback that substitutes another population is not a default, it is a wrong
     answer with no way to tell. So: if the caller passed runA, it owns all three slots. */
  var OWNS = !!o.runA;
  var bk = o.runA || (((B.running || {}).booked) || {}).v || [];
  var cd = OWNS ? (o.runB || []) : (o.runB || (((B.running || {}).conductor) || {}).v || []);
  var c13 = o.runC || [];
  /* ── ONE LINE PER CONDUCTOR ON SCREEN, EACH WEARING ITS OWN VERSION. ──
     
     "under the conductor" was unambiguous while there was exactly one; with three faces it
     names nothing. Each line now says which conductor it is, and a face the reader did not
     select is not drawn at all rather than drawn anonymously.
     The three differ by DASH as well as hue -- solid, long dash, dotted -- so which line is
     which survives greyscale (F3880). */
  /* ══ §V1.29 · A REFERENCE LINE, DRAWN FIRST SO IT SITS BENEATH. ═══════════════════
     "the booked line stays drawn beneath for the delta to be visible."

     IT IS ITS OWN CHANNEL AND CONTENDS FOR NOTHING. A, B and C are already spoken for --
     the conductor's two faces, the second LINE, the three take laws -- and this face's
     standing rule for a contended slot is that the caption names the loser. A reference
     line that took one of them would silently drop whichever series was there. So `runRef`
     is a fourth series, drawn FIRST so every other line is painted over it, in the muted
     ink with a dotted stroke: it is the thing being measured AGAINST, not a candidate.
     Nothing is subtracted anywhere -- two lines are drawn and the eye reads the gap. */
  var runs = [];
  if ((o.runRef || []).length) {
    runs.push({ points: o.runRef, label: o.refLabel || 'as booked (reference)',
                colour: PAL.dim || PAL.bleed, dash: '1 4', endValue: o.endRef,
                why: o.refWhy || 'the same positions in the same order at the book\'s own '
                   + 'settled price — the reference the line above is read against' });
  }
  runs.push({ points: bk, label: lab.a || 'as booked', colour: PAL.bleed,
              endValue: o.endA,
              why: o.runWhy || (B.running || {}).never_blended || '' });
  /* ── THE B SERIES IS NOT ALWAYS A CONDUCTOR (§V1.13A). ──
     This slot was drawn ONLY when the conductor overlay was on, because for its whole life
     the B series WAS the conductor. With the LINE selector's `both`, B carries the OTHER
     LINE -- and the face supplied it, the caller labelled it, and this line silently threw
     it away: the page said `both` and drew one curve. `bIsLine` lets the caller say that
     this slot holds a line of its own; the conductor path is untouched. */
  if ((o.condOn || o.bIsLine) && cd.length) {
    runs.push({ points: cd, label: lab.b || 'under conductor', colour: PAL.money,
                dash: '5 3', up: true, endValue: o.endB,
                why: o.runWhy || (B.running || {}).never_blended || '' });
  }
  if (o.condOn && c13.length) {
    runs.push({ points: c13, label: lab.c || 'under conductor v1.3', colour: PAL.mark,
                dash: '2 3', up: true, endValue: o.endC,
                why: o.runWhy || (B.running || {}).never_blended || '' });
  }
  var fam = stepFamily(rb, runs, {});
  /* THE REFERENCE LINE IS NOT SLOT A. `twin.a`/`twin.b` are what callers reach for to
     attach a crosshair or a readout, and handing them the reference would point every
     gesture at the line nobody selected. The offset is the reference's own presence. */
  var _ri = (o.runRef || []).length ? 1 : 0;
  var twin = { a: fam.lines[_ri] || null, b: fam.lines[_ri + 1] || null,
               ref: _ri ? (fam.lines[0] || null) : null,
               labels: fam.labels, labelZone: fam.zone, lo: fam.lo, hi: fam.hi };
  /* ── MONEY BY HOUR, PAIRED THE SAME WAY. */
  /* ── THE HOURS TITLE, AND TWO THINGS IT MUST NOT DO. ──
     (1) It must not name the conductor twice. The kit used to append "· outline = under
     conductor" whenever the switch was on; now that the caller names the VERSION, appending
     produced "...v1.2 + v1.3 · outline = under conductor" -- the anonymous phrase the owner
     complained about, printed right after the fix for it. So it appends only when the
     caller has not already said it.
     (2) It must not sit on the band above. The running band can now carry THREE end labels
     instead of two, and the lowest one is clamped to the band's floor -- which on the Day
     page is eight pixels above this title. The clearance is guaranteed HERE, in the kit,
     rather than by a constant in one face that the other face would not get. */
  var hTitle = o.hoursTitle || 'MONEY BY HOUR (pp) — solid = as booked';
  if (o.condOn && hTitle.indexOf('outline') < 0) hTitle += ' · outline = under conductor';
  title(ch, LW, Math.max(HT - 8, RB + 26), hTitle);
  var hb = band(ch, 'selhours', HT, HB);
  var hourRows = o.hours || ((B.by_hour || {}).rows || []);
  var hours = pairedBars(hb, hourRows.map(function (h, i) {
    var a = unwrap(h.booked), b = o.condOn ? unwrap(h.conductor) : null;
    return { x0: i * 60, x1: (i + 1) * 60,
             a: (typeof a === 'number' && isFinite(a)) ? a : null,
             b: (typeof b === 'number' && isFinite(b)) ? b : null,
             label: (i < 10 ? '0' : '') + i + ':00' };
  }), { base: (HT + HB) / 2, cap: (HB - HT) / 2, why: ((B.by_hour || {}).read_from || '') });
  /* ── THE GESTURES. This is the half the Models page never had: without it a chart is a
     picture of a day rather than a day you can look into. */
  /* THE WINDOW RIDES THE ADDRESS UNDER THE CALLER'S OWN KEY. Two pages can now show this
     chart at once without one page's zoom moving the other's -- the first drag on the
     Models tape wrote BOTH `win` and `twin` because the key was never passed through. */
  attachAxes(ch, { plot: [Y0, HB], timeAxis: [AX - 6, AX + 10],
                   minSpan: o.minSpan || 5, key: o.winKey || null,
                   onwin: function (w) { if (o.onwin) o.onwin(w); } });
  /* ── THE READOUT ON THE RUNNING BAND. 
     Both lines at ONE minute, side by side, so the reader compares them by looking rather
     than by hovering each in turn and holding two numbers in their head. Every value is a
     STORED point read back through stepAt -- the last take at or before the pointer -- so
     the panel prints a number that is standing there, never one interpolated between two
     takes. Before a line's first take it has not started, and that says NOT YET rather
     than 0.00, which would claim a flat day where there was not yet a day. */
  var HH = o.hh || clock;
  function twinReadout(m) {
    /* ── AT THE CURSOR, AND FOR THE WHOLE DAY. ──
        A running line answers the first only
       the day's total is its END, which the cursor is usually nowhere near — and on a
       windowed chart the line's own last point is not the day's end either. So the total
       comes from `endValue` (the file's row) and the instant from stepAt. */
    var rows = [{ head: HH(m) + '  ·  at the cursor  →  the whole day' }];
    runs.forEach(function (r) {
      var at = stepAt(r.points, m);
      var tot = (r.endValue == null)
        ? ((r.points && r.points.length)
            ? (r.points[r.points.length - 1].cum == null
                 ? r.points[r.points.length - 1].y : r.points[r.points.length - 1].cum)
            : null)
        : r.endValue;
      rows.push({ ink: r.colour, dash: r.dash || null, label: r.label,
                  text: at ? pp(at.v) : 'NOT YET',
                  colour: at ? (at.v >= 0 ? PAL.money : PAL.bleed) : PAL.faint,
                  sub: tot == null ? '—' : pp(tot),
                  subColour: tot == null ? PAL.faint
                                         : (tot >= 0 ? PAL.money : PAL.bleed) });
    });
    /* ── WHEN TWO LINES SIT ON TOP OF EACH OTHER, SAY WHY. ──
       On 20260727 · H050 the baseline and v1.2 are the SAME line: MODEL_TRUTH reads 8.78
       for both because that conductor blocked nothing that day. Two lines drawn exactly
       over each other look like a rendering fault, and a reader has no way to tell that
       from one. Compared on the values already in hand — a predicate, not a new number. */
    var coin = [];
    for (var i = 0; i < runs.length; i++) {
      for (var j = i + 1; j < runs.length; j++) {
        var A2 = stepAt(runs[i].points, m), B2 = stepAt(runs[j].points, m);
        if (A2 && B2 && Math.abs(A2.v - B2.v) < 5e-4) {
          coin.push(runs[i].label + ' = ' + runs[j].label);
        }
      }
    }
    if (coin.length) {
      rows.push({ label: 'same line here', text: coin.join(' · '), colour: PAL.faint });
    }
    return rows;
  }
  crosshair(ch, { plot: [Y0, HB], timeAxisY: AX, valueAxisX: W - R, fmtT: HH,
                  bands: [{ band: rb, unit: 'pp', dp: 2, readout: twinReadout,
                            avoid: function () { return twin.labelZone; } },
                          { band: hb, unit: 'pp', dp: 2 }] });
  if (host) host.append(ch.svg);
  return { svg: ch.svg, ch: ch, res: tape.res, shown: tape.shown, hidden: tape.hidden,
           lanesAll: LO0.all, lanesTook: LO0.took, laneH: LH, lanes: NL,
           twin: twin, hours: hours, win: ch.win, counts: ch.counts };
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   laneOrder -- THE ORDER THE COIN LANES ARE DRAWN IN, AND WHICH OF THEM MAY NEVER BE CUT.

   

   The cut itself is honest -- the lanes that do not fit are counted out loud. WHAT WAS NOT
   honest is WHICH lanes fell off. The sort was `|pp|` alone, and a lane whose money is an
   ABSENCE unwraps to 0, so it sorted level with a lane that made nothing. Measured on
   20260821/H050: the 9-lane cut hid TAO (+1.644 pp over 4 takes) and ONDO (+1.568 pp over
   1) -- money this selection MADE, off the picture -- while ghost-only lanes above them
   kept their slots.

   Lanes now come in two groups and the cut may never bite into the first:
     · TOOK  -- the selection has takes on this coin, ordered by its own money
     · SEEN  -- it took nothing here, ordered by how much there was to pass on

   Both faces call this, so the Day page and the Models page cannot cut differently.
   `B` a dayone_by block -> `{rows, took, all}`.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function laneOrder(B) {
  var all = ((B && B.lanes) || {}).rows || [];
  var took = [], seen = [];
  all.forEach(function (L) {
    var n = unwrap(L.n);
    var has = typeof n === 'number' ? n > 0
            : (n != null && !isWord(L.n) && String(n) !== '0' && String(n) !== '');
    (has ? took : seen).push(L);
  });
  function money(L) {
    var v = unwrap(L.pp);
    return (typeof v === 'number' && isFinite(v)) ? Math.abs(v) : -1;
  }
  took.sort(function (a, b) { return money(b) - money(a); });
  seen.sort(function (a, b) { return ((b.spans || []).length - (a.spans || []).length); });
  return { rows: took.concat(seen), took: took.length, all: took.length + seen.length };
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   condAccount -- THE CONDUCTOR ACCOUNT PANEL (§V1.26).
   

   ONE RENDERER, SO BOTH PAGES SPELL IT ONCE. The clause puts this panel on the Models page
   AND on the Day page's conductor strip; two hand-built panels are two panels that disagree
   the first time one is edited (F7502).

   THE COLOUR IS NEVER THE MESSAGE (F3880). "Green when value > 0, red when value < 0" is
   the clause's shorthand for a claim -- the conductor SEES WHAT THIS SEAT CANNOT, or it is
   charging a REDUNDANCY TAX -- and the claim is printed as a WORD beside every number.
   The owner reads shape and text, not hue, and a panel whose whole meaning is a hue is a
   panel he cannot read.

   THE SUBTRACTION IS THE PRODUCER'S. value_pp = avoided - forfeited is a COLUMN of the
   store, computed once at write time; this draws it. Nothing here differences, rates or
   grades, and the era total is the reader's SUM with its day list on the hover.
   `P` {rows, read_from, value_law, zero_law} · `o` {era, day, title, max}
   ══════════════════════════════════════════════════════════════════════════════════════ */
function condAccount(host, P, o) {
  o = o || {};
  if (!P || P.card) { nothingHere(host, P && P.card, { lead: o.lead }); return null; }
  var rows = (P.rows || []).slice();
  /* the era sum for the same (seat x conductor), keyed once so the row can carry both */
  var E = {};
  ((o.era && o.era.rows) || []).forEach(function (r) {
    E[unwrap(r.seat) + '\u0001' + unwrap(r.conductor)] = r; });
  var merged = rows.map(function (r) {
    var k = unwrap(r.seat) + '\u0001' + unwrap(r.conductor);
    return { d: r, e: E[k] || null };
  });
  /* SORTED SO THE READER SEES WHO IS COMPLETED AND WHO IS TAXED (the clause's own words).
     A sort reorders what the read path gave; it folds nothing. */
  merged.sort(function (a, b) {
    var x = unwrap(a.d.value_pp), y = unwrap(b.d.value_pp);
    if (x == null || y == null) return (x == null) - (y == null);
    return y - x;
  });
  if (o.max) merged = merged.slice(0, o.max);
  /* THE WORD FOR A SIGN, so the meaning survives greyscale. */
  function verdict(v) {
    if (v == null) return null;
    if (v > 0) return { w: 'COMPLETES', ink: PAL.money,
                        why: 'value is POSITIVE: over this population the conductor avoided '
                           + 'more loss than the winners it forfeited. It is seeing '
                           + 'something this seat cannot.' };
    if (v < 0) return { w: 'TAXES', ink: PAL.bleed,
                        why: 'value is NEGATIVE: the winners this conductor killed cost more '
                           + 'than the losses it dodged. That is the REDUNDANCY TAX — the '
                           + 'seat already knew what the conductor is ruling on.' };
    return { w: 'NEITHER', ink: PAL.dim,
             why: 'value is exactly zero. On a seat with no blocks that is the honest '
                + 'answer and not an absence: the conductor watched and ruled on nothing.' };
  }
  function vcell(td, w, dp) {
    var v = unwrap(w);
    var q = verdict(v);
    if (v == null) { td.append(wordChip(isWord(w) ? w : null)); return; }
    var n = el('span'); moneyCell(n, w, dp == null ? 2 : dp);
    td.append(n);
    if (q) {
      var c = el('span', 'tag');
      c.textContent = q.w;
      c.style.borderColor = q.ink; c.style.color = q.ink;
      c.style.marginLeft = '6px'; c.style.cursor = 'help';
      c.title = q.why + '\n\n' + (P.value_law || '');
      td.append(c);
    }
  }
  var box = el('div');
  if (o.title) box.append(el('h3', null, o.title));
  /* ══ §V1.40 · THE ROWS WEAR THEIR LAW, AND THE CHIPS CLEAR THEMSELVES. ════════════
     LOOK-AHEAD rides every row drawn from the v1.3 union until the store is rebuilt under
     B5; TWO-HOMES rides the v1.2 rows until the account is re-cut. Both come from the
     reader as WORDS -- this panel decides neither, and when the reader hands it nothing
     the chip is gone because the condition it named is gone. */
  if (o.chips) {
    var cw = el('div');
    (o.chips || []).forEach(function (c) { if (c) cw.append(wordChip(c)); });
    if (cw.kids ? cw.kids.length : cw.childNodes.length) box.append(cw);
  }
  var lead = el('div', 'ctx');
  lead.textContent = 'value = avoided − forfeited, the store\u2019s own column. '
                   + 'POSITIVE = the conductor sees what the seat cannot; NEGATIVE = the '
                   + 'redundancy tax. The word beside every number says which, so the panel '
                   + 'reads the same in greyscale.'
                   + ((P.has_same_tide && unwrap(P.has_same_tide))
                      ? '  VALUE · SAME-TIDE is the same blocked fires measured against the '
                        + 'pool they fired into (§V1.40) — a second BASE, not a second '
                        + 'population, and the two are never netted.'
                      : '');
  lead.title = (P.value_law || '') + '\n\n' + (P.zero_law || '')
             + (P.two_base_law ? ('\n\n' + P.two_base_law) : '');
  lead.style.cursor = 'help';
  box.append(lead);
  dataTable(box, {
    rows: merged,
    none: { word: 'HAVE', why: 'this day\u2019s account holds no row' },
    noneLead: 'No conductor account for this day.',
    maxH: o.maxH == null ? 420 : o.maxH,
    minW: 1080,   /* §V1.40 added the same-tide column */
    cols: [
      { head: 'SEAT', width: '22%', sort: 'seat', filter: true,
        value: function (r) { return unwrap(r.d.seat); },
        render: function (td, r) { td.textContent = unwrap(r.d.seat); } },
      /* THE UNION NAME IS ONE STRING AND IS PRINTED AS ONE. 'v1.3<THE UNION: v1.2 OR 50/3>'
         is the store's own word for a single construction; splitting it into a label and a
         footnote would show the reader two conductors where the producer wrote one. */
      { head: 'CONDUCTOR', width: '20%', sort: 'cond', filter: true,
        value: function (r) { return unwrap(r.d.conductor); },
        render: function (td, r) {
          td.textContent = unwrap(r.d.conductor);
          td.title = 'the conductor column, VERBATIM. The union string names ONE '
                   + 'construction — the season\u2019s union line and the walk\u2019s v1.3 '
                   + 'are not two things and this page never shows them as two.';
          td.style.cursor = 'help'; } },
      { head: 'BLOCKED', width: '9%', sort: 'nb',
        value: function (r) { return unwrap(r.d.n_blocked); },
        render: function (td, r) {
          var n = unwrap(r.d.n_blocked);
          td.textContent = (n == null ? '—' : String(n));
          td.title = n === 0
            ? 'this conductor blocked NOTHING on this seat today. That is a fact, not an '
              + 'absence — §V1.26 rules it renders as a zero.'
            : 'fires this conductor blocked on this seat, the store\u2019s own count';
          td.style.cursor = 'help'; } },
      { head: 'AVOIDED', width: '12%', sort: 'av',
        value: function (r) { return unwrap(r.d.avoided_pp); },
        render: function (td, r) { moneyCell(td, r.d.avoided_pp, 2); } },
      { head: 'FORFEITED', width: '12%', sort: 'ff',
        value: function (r) { return unwrap(r.d.forfeited_pp); },
        render: function (td, r) { moneyCell(td, r.d.forfeited_pp, 2); } },
      { head: 'VALUE · THIS DAY', width: '13%', sort: 'v',
        value: function (r) { return unwrap(r.d.value_pp); },
        render: function (td, r) { vcell(td, r.d.value_pp); } },
      /* ══ §V1.40 · THE SAME-TIDE BASE, BESIDE THE RAW ONE, BOTH NAMED. ═══════════════
         "COND_VALUE gains value_st (same-tide) beside value_pp when re-cut ... both named,
         per V1.35's two-bases rule. Nothing is hidden; nothing is netted."

         BESIDE, because that is what makes them readable together: `value` asks what this
         seat would have made on the fires the conductor blocked, and `value (same-tide)`
         asks the same question against the POOL those fires sat in -- so a block that
         dodged a loss everything else was also taking scores differently from one that
         dodged a loss nobody else took. TWO READINGS OF ONE POPULATION, not two
         populations: the same blocked fires against two references. Their difference is
         not a third number and this panel does not print one.

         A store cut before the re-cut has no such column, and the cell says so with a word
         rather than a zero -- the column being absent and the value being nothing are
         opposite claims. */
      { head: 'VALUE · SAME-TIDE', width: '13%', sort: 'vst',
        value: function (r) { return unwrap(r.d.value_st_pp); },
        render: function (td, r) {
          var w = r.d.value_st_pp;
          if (!w || unwrap(w) == null) {
            td.textContent = '—';
            td.title = (P.has_same_tide && unwrap(P.has_same_tide))
              ? 'this row carries no same-tide value'
              : 'this day\u2019s account was cut BEFORE §V1.40\u2019s re-cut and has no '
                + '`value_st_pp` column at all. An absent column and a value of nothing are '
                + 'opposite claims, so this is a dash and never a zero.';
            td.style.cursor = 'help';
            return;
          }
          vcell(td, w);
          var pm = unwrap(r.d.pool_mean_book_pp);
          td.title = ((w || {}).fold || '') + '\n\n' + (P.two_base_law || '')
                   + (pm == null ? '' : ('\n\npool mean (book): ' + pm)); } },
      { head: 'VALUE · ERA TO DATE', width: '12%', sort: 've',
        value: function (r) { return r.e ? unwrap(r.e.value_pp) : null; },
        render: function (td, r) {
          if (!r.e) { td.textContent = '—'; return; }
          vcell(td, r.e.value_pp);
          var d = unwrap(r.e.n_days);
          var sp = el('span', 'ctx', '  ' + d + ' d');
          /* THE DAY LIST RIDES ON THE HOVER. A sum nobody can read back to its days is a
             sum nobody can check, and the clause asks for the list by name. */
          sp.title = 'SUM over ' + d + ' day(s): '
                   + (unwrap(r.e.days) || []).join(' ')
                   + '\n\nera ' + unwrap(r.e.era)
                   + '\n' + ((r.e.value_pp || {}).fold || '');
          sp.style.cursor = 'help';
          td.append(sp); } }
    ]
  });
  var src = el('div', 'twt-n');
  src.textContent = 'read from ' + (P.read_from || '')
                  + ((o.era && o.era.read_from) ? ('  ·  era sums from ' + o.era.read_from)
                                                : '');
  box.append(src);
  if (o.era && o.era.fold_law) {
    var fl = el('div', 'twt-n'); fl.textContent = o.era.fold_law; box.append(fl);
  }
  host.append(box);
  return box;
}

function dayTape(ch, B, o) {
  o = o || {};
  var Y0 = o.y0 == null ? 18 : o.y0;
  var LH = o.laneH || 22, NL = o.lanes || 9, LW = o.labelW || 148;
  var hh = o.hh || clock;
  var full = band(ch, o.bandName || 'tapefull', Y0, Y0 + NL * LH);
  /* the storm wash behind everything, from the conductor's own windows. `wash` is an
     OPACITY, not a flag -- passing `true` once made every storm a solid slab that buried
     the positions under it. */
  if (o.condOn && o.storms && o.storms.length) {
    zones(full, o.storms.map(function (e) {
      var hv = String(e.severity || '').toUpperCase() === 'SEVERE';
      return { x0: e.x0, x1: e.x1 == null ? ch.domain[1] : e.x1,
               wash: hv ? 0.10 : 0.06, weight: hv ? 1 : 0.55,
               broken: e.grain === 'MARKET',
               why: 'CONDUCTOR · ' + (e.type || '') + ' · ' + (e.coin || '') + '\n'
                  + hh(e.x0) + (e.x1 == null ? ' · OPEN AT DAY END'
                                             : '–' + hh(e.x1) + ' · ' + (e.end_word || '')) };
    }), {});
  }
  grid(full, { rows: 0, times: true, maxTicks: 9 });
  var LO = laneOrder(B);
  var sorted = LO.rows;
  var shown = sorted.slice(0, NL), hidden = sorted.length - shown.length;
  var res = spanLanes(ch, shown.map(function (L) {
    var nTakenX = null;
    var raw = L.pp, isW = isWord(raw), v = isW ? null : unwrap(raw);
    if (typeof v !== 'number' || !isFinite(v)) v = null;
    /* THE LANE'S MONEY IS POSITIONS-ONCE WHEN THE CALLER HAS IT. Summing the lane's legs
       counts one entry once per strategy that closed it -- not money. */
    if (o.onceBy) {
      var oc = o.onceBy[unwrap(L.coin)];
      v = oc ? oc.pp : null;
      nTakenX = oc ? oc.n : 0;
    }
    if (o.exitBy) {
      var xv = null, xn = 0;
      (L.spans || []).forEach(function (q) {
        var g = o.exitBy[q.pid];
        if (g && typeof g.net_pp === 'number') { xv = (xv || 0) + g.net_pp; xn++; }
      });
      v = xv; nTakenX = xn;
    }
    var nTaken = (o.exitBy && typeof nTakenX === 'number') ? nTakenX : unwrap(L.n);
    /* ══ A LANE COUNT THAT IS AN ABSENCE IS A WORD, NOT AN OBJECT. (§V1.41, fixed in the
       KIT because it is the kit's bug -- rule 2: a bug worked around in one face is a bug
       every other face still has.)
       CAUGHT IN THE PIXELS 20260906: a caller handed `n` as an absence card, `unwrap`
       returned the card itself, and `String(L.sub)` printed `[object Object]` straight
       onto the glass, overlapping the value beside it. Every absence on this page already
       wears one of four words; the lane count had no path to render one, so it rendered
       the box. `isWord` is the same test the value beside it has always used. */
    var nIsW = isWord(L.n) || isWord(nTaken);
    if (nIsW) nTaken = null;
    var tookNone = (!nIsW && (nTaken === 0 || nTaken === '0'));
    return {
      label: unwrap(L.coin),
      sub: nIsW ? ((isWord(L.n) ? L.n : nTaken) || {}).word || '—' : nTaken,
      subWhy: nIsW ? ((isWord(L.n) ? L.n.why : '') || '') : '',
      value: tookNone ? '— none' : (v == null ? (isW ? raw.word : '—') : pp(v)),
      valueWhy: tookNone
        ? 'this selection took no position on this coin today. The faint spans on this lane '
          + 'are the ones it saw and passed on — nothing is owed, and nothing is missing.'
        : (isW ? (raw.why || '') : ''),
      valueNum: v == null ? 0 : v,
      spans: (L.spans || []).map(function (sp) {
        /* ── THE EXIT SEAT MOVES THE END OF THE SPAN. ──
           
           `exitBy[pid].exit_minute` is minutes AFTER ENTRY, so the end is the trade's own
           entry minute plus it — this places a stored offset and computes no clock time.
           A trade the book could NOT price keeps its entry-side span, is drawn FAINT, and
           is counted in the caption: never redrawn at a minute nobody wrote down. */
        var xr = o.exitBy ? o.exitBy[sp.pid] : null;
        var xEnd = null, xNet = null, xWhy = '', xWord = null, xKind = null;
        /* ══ THE MARK IS READ, NOT ADDED (contract V1.17, UIM68). ═══════════════════════
           WHAT STOOD HERE ADDED: `xEnd = sp.x0 + xr.exit_minute`, with a comment calling it
           "a stored offset, not a clock time". IT WAS AN ADDITION and the read path had
           already refused to make the same one in Python, in as many words. Two lanes, one
           rule, and only one of them was keeping it.
           The producer now writes `exit_minute_of_day` -- an ABSOLUTE minute of the day, at
           the (entry seat × exit seat × position) grain -- and it arrives on the span as
           `xend`. So the end of a bar is a CELL, and switching either selector redraws it
           from the file.
           A NAMED end (PAST-MIDNIGHT) is NOT drawn: the entry mark stands, the word prints,
           and nothing is wrapped onto a clock it does not belong to. */
        if (sp.xend != null || sp.xend_word) {
          xEnd = (typeof sp.xend === 'number') ? sp.xend : null;
          xNet = (typeof sp.xpp === 'number') ? sp.xpp : null;
          xWord = sp.xend_word || null;
          xKind = sp.xreason_kind || null;
          /* TWO WORDS THAT MUST NOT LOOK ALIKE (V1.17a, JOB 7). REF-RUN is a seat that had
             minutes here and cut none -- a DECISION to hold. REF-RUN<NO-ELIGIBLE-MINUTE> is
             a seat that never had a minute on this trade -- NOT a decision. Rendering a
             non-event as a decision is a lie about what a model did. */
          var kindSays = (xKind === 'REF_RUN_HELD')
                ? 'HELD BY DECISION — this seat had eligible minutes on this trade and cut '
                  + 'none of them, so the declared reference exit ran out.'
              : (xKind === 'REF_RUN_NEVER_ASKED')
                ? 'NEVER ASKED — this seat had no eligible minute on this trade, so it did '
                  + 'not decline to act: it never got to. The declared policy ran out and '
                  + 'that is the outcome, but it is NOT a decision this model made.'
              : '';
          xWhy = '\n\n' + (o.exitName || sp.xseat || 'exit model') + ': '
               + (xNet == null ? '—' : pp(xNet))
               + ' · ' + (sp.xreason || '')
               + (typeof sp.xhold === 'number' ? (' · held ' + sp.xhold + ' min') : '')
               + (xEnd != null
                    ? ('\nends ' + hh(xEnd) + ' — READ from exit_minute_of_day, the '
                       + 'producer\'s own absolute minute for this (entry × exit × trade).')
                    : ('\nEND NOT DRAWN — ' + xWord + '. The mark is a named absence, so '
                       + 'the entry side stands alone: it is never invented and never '
                       + 'replaced by the book\'s own exit.'))
               + (kindSays ? ('\n\n' + kindSays) : '')
               + (o.exitWords ? ('\n' + o.exitWords) : '');
        } else if (o.exitBy) {
          /* THE OLDER CROWNED-RULE OVERLAY. Its store keeps ELAPSED minutes from entry, so
             its mark is STILL not placed on the day clock -- the money, the reason and the
             holding time print and the span keeps its book end. That refusal is unchanged;
             what changed is that the OTHER path no longer needs it. */
          if (xr && typeof xr.net_pp === 'number') {
            xNet = xr.net_pp;
            xWhy = '\n\n' + (o.exitName || 'exit rule') + ': ' + pp(xr.net_pp)
                 + ' · ' + xr.exit_reason
                 + (typeof xr.exit_minute === 'number'
                      ? (' after ' + xr.exit_minute + ' min')
                      : '')
                 + '\n\nITS END IS NOT MOVED: this store keeps minutes ELAPSED FROM ENTRY, '
                 + 'not a minute of the day, so placing it would be entry + elapsed — the '
                 + 'addition the counting carve-out bans. The trade\'s own book end is drawn.'
                 + (o.exitWords ? ('\n' + o.exitWords) : '');
          } else {
            xWhy = '\n\nthe exit book has no row for this position under '
                 + (o.exitName || 'this rule') + ' — the entry-side span is kept and this '
                 + 'one is counted as unjoined, never redrawn at a minute nobody wrote down.';
          }
        }
        /* ══ §V1.29 · THE END VALUE IS REPAINTED; THE END MINUTE IS NOT. ══════════════
           "each drawn trade's end value becomes `realized` for that position (the trade bar
           shows the policy string on hover)."

           VALUE, NOT MINUTE, AND THE DIFFERENCE IS THE WHOLE CARE. PPX_TRADES carries
           (model, position_id, policy, realized) and NO minute of any kind -- so there is
           nothing to place a mark from, and placing one would mean inventing it. The bar
           keeps the book's own start and end, exactly as the crowned-rule overlay directly
           above keeps them for the same reason, and only the MONEY moves.

           A POSITION THIS MODEL DID NOT PRICE KEEPS THE BOOK'S NUMBER and says so on the
           hover: §V1.29 rules it "stays at the book settle and is counted", and a bar that
           silently kept the book value while its neighbours were repainted would be the
           one thing a reader could not see. `pxOn` is the caller's, set only when the READ
           PATH actually applied a repaint -- the glass never decides that from the shape of
           a value. */
        var pxNet = null, pxWhy = '', pxEnd = null;
        if (o.pxOn) {
          if (typeof sp.pol_exit_pp === 'number') {
            pxNet = sp.pol_exit_pp;
            /* ══ §V1.30 · AND NOW THE END MOVES TOO. ═══════════════════════════════════
               "each drawn trade bar ends at the store's exit_minute with the store's
               realized". Until REPAINT1 landed this morning the comment here said the
               opposite -- "this store carries no minute of any kind" -- and it was true:
               the refusal was right and the debt was the producer's. All three stores now
               write an ABSOLUTE day-clock minute, so the end of a bar is a CELL and this
               reads it. `pol_exit_m` is that cell; `pol_exit_m_word` is the producer's own
               name where it wrote one instead (past midnight, a lifted ruler column), and
               a NAMED end is NOT DRAWN -- the entry side stands and the word prints, the
               same law V1.17a keeps for JOINT_TRADES' own named ends. */
            if (typeof sp.pol_exit_m === 'number') pxEnd = sp.pol_exit_m;
            pxWhy = '\n\n' + (o.pxName || 'overlay') + ': ' + pp(pxNet)
                  + (sp.pol_pick ? ('\n  policy  ' + sp.pol_pick) : '')
                  + (sp.pol_exit_why ? ('\n  left because  ' + sp.pol_exit_why) : '')
                  + (pxEnd != null
                       ? ('\n  ends ' + hh(pxEnd) + '  (the book ended it ' + hh(sp.x1)
                          + ')')
                       : ('\n  END NOT DRAWN — ' + (sp.pol_exit_m_word || 'no minute')
                          + '. The entry side stands alone: a bar is never wrapped onto a '
                          + 'clock it does not belong to.'))
                  + '\n  the book settled this position at ' + pp(sp.net)
                  + '\n\nREAD from the overlay\u2019s own per-trade store — `realized` '
                  + 'and `exit_minute`, both cells. Nothing here is priced or placed.'
                  + '\n\nTHIS IS THE POSITION\u2019S PRICE, AND A POSITION CAN BE SEVERAL '
                  + 'BARS. The store is cut per position_id; the tape draws LEGS, so every '
                  + 'leg of this position wears the same number. It is one outcome shown '
                  + 'several times, never several outcomes — which is why the line beneath '
                  + 'and the lane\u2019s own figure are POSITIONS ONCE and nothing on this '
                  + 'page adds these bars up.';
          } else {
            pxWhy = '\n\n' + (o.pxName || 'PPX') + ' PRICED NO ROW FOR THIS POSITION.\n'
                  + 'It keeps the book\u2019s settle (' + pp(sp.net) + ') and is counted in '
                  + 'the “not priced by PPX” chip — held, never dropped, and never quietly '
                  + 'shown as if the study had priced it.';
          }
        }
        return {
          /* THE COIN RIDES WITH THE SPAN. A caller that wants to open the clicked leg
             needs to know which tape it is on, and the lane is the only place that knows. */
          x0: sp.x0,
          x1: (xEnd != null ? xEnd : (pxEnd != null ? pxEnd : sp.x1)),
          up: sp.up,
          net: (xNet != null ? xNet : (pxNet != null ? pxNet : sp.net)),
          /* the word where an overlay named its end instead of writing one */
          _pxEndWord: (o.pxOn && pxNet != null && pxEnd == null)
                        ? (sp.pol_exit_m_word || null) : null,
          /* the bar wears a mark when it is NOT repainted while its neighbours are -- a
             word, never a hue alone (F3880). */
          _pxHeld: !!(o.pxOn && pxNet == null),
          fid: sp.fid, coin: unwrap(L.coin),
          pid: sp.pid,
          ghost: !!sp.ghost || (!!o.exitBy && !xr && !sp.ghost ? false : !!sp.ghost),
          _unjoined: !!(o.exitBy && !xr && sp.xend == null && !sp.xend_word),
          _reason: (sp.xreason || (xr ? xr.exit_reason : null)),
          /* the NAMED end rides so the lane can print the word where the bar stops short */
          _endWord: xWord, _endKind: xKind,
          blocked: !!(o.condOn && (sp.blocked ||
                     (o.blockBy && o.blockBy[sp.pid]))),
          /* WHICH conductor blocked it, so the mark can differ by SHAPE. Without this the
             two versions draw the same dashed outline and "both" is a picture that cannot
             be read back apart. */
          blockedBy: (o.condOn && o.blockBy) ? o.blockBy[sp.pid] : null,
          endMark: (sp.xreason || ((o.exitBy && xr) ? (xr.exit_reason || '') : null)),
          /* UIM72: the take-law code, drawn ONLY when the caller is showing all three laws.
             The reader passes `lawMarks:true`; the READER built the string, so the glass
             never works out which laws took a trade from the shape of a value. */
          lawMark: o.lawMarks ? (sp.law_mark || null) : null,
          /* §V1.25: how many stall acts landed on this position. The READER counted them. */
          nActs: (sp.n_acts || 0),
          acts: (sp.acts || []),
          label: (sp.up ? GLYPH.up + ' LONG ' : GLYPH.down + ' SHORT ') + unwrap(L.coin)
               + '  ' + hh(sp.x0) + '→'
               + (xEnd != null ? hh(xEnd)
                    : (xWord ? xWord
                       : (pxEnd != null ? hh(pxEnd) : hh(sp.x1)))) + '  '
               + pp(xNet != null ? xNet : (pxNet != null ? pxNet : sp.net))
               + (sp.xreason ? ('  ·  ' + sp.xreason)
                             : (xr ? ('  ·  ' + xr.exit_reason) : ''))
               + (o.pxOn ? (pxNet != null ? ('  ·  ' + (sp.pol_pick || (o.pxName || 'PPX')))
                                          : '  ·  AT THE BOOK') : '')
               + (sp.family ? ('  ·  ' + sp.family) : ''),
          why: ((sp.n_acts && (sp.acts || []).length)
                  ? ('STALL ACTS \u2691 ' + sp.n_acts + ' on this position\n'
                     + (sp.acts || []).map(function (a) {
                         return '  ' + a.ev + ' at +' + a.m_elapsed
                              + 'm from entry  \u00b7  cut ' + pp(a.cut_delta)
                              + '  \u00b7  tighten ' + pp(a.tighten_delta); }).join('\n')
                     + '\nBoth faces shown, never added. The minute is ELAPSED FROM ENTRY, '
                     + 'so no mark is on the day clock.\n\n')
                  : '')
             + (o.lawMarks && sp.law_mark
                  ? ('TAKE LAWS · ' + sp.law_mark
                     + ((sp.laws && sp.laws.length)
                          ? ('  (' + sp.laws.join(' + ') + ')')
                          : '  (no law took this position)')
                     + '\nO = OWN · K = TOPK · P = P060 · \u00b7 = this law did not take it.'
                     + '\nThree DECLARED columns of the same FLEET row — never added.\n')
                  : '')
             + (sp.exit_word ? ('book exit ' + sp.exit_word + '\n') : '')
             + (o.condOn && sp.blocked
                  ? ('CONDUCTOR BLOCK · ' + (sp.reason || '') + ' · posture '
                     + (sp.posture || ''))
                  : (o.condOn ? 'CONDUCTOR PASS' : ''))
             + xWhy
             + pxWhy
             + '\n' + (((B && B.lanes) || {}).read_from || '')
        };
      })
    };
  }), { y0: Y0, laneH: LH, labelW: LW, onpick: o.onpick });
  timeAxis(ch, { y: o.axisY == null ? Y0 + NL * LH + 14 : o.axisY, tickY: Y0 + NL * LH });
  if (hidden > 0) {
    note(ch, ch.W - ch.R - 4, Y0 - 5,
         shown.length + ' of ' + sorted.length + ' coins · ' + hidden + ' not drawn',
         { anchor: 'end', small: true,
           why: 'THE ' + hidden + ' COINS NOT DRAWN: '
              + sorted.slice(NL).map(function (L) { return unwrap(L.coin); }).join(' ')
              + '\n\nLanes come in two groups and the cut may never bite into the first: '
              + 'the ' + LO.took + ' coins this selection TOOK something on, by their own '
              + 'money, then the ' + (LO.all - LO.took) + ' it only SAW and passed on, by '
              + 'how much there was to pass on. So nothing hidden here is money this '
              + 'selection made.\n\nThe coins dial under the chart draws every lane.' });
  }
  return { res: res, shown: shown.length, hidden: hidden, band: full };
}

function eventsTable(host, D, o) {
  o = o || {};
  D = D || {};
  var rows = D.rows || [];
  return dataTable(host, {
    title: o.title,
    rows: rows,
    none: D.none_word || { word: 'HAVE', why: 'no scheduled events on this day' },
    noneLead: 'No scheduled events on this day.',
    head: o.head,
    cols: [
      { head: 'TIME (UTC)', width: '13%', render: function (td, r) { timeCell(td, r.time); } },
      { head: 'TYPE', width: '17%', render: function (td, r) { put(td, r.type); } },
      { head: 'EVENT', wrap: true, render: function (td, r) { put(td, r.name); } },
      { head: 'SOURCE', width: '13%', render: function (td, r) { put(td, r.source); } },
      { head: 'SCOPE', width: '9%', render: function (td, r) { put(td, r.scope); } }
    ],
    foot: o.foot !== undefined ? o.foot : eventsFoot(D)
  });
}

function newsTable(host, D, o) {
  o = o || {};
  D = D || {};
  var rows = D.rows || [];
  return dataTable(host, {
    title: o.title,
    rows: rows,
    none: D.none_word || { word: 'HAVE', why: 'no news captured for this day' },
    noneLead: 'No news captured for this day.',
    head: o.head,
    cols: [
      { head: 'TIME (UTC)', width: '13%', render: function (td, r) { timeCell(td, r.time); } },
      { head: 'MEANING', width: '11%', render: function (td, r) { put(td, r.meaning); } },
      { head: 'HEADLINE', wrap: true, render: function (td, r) {
          var t = unwrap(r.title);
          if (r.url) {
            var a = el('a'); a.href = r.url; a.target = '_blank'; a.rel = 'noopener';
            a.textContent = t || '—';
            a.style.color = 'inherit'; a.style.textDecoration = 'none';
            a.title = r.url;
            a.onmouseenter = function () { a.style.textDecoration = 'underline'; };
            a.onmouseleave = function () { a.style.textDecoration = 'none'; };
            td.append(a);
          } else { put(td, r.title); }
        } },
      { head: 'CARRIED BY', width: '24%', render: function (td, r) {
          carriers(td, r.carriers, r.n_outlets, r.outlets); } },
      { head: 'SOURCE', width: '11%', render: function (td, r) { put(td, r.source); } }
    ],
    foot: o.foot !== undefined ? o.foot : newsFoot(D)
  });
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   utcTime -- AN EXCHANGE SECOND, PRINTED AS THE TIME LAW SAYS: UTC, ALWAYS.
   Added 20261001 by the UI lane (LANE_PROMPT_UI_20261001 STEP 1, the record days). The record
   stamps a fire by its epoch second (IDENTITY t = 1789863516.0, a pid SUI|1789863516|SHORT) and
   a reader needs the clock. This is a FORMAT of the stored second, never a new number: no
   rounding beyond the millisecond the second carries, and no local zone (toISOString is UTC by
   definition), so a page can never print Berlin time beside a UTC store. A value that is not a
   finite number is handed back AS STORED, so a WORD<reason> stays a word and a blank stays blank.
   o.date prefixes the YYYY-MM-DD; o.ms keeps the milliseconds. Takes a wrapped value too.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function utcTime(t, o) {
  o = o || {};
  var v = unwrap(t);
  if (v == null || v === '') return '';
  var n = Number(v);
  if (!isFinite(n)) return String(v);
  var s = new Date(n * 1000).toISOString();
  var hms = s.slice(11, o.ms ? 23 : 19);
  return o.date ? (s.slice(0, 10) + ' ' + hms) : hms;
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   THE TEST BED'S CARD, IN THE KIT (UI lane, 20261001; LANE_PROMPT_UI_20261001 STEP 2, contract
   V1.43). Two shapes a test-bed fire needs and no face had: the 14-LINE MARKET CARD (a group's
   code read as a line of fifths, member by member) and the 239-WORD FIFTH STRIP (every market
   word's fifth on the window a dial picks). Both PRINT DIGITS THE STORE WROTE, by position: no
   digit is re-cut, averaged or collapsed (E1_GROUPS_V1.tsv: "a group is read as a line of fifths,
   member by member, never collapsed to one number"). F3880: the digit IS the glyph -- the shade
   beside it is one hue at five strengths, so a greyscale screenshot reads the same. G3: a missing
   state is '-' on a dashed cell with its sentence on hover, never a blank.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function _fifthInk(n) {
  /* one hue (the palette's tape: the store of record's own ink, NOT the money blue) at five strengths; presentation only */
  var h = String(PAL.tape || '#9fb2cf').replace('#', '');
  if (h.length === 3) h = h.split('').map(function (x) { return x + x; }).join('');
  var r = parseInt(h.slice(0, 2), 16), g = parseInt(h.slice(2, 4), 16), b = parseInt(h.slice(4, 6), 16);
  var a = [0, 0.16, 0.30, 0.46, 0.64, 0.85][n] || 0;
  return 'rgba(' + r + ',' + g + ',' + b + ',' + a + ')';
}
function _fifthCell(d, title) {
  var c = el('span', null, d);
  var n = Number(d);
  var on = (d !== '-' && d !== '' && n >= 1);
  if (n > 5) n = 5;
  c.style.cssText = 'display:inline-block;min-width:17px;height:17px;line-height:17px;text-align:center;'
    + 'margin:0 2px 2px 0;border-radius:3px;font:11px ui-monospace,Menlo,monospace;'
    + (on ? ('background:' + _fifthInk(n) + ';color:' + PAL.ink)
          : ('color:' + PAL.faint + ';border:1px dashed ' + PAL.line));
  c.title = title;
  return c;
}
function marketCard(host, o) {
  o = o || {};
  var box = el('div', 'mcard');
  var t = el('table');
  t.style.cssText = 'border-collapse:collapse';
  (o.lines || []).forEach(function (ln) {
    var tr = el('tr');
    var th = el('td', null, ln.group);
    th.style.cssText = 'color:' + PAL.dim + ';white-space:nowrap;padding:1px 12px 1px 0;font-size:11.5px';
    tr.append(th);
    var td = el('td');
    td.style.cssText = 'padding:1px 10px 1px 0';
    if (isWord(ln.code)) {
      td.append(wordChip(ln.code));
    } else {
      var s = String(unwrap(ln.code) == null ? '' : unwrap(ln.code));
      var mem = ln.members || [];
      /* A DIGIT IS NAMED BY ITS MEMBER ONLY WHEN THE READ PATH SAYS THE TWO LINE UP
         (members_named): a code shorter than its group skipped members the store does not
         name, and laying it on the member list by position would put a reading under the
         wrong measure's name. Then the digits print bare, and the reason rides beside them. */
      var named = ln.members_named !== false && s.length === mem.length;
      s.split('').forEach(function (d, i) {
        var m = named ? mem[i] : null;
        var what = (d === '-' ? 'no state: under the window\'s floor of fires, or no value at the fire'
          : 'digit ' + d + ': the fifth on the window (1 lowest .. 5 highest), or, for a measure with six values or fewer, the value\'s index');
        var title = (m ? (m.short + '  (' + m.stem + ')\n' + m.says + '\n') : 'position ' + (i + 1) + ' of the stored code (member not named by the store)\n')
          + what + '\n\n' + (o.window ? o.window + '\n' : '') + 'from ' + (ln.code.read_from || '');
        td.append(_fifthCell(d, title));
      });
      if (!named) {
        var w = ln.members_note ? wordChip(ln.members_note) : el('span', null, '△ ' + s.length + ' digits, ' + mem.length + ' members');
        w.style.marginLeft = '6px';
        td.append(w);
      }
    }
    tr.append(td);
    var tl = el('td');
    tl.style.cssText = 'font-size:11px;white-space:nowrap';
    if (isWord(ln.level)) tl.append(wordChip(ln.level));
    else put(tl, ln.level);
    tr.append(tl);
    t.append(tr);
  });
  box.append(t);
  if (host) host.append(box);
  return box;
}
function fifthStrip(host, o) {
  o = o || {};
  var box = el('div', 'fstrip');
  var wi = (o.windows || []).indexOf(Number(o.win));
  if (wi < 0) {
    box.append(wordChip({ word: 'ABSENT', show: 'NO-WINDOW<' + o.win + '>',
                          why: 'the store cuts its fifths on the windows ' + (o.windows || []).join(', ') + ' days only',
                          read_from: o.read_from || '' }));
    if (host) host.append(box);
    return box;
  }
  var groups = [], by = {};
  (o.words || []).forEach(function (w, i) {
    var pre = String(w).indexOf('.') > 0 ? String(w).split('.')[0] : '(no prefix)';
    if (!by[pre]) { by[pre] = []; groups.push(pre); }
    by[pre].push(i);
  });
  groups.forEach(function (pre) {
    var row = el('div');
    row.style.cssText = 'display:flex;align-items:flex-start;margin:2px 0';
    var lab = el('div', null, pre);
    lab.style.cssText = 'width:64px;flex:none;color:' + PAL.faint + ';font-size:10.5px;padding-top:2px';
    var cells = el('div');
    cells.style.cssText = 'display:flex;flex-wrap:wrap';
    by[pre].forEach(function (i) {
      var st = (o.state || [])[i] || [];
      var v = st[wi];
      var d = (v > 0) ? String(v) : '-';          /* 0 = no state; 1..5 a fifth; a larger digit is a value index, printed as stored */
      cells.append(_fifthCell(d, o.words[i] + '\n' + (d === '-' ? 'no state on this window' : 'digit ' + d + ': the fifth (1 lowest .. 5 highest), or the value\'s index for a word with few values')
        + ' on the ' + o.win + '-day window' + '\nfrom ' + (o.read_from || '') + '::state[fire, ' + i + ', ' + wi + ']'));
    });
    row.append(lab, cells);
    box.append(row);
  });
  if (host) host.append(box);
  return box;
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   rangeBand -- A STORED RANGE, SHADED: the area between two series a store wrote (p25 and p75
   of E2_CURVE_PATH, contract V1.47: "a band (p25 to p75) with the median line; the UI never
   computes a percentile"). Added 20261001 by the UI lane (STEP 2, E2). It PLACES the two
   stored edges and fills between them; it never derives an edge, and a minute where either
   edge is missing BREAKS the band (one polygon per unbroken run), exactly as line() breaks.
   `lo`, `hi`: point lists {x, y} in x order, the same x on both. o: {why, colour, opacity}.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function rangeBand(bd, lo, hi, o) {
  o = o || {};
  var ch = bd.ch, runs = [], cur = [], drawn = 0;
  var byX = {};
  (hi || []).forEach(function (p) { byX[p.x] = p.y; });
  (lo || []).forEach(function (p) {
    var h = byX[p.x];
    if (p.y == null || h == null || p.x < ch.win[0] - 1 || p.x > ch.win[1] + 1) {
      if (cur.length) { runs.push(cur); cur = []; }
      return;
    }
    cur.push({ x: p.x, lo: p.y, hi: h });
  });
  if (cur.length) runs.push(cur);
  runs.forEach(function (r) {
    var top = r.map(function (q) { return ch.X(q.x).toFixed(1) + ',' + bd.Y(q.hi).toFixed(1); });
    var bot = r.slice().reverse().map(function (q) { return ch.X(q.x).toFixed(1) + ',' + bd.Y(q.lo).toFixed(1); });
    var pg = svgEl('polygon', { points: top.concat(bot).join(' '), fill: o.colour || PAL.tape,
                                opacity: o.opacity == null ? '.22' : String(o.opacity), stroke: 'none' });
    why(pg, o.why); ch.clip(pg, 'rangeband'); drawn += r.length;
  });
  return { drawn: drawn, runs: runs.length };
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   registerTable -- A REGISTER OF THE TEST BED, AS A TABLE (UI lane, 20261001, STEP 2). The bed's
   registers arrive from the read path as {read_from, cols, rows (lists of strings), notes}: the
   store's own columns in its own order. Every face of the bed prints them the same way, so the way
   lives here: each cell verbatim with `file::column[key=value]` on hover; the store's leading '#'
   lines and the row and column counts above the table (a cut a reader cannot see reads as the
   whole); an empty cell is a BLANK chip, unless the caller names the store's own rule for that
   column in `o.blank` (e.g. V1.47's pick_reason "on the k = 0 row"), which then prints instead.
   Sorting and filtering are dataTable's own (selection, never arithmetic).
   o: {title, key, filters:[cols], only:[cols], onkey(value), maxH, minW, sortKey, sortDir, blank:{col: fn(row)->sentence|null}}
   ══════════════════════════════════════════════════════════════════════════════════════ */
function registerTable(host, t, o) {
  o = o || {};
  if (!t || isWord(t)) return notDrawn(host, t, { title: o.title || 'REGISTER', note: 'nothing is drawn in its place' });
  var ki = t.cols.indexOf(o.key || 'pid');
  var wrapCols = o.wrap || [];
  var mono = 'font-family:ui-monospace,Menlo,monospace;font-size:11.5px';
  var cols = t.cols.map(function (c, i) {
    var col = { head: c, sort: c, width: (o.widths || {})[c],
      value: function (r) { var v = r[i]; var n = Number(v); return (v !== '' && v != null && isFinite(n)) ? n : (v == null ? null : v); },
      render: function (td, r) {
        var v = r[i];
        var at = 'from ' + (t.read_from || '') + '::' + c + (ki >= 0 ? '[' + t.cols[ki] + '=' + r[ki] + ']' : '');
        if (o.onkey && i === ki) {
          var a = el('span', null, v); a.style.cssText = mono + ';cursor:pointer;text-decoration:underline;text-decoration-style:dotted';
          a.onclick = function () { o.onkey(v); }; td.append(a); td.title = at; return;
        }
        if (v === '' || v == null) {
          var rule = o.blank && o.blank[c] ? o.blank[c](r) : null;
          if (rule) { td.textContent = '·'; td.style.color = PAL.faint; td.title = rule + '\n' + at; return; }
          td.append(wordChip({ word: 'ABSENT', show: 'BLANK', why: 'the register wrote an empty cell', read_from: t.read_from }));
          return;
        }
        td.textContent = v; td.style.cssText = mono; td.title = (String(v).length > 20 ? v + '\n' : '') + at;
        if (wrapCols.indexOf(c) >= 0) td.classList.add('wrap');
      } };
    if ((o.filters || []).indexOf(c) >= 0 || (o.preset && Object.prototype.hasOwnProperty.call(o.preset, c))) { col.filter = true; col.filterValue = function (r) { return r[i]; }; }
    return col;
  });
  if (o.only) cols = o.only.map(function (c) { return cols[t.cols.indexOf(c)]; }).filter(Boolean);
  var head = [];
  (t.notes || []).forEach(function (n) { var d = el('div', null, n); d.style.cssText = 'color:' + PAL.dim + ';font-size:11.5px;word-break:break-word;overflow-wrap:anywhere'; head.push(d); });
  var cnt = el('div', null, (t.rows || []).length + ' rows, ' + t.cols.length + ' columns' + (o.only ? ' (' + cols.length + ' shown)' : '') + ', as stored: ' + (t.read_from || ''));
  cnt.style.cssText = 'color:' + PAL.dim + ';font-size:11.5px;word-break:break-word;overflow-wrap:anywhere';
  head.push(cnt);
  return dataTable(host, { title: o.title || '', head: head, rows: t.rows || [], cols: cols, maxH: o.maxH || 460, minW: o.minW,
    sortKey: o.sortKey, sortDir: o.sortDir || 1, filters: o.preset ? Object.assign({}, o.preset) : {},
    none: { word: 'ABSENT', why: 'the register holds no row', read_from: t.read_from } });
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   fireTrail -- ONE FIRE, WHERE IT SITS IN EVERY STORE, IN THE ORDER THE PROGRAMME BUILDS THEM.
   Added 20261001 by the UI lane (LANE_PROMPT_UI_20261001 s2). The read path (u2_read.fire_trail) looks the
   fire's pid up in each store the contract names -- layer 0 the record, the judge's cell proof
   of the day, layer 1 readings, layer 2 grades, the bed's E1 read, E2 codes, the E2 gate's week
   file, E3 labels -- and
   hands each step as the row found (with the row's own fd, as_of and known_at, as stored) or
   the store's absence word. This draws the steps left to right: ✓ on a solid edge for a row
   found (a link to the page that shows it), △ on a dashed edge with the store's own word for a
   store without the row (F3880: the glyph carries it, the colour only agrees). The step of the
   page the reader is on is marked and is not a link. Nothing is counted or joined: two stores
   that disagree on a fire's day each print their own. A known_at that is an exchange second
   prints in UTC (utcTime), its stored value on hover. o: {here: a step key, or a list of them}
   ══════════════════════════════════════════════════════════════════════════════════════ */
function _trailWhen(w) {
  var v = unwrap(w);
  var n = Number(v);
  /* an exchange second (10 digits) prints as UTC; anything else (a day, a word) prints as stored */
  return (v !== '' && v != null && isFinite(n) && n >= 1e9 && n < 1e11) ? utcTime(n, { date: true }) + ' UTC'
    : String(v == null ? '' : v);
}
function fireTrail(host, trail, o) {
  o = o || {};
  var here = [].concat(o.here || []);
  var box = el('div', 'ftrail');
  box.style.cssText = 'display:flex;flex-wrap:wrap;align-items:stretch;gap:4px;margin:6px 0 12px 0';
  if (!trail || isWord(trail) || !trail.steps) {
    box.append(wordChip(isWord(trail) ? trail : { word: 'ABSENT', why: 'the payload carries no trail for this fire', read_from: '' }));
    if (host) host.append(box);
    return box;
  }
  var lead = el('span', null, 'THIS FIRE IN EVERY STORE');
  lead.style.cssText = 'align-self:center;font-size:10.5px;letter-spacing:.06em;color:' + PAL.faint + ';margin-right:6px';
  lead.title = 'pid ' + (trail.pid || '') + ': its row in each store the contract names, in build order (u2_read.fire_trail)';
  box.append(lead);
  trail.steps.forEach(function (s, i) {
    if (i) { var ar = el('span', null, '›'); ar.style.cssText = 'align-self:center;color:' + PAL.faint; box.append(ar); }
    var found = !!(s.at && !isWord(s.at));
    var on = here.indexOf(s.step) >= 0;
    var link = found && s.href && !on;
    var c = el(link ? 'a' : 'span');
    if (link) c.href = s.href;
    c.style.cssText = 'display:inline-flex;flex-direction:column;gap:2px;padding:4px 9px;border-radius:6px;text-decoration:none;'
      + 'border:1px ' + (found ? 'solid ' : 'dashed ') + (on ? PAL.ink : (found ? PAL.line : PAL.mark)) + ';'
      + (on ? 'background:' + PAL.soft + ';' : '') + (link ? 'cursor:pointer;' : '');
    var top = el('span', null, (found ? '✓ ' : '△ ') + s.label + (on ? ' · this page' : ''));
    top.style.cssText = 'font-size:11.5px;white-space:nowrap;color:' + (found ? PAL.ink : PAL.mark);
    c.append(top);
    var sub = el('span');
    sub.style.cssText = 'font-size:10.5px;white-space:nowrap;color:' + PAL.dim;
    var tip = [];
    if (found) {
      var bits = [];
      if (s.fd) bits.push('fd ' + unwrap(s.fd));
      if (s.week) bits.push('week ' + unwrap(s.week));
      if (s.as_of) bits.push('as of ' + unwrap(s.as_of));
      if (s.known_at) bits.push('known ' + _trailWhen(s.known_at));
      sub.textContent = bits.length ? bits.join(' · ') : 'row found';
      tip.push('the row of this fire: ' + (s.at.read_from || ''));
      ['fd', 'week', 'as_of', 'known_at'].forEach(function (k) {
        if (s[k]) tip.push(k + ' = ' + unwrap(s[k]) + '  (from ' + (s[k].read_from || '') + ')'); });
      if (link) tip.push('click: the page that shows it');
    } else {
      var wc = wordChip(s.at);   /* the store's own word, compact: it wraps inside its step, never widens the page */
      wc.style.cssText += ';font-size:10.5px;white-space:normal;display:inline-block;max-width:300px;line-height:1.35';
      sub.style.whiteSpace = 'normal';
      sub.append(wc);
      if (s.at && s.at.why) tip.push(s.at.why);
      if (s.at && s.at.read_from) tip.push('from ' + s.at.read_from);
    }
    if (s.day) tip.push('the day looked up: ' + unwrap(s.day) + ' (' + (s.day.read_from || '') + ')');
    c.append(sub);
    c.title = tip.join('\n');
    box.append(c);
  });
  if (host) host.append(box);
  return box;
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   tagStrip -- A WORD PER STORED ROW, AS TAGS OVER THE MINUTE AXIS (added 20261005, the UI lane; contract V1.50 PRINT:
   "The kinds word and tag, and every shape producer ..., are NEVER charts: one tag strip per metric over the same minute
   axis, the word of each minute as a tag, runs of one word merged into one tag, the minute range on hover").
   `points` are {x, w} in x order: w the stored word or value, printed AS STORED; null or '' where there is nothing to print
   (no row, or a row this strip does not carry). Consecutive rows with the SAME word are one tag; another word, a null, or a
   missing row (x more than o.step past the last) ends the run: a run is never bridged, the same law line() keeps. A tag is
   as wide as its rows; its word prints inside when it fits and always rides its hover with the clock range (UTC, the day's
   own minutes) and the number of rows it merges (a display count, named so). F3880: the WORD carries the fact; the tint
   only agrees with it, and a word wears the same tint on every strip (one of the series inks, picked by the word's own
   letters, never by its rank). o.hatch draws a run hatched in the gate amber (an EMPTY run, the producer's reason as its
   word); o.dashed draws it as a dashed outline (a stale run). Only the window's runs are drawn.
   o: {step, why, hatch, dashed, ink}. Returns {drawn, runs, rows}.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function _tagInk(w) {
  var s = String(w), h = 0;
  for (var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 9973;
  return SERIES[h % SERIES.length].ink;
}
function tagStrip(bd, points, o) {
  o = o || {};
  var ch = bd.ch, stp = o.step || 1, runs = [], cur = null, rows = 0;
  (points || []).forEach(function (p) {
    if (p.w == null || p.w === '') { if (cur) { runs.push(cur); cur = null; } return; }
    var w = String(p.w);
    rows++;
    if (cur && cur.w === w && p.x - cur.x1 <= stp + 1e-9) { cur.x1 = p.x; cur.n++; return; }
    if (cur) runs.push(cur);
    cur = { w: w, x0: p.x, x1: p.x, n: 1 };
  });
  if (cur) runs.push(cur);
  var drawn = 0, top = bd.y0 + 1, hgt = Math.max(3, bd.y1 - bd.y0 - 2);
  runs.forEach(function (r) {
    if (r.x1 + stp < ch.win[0] || r.x0 > ch.win[1]) return;
    var xa = Math.max(ch.L, ch.X(r.x0)), xb = Math.min(ch.W - ch.R, ch.X(r.x1 + stp));
    var wd = Math.max(1, xb - xa), ink = o.ink || _tagInk(r.w);
    var g = svgEl('g');
    var rc = svgEl('rect', { x: xa.toFixed(1), y: top, width: wd.toFixed(1), height: hgt, rx: 2 });
    if (o.hatch) { rc.setAttribute('fill', ch.hatch13); rc.setAttribute('stroke', PAL.mark); rc.setAttribute('stroke-width', '.7'); }
    else if (o.dashed) { rc.setAttribute('fill', 'none'); rc.setAttribute('stroke', PAL.dim);
                         rc.setAttribute('stroke-width', '.9'); rc.setAttribute('stroke-dasharray', '3 2'); }
    else { rc.setAttribute('fill', ink); rc.setAttribute('fill-opacity', '.30'); rc.setAttribute('stroke', ink);
           rc.setAttribute('stroke-width', '.7'); }
    g.append(rc);
    /* the word inside when it fits (10px text, about 6px a character), never cut into a fragment that reads as another word */
    if (wd >= r.w.length * 6 + 6) {
      g.append(svgText({ x: (xa + 3).toFixed(1), y: (top + hgt / 2 + 3.5).toFixed(1), fill: PAL.ink,
                         style: 'font:10px ui-monospace,Menlo,monospace' }, r.w));
    }
    why(g, o.why, r.w + '\n' + clock(r.x0) + '–' + clockEnd(Math.ceil(r.x1 + stp)) + ' UTC · ' + r.n +
        ' stored row(s) with this word in a row, merged into one tag (a display count)');
    ch.clip(g, 'tag');
    drawn++;
  });
  return { drawn: drawn, runs: runs.length, rows: rows };
}
/* ══════════════════════════════════════════════════════════════════════════════════════
   streamStrip -- IS EVERY STREAM ALIVE, EVERY MINUTE: THIN ROWS UNDER THE PRICE (added 20261006, the UI lane, round 4; the
   and open choice 1 = A, "own strip row"; UI_DATA_INTERFACE_V2.md section 6.1, THE STRIP). One thin row
   per item, drawn INTO the caller's frame at o.y on the frame's own time axis, window and zoom. The caller hands each row its
   RUNS, every one already stored rows of one stored word (a missing minute ends a run, never bridged) with its CLASS, the
   caller's reading of the word: 'calm' (a quiet fill: the state that needs no eye), 'muted' (a mid fill), 'alarm' (the mark
   ink, solid, its word printed inside when the run is wide enough), 'empty' (hatched in the gate amber: its reason rides the
   hover), 'other' (a dim fill). F3880: the class is carried by brightness and texture, never by hue alone, and every run's hover
   says its word, its minutes in UTC and its row count (a display count). A title (o.title) and a legend in plain words
   (o.legend) sit on one line above the rows; each row's name sits in the gutter (laneLabel). o.card, a word card, prints its
   word and reason on that line instead of rows. Called with ch null it draws nothing and returns the height it takes, so the
   caller lays out its frame from the same numbers. rows: [{key, label, why, runs: [{x0, x1, n, cls, word, why}]}];
   o: {y, rowH, gap, title, legend, card, step} -> {y, drawn}.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function streamStrip(ch, rows, o) {
  o = o || {};
  var RH = o.rowH || 8, GAP = o.gap == null ? 2 : o.gap, stp = o.step || 1, y = o.y || 0;
  var TH = (o.title || o.card) ? 15 : 0, LG = (o.legend && !o.card) ? 13 : 0;
  var H = TH + (o.card ? 2 : (rows || []).length * (RH + GAP)) + LG + 8;
  if (!ch) return { y: y + H, drawn: 0 };
  var drawn = 0;
  if (o.card) {
    ch.add(svgText({ x: ch.L, y: y + 10, fill: PAL.dim, style: 'font:10.5px sans-serif' },
                   (o.title ? o.title + ' · ' : '') + (o.card.show || o.card.word || '') + ': ' + (o.card.why || '')), 'striptitle');
    return { y: y + H, drawn: 0 };
  }
  if (o.title) ch.add(svgText({ x: ch.L, y: y + 10, fill: PAL.ink, style: 'font:11px sans-serif;font-weight:600' }, o.title), 'striptitle');
  var yy = y + TH;
  (rows || []).forEach(function (r) {
    /* the row's name in the gutter, an 8.5 px face so a 9-character name fits it (laneLabel's 9.5 px cut the long ones) */
    ch.add(svgText({ x: ch.L - 4, y: yy + RH - 0.5, 'text-anchor': 'end', fill: PAL.faint, style: 'font:8.5px sans-serif' },
                   r.label), 'lanelabel');
    (r.runs || []).forEach(function (u) {
      if (u.x1 + stp < ch.win[0] || u.x0 > ch.win[1]) return;
      var xa = Math.max(ch.L, ch.X(u.x0)), xb = Math.min(ch.W - ch.R, ch.X(u.x1 + stp)), wd = Math.max(1, xb - xa);
      var g = svgEl('g'), rc = svgEl('rect', { x: xa.toFixed(1), y: yy, width: wd.toFixed(1), height: RH, rx: 1 });
      if (u.cls === 'calm') { rc.setAttribute('fill', PAL.line); }
      else if (u.cls === 'muted') { rc.setAttribute('fill', PAL.faint); }
      else if (u.cls === 'alarm') { rc.setAttribute('fill', PAL.mark); }
      else if (u.cls === 'empty') { rc.setAttribute('fill', ch.hatch13); rc.setAttribute('stroke', PAL.mark); rc.setAttribute('stroke-width', '.6'); }
      else { rc.setAttribute('fill', PAL.dim); rc.setAttribute('fill-opacity', '.45'); }
      g.append(rc);
      if (u.cls === 'alarm' && u.word && RH >= 8 && wd >= String(u.word).length * 5 + 4) {
        g.append(svgText({ x: (xa + 2).toFixed(1), y: (yy + RH - 1.5).toFixed(1), fill: PAL.page,
                           style: 'font:bold 7.5px ui-monospace,monospace' }, u.word));
      }
      why(g, r.why, (u.why || u.word || '') + '\n' + clock(u.x0) + '–' + clockEnd(Math.ceil(u.x1 + stp)) + ' UTC · ' +
          (u.n || 1) + ' stored row(s) with this word in a row (a display count)');
      ch.clip(g, 'strip');
      drawn++;
    });
    yy += RH + GAP;
  });
  /* the legend on its own line under the rows: on a narrow page it never runs over the title */
  if (LG) ch.add(svgText({ x: ch.L, y: yy + 9, fill: PAL.dim, style: 'font:9.5px sans-serif' }, o.legend), 'striplegend');
  return { y: y + H, drawn: drawn };
}
/* ══════════════════════════════════════════════════════════════════════════════════════
   stepRuns -- A COUNT HOLDS, THEN JUMPS, AND A MISSING VALUE BREAKS IT (added 20261005, the UI lane; contract V1.50 PRINT:
   "counts as steps" and "an empty value breaks its line ... never a line drawn across"). step() is the running-total shape
   and carries its level across the whole window from a start of 0, which is right for money and wrong for a count with
   EMPTY minutes. Here: one path per unbroken run; each stored row holds its level until the next row (the run's last row
   holds for o.step, its own minute), then jumps; a null y ends the run, and a row more than o.step after the last starts a
   new run, never bridged. One dot per stored row when the window is open enough, as line() does.
   o: {step, colour, width, dash, why, dots, dotAt, dotR}. Returns {drawn, segments}.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function stepRuns(bd, points, o) {
  o = o || {};
  var ch = bd.ch, stp = o.step || 1, runs = [], cur = [], last = null, drawn = 0;
  var lo = ch.win[0] - stp, hi = ch.win[1] + stp;
  var dotsOn = o.dots !== false && ch.pxPer() >= (o.dotAt || 9);
  (points || []).forEach(function (pt) {
    if (pt.x < lo || pt.x > hi || pt.y == null) { if (cur.length) runs.push(cur); cur = []; last = null; return; }
    if (last != null && pt.x - last > stp + 1e-9) { if (cur.length) runs.push(cur); cur = []; }
    cur.push(pt); last = pt.x;
  });
  if (cur.length) runs.push(cur);
  runs.forEach(function (r) {
    var d = '';
    r.forEach(function (pt, i) {
      var x = ch.X(pt.x).toFixed(1), y = bd.Y(pt.y).toFixed(1);
      if (i === 0) d = 'M' + x + ',' + y;
      else d += ' L' + x + ',' + bd.Y(r[i - 1].y).toFixed(1) + ' L' + x + ',' + y;
      drawn++;
    });
    var lp = r[r.length - 1];
    d += ' L' + ch.X(lp.x + stp).toFixed(1) + ',' + bd.Y(lp.y).toFixed(1);
    var pa = svgEl('path', { d: d, fill: 'none', stroke: o.colour || PAL.tape,
                             'stroke-width': o.width || (dotsOn ? 1.7 : 1.4), 'stroke-dasharray': o.dash || null });
    why(pa, o.why); ch.clip(pa, 'steprun');
    if (dotsOn) {
      r.forEach(function (pt) {
        if (pt.x < ch.win[0] - 1 || pt.x > ch.win[1] + 1) return;
        ch.clip(svgEl('circle', { cx: ch.X(pt.x), cy: bd.Y(pt.y), r: o.dotR || 1.8, fill: o.colour || PAL.tape }), 'dot');
      });
    }
  });
  return { drawn: drawn, segments: runs.length };
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   seriesBands -- STORED SERIES, ONE BAND PER SCALE GROUP, STACKED ON THE CHART'S OWN TIME AXIS (added 20261005, the UI lane;
   contract V1.50 RIDER 2: "one band per scale group stacked under the price, every band sharing the price chart's x axis, hover
   reading every picked line at the same minute; words, tags and every SHAPE_* producer as tag strips under the bands").
   It draws INTO the caller's frame, so every band shares that frame's window, zoom and gestures, and one crosshair can cross
   them all: it returns the bands for the crosshair's rulers and rows(m) for its readout.
   `groups` [{key, title, unit, why, items}] in the order to stack, from o.y down. An item: {label, short (its lane's name in
   the gutter; label when absent), draw: 'line'|'steps'|'tags', pts:[{x,y}] (y null = no number at that row), ink:{ink,dash},
   why, words:[{x,w}] (a tag item's stored words), lanes:{empt, stal, odd} ([{x,w}] each: the EMPTY rows with the producer's
   reason, the stale rows, a stored value that is not a number), at(m) -> {text, glyph} (the row at minute m, as stored)}.
   Per group: its title; a band of o.bandH whose ruler is the min and max of the stored numbers inside the window (the two
   folds extent() permits), or o.vscale[key] when the reader dragged it; the grid; a zero rule when the ruler crosses 0; one
   line() per 'line' item and one stepRuns() per 'steps' item, each in its own ink and dash; the value labels with the unit.
   Under the band, one named lane per item that has EMPTY, stale or not-a-number rows (tagStrip: the reason hatched, ◌ STALE
   dashed, △ as stored). A group of 'tags' items draws one named tag strip per item and no band. Nothing is computed: every
   point is a stored row, every word a stored word. With `ch` null nothing is drawn and only the height is measured, so a
   caller can size its frame first (the layout is this one function's, never a second copy in a face).
   o: {y, bandH, laneH, tagH, gap, titleH, vscale}. Returns {y (the bottom of the last thing drawn), bands:[{band, unit, key}],
   rows(m)}.
   ══════════════════════════════════════════════════════════════════════════════════════ */
/* AMENDED 20261005 (the UI lane, the combined Day tab): o.atLabel prints, at the right of each group's title row, the stored
   value of its items at a minute (item.at(m).text, with the group's unit); the returned show(m) moves it, null meaning the
   window's last minute. One band per metric is a group of one item. Without atLabel nothing changes. */
function seriesBands(ch, groups, o) {
  o = o || {};
  var y = o.y || 0, BH = o.bandH || 84, LH = o.laneH || 11, TGH = o.tagH || 16, GAP = o.gap == null ? 8 : o.gap;
  var TH = o.titleH == null ? 14 : o.titleH, all = [], bands = [], vals = [];
  /* V2.116: o.valueBelow (a phone) prints a chart's value on its own line under its title, right-aligned, instead of beside it:
     beside it, on a narrow chart, the value ran over the title. The caller gives the room with o.titleH (28 holds both lines). */
  var VB = !!o.valueBelow;
  function any(a) { return (a || []).some(function (p) { return p.w != null && p.w !== ''; }); }
  /* AMENDED 20261006 (the UI lane, round 15): with o.reorder(key, beforeKey)
     a group's grip or title, pressed and moved, shows a dashed line between charts where it would land; the release calls
     o.reorder with its key and the key of the group it now stands before (null: the end). The press never starts the pan; a
     press without a move (4 px) changes nothing; the click that follows a drag is swallowed, so the pin stays. */
  var blocks = [];
  function grip(node, key) {
    node.addEventListener('pointerdown', function (ev) {
      if (ev.button !== 0) return;
      ev.stopPropagation();
      ev.preventDefault();
      var from = -1, mark = null, to = -1, moved = false, y0 = _pt(ch, ev).y, box = null, into = -1;
      blocks.forEach(function (b, i) { if (b.key === key) from = i; });
      if (from < 0) return;
      function mv(e2) {
        var yy = _pt(ch, e2).y, k = 0;
        if (!moved && Math.abs(yy - y0) < 4) return;
        moved = true;
        document.body.style.cursor = 'grabbing';
        var onto = -1;
        for (var i = 0; i < blocks.length; i++) {
          var bh = blocks[i].y1 - blocks[i].y0;
          if (o.merge && i !== from && yy > blocks[i].y0 + bh * 0.3 && yy < blocks[i].y1 - bh * 0.3) onto = i;
          if (yy > (blocks[i].y0 + blocks[i].y1) / 2) k = i + 1;
        }
        if (!mark) {
          mark = svgEl('line', { x1: 0, x2: ch.W - ch.R, stroke: PAL.ink, 'stroke-width': 2, 'stroke-dasharray': '6 3' });
          ch.svg.appendChild(mark);
        }
        if (!box && o.merge) {           // round 17: over the middle of another chart, a box: drop to join it
          box = svgEl('rect', { x: 2, width: ch.W - ch.R - 2, fill: PAL.ink, 'fill-opacity': 0.07, stroke: PAL.ink,
                                'stroke-width': 1.5, 'stroke-dasharray': '4 3', rx: 4 });
          ch.svg.appendChild(box);
        }
        if (onto >= 0) {
          box.setAttribute('y', blocks[onto].y0 - 3);
          box.setAttribute('height', blocks[onto].y1 - blocks[onto].y0 + 6);
          box.style.display = '';
          mark.style.display = 'none';
          into = onto;
          to = -1;
        } else {
          var ly = k < blocks.length ? blocks[k].y0 - 4 : blocks[blocks.length - 1].y1 + 4;
          mark.setAttribute('y1', ly);
          mark.setAttribute('y2', ly);
          mark.style.display = '';
          if (box) box.style.display = 'none';
          into = -1;
          to = k;
        }
      }
      function up() {
        window.removeEventListener('pointermove', mv);
        window.removeEventListener('pointerup', up);
        window.removeEventListener('pointercancel', up);
        document.body.style.cursor = '';
        if (mark && mark.parentNode) mark.parentNode.removeChild(mark);
        if (box && box.parentNode) box.parentNode.removeChild(box);
        if (!moved) return;
        var sw = function (e3) { e3.stopImmediatePropagation(); e3.stopPropagation(); };
        ch.svg.addEventListener('click', sw, true);
        setTimeout(function () { ch.svg.removeEventListener('click', sw, true); }, 0);
        if (into >= 0) { o.merge(key, blocks[into].key); return; }
        if (to < 0 || to === from || to === from + 1) return;
        o.reorder(key, to < blocks.length ? blocks[to].key : null);
      }
      window.addEventListener('pointermove', mv);
      window.addEventListener('pointerup', up);
      window.addEventListener('pointercancel', up);
    });
  }
  (groups || []).forEach(function (g) {
    var items = g.items || [];
    if (!items.length) return;
    y += GAP;
    var gy0 = y;                                   // round 15: where this group's block starts (its title row)
    var tagsOnly = items.every(function (it) { return it.draw === 'tags'; });
    /* AMENDED 20261006 (the UI lane, round 10): a band of two or more drawn lines keys each one on a row under its title (a
       stroke in the line's ink and dash, then its name: item.legend, else short, else label, in the same ink) and prints each
       line's value in that line's ink; a band of one line draws as before */
    var kits = items.filter(function (it) { return it.draw !== 'tags' && !it.quiet; }), keyed = !tagsOnly && kits.length > 1;
    if (ch) {
      /* with atLabel the title leaves room for the value printed at the right of its row: a long title is cut with an
         ellipsis on the glass (a format), its whole text kept in its hover */
      var full = g.title || g.key, cut = full;
      if (o.atLabel) {
        var maxC = Math.max(16, Math.floor((ch.W - ch.R - ch.L - (VB ? 4 : 190)) / 6.9));
        if (full.length > maxC) cut = full.slice(0, maxC - 1) + '…';
      }
      /* AMENDED 20261006 (the UI lane, NAUTILUS): the title's text in a tspan, so show(m) can cut it to end before the value;
         with atLabel its whole text always in its hover */
      var t = svgText({ x: ch.L, y: y + 10, fill: PAL.ink, style: 'font:11px sans-serif;font-weight:600' }, ''), tt = svgEl('tspan', {});
      tt.textContent = cut;
      t.appendChild(tt);
      if (g.why || cut !== full || o.atLabel) why(t, (cut !== full || o.atLabel ? full + '\n' : '') + (g.why || ''));
      ch.add(t, 'bandtitle');
      if (o.reorder && g.move !== false) {         // round 15: the grip, and the title, move the chart
        var hd = svgText({ x: ch.L - 6, y: y + 11, 'text-anchor': 'end', fill: PAL.dim, style: 'font:13px sans-serif;cursor:grab' }, '⠿');
        why(hd, 'drag to move this chart up or down');
        ch.add(hd, 'bandgrip');
        t.style.cursor = 'grab';
        grip(hd, g.key);
        grip(t, g.key);
        if (o.remove) {                                 /* 7 Oct 2026, the owner: one click takes the chart off, under the grip */
          var rm = svgText({ x: VB ? ch.L - 22 : ch.L - 6, y: VB ? y + 11 : y + 26, 'text-anchor': 'end', fill: PAL.dim, style: 'font:13px sans-serif;cursor:pointer' }, '\u2715');
          why(rm, 'remove this chart');
          rm.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
          rm.addEventListener('click', function (e) { e.stopPropagation(); o.remove(g.key); });
          ch.add(rm, 'bandremove');
        }
      }
      if (o.atLabel) {
        var vt = svgText({ x: ch.W - ch.R - 4, y: y + (VB ? 24 : 10), fill: PAL.ink, 'text-anchor': 'end',
                           style: 'font:11.5px ui-monospace,monospace;font-weight:600' }, '');
        if (g.why) why(vt, g.why);
        ch.add(vt, 'bandvalue');
        vals.push({ el: vt, items: items, unit: g.unit || '', keyed: keyed, tt: tt, full: full, cut0: cut });
      }
    }
    y += TH;
    if (keyed) {
      if (ch) {
        var kx = ch.L, kmax = ch.W - ch.R - 8;
        kits.forEach(function (it, ki) {
          if (kx > kmax) return;
          var ink = (it.ink && it.ink.ink) || PAL.ink, lab = String(it.legend || it.short || it.label || ''), wd = 20 + lab.length * 6.2;
          if (ki && kx + wd > kmax) {
            ch.add(svgText({ x: kx, y: y + 9, fill: PAL.dim, style: 'font:10.5px sans-serif' }, '+' + (kits.length - ki) + ' more'), 'bandkey');
            kx = kmax + 1;
            return;
          }
          ch.add(svgEl('line', { x1: kx, y1: y + 5.5, x2: kx + 14, y2: y + 5.5, stroke: ink, 'stroke-width': 2,
                                 'stroke-dasharray': (it.ink && it.ink.dash) || null }), 'bandkey');
          var kt = svgText({ x: kx + 18, y: y + 9, fill: ink, style: 'font:10.5px sans-serif' }, lab);
          why(kt, it.why || lab);
          ch.add(kt, 'bandkey');
          kx += wd + 12;
        });
      }
      y += (o.keyH == null ? 13 : o.keyH);
    }
    if (!tagsOnly) {
      if (ch) {
        var bd = band(ch, 'sb:' + g.key, y, y + BH);
        var vis = [];
        items.forEach(function (it) {
          if (it.draw === 'tags') return;
          (it.pts || []).forEach(function (p) {
            if (p.y != null && p.x >= ch.win[0] - 1 && p.x <= ch.win[1] + 1) vis.push(p.y); });
        });
        var vs = o.vscale && o.vscale[g.key];
        var ex = vs || extent(vis);
        if (ex[0] == null) {
          scale(bd, 0, 1, 0);
          absentBand(bd, { word: 'ABSENT', why: 'no stored number of this group inside the window: its rows here are EMPTY ' +
                           '(the reasons print in the lanes below) or outside the window' });
        } else {
          scale(bd, ex[0], ex[1], vs ? 0 : 0.08);
          var gr = grid(bd, { rows: 3 });
          if (bd.lo < 0 && bd.hi > 0) zeroRule(bd, 0);
          items.forEach(function (it) {
            if (it.draw === 'tags') return;
            var lo = { colour: it.ink && it.ink.ink, dash: it.ink && it.ink.dash, why: it.why };
            if (it.draw === 'steps') stepRuns(bd, it.pts, lo); else line(bd, it.pts, lo);
          });
          /* the labels' decimals follow the gridlines' own step, so two gridlines never print the same number (a funding
             rate of 1e-4 printed 0.0001 twice at the kit's default of 4); a format, never a value */
          var stp = (gr.values.length > 1) ? Math.abs(gr.values[1] - gr.values[0]) : Math.abs(bd.hi - bd.lo);
          var dp = stp > 0 ? Math.max(0, Math.min(10, Math.ceil(-Math.log(stp) / Math.LN10 + 1e-9))) : 2;
          valueScale(bd, { ticks: gr.values, name: g.unit || '', dp: dp, compact: true });   // round 11: 1M, 500k
        }
        bands.push({ band: bd, unit: g.unit || '', key: g.key });
      }
      y += BH;
    }
    items.forEach(function (it) {
      var L = it.lanes || {}, tag = it.draw === 'tags';
      var e = any(L.empt), s = any(L.stal), d = !tag && any(L.odd), fr = !tag && (it.fifthRuns || []).length > 0;
      if (!tag && !e && !s && !d && !fr) { all.push(it); return; }
      /* ONE LANE FOR WHAT A ROW HOLDS INSTEAD OF A NUMBER (its word, its EMPTY reason, a value that is not a number: never two
         at one minute), and a SECOND lane for the stale mark when the item has one, so a stale EMPTY minute shows both words
         side by side and never one printed over the other. */
      var lanes = [[tag ? TGH : LH, function (lb) {
        if (tag) tagStrip(lb, it.words, { why: it.why });
        if (e) tagStrip(lb, L.empt, { hatch: true, why: it.why });
        if (d) tagStrip(lb, L.odd, { why: it.why });
      }]];
      if (!tag && !e && !d) lanes = [];
      if (s) lanes.push([LH, function (lb) { tagStrip(lb, L.stal, { dashed: true, why: it.why }); }]);
      /* AMENDED 20261006 (the UI lane, round 13): item.fifthRuns [{x0, x1, f, why}] draw a lane of their own under the item's
         lanes: each run of minutes x0 to x1 in one fifth f (1 to 5, the sign kept) a fill in the item's ink, the darker the
         higher (fifths 1 and 2 none, 3 0.15, 4 0.5, 5 0.95: the top two stand out), its hover the run's why; the lane's name
         item.fifthLabel */
      if (fr) lanes.push([LH, function (lb) {
        var ink = (it.ink && it.ink.ink) || PAL.ink, OP = [0, 0, 0, 0.15, 0.5, 0.95];
        it.fifthRuns.forEach(function (r) {
          var op = OP[Math.abs(r.f)] || 0;
          if (!op || r.x1 + 1 < ch.win[0] || r.x0 > ch.win[1]) return;
          var xa = ch.X(Math.max(r.x0, ch.win[0])), xb = ch.X(Math.min(r.x1 + 1, ch.win[1]));
          var rc = svgEl('rect', { x: xa, y: lb.y0, width: Math.max(1, xb - xa), height: lb.y1 - lb.y0, fill: ink, 'fill-opacity': op });
          why(rc, r.why || ('fifth ' + r.f));
          ch.add(rc, 'flane');
        });
      }, it.fifthLabel]);
      lanes.forEach(function (q, qi) {
        y += 2;
        if (ch) {
          var lb = band(ch, 'sl:' + g.key + ':' + all.length + ':' + qi, y, y + q[0]);
          laneLabel(ch, lb, q[2] || it.short || it.label);
          q[1](lb);
        }
        y += q[0];
      });
      all.push(it);
    });
    blocks.push({ key: g.key, y0: gy0, y1: y });   // round 15: the group's block, for the drop line
  });
  /* AMENDED 20261006 (the UI lane, NAUTILUS):
     atLabel the title gives way to the value printed at the right of its row. The title stays as drawn while the value leaves
     it room; when the value needs more (its width at 6.9 px a character, 11.5 px monospace), the title is cut to end 12 px
     before it, with an ellipsis, never under 8 characters. A format of the title, never of a value. */
  function fitTitle(v) {
    if (!ch || !v.tt) return;
    /* V2.116: the value has its own line, the whole chart wide; a value longer than that is drawn narrower (squeezed), never cut off */
    if (VB) {
      v.tt.textContent = v.cut0;
      var avail = ch.W - ch.R - 8;
      v.el.removeAttribute('textLength'); v.el.removeAttribute('lengthAdjust');
      if (String(v.el.textContent || '').length * 6.9 > avail) { v.el.setAttribute('textLength', avail); v.el.setAttribute('lengthAdjust', 'spacingAndGlyphs'); }
      return;
    }
    var room = Math.floor((ch.W - ch.R - 4 - ch.L - String(v.el.textContent || '').length * 6.9 - 12) / 6.9);
    var n = Math.max(8, Math.min(v.cut0.length, room));
    v.tt.textContent = n >= v.cut0.length ? v.cut0 : v.full.slice(0, n - 1) + '…';
  }
  return {
    y: y, bands: bands,
    show: function (m) {
      var mm = (m == null && ch) ? Math.max(ch.domain[0], Math.min(ch.domain[1] - 1, Math.ceil(ch.win[1]) - 1)) : m;
      vals.forEach(function (v) {
        if (v.keyed) {                      // AMENDED 20261006 (round 10): each line's value in its own ink
          v.el.textContent = '';
          v.items.filter(function (it) { return !it.quiet; }).forEach(function (it, i) {
            var r = it.at ? (it.at(mm) || {}) : {}, ts = svgEl('tspan', { fill: (it.ink && it.ink.ink) || PAL.ink });
            ts.textContent = (i ? '  ·  ' : '') + (r.glyph ? r.glyph + ' ' : '') + (r.text == null ? 'no value' : r.text);
            v.el.appendChild(ts);
          });
          if (v.unit) { var tu = svgEl('tspan', {}); tu.textContent = '  ' + v.unit; v.el.appendChild(tu); }
          fitTitle(v);
          return;
        }
        var parts = v.items.filter(function (it) { return !it.quiet; }).map(function (it) {
          var r = it.at ? (it.at(mm) || {}) : {};
          return (r.glyph ? r.glyph + ' ' : '') + (r.text == null ? 'no value' : r.text); });
        v.el.textContent = parts.join('  ·  ') + (v.unit ? '  ' + v.unit : '');
        fitTitle(v);
      });
      return mm;
    },
    rows: function (m) {
      return all.filter(function (it) { return !it.quiet; }).map(function (it) {
        var r = it.at ? (it.at(m) || {}) : {};
        return { ink: it.ink && it.ink.ink, dash: it.ink && it.ink.dash, label: it.label,
                 text: r.text == null ? '—' : r.text, glyph: r.glyph || '' };
      });
    }
  };
}


/* ══════════════════════════════════════════════════════════════════════════════════════
   prefSave / prefRead: ONE PLACE A FACE REMEMBERS A CHOICE IN THIS BROWSER (added 20261005, the UI lane; for the Day
   tab: pinned metrics). addrSave keeps the CURRENT view on the address, shareable; this keeps the
   reader's own lasting choices (the named sets of pinned metrics) in the browser's storage, under 'u2c.' + key, as JSON.
   Storage can be refused (a private window, a full disk): a read then answers its default and a save does nothing, and the
   page draws exactly as without it. Never a store of record: nothing a check reads comes from here.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function prefSave(key, value) {
  try {
    if (value == null) localStorage.removeItem('u2c.' + key);
    else localStorage.setItem('u2c.' + key, JSON.stringify(value));
    return true;
  } catch (e) { return false; }
}
function prefRead(key, dflt) {
  try {
    var s = localStorage.getItem('u2c.' + key);
    return s == null ? dflt : JSON.parse(s);
  } catch (e) { return dflt; }
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   pickTree: EVERY METRIC IN ONE TREE, FAMILY, PRODUCER, METRIC (added 20261005, the UI lane).
   A narrowing box over a tree of three levels: a family row (its key, a hint, its counts), its producers (their key and
   name), and under an open producer its metrics, one row each: a PIN button (the swatch of its line when pinned, + when not)
   and the NAME button (its name and its words) that LOOKS at it without pinning. Only open producers draw their rows, so a
   tree of 7,000 metrics draws a few dozen buttons at a time. Narrowing keeps a metric when every typed word is inside its
   `hay` (the caller's lower-case words for it) and opens what holds a match; the order is always the caller's. The tree
   never fetches and never pins on its own: onpin(value) and onlook(value) tell the caller, who answers with set({chosen,
   inks, looking}) so the box keeps what is typed in it. Folding and unfolding is reported through onopen({f, p}).
   o: {families: [{key, hint, why, producers: [{key, label, why, items: [{value, name, words, why, hay}]}]}], chosen, inks
   {value: {ink, dash}}, looking, open {f, p}, filter, label, placeholder, maxH, onpin, onlook, onopen} -> {el, set(state)}.
   AMENDED 20261005: a family's hint, a
   producer's name and a metric's words wrap onto more lines and are never cut; each row aligns on its first line.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function pickTree(host, o) {
  o = o || {};
  var fams = o.families || [], chosen = (o.chosen || []).slice(), inks = o.inks || {}, looking = o.looking || null;
  var openF = {}, openP = {};
  Object.keys((o.open || {}).f || {}).forEach(function (k) { openF[k] = !!o.open.f[k]; });
  Object.keys((o.open || {}).p || {}).forEach(function (k) { openP[k] = !!o.open.p[k]; });
  var wrap = el('div', 'ptree');
  if (o.label) wrap.append(el('div', 'ptree-l', o.label));
  var inp = el('input', 'ptree-q');
  inp.type = 'search';
  inp.placeholder = o.placeholder || 'narrow the tree';
  inp.setAttribute('aria-label', o.placeholder || 'narrow the tree');
  inp.value = o.filter || '';
  var list = el('div', 'ptree-list');
  if (o.maxH) list.style.maxHeight = (typeof o.maxH === 'number' ? o.maxH + 'px' : o.maxH);
  wrap.append(inp, list);
  function words() { return inp.value.trim().toLowerCase().split(/\s+/).filter(Boolean); }
  function holds(it, tk) {
    var h = it.hay || String((it.name || '') + ' ' + (it.words || '') + ' ' + (it.why || '')).toLowerCase();
    for (var i = 0; i < tk.length; i++) { if (h.indexOf(tk[i]) < 0) return false; }
    return true;
  }
  function told() { if (o.onopen) o.onopen({ f: openF, p: openP }); }
  function paint() {
    var keep = list.scrollTop;
    list.textContent = '';
    var tk = words();
    fams.forEach(function (fa) {
      var nAll = 0, nShow = 0, nOn = 0, rows = [];
      (fa.producers || []).forEach(function (pr) {
        var its = pr.items || [];
        var shown = tk.length ? its.filter(function (it) { return holds(it, tk); }) : its;
        var on = its.filter(function (it) { return chosen.indexOf(it.value) >= 0; }).length;
        nAll += its.length; nShow += shown.length; nOn += on;
        if (!tk.length || shown.length) rows.push({ pr: pr, shown: shown, on: on, all: its.length });
      });
      if (tk.length && !nShow) return;
      var fOpen = tk.length ? true : !!openF[fa.key];
      var fb = el('button', 'ptree-f' + (fOpen ? ' open' : ''));
      fb.type = 'button';
      fb.setAttribute('aria-expanded', fOpen ? 'true' : 'false');
      fb.append(el('span', 'ptree-c', fOpen ? '▾' : '▸'), el('span', 'ptree-k', fa.key), el('span', 'ptree-h', fa.hint || ''),
                el('span', 'ptree-n', tk.length ? nShow + ' match' : (nOn ? nOn + ' of ' : '') + nAll));
      fb.title = (fa.why || '') + '\n' + (fa.producers || []).length + ' producers · ' + nAll + ' metrics' + (nOn ? ' · ' + nOn + ' pinned' : '');
      fb.onclick = function () { openF[fa.key] = !fOpen; told(); paint(); };
      list.append(fb);
      if (!fOpen) return;
      rows.forEach(function (x) {
        var pr = x.pr, pOpen = tk.length ? true : !!openP[pr.key];
        var pb = el('button', 'ptree-p' + (pOpen ? ' open' : ''));
        pb.type = 'button';
        pb.setAttribute('aria-expanded', pOpen ? 'true' : 'false');
        pb.append(el('span', 'ptree-c', pOpen ? '▾' : '▸'), el('span', 'ptree-k', pr.key), el('span', 'ptree-h', pr.label || ''),
                  el('span', 'ptree-n', tk.length ? x.shown.length + ' match' : (x.on ? x.on + ' of ' : '') + x.all));
        pb.title = (pr.why || '') + '\n' + x.all + ' metrics' + (x.on ? ' · ' + x.on + ' pinned' : '');
        pb.onclick = function () { openP[pr.key] = !pOpen; told(); paint(); };
        list.append(pb);
        if (!pOpen) return;
        /* AMENDED 20261006: the name column is as wide as this producer's longest name (7 px a character of the 11.5 px mono
           face, 44 px to 220 px), so a long name (LEVELS A1.S01.w7_off, a shape A1.S01.S01) never runs over its words */
        var cw = Math.max(44, Math.min(220, 7 * x.shown.reduce(function (mx, it) { return Math.max(mx, String(it.name || it.value).length); }, 0) + 6));
        x.shown.forEach(function (it) {
          var on = chosen.indexOf(it.value) >= 0;
          var row = el('div', 'ptree-i' + (on ? ' on' : '') + (looking === it.value ? ' look' : ''));
          var pin = el('button', 'ptree-pin');
          pin.type = 'button';
          pin.setAttribute('aria-pressed', on ? 'true' : 'false');
          pin.setAttribute('aria-label', (on ? 'unpin ' : 'pin ') + (it.code || it.value));
          pin.title = on ? 'pinned: click to unpin' : 'click to pin it under the price';
          if (on && inks[it.value]) pin.append(seriesSwatch(inks[it.value], 14)); else pin.textContent = on ? '✓' : '+';
          pin.onclick = function () { if (o.onpin) o.onpin(it.value); };
          var nm = el('button', 'ptree-nm');
          nm.type = 'button';
          nm.style.gridTemplateColumns = cw + 'px minmax(0,1fr)';
          nm.append(el('span', 'ptree-in', it.name || it.value), el('span', 'ptree-iw', it.words || ''));
          nm.title = it.why || '';
          nm.onclick = function () { if (o.onlook) o.onlook(it.value); };
          row.append(pin, nm);
          list.append(row);
        });
      });
    });
    if (!list.firstChild) list.append(el('div', 'ptree-none', tk.length ? 'no metric holds all of these words' : 'nothing to list'));
    list.scrollTop = keep;
  }
  inp.oninput = paint;
  paint();
  host.append(wrap);
  return {
    el: wrap,
    set: function (st) {
      st = st || {};
      if (st.chosen) chosen = st.chosen.slice();
      if (st.inks) inks = st.inks;
      if ('looking' in st) looking = st.looking;
      paint();
    }
  };
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   searchPick: TYPE A FEW WORDS, SEE THE METRICS THAT HOLD THEM, LOOK OR PIN (added 20261005, the UI lane; for the Day
   tab: pin metrics and search for another).
   An input over the caller's items; a metric is shown when every typed word is inside its `hay` (lower-case words: its code,
   its producer's name, its words, its meaning, its unit). The shown ones are ordered by how many typed words sit in their
   `strong` words (code, name, words, unit) before the rest, then in the caller's order: an order of words, never of values.
   At most o.max rows, each with a LOOK button (code, producer name, words) and a PIN button (+ pin / ✓ pinned); Enter pins
   the first shown, Escape empties the box. It never fetches and never pins on its own: onlook(value) and onpin(value) tell
   the caller, who answers with set({chosen, looking}).
   o: {items: [{value, code, title, words, why, hay, strong}], chosen, looking, max, label, placeholder, hint, onpin, onlook}
   -> {el, set(state)}.
   AMENDED 20261005: a row's producer name and words wrap onto more lines and are never cut.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function searchPick(host, o) {
  o = o || {};
  var items = o.items || [], chosen = (o.chosen || []).slice(), looking = o.looking || null, max = o.max || 8, first = null;
  var wrap = el('div', 'spick');
  var id = 'spick' + (++_uid);
  if (o.label) { var lb = el('label', 'spick-l', o.label); lb.setAttribute('for', id); wrap.append(lb); }
  var inp = el('input', 'spick-q');
  inp.type = 'search';
  inp.id = id;
  inp.placeholder = o.placeholder || '';
  if (!o.label) inp.setAttribute('aria-label', o.placeholder || 'search');
  var res = el('div', 'spick-r');
  wrap.append(inp, res);
  function paint() {
    res.textContent = '';
    first = null;
    var tk = inp.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    if (!tk.length) { if (o.hint) res.append(el('div', 'spick-n', o.hint)); return; }
    var hits = [];
    items.forEach(function (it, k) {
      var h = it.hay || '';
      for (var i = 0; i < tk.length; i++) { if (h.indexOf(tk[i]) < 0) return; }
      var w = 0;
      tk.forEach(function (t) { w += String(it.strong || '').indexOf(t) >= 0 ? 2 : 1; });
      hits.push({ it: it, w: w, k: k });
    });
    hits.sort(function (a, b) { return (b.w - a.w) || (a.k - b.k); });
    res.append(el('div', 'spick-n', hits.length ? hits.length + ' match · ' + Math.min(max, hits.length) + ' shown · click one to look ' +
                  'at it, Enter pins the first' : 'no metric holds all of these words'));
    if (hits.length) first = hits[0].it.value;
    hits.slice(0, max).forEach(function (x) {
      var it = x.it, on = chosen.indexOf(it.value) >= 0;
      var row = el('div', 'spick-i' + (on ? ' on' : '') + (looking === it.value ? ' look' : ''));
      var lk = el('button', 'spick-lk');
      lk.type = 'button';
      lk.append(el('span', 'spick-c', it.code || it.value), el('span', 'spick-t', it.title || ''), el('span', 'spick-w', it.words || ''));
      lk.title = it.why || '';
      lk.onclick = function () { if (o.onlook) o.onlook(it.value); };
      var pb = el('button', 'spick-pin', on ? '✓ pinned' : '+ pin');
      pb.type = 'button';
      pb.setAttribute('aria-pressed', on ? 'true' : 'false');
      pb.onclick = function () { if (o.onpin) o.onpin(it.value); };
      row.append(lk, pb);
      res.append(row);
    });
  }
  inp.oninput = paint;
  inp.onkeydown = function (ev) {
    if (ev.key === 'Escape') { inp.value = ''; paint(); }
    else if (ev.key === 'Enter' && first && o.onpin) { ev.preventDefault(); o.onpin(first); }
  };
  paint();
  host.append(wrap);
  return {
    el: wrap,
    set: function (st) {
      st = st || {};
      if (st.chosen) chosen = st.chosen.slice();
      if ('looking' in st) looking = st.looking;
      paint();
    }
  };
}

/* ══════════════════════════════════════════════════════════════════════════════════════
   resizeEdge: A DRAGGABLE EDGE THAT SETS A WIDTH (added 20261005, the UI lane).
   A thin vertical bar put between two boxes; the reader drags it (or presses the arrow keys on it, 20 px a press) to set the
   width of the box before it. The caller applies the width in o.onset(w), on every move, and redraws what depends on it in
   o.onend(w), once the drag ends. The width is clamped to [o.min, o.max], o.max a number or a function answering the largest
   width the page allows now; the width it opens with when none is kept is o.dflt, a number or a function answering it now.
   A width the reader sets is kept in this browser with prefSave(o.key) and given back on the next visit; fit() applies the
   width again within the limits of now (a window resize); a double click forgets the kept width and gives back o.dflt.
   A layout control: it draws no chart, reads no store and prints no number.
   o: {key, dflt, min, max, label, onset(w), onend(w)} -> {el, get(), fit()}.
   ══════════════════════════════════════════════════════════════════════════════════════ */
function resizeEdge(host, o) {
  o = o || {};
  var kept = o.key ? prefRead(o.key, null) : null, w = 0;
  if (typeof kept !== 'number' || !isFinite(kept)) kept = null;
  var bar = el('div', 'redge');
  bar.tabIndex = 0;
  bar.setAttribute('role', 'separator');
  bar.setAttribute('aria-orientation', 'vertical');
  bar.setAttribute('aria-label', o.label || 'drag to set the width');
  bar.title = (o.label || 'drag to set the width') + ' · arrow keys: 20 px · double click: back to the width it opens with';
  function dflt() {
    var d = typeof o.dflt === 'function' ? o.dflt() : o.dflt;
    return (typeof d === 'number' && isFinite(d)) ? d : 320;
  }
  function lim(x) {
    var mn = o.min || 120, mx = typeof o.max === 'function' ? o.max() : (o.max || 4000);
    return Math.round(Math.max(mn, Math.min(Math.max(mn, mx), x)));
  }
  function put(x) { w = lim(x); bar.setAttribute('aria-valuenow', String(w)); if (o.onset) o.onset(w); return w; }
  function keep(x) { kept = put(x); if (o.key) prefSave(o.key, kept); if (o.onend) o.onend(w); }
  bar.addEventListener('pointerdown', function (ev) {
    if (ev.button !== 0) return;
    ev.preventDefault();
    var x0 = ev.clientX, w0 = w, id = ev.pointerId;
    try { bar.setPointerCapture(id); } catch (e) { /* a pointer that cannot be captured still drags while over the bar */ }
    bar.classList.add('on');
    document.body.style.cursor = 'col-resize';
    document.body.style.userSelect = 'none';
    function mv(e) { put(w0 + (e.clientX - x0)); }
    function up() {
      bar.removeEventListener('pointermove', mv);
      bar.removeEventListener('pointerup', up);
      bar.removeEventListener('pointercancel', up);
      try { bar.releasePointerCapture(id); } catch (e) { /* already released */ }
      bar.classList.remove('on');
      document.body.style.cursor = '';
      document.body.style.userSelect = '';
      keep(w);
    }
    bar.addEventListener('pointermove', mv);
    bar.addEventListener('pointerup', up);
    bar.addEventListener('pointercancel', up);
  });
  bar.addEventListener('dblclick', function () {
    kept = null;
    if (o.key) prefSave(o.key, null);
    put(dflt());
    if (o.onend) o.onend(w);
  });
  bar.addEventListener('keydown', function (ev) {
    if (ev.key !== 'ArrowLeft' && ev.key !== 'ArrowRight') return;
    ev.preventDefault();
    keep(w + (ev.key === 'ArrowRight' ? 20 : -20));
  });
  host.append(bar);
  put(kept == null ? dflt() : kept);
  return { el: bar, get: function () { return w; }, fit: function () { return put(kept == null ? dflt() : kept); } };
}

/* ═══════════════════════════════════════════════════════════════════════════════════════════
   THE TIME CHART OVER THE CHART LIBRARY (UI seat, 31 Oct 2026; UI2 V2.15, refactor R4b, PLAN_UI2_REFACTOR_V1 R4).
   our own kit over ONE external engine, Lightweight Charts 5.2.1 (vendored:
   static/lightweight-charts-5.2.1.standalone.production.js, its licence beside it). A tab never calls the library itself:
   it hands timeChart() a spec (the stored values, a ROLE for the ink, a unit, where the values came from) and gets the
   chart back. The four rules ride along, so a caller never has to remember them:
     F3880  ink only by role from the palette (tape, money, bleed, mark, ink, dim, or a series index); a spec that
            brings its own colour is refused, so no face invents one.
     R6     a missing value BREAKS the line (the library's whitespace point), never bridged; nothing is summed,
            averaged, interpolated or re-bucketed; times are drawn in the stored order and never sorted.
     G3     an absence wears its word: no value at all is a nothingHere card, a word inside a series is counted
            and named in the readout.
     prov   the readout under the chart says what each value is and, on hover, where it came from.
   timePoints() is the pure part (the tests run it in node); timeChart() only wires it to the library. */
var LWC_SRC = '/static/lightweight-charts-5.2.1.standalone.production.js';
var LWC_WAIT = [];
function chartLib(cb) {
  if (window.LightweightCharts) { cb(window.LightweightCharts, null); return; }
  LWC_WAIT.push(cb);
  if (LWC_WAIT.length > 1) return;                              /* one script tag, however many charts ask */
  var s = document.createElement('script');
  s.src = LWC_SRC;
  s.onload = function () {
    var LC = window.LightweightCharts || null;
    LWC_WAIT.splice(0).forEach(function (f) {
      f(LC, LC ? null : { word: 'BREAK', why: 'the chart library loaded but did not start.', read_from: LWC_SRC });
    });
  };
  s.onerror = function () {
    LWC_WAIT.splice(0).forEach(function (f) {
      f(null, { word: 'BREAK', why: 'the chart library did not load, so no chart is drawn here.', read_from: LWC_SRC });
    });
  };
  document.head.append(s);
}

var TC_DIV = { s: 1, ms: 1e3, us: 1e6 };
/* THE STORED VALUES, PLACED: one library point per stored row, a whitespace point where the row holds no number.
   points: [{t, v}] or [t, v] (candles: [{t, o, h, l, c}] or [t, o, h, l, c]); o.time 's' (default), 'ms' or 'us';
   o.kind 'line', 'step', 'histogram' or 'candles'; o.signed: a histogram bar takes money's ink at or above 0 and
   bleed's below (only for values that ARE money). Returns {data, drawn, gaps, words, sameSecond, alone, refused}. */
function timePoints(points, o) {
  o = o || {};
  var div = TC_DIV[o.time || 's'], candle = o.kind === 'candles';
  var out = { data: [], drawn: 0, gaps: 0, words: {}, sameSecond: 0, alone: 0, refused: null };
  if (!div) { out.refused = { word: 'BREAK', why: 'the time unit "' + o.time + '" is not s, ms or us.' }; return out; }
  var last = null;
  (points || []).some(function (p, i) {
    var a = Array.isArray(p);
    var t = Number(unwrap(a ? p[0] : p.t));
    if (!isFinite(t)) {
      out.refused = { word: 'BREAK', why: 'row ' + i + ' has no time, so the series is not drawn (the kit never guesses one).' };
      return true;
    }
    var sec = Math.floor(t / div), pt = { time: sec };
    if (candle) {
      var q = (a ? p.slice(1, 5) : [p.o, p.h, p.l, p.c]).map(unwrap);
      if (q.every(function (x) { return x !== null && x !== '' && x !== undefined && isFinite(Number(x)); })) {
        pt.open = Number(q[0]); pt.high = Number(q[1]); pt.low = Number(q[2]); pt.close = Number(q[3]);
      }
    } else {
      var w = a ? p[1] : p.v, v = unwrap(w);
      if (isWord(w)) out.words[w.word] = (out.words[w.word] || 0) + 1;
      else if (v !== null && v !== undefined && v !== '' && isFinite(Number(v))) {
        pt.value = Number(v);
        if (o.signed && o.kind === 'histogram') pt.color = moneyColour(pt.value);
        if (o.inkBy) {                                       /* V2.28: an ink per stored point, by ROLE only (never a colour) */
          var ik = tcInk(o.inkBy(pt.value, i));
          if (!ik) { out.refused = { word: 'BREAK', why: 'row ' + i + ': inkBy names no kit role (tape, money, bleed, mark, ink, dim or a series index).' }; return true; }
          pt.color = ik.ink;
        }
      } else if (v !== null && v !== undefined && v !== '') out.words.BREAK = (out.words.BREAK || 0) + 1;
    }
    if (last !== null && sec < last) {
      out.refused = { word: 'BREAK', why: 'row ' + i + ' goes back in time (' + sec + ' after ' + last + '): the kit draws the stored order and never sorts it.' };
      return true;
    }
    if (last !== null && sec === last) { out.data.pop(); out.sameSecond++; }   /* one point per second: the later stored row is drawn */
    out.data.push(pt); last = sec;
    return false;
  });
  if (out.refused) { out.data = []; return out; }
  var nw = 0; Object.keys(out.words).forEach(function (k) { nw += out.words[k]; });
  out.data.forEach(function (pt, i) {
    if (!('value' in pt || 'close' in pt)) return;
    out.drawn++;
    /* THE BREAK, MADE REAL. The library joins two points across whitespace (measured on 5.2.1, 31 Oct 2026); a line point's
       colour paints the segment that LEAVES it, so the last point before a gap leaves on no ink: the line stops there. */
    var nx = out.data[i + 1];
    if ((o.kind === 'line' || o.kind === 'step' || !o.kind) && nx && !('value' in nx)) {
      pt.color = 'rgba(0,0,0,0)';
      var pv = out.data[i - 1];
      if (!pv || !('value' in pv)) out.alone++;            /* a value with a gap on both sides: no segment to draw */
    }
  });
  out.gaps = out.data.length - out.drawn - nw;             /* rows without a value and without a word; the words are counted apart */
  return out;
}

var TC_ROLE = { tape: 'tape', money: 'money', bleed: 'bleed', mark: 'mark', ink: 'ink', dim: 'dim' };
var TC_KIND = { line: 'LineSeries', step: 'LineSeries', histogram: 'HistogramSeries', candles: 'CandlestickSeries' };
function tcInk(role) {
  if (typeof role === 'number') { if (!isFinite(role) || role % 1) return null; var s = seriesInk(role); return { ink: s.ink, dash: s.dash }; }
  if (TC_ROLE[role]) return { ink: PAL[TC_ROLE[role]], dash: '' };
  return null;
}
function tcDash(dash) {                                       /* the library's five line styles, nearest to the kit's dash */
  if (!dash) return 0;
  var a = String(dash).split(/\s+/).map(Number);
  if (a[0] <= 2) return 1;                                    /* dotted */
  return a[0] >= 10 ? 3 : 2;                                  /* large dashed, dashed */
}
function tcFmt(v, dp) {                                     /* the program's minus is U+2212, as pp() */
  var s = dp == null ? String(v) : Number(v).toFixed(dp);
  return s.charAt(0) === '-' ? '\u2212' + s.slice(1) : s;
}
function tcProv(p) {
  if (!p) return '';
  if (typeof p === 'string') return p;
  return [p.fold, p.read_from ? 'from ' + p.read_from : ''].filter(Boolean).join(' · ');
}

/* THE PAGE'S TABLE STYLE MUST NOT REACH INSIDE THE CHART. The library lays its panes and axes out in an HTML table; the
   shell's u2.css gives every td padding and a 36px height, which pushed the time axis out of a two-pane chart (seen in
   Chromium, 31 Oct 2026). One small sheet, injected once, puts the library's own table back to zero. */
function tcCSS() {
  if (document.getElementById('u2c-tchart-css')) return;
  var st = document.createElement('style'); st.id = 'u2c-tchart-css';
  st.textContent = '.tchart-box table{width:auto;border-collapse:separate;border-spacing:0;margin:0}'
    + '.tchart-box td,.tchart-box th{padding:0;height:auto;border:0;background:none;line-height:normal;position:static}'
    + '.tchart-box tr:hover td{background:none}';
  document.head.append(st);
}

/* ONE TIME CHART. spec: {series: [{id, name, kind, role, points, unit, dp, pane, prov, signed}], time, panes: [stretch],
   height, empty, date}. Returns a handle at once: {host, counts, chart(), grow(id, points), remove(), lastT}; the library
   arrives later, so chart() is null until it has.
   V2.28 (refactor R5, the charts), all optional, so every chart before draws as before:
   a series may name fmt(v) (how its stored value prints: the readout and its price scale), scale 'left' (its own scale on the left
   of its pane), inkBy(v, i) -> role (an ink per point, by role only), width (1 to 4), read false (left out of the readout), marker
   false (no dot under the pointer), legend false (not named in the legend), ref (a reference level, e.g. 0: a faint dashed rule), range [lo, hi] (its scale reaches at
   least lo..hi) and edgeName (true: its name, or a text of the page's, at the right edge at its last value, never overlapping
   another);
   the chart may name paneTitles [text], readLabel(t) and readExtra(t) (the readout's time words and one more line of the
   page's), readLast (when the pointer is away the readout shows the last stored row), fixed (no scrolling, no zooming),
   rightOffset (empty bars after the last row) and ladder {series, last, pct, up, down, fmt, title} (amounts by price level drawn on
   the price axis to the right of the last candle: up levels in money's ink, down levels in bleed's). */
function timeChart(host, spec) {
  spec = spec || {};
  var wrap = el('div', 'tchart'); wrap.setAttribute('data-kind', 'timeChart'); host.append(wrap);
  var H = { host: wrap, counts: { series: 0, drawn: 0, gaps: 0, words: {}, sameSecond: 0, alone: 0, refused: 0 }, lib: null, api: {} };
  H.chart = function () { return H.lib; };
  H.remove = function () { if (H.lib) { H.lib.remove(); H.lib = null; } };
  function refuse(w) { H.counts.refused++; nothingHere(wrap, w); return H; }
  var ss = spec.series || [], seen = {}, plan = [];
  for (var i = 0; i < ss.length; i++) {
    var s = ss[i];
    if ('color' in s || 'colour' in s) return refuse({ word: 'BREAK', why: 'series "' + (s.name || s.id) + '" brings its own colour; the kit colours by role only (tape, money, bleed, mark, ink, dim or a series index).' });
    if (!s.id || seen[s.id]) return refuse({ word: 'BREAK', why: 'every series needs its own id; "' + s.id + '" is missing or used twice.' });
    if (!TC_KIND[s.kind || 'line']) return refuse({ word: 'BREAK', why: 'series "' + (s.name || s.id) + '" asks for kind "' + s.kind + '"; the kit draws line, step, histogram or candles.' });
    var ink = tcInk(s.role == null ? i : s.role);
    if (!ink) return refuse({ word: 'BREAK', why: 'series "' + (s.name || s.id) + '" names role "' + s.role + '"; the roles are tape, money, bleed, mark, ink, dim or a series index.' });
    if (typeof s.inkBy === 'function' && s.role == null) return refuse({ word: 'BREAK', why: 'series "' + (s.name || s.id) + '" inks each point by inkBy, so it must name the role its legend swatch wears (role).' });
    seen[s.id] = 1;
    if (s.scale && s.scale !== 'left' && s.scale !== 'right') return refuse({ word: 'BREAK', why: 'series "' + (s.name || s.id) + '" asks for scale "' + s.scale + '"; the kit draws left or right.' });
    var P = timePoints(s.points, { time: spec.time, kind: s.kind || 'line', signed: s.signed, inkBy: s.inkBy });
    plan.push({ s: s, ink: ink, P: P });
    if (P.refused) H.counts.refused++;
    H.counts.drawn += P.drawn; H.counts.gaps += P.gaps; H.counts.sameSecond += P.sameSecond; H.counts.alone += P.alone;
    Object.keys(P.words).forEach(function (k) { H.counts.words[k] = (H.counts.words[k] || 0) + P.words[k]; });
  }
  H.counts.series = plan.length;
  if (!H.counts.drawn) {
    var r = plan.filter(function (x) { return x.P.refused; })[0];
    nothingHere(wrap, r ? r.P.refused : (spec.empty || { word: 'ABSENT', why: 'no stored value in this window, so nothing is drawn.' }));
    return H;
  }
  legend(wrap, plan.filter(function (x) { return x.s.legend !== false; }).map(function (x) {
    return [(x.s.name || x.s.id) + (x.s.unit ? ' (' + x.s.unit + ')' : '') + (x.P.refused ? ': ' + x.P.refused.word : ''),
            x.ink.ink, [tcProv(x.s.prov), x.P.refused ? x.P.refused.why : ''].filter(Boolean).join('\n'), x.ink.dash];
  }));
  tcCSS();
  var box = el('div', 'tchart-box'); box.style.height = (spec.height || 300) + 'px'; box.style.position = 'relative'; wrap.append(box);
  var read = el('div', 'tchart-read', 'point at the chart to read the stored values');
  read.style.cssText = 'color:' + PAL.dim + ';font-size:11.5px;min-height:1.4em;margin-top:4px';
  read.title = plan.map(function (x) { return (x.s.name || x.s.id) + ': ' + (tcProv(x.s.prov) || 'no source given'); }).join('\n');
  wrap.append(read);
  var notes = [];
  function rows(n) { return n + (n === 1 ? ' row' : ' rows'); }
  if (H.counts.gaps) notes.push(rows(H.counts.gaps) + ' without a value (the line breaks there)');
  Object.keys(H.counts.words).forEach(function (k) { notes.push(rows(H.counts.words[k]) + ' ' + k + ' (the line breaks there)'); });
  if (H.counts.alone) notes.push(rows(H.counts.alone) + ' standing alone between breaks (drawn as dots)');
  if (H.counts.sameSecond) notes.push(rows(H.counts.sameSecond) + ' shared a second with the next (the later one is drawn)');
  if (notes.length) { var nt = el('div', 'tchart-note', notes.join(' · ')); nt.style.cssText = 'color:' + PAL.faint + ';font-size:10.5px'; wrap.append(nt); }
  chartLib(function (LC, w) {
    if (!LC) { nothingHere(box, w); return; }
    if (!wrap.isConnected && wrap.isConnected !== undefined) return;     /* the tab moved on while the library loaded */
    var ch = LC.createChart(box, {
      autoSize: true,
      layout: { background: { type: 'solid', color: PAL.card }, textColor: PAL.dim, fontSize: 11,
                panes: { separatorColor: PAL.line, separatorHoverColor: PAL.soft } },
      grid: { vertLines: { color: PAL.soft }, horzLines: { color: PAL.soft } },
      rightPriceScale: { borderColor: PAL.line }, leftPriceScale: { borderColor: PAL.line, visible: (spec.series || []).some(function (q) { return q && q.scale === 'left'; }) },
      timeScale: { borderColor: PAL.line, timeVisible: true, secondsVisible: !!spec.seconds, rightOffset: spec.rightOffset || 0 },
      crosshair: { vertLine: { color: PAL.faint }, horzLine: { color: PAL.faint } },
      handleScroll: !spec.fixed, handleScale: !spec.fixed
    });
    H.lib = ch;
    plan.forEach(function (x) {
      if (x.P.refused) return;
      var k = x.s.kind || 'line', o = { priceLineVisible: false, lastValueVisible: false };
      if (k === 'candles') { o.upColor = PAL.money; o.downColor = PAL.bleed; o.wickUpColor = PAL.money; o.wickDownColor = PAL.bleed; o.borderVisible = false; }
      else { o.color = x.ink.ink; }
      if (k === 'line' || k === 'step') {
        o.lineWidth = Math.max(1, Math.min(4, x.s.width || 2)); o.lineStyle = tcDash(x.ink.dash); o.lineType = k === 'step' ? 1 : 0;
        if (x.P.alone) { o.pointMarkersVisible = true; o.pointMarkersRadius = 2; }   /* a lone value still shows as a dot */
        if (x.s.marker === false) o.crosshairMarkerVisible = false;
      }
      if (typeof x.s.fmt === 'function') o.priceFormat = { type: 'custom', formatter: x.s.fmt, minMove: x.s.minMove || 0.000001 };
      if (x.s.scale === 'left') o.priceScaleId = 'left';
      if (Array.isArray(x.s.range) && isFinite(Number(x.s.range[0])) && isFinite(Number(x.s.range[1]))) {
        var rlo = Number(x.s.range[0]), rhi = Number(x.s.range[1]);          /* its scale reaches at least lo..hi (room for a ladder) */
        o.autoscaleInfoProvider = function (orig) { var r = orig(); if (r && r.priceRange) { r.priceRange.minValue = Math.min(r.priceRange.minValue, rlo);
          r.priceRange.maxValue = Math.max(r.priceRange.maxValue, rhi); } return r; };
      }
      var api = ch.addSeries(LC[TC_KIND[k]], o, x.s.pane || 0);
      api.setData(x.P.data);
      if (x.s.scale === 'left') ch.priceScale('left', x.s.pane || 0).applyOptions({ visible: true, borderColor: PAL.line });
      if (x.s.ref != null && isFinite(Number(x.s.ref)))          /* a reference level (0 on a signed series): a faint dashed rule, no label */
        api.createPriceLine({ price: Number(x.s.ref), color: PAL.faint, lineWidth: 1, lineStyle: 2, axisLabelVisible: false, title: '' });
      H.api[x.s.id] = { api: api, last: x.P.data.length ? x.P.data[x.P.data.length - 1].time : null, plan: x };
    });
    (spec.panes || []).forEach(function (f, i) { var p = ch.panes()[i]; if (p && f) p.setStretchFactor(f); });
    ch.timeScale().fitContent();
    function fmtOf(x, v) { return typeof x.s.fmt === 'function' ? x.s.fmt(v) : tcFmt(v, x.s.dp); }
    function pointAt(x, t) {                                  /* the stored row of series x at time t (the readout's own lookup) */
      var dd = x.P.data; for (var j = dd.length - 1; j >= 0; j--) { if (dd[j].time === t) return dd[j]; if (dd[j].time < t) break; }
      return null;
    }
    function readAt(t, get) {
      var bits = [typeof spec.readLabel === 'function' ? spec.readLabel(t) : utcTime(t, { date: !!spec.date })];
      plan.forEach(function (x) {
        if (x.s.read === false) return;
        var nm = x.s.name || x.s.id;
        if (x.P.refused) { bits.push(nm + ' ' + x.P.refused.word); return; }
        var d = get(x);
        if (!d || (!('value' in d) && !('close' in d))) { bits.push(nm + ' no stored value'); return; }
        bits.push(nm + ' ' + ('close' in d ? ['o', 'h', 'l', 'c'].map(function (c, j) { return c + ' ' + fmtOf(x, [d.open, d.high, d.low, d.close][j]); }).join(' ')
                                           : fmtOf(x, d.value)) + (x.s.unit ? ' ' + x.s.unit : ''));
      });
      read.textContent = bits.join(' \u00b7 ');
      if (typeof spec.readExtra === 'function') { var ex = spec.readExtra(t); if (ex) { var xl = el('div', 'tchart-extra', ex); xl.style.cssText = 'color:' + PAL.dim; read.append(xl); } }
    }
    H.lastT = null;
    plan.forEach(function (x) { x.P.data.forEach(function (pt) { if (('value' in pt || 'close' in pt) && (H.lastT === null || pt.time > H.lastT)) H.lastT = pt.time; }); });
    function idle() {
      if (spec.readLast && H.lastT !== null) readAt(H.lastT, function (x) { return pointAt(x, H.lastT); });
      else read.textContent = 'point at the chart to read the stored values';
    }
    H.idle = idle; H.pointer = false;
    idle();
    ch.subscribeCrosshairMove(function (p) {
      H.pointer = !!(p && p.time != null);
      if (!p || p.time == null) { idle(); return; }
      readAt(p.time, function (x) { var a = H.api[x.s.id]; return a && p.seriesData && p.seriesData.get(a.api); });
    });
    /* OVER THE CHART: pane titles, names at the right edge, the price ladder. Drawn from the library's own coordinates after it
       laid itself out, and again after every resize; a chart that left the page draws nothing. */
    var over = el('div', 'tchart-over'); over.style.cssText = 'position:absolute;left:0;top:0;right:0;bottom:0;pointer-events:none;z-index:3';
    box.append(over);
    function overlay() {
      if (H.lib !== ch || (box.isConnected === false)) return;
      over.textContent = '';
      var lw = 0, rw = 0;
      try { lw = spec.series.some(function (s) { return s.scale === 'left'; }) ? ch.priceScale('left').width() : 0; rw = ch.priceScale('right').width(); } catch (e) { /* not laid out yet */ }
      var panes = []; try { panes = ch.panes(); } catch (e) { panes = []; }
      var tops = panes.map(function (p) { var pe = p.getHTMLElement && p.getHTMLElement(); return pe ? pe.getBoundingClientRect().top - box.getBoundingClientRect().top : null; });
      (spec.paneTitles || []).forEach(function (txt, i) {
        if (!txt || tops[i] == null) return;
        var d = el('div', 'tchart-pt', txt); d.style.cssText = 'position:absolute;left:' + (lw + 6) + 'px;top:' + (tops[i] + 3) + 'px;font-size:10.5px;color:' + PAL.dim + ';background:' + PAL.card + ';padding:0 4px';
        over.append(d);
      });
      var names = [];
      plan.forEach(function (x) {
        if (!x.s.edgeName || x.P.refused) return;
        var a = H.api[x.s.id], lastPt = null; x.P.data.forEach(function (pt) { if ('value' in pt) lastPt = pt; });
        if (!a || !lastPt) return;
        var y = a.api.priceToCoordinate(lastPt.value); if (y == null) return;
        names.push({ y: y + (tops[x.s.pane || 0] || 0), txt: typeof x.s.edgeName === 'string' ? x.s.edgeName : (x.s.name || x.s.id), ink: x.ink.ink });
      });
      names.sort(function (p, q) { return p.y - q.y; });
      for (var j = 1; j < names.length; j++) if (names[j].y - names[j - 1].y < 12) names[j].y = names[j - 1].y + 12;   /* nudged apart */
      names.forEach(function (n) {
        var d = el('div', 'tchart-edge', n.txt); d.style.cssText = 'position:absolute;right:' + (rw + 4) + 'px;top:' + (n.y - 7) + 'px;font-size:10.5px;color:' + n.ink + ';background:' + PAL.card + ';padding:0 3px';
        over.append(d);
      });
      var L = spec.ladder, la = L && H.api[L.series];
      if (L && la && isFinite(Number(L.last)) && Array.isArray(L.pct)) {
        var mx = 0; ['up', 'down'].forEach(function (k) { (L[k] || []).forEach(function (v) { if (isFinite(Number(v)) && v > mx) mx = Number(v); }); });
        var tl = ch.timeScale().timeToCoordinate(la.last), pw = 0; try { pw = ch.paneSize(0).width; } catch (e) { pw = 0; }
        if (mx > 0 && tl != null && pw) {
          var x0 = lw + tl + 12, x1 = lw + pw - 4, wd = Math.max(20, x1 - x0), fm = typeof L.fmt === 'function' ? L.fmt : function (v) { return tcFmt(v); };
          var lb = el('div', 'tchart-ladder'); lb.style.cssText = 'position:absolute;left:' + x0 + 'px;width:' + wd + 'px;top:0;bottom:0';
          if (L.title) { var hd = el('div', 'tchart-lt', L.title); hd.style.cssText = 'position:absolute;top:2px;right:0;font-size:10px;color:' + PAL.dim; lb.append(hd); }
          L.pct.forEach(function (pc, i) {
            [['up', 1, PAL.money], ['down', -1, PAL.bleed]].forEach(function (sd) {
              var raw = (L[sd[0]] || [])[i]; if (raw == null || raw === '' || !isFinite(Number(raw))) return;
              var v = Number(raw);
              var y = la.api.priceToCoordinate(Number(L.last) * (1 + sd[1] * pc / 100)); if (y == null) return;
              var b = el('div', 'tchart-lb ' + sd[0]); b.setAttribute('data-k', sd[0] + pc);
              b.style.cssText = 'position:absolute;left:0;right:0;height:12px;top:' + (y - 6) + 'px;font-size:10px;line-height:12px;color:' + PAL.ink;
              var bar = el('i'); bar.style.cssText = 'position:absolute;left:0;top:2px;height:8px;opacity:.55;background:' + sd[2] + ';width:' + Math.max(2, v / mx * 100).toFixed(1) + '%';
              var tx = el('span', null, (sd[1] > 0 ? '+' : '\u2212') + pc + '% ' + fm(v)); tx.style.cssText = 'position:relative;padding-left:4px';
              b.append(bar, tx); lb.append(b);
            });
          });
          var yc = la.api.priceToCoordinate(Number(L.last));
          if (yc != null) { var mc = el('div', 'tchart-lc', 'close'); mc.style.cssText = 'position:absolute;right:0;top:' + (yc - 7) + 'px;font-size:10px;color:' + PAL.dim; lb.append(mc); }
          over.append(lb);
        }
      }
    }
    if (spec.paneTitles || spec.ladder || plan.some(function (x) { return x.s.edgeName; })) {
      var redo = function () { setTimeout(overlay, 0); setTimeout(overlay, 200); };
      redo(); try { ch.timeScale().subscribeSizeChange(redo); } catch (e) { /* an older library */ }
      H.overlay = overlay;
    }
  });
  /* GROW: new stored rows at the end (a live chart). Rows at or before the last drawn second are not drawn and are
     counted, never moved: the kit does not rewrite a point it already drew. */
  /* V2.29 (LIVE4 review UI-142041, must-fix 2): a grown row keeps the series' inkBy, joins the stored rows the readout and the edge
     names read (so readLast and edgeName follow it), and moves the chart's last row. */
  H.grow = function (id, points) {
    var a = H.api[id]; if (!a) return { drawn: 0, skipped: (points || []).length };
    var s = a.plan.s, P = timePoints(points, { time: spec.time, kind: s.kind || 'line', signed: s.signed, inkBy: s.inkBy }), n = 0, sk = 0;
    if (P.refused) return { drawn: 0, skipped: (points || []).length, refused: P.refused };
    P.data.forEach(function (pt) {
      if (a.last !== null && pt.time <= a.last) { sk++; return; }
      a.api.update(pt); a.last = pt.time; a.plan.P.data.push(pt); n++;
      if (('value' in pt || 'close' in pt)) { H.counts.drawn++; if (H.lastT === null || H.lastT === undefined || pt.time > H.lastT) H.lastT = pt.time; }
    });
    if (n) { if (H.idle && !H.pointer) H.idle(); if (H.overlay) H.overlay(); }
    return { drawn: n, skipped: sk };
  };
  return H;
}

/* ══ THE ONE TABLE (UI2 V2.16, refactor R4c): U2C.tableModel and U2C.table. ══
   PLAN_UI2_REFACTOR_V1 R4: "the one table: columns with plain names and units, empty words
   provenance, sort"). A tab hands `table` its columns and the stored rows and the kit prints every cell ONE way:
   - the head is the column's plain name and its unit, "price (USD)"; a code name as the head is refused (no code names on screen);
   - a number is the stored number, as stored (`digits` only when the column asks; the minus is U+2212, as pp() prints it);
   - an empty cell is a named WORD from the kit's closed set (ABSENT, NOT_YET, BREAK, HAVE; `show` names it), never a blank, never
     a zero; a row without the field says NO-FIELD<key>;
   - where a value came from is on the hover (the cell's read_from, else the row's, else the table's);
   - the sort is on the stored value; a word sinks below every value in both directions (dataTable's own rule);
   - the footer counts the words of each column, so a table never hides how much of it is empty.
   It draws THROUGH dataTable (its sort, filter, scroll and footer are already proven), so the kit keeps one table engine.
   tableModel is the pure part (verify/kit_table_v1, node); `table` is the drawing. No page uses them yet: R5 moves the tabs' 22
   hand-built tables, newsTable and eventsTable onto `table`, and guard G14's table count goes down each time. */
var TABLE_KINDS = { text: 1, number: 1, time: 1, link: 1 };
var TABLE_TONES = { crit: ['var(--crit)', 700], warn: ['var(--warn)', 600], dim: ['var(--ink2)', 400] };   /* V2.17: a cell's tone by name, the shell's colours; never a page's own colour */

function tableCell(raw, col, row, tableFrom) {
  var from = (raw && typeof raw === 'object' && raw.read_from) || (row && row.read_from) || tableFrom || '';
  var head = col.name + (col.unit ? ' (' + col.unit + ')' : '');
  if (raw === undefined) {
    return { word: { word: 'ABSENT', show: 'NO-FIELD<' + col.key + '>', why: 'this row carries no ' + col.key, read_from: from },
             sortv: null };
  }
  if (isWord(raw)) return { word: raw, sortv: null };
  var v = unwrap(raw);
  if (v == null || v === '' || (typeof v === 'number' && v !== v)) {
    return { word: { word: 'ABSENT', why: 'the store carries no value in this field', read_from: from }, sortv: null };
  }
  if (typeof v === 'object') {
    return { word: { word: 'BREAK', why: 'a value with parts cannot be one cell: ' + JSON.stringify(v).slice(0, 80), read_from: from },
             sortv: null };
  }
  var kind = col.kind || 'text', text, sortv;
  if (kind === 'number') {
    var n = typeof v === 'number' ? v : Number(String(v).trim());
    if (!isFinite(n) || String(v).trim() === '') {
      return { word: { word: 'BREAK', why: 'not a number in a number column: ' + String(v).slice(0, 40), read_from: from },
               sortv: null };
    }
    text = col.digits == null ? String(v) : n.toFixed(col.digits);
    if (text.charAt(0) === '-') text = '\u2212' + text.slice(1);
    sortv = n;
  } else if (kind === 'time') {
    text = String(v); sortv = typeof v === 'number' ? v : text;
  } else {
    text = String(v); sortv = text.toLowerCase();
  }
  if (col.order) {                                   /* V2.17: sort on another stored field of the row (e.g. the time, not its printed text) */
    var ov = row[col.order];
    sortv = (ov == null || ov === '') ? null : (isFinite(Number(ov)) ? Number(ov) : String(ov).toLowerCase());
  }
  var out = { text: text, sortv: sortv, title: head + ': ' + text + (from ? ', from ' + from : '') };
  if (col.tone) { var tn = col.tone(row); if (tn && TABLE_TONES[tn]) out.tone = tn; }
  if (kind === 'link') {
    var url = col.url ? (typeof col.url === 'function' ? col.url(row) : row[col.url]) : null;
    if (url) out.url = String(url);
  }
  return out;
}

function tableModel(spec) {
  spec = spec || {};
  var cols = spec.columns || [], seen = {}, why = null;
  if (!cols.length) why = 'no columns';
  cols.forEach(function (c) {
    if (why) return;
    if (!c || !c.key) why = 'a column without a key';
    else if (seen[c.key]) why = 'the column ' + c.key + ' twice';
    else if (c.kind && !TABLE_KINDS[c.kind]) why = 'the unknown kind ' + c.kind + ' in ' + c.key;
    else if (!c.name) why = 'the column ' + c.key + ' has no plain name';
    else if (c.name === c.key && /[._:]/.test(c.key)) why = 'the column ' + c.key + ' shows its code name, not a plain name';
    if (c && c.key) seen[c.key] = 1;
  });
  var rows = spec.rows || [];
  if (!why && !Array.isArray(rows)) why = 'the rows are not a list';
  if (!why) rows.forEach(function (r, i) { if (!why && (!r || typeof r !== 'object' || Array.isArray(r))) why = 'row ' + i + ' is not a record'; });
  if (why) return { refused: { word: 'BREAK', why: 'the table refuses its spec: ' + why, read_from: spec.read_from || '' } };
  var words = {};
  var out = rows.map(function (r) {
    return { row: r, cells: cols.map(function (c) {
      var x = tableCell(r[c.key], c, r, spec.read_from);
      if (x.word) {
        var k = x.word.show || x.word.word;
        words[c.key] = words[c.key] || {};
        words[c.key][k] = (words[c.key][k] || 0) + 1;
      }
      return x;
    }) };
  });
  return { heads: cols.map(function (c) { return c.name + (c.unit ? ' (' + c.unit + ')' : ''); }), rows: out, words: words,
           n: out.length };
}

function tableWordsLine(cols, words) {
  var parts = [];
  cols.forEach(function (c) {
    var w = words[c.key];
    if (!w) return;
    parts.push(c.name + ' ' + Object.keys(w).sort().map(function (k) { return w[k] + ' ' + k; }).join(', '));
  });
  return parts.length ? 'empty cells by column: ' + parts.join(' \u00b7 ') : '';
}

/* V2.22 (refactor R5, the remaining tabs): a column may name `node(row)` (the page's own
   drawing of the stored value, e.g. an arrow and a band; the model's text stays the sort, the filter and the hover) and `cell_class(row)`
   (a class of the page's for that cell: stale, empty, flag); the table may name `on_row(row)` (a click opens something), `groups`
   [{head, span}] (a row of group heads; the spans must add up to the columns) and `cell_ref(td, row, key)` (called for every drawn cell,
   again after each sort, so a live page can change a cell in place; V2.23: called AFTER the kit drew the cell); V2.23: a column may name
   `head_title` (its meaning and where its name comes from, on the head's hover). */
function table(host, spec) {
  spec = spec || {};
  var M = tableModel(spec);
  if (M.refused) {
    nothingHere(host, M.refused, { lead: 'This table cannot be drawn.' });
    return { refused: M.refused };
  }
  var cols = spec.columns.map(function (c, i) {
    return {
      head: M.heads[i], width: c.width, wrap: !!c.wrap,
      sort: c.sort === false ? null : c.key,
      value: function (mr) { return mr.cells[i].sortv; },
      filter: !!c.filter,
      filterValue: function (mr) { var x = mr.cells[i]; return x.word ? (x.word.show || x.word.word) : x.text; },
      title: c.head_title || null,
      render: function (td, mr) {
        drawCell(td, mr);
        if (spec.cell_ref) spec.cell_ref(td, mr.row, c.key);    /* after the kit drew it: a live page may rewrite the cell in place */
      }
    };
    function drawCell(td, mr) {
        var x = mr.cells[i];
        if (c.kind === 'number') td.className = (td.className ? td.className + ' ' : '') + 'num';
        if (c.cell_class) { var ccl = c.cell_class(mr.row); if (ccl) td.className = (td.className ? td.className + ' ' : '') + ccl; }
        if (x.word) { td.append(wordChip(x.word)); return; }
        if (x.tone) { td.style.color = TABLE_TONES[x.tone][0]; td.style.fontWeight = TABLE_TONES[x.tone][1]; }
        if (c.node) {                                /* V2.22: the page's own drawing of a stored value (an arrow, a band); the */
          var nd = c.node(mr.row);                   /* model's text stays the sort, filter and hover; no node: the text */
          if (nd) { td.append(nd); td.title = x.title; return; }
        }
        if (x.url) {
          var a = el('a'); a.href = x.url; a.target = '_blank'; a.rel = 'noopener'; a.textContent = x.text;
          a.style.color = 'inherit'; td.append(a);
        } else {
          td.textContent = x.text;
        }
        td.title = x.title;
    }
  });
  var foot = [];
  var wl = tableWordsLine(spec.columns, M.words);
  if (wl) foot.push(wl);
  if (spec.foot) foot = foot.concat(Array.isArray(spec.foot) ? spec.foot : [spec.foot]);
  var box = dataTable(host, {
    title: spec.title, head: spec.head, rows: M.rows, cols: cols,
    none: spec.none || { word: 'HAVE', why: 'the store holds no row for this table', read_from: spec.read_from || '' },
    noneLead: spec.noneLead, maxH: spec.maxH, minW: spec.minW, sortKey: spec.sortKey, sortDir: spec.sortDir, filters: spec.filters, onsort: spec.onsort, onfilter: spec.onfilter,
    rowClass: spec.row_class ? function (mr) { return spec.row_class(mr.row); } : null,
    rowTitle: spec.row_title ? function (mr) { return spec.row_title(mr.row); } : null,
    rowClick: spec.on_row ? function (mr, ev) { spec.on_row(mr.row, ev); } : null,
    groups: spec.groups || null,
    foot: foot.length ? foot : null
  });
  return { box: box, model: M };
}

/* ══ THE SHAPES OF A REPORT PAGE (UI2 V2.29, refactor R5 finished; LIVE4 review UI-142041, must-fix 1):
   U2C.heatGrid, U2C.shadeScale, U2C.shadeSwatch, U2C.treemap, U2C.meter and U2C.columns. The market page drew these with its own
   styled HTML and its own colours (heat maps, a tile map, bars, columns and markers; the census of V2.28 counted only svg, the chart
   library and tables, so it could not see them). The kit draws them now, so every shape of every face comes from one place, in the
   kit's inks only (F3880: money blue, bleed orange, a mark amber; never green, never red).
   THE SHADE (one rule for every shape): a value's strength is the share of the scale it fills, f = |v| / max (at most 1), bent by the
   curve ('sqrt' or 'linear'), from the floor up: alpha = floor + (1 - floor) * curve(f). A value under `within` (and 0, when the spec
   says zero: true) wears the faint ink and no side. The side is asked of inkBy(v) and must be a kit role (money, bleed, mark, ink, dim,
   tape, faint); any other answer refuses the whole shape with BREAK and why, never a half drawing. A row the file does not have is
   `none` ('transparent', or 'soft': the kit's soft card ink).
   Each shape returns its element for the caller to place (a page that writes HTML text takes its outerHTML); the page keeps its own
   layout classes (cls), so the boxes sit where they sat; the kit owns every size and every ink that comes from a value. The kit
   computes no number of the file: it places and shades the values it is handed (R6). Tests: verify/kit_shapes_v2 (node, planted; V2.31 adds inkWord). ══ */
var SH_ROLE = { money: 1, bleed: 1, mark: 1, ink: 1, dim: 1, tape: 1, faint: 1 };
function shRgb(hex) {
  var h = String(hex).replace('#', '');
  return [0, 2, 4].map(function (i) { return parseInt(h.substr(i, 2), 16); }).join(',');
}
/* the ink of a role at a strength 0..1; null when the role is not the kit's */
function shade(role, f) {
  if (!SH_ROLE[role]) return null;
  var a = Number(f); if (!isFinite(a)) return null;
  a = Math.max(0, Math.min(1, a));
  return 'rgba(' + shRgb(PAL[role]) + ',' + a.toFixed(3) + ')';
}
function shNum(v) { v = unwrap(v); return (v == null || v === '' || typeof v === 'boolean' || !isFinite(Number(v))) ? null : Number(v); }
function shStrength(v, sc) {
  var mx = Number(sc.max), f = mx > 0 ? Math.min(1, Math.abs(v) / mx) : 1;
  if (sc.curve === 'sqrt') f = Math.sqrt(f);
  var fl = sc.floor == null ? 0.08 : Number(sc.floor);
  return fl + (1 - fl) * f;
}
function shNone(spec) { return spec.none === 'soft' ? PAL.soft : 'transparent'; }
/* the background of one stored value on a spec's scale: {ink} or {refused} */
function shInk(v, spec, role0) {
  var n = shNum(v);
  if (n === null) return { ink: shNone(spec), empty: true };
  if ((spec.zero && n === 0) || (spec.within != null && Math.abs(n) < Number(spec.within))) return { ink: PAL.faint, flat: true };
  var role = role0 != null ? role0 : typeof spec.inkBy === 'function' ? spec.inkBy(n) : (n >= 0 ? 'money' : 'bleed');
  var ink = shade(role, shStrength(n, spec.scale || {}));
  return ink ? { ink: ink, role: role } : { refused: 'inkBy answered "' + role + '"; the kit shades by role only (money, bleed, mark, ink, dim, tape or faint).' };
}
function shCSS() {                                         /* the shapes' own boxes when a page brings no class of its own */
  if (document.getElementById('u2c-shape-css')) return;
  var st = document.createElement('style'); st.id = 'u2c-shape-css';
  st.textContent = '.u2-heat{display:flex;flex-direction:column;gap:2px}.u2-heat-row{display:flex;gap:2px;align-items:center}'
    + '.u2-heat-cell{display:block;flex:1;height:12px;border-radius:2px}.u2-heat-label{width:52px;font-size:11px}'
    + '.u2-meter{position:relative;height:10px;border-radius:3px;background:' + PAL.soft + ';overflow:hidden}.u2-meter i{display:block;height:100%}'
    + '.u2-meter[data-meter=signed] i,.u2-meter[data-meter=flow] i{position:absolute;top:0;height:100%}'
    + '.u2-cols{display:flex;gap:8px;align-items:flex-end}.u2-col{flex:1;display:flex;flex-direction:column;gap:4px}'
    + '.u2-col-box{height:70px;display:flex;align-items:flex-end;background:' + PAL.soft + ';position:relative}.u2-col-box i{display:block;width:100%}'
    + '.u2-col-box em{position:absolute;left:12%;right:12%;bottom:0;border:1.5px dashed;border-bottom:0;box-sizing:border-box}'
    + '.u2-tiles{position:relative;width:100%;aspect-ratio:1000/520}.u2-tile,.u2-tile-group{position:absolute;box-sizing:border-box}';
  document.head.append(st);
}
function shRefuse(why, read_from) {
  var b = el('div', 'u2-shape-break'); b.setAttribute('data-kind', 'refused'); b.setAttribute('data-word', 'BREAK');
  nothingHere(b, { word: 'BREAK', why: why, read_from: read_from || '' });
  return b;
}
function shScaleOk(sc) { return sc && Number(sc.max) > 0 && isFinite(Number(sc.max)) && (sc.curve == null || sc.curve === 'sqrt' || sc.curve === 'linear'); }
function shHTML(node, html) { if (html != null && html !== '') node.innerHTML = String(html); return node; }   /* a text of the page's, already escaped by it */
function shFrom(node, rf) { if (rf) node.setAttribute('data-read-from', rf); return node; }

/* HEAT GRID: rows of cells, one stored value a cell, shaded on one scale. spec: {rows: [{label, href, role (this row's side, over inkBy), cells: [v]}], head: [text]
   (a head row), mark (a column index outlined: cls.mark), flat (every cell a child of the grid, for a CSS grid), columns (the grid's
   template), scale {max, curve, floor}, within, zero, inkBy(v), none, tip(row, col, v) -> text, cls {grid, row, label, cell, head,
   mark, cellTag}, read_from}. .counts {cells, drawn, empty, flat}. */
function heatGrid(spec) {
  spec = spec || {}; shCSS();
  var rows = spec.rows, C = spec.cls || {};
  if (!Array.isArray(rows)) return shRefuse('the heat grid has no rows.', spec.read_from);
  if (!shScaleOk(spec.scale)) return shRefuse('the heat grid has no scale: max must be a number above 0 and the curve sqrt or linear.', spec.read_from);
  var g = shFrom(el('div', C.grid || 'u2-heat'), spec.read_from), n = { cells: 0, drawn: 0, empty: 0, flat: 0 }, bad = null;
  g.setAttribute('data-kind', 'heatGrid');
  if (spec.columns) g.style.gridTemplateColumns = spec.columns;
  if (Array.isArray(spec.head)) {
    var hr = spec.flat ? g : el('div', C.row || 'u2-heat-row');
    hr.append(el('span'));
    spec.head.forEach(function (t, j) { hr.append(el('span', (C.head || 'u2-heat-head') + (j === spec.mark ? ' ' + (C.mark || 'rep') : ''), t)); });
    if (!spec.flat) g.append(hr);
  }
  rows.forEach(function (r, i) {
    if (bad) return;
    r = r || {};
    var row = spec.flat ? g : el(r.href ? 'a' : 'div', C.row || 'u2-heat-row');
    var lb = el(spec.flat && r.href ? 'a' : 'span', C.label || 'u2-heat-label', r.label == null ? '' : String(r.label));
    if (r.href) (spec.flat ? lb : row).setAttribute('href', r.href);
    row.append(lb);
    (Array.isArray(r.cells) ? r.cells : []).forEach(function (v, j) {
      if (bad) return;
      var s = shInk(v, spec, r.role);
      if (s.refused) { bad = 'row ' + i + ', cell ' + j + ': ' + s.refused; return; }
      n.cells++; if (s.empty) n.empty++; else n.drawn++; if (s.flat) n.flat++;
      var c = el(C.cellTag || 'i', (C.cell || 'u2-heat-cell') + (j === spec.mark ? ' ' + (C.mark || 'rep') : ''));
      c.style.background = s.ink;
      var tp = typeof spec.tip === 'function' ? spec.tip(i, j, v) : null; if (tp) c.title = String(tp);
      row.append(c);
    });
    if (!spec.flat) g.append(row);
  });
  if (bad) return shRefuse(bad, spec.read_from);
  g.counts = n;
  return g;
}

/* THE SCALE UNDER A HEAT GRID: one strip per side, from the floor to the full ink, with its two end words. spec: {title,
   sides: [{role, lo, hi, text}], scale {curve, floor}, note, cls {wrap, title, end, bar}}. */
function shadeScale(spec) {
  spec = spec || {};
  var sc = spec.scale || {}, C = spec.cls || {}, w = el('div', C.wrap || 'u2-shade-scale'), bad = null;
  w.setAttribute('data-kind', 'shadeScale');
  if (spec.title) w.append(el('span', C.title || 't', spec.title));
  (spec.sides || []).forEach(function (s) {
    if (bad) return;
    if (!SH_ROLE[s.role]) { bad = 'the scale names role "' + s.role + '"; the kit shades by role only.'; return; }
    var stops = [0, 0.25, 0.5, 0.75, 1].map(function (f) { return shade(s.role, shStrength(f, { max: 1, curve: sc.curve, floor: sc.floor })) + ' ' + (f * 100) + '%'; });
    var bar = el('span', C.bar || 'bar'); bar.style.background = 'linear-gradient(90deg,' + stops.join(',') + ')';
    w.append(el('span', C.end || 'num', s.lo == null ? '' : String(s.lo)), bar, el('span', C.end || 'num', s.hi == null ? '' : String(s.hi)));
    if (s.text) w.append(el('span', C.title || 't', s.text));
  });
  if (bad) return shRefuse(bad);
  if (spec.note) w.append(el('span', C.title || 't', spec.note));
  return w;
}

/* A SWATCH for a legend: a role at a strength ({role, f}), or a value on a heat spec ({v, spec}). cls: the page's swatch class. */
function shadeSwatch(o, cls) {
  o = o || {};
  var ink = o.spec ? shInk(o.v, o.spec) : (shade(o.role, o.f == null ? 1 : o.f) ? { ink: shade(o.role, o.f == null ? 1 : o.f) } : { refused: 'the swatch names role "' + o.role + '".' });
  if (ink.refused) return shRefuse(ink.refused);
  var s = el('span', cls || 'sw'); s.setAttribute('data-kind', 'shadeSwatch'); s.style.background = ink.ink;
  return s;
}

/* THE TILE MAP: groups of items, each a tile whose area is its weight (squarified, the layout of Bruls, Huizing and van Wijk), shaded
   by its value on a heat spec. spec: {groups: [{name, w (the group's total weight, the page's), items: [{key, w, v, href, tip, data}]}], W, H (the layout's units), ink (a heat
   spec: scale, within, inkBy, none), content(item, rect) -> html or null (null: too small to name, the key is listed in .small),
   groupMin [w, h] (a group's name is drawn when its block is at least this big), cls {map, tile, group}, read_from}. The weights
   are the file's; the kit only lays them out. .small = the keys of the tiles too small to name; .counts {tiles, groups}. */
function squarify(items, x, y, w, h) {
  var out = [], rest = items.slice(), tot = rest.reduce(function (a, b) { return a + b.w; }, 0);
  if (!rest.length || tot <= 0) return out;
  var scale = w * h / tot;
  rest = rest.map(function (r) { return { r: r, a: r.w * scale }; });
  function worst(row, side) {
    var s = row.reduce(function (a, b) { return a + b.a; }, 0), mx = Math.max.apply(null, row.map(function (r) { return r.a; })),
        mn = Math.min.apply(null, row.map(function (r) { return r.a; }));
    return Math.max(side * side * mx / (s * s), s * s / (side * side * mn));
  }
  while (rest.length) {
    var side = Math.min(w, h), row = [rest[0]], i = 1;
    while (i < rest.length && worst(row.concat([rest[i]]), side) <= worst(row, side)) { row.push(rest[i]); i++; }
    var s = row.reduce(function (a, b) { return a + b.a; }, 0), o = 0;
    if (w >= h) { var cw = s / h; row.forEach(function (q) { var qh = q.a / cw; out.push({ r: q.r, x: x, y: y + o, w: cw, h: qh }); o += qh; }); x += cw; w -= cw; }
    else { var rh = s / w; row.forEach(function (q) { var qw = q.a / rh; out.push({ r: q.r, x: x + o, y: y, w: qw, h: rh }); o += qw; }); y += rh; h -= rh; }
    rest = rest.slice(row.length);
  }
  return out;
}
function treemap(spec) {
  spec = spec || {}; shCSS();
  var G = spec.groups, C = spec.cls || {}, W = spec.W || 1000, Hh = spec.H || 520, ink = spec.ink || {};
  if (!Array.isArray(G)) return shRefuse('the tile map has no groups.', spec.read_from);
  if (!shScaleOk(ink.scale)) return shRefuse('the tile map has no ink scale: max must be a number above 0.', spec.read_from);
  var bad = null;
  G.forEach(function (g, i) { if (!bad && !(shNum(g.w) > 0)) bad = 'group ' + i + ' ("' + g.name + '") needs its weight w above 0 (the page\'s total: the kit sums nothing).';
    (g.items || []).forEach(function (t) { if (!bad && !(shNum(t.w) > 0)) bad = 'group ' + i + ', "' + t.key + '": a tile needs a weight above 0.'; }); });
  if (bad) return shRefuse(bad, spec.read_from);
  var m = shFrom(el('div', C.map || 'u2-tiles'), spec.read_from), small = [], nt = 0, gm = spec.groupMin || [90, 40];
  m.setAttribute('data-kind', 'treemap');
  function pc(v, of) { return (v / of * 100).toFixed(3) + '%'; }
  function place(node, r) { node.style.left = pc(r.x, W); node.style.top = pc(r.y, Hh); node.style.width = pc(r.w, W); node.style.height = pc(r.h, Hh); }
  var labels = [];
  squarify(G.map(function (g) { return { g: g, w: Number(shNum(g.w)) }; }), 0, 0, W, Hh)
    .forEach(function (B) {
      var g = B.r.g;
      squarify((g.items || []).map(function (t) { return { t: t, w: Number(shNum(t.w)) }; }), B.x, B.y, B.w, B.h).forEach(function (T) {
        if (bad) return;
        var t = T.r.t, s = shInk(t.v, ink);
        if (s.refused) { bad = '"' + t.key + '": ' + s.refused; return; }
        var a = el(t.href ? 'a' : 'div', C.tile || 'u2-tile'); if (t.href) a.setAttribute('href', t.href);
        if (t.data) Object.keys(t.data).forEach(function (k) { a.setAttribute('data-' + k, t.data[k]); });
        place(a, T); a.style.background = s.ink; if (t.tip) a.title = String(t.tip);
        var inner = typeof spec.content === 'function' ? spec.content(t, T) : null;
        if (inner == null) small.push(t.key); else shHTML(a, inner);
        m.append(a); nt++;
      });
      if (B.w >= gm[0] && B.h >= gm[1]) { var lb = el('span', C.group || 'u2-tile-group'); place(lb, B); lb.append(el('i', null, g.name == null ? '' : String(g.name))); labels.push(lb); }
    });
  if (bad) return shRefuse(bad, spec.read_from);
  labels.forEach(function (l) { m.append(l); });
  m.small = small; m.counts = { tiles: nt, groups: labels.length };
  return m;
}

/* A METER: one horizontal track and what a value does on it. spec.kind:
     'fill'   {f (0..1, the share filled) or v and max (f = |v| / max), role, track {role, f}}: a bar from the left;
     'signed' {v, max, mid (false: no middle rule)} or {f, side 'up' or 'down'} (a half share the caller holds): from the middle,
              right in money's ink for v >= 0 (side up), left in bleed's below;
     'mark'   {pos (0..1) or v on lo..hi, mid, track {from, to, f}}: a marker at pos on a track from one side's ink to the other's;
     'parts'  {parts: [{n, role, f, html, tip, textInk}]}: one row of parts, each as wide as its count (flex), in its role's ink;
     'flow'   {segs: [{a, b, role, tip}], lo, hi, marks: [{at, cls}], step (px between rows)}: each segment a bar from a to b on lo..hi
              (the caller's running total: the kit adds nothing), the marks as rules (zero, the net).
   height (px) and opacity of the track; cls {track, fill, mid, mark}; a value that is not a number draws an empty track (the caller
   prints the word beside it). */
function meter(spec) {
  spec = spec || {}; shCSS();
  var C = spec.cls || {}, tr = el('div', C.track || 'u2-meter'), k = spec.kind;
  tr.setAttribute('data-kind', 'meter'); tr.setAttribute('data-meter', k || '');
  if (shNum(spec.height) > 0) tr.style.height = shNum(spec.height) + 'px';
  if (shNum(spec.opacity) !== null) tr.style.opacity = String(shNum(spec.opacity));
  function pct(x) { return (Math.max(0, Math.min(1, x)) * 100).toFixed(2) + '%'; }
  function trackInk(t) { if (!t) return true; var s = shade(t.role, t.f == null ? 1 : t.f); if (!s) return false; tr.style.background = s; return true; }
  if (k === 'fill') {
    if (!SH_ROLE[spec.role]) return shRefuse('the meter names role "' + spec.role + '"; the kit fills by role only.');
    if (!trackInk(spec.track)) return shRefuse('the meter track names role "' + (spec.track || {}).role + '".');
    var f = shNum(spec.f);
    if (f === null && shNum(spec.v) !== null && shNum(spec.max) > 0) f = Math.abs(shNum(spec.v)) / shNum(spec.max);
    if (f !== null) { var i = el('i', C.fill || null); i.style.width = pct(f); i.style.background = PAL[spec.role]; tr.append(i); }
    return tr;
  }
  if (k === 'signed') {
    var v = shNum(spec.v), mx = shNum(spec.max), sf = shNum(spec.f), up = spec.side ? spec.side === 'up' : v >= 0;
    if (spec.mid !== false) tr.append(el('span', C.mid || 'mid'));
    var share = sf !== null ? Math.max(0, Math.min(1, sf)) : (v !== null && mx > 0 ? Math.min(1, Math.abs(v) / mx) : null);
    if (share !== null) {
      var b = el('i', up ? 'up' : 'down');
      b.style[up ? 'left' : 'right'] = '50%'; b.style.width = (share * 50).toFixed(2) + '%';
      b.style.background = up ? PAL.money : PAL.bleed; tr.append(b);
    }
    return tr;
  }
  if (k === 'mark') {
    var t = spec.track || {}, fa = t.f == null ? 1 : t.f;
    var a0 = shade(t.from || 'bleed', fa), a1 = shade(t.to || 'money', fa);
    if (!a0 || !a1) return shRefuse('the meter track names a role that is not the kit\'s.');
    tr.style.backgroundImage = 'linear-gradient(90deg,' + a0 + ',transparent 50%,' + a1 + ')';
    if (spec.mid) tr.append(el('span', C.mid || 'gmid'));
    var p = shNum(spec.pos), mv = shNum(spec.v), mlo = shNum(spec.lo), mhi = shNum(spec.hi);
    if (p === null && mv !== null && mlo !== null && mhi !== null && mhi > mlo) p = (mv - mlo) / (mhi - mlo);
    if (p !== null) { var mk = el('span', C.mark || 'gmk'); mk.style.left = pct(p); tr.append(mk); }
    return tr;
  }
  if (k === 'parts') {
    var bad = null;
    (spec.parts || []).forEach(function (q) {
      if (bad) return;
      var n = shNum(q.n), ink = shade(q.role, q.f == null ? 1 : q.f);
      if (!ink) { bad = 'a part names role "' + q.role + '".'; return; }
      if (!(n > 0)) return;
      var e = el('i'); e.style.flex = n + ' 1 0'; e.style.background = ink; if (q.tip) e.title = String(q.tip);
      if (q.textInk && PAL[q.textInk] && SH_ROLE[q.textInk]) e.style.color = PAL[q.textInk];
      shHTML(e, q.html); tr.append(e);
    });
    return bad ? shRefuse(bad) : tr;
  }
  if (k === 'flow') {
    var lo = shNum(spec.lo), hi = shNum(spec.hi), sp = (hi - lo) || 1, X = function (x) { return ((x - lo) / sp * 100).toFixed(2) + '%'; }, bad2 = null;
    if (lo === null || hi === null) return shRefuse('the flow meter needs lo and hi.');
    (spec.segs || []).forEach(function (g, j) {
      if (bad2) return;
      var A = shNum(g.a), B = shNum(g.b);
      if (A === null || B === null) { bad2 = 'segment ' + j + ' has no a or b.'; return; }
      var role = g.role || (B >= A ? 'money' : 'bleed'); if (!SH_ROLE[role]) { bad2 = 'segment ' + j + ' names role "' + role + '".'; return; }
      var e = el('i', B >= A ? 'up' : 'down'), l = Math.min(A, B), u = Math.max(A, B);
      e.style.top = (2 + j * (spec.step || 12)) + 'px'; e.style.left = X(l); e.style.width = Math.max(0.4, (u - l) / sp * 100).toFixed(2) + '%';
      e.style.background = PAL[role]; if (g.tip) e.title = String(g.tip); tr.append(e);
    });
    if (bad2) return shRefuse(bad2);
    (spec.marks || []).forEach(function (m) { var at = shNum(m.at); if (at === null) return; var r = el('b', m.cls || null); r.style.left = X(at); tr.append(r); });
    return tr;
  }
  return shRefuse('the meter kind "' + k + '" is not fill, signed, mark, parts or flow.');
}

/* A WORD IN A ROLE'S INK (UI2 V2.31; LIVE4 review UI-162937 item A): a page that colours a word or a glyph by a value asks the kit for the
   span, so its colour is a kit role (money, bleed, mark, ink, dim, tape, faint) at a strength, never a page colour. o: {role, text, f, cls}.
   A role that is not the kit's refuses with BREAK. */
function inkWord(o) {
  o = o || {};
  var ink = shade(o.role, o.f == null ? 1 : o.f);
  if (!ink) return shRefuse('the word names role "' + o.role + '"; the kit inks by role only.');
  var w = el('span', o.cls || null, o.text == null ? '' : String(o.text)); w.setAttribute('data-kind', 'inkWord'); w.style.color = ink;
  return w;
}

/* COLUMNS: one column a value, rising from the bottom of its box. spec: {cols: [{top, label, sub (html of the page's), v (or f, a
   height share 0..1 the caller already holds), role (else money for v >= 0, bleed below), behind {v, tip} (a second, outlined
   column behind, e.g. the median coin), halves [{f, role}, {f, role}] (a top half rising and a bottom half hanging, for two sides of
   one hour), tag ('div' or 'button'), attrs {}, tip}], max, min (the least height in %, for a value that is not 0), round (whole
   percents), span (true: spans, for columns inside a button), cls {wrap, col, top, box, bar, behind, label, half}}. A column without a number has an empty box. */
function columns(spec) {
  spec = spec || {}; shCSS();
  var C = spec.cls || {}, w = el('div', C.wrap || 'u2-cols'), mx = shNum(spec.max), bad = null;
  w.setAttribute('data-kind', 'columns');
  function hgt(c) {
    if (c.f != null) { var f = shNum(c.f); return f === null ? null : Math.max(0, Math.min(1, f)) * 100; }
    var v = shNum(c.v); if (v === null || !(mx > 0)) return v === null ? null : 0;
    var h = Math.abs(v) / mx * 100; if (spec.round) h = Math.round(h);
    return v === 0 ? 0 : Math.max(spec.min || 0, h);
  }
  function bar(cls, h, role, v) {
    var ink = shade(role || (shNum(v) !== null && shNum(v) < 0 ? 'bleed' : 'money'), 1);
    if (!ink) { bad = 'a column names role "' + role + '".'; return null; }
    var i = el(cls === 'behind' ? 'em' : 'i', (shNum(v) !== null && shNum(v) < 0) ? 'down' : 'up');
    i.style.height = (h || 0).toFixed(2).replace(/\.00$/, '') + '%';
    if (cls === 'behind') i.style.borderColor = ink; else i.style.background = ink;
    return i;
  }
  (spec.cols || []).forEach(function (c, j) {
    if (bad) return;
    var col = el(c.tag || 'div', C.col || 'u2-col');
    if (c.tag === 'button') col.setAttribute('type', 'button');
    if (c.attrs) Object.keys(c.attrs).forEach(function (k) { col.setAttribute(k, c.attrs[k]); });
    if (c.tip) col.title = String(c.tip);
    var tg = spec.span ? 'span' : 'div';
    if (c.top != null) col.append(shHTML(el(tg, C.top || 'u2-col-top'), c.top));
    if (Array.isArray(c.halves)) {
      c.halves.forEach(function (hv, k) {
        var half = el('div', (C.half || 'u2-col-half') + (k ? ' bt' : ' tp'));
        var f = shNum(hv && hv.f);
        if (f === null) half.append(el('span', 'nd', '·'));
        else { var ink = shade(hv.role, 1); if (!ink) { bad = 'column ' + j + ' half ' + k + ' names role "' + hv.role + '".'; return; }
               var i = el('i'); i.style.height = (Math.max(0, Math.min(1, f)) * 100).toFixed(1) + '%'; i.style.background = ink; half.append(i); }
        col.append(half);
      });
    } else {
      var box = el(tg, C.box || 'u2-col-box');
      if (c.behind) { var bh = hgt(c.behind); var e = bar('behind', bh === null ? 0 : bh, c.behind.role, c.behind.v); if (!e) return; if (c.behind.tip) e.title = String(c.behind.tip); box.append(e); }
      var h = hgt(c), b = bar('bar', h === null ? 0 : h, c.role, c.v); if (!b) return;
      box.append(b); col.append(box);
    }
    if (c.label != null) col.append(shHTML(el(tg, C.label || 'u2-col-label'), c.label));
    w.append(col);
  });
  if (bad) return shRefuse(bad);
  return w;
}

/* ── THE CHAT (UI2 V2.45, V2.46 look: trading logo, trade-arrow button, full width centered; UI seat, 4 Nov 2026; look approved 4 Nov 08:29Z). Two functions: chatThread draws the
   saved events of a chat, chatComposer draws the one box you write in. They PLACE what the runner sent; they compute nothing. Text is always put with textContent. */
function chatCSS() {
  var id = 'u2c-chat';
  if (document.getElementById(id)) return '';
  var st = el('style'); st.id = id;
  var SERIF = "'Iowan Old Style','Charter',Georgia,serif";
  st.textContent =
    'main:has(.chat-main){max-width:none;margin:0}.chat-main{width:100%}' +
    '.chat-wrap{max-width:860px;width:100%;margin:0 auto}' +
    '.chat-main{display:flex;flex-direction:column;min-height:calc(100vh - 7em)}.chat-thread{flex:1}.chat-main:has(.chat-greet) .chat-thread{flex:0}' +
    '.chat-dock{position:sticky;bottom:0;background:var(--page,#0e1116);padding:.6em 0 1em}.chat-main:has(.chat-greet) .chat-dock{position:static}' +
    '.chat-greet{display:flex;align-items:center;justify-content:center;gap:12px;font:30px/1.2 ' + SERIF + ';margin:14vh 0 1.1em;text-align:center}' +
    '.chat-user{background:var(--card2,#1a2029);border-radius:18px;padding:.6em 1em;margin:0 0 1.4em auto;width:fit-content;max-width:85%;white-space:pre-wrap;word-break:break-word}' +
    '.chat-claude{font:16.5px/1.7 ' + SERIF + ';color:var(--ink,#eef2f7);margin:0 0 1.3em;word-break:break-word}' +
    '.chat-claude p{margin:0 0 .8em}.chat-claude ul{margin:0 0 .8em 1.2em;padding:0}' +
    '.chat-claude code{font:.86em var(--mono,monospace);background:rgba(255,255,255,.07);padding:.05em .35em;border-radius:5px}' +
    '.chat-claude pre{font:12.5px/1.5 var(--mono,monospace);background:var(--card,#151a21);border-radius:10px;padding:.8em 1em;overflow-x:auto;margin:0 0 .8em}' +
    '.chat-steps{margin:0 0 1.1em;font:13px system-ui,sans-serif}' +
    '.chat-steps button{all:unset;cursor:pointer;color:var(--muted,#79828e);display:flex;gap:.5em;align-items:center}' +
    '.chat-steps button:hover{color:var(--ink2,#aeb7c2)}' +
    '.chat-steps ul{display:none;margin:.45em 0 0 1.4em;padding:0;color:var(--muted,#79828e);font:12px var(--mono,monospace);list-style:none}' +
    '.chat-steps.open ul{display:block}.chat-steps.open .chat-car{transform:rotate(90deg)}.chat-car{display:inline-block;transition:transform .15s}' +
    '.chat-dot{width:6px;height:6px;border-radius:50%;background:var(--accent,#3987e5);animation:chatpulse 1.2s ease-in-out infinite}' +
    '@keyframes chatpulse{50%{opacity:.25}}@media (prefers-reduced-motion:reduce){.chat-dot{animation:none}}' +
    '.chat-err{color:var(--ink2,#aeb7c2);border:1px solid var(--line,rgba(255,255,255,.065));border-radius:10px;padding:.5em .8em;margin:0 0 1.1em;font:13px system-ui,sans-serif}' +
    '.chat-box{background:var(--card2,#1a2029);border-radius:20px;padding:.75em 1em .55em}' +
    '.chat-ta{display:block;width:100%;background:none;border:0;outline:0;resize:none;color:var(--ink,#eef2f7);font:15px/1.5 system-ui,sans-serif;max-height:200px}' +
    '.chat-row{display:flex;justify-content:flex-end;margin-top:.3em}' +
    '.chat-send{width:32px;height:32px;border-radius:50%;border:0;background:var(--accent,#3987e5);color:#0e1116;font:600 16px system-ui,sans-serif;cursor:pointer;transition:background .12s,transform .12s;display:inline-flex;align-items:center;justify-content:center;padding:0}' +
    '.chat-send:active{transform:scale(.94)}.chat-send.stop{background:var(--overlay,#202734);color:var(--ink2,#aeb7c2)}' +
    '.chat-hint{display:flex;justify-content:space-between;color:var(--muted,#79828e);font:12px system-ui,sans-serif;padding:.55em .5em 0}' +
    '.chat-hint .chat-nudge{color:var(--ink2,#aeb7c2)}';
  document.head.appendChild(st);
  return '';
}

/* inline `code` and **bold**, as nodes, never as markup */
function chatInline(host, s) {
  String(s).split(/(`[^`]+`|\*\*[^*]+\*\*)/).forEach(function (part) {
    if (!part) return;
    if (part.charAt(0) === '`' && part.length > 2) host.append(el('code', null, part.slice(1, -1)));
    else if (part.slice(0, 2) === '**' && part.length > 4) host.append(el('b', null, part.slice(2, -2)));
    else host.append(part);
  });
}
/* Claude's text: paragraphs, "- " lists and ``` code blocks; anything else stays as written */
function chatText(host, text) {
  String(text).split(/```[^\n]*\n?/).forEach(function (seg, i) {
    if (i % 2) { host.append(el('pre', null, seg.replace(/\n$/, ''))); return; }
    seg.split(/\n{2,}/).forEach(function (para) {
      if (!para.trim()) return;
      var lines = para.split('\n');
      if (lines.every(function (l) { return /^\s*[-*] /.test(l); })) {
        var ul = el('ul');
        lines.forEach(function (l) { var li = el('li'); chatInline(li, l.replace(/^\s*[-*] /, '')); ul.append(li); });
        host.append(ul);
      } else { var p = el('p'); chatInline(p, para.replace(/\n/g, ' ')); host.append(p); }
    });
  });
}
/* the saved events of one chat -> the blocks drawn (user message, folded steps, answer, error). Deltas are the answer; a finished turn that streamed none shows its result text. */
function chatBlocks(events) {
  var blocks = [], cur = null, turnText = false, ended = true;
  (events || []).forEach(function (e) {
    if (e.k === 'user') { blocks.push({ kind: 'user', text: e.t }); cur = null; turnText = false; ended = false; return; }
    if (e.k === 'tool') {
      if (!cur || cur.kind !== 'steps') { cur = { kind: 'steps', lines: [], pending: 0 }; blocks.push(cur); }
      cur.lines.push(e.line || e.name); cur.pending++; return;
    }
    if (e.k === 'tool_done') {
      for (var i = blocks.length - 1; i >= 0; i--) if (blocks[i].kind === 'steps' && blocks[i].pending > 0) { blocks[i].pending--; break; }
      return;
    }
    if (e.k === 'text') {
      if (!cur || cur.kind !== 'answer') { cur = { kind: 'answer', text: '' }; blocks.push(cur); }
      cur.text += e.t; turnText = true; return;
    }
    if (e.k === 'done') { if (!turnText && e.text) blocks.push({ kind: 'answer', text: e.text }); cur = null; ended = true; return; }
    if (e.k === 'error') { blocks.push({ kind: 'error', text: e.t }); cur = null; ended = true; }
  });
  return { blocks: blocks, live: !ended };
}
/* The logo: three rising candlesticks (wick, body) in the accent blue; the middle one dips so it reads as a chart, not a bar graph. Drawn with the same svgEl as every chart. */
function chatMark() {
  var s = svgEl('svg', { width: 30, height: 30, viewBox: '0 0 30 30', 'aria-hidden': 'true' }), col = '#5b9dff';
  [[6, 16, 26, 11, 22], [15, 8, 24, 13, 19], [24, 3, 17, 5, 13]].forEach(function (c) {      // x, wick top, wick bottom, body top, body bottom
    s.append(svgEl('line', { x1: c[0], y1: c[1], x2: c[0], y2: c[2], stroke: col, 'stroke-width': 1.8, 'stroke-linecap': 'round' }));
    s.append(svgEl('rect', { x: c[0] - 3, y: c[3], width: 6, height: c[4] - c[3], rx: 1.4, fill: col }));
  });
  return s;
}
/* The send button's arrow: a rising trend line with its head (stop stays the square). */
function chatTrend() {
  var s = svgEl('svg', { width: 18, height: 18, viewBox: '0 0 18 18', 'aria-hidden': 'true', fill: 'none', stroke: 'currentColor', 'stroke-width': 2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
  s.append(svgEl('polyline', { points: '2,13 7,8 10,11 16,4' }), svgEl('polyline', { points: '11,4 16,4 16,9' }));
  return s;
}
/* chatThread(host, events, o): o.greeting = the line shown while the chat is empty. Returns {blocks, live}. The logo is the trading mark in the accent blue (orange stays the lost-money signal). */
function chatThread(host, events, o) {
  o = o || {};
  chatCSS();
  var m = chatBlocks(events), wrap = el('div', 'chat-wrap');
  if (!m.blocks.length) {
    var g = el('div', 'chat-greet'); g.append(chatMark(), el('span', null, o.greeting || 'Hello'));
    wrap.append(g);
  }
  m.blocks.forEach(function (b, i) {
    if (b.kind === 'user') { wrap.append(el('div', 'chat-user', b.text)); return; }
    if (b.kind === 'answer') { var a = el('div', 'chat-claude'); chatText(a, b.text); wrap.append(a); return; }
    if (b.kind === 'error') { wrap.append(el('div', 'chat-err', '⚠ ' + b.text)); return; }
    var box = el('div', 'chat-steps'), btn = el('button'), ul = el('ul');
    var working = m.live && i === m.blocks.length - 1 || b.pending > 0 && m.live;
    btn.setAttribute('aria-expanded', 'false');
    btn.append(el('span', 'chat-car', '▸'), el('span', null, b.lines.length + (b.lines.length === 1 ? ' step: ' : ' steps: ') + b.lines[b.lines.length - 1]));
    if (working) btn.append(el('span', 'chat-dot'));
    btn.addEventListener('click', function () { var op = box.className.indexOf('open') < 0; box.className = 'chat-steps' + (op ? ' open' : ''); btn.setAttribute('aria-expanded', String(op)); });
    b.lines.forEach(function (l) { ul.append(el('li', null, l)); });
    box.append(btn, ul); wrap.append(box);
  });
  if (m.live && m.blocks.length && m.blocks[m.blocks.length - 1].kind === 'user') {
    var w = el('div', 'chat-steps'), wb = el('button'); wb.append(el('span', null, 'Thinking'), el('span', 'chat-dot')); w.append(wb); wrap.append(w);
  }
  if (host.replaceChildren) host.replaceChildren(wrap); else { host.children = []; host.textContent = ''; host.append(wrap); }
  return m;
}
/* chatComposer(host, o): o.placeholder, o.hint (left, under the box), o.model (right), o.onsend(text), o.onstop(). Enter sends, Shift+Enter is a new line.
   Returns {set(busy), focus(), words(hint, model), ta, send}; while busy the button is Stop. An empty send says so in the hint line instead of being disabled. */
function chatComposer(host, o) {
  o = o || {};
  chatCSS();
  var box = el('div', 'chat-box'), ta = el('textarea', 'chat-ta'), row = el('div', 'chat-row'), send = el('button', 'chat-send');
  var hint = el('div', 'chat-hint'), hl = el('span', null, o.hint || ''), st = { busy: false };
  ta.rows = 1; ta.placeholder = o.placeholder || 'Ask about the data';
  send.type = 'button';
  function grow() { ta.style.height = 'auto'; ta.style.height = Math.min(ta.scrollHeight || 24, 200) + 'px'; }
  function paint() {
    send.className = 'chat-send' + (st.busy ? ' stop' : ''); send.replaceChildren(st.busy ? '■' : chatTrend());
    send.setAttribute('aria-label', st.busy ? 'Stop' : 'Send');
  }
  function fire() {
    var v = ta.value.trim();
    if (st.busy) return;
    if (!v) { hl.textContent = 'Write a question first'; hl.className = 'chat-nudge'; return; }
    hl.textContent = o.hint || ''; hl.className = '';
    ta.value = ''; grow();
    if (o.onsend) o.onsend(v);
  }
  send.addEventListener('click', function () { if (st.busy) { if (o.onstop) o.onstop(); } else fire(); });
  ta.addEventListener('input', grow);
  ta.addEventListener('keydown', function (e) { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { if (e.preventDefault) e.preventDefault(); fire(); } });
  row.append(send); box.append(ta, row); var mdl = el('span', null, o.model || ''); hint.append(hl, mdl);
  var wrap = el('div', 'chat-wrap chat-dock'); wrap.append(box, hint);
  if (host.replaceChildren) host.replaceChildren(wrap); else { host.children = []; host.textContent = ''; host.append(wrap); }
  paint();
  return { set: function (b) { st.busy = !!b; paint(); }, focus: function () { ta.focus(); }, words: function (h, md) { o.hint = h; hl.textContent = h; mdl.textContent = md; }, ta: ta, send: send };
}

/* ── THE EXPORT SURFACE. The manual (CHART_CANON_V1.md) documents exactly these names,
   and a check refuses if the two ever disagree. ── */

return {
  /* palette and glyphs */
  palette: palette, glyphs: glyphs, moneyColour: moneyColour, moneyGlyph: moneyGlyph,
  /* the time chart over the chart library (V2.15, refactor R4b) */
  chartLib: chartLib, timePoints: timePoints, timeChart: timeChart,
  /* the one table over dataTable (V2.16, refactor R4c) */
  tableModel: tableModel, table: table,
  /* the shapes of a report page (V2.29, refactor R5 finished) */
  heatGrid: heatGrid, shadeScale: shadeScale, shadeSwatch: shadeSwatch, treemap: treemap, meter: meter, columns: columns, inkWord: inkWord,
  /* primitives and provenance */
  svgEl: svgEl, svgText: svgText, why: why, unwrap: unwrap, isWord: isWord, el: el,
  /* formatters */
  clock: clock, clockEnd: clockEnd, utcTime: utcTime, pp: pp, put: put, wordChip: wordChip,
  nothingHere: nothingHere, cell: cell,
  moneyCell: moneyCell, chip: chip, legend: legend, standInOffer: standInOffer,
  factLine: factLine,
  /* the window */
  winRead: winRead, winClamp: winClamp, winSave: winSave, winLabel: winLabel,
  addrSave: addrSave, addrRead: addrRead, refetch: refetch, busy: busy,
  raf: raf, repaint: repaint, tickStep: tickStep,
  /* the frame */
  frame: frame, band: band, scale: scale, extent: extent, fromIndex: fromIndex, spark: spark,
  /* the grid, axes and furniture */
  grid: grid, niceTicks: niceTicks,
  timeAxis: timeAxis, valueScale: valueScale, zeroRule: zeroRule, title: title, note: note,
  /* the series */
  grains: grains, grainLabel: grainLabel, grainControl: grainControl,
  spanLanes: spanLanes, pairedBars: pairedBars, twinSteps: twinSteps, bySelect: bySelect,
  labelledCounts: labelledCounts, moneyTaken: moneyTaken,
  chartDials: chartDials, censusStrip: censusStrip, runStrip: runStrip,
  comboPanel: comboPanel,
  endLabels: endLabels, stepAt: stepAt, stepFamily: stepFamily,
  line: line, step: step, candles: candles, bucket: bucket, bars: bars, zones: zones,
  gaps: gaps, gapRuns: gapRuns, pins: pins, trades: trades, rangeBand: rangeBand,
  /* the map, the axes and the controls */
  overview: overview, attachAxes: attachAxes, axisHandles: axisHandles,
  windowLabel: windowLabel, absentBand: absentBand, laneLabel: laneLabel,
  crosshair: crosshair, dayStrip: dayStrip,
  segmented: segmented, dropdown: dropdown, modelPicker: modelPicker,
  lensToggle: lensToggle, monthGrid: monthGrid, dayStepper: dayStepper,
  seriesInk: seriesInk, seriesSwatch: seriesSwatch, multiPick: multiPick,
  dayTape: dayTape, priceTape: priceTape, selectionChart: selectionChart,
  laneOrder: laneOrder,
  byTradesTable: byTradesTable, ruler: ruler,
  dataTable: dataTable, timeCell: timeCell, carriers: carriers,
  marketCard: marketCard, fifthStrip: fifthStrip, registerTable: registerTable, fireTrail: fireTrail,
  tagStrip: tagStrip, streamStrip: streamStrip, stepRuns: stepRuns, seriesBands: seriesBands,
  prefSave: prefSave, prefRead: prefRead, pickTree: pickTree, searchPick: searchPick, resizeEdge: resizeEdge,
  condAccount: condAccount,
  fingerprintChip: fingerprintChip, notDrawn: notDrawn,
  eventsTable: eventsTable, newsTable: newsTable, coverageChips: coverageChips,
  twinTotals: twinTotals,
  chatThread: chatThread, chatComposer: chatComposer,
  controlCSS: controlCSS
};
})();
