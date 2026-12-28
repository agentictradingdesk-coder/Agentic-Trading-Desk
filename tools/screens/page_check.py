#!/usr/bin/env python3
"""The page check: every golden route of one edition of the screen, checked by program, never by the one who changed it.

usage: python3 tools/page_check.py [--edition <screen folder>] [--data <data folder>] [--out <folder>] [--now ISO] [--trace]
why: book chapter 48;
     WebWorld (arXiv 2608.30530): the model that made a change should not judge it from a picture; WCAG 2.2 SC 1.4.1.
Default edition: screen/ (the test copy); default data: the lab's data/. The edition is served from one copy of the
data at one time (as the gate does), and each route of team.toml [[screen.route]] is checked:
  P1 the route answers, with a page that has content (a blank page fails);
  P2 every golden element of the route is on the page (by id);
  P3 no status by colour alone: every element with a status class (st-*) or its own colour carries a status word
     (ON_TIME, LATE, NOT_YET, BREAK) and its symbol;
  P4 contrast: every text colour in the style sheet and in the page reaches 4.5 to 1 against its background (WCAG AA);
  P5 with --trace, every number on the page is traced to its cell (tools/trace_numbers.py, book chapter 2);
  P6 an open tab keeps what it shows true (book chapter 3): every page with the health line reloads (body data-reload)
     at least as often as team.toml [screen] helper_max_age_s, and the Live tab at least as often as its smallest
     max_age_s; every age on the page carries its known_at and its limit (data-known, data-limit) and the page carries
     the script that counts them on (id "ages"), so a tab left open turns LATE by itself.
Browser checks (B1 no console error, B2 every golden element visible once drawn, B3 a picture of each route) need
Playwright and its Chromium in team.toml [screen] browser_python, installed by the owner; without them each is
reported NOT RUN, never PASS. Writes <out>/page_check.json; exit 0 when every check that ran passed, 1 otherwise.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import argparse
import datetime as dt
import html.parser
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(_TOOLFILE))
import screen_gate as gate  # noqa: E402

LAB = gate.LAB
WORDS = ("ON_TIME", "LATE", "NOT_YET", "BREAK", "TRACED", "UNTRACED", "WRONG")
SYMBOLS = "●▲○■"


def _lum(hexc):
    h = hexc.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def contrast(fg, bg):
    a, b = sorted((_lum(fg), _lum(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def css_rules(text):
    """[(selector, {property: value})] of a simple style sheet."""
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    out = []
    for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", text):
        props = {}
        for decl in body.split(";"):
            if ":" in decl:
                k, v = decl.split(":", 1)
                props[k.strip().lower()] = v.strip()
        out.append((sel.strip(), props))
    return out


def colour_of(v):
    m = re.search(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", v or "")
    return m.group(0) if m else None


def check_css(css_text):
    """P4 on the style sheet: (ok, problems)."""
    rules = css_rules(css_text)
    body_bg = next((colour_of(p.get("background") or p.get("background-color")) for s, p in rules if s == "body"), None) or "#ffffff"
    probs = []
    for sel, p in rules:
        fg = colour_of(p.get("color"))
        if not fg:
            continue
        bg = colour_of(p.get("background") or p.get("background-color")) or body_bg
        c = contrast(fg, bg)
        if c < 4.5:
            probs.append(f"{sel}: text {fg} on {bg} has contrast {c:.2f} to 1, under 4.5")
    return not probs, probs, body_bg


class Elements(html.parser.HTMLParser):
    """Every element with its attributes and the text inside it."""
    VOID = {"meta", "link", "br", "img", "input", "hr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.open, self.done = [], []

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        self.open.append([tag, dict(attrs), []])

    def handle_endtag(self, tag):
        for i in range(len(self.open) - 1, -1, -1):
            if self.open[i][0] == tag:
                for el in reversed(self.open[i:]):
                    self.done.append((el[0], el[1], " ".join("".join(el[2]).split())))
                del self.open[i:]
                return

    def handle_data(self, data):
        for el in self.open:
            el[2].append(data)


def elements(body):
    e = Elements()
    e.feed(body or "")
    return e.done


def check_page(body, status, golden, body_bg="#fffdf7"):
    """P1-P4 on one page: [(check, ok, detail)]."""
    out = []
    bad = gate.blank(status, body)
    out.append(("P1", not bad, bad or "answers, with content"))
    if bad:
        return out
    ids = {a.get("id") for _, a, _ in elements(body) if a.get("id")}
    missing = [g for g in golden if g not in ids]
    out.append(("P2", not missing, "missing: " + ", ".join(missing) if missing else f"{len(golden)} golden elements present"))
    alone, low = [], []
    for tag, a, text in elements(body):
        cls = (a.get("class") or "").split()
        style = a.get("style") or ""
        coloured = any(c.startswith("st-") for c in cls) or re.search(r"(^|;)\s*(color|background(-color)?)\s*:", style)
        if coloured and not (any(w in text for w in WORDS) and any(s in text for s in SYMBOLS)):
            alone.append(f"<{tag} class='{' '.join(cls)}'{' style' if style else ''}> '{text[:40]}'")
        fg = colour_of(re.search(r"(?:^|;)\s*color\s*:\s*([^;]+)", style).group(1)) if re.search(r"(?:^|;)\s*color\s*:", style) else None
        if fg:
            bgm = re.search(r"background(?:-color)?\s*:\s*([^;]+)", style)
            bg = colour_of(bgm.group(1)) if bgm else body_bg
            if contrast(fg, bg) < 4.5:
                low.append(f"<{tag}> {fg} on {bg}: {contrast(fg, bg):.2f} to 1")
    out.append(("P3", not alone, "a status by colour alone: " + "; ".join(alone[:5]) if alone else "every coloured status has a word and a symbol"))
    out.append(("P4", not low, "low contrast in the page: " + "; ".join(low[:5]) if low else "page colours reach 4.5 to 1"))
    return out


def check_open_tab(body, screen):
    """P6 on one page: (ok, detail). screen: team.toml [screen].
    The page must reload at least as often as the smallest limit of what it shows: the helper's limit when it has the
    health line, the limit of every age on it (each age carries its own data-limit), and every live reading's limit on the
    Live table. Every age must carry the moment it counts from (data-known) and its limit, and the page must carry the
    counting script: id 'ages', counting from the page's drawn time (data-now) with the page's own timer, turning a value
    past its limit LATE, and reloading every data-reload seconds. The script's behaviour is proved in a real browser by the
    stale drill's tabs left open (tools/stale_drill.py); this check proves it is there, on every route."""
    els = elements(body)
    bodies = [a for t, a, _ in els if t == "body"]
    reload_s = bodies[0].get("data-reload") if bodies else None
    ids = {a.get("id") for _, a, _ in els if a.get("id")}
    ages = [a for _, a, _ in els if a.get("data-kind") == "age"]
    limits = [float(screen.get("helper_max_age_s", 10))] if "health-line" in ids else []
    for a in ages:
        try:
            limits.append(float(a.get("data-limit")))
        except (TypeError, ValueError):
            pass
    if "live-table" in ids:
        limits += [float(f["max_age_s"]) for f in screen.get("freshness", {}).values()]
    limit = min(limits) if limits else None
    probs = []
    if limit is not None:
        try:
            r = float(reload_s)
        except (TypeError, ValueError):
            r = None
        if r is None or r <= 0 or r > limit:
            probs.append(f"reloads every {reload_s or 'never'} s; it must reload at least every {limit:g} s")
    no_clock = [a.get("data-src", "?") for a in ages if not (a.get("data-known") and a.get("data-limit"))]
    if no_clock:
        probs.append(f"{len(no_clock)} ages without data-known and data-limit, e.g. {no_clock[0]}")
    m = re.search(r'<script id="ages">(.*?)</script>', body, re.S)
    # the code only, without its comments: a script that is one comment naming every word does nothing (round 2 of the
    # book's review). This is still a reading of the text: what the script does is proved in a real browser by the
    # stale drill's tabs left open (tools/stale_drill.py), not here.
    script = re.sub(r"//[^\n]*", "", re.sub(r"/\*.*?\*/", "", m.group(1), flags=re.S)) if m else ""
    need = {"counts from the drawn time": "dataset.now", "with the page's own timer": "performance.now()",
            "from each age's moment": "dataset.known", "against its limit": "dataset.limit", "turning it LATE": "LATE",
            "every second": "setInterval(", "reloading": "location.reload()", "on a timer": "setTimeout(",
            "every data-reload seconds": "dataset.reload"}
    lacks = [w for w, code in need.items() if code not in script]
    if limit is not None and lacks:
        probs.append("no script counting the ages on (id 'ages')" if not script else "the script 'ages' lacks: " + ", ".join(lacks))
    return (not probs, "; ".join(probs) if probs else
            ("not a live page" if limit is None else f"reloads every {reload_s} s (limit {limit:g} s); {len(ages)} ages count on"))


def browser_python(lab=LAB):
    p = gate.settings(lab).get("screen", {}).get("browser_python", "")
    p = os.path.join(lab, os.path.expanduser(p)) if p else p   # a path inside the project, or an absolute one
    return p if p and os.path.isfile(p) and os.access(p, os.X_OK) else None


BROWSER_WORKER = r'''
import json, sys
from playwright.sync_api import sync_playwright
base, routes, outdir = sys.argv[1], json.loads(sys.argv[2]), sys.argv[3]
res = []
with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True)
    for r in routes:
        pg = b.new_page()
        errs = []
        pg.on("console", lambda m, errs=errs: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e, errs=errs: errs.append(str(e)))
        bad = []
        pg.on("response", lambda x, bad=bad: bad.append(f"{x.status} {x.url.split('/', 3)[-1] and '/' + x.url.split('/', 3)[-1]}") if x.status >= 400 else None)
        pg.goto(base + r["path"], wait_until="networkidle")
        hidden = [g for g in r["golden"] if not pg.locator("#" + g).first.is_visible()]
        shot = outdir + "/" + r["slug"] + ".png"
        pg.screenshot(path=shot, full_page=True)
        res.append({"route": r["path"], "console_errors": errs, "failed_loads": bad, "not_visible": hidden, "picture": shot})
        pg.close()
    b.close()
print(json.dumps(res))
'''


def browser_checks(py, port, routes, out):
    os.makedirs(os.path.join(out, "pictures"), exist_ok=True)
    arg = json.dumps([{"path": r["path"], "golden": r["golden"], "slug": gate.slug(r["path"])} for r in routes])
    r = subprocess.run([py, "-c", BROWSER_WORKER, f"http://127.0.0.1:{port}", arg, os.path.join(out, "pictures")],
                       capture_output=True, text=True, timeout=600)
    if r.returncode:
        return None, "the browser did not run: " + r.stderr[-300:]
    return json.loads(r.stdout.strip().splitlines()[-1]), ""


def run(edition, data, out, now=None, trace=False, lab=LAB):
    routes = gate.settings(lab).get("screen", {}).get("route", [])
    now = now or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(os.path.join(edition, "static", "style.css")) as f:
        css_ok, css_probs, body_bg = check_css(f.read())
    tmp = tempfile.mkdtemp(prefix="page_check_")
    proc = None
    report = {"edition": os.path.realpath(edition), "fingerprint": gate.tree_fingerprint(edition), "now": now,
              "style_sheet": {"ok": css_ok, "problems": css_probs}, "routes": [], "browser": {}}
    try:
        d, st = os.path.join(tmp, "data"), os.path.join(tmp, "state")
        gate.copy_data(data, d, lab)
        os.makedirs(st)
        gate.snapshot_once(edition, lab, d, st)
        proc, port = gate.serve(edition, lab, d, st, now)
        os.makedirs(out, exist_ok=True)
        tracer = None
        if trace:
            import trace_numbers as tracer
        for r in routes:
            status, body = gate.fetch(port, r["path"])
            checks = check_page(body, status, r["golden"], body_bg)
            if status == 200:
                ok6, det6 = check_open_tab(body, gate.settings(lab).get("screen", {}))
                checks.append(("P6", ok6, det6))
            if trace and status == 200:
                t = tracer.trace_page(body, [os.path.join(d, "tables"), os.path.join(d, "live"), st],
                                      tracer.read_dictionary(os.path.join(lab, "docs", "DATA_DICTIONARY.tsv")))
                bad = [x for x in t if x["verdict"] != "TRACED"]
                checks.append(("P5", not bad, (f"{len(bad)} of {len(t)} numbers not traced: " + "; ".join(f"{x['shown']} ({x['why']})" for x in bad[:4]))
                               if bad else f"{len(t)} of {len(t)} numbers traced"))
            report["routes"].append({"route": r["path"], "checks": [{"check": c, "ok": ok, "detail": det} for c, ok, det in checks]})
        py = browser_python(lab)
        if not py:
            report["browser"] = {"run": False, "why": "not run: browser not installed (team.toml [screen] browser_python)"}
        else:
            res, why = browser_checks(py, port, routes, out)
            report["browser"] = {"run": res is not None, "why": why, "results": res or []}
    finally:
        gate.stop(proc)
        shutil.rmtree(tmp, ignore_errors=True)
    fails = [f"{r['route']} {c['check']}: {c['detail']}" for r in report["routes"] for c in r["checks"] if not c["ok"]]
    fails += [f"style sheet P4: {p}" for p in css_probs]
    b = report["browser"]
    if b.get("run"):
        for x in b["results"]:
            if x["console_errors"] or x.get("failed_loads"):
                fails.append(f"{x['route']} B1: console errors: {x['console_errors'][:2]}"
                             + (f"; failed to load: {x['failed_loads'][:3]}" if x.get("failed_loads") else ""))
            if x["not_visible"]:
                fails.append(f"{x['route']} B2: not visible: {x['not_visible']}")
    elif b.get("why", "").startswith("the browser did not run"):
        fails.append("B1-B3: " + b["why"])
    report["fails"] = fails
    report["verdict"] = "FAIL" if fails else "PASS"
    with open(os.path.join(out, "page_check.json"), "w") as f:
        json.dump(report, f, indent=1)
    return report


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("--edition")
    ap.add_argument("--data")
    ap.add_argument("--out")
    ap.add_argument("--now")
    ap.add_argument("--trace", action="store_true")
    a = ap.parse_args()
    ed = a.edition or os.path.join(LAB, "screen")
    if not os.path.isfile(os.path.join(ed, "server.py")):
        print(f"page_check: {ed} is not an edition of the screen", file=sys.stderr)
        sys.exit(2)
    out = a.out or os.path.join(LAB, "scratch", "page_check", gate.tree_fingerprint(ed))
    rep = run(ed, a.data or os.path.join(LAB, "data"), out, a.now, a.trace)
    for r in rep["routes"]:
        for c in r["checks"]:
            print(f"{'PASS' if c['ok'] else 'FAIL'}  {r['route']} {c['check']}: {c['detail']}")
    for p in rep["style_sheet"]["problems"]:
        print(f"FAIL  style sheet P4: {p}")
    b = rep["browser"]
    print(("RAN   browser checks B1-B3" if b.get("run") else f"NOT RUN  browser checks B1-B3: {b.get('why')}"))
    for f_ in rep["fails"]:
        if " B1:" in f_ or " B2:" in f_ or f_.startswith("B1-B3"):
            print(f"FAIL  {f_}")
    print(f"page_check: {rep['verdict']} ({rep['fingerprint']}); written {out}/page_check.json")
    sys.exit(0 if rep["verdict"] == "PASS" else 1)


if __name__ == "__main__":
    main()
