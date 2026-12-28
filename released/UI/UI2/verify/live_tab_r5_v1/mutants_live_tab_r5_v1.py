#!/usr/bin/env python3
"""mutants_live_tab_r5_v1.py (UI seat, 31 Oct 2026; UI2 V2.23): planted bugs in the Live table's specs (LIVE_TAB in static/livelayer.js);
each must make test_live_tab_r5_v1.js fail. USE: python3 -B mutants_live_tab_r5_v1.py <node> <test> <livelayer.js> <work>"""
import os, subprocess, sys
M = [
 ('time sorts on its text', "{ key: 'seen', name: 'time', unit: 'UTC', kind: 'time', order: 't' }", "{ key: 'seen', name: 'time', unit: 'UTC', kind: 'time' }"),
 ('NEW marker dropped', "seen: (isNew ? '\u2691 NEW ' : '') + hms(f.as_of_us)", "seen: hms(f.as_of_us)"),
 ('forced side swapped', "forced: f.forced === 1 ? 'longs forced' : f.forced === -1 ? 'shorts forced'", "forced: f.forced === 1 ? 'shorts forced' : f.forced === -1 ? 'longs forced'"),
 ('page empty as blank', "function none(why) { return { word: 'HAVE', show: 'none', why: why }; }", "function none(why) { return ''; }"),
 ('compute time as zero', "after: f.compute_us ? (f.compute_us - f.as_of_us) / 1e6 : null,", "after: f.compute_us ? (f.compute_us - f.as_of_us) / 1e6 : 0,"),
 ('the layer\'s reason lost', "return { word: 'ABSENT', show: 'empty', why: x[4] || 'the live layer stored no value' };", "return { word: 'ABSENT', show: 'empty', why: 'the live layer stored no value' };"),
 ('no record as empty', "if (!x) return { word: 'NOT_YET', show: 'not yet', why: 'no value of this metric for this coin yet' };", "if (!x) return null;"),
 ('code name on the head', "name: n.name || 'not named: ' + k,", "name: n.name || k,"),
 ('group spans wrong', "heads.push({ head: g.label, span: g.keys.length });", "heads.push({ head: g.label, span: 1 });"),
 ('recorder value ignored', "o[k] = v == null || v === -Infinity ?", "o[k] = true ?"),
]
def main():
    node, test, src, work = sys.argv[1:5]; os.makedirs(work, exist_ok=True)
    base = open(src, encoding='utf-8').read(); alive = 0
    for i, (name, old, new) in enumerate(M):
        if base.count(old) != 1: print('STOP mutant %r: its line is found %d times' % (name, base.count(old))); return 2
        p = os.path.join(work, 'mutant_%02d_livelayer.js' % i); open(p, 'w', encoding='utf-8').write(base.replace(old, new))
        caught = subprocess.run([node, test, p], capture_output=True, text=True).returncode != 0; alive += not caught
        print('%s mutant: %s' % ('CAUGHT' if caught else 'ALIVE ', name))
    ctl = subprocess.run([node, test, src], capture_output=True, text=True).returncode == 0
    print('MUTANTS caught %d of %d; control (the real page) %s' % (len(M) - alive, len(M), 'PASS' if ctl else 'FAIL'))
    return 0 if alive == 0 and ctl else 1
if __name__ == '__main__':
    sys.exit(main())
