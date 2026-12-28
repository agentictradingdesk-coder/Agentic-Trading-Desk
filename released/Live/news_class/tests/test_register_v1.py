#!/usr/bin/env python3
"""test_register_v1.py (Live/news_feed, news_class and feed_refill: ONE file, the same bytes in each of the three homes; a helper of the
LIVE4 seat, 31 Oct 2026; adapted from Live/feed's tests/test_register_v1.py, itself UI2's guard G15): THE AGENT FILES ARE TRUE.
.
A register or a playbook that names a file, a function or a test that is not there sends the next agent the wrong way, so this check
fails the run then. Nothing of the tool is imported or run: python files are read with ast, the .sh, the plists and the pages as text.
The tool is the home's one <tool>.sh (the file holding VERSION=); every rule below reads that home only.
  R1 REGISTER.tsv has the 7 columns (id i_want_to do_this files py test never) and unique ids
  R2 every file it names exists in this home (a name with <...> is a pattern; team/... is the dev tree outside the home: not checked)
  R3 every py entry file:name exists: a top-level def, class or assignment of that file, Class.method, or a name the file's __all__
     re-exports; in a .sh file a function name() or a NAME= line
  R4 every test it names exists (a file, or file:name as in R3)
  R5 TOOL.json and TOOL_CARD.md. TOOL.json is valid JSON with the required keys; tool and command name this home's <tool>.sh; version is
     the .sh's VERSION; subcommands are exactly the .sh's (each with args starting <settings>, writes, and exit codes among 0 2 3 that
     hold 2: the .sh reads the settings before any subcommand); every settings key a path starts with (NEWS_ROOT/..., OUT/...) is in the
     .sh's KEYS. service (when there): its installed plist template (tree/**/installed_*/<label>.plist) has that Label, runs the entry's
     file, has no UserName when domain is gui (a LaunchAgent), every --flag and literal value of its args is a text of bin/render_v1.py,
     every --flag a text of the entry. Every other block with an entry (history, gold_draw) and every runner: the file exists and each
     --flag is a text of it; a runner is called by the .sh. reader and api: each function exists in the module (through __all__ one
     import away) and the parameters TOOL.json gives are its first parameters, in order. data_dictionary: each code/<file> it names
     exists, each NAME after a .py is in that file and a (n) after a NAME is the length of that list. dictionaries names REGISTER.tsv,
     DATA_DICTIONARY.tsv, TOOL_CARD.md and this guard. TOOL_CARD.md: each home path in backticks (code/..., tests/..., a top file such
     as REGISTER.tsv) exists (file:name as in R3), each
     `<module>.<function>(` is in code/<module>.py, each bare `<function>(` in some code/ module, each `<tool>.sh a|b` names real
     subcommands.
  R6 DATA_DICTIONARY.tsv has the 6 columns (file field meaning type_or_unit source read_by), every source names an existing module (a
     file, or file:name as in R3), and a file that starts with <KEY> names a settings key of the .sh
  R7 (only with --area) the Live area's pages AGENTS.md and PLAYBOOK.md: every `<tool>/...` path in backticks exists in this home
     (file:name as in R3); an area page they name (a bare *.md) exists in the area; a home path written without its tool folder (code/,
     tests/, bin/, tree/, settings/, docs/) and a bare python file name are refused (an agent would look in the wrong folder); in code
     blocks every `<tool>.sh <subcommand>` is real and every `<tool>/...` path exists (the pages' other code blocks belong to other tools)
  TEETH: a planted wrong name of each kind, written into a copy under <work>, must each fail.
USE: python3 -B tests/test_register_v1.py <home> <work folder> [--area DIR[:DIR...]] [--register FILE]
     exit 0 = every check true and every plant caught; 1 = a problem (listed); 2 = refused (arguments, no <tool>.sh, a plant found no
     target)
--area: the Live area folder(s), searched in order (on the Mac the release's or GitHub's Live folder). Without it R7 does not run:
units runs inside the home only (reading the area from the dev tree would break the isolation proof). --register: check another
REGISTER file in place of the home's (to show a planted wrong name fails)."""
import ast
import json
import os
import plistlib
import re
import sys

COLS = ['id', 'i_want_to', 'do_this', 'files', 'py', 'test', 'never']
DD_COLS = ['file', 'field', 'meaning', 'type_or_unit', 'source', 'read_by']
TOOL_KEYS = ('tool', 'version', 'owner', 'answers', 'command', 'subcommands', 'data_dictionary', 'dictionaries')
SUB_KEYS = ('args', 'writes', 'exit')
EXITS = {0, 2, 3}
DICTS = (('extend', 'REGISTER.tsv'), ('files_and_fields', 'DATA_DICTIONARY.tsv'), ('card', 'TOOL_CARD.md'),
         ('guard', 'tests/test_register_v1.py'))
VERSION = re.compile(r'\bVERSION=(V[0-9.]+)')
SH_KEYS = re.compile(r'^KEYS=" ([A-Z0-9_ ]+) "', re.M)
SH_FUNC = re.compile(r'^([A-Za-z_]\w*)\(\)', re.M)
SH_VAR = re.compile(r'(?:^|;\s*)([A-Z_][A-Z0-9_]*)=', re.M)
CASE_ARM = re.compile(r'^  ([a-z]+)\)', re.M)
FLAG = re.compile(r'--[a-z][a-z0-9-]*')
KEY_PATH = re.compile(r'(?:^|[\s,(\[])([A-Z][A-Z0-9_]*)/')
DD_NAMES = re.compile(r'(code/[\w./-]+\.py)((?:[ ,]+[A-Z][A-Z0-9_]+(?: \(\d+\))?)+)')
DD_FILES = re.compile(r'\b(code/[\w./-]+\.\w+)')
HOME_DIRS = ('code/', 'tests/', 'bin/', 'tree/', 'settings/', 'docs/')
AREA_PAGES = ('AGENTS.md', 'PLAYBOOK.md')
SPAN = re.compile(r'`([^`\n]+)`')
BARE_PY = re.compile(r'^[\w.]+\.py(:[\w.]+)?$')
MOD_CALL = re.compile(r'^(\w+)\.(\w+)\(')
BARE_CALL = re.compile(r'^(\w+)\(')
TOP_FILE = re.compile(r'^[\w.-]+\.(tsv|json|md|sh)$')                 # a file at the top of the home: REGISTER.tsv, TOOL.json, ...
_NAMES, _TREES = {}, {}


def rows(path):
    """the header and the rows of a TSV, comment lines (#) and empty lines skipped"""
    lines = [l.rstrip('\n') for l in open(path, encoding='utf-8') if l.strip() and not l.startswith('#')]
    return lines[0].split('\t'), [l.split('\t') for l in lines[1:]]


def parse(path):
    if path not in _TREES:
        _TREES[path] = ast.parse(open(path, encoding='utf-8').read())
    return _TREES[path]


def py_names(path):
    """top-level def, class and assignment names of a python file, Class.method, and the names of its __all__; read with ast"""
    out = set()
    for n in parse(path).body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(n.name)
            if isinstance(n, ast.ClassDef):
                out |= {'%s.%s' % (n.name, m.name) for m in n.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))}
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                for x in (t.elts if isinstance(t, ast.Tuple) else [t]):
                    if isinstance(x, ast.Name):
                        out.add(x.id)
                        if x.id == '__all__' and isinstance(n.value, (ast.List, ast.Tuple)):
                            out |= {e.value for e in n.value.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)}
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
            out.add(n.target.id)
    return out


def texts(path):
    """every string constant of a python file (its flags, labels and literal values)"""
    return {n.value for n in ast.walk(parse(path)) if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def sh_names(path):
    text = open(path, encoding='utf-8').read()
    return set(SH_FUNC.findall(text)) | set(SH_VAR.findall(text))


def names(path):
    if path not in _NAMES:
        _NAMES[path] = sh_names(path) if path.endswith('.sh') else py_names(path)
    return _NAMES[path]


def check_ref(home, ref, where, bad, need_file=False):
    """ref = 'file' or 'file:name' relative to home; a pattern (<...>) or a dev-tree path (team/...) is not checked"""
    f, _, name = ref.partition(':')
    if not f or '<' in f or f.startswith('team/'):
        return
    p = os.path.join(home, f)
    if not os.path.exists(p):
        bad.append('%s: %s missing' % (where, f)); return
    if (name or need_file) and not os.path.isfile(p):
        bad.append('%s: %s is not a file' % (where, f)); return
    if name and name not in names(p):
        bad.append('%s: %s has no top-level %s' % (where, f, name))


def parts(cell):
    return [x.strip() for x in cell.split(';') if x.strip()]


def check_register(home, register):
    bad = []
    head, rs = rows(register)
    if head != COLS:
        return ['R1 REGISTER header %s, want %s' % (head, COLS)]
    ids = [r[0] for r in rs]
    if len(set(ids)) != len(ids):
        bad.append('R1 an id twice')
    for r in rs:
        if len(r) != len(COLS):
            bad.append('R1 %s has %d columns, want %d' % (r[0], len(r), len(COLS))); continue
        rid = r[0]
        if not all(c.strip() for c in r[:4]):
            bad.append('R1 %s has an empty id, i_want_to, do_this or files' % rid)
        for f in parts(r[3]):
            check_ref(home, f, 'R2 %s file' % rid, bad)
        for e in parts(r[4]):
            if ':' not in e:
                bad.append('R3 %s py %s is not file:name' % (rid, e)); continue
            check_ref(home, e, 'R3 %s py' % rid, bad)
        for t in parts(r[5]):
            check_ref(home, t, 'R4 %s test' % rid, bad, need_file=True)
    return bad


def the_sh(home):
    """the home's one command: (tool name, .sh file name); None when there is not exactly one <tool>.sh holding VERSION="""
    sh = [f for f in sorted(os.listdir(home)) if f.endswith('.sh') and os.path.isfile(os.path.join(home, f))
          and VERSION.search(open(os.path.join(home, f), encoding='utf-8').read())]
    return (sh[0][:-3], sh[0]) if len(sh) == 1 else None


def sh_facts(home):
    """(subcommands of the final case "$CMD" in ... esac, VERSION, KEYS) of the home's .sh"""
    text = open(os.path.join(home, the_sh(home)[1]), encoding='utf-8').read()
    i = text.rfind('case "$CMD" in')
    arms = set(CASE_ARM.findall(text[i:text.find('esac', i)])) if i >= 0 else set()
    m, k = VERSION.search(text), SH_KEYS.search(text)
    return arms, (m.group(1) if m else None), (set(k.group(1).split()) if k else set())


def key_paths(text, keys, where, bad):
    for k in KEY_PATH.findall(text):
        if k not in keys:
            bad.append('%s: %s/ is not a settings key of the .sh' % (where, k))


def template(home, label):
    """the installed plist template of a service: tree/**/installed_*/<label>.plist (exactly one)"""
    got = []
    for root, dirs, files in os.walk(os.path.join(home, 'tree')):
        dirs.sort()
        if os.path.basename(root).startswith('installed_') and label + '.plist' in files:
            got.append(os.path.join(root, label + '.plist'))
    return got


def resolve_def(home, module, name):
    """the def node of name in module (a path in home), following one 'from x import name' of the code/ folder (a re-export)"""
    p = os.path.join(home, module)
    for n in parse(p).body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
            return n
    for n in parse(p).body:
        if isinstance(n, ast.ImportFrom) and n.module and any((a.asname or a.name) == name for a in n.names):
            src = os.path.join(os.path.dirname(p), n.module + '.py')
            real = [a.name for a in n.names if (a.asname or a.name) == name][0]
            if os.path.isfile(src):
                for m in parse(src).body:
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.name == real:
                        return m
    return None


def sig_params(sig):
    """'(a, b=1, c=()) -> x' -> ['a', 'b', 'c']"""
    if '(' not in sig:
        return None
    s, depth, cur, out = sig[sig.index('(') + 1:], 0, '', []
    for ch in s:
        if ch in '([{':
            depth += 1
        elif ch in ')]}':
            if depth == 0:
                break
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += ch
    out.append(cur)
    return [x.split('=')[0].strip() for x in out if x.strip()]


def check_functions(home, block, where, bad):
    mod = block.get('module', '')
    check_ref(home, mod, '%s module' % where, bad, need_file=True)
    if not os.path.isfile(os.path.join(home, mod)):
        return
    for fn, sig in sorted(block.get('functions', {}).items()):
        d = resolve_def(home, mod, fn)
        if d is None:
            bad.append('%s: %s has no function %s (nor a re-export of one)' % (where, mod, fn)); continue
        want, have = sig_params(sig), [a.arg for a in d.args.args]
        if want is not None and have[:len(want)] != want:
            bad.append('%s: %s%s, the code has %s(%s)' % (where, fn, sig.split(')')[0] + ')', fn, ', '.join(have)))


def check_card(home, card, tool, subs, bad):
    code = os.path.join(home, 'code')
    mods = sorted(f for f in os.listdir(code) if f.endswith('.py')) if os.path.isdir(code) else []
    for i, line in enumerate(open(card, encoding='utf-8'), 1):
        w = 'R5 TOOL_CARD.md:%d' % i
        for s in SPAN.findall(line):
            s = s.strip()
            toks = s.split()
            for k, t in enumerate(toks):
                if (t == tool + '.sh' or t.endswith('/' + tool + '.sh')) and k + 1 < len(toks) and not toks[k + 1].startswith(('<', '$')):
                    for sub in toks[k + 1].split('|'):
                        if sub not in subs:
                            bad.append('%s: %s.sh has no subcommand %s' % (w, tool, sub))
            m, b = MOD_CALL.match(s), BARE_CALL.match(s)
            if m:
                check_ref(home, 'code/%s.py:%s' % m.groups(), w, bad)
            elif b:
                if not any(b.group(1) in names(os.path.join(code, f)) for f in mods):
                    bad.append('%s: no module of code/ has a top-level %s' % (w, b.group(1)))
            elif ' ' not in s and not s.startswith(('/', '~')) and '<' not in s and '*' not in s:
                if s.startswith(HOME_DIRS) or s == tool + '.sh' or TOP_FILE.match(s):
                    check_ref(home, s, w, bad)


def check_tool(home, tool_json, card):
    try:
        tj = json.load(open(tool_json, encoding='utf-8'))
    except (OSError, ValueError) as e:
        return ['R5 TOOL.json does not load: %s' % e]
    bad = ['R5 TOOL.json has no key %s' % k for k in TOOL_KEYS if k not in tj]
    if bad:
        return bad
    tool, sh = the_sh(home)
    subs, version, keys = sh_facts(home)
    if tj['tool'] != tool or tj['command'] != sh:
        bad.append('R5 TOOL.json tool %s, command %s; the home has %s' % (tj['tool'], tj['command'], sh))
    if tj['version'] != version:
        bad.append('R5 TOOL.json version %s, %s VERSION %s' % (tj['version'], sh, version))
    if set(tj['subcommands']) != subs:
        bad.append('R5 TOOL.json subcommands %s, %s has %s' % (sorted(tj['subcommands']), sh, sorted(subs)))
    for c, v in sorted(tj['subcommands'].items()):
        if not isinstance(v, dict) or any(k not in v for k in SUB_KEYS):
            bad.append('R5 subcommand %s lacks one of %s' % (c, SUB_KEYS)); continue
        if not v['args'] or v['args'][0] != '<settings>':
            bad.append('R5 subcommand %s: its first argument is not <settings>' % c)
        if not set(v['exit']) <= EXITS or 2 not in v['exit']:
            bad.append('R5 subcommand %s exit %s: want codes of %s, 2 among them (the settings are read first)' % (c, v['exit'], sorted(EXITS)))
        for wr in v['writes']:
            key_paths(wr, keys, 'R5 subcommand %s writes %s' % (c, wr), bad)
    for k, v in sorted(tj.get('outputs', {}).items()):
        key_paths(v, keys, 'R5 outputs.%s' % k, bad)
    for k, v in sorted(tj.items()):
        if not (isinstance(v, dict) and 'entry' in v):
            continue
        check_ref(home, v['entry'], 'R5 %s entry' % k, bad, need_file=True)
        ep = os.path.join(home, v['entry'])
        if not os.path.isfile(ep):
            continue
        flags = set(FLAG.findall(' '.join(v.get('args', []))))
        for f in sorted(flags - texts(ep)):
            bad.append('R5 %s args: %s is not a flag of %s' % (k, f, v['entry']))
    svc = tj.get('service')
    if svc is not None:
        found = template(home, svc.get('label', ''))
        if len(found) != 1:
            bad.append('R5 service %s: %d installed plist templates found under tree/' % (svc.get('label'), len(found)))
        else:
            t = plistlib.load(open(found[0], 'rb'))
            if t.get('Label') != svc['label']:
                bad.append('R5 service label %s, its template says %s' % (svc['label'], t.get('Label')))
            if os.path.basename(t['ProgramArguments'][2]) != os.path.basename(svc['entry']):
                bad.append('R5 service entry %s, its template runs %s' % (svc['entry'], t['ProgramArguments'][2]))
            if (svc.get('domain') == 'gui') == ('UserName' in t):
                bad.append('R5 service domain %s, its template %s UserName' % (svc.get('domain'), 'has' if 'UserName' in t else 'has no'))
        rp = os.path.join(home, 'bin', 'render_v1.py')
        if not os.path.isfile(rp):
            bad.append('R5 service: bin/render_v1.py missing')
        else:
            rt = texts(rp)
            if svc['label'] not in rt:
                bad.append('R5 service label %s is not a text of bin/render_v1.py' % svc['label'])
            for a in svc.get('args', []):
                if '<' not in a and a not in rt:
                    bad.append('R5 service args: %s is not passed by bin/render_v1.py' % a)
    for rf, txt in sorted(tj.get('runners', {}).items()):
        check_ref(home, rf, 'R5 runner', bad, need_file=True)
        p = os.path.join(home, rf)
        if os.path.isfile(p):
            for f in sorted(set(FLAG.findall(txt)) - texts(p)):
                bad.append('R5 runner %s: %s is not a flag of it' % (rf, f))
            if os.path.basename(rf) not in open(os.path.join(home, sh), encoding='utf-8').read():
                bad.append('R5 runner %s is not called by %s' % (rf, sh))
    for k in ('reader', 'api'):
        if k in tj:
            check_functions(home, tj[k], 'R5 %s' % k, bad)
    ddt = tj['data_dictionary']
    for f in DD_FILES.findall(ddt):
        check_ref(home, f, 'R5 data_dictionary', bad, need_file=True)
    for f, tail in DD_NAMES.findall(ddt):
        p = os.path.join(home, f)
        if not os.path.isfile(p):
            continue
        for nm, n in re.findall(r'([A-Z][A-Z0-9_]+)(?: \((\d+)\))?', tail):
            if nm not in names(p):
                bad.append('R5 data_dictionary: %s has no top-level %s' % (f, nm)); continue
            if n:
                for node in parse(p).body:
                    if isinstance(node, ast.Assign) and any(isinstance(x, ast.Name) and x.id == nm for x in node.targets) \
                            and isinstance(node.value, (ast.List, ast.Tuple)) and len(node.value.elts) != int(n):
                        bad.append('R5 data_dictionary: %s %s has %d entries, not %s' % (f, nm, len(node.value.elts), n))
    d = tj['dictionaries']
    for k, want in DICTS:
        if not isinstance(d, dict) or d.get(k) != want:
            bad.append('R5 dictionaries.%s is %r, want %s' % (k, d.get(k) if isinstance(d, dict) else None, want))
        check_ref(home, want, 'R5 dictionaries', bad, need_file=True)
    if os.path.isfile(card):
        check_card(home, card, tool, subs, bad)
    return bad


def check_dd(home, dd):
    head, rs = rows(dd)
    if head != DD_COLS:
        return ['R6 DATA_DICTIONARY header %s, want %s' % (head, DD_COLS)]
    keys = sh_facts(home)[2]
    bad = []
    for i, r in enumerate(rs, 1):
        if len(r) != len(DD_COLS):
            bad.append('R6 row %d (%s) has %d columns' % (i, r[0], len(r))); continue
        if not parts(r[4]):
            bad.append('R6 row %d (%s %s) names no source' % (i, r[0], r[1]))
        for src in parts(r[4]):
            check_ref(home, src, 'R6 row %d (%s %s) source' % (i, r[0], r[1]), bad)
        m = re.match(r'<([A-Z][A-Z0-9_]*)>', r[0])
        if m and m.group(1) not in keys:
            bad.append('R6 row %d (%s): %s is not a settings key of the .sh' % (i, r[0], m.group(1)))
    return bad


def find_page(area_dirs, name):
    for d in area_dirs:
        p = os.path.join(d, name)
        if os.path.isfile(p):
            return p
    return None


def check_area(home, pages, area_dirs):
    """pages: {page name: path}. Returns the problems of R7."""
    bad = []
    tool = the_sh(home)[0]
    pre = tool + '/'
    subs = sh_facts(home)[0]
    for page in AREA_PAGES:
        p = pages.get(page)
        if p is None or not os.path.isfile(p):
            bad.append('R7 area page %s not found in %s' % (page, ':'.join(area_dirs))); continue
        fence = False
        for i, line in enumerate(open(p, encoding='utf-8'), 1):
            w = 'R7 %s:%d' % (page, i)
            if line.lstrip().startswith('```'):
                fence = not fence; continue
            if fence:
                code_line(home, tool, line.split(' #')[0], subs, w, bad); continue
            for s in SPAN.findall(line):
                s = s.strip()
                if ' ' in s:
                    code_line(home, tool, s, subs, w, bad); continue
                if s.startswith(('/', '~')) or '<' in s or '*' in s:
                    continue                                          # a Mac path or a pattern
                if s.startswith(pre):
                    check_ref(home, s[len(pre):], w, bad)
                elif s.endswith('.md') and '/' not in s:
                    if find_page(area_dirs, s) is None:
                        bad.append('%s: area page %s missing (a home file is written %s%s)' % (w, s, pre, s))
                elif s.startswith(HOME_DIRS):
                    bad.append('%s: %s is a home path: write it <tool>/%s (%s%s for this tool)' % (w, s, s, pre, s))
                elif BARE_PY.match(s):
                    bad.append('%s: %s is a bare python name: write its path <tool>/...' % (w, s))
    return bad


def code_line(home, tool, line, subs, w, bad):
    tok = [t.strip('"\'(),;') for t in line.split()]
    pre = tool + '/'
    for i, t in enumerate(tok):
        if (t == tool + '.sh' or t.endswith('/' + tool + '.sh')) and i + 1 < len(tok) and not tok[i + 1].startswith(('<', '$')):
            if tok[i + 1] not in subs:
                bad.append('%s: %s.sh has no subcommand %s' % (w, tool, tok[i + 1]))
        if '<' in t or t.startswith(('/', '~')):
            continue
        if t.startswith(pre) and t != pre:
            check_ref(home, t[len(pre):], w, bad)


def run_all(home, register, tool_json, dd, card, pages=None, area_dirs=None):
    _NAMES.clear(); _TREES.clear()
    bad = check_register(home, register) + check_tool(home, tool_json, card) + check_dd(home, dd)
    if area_dirs:
        bad += check_area(home, pages, area_dirs)
    return bad


def plant_tsv(text, cols, col, tail):
    """the text with ONE planted mistake: the first checkable entry of column col in the first row that has one gets tail"""
    lines = text.split('\n')
    for i, l in enumerate(lines):
        c = l.split('\t')
        if l.startswith('#') or len(c) != len(cols) or c[0] == cols[0]:
            continue
        ps = parts(c[col])
        ok = [x for x in ps if '<' not in x and not x.startswith('team/')]
        if ok:
            c[col] = ';'.join(x + tail if x == ok[0] else x for x in ps)
            return '\n'.join(lines[:i] + ['\t'.join(c)] + lines[i + 1:])
    return None


def first_entry(text, cols, col, start=''):
    for l in text.split('\n'):
        c = l.split('\t')
        if l.startswith('#') or len(c) != len(cols) or c[0] == cols[0]:
            continue
        for x in parts(c[col]):
            if x.startswith(start) and '<' not in x:
                return x
    return None


def main(argv):
    a = list(argv); area = register = None
    if '--area' in a:
        i = a.index('--area'); area = [os.path.abspath(x) for x in a[i + 1].split(':')]; del a[i:i + 2]
    if '--register' in a:
        i = a.index('--register'); register = os.path.abspath(a[i + 1]); del a[i:i + 2]
    if len(a) != 2:
        print(__doc__); return 2
    home, work = os.path.abspath(a[0]), os.path.abspath(a[1])
    if the_sh(home) is None:
        print('STOP: %s holds no single <tool>.sh with VERSION=' % home); return 2
    tool, sh = the_sh(home)
    reg = register or os.path.join(home, 'REGISTER.tsv')
    tool_json, dd, card = (os.path.join(home, x) for x in ('TOOL.json', 'DATA_DICTIONARY.tsv', 'TOOL_CARD.md'))
    pages = {p: find_page(area, p) for p in AREA_PAGES} if area else {}
    bad = run_all(home, reg, tool_json, dd, card, pages, area)
    print('REAL %s: REGISTER %s (%d rows), TOOL.json, TOOL_CARD.md, DATA_DICTIONARY.tsv (%d rows)%s: %d problems' % (
        tool, os.path.relpath(reg, home) if reg.startswith(home + os.sep) else reg, len(rows(reg)[1]), len(rows(dd)[1]),
        (', area %s' % ' '.join(p for p in pages.values() if p)) if area else ' (area pages not checked: no --area)', len(bad)))
    for b in bad:
        print('  ' + b)
    os.makedirs(work, exist_ok=True)
    plants = []                                                       # (what, the rule that must catch it, files to check instead)

    def keep(name, text):
        p = os.path.join(work, name)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(text)
        return p
    reg_text, dd_text = open(reg, encoding='utf-8').read(), open(dd, encoding='utf-8').read()
    for what, col, tail, tag in (('a missing file', 3, '_missing', 'R2'), ('a missing function', 4, 'z', 'R3'),
                                 ('a missing test', 5, '.missing', 'R4')):
        t = plant_tsv(reg_text, COLS, col, tail)
        if t is None:
            print('STOP plant %r: no REGISTER row names that kind' % what); return 2
        plants.append((what, tag, dict(register=keep('REGISTER_plant_%s.tsv' % tag, t))))
    tj = json.load(open(tool_json, encoding='utf-8'))

    def tplant(name, what, change):
        t = json.loads(json.dumps(tj)); change(t)
        plants.append((what, 'R5', dict(tool_json=keep('TOOL_plant_%s.json' % name, json.dumps(t)))))
    tplant('cmd', 'a subcommand %s does not have' % sh, lambda t: t['subcommands'].update(bogus=dict(args=['<settings>'], writes=[], exit=[0, 2])))
    tplant('version', 'a version that is not the .sh VERSION', lambda t: t.update(version=t['version'] + '.9'))
    tplant('exit', 'a subcommand without exit 2', lambda t: t['subcommands']['check'].update(exit=[0, 3]))
    if 'service' in tj:
        tplant('entry', 'a service entry that is not there', lambda t: t['service'].update(entry=t['service']['entry'] + '_missing'))
        tplant('flag', 'a service flag the entry and the render do not have', lambda t: t['service']['args'].append('--planted-flag'))
    elif tj.get('runners'):
        r0 = sorted(tj['runners'])[0]
        tplant('entry', 'a runner that is not there', lambda t: t['runners'].update({r0 + '_missing': t['runners'].pop(r0)}))
        tplant('flag', 'a runner flag the runner does not have', lambda t: t['runners'].update({r0: t['runners'][r0] + ' --planted-flag'}))
    else:
        print('STOP plant: TOOL.json has neither a service nor runners'); return 2
    for k in ('reader', 'api'):
        if k in tj and tj[k].get('functions'):
            f0 = sorted(tj[k]['functions'])[0]
            tplant(k + '_fn', 'TOOL.json %s: a function that is not there' % k, lambda t, k=k, f0=f0: t[k]['functions'].update({f0 + 'z': t[k]['functions'].pop(f0)}))
            tplant(k + '_param', 'TOOL.json %s: a parameter the code does not have' % k,
                   lambda t, k=k, f0=f0: t[k]['functions'].update({f0: '(planted_param, ' + t[k]['functions'][f0].split('(', 1)[1]}))
    if re.search(r'[A-Z_]+ \(\d+\)', tj['data_dictionary']):
        tplant('dd_count', 'a data_dictionary list length that is not the code\'s',
               lambda t: t.update(data_dictionary=re.sub(r'\((\d+)\)', lambda m: '(%d)' % (int(m.group(1)) + 1), t['data_dictionary'], count=1)))
    card_text = open(card, encoding='utf-8').read()
    plants.append(('a card subcommand that is not there', 'R5',
                   dict(card=keep('TOOL_CARD_plant_cmd.md', card_text + '\nPlanted: `bash %s bogus <settings>`.\n' % sh))))
    t = plant_tsv(dd_text, DD_COLS, 4, 'z')
    if t is None:
        print('STOP plant: no DATA_DICTIONARY row with a source'); return 2
    plants.append(('a dictionary source that is not there', 'R6', dict(dd=keep('DATA_DICTIONARY_plant_src.tsv', t))))
    plants.append(('a dictionary file under a settings key the .sh does not have', 'R6',
                   dict(dd=keep('DATA_DICTIONARY_plant_key.tsv', dd_text.rstrip('\n') + '\n<NO_SUCH_KEY>/x\t(the file)\tplanted\ttext\t%s\t\n' % sh))))
    if area:
        pb = pages.get('PLAYBOOK.md')
        text = open(pb, encoding='utf-8').read() if pb else ''
        fn, cf = first_entry(reg_text, COLS, 4, 'code/'), first_entry(reg_text, COLS, 3, 'code/')
        if fn is None or cf is None:
            print('STOP plant: REGISTER names no code/ file and function to plant in the playbook'); return 2
        plants.append(('a playbook function that is not there', 'R7',
                        dict(pages=dict(pages, **{'PLAYBOOK.md': keep('PLAYBOOK_plant_fn.md', text + '\nPlanted: `%s%sz`.\n' % (tool + '/', fn))}))))
        plants.append(('a home path written without %s/' % tool, 'R7',
                        dict(pages=dict(pages, **{'PLAYBOOK.md': keep('PLAYBOOK_plant_prefix.md', text + '\nPlanted: `%s`.\n' % cf)}))))
        plants.append(('a %s subcommand that is not there' % sh, 'R7',
                       dict(pages=dict(pages, **{'PLAYBOOK.md': keep('PLAYBOOK_plant_cmd.md', text + '\n```\nbash %s/%s bogus settings/SETTINGS_MAC_MINI.env\n```\n' % (tool, sh))}))))
    alive = 0
    for what, tag, over in plants:
        kw = dict(register=reg, tool_json=tool_json, dd=dd, card=card, pages=pages, area_dirs=area); kw.update(over)
        caught = any(b.startswith(tag) for b in run_all(home, **kw))
        alive += not caught
        print('%s plant: %s' % ('CAUGHT' if caught else 'ALIVE ', what))
    ok = not bad and not alive
    print('AGENT FILES %s (%s): %d problems; teeth %d of %d%s' % ('OK' if ok else 'FAIL', tool, len(bad), len(plants) - alive, len(plants),
                                                                 '' if area else '; area pages not checked (give --area)'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
