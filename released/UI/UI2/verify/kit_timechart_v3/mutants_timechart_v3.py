#!/usr/bin/env python3
"""mutants_timechart_v3.py (UI seat, 31 Oct 2026; UI2 V2.29 = v2's 17 + 9 for LIVE4's review UI-142041, which asked for mutants of
what V2.28 changed: inkBy applied, grow, scale refusal, rightOffset, marker): planted bugs in the kit's time chart
(static/u2chart.js timeChart, timePoints: the V2.28 options); each must make test_timechart_v3.js fail. Writes each mutant into <work folder> (a copy of u2chart.js),
never into the page. USE: python3 -B mutants_timechart_v3.py <node> <test_timechart_v3.js> <static/u2chart.js> <work>
(exit 0 = every mutant caught and the real page passes)"""
import os, subprocess, sys

M = [
 ('fmt not on the scale', "if (typeof x.s.fmt === 'function') o.priceFormat = { type: 'custom', formatter: x.s.fmt, minMove: x.s.minMove || 0.000001 };", ""),
 ('fmt not in the readout', "function fmtOf(x, v) { return typeof x.s.fmt === 'function' ? x.s.fmt(v) : tcFmt(v, x.s.dp); }", "function fmtOf(x, v) { return tcFmt(v, x.s.dp); }"),
 ('left scale not shown', "      if (x.s.scale === 'left') ch.priceScale('left', x.s.pane || 0).applyOptions({ visible: true, borderColor: PAL.line });", ""),
 ('a colour accepted per point', "          if (!ik) { out.refused = { word: 'BREAK'", "          if (!ik) { ik = { ink: String(o.inkBy(pt.value, i)) }; } if (false) { out.refused = { word: 'BREAK'"),
 ('read false ignored', "        if (x.s.read === false) return;\n        var nm", "        if (false) return;\n        var nm"),
 ('the extra line dropped', "      if (typeof spec.readExtra === 'function') {", "      if (false) {"),
 ('readLast ignored', "      if (spec.readLast && H.lastT !== null) readAt", "      if (false && H.lastT !== null) readAt"),
 ('fixed ignored', "      handleScroll: !spec.fixed, handleScale: !spec.fixed", "      handleScroll: true, handleScale: true"),
 ('names not nudged', "      for (var j = 1; j < names.length; j++) if (names[j].y - names[j - 1].y < 12) names[j].y = names[j - 1].y + 12;   /* nudged apart */", ""),
 ('ladder sides swapped', "[['up', 1, PAL.money], ['down', -1, PAL.bleed]]", "[['up', -1, PAL.money], ['down', 1, PAL.bleed]]"),
 ('ladder length not by amount', "width:' + Math.max(2, v / mx * 100).toFixed(1) + '%'", "width:' + (100).toFixed(1) + '%'"),
 ('ref not drawn', "        api.createPriceLine({ price: Number(x.s.ref), color: PAL.faint, lineWidth: 1, lineStyle: 2, axisLabelVisible: false, title: '' });", "        void 0;"),
 ('range ignored', "          r.priceRange.maxValue = Math.max(r.priceRange.maxValue, rhi); } return r; };", "          } return r; };"),
 ('edge text ignored', "txt: typeof x.s.edgeName === 'string' ? x.s.edgeName : (x.s.name || x.s.id)", "txt: (x.s.name || x.s.id)"),
 ('left scale hidden at the chart', "leftPriceScale: { borderColor: PAL.line, visible: (spec.series || []).some(function (q) { return q && q.scale === 'left'; }) },", "leftPriceScale: { borderColor: PAL.line },"),
 ('legend false ignored', "  legend(wrap, plan.filter(function (x) { return x.s.legend !== false; }).map(function (x) {", "  legend(wrap, plan.map(function (x) {"),
 ('inkBy not applied', "          pt.color = ik.ink;\n", "\n"),
 ('scale refusal dropped', "    if (s.scale && s.scale !== 'left' && s.scale !== 'right') return refuse(", "    if (false) return refuse("),
 ('rightOffset dropped', "rightOffset: spec.rightOffset || 0 }", "rightOffset: 0 }"),
 ('marker false ignored', "        if (x.s.marker === false) o.crosshairMarkerVisible = false;", ""),
 ('grow drops inkBy', "signed: s.signed, inkBy: s.inkBy }), n = 0, sk = 0;", "signed: s.signed }), n = 0, sk = 0;"),
 ('grow keeps the old last row', "if (H.lastT === null || H.lastT === undefined || pt.time > H.lastT) H.lastT = pt.time;", "void 0;"),
 ('grow forgets the stored rows', "a.api.update(pt); a.last = pt.time; a.plan.P.data.push(pt); n++;", "a.api.update(pt); a.last = pt.time; n++;"),
 ('inkBy without a role drawn', "    if (typeof s.inkBy === 'function' && s.role == null) return refuse(", "    if (false) return refuse("),
 ('a refused series leaves the readout', "        if (x.P.refused) { bits.push(nm + ' ' + x.P.refused.word); return; }", "        if (x.P.refused) return;"),
 ('a fractional index accepted', "if (!isFinite(role) || role % 1) return null; ", ""),
 ('grow does not redraw the names', "if (H.idle && !H.pointer) H.idle(); if (H.overlay) H.overlay(); }", "if (H.idle && !H.pointer) H.idle(); }"),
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
