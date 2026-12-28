#!/usr/bin/env python3
"""mutants_day_about_r5_v1.py (UI seat, 31 Oct 2026; UI2 V2.25, refactor R5): planted bugs in the Day tab's about table spec
(static/dayone.js d0bAboutSpec); each must make test_day_about_r5_v1.js fail. Writes each mutant into <work folder> (a copy of dayone.js),
never into the page. USE: python3 -B mutants_day_about_r5_v1.py <node> <test_day_about_r5_v1.js> <static/u2chart.js> <static/dayone.js> <work>
(exit 0 = every mutant caught and the real page passes)"""
import os, subprocess, sys

M = [
 ('the card columns dropped', "if (cols.length && it.cells) cols.forEach(function (c, k) { add(c, it.cells[k]); });", "if (false) cols.forEach(function (c, k) { add(c, it.cells[k]); });"),
 ('the words row always', "  else add('words', it.label);", "  add('words', it.label);"),
 ('the unit row dropped', "  add('unit', it.unit);\n", ""),
 ('lab rows on every metric', "  if (lab) { add('code',", "  if (true) { add('code',"),
 ('may and never swapped', "add('may', it.use_may); add('never', it.use_never);", "add('may', it.use_never); add('never', it.use_may);"),
 ('an empty value as a blank', "value: (v === '' || v == null) ? { word: 'HAVE'", "value: (v == null) ? { word: 'HAVE'"),
 ('the clock reason lost', "if (ck.ruled) add('clock ruled', ck.ruled, ck.why + '\\n' + ck.from);", "if (ck.ruled) add('clock ruled', ck.ruled);"),
 ('the field cell not muted', "cell_class: function () { return 'u'; } }", "cell_class: function () { return null; } }"),
 ('the catalogue file dropped', "return { read_from: readFrom || '', maxH: 0, sortKey: null,", "return { read_from: '', maxH: 0, sortKey: null,"),
 ('rows sorted by field', "return { read_from: readFrom || '', maxH: 0, sortKey: null,", "return { read_from: readFrom || '', maxH: 0, sortKey: 'field',"),
]


def main():
    node, test, kit, news, work = sys.argv[1:6]
    os.makedirs(work, exist_ok=True)
    base = open(news, encoding='utf-8').read()
    alive = 0
    for i, (name, old, new) in enumerate(M):
        if base.count(old) != 1:
            print('STOP mutant %r: its line is found %d times' % (name, base.count(old))); return 2
        p = os.path.join(work, 'mutant_%02d_dayone.js' % i)
        open(p, 'w', encoding='utf-8').write(base.replace(old, new))
        caught = subprocess.run([node, test, kit, p], capture_output=True, text=True).returncode != 0
        alive += not caught
        print('%s mutant: %s' % ('CAUGHT' if caught else 'ALIVE ', name))
    ctl = subprocess.run([node, test, kit, news], capture_output=True, text=True).returncode == 0
    print('MUTANTS caught %d of %d; control (the real page) %s' % (len(M) - alive, len(M), 'PASS' if ctl else 'FAIL'))
    return 0 if alive == 0 and ctl else 1


if __name__ == '__main__':
    sys.exit(main())
