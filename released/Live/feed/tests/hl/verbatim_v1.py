"""verbatim_v1.py (Live/feed V1.6, LIVE4 31 Oct 2026): the proof that V1.6 MOVED FEED-HL's V1.5 code and did not rewrite it. V1.5's
code is two files: release_v17_1/feed_v17_hl_main.py (the entry) and code/feed_hl_v1.py (the recorder). For every function, method,
class line and constant of V1.6's hl_*.py and feed_v17_hl_main.py in code/:
  VERBATIM     the V1.5 definition of the same name has the same source text;
  SUBSTITUTED  it is the same text once the named substitutions of TEXT are made in V1.5's text (each one listed with its reason:
               the module a name is reached through, the one rename, the literals named once in hl_l0_base); the substitutions it
               needed are printed;
  LISTED       anything else must be in NEW_OR_CHANGED with its reason, and when it has a V1.5 origin (ORIGIN) the lines that differ
               from it are counted and shown, so a reviewer reads only those.
Every V1.5 definition must be found in V1.6 or be listed in GONE. Shaped as tests/avail/verbatim_v1.py (V1.5).
USE: python3 -B verbatim_v1.py <V1.5 release_v17_1 folder> <V1.6 code/>   (exit 0 = all accounted for; ../code/feed_hl_v1.py beside it)"""
import ast
import difflib
import os
import sys

OLD_ENTRY, OLD_REC = 'feed_v17_hl_main.py', 'feed_hl_v1.py'
TEXT = [                                                                     # (V1.5 text, V1.6 text, why): made in V1.5's text only
    ('HL.M.', 'M.', "the signed feed_v2_main, reached as hl_l0_base.M (the same module object) instead of through feed_hl_v1"),
    ('HL.hl_name(', 'hl_name(', 'the same function, imported from hl_l3_coins'),
    ('HL.listed_coins(', 'listed_coins(', 'the same function, imported from hl_l2_inputs'),
    ('HL.main(', 'recorder_main(', "feed_hl_v1.main, renamed in hl_l5_recorder (code/ defines main only in entries, guard S02)"),
    # RENAMED below: STREAMS -> HL_STREAMS in hl_l0_base (the health table hc_l3_table defines STREAMS; code/ defines a name once, S02);
    # hl_l5_recorder imports it as STREAMS, so the methods using it are V1.5's text
    ("'HL1'", 'CONN_NAME', 'hl_l0_base.CONN_NAME, the same text (D-HL2)'),
    ("'hl.lock'", 'LOCK_FILE', 'hl_l0_base.LOCK_FILE, the same text'),
    ("'last_ids_hl.json'", 'IDS_STATE', 'hl_l0_base.IDS_STATE, the same text'),
    ("'hl_coins.json'", 'COINS_STATE', 'hl_l0_base.COINS_STATE, the same text'),
    ('\'{"method":"ping"}\'', 'PING_TEXT', 'hl_l0_base.PING_TEXT, the same text'),
]
RENAMED = {'recorder_main': (OLD_REC, 'main'), 'HL_STREAMS': (OLD_REC, 'STREAMS')}   # V1.6 name: (V1.5 file, V1.5 name); its def line renamed
NEW_OR_CHANGED = {
    '(docstring)': "each module's docstring (new modules; the entry keeps V1.5's text and adds what V1.6 changed)",
    'SIGNED': "the entry's signed folder: V1.5's entry sat in release_v17_1 beside ../code; V1.6's code/ finds the signed library in "
              "../tree/team/FEED/code (FEED_SIGNED_CODE still names another folder), the path made absolute",
    'KEEP_DEFAULT': "the keep-list: the SAME file V1.5 read (tree/team/FEED/release_v17_1/settings/KEEP_ADD_V1.csv); V1.5 named it beside "
                    "its entry (HERE), V1.6's code/ names it from the home (hl_l1_settings, D-HL3)",
    'CONN_NAME': "new: feed_hl_v1's literal 'HL1' (HLRecorder.__init__), named once (D-HL2)",
    'LOCK_FILE': "new: feed_hl_v1's literal 'hl.lock' (main)",
    'IDS_STATE': "new: feed_hl_v1's literal 'last_ids_hl.json' (HLRecorder.__init__)",
    'COINS_STATE': "new: the literal 'hl_coins.json' (feed_hl_v1.main and the entry's main)",
    'MARKS_FILE': "new: the literal 'hl_marks_%s.tsv' (HLRecorder.mark)",
    'MARK_LINE': "new: the marks line format of HLRecorder.mark, the same text",
    'HEALTH_FILE': "new: the literal 'hl_health_%s.jsonl' (HLRecorder.write_health)",
    'PING_TEXT': "new: the literal '{\"method\":\"ping\"}' (HLRecorder._pinger)",
    'write_mark': "new (D-HL4): HLRecorder.mark's body as a store function: self.root -> root, the file name and line from hl_l0_base",
    'append_health': "new (D-HL4): HLRecorder.write_health's file part as a store function: self.root -> root, the file name from hl_l0_base",
    'HLRecorder.mark': "its body moved to hl_l4_store.write_mark, which it calls with self.root",
    'HLRecorder.write_health': "its file part moved to hl_l4_store.append_health, which it calls with self.root; returns h as before",
}
ORIGIN = {'SIGNED': (OLD_ENTRY, 'SIGNED'), 'KEEP_DEFAULT': (OLD_ENTRY, 'KEEP_DEFAULT'), 'write_mark': (OLD_REC, 'HLRecorder.mark'),
          'append_health': (OLD_REC, 'HLRecorder.write_health'), 'HLRecorder.mark': (OLD_REC, 'HLRecorder.mark'),
          'HLRecorder.write_health': (OLD_REC, 'HLRecorder.write_health')}
GONE = {(OLD_REC, 'HERE'): "feed_hl_v1's own folder and its sys.path line: code/'s layers never change sys.path (guard S04); the "
                           "entry sets the path (its HERE is V1.5's entry HERE, verbatim)",
        (OLD_REC, '(docstring)'): "feed_hl_v1's docstring: its facts are in the docstrings of hl_l0_base .. hl_l5_recorder"}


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
    if rename:
        if text.startswith('def '): text = text.replace('def %s(' % rename[0], 'def %s(' % rename[1], 1)
        elif text.startswith(rename[0] + ' = '): text = rename[1] + text[len(rename[0]):]
        used.append(rename[1])
    return text, used


def strip_comment(text):
    """a trailing comment on a constant's line is not code: compared without it"""
    return '\n'.join(l.split('  #')[0].rstrip() for l in text.splitlines())


def mine(f):
    return f.endswith('.py') and (f.startswith('hl_') or f == OLD_ENTRY)


def main(old_dir, new_dir):
    old = {OLD_ENTRY: defs(os.path.join(old_dir, OLD_ENTRY)), OLD_REC: defs(os.path.join(old_dir, '..', 'code', OLD_REC))}
    same, subd, other, bad, used = 0, [], [], [], set()
    for f in sorted(x for x in os.listdir(new_dir) if mine(x)):
        for name, text in defs(os.path.join(new_dir, f)).items():
            if name in RENAMED:
                cands = [(RENAMED[name], old[RENAMED[name][0]].get(RENAMED[name][1]), (RENAMED[name][1], name))]
            else:
                cands = [((of, name), d[name], None) for of, d in sorted(old.items()) if name in d and name != '(docstring)']
            hit = None
            if name not in NEW_OR_CHANGED:
                for key, v, ren in cands:
                    if v is None: continue
                    if v == text or (name.isupper() and strip_comment(v) == strip_comment(text)):
                        hit = (key, []); break
                    s2, u = subst(v, ren)
                    if s2 == text or (name.isupper() and strip_comment(s2) == strip_comment(text)):
                        hit = (key, u); break
            if hit is not None:
                used.add(hit[0])
                if hit[1]: subd.append('%s.%s <- V1.5 %s:%s, substituted: %s' % (f[:-3], name, hit[0][0], hit[0][1], ', '.join(hit[1])))
                else: same += 1
                continue
            if name in NEW_OR_CHANGED:
                note = ''
                o = ORIGIN.get(name)
                if o and o[1] in old[o[0]]:
                    used.add(o)
                    v, _ = subst(old[o[0]][o[1]])
                    d = [x for x in difflib.unified_diff(v.splitlines(), text.splitlines(), lineterm='', n=0) if x[:1] in '+-' and x[:3] not in ('+++', '---')]
                    note = ' [vs V1.5 %s:%s, its substitutions made: %d lines out, %d in]' % (o[0], o[1], sum(1 for x in d if x[0] == '-'), sum(1 for x in d if x[0] == '+'))
                    note += ''.join('\n      %s' % x[:170] for x in d[:24])
                for key, _, _ in cands:
                    if key[1] == name: used.add(key)
                if name == '(docstring)' and f == OLD_ENTRY: used.add((OLD_ENTRY, '(docstring)'))
                other.append('%s.%s: %s%s' % (f[:-3], name, NEW_OR_CHANGED[name], note))
            else:
                bad.append('%s.%s (V1.5: %s)' % (f[:-3], name, ', '.join('%s:%s' % k for k, _, _ in cands) or 'none'))
    left = sorted('%s:%s' % k for k in ((of, n) for of, d in old.items() for n in d) if k not in used and k not in GONE)
    for (of, n), why in sorted(GONE.items()):
        other.append('(gone) %s:%s: %s' % (of, n, why))
    print('  TEXT substitutions (made in V1.5\'s text only):')
    for a, b, why in TEXT:
        print('    %s -> %s: %s' % (a, b, why))
    print('\n'.join('  ' + x for x in subd))
    print('\n'.join('  ' + x for x in other))
    for b in bad:
        print('NOT VERBATIM ' + b)
    for x in left:
        print('V1.5 DEFINITION NOT FOUND IN V1.6 ' + x)
    bad += left
    print('VERBATIM %s: %d definitions moved as they were, %d moved with named substitutions only, %d new or changed by design (listed), '
          '%d unexplained' % ('PASS' if not bad else 'FAIL', same, len(subd), len(other), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
