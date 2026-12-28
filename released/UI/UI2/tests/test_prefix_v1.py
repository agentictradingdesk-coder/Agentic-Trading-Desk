"""test_prefix_v1.py (UI seat, 31 Oct 2026; UI2 V2.12, guard G12: ONE NAME, ONE FILE).

WHY: python keeps ONE module per name in a process. The UI2 server puts code/ on sys.path and, beside it, the vendored code of other
tools (the settings' U2_LAB3_CODE, U2_FEED_CODE, U2_LIVE_CODE, U2_LIVE_CLASSPATH and U2_OLD_CODE_ROOT/tools). Two files with the same
module name there means one silently wins (LIVE4 saw it: news_feed's l0_base clashed in one process; template ask R6).

CHECKS (static: nothing imported, nothing run):
  G12a  every top-level module and package in code/ starts with the tool prefix u2_ (data files such as .tsv are not modules)
  G12b  no module name is found in two of the process's import folders
  G12c  no module name shadows a python standard library module
TEETH: the same checks on a planted folder (an unprefixed package, a name in two folders, a stdlib name) must FAIL, else the test fails.

RUN: python3 -B test_prefix_v1.py <home> <scratch>  (rc 0 = all pass; the last line is the verdict; the planted folder stays in <scratch>)
"""
import json
import os
import sys
import tempfile

PREFIX = 'u2_'


def modules(folder):
    """the top-level module names a folder offers on sys.path: name.py files and packages (folders with __init__.py)"""
    out = []
    for f in sorted(os.listdir(folder)):
        p = os.path.join(folder, f)
        if f.endswith('.py') and os.path.isfile(p):
            out.append(f[:-3])
        elif os.path.isdir(p) and os.path.isfile(os.path.join(p, '__init__.py')):
            out.append(f)
    return out


def import_folders(home):
    """code/ first, then every folder the settings put on the server's sys.path (relative paths are the home's)"""
    s = json.load(open(os.path.join(home, 'settings', 'ui2_settings.json')))
    paths = s.get('paths') or {}
    rel = ['code']
    for k in ('U2_LAB3_CODE', 'U2_FEED_CODE', 'U2_LIVE_CODE'):
        if paths.get(k):
            rel.append(paths[k])
    rel += [p for p in (paths.get('U2_LIVE_CLASSPATH') or '').split(':') if p]
    if paths.get('U2_OLD_CODE_ROOT'):
        rel.append(os.path.join(paths['U2_OLD_CODE_ROOT'], 'tools'))
    out = []
    for r in rel:
        a = r if os.path.isabs(r) else os.path.join(home, r)
        if a not in out:
            out.append(a)
    return out


def check(code, folders):
    """the list of problems (empty = pass)"""
    bad = []
    for m in modules(code):
        if not m.startswith(PREFIX):
            bad.append('G12a %s in code/ has no %s prefix' % (m, PREFIX))
    where = {}
    for d in folders:
        if not os.path.isdir(d):
            bad.append('MISSING import folder %s' % d)
            continue
        for m in modules(d):
            where.setdefault(m, []).append(d)
    for m, ds in sorted(where.items()):
        if len(ds) > 1:
            bad.append('G12b %s is in %d folders: %s' % (m, len(ds), ', '.join(ds)))
    std = set(getattr(sys, 'stdlib_module_names', ()))
    for m in sorted(where):
        if m in std:
            bad.append('G12c %s shadows the standard library (%s)' % (m, where[m][0]))
    return bad, where


def main():
    home = os.path.abspath(sys.argv[1])
    folders = import_folders(home)
    bad, where = check(folders[0], folders)
    for b in bad:
        print('FAIL', b)
    print('REAL: %d import folders, %d module names, %d problems' % (len(folders), len(where), len(bad)))
    # TEETH: a planted home must fail each of the three checks
    os.makedirs(sys.argv[2], exist_ok=True)
    t = tempfile.mkdtemp(prefix='t_prefix_', dir=sys.argv[2])       # kept in the run folder, as the other tests' planted folders
    code, other = os.path.join(t, 'code'), os.path.join(t, 'other')
    os.makedirs(os.path.join(code, 'readers')); os.makedirs(other)
    open(os.path.join(code, 'readers', '__init__.py'), 'w').close()
    for f in (os.path.join(code, 'u2_ok.py'), os.path.join(other, 'u2_ok.py'), os.path.join(other, 'calendar.py')):
        open(f, 'w').close()
    tb, _ = check(code, [code, other])
    kinds = sorted({b.split()[0] for b in tb})
    print('TEETH: planted problems found %s (in %s)' % (', '.join(kinds), t))
    teeth = kinds == ['G12a', 'G12b', 'G12c']
    ok = not bad and teeth
    print('PREFIX %s: G12a prefix, G12b one name one file, G12c no stdlib shadow; teeth %s' % ('OK' if ok else 'FAIL', 'bite' if teeth else 'DO NOT BITE'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
