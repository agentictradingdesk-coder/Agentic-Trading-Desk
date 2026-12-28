"""test_kit_census_v3.py (UI2 V2.31, UI seat, 1 Nov 2026: v2 + a word's colour set from a value counts as shade (color:'+ and
.style.color=), LIVE4 review UI-162937 item A: V2.30's market page inked the quadrant glyph by style="color:'+ and v2 did not see it;
the planted teeth add one; v2 in tests/archive. V2: UI seat, 31 Oct 2026; UI2 V2.29; guard G14 V2: THE KIT ONLY GROWS, HAND DRAWING ONLY SHRINKS; v1 is in
tests/archive). V2 (LIVE4 review UI-142041, must-fix 1): v1 counted only svg, the chart library and tables, so V2.28 said "every chart
on the kit" while the market page still drew eleven heat maps and bars with its own styled HTML and its own colours. V2 counts two more
ways around the kit, in the WHOLE file (a page's script included):
  style  a size or a place set from a value     width:'+  height:'+  left:'+ ...   .style.width=  .style.left= ...
  shade  a colour made from a value             rgba(r,g,b,'+...   background:'+...   .style.background=   color:'+   .style.color= (V3)
and the baseline is docs/KIT_CENSUS_V3.tsv (five counts a file; V3: shade 5 dayone.js and 1 u2.js, kit and shell inks; the rest 0).

WHY: the refactor's aim (PLAN_UI2_REFACTOR_V1 R4-R5) is ONE way of drawing: every served tab composes
U2C (static/u2chart.js) and never draws by itself. This test counts, in every served page file, the three ways around the kit:
  svg    own SVG drawing        createElementNS(  <svg  <path  <polyline  <rect
  lwc    direct chart library   LightweightCharts.  createChart(
  table  hand-built tables      el('table'  createElement('table'  <table
and compares each count with the baseline docs/KIT_CENSUS_V1.tsv (measured 31 Oct 2026, V2.12). A count ABOVE its baseline fails (a
ratchet: R5 brings each tab's counts down to 0, and each release that lowers one lowers its baseline row too). A served file missing
from the baseline fails, so a new page cannot dodge the count.
TEETH: a planted copy of a served file with one more createElementNS( must fail.

RUN: python3 -B test_kit_census_v3.py <home> <scratch>   (rc 0 = pass; the last line is the verdict and the totals)
"""
import os
import re
import sys
import tempfile

KINDS = {
    'svg': re.compile(r"createElementNS\(|<svg\b|<path\b|<polyline\b|<rect\b"),
    'style': re.compile(r"(?:width|height|left|right|top|bottom)\s*:\s*['\"]\s*\+|\.style\.(?:width|height|left|right|top|bottom)\s*="),
    'shade': re.compile(r"rgba\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*['\"]|background\s*:\s*['\"]\s*\+|\.style\.background\s*=|color\s*:\s*['\"]\s*\+|\.style\.color\s*="),
    'lwc': re.compile(r"LightweightCharts\.|createChart\("),
    'table': re.compile(r"el\(\s*['\"]table['\"]|createElement\(\s*['\"]table['\"]|<table\b", re.I),
}


def count(text):
    return {k: len(p.findall(text)) for k, p in KINDS.items()}


def baseline(path):
    out = {}
    for line in open(path):
        f = line.rstrip('\n').split('\t')
        if not f[0] or f[0].startswith('#') or f[0] == 'file':
            continue
        out[f[0]] = dict(zip(('svg', 'lwc', 'table', 'style', 'shade'), map(int, f[1:6])))
    return out


def check(home, base):
    bad, rows = [], []
    for rel in sorted(base):
        p = os.path.join(home, rel)
        if not os.path.isfile(p):
            bad.append('G14 %s is in the baseline but not in the home' % rel)
            continue
        c = count(open(p).read())
        rows.append((rel, c))
        for k in KINDS:
            if c[k] > base[rel][k]:
                bad.append('G14 %s: %s %d, above its baseline %d' % (rel, k, c[k], base[rel][k]))
    served = served_files(home)
    for rel in served:
        if rel not in base:
            bad.append('G14 %s is served but has no baseline row' % rel)
    return bad, rows


def served_files(home):
    """every page file a served face names (FACE_JS / '_face_js' in code/u2_faces/*.py and code/u2_livechart.py), the shell's
    scripts in static/u2.html, and the market page frames dashboard.js loads (static/intel_v*.html it names)"""
    out = set()
    for d, _, fs in os.walk(os.path.join(home, 'code')):
        for f in fs:
            if f.endswith('.py'):
                t = open(os.path.join(d, f)).read()
                out.update('static/' + m for m in re.findall(r"['\"]/static/([\w.-]+\.js)['\"]", t))
    shell = open(os.path.join(home, 'static', 'u2.html')).read()
    out.update('static/' + m for m in re.findall(r"src=\"/static/([\w.-]+\.js)\"", shell))
    dash = os.path.join(home, 'static', 'dashboard.js')
    if os.path.isfile(dash):
        out.update('static/' + m for m in re.findall(r"/static/(intel_v\d+\.html)", open(dash).read()))
    out.discard('static/u2chart.js')                                   # the kit itself is where drawing belongs
    return sorted(x for x in out if os.path.isfile(os.path.join(home, x)) and 'lightweight-charts' not in x)


def main():
    home = os.path.abspath(sys.argv[1])
    base = baseline(os.path.join(home, 'docs', 'KIT_CENSUS_V3.tsv'))
    bad, rows = check(home, base)
    tot = {k: sum(c[k] for _, c in rows) for k in KINDS}
    for rel, c in rows:
        print('%-24s svg %3d lwc %3d table %3d style %3d shade %3d' % (rel, c['svg'], c['lwc'], c['table'], c['style'], c['shade']))
    for b in bad:
        print('FAIL', b)
    os.makedirs(sys.argv[2], exist_ok=True)
    t = tempfile.mkdtemp(prefix='t_census_', dir=sys.argv[2])
    rel = rows[0][0]
    os.makedirs(os.path.join(t, os.path.dirname(rel)), exist_ok=True)
    os.makedirs(os.path.join(t, 'code'), exist_ok=True)
    os.makedirs(os.path.join(t, 'static'), exist_ok=True)
    open(os.path.join(t, rel), 'w').write(open(os.path.join(home, rel)).read() + "\n/* planted */ document.createElementNS('x', 'g');\n")
    open(os.path.join(t, 'static', 'u2.html'), 'w').write('')
    tb, _ = check(t, {rel: base[rel]})
    teeth = any('svg' in b and rel in b for b in tb)
    for k, plant in (('style', "\n/* planted */ var x = '<i style=\"width:' + 50 + '%\"></i>';\n"), ('shade', "\n/* planted */ e.style.background = 'red';\n"), ('shade', "\n/* planted */ var y = '<b style=\"color:' + c + '\">';\n")):
        open(os.path.join(t, rel), 'w').write(open(os.path.join(home, rel)).read() + plant)
        tb, _ = check(t, {rel: base[rel]})
        teeth = teeth and any(k in b and rel in b for b in tb)
    print('TEETH: planted drawing (svg, style, shade, word colour) in %s %s (in %s)' % (rel, 'caught' if teeth else 'MISSED', t))
    ok = not bad and teeth
    print('CENSUS %s: G14 V3 %d served files, none above baseline; hand drawing left: svg %d, lwc %d, table %d, style %d, shade %d (V3 baseline: 6, kit and shell inks); teeth %s'
          % ('OK' if ok else 'FAIL', len(rows), tot['svg'], tot['lwc'], tot['table'], tot['style'], tot['shade'], 'bite' if teeth else 'DO NOT BITE'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
