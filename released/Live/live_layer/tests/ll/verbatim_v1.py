#!/usr/bin/env python3
"""verbatim_v1.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; DESIGN 5.4 'verbatim'; made as the feed kit's tests/avail/verbatim_v1.py):
the proof that V1.2 MOVED the live layer's V1.1 code into the ll_ modules and did not rewrite it. For every function, method, class line
and constant of code/ll_*.py, V1.1's definition of the same name (in the V1.1 files of the moved scope, OLD below) must have the same
source text; every other definition is listed in NEW_OR_CHANGED with its reason, and when it has a V1.1 origin (ORIGIN) the lines that
differ from it are counted and shown, so a reviewer reads only those. Every V1.1 definition of the moved scope must be found in V1.2 or be
listed in GONE with where it is now. The V1.2 copies (the rest of the chain and the entry) are proven by copies_v1.py --check (their V1.1
bytes with only the listed texts changed): run here too, so one command gives both.
USE: python3 -B verbatim_v1.py <V1.1 home> <V1.2 home>     (exit 0 = all accounted for)"""
import ast
import difflib
import os
import sys

LL = 'tree/team/LIVELAYER/'
OLD = {LL + 'code/livelayer_v1_price.py': None, LL + 'code/livelayer_v1_roster_switch_v1.py': None, LL + 'code/livelayer_v1_catalog_v3.py': None,
       LL + 'code/livelayer_v1_shadow_v18.py': {'DEFAULTS', 'ENV_REQUIRED', 'ENV_ALLOWED', 'load_settings', 'roster'}}   # None: all of it
PATHS = "a path default, now relative to code/ in V1.1's form (os.path.join of the file's folder and '..' parts): names the same file " \
        "as V1.1's line by os.path.abspath (test_ll_modules_v1 P1-P8); the env still read first where V1.1 read it"
NEW_OR_CHANGED = {
    '(docstring)': "each module's docstring (new modules: what moved here from where, and why)",
    'CODE': "ll_l1_paths: this file's folder, the base of every default below (new)",
    'FEED_CODE_DEFAULT': PATHS + ' (V1.1 feed_v5)', 'E_PX2_DEFAULT': PATHS + ' (V1.1 price)', 'MAKER_DEFAULT': PATHS + ' (V1.1 price)',
    'LAB3_DEFAULT': PATHS + ' (V1.1 seal_v9 LAB3_DEFAULT, band_v1 LAB3)', 'PCTMAKER_DEFAULT': PATHS + ' (V1.1 band_v1 PCTMAKER)',
    'ALARMS_TEAM': PATHS + ' (V1.1 alarms_v4 R)', 'PRODUCER_DIR': PATHS + ' (V1.1 flow_v1)', 'NAUTILUS_DEFAULT': PATHS + ' (V1.1 ind_v2 PRODUCER_DEFAULT)',
    'DEFAULTS': "a type annotation only ('DEFAULTS: dict = '; pyright: the settings' values are of many types); the same dict, key for key",
    'load_rule': "a '# pyright: ignore[...]' comment on its spec line (the receipt's gate); no code changed",
    '__all__': "ll_l3_price: the names the engine and seal copies read on it as PRC.<name> (V1.1's price module held them), imported from "
               "their one place",
}
ORIGIN = {'DEFAULTS': 'DEFAULTS', 'load_rule': 'load_rule', 'E_PX2_DEFAULT': 'E_PX2_DEFAULT', 'MAKER_DEFAULT': 'MAKER_DEFAULT'}
GONE = {
    'HERE': "roster_switch_v1 and catalog_v3's own folder and their sys.path lines: dropped (S04: the entry puts code/ first; the modules "
            "are imported by name from code/)",
    'COLS': "the catalog CLI's columns: the CLI (COLS, text, texts, main) stays in tree/team/LIVELAYER/code/livelayer_v1_catalog_v3.py, "
            "unchanged (B2: it builds from engine_v7 + seal_v2); the service reads only live_rows and seal_rows",
    'text': 'the catalog CLI (as COLS)', 'texts': 'the catalog CLI (as COLS)', 'main': 'the catalog CLI (as COLS)',
}


def defs(path, only=None):
    with open(path, encoding='utf-8') as f:
        src = f.read()
    lines = src.splitlines(); out = {}; tree = ast.parse(src)
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            out[n.name] = '\n'.join(lines[n.lineno - 1:n.end_lineno])
        elif isinstance(n, ast.ClassDef):
            first = n.body[0].lineno if n.body and isinstance(n.body[0], ast.FunctionDef) else n.lineno + 1
            meth = [m for m in n.body if isinstance(m, ast.FunctionDef)]
            first = meth[0].lineno - (len(meth[0].decorator_list)) if meth else n.end_lineno + 1
            out[n.name] = '\n'.join(lines[n.lineno - 1:first - 1]).rstrip()
            for m in meth:
                start = m.decorator_list[0].lineno if m.decorator_list else m.lineno
                out['%s.%s' % (n.name, m.name)] = '\n'.join(lines[start - 1:m.end_lineno])
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            t = n.targets[0] if isinstance(n, ast.Assign) else n.target
            if isinstance(t, ast.Name):
                out[t.id] = '\n'.join(lines[n.lineno - 1:n.end_lineno])
        elif isinstance(n, ast.Expr) and isinstance(getattr(n, 'value', None), ast.Constant) and n is tree.body[0]:
            out['(docstring)'] = '\n'.join(lines[n.lineno - 1:n.end_lineno])
    if only is not None:
        out = {k: v for k, v in out.items() if k.split('.')[0] in only}
    return out


def strip_comment(text):
    return '\n'.join(l.split('  #')[0].rstrip() for l in text.splitlines())


def main(old_home, new_home):
    old = {}
    for f, only in OLD.items():
        for k, v in defs(os.path.join(old_home, f), only).items():
            old.setdefault(k, []).append((os.path.basename(f), v))
    same, other, bad, used = 0, [], [], set()
    code = os.path.join(new_home, 'code')
    for f in sorted(x for x in os.listdir(code) if x.startswith('ll_') and x.endswith('.py')):
        for name, txt in defs(os.path.join(code, f)).items():
            cands = old.get(name, [])
            hit = [of for of, v in cands if v == txt] or [of for of, v in cands if name.isupper() and strip_comment(v) == strip_comment(txt)]
            if hit and name not in NEW_OR_CHANGED:
                same += 1; used.add((hit[0], name)); continue
            if name in NEW_OR_CHANGED:
                note = ''; o = ORIGIN.get(name); src = old.get(o, []) if o else []
                if src:
                    of, v = src[0]; used.add((of, o))
                    d = [x for x in difflib.unified_diff(v.splitlines(), txt.splitlines(), lineterm='', n=0) if x[:1] in '+-' and x[:3] not in ('+++', '---')]
                    note = ' [vs V1.1 %s:%s: %d lines out, %d in]' % (of, o, sum(1 for x in d if x[0] == '-'), sum(1 for x in d if x[0] == '+'))
                    note += ''.join('\n      %s' % x[:170] for x in d[:12])
                for of, _ in cands:
                    used.add((of, name))
                other.append('%s.%s: %s%s' % (f[:-3], name, NEW_OR_CHANGED[name], note))
            else:
                bad.append('%s.%s (V1.1: %s)' % (f[:-3], name, ', '.join(x for x, _ in cands) or 'none'))
    left = sorted('%s:%s' % k for k in ((of, n) for n, vs in old.items() for of, _ in vs)
                  if k not in used and k[1] not in GONE and k[1] != '(docstring)' and not any(k[1] == n2 for _, n2 in used))
    for n, why in sorted(GONE.items()):
        other.append('(gone from the moved scope) %s: %s' % (n, why))
    print('\n'.join('  ' + x for x in other))
    for b in bad:
        print('NOT VERBATIM ' + b)
    for x in left:
        print('V1.1 DEFINITION NOT FOUND IN V1.2 ' + x)
    bad += left
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import copies_v1 as CP
    cb = CP.check(new_home)
    for b in cb:
        print('COPY NOT AS LISTED ' + b)
    n = sum(len(e) for _, _, _, e in CP.COPIES)
    print('VERBATIM %s: %d definitions moved as they were, %d new or changed by design (listed), %d unexplained; copies %d, %d listed text '
          'changes, %d not as listed' % ('PASS' if not bad and not cb else 'FAIL', same, len(other), len(bad), len(CP.COPIES), n, len(cb)))
    return 1 if bad or cb else 0


if __name__ == '__main__':
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(2)
    sys.exit(main(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])))
