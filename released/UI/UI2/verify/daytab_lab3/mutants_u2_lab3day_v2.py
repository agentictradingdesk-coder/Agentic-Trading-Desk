#!/usr/bin/env python3
"""mutants_u2_lab3day_v2.py (UI, 21 Oct 2026; kanban 6.2 step 3; skill coding-skills:mutation-testing): do the tests catch faults?
v2 after the SLIP of 13:27:40Z: M7 on the new PCT match (no pyarrow.compute), M21 the window, M22 pyarrow.compute back, M23 the count, M24 the
Arrow pool left on the default.
Each mutant is ONE exact text change to a copy of u2_lab3day.py (it must match once, else the mutant is refused as stale); the tests run on
the copy and must FAIL. A mutant the tests pass is a hole, printed SURVIVED.
USE: python3 -B mutants_u2_lab3day_v2.py <u2_lab3day.py> <test_u2_lab3day_v2.py> <dir holding lab3/> <scratch dir>     exit 0 = every mutant killed"""
import os, shutil, subprocess, sys, tempfile

MUTANTS = [
    ('M1 a float always as repr (kind 1)', "    return _asof().value_text(2, int(np.array([x], np.float64).view(np.uint64)[0]), None)",
     "    return _asof().value_text(1, int(np.array([x], np.float64).view(np.uint64)[0]), None)"),
    ('M2 as_of = the column time (o ignored)', "asof = np.where(known, t - np.where(known, o, 0), I64MIN)", "asof = np.where(known, t, I64MIN)"),
    ('M3 stale left in the reason', "    if why == alone:\n        return '', '1'\n", ""),
    ('M3b a reason with stale kept whole', "    if suffix and why.endswith(suffix):\n        return why[:-len(suffix)], '1'\n", ""),
    ('M4 purpose research', "PURPOSE = 'check'", "PURPOSE = 'research'"),
    ('M5 a coin without rows still offered', "        if row_of(scope, coin) in held:", "        if True:"),
    ('M6 no band read as band 0', "    g = [None if int(pb[k]) in (-128, 127) else int(pb[k]) for k in ks.tolist()]", "    g = [int(pb[k]) for k in ks.tolist()]"),
    ('M7 PCT row of any coin', "(owners is None or owners[i] == rowc)", "True"),
    ('M21 PCT row of any window', "(window is None or windows is None or windows[i] == window)", "True"),
    ('M22 pyarrow.compute back in pct_row', "    for name in sorted(day.ix['PCT'].get('tables', {})):\n        tb, by, owners, windows",
     "    import pyarrow.compute as pc  # noqa: F401\n    for name in sorted(day.ix['PCT'].get('tables', {})):\n        tb, by, owners, windows"),
    ('M23 the rows matched counted over every row of the code', "name, name, len(hit)))", "name, name, len(by.get(code, ()))))"),
    ('M24 Arrow memory left on the default pool', "        pa.set_memory_pool(pa.system_memory_pool())\n", ""),
    ('M8 a MARKET id read from the coin row', "    rowc = 'MARKET' if market else row_of(ln.get('scope', 'coin'), coin)", "    rowc = row_of(ln.get('scope', 'coin'), coin)"),
    ('M9 the old name shown', "          'plain': spaced(ln.get('short') or code),", "          'plain': spaced(ln.get('old_names') or ln.get('short') or code),"),
    ('M10 a ROWS code drawn as a line (T6 plants Y3.S02, a ROWS code of scope coin: LAB4 13:00:12Z item 2)', "        if r.get('kind', 'CLOCK') != 'CLOCK':\n            continue", "        pass"),
    ('M19 a short shown with _', "    return short.replace('_', ' ')", "    return short"),
    ('M11 a part-less day offered', "        if seen.get(d) or dy.parts(d):", "        if True:"),
    ('M12 refusal blank', "        return refused(out, refusal(ex, rf))", "        return out"),
    ('M17 a refused series keeps empty value lists', "    for k in LISTS:\n        out.pop(k, None)\n", ""),
    ('M13 every new answering point not split (one row a run of equal values)', "    new[1:] &= asof[1:] != asof[:-1]", "    new[1:] &= np.concatenate([[True], o[2:] == 0]) & (asof[1:] != asof[:-1])"),
    ('M14 the price close from S05', "PRICE_ROLES = (('close', 'C13.S01'),", "PRICE_ROLES = (('close', 'C13.S05'),"),
    ('M18 a kept series keyed without its block files', "    key = (day.sig, cat.sha16, sid, coin, _stamps(day, sid))", "    key = (day.sig, cat.sha16, sid, coin)"),
    ('M15 no unit fallback for a group with no candidate held', "        if not got:\n", "        if False:\n"),
    ('M16 picks in table order, not rank by holding', "got = [have[r['code']] for r in rows if r['kind'] == 'PICK' and r['group'] == g and r['code'] in have][:n]",
     "got = [have.get(r['code'], r['code']) for r in rows if r['kind'] == 'PICK' and r['group'] == g][:n]"),
]


def main():
    mod, test, lab, scratch = sys.argv[1:5]
    src = open(mod).read()
    killed = surv = stale = equiv = 0
    for name, old, new in MUTANTS:
        if src.count(old) != 1:
            print('STALE %s: the text matches %d times' % (name, src.count(old)), flush=True); stale += 1; continue
        d = tempfile.mkdtemp(prefix='mut_', dir=scratch)
        with open(os.path.join(d, 'u2_lab3day.py'), 'w') as f:
            f.write(src.replace(old, new))
        for extra in ('DAYTAB_OPENING_PICKS_V1.tsv',):
            p = os.path.join(os.path.dirname(os.path.abspath(mod)), extra)
            if os.path.exists(p):
                shutil.copy(p, d)
        r = subprocess.run([sys.executable, '-B', test, d, lab, scratch], capture_output=True, text=True)
        fails = [l for l in r.stdout.splitlines() if l.startswith('FAIL')]
        if r.returncode != 0:
            killed += 1; print('KILLED %s by %s' % (name, ', '.join(l.split(' ', 2)[1] for l in fails) or 'an error'), flush=True)
        elif 'EQUIVALENT' in name:
            equiv += 1; print('EQUIVALENT %s' % name, flush=True)
        else:
            surv += 1; print('SURVIVED %s' % name, flush=True)
    print('MUTANTS %d killed, %d survived, %d equivalent (named), %d stale of %d' % (killed, surv, equiv, stale, len(MUTANTS)), flush=True)
    return 0 if surv == 0 and stale == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
