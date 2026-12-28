#!/usr/bin/env python3
"""test_pct_split_v3.py (Metric_Production / pct, LAYERS 31 Oct 2026; ARCH_pct row P1): the split-day tests S1 to S7 and their 7 plants, run
on pct_day_v3.py, the code the night runs (bin/stage_one.sh and the write in pct.sh). The vendored copy
tree/team/LAYERS/scripts/pct_v2/test_pct_v2_split.py is used as it is (its planted roots, checks(), plants and loader); only the day module
differs: pct_day_v3's text is loaded where the copy loads pct_day_v2 (pct_day_v2 stays in the home as the copy's own subject and as
test_pct_day_v3's reference). Every plant must be found once in v3 and caught. Run as `pct.sh units` runs it (cd tree/team/LAYERS/scripts/
pct_v2; PYTHONPATH as env_setup, plus tree/team/PCTMAKER/tests):
  python3 -B tests/test_pct_split_v3.py    -> 'V0 ..., N of N OK, P of P plants caught on pct_day_v3.py', rc 0 (else 1)"""
import os, sys

HOME = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
V = os.path.join(HOME, 'tree', 'team', 'LAYERS', 'scripts', 'pct_v2')
sys.path.insert(0, V)
import test_pct_v2_split as S  # noqa: E402  (the vendored split tests, unchanged)

DAY = os.path.join(V, 'pct_day_v3.py')


def main():
    pm = open(os.path.join(V, 'pct_maker_v2.py')).read(); pd = open(DAY).read()
    PM, PD = S.load_pair(pd_src=pd)                      # the copy's loader, with v3's text where it loads v2
    v0 = open(PD.__file__).read() == pd and pd.startswith('"""pct_day_v3.py')
    print(('OK   ' if v0 else 'FAIL ') + 'V0 the day module under test is pct_day_v3.py (its text, loaded by the copy\'s loader)', flush=True)
    res = S.checks(PM, PD)
    for k, ok in res:
        print(('OK   ' if ok else 'FAIL ') + k, flush=True)
    bad = [k for k, ok in res if not ok] + ([] if v0 else ['V0']); caught = 0
    plants = [(n, o, w, 'pm') for n, o, w in S.PLANTS_PM] + [(n, o, w, 'pd') for n, o, w in S.PLANTS_PD]
    for name, old, new, which in plants:
        src = pm if which == 'pm' else pd
        if src.count(old) != 1:
            print('NOT PLANTED %s: found %d times in %s' % (name, src.count(old), 'pct_maker_v2' if which == 'pm' else 'pct_day_v3'), flush=True); continue
        P1, P2 = S.load_pair(pm_src=src.replace(old, new) if which == 'pm' else None, pd_src=pd.replace(old, new) if which == 'pd' else pd)
        hit = any(not ok for _, ok in S.checks(P1, P2)); caught += hit
        print(('CAUGHT ' if hit else 'MISSED ') + name, flush=True)
    print('V0 %s, %d of %d OK, %d of %d plants caught on pct_day_v3.py' % ('OK' if v0 else 'FAIL', len(res) - len(bad) + (0 if v0 else 1), len(res), caught, len(plants)), flush=True)
    return 0 if not bad and caught == len(plants) else 1


if __name__ == '__main__':
    sys.exit(main())
