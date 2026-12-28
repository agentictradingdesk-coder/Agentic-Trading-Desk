#!/usr/bin/env python3
"""ui_reads_inventory_v1.py (UI, 21 Oct 2026; kanban 6.2 step 1, prompt TASK_UI_DAYTAB_LAB3_V1.md a43b6389).

THE QUESTION: which UI2 faces and u2_read / u2_names functions read the OLD stores (the text layer 0B on WDBLACK volat_l0b and
volat_year_20250910/l0b, the L0B_METRIC_CATALOGUE, the UI_GROUPS / UI_NAMES / UI_WORDS name registers), and what replaces each.

HOW (static, nothing imported, nothing run): python's ast over code/u2_read.py, code/u2_names.py and every live face
code/u2_faces/*.py.
  SEEDS    string constants holding one of SEED_TOKENS.
  TAINT    a module constant whose value holds a seed or a tainted name is tainted (fixed point); a function whose body holds a seed,
           a tainted constant, or a call into u2_names is DIRECT; a function that calls a DIRECT or INDIRECT function is INDIRECT
           (fixed point over the call graph by name).
  SCOPE    every function that is DIRECT or INDIRECT, plus every function named l0b_* or _l0b_* (LAB1's 'l0b_* functions'), is listed.
  FACES    each face's ROUTES (and POSTS): the R.<fn> its handler reaches inside the face module (local calls followed); a route that
           reaches a listed function is listed.
  ROUTE    for every listed function: the routes that reach it (through the u2_read call graph).
  CATEGORY a function's category and replacement come from the rules file (--rules, TSV: order, pattern on the function name,
           category, action, replacement); first match wins; a listed function no rule matches is printed as UNCATEGORISED and the
           tool exits 3 (nothing is left unplaced).
OUTPUT   --out TSV, one row a listed function or route: file, line, name, reads (DIRECT tokens or INDIRECT via), routes, category,
           action, replacement, doc (first docstring line, cut). A summary line on stdout with the counts and the out file's sha16.
Run: python3 ui_reads_inventory_v1.py --ui2 <ui2_20260817> --rules INVENTORY_RULES_V1.tsv --out INVENTORY_DAYTAB_V1.tsv"""
import argparse, ast, csv, hashlib, io, os, re, sys

SEED_TOKENS = ('volat_l0b', 'volat_year_20250910', 'L0B_METRIC_CATALOGUE', 'UI_GROUPS', 'UI_NAMES', 'UI_WORDS')
NAMES_MODULE = 'u2_names'
ALSO_TOKENS = ('PRODUCER_REGISTRY', 'CARD_', 'SETTINGS_', 'FIFTHS_METRICS', 'METRIC_CLOCK_FIFTHS', 'NAMES_NAUTILUS',
               'CLOCK_FIFTHS_ROWS', '.tsv.gz', 'MANIFEST', 'SEAL_', 'INDEX.tsv', 'STREAM_HEALTH')   # evidence only: never widen the scope


def sha16_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def seeds_in(node, tokens=SEED_TOKENS):
    """the tokens held by string constants under node"""
    out = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            for t in tokens:
                if t in n.value:
                    out.add(t)
    return out


def names_in(node):
    """every bare name loaded under node (ast.Name), and attribute bases (R.x -> ('R', 'x'))"""
    names, attrs = set(), set()
    for n in ast.walk(node):
        if isinstance(n, ast.Name):
            names.add(n.id)
        elif isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name):
            attrs.add((n.value.id, n.attr))
    return names, attrs


def first_doc(fn):
    d = ast.get_docstring(fn) or ''
    d = ' '.join(d.split())
    return d[:160]


class Module:
    """one python file: its functions (top level, and class methods as Class.method) and its constants"""
    def __init__(self, path, label):
        self.path, self.label = path, label
        with open(path, 'rb') as f:
            self.raw = f.read()
        self.sha16 = sha16_bytes(self.raw)
        self.tree = ast.parse(self.raw.decode('utf-8'), filename=path)
        self.funcs, self.consts = {}, {}
        for node in self.tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.funcs[node.name] = node
            elif isinstance(node, ast.ClassDef):
                for sub in node.body:
                    if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        self.funcs['%s.%s' % (node.name, sub.name)] = sub
            elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                for t in targets:
                    for n in ast.walk(t):
                        if isinstance(n, ast.Name):
                            self.consts[n.id] = node


def taint(mod):
    """-> (tainted constants {name: tokens}, direct functions {name: reasons}, indirect {name: via})"""
    tc = {}
    changed = True
    while changed:
        changed = False
        for c, node in mod.consts.items():
            if c in tc:
                continue
            s = seeds_in(node)
            nm, _ = names_in(node.value if hasattr(node, 'value') and node.value is not None else node)
            via = sorted(x for x in nm if x in tc and x != c)
            if s or via:
                tc[c] = sorted(s) + ['const:' + v for v in via]
                changed = True
    direct = {}
    for f, node in mod.funcs.items():
        s = seeds_in(node)
        nm, at = names_in(node)
        why = sorted(s) + ['const:' + c for c in sorted(nm & set(tc))]
        if any(b == NAMES_MODULE for b, _ in at):
            why += ['%s.%s' % (b, a) for b, a in sorted(at) if b == NAMES_MODULE]
        if why:
            direct[f] = why
    calls = {}
    short = {}                                         # a method is called by its bare name (self.x / obj.x): map both
    for f in mod.funcs:
        short.setdefault(f.split('.')[-1], set()).add(f)
    for f, node in mod.funcs.items():
        nm, at = names_in(node)
        tgt = set()
        for x in nm:
            if x in mod.funcs and x != f:
                tgt.add(x)
        for b, a in at:
            if b in ('self', 'cls') and a in short:
                tgt |= {g for g in short[a] if g != f}
        calls[f] = tgt
    indirect = {}
    changed = True
    while changed:
        changed = False
        for f, tgt in calls.items():
            if f in direct or f in indirect:
                continue
            hit = sorted(t for t in tgt if t in direct or t in indirect)
            if hit:
                indirect[f] = hit
                changed = True
    return tc, direct, indirect, calls


def face_routes(face_mod, read_alias='R'):
    """[(kind, path, handler, {R.fn reached})] for a face's ROUTES and POSTS lists"""
    out = []
    local_calls = {}
    for f, node in face_mod.funcs.items():
        nm, at = names_in(node)
        local_calls[f] = ({x for x in nm if x in face_mod.funcs and x != f}, {a for b, a in at if b == read_alias})
    for kind in ('ROUTES', 'POSTS'):
        node = face_mod.consts.get(kind)
        if node is None or not isinstance(getattr(node, 'value', None), (ast.List, ast.Tuple)):
            continue
        for el in node.value.elts:
            if not isinstance(el, (ast.Tuple, ast.List)) or len(el.elts) < 2:
                continue
            p, h = el.elts[0], el.elts[1]
            path = p.value if isinstance(p, ast.Constant) else ast.unparse(p)
            hname = h.id if isinstance(h, ast.Name) else ast.unparse(h)
            seen, todo, reached = set(), [hname], set()
            while todo:
                x = todo.pop()
                if x in seen or x not in local_calls:
                    continue
                seen.add(x)
                loc, rr = local_calls[x]
                reached |= rr
                todo += list(loc)
            out.append((kind, path, hname, reached))
    return out


def load_rules(path):
    with open(path, newline='') as f:
        lines = [x for x in f if x.strip() and not x.startswith('#')]
    rows = list(csv.DictReader(lines, delimiter='\t'))
    for r in rows:
        r['_rx'] = re.compile(r['pattern'])
    return sorted(rows, key=lambda r: int(r['order']))


def place(rules, file_label, name):
    key = '%s:%s' % (file_label, name)
    for r in rules:
        if r['_rx'].search(key):
            return r
    return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--ui2', required=True, help='the UI2 tree (ui2_20260817)')
    ap.add_argument('--rules', required=True, help='INVENTORY_RULES_V1.tsv')
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    code = os.path.join(a.ui2, 'code')
    rd = Module(os.path.join(code, 'u2_read.py'), 'u2_read')
    nmod = Module(os.path.join(code, 'u2_names.py'), 'u2_names')
    faces = []
    fdir = os.path.join(code, 'u2_faces')
    for fn in sorted(os.listdir(fdir)):
        if fn.endswith('.py') and fn != '__init__.py':
            faces.append(Module(os.path.join(fdir, fn), 'u2_faces/' + fn[:-3]))
    rules = load_rules(a.rules)
    rows = []
    # u2_read
    tc, direct, indirect, calls = taint(rd)
    listed = set(direct) | set(indirect) | {f for f in rd.funcs if re.match(r'^_?l0b_', f.split('.')[-1])}
    # routes reaching each u2_read function (through the call graph)
    reach_of = {f: set() for f in rd.funcs}
    route_rows = []
    for fm in faces:
        for kind, path, h, reached in face_routes(fm):
            seen, todo = set(), [x for x in reached if x in rd.funcs]
            while todo:
                x = todo.pop()
                if x in seen:
                    continue
                seen.add(x)
                todo += list(calls.get(x, ()))
            hits = sorted(seen & listed)
            for x in seen:
                reach_of[x].add('%s %s' % (kind, path))
            if hits:
                old = sorted(x for x in hits if x in direct or x in indirect)
                route_rows.append((fm, kind, path, h, old, hits))
    # u2_names: functions reading the name registers
    ntc, ndirect, nindirect, ncalls = taint(nmod)
    rows_out = []
    unplaced = []
    def add(file_label, line, name, reads, routes, doc):
        r = place(rules, file_label, name)
        if r is None:
            unplaced.append('%s:%s' % (file_label, name))
            cat, act, rep = 'UNCATEGORISED', '', ''
        else:
            cat, act, rep = r['category'], r['action'], r['replacement']
        rows_out.append([file_label, str(line), name, reads, routes, cat, act, rep, doc])
    for fm, kind, path, h, old, hits in route_rows:
        add(fm.label, fm.consts[kind].lineno, '%s %s -> %s' % (kind, path, h),
            ('ROUTE reaches %d old readers: %s' % (len(old), ', '.join(old[:12]) + (' ...' if len(old) > 12 else ''))) if old
            else 'ROUTE reaches only l0b_* helpers that read no old store', '', '')
    for f in sorted(listed, key=lambda x: rd.funcs[x].lineno):
        if f in direct:
            reads = 'DIRECT ' + ', '.join(direct[f])
        elif f in indirect:
            reads = 'INDIRECT via ' + ', '.join(indirect[f][:6]) + (' ...' if len(indirect[f]) > 6 else '')
        else:
            reads = 'NONE (named l0b_*, reads no old store)'
        also = sorted(seeds_in(rd.funcs[f], ALSO_TOKENS))
        if also:
            reads += ' | also names ' + ', '.join(also)
        add('u2_read', rd.funcs[f].lineno, f, reads, '; '.join(sorted(reach_of[f])) or 'no route', first_doc(rd.funcs[f]))
    for f in sorted(set(ndirect) | set(nindirect), key=lambda x: nmod.funcs[x].lineno):
        reads = ('DIRECT ' + ', '.join(ndirect[f])) if f in ndirect else ('INDIRECT via ' + ', '.join(nindirect[f]))
        add('u2_names', nmod.funcs[f].lineno, f, reads, 'through u2_read callers of u2_names', first_doc(nmod.funcs[f]))
    for c in sorted(tc, key=lambda x: rd.consts[x].lineno):
        add('u2_read', rd.consts[c].lineno, 'CONST ' + c, 'TAINTED ' + ', '.join(tc[c]), '', '')
    for c in sorted(ntc, key=lambda x: nmod.consts[x].lineno):
        add('u2_names', nmod.consts[c].lineno, 'CONST ' + c, 'TAINTED ' + ', '.join(ntc[c]), '', '')
    buf = io.StringIO()
    w = csv.writer(buf, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_MINIMAL)
    buf.write('# INVENTORY_DAYTAB (ui_reads_inventory_v1): UI2 readers of the old stores and their replacements. Sources: '
              'u2_read.py %s, u2_names.py %s, faces %s; rules %s\n'
              % (rd.sha16, nmod.sha16, ' '.join('%s=%s' % (m.label.split('/')[-1], m.sha16) for m in faces),
                 sha16_bytes(open(a.rules, 'rb').read())))
    w.writerow(['file', 'line', 'name', 'reads', 'routes', 'category', 'action', 'replacement', 'doc'])
    for r in rows_out:
        w.writerow(r)
    data = buf.getvalue().encode('utf-8')
    with open(a.out + '.tmp', 'wb') as f:
        f.write(data)
    os.replace(a.out + '.tmp', a.out)
    n_dir = sum(1 for f in listed if f in direct); n_ind = sum(1 for f in listed if f in indirect)
    print('INVENTORY %s %s: routes %d, u2_read functions %d (direct %d, indirect %d, l0b_* only %d), u2_names %d, tainted consts %d; '
          'uncategorised %d' % (a.out, sha16_bytes(data), len(route_rows), len(listed), n_dir, n_ind, len(listed) - n_dir - n_ind,
                                len(set(ndirect) | set(nindirect)), len(tc) + len(ntc), len(unplaced)), flush=True)
    if unplaced:
        print('UNCATEGORISED: ' + ', '.join(unplaced), flush=True)
        return 3
    return 0


if __name__ == '__main__':
    sys.exit(main())
