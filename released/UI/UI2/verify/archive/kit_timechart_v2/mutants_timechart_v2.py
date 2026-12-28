#!/usr/bin/env python3
"""mutants_timechart_v2.py (UI seat, 31 Oct 2026; UI2 V2.28, refactor R5): planted bugs in the kit's time chart
(static/u2chart.js timeChart, timePoints: the V2.28 options); each must make test_timechart_v2.js fail. Writes each mutant into <work folder> (a copy of u2chart.js),
never into the page. USE: python3 -B mutants_timechart_v2.py <node> <test_timechart_v2.js> <static/u2chart.js> <work>
(exit 0 = every mutant caught and the real page passes)"""
import os, subprocess, sys

M = [
 ('fmt not on the scale', "if (typeof x.s.fmt === 'function') o.priceFormat = { type: 'custom', formatter: x.s.fmt, minMove: x.s.minMove || 0.000001 };", ""),
 ('fmt not in the readout', "function fmtOf(x, v) { return typeof x.s.fmt === 'function' ? x.s.fmt(v) : tcFmt(v, x.s.dp); }", "function fmtOf(x, v) { return tcFmt(v, x.s.dp); }"),
 ('left scale not shown', "      if (x.s.scale === 'left') ch.priceScale('left', x.s.pane || 0).applyOptions({ visible: true, borderColor: PAL.line });", ""),
 ('a colour accepted per point', "          if (!ik) { out.refused = { word: 'BREAK'", "          if (!ik) { ik = { ink: String(o.inkBy(pt.value, i)) }; } if (false) { out.refused = { word: 'BREAK'"),
 ('read false ignored', "        if (x.s.read === false || x.P.refused) return;", "        if (x.P.refused) return;"),
 ('the extra line dropped', "      if (typeof spec.readExtra === 'function') {", "      if (false) {"),
 ('readLast ignored', "      if (spec.readLast && lastT !== null) readAt", "      if (false && lastT !== null) readAt"),
 ('fixed ignored', "      handleScroll: !spec.fixed, handleScale: !spec.fixed", "      handleScroll: true, handleScale: true"),
 ('names not nudged', "      for (var j = 1; j < names.length; j++) if (names[j].y - names[j - 1].y < 12) names[j].y = names[j - 1].y + 12;   /* nudged apart */", ""),
 ('ladder sides swapped', "[['up', 1, PAL.money], ['down', -1, PAL.bleed]]", "[['up', -1, PAL.money], ['down', 1, PAL.bleed]]"),
 ('ladder length not by amount', "width:' + Math.max(2, v / mx * 100).toFixed(1) + '%'", "width:' + (100).toFixed(1) + '%'"),
 ('ref not drawn', "        api.createPriceLine({ price: Number(x.s.ref), color: PAL.faint, lineWidth: 1, lineStyle: 2, axisLabelVisible: false, title: '' });", "        void 0;"),
 ('range ignored', "          r.priceRange.maxValue = Math.max(r.priceRange.maxValue, rhi); } return r; };", "          } return r; };"),
 ('edge text ignored', "txt: typeof x.s.edgeName === 'string' ? x.s.edgeName : (x.s.name || x.s.id)", "txt: (x.s.name || x.s.id)"),
 ('left scale hidden at the chart', "leftPriceScale: { borderColor: PAL.line, visible: (spec.series || []).some(function (q) { return q && q.scale === 'left'; }) },", "leftPriceScale: { borderColor: PAL.line },"),
 ('legend false ignored', "  legend(wrap, plan.filter(function (x) { return x.s.legend !== false; }).map(function (x) {", "  legend(wrap, plan.map(function (x) {"),
 ('width not capped', "o.lineWidth = Math.max(1, Math.min(4, x.s.width || 2));", "o.lineWidth = x.s.width || 2;"),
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
