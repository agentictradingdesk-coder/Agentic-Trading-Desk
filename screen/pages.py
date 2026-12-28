"""The screen's pages: Day, Live and Chat. Each prints stored values; the one thing a page works out is a number's age.

why: book chapter 48
Rules every page keeps (screen/README.md): every number is a cell of a table, shown in a span with class "num" and its
source in data-src ("<table file>|<key>|<column>"), so a person sees the source on hover and tools/trace_numbers.py can
check it; every status has a symbol and a word beside its colour; an empty value is a named word, never a blank.
"""
import html

import readers

STATUS = {"ON_TIME": ("st-ontime", "●"), "LATE": ("st-late", "▲"), "NOT_YET": ("st-notyet", "○"),
          "BREAK": ("st-break", "■"), "TRACED": ("st-ontime", "●"), "UNTRACED": ("st-late", "▲"), "WRONG": ("st-break", "■")}
LIVE_COLS = [("price", "Price", "price"), ("volume_usd", "Volume (usd)", "usd"), ("funding_bp", "Funding (bp)", "bp")]
LIVE_NAMES = {"price": "price", "volume_usd": "volume", "funding_bp": "funding"}


def fmt(value, unit):
    v = float(value)
    if unit in ("count", "s"):
        return str(int(round(v)))
    if unit == "usd":
        return f"{v:,.0f}"
    return f"{v:.2f}"


def num(table, key, column, value, unit):
    src = f"{table}|{key}|{column}"
    return (f'<span class="num" data-src="{html.escape(src)}" data-unit="{unit}" '
            f'title="source: {html.escape(table)}, {html.escape(key)}, {column}">{fmt(value, unit)}</span>')


def status(word):
    cls, sym = STATUS[word]
    return f'<span class="status {cls}">{sym} {word}</span>'


AGES_JS = """<script id="ages">
/* An open tab keeps what it shows true (book chapter 49): each age counts on from the page's own drawn time (the
   server's clock, data-now, plus the time since the page loaded; never the browser's own clock), a value past its limit
   turns LATE, and the page reloads every data-reload seconds. If the server is gone, the reload shows the browser's
   error page: no number at all, never an old number that looks new. */
(function () {
  var t0 = performance.now(), drawn = Date.parse(document.body.dataset.now);
  function tick() {
    var now = drawn + (performance.now() - t0);
    document.querySelectorAll(".age[data-known]").forEach(function (el) {
      var secs = Math.floor((now - Date.parse(el.dataset.known)) / 1000);
      el.textContent = secs;
      var st = el.parentNode.querySelector(".status");
      if (st && secs > Number(el.dataset.limit) && st.textContent.indexOf("ON_TIME") !== -1) {
        st.className = "status st-late";
        st.textContent = "\u25b2 LATE";
      }
    });
  }
  setInterval(tick, 1000);
  var r = Number(document.body.dataset.reload);
  if (r > 0) { setTimeout(function () { location.reload(); }, r * 1000); }
})();
</script>"""


def reload_s(ctx, tab):
    """how often an open tab reloads: the smallest limit of the live things it shows (the health line on every tab; the
    live readings on the Live tab)"""
    limits = [ctx["settings"]["helper_max_age_s"]]
    if tab == "live":
        limits += [f["max_age_s"] for f in ctx["settings"]["freshness"].values()]
    return int(min(limits))


def frame(ctx, tab, title, body):
    tabs = "".join(f'<a href="/{t}"{" aria-current=page" if t == tab else ""}>{t.capitalize()}</a> ' for t in ("day", "live", "chat"))
    now = ctx["now"].strftime("%Y-%m-%dT%H:%M:%SZ")
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><title>Lab screen: " + html.escape(title) + "</title>"
            "<link rel=\"stylesheet\" href=\"/static/style.css\"></head>\n"
            f"<body data-now=\"{now}\" data-reload=\"{reload_s(ctx, tab)}\">\n<nav id=\"tabs\">{tabs}</nav>\n{health_line(ctx)}\n<main id=\"main\">\n{body}\n</main>\n"
            f"<footer id=\"drawn\">Page drawn at {now}. Hover on a number to see the table, row and column it comes from.</footer>\n"
            f"{AGES_JS}\n</body></html>\n")


def health_line(ctx):
    h = readers.helper(ctx["state"])
    if ctx.get("no_helper"):
        return '<p id="health-line" class="health">Live helper: not started (a frozen copy of the data).</p>'
    alive, written = readers.pid_alive(h.get("pid")), h.get("written_at")
    if not written:
        return f'<p id="health-line" class="health">{status("NOT_YET")} Live helper: no snapshot yet.</p>'
    age = (ctx["now"] - readers.parse_time(written)).total_seconds()
    if age < 0:
        # a heartbeat written after the page's own time is not known at that time (a frozen clock with a running helper):
        # never used to say the helper is running (round 3 of the book's review)
        return (f'<p id="health-line" class="health">{status("NOT_YET")} Live helper: its last heartbeat ({html.escape(written)}) '
                'is later than this page\'s time, so it is not used.</p>')
    if not alive or age > ctx["settings"]["helper_max_age_s"]:
        # the time printed is the last heartbeat seen, not the moment the helper stopped (round 3 of the book's review)
        return (f'<p id="health-line" class="health">{status("BREAK")} Live helper: DOWN, no heartbeat since {html.escape(written)}. '
                'The live numbers are not being refreshed; each one below shows its age.</p>')
    newest = newest_reading(ctx)
    if newest:
        coin, column, secs, known = newest
        limit = max(f["max_age_s"] for f in ctx["settings"]["freshness"].values())
        if secs > limit:
            return (f'<p id="health-line" class="health">{status("LATE")} Live helper: running, but the feed has stopped: '
                    f'the newest reading ({coin} {LIVE_NAMES[column]}) is '
                    f'<span class="age" data-src="snapshot.csv|{coin}|{column}_known_at" data-kind="age" data-unit="s" '
                    f'data-known="{html.escape(known)}" data-limit="{limit}">{secs}</span>'
                    ' s old. Every live number below is old; each shows its age.</p>')
    return f'<p id="health-line" class="health">{status("ON_TIME")} Live helper: running.</p>'


def newest_reading(ctx):
    """(coin, column, age in s, known_at) of the newest value in the live snapshot: the feed's own watchdog (chapter 49)."""
    best = None
    for coin, row in readers.snapshot(ctx["state"]).items():
        for column, _, _ in LIVE_COLS:
            known = row.get(column + "_known_at")
            if known and readers.parse_time(known) <= ctx["now"] and (best is None or known > best[2]):
                best = (coin, column, known)
    if not best:
        return None
    return best[0], best[1], int((ctx["now"] - readers.parse_time(best[2])).total_seconds()), best[2]


def page_day(ctx):
    day = (ctx["query"].get("date") or [readers.last_day(ctx["data"]) or ""])[0]
    table, rows = readers.day_table(ctx["data"], day)
    if not rows:
        body = f'<h1 id="day-title">Day {html.escape(day)}</h1>\n<p id="day-table" class="empty">ABSENT: no row for this day in {html.escape(table)}.</p>'
        return frame(ctx, "day", f"Day {day}", body)
    cols = [("open", "Open", "price"), ("close", "Close", "price"), ("change_pct", "Change (%)", "pct"),
            ("range_pct", "Range (%)", "pct"), ("hours", "Hours recorded", "count")]
    head = "".join(f'<th scope="col">{name}</th>' for _, name, _ in cols)
    lines = []
    for coin in sorted(rows):
        r = rows[coin]
        cells = "".join(f"<td>{num(table, coin + ' ' + day, c, r[c], u) if r.get(c) not in (None, '') else 'ABSENT'}</td>"
                        for c, _, u in cols)
        lines.append(f'<tr><th scope="row">{coin}</th>{cells}</tr>')
    body = (f'<h1 id="day-title">Day {html.escape(day)}</h1>\n'
            f'<table id="day-table"><caption>Each coin on {html.escape(day)}, from {html.escape(table)}</caption>\n'
            f'<thead><tr><th scope="col">Coin</th>{head}</tr></thead>\n<tbody>\n' + "\n".join(lines) + "\n</tbody></table>")
    return frame(ctx, "day", f"Day {day}", body)


def age_text(ctx, row, column, limit):
    known = row.get(column + "_known_at")
    secs = int((ctx["now"] - readers.parse_time(known)).total_seconds())
    return (f'<span class="age" data-src="snapshot.csv|{row["coin"]}|{column}_known_at" data-kind="age" data-unit="s" '
            f'data-known="{html.escape(known)}" data-limit="{limit}">{secs}</span> s old'), secs


def live_cell(ctx, row, column, unit):
    if not row or not row.get(column):
        return status("NOT_YET")
    limit = ctx["settings"]["freshness"][column]["max_age_s"]
    if readers.parse_time(row.get(column + "_known_at")) > ctx["now"]:
        # a reading the lab knew only after this page's own time cannot be shown as on time: the clocks disagree
        return (f'{status("BREAK")} <span class="why">known at {html.escape(row.get(column + "_known_at"))}, '
                'after this page was drawn</span>')
    age, secs = age_text(ctx, row, column, limit)
    word = "BREAK" if row.get(column + "_mark") == "BREAK" else ("LATE" if secs > limit else "ON_TIME")
    return f"{num('snapshot.csv', row['coin'], column, row[column], unit)} {age} {status(word)}"


def page_live(ctx):
    snap = readers.snapshot(ctx["state"])
    coins = ctx["settings"]["coins"]
    head = "".join(f'<th scope="col">{name}</th>' for _, name, _ in LIVE_COLS)
    lines = []
    for coin in coins:
        row = snap.get(coin, {})
        cells = "".join(f"<td>{live_cell(ctx, row, c, u)}</td>" for c, _, u in LIVE_COLS)
        lines.append(f'<tr><th scope="row">{coin}</th>{cells}</tr>')
    today = ctx["now"].strftime("%Y-%m-%d")
    gname, grows = readers.gaps(ctx["data"], today)
    # a gap the lab wrote down after this page's own time is not listed: the page shows only what was known when it was
    # drawn (round 2 of the book's review: a page drawn at 14:29:46 listed a gap known at 14:39:47)
    grows = [g for g in grows if g.get("known_at") and readers.parse_time(g["known_at"]) <= ctx["now"]]
    if grows:
        items = "".join(f'<li>{html.escape(g["coin"])} {html.escape(g["reading"])}: from {html.escape(g["gap_from"])} to '
                        f'{html.escape(g["gap_to"])}, {num(gname, g["coin"] + " " + g["reading"] + " " + g["gap_from"], "seconds", g["seconds"], "s")} s, '
                        'never filled</li>' for g in grows)
        gaps = f'<section id="gaps"><h2>Gaps in today\'s record</h2><ul>{items}</ul></section>'
    else:
        gaps = '<section id="gaps"><h2>Gaps in today\'s record</h2><p>None recorded today.</p></section>'
    body = ('<h1 id="live-title">Live</h1>\n<table id="live-table"><caption>The newest value of each reading, its age, and '
            'whether it is on time</caption>\n'
            f'<thead><tr><th scope="col">Coin</th>{head}</tr></thead>\n<tbody>\n' + "\n".join(lines) + f"\n</tbody></table>\n{gaps}")
    return frame(ctx, "live", "Live", body)


def page_chat(ctx):
    thread = readers.chat_thread(ctx["lab"])
    if not thread:
        box = '<p>No question asked yet. The chat answers questions about the tables, read-only (tools/chat.py).</p>'
    else:
        items = []
        for r in thread[-20:]:
            ok = r.get("numbers", 0) == r.get("traced", 0)
            word = "TRACED" if ok else "UNTRACED"
            tally = ("every number in this answer is traced to its cell" if ok else
                     f'{r.get("traced", 0)} of {r.get("numbers", 0)} numbers traced; the others are marked')
            items.append(f'<article class="turn"><p class="q"><b>Question</b> ({html.escape(r.get("t", ""))}): {html.escape(r.get("question", ""))}</p>'
                         f'<p class="a">{r.get("marked_html") or html.escape(r.get("answer", ""))}</p>'
                         f'<p class="tally">{status(word)} {tally}</p></article>')
        box = "\n".join(items)
    body = f'<h1 id="chat-title">Chat</h1>\n<section id="chat-box">{box}</section>'
    return frame(ctx, "chat", "Chat", body)


PAGES = {"day": page_day, "live": page_live, "chat": page_chat}
