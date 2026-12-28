# CHART_CANON_V1 — THE CANONICAL CHART FUNCTIONS (UI2)



This file is that manual. **PAPER (F258).**

> **One copy (UI seat, 31 Oct 2026, UI2 V2.14):** until V2.13 this file held two copies one after the other; the older second copy is merged in (controlCSS's fix note, and condAccount, the UIM82 amendment, censusStrip and runStrip at the end). Each entry is here exactly once; guard G13 (tests/test_canon_v1.py) checks it.

---

## READ THIS FIRST — the four rules a caller never has to remember

Every function below already carries these. That is the point of the canon: you do not
re-implement a law, you call the function that holds it.

| rule | what the kit does for you |
|---|---|
| **F3880** (the owner is colour-blind) | one palette, no green, no red. Blue = made money, orange = lost money, amber = a marked span. A **glyph rides beside every colour**, so a chart reads in greyscale. Never write a hex colour in a face; call `palette()`. |
| **G3** (absences wear a word) | `wordChip`, `cell`, `put`, `absentBand`, `gaps` all print a WORD — never a blank, never a zero, never `undefined`. |
| **F7058 R6** (place and filter, never compute) | not one function here sums, averages, interpolates, re-buckets or fills. `line()` **breaks** on a missing value and never bridges it. Zoom changes **which** stored rows are drawn, never their grain. The only reduction in the kit is `extent()` — min and max, two permitted folds. |
| **provenance** | `why()` puts the fold sentence and the store path on the element itself. Every series function takes a `why` and passes it through. |

**One more, and it is what keeps this file honest:** every draw stamps `data-kind` and
tallies into `ch.counts`. A verification sweep can therefore measure **any** chart built
from this kit without knowing anything about the face that built it.

## WHERE IT LIVES, AND HOW A FACE GETS IT

- Code: `ui2_20260817/static/u2chart.js`, global `U2C`, loaded by `static/u2.html` **before**
  `u2.js`, so every face has it with no import.
- **A face composes. A face does not draw.** A face that calls `createElementNS` itself has
  left the canon, and check **C20 ONE_DRAW_PATH** measures exactly that.
- **This manual cannot drift.** Check **C21 CANON_MANUAL_COMPLETE** refuses when an export
  in `u2chart.js` has no `### name(...)` heading here, or a heading here names no export.
  Add a function → add its entry, or the sweep fails.

## THE SHAPE OF EVERY CHART

    var ch   = U2C.frame({ w:1180, h:430, left:52, right:56,
                           domain:[0,1440], win:state.win });
    var tape = U2C.band(ch, 'tape', 30, 250);
    U2C.scale(tape, lo, hi, 0.08);
    var g = U2C.grid(tape, { rows:5 });              // behind everything
    U2C.zones(tape, storms, { wash:true });          // marked spans
    U2C.gaps(tape, U2C.gapRuns(mids), { labelY:264 });
    U2C.line(tape, U2C.fromIndex(mids), { why: tape.loader });
    U2C.trades(tape, marks, {});
    U2C.valueScale(tape, { ticks:g.values, name:'price' });
    U2C.timeAxis(ch, { y:264, tickY:250 });
    U2C.attachAxes(ch, { plot:[30,250], timeAxis:[252,274],
                         valueAxis:[1124,1180,30,250], valueBand:tape,
                         onwin:function(w){ state.win = w; redraw(); },
                         onscale:function(r){ state.vscale = r; redraw(); } });
    host.append(ch.svg);

Order matters only for paint order: what you draw first sits behind.

---

# THE FUNCTIONS

## Palette and glyphs

### palette()
Returns the one colour table: `page card line ink dim faint ghost money bleed mark tape gap`.
**Never write a hex colour in a face.** Changing a colour is a one-line change here and it
reaches every chart.

### seriesInk(i)
**NAMING SEVERAL SERIES AT ONCE WITHOUT BREAKING THE COLOUR LAW.** Two collisions had to be resolved rather than papered
over.

**Blue is money and orange is bleed on every other chart here**, so a model line in either
hue would be read as profit or loss. The ramp avoids both: on an overlay these colours name
**models, not money**, and the money sign is still carried by `▲`/`▼` in the readout.

**And colour alone cannot carry identity (F3880).** Every entry pairs its hue with **its own
dash**, so eight series are told apart in greyscale, in a screenshot, and by a reader who
sees no colour at all. The legend swatch and the picker chip both draw the pair.

Hues are the colour-blind-safe qualitative set with the greens and pure reds removed — the
pairs deuteranopia and protanopia collapse. `i` wraps. → `{ink, dash}`.

### seriesSwatch(k, w)
**THE LITTLE LINE THAT NAMES A SERIES**, so no face draws one. It was hand-rolled in a face
within minutes of the ramp landing — three `createElementNS` calls in a table cell — and
**C20 caught it on the next run**. A picker chip, a legend and a table row all need the same
mark; they all get it here. `k` is an index or a `{ink, dash}`.

### multiPick(host, o)
**CHOOSE SEVERAL, NOT ONE.** A dropdown answers *"which one"*; this answers *"which of
these"*. Each chosen chip wears its own ink **and** dash, so the chip and the line it produced
are the same thing to look at. An item that cannot answer renders **disabled with its word** —
the same law `modelPicker` obeys, because a seat that carried no number must not be silently
selectable and then silently absent from the picture.

`o` `{items:[{value,label,group,disabled,why}], value:[chosen], max, onchange(list), label}`.

**Grouped by the store's own family.** Twenty-nine chips in one wrapped block is a wall to
scan, so items carrying a `group` are laid out in labelled rows. **The family is the one the
PRODUCER declares** — off the score file's own column — because a grouping the UI invents is
a claim about the seats that nobody made. Items with no family fall into one unnamed block
rather than disappearing.


**Amended 20261005: `o.compact`, ONE DIAL THAT PICKS SEVERAL, IN THE SPACE OF A DROPDOWN**. Closed, it reads like `dropdown()`: its label and how many of its
items are chosen. Open, a panel lists the items, one row each: the swatch of its line when chosen (the same `seriesInk` index
the chips use, so the row and its line are one thing to look at), its label, a dim `sub`, its sentence on hover. A click
toggles a row; when the panel closes (a click outside, the control, or Escape) `onchange` gets the whole chosen list ONCE, so
ticking three rows is one repaint. Items with a `group` get a heading row; `o.maxH` scrolls a long list. The chips are
unchanged when `compact` is not set. The Day tab draws one compact `multiPick` per producer, all sharing one chosen list.

**Amended again 20261005: `o.title`, `o.head`, `o.columns`: A DIAL WITH A NAME, A MEANING AND A TABLE** (for the Day tab: each bucket gets a readable name, and each dial explains what it shows). Each input is optional and printed as the caller hands it: words from
a store, never made here. `o.title` is the set's readable name, printed in the closed control between the label and the count,
inside the button (a click on the name opens the panel too). `o.head` `{title, text, from}` prints at the top of the open
panel: a title line, a paragraph with its own line breaks kept, and where the words came from. `o.columns` `[header]` lists the
items as ONE TABLE: the swatch, the label (under `o.nameHead`), one cell per column from `it.cells` (an item with no cells gets
`it.text` across the columns), `it.sub` (under `o.subHead`) and `it.note` as a dim line under its row; the group headings
span the table; a click on a row or its note toggles it. A repaint keeps the panel's scroll (ticking a row far down no longer
throws the reader back to the top), and the panel is placed inside the page: shifted left by what would run off the right
edge, never past the left one. The sheet (`controlCSS`) carries `.mpc-n`, `.mpc-c`, `.mpc-h*` and `.mpc-t`. The Day tab
names each producer's dial from the producer registry, opens it on the card's *What it is.* paragraph and tables the metrics
by the producer's own settings file (u2_read `l0b_dial_words`).

### glyphs()
The one glyph table: `up down exit pin storm squeeze cascade quiet carry`. These are what
make a chart readable without colour (F3880), so use these rather than inventing a symbol.

### moneyColour(v)
Blue when `v >= 0`, orange otherwise. The only place the money/bleed decision is made.

### moneyGlyph(v)
`▲` when `v >= 0`, `▼` otherwise. Always print it **beside** the colour, never instead of it.

## Primitives and provenance

### svgEl(name, attrs)
Create an SVG element. Null attributes are skipped. This is the only place in the platform
that calls `createElementNS`; a face calling it directly fails C20.

### svgText(attrs, text)
An SVG `<text>` with its content set safely.

### why(node, w, extra)
**Attach provenance.** Takes a wrapped payload value (`{v, read_from, fold}`), an absence
(`{word, why, read_from}`) or a plain string, and hangs a `<title>` carrying the fold
sentence and the store path. *Nothing should be drawn without this.*

### unwrap(w)
`w.v` when `w` is a wrapped payload value, otherwise `w`. Use everywhere instead of reaching
into `.v` by hand.

### isWord(w)
True when the value is an absence card (`{word: ...}`) rather than a value.

### el(tag, cls, text)
An HTML element. The DOM half of the kit uses it; faces may use it for layout.

## Formatters — printed the right way, once

### clock(m)
Minute-of-day → `HH:MM`, clamped to the day.

### clockEnd(m)
Same, but 1440 prints as `24:00` rather than wrapping to `00:00`. Use for the **end** of a
window or an axis.

### utcTime(t, o)
**AN EXCHANGE SECOND, PRINTED IN UTC: THE TIME LAW ON THE GLASS.** Added 20261001 (the UI lane,
LANE_PROMPT_UI_20261001 STEP 1). The record stamps a fire by its epoch second (`IDENTITY t =
1789863516.0`) and a reader needs the clock: `utcTime(t)` is `00:18:36`, `o.date` prefixes the
`YYYY-MM-DD`, `o.ms` keeps the milliseconds. It is a FORMAT of the stored second, never a new
number, and it cannot print local time (toISOString is UTC by definition). A value that is not a
finite number comes back AS STORED, so a `WORD<reason>` stays a word. Takes a wrapped value.

### pp(v, dp)
A signed percentage point. Uses the program's minus sign **U+2212**, not a hyphen — a hyphen
reads as a dash in a table.

### put(host, w, title)
**THE ONE WAY a payload value reaches an HTML cell.** Handles wrapped values, absence cards,
nested objects and nulls. Never `textContent` a payload directly: that is how `[object
Object]` and `undefined` reached this program's faces three times between them.

### wordChip(w)
An absence as a chip — the WORD on the face, the sentence on hover. Satisfies G3 without
becoming a paragraph.

### nothingHere(host, w, o)
**A MEASURED NOTHING, SAID IN A SENTENCE.** `wordChip` prints the WORD with its reason on
hover — right when a reader needs to know a *value* is absent. It is **not** right when the
answer itself is "nothing", because a bare `HAVE` tells a human nothing at all: **the
sentence IS the answer** and belongs on the glass, not one hover away.

Rule, 20260822: a day with no events says *"no scheduled events on this day"* —
because **a day with nothing scheduled is a fact, and an empty space is an unanswered
question.** That distinction is the one the whole program runs on (F6329).

`o.lead` overrides the leading sentence; the card's own `why` and `read_from` follow it.

### cell(w, fmt)
A stored value as an inline node: the number when there is one, the **WORD** when there is
not. **Build sentences from these, never by string-concatenating** — concatenation is what
put `pp over undefined positions` on a face.

### moneyCell(td, w, dp)
A money table cell: glyph, colour, tabular figures, and the fold sentence on hover.

### chip(txt, on, cls)
The one control shape on every face. `cls` of `jump` for a navigation chip, `off` for a
disabled one.

### standInOffer(host, offer, onpick)
THE DOOR OUT OF A REFUSAL. Draws the runs-on-disk an unaddressed line may be pointed at, as
raised accented BUTTONS with a plain-words lead and a STAND-IN warning under them.
`offer` is the read path's `{offers:[{id,home,n_days}], law}`; `onpick(o)` puts the choice on
the address. Returns the box, or `null` when there is nothing to offer.

**WHY IT IS A BUTTON AND NOT A CHIP.** The
first cut used `chip` — the click path was correct and proved through the real server, but
this page is covered in status chips and a control a reader cannot tell from a label is not a
control. It is NOT a fallback: nothing is read until it is pressed, and what it opens is
marked STAND-IN on every number afterwards.

### factLine(host, groups, o)
ONE OR TWO NAMED LINES OF FACTS, where a row of status pills used to sit. `groups` are
`[{name, items}]`; an item is `{name, value, card, why, warn}` — the name prints faint, the
value bright, pairs joined by ` · ` and each pair unbreakable. Returns the lines drawn, `[]`
when every group was empty.

**WHY IT EXISTS.** `.chip` is this program's CONTROL
shape — rounded, bordered, `cursor:pointer` — and the reader has learned that a pill is
something you press. His own screen carried thirteen and three could be pressed, so the live
controls were outnumbered by labels wearing their clothes. **A thing you can press is a pill;
a thing that only states a fact is text.** This is `standInOffer`'s lesson from the other
side: a label a reader cannot tell from a control is not a label either.

**"ONE OR 2" IS DECIDED BY THE CONTENT (`o.oneLineUpTo`, default 8), AND THAT IS MEASURED.**
The first cut always drew one line per group. On the COIN view — five facts, which had been
sharing a wrapped row with the line selector — two lines of their own made that header **42px
taller** while correctly removing every fake control from it. A compaction that can grow the
page is not finished, so few facts fold onto one line with each group named inline.

**WHAT COMPACTION MAY NOT COST.** G3 — an absence still wears its NAMED word on the face
(`△ NO-DIAL-SET`, class on the hover), never a blank and never a zero; the gate counts those
words before and after and they must not shrink. F3880 — the glyph rides in front of the
colour, so every warning reads in greyscale. And the hover keeps the pill's full sentence,
path and provenance: **detail moves to the hover, it is not deleted.**

### legend(host, items)
A chart legend from `[text, colour, hoverSentence, dash?]` tuples. **Short on the face, long on
hover** — a legend sits between a chart and the tables under it, so every line it grows is a
line of table the reader cannot see.

**Amended 20260823: the swatch draws the actual stroke.** about a chart whose legend named
both, in words, directly underneath. **Words did not answer it, because the question was about
a picture.** Pass a dash pattern as the fourth element (`''` for solid) and the swatch draws
the same stroke the series drew — the legend then shows what it is talking about instead of
describing it.

## The window — a filter, and nothing else

### winRead(domain, key)
Read the window off the address (`?win=a-b`), clamped to the domain. Default is the whole
domain.

### winClamp(w, domain, minSpan)
Force a window inside the domain and above a minimum span. Every window in the kit passes
through this, so no caller can produce an impossible one.

### winSave(w, domain, key)
Write the window to the address with `replaceState` — **never a navigation**. A window is
shareable, linkable and shootable; it never re-reads a store.

### winLabel(w, domain)
`13:00–14:00 · 60 of 1440 min`. The words a window wears.

### addrSave(key, value)
Put one piece of view state on the address with `replaceState` — **never a navigation**.
`winSave` does this for the window; anything else a face wants to make shareable and
shootable (the candle grain, a chosen tape) goes through here. **A face that calls
`history` itself has left the canon**, exactly as a face that calls `createElementNS` has.
A null or empty value removes the key.

### raf(fn)
**One run per animation frame, however many times it is asked.** The defect it exists to
kill: a drag fires `pointermove` 60–120 times a second, and the handler rebuilt the whole
page region **every single time** — on a 1,440-bar day, ~8,000 DOM nodes built and thrown
away per event, roughly a **million node creations a second**. The browser does not go slow
under that, **it dies**, and the tab comes back as *"this page keeps crashing"* with nothing
in the console to explain it. Coalescing to a frame here is not an optimisation, it is the
difference between a chart that works and a tab that crashes.

### repaint(map)
**NAMED PAINT REGIONS, so a knob repaints what it changed and nothing else.** 

    var paint = U2C.repaint({ chart: drawChart, controls: drawControls, table: drawTable });
    paint('chart')              // a zoom or a pan: only the picture moved
    paint('chart', 'table')     // a filter: the picture and the rows it lists
    paint()                     // a new payload: everything

Every call is **coalesced through `raf`**, so a hundred pointer events in a second produce at
most one repaint per frame, and asking for the same region twice before the frame runs paints
it once. Regions run **in the order they were declared**, so a face cannot get a half-built
page by asking in the wrong order. `paint.now()` flushes synchronously — use it for the first
paint, so the page never shows an empty frame.

**The judgement a caller has to make is which regions a knob actually changes**, and the
honest default is *fewer than you think*: a zoom changes the picture and the window label and
**not one table row**, because the window hides pixels and never arithmetic.

### refetch(patch, o)
**CHANGE WHAT THE PAGE SHOWS WITHOUT NAVIGATING TO IT.** 

**What it replaces:** a control that needed different *data* used to assign `location.href`.
That is a full browser navigation — the page goes white, **the scroll jumps to the top**,
every script re-runs, and the reader loses their place and their zoom. It looked like a
refresh because it *was* one.

**What it does:** writes the new view onto the address with `addrSave` (replaceState — the
view stays shareable, linkable and shootable exactly as before), fetches the **same route's**
payload, and hands it back. The face redraws its chart and, if it needs to, its tables.
Nothing else on the page is touched.

**Two things in it are why this is a canonical function and not four lines in a face.**
(1) **The stale-response guard.** Two quick picks fire two fetches, and the *slower* one can
land last and paint the view the reader did **not** choose — invisible on a fast machine,
permanent on a slow one. Every call takes a sequence number; a late arrival is dropped and
never drawn. (2) **A failed fetch never blanks the picture.** The old view stays up and the
face is handed a WORD saying so (G3) — an empty chart would claim the store is empty, which
is the F6329 defect in a picture.

`{onpayload, onerror, busy}` → a promise. **It never navigates.** To *leave* a page for
another face, use a plain link.

**Amended 20261005 (the combined Day tab): `o.extra`
`o.lane`.** `o.extra` `{k: v}` goes on the **fetched** url only, never on the address (`v` null drops a key): the Day tab asks
for one metric's series (`part=series&m=<id>`) when a metric is pinned or looked at, without the page's whole payload and
without moving the address. `o.lane` gives a call its **own** stale-response guard, so a series fetch never drops a page
fetch and a page fetch never drops a series fetch; inside one lane the newest call still wins. Without them it is the
function it was.

### busy(node, on)
**The one busy look**, so no face invents a spinner. It **dims and stops taking clicks; it
does not blank** — blanking is exactly what made the old navigation feel like a page
refresh, and a reader who can still see the last picture has not lost their place.

### addrRead(key, dflt)
Read one piece of view state back off the address, with a default when it is absent or the
address is unreadable.

### tickStep(span, maxTicks)
The tick interval that keeps an axis from crowding, from a fixed ladder
(1,2,5,10,15,30,60,120,180,360,720,1440). Coarser or finer **labels** — never a change of
grain.

## The frame

### frame(o)
Start here. `{w, h, left, right, domain, win, minSpan}` → the chart object every other
function takes first. It carries `svg`, a clipped `plot` group, the hatch pattern, the
mappings `X` (through the window), `OX` (the whole domain), `xToVal`, `xToDomain`, and
`counts`.

**Two hatches, leaning opposite ways.** `ch.hatch` (bleed, 45°) and `ch.hatch13` (gate amber,
−45°). Conductor v1.2 and v1.3 must be distinguishable by a reader who cannot use colour, so
they differ by **angle**; two hues leaning the same way would be one mark to half the people
looking (F3880).

**`valueAxis: true` reserves the room a value axis needs** (`AXIS_W`, 52px). Every chart on
the Models page passed `right: 14`, which fits `9.9` and clips `+170.75` — the label was
start-anchored at the plot edge and ran *outward* past the viewBox. `valueScale` now anchors
at the far edge and grows inward, so a long number can never be cut: it eats the gutter it
was given, and where the gutter is short it overlaps the plot — visible and fixable, where a
silent truncation is neither.

### band(ch, name, y0, y1)
A **named horizontal band**. Everything is drawn into a band, so no `y` is ever loose in a
face. Bands are how one time axis carries several stacked pictures.

### scale(bd, lo, hi, padFrac)
Give a band its value scale from stored min and max, with an optional pad. Sets `bd.Y` —
value to pixel — **and `bd.toVal`, its inverse**, pixel back to value. The crosshair reads
the price under the pointer through `bd.toVal`, so the number it prints is *this band's own
arithmetic run backwards*. A second copy of that formula anywhere else is a fork waiting to
drift the day someone pads a scale.
Zooming into a flat stretch has to open the scale up or the zoom shows nothing.

### extent(values)
`[min, max]` over stored numbers, nulls skipped. **The only reduction in the kit**, and it is
the two folds R6 permits.

### fromIndex(arr, from)
A minute-indexed array (nulls = the store has no row) into the `{x, y}` list the series
functions take.

## The grid

### grid(bd, o)
**.** Draws a faint line at every value
tick and every time tick, into the **back** layer so the series always sits on top.
`{values, rows, times, maxTicks, colour}` → `{drawn, values}`. Pass the returned `values`
to `valueScale` so the numbers and the lines agree.

### niceTicks(lo, hi, n)
Round levels off a fixed ladder (1 · 2 · 2.5 · 5 · 10 × a power of ten). A **placement**
decision about where to put a line — the stored values underneath are untouched.

## Axes and furniture

### timeAxis(ch, o)
Tick marks and clock labels stepped to the current window. `{y, tickY, maxTicks, fmt}`.
Returns how many ticks it drew.

### valueScale(bd, o)
The value numbers, printed in the **gutter to the right of the plot** — so nothing on the
chart runs under a label. Pass `ticks` (from `grid`) to get a number at **every gridline**;
without it you get just the visible min and max. `{ticks, name, dp, inset, compact}`.

**AMENDED 20261006 (the UI lane, round 11; the owner's pick *"Short titles, short numbers"*): `o.compact`.** A tick of 1,000 or
more prints as k, M or B with the decimals its gridline step needs (1M, 500k, 12.5k, 1.00025M): never two gridlines alike, never
a rounded gridline; smaller ticks as before. A format of the gridline's own number, never a stored value: the value a band prints
at its right (`seriesBands` `atLabel`) stays as stored. `seriesBands` passes `compact`.

### zeroRule(bd, v)
The dashed rule a signed band is read against.

### title(ch, x, y, text, colour)
A band title.

### note(ch, x, y, text, o)
A short dim line. `{colour, anchor, small, why}`. Keep it short — a note that grows into a
paragraph breaks the owner's own law.

## The series — the things we print

### line(bd, points, o)
**A line that BREAKS.** A null `y` is a row the store does not have: the line stops and
starts again after it, at every zoom. *This function carries the no-interpolation law, which
is why no face may draw a polyline itself.* When the window is open enough that one stored
row is several pixels wide (`dotAt`, default 9 px), it also draws **one dot per row** — the
honest picture of what the store holds. `{colour, width, dash, why, dots, dotAt, dotR}`.

### spark(values, o)
**A spark line** (UI2 V2.27, refactor R5, the charts). A short run of stored values
oldest first (one a day, one a minute), each at its own place on the run's own lowest-to-highest scale, drawn by `line()` with no
dots: a null (or a word, or text) is a row the store does not have, so **the line breaks there**, never joins across it. The
newest row, when it holds a value, wears a dot (`mark`'s ink when `o.hot`, else `ink`). No axis and no label: the tile around it
names the series and its span. Returns the svg for the caller to place (it keeps `o.h` px and stretches to its box's width) with
`.counts {rows, drawn, gaps}`. `{w, h, hot, why, colour}`. V2.28: `o.series [{values, role}]` draws several runs on ONE shared
scale (longs in bleed's ink, shorts in money's), each with its own newest dot; `.counts` names the first run and `.counts.series`
each. Used by the Dashboard's tiles (dashboard.js `spark`) and the market page's 14-day lines (intel_v10.html). Tests:
verify/kit_spark_v2/test_spark_v2.js (node, the stand-in page; 7 tests, mutants 9; V2.29: verify/kit_spark_v3, 10 tests, mutants 12).

V2.29 (LIVE4 UI-142041 item 5): a shorter run ends at the newest row (right-aligned); a run's role must be a kit role
(else BREAK, nothing drawn); `dash` per run. Tests: verify/kit_spark_v3.

### step(bd, points, o)
**A cumulative series holds, then jumps.** A straight segment between two booked points says
the money accrued gradually between them; it did not. `step()` is the only lawful way to draw
a running total on this platform. Carries the value in from the last point at or before the
window's left edge, so the line enters the frame at its stored level. `{start, colour, width,
dash, why}` — **`dash` because a second running total on one band must never read as one
series with the first** (the conductor's twin line, 20260822).

### candles(bd, bars, o)
**Draws what `bucket()` emitted, and invents no bar that it did not.** At `grain: 1` one
body is one stored row — the original law, unchanged and still the default. At a coarser
grain a body is as wide as the stretch of time it stands for, and **a partial bucket is
drawn dashed**, so an incomplete stretch never reads as a whole bar. The grouping itself is
`bucket()`'s job; this function only places the result.

Bars outside the band's value scale are **counted and returned** as `offScale`, never
silently dropped. Every body hovers its own window, its stored-row count and its OHLC.
`{marked, grain, why}` → `{drawn, offScale, partial, grain}`.

### grains()
**The one grain table** — `1m · 5m · 15m · 1h · 4h`, as `{v, label}`. The same reason
`palette()` and `glyphs()` exist: **a second copy of this list in a face is a fork.** A face
that needs a different set passes `items` to `grainControl`; it does not keep its own.

### grainLabel(minutes)
**The one place a grain is spelled.** `60` prints as `1h` on the control, in the window
chips, in a hover sentence and in a report — from here, once.

### grainControl(host, o)
**The whole grain chooser in one call.** A face asks for a grain control; it does not
assemble one out of a dropdown plus its own copy of the grain list. Five options, so by the
controls rule it is a **dropdown** and never a row of loose pills. It carries the grain law
on hover, writes the grain to the address itself through `addrSave` (replaceState, never a
navigation), and when there is nothing to group it renders a **disabled tag rather than
vanishing** — a thing that is not ready still says so.
`{value, items, key, absent, why, onchange}` → the chosen grain in minutes.

### bucket(bars, grain, o)
**THE CANDLE GRAIN — 1m · 5m · 15m · 1h · 4h.** 

One bucket is **four stored values, selected — never computed**:

| | |
|---|---|
| open | **FIRST** stored row's open |
| high | **MAX** of the stored highs |
| low | **MIN** of the stored lows |
| close | **LAST** stored row's close |

All four are in R6's permitted fold list (`first｜last｜max｜min｜sum｜count`), and every one
of them is a number that is **on disk in some row**. Nothing is averaged, divided,
interpolated or filled, so **no number is minted** — which is the thing R6 actually guards.

**And the old refusal was right about one thing, so it is kept: a fat candle must never
swallow a dark minute.** Therefore a bucket holding **no** stored row is **not emitted at
all** — the gap hatching under the tape survives unchanged at every grain — and a bucket
holding **fewer rows than its grain** comes back wearing `partial` and its own count, which
`candles()` draws dashed rather than as a whole bar. **Grain 1 is the identity.**

Returns `{bars, grain, source_n, kept, emitted, empty, partial, fold, read_from}`. `fold` is
the sentence to hand `candles()` as its `why`.

> **A LAW NOTE THAT MUST NOT BE LOST.** This function does what `candles()` used to say it
> "cannot" do, and what `REPORT_UIM6D` put on the record as a refusal. It exists on the
> owner's direct order. **The judge owes this a row**: either R6's ban on re-bucketing does
> not reach a fold built only from first/max/min/last over stored rows, or it does and the
> owner has overruled it. Until that row lands, the kit draws the grains and says in-band
> exactly what they are.

### bars(bd, items, o)
A bar strip. `items` are `{x0, x1, v, label, why}`.
`axis:'window'` moves with the zoom; **`axis:'domain'` stays on the whole domain and dims
what the window does not cover** — which is right for any series whose grain is coarser than
the zoom. (An hour bar stretched across a one-hour window is one bar the width of the chart,
and says nothing.) `{axis, base, cap, fill, floor}`.

### spanLanes(ch, lanes, o)
**THE POSITIONS BAND — one labelled lane per key, each position an entry→exit SPAN on the
day's shared clock.** 

**Why this is not an existing function:** `zones` washes a whole band, `trades` marks points
against a **price** scale, `bars` is one series on one baseline. None draws a lane-per-key
grid of time spans, which is the whole shape of this view.

**The laws it carries, so no face has to remember them:**

- **A span never leaves its lane.** Each span is placed inside its own lane's y-range by
  construction — a lane is where one coin's story is, and a span in the wrong lane is a lie
  about which coin traded.
- **Blue made / orange lost, with the side glyph *inside* the span**, so the band reads in
  greyscale (F3880) — colour only agrees with the glyph.
- **A blocked span is outlined, dashed, and carries `⊘`** — the same ring law `trades()`
  uses, so one page never has two ways of saying "blocked".
- **A ghosted span is drawn as a DIFFERENT SHAPE, never hidden.** A selection that hides
  what it passed on cannot be judged — and one that only *dims* it cannot be read.
  * It was `opacity .22` and nothing else: a **brightness** difference, the one
  channel F3880 says may never carry a meaning alone. A **taken** position is a solid bar
  filling its lane; a **ghost** is a thin hollow rail on the lane's midline wearing `○` —
  half the height, no fill, and **no money colour**, because painting it blue claimed this
  selection made money it never took.
- It draws into a `frame()`, so it inherits the clock, the window, the zoom and the
  crosshair with no extra work.

`lanes` `[{label, sub, value, valueNum, spans:[{x0,x1,up,net,blocked,ghost,label,why}]}]` ·
`o` `{y0, laneH, labelW, onpick}` → `{lanes, spans, blocked, ghosted, height}`.

**`blockedBy` says WHICH conductor blocked it** — `'v12'` keeps the dashed outline it has
always had, `'v13'` (a block only v1.3 makes) wears the **mirrored hatch**, and `'both'` wears
both marks. The two hatches lean opposite ways, so the versions are told apart **without
colour** (F3880); a span both conductors blocked is not a third category and is not drawn as
one. **`endMark`** names the reason the crowned rule closed the position — the span already
ENDS at the book's `exit_minute`, and this says whether that end was `TIME`, `LOSS_STOP`,
`TRAIL_EXIT` or `HORIZON`. A word, never a colour.

### pairedBars(bd, items, o)
**Two series per slot on one baseline: solid and outline.** The mock's money-by-hour —
*"solid = as booked · outline = under conductor"*. `bars()` draws **one** series, so this is
a missing capability, not a restyle. The pair shares **one baseline and one scale** or the
comparison is a lie, and **outline-vs-solid carries the difference as a shape**, so it
survives greyscale (F3880).
`items` `[{x0,x1,a,b,label,why}]` · `o` `{base, cap, why}` → `{drawn, max}`.

### stepFamily(bd, series, o)
**N running lines on one scale, none of them blended.**

**Two was never the number — it was the number we happened to have.** `twinSteps` hard-wired a
pair, so when a third conductor arrived the page drew two lines and called one of them "under
the conductor": a label that was unambiguous only while there was exactly one. This takes a
**list**, every line carries its own name, and a face the reader did not select is not drawn at
all rather than drawn anonymously. Lines differ by **dash as well as hue** — solid, long dash,
dotted — so which is which survives greyscale (F3880).

**The label prints `endValue` when the caller has one.** A line's own last cumulative and the
file's row can differ in the last decimal (`-12.255` prints as `-12.26`; the file says `-12.25`),
and a chart titled *"the end of each line is the MODEL_TRUTH row"* must print the row. The line
still draws the path it summed.
`series` `[{points, label, colour, dash, width, up, why, endValue}]` → `{lines, labels, zone, lo, hi}`.

### twinSteps(bd, a, b, o)
**Two running totals on one band, labelled, never blended.** Two `step()` calls would fit,
but the **pair** carries a law that is easy to break by hand: **one shared scale** (or the
eye compares two different rulers), **two labels** (or the reader cannot tell which line is
which), and **never a third line adding them together** (F978). Minting it once means the
law travels with the shape. Each line's label sits at its own end, so neither is a mystery.
`a`/`b` `{points, label, colour, dash, width, why}` · `o` `{pad, labels}` → `{a, b, labels, lo, hi}`.
The two end labels are handed to **`endLabels()` as a set**, never placed one at a time —
placed alone they print through each other the moment the two lines end close.

**It is `stepFamily` with two, and nothing more** — one implementation, so a fix to line
placement cannot land on one shape and miss the other. Reach for `stepFamily` directly
whenever the number of lines is not fixed at two.

### endLabels(bd, items, o)
**The name at the end of a line, which cannot cover another one.**

**The old placement was a guess, and the guess had a condition nobody checked.** Each label
sat at its own line's end nudged by a fixed `-4` or `+11` px — which reads cleanly only while
the two lines end far apart. On `20260806 · CARD-M2__m065_b060` they end **0.41 pp** apart,
which at that band's scale is **5.7 px**, so two 10.5 px labels were handed 9 px of room and
printed straight through each other.

**This places them as a set, not one at a time.** Each label starts at its own line's end,
the set is pushed apart to a readable row, and the whole stack is **clamped inside the band** —
a label outside its band is a label sitting on somebody else's picture.

**And a label that had to move says so.** It grows a **leader** back to its line's true
height, drawn in **that line's own dash**, so a moved label still points at the thing it names
and the tie is carried by **shape**. Colour only agrees with it (F3880).
**And it reports the ground it took.** A tooltip drawn later that parks on these labels is
the same complaint one layer up, and a fix that re-creates the fault it fixes is not a fix —
so the return carries a `zone`, and `crosshair`'s panel goes round it (`bands[i].avoid`).
`items` `[{y, text, ink, dash, prefer:'up'|'down'}]` · `o` `{x, row, size}` →
`{rows, zone}` — rows each carrying `{trueY, want, at, moved}`, zone `{x0,x1,y0,y1}`.

### stepAt(points, m)
**What a step line reads at a minute.** The value in force at `m` is the **last** stored point
at or before `m` — a `last` fold (F7058 R6), **not an interpolation**. A running total does not
drift between two takes; it holds flat until the next one, and a reader who hovers between
takes must be told the number that is actually standing there.
**Before the first point the line has not started.** That is an absence, so this returns `null`
and the caller prints a **word** — never a zero, which would claim the seat was flat when in
truth it had not traded yet (F6329).
→ `{m, v}` the point in force, or `null`.

### chartDials(host, o)
**The dials that decide what a chart draws, in one control.**

**The three dials are one thing, not three.** Take law chooses **which trades**; the conductor
chooses **which gate** those trades are read through; the exit model chooses **which book**
closed them. A reader turning any of them is asking the same kind of question — and two faces
spelling that question differently is how *"conductor on"* on one page comes to mean something
subtly different from *"conductor on"* on the other. **So the words live here, once**: every
hover is the sentence both pages say.

A face supplies only what it **has** — omit a dial and it is not drawn, rather than drawn empty.

**The fourth dial is COINS**: `top N` ·
`all N`, with **both counts on the labels**, so the choice is never between two unlabelled
words. It steers the lane cut described under `selectionChart`, and it appears only on a face
that draws lanes — the Day page's COIN view is one coin's price tape and has none to cut.

**And these drive the picture, not the page.** Under the 20260823 ruling a summary table shows
every combination unconditionally and the dials move the **chart**, so this control belongs
beside the chart it steers; `note` says so on the glass (`note: false` to suppress).
`o` `{law:{value,items,label,onpick}, cv:{value,label,onpick}, exit:{value,items,label,onpick}, note}`.

### bySelect(host, o)
**The BY dial: a mode, and the picker that mode needs.** `segmented()` and `dropdown()` both
exist; what does not is the **pair**, where choosing a mode changes which picker stands
beside it — and **a mode with nothing to pick says so instead of offering an empty list**.
Minted once so no face rebuilds it, and so `COIN | STRATEGY | MODEL` is spelled the same way
everywhere.
`o` `{label, mode, modes:[{value,label,pickerLabel,items,none,noneWhy,why}], value, onmode,
onkey}`. **An item may be a bare id or `{value,label}`** — a list of machine ids is a list
nobody can read, and a list of friendly words with no id is a list nobody can trade back to
the other seats. The caller supplies the words; **the kit never invents them.** **`pickerLabel`** because the segment's name and the picker's name are not always the
same word: the dial says `MODEL` because that is the mode, while the picker beside it may need
to say `entry model` — a second picker (the exit policy) stands next to it.

### zones(bd, items, o)

**Amended 20260823 — THE WASH IS PAINTED ONCE, NOT ONCE PER EPISODE.** Owner, of the amber
stripes behind a day's positions: *"why do we have such a gradient of colors here? what does
the gradient indicate?"*

**It indicated nothing, and it was lying.** Each window was its own translucent rectangle, so
wherever windows overlapped the alpha stacked. Measured on 20260820: **44 windows, overlapping
up to sixteen deep**, so a 0.06 wash compounded to **0.63** — ten times a single storm. The eye
reads *darker = worse*; the picture actually said *more episodes overlap here*, which is a
**count**, not a severity. It even inverted the fact it sat nearest: **one SEVERE window (0.10)
rendered lighter than three overlapping SMALL ones (0.169)**.

The wash now comes from the **union** of the windows and is painted once per covered stretch at
one opacity. **Severity keeps riding the ribbon**, where weight belongs and where one episode is
one mark. `o.flatWash: false` restores the old per-item behaviour for a caller that genuinely
wants it.
**A marked span**: a faint wash for its extent and a **ribbon along the top** for its weight,
so it reads in greyscale and never swallows the line under it. `items` are `{x0, x1, wash,
weight, glyph, heavy, lit, broken, label, why}` — `broken` for a different grain, `lit` for
the selected one. Storm bands, regime bands, any highlighted stretch.

### gaps(bd, runs, o)
**Where the store has no row.** Hatched, named, never filled — the visual half of G3.
`{labelY, why}`.


**Amended 20261005 (the UI lane; contract V1.50 RIDER 3: "an empty minute a gap with C13's reason").** A run may carry
`word`, the store's own word for minutes it WROTE with no value (an EMPTY value's reason). Such a run is not a missing row,
so its hover says the word (`EMPTY hh:mm–hh:mm UTC — ... its own word: NO_TRADES`) and its label prints `∅ WORD hh:mm–hh:mm`
instead of `dark ...`. A run without a word is drawn exactly as before.

### gapRuns(arr)
The gap runs a minute-indexed array implies, as `{x0, x1}` — so no face has to find them by
hand.


**Amended 20261005: `gapRuns(arr, words)`.** `words`, when given, is the store's word for each missing index (same index as
`arr`): a run also ends where the word changes and carries it as `word` for `gaps()`. Without `words` the runs are what they
always were, `{x0, x1}`.

### rangeBand(bd, lo, hi, o)
**A STORED RANGE, SHADED** (added 20261001, the UI lane, STEP 2 E2; contract V1.47: "a band (p25 to p75)
with the median line; the UI never computes a percentile"). `lo` and `hi` are point lists `{x, y}` of
two series the STORE wrote; the area between them is filled, one polygon per unbroken run: a minute
where either edge is missing BREAKS the band, as `line()` breaks. It places two stored edges and
never derives one. Draw the stored median with `line()` over it.

### pins(bd, items, o)
An event pin: a dashed rule at a stored stamp with a short label. `items` are `{x, label,
why}`. Calendar windows, releases, anything placed by its own stored timestamp.

**AMENDED 20261006** (the UI lane, round 7 of the Day tab: the engine's fires, UI_DATA_INTERFACE_V2.md section 7.2): `o.glyph`
(the label's lead, default the pin glyph; '' for none), `o.colour` (rule and label, default the dim ink), `o.dash` (default
'2 4') and `o.width` (default 1); the label carries the pin's hover as the rule does. The Day tab draws one pin per fire moment
with '⚑' (the glyph of 'fired' on the coin list), its label the moment and its count when two fires share it. Every other
caller passes no option and draws what it drew.

### lensToggle(host, o)
**AN OVERLAY YOU SWITCH ON, WITH ITS READING BESIDE IT.** 

A lens is not a filter and not a model picker: it is **one overlay, on or off**, and when it
is on **it owes the reader a number saying what it did**. So the reading line is welded to
the control — you cannot switch a lens on in this kit and forget to say what it found.

**A lens with nothing to show must not look like a lens that found nothing.** Passing
`absent` renders a **disabled tag wearing the word and its reason**, which cannot be switched
on — the same G3 law that disables an unscorable model seat. An empty overlay would read as
*"the conductor did nothing today"*: a zero standing in for an absence, the F6329 defect
drawn.

`{name, on, absent, reading, readingWhy, why, onchange}` → the new on/off state.

### trades(bd, items, o)
A trade on a tape: an entry glyph, an exit ring and a **dashed** leg between them — dashed so
a position held across the window never reads as a price line. `items` are `{x0, y0, x1, y1,
v, up, lit, blocked, label, why}`. **`blocked` rings the entry mark** — a gate that stopped a
trade has to be visible on the mark it stopped, not only in a table. The ring is a **shape**,
so it reads in greyscale and the colour (`PAL.mark`, the kit's gate-word amber) only agrees
with it (F3880); the reason rides the mark's own hover, so no ring is a mystery.
Returns `{drawn, hidden, blocked}`; **`hidden` must be said on the face** —
a window that narrows what is on screen without saying so is a silent filter.

## The map and the handles

### crosshair(ch, o)

**Amended 20260823 — `o.readout(x)`: every series at this point, in one panel.** With one
line the gutter chip was enough. With several, a reader would have to hover each line in turn
and hold four numbers in their head to compare them — **which is the comparison the overlay
exists to make.** `readout` returns `[{ink, dash, label, text, glyph, colour, head}]` and the
panel is drawn beside the rule, flipping to the other side rather than running off the edge.

**THE PRICE AND TIME LINES.** 

Two dashed rules follow the pointer, and **both axes get a readout**: the clock lands on the
time-axis row and the value lands in the price gutter, where `valueScale` already prints its
numbers — so the readout replaces the label under it instead of fighting it.

**The time readout snaps to the stored minute** under the pointer, so the number it prints
names a **row**, not a pixel. The price is read through `bd.toVal()`, the band's own scale
run backwards. **Neither readout is a new number.**

`{bands, band, plot:[y0,y1], timeAxisY, valueAxisX, dp, fmtT, fmtV, why}` → `{move, hide}`.

**Amended 20261005 (the combined Day tab): `o.onmove(m)` and `o.onleave()`.** `onmove` hears the stored minute the rule
snapped to, on every move; `onleave` hears the rule go away, once. A panel beside the chart (the Day tab's values of every
pin at the cursor) and the value printed on each band (`seriesBands` `atLabel`, `show(m)`) follow the same minute as the
crosshair without a second copy of its snapping.

**ONE CROSSHAIR, EVERY BAND IT CROSSES.** A chart is a *stack* of bands — price, running
P&L, money by hour — and each has its own scale. A crosshair that knows one band goes blind
the moment the pointer leaves it, which is exactly what made the P&L band silent. Pass
**`bands: [{band, unit, dp, fmt}]`** and it reads the band the pointer is actually inside,
through **that** band's own `toVal`. One rule, many rulers. (`band:` alone still works.)

**A band that draws values declares the ruler it drew them with** — `bars()` and
`pairedBars()` set `lo`/`hi`/`toVal` on return, so the crosshair can read a bar band without
a second copy of that arithmetic living anywhere else. They set the **inverse only**: those
functions lay out from their own `base`/`cap`, so touching `bd.Y` would move bars already
drawn.

**Three things in it are load-bearing and all three are scar tissue.** (1) Every mark is
`pointer-events:none` — a child that swallows the pointer kills pan, stretch and
double-click at once, because `attachAxes` listens on the same svg. (2) The last pointer
position is held at **module** level and redrawn on attach: a redraw *replaces* the svg, and
a crosshair bound to a replaced element vanishes mid-gesture — the same scar that made
`attachAxes` bind its drag on `window`. (3) It reads `bd.toVal()` rather than carrying its
own copy of the scale formula.

**A band may own its readout, and name ground the panel must keep off.**
`bands[i].readout(m)` lets the band that HOLDS the lines answer for them — a single
chart-wide readout either follows the pointer into bands that know nothing about it, or
never gets attached at all because no one band could claim it. `bands[i].avoid` (a rect or
a function returning one) is ground the panel routes around: other side first, then above
or below, whichever is roomier.

**A readout row may carry a second value.** On a running chart the reader needs both what a
line did on the hovered day and where it has got to — a cumulative cannot answer the first,
and on a step line they are never the same question. `sub` (with `subColour`) is that second
number, printed dimmer after an arrow so the pair reads as one row.

### dayStrip(host, items, o)
**WHICH DAYS CARRY THIS THING, AS A PICTURE.** Built for the models panel (owner, 20260821)
but deliberately general: **any store that covers only some of an era's days needs this.**
Without it, such a store prints a bare word on an empty day and the page reads as broken
rather than as a measurement — a mistake this lane has already paid for once (F7474, where
a gate the seat invented cost the owner a pane he had asked for, on the stormiest day of
the era).

One column per day, one cell per **kind** of evidence. A cell is **filled** when that day
carries that kind and **hollow** when it does not, so the strip reads in greyscale with no
colour doing any work (F3880) — colour only *agrees* with the shape, it never carries the
fact alone. The day in view wears a **ring** across every lane, so "you are here" also needs
no colour. Every cell hovers its own sentence, and a day is clickable when the caller passes
`onpick`.

`items` `[{day, marks:{key:bool}, here}]` · `o` `{marks:[{key,label}], onpick, why}`.

### overview(ch, o)
**The whole domain, always, with the window drawn on it.** A zoomed chart with no map is a
worse chart, not a better one. What is off-window is **veiled**; the window itself is a plain
box with two handles, so it is never mistaken for one more marked span. `{y, h, series,
zones, ticks, label, zoneColour}`.

### attachAxes(ch, o)
**THE AXES ARE THE CONTROL — there are no zoom buttons.** 

| gesture | what happens |
|---|---|
| drag inside the chart | pan the time window |
| drag on the **time axis** strip | stretch or squeeze **time** about the middle |
| drag on the **value axis** strip | stretch or squeeze the **value scale** |
| wheel over the chart | zoom time about the cursor |
| double-click | whole domain, automatic value scale |
| arrows · `+` `−` · `0` | walk, zoom, reset |

`{plot, timeAxis, valueAxis, valueBand, onwin, onscale, key, minSpan}`.

**Two things in here are load-bearing, and both are scar tissue.** (1) `apply` **mutates**
the window array in place *and* passes it to `onwin` — the previous version assigned a new
array to the chart while the face still held the old one, so every gesture rewrote the
address and redrew the identical picture. (2) The drag listens on **`window`**, not on the
svg: a redraw mid-drag replaces the svg, and a handler bound to a replaced element stops
firing. **Check C22 drives a real drag and a real wheel and refuses unless the drawn window
moves** — because 21 checks once passed a chart nobody could zoom.

### axisHandles(ch, o)
The near-invisible grab strips over the two axes, with the right cursor and a hover
sentence, so a draggable axis **looks** draggable instead of being a secret.
`{timeAxis:[y0,y1], valueAxis:[x0,x1,y0,y1]}`.

### windowLabel(host, ch, o)
What the window is showing, in numbers, plus a named fact for **anything it hides**.
`{drawn, hides}` where `hides` is a list of `[count, text, hoverSentence]`.

**Amended §V1.42: the hides are TEXT, not chips.** They were three amber lozenges —
`12 coin lane(s) not drawn`, `130 ghosted`, `8 blocked by conductor v1.2 + v1.3` — in a header
the owner had just called too busy, and **none of them can be pressed**. They are the window's
own census, so they stay exactly where they are, beside the window they describe, and lose the
pill rather than moving away from their subject. Each keeps a **`△` glyph** (F3880): that is
what makes it read as a warning once the amber is no longer doing the work.

### absentBand(bd, w)
A band that cannot draw wears its **word** across itself, never an empty box (G3).

**AMENDED 20261006** (the UI lane): the sentence is `word: reason`, cut with an ellipsis where the plot ends (about 6.4 px a
character), the whole sentence and its source on its hover. Before, up to 140 characters of the reason ran off a narrow band's
right edge.

### laneLabel(ch, bd, text, o)
A lane's name, printed in the gutter. about an
unlabelled strip — **every lane wears its name** so no band on a chart is a mystery.

## The controls — two shapes, and no third

 A control above a chart is either a **segmented** choice (two or three
exclusive options, always visible) or a **dropdown** (four or more, or a list that grows
with the data). There is no third shape, and there are no loose pills.

### segmented(host, items, o)
An exclusive choice, always visible: `line | candles`. `items` are `{label, on, off, why,
onclick}`; `off` renders it disabled rather than hiding it, so a thing that is not ready
still says so.

**The label wraps WITH its control** (20260826). `o.label` and the segment used to be two
siblings appended into a `flex-wrap: wrap` bar, so a header that ran out of room broke the line
**between them** — `CONDUCTOR` stranded at the end of one row with its `off | v1.2 | v1.3 | both`
on the next, `COINS` orphaned above `top 9 | all 16`. **A label with no control under it reads as
a heading for whatever follows.** They are one `.ctlpair` now (`inline-flex`, `nowrap`), so the
break is impossible rather than unlikely.

### dropdown(host, o)
A labelled select: a small uppercase name inside the control, the current value beside it.
`{label, items:[{value,label,disabled,title,group,groupWhy}], value, why, onchange}`.

**GROUPS, added 20260901 (UIM69, contract §V1.23).** An item carrying `group` is placed in a
real `<optgroup>` under that label; items with no `group` stay at the top level exactly as
before, so every existing caller is untouched. Groups appear in the order their first item
does, which is how the Day page keeps the pickers *beneath* the fixed policies.

**A GROUP LABEL HERE CARRIES A LAW, NOT A DECORATION.** The third dial offers the fixed exit
policies and, under them, the policy pickers — and V1.23 puts the words *"picker
(measurement)"* in the group label precisely so nobody can select a picker without being told
it routes no money. That is why it must be a real `<optgroup>`: it is unselectable, and it
stays attached to its own rows when the list scrolls. A heading faked with a disabled
`<option>` does neither.

`title` puts a sentence on the individual option — what a seat is, or, on a disabled one, why
it cannot be chosen. **A disabled row that does not say why is a row that reads as a bug** —
the same G3 reasoning `modelPicker` already carries for entry seats.

### comboPanel(host, P, o)
**EVERY OVERLAY ON ONE ENTRY SEAT, RANKED ON THE STORE'S OWN `delta`.** Added 20260901
(UIM73, contract §V1.24 + §V1.27). `P` is the payload's `combo_panel`; `o` is
`{onpick, max, maxH, onsort}`.

The clause fixes the shape and this function holds it so no face has to remember it: *"The
headline is `delta` with `n_priced of n_takes` beside it, `rescue` and `truncation`
underneath as its two halves, and the four ruler rows as reference lines on the same axis.
Sorting the overlay list sorts on `delta`."*

**`n_priced` rides BESIDE the number, never behind a hover** — the clause says so, and it is
the whole reason two overlays' deltas are comparable: they are on the same takes. A delta
with its denominator hidden is the same defect this page keeps finding in other shapes.

**`NA` prints as `NA`.** A cut is an XSEAT act, so `n_cut` is that literal string on every
other kind, and **NA is not 0** (V1.24). An overlay that priced nothing shows `—` in every
money column, because an empty sum is not a zero.

**The two XS rows are two rows.** They are two money faces of the same acts (V1.27), ranked
separately on their own deltas, and **nothing in this function adds them**.

**The rulers are drawn apart from the ranking.** They are reference lines, not candidates:
`RULER-CEILING` is hindsight and **NOT INVESTABLE** — its own `overlay_kind` says so — and a
ceiling sitting at the top of a ranked list reads as the thing that won.

A row the third dial cannot reach carries no `dial_key` and says why on its hover: the panel
lists what the **store** holds, the dial offers what the **day's own stores** hold, and for
the fixed policies those are two different sets.

### modelPicker(host, o)
**CHOOSE A MODEL AND SEE WHAT IT TOOK.** 

**A plain dropdown is not enough for this, and the reason is G3.** A model seat that could
not score the day — an owed fit, or a pointer to a definition the store cannot express — has
an **empty pick set**, and an empty pick set offered as a normal choice reads as *"this model
took nothing"*: a zero standing in for an absence, which is the F6329 defect. So a seat whose
status is not OK renders **disabled, wearing its own status word**, and cannot be chosen.
**A model that cannot answer says so instead of answering nothing.**

Each usable seat carries its **take count** in the label and its **take_law** on hover, and
the chosen seat's law is printed beside the control — so the rule that produced the picks is
never more than a glance from the picks themselves.

`{seats, value, label, none, why, onchange}` → the chosen seat name, or `''` for none.
Each seat: `{seat, label, usable, n_take, n_scored, status, take_law}`.

**Amended 20260823: the plain name renders first.** This listed the raw seat id —
`CARD-M1__m075_b060` — which is exactly what the owner said he could not read. The plain
name leads and **the id stays beside it**, because he may need to quote it back to the seat
that produced the number. A seat with no plain name keeps its id and loses nothing.

**The overlay itself is not a new function**: a taken trade is `lit` on `trades()`, which the
kit already carries. What a face must not do is *hide* what the model passed on — those stay
drawn and faint, because a model that hides what it rejected cannot be judged.

### dayStepper(host, o)
**STEP A DAY AT A TIME.** 

**It takes the list as a CARD or as a bare list**, because in this store almost everything arrives as `{v:[...]}` -- and a card handed to `indexOf` returns -1, which disables BOTH arrows under the words "this day is not in the list". That sentence is true about the caller and false about the day, so the kit unwraps rather than let it be written.

**It steps through the days that EXIST, not through the calendar.** A `day+1` arrow would walk
onto a Sunday the store never built and hand the reader an empty page; this moves to the next
day the **list** holds, so every press lands on a day with something on it.

**And the ends say so.** At the first or last day the arrow is disabled and wears the reason on
its hover — an arrow that silently does nothing is a control that looks broken. The counter
beside it (`14 of 34`) says where in the store you are.

`o` `{days:[...], day, onpick(day), label}` → `{prev, next, node}`.

### monthGrid(host, o)
**A MONTH, AS A GRID, WITH A COUNT IN EACH DAY.** .

**Why this is not `dayStrip`:** that lays an ERA out as one long strip — right for *"which of
these 32 days carry a thing"*, wrong for browsing a year. A month is a calendar shape: seven
columns, weeks as rows, the day number where the eye expects it.

**What it refuses to do:** it prints a **count** and nothing else. No heat, no ranking, no
"importance" — importance is the owner's ruling and arrives as a **column**, never as a
face's judgement. **A day with no events is drawn empty; a day outside the store is drawn
faint. Those are two different things** and the grid keeps them apart.

`o` `{ym:'YYYYMM', counts:{'YYYYMMDD':n}, here, months, onpick, onmonth, dim}` →
`{days, withAny, prev, next}`.

### notDrawn(host, card, o)
**THE CANONICAL EMPTY STATE: a pane that draws NOTHING, and why.** Added UIM65 (§V1.13A;
DAYOPS `NOTE_UI_PITDRAW` `f6dadd67ca6e698b` §1).

**The law it keeps**, in the note's own words: *"when the pit chip says NOT_YET, the pit line
renders NO chart, NO coin P&L, NO running result — the chip is the whole answer. A fallback
to canonical rows under any aggregation is indistinguishable from evidence and must never
happen."*

Every face meets the same moment — a selection the **store** cannot answer for. Until this
existed each one hand-rolled its own div and its own sentence, and the empty state was a
thing you had to **remember** to build. That is how the Day page came to draw a full chart
from canonical rows under a `pit` label on a day the walk had not reached: `once` refused,
and the picture came from the leg-level block instead. The tell was in the captions — the pit
view drew *"EVERY LEG OF THIS SELECTION / as booked −2.62"* while standing drew *"POSITIONS
ONCE / as the seat took them −2.08"*: **the same canonical trades under a different
aggregation**, one of them wearing the other line's name.

| arg | what it is |
|---|---|
| `host` | the node to fill; a fresh `div` when omitted. Returned. |
| `card` | a stored absence `{word, show, why, read_from}`, printed by `wordChip` — so the **closed class** rides on the hover and the **NAMED reason** is what the reader sees (F6329/G3). |
| `o.title` | the pane's own heading, e.g. `BY: MODEL`. |
| `o.note` | one sentence naming what is **not** drawn in its place. |

**Call it instead of drawing an empty frame.** A chart with no data still reads as evidence:
the axes promise a measurement was made. This says a measurement was not made, and names the
store that would have made it.

### fingerprintChip(fp, o)
**Amended §V1.42:** `o.as === 'fact'` returns the `factLine` ITEM instead of the chip node —
same data, same words, same hover, a different shape. A header that compacts its status pills
into a named line then keeps **one** definition of what an unfingerprinted net is called;
building that item in the face would have put a second spelling of this rule on the glass.

**§V1.10. A NET WITH NO POPULATION BESIDE IT IS ONE OF THREE NUMBERS.** Not one number with
a caveat — *three*. The contract's own measured example, SL3_2h on 20260823: **+9.764**
fire-day-utc (n=39), **+11.520** resolution-day (n=39), **+11.490** fired-and-resolved
(n=38). A **1.76pp spread on one strategy-day**, and it is HYPE at −1.726 crossing midnight
plus TAO at +0.03 fired the day before.

So the chip rides **beside** the net and never instead of it: the number is real and stays on
the glass; what is missing is the population it belongs to. `bucket`, `n_legs`,
`midnight_crossers[]` and `ledger_net_pp` are **producer fields** — this kit draws them and
never derives them.

It **clears itself**. `u2_read.fingerprint(surface, day)` measures the surface's own header
every call, so the word disappears the day DAYOPS emits the fields, with no edit to any face.
A placeholder that needs a human to remember to remove it is a placeholder that never goes.

Colour is `mark`, not `bleed` — this is a **missing label**, not lost money — and the word
carries the meaning either way (F3880). `fp` is the reader's block; the missing list and the
producer's sentence are on hover.

### dataTable(host, o)
**ONE TABLE, AND EVERY TABLE IS IT.** —
the same two tables on two faces, so **"same shapes" is a law and not a coincidence.**

Before this the calendar face built its own `<td>`s. That was tolerable with one table and is
a **fork** with four: a column added to the news on the tab and forgotten on the Day page is
exactly the drift F7502 exists to prevent. All four tables now come from here.

**It sorts nothing and folds nothing.** The read path already sorted and folded, so the glass
cannot disagree with the store about what it holds. A face passing rows in a different order
is a face lying about the store's own order.

**An empty table is a SENTENCE, never an empty grid.** `o.none` is a word-card and renders
through `nothingHere` — a stated absence is a fact, an empty space is an unanswered question
(F7227/F7319).

`o` `{title, cols:[{key, head, render(td,row), width, wrap}], rows, none, noneLead, head:[nodes],
foot}` → the box.

**Per-column filters** (20260824). A column with `filter: true` (and a `sort` key, which
names it) gets a picker in its head. **The choices are the distinct values the rows
themselves carry** — never a list written down in a face, which goes stale the day the store
gains a word and offers options the data does not contain. `filterValue(row)` overrides what
is matched on; `filterLabel(v)` overrides how a choice is spelled. State rides in/out through
`filters` and `onfilter`, like `sortKey`/`onsort`, so it survives a re-render.

**The pickers get their own header row** — they are never nested inside the sortable `<th>`.
Opening a native select is a *mousedown*, and the head's click can still land on the mouseup
that closes it: the head re-renders, the select is destroyed mid-interaction, and the choice is
lost every time. Stopping propagation on the select was the patch and it held only in headless
Chromium; removing the nesting is the fix.

**Filtering is selection, never arithmetic** — it hides rows and never folds the ones left.
A filtered table prints `showing N of M rows` with the active filters named and a **clear**
button, so a reader who forgot a picker was set can never read a subset as a total.

**Wide tables** (`o.minW`, 20260825). `.dtab-t` is `width:100%` + `table-layout:fixed`, which
is correct for a five-column table and **silently destroys a thirty-column one**: every column
gets ~3% of the box, `td` alone carries 10px of right padding, and
`overflow:hidden;text-overflow:ellipsis` clips each cell to nothing. **The metalabels table
rendered 1,230 correct `<td>`s that a reader saw as empty stripes** — the markup was perfect
and the picture was blank. `o.minW` (px number or any CSS length) lets the table be wider than
its box; `.dtab-scroll` was already `overflow:auto` and becomes the horizontal viewport. It is
opt-in and no existing caller changes. Pass `width` per column beside it, or the fixed layout
still divides the new width evenly.

**It took PIXELS to find, and that is the lesson worth keeping.** A DOM probe said every column
name was present — they were, in the payload. A node-side render said 30 columns — there were.
Only a screenshot showed the reader an empty table (G9).

**`o.substats(row)` — the STATS sub-row** (§V1.36 rider, 20260902). The answer to `o.minW` is
not always a wider table.  **A column that has scrolled off the right edge is not on the
page** — the reader cannot see it, cannot sort by what he cannot see, and does not know it is
there. So a face may keep a short, fixed set of columns and give everything else a home
**under** the row: `substats(row)` returns one node (or nothing), rendered as a second `<tr>`
that is **hidden by default** and toggled by clicking the row.

It is a **row, not a tooltip**: a hover is gone the moment you look away and cannot be read
beside the row above it. A click landing on a `select`, `button`, `a` or `input` inside the row
does **not** toggle it — the kit already learnt once, in the filter row, that a control nested
in another control's hit area is a bug waiting for a different browser. A row whose
`substats` returns nothing simply does not open, and gets no pointer cursor.

**And `o.minW` forces `overflow-x: scroll` on the box** (20260826). `.dtab-scroll` is
`overflow:auto`, which on overlay-scrollbar platforms means **no bar until you scroll** — so a
table whose last columns sit past the right edge does not look cut, it looks *finished*. The
owner read a **9-column table as 7 columns** for exactly that reason: every `<th>` was in the
DOM and the picture said the store had fewer fields than it has. **A cut a reader cannot see is
a cut that reads as the whole.** Pair it with a count on the glass — the face should say how
many columns exist, not leave the table's right edge to imply it.

### marketCard(host, o)
**THE 14-LINE MARKET CARD OF A TEST-BED FIRE** (added 20261001, the UI lane, STEP 2; contract V1.43
FIRE_READ codes). `o.lines` are `[{group, code, level, members:[{short, stem, says}]}]` from the read
path: a group is ONE line, its code printed digit by digit in E1_GROUPS_V1.tsv's member order, each
digit in its own cell with the member's name and meaning on hover, the level word beside it when a
register carries one (else its NOT-STORED chip). The digits are read BY POSITION from the stored
string: never re-cut, averaged or collapsed ("a group is read as a line of fifths, member by member,
never collapsed to one number"). A code whose length disagrees with its group prints a `△` note,
nothing padded or cut. F3880: the digit is the glyph; the shade is one hue (the palette's tape, not
the money blue) at five strengths.

### fifthStrip(host, o)
**EVERY MARKET WORD'S FIFTH ON ONE WINDOW** (added 20261001, the UI lane, STEP 2; contract V1.43
FIRE_FIFTHS_all.npz). `o` `{words, state (one row per word, one column per window), windows, win,
read_from}`: one cell per word, grouped by the word's own prefix as the store spells it (CUBE., EF.,
...), the fifth 1..5 or '-' (0 = no state) with the word, the window and the array cell on hover. The
window is the page's dial (V1.44: RECIPE); a window the store did not cut prints NO-WINDOW, never
the nearest one.

### registerTable(host, t, o)
**A REGISTER OF THE TEST BED, AS A TABLE** (added 20261001, the UI lane, STEP 2). The bed's registers come
from the read path as `{read_from, cols, rows (lists), notes}`: the store's own columns in its own order.
Every face of the bed prints them the same way, so the way lives here, on top of `dataTable`: each cell
verbatim with `file::column[key=value]` on hover; the store's leading `#` lines and the row and column
counts above the table; an empty cell is a BLANK chip unless the caller names the store's own rule for
that column in `o.blank` (the rule prints instead). `o` `{title, key, filters, only, onkey, maxH, minW,
sortKey, sortDir, blank, preset, wrap, widths}`; `o.preset` `{column: value}` is the filter a link arrives with (that
column gets its picker, and the reader clears it there); `o.wrap` lists the columns whose cells wrap (the kit's
`td.wrap`) instead of ending in an ellipsis; `o.widths` `{column: css width}` sets a column's width; a cell longer than
20 characters carries its whole value on hover. Sorting and filtering are dataTable's (selection, never arithmetic).

### fireTrail(host, trail, o)
**ONE FIRE, WHERE IT SITS IN EVERY STORE** (added 20261001, the UI lane). The read path `u2_read.fire_trail(pid, fd)` looks the fire's pid up in
each store the contract names, in build order: layer 0 the record (V1.41 `IDENTITY_<D>.csv`), the judge's cell
proof of the day (`TRACE_CELLS_<D>.csv.gz`, the file the Fires tab reads), layer 1 readings and layer 2 grades
(V1.42), the bed's E1 read, E2 codes and E3 labels (V1.43), and the E2 gate's week file (V1.48). Each step is the row found (its key as stored, with
the row's own `fd`, `as_of` and `known_at` when the store carries them) or the store's absence card. Drawn left to
right: ✓ on a solid edge for a row found (a link to the page that shows it), △ on a dashed edge with the store's
own word for a store without the row (F3880: the glyph carries it, the colour only agrees). The step of the page
the reader is on (`o.here`, a key or a list of keys) is marked and is not a link. Nothing is counted or joined:
two stores that disagree on a fire's day each print their own. A `known_at` that is an exchange second prints in
UTC through `utcTime`, its stored value on hover. `o` `{here}`.

### tagStrip(bd, points, o)
**A WORD PER STORED ROW, AS TAGS OVER THE MINUTE AXIS** (added 20261005, the UI lane; contract V1.50 PRINT: *"The kinds word
and tag, and every shape producer ..., are NEVER charts: one tag strip per metric over the same minute axis, the word of each
minute as a tag, runs of one word merged into one tag, the minute range on hover"*). `points` are `{x, w}` in x order, `w` the
stored word or value **as stored** (null or `''` where the strip has nothing to print). Consecutive rows with the same word are
ONE tag; another word, a null or a missing row (x more than `o.step` past the last) ends the run, which is never bridged (the
law `line()` keeps). The tag is as wide as its rows; its word prints inside when it fits and always rides its hover with the
clock range in UTC and the number of rows it merges (a display count, named). F3880: the word carries the fact, the tint only
agrees, and a word wears the same tint on every strip (a series ink picked by the word's own letters). `o.hatch` draws a run
hatched in the gate amber (an EMPTY run, its reason as the word); `o.dashed` a dashed outline (a stale run). Only the window's
runs are drawn. `o` `{step, why, hatch, dashed, ink}` → `{drawn, runs, rows}`. The Day metrics face (`/l0b/`) draws every word
and tag metric with it, and under each chart one lane per series for its EMPTY reasons and its stale minutes.

### streamStrip(ch, rows, o)
**IS EVERY STREAM ALIVE, EVERY MINUTE: THIN ROWS UNDER THE PRICE** (added 20261006, the UI lane, round 4; and open choice 1 = A, *"own strip row"*; UI_DATA_INTERFACE_V2.md section 6.1, THE STRIP). One thin row per item
drawn INTO the caller's frame at `o.y`, on the frame's own time axis, window and zoom. The caller hands each row its RUNS: each
already stored rows of one stored word (a missing minute ends a run, never bridged), with its CLASS, the caller's reading of the
word: `calm` (a quiet fill, the state that needs no eye), `muted` (a mid fill), `alarm` (the mark ink, solid, its word inside
when the run is wide enough), `empty` (hatched in the gate amber, its reason in the hover), `other` (a dim fill). F3880: the class
is carried by brightness and texture, never by hue alone, and every run's hover says its word, its minutes in UTC and its row
count (a display count). A title (`o.title`) sits on a line above the rows and a legend in plain words (`o.legend`) on a line
under them (AMENDED 20261006: on one line they ran over each other on a narrow page); each row's name sits in the gutter in an
8.5 px face. `o.card` (a word card) prints its word and reason on that line instead of rows. Called
with `ch` null it draws nothing and returns the height it would take, so the caller lays out its frame from the same numbers.
The Day tab draws the day's STREAM_HEALTH with it: a row `down` (S05), one row per stream (S01: ALIVE calm, QUIET muted, DOWN
the alarm, empty hatched) and a row `complete` (S06, the trades short). `rows` `[{key, label, why, runs: [{x0, x1, n, cls,
word, why}]}]`; `o` `{y, rowH, gap, title, legend, card, step}` → `{y, drawn}`.

**AMENDED 20261006 (the UI lane, round 9):** the Day tab hands only the
rows with a DOWN, short or no-file run (class `alarm` or `empty`), and its title names only those (`STREAMS · trades complete: 7
min short (222 coin-min, 19,063 trades)`); a day with none draws no strip. Every row is still read for the readout under the
chart (the streams at a minute). The kit is unchanged.

### stepRuns(bd, points, o)
**A COUNT HOLDS, THEN JUMPS, AND A MISSING VALUE BREAKS IT** (added 20261005, the UI lane; contract V1.50 PRINT: *"counts as
steps"*, *"an empty value breaks its line ... never a line drawn across"*). `step()` is the running-total shape: it carries its
level across the whole window from a start of 0, right for money and wrong for a count with EMPTY minutes. This draws one path
per unbroken run: each stored row holds its level until the next row (the run's last row holds for `o.step`, its own minute),
then jumps; a null `y` ends the run and a row more than `o.step` after the last starts a new one, never bridged. One dot per
stored row when the window is open enough, as `line()`. `o` `{step, colour, width, dash, why, dots, dotAt, dotR}` →
`{drawn, segments}`.

### seriesBands(ch, groups, o)
**STORED SERIES, ONE BAND PER SCALE GROUP, STACKED ON THE CHART'S OWN TIME AXIS** (added 20261005, the UI lane; contract V1.50
RIDER 2: *"one band per scale group stacked under the price, every band sharing the price chart's x axis, hover reading every
picked line at the same minute; words, tags and every SHAPE_* producer as tag strips under the bands"*). It draws INTO the
caller's frame, so every band shares that frame's window, zoom, grain and gestures, and ONE `crosshair` crosses the price and
every band (it returns the bands for the crosshair's rulers and `rows(m)` for its readout). `groups` `[{key, title, unit, why,
items}]` in stacking order from `o.y`; an item is `{label, short (its lane's name in the gutter), draw ('line'|'steps'|'tags'),
pts [{x, y}], ink {ink, dash}, why, words [{x, w}], lanes {empt, stal, odd}, at(m)}`. Called with `ch` null it draws nothing
and returns the height it would take, so the caller sizes its frame from the same layout (never a second copy in a face). Per group: its title; a band whose ruler is the min and max of the stored
numbers inside the window (the two folds `extent()` permits) or `o.vscale[key]` when dragged; the grid; a zero rule when the
ruler crosses 0; one `line()` per line item and one `stepRuns()` per steps item, each in its own ink and dash; the value
labels with the unit. Under the band, one named lane per item with EMPTY rows (the producer's reason, hatched), stale rows
(`◌ STALE`, dashed) or stored values that are not numbers (`△` as stored), all through `tagStrip`. A group of tag items
draws one named tag strip per item and no band. Nothing is computed: every point is a stored row, every word a stored word.
`o` `{y, bandH, laneH, tagH, gap, titleH, vscale}` → `{y, bands, rows(m)}`.

**Amended 20261005 (the combined Day tab): `o.atLabel`, THE VALUE ON THE BAND.** With `atLabel` each group's title row also
carries, right-aligned at the plot's right edge, the stored value of its items at a minute (`item.at(m).text`, as stored, with
the group's unit), and the returned object gains `show(m)`: the caller passes the crosshair's minute (`crosshair` `onmove`)
and `null` when the pointer leaves, which prints the window's last minute. One band per metric (a group of one item each) is
how the Day tab draws a pinned metric on its own ruler. Without `atLabel` nothing changes.

**AMENDED 20261006 (the UI lane, 1b: TRUTH_PATH, UI_DATA_INTERFACE_V2.md section 7.4): `item.quiet`.** A quiet item is drawn (its
line, its lane) and never read out: `show(m)` and `rows(m)` skip it. A group whose many items are one metric (TRUTH_PATH: one line
per fire, never one line across two fires, and a lane of each fire's last H and last L) reads out once, through its first item.
An item without `quiet` reads out as it did.

**AMENDED 20261006 (the UI lane, round 10; and his pick *"group charts"*): a key for a band of two or more lines.** A band whose drawn, not quiet items
are two or more prints, on a row under its title (`o.keyH`, 13 px), one key per line: a 14 px stroke in the item's ink and dash,
then its name (`item.legend`, else `short`, else `label`) in the same ink, its hover the item's `why`; keys that do not fit end in
'+n more'. With `atLabel` such a band prints each line's value in that line's ink. A band of one line draws as before. The Day
tab now hands one group per producer, scale group (outside the catalogue: the unit) and unit, coin and MARKET apart, so long and
short, or buy and sell, share one ruler; a number with no unit, a word, a tag strip, a path and the metric looked at keep a band
of their own, and a price of the coin (scale group PRICE) is drawn on the price through `priceTape`'s `o.lines`.

**AMENDED 20261006 (the UI lane, round 13; and his pick *"Fifth bands behind lines"*): `item.fifthRuns`, a lane of fifths.** An item with `fifthRuns`
`[{x0, x1, f, why}]` gets one more lane under its others, named `item.fifthLabel`: each run of minutes x0 to x1 in one fifth f (1
to 5, the sign kept) a fill in the item's ink, the darker the higher (fifths 1 and 2 none, 3 0.15, 4 0.5, 5 0.95: the top two
stand out), its hover the run's `why`. The Day tab hands each line its fifths of the window the fifths menu picks (rule 16 of UI_DATA_INTERFACE_V2.md
section 5, classed as the tags are), so a top fifth shows at a glance whatever the band's ruler; guides at the cuts were tried
and dropped (on a ruler the spikes stretch, the cuts pile up near 0 and the top-fifth zone fills the band).

**AMENDED 20261006 (the UI lane, NAUTILUS): the
title gives way to the value.** With `atLabel`, `show(m)` keeps each band's title as drawn while the value printed at the right of
its row leaves it room, and cuts it further, with an ellipsis, when the value needs more: the value taken at 6.9 px a character
(its 11.5 px monospace), the title ending 12 px before it, never under 8 characters. The title's text sits in a `tspan`; with
`atLabel` its whole text is always in its hover. NAUTILUS keeps 12 decimals and puts three lines on one ruler: their values
printed over the title before. A format of the title, never of a value.

**AMENDED 20261006 (the UI lane, round 15): `o.reorder(key, beforeKey)`, a
chart moved by hand.** With `o.reorder`, each group whose `g.move` is not false carries a grip (a dotted handle in the left
gutter, on its title row), and its grip and its title can be pressed and moved: a dashed line across the chart shows where it
would land (between two groups), and the release calls `o.reorder` with the group's key and the key of the group it now stands
before (null: after the last). The press never starts the frame's pan; a press that moves less than 4 px changes nothing; the
click that follows a drag is swallowed, so a caller's click on the chart does not fire. The caller owns the order (the Day tab
moves the group's pins as one block and keeps them in its address); nothing else changes.

**AMENDED 20261006 (the UI lane, round 17; and his pick *"By hand, same unit"*): `o.merge(key, targetKey)`, a chart joined
by hand.** With `o.merge` beside `o.reorder`, a group dragged over the middle of another group (its middle 40 percent) shows a
dashed box around that group instead of the line between groups, and the release calls `o.merge` with the dragged group's key and
the target's; over the edges it reorders as before. The caller decides what may join (the Day tab: one unit, lines and steps only)
and keeps the joins.

### pickTree(host, o)
**EVERY METRIC IN ONE TREE: FAMILY, PRODUCER, METRIC** (added 20261005, the UI lane). A narrowing box over a tree of three levels: a family row
(its key, a hint, its counts), its producers (key and name), and under an open producer its metrics, one row each: a **pin**
button (the swatch of its line when pinned, `+` when not) and the **name** button (its name and its words) that LOOKS at it
without pinning. Only open producers draw their rows, so a tree of 7,000 metrics draws a few dozen buttons at a time.
Narrowing keeps a metric when every typed word is inside its `hay` (the caller's lower-case words for it) and opens what
holds a match; the order is always the caller's. The tree never fetches and never pins on its own: `onpin(value)` and
`onlook(value)` tell the caller, who answers with `set({chosen, inks, looking})`, so the box keeps what is typed in it.
Folding is reported through `onopen({f, p})`. `o` `{families: [{key, hint, why, producers: [{key, label, why, items: [{value,
name, words, why, hay}]}]}], chosen, inks, looking, open, filter, label, placeholder, maxH, onpin, onlook, onopen}` →
`{el, set(state)}`.

**AMENDED 20261005**: a family's hint, a producer's name and a metric's words **wrap onto more lines
and are never cut**; each row aligns on its first line. A narrow tree still reads in full, and a caller that wants it wider
gives it room (the Day tab: `resizeEdge`).

**AMENDED 20261006** (the UI lane, round 3 of the Day tab: every metric of the 58 producers in the tree): the name column of a
producer's rows is as wide as its longest name (7 px a character of the 11.5 px mono face, from 44 px to 220 px), so a long
name (LEVELS `A1.S01.w7_off`, a shape `A1.S01.S01`) never runs over its words; a name longer than 220 px wraps.

### searchPick(host, o)
**TYPE A FEW WORDS, SEE THE METRICS THAT HOLD THEM, LOOK OR PIN** (added 20261005, the UI lane). An input over the caller's items: an item is shown when every typed word is inside
its `hay`; the shown ones are ordered by how many typed words sit in their `strong` words (code, producer name, settings
words, unit) before the rest, then in the caller's order: **an order of words, never of values**. At most `o.max` rows, each a
LOOK button (code, producer name, words) and a PIN button (`+ pin` / `✓ pinned`); Enter pins the first shown, Escape empties
the box. It never fetches and never pins on its own: `onlook(value)`, `onpin(value)`, then the caller's `set({chosen,
looking})`. `o` `{items: [{value, code, title, words, why, hay, strong}], chosen, looking, max, label, placeholder, hint,
onpin, onlook}` → `{el, set(state)}`. **AMENDED 20261005**: a row's producer name and words wrap onto more lines and are
never cut.

### prefSave(key, value)
**ONE PLACE A FACE REMEMBERS A CHOICE IN THIS BROWSER** (added 20261005). `addrSave` keeps the *current* view on the address, shareable; this keeps the reader's own lasting choices (the
Day tab's named sets of pins, the tree's folding) in the browser's storage under `'u2c.' + key`, as JSON; `null` forgets
the key. Storage can be refused (a private window, a full disk): the save then does nothing and returns `false`, and the page
draws exactly as without it. **Never a store of record**: nothing a check reads comes from here.

### prefRead(key, dflt)
Read a choice back from `prefSave`'s place, with `dflt` when it is absent, unreadable or storage is refused.

### resizeEdge(host, o)
**A DRAGGABLE EDGE THAT SETS A WIDTH** (added 20261005, the UI lane). A thin vertical bar, put between two
boxes, that the reader drags (or moves with the arrow keys, 20 px a press) to set the width of the box before it. The caller
applies the width in `o.onset(w)` on every move (the Day tab writes it into one CSS variable) and redraws what depends on it
in `o.onend(w)` once the drag ends. The width is clamped to `[o.min, o.max]` (`o.max` a number, or a function answering the
largest width the page allows now); it opens at `o.dflt` (a number, or a function answering it now: the Day tab opens its
explorer as wide as leaves the chart and the values beside it, at most 400 px). A width the reader sets is kept in this
browser with `prefSave(o.key)` and given back on the next visit; `fit()` applies the width again within the limits of now (a
window resize); a double click forgets the kept width and gives back `o.dflt`. A layout control: it draws no chart, reads no
store and prints no number. `o` `{key, dflt, min, max, label, onset(w), onend(w)}` → `{el, get(), fit()}`.

### timeCell(td, w)
**THE TIME LAW, ON THE GLASS, IN ONE PLACE.** A stored row arrives carrying a **minute**, a
**window**, or a **word** — the read path has already decided which, so this renders three
things and cannot invent a fourth.

**Why it is not cosmetic, in the store's own numbers:** 16,254 of 18,972 news items (85.7%)
carry a **quarter-hour bucket**, and 2,220 more carry **no minute at all** while their file
still stamps them `T00:00:00Z`. Printing a bucket's lower edge as an instant fabricates
precision on sixteen thousand rows; printing a date-only row at its stamped midnight
fabricates a time on two thousand more. **196 rows genuinely are midnight**, so "is it
midnight?" can never be the test — only the confidence word decides, and only the read path
reads it.

**The three are told apart by SHAPE, not hue (F3880):** an instant is bare digits, a window
carries an en-dash and a `⧼` bracket glyph, an absence is a chip wearing its word. A
screenshot in greyscale still reads correctly.

### carriers(td, nw, outw, listw)
**HOW MANY CARRIED ONE STORY — AND HOW MANY NEWSROOMS THAT REALLY IS.** Rows sharing a
`cluster_id` are ONE story: eight affiliates running one wire copy is one line, `×8`.

**Copies and outlets are different numbers and the gap is not small.** On 20260820 one story
is `×109` from a **single** outlet's feed repeating, and another is `×61` across **61
different newsrooms**. Printing `×109` beside a list of outlets lets the first read as the
second, so this prints both and **says which is which** when they disagree.

### coverageChips(COV, o)
**WHY A DAY IS AS THICK OR AS THIN AS IT IS**, in the builder's own counts, beside the table
they explain.

**It is canonical because it already drifted.** I wrote it twice — once per face — and within
one sitting a one-word grammar fix (*"1 sources answered"*) landed on one face and not the
other. Two faces stating the same day's coverage in two different sentences is exactly the
drift the canon exists to stop, and a shared table function does not stop it.

**What it is for:** over the 32 built days, weekdays carry 439–1,388 items and weekends
150–310, and three weekend days carry **no venue notice at all** because the exchanges post
nothing. A quiet Sunday with no explanation reads as a broken pipeline. Separately, recent
days carry far more than old ones because live feeds hold only a day or two — 20260720
answered with 5 sources, 20260820 with 18 — so **an old day must not be mistaken for a quiet
one** either.

`o.filtered` adds a dashed chip saying the counts are the **whole day** while the table below
is filtered — a day-wide number sitting silently over a filtered table is the page saying one
thing and showing another.

### moneyTaken(td, pp, takes, o)
**Money, or the word the store put on the row.**
* — and then: "you should
just wire things to the UI never infer anything."*

**This function used to infer, and it no longer does.** Its first version compared `n_takes`
against `n_traded` to work out which of four things a `0.00` meant, because no column said. That
reading was right — checked against 7,596 day rows — and it was still **this lane deciding what a
row meant**, which is the one thing the ruling forbids.

`MODEL_MATRIX` (contract V1.5) carries **`outcome_word`**, written by the generator from its own
counts at write time: `TRADED | TOOK_NOTHING | ALL_BLOCKED | FLAT | NO_ROW`. So this reads the
word. `TRADED` and `FLAT` print the money — **FLAT included**, because a seat that traded and came
out level made exactly `0.00` and that *is* the number. Everything else wears its word.

The count comparison is gone. If it ever returns, the gate that measured the four populations is
still in the suite to say so.
`pp` a stored card · `o` `{outcome, show, dp, saved, taxed, src}`.

### labelledCounts(host, items, o)
**Two or more counts that cannot be read as one.**

**The shape is the guarantee, not the discipline.** `41 blocked` beside `68 blocked` invites
the eye to add them — and the two conductors did not block 109 positions between them. They are
**two rulings on the same day**, and 27 of v1.3's blocks are v1.2's blocks again. So every count
carries its own label glued to it, and **there is no slot in this control where a total could
go**. A face that wanted to merge them would have to build a different control, which is the
point (F978 — the same law that keeps two fee bases apart).

Each item may name its own **mark**, so a count ties to the glyph it counts: `dash` draws the
dashed outline (conductor v1.2), `hatch` the mirrored hatch (v1.3-only), none draws no swatch.
`items` `[{label, n, mark, ink, why}]` · `o` `{sep, unit}`.

### twinTotals(host, sides, o)
**TWO SETS OF READINGS THAT CANNOT BE ADDED.** 

**This is not a layout helper — it is the shape that makes blending impossible by accident.**
Two columns, each with its own heading and its own readings, and **no row that spans both**.
There is nowhere on it to put a combined figure; a face that wanted one would have to build a
different thing, which is exactly the point.

**Measured, on the page it was built for:** TRY1-A is **+93.8 pp over the 24 days its fit had
already seen** and **−11.5 pp over the 8 it had not**. One number for that seat would read
+82 pp and would be a lie about every day that has not happened yet.

`sides` `[{head, why, readings:[{label, node|text, hint}]}]` → the box.

### priceTape(bd, o)
**ONE COIN'S PRICE THROUGH A DAY, WITH ITS TRADES ON IT.** 

**The second extraction, for the same reason as the first.** The Day face already drew this
band and the Models page needs the same picture of the same store. `dayTape` moved the
POSITIONS band here; this moves the PRICE band, so neither has two implementations to drift
apart.

**What it draws and nothing else:** the stored mids (or the bucketed candles), the **gaps**
where the store has no row, and the trade marks. Storms, news pins and the running P&L are
the Day page's own furniture and stay there — this is the tape, and a function that quietly
grew a fourth concern would be a page pretending to be a primitive.

**One drawn point is one stored row**, and a gap is drawn as a gap — never bridged.

`o` `{mids, card, bars, grain, marks, vscale, rows, name, lineOpts, tradeOpts}` →
`{gr, tres, cres}`.


**Amended 20261005 (the UI lane; contract V1.50 RIDER 3: "THE PRICE is the build's own C13 minute price ... S01 (the close)
as the line, S02 and S03 (the minute's high and low) as its range band, S05 (the mid) pickable beside; an empty minute a gap
with C13's reason").** Three optional inputs, all stored series, none minted: `o.range` `{lo, hi, why, opacity}` (two
minute-indexed series shaded between by `rangeBand`, a minute where either edge is missing breaks the band), `o.lines`
`[{mids, colour, dash, width, why}]` (more stored series on the same ruler, by `line()`), and `o.gapWords` (the store's word
for each missing minute, printed at its gap through `gapRuns`/`gaps`). The range and the lines are counted into the window's
min and max, so nothing they hold is drawn off the band. Without them the tape is the tape it was.

### selectionChart(host, B, o)

**`o.bIsLine` (added UIM64, §V1.13A).** The B series has been the CONDUCTOR for its whole
life, so it was drawn on `o.condOn` alone. With the LINE selector's `both` it carries **the
other LINE** — and until this option existed the caller supplied that series, labelled it,
and the kit **silently threw it away**: the page said `both` and drew one curve. Set
`bIsLine: true` when B holds a line of its own; the conductor path is unchanged, and the two
lines are drawn **side by side on one scale, never blended, never averaged** (F7058 R6).
`twinLabels.b` names whatever B actually holds — the conductor version, or the other line.
**THE WHOLE BY-SELECTION CHART, NOT A PIECE OF IT.** 

**He was right, and this is the correction.** `dayTape` extracted the **lane band** only, and
the Models page then hand-built a frame, an axis and a caption around it. That is **the fork
with extra steps**: the two charts looked alike and were not the same thing, so the Day page's
**zoom**, its twin P&L, its money-by-hour and its window label never reached the Models page —
and the next change to either would have widened the gap.

**The unit of reuse is the whole chart.** This composes the storm wash, the positions band,
the twin P&L (as booked vs under the conductor, one scale, never blended), money by hour, the
time axis, **the drag/stretch handles** and the crosshair across every band. A caller gets the
same picture *and the same gestures*, or it gets neither — **zoom is not a feature one page
has, it is part of what this chart is.**

**`winKey` keeps two pages' windows apart.** The first drag on the Models tape wrote *both*
`win` and `twin`, because the key was never passed through to `attachAxes` — so zooming one
page moved the other's saved window. One writer, one key, per chart.

**THE LANE COUNT FOLLOWS THE DATA, AND THE SPACING FOLLOWS THE LANE COUNT.** Nine lanes was
the mock's number and it was hard-coded into **both** faces; the Day page also passed in the
six band pixels (`232 / 270 / 344 / 368 / 416`, height `430`) and the Models page did not — so
one canonical chart had two spacings, and neither could survive a lane count that moves.

- `lanes: 'all'` draws every coin the day put on the tape (the **coins** dial).
- Otherwise the count is `max(o.lanes, laneOrder.took)` — **raised to fit every lane the
  selection took money on**, so a cut can only ever drop coins it took nothing on.
- The lane **height** then steps down (`22 / 18 / 16`) so the card does not grow with the
  count: at 9 lanes the band is the mock's own 198px, and at 11 — the tallest a raised cut
  has produced on any measured day — it is still 198px. Only `'all'` pushes past it, and
  that is a reader asking for it, which is why C13 (the chart must leave room for what is
  under it) measures the default.
- The bands are **offsets from the tape's bottom** (`+16 / +38 / +74 / +24 / +48`, height
  `+14`), which reproduces the mock **exactly** at 9 lanes of 22 and keeps reproducing it
  when the count moves.

`o` `{y0, laneH, lanes, labelW, w, h, right, minSpan, domain, win, winKey, condOn, storms, hh,
onpick, onwin, bands:{axisY, runTop, runBot, hourTop, hourBot}, twinLabels}` →
`{svg, ch, res, shown, hidden, lanesAll, lanesTook, lanes, laneH, twin, hours, win, counts}`.

### ruler(host, o)
**A READING THAT NAMES ITS OWN RULER.** 

**Neither number was wrong and the page never said which was which.** Measured on that seat
and that day: **−55.47 is 70 POSITIONS** priced by the settlement store's `net9_pp`;
**−190.25 is the 216 LEGS those same positions carry** — 3.09 each, across five strategy
families — summed with the trade store's leg-level `net_pct`. Two populations, two recipes,
one page, no label. That is the **F978/F6879** defect: two rulers printed side by side as if
they were one, and a reader can only conclude the page contradicts itself.

A number now says **what it counted** and **what else there is to count**. It is a function
and not a sentence typed three times, because this was the third place that explanation was
needed and the first two had already drifted.

`o` `{n, unit, recipe, store, other, why}` → the chip.

### byTradesTable(host, B, o)
**THE SELECTION'S OWN TRADE LIST** — the other half of *"different charts that you hand
built"*. The Day page listed the selection's trades under its band and the Models page listed
nothing, because this lived in one face and nowhere else.

**A blocked row wears a `⊘` and a wash; a ghosted row is faint and takes no click** — drawn,
never hidden, because a selection that hides what it passed on cannot be judged. The row click
means whatever the caller says it means.

`o` `{condOn, exitKey, hh, onpick(row), none, title, foot, maxH, sortKey, sortDir, onsort}`.

### laneOrder(B)
**THE ORDER THE COIN LANES ARE DRAWN IN, AND WHICH OF THEM MAY NEVER BE CUT.** 

**The cut was honest; WHICH lanes it cut was not.** The sort was `|pp|` alone, and a lane
whose money is an **absence** unwraps to 0 — so it sorted level with a lane that made
nothing. Measured on 20260821 / H050: the nine-lane cut dropped **TAO (+1.644 pp over 4
takes)** and **ONDO (+1.568 pp over 1)** off the picture, while ghost-only lanes above them
kept their slots. Money the selection **made**, not drawn.

Lanes now come in two groups, and **the cut may never bite into the first**:

- **TOOK** — the selection has takes on this coin, ordered by its own money
- **SEEN** — it took nothing here, ordered by how much there was to pass on

Both faces call this, so the Day page and the Models page cannot cut differently — and
`selectionChart` raises its own lane count to `took` before it cuts.

`B` a `dayone_by` block → `{rows, took, all}`.

### dayTape(ch, B, o)
**ONE DAY'S POSITIONS, AS THE DAY VIEW DRAWS THEM.** 

**This is an extraction, not an invention — but it was too SHALLOW.** The Day face held ninety
lines that turned a `dayone_by` block into a positions band, and the Models page needed the
same picture of the same block. Extracting only the band left the second page hand-building a
chart around it; see `selectionChart`, which is the unit that should have moved. Copying them would have been exactly the fork this canon exists to stop — a span
drawn one way on one page and another way on the other, drifting the first time either was
touched. The composition moved here and **both faces call it**.

Every hard-won detail travels with it: a lane whose money is an **absence wears the word**,
never the card object (that printed `[object Object]` three times before it was fixed); a lane
that took nothing says **"— none"**, not NOT_YET, because nothing is owed; a blocked span is a
**dashed outline with a ⊘** so the block reads without colour; and lanes that do not fit are
**counted out loud** rather than silently dropped — the note now **names the coins it cut**
and says which group they came from, so "9 of 17" is never a number a reader has to trust.
The order itself is `laneOrder`'s.

`o` `{y0, laneH, lanes, labelW, axisY, condOn, storms, onpick, hh}` → `{res, shown, hidden, band}`.

### eventsTable(host, D, o)
### newsTable(host, D, o)
**THE TWO TABLES THIS ORDER ASKS FOR, DEFINED ONCE.** `dataTable` alone was not enough: with
each face declaring its own columns, a column added to the news on the calendar tab and
forgotten on the Day page is exactly the drift the canon exists to stop. The order asks for
the **same shapes** on both faces in so many words, so the **columns** are canonical too.

`eventsTable` → TIME · TYPE · EVENT · SOURCE · SCOPE
`newsTable`   → TIME · MEANING · HEADLINE · CARRIED BY · SOURCE

Both take the read path's block whole (`{rows, none_word, …}`) and hand their empty state to
`nothingHere`, so **a day with nothing says a sentence** and both faces say the same one.
**Change a column here and all four tables change.** That is the point.

## AMENDMENTS, 20260823 (the MODELS order)

<!-- LEVEL 2 ON PURPOSE. C21 reads `^### name` as "this export has a manual row", so a `###`
     heading that is not an export name puts a row in the manual with no function behind it
     and the check fails on it -- which it had been doing, silently, since this section was
     written on 20260823: 96 exports against 97 rows. An amendment section is ABOUT the
     exports, not one of them, so it sits a level up. -->

**`bars()` gained `it.dash` and `o.onpick`.** A day the model's fit had **already seen** and a
day it had not are the same number and a different fact, so they must not look the same:
`dash` draws the seen ones **hollow**, which survives greyscale (F3880). `onpick` makes a bar
a door — the owner asked that clicking a day open that day. Neither changes what a bar means;
both were added rather than a second bar function being minted.

**`dataTable()` gained sorting** (`o.onsort`, `o.sortKey`, `o.sortDir`, `col.sort`,
`col.value`). **Sorting REORDERS what the read path already returned** — it never folds,
filters or recomputes — and the arrow states which order is on screen, so a reader is never
looking at an order the page has not declared.

It owns the **comparator** as well as the heads. The first cut drew the arrows here and left
each face to write its own compare — half-canonical, which is the state a column drifts from.
**A row with no value sinks in both directions**, because a row with no number is not the
smallest number; it is a row with no number.

### controlCSS(scope)
Injects the styling for the control shapes, the month grid **and the table** once, scoped
to a selector, so **no face restyles them** and every page's controls, calendars and tables
are the same height, radius and border.

**Fixed 20261005: the FIRST call returned `undefined`.** The early return was made to say `''` (UIM59) and the path that
injects the sheet still fell off the end, so every face writing `st.textContent = U2C.controlCSS() + css()` on a fresh page
got `undefined.rc-bar{...}`: its FIRST rule died (record.js, e1.js, e2.js, e3.js, l0b.js) and its bar lost its flex. It
returns `''` on every path now. The sheet also carries the compact `multiPick`'s panel (`.mpc`, `.mpc-p`, `.mpc-r`).

---

## The time chart over the chart library (UI2 V2.15, refactor R4b)

): our kit over ONE external engine, Lightweight Charts 5.2.1 (vendored in static/, licence beside it).
**A tab never calls the library itself**: it hands `timeChart` the stored values and gets the chart back. Guard G14
(tests/test_kit_census_v3.py since V2.31) counts every direct library call left in a served page; R5 brings that count to 0.

### chartLib(cb)
Loads the library once (`/static/lightweight-charts-5.2.1.standalone.production.js`, one script tag however many charts ask) and
calls `cb(LC, null)`; when it cannot load, `cb(null, {word: 'BREAK', why, read_from})`, so the caller prints the word, never a
blank box. `timeChart` calls it for you.

### timePoints(points, o)
**The pure part: one library point per stored row.** `points` are `[{t, v}]` or `[t, v]` (candles `[{t, o, h, l, c}]` or
`[t, o, h, l, c]`); `o = {time: 's'|'ms'|'us', kind: 'line'|'step'|'histogram'|'candles', signed}`. A number is kept exactly;
null, '' or a word becomes a whitespace point, so **the line breaks there and is never bridged** (R6): the library alone joins
two points across whitespace (measured on 5.2.1, 31 Oct 2026), so the last point before a gap leaves on no ink (a line point's
colour paints the segment leaving it); a value standing alone between breaks is counted (`alone`) and `timeChart` draws it as a
dot. A word is counted under its name, apart from the plain gaps. Times go in the stored order: a row that goes back in time refuses the whole series with BREAK (the kit never
sorts); two rows in the same second draw the later one and count it (`sameSecond`), because the library holds one point per
second. `signed` (histograms of money only) gives each bar money's ink at or above 0 and bleed's below (F3880).
Returns `{data, drawn, gaps, words, sameSecond, alone, refused}`.

### timeChart(host, spec)
**One time chart.** `spec = {series: [{id, name, kind, role, points, unit, dp, pane, prov, signed}], time, panes, height,
seconds, date, empty}`.
- **Ink by role only**: `role` is tape, money, bleed, mark, ink, dim or a series index (`seriesInk`); a series that brings
  `color`/`colour` refuses the chart with BREAK, so no face invents a colour. Candles: blue up, orange down, as `candles`.
- **Kinds**: line, step (the library's step line), histogram, candles; `pane` puts a series in a lower pane, `panes` gives
  each pane its stretch.
- **Absence**: no drawable value in any series prints `nothingHere` with `spec.empty` (default ABSENT); a refused series is
  named in the legend with its word; a note under the chart counts the rows without a value, the words and the shared seconds.
- **Provenance**: the legend's hover and the readout's hover give each series' `prov` (`{fold, read_from}` or a sentence); the
  readout prints the UTC time and each series' stored value (with `dp`, and `unit`) where the pointer is, or "no stored value".
- Numbers print with the program's minus (U+2212), as `pp`.
- Returns at once `{host, counts: {series, drawn, gaps, words, sameSecond, alone, refused}, chart(), grow(id, points), remove()}`;
  `chart()` is null until the library has loaded. `grow` adds new stored rows at the end (a live chart); a row at or before the
  last drawn second is skipped and counted, never moved.
- **V2.28** (refactor R5, the charts; all optional, so every earlier chart draws as
  before). A series may name `fmt(v)` (how its stored value prints, in the readout and on its price scale; the drawn value stays the
  stored one), `scale: 'left'` (its own scale on the left of its pane; the chart then shows its left scale), `inkBy(v, i)` -> a role
  (an ink per point, by role only: a colour refuses the series with BREAK), `width` (1 to 4), `read: false` (left out of the
  readout), `legend: false` (not named in the legend), `marker: false`, `ref` (a reference level, e.g. 0: a faint dashed rule, no
  label), `range: [lo, hi]` (its scale reaches at least lo..hi, never narrower than the data) and `edgeName` (true: its name, or a
  text of the page's, at the right edge at its last value, nudged apart from the others). The chart may name `paneTitles`
  [text per pane], `readLabel(t)` and `readExtra(t)` (the readout's time words and one more line of the page's), `readLast` (away
  from the chart the readout shows the last stored row, not a prompt), `fixed` (no scroll, no zoom), `rightOffset` (empty bars
  after the last row) and `ladder` `{series, last, pct, up, down, fmt, title}` (amounts by price level drawn on the price axis to the
  right of the last candle of `series`: up levels in money's ink, down levels in bleed's, bar length by amount, a 'close' mark).
  Used by the Dashboard's market page (static/intel_v10.html: the coin's candles with 4 panes, every coin's path with the top and
  bottom 3 named, the hourly lines and bars).
Tests: verify/kit_timechart_v3/test_timechart_v3.js (node, a stand-in library and page; v1's 15 + 10 for V2.28 + 6 for V2.29; mutants 28) and
verify/kit_timechart_v3/browser_timechart_v1.js (Chromium with the real library: the gap is measured on the pixels).

V2.29 (LIVE4 UI-142041): `grow` keeps the series' inkBy, adds the grown rows to what the readout and the edge names read, and
moves the last row (`H.lastT`; readLast follows it unless the pointer is on the chart); a series with inkBy must name its
legend's `role`; a series index that is not a whole number refuses (never throws); a refused series keeps its word in the readout.
Tests: verify/kit_timechart_v3 (31 tests, 28 mutants).

## The one table (UI2 V2.16, refactor R4c)

PLAN_UI2_REFACTOR_V1 R4: "the one table: columns with plain names and units, empty words, provenance, sort". A tab hands `table`
its columns and the stored rows; the kit prints every cell one way. It draws **through `dataTable`** (sort, filter, scroll and
footer as proven there), so the kit keeps one table engine. Guard G14 counts the hand-built tables left in served pages (22 on
V2.13); R5 moves them, `newsTable` and `eventsTable` onto `table`, one tab at a time.

### tableModel(spec)
**The pure part.** `spec = {columns: [{key, name, unit, kind, digits, url, width, wrap, filter, sort}], rows, read_from}`;
`kind` is text (default), number, time or link. Returns `{heads, rows: [{row, cells}], words, n}` or `{refused}` (BREAK) when the
spec is wrong: no columns, a column without a key or without a plain name, a key twice, an unknown kind, a code name as the
head (a name equal to a key with `.`, `_` or `:`), rows that are not records.
- **Heads**: the plain name and the unit, "price (USD)".
- **Numbers**: the stored number as stored; `digits` only when the column asks; the minus is U+2212 (as `pp`). A text in a
  number column is BREAK, never a guess.
- **Empty**: null, '', NaN print ABSENT; a row without the field prints NO-FIELD<key>; a word the read path gave (`{word, why,
  show}`) is kept as it is. Never a blank, never a zero.
- **Provenance**: each cell's hover is "name (unit): value, from <read_from>", the cell's own read_from, else the row's, else
  the table's.
- **Sort value** (`sortv`): the number, the text in lower case, or the time as stored; a word has none, so it sinks below every
  value in both directions (`dataTable`'s rule). `words` counts each column's words by name.

### table(host, spec)
V2.35: a page that redraws a live table may pass `filters`, `sortKey`, `sortDir` and hear `onfilter`, `onsort`, so the reader's choices survive the redraw.
**The one table.** `tableModel` drawn through `dataTable`: number cells right-aligned (`td.num`), a word as a `wordChip`, a link
column's text as a link (`url` is a row key or a function of the row), every head sortable unless `sort: false`, `filter: true`
gives the column dataTable's picker. The footer says "empty cells by column:" with each column's word counts, then `spec.foot`.
No rows: `nothingHere` with `spec.none` (default HAVE "the store holds no row for this table"). A refused spec prints
`nothingHere` with the BREAK. Returns `{box, model}` or `{refused}`.
V2.17 (refactor R5, the News tab first): a column may name `tone(row)` -> crit, warn or dim (the shell's colours with their weight;
any other name draws plain; the symbol and the word stay in the text, never colour alone), and `order` (a row key to sort on instead
of the printed text, e.g. the time in microseconds behind "12:03:41"); the table may name `row_class(row)` and `row_title(row)`
(a class for the page's own row style, a hover for the whole row), passed to `dataTable`'s `rowClass` and `rowTitle`, which every
other caller leaves out.
V2.22 (refactor R5, the remaining tabs): a column may name `node(row)` (the page's own
drawing of the stored value, e.g. an arrow and a band; not asked for a word; the model's text stays the sort, the filter and the hover)
and `cell_class(row)` (a class of the page's for that cell: stale, empty, flag); the table may name `on_row(row)` (a click on the row
opens something; a click on a link or a control inside stays theirs), `groups` [{head, span}] (a row of group heads; spans that do not
add up to the columns draw no group row) and `cell_ref(td, row, key)` (called for every drawn cell, again after each sort, so a live
page changes a cell in place).
V2.23 (the Live table): `cell_ref` is called AFTER the kit drew the cell (a live page may rewrite it in place: its own print of a
value, its stale mark), and a column may name `head_title` (its meaning and where its name comes from, on the head's hover).
Tests: verify/kit_table_v4/test_table_v4.js (node, the stand-in page; v3's 21 + 1 for the V2.23 options; mutants 21) and
verify/kit_table_v1/browser_table_v1.js (Chromium, the real kit and CSS: heads, words, hover, sort with words last).

## The shapes of a report page (UI2 V2.29, refactor R5 finished)
); LIVE4's review UI-142041, must-fix 1: V2.28 said "every chart on the kit" while the market page
still drew its heat maps, tile map, columns, bars and markers with its own styled HTML and its own green and red, and guard G14
(svg, chart library, tables only) could not see them. These six draw them now; G14 V2 (tests/test_kit_census_v2.py) counts sizes and
colours set from a value in every served file, and the market page's make refuses them in its script.
**The shade, one rule for all six**: strength f = |v| / max (at most 1), bent by the curve (`sqrt` or `linear`), from the floor:
alpha = floor + (1 - floor) * curve(f). A value under `within` (and 0 when `zero: true`) wears the faint ink, no side. The side is
`inkBy(v)` (else money for v >= 0, bleed below) or a row's own `role`, and must be a kit role (money, bleed, mark, ink, dim, tape,
faint): any other answer refuses the WHOLE shape with BREAK and why (never a half drawing). No value: `none` ('transparent' or
'soft'). Each returns its element; a page that writes HTML takes its outerHTML. The page keeps its layout classes (`cls`); the kit
sets every size and ink that comes from a value. The kit sums nothing: weights, maxima and running totals are the page's.
Tests: verify/kit_shapes_v2 (17 tests, 24 mutants; V2.31); on the page: verify/intel_v10_3.

### heatGrid(spec)
Rows of cells, one stored value a cell. `spec = {rows: [{label, href, role, cells: [v]}], head: [text], mark (a column index:
cls.mark on its head and cells), flat (every cell a child of one CSS grid; `columns` its template), scale {max, curve, floor},
within, zero, inkBy, none, tip(row, col, v), cls {grid, row, label, cell, head, mark, cellTag}, read_from}`. `.counts {cells,
drawn, empty, flat}`. Used by the market page's hour map (marketHeat) and its last 14 days (grid14).

### shadeScale(spec)
The strip under a heat grid: per side `{role, lo, hi, text}` a gradient of five stops from the floor to the full ink, between its
two end words; `title`, `note`, `scale {curve, floor}`, `cls {wrap, title, end, bar}`.

### shadeSwatch(o, cls)
A legend swatch: `{role, f}` (a role at a strength) or `{v, spec}` (a value on a heat spec, e.g. the tile map's −5% ... +5%).

### treemap(spec)
Groups of tiles, each as large as its weight (squarified: Bruls, Huizing, van Wijk), shaded by its value on `ink` (a heat spec).
`spec = {groups: [{name, w (the group's total: the page's), items: [{key, w, v, href, tip, data}]}], W, H, ink, content(item,
rect) -> html or null, groupMin [w, h], cls {map, tile, group}, read_from}`. A tile whose content is null is too small to name:
its key is in `.small`, in order. A group or tile without a weight above 0 refuses. Used by the market page's tile map (treemap8).

### meter(spec)
One horizontal track: `kind` 'fill' (f or v / max from the left, role, track {role, f}), 'signed' (v / max from the middle, money
right, bleed left; or f and side), 'mark' (a marker at pos or v on lo..hi, a track from one side's ink to the other's), 'parts'
(flex parts as wide as their counts, each in its role's ink; textInk), 'flow' (segments a..b on lo..hi, the caller's running total,
with marks). `height`, `opacity`, `cls {track, fill, mid, mark}`. Used by the market page's crowd, breadth, book and range bars,
who-drove stack, account sizes and flow steps, and the Dashboard's funding bars.

### inkWord(o)
A word or glyph in a kit role's ink (UI2 V2.31; LIVE4 review UI-162937 item A): `o = {role, text, f, cls}` returns a span whose colour is
the role at strength f (default 1); a role that is not the kit's refuses with BREAK. A page never writes `color:` from a value itself
(G14 V3 counts it). Used by the market page's coloured words (kinkHTML); the quadrant glyph keeps the page's own ink by a fixed class (look as V2.30). Tests: verify/kit_shapes_v2.

### columns(spec)
One column a value, rising from its box's bottom: height |v| / max (at least `min` % for a value that is not 0; `round` to whole
percents), side by sign or `role`; `behind {v, tip}` an outlined column behind (the median coin); `halves [{f, role}, {f, role}]`
a top half rising and a bottom half hanging (two sides of one hour); `tag` 'button' with `attrs`; `span` (spans inside a button);
`cls {wrap, col, top, box, label, half}`. Used by the market page's sessions and buckets and the Dashboard's liquidations by hour.

## WHEN A CANONICAL FUNCTION IS WRONG, FIX IT **HERE**



A bug worked around in one face is a bug every other face still has. Fix it in the kit, add
the reason to the function's comment, and the whole platform is fixed at once. Six were
found and fixed here in the first two sittings — each one is scar tissue in the source:

| what was wrong | where | what it cost |
|---|---|---|
| the window was **assigned**, not mutated, so the face kept the old one | `attachAxes` | every gesture rewrote the address and redrew the identical picture — the owner reported the chart could not be zoomed at all |
| `preventDefault()` on `pointerdown` suppressed the browser's `dblclick` | `attachAxes` | "double-click resets" silently stopped working |
| a **zero-height** ribbon still stamped `data-band` | `zones` | any check counting bands counted each one twice |
| the whole domain was walked and left to the clip | `line` | thousands of invisible nodes, and "how many rows are drawn" became unmeasurable — the number C19 uses to prove nothing was merged |
| no layer separation | `frame` | a zero rule painted **over** the P&L line it is meant to sit behind |
| a small label was 9.5 px | `note` | it did not match the platform's own 10 px |
| a running line's END LABEL was whatever the caller passed, never checked against the line | `stepFamily` (every running line on the platform) | a curve ending **−2.402** printed **+2.04** — the wrong SIGN — because the face picked its series and its end value as two separate expressions and one was a LEG fold while the other was a positions-once row. `endValue` is now an ASSERTION: it wins inside the rounding allowance (0.011) and otherwise the DRAWN end is printed with △ DISAGREE |
| a lane count handed in as an **absence card** was stringified straight onto the glass | `spanLanes` (via the `byLanes` mapper) | `[object Object]` printed over the value beside it. Every absence on the page already wears one of four words; the lane count had no path to render one, so it rendered the box. Found in the UICLEAN3 pixels, 20260906 (§V1.41) |
| **the window's own census was drawn as pressable-looking chips** | `windowLabel` | three amber lozenges (`12 coin lane(s) not drawn`, `130 ghosted`, `8 blocked by conductor …`) sat in the Day header wearing the control shape, and not one of them can be pressed. They are text now, with a `△` glyph so the warning survives without the amber (F3880) |
| `controlCSS()` injected its sheet and returned `undefined` on the FIRST call | `controlCSS` (every face that writes `controlCSS() + css()`) | the face's first rule became `undefined.rc-bar{...}` and died silently: record, e1, e2, e3 and l0b drew their control bars without their flex. Found 20261005 by the UI lane building the Day tab; it returns `''` on every path now |

**And aim the poisons at the canon, not at the face.** A poison on a canonical function
stops moving when a face is refactored, and it is reusable: kill `moneyCell`'s glyph once
and every face that prints money is tested. Seven controls stopped biting in one sitting
because each named a line that had moved into this file.

## ADDING A FUNCTION

1. Write it in `static/u2chart.js`, above the export block, with the law it carries in its
   comment.
2. Add it to the export block at the bottom of that file.
3. Add a `### name(...)` heading here with what it prints and which rule it holds.
4. Re-run `verify/verify_uim6.py`. **C21 refuses if steps 2 and 3 disagree.**

## WHAT IS NOT HERE YET, AND IS OWED

- ~~**A crosshair with a value readout.**~~ **BUILT 20260821** — `crosshair()`, on the
  owner's order. It reads both axes and snaps its clock to a stored minute.
- **Touch and kinetic pan.** `attachZoom` uses pointer events, so touch drags, but there is
  no inertia and no pinch.
- **A y-axis the reader can drag** to change the value scale by hand.
- **A second value axis** on one band (for a series in different units).
- These are named so the next agent extends the canon rather than working around it.

**It returns a STRING on every path** (20260825). It injects the stylesheet itself and used
to `return;` — *undefined* — once it had. A face writing the obvious
`st.textContent = U2C.controlCSS() + myCSS` then got the literal characters `undefined`
welded to the front of its first rule: `undefined.ml-owed{…}` matches nothing, so **exactly
one rule died and every rule after it worked**. Nothing threw, and a box that lost its border
is not something you notice in a screenshot unless you are looking for it. Empty CSS is `''`.

### condAccount(host, P, o)
THE CONDUCTOR ACCOUNT PANEL (§V1.26). One row per (seat × conductor): blocked, avoided,
forfeited, the day's `value_pp` and the era sum with its day list on the hover. `P` is
`cond_value_day()`'s block; `o.era` is `cond_value_era()`'s.

**The colour is never the message.** The clause says "green when value > 0, red when
value < 0"; those hues stand for a CLAIM — the conductor sees what this seat cannot, or it
is charging a redundancy tax — and the claim is printed as **COMPLETES / TAXES / NEITHER**
beside every number (F3880). A panel whose meaning is a hue is a panel the owner cannot
read.

**Nothing here subtracts.** `value_pp = avoided − forfeited` is the store's own column,
written once at write time. This ranks on it and prints it. The era total is the reader's
SUM and carries the exact days it covers on the hover, because a total nobody can read back
to its days is a total nobody can check.

**The union conductor is ONE NAME.** `v1.3<THE UNION: v1.2 OR 50/3>` arrives whole and is
rendered whole — never a label plus a footnote, because the producer wrote one construction
and the UI must not show two.

### the running band's `runRef` / `refLabel` / `endRef` (§V1.29)
A FOURTH series on the running band, drawn FIRST so every other line paints over it, in the
muted ink with a dotted stroke. It is the thing being measured AGAINST, not a candidate.

**It contends for nothing.** A, B and C are already spoken for — the conductor's two faces,
the second LINE, the three take laws — and this face's rule for a contended slot is that the
caption names the loser. A reference line taking one of them would silently drop whichever
series was there. `twin.a`/`twin.b` skip it by its own presence, so a caller's gestures still
reach the line the reader selected, and `twin.ref` is the reference when there is one.

**No subtraction anywhere.** Two lines are drawn and the eye reads the gap. §V1.29's "the
booked line stays drawn beneath for the delta to be visible" is a PICTURE instruction, and
this is the picture.

### dayTape's `pxOn` / `pxName` (§V1.29)
The span's end VALUE becomes the third dial's per-trade `realized`; the span's end MINUTE
does not move, because PPX_TRADES carries no minute of any kind and placing one would mean
inventing it — the same refusal the crowned-rule overlay directly above it keeps.

`pxOn` is the CALLER'S, set only when the read path actually applied a repaint. The glass
never decides that from the shape of a value: a bar repainted because a cell happened to be
present is a bar nobody can account for. A position the model did not price keeps the book's
number and says `AT THE BOOK` on its label and its hover — held, never dropped.

**A position can be several bars.** The store is cut per position_id and the tape draws
LEGS, so every leg of a repainted position wears the same number. It is one outcome shown
several times, which is why the line beneath and the lane's own figure are POSITIONS ONCE
and nothing on this page adds these bars up.

---

## AMENDMENT · UIM82 (20260902) — TWO EXPORTS THAT HAD NEVER BEEN WRITTEN DOWN

C21 says every kit export carries a manual row here. `censusStrip` and `runStrip` have been
exported by `u2chart.js` since before UIM78 and **neither had one**, so C21 was red and read
as one of the four standing `gate_lanes` failures rather than as a documentation debt with a
name. It was also counting a PROSE heading (`### the running band's …`) as a manual row for
an export called `the`, which is the same defect its own message describes for
`### AMENDMENTS` and which was only ever fixed for that one word. The parser now requires the
opening paren of a signature; that drops exactly the one prose heading and keeps all 101 real
rows, measured before the change.

### censusStrip(host, cen, xcen)

**Which seats the glass could NOT show, said in the seats' own words.**

Two censuses on one strip and they are never merged: `cen` is the ENTRY-model census and
`xcen` is the EVERY-TRADE / EVERY-EXIT-MODEL one. Each is drawn only if it was passed, each
carries its own `says` line, its own `law`, and its own `read_from` in the hover, and a
census that refused arrives as a `card` and is drawn with `wordChip` instead of a tag — the
absence keeps its class word rather than becoming an empty strip (F6329).

**The missing seats are listed one by one, and the kind rides on the word, not the colour.**
Each entry in `cen.missing` prints `seat · word` and hovers its own `kind` and `why`. A seat
whose `kind` is `DEFECT` is styled apart from one that is merely absent, but the KIND IS IN
THE HOVER TEXT as well — the owner is colour-blind (F3880) and a strip whose whole message is
"these are different" may not carry that message in hue alone.

**The hovers are `.title`, not `why()`.** These are HTML spans. `why()` appends an SVG
`<title>` child, which renders nothing at all on an HTML element, so a provenance line
attached that way is the same as no provenance line.

→ the strip node, or `null` when neither census was passed.

### runStrip(host, run, span)

**Whether THIS RUN sealed the day you are looking at.**

`run.scope === 'IN_RUN'` prints the run id (or `SEALED`) as an OK tag, and hovers the whole
provenance the caller handed it: `sealed_at`, `gate`, `seal`, the run record's own `join_law`,
and `read_from`. When the day is outside the run, or the run refused, the strip prints the
refusal's word with `wordChip` — a day this run has not reached is an ABSENCE WITH A NAME and
never a blank space where a seal would be.

**The seal time is printed beside the id, not folded into it.** `sealed at <t>` is a second
tag: one fact per tag, so "which run" and "when" can be read apart.

→ the strip node, or `null` when neither a run nor a span was passed.

### chatThread(host, events, o)

**The saved events of one chat, drawn like Claude's own chat in UI2's colours (V2.45).**

`events` are exactly what the chat runner saved (`k` = `user`, `start`, `text`, `tool`, `tool_done`, `done`, `error`); the function places them and computes nothing. His message is a
soft bubble on the right; Claude's text has no box and is set in a serif, because the serif is Claude's voice; every run of tool steps folds into ONE quiet line ("2 steps: <the last
one>") that a click opens to the full list. While a turn runs the newest line wears a pulsing dot (a still dot with reduced motion), and "Thinking" shows while only his message is
there. An error is a line starting with ⚠: the symbol and the words carry it, never colour alone.

**The result text is shown once.** The streamed text deltas ARE the answer; the `done` event's result text is drawn only when nothing streamed in that turn, so an answer never
appears twice. Text is put with `textContent` only: paragraphs, `- ` lists, `` `code` ``, `**bold**` and fenced blocks are built as nodes; a `<script>` in an answer stays characters.

`o.greeting` is the line shown (with the trading logo, three rising candlesticks in the accent blue, V2.46; orange stays the lost-money signal) while the chat has no events, centred. Calling it again with more events redraws the whole
thread (the caller keeps the scroll).

→ `{ blocks, live }`: the blocks drawn (`user`, `steps`, `answer`, `error`) and whether a turn is still running.

### chatComposer(host, o)

**The one box a question is written in (V2.45; V2.46: the Send button carries a trade-arrow, a rising line with its head, Stop stays the square; the chat page is full width with a centred column).**

A rounded soft box, a text area that grows with what is written (to 200 px), and one round button: blue trade-arrow to send, grey ■ to stop while an answer is coming. Enter sends the trimmed
text and clears the box; Shift+Enter is a new line; Enter does nothing while an answer is coming. An empty send is not a disabled button: the line under the box says "Write a question
first". `o.hint` (left) and `o.model` (right) are the quiet words under the box, for the data window and the model; `o.onsend(text)` and `o.onstop()` are the caller's.

→ `{ set(busy), focus(), words(hint, model), ta, send }`; `set(true)` turns the button into Stop; `words` changes the two quiet words once the caller knows them.
