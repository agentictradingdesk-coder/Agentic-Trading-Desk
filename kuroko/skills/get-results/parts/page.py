"""One page with everything on it. It loads nothing from the internet and sends nothing anywhere."""
from .draw import esc

STYLE = """
:root{color-scheme:light}*{box-sizing:border-box}
body{margin:0;background:#f8f5ed;color:#111214;font:17px/1.5 Inter,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;-webkit-text-size-adjust:100%}
main{max-width:1080px;margin:0 auto;padding:36px 28px 60px}
.top{display:flex;justify-content:space-between;gap:20px;font-size:14px;color:#5b5e64}
h1{font-size:clamp(31px,5.4vw,58px);line-height:1.06;letter-spacing:-.03em;margin:34px 0 10px;font-weight:650;text-wrap:balance}
.lead{font-size:clamp(18px,2.2vw,23px);line-height:1.4;margin:0 0 6px;color:#33363b;text-wrap:pretty}
.when{font-size:14.5px;color:#5b5e64;margin:14px 0 0}
svg{display:block;width:100%;height:auto;font-family:inherit;overflow:visible}svg.me{display:inline-block;width:26px;height:26px;vertical-align:-8px;margin:0 6px 0 -4px}
.money{margin:26px 0 10px}.narrow{display:none}
h2{font-size:clamp(23px,3vw,30px);letter-spacing:-.02em;line-height:1.15;margin:52px 0 16px;font-weight:650}
.card{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,400px);gap:16px 48px;align-items:center;background:#fff;border:1px solid #e6e1d4;border-radius:16px;padding:28px 30px;margin:0 0 14px}
.card.alone{grid-template-columns:1fr}
.card h3{font-size:clamp(21px,2.5vw,27px);line-height:1.18;letter-spacing:-.02em;margin:0 0 9px;font-weight:650;text-wrap:balance}
.nr{font-size:14px;color:#5b5e64;display:block;margin-bottom:8px}
.card p{margin:0}.sure{font-size:14px;color:#5b5e64;margin-top:13px!important}
details{border-top:1px solid #e6e1d4;padding:13px 0}details:last-of-type{border-bottom:1px solid #e6e1d4}
summary{cursor:pointer;display:flex;justify-content:space-between;gap:20px;list-style:none}summary::-webkit-details-marker{display:none}
summary span:last-child{color:#5b5e64;text-align:right;font-size:15px}summary b{font-weight:600}
table{border-collapse:collapse;width:100%;font-size:15px;margin:12px 0 4px;font-variant-numeric:tabular-nums}
td,th{text-align:right;padding:6px 0 6px 14px;border-top:1px solid #efe9da;font-weight:400}th{color:#5b5e64;font-size:13.5px;border:0}td:first-child,th:first-child{text-align:left;padding-left:0}
.minus{color:#b32d23}.plus{color:#1a4cc4}
ul{margin:0;padding:0;list-style:none}li{padding:9px 0;border-top:1px solid #e6e1d4}li small{color:#5b5e64;font-size:14.5px;display:block}
.two li{display:flex;justify-content:space-between;gap:24px;align-items:baseline}.two li>span:last-child{color:#5b5e64;text-align:right;font-size:15px;flex:none;max-width:48%}.two.sums li>span:last-child{color:#b32d23;font-size:18px;font-weight:600;font-variant-numeric:tabular-nums}
.next{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px}.next div{background:#f1ead9;border-radius:12px;padding:14px 16px;font-size:16px}
.again{border-top:1px solid #d6cfbd;margin-top:64px;padding-top:6px}.again .big{font-size:clamp(27px,4.2vw,44px);line-height:1.1;letter-spacing:-.03em;margin:34px 0 10px;font-weight:650;text-wrap:balance}
.end{margin-top:46px;font-size:14px;color:#5b5e64}
#tip{position:fixed;display:none;background:#111214;color:#fff;font-size:13.5px;line-height:1.35;padding:7px 10px;border-radius:8px;max-width:260px;pointer-events:none;z-index:9}
.fly circle{opacity:0;transform:translateY(-22px)}.fly.in circle{opacity:1;transform:none;transition:opacity .3s,transform .55s cubic-bezier(.2,.7,.3,1)}
@media(max-width:940px){.card{grid-template-columns:minmax(0,1fr) minmax(0,330px);gap:16px 28px;padding:24px 24px}}
@media(max-width:700px){main{padding:22px 18px 48px}.card{grid-template-columns:minmax(0,1fr);padding:22px 18px 18px;border-radius:14px}.wide{display:none}.narrow{display:block}h1{margin-top:26px}td,th{padding-left:8px}}
@media print{.card{break-inside:avoid}#tip{display:none!important}.fly circle{opacity:1!important;transform:none!important}}
"""
# Kuroko: a candle whose eyes are a blue line
ME = ('<svg class="me" viewBox="0 0 32 32" aria-hidden="true"><path d="M16 1.5V30.5" stroke="#111214" stroke-width="1.8" stroke-linecap="round"/>'
      '<path d="M9 12Q9 6 16 6Q23 6 23 12V23.5Q23 26 20.5 26H11.5Q9 26 9 23.5Z" fill="#fff" stroke="#111214" stroke-width="1.8"/><rect x="11.4" y="12.6" width="9.2" height="2.6" rx="1.3" fill="#1d56e0"/></svg>')
SCRIPT = """
(function(){var t=document.getElementById("tip");function on(e){var c=e.target.closest&&e.target.closest("[data-t]");if(!c){t.style.display="none";return}
t.textContent=c.getAttribute("data-t");t.style.display="block";var x=Math.min(Math.max(8,e.clientX+12),innerWidth-t.offsetWidth-8),y=e.clientY-t.offsetHeight-12;t.style.left=x+"px";t.style.top=(y<8?e.clientY+18:y)+"px"}
addEventListener("pointermove",on);addEventListener("pointerdown",on);addEventListener("scroll",function(){t.style.display="none"},{passive:true});
/* the dots fall into their place when a picture comes into sight */
if(!window.IntersectionObserver||matchMedia("(prefers-reduced-motion:reduce)").matches)return;
var see=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){see.unobserve(e.target);e.target.classList.add("in")}})},{threshold:.2});
document.querySelectorAll("svg").forEach(function(s){var c=s.querySelectorAll("circle"),n=c.length;if(!n)return;for(var i=0;i<n;i++)c[i].style.transitionDelay=Math.round(700*i/n)+"ms";s.classList.add("fly");see.observe(s)})})();
"""


def card(a, nr=""):
    pic = a.get("picture") or ""
    nr = f"<span class=nr>{esc(nr)}</span>" if nr else ""
    sure = "<p class=sure>" + esc(a["sure"]) + "</p>" if a.get("sure") else ""
    return ('<section class="card' + ("" if pic else " alone") + '"><div>' + nr + "<h3>" + esc(a["say"]) + "</h3><p>" + esc(a["more"]) + "</p>" + sure + "</div>" + (f"<div>{pic}</div>" if pic else "") + "</section>")


def rows(table, say):
    out = ""
    for title, words, body in table:
        out += f"<details><summary><b>{esc(title)}</b><span>{esc(words)}</span></summary><table><tr><th></th><th>Trades</th><th>Won</th><th>Together</th><th>Each</th></tr>"
        for name, k, total, won in body:
            colour = "minus" if total < 0 else "plus"
            out += f"<tr><td>{esc(name)}</td><td>{k:,}</td><td>{100 * won / k:.0f}%</td><td class={colour}>{esc(say(total, True))}</td><td>{esc(say(total / k, True))}</td></tr>"
        out += "</table></details>"
    return out


def parts_of(parts):
    return "".join((f"<h2>{esc(heading)}</h2>" if heading else "") + content for heading, content in parts if content)


def page(blocks, foot, end):
    """blocks: one for each subject {head, lead, when, picture, parts [(heading, html)]}. foot: the parts that stand once, at the end of all of them"""
    body = '<main><div class="top"><span>' + ME + 'Your results</span></div>'
    for k, b in enumerate(blocks):
        body += '<div class="again"><p class="big">' + esc(b["head"]) + "</p>" if k else "<h1>" + esc(b["head"]) + "</h1>"
        body += '<p class="lead">' + esc(b["lead"]) + "</p>" if b.get("lead") else ""
        body += '<p class="when">' + esc(b["when"]) + "</p>" if b.get("when") else ""
        body += '<div class="money">' + b["picture"] + "</div>" if b.get("picture") else ""
        body += parts_of(b["parts"]) + ("</div>" if k else "")
    body += parts_of(foot) + f'<p class="end">{esc(end)}</p></main><div id="tip"></div>'
    title = esc(blocks[0]["head"])
    return f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{STYLE}</style></head><body>{body}<script>{SCRIPT}</script></body></html>\n'


def listed(items):
    """[(text, small text)]"""
    line = lambda a, b: "<li>" + esc(a) + ("<small>" + esc(b) + "</small>" if b else "") + "</li>"
    return "<ul>" + "".join(line(a, b) for a, b in items) + "</ul>" if items else ""


def two_sided(items, sums=False):
    """[(text, small text, what stands on the right)]"""
    line = lambda a, b, c: "<li><span>" + esc(a) + ("<small>" + esc(b) + "</small>" if b else "") + "</span><span>" + esc(c) + "</span></li>"
    return '<ul class="two' + (" sums" if sums else "") + '">' + "".join(line(*x) for x in items) + "</ul>" if items else ""


def nexts(items):
    return '<div class="next">' + "".join(f"<div>“{esc(x)}”</div>" for x in items) + "</div>" if items else ""
