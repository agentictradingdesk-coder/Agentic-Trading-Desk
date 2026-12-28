"""verbatim_v1.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026): the proof that V1.7 MOVED FEED-A's V1.6 twin code and did not rewrite it.
V1.6's twin is five files of tree/team/FEED/release_v17_2: feed_v17_2_main.py (the service's entry), feed_v17_main.py (the V1_7 twin),
feed_v17_2_refill.py, feed_v17_2_anchor.py, feed_v16_recvhook.py. For every function, method, class line and constant of V1.7's
fa_*.py and feed_v17_2_main.py in code/:
  VERBATIM     the V1.6 definition of the same name has the same source text;
  SUBSTITUTED  it is the same text once the named substitutions of TEXT are made in V1.6's text (each one listed with its reason:
               the module a name was reached through, the one rename, the bounds named once); the substitutions it needed are printed;
  LISTED       anything else must be in NEW_OR_CHANGED with its reason, and when it has a V1.6 origin (ORIGIN) the lines that differ from
               it are counted and shown, so a reviewer reads only those. code/fa_l0_streams.py, the stream registry, is NEW as a whole
               (D-FA1): its definitions are listed by name.
A trailing '# pyright: ignore[rule]' comment of V1.7 (4 lines of fa_l5_recorder: the twin's run-time swaps pyright cannot follow)
is taken off before comparing and the definitions carrying one are printed.
Every V1.6 definition must be found in V1.7 or be listed in GONE. Shaped as tests/hl/verbatim_v1.py (V1.6).
USE: python3 -B verbatim_v1.py <V1.6 release_v17_2 folder> <V1.7 code/>   (exit 0 = all accounted for)"""
import ast
import difflib
import os
import re
import sys

ENTRY, TWIN17, REFILL, ANCHOR, HOOK = 'feed_v17_2_main.py', 'feed_v17_main.py', 'feed_v17_2_refill.py', 'feed_v17_2_anchor.py', 'feed_v16_recvhook.py'
OLD_FILES = (ENTRY, TWIN17, REFILL, ANCHOR, HOOK)
REGISTRY = 'fa_l0_streams.py'
TEXT = [                                                                     # (V1.6 text, V1.7 text, why): made in V1.6's text only
    ('RH.RecvHook(', 'RecvHook(', 'the same class, imported from fa_l4_store (V1.6: through feed_v16_recvhook as RH)'),
    ('RH.router_v16(', 'router_v16(', 'the same function, imported from fa_l3_router'),
    ('class RecorderV172(T17.RecorderV17):', 'class RecorderV172(RecorderV17):', 'the same base class, in the same module now (V1.6: feed_v17_main as T17)'),
    ('T17.RecorderV17.', 'RecorderV17.', 'the same class, in the same module now'),
    ('RF.LaneV172', 'LaneV172', 'the same class, imported from fa_l3_refill (V1.6: feed_v17_2_refill as RF)'),
    ('RF.AggFillV172', 'AggFillV172', 'the same class, imported from fa_l3_refill'),
    ('RF.KlineFill(', 'KlineFill(', 'the same class, imported from fa_l3_refill'),
    ('AN.reanchor(self)', 'reanchor(self)', 'the same function, imported from fa_l3_router (V1.6: feed_v17_2_anchor as AN)'),
    ('T17.PU.', 'PU.', 'fd_pulse imported as PU (V1.6 reached feed_v16_pulse, the same bytes, through T17.PU)'),
    ('T17.PROCESS', 'PROCESS', "fa_l0_base.PROCESS, V1.6's feed_v17_main.PROCESS verbatim"),
    ('1300 <= RecorderV172.fill_ceil <= 1800', 'FILL_CEIL_LO <= RecorderV172.fill_ceil <= FILL_CEIL_HI', 'fa_l1_settings: the bounds named once, the same values'),
]
RENAMED = {'twin_main': (ENTRY, 'main')}                                     # V1.7 name: (V1.6 file, V1.6 name); its def line renamed
NEW_OR_CHANGED = {
    '(docstring)': "each new module's docstring; the entry keeps V1.6's text and adds what V1.7 changed",
    'SIGNED_LIB': "the entry's signed folder: V1.6's feed_v17_main sat in release_v17_2 beside ../code (FEED_SIGNED_CODE, default ../code); "
                  "V1.7's code/ finds the signed library in ../tree/team/FEED/code (FEED_SIGNED_CODE still names another folder), made "
                  "absolute (as FEED-HL's entry, V1.6); a new name because feed_v17_hl_main defines SIGNED (guard S02)",
    'main': "the entry's main: twin_main(argv) (V1.6's main moved to fa_l5_recorder as twin_main, verbatim but the bounds)",
    'EVENT_COL': "the stream registry's event_col() (D-FA2): the same 11 entries as V1.6's literal (tests/fa/test_fa_gaps_v1.py G1, "
                 "test_registry_v1.py T5 against the 3 copies in tree/)",
    'FILL_CEIL_LO,FILL_CEIL_HI': "new: twin_main's literals 1300 and 1800, named once (fa_l1_settings)",
}
ORIGIN = {'SIGNED_LIB': (TWIN17, 'SIGNED'), 'main': (ENTRY, 'main'), 'EVENT_COL': (HOOK, 'EVENT_COL'), '(docstring)': (ENTRY, '(docstring)')}
GONE = {(TWIN17, 'HERE'): "feed_v17_main's own folder and its sys.path line: code/'s layers never change sys.path (guard S04); the entry's "
                          "HERE is V1.6's entry HERE, verbatim",
        (TWIN17, 'SIGNED'): 'the entry\'s SIGNED_LIB (listed above, with its lines)',
        (TWIN17, 'main'): "the V1_7 twin's own entry (M.Recorder = RecorderV17; M.main): not run by the service (the V1_7_2 entry was); "
                          "release_v17_1/feed_v17_main.py keeps it for its suites",
        (ENTRY, 'RELEASE'): 'the folder of feed_v17_main (FEED_RELEASE_V17): the twin is code/fa_l5_recorder now, nothing to find',
        (ENTRY, 'M'): "T17.M, the signed feed_v2_main: imported by fa_l0_base as M (the same module object)",
        (TWIN17, '(docstring)'): "feed_v17_main's docstring: its facts are in fa_l5_recorder's",
        (REFILL, '(docstring)'): "feed_v17_2_refill's docstring: in fa_l3_refill's",
        (ANCHOR, '(docstring)'): "feed_v17_2_anchor's docstring: in fa_l2_inputs' and fa_l3_router's",
        (HOOK, '(docstring)'): "feed_v16_recvhook's docstring: in fa_l4_store's and fa_l3_router's"}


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
                elif isinstance(m, ast.Assign) and m.lineno > first:                      # a class attribute after the methods (flush = tick)
                    out['%s.%s' % (n.name, ','.join(t.id for t in m.targets if isinstance(t, ast.Name)))] = '\n'.join(lines[m.lineno - 1:m.end_lineno]).strip()
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            t = n.targets[0] if isinstance(n, ast.Assign) else n.target
            if isinstance(t, ast.Name):
                name = t.id
            elif isinstance(t, ast.Tuple):
                name = ','.join(e.id for e in t.elts if isinstance(e, ast.Name))
            else:
                continue
            out[name] = '\n'.join(lines[n.lineno - 1:n.end_lineno])
        elif isinstance(n, ast.Expr) and isinstance(getattr(n, 'value', None), ast.Constant) and n is tree.body[0]:
            out['(docstring)'] = '\n'.join(lines[n.lineno - 1:n.end_lineno])
    return out


def subst(text, rename=None):
    used = []
    for a, b, _ in TEXT:
        if a in text:
            text = text.replace(a, b); used.append(b)
    if rename and text.startswith('def '):
        text = text.replace('def %s(' % rename[0], 'def %s(' % rename[1], 1); used.append(rename[1])
    return text, used


PYRIGHT = re.compile(r'  # pyright: ignore\[\w+\](  \(.*\))?$')


def strip_pyright(text):
    """V1.7's pyright ignore comments (the type checker told about a run-time swap; guard S07) are not code: taken off before comparing"""
    return '\n'.join(PYRIGHT.sub('', l) for l in text.splitlines())


def strip_comment(text):
    """a trailing comment on a constant's line is not code: compared without it"""
    return '\n'.join(l.split('  #')[0].rstrip() for l in text.splitlines())


def mine(f):
    return f.endswith('.py') and (f.startswith('fa_') or f == ENTRY)


def main(old_dir, new_dir):
    old = {f: defs(os.path.join(old_dir, f)) for f in OLD_FILES}
    same, subd, other, bad, used = 0, [], [], [], set()
    registry, typed = [], []
    for f in sorted(x for x in os.listdir(new_dir) if mine(x)):
        for name, text in defs(os.path.join(new_dir, f)).items():
            if PYRIGHT.search(text) or any(PYRIGHT.search(l) for l in text.splitlines()):
                typed.append('%s.%s' % (f[:-3], name)); text = strip_pyright(text)
            if f == REGISTRY:
                registry.append(name); continue
            if name in RENAMED:
                cands = [(RENAMED[name], old[RENAMED[name][0]].get(RENAMED[name][1]), (RENAMED[name][1], name))]
            else:
                cands = [((of, name), d[name], None) for of, d in sorted(old.items()) if name in d and name != '(docstring)']
            hit = None
            if name not in NEW_OR_CHANGED:
                for key, v, ren in cands:
                    if v is None: continue
                    if v == text or (name.replace(',', '').isupper() and strip_comment(v) == strip_comment(text)):
                        hit = (key, []); break
                    s2, u = subst(v, ren)
                    if s2 == text or (name.replace(',', '').isupper() and strip_comment(s2) == strip_comment(text)):
                        hit = (key, u); break
            if hit is not None:
                used.add(hit[0])
                if hit[1]: subd.append('%s.%s <- V1.6 %s:%s, substituted: %s' % (f[:-3], name, hit[0][0], hit[0][1], ', '.join(hit[1])))
                else: same += 1
                continue
            if name in NEW_OR_CHANGED:
                note = ''
                o = ORIGIN.get(name) if (name != '(docstring)' or f == ENTRY) else None
                if o and o[1] in old[o[0]]:
                    used.add(o)
                    v, _ = subst(old[o[0]][o[1]])
                    d = [x for x in difflib.unified_diff(v.splitlines(), text.splitlines(), lineterm='', n=0) if x[:1] in '+-' and x[:3] not in ('+++', '---')]
                    note = ' [vs V1.6 %s:%s, its substitutions made: %d lines out, %d in]' % (o[0], o[1], sum(1 for x in d if x[0] == '-'), sum(1 for x in d if x[0] == '+'))
                    note += ''.join('\n      %s' % x[:170] for x in d[:24])
                for key, _, _ in cands:
                    if key[1] == name: used.add(key)
                other.append('%s.%s: %s%s' % (f[:-3], name, NEW_OR_CHANGED[name], note))
            else:
                bad.append('%s.%s (V1.6: %s)' % (f[:-3], name, ', '.join('%s:%s' % k for k, _, _ in cands) or 'none'))
    if registry:
        other.append('fa_l0_streams: NEW, the stream registry (D-FA1; every value equal to its copies: tests/fa/test_registry_v1.py): %d '
                     'definitions: %s' % (len(registry), ', '.join(registry)))
    left = sorted('%s:%s' % k for k in ((of, n) for of, d in old.items() for n in d) if k not in used and k not in GONE)
    for (of, n), why in sorted(GONE.items()):
        other.append('(gone) %s:%s: %s' % (of, n, why))
    print('  TEXT substitutions (made in V1.6\'s text only):')
    for a, b, why in TEXT:
        print('    %s -> %s: %s' % (a, b, why))
    print('  PYRIGHT ignore comments taken off before comparing (no code in them): %s' % (', '.join(typed) or '-'))
    print('\n'.join('  ' + x for x in subd))
    print('\n'.join('  ' + x for x in other))
    for b in bad:
        print('NOT VERBATIM ' + b)
    for x in left:
        print('V1.6 DEFINITION NOT FOUND IN V1.7 ' + x)
    bad += left
    print('VERBATIM %s: %d definitions moved as they were, %d moved with named substitutions only, %d new or changed by design (listed), '
          '%d unexplained' % ('PASS' if not bad else 'FAIL', same, len(subd), len(other), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
