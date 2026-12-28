"""test_structure_v1.py (news_class V1.2, LIVE4 31 Oct 2026): the guards of ARCHITECTURE.md section 12.3 that read the code itself (AST
and text), run by `units` with the feature tests. Nothing is imported or run from code/ (its text is read).
  S01 imports go down the layers only (the same layer is allowed, a cycle is not)
  S02 one definition: no top-level name defined in two modules (named exceptions: each entry's main, each module's MUTANT switches)
  S03 nothing unused: every function, class and method of code/ is referenced by name in code/ or tests/ (or is an entry's main)
  S04 one import style: no sys.path change or load by path in code/, except the entries that load other tools' readers from tree/
  S05 no seal date and no refusal word in any module (TEST1's T63 over every file of code/, not only the three it names)
  S06 every module of code/ is in the layer table (a new module is placed in a layer first)
  S07 no rule word in any module (TEST1's T39 over every file of code/): every title word, site and source of the rules lives in
      RULES_NEWS_V2.tsv; the design's names (the kinds of KINDS, the streams, MARKET) are the code's vocabulary, not rule words"""
import ast
import os
import re

TESTS = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(os.path.dirname(TESTS), 'code')
LAYER = {'nc_l3_venues': 3, 'nc_l0_base': 0, 'nc_l1_settings': 1, 'adapters_v1': 2, 'nc_l2_inputs': 2, 'nc_l3_classify': 3, 'nc_l3_values': 3,
         'nc_l3_budget': 3, 'nc_l3_calendar': 3, 'nc_l3_gold': 3, 'nc_l4_store': 4, 'news_class': 5, 'news_class_live': 5,
         'news_class_run_v1': 5, 'history_run_v1': 5, 'gold_draw_v1': 5}
ENTRIES = {'news_class_run_v1', 'history_run_v1', 'gold_draw_v1'}
PATH_LOADERS = {'news_class_run_v1', 'history_run_v1'}   # they load news_feed's reader and LAYERS' reader v3 (copies in tree/) by path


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
        if m == 'news_class':
            continue                                  # the public names: imports only (checked below)
        for name in top_names(m):
            where.setdefault(name, []).append(m)
    allowed = {'main': ENTRIES, 'MUTANT': {'adapters_v1', 'nc_l3_classify', 'nc_l3_gold'}}
    twice = {k: v for k, v in where.items() if len(v) > 1 and not (k in allowed and set(v) <= allowed[k])}
    assert not twice, 'defined in two modules: %s' % twice
    assert top_names('news_class') == ['__all__'], top_names('news_class')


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
            if word in s and not (m in PATH_LOADERS and word == 'sys.path.insert'):
                bad.append((m, word))
    assert not bad, bad


def test_S05_no_seal_dates_in_any_module():
    bad = [m for m in modules() if '20260601' in text(m) or 'RESEARCH_REFUSED' in text(m)]
    assert not bad, bad


def test_S07_no_rule_words_in_any_module():
    words = set()
    with open(os.path.join(CODE, 'RULES_NEWS_V2.tsv'), encoding='utf-8') as f:
        for ln in f:
            p = ln.rstrip('\n').split('\t')
            if len(p) >= 2 and not ln.startswith('#'):
                words |= {w.lower() for w in re.split(r'[|;,]', p[-1]) if len(w) >= 5 and not re.fullmatch(r'[\d.]+', w)}
    vocabulary = {'delisting', 'listing', 'contract', 'maintenance', 'unlock', 'security', 'regulation', 'trade_policy', 'macro',
                  'partnership', 'market', 'other', 'crypto', 'political', 'tradfi'}    # ARCH_NEWS_CLASS_V2's kinds and streams
    hits = {}
    for m in modules():
        code = '\n'.join(ln for ln in text(m).splitlines() if not ln.strip().startswith('#'))
        code = re.sub(r'"""(.|\n)*?"""', '', code).lower()
        h = sorted(w for w in words - vocabulary if re.search(r'["\']' + re.escape(w) + r'["\']', code))
        if h:
            hits[m] = h[:10]
    assert not hits, 'rule words in the code: %s' % hits
