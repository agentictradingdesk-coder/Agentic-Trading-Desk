"""test_structure_v1.py (news_feed V1.2, LIVE4 31 Oct 2026): the guards of ARCHITECTURE.md section 12.3 that read the code itself (AST),
run by `units` with the feature tests. Static: nothing is imported or run from code/ except to read its text.
  S01 calls go down the layers only (an import of a higher layer fails; the same layer is allowed, a cycle is not)
  S02 one definition: no top-level function, class or constant name defined in two modules of code/
  S03 nothing unused: every function, class and method of code/ is referenced by name in code/ or tests/ (or is an entry: main)
  S04 one import style: no sys.path change or load by path in code/, except the pinned aggregator (another tool's file) in l2_collectors
  S05 the shipped catalog file is byte-equal to catalog_text()
  S06 every module of code/ is in the layer table (a new module must be placed in a layer first)"""
import ast
import os
import sys

TESTS = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(os.path.dirname(TESTS), 'code')
LAYER = {'l0_base': 0, 'l2_readback': 2, 'l2_net': 2, 'l2_collectors': 2, 'news_feed_read': 2, 'l3_rules': 3, 'l4_store': 4,
         'l5_feed': 5, 'news_feed': 5}
ENTRIES = {'main'}


def modules():
    return sorted(n[:-3] for n in os.listdir(CODE) if n.endswith('.py'))


def tree(m):
    with open(os.path.join(CODE, m + '.py'), encoding='utf-8') as f:
        return ast.parse(f.read(), m + '.py')


def own_imports(m):
    out = set()
    for n in ast.walk(tree(m)):
        if isinstance(n, ast.Import):
            out |= {a.name for a in n.names if a.name in LAYER}
        elif isinstance(n, ast.ImportFrom) and n.module in LAYER:
            out.add(n.module)
    return out


def test_S06_every_module_has_a_layer():
    assert set(modules()) == set(LAYER), 'modules without a layer: %s' % sorted(set(modules()) ^ set(LAYER))


def test_S01_calls_go_down_only():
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
            out += [t.id for t in n.targets if isinstance(t, ast.Name)]
    return out


def test_S02_one_definition():
    where = {}
    for m in modules():
        if m == 'news_feed':
            continue                                  # the entry re-exports the public names; it defines only parse_args and main
        for name in top_names(m):
            where.setdefault(name, []).append(m)
    twice = {k: v for k, v in where.items() if len(v) > 1 and k not in ('HERE',)}
    assert not twice, 'defined in two modules: %s' % twice
    entry = [n for n in top_names('news_feed') if n not in ('HERE', '__all__')]
    assert sorted(entry) == ['main', 'parse_args'], entry


def referenced_names():
    names = set()
    for folder in (CODE, TESTS):
        for n in os.listdir(folder):
            if not n.endswith('.py') or n == os.path.basename(__file__):
                continue
            with open(os.path.join(folder, n), encoding='utf-8') as f:
                t = ast.parse(f.read())
            for x in ast.walk(t):
                if isinstance(x, ast.Name):
                    names.add(x.id)
                elif isinstance(x, ast.Attribute):
                    names.add(x.attr)
                elif isinstance(x, ast.ImportFrom):
                    names |= {a.name for a in x.names}
                elif isinstance(x, ast.Constant) and isinstance(x.value, str) and x.value.isidentifier():
                    names.add(x.value)                # names given as text: __all__ and the planted mutants' targets
    return names


def test_S03_nothing_unused():
    used = referenced_names(); unused = []
    for m in modules():
        for n in ast.walk(tree(m)):
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith('__') and n.name not in ENTRIES:
                if n.name not in used:
                    unused.append('%s.%s' % (m, n.name))
    assert not unused, 'defined, never referenced: %s' % unused


def test_S04_one_import_style():
    bad = []
    for m in modules():
        with open(os.path.join(CODE, m + '.py'), encoding='utf-8') as f:
            s = f.read()
        for word in ('sys.path.insert', 'sys.path.append', 'spec_from_file_location', '__import__('):
            if word in s and not (m == 'l2_collectors' and word == 'spec_from_file_location'):
                bad.append((m, word))
    assert not bad, bad


def test_S05_catalog_file_is_catalog_text():
    sys.path.insert(0, CODE)
    import l4_store
    with open(os.path.join(CODE, 'CATALOG_V1.tsv'), encoding='utf-8', newline='') as f:
        assert f.read() == l4_store.catalog_text()
