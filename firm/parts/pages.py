"""Two pages to look at, made from the record and from nothing else.

desk.html    where every idea stands, what it made, what waits for a person. For everybody at the desk
proof.html   every decision, who took it and on what evidence, and what was refused. For investors, auditors, and yourself in a year
"""
import html
import os

SAND = """
:root{--soft:#f8f5ed;--band:#f1ead9;--line:#e6e1d4;--edge:#d6cfbd;--dot:#1d56e0;--ink:#111214;--mut:#5b5e64;--bad:#c5302b}
*{box-sizing:border-box}body{margin:0;background:var(--soft);color:var(--ink);font:16px/1.55 Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif;-webkit-text-size-adjust:100%}
main{max-width:1080px;margin:0 auto;padding:36px 20px 80px}h1{font-size:clamp(28px,5vw,44px);line-height:1.1;letter-spacing:-.02em;margin:0 0 8px}h2{font-size:22px;letter-spacing:-.01em;margin:48px 0 14px}
h3{font-size:17px;margin:0 0 4px}p{margin:0 0 10px;max-width:68ch}.mut{color:var(--mut)}.bad{color:var(--bad)}.num{font-variant-numeric:tabular-nums}
.big{display:flex;gap:14px 40px;flex-wrap:wrap;margin:22px 0 0}.big b{display:block;font-size:26px;letter-spacing:-.01em}.big span{color:var(--mut);font-size:14px}
.road{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(200px,1fr);gap:0;overflow-x:auto;background:var(--band);border-radius:14px;padding:22px 6px 18px}
.stage{padding:0 16px;border-left:1px solid var(--edge)}.stage:first-child{border:0}.stage>p{font-size:14px;color:var(--mut);margin:0 0 12px;min-height:63px}
.idea{display:flex;gap:9px;align-items:baseline;padding:6px 0;font-size:15px;line-height:1.3}.idea small{display:block;color:var(--mut);font-size:13px}
.dot{flex:none;width:11px;height:11px;border-radius:50%;background:var(--edge)}.dot.p{background:none;border:2px solid var(--dot)}.dot.m{background:var(--dot)}.dot.k{background:var(--ink)}
table{border-collapse:collapse;width:100%;font-size:15px}th{font-weight:600;text-align:left;color:var(--mut);font-size:13px}td,th{padding:8px 12px 8px 0;border-bottom:1px solid var(--line);vertical-align:top}td.r,th.r{text-align:right}
.box{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:0 0 12px}.box p:last-child{margin:0}pre{white-space:pre-wrap;font:14px/1.5 inherit;margin:0;font-family:inherit}
details{border-bottom:1px solid var(--line)}summary{cursor:pointer;padding:13px 0;list-style:none;display:flex;gap:12px;align-items:baseline;justify-content:space-between}summary::-webkit-details-marker{display:none}
summary .mut{font-size:14px;text-align:right}summary b{font-size:17px}details[open]{padding-bottom:18px}.step{display:grid;grid-template-columns:104px 16px 1fr;gap:0 10px;font-size:15px}.step time{color:var(--mut);font-size:14px;padding-top:1px}
.step i{position:relative}.step i:before{content:"";position:absolute;left:3px;top:7px;width:10px;height:10px;border-radius:50%;background:var(--dot);z-index:1}.step i.n:before{background:var(--bad)}.step i.q:before{background:var(--edge)}
.step i:after{content:"";position:absolute;left:7px;top:12px;bottom:-9px;border-left:2px dotted var(--edge)}.step:last-of-type i:after{display:none}.step div{padding-bottom:14px}.step ul{margin:4px 0 0;padding-left:18px;color:var(--mut);font-size:14px}
.line{position:relative}.line svg{display:block;width:100%;height:100%;overflow:visible}.line i{position:absolute;width:11px;height:11px;margin:-6px 0 0 -6px;border-radius:50%;background:var(--dot);border:2px solid var(--soft)}
.ends{display:flex;justify-content:space-between;color:var(--mut);font-size:13px;margin:4px 0 8px}footer{margin-top:56px;color:var(--mut);font-size:14px}code{font:13px ui-monospace,Menlo,monospace;overflow-wrap:anywhere}
@media(max-width:640px){main{padding:26px 16px 60px}.who tr,.who td{display:block;border:0;padding:0}.who tr{padding:10px 0;border-bottom:1px solid var(--line)}.who tr:first-child{display:none}.who td:first-child{font-weight:600}.step{grid-template-columns:16px 1fr}.step time{grid-column:2;grid-row:1}.step i{grid-row:1/3}.step div{grid-column:2}td:first-child{overflow-wrap:anywhere}summary{display:block}summary .mut{text-align:left;display:block}}
"""


def e(text):
    return html.escape(str(text))


def page(title, body):
    return f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><style>{SAND}</style><main>{body}</main></html>\n'


def money(x, sign=True):
    return f"{x:+,.0f}" if sign else f"{x:,.0f}"


def day(e_):
    return e_["time"][:10]


# ---------------------------------------------------------------- a line of the numbers over time
def chart(points, marks=(), height=170, label=""):
    """points = [(day, value)], marks = [(day, words)]. One line, a dot where something was decided"""
    if len(points) < 2:
        return ""
    low, high = min(v for _, v in points), max(v for _, v in points)
    room = (high - low) or abs(high) or 1
    low, high = low - 0.08 * room, high + 0.14 * room
    x = {d: 100 * k / (len(points) - 1) for k, (d, _) in enumerate(points)}
    y = lambda v: 100 * (1 - (v - low) / (high - low))                              # noqa: E731
    line = " ".join(f"{x[d]:.2f},{y(v):.2f}" for d, v in points)
    value, first = dict(points), y(points[0][1])
    dots = "".join(f'<i style="left:{x[d]:.2f}%;top:{y(value[d]):.2f}%" title="{e(d)}: {e(t)}"></i>' for d, t in marks if d in x)
    return (f'<div class=line style="height:{height}px"><svg viewBox="0 0 100 100" preserveAspectRatio="none" role="img" aria-label="{e(label)}"><line x1="0" x2="100" y1="{first:.2f}" y2="{first:.2f}" stroke="var(--edge)" stroke-dasharray="2 5" vector-effect="non-scaling-stroke"/>'
            f'<polyline points="{line}" fill="none" stroke="var(--ink)" stroke-width="2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>{dots}</div><div class="ends num"><span>{e(points[0][0])}</span><span>{e(points[-1][0])}</span></div>')


# ---------------------------------------------------------------- the page of the desk
def show(desk):
    p, out = desk.page, []
    if not p:
        raise desk.no("The desk is not open yet: its page is not signed.")
    last = desk.days[-1] if desk.days else None
    out.append(f"<h1>{e(p.firm)}</h1><p class=mut>{'After the close of ' + e(last['day']) if last else 'No day has been counted yet'}</p>")
    if desk.stopped:
        out.append(f'<div class=box><h3 class=bad>The desk is stopped</h3><p>By {e(desk.stopped["who"])} on {e(day(desk.stopped))}: {e(desk.stopped["why"])}. No order goes out and no idea goes up until a person signs.</p></div>')
    now, begun = desk.money(), p.money
    today = 100 * (now / (desk.days[-2]["money"] if len(desk.days) > 1 else begun) - 1)
    waits = desk.open_questions()
    live = [i for i in desk.ideas.values() if desk.stage(i).trades]
    out.append(f'<div class="big num"><div><b>{money(now, False)}</b><span>the money of the desk</span></div><div><b>{100 * (now / begun - 1):+.2f}%</b><span>since the first day</span></div><div><b>{today:+.2f}%</b><span>today</span></div>'
               f"<div><b>{len(live)}</b><span>of {len(desk.ideas)} ideas trade</span></div><div><b>{len(waits)}</b><span>questions wait for a person</span></div></div>")
    out.append("<h2>Where every idea stands</h2><div class=road>")
    for k, s in enumerate(p.stages):
        here = [i for i in desk.ideas.values() if i.stage == k]
        dot = {"on paper": "p", "with money": "m"}.get(s.trades, "")
        rows = ""
        for i in sorted(here, key=lambda i: -i.n)[:8 if not s.trades else 40]:
            kind = "money" if s.trades == "with money" else "paper"
            say = f"{money(desk.made(i.name, kind))} {'with money' if kind == 'money' else 'on paper'}, for {len(desk.days) - i.day} days" if s.trades else e(state_of(desk, i))
            rows += f'<div class=idea><span class="dot {dot}"></span><span>{e(i.name)}<small class=num>{say}</small></span></div>'
        more = len(here) - 8 if not s.trades else 0
        out.append(f"<div class=stage><h3>{e(s.name)}</h3><p>{e(s.means)}{f' At most {s.money:g}% of the money.' if s.money else ''}</p>{rows or '<div class=idea><small>no idea here</small></div>'}"
                   + (f"<div class=idea><small>and {more} more</small></div>" if more > 0 else "") + "</div>")
    out.append("</div>")
    if waits:
        out.append("<h2>What waits for a person</h2>" + "".join(f"<div class=box><pre>{e(q['text'])}</pre><p class=mut>Question {q['n']}. {e('It needs ' + desk.still_needs(q)) if q['kind'] != 'stuck' else 'Somebody has to look at it'}.</p></div>" for q in waits[:12])
                   + (f"<p class=mut>and {len(waits) - 12} more</p>" if len(waits) > 12 else ""))
    if desk.days and desk.look_out():
        out.append("<h2>What somebody should look at</h2>" + "".join(f"<div class=box><p>{e(w[:1].upper() + w[1:])}.</p></div>" for w in desk.look_out()))
    if len(desk.days) > 1:
        marks = [(day(x), in_words(desk, x)) for x in desk.record.lines if x["what"] == "stop" and x["n"] not in drills(desk) or x["what"] == "moves" and p.stage(x["to"]) and p.stage(x["to"]).money]
        out.append("<h2>The money</h2>" + chart([(d["day"], d["money"]) for d in desk.days], marks, label="the money of the desk, day by day") + "<p class=mut>A dot is a day on which an idea got money, or the desk stopped.</p>")
    held = desk.exposure("money") if desk.days else {}
    if held:
        rows = "".join(f"<tr><td>{e(n)}<td class='r num'>{100 * v / now:+.2f}%<td class=mut>{e(', '.join(sorted({i for (i, x, k), u in desk.units.items() if x == n and k == 'money' and u})))}" for n, v in sorted(held.items(), key=lambda x: -abs(x[1])))
        out.append(f"<h2>What it holds</h2><table><tr><th>name<th class=r>of the money<th>for</tr>{rows}</table><p class=mut>All together {sum(abs(v) for v in held.values()) * 100 / now:.1f}%. The limit is {p.limits.all_together:g}%, and {p.limits.one_name:g}% for one name.</p>")
    told = [x for x in desk.record.lines if x["what"] in TELL and x["n"] not in drills(desk) and not (x["what"] == "proof" and not x["idea"])][-14:]            # that the prices were checked is no news
    out.append("<h2>What happened lately</h2>" + "".join(step(desk, x) for x in reversed(told)))
    out.append(f"<footer>Made from the record: {len(desk.record.lines):,} lines. The last one is <code>{desk.record.last[:16]}</code></footer>")
    return save(desk, "desk.html", page(p.firm, "".join(out)))


def state_of(desk, i):
    if any(k for _, k in i.all_stages):
        return "came back from " + desk.page.stages[max(k for _, k in i.all_stages)].name
    no = next((p for p in reversed(i.proofs) if p["verdict"] == "no"), None)
    return f"{no['ability']} says no" if no else "written down"


# ---------------------------------------------------------------- lines of the record in words
TELL = ("page", "idea", "proof", "moves", "stop", "start", "drill", "alarm", "key", "ended")


def drills(desk):
    """a drill leaves three lines: the stop, what was tried, and the yes to go on. One of them is enough to tell"""
    out, on = set(), False
    for x in desk.record.lines:
        if x["what"] == "stop":
            on = x["why"].startswith("a drill")
        if on and x["what"] in ("stop", "start"):
            out.add(x["n"])
        on = on and x["what"] != "start"
    return out


def in_words(desk, x):
    w, stages = x["what"], [s.name for s in desk.page.stages]
    if w == "moves":
        up = "question" in x
        return f"{x['idea']} goes {'up' if up else 'down'} to {x['to']}" + (f". Signed by {' and '.join(desk.asks[x['question']]['yes'])}" if up else f": {x.get('why') or 'no reason given'}")
    if w == "proof":
        by = " and ".join(x["by"]) or "a program"
        return f"{x['ability']}, done by {by}" + (f", for {x['idea']}" if x["idea"] else "") + (f": {x['verdict']}" if x["verdict"] else "")
    if w == "page":
        first = x["n"] == next(y["n"] for y in desk.record.lines if y["what"] == "page")
        return f"{'The desk opens' if first else 'The page of the desk changes'}. Signed by {' and '.join(desk.asks[x['question']]['yes'])}"
    if w == "start":
        return f"The desk goes on. Signed by {' and '.join(desk.asks[x['question']]['yes'])}"
    return {"idea": lambda: f"{x['who']} writes an idea down: {x['idea']}", "stop": lambda: f"{x['who']} stops the desk: {x['why']}", "drill": lambda: f"{x['who']} tries the stop button, and it works: {x['tried']}",
            "alarm": lambda: f"Something is wrong: {x['why']}", "key": lambda: f"{x['person']} has a key", "ended": lambda: f"{x['work']} was stopped: {x['why']}", "refused": lambda: f"{x['who']} was refused: {x['why']}",
            "note": lambda: f"{x['who']} notes: {x.get('text', '')}"}.get(w, lambda: w)() if stages else w


def step(desk, x, more=()):
    bad = x["what"] in ("stop", "alarm", "ended", "refused") or x["what"] == "moves" and "question" not in x or x["what"] == "proof" and x["verdict"] == "no"
    quiet = x["what"] in ("key", "drill", "note", "start")
    words = in_words(desk, x)
    return f"<div class=step><time>{day(x)}</time><i class={'n' if bad else 'q' if quiet else 'y'}></i><div>{e(words[:1].upper() + words[1:])}{'<ul>' + ''.join(f'<li>{e(m)}' for m in more) + '</ul>' if more else ''}</div></div>"


# ---------------------------------------------------------------- the page of evidence
def proof(desk, name=""):
    p, lines, out = desk.page, desk.record.lines, []
    if not p:
        raise desk.no("The desk is not open yet: its page is not signed.")
    ideas = [desk.idea(name)] if name else sorted(desk.ideas.values(), key=lambda i: (-max(k for _, k in i.all_stages), i.n))
    count = lambda what: sum(x["what"] == what for x in lines)                          # noqa: E731
    real = [o for o in desk.orders.values() if not o["paper"]]
    out.append(f"<h1>{e(name or p.firm)}</h1><p>{'Everything that was decided about this idea' if name else 'Everything this desk decided'}, who decided it, and what they knew when they did. "
               "It is made from the record, where every line carries the fingerprint of the line before it and every yes the signature of a person.</p>")
    if not name:
        out.append(f'<div class="big num"><div><b>{len(lines):,}</b><span>lines in the record</span></div><div><b>{count("yes"):,}</b><span>signatures of people</span></div><div><b>{len(desk.ideas)}</b><span>ideas written down</span></div>'
                   f"<div><b>{sum(max(k for _, k in i.all_stages) >= first_money(p) for i in desk.ideas.values())}</b><span>got money</span></div><div><b>{len(real):,}</b><span>orders with money</span></div><div><b>{count('refused'):,}</b><span>{'time' if count('refused') == 1 else 'times'} the desk said no</span></div></div>")
        if len(desk.days) > 1:
            out.append("<h2>The money</h2>" + chart([(d["day"], d["money"]) for d in desk.days], label="the money of the desk, day by day"))
        out.append("<h2>Who may do what</h2><table class=who><tr><th>who<th>what they do<th>what they may</tr>" + "".join(f"<tr><td>{e(x.name)}<td>{e(x.job)}<td class=mut>signs {e(', '.join(dict(start='going on after a stop', page='the page of rules').get(s, s) for s in x.signs))}" for x in p.people)
                   + "".join(f"<tr><td>{e(x.name)} <small class=mut>agent</small><td>{e(x.does)}<td class=mut>{e(' and '.join({'ideas': 'has ideas', 'orders': 'writes orders', 'web': 'looks things up on the internet'}[m] for m in x.may) or 'looks and says what it finds')}. {e(x.boss)} answers for it{e('. Model: ' + x.model) if x.model else ''}" for x in p.agents) + "</table>")
    out.append("" if name else "<h2>Every idea, and what became of it</h2><p class=mut>Also the ones that came to nothing. Whoever only shows the good ones shows luck.</p>")
    for i in ideas:
        out.append(f"<details{' open' if name else ''}><summary><b>{e(i.name)}</b><span class=mut>{e(where(desk, i))}</span></summary>" + story(desk, i) + "</details>")
    if not name:
        stops = [x for x in lines if x["what"] in ("page", "stop", "start", "drill", "alarm", "key") and x["n"] not in drills(desk)]
        out.append("<h2>The desk itself</h2>" + "".join(step(desk, x) for x in stops[-60:]))
        no = [x for x in lines if x["what"] == "refused"]
        if no:
            out.append(f"<h2>What the desk said no to</h2><p class=mut>The last {min(len(no), 30)} of {len(no)}.</p>" + "".join(step(desk, x) for x in no[-30:]))
    out.append(f"<h2>Do not believe this page</h2><p>It is only a picture of the record. Ask for the folder and run it yourself: <code>python3 desk.py check</code>. It reads every line again, looks at every signature, and says whether anything was changed.</p>"
               f"<p>Line {len(lines):,} has the fingerprint <code>{desk.record.last[:16]}</code>. If somebody gave you that number at the time, nobody can have written the record anew since then.</p>"
               f"<footer>After the close of {e(desk.days[-1]['day']) if desk.days else 'no day yet'}</footer>")
    return save(desk, f"proof-{name}.html" if name else "proof.html", page(f"{name or p.firm}: the evidence", "".join(out)))


def first_money(p):
    return next((k for k, s in enumerate(p.stages) if s.money), len(p.stages))


def where(desk, i):
    top, s = max(k for _, k in i.all_stages), desk.stage(i)
    made = f", {money(desk.made(i.name, 'money'))} with money" if top >= first_money(desk.page) else ""
    return (f"on {s.name} since {i.all_stages[-1][0]}" if s.trades else f"given up, it had been on {desk.page.stages[top].name}" if top else state_of(desk, i)) + made


def story(desk, i):
    out = [f"<p>{e(i.words)}</p>"]
    for x in desk.record.lines:
        if x.get("idea") == i.name and x["what"] in ("idea", "proof", "moves", "ended"):
            out.append(step(desk, x, x.get("words", ())[:8] if x["what"] == "proof" else ()))
    for kind, words in (("paper", "on paper"), ("money", "with money")):
        n = sum(o["idea"] == i.name and o["paper"] == (kind == "paper") and o["filled"] > 0 for o in desk.orders.values())
        if n:
            out.append(f"<p class='mut num'>{n:,} orders {words}, made {money(desk.made(i.name, kind))}</p>")
    points = [(d["day"], d["made"].get(i.name, {}).get("paper", 0) + d["made"].get(i.name, {}).get("money", 0)) for d in desk.days]
    first = next((k for k, (_, v) in enumerate(points) if v), None)
    return "".join(out) + (chart(points[max(first - 1, 0):], height=120, label=f"what {i.name} made, day by day") if first is not None else "")


def save(desk, name, text):
    path = os.path.join(desk.folder, name)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return path
