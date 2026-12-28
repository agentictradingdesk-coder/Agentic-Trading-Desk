#!/usr/bin/env python3
"""test_register_v1.py (UI seat, 31 Oct 2026; UI2 V2.17, guard G15): THE AGENT FILES ARE TRUE. : an agents file and a
register "so any agent can update things fast"; a register that names a file, a function or a kit export that is not there sends the
next agent the wrong way, so this check runs in units and fails the release:
  G15a every REGISTER.tsv row has the 8 columns and a unique id
  G15b every file it names exists in the home (names with <...> are patterns; team/... is outside the home and not checked here)
  G15c every py entry file:name is a top-level def, class or assignment of that file (python ast, nothing imported or run)
  G15d every kit entry is an export of static/u2chart.js (the export block after "THE EXPORT SURFACE", as G13 reads it)
  G15e every test it names exists in the home
  G15f TOOL.json's commands are exactly ui2.sh's subcommands, and TOOL.json names REGISTER.tsv and DATA_DICTIONARY.tsv
  TEETH: a planted missing file, function, export and test (in a copy under <work>) must each fail.
USE: python3 -B test_register_v1.py <home> <work folder>     exit 0 = all pass"""
import ast, json, os, re, sys

EXPORT = re.compile(r"([A-Za-z_]\w*)\s*:\s*[A-Za-z_]\w*")          # the same pattern as G13 (tests/test_canon_v2.py)
CASE = re.compile(r"^  ([a-z]+)\)", re.M)                          # ui2.sh's subcommands: "  check) cmd_check ;;"
COLS = ['id', 'i_want_to', 'do_this', 'files', 'py', 'kit', 'test', 'never']


def rows(path):
    lines = [l.rstrip('\n') for l in open(path, encoding='utf-8') if l.strip() and not l.startswith('#')]
    head = lines[0].split('\t')
    return head, [l.split('\t') for l in lines[1:]]


def exports(home):
    kit = open(os.path.join(home, 'static', 'u2chart.js'), encoding='utf-8').read()
    block = kit[kit.index('THE EXPORT SURFACE'):]
    return set(EXPORT.findall(block))


def top_names(path):
    t = ast.parse(open(path, encoding='utf-8').read())
    out = set()
    for n in t.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            out.add(n.name)
        elif isinstance(n, ast.Assign):
            out |= {x.id for x in n.targets if isinstance(x, ast.Name)}
    return out


def check(home, register):
    bad = []
    head, rs = rows(register)
    if head != COLS:
        return ['G15a header %s, want %s' % (head, COLS)]
    ids = [r[0] for r in rs]
    if len(set(ids)) != len(ids):
        bad.append('G15a an id twice')
    exp = exports(home); names = {}
    for r in rs:
        if len(r) != len(COLS):
            bad.append('G15a %s has %d columns' % (r[0], len(r))); continue
        rid, files, py, kit, test = r[0], r[3], r[4], r[5], r[6]
        for f in [x for x in files.split(';') if x]:
            if '<' in f or f.startswith('team/'):
                continue
            if not os.path.exists(os.path.join(home, f)):
                bad.append('G15b %s file %s missing' % (rid, f))
        for e in [x for x in py.split(';') if x]:
            f, _, name = e.partition(':')
            p = os.path.join(home, f)
            if not os.path.isfile(p):
                bad.append('G15c %s file %s missing' % (rid, f)); continue
            if p not in names:
                names[p] = top_names(p)
            if name not in names[p]:
                bad.append('G15c %s %s has no top-level %s' % (rid, f, name))
        for k in [x for x in kit.split(';') if x]:
            if k not in exp:
                bad.append('G15d %s kit %s is not an export' % (rid, k))
        if test and not os.path.isfile(os.path.join(home, test)):
            bad.append('G15e %s test %s missing' % (rid, test))
    tj = json.load(open(os.path.join(home, 'TOOL.json'), encoding='utf-8'))
    subs = set(CASE.findall(open(os.path.join(home, 'ui2.sh'), encoding='utf-8').read()))
    if set(tj.get('commands', {})) != subs:
        bad.append('G15f TOOL.json commands %s, ui2.sh %s' % (sorted(tj.get('commands', {})), sorted(subs)))
    d = tj.get('dictionaries', {})
    if d.get('extend') != 'REGISTER.tsv' or d.get('files_and_fields') != 'DATA_DICTIONARY.tsv':
        bad.append('G15f TOOL.json dictionaries do not name REGISTER.tsv and DATA_DICTIONARY.tsv')
    return bad


def main():
    home, work = os.path.abspath(sys.argv[1]), sys.argv[2]
    reg = os.path.join(home, 'REGISTER.tsv')
    bad = check(home, reg)
    _, rs = rows(reg)
    print('REAL: %d register rows, %d problems' % (len(rs), len(bad)))
    for b in bad:
        print('  ' + b)
    os.makedirs(work, exist_ok=True)
    # each planted mistake goes into ONE column of the first row that names that kind (files 3, py 4, kit 5, test 6), so it follows
    # the register as it changes and can never land in another column or in the text
    lines = open(reg, encoding='utf-8').read().split('\n')
    def plant(col, tail):
        for i, l in enumerate(lines):
            c = l.split('\t')
            if l.startswith('#') or len(c) != len(COLS) or c[0] == 'id':
                continue
            parts = [x for x in c[col].split(';') if x]
            ok_parts = [x for x in parts if '<' not in x and not x.startswith('team/')]
            if ok_parts:
                c[col] = ';'.join(x + tail if x == ok_parts[0] else x for x in parts)
                return '\n'.join(lines[:i] + ['\t'.join(c)] + lines[i + 1:])
        return None
    plants = [('a missing file', 3, '_missing', 'G15b'), ('a missing function', 4, 'z', 'G15c'),
              ('a missing export', 5, 'z', 'G15d'), ('a missing test', 6, '.missing', 'G15e')]
    alive = 0
    for i, (name, col, tail, tag) in enumerate(plants):
        planted = plant(col, tail)
        if planted is None:
            print('STOP plant %r: no row names that kind' % name); return 2
        pth = os.path.join(work, 'REGISTER_plant_%d.tsv' % i)
        open(pth, 'w', encoding='utf-8').write(planted)
        caught = any(b_.startswith(tag) for b_ in check(home, pth))
        alive += not caught
        print('%s plant: %s' % ('CAUGHT' if caught else 'ALIVE ', name))
    ok = not bad and not alive
    print('REGISTER %s: G15 %d rows true; teeth %d of %d' % ('OK' if ok else 'FAIL', len(rs), len(plants) - alive, len(plants)))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
