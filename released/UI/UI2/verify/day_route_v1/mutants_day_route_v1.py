#!/usr/bin/env python3
"""mutants_day_route_v1.py (UI seat, 31 Oct 2026; UI2 V2.26, refactor R5): planted bugs in the Day tab's route
(static/dayone.js notL0B and dayRoute); each must make test_day_route_v1.js fail. Writes each mutant into <work folder> (a copy of dayone.js),
never into the page. USE: python3 -B mutants_day_route_v1.py <node> <test_day_route_v1.js> <static/dayone.js> <work>
(exit 0 = every mutant caught and the real page passes)"""
import os, subprocess, sys

M = [
 ('L0B no longer drawn by pageL0B', "if (p && p.mode === 'L0B') return pageL0B(p, m);", "if (p && p.mode === 'L0BX') return pageL0B(p, m);"),
 ('a face card ignored', "U2C.nothingHere(m, (p && p.card) || {", "U2C.nothingHere(m, (null) || {"),
 ('part=parts not a light answer', "                L0B_PARTS: 'this address asks", "                L0B_PARTX: 'this address asks"),
 ('the lead changed', "{ lead: 'The Day tab has no page for this answer.' }", "{ lead: 'Nothing.' }"),
 ('the missing mode not named', "String((p && p.mode) || 'none')", "'?'"),
 ('the old page called again', "  if (p && p.mode === 'L0B') return pageL0B(p, m);\n  notL0B(p, m);", "  if (p && p.mode === 'L0B') return pageL0B(p, m);\n  return page(p, m);"),
 ('a light answer falls through', "    m.append(el('div', 'sub', LIGHT[p.mode] + '; open the Day tab without part= to see the day.'));\n    return;", "    m.append(el('div', 'sub', LIGHT[p.mode] + '; open the Day tab without part= to see the day.'));"),
 ('a hand table back', "function notL0B(p, m) {\n  m.textContent = '';", "function notL0B(p, m) {\n  m.textContent = ''; el('table');"),
]


def main():
    node, test, news, work = sys.argv[1:5]
    os.makedirs(work, exist_ok=True)
    base = open(news, encoding='utf-8').read()
    alive = 0
    for i, (name, old, new) in enumerate(M):
        if base.count(old) != 1:
            print('STOP mutant %r: its line is found %d times' % (name, base.count(old))); return 2
        p = os.path.join(work, 'mutant_%02d_dayone.js' % i)
        open(p, 'w', encoding='utf-8').write(base.replace(old, new))
        caught = subprocess.run([node, test, p], capture_output=True, text=True).returncode != 0
        alive += not caught
        print('%s mutant: %s' % ('CAUGHT' if caught else 'ALIVE ', name))
    ctl = subprocess.run([node, test, news], capture_output=True, text=True).returncode == 0
    print('MUTANTS caught %d of %d; control (the real page) %s' % (len(M) - alive, len(M), 'PASS' if ctl else 'FAIL'))
    return 0 if alive == 0 and ctl else 1


if __name__ == '__main__':
    sys.exit(main())
