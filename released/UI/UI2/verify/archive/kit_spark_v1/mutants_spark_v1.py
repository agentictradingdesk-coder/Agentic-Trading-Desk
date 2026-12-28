#!/usr/bin/env python3
"""mutants_spark_v1.py (UI seat, 31 Oct 2026; UI2 V2.27, refactor R5): planted bugs in the kit's spark line
(static/u2chart.js spark); each must make test_spark_v1.js fail. Writes each mutant into <work folder> (a copy of u2chart.js),
never into the page. USE: python3 -B mutants_spark_v1.py <node> <test_spark_v1.js> <static/u2chart.js> <work>
(exit 0 = every mutant caught and the real page passes)"""
import os, subprocess, sys

M = [
 ('a null joined across', "return (x == null || x === '' || !isFinite(Number(x))) ? null : Number(x); });", "return (x == null || x === '' || !isFinite(Number(x))) ? 0 : Number(x); });"),
 ('a word drawn as a value', "var v = (values || []).map(function (x) { x = unwrap(x);", "var v = (values || []).map(function (x) { x = isWord(x) ? 0 : unwrap(x);"),
 ('the scale padded', "  scale(bd, ex[0], ex[1]);\n  var pts", "  scale(bd, ex[0], ex[1], 0.2);\n  var pts"),
 ('the newest dot on an empty row', "  if (last >= 0 && last === n - 1) {", "  if (last >= 0) {"),
 ('hot not marked', "fill: o.hot ? PAL.mark : PAL.ink", "fill: PAL.ink"),
 ('the height not kept', "ch.svg.setAttribute('preserveAspectRatio', 'none'); ch.svg.style.height = h + 'px';", "ch.svg.style.height = 'auto';"),
 ('the why lost on the dot', "    why(d, o.why); ch.clip(d, 'newest');", "    ch.clip(d, 'newest');"),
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
