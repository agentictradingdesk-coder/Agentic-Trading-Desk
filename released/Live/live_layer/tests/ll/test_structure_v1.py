#!/usr/bin/env python3
"""test_structure_v1.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; ARCHITECTURE.md 12.3, as news_class's and feed's): the guards
that read code/ itself (AST and text; nothing in code/ is imported or run). code/ holds V1.2's modules (ll_*: base, paths, settings, pins,
price, roster, catalog) and the V1.2 copies of the rest of the chain (tests/ll/copies_v1.py; refactored in V1.3 and V1.4).
  S01 imports go down the layers only, over every module of code/ (the same layer is allowed, a cycle is not)
  S02 one definition: no top-level name defined in two ll_ modules; no name an ll_ module defines is defined again by a copy, but the
      units and day start the copies still hold (B5, named in NAMED_TWICE: their editions merge them)
  S03 nothing unused: every function and class of the ll_ modules is referenced by name in code/ or tests/ll/
  S04 one import style: no sys.path change and no load by path in the ll_ modules, but ll_l2_pins (the by-path loads with their pins,
      its job); the copies keep V1.1's (named in ARCHITECTURE.md 8.2 until their editions)
  S05 every module is an ll_ module, a kept name (D2: livelayer_v1_a1_v3, _out_v3, _feed_v5), the entry (D1: livelayer_v1_shadow_v18)
      or a V1.2 copy named in copies_v1.COPIES
  S06 every module of code/ is in the layer table (a new module is placed in a layer first)
  S07 the pyright receipt docs/receipts/PYRIGHT_code.txt names every module of code/ with its sha16 as it is now and says 0 errors
  S08 every copy is its V1.1 source (sha16 of the release) with exactly the texts listed in copies_v1.COPIES changed (the byte-compare
      of the design's review: a copy holds no other change)
  S10 no __pycache__ or .pyc in the home outside _moved_aside_* and .twins (python reads a valid .pyc even with -B: B7, lesson c)
  S09 the checkpoint names (D2, D3): the kept modules still define A1Live, Roster, Thin, MetricStore, Part; the version strings are
      'livelayer_v1_shadow_v18', 'livelayer_v1_engine_v16', 'livelayer_v1_alarms_v4'
USE: python3 -B test_structure_v1.py     (exit 0 = all pass)"""
import ast
import hashlib
import os
import sys
import unittest
import warnings

warnings.simplefilter('ignore', ResourceWarning)
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(os.path.dirname(HERE))
CODE = os.path.join(HOME, 'code')
RECEIPT = os.path.join(HOME, 'docs', 'receipts', 'PYRIGHT_code.txt')
sys.path.insert(0, HERE)
import copies_v1 as CP          # noqa: E402

LAYER = {'ll_l0_base': 0, 'll_l1_paths': 1, 'll_l1_settings': 1, 'livelayer_v1_feed_v5': 2, 'll_l2_pins': 2,
         'll_l3_price': 3, 'll_l3_roster': 3, 'livelayer_v1_a1_v3': 3, 'livelayer_v1_alarms_v4': 3, 'livelayer_v1_alarms_v5': 3, 'livelayer_v1_ind_v2': 3,
         'livelayer_v1_flow_v1': 3, 'livelayer_v1_band_v1': 3,
         'll_l4_catalog': 4, 'll_l4_export': 4, 'll_l4_store_v2': 4, 'livelayer_v1_out_v3': 4, 'livelayer_v1_seal_v9': 4, 'livelayer_v1_engine_v16': 4, 'livelayer_v1_engine_v17': 4,
         'll_l1_inputs': 1, 'll_l4_bandtable': 4, 'll_l4_seal_flow': 4,   # V1.4
         'livelayer_v1_shadow_v18': 5, 'livelayer_v1_shadow_v21': 5}   # V1.5: the A02N edition (alarms_v5, engine_v17, shadow_v21)
KEPT = {'livelayer_v1_a1_v3', 'livelayer_v1_out_v3', 'livelayer_v1_feed_v5'}          # D2
ENTRY = 'livelayer_v1_shadow_v21'                                                       # D1 (V1.5)
V15_EDITIONS = {'livelayer_v1_alarms_v5', 'livelayer_v1_engine_v17'}   # V1.5: new editions of the copies alarms_v4 and engine_v16 (the entry shadow_v21 is ENTRY)
COPY_MODULES = {os.path.basename(d)[:-3] for d, _, _, _ in CP.COPIES if d.startswith('code/')}
PATH_LOADERS = {'ll_l2_pins'}
NAMED_TWICE = {'US': 'B5: the copies keep their own units until V1.3/V1.4', 'BIN_US': 'B5: as US',
               'day_start_us': 'seal_v9 keeps its day helpers until V1.4 (DESIGN L0: seal day helpers)'}


def modules():
    return sorted(n[:-3] for n in os.listdir(CODE) if n.endswith('.py'))


def ll():
    return [m for m in modules() if m.startswith('ll_')]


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


def top_names(m):
    out = []
    for n in tree(m).body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            out.append(n.name)
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                out += [t.id] if isinstance(t, ast.Name) else [e.id for e in getattr(t, 'elts', []) if isinstance(e, ast.Name)]
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
            out.append(n.target.id)
    return out


class Structure(unittest.TestCase):
    def test_S06_every_module_has_a_layer(self):
        self.assertEqual(set(modules()), set(LAYER), 'modules without a layer, or layers without a module')

    def test_S01_imports_go_down_only(self):
        bad = [(m, i) for m in modules() for i in own_imports(m) if LAYER[i] > LAYER[m]]
        self.assertEqual(bad, [], 'upward imports')
        seen, stack = set(), []

        def visit(m):
            self.assertNotIn(m, stack, 'import cycle: %s' % (stack + [m]))
            if m in seen:
                return
            stack.append(m)
            for i in own_imports(m):
                visit(i)
            stack.pop(); seen.add(m)
        for m in modules():
            visit(m)

    def test_S02_one_definition(self):
        where = {}
        for m in modules():
            for name in top_names(m):
                where.setdefault(name, []).append(m)
        twice_ll = {k: v for k, v in where.items() if len([x for x in v if x.startswith('ll_')]) > 1 and k != '__all__'}
        self.assertEqual(twice_ll, {}, 'defined in two ll_ modules')
        mine = {name for m in ll() for name in top_names(m) if name != '__all__'}
        again = {k: v for k, v in where.items() if k in mine and k not in NAMED_TWICE and any(not x.startswith('ll_') for x in v)}
        self.assertEqual(again, {}, 'a V1.2 name defined again by a copy')

    def test_S03_nothing_unused(self):
        used = set()
        for folder in (CODE, HERE):
            for d, _, fs in os.walk(folder):
                for n in fs:
                    if n.endswith('.py') and os.path.join(d, n) != os.path.abspath(__file__):
                        for x in ast.walk(ast.parse(open(os.path.join(d, n), encoding='utf-8').read())):
                            if isinstance(x, ast.Name):
                                used.add(x.id)
                            elif isinstance(x, ast.Attribute):
                                used.add(x.attr)
                            elif isinstance(x, ast.ImportFrom):
                                used |= {a.name for a in x.names}
        unused = ['%s.%s' % (m, n.name) for m in ll() for n in ast.walk(tree(m))
                  if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith('__') and n.name not in used]
        self.assertEqual(unused, [], 'defined, never referenced')

    def test_S04_one_import_style(self):
        bad = []
        for m in ll():
            s = text(m)
            for word in ('sys.path.insert', 'sys.path.append', 'spec_from_file_location', 'importlib', '__import__(', 'import *'):
                if word in s and not ((m in PATH_LOADERS or m == 'll_l1_paths') and word in ('spec_from_file_location', 'importlib')):   # V1.4.1: the live kit's pinned load (ll_l1_paths.load_kit; L1, so the guard may use it)
                    bad.append((m, word))
        self.assertEqual(bad, [])

    def test_S05_names(self):
        bad = [m for m in modules() if not m.startswith('ll_') and m not in KEPT and m != ENTRY and m not in COPY_MODULES and m not in V15_EDITIONS]
        self.assertEqual(bad, [], 'a module that is neither ll_, kept (D2), the entry (D1) nor a named V1.2 copy')
        self.assertTrue(KEPT <= set(modules()) and ENTRY in modules())

    def test_S07_pyright_receipt_is_current(self):
        self.assertTrue(os.path.exists(RECEIPT), 'no pyright receipt: %s' % RECEIPT)
        lines = open(RECEIPT, encoding='utf-8').read().splitlines()
        named = {}
        for line in lines:
            p = line.split()
            if len(p) == 3 and p[0] == '#' and p[1].startswith('code/') and p[1].endswith('.py'):
                named[p[1][5:-3]] = p[2]
        now = {m: hashlib.sha256(open(os.path.join(CODE, m + '.py'), 'rb').read()).hexdigest()[:16] for m in modules()}
        self.assertEqual(named, now, 'the receipt is not of this code/ (run tests/ll/pyright_receipt_v1.py again)')
        self.assertIn('0 errors, 0 warnings, 0 informations', lines); self.assertIn('# pyright exit code: 0', lines)

    def test_S08_copies_only_the_listed_changes(self):
        self.assertEqual(CP.check(HOME), [])

    def test_S09_checkpoint_names_and_versions(self):
        defs = {m: set(top_names(m)) for m in KEPT}
        self.assertTrue({'A1Live', 'Roster', 'Thin'} <= defs['livelayer_v1_a1_v3'])
        self.assertIn('MetricStore', defs['livelayer_v1_out_v3']); self.assertIn('Part', defs['livelayer_v1_feed_v5'])
        for m, v in (('livelayer_v1_shadow_v18', 'livelayer_v1_shadow_v18'), ('livelayer_v1_engine_v16', 'livelayer_v1_engine_v16'),
                     ('livelayer_v1_alarms_v4', 'livelayer_v1_alarms_v4'), ('livelayer_v1_shadow_v21', 'livelayer_v1_shadow_v21'),
                     ('livelayer_v1_engine_v17', 'livelayer_v1_engine_v17'), ('livelayer_v1_alarms_v5', 'livelayer_v1_alarms_v5')):
            got = [ast.literal_eval(n.value) for n in tree(m).body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'VERSION']
            self.assertEqual(got, [v], m)

    def test_S10_no_byte_code_in_the_home(self):
        found = [os.path.relpath(d, HOME) for d, ds, fs in os.walk(HOME) if not os.path.relpath(d, HOME).startswith(('_moved_aside', '.twins'))
                 and (os.path.basename(d) == '__pycache__' or any(f.endswith('.pyc') for f in fs))]
        self.assertEqual(found, [], 'byte code in the home (python reads a valid .pyc even with -B: B7, lesson c)')


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=2).result
    n = r.testsRun; bad = len(r.failures) + len(r.errors)
    print('TESTS %s: %d of %d pass (test_structure_v1)' % ('PASS' if not bad else 'FAIL', n - bad, n))
    sys.exit(1 if bad else 0)
