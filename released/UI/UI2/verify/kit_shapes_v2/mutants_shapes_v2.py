#!/usr/bin/env python3
"""mutants_shapes_v1.py (UI seat, 31 Oct 2026; UI2 V2.29, refactor R5 finished): planted bugs in the kit's shapes (static/u2chart.js
heatGrid, shadeScale, shadeSwatch, treemap, meter, columns); each must make test_shapes_v2.js fail. Writes each mutant into <work folder>
(a copy of u2chart.js), never into the page. USE: python3 -B mutants_shapes_v2.py <node> <test_shapes_v2.js> <static/u2chart.js> <work>
(exit 0 = every mutant caught and the real kit passes)"""
import os, subprocess, sys

M = [
 ('the curve ignored', "  if (sc.curve === 'sqrt') f = Math.sqrt(f);", ""),
 ('the floor ignored', "  return fl + (1 - fl) * f;", "  return f;"),
 ('any role shaded', "  if (!SH_ROLE[role]) return null;\n  var a = Number(f);", "  var a = Number(f);"),
 ('a colour of the page accepted', "var SH_ROLE = { money: 1, bleed: 1, mark: 1, ink: 1, dim: 1, tape: 1, faint: 1 };", "var SH_ROLE = { money: 1, bleed: 1, mark: 1, ink: 1, dim: 1, tape: 1, faint: 1, green: 1, red: 1 };"),
 ('the row role ignored', "var s = shInk(v, spec, r.role);", "var s = shInk(v, spec);"),
 ('within ignored', "  if ((spec.zero && n === 0) || (spec.within != null && Math.abs(n) < Number(spec.within))) return { ink: PAL.faint, flat: true };", "  if (spec.zero && n === 0) return { ink: PAL.faint, flat: true };"),
 ('a missing value drawn as 0', "  if (n === null) return { ink: shNone(spec), empty: true };", "  if (n === null) n = 0;"),
 ('a half drawing on a bad cell', "  if (bad) return shRefuse(bad, spec.read_from);\n  g.counts = n;", "  g.counts = n;"),
 ('the mark not on the head', "spec.head.forEach(function (t, j) { hr.append(el('span', (C.head || 'u2-heat-head') + (j === spec.mark ? ' ' + (C.mark || 'rep') : ''), t)); });", "spec.head.forEach(function (t, j) { hr.append(el('span', (C.head || 'u2-heat-head'), t)); });"),
 ('the tile map sums the groups itself', "  squarify(G.map(function (g) { return { g: g, w: Number(shNum(g.w)) }; }), 0, 0, W, Hh)", "  squarify(G.map(function (g) { return { g: g, w: 1 }; }), 0, 0, W, Hh)"),
 ('small tiles not listed', "if (inner == null) small.push(t.key); else shHTML(a, inner);", "if (inner != null) shHTML(a, inner);"),
 ('group names on every block', "if (B.w >= gm[0] && B.h >= gm[1]) {", "if (true) {"),
 ('fill not by its share', "f = Math.abs(shNum(spec.v)) / shNum(spec.max);", "f = 1;"),
 ('signed sides swapped', "b.style[up ? 'left' : 'right'] = '50%';", "b.style[up ? 'right' : 'left'] = '50%';"),
 ('signed full width', "b.style.width = (share * 50).toFixed(2) + '%';", "b.style.width = (share * 100).toFixed(2) + '%';"),
 ('the mark not on lo..hi', "p = (mv - mlo) / (mhi - mlo);", "p = mv;"),
 ('a part of no count drawn', "      if (!(n > 0)) return;\n", "\n"),
 ('flow rows on top of each other', "e.style.top = (2 + j * (spec.step || 12)) + 'px';", "e.style.top = '2px';"),
 ('no least height', "    return v === 0 ? 0 : Math.max(spec.min || 0, h);", "    return h;"),
 ('a column by its sign only', "var ink = shade(role || (shNum(v) !== null && shNum(v) < 0 ? 'bleed' : 'money'), 1);", "var ink = shade(shNum(v) !== null && shNum(v) < 0 ? 'bleed' : 'money', 1);"),
 ('the empty half not marked', "        if (f === null) half.append(el('span', 'nd', '\u00b7'));", "        if (f === null) half.append(el('i'));"),
 ('inkWord any colour', "  var ink = shade(o.role, o.f == null ? 1 : o.f);\n  if (!ink) return shRefuse('the word names role", "  var ink = shade(o.role, o.f == null ? 1 : o.f) || String(o.role);\n  if (!ink) return shRefuse('the word names role"),
 ('inkWord strength ignored', "var ink = shade(o.role, o.f == null ? 1 : o.f);", "var ink = shade(o.role, 1);"),
 ('the scale strip from 0', "return shade(s.role, shStrength(f, { max: 1, curve: sc.curve, floor: sc.floor })) + ' ' + (f * 100) + '%';", "return shade(s.role, f) + ' ' + (f * 100) + '%';"),
]


def main():
    node, test, news, work = sys.argv[1:5]
    os.makedirs(work, exist_ok=True)
    base = open(news, encoding='utf-8').read()
    alive = 0
    for i, (name, old, new) in enumerate(M):
        if base.count(old) != 1:
            print('STOP mutant %r: its line is found %d times' % (name, base.count(old))); return 2
        p = os.path.join(work, 'mutant_%02d_u2chart.js' % i)
        open(p, 'w', encoding='utf-8').write(base.replace(old, new))
        caught = subprocess.run([node, test, p], capture_output=True, text=True).returncode != 0
        alive += not caught
        print('%s mutant: %s' % ('CAUGHT' if caught else 'ALIVE ', name))
    ctl = subprocess.run([node, test, news], capture_output=True, text=True).returncode == 0
    print('MUTANTS caught %d of %d; control (the real kit) %s' % (len(M) - alive, len(M), 'PASS' if ctl else 'FAIL'))
    return 0 if alive == 0 and ctl else 1


if __name__ == '__main__':
    sys.exit(main())
