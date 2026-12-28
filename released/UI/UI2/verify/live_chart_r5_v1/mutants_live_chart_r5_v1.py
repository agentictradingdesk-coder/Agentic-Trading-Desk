#!/usr/bin/env python3
"""mutants_live_chart_r5_v1.py (UI seat, 31 Oct 2026; UI2 V2.27, refactor R5): planted bugs in the Live tab's coin chart
(static/livelayer.js LIVE_TAB.chartSpec and chartOf); each must make test_live_chart_r5_v1.js fail. Writes each mutant into <work folder> (a copy of livelayer.js),
never into the page. USE: python3 -B mutants_live_chart_r5_v1.py <node> <test_live_chart_r5_v1.js> <static/u2chart.js> <static/livelayer.js> <work>
(exit 0 = every mutant caught and the real page passes)"""
import os, subprocess, sys

M = [
 ('the code as the name', "series: [{ id: key, name: n.name || key, kind: 'line'", "series: [{ id: key, name: key, kind: 'line'"),
 ('the unit dropped', "unit: n.unit || '',\n", "unit: '',\n"),
 ('time read as seconds', "return { time: 'us', seconds: true, height: 320,", "return { time: 's', seconds: true, height: 320,"),
 ('a colour of its own', "kind: 'line', role: 'tape', points:", "kind: 'line', role: 'tape', color: '#3987e5', points:"),
 ('the files dropped from the hover', "prov: { read_from: ((s && s.read_from) || []).join(', ') }", "prov: { read_from: '' }"),
 ('the library called again', "var tc = U2C.timeChart(box, LIVE_TAB.chartSpec(key, s, ST.names));", "var tc = U2C.timeChart(box, LIVE_TAB.chartSpec(key, s, ST.names)); if (window.LightweightCharts) window.LightweightCharts.version();"),
 ('grown past the kit', "c.tc.grow(c.key, s.points);", "c.tc.chart() && c.tc.chart().timeScale();"),
]


def main():
    node, test, kit, news, work = sys.argv[1:6]
    os.makedirs(work, exist_ok=True)
    base = open(news, encoding='utf-8').read()
    alive = 0
    for i, (name, old, new) in enumerate(M):
        if base.count(old) != 1:
            print('STOP mutant %r: its line is found %d times' % (name, base.count(old))); return 2
        p = os.path.join(work, 'mutant_%02d_livelayer.js' % i)
        open(p, 'w', encoding='utf-8').write(base.replace(old, new))
        caught = subprocess.run([node, test, kit, p], capture_output=True, text=True).returncode != 0
        alive += not caught
        print('%s mutant: %s' % ('CAUGHT' if caught else 'ALIVE ', name))
    ctl = subprocess.run([node, test, kit, news], capture_output=True, text=True).returncode == 0
    print('MUTANTS caught %d of %d; control (the real page) %s' % (len(M) - alive, len(M), 'PASS' if ctl else 'FAIL'))
    return 0 if alive == 0 and ctl else 1


if __name__ == '__main__':
    sys.exit(main())
