"""verbatim_v1.py (Live/feed V1.5, LIVE4 V71 31 Oct 2026): the proof that V1.5 MOVED the availability lane's V1.4 code and did not
rewrite it. For every function and constant of the lane's modules in code/ (av_*.py and the entry feed_v17_3_avail.py), the V1.4
definition of the same name in release_v17_3_2/feed_v17_3_avail.py must have the same source text; every other definition must be
listed in NEW_OR_CHANGED with its reason, and when it has a V1.4 origin (ORIGIN) the lines that differ from it are counted and shown,
so a reviewer reads only those. Every V1.4 definition must be found in V1.5 or be listed in GONE. Made as tests/health/verbatim_v1.py.
USE: python3 -B verbatim_v1.py <V1.4 release_v17_3_2 folder> <V1.5 code/>   (exit 0 = all accounted for)"""
import ast
import difflib
import os
import sys

OLD_FILES = ('feed_v17_3_avail.py',)
TEXT = [('file_sha16', 'sha16')]   # V1.4's sha16 is named file_sha16 (fd_recvp99.sha16 hashes bytes; guard S02: one name, one
#   definition); applied to BOTH texts before comparing, so a definition differs only by more than this rename
NEW_OR_CHANGED = {
    '(docstring)': "each module's docstring (new modules; the entry's keeps V1.4's text and says what V1.5 changed)",
    'RELEASE': "the entry's seal twin folder: V1.4's folder held the twin beside the lane (HERE); V1.5's code/ finds it in "
               "../tree/team/FEED/release_v17_3_2 (FEED_RELEASE_V17 still names another folder)",
    'parse': "new: main's first 4 lines (the options), the same options and defaults, returns the parsed options",
    'refusal': "new: main's two refusals, the same tests in the same order and the same texts, returned instead of printed",
    'streams_of': "new: main's streams line, the same expression",
    'file_sha16': "V1.4's sha16 renamed (guard S02: fd_recvp99.sha16 hashes bytes, one name one definition); the same body",
    'main': "the entry's main, as in V1.4, less its options and refusals (parse, refusal, streams_of in av_l1_settings): the same loop, line for line",
}
ORIGIN = {'file_sha16': 'sha16', 'parse': 'main', 'refusal': 'main', 'streams_of': 'main', 'main': 'main', 'RELEASE': 'RELEASE'}
GONE = {}


def defs(path):
    with open(path, encoding='utf-8') as f:
        src = f.read()
    lines = src.splitlines(); out = {}
    tree = ast.parse(src)
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            out[n.name] = '\n'.join(lines[n.lineno - 1:n.end_lineno])
        elif isinstance(n, ast.ClassDef):
            first = n.body[0].lineno if n.body and isinstance(n.body[0], ast.FunctionDef) else n.lineno + 1
            out[n.name] = '\n'.join(lines[n.lineno - 1:first - 1]).rstrip()            # the class line (and anything before its methods)
            for m in n.body:
                if isinstance(m, ast.FunctionDef):
                    out['%s.%s' % (n.name, m.name)] = '\n'.join(lines[m.lineno - 1:m.end_lineno])
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            t = n.targets[0] if isinstance(n, ast.Assign) else n.target
            if isinstance(t, ast.Name):
                name = t.id
            elif isinstance(t, ast.Tuple):
                name = ','.join(e.id for e in t.elts if isinstance(e, ast.Name))
            elif isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name):
                name = '%s.%s' % (t.value.id, t.attr)
            else:
                continue
            out[name] = '\n'.join(lines[n.lineno - 1:n.end_lineno])
        elif isinstance(n, ast.Expr) and isinstance(getattr(n, 'value', None), ast.Constant) and n is tree.body[0]:
            out['(docstring)'] = '\n'.join(lines[n.lineno - 1:n.end_lineno])
    return out


def norm(text):
    for a, b in TEXT:
        text = text.replace(a, b)
    return text


def strip_comment(text):
    """a trailing comment on a constant's line is not code: compared without it (the comment is shown if it differs)"""
    return '\n'.join(l.split('  #')[0].rstrip() for l in text.splitlines())


def mine(f):
    return f.endswith('.py') and (f.startswith('av_') or f == 'feed_v17_3_avail.py')


def main(old_dir, new_dir):
    old = {}
    for f in OLD_FILES:
        for k, v in defs(os.path.join(old_dir, f)).items():
            old.setdefault(k, []).append((f, norm(v)))
    same, other, bad, used = 0, [], [], set()
    for f in sorted(x for x in os.listdir(new_dir) if mine(x)):
        for name, text in defs(os.path.join(new_dir, f)).items():
            text = norm(text)
            cands = old.get(name, [])
            hit = [of for of, v in cands if v == text] or [of for of, v in cands if strip_comment(v) == strip_comment(text) and name.isupper()]
            if hit and name not in NEW_OR_CHANGED:
                same += 1; used.add((hit[0], name)); continue
            if name in NEW_OR_CHANGED:
                note = ''
                o = ORIGIN.get(name)
                src = old.get(o, []) if o else []
                if src:
                    of, v = src[0]; used.add((of, o))
                    d = [x for x in difflib.unified_diff(v.splitlines(), text.splitlines(), lineterm='', n=0) if x[:1] in '+-' and x[:3] not in ('+++', '---')]
                    note = ' [vs V1.4 %s:%s: %d lines out, %d in]' % (of, o, sum(1 for x in d if x[0] == '-'), sum(1 for x in d if x[0] == '+'))
                    note += ''.join('\n      %s' % x[:160] for x in d[:24])
                for of, _ in cands:
                    used.add((of, name))
                other.append('%s.%s: %s%s' % (f[:-3], name, NEW_OR_CHANGED[name], note))
            else:
                bad.append('%s.%s (V1.4: %s)' % (f[:-3], name, ', '.join(x for x, _ in cands) or 'none'))
    left = sorted('%s:%s' % k for k in ((of, n) for n, vs in old.items() for of, _ in vs)
                  if k not in used and k[1] not in GONE and k[1] != '(docstring)' and not any(k[1] == n2 for _, n2 in used))
    for n, why in GONE.items():
        other.append('(gone) %s: %s' % (n, why))
    print('\n'.join('  ' + x for x in other))
    for b in bad:
        print('NOT VERBATIM ' + b)
    for x in left:
        print('V1.4 DEFINITION NOT FOUND IN V1.5 ' + x)
    bad += left
    print('VERBATIM %s: %d definitions moved as they were, %d new or changed by design (listed), %d unexplained' % (
        'PASS' if not bad else 'FAIL', same, len(other), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
