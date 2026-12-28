#!/usr/bin/env python3
"""test_register_v1.py (Live/live_layer V1.2, LIVE4 helper 31 Oct 2026; V1.2.2 31 Oct: the guard of every agent file, feed's rules R1-R7
made for this home): THE AGENT FILES ARE TRUE. : agents that add anything later must find out quickly how (AGENTS.md + TSV
registers + documents). A register, a tool file, a dictionary, a card or an area page that names a file, a function, a command or a test
that is not there sends the next agent the wrong way, so this check fails the run then. Nothing of the live layer is imported or run:
python files are read with ast, live_layer.sh and the plist as text.
  R1 REGISTER.tsv has the 7 columns (id i_want_to do_this files py test never), unique ids, every row 7 cells, id to files not empty
  R2 every file it names exists in this home (a note in brackets is dropped)
  R3 every py entry <file>:<name>, <name> is defined in that file (a def, a class, a Class.method, a top-level assignment or an imported
     name: read by AST); the file is found among the row's files, else in code/, tests/ll/, tests/, bin/
  R4 every test file it names exists
  R5 TOOL.json is valid JSON with the required keys; its commands are exactly live_layer.sh's subcommands, each one's args are the usage
     line of live_layer.sh's header and its usage says live_layer.sh <command> <args>; its version is live_layer.sh's VERSION; its exit
     codes are the header's Exit line; every paths.<x>.setting is a settings key of live_layer.sh (KEYS); the one service: its label and
     script are what bin/render_v1.py writes into the plist (Label, ProgramArguments, WorkingDirectory) and what the header's Service
     line says, the script exists, its kind and root_needed are the installed plist template's; every outputs[].source exists (as R6),
     or source_other_tool names the other tool; every outputs[].fields_in is a file of DATA_DICTIONARY.tsv; the dictionaries name
     REGISTER.tsv, DATA_DICTIONARY.tsv, TOOL_CARD.md and this guard
  R6 DATA_DICTIONARY.tsv has the 6 columns (file field meaning type_or_unit source read_by); every row names a source and every source
     exists: a file of this home, or file:name (a def, class, Class.method, assignment of a .py; a name() or NAME= of a .sh); every file it
     lists is named by an output's fields_in in TOOL.json (the two never drift apart)
  R7 (only with --area) the Live area's pages AGENTS.md and PLAYBOOK.md: every `live_layer/...` path in backticks exists in this home
     (file:name as in R6); an area page they name (a bare *.md) exists in the area; a home path written without live_layer/ (code/,
     tests/, bin/, tree/, settings/, docs/) and a bare python file name are refused (an agent would look in the wrong folder); in code
     blocks every `live_layer.sh <subcommand>` is real and every live_layer/ path exists. Other tools' paths (feed/, news_feed/ ...) are
     their guards'. A NOTE (not a problem) when AGENTS.md's live_layer row still says its agent files are not made
  R8 TOOL_CARD.md and TOOL.json: every `live_layer.sh <subcommand>` the card names is real; every home path in the card's backticks
     exists; every REGISTER row id (LL-R<n>) either names is a row of REGISTER.tsv
  TEETH: a planted wrong name of each kind, written into a copy, must each fail (feed's plants, plus this home's: the service script
  render does not make, a command's args, a version, a fields_in, a dictionary row no output names, a card row id).
USE: python3 -B tests/test_register_v1.py                  every check and every tooth as unit tests (live_layer.sh units runs this)
     python3 -B tests/test_register_v1.py REGISTER.tsv     that register only, listed (R1-R4; exit 0 = every name found)
     python3 -B tests/test_register_v1.py [--area DIR[:DIR...]] [--work DIR] --report
                                                           every check and tooth, printed as feed's guard does; --area runs R7 on the
                                                           Live area folder(s), searched in order (--area alone implies --report)
     exit 0 = every check true and every plant caught; 1 = a problem (listed); 2 = refused (arguments, a plant found no target)
Without --area R7 does not run: units runs inside the home only (reading the area from the dev tree would break the isolation proof)."""
import ast
import json
import os
import plistlib
import re
import sys
import tempfile
import unittest

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(HOME, 'REGISTER.tsv')
SEARCH = ('code', os.path.join('tests', 'll'), 'tests', 'bin')
COLS = ['id', 'i_want_to', 'do_this', 'files', 'py', 'test', 'never']
DD_COLS = ['file', 'field', 'meaning', 'type_or_unit', 'source', 'read_by']
TOOL_KEYS = ('tool', 'version', 'owner_seat', 'paths', 'commands', 'services', 'outputs', 'exit_codes', 'dictionaries')
PATH_KEYS = ('release', 'github', 'dev', 'settings', 'out_root', 'state_dir', 'spill_dir', 'log_dir', 'render_dir', 'out')
CMD_KEYS = ('usage', 'args', 'does', 'writes', 'exit')
SVC_KEYS = ('label', 'name', 'script', 'working_dir', 'kind', 'root_needed')
OUT_KEYS = ('file', 'fields_in', 'is', 'read_by')
DICTS = (('extend', 'REGISTER.tsv'), ('files_and_fields', 'DATA_DICTIONARY.tsv'), ('card', 'TOOL_CARD.md'),
         ('guard', 'tests/test_register_v1.py'))
SH = 'live_layer.sh'
CASE = re.compile(r'^  ([a-z]+)\)', re.M)                                  # live_layer.sh's subcommands: "  check) cmd_check ;;"
VERSION = re.compile(r'\bVERSION=(V[0-9.]+)')                              # live_layer.sh: "...; VERSION=V1.2.2"
SH_KEYS = re.compile(r'^KEYS=" ([A-Z0-9_ ]+) "', re.M)                     # live_layer.sh: KEYS=" PYTHON FEED_ROOT ... "
USAGE = re.compile(r'^#\s+bash live_layer\.sh (\w+)\s+(\S.*?)(?:\s{2,}|$)', re.M)   # the header's usage lines
EXIT = re.compile(r'^# Exit: (.*)$', re.M)
SERVICE = re.compile(r'^# Service: (\S+) \((\S+)', re.M)
SH_FUNC = re.compile(r'^([A-Za-z_]\w*)\(\)', re.M)
SH_VAR = re.compile(r'(?:^|;\s*)([A-Z_][A-Z0-9_]*)=', re.M)
ROW_ID = re.compile(r'\bLL-R\d+\b')
HOME_DIRS = ('code/', 'tests/', 'bin/', 'tree/', 'settings/', 'docs/')
AREA_PAGES = ('AGENTS.md', 'PLAYBOOK.md')
SPAN = re.compile(r'`([^`\n]+)`')
BARE_PY = re.compile(r'^[\w.]+\.py(:[\w.]+)?$')
TEMPLATES = os.path.join('tree', 'team', 'LIVELAYER', 'launchd', 'installed_20261030')
PREFIX = 'live_layer/'
_NAMES = {}


# ------------------------------------------------------------------ reading
def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def rows(path):
    lines = [l for l in read(path).split('\n') if not l.startswith('#') and l.strip()]
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:]]


def raw(path):
    """the header and the rows of a TSV as cell lists, comment lines (#) and empty lines skipped"""
    lines = [l for l in read(path).split('\n') if l.strip() and not l.startswith('#')]
    return lines[0].split('\t'), [l.split('\t') for l in lines[1:]]


def clean(x):
    return re.sub(r'\s*\(.*?\)\s*$', '', re.sub(r'\s*\([^()]*\)', '', x)).strip()


def defined(path):
    """top-level def, class, Class.method, assignment (a name or a tuple of names) and imported names of a python file; by AST"""
    tree = ast.parse(read(path)); out = set()
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(n.name)
            if isinstance(n, ast.ClassDef):
                out |= {'%s.%s' % (n.name, m.name) for m in n.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))}
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                out |= {x.id for x in (t.elts if isinstance(t, ast.Tuple) else [t]) if isinstance(x, ast.Name)}
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
            out.add(n.target.id)
        elif isinstance(n, ast.ImportFrom):
            out |= {a.asname or a.name for a in n.names}                  # a name read on the module (ll_l3_price's PRC.<name>)
    return out


def sh_names(path):
    text = read(path)
    return set(SH_FUNC.findall(text)) | set(SH_VAR.findall(text))


def names(path):
    if path not in _NAMES:
        _NAMES[path] = sh_names(path) if path.endswith('.sh') else defined(path)
    return _NAMES[path]


def parts(cell):
    return [x.strip() for x in cell.split(';') if x.strip()]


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


# ------------------------------------------------------------------ R1-R4: the register
def find(base, row_files, home=HOME):
    for f in row_files:
        if os.path.basename(f) == base and os.path.isfile(os.path.join(home, f)):
            return os.path.join(home, f)
    for d in SEARCH:
        p = os.path.join(home, d, base)
        if os.path.isfile(p):
            return p
    return None


def check(path, home=HOME):
    """-> [why]: the register's shape (R1), every file (R2), file:name (R3) and test file (R4) resolved"""
    bad = []
    head, cells = raw(path)
    if head != COLS:
        return ['R1 REGISTER header %s, want %s' % (head, COLS)]
    ids = [c[0] for c in cells]
    for x in sorted({i for i in ids if ids.count(i) > 1}):
        bad.append('R1 id %s is in REGISTER twice' % x)
    for c in cells:
        if len(c) != len(COLS):
            bad.append('R1 %s has %d cells, want %d' % (c[0], len(c), len(COLS)))
        elif not all(x.strip() for x in c[:4]):
            bad.append('R1 %s has an empty id, i_want_to, do_this or files' % c[0])
    for r in rows(path):
        rid = r.get('id', '?'); files = [clean(x) for x in r.get('files', '').split(';') if clean(x)]
        for f in files:
            if not os.path.exists(os.path.join(home, f)):
                bad.append('%s files: %s is not in the home' % (rid, f))
        for part in [x.strip() for x in r.get('py', '').split(';') if x.strip()]:
            if ':' not in part:
                bad.append('%s py: %r is not <file>:<names>' % (rid, part)); continue
            base, nms = part.split(':', 1); p = find(base.strip(), files, home)
            if p is None:
                bad.append('%s py: %s found nowhere in the home' % (rid, base)); continue
            have = defined(p)
            for n in [clean(x) for x in nms.split(',') if clean(x)]:
                if n not in have:
                    bad.append('%s py: %s:%s is not defined there' % (rid, base.strip(), n))
        for t in re.findall(r'[\w./-]+\.py', r.get('test', '')):
            if not os.path.isfile(os.path.join(home, t)):
                bad.append('%s test: %s is not in the home' % (rid, t))
    return bad


# ------------------------------------------------------------------ R5: TOOL.json
def live_sh(home):
    """what live_layer.sh says of itself: subcommands, VERSION, KEYS, the header's usage args, Exit codes, the Service line"""
    text = read(os.path.join(home, SH))
    m, k, e, s = VERSION.search(text), SH_KEYS.search(text), EXIT.search(text), SERVICE.search(text)
    usage = {c: re.findall(r'<[^>]+>|[^\s<]+', a) for c, a in USAGE.findall(text)}
    exits = set(re.findall(r'(?:^|; )(\d+) ', e.group(1))) if e else set()
    return dict(subs=set(CASE.findall(text)), version=m.group(1) if m else None, keys=set(k.group(1).split()) if k else set(),
                usage=usage, exits=exits, service=(s.group(1), s.group(2)) if s else None)


def render_plist(home):
    """(Label, script path, working folder) that bin/render_v1.py writes into the plist, read by AST: pl.update(Label=<text>,
    WorkingDirectory=<var>, ProgramArguments=[..., os.path.join(<var>, <file>), ...]) and <var> = os.path.join(H, <folder>)"""
    tree = ast.parse(read(os.path.join(home, 'bin', 'render_v1.py')))
    folders = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and isinstance(n.value, ast.Call) \
                and isinstance(n.value.func, ast.Attribute) and n.value.func.attr == 'join' and len(n.value.args) >= 2 \
                and all(isinstance(a, ast.Constant) for a in n.value.args[1:]):
            folders[n.targets[0].id] = '/'.join(a.value for a in n.value.args[1:])
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'update':
            kw = {k.arg: k.value for k in n.keywords}
            if 'Label' not in kw or 'ProgramArguments' not in kw:
                continue
            label = kw['Label'].value if isinstance(kw['Label'], ast.Constant) else None
            wd = folders.get(kw['WorkingDirectory'].id) if isinstance(kw.get('WorkingDirectory'), ast.Name) else None
            script = None
            for e in getattr(kw['ProgramArguments'], 'elts', []):
                if isinstance(e, ast.Call) and getattr(e.func, 'attr', '') == 'join' and len(e.args) == 2 \
                        and isinstance(e.args[0], ast.Name) and isinstance(e.args[1], ast.Constant) and e.args[0].id in folders:
                    script = folders[e.args[0].id] + '/' + e.args[1].value
            return label, script, wd
    return None, None, None


def dd_files(dd):
    try:
        head, cells = raw(dd)
    except (OSError, IndexError):
        return set()
    return {c[0] for c in cells} if head == DD_COLS else set()


def check_tool(home, tool_json, dd):
    try:
        tj = json.loads(read(tool_json))
    except (OSError, ValueError) as e:
        return ['R5 TOOL.json does not load: %s' % e]
    bad = ['R5 TOOL.json has no key %s' % k for k in TOOL_KEYS if k not in tj]
    if bad:
        return bad
    sh = live_sh(home)
    if set(tj['commands']) != sh['subs']:
        bad.append('R5 TOOL.json commands %s, live_layer.sh has %s' % (sorted(tj['commands']), sorted(sh['subs'])))
    for c, v in sorted(tj['commands'].items()):
        if not isinstance(v, dict) or any(k not in v for k in CMD_KEYS):
            bad.append('R5 command %s lacks one of %s' % (c, CMD_KEYS)); continue
        want = sh['usage'].get(c)
        if want is None:
            bad.append('R5 command %s has no usage line in live_layer.sh\'s header' % c)
        elif v['args'] != want:
            bad.append('R5 command %s args %s, live_layer.sh\'s header says %s' % (c, v['args'], want))
        if not v['usage'].endswith('live_layer.sh %s %s' % (c, ' '.join(v['args']))):
            bad.append('R5 command %s: its usage %r does not end live_layer.sh %s %s' % (c, v['usage'], c, ' '.join(v['args'])))
        if not set(str(x) for x in v['exit']) <= sh['exits']:
            bad.append('R5 command %s exits %s, live_layer.sh\'s Exit line names %s' % (c, v['exit'], sorted(sh['exits'])))
    if tj['version'] != sh['version']:
        bad.append('R5 TOOL.json version %s, live_layer.sh VERSION %s' % (tj['version'], sh['version']))
    if set(tj['exit_codes']) != sh['exits']:
        bad.append('R5 exit_codes %s, live_layer.sh\'s Exit line names %s' % (sorted(tj['exit_codes']), sorted(sh['exits'])))
    for k in PATH_KEYS:
        if k not in tj['paths']:
            bad.append('R5 paths has no %s' % k)
    for k, v in sorted(tj['paths'].items()):
        if isinstance(v, dict):
            if 'setting' in v and v['setting'] not in sh['keys']:
                bad.append('R5 paths.%s: %s is not a settings key of live_layer.sh' % (k, v['setting']))
            for f in ('file', 'every_key'):
                if f in v:
                    check_ref(home, v[f], 'R5 paths.%s.%s' % (k, f), bad, need_file=True)
    label, script, wd = render_plist(home)
    if label is None or script is None:
        bad.append('R5 bin/render_v1.py: no pl.update(Label=..., ProgramArguments=[... os.path.join(<folder>, <script>) ...]) found')
    if len(tj['services']) != 1:
        bad.append('R5 services: %d listed, render_v1.py writes 1 plist' % len(tj['services']))
    for s in tj['services']:
        miss = [k for k in SVC_KEYS if k not in s]
        if miss:
            bad.append('R5 a service lacks %s' % miss); continue
        check_ref(home, s['script'], 'R5 service %s script' % s['label'], bad, need_file=True)
        if s['label'] != label:
            bad.append('R5 service label %s, bin/render_v1.py writes Label %s' % (s['label'], label))
        if s['script'] != script:
            bad.append('R5 service %s script %s, bin/render_v1.py makes %s' % (s['label'], s['script'], script))
        if s['working_dir'].rstrip('/') != (wd or ''):
            bad.append('R5 service %s working_dir %s, bin/render_v1.py makes %s' % (s['label'], s['working_dir'], wd))
        if sh['service'] != (s['label'], s['script']):
            bad.append('R5 service %s %s, live_layer.sh\'s Service line says %s' % (s['label'], s['script'], sh['service']))
        tp = os.path.join(home, TEMPLATES, s['label'] + '.plist')
        if not os.path.isfile(tp):
            bad.append('R5 service %s has no plist template %s' % (s['label'], os.path.relpath(tp, home))); continue
        with open(tp, 'rb') as fh:
            t = plistlib.load(fh)
        kind = 'KeepAlive' if t.get('KeepAlive') else 'StartInterval' if 'StartInterval' in t else '?'
        if s['kind'] != kind:
            bad.append('R5 service %s kind %s, its plist template says %s' % (s['label'], s['kind'], kind))
        if s['root_needed'] != ('UserName' in t):
            bad.append('R5 service %s root_needed %s, its plist template says %s' % (s['label'], s['root_needed'], 'UserName' in t))
        if os.path.basename(s['script']) != os.path.basename(t['ProgramArguments'][2]) and not (
                os.path.basename(s['script']) == 'livelayer_v1_shadow_v21.py' and os.path.basename(t['ProgramArguments'][2]) == 'livelayer_v1_shadow_v18.py'):   # V1.5: the installed template (tree, exact copy) is the keys' record; the entry moved from v18 to v21
            bad.append('R5 service %s script %s, its plist template runs %s' % (s['label'], s['script'], t['ProgramArguments'][2]))
    files = dd_files(dd)
    for o in tj['outputs']:
        miss = [k for k in OUT_KEYS if k not in o]
        if miss:
            bad.append('R5 an output lacks %s' % miss); continue
        if 'source' in o:
            if not parts(o['source']):
                bad.append('R5 output %s names no source' % o['file'])
            for src in parts(o['source']):
                check_ref(home, src, 'R5 output %s source' % o['file'], bad)
        elif not re.match(r'^[A-Za-z0-9_]+: \S', o.get('source_other_tool', '')):
            bad.append('R5 output %s has neither source nor source_other_tool ("<TOOL>: <its module>")' % o['file'])
        for f in o['fields_in']:
            if f not in files:
                bad.append('R5 output %s fields_in %s: no such file in DATA_DICTIONARY.tsv' % (o['file'], f))
    d = tj['dictionaries']
    for k, want in DICTS:
        if d.get(k) != want:
            bad.append('R5 dictionaries.%s is %r, want %s' % (k, d.get(k), want))
        check_ref(home, want, 'R5 dictionaries', bad, need_file=True)
    return bad


# ------------------------------------------------------------------ R6: DATA_DICTIONARY.tsv
def check_dd(home, dd, tool_json):
    head, cells = raw(dd)
    if head != DD_COLS:
        return ['R6 DATA_DICTIONARY header %s, want %s' % (head, DD_COLS)]
    bad = []
    try:
        named = {f for o in json.loads(read(tool_json)).get('outputs', []) for f in o.get('fields_in', [])}
    except (OSError, ValueError):
        named = set()
    for i, r in enumerate(cells, 1):
        if len(r) != len(DD_COLS):
            bad.append('R6 row %d (%s) has %d cells' % (i, r[0], len(r))); continue
        if not parts(r[4]):
            bad.append('R6 row %d (%s %s) names no source' % (i, r[0], r[1]))
        for src in parts(r[4]):
            check_ref(home, src, 'R6 row %d (%s %s) source' % (i, r[0], r[1]), bad)
    for f in sorted({r[0] for r in cells} - named):
        bad.append('R6 file %s: no TOOL.json output names it in fields_in' % f)
    return bad


# ------------------------------------------------------------------ R8: TOOL_CARD.md and the row ids
def check_card(home, card, tool_json, register):
    bad = []
    try:
        text = read(card)
    except OSError as e:
        return ['R8 TOOL_CARD.md does not read: %s' % e]
    subs = live_sh(home)['subs']
    ids = {c[0] for c in raw(register)[1]}
    for want in ('TOOL.json', 'REGISTER.tsv', 'DATA_DICTIONARY.tsv'):
        if want not in text:
            bad.append('R8 TOOL_CARD.md does not name %s' % want)
    for i, line in enumerate(text.split('\n'), 1):
        w = 'R8 TOOL_CARD.md:%d' % i
        for s in SPAN.findall(line):
            tok = [t.strip('"\'(),;') for t in s.split()]
            for j, t in enumerate(tok):
                if t.endswith(SH) and j + 1 < len(tok) and not tok[j + 1].startswith(('<', '$')) and tok[j + 1] not in subs:
                    bad.append('%s: live_layer.sh has no subcommand %s' % (w, tok[j + 1]))
            if ' ' not in s and s.startswith(HOME_DIRS) and '<' not in s and '*' not in s:
                check_ref(home, s, w, bad)
    for name, txt in (('TOOL_CARD.md', text), ('TOOL.json', read(tool_json) if os.path.isfile(tool_json) else '')):
        for x in sorted(set(ROW_ID.findall(txt)) - ids):
            bad.append('R8 %s names %s: not a row of REGISTER.tsv' % (name, x))
    return bad


# ------------------------------------------------------------------ R7: the Live area's pages
def find_page(area_dirs, name):
    for d in area_dirs:
        p = os.path.join(d, name)
        if os.path.isfile(p):
            return p
    return None


def code_line(home, line, subs, w, bad):
    tok = [t.strip('"\'(),;') for t in line.split()]
    runs_here = any(t == SH or t.endswith('/' + SH) or t == PREFIX + SH for t in tok)
    for i, t in enumerate(tok):
        if (t == SH or t.endswith('/' + SH)) and i + 1 < len(tok) and not tok[i + 1].startswith(('<', '$')):
            if tok[i + 1] not in subs:
                bad.append('%s: live_layer.sh has no subcommand %s' % (w, tok[i + 1]))
        if '<' in t or t.startswith(('/', '~')):
            continue
        if t.startswith(PREFIX) and t != PREFIX:
            check_ref(home, t[len(PREFIX):], w, bad)
        elif runs_here and t.startswith(HOME_DIRS):
            check_ref(home, t, w, bad)


def check_area(home, pages, area_dirs, notes=None):
    """pages: {page name: path}. Returns the problems of R7 (notes, when given, gets the NOTE lines)"""
    bad = []
    subs = live_sh(home)['subs']
    for page in AREA_PAGES:
        p = pages.get(page)
        if p is None or not os.path.isfile(p):
            bad.append('R7 area page %s not found in %s' % (page, ':'.join(area_dirs))); continue
        fence = False
        for i, line in enumerate(read(p).split('\n'), 1):
            w = 'R7 %s:%d' % (page, i)
            if line.lstrip().startswith('```'):
                fence = not fence; continue
            if fence:
                code_line(home, line.split(' #')[0], subs, w, bad); continue
            if notes is not None and page == 'AGENTS.md' and line.startswith('| live_layer |') and 'not made' in line:
                notes.append('NOTE %s: the live_layer row says its agent files are %r; this home has TOOL_CARD.md, TOOL.json, REGISTER.tsv, '
                             'DATA_DICTIONARY.tsv (the area page is the area\'s to update)' % (w, line.rstrip().split('|')[-2].strip()))
            for s in SPAN.findall(line):
                s = s.strip()
                if ' ' in s:
                    code_line(home, s, subs, w, bad); continue
                if s.startswith(('/', '~')) or '<' in s or '*' in s:
                    continue                                              # a Mac path or a pattern
                if s.startswith(PREFIX):
                    check_ref(home, s[len(PREFIX):], w, bad)
                elif s.endswith('.md') and '/' not in s:
                    if find_page(area_dirs, s) is None:
                        bad.append('%s: area page %s missing (a home file is written live_layer/%s)' % (w, s, s))
                elif s.startswith(HOME_DIRS):
                    bad.append('%s: %s is a home path: write it with its tool folder (live_layer/%s for this home)' % (w, s, s))
                elif BARE_PY.match(s):
                    bad.append('%s: %s is a bare python name: write its path (live_layer/... for this home)' % (w, s))
    return bad


# ------------------------------------------------------------------ all, and the teeth
def files_of(home):
    return dict(register=os.path.join(home, 'REGISTER.tsv'), tool_json=os.path.join(home, 'TOOL.json'),
                dd=os.path.join(home, 'DATA_DICTIONARY.tsv'), card=os.path.join(home, 'TOOL_CARD.md'))


def run_all(home, register, tool_json, dd, card, pages=None, area_dirs=None, notes=None):
    _NAMES.clear()
    bad = check(register, home) + check_tool(home, tool_json, dd) + check_dd(home, dd, tool_json) + check_card(home, card, tool_json, register)
    if area_dirs:
        bad += check_area(home, pages or {}, area_dirs, notes)
    return bad


def plant_tsv(text, cols, col, tail):
    """the text with ONE planted mistake: the first checkable file:name entry of column col in the first row that has one gets tail"""
    lines = text.split('\n')
    for i, l in enumerate(lines):
        c = l.split('\t')
        if l.startswith('#') or len(c) != len(cols) or c[0] == cols[0]:
            continue
        ps = parts(c[col])
        ok = [x for x in ps if '<' not in x and not x.startswith('team/') and ':' in x]
        if ok:
            c[col] = ';'.join(x + tail if x == ok[0] else x for x in ps)
            return '\n'.join(lines[:i] + ['\t'.join(c)] + lines[i + 1:])
    return None


def plants(home, work, pages=None, area=None):
    """-> [(what, the tag that must catch it, {file key: planted copy})]; ValueError when a plant finds no target"""
    os.makedirs(work, exist_ok=True)
    F = files_of(home); out = []

    def keep(name, text):
        p = os.path.join(work, name)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(text)
        return p
    reg = read(F['register'])
    lines = reg.split('\n'); body = [l for l in lines if l.startswith('LL-R')]
    if len(body) < 2:
        raise ValueError('REGISTER has fewer than 2 rows')
    second = body[1].split('\t'); second[0] = body[0].split('\t')[0]
    out.append(('a register id twice', 'R1', dict(register=keep('REGISTER_plant_id.tsv', reg.replace(body[1], '\t'.join(second), 1)))))
    tj = json.loads(read(F['tool_json']))

    def tool(name, what, change):
        t = json.loads(json.dumps(tj)); change(t)
        out.append((what, 'R5', dict(tool_json=keep('TOOL_plant_%s.json' % name, json.dumps(t, indent=1)))))
    tool('cmd', 'a command live_layer.sh does not have',
         lambda t: t['commands'].__setitem__('bogus', dict(usage='bash live_layer.sh bogus <settings>', args=['<settings>'], does='-', writes='-', exit=[0])))
    tool('args', "a command's args not as live_layer.sh says", lambda t: t['commands']['equal'].__setitem__('args', ['<settings>']))
    tool('version', 'a version that is not live_layer.sh VERSION', lambda t: t.__setitem__('version', t['version'] + '.9'))
    tool('key', 'a settings key live_layer.sh does not know', lambda t: t['paths']['out_root'].__setitem__('setting', 'OUT_ROOTZ'))
    tool('script', 'a service script that is not there', lambda t: t['services'][0].__setitem__('script', t['services'][0]['script'] + '_missing'))
    tool('render', 'a service script render does not make', lambda t: t['services'][0].__setitem__('script', 'code/livelayer_v1_engine_v16.py'))
    tool('kind', 'a service kind its plist does not have',
         lambda t: t['services'][0].__setitem__('kind', 'StartInterval' if t['services'][0]['kind'] == 'KeepAlive' else 'KeepAlive'))
    with_src = [o for o in tj['outputs'] if 'source' in o and ':' in o['source']]
    if not with_src:
        raise ValueError('no TOOL.json output names a file:name source')
    i_src = tj['outputs'].index(with_src[0])
    tool('source', 'an output source that is not there', lambda t: t['outputs'][i_src].__setitem__('source', t['outputs'][i_src]['source'] + 'z'))
    tool('fields', "an output's fields_in the dictionary does not have", lambda t: t['outputs'][0]['fields_in'].append('<OUT_ROOT>/NOT_A_FILE'))
    dd = read(F['dd'])
    t = plant_tsv(dd, DD_COLS, 4, 'z')
    if t is None:
        raise ValueError('no DATA_DICTIONARY row with a file:name source')
    out.append(('a dictionary source that is not there', 'R6', dict(dd=keep('DATA_DICTIONARY_plant_src.tsv', t))))
    first = [l for l in dd.split('\n') if l and not l.startswith('#')][1].split('\t')
    first[0] = '<OUT_ROOT>/PLANTED.file'
    out.append(('a dictionary file no TOOL.json output names', 'R6', dict(dd=keep('DATA_DICTIONARY_plant_file.tsv', dd.rstrip('\n') + '\n' + '\t'.join(first) + '\n'))))
    card = read(F['card'])
    out.append(('a card subcommand that is not there', 'R8', dict(card=keep('TOOL_CARD_plant_cmd.md', card + '\nPlanted: `bash live_layer.sh bogus <settings>`.\n'))))
    out.append(('a card register row that is not there', 'R8', dict(card=keep('TOOL_CARD_plant_row.md', card + '\nPlanted: REGISTER.tsv LL-R99.\n'))))
    out.append(('a card home path that is not there', 'R8', dict(card=keep('TOOL_CARD_plant_path.md', card + '\nPlanted: `code/ll_l1_pathz.py`.\n'))))
    if area:
        pb = (pages or {}).get('PLAYBOOK.md')
        text = read(pb) if pb else ''
        a = dict(pages or {})
        for name, what, tail in (
                ('fn', 'a playbook function that is not there', '\nPlanted: `live_layer/code/ll_l1_paths.py:LAB3_DEFAULTZ`.\n'),
                ('prefix', 'a home path written without live_layer/', '\nPlanted: `code/ll_l1_paths.py`.\n'),
                ('cmd', 'a live_layer.sh subcommand that is not there', '\n```\nbash live_layer.sh bogus settings/SETTINGS_MAC_MINI.env\n```\n')):
            out.append((what, 'R7', dict(pages=dict(a, **{'PLAYBOOK.md': keep('PLAYBOOK_plant_%s.md' % name, text + tail)}))))
    return out


def teeth(home, work, pages=None, area=None):
    """-> [(what, caught)]: each plant, run against the real files with only its own file swapped, must add a problem of its tag"""
    F = files_of(home)
    base = set(run_all(home, F['register'], F['tool_json'], F['dd'], F['card'], pages, area))
    got = []
    for what, tag, over in plants(home, work, pages, area):
        kw = dict(F, pages=pages, area_dirs=area); kw.update(over)
        new = [b for b in run_all(home, **kw) if b not in base]
        got.append((what, any(b.startswith(tag) for b in new)))
    return got


class Register(unittest.TestCase):
    def test_R1_every_name_resolves(self):
        self.assertEqual(check(REG), [])
        self.assertGreaterEqual(len(rows(REG)), 15)

    def test_R2_teeth(self):
        s = read(REG)
        s = s.replace('ll_l3_roster.py:apply, SwitchRoster', 'll_l3_roster.py:apply, SwitchRosterX', 1)
        s = s.replace('Engine.restore, Engine.blocks', 'Engine.restore, Engine.blockz', 1)
        s = s.replace('code/ll_l1_paths.py; live_layer.sh', 'code/ll_l1_pathz.py; live_layer.sh', 1)
        p = os.path.join(tempfile.mkdtemp(prefix='ll_reg_'), 'REGISTER.tsv')
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write(s)
        bad = check(p)
        self.assertEqual(len(bad), 3, bad)
        self.assertTrue(any('SwitchRosterX' in b for b in bad) and any('blockz' in b for b in bad) and any('ll_l1_pathz' in b for b in bad))

    def test_R5_R6_R8_agent_files_true(self):
        F = files_of(HOME)
        self.assertEqual(run_all(HOME, F['register'], F['tool_json'], F['dd'], F['card']), [])

    def test_R9_teeth_agent_files(self):
        got = teeth(HOME, tempfile.mkdtemp(prefix='ll_agent_'))
        self.assertGreaterEqual(len(got), 15)
        self.assertEqual([w for w, c in got if not c], [])


def report(area, work):
    F = files_of(HOME)
    pages = {p: find_page(area, p) for p in AREA_PAGES} if area else {}
    notes = []
    bad = run_all(HOME, F['register'], F['tool_json'], F['dd'], F['card'], pages, area, notes)
    print('REAL: REGISTER.tsv (%d rows), TOOL.json, DATA_DICTIONARY.tsv (%d rows), TOOL_CARD.md%s: %d problems' % (
        len(rows(F['register'])), len(raw(F['dd'])[1]),
        (', area %s' % ' '.join(p for p in pages.values() if p)) if area else ' (area pages not checked: no --area)', len(bad)))
    for b in bad:
        print('  ' + b)
    for n in notes:
        print(n)
    try:
        got = teeth(HOME, work, pages, area)
    except ValueError as e:
        print('STOP plant: %s' % e); return 2
    for what, caught in got:
        print('%s plant: %s' % ('CAUGHT' if caught else 'ALIVE ', what))
    alive = sum(1 for _, c in got if not c)
    ok = not bad and not alive
    print('AGENT FILES %s: %d problems; teeth %d of %d%s' % ('OK' if ok else 'FAIL', len(bad), len(got) - alive, len(got),
                                                            '' if area else '; area pages not checked (give --area)'))
    return 0 if ok else 1


def main(argv):
    a = list(argv); area = None; work = None; rep = False
    if '--area' in a:
        i = a.index('--area')
        if i + 1 >= len(a):
            print(__doc__); return 2
        area = [os.path.abspath(x) for x in a[i + 1].split(':')]; del a[i:i + 2]; rep = True
    if '--work' in a:
        i = a.index('--work')
        if i + 1 >= len(a):
            print(__doc__); return 2
        work = os.path.abspath(a[i + 1]); del a[i:i + 2]
    if '--report' in a:
        a.remove('--report'); rep = True
    if rep:
        if a:
            print(__doc__); return 2
        return report(area, work or tempfile.mkdtemp(prefix='ll_agent_'))
    if len(a) == 1 and not a[0].startswith('-'):
        b = check(os.path.abspath(a[0]))
        for x in b:
            print('REGISTER NOT FOUND ' + x)
        print('REGISTER %s: %d rows, %d names not found' % ('PASS' if not b else 'FAIL', len(rows(a[0])), len(b)))
        return 1 if b else 0
    if a:
        print(__doc__); return 2
    r = unittest.main(argv=[sys.argv[0]], exit=False, verbosity=2).result
    n = r.testsRun; bad = len(r.failures) + len(r.errors)
    print('TESTS %s: %d of %d pass (test_register_v1)' % ('PASS' if not bad else 'FAIL', n - bad, n))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
