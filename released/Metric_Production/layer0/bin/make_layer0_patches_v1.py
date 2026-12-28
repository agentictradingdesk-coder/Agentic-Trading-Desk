#!/usr/bin/env python3
"""make_layer0_patches_v1.py (Metric_Production / layer0 V1.0, LAYERS 30 Oct 2026): writes this home's PATCHES_V1.json from the copies'
sources, never typed. H3/H4: the only change made to a copy replaces a machine path by a value layer0.sh exports from the settings.
For every Python file of VENDOR_PLAN.tsv, every string literal in CODE (docstrings and comments are text, left alone) whose value starts with
  the dev forensics root      ${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics  -> os.environ['L0_FX'] + '<rest>'  (this home's tree/)
  the old forensics root      ${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics      -> os.environ['L0_FOR'] + '<rest>' (FOR_ROOT, its mirror)
  a board under the dev root  .../forensics/hb/<NAME>.txt                                   -> os.environ['L0_BOARDS'] + '/<NAME>.txt' (RUNS)
  the scratch root, exactly   ${DATA_DRIVE}/judge_scratch                               -> os.environ['L0_SCRATCH']
becomes that expression; the patch's 'old' is the whole source line (with the lines before it when the line is not unique in the file).
A literal the rules cannot rewrite (the root inside a longer text, an f-string, bytes) is listed as MANUAL (exit 3), never guessed.
Only the files PATCH_FILES.txt names are patched (one home path a line): a copy another file pins by sha16 (the year packer, the drivers and
editions the editions view pins) is never patched; a file is added there only when a run from this home shows its literal opened the dev tree.
  python3 -B bin/make_layer0_patches_v1.py <FX> [--replace]     exit 0 written; 2 refused; 3 MANUAL literals left (written anyway)"""
import ast, io, json, os, re, sys, tokenize

HERE = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
FXP = '${HOME_DIR}/dev/TradingPlatform_repo/volat-agent/forensics'
OLDP = '${HOME_DIR}/dev/TradingPlatform/volat-agent/forensics'
SCR = '${DATA_DRIVE}/judge_scratch'


def expr_for(v):
    m = re.match(r'^' + re.escape(FXP) + r'/hb/([A-Za-z0-9_]+\.txt)$', v)
    if m:
        return "os.environ['L0_BOARDS'] + %r" % ('/' + m.group(1)), 'a board of the dev tree -> the boards folder of the runs (L0_BOARDS)'
    for pre, var, why in ((FXP, 'L0_FX', 'the dev forensics root -> this home\'s tree/ (L0_FX)'), (OLDP, 'L0_FOR', 'the old forensics root -> its mirror, FOR_ROOT (L0_FOR)')):
        if v == pre:
            return "os.environ[%r]" % var, why
        if v.startswith(pre + '/'):
            return "os.environ[%r] + %r" % (var, v[len(pre):]), why
    if v == SCR:
        return "os.environ['L0_SCRATCH']", 'the scratch root -> SCRATCH (L0_SCRATCH)'
    return None, None


def docstring_ids(tree):
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body:
            b = n.body[0]
            if isinstance(b, ast.Expr) and isinstance(getattr(b, 'value', None), ast.Constant) and isinstance(b.value.value, str):
                out.add(id(b.value))
    return out


def patches_for(src, rel):
    """[(old line(s), new line(s), why)], [manual notes]"""
    out, manual = [], []
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        return [], ['%s: not parsed (%s)' % (rel, e)]
    docs = docstring_ids(tree); hits = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.JoinedStr):
            for v in n.values:
                if isinstance(v, ast.Constant) and isinstance(v.value, str) and (FXP in v.value or OLDP in v.value):
                    manual.append('%s:%d: an f-string names a forensics root' % (rel, n.lineno))
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs and (FXP in n.value or OLDP in n.value or n.value == SCR):
            e, why = expr_for(n.value)
            if e is None:
                manual.append('%s:%d: %r' % (rel, n.lineno, n.value[:120])); continue
            if n.lineno != getattr(n, 'end_lineno', n.lineno):
                manual.append('%s:%d: a multi-line literal' % (rel, n.lineno)); continue
            hits.setdefault(n.lineno, []).append((n.col_offset, n.end_col_offset, e, why))
    lines = src.split('\n')
    for ln in sorted(hits):
        line = lines[ln - 1]; b = line.encode('utf-8'); new = b; whys = set()
        for c0, c1, e, why in sorted(hits[ln], reverse=True):                 # right to left: the offsets stay true
            tok = b[c0:c1].decode('utf-8')
            if tok[:1] not in ('"', "'") or tok.startswith(('"""', "'''")):
                manual.append('%s:%d: a literal with a prefix or triple quotes: %s' % (rel, ln, tok[:80])); new = None; break
            new = new[:c0] + e.encode('utf-8') + new[c1:]; whys.add(why)
        if new is None:
            continue
        old, nw, k = line, new.decode('utf-8'), ln - 1
        while src.count(old) != 1 and k > 0:                                    # not unique: the lines before it join the patch
            k -= 1; old = lines[k] + '\n' + old; nw = lines[k] + '\n' + nw
        if src.count(old) != 1:
            manual.append('%s:%d: the line is not unique in the file' % (rel, ln)); continue
        out.append((old, nw, '; '.join(sorted(whys))))
    if out and not re.search(r'^import [^\n]*\bos\b|^import os|^from os ', src, re.M):
        manual.append('%s: patched but no top-level "import os"' % rel)
    return out, manual


def main(a):
    rep = a[-1:] == ['--replace']
    a = a[:-1] if rep else a
    if len(a) != 1:
        print(__doc__.split('\n\n')[0]); return 2
    FX = a[0]
    dst = os.path.join(HERE, 'PATCHES_V1.json')
    if os.path.exists(dst) and not rep:
        print('REFUSED PATCHES_EXIST %s' % dst); return 2
    plan = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'VENDOR_PLAN.tsv')) if l.strip() and not l.startswith('#')][1:]
    pat, manual, n = {}, [], 0
    only = set(l.strip() for l in open(os.path.join(HERE, 'PATCH_FILES.txt')) if l.strip() and not l.startswith('#'))
    for hp, dp, role in plan:
        if not dp.endswith('.py') or hp not in only:
            continue
        src = open(os.path.join(FX, dp), encoding='utf-8').read()
        ps, man = patches_for(src, hp)
        manual += man
        if ps:
            pat[hp] = [dict(old=o, new=w, why=y) for o, w, y in ps]; n += len(ps)
    # V1.0 b: the L0 home's own paths that its register (PRODUCER_EDITIONS: driver, checks, env) and its ENV.tsv record are the dev tree's;
    # where they are read they become this home's (L0_FX), the rest of each value untouched (J20264416: the members opened 76 dev files)
    RX = "r'(?:^|(?<=[\\s,=:;]))/[^\\s,=:;]*?(?=/testbed/value_audit/code/L0_y52f11(?:[/\\s,=:;]|$))'"
    DB = 'tree/testbed/value_audit/code/L0_y52f11/value_audit/code/day_build_v58.py'; RD = 'tree/team/LAYERS/scripts/onecmd_v1/run_day_v48.py'
    WHY = 'the L0 home\'s paths its register and ENV.tsv record (the dev tree\'s) -> this home\'s tree (L0_FX), where they are read'
    EXTRA = {DB: [('def L(p):\n    """a Mac path as this machine sees it"""',
                   'def _l0shim():\n    """layer0 V1.0 (PATCHES_V1): the home\'s shim (bin/l0_shim_v1.py, L0_SHIM): dev-tree paths of the pinned copies read as this home\'s copies"""\n'
                   "    s = os.environ.get('L0_SHIM')\n"
                   "    if s:\n"
                   "        exec(compile(open(s).read(), s, 'exec'), globals())\n\n\n"
                   "_l0shim()\n"
                   "if '_l0m' not in globals():\n"
                   "    def _l0m(v):\n"
                   "        return v\n"
                   "_L0BOOT = (\"import os, sys, runpy; sys.argv = sys.argv[1:]; sys.path[0] = os.path.dirname(os.path.abspath(sys.argv[0])); \"\n"
                   "           \"os.environ['PYTHONPATH'] = os.path.join(os.path.dirname(os.environ['L0_SHIM']), 'l0site') + os.pathsep + os.environ.get('PYTHONPATH', ''); \"\n"
                   "           \"exec(compile(open(os.environ['L0_SHIM']).read(), os.environ['L0_SHIM'], 'exec')); runpy.run_path(sys.argv[0], run_name='__main__')\")\n\n\n"
                   'def L(p):\n    """a Mac path as this machine sees it"""'),
                  ("        st.insert(j, ('day complete', [pyx, dct, D, '--root', M(fr)] +",
                   "        st.insert(j, ('day complete', [pyx] + (['-c', _L0BOOT] if os.environ.get('L0_SHIM') else []) + [dct, D, '--root', M(fr)] +"),
                  ("    return {r['producer']: r for r in table(EDITIONS)}", "    return {r['producer']: {k: _l0m(v) for k, v in r.items()} for r in table(EDITIONS)}"),
                  ("    return EL.newest(L(PE)) if os.path.exists(L(PE)) else {}",
                   "    return {P: {k: _l0m(v) for k, v in r.items()} for P, r in (EL.newest(L(PE)) if os.path.exists(L(PE)) else {}).items()}")],
             RD: [("    return [(r[0], r[1]) for r in ls[1:]]",
                   "    return [(r[0], re.sub(" + RX + ", lambda m: os.environ['L0_FX'], r[1]) if os.environ.get('L0_FX') else r[1]) for r in ls[1:]]   # layer0 V1.0 (PATCHES_V1): the L0 home's paths as this home holds them")]}
    devof = {hp: dp for hp, dp, role in plan}
    for hp, ps in EXTRA.items():
        src = open(os.path.join(FX, devof[hp]), encoding='utf-8').read()
        for o, w in ps:
            if src.count(o) != 1:
                manual.append('%s: a mapping patch\'s old text is not found once' % hp); continue
            pat.setdefault(hp, []).append(dict(old=o, new=w, why=WHY)); n += 1
    doc = ('Metric_Production / layer0 V1.0 (LAYERS 30 Oct 2026): written by bin/make_layer0_patches_v1.py, never typed. The only changes made to '
           'copied files: a machine path in a code literal replaced by the value layer0.sh exports from the settings (L0_FX = this home\'s tree/, '
           'L0_FOR = FOR_ROOT, L0_BOARDS = the boards folder of RUNS, L0_SCRATCH = SCRATCH). Each old is found exactly once in its dev source.')
    with open(dst + '.tmp', 'w') as f:
        json.dump(dict(doc=doc, patches=pat, manual=manual), f, indent=1, sort_keys=True)
    os.replace(dst + '.tmp', dst)
    print('PATCHES: %d changes in %d files; %d MANUAL literals%s' % (n, len(pat), len(manual), (': ' + ' | '.join(manual[:8])) if manual else ''))
    return 3 if manual else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
