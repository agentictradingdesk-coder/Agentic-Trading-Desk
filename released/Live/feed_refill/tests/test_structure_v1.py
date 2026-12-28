"""test_structure_v1.py (feed_refill V1.2, LIVE4 31 Oct 2026): the guards of ARCHITECTURE.md section 12.3 that read the code itself (AST
and text), run by `units` with the feature tests. Nothing is imported or run from code/ (its text is read).
  S01 imports go down the layers only (the same layer is allowed, a cycle is not)
  S02 one definition: no top-level name defined in two modules (named exceptions: each entry's main, each module's MUTANT switches)
  S03 nothing unused: every function, class and method of code/ is referenced by name in code/ or tests/ (or is an entry's main)
  S04 one import style: no sys.path change in code/; the only load by path is fr_l2_inputs.load (the pinned signed library and the gate
      from tree/)
  S05 never inside the live feed: no module names the recorder's live tree or sealed/ as a place to write (FORBIDDEN is the one list)
  S06 every module of code/ is in the layer table (a new module is placed in a layer first)"""
import ast
import os

TESTS = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(os.path.dirname(TESTS), 'code')
LAYER = {'fr_l0_base': 0, 'fr_l2_inputs': 2, 'fr_l3_rules': 3, 'fr_l4_store': 4, 'run_vision_refill_v1': 5, 'run_vision_aggrefill_v1': 5}
ENTRIES = {'run_vision_refill_v1', 'run_vision_aggrefill_v1'}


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
    assert set(modules()) == set(LAYER), 'modules without a layer: %s' % sorted(set(modules()) ^ set(LAYER))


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
            out += [t.id for t in n.targets if isinstance(t, ast.Name)]
    return out


def test_S02_one_definition():
    where = {}
    for m in modules():
        for name in top_names(m):
            where.setdefault(name, []).append(m)
    allowed = {'main': ENTRIES, 'run': ENTRIES, '__all__': ENTRIES}
    twice = {k: v for k, v in where.items() if len(v) > 1 and not (k in allowed and set(v) <= allowed[k])}
    assert not twice, 'defined in two modules: %s' % twice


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
                    names.add(x.value)                # names given as text: __all__
    return names


def test_S03_nothing_unused():
    used = referenced_names(); unused = []
    for m in modules():
        for n in ast.walk(tree(m)):
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith('__') and not (n.name == 'main' and m in ENTRIES):
                if n.name not in used:
                    unused.append('%s.%s' % (m, n.name))
    assert not unused, 'defined, never referenced: %s' % unused


def test_S04_one_import_style():
    bad = []
    for m in modules():
        s = text(m)
        for word in ('sys.path.insert', 'sys.path.append', 'spec_from_file_location', '__import__(', 'importlib'):
            if word in s and not (m == 'fr_l2_inputs' and word in ('spec_from_file_location', 'importlib')):
                bad.append((m, word))
    assert not bad, bad


def test_S05_never_inside_the_live_feed():
    bad = [m for m in modules() if m != 'fr_l0_base' and ("'_feed_ssd'" in text(m) or "'/sealed'" in text(m))]
    assert not bad, 'only fr_l0_base.FORBIDDEN names the live tree and sealed/: %s' % bad
    assert "FORBIDDEN = ('_feed_ssd', '/sealed')" in text('fr_l0_base')
