"""verbatim_v1.py (Live/feed_refill V1.2, LIVE4 31 Oct 2026): the proof that V1.2 MOVED V1.1's code and did not rewrite it. For every
function, class and constant of the new code/, the V1.1 definition of the same name (or its V1.1 name, RENAMED below) must have the same
source text once the declared name changes are applied; every other definition must be listed in NEW_OR_CHANGED with its reason.
USE: python3 -B verbatim_v1.py <V1.1 folder with the two runners> <V1.2 code/>   (exit 0 = every definition accounted for)"""
import ast
import os
import sys

RENAMED = {'TRADE_COLS': 'COLS', 'AGG_COLS': 'COLS'}
TEXT = [('V.check_out(', 'check_out('), ('V.day_start_ns(', 'day_start_ns('), ('V.load(V.REFILL_LIB, V.REFILL_PIN)', 'load(REFILL_LIB, REFILL_PIN)'),
        ('V.dec_plain(', 'dec_plain('), ('V.load(V.GATE_LIB)', 'load(GATE_LIB)'), ('V.gated_opener(', 'gated_opener('), ('V.pick(', 'pick('),
        ('V.sha16(', 'sha16('), ('V.REFILL_PIN', 'REFILL_PIN')]   # V1.1 -> V1.2 names, on the V1.1 text only
NEW_OR_CHANGED = {
    'CODE_DIR': 'new: the code folder', 'HOME_DIR': 'new: the home folder', 'FEED': "new: the recorder's copies in tree/",
    'REFILL_LIB': "V1.1 relative to the dev tree's team/FEED; V1.2 the copy in tree/ (the same pin)", 'GATE_LIB': 'the same: the copy in tree/',
    'code_sha16': 'new: one code identity (D2)', 'REFILL_PIN': 'the same pin 15699ac599a971e2 (it shares its line with REFILL_LIB)', 'TRADE_COLS': "V1.1 the trade runner's COLS (renamed: two COLS in one module)",
    'AGG_COLS': "V1.1 the aggTrade runner's COLS (renamed)",
    'load': 'V1.1 body; a None guard on the spec for pyright (a .py path always has one)',
    'parquet_writer': "V1.1 the trade runner's parquet_writer with the columns and the folder as arguments (and the aggTrade runner's writer)",
    'write_report': "new: the two runners' report write (the same lines)",
    'run': 'entries: V1.1 text with the layers\' names; setattr for the library\'s dec (typed), write_report, the report\'s code adds code_sha16 (D2)',
    'main': 'V1.1 text', '__all__': "new: the runners' public names (the tests read them)",
}


def defs(path):
    t = ast.parse(open(path, encoding='utf-8').read())
    lines = open(path, encoding='utf-8').read().splitlines()
    out = {}
    for n in t.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            name = n.name
        elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
            name = n.targets[0].id
        else:
            continue
        out[name] = '\n'.join(lines[n.lineno - 1:n.end_lineno])
    return out


def norm(text):
    for a, b in TEXT:
        text = text.replace(a, b)
    return text


def main(old_dir, new_dir):
    old = {}
    for f in sorted(os.listdir(old_dir)):
        if f.endswith('.py') and not f.startswith('test_'):
            for k, v in defs(os.path.join(old_dir, f)).items():
                old.setdefault(k, []).append((f, v))
    same, other, bad = 0, [], []
    for f in sorted(os.listdir(new_dir)):
        if not f.endswith('.py'):
            continue
        for name, text in defs(os.path.join(new_dir, f)).items():
            cands = old.get(RENAMED.get(name, name), [])
            if any(norm(v) == text for _, v in cands):
                same += 1
            elif name in NEW_OR_CHANGED:
                other.append('%s.%s: %s' % (f[:-3], name, NEW_OR_CHANGED[name]))
            else:
                bad.append('%s.%s (V1.1: %s)' % (f[:-3], name, ', '.join(x for x, _ in cands) or 'none'))
    print('\n'.join('  ' + x for x in other))
    for b in bad:
        print('NOT VERBATIM ' + b)
    print('VERBATIM %s: %d definitions moved as they were, %d new or changed by design (listed), %d unexplained' % (
        'PASS' if not bad else 'FAIL', same, len(other), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
