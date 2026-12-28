"""Guard of the agent files (input_health LIVE_INPUT_HEALTH_V0_2, LIVE4, 6 Nov 2026; REGISTER.tsv IH08).
Every file named in REGISTER.tsv (files, py, test) and DATA_DICTIONARY.tsv (source) exists in the home, and every name after ':'
(dotted parts) appears as a whole word in that file; TOOL.json parses and names the edition of input_health.sh. Reads only the home."""
import json, os, re, sys, unittest
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _rows(name):
    lines = [l for l in open(os.path.join(HOME, name), encoding='utf-8').read().splitlines() if l and not l.startswith('#')]
    head = lines[0].split('\t')
    out = []
    for i, l in enumerate(lines[1:], 2):
        f = l.split('\t')
        if len(f) == len(head) - 1:
            f.append('')                           # an empty last column (read_by, never) may lose its trailing tab
        if len(f) != len(head):
            raise AssertionError('%s line %d: %d columns, need %d' % (name, i, len(f), len(head)))
        out.append(dict(zip(head, f)))
    return out


def _check_ref(ref, where):
    ref = ref.strip()
    if not ref:
        return []
    path, _, names = ref.partition(':')
    p = os.path.join(HOME, path)
    if not os.path.isfile(p):
        return ['%s: no file %s' % (where, path)]
    if not names:
        return []
    text = open(p, encoding='utf-8').read()
    return ['%s: %s has no %s' % (where, path, n) for n in names.split('.') if not re.search(r'\b%s\b' % re.escape(n), text)]


def check_register():
    bad = []
    for r in _rows('REGISTER.tsv'):
        for col in ('files', 'py', 'test'):
            for ref in r[col].split(';'):
                bad += _check_ref(ref, '%s %s' % (r['id'], col))
    return bad


def check_dictionary():
    bad = []
    for r in _rows('DATA_DICTIONARY.tsv'):
        for ref in r['source'].split(';'):
            bad += _check_ref(ref, 'DATA_DICTIONARY %s %s' % (r['file'], r['field']))
    return bad


class Register(unittest.TestCase):
    def test_register_names_exist(self):
        self.assertEqual(check_register(), [])

    def test_dictionary_sources_exist(self):
        self.assertEqual(check_dictionary(), [])

    def test_strategy_card_row(self):              # the row the strategy layer needs (T2A)
        self.assertTrue(any(r['i_want_to'] == "add a strategy's health card" for r in _rows('REGISTER.tsv')))

    def test_tool_json_edition(self):
        v = re.search(r'^VERSION=(\S+)$', open(os.path.join(HOME, 'input_health.sh')).read(), re.M).group(1)
        t = json.load(open(os.path.join(HOME, 'TOOL.json'), encoding='utf-8'))
        self.assertEqual(t['edition'], v)
        for page in ('README.md', 'TOOL_CARD.md'):
            self.assertIn(v, open(os.path.join(HOME, page), encoding='utf-8').read(), page)

    def test_planted_bad_name_is_caught(self):     # the guard itself can fail
        self.assertTrue(_check_ref('code/health_core.py:NoSuchName', 'planted'))
        self.assertTrue(_check_ref('code/no_such_file.py', 'planted'))


if __name__ == '__main__':
    sys.exit(0 if unittest.main(exit=False).result.wasSuccessful() else 1)
