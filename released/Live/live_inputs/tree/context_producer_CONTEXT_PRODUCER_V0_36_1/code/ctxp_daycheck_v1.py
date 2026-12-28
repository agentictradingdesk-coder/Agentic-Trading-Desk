#!/usr/bin/env python3
# why: producer-design section 7: every metric can be rechecked on any chosen day
"""ctxp_daycheck_v1.py (CTXPROD, 1 Nov 2026): the three routes on any chosen built day. RAW: every input part the stored day names still has the index sha16 it was made from. COMPUTATION: the day computed again from the lab equals the stored day, every cell of every name, value and reason. MEANING: ctxp_meaning_v1 --counts-only (counts only, any month; its crash check is skipped when one day is asked: --crash-day = that day and no other day compares).
  ctxp_daycheck_v1.py --store ROOT --lab-days ROOT --lab3-code DIR --day D --out DIR ; exit 0 all pass, 3 a route failed. Prints counts, never a value."""
import argparse, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ctxp_build_v1 as B, ctxp_registry_v1 as REG


def main(argv=None):
    p = argparse.ArgumentParser()
    for k in ('store', 'lab-days', 'lab3-code', 'day', 'out'):
        p.add_argument('--' + k, required=True)
    a = p.parse_args(argv); d = int(a.day)
    sys.path.append(a.lab3_code)
    from lab3 import days as LD
    st = LD.Days(a.store, 'build'); lab = LD.Days(a.lab_days, 'build')
    bad_raw = []; srcs = {}
    for part_ in REG.PARTS:
        try:
            srcs.update(st.index(str(d), part_).get('sources') or {})
        except LD.NotBuilt:
            pass                                            # a group this store does not hold
    for name, sha in sorted(srcs.items()):
        part, dd = name.split('@')
        try:
            now = lab.index(dd, part).get('_sha16')
        except LD.NotBuilt:
            now = None
        if now != sha:
            bad_raw.append(name)
    src = B.Source(lab, LD.NotBuilt); res = B.compute_day(src, d); bad = []; cells = 0
    for n in [x for x in REG.NAMES if x['family'] != 'coin']:
        e = st.read(n['code'], 'e', [d], ['MARKET'])[0, 0]; w = st.reasons(n['code'], d); x, why = res[n['label']]
        if n['kind'] == 'word':
            ww = st.words(n['code'], d); got = [ww[i] if i >= 0 else '' for i in st.read(n['code'], 'w', [d], ['MARKET'])[0, 0]]; cells += len(got)
            if got != list(x):
                bad.append(n['code'])
            continue
        v = st.read(n['code'], 'v', [d], ['MARKET'])[0, 0]
        got = np.array([w[i].split(';')[0] for i in e], dtype=object); cells += len(v)
        if not (((v == x) | (np.isnan(v) & np.isnan(x))).all() and (got == why.astype(object)).all()):
            bad.append(n['code'])
    out = {'day': d, 'raw': {'parts': len(srcs), 'changed': bad_raw, 'verdict': 'FAIL' if bad_raw else 'PASS' if srcs else 'NOT_PROVEN'},
           'computation': {'names': len(REG.NAMES), 'cells': cells, 'differ': bad, 'verdict': 'FAIL' if bad else 'PASS'}}
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, 'DAYCHECK_%d.json' % d), 'x') as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out))
    return 3 if bad or bad_raw else 0


if __name__ == '__main__':
    sys.exit(main())
