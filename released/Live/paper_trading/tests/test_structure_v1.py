"""test_structure_v1.py (Live/paper_trading V1.0, a LIVE4 helper, 1 Nov 2026; adapted from Live/feed V1.7's guard of the same name): the
guards of ARCHITECTURE.md 12.3 that read code/ itself (AST and text), run by `units`. Nothing is imported or run from code/.
  S01 imports go down the layers only (the same layer is allowed, a cycle is not)
  S02 one definition: no top-level name defined in two modules (named exceptions: none)
  S03 nothing unused: every function, class and method of code/ is referenced by name in code/ or tests/ (or is the entry's main)
  S04 one import style: no load by path in code/ (spec_from_file_location, importlib, __import__, import *), no sys.path change
  S05 every module carries the prefix pt_
  S06 every module of code/ is in the layer table (a new module is placed in a layer first)
  S07 the dev repo name and machine paths: none in code/ (the home-wide scan is tests/test_paths_v1.py)
  S08 the pyright receipt docs/receipts/PYRIGHT_code.txt names every module of code/ with its sha16 as it is now and ends 0 errors"""
import ast
import os

TESTS = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(TESTS)
CODE = os.path.join(HOME, 'code')
LAYER = {'pt_l0_base': 0, 'pt_l0_metrics': 0, 'pt_l1_settings': 1, 'pt_l2_inputs': 2, 'pt_l3_fills': 3, 'pt_l3_rules': 3,
         'pt_l4_ledger': 4, 'pt_l4_track': 4, 'pt_l5_engine': 5,
         'pt_l1_decisions_v2': 1, 'pt_l1_cases_v2': 1, 'pt_l2_research_v2': 2, 'pt_l3_units_v2': 3, 'pt_l3_case_v2': 3, 'pt_l5_referee_v2': 5, 'pt_l0_tables_v2': 0}   # V2_0 (REPLAY; pt_l0_tables_v2 REPLAY2)
ENTRIES = {'pt_l5_engine', 'pt_l5_referee_v2', 'pt_l1_cases_v2'}
PREFIX = 'pt_'


def modules():
    return sorted(n[:-3] for n in os.listdir(CODE) if n.endswith('.py'))


def text(m):
    with open(os.path.join(CODE, m + '.py'), encoding='utf-8') as f:
        return f.read()


def tree(m):
    return ast.parse(text(m), m + '.py')


def own_imports(m):
    out = set()
    for n in ast.walk(tree(m)):
        if isinstance(n, ast.Import):
            out |= {a.name for a in n.names if a.name in LAYER}
        elif isinstance(n, ast.ImportFrom) and n.module in LAYER:
            out.add(n.module)
    return out


def test_S06_every_module_has_a_layer():
    assert set(modules()) == set(LAYER), sorted(set(modules()) ^ set(LAYER))


def test_S01_imports_go_down_only():
    bad = [(m, i) for m in modules() for i in own_imports(m) if LAYER[i] > LAYER[m]]
    assert not bad, 'upward imports: %s' % bad
    seen, stack = set(), []

    def visit(m):
        assert m not in stack, 'import cycle: %s' % (stack + [m])
        if m in seen:
            return
        stack.append(m)
        for i in own_imports(m):
            visit(i)
        stack.pop(); seen.add(m)
    for m in modules():
        visit(m)


def top_names(m):
    out = []
    for n in tree(m).body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            out.append(n.name)
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                out += [t.id] if isinstance(t, ast.Name) else [e.id for e in getattr(t, 'elts', []) if isinstance(e, ast.Name)]
    return out


def test_S02_one_definition():
    where = {}
    for m in modules():
        for name in top_names(m):
            where.setdefault(name, []).append(m)
    twice = {k: v for k, v in where.items() if len(v) > 1 and not (k == 'main' and set(v) <= ENTRIES)}   # V2_0: each entry has its main
    assert not twice, 'defined in two modules: %s' % twice


def referenced_names():
    names = set()
    for root in (CODE, TESTS):
        for d, _, fs in os.walk(root):
            for n in fs:
                if not n.endswith('.py') or os.path.join(d, n) == os.path.abspath(__file__):
                    continue
                with open(os.path.join(d, n), encoding='utf-8') as f:
                    t = ast.parse(f.read())
                for x in ast.walk(t):
                    if isinstance(x, ast.Name):
                        names.add(x.id)
                    elif isinstance(x, ast.Attribute):
                        names.add(x.attr)
                    elif isinstance(x, ast.ImportFrom):
                        names |= {a.name for a in x.names}
                    elif isinstance(x, ast.Constant) and isinstance(x.value, str) and x.value.isidentifier():
                        names.add(x.value)
    return names


def test_S03_nothing_unused():
    used = referenced_names(); unused = []
    for m in modules():
        for n in ast.walk(tree(m)):
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith('__') and not (n.name == 'main' and m in ENTRIES):
                if n.name not in used:
                    unused.append('%s.%s' % (m, n.name))
    assert not unused, 'defined, never referenced: %s' % unused


# the one load by path allowed in code/: the lab's one fill, pinned by sha256 (STRATEGY 22 Nov 2026: "the engine imports fill_v2.fill by
# pinned path and sha256 (no copy)"); only inside this function of this module, and only with its import line
PATH_LOAD_ALLOWED = {'pt_l5_referee_v2': 'load_fill'}


def _without_allowed(m, s):
    fn = PATH_LOAD_ALLOWED.get(m)
    if not fn:
        return s
    for n in ast.parse(s).body:
        if isinstance(n, ast.FunctionDef) and n.name == fn:
            s = s.replace(ast.get_source_segment(s, n) or '', '')
    return s.replace('import importlib.util\n', '', 1)


def test_S04_one_import_style():
    bad = []
    for m in modules():
        s = _without_allowed(m, text(m))
        for word in ('spec_from_file_location', 'importlib', '__import__(', 'import *', 'sys.path.insert', 'sys.path.append'):
            if word in s:
                bad.append((m, word))
    assert not bad, bad


def test_S05_prefix():
    assert all(m.startswith(PREFIX) for m in modules()), [m for m in modules() if not m.startswith(PREFIX)]


def test_S07_no_machine_path_or_dev_repo_name_in_code():
    repo = 'TradingPlatform' + '_repo'
    bad = [(m, w) for m in modules() for w in (repo, '/' + 'Users/', '/' + 'Volumes/', 'expanduser(') if w in text(m)]
    assert not bad, bad


RECEIPT = os.path.join(HOME, 'docs', 'receipts', 'PYRIGHT_code.txt')


def test_S08_pyright_receipt_is_current():
    import hashlib
    assert os.path.exists(RECEIPT), 'no pyright receipt: %s' % RECEIPT
    text = open(RECEIPT, encoding='utf-8').read()
    assert '0 errors' in text.splitlines()[-1], 'the receipt does not end with 0 errors'
    for m in modules():
        sha = hashlib.sha256(open(os.path.join(CODE, m + '.py'), 'rb').read()).hexdigest()[:16]
        assert '%s.py %s' % (m, sha) in text, '%s.py is not in the receipt with its sha16 %s (re-run pyright, rewrite the receipt)' % (m, sha)
