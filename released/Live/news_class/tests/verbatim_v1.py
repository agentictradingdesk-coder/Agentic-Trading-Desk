"""verbatim_v1.py (Live/news_class V1.2, LIVE4 31 Oct 2026): the proof that V1.2 MOVED V1.1's code and did not rewrite it. For every
function, class and constant of the new code/, the V1.1 definition of the same name (or its V1.1 name, RENAMED below) must have the same
source text once the declared name changes are applied; every other definition must be listed in NEW_OR_CHANGED with its reason.
USE: python3 -B verbatim_v1.py <V1.1 folder with news_class.py> <V1.2 code/>   (exit 0 = every definition accounted for)"""
import ast
import os
import sys

RENAMED = {'FAMILY_CODE': '_FAM', 'sort_rows': '_sorted', 'default_settings': '_default_settings', 'write_whole': '_whole'}
TEXT = [('NC._sorted(', 'sort_rows('), ('NC.dt.', 'dt.'), ('NC.', ''), ('H.rosters(', 'rosters('), ('H.calendar_rows(', 'calendar_rows('),
        ('_FAM', 'FAMILY_CODE'), ('_sorted(', 'sort_rows('), ('_default_settings()', 'default_settings()'), ('_whole(', 'write_whole(')]   # V1.1 -> V1.2 names, on the V1.1 text only
NEW_OR_CHANGED = {
    'CODE_DIR': 'new: the code folder (one definition of the paths)', 'HOME_DIR': 'new: the home folder',
    'RULES_DEFAULT': 'V1.1 HOME-relative; V1.2 CODE_DIR-relative (the same file next to the code)',
    'COINS_DEFAULT': 'V1.1 HOME-relative; V1.2 CODE_DIR-relative (the same file next to the code)',
    'READER_HOME': "V1.1 in history_run_v1 and news_class_run_v1, relative to tree/; V1.2 one definition, the home's tree/",
    'FEED_READER_HOME': "V1.1 FEED_HOME (news_feed V1.1's folder); V1.2 news_feed V1.2's code/ copy in tree/",
    'sha16_file': "V1.1 gold_draw_v1._sha16 (same digest), closes its file", 'code_sha16': 'new: one code identity (D2)',
    'write_whole': 'V1.1 news_class_live._whole plus a docstring',
    'Settings': 'V1.1 an empty class; V1.2 the same class with its fields named and typed (D3)',
    'write_table': 'V1.1 write_class_csv body with the columns and the delimiter as arguments (and gold_draw_v1._write)',
    'write_class_csv': 'V1.1 body now write_table(path, CLASS_COLUMNS, rows)',
    'write_manifest': 'the same json through write_whole; code_sha16 (D2)',
    'sealed_class_files': 'V1.1 gold_draw_v1.items, its reading half', 'class_rows_text': 'V1.1 gold_draw_v1.items, its row reading',
    'gold_items': 'V1.1 gold_draw_v1.items, its counting half (the same lines)', 'draw_rows': 'V1.1 gold_draw_v1.draw, its drawing half (the same lines)',
    'draw': 'V1.1 gold_draw_v1.draw, its reading and writing half', 'main': 'entries: V1.1 text with the names of the layers (see the per-file list)',
    'chunk_job': 'V1.1 text with the names of the layers', 'LiveProcess': 'V1.1 text with the names of the layers',
    '_rows': 'V1.1 body; its return is typed (tuple[Any, Any]) for pyright',
    'MUTANT': 'two of them (nc_l3_classify, nc_l3_gold) as in V1.1 (news_class, gold_draw_v1); adapters_v1 keeps its own',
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
        if not f.endswith('.py') or f == 'news_class.py':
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
