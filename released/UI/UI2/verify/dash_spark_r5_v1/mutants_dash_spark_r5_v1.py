#!/usr/bin/env python3
"""mutants_dash_spark_r5_v1.py (UI seat, 31 Oct 2026; UI2 V2.27, refactor R5): planted bugs in the Dashboard's spark line
(static/dashboard.js spark); each must make test_dash_spark_r5_v1.js fail. Writes each mutant into <work folder> (a copy of dashboard.js),
never into the page. USE: python3 -B mutants_dash_spark_r5_v1.py <node> <test_dash_spark_r5_v1.js> <static/dashboard.js> <work>
(exit 0 = every mutant caught and the real page passes)"""
import os, subprocess, sys

M = [
 ('hot dropped', "return U2C.spark(vals, { hot: hot, why:", "return U2C.spark(vals, { hot: false, why:"),
 ('the source dropped', "why: (vals || []).length + ' days, oldest first, as the intel files store them' });", "why: '' });"),
 ('the path restyled again', "if (hv.some(function (v) { return typeof v === 'number'; })) { var sp = spark(hv); sp.style.cssText = 'display:block;width:100%;height:22px;margin-top:6px';", "if (hv.some(function (v) { return typeof v === 'number'; })) { var sp = spark(hv); sp.style.cssText = 'display:block;width:100%;height:22px;margin-top:6px'; sp.querySelector('path').style.cssText = 'fill:none';"),
 ('a hand svg back', "  function spark(vals, hot) {                                         // V2.27 (R5)", "  var SVGNS = 'x'; function svgx() { return document.createElementNS(SVGNS, 'svg'); }\n  function spark(vals, hot) {                                         // V2.27 (R5)"),
]


def main():
    node, test, news, work = sys.argv[1:5]
    os.makedirs(work, exist_ok=True)
    base = open(news, encoding='utf-8').read()
    alive = 0
    for i, (name, old, new) in enumerate(M):
        if base.count(old) != 1:
            print('STOP mutant %r: its line is found %d times' % (name, base.count(old))); return 2
        p = os.path.join(work, 'mutant_%02d_dashboard.js' % i)
        open(p, 'w', encoding='utf-8').write(base.replace(old, new))
        caught = subprocess.run([node, test, p], capture_output=True, text=True).returncode != 0
        alive += not caught
        print('%s mutant: %s' % ('CAUGHT' if caught else 'ALIVE ', name))
    ctl = subprocess.run([node, test, news], capture_output=True, text=True).returncode == 0
    print('MUTANTS caught %d of %d; control (the real page) %s' % (len(M) - alive, len(M), 'PASS' if ctl else 'FAIL'))
    return 0 if alive == 0 and ctl else 1


if __name__ == '__main__':
    sys.exit(main())
