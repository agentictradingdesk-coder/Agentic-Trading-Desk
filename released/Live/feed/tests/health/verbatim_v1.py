"""verbatim_v1.py (Live/feed V1.4, LIVE4 V71 31 Oct 2026): the proof that V1.4 MOVED the health's V1.3 code and did not rewrite it. For
every function, constant and class of the health modules in code/ (hc_*.py and the entry feed_v17_1_health_main.py), and for a class
every method one by one, the V1.3 definition of the same name in release_v17_1_1 (feed_v16_health_proc.py, feed_v17_1_health.py,
feed_v17_1_health_main.py) must have the same source text; every other definition must be listed in NEW_OR_CHANGED with its reason,
and when it has a V1.3 origin (ORIGIN) the lines that differ from it are counted and shown, so a reviewer reads only those. Every V1.3
definition must be found in V1.4 or be listed in GONE. fd_pulse.py and fd_recvp99.py are not read here: guard S08 proves them
byte-equal to the recorders' copies (and so to V1.3's feed_v16_pulse.py and feed_v16_recvp99.py).
USE: python3 -B verbatim_v1.py <V1.3 release_v17_1_1 folder> <V1.4 code/>   (exit 0 = all accounted for)"""
import ast
import difflib
import os
import sys

OLD_FILES = ('feed_v16_health_proc.py', 'feed_v17_1_health.py', 'feed_v17_1_health_main.py')
TEXT = [('H.GREEN', 'GREEN'), ('H.AMBER', 'AMBER'), ('H.RED', 'RED'), ('H.NAMES', 'NAMES')]   # the levels: L0's names (V1.3 read them
#   through the table module H); applied to BOTH texts before comparing, so a definition differs only by more than this rename
NEW_OR_CHANGED = {
    '(docstring)': "each module's docstring (new modules; the entry's says what V1.4 changed)",
    'PROC_LIMITS_S': "typed for pyright (dict[str | None, tuple[int, int]]: process_level asks it with name None); the same value",
    'CODE_DIR': "new: the folder of code/ (the code identity's input, D2)",
    'code_sha16': "new: the code identity D2 (sha256 over code/*.py in name order); V1.3 hashed RELEASE_V1_7_1_1.tsv, a stale pin list",
    'disk_free_gb': "new: Health.cycle's two lines that read a disk (V1.3: inside cycle), the same lines in a function of L2",
    'write_alert': "Health._alert's body as a function of L4 (out_dir in place of self.out); the same lines",
    'write_now': "Health.cycle's last write (HEALTH_NOW.json) as a function of L4; the same line",
    'Health.cycle': "V1.3's cycle; the disk read, the alert line and the HEALTH_NOW write call L2's and L4's functions; 2 asserts and 1 "
                    "local (p99) typed for pyright: the same values on every path (the equality gate)",
    'Health._track': "V1.3's _track; the alert line is L4's write_alert(self.out, ...) in place of self._alert(...)",
    'build': "the identity is code_sha16() (D2) in place of the release index's sha16; the clock is L2's measure_clock",
    'HERE': "the entry's own folder (kept); the entry's sys.path line kept",
    'DISKS': "now hc_l1_settings.py's (the V1.0 patch of PATCHES_V1.json, the same lines); the entry imports it",
    '_FD': "now hc_l1_settings.py's (the same line)",
}
ORIGIN = {'Health.cycle': 'Health.cycle', 'Health._track': 'Health._track', 'build': 'build', 'write_alert': 'Health._alert',
          'PROC_LIMITS_S': 'PROC_LIMITS_S'}
GONE = {'HP.H': "V1.3's run-time swap of the table (the entry's `HP.H = H1`): V1.4 has one table, hc_l3_table, imported as H",
        'Health._alert': "moved to L4 as write_alert",
        'H': "feed_v16_health_proc's import of the V1.6 table; V1.4's process imports hc_l3_table as H (one table)"}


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
    return f.endswith('.py') and (f.startswith('hc_') or f == 'feed_v17_1_health_main.py')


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
                    note = ' [vs V1.3 %s:%s: %d lines out, %d in]' % (of, o, sum(1 for x in d if x[0] == '-'), sum(1 for x in d if x[0] == '+'))
                    note += ''.join('\n      %s' % x[:160] for x in d[:24])
                for of, _ in cands:
                    used.add((of, name))
                other.append('%s.%s: %s%s' % (f[:-3], name, NEW_OR_CHANGED[name], note))
            else:
                bad.append('%s.%s (V1.3: %s)' % (f[:-3], name, ', '.join(x for x, _ in cands) or 'none'))
    left = sorted('%s:%s' % k for k in ((of, n) for n, vs in old.items() for of, _ in vs)
                  if k not in used and k[1] not in GONE and k[1] != '(docstring)' and not any(k[1] == n2 for _, n2 in used))
    for n, why in GONE.items():
        other.append('(gone) %s: %s' % (n, why))
    print('\n'.join('  ' + x for x in other))
    for b in bad:
        print('NOT VERBATIM ' + b)
    for x in left:
        print('V1.3 DEFINITION NOT FOUND IN V1.4 ' + x)
    bad += left
    print('VERBATIM %s: %d definitions moved as they were, %d new or changed by design (listed), %d unexplained' % (
        'PASS' if not bad else 'FAIL', same, len(other), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
