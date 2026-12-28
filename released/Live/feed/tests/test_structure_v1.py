"""test_structure_v1.py (Live/feed V1.3, LIVE4 31 Oct 2026): the guards of ARCHITECTURE.md section 12.3 that read code/ itself (AST and
text), run by `units`. Nothing is imported or run from code/ (its text is read). code/ holds the services refactored so far (V1.3: the
gatekeeper; V1.4: the health, hc_, and the feed-wide format libraries, fd_; V1.5: the availability lane, av_; V1.6: FEED-HL, the
Hyperliquid recorder, hl_; V1.7: FEED-A, the Binance recorder, fa_, and the stream registry fa_l0_streams that health, the gate and
render read). Every service is in code/ now; the signed recorder library stays copies in tree/ (guard S10, tests/fa/test_registry_v1.py:
its stream tables equal the registry).
  S01 imports go down the layers only (the same layer is allowed, a cycle is not)
  S02 one definition: no top-level name defined in two modules (named exceptions: each entry's main, __all__ and HERE, its own folder)
  S03 nothing unused: every function and class of code/ is referenced by name in code/ or tests/ (or is an entry's main); the fd_
      format libraries are skipped (V1.4): their other functions are the recorders' writers, used by the recorders' own copies
  S04 one import style: no load by path in code/ (spec_from_file_location, importlib, __import__); sys.path is changed only by the
      entries (an entry loaded by path, as TEST2's gate_iface_v4 does, finds its layers)
  S05 every module carries its service's prefix (gk_ = the gatekeeper, hc_ = the health, fd_ = feed-wide format libraries, av_ = the
      availability lane, V1.5; hl_ = FEED-HL, the Hyperliquid recorder, V1.6; fa_ = FEED-A, the Binance recorder, V1.7) or is a
      named entry: python keeps one module per name in a process (template V2 ask R6, agreed by UI 09:03:38Z)
  S06 every module of code/ is in the layer table (a new module is placed in a layer first)
  S07 the pyright receipt docs/receipts/PYRIGHT_code.txt names every module of code/ with its sha16 as it is now and says 0 errors
      (UI's review ask 1: the claim is sourced; the Mac has no pyright, so the receipt is made where pyright runs and checked here)
  S08 (V1.4) one format: code/fd_pulse.py and code/fd_recvp99.py are byte-equal to the recorders' copies (feed_v16_pulse.py and
      feed_v16_recvp99.py in tree/team/FEED/release_v17_2, release_v17_1 and code_v17_test): the recorders write the pulses and the
      histogram parts with theirs, health reads them with these, so one byte of difference is two formats (until their editions)
  S09 (V1.6) nothing moved aside is still imported: a module whose file an edition moved to _moved_aside_V1_<n>/ and that has no live
      file of the same name left in the home is imported by no live .py of the home (code/, tests/, tree/, bin/): no import statement,
      no __import__/import_module of its name, and (outside tests/, which read old editions' files on purpose: verbatim, scenarios) no
      '<name>.py' text for a path load (V1.5.1's lesson: a test imported a moved test; V1.6 moved feed_hl_v1, its test, the HL entry)"""
import ast
import hashlib
import os

TESTS = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(TESTS)
CODE = os.path.join(HOME, 'code')
RECEIPT = os.path.join(HOME, 'docs', 'receipts', 'PYRIGHT_code.txt')
LAYER = {'gk_l0_base': 0, 'gk_l1_settings': 1, 'gk_l2_inputs': 2, 'gk_l3_rules': 3, 'gk_l4_store': 4, 'gk_l5_tick': 5,
         'feed_gatekeeper': 5, 'feed_gatekeeper_v4': 5,
         'hc_l0_base': 0, 'fd_pulse': 0, 'fd_recvp99': 0, 'hc_l1_settings': 1, 'hc_l2_inputs': 2, 'hc_l3_table': 3, 'hc_l3_rules': 3,
         'hc_l4_store': 4, 'hc_l5_process': 5, 'feed_v17_1_health_main': 5,                     # V1.4: the health service
         'av_l0_base': 0, 'av_l1_settings': 1, 'av_l2_inputs': 2, 'av_l3_rules': 3, 'av_l4_store': 4, 'av_l5_process': 5,
         'feed_v17_3_avail': 5,                                                                     # V1.5: the availability lane
         'hl_l0_base': 0, 'hl_l1_settings': 1, 'hl_l2_inputs': 2, 'hl_l3_coins': 3, 'hl_l3_router': 3, 'hl_l4_store': 4,
         'hl_l5_recorder': 5, 'feed_v17_hl_main': 5,                                               # V1.6: FEED-HL, the Hyperliquid recorder
         'fa_l0_streams': 0, 'fa_l0_base': 0, 'fa_l1_settings': 1, 'fa_l2_inputs': 2, 'fa_l3_refill': 3, 'fa_l3_router': 3,
         'fa_l4_store': 4, 'fa_l5_recorder': 5, 'feed_v17_2_main': 5}                              # V1.7: FEED-A, the Binance recorder
ENTRIES = {'feed_gatekeeper', 'feed_gatekeeper_v4', 'feed_v17_1_health_main', 'feed_v17_3_avail', 'feed_v17_hl_main', 'feed_v17_2_main'}
PREFIXES = ('gk_', 'hc_', 'fd_', 'av_', 'hl_', 'fa_')
FORMAT_LIBS = ('fd_',)                                                        # V1.4: S03 skips them, S08 pins them
RECORDER_COPIES = {'fd_pulse': 'feed_v16_pulse.py', 'fd_recvp99': 'feed_v16_recvp99.py'}
RECORDER_DIRS = ('release_v17_2', 'release_v17_1', 'code_v17_test')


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
    assert set(modules()) == set(LAYER), 'modules without a layer, or layers without a module: %s' % sorted(set(modules()) ^ set(LAYER))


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
    allowed = {'main': ENTRIES, '__all__': ENTRIES, 'HERE': ENTRIES}       # V1.4: HERE = each entry's own folder (its sys.path line)
    twice = {k: v for k, v in where.items() if len(v) > 1 and not (k in allowed and set(v) <= allowed[k])}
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
                        names.add(x.value)            # names given as text: __all__
    return names


def test_S03_nothing_unused():
    used = referenced_names(); unused = []
    for m in modules():
        if m.startswith(FORMAT_LIBS):
            continue                                                          # V1.4: the recorders' writers live there (S08)
        for n in ast.walk(tree(m)):
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith('__') and not (n.name == 'main' and m in ENTRIES):
                if n.name not in used:
                    unused.append('%s.%s' % (m, n.name))
    assert not unused, 'defined, never referenced: %s' % unused


def test_S04_one_import_style():
    bad = []
    for m in modules():
        s = text(m)
        for word in ('spec_from_file_location', 'importlib', '__import__(', 'import *'):
            if word in s:
                bad.append((m, word))
        if ('sys.path.insert' in s or 'sys.path.append' in s) and m not in ENTRIES:
            bad.append((m, 'sys.path'))
    assert not bad, bad


def test_S05_service_prefix():
    bad = [m for m in modules() if not m.startswith(PREFIXES) and m not in ENTRIES]
    assert not bad, 'modules without a service prefix (gk_ ...) that are not named entries: %s' % bad


def test_S07_pyright_receipt_is_current():
    assert os.path.exists(RECEIPT), 'no pyright receipt: %s' % RECEIPT
    with open(RECEIPT, encoding='utf-8') as f:
        lines = f.read().splitlines()
    named = {}
    for line in lines:
        p = line.split()
        if len(p) == 3 and p[0] == '#' and p[1].startswith('code/') and p[1].endswith('.py'):
            named[p[1][5:-3]] = p[2]
    now = {}
    for m in modules():
        with open(os.path.join(CODE, m + '.py'), 'rb') as f:
            now[m] = hashlib.sha256(f.read()).hexdigest()[:16]
    assert named == now, 'the receipt is not of this code/ (run pyright again): differ %s' % sorted(k for k in set(named) | set(now) if named.get(k) != now.get(k))
    assert '0 errors, 0 warnings, 0 informations' in lines and '# pyright exit code: 0' in lines, 'the receipt does not say 0 errors'


def test_S08_format_libraries_equal_the_recorders_copies():
    feed = os.path.join(HOME, 'tree', 'team', 'FEED')
    with_copies = [m for m in modules() if m.startswith(FORMAT_LIBS)]
    assert sorted(with_copies) == sorted(RECORDER_COPIES), 'a format library without its recorder copy named: %s' % with_copies
    bad = []
    for m, name in sorted(RECORDER_COPIES.items()):
        with open(os.path.join(CODE, m + '.py'), 'rb') as f:
            mine = f.read()
        for d in RECORDER_DIRS:
            p = os.path.join(feed, d, name)
            if not os.path.isfile(p):
                bad.append((m, d, 'missing'))
                continue
            with open(p, 'rb') as f:
                if f.read() != mine:
                    bad.append((m, d, 'differs'))
    assert not bad, 'format libraries not byte-equal to the recorders copies: %s' % bad


def test_S09_nothing_moved_aside_is_imported():
    # the moved-aside list: tests/MOVED_ASIDE.tsv (the files left the home for homes/_twins on the Mac; LIVE4 merge 31 Oct), and any
    # _moved_aside_V1_* folder still in a workspace copy
    moved, live = set(), {}
    with open(os.path.join(TESTS, 'MOVED_ASIDE.tsv'), encoding='utf-8') as f:
        rows = [l.rstrip('\n').split('\t') for l in f if l.strip() and not l.startswith('#')]
    assert rows and rows[0][0] == 'path', 'MOVED_ASIDE.tsv has no header'
    moved |= {os.path.basename(r[0])[:-3] for r in rows[1:] if r[0].endswith('.py')}
    for r in rows[1:]:
        assert not os.path.exists(os.path.join(HOME, r[0])), 'moved aside but still in the home: %s' % r[0]
    for top in sorted(os.listdir(HOME)):
        if top.startswith('_moved_aside_V1_'):
            for d, _, fs in os.walk(os.path.join(HOME, top)):
                moved |= {n[:-3] for n in fs if n.endswith('.py')}
    for top in ('code', 'tests', 'tree', 'bin'):
        for d, _, fs in os.walk(os.path.join(HOME, top)):
            for n in fs:
                if n.endswith('.py'):
                    live.setdefault(n[:-3], []).append(os.path.join(d, n))
    gone = moved - set(live)
    bad = []
    for name, paths in sorted(live.items()):
        for p in paths:
            with open(p, encoding='utf-8', errors='replace') as f:
                src = f.read()
            try:
                t = ast.parse(src)
            except SyntaxError:
                continue
            for x in ast.walk(t):
                got = []
                if isinstance(x, ast.Import):
                    got = [a.name.split('.')[0] for a in x.names]
                elif isinstance(x, ast.ImportFrom) and x.module and not x.level:
                    got = [x.module.split('.')[0]]
                elif isinstance(x, ast.Call) and getattr(x.func, 'id', getattr(x.func, 'attr', '')) in ('__import__', 'import_module'):
                    got = [a.value.split('.')[0] for a in x.args[:1] if isinstance(a, ast.Constant) and isinstance(a.value, str)]
                elif isinstance(x, ast.Constant) and isinstance(x.value, str) and x.value.endswith('.py') and not p.startswith(TESTS + os.sep):
                    got = [os.path.basename(x.value)[:-3]]                        # a file name for a path load (spec_from_file_location, runpy);
                                                                                  # tests/ may name an OLD edition's file (verbatim, scenarios)
                bad += ['%s imports %s' % (os.path.relpath(p, HOME), g) for g in got if g in gone]
    assert gone, 'no moved-aside module found: the guard reads nothing'
    assert not bad, 'moved aside, still imported: %s' % sorted(set(bad))
