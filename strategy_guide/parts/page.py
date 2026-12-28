"""MAP.html: the map as a page a person likes to open. One file, no internet, works on a phone."""
import html
import json
import math

from .folder import Folder
from .trades import share_of

CSS = """:root{--bg:#fff;--ink:#111214;--mut:#5d626b;--line:#e4e5e7;--soft:#f4f4f2;--acc:#1d56e0;--wash:rgba(29,86,224,.12);--grey:#a9adb4;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#17181a;--ink:#f0f0ee;--mut:#a2a6ad;--line:#2e3033;--soft:#212326;--acc:#6f9bff;--wash:rgba(111,155,255,.18);--grey:#6d727a;color-scheme:dark}}
:root[data-theme=dark]{--bg:#17181a;--ink:#f0f0ee;--mut:#a2a6ad;--line:#2e3033;--soft:#212326;--acc:#6f9bff;--wash:rgba(111,155,255,.18);--grey:#6d727a;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
main{max-width:1080px;margin:0 auto;padding:56px 24px 72px}h1{margin:0;max-width:820px;font-size:34px;line-height:1.2;font-weight:600;letter-spacing:-.02em;text-wrap:balance}h2{margin:64px 0 0;font-size:22px;font-weight:600}
p{margin:0}.lead{max-width:720px;margin-top:14px;font-size:18px;color:var(--mut)}.next{margin-top:28px;padding-left:16px;border-left:3px solid var(--acc);max-width:760px}.next b{font-weight:600}
code{font:14px/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;overflow-wrap:anywhere}
.figs{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,440px),1fr));gap:56px 64px;margin-top:56px}.figs h3{margin:0;font-size:18px;font-weight:600}.figs p{margin-top:4px;color:var(--mut)}
.plot{position:relative;height:240px;margin:24px 52px 34px 0;border-bottom:1px solid var(--line);touch-action:pan-y}.plot svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.plot i{position:absolute;font-style:normal;font-size:13px;color:var(--mut);white-space:nowrap;font-variant-numeric:tabular-nums}.plot i.y{right:-8px;transform:translate(100%,-50%)}.plot i.x{bottom:-26px;transform:translateX(-50%)}
.plot i.who{color:var(--ink);transform:translate(-100%,-100%)}.plot i.who::before{content:"";display:inline-block;width:14px;height:2px;margin-right:6px;vertical-align:middle;background:var(--c)}
.key{display:flex;gap:24px;margin-top:10px;font-size:14px;color:var(--ink)}.key b{font-weight:400}.key b::before{content:"";display:inline-block;width:16px;height:2px;margin-right:8px;vertical-align:middle;background:var(--c)}
.row{position:absolute;left:0;right:0;height:1px}.row u{position:absolute;height:2px;top:-1px;background:var(--grey)}.row s{position:absolute;width:12px;height:12px;margin:-6px;border-radius:50%;background:var(--c);box-shadow:0 0 0 2px var(--bg)}.plot i.name{left:0;transform:translateY(-34px);padding-right:8px;background:var(--bg);color:var(--ink);font-size:14px}
.parts{display:grid;gap:2px;margin:44px 0 0;height:20px}.parts span{background:var(--acc)}.parts span+span{background:var(--line)}.ends{display:grid;gap:2px;margin-top:10px;font-size:14px;color:var(--mut)}
.plot .cur{position:absolute;top:0;bottom:0;width:1px;background:var(--mut);display:none}.plot .tip{position:absolute;top:0;z-index:2;display:none;padding:8px 12px;border-radius:8px;background:var(--ink);color:var(--bg);font-size:14px;line-height:1.45;white-space:pre;pointer-events:none}
details{margin-top:4px;font-size:14px;color:var(--mut)}summary{cursor:pointer;min-height:32px;display:inline-flex;align-items:center;color:var(--acc)}details table{margin-top:8px}
table{border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{padding:8px 20px 8px 0;text-align:right;font-weight:400;border-bottom:1px solid var(--line)}td:first-child,th:first-child{text-align:left}th{color:var(--mut)}
ol{margin:24px 0 0;padding:0;list-style:none}ol li{display:grid;grid-template-columns:36px minmax(0,1.1fr) minmax(0,1.4fr) 120px;gap:4px 28px;padding:20px 0;border-top:1px solid var(--line)}ol li:first-child{border-top:2px solid var(--ink)}
ol b{font-weight:500}ol .n{color:var(--mut)}ol .said{margin-top:4px;color:var(--mut)}ol .st{color:var(--mut);white-space:nowrap}ol .st.on{color:var(--ink)}ol .st span{display:inline-block;width:20px;color:var(--acc)}
.tries{overflow-x:auto;margin-top:20px}.tries td:nth-child(2),.tries th:nth-child(2){text-align:left;min-width:320px}.foot{margin-top:56px;max-width:720px;font-size:14px;color:var(--mut)}
@media (max-width:760px){main{padding:32px 18px 56px}h1{font-size:27px}ol li{grid-template-columns:28px minmax(0,1fr);gap:4px 10px}ol li>*:nth-child(n+3){grid-column:2}}"""

JS = """document.querySelectorAll('.plot[data-p]').forEach(function(b){var p=JSON.parse(b.dataset.p),c=b.querySelector('.cur'),t=b.querySelector('.tip');
function on(e){var r=b.getBoundingClientRect(),x=100*(e.clientX-r.left)/r.width,k=0;p.forEach(function(q,i){if(Math.abs(q[0]-x)<Math.abs(p[k][0]-x))k=i});
c.style.display=t.style.display='block';c.style.left=p[k][0]+'%';t.textContent=p[k][1];t.style.left=p[k][0]>55?'auto':'calc('+p[k][0]+'% + 12px)';t.style.right=p[k][0]>55?'calc('+(100-p[k][0])+'% + 12px)':'auto'}
b.addEventListener('pointermove',on);b.addEventListener('pointerdown',on);b.addEventListener('pointerleave',function(){c.style.display=t.style.display='none'})});"""


def e(x):
    return html.escape(str(x))


def pc(x):
    return f"{x:+.2f}"


def ticks(low, high, about=4):
    """Round numbers between low and high."""
    size = max((high - low) / about, 1e-9)
    power = 10 ** math.floor(math.log10(size))
    step = next(m * power for m in (1, 2, 5, 10) if m * power >= size * 0.8)
    return [round(i * step, 10) + 0.0 for i in range(math.ceil(low / step), math.floor(high / step) + 1)]


def frame(title, text, inside, labels, points, head, rows):
    return (f"<figure style='margin:0'><h3>{title}</h3><p>{text}</p><div class='plot' data-p='{e(json.dumps(points, ensure_ascii=False))}'>"
            f"<svg viewBox='0 0 100 100' preserveAspectRatio='none' aria-hidden='true'>{inside}</svg>{labels}<div class='cur'></div><div class='tip'></div></div>"
            f"<details><summary>The numbers</summary><table><tr>{''.join(f'<th>{e(h)}</th>' for h in head)}</tr>"
            + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in rows) + "</table></details></figure>")


def line(xy, colour, extra=""):
    d = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in xy)
    return f"<path d='{d}' fill='none' stroke='{colour}' stroke-width='2' stroke-linejoin='round' stroke-linecap='round' vector-effect='non-scaling-stroke' {extra}/>"


def grid(marks, y):
    return "".join(f"<path d='M0 {y(v):.2f}H100' stroke='var(--line)' stroke-width='1' vector-effect='non-scaling-stroke'/>" for v in marks)


def after_figure(f, step):
    r = (f.fresh("after") or {}).get("result")
    if not r:
        return ""
    n, off = [0] + r["shown"], {0: 0.0}
    real, usual = {0: 0.0}, {0: 0.0}
    for k in r["shown"]:
        real[k], usual[k], off[k] = r["average"][str(k)], r["ordinary"][str(k)], r["off"][str(k)] or 0.0
    n = [k for k in n if real[k] is not None and usual[k] is not None]
    low, high = min(min(real[k] - off[k], usual[k]) for k in n), max(max(real[k] + off[k], usual[k]) for k in n)
    room = (high - low) * 0.12 or 1
    low, high = low - room, high + room
    x, y = (lambda k: 100 * k / n[-1]), (lambda v: 100 * (high - v) / (high - low))
    marks = ticks(low, high)
    band = "M" + "L".join(f"{x(k):.2f} {y(real[k] + off[k]):.2f}" for k in n) + "L" + "L".join(f"{x(k):.2f} {y(real[k] - off[k]):.2f}" for k in reversed(n)) + "Z"
    inside = grid(marks, y) + f"<path d='{band}' fill='var(--wash)'/>" + line([(x(k), y(usual[k])) for k in n], "var(--grey)") + line([(x(k), y(real[k])) for k in n], "var(--acc)")
    labels = "".join(f"<i class='y' style='top:{y(v):.2f}%'>{f'{v:+g}' if v else 0}</i>" for v in marks)
    labels += "".join(f"<i class='x' style='left:{x(k):.2f}%{';transform:none' if k == 0 else ''}'>{k}</i>" for k in n if k in (0, r["hold"], n[-1]))
    points = [[round(x(k), 2), f"after {k} {step}s\nafter the event {pc(real[k])}\nordinary {pc(usual[k])}\ncould be off by {off[k]:.2f}"] for k in n[1:]]
    return frame("What follows the event", f"Average in percent, before costs, over the {e(step)}s that follow. The pale band is how far it could be off by luck.<span class='key'><b style='--c:var(--acc)'>after the event</b><b style='--c:var(--grey)'>ordinary {e(step)}s</b></span>", inside, labels, points,
                 [step + "s", "after the event", "ordinary", "could be off by"], [[k, pc(real[k]), pc(usual[k]), f"{off[k]:.2f}"] for k in n[1:]])


def luck_figure(f):
    r = (f.fresh("luck") or {}).get("result")
    if not r or len(r["moved"]) < 50:
        return ""
    v, real, bins = r["moved"], r["better"], 36
    low, high = min(min(v), real), max(max(v), real)
    low, high = low - 0.04 * (high - low), high + 0.04 * (high - low)
    wide, count = (high - low) / bins, [0] * bins
    for a in v:
        count[min(bins - 1, int((a - low) / wide))] += 1
    top, right = max(count) * 1.12, 100 * (real - low) / (high - low) < 30
    x = lambda a: 100 * (a - low) / (high - low)  # noqa: E731
    inside = "".join(f"<rect x='{100 * i / bins + 0.25:.2f}' width='{100 / bins - 0.5:.2f}' y='{100 - 100 * c / top:.2f}' height='{100 * c / top:.2f}' fill='var(--grey)'/>" for i, c in enumerate(count) if c)
    inside += line([(x(real), 8), (x(real), 100)], "var(--acc)")
    labels = "".join(f"<i class='x' style='left:{x(t):.2f}%;transform:translateX(-50%)'>{f'{t:+g}' if t else 'ordinary'}</i>" for t in ticks(low, high))
    labels += f"<i class='who' style='--c:var(--acc);left:{x(real):.2f}%;top:{12 if right else 6}%;{'transform:translate(8px,-100%)' if right else ''}'>your rule {real:+.1f}</i>"
    points = [[round(100 * (i + 0.5) / bins, 2), f"{low + i * wide:+.1f} to {low + (i + 1) * wide:+.1f}\n{c} of {len(v)} other times"] for i, c in enumerate(count)]
    better = sum(a >= real for a in v)
    return frame("Could it be luck?", f"The same trades moved to {len(v)} other times, and how much better than ordinary each average is, counted in its own error. {better or 'None'} of them did as well as your rule.",
                 inside, labels, points, ["", "times its own error"], [["your rule", f"{real:+.1f}"], ["best of the other times", f"{max(v):+.1f}"], ["1 in 20 is above", f"{share_of(v, 0.95):+.1f}"],
                                                                       ["middle", f"{share_of(v, 0.5):+.1f}"], ["worst", f"{min(v):+.1f}"]])


def money_figure(f):
    r = (f.fresh("size") or {}).get("result")
    if not r or len(r["line"]) < 10:
        return ""
    v = r["line"]
    low, high = min(0, min(v)), max(0, max(v))
    room = (high - low) * 0.08 or 1
    low, high = low - room, high + room
    x, y, marks = (lambda i: 100 * i / (len(v) - 1)), (lambda a: 100 * (high - a) / (high - low)), ticks(low, high)
    inside = grid(marks, y) + line([(x(i), y(a)) for i, a in enumerate(v)], "var(--acc)")
    labels = "".join(f"<i class='y' style='top:{y(t):.2f}%'>{f'{t:+g}' if t else 0}</i>" for t in marks)
    d = f.evidence("data")["result"]
    labels += f"<i class='x' style='left:0;transform:none'>{e(d['first'][:7])}</i><i class='x' style='left:100%;transform:translateX(-100%)'>{e(d['open_last'][:7])}</i>"
    points = [[round(x(i), 2), f"{pc(a)} percent of your money"] for i, a in enumerate(v)]
    return frame("What it did to your money", "Percent of your money, with the size you chose, in the open part. It was picked because it looked good here, so count on half.", inside, labels, points,
                 ["", "percent of your money"], [["in a year", pc(r["a_year"])], ["1 year in 20 falls deeper than", f"{r['fall']:.2f}"], ["the same if half comes back", f"{r['fall_half']:.2f}"]])


def closed_figure(f):
    """Before the final test: how much is locked away. After it: the open part beside the closed one."""
    d, end, luck = (f.evidence("data") or {}).get("result"), f.evidence("final"), f.evidence("luck")
    if not d:
        return ""
    if not end or end["result"].get("average") is None or not luck:
        cut = f"grid-template-columns:{d['open_steps']}fr {d['closed_steps']}fr"
        return (f"<figure style='margin:0'><h3>The part nobody looks at</h3><p>The last {d['closed_steps']} {e(d['step'])}s are locked away. They are opened once, when every other question has an answer.</p>"
                f"<div class='parts' style='{cut}'><span></span><span></span></div><div class='ends' style='{cut}'><span>open from {e(d['first'])}</span><span>closed from {e(d['closed_first'])}</span></div></figure>")
    r, o = end["result"], luck["result"]
    rows = [("Open part", o["average"], o["error"], "var(--grey)"), ("Closed part, looked at once", r["average"], r.get("error") or 0, "var(--acc)")]
    low, high = min(0, *(m - 2 * w for _, m, w, _ in rows)), max(0, r.get("line") or 0, *(m + 2 * w for _, m, w, _ in rows))
    room = 0.06 * (high - low)
    low, high = low - room, high + room
    x, marks = (lambda v: 100 * (v - low) / (high - low)), ticks(low, high, 5)
    inside = "".join(f"<path d='M{x(v):.2f} 0V100' stroke='var(--line)' stroke-width='1' vector-effect='non-scaling-stroke'/>" for v in marks)
    if r.get("line"):
        inside += f"<path d='M{x(r['line']):.2f} 0V100' stroke='var(--mut)' stroke-width='1.5' stroke-dasharray='6 4' vector-effect='non-scaling-stroke'/>"
    labels, points = "".join(f"<i class='x' style='left:{x(v):.2f}%'>{f'{v:+g}' if v else 0}</i>" for v in marks), []
    for i, (name, m, w, colour) in enumerate(rows):
        labels += (f"<div class='row' style='top:{38 + 42 * i}%'><i class='name'>{name}: {pc(m)}</i><u style='left:{x(m - 2 * w):.2f}%;width:{x(m + 2 * w) - x(m - 2 * w):.2f}%'></u>"
                   f"<s style='left:{x(m):.2f}%;--c:{colour}'></s></div>")
        points.append([round(x(m), 2), f"{name}\naverage {pc(m)}\ncould be off by {2 * w:.2f}"])
    return frame("On prices nobody had seen", "Average percent for each trade, after costs, and how far it could be off. The dashed line was drawn before the look.", inside, labels, points,
                 ["", "average percent", "could be off by"], [[n, pc(m), f"{2 * w:.2f}"] for n, m, w, _ in rows] + ([["the line drawn before", pc(r["line"]), ""]] if r.get("line") else []))


def write_page(f: Folder, s):
    from .map import QUESTIONS, SIGN, next_step
    data = (f.evidence("data") or {}).get("result", {})
    step = data.get("step", "step")
    done = sum(now in ("holds", "weak") for now, _, _ in s.values())
    end = f.evidence("final")
    status = f"{done} of 12 questions have an answer." if not end else f"The final test was opened once, on {e(end['made'])}. {e(end['result']['verdict'])}: {e(end['result']['reason'])}."
    figures = after_figure(f, step) + luck_figure(f) + money_figure(f) + closed_figure(f)
    items = "".join(f"<li><span class='n'>{q}</span><div><b>{e(QUESTIONS[q])}</b>{f'<p class=said>{e(said)}</p>' if said else ''}</div><p>{e(found[:1].upper() + found[1:])}</p>"
                    f"<span class='st{' on' if now in ('holds', 'weak', 'fails') else ''}'><span>{SIGN[now]}</span>{e(now)}</span></li>" for q, (now, said, found) in s.items())
    tries = f.tries()
    rows = "".join(f"<tr><td>{e(t['number'])}</td><td><code>{e(t['rule'])}</code><br>{e(t['leaves'])}</td><td>{e(t['trades'])}</td><td>{e(t['separate_times'])}</td><td>{e(t['average_percent'])}</td></tr>" for t in tries)
    prices = f"{data['names']} names, {e(data['first'])} to {e(data['last'])}. Closed until the final test: from {e(data['closed_first'])} on." if data else "No prices yet."
    title = f.value("person.idea") or "From an idea to a strategy"
    with open(f.at("MAP.html"), "w", encoding="utf-8") as fh:
        fh.write(f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{e(title[:70])}</title><style>{CSS}</style></head><body><main>"
                 f"<h1>{e(title)}</h1><p class='lead'>{status} {prices}</p><p class='next'><b>Next.</b> {e(next_step(f))}</p>"
                 + (f"<div class='figs'>{figures}</div>" if figures else "")
                 + f"<h2>The twelve questions</h2><ol>{items}</ol>"
                 + (f"<h2>Every try</h2><p class='lead'>{len(tries)} rules, counted as {f.count_of_tries()} tries. With more tries luck comes sooner, so each one makes the test harder.</p><div class='tries'><table><tr><th></th><th>Rule</th><th>Trades</th><th>Separate times</th><th>Average percent</th></tr>{rows}</table></div>" if tries else "")
                 + "<p class='foot'>Written by a program from the rule, the prices and the evidence in this folder. A record of a study, not advice to buy or sell anything.</p>"
                 + f"</main><script>{JS}</script></body></html>\n")
