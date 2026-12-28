"""The screen's pages: Day, Live and Chat. Each prints stored values; the one thing a page works out is a number's age.

why: ~/volat_lab/ONE_PLACE/plans/PLAN_BOOK_PART5_WHAT_PEOPLE_SEE_PRO_PRACTICE_20261203.md (Part 5)
Rules every page keeps (screen/README.md): every number is a cell of a table, shown in a span with class "num" and its
source in data-src ("<table file>|<key>|<column>"), so a person sees the source on hover and tools/trace_numbers.py can
check it; every status has a symbol and a word beside its colour; an empty value is a named word, never a blank.
"""
import html

import readers

STATUS = {"ON_TIME": ("st-ontime", "●"), "LATE": ("st-late", "▲"), "NOT_YET": ("st-notyet", "○"),
          "BREAK": ("st-break", "■")}
LIVE_COLS = [("price", "Price", "price"), ("volume_usd", "Volume (usd)", "usd"), ("funding_bp", "Funding (bp)", "bp")]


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


def frame(ctx, tab, title, body):
    tabs = "".join(f'<a href="/{t}"{" aria-current=page" if t == tab else ""}>{t.capitalize()}</a> ' for t in ("day", "live", "chat"))
    now = ctx["now"].strftime("%Y-%m-%dT%H:%M:%SZ")
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><title>Lab screen: " + html.escape(title) + "</title>"
            "<link rel=\"stylesheet\" href=\"/static/style.css\"></head>\n"
            f"<body data-now=\"{now}\">\n<nav id=\"tabs\">{tabs}</nav>\n{health_line(ctx)}\n<main id=\"main\">\n{body}\n</main>\n"
            f"<footer id=\"drawn\">Page drawn at {now}. Hover on a number to see the table, row and column it comes from.</footer>\n"
            "</body></html>\n")


def health_line(ctx):
    h = readers.helper(ctx["state"])
    if ctx.get("no_helper"):
        return '<p id="health-line" class="health">Live helper: not started (a frozen copy of the data).</p>'
    alive, written = readers.pid_alive(h.get("pid")), h.get("written_at")
    if not written:
        return f'<p id="health-line" class="health">{status("NOT_YET")} Live helper: no snapshot yet.</p>'
    age = (ctx["now"] - readers.parse_time(written)).total_seconds()
    if not alive or age > ctx["settings"]["helper_max_age_s"]:
        return (f'<p id="health-line" class="health">{status("BREAK")} Live helper: DOWN since {html.escape(written)}. '
                'The live numbers are not being refreshed; each one below shows its age.</p>')
    return f'<p id="health-line" class="health">{status("ON_TIME")} Live helper: running.</p>'


def page_day(ctx):
    day = (ctx["query"].get("date") or [readers.last_day(ctx["data"]) or ""])[0]
    table, rows = readers.day_table(ctx["data"], day)
    if not rows:
        body = f'<h1 id="day-title">Day {html.escape(day)}</h1>\n<p id="day-table" class="empty">ABSENT: no row for this day in {html.escape(table)}.</p>'
        return frame(ctx, "day", f"Day {day}", body)
    cols = [("open", "Open", "price"), ("close", "Close", "price"), ("change_pct", "Change (%)", "pct"),
            ("hours", "Hours recorded", "count")]
    head = "".join(f'<th scope="col">{name}</th>' for _, name, _ in cols)
    lines = []
    for coin in sorted(rows):
        r = rows[coin]
        cells = "".join(f"<td>{num(table, coin + ' ' + day, c, r[c], u)}</td>" for c, _, u in cols)
        lines.append(f'<tr><th scope="row">{coin}</th>{cells}</tr>')
    body = (f'<h1 id="day-title">Day {html.escape(day)}</h1>\n'
            f'<table id="day-table"><caption>Each coin on {html.escape(day)}, from {html.escape(table)}</caption>\n'
            f'<thead><tr><th scope="col">Coin</th>{head}</tr></thead>\n<tbody>\n' + "\n".join(lines) + "\n</tbody></table>")
    return frame(ctx, "day", f"Day {day}", body)


def age_text(ctx, row, column):
    known = row.get(column + "_known_at")
    secs = int((ctx["now"] - readers.parse_time(known)).total_seconds())
    return (f'<span class="age" data-src="snapshot.csv|{row["coin"]}|{column}_known_at" data-kind="age" data-unit="s">'
            f'{secs}</span> s old'), secs


def live_cell(ctx, row, column, unit):
    if not row or not row.get(column):
        return status("NOT_YET")
    age, secs = age_text(ctx, row, column)
    limit = ctx["settings"]["freshness"][column]["max_age_s"]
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
    body = ('<h1 id="chat-title">Chat</h1>\n<section id="chat-box"><p>The chat is not open yet. It will answer questions '
            'about the tables, read-only.</p></section>')
    return frame(ctx, "chat", "Chat", body)


PAGES = {"day": page_day, "live": page_live, "chat": page_chat}
