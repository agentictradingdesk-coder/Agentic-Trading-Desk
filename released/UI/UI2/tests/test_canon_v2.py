"""test_canon_v2.py (UI seat, 31 Oct 2026; UI2 V2.14, refactor R4a, guard G13: THE KIT AND ITS MANUAL AGREE, EACH ENTRY ONCE).

V2 (V2.14): the manual must also carry each entry exactly once (until V2.13 it held two copies, the older one stale).

WHY: static/u2chart.js (U2C, the chart kit every tab composes) is only usable when each export can be found in its manual,
docs/CHART_CANON_V1.md. The check
was verify_uim6.py C21 in the old ui2_20260817 tree; from V2.13 it runs in UI2's own units.

CHECK (static: nothing run): the names in the kit's export block (after the line "THE EXPORT SURFACE": the last "return { ... };")
equal the names of the manual's "### name(" entries, and each entry is there exactly once. An export without an entry, an entry
without an export, or an entry written twice fails.
TEETH: a planted kit with one more export, a planted manual with one stale entry, and one with an entry written twice must each fail.

RUN: python3 -B test_canon_v2.py <home> <scratch>   (rc 0 = pass; the last line is the verdict; planted files stay in <scratch>)
"""
import os
import re
import sys
import tempfile

EXPORT = re.compile(r"([A-Za-z_]\w*)\s*:\s*[A-Za-z_]\w*")      # the same patterns as verify_uim6.py C21
ENTRY = re.compile(r"^### ([A-Za-z_]\w*)\(", re.M)


def names(kit_text, manual_text):
    i = kit_text.index('THE EXPORT SURFACE')
    block = kit_text[kit_text.index('return {', i):kit_text.rindex('};')]
    return set(EXPORT.findall(block)), set(ENTRY.findall(manual_text))


def check(kit_text, manual_text):
    ex, doc = names(kit_text, manual_text)
    bad = ['G13 export without a manual entry: %s' % n for n in sorted(ex - doc)]
    bad += ['G13 manual entry without an export: %s' % n for n in sorted(doc - ex)]
    every = ENTRY.findall(manual_text)
    bad += ['G13 manual entry written %d times: %s' % (every.count(n), n) for n in sorted(set(every)) if every.count(n) > 1]
    return bad, len(ex), len(doc)


def main():
    home = os.path.abspath(sys.argv[1])
    kit = open(os.path.join(home, 'static', 'u2chart.js')).read()
    man = open(os.path.join(home, 'docs', 'CHART_CANON_V1.md')).read()
    bad, nx, nd = check(kit, man)
    for b in bad:
        print('FAIL', b)
    print('REAL: %d exports, %d manual entries, %d problems' % (nx, nd, len(bad)))
    os.makedirs(sys.argv[2], exist_ok=True)
    t = tempfile.mkdtemp(prefix='t_canon_', dir=sys.argv[2])
    i = kit.rindex('};')
    k2 = kit[:i] + ', plantedExport: plantedExport' + kit[i:]           # one more export
    m2 = man + '\n### plantedStale(x)\nplanted: names no export.\n'      # one stale entry
    open(os.path.join(t, 'u2chart_planted.js'), 'w').write(k2)
    open(os.path.join(t, 'CHART_CANON_planted.md'), 'w').write(m2)
    b1, _, _ = check(k2, man)
    b2, _, _ = check(kit, m2)
    first = ENTRY.search(man)
    m3 = man + '\n' + man[first.start():man.index('\n', first.start())] + '\nplanted: the same entry again.\n'   # an entry twice
    open(os.path.join(t, 'CHART_CANON_twice.md'), 'w').write(m3)
    b3, _, _ = check(kit, m3)
    teeth = any('plantedExport' in b for b in b1) and any('plantedStale' in b for b in b2) and any('written 2 times' in b for b in b3)
    print('TEETH: planted export %s, planted stale entry %s, entry twice %s (in %s)' % ('caught' if b1 else 'MISSED', 'caught' if b2 else 'MISSED', 'caught' if b3 else 'MISSED', t))
    ok = not bad and teeth
    print('CANON %s: G13 %d exports = %d manual entries, each once; teeth %s' % ('OK' if ok else 'FAIL', nx, nd, 'bite' if teeth else 'DO NOT BITE'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
