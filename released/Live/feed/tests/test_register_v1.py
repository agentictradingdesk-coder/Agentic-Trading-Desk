#!/usr/bin/env python3
"""test_register_v1.py (Live/feed V1.5, a helper of the LIVE4 seat, 31 Oct 2026; made as UI2's guard G15): THE AGENT FILES ARE TRUE.
.
A register or a playbook that names a file, a function or a test that is not there sends the next agent the wrong way, so this check
fails the run then. Nothing of the feed is imported or run: python files are read with ast, feed.sh and the plists as text.
  R1 REGISTER.tsv has the 7 columns (id i_want_to do_this files py test never) and unique ids
  R2 every file it names exists in this home (a name with <...> is a pattern; team/... is the dev tree outside the home: not checked)
  R3 every py entry file:name exists: a top-level def, class or assignment of that file, or Class.method; in a .sh file a function
     name() or a NAME= line
  R4 every test it names exists (a file, or file:name as in R3)
  R5 TOOL.json is valid JSON with the required keys; its commands are exactly feed.sh's subcommands and its version feed.sh's VERSION;
     every paths.<x>.setting is a settings key of feed.sh; every service's script exists, its label is in bin/render_v1.py SERVICES
     (and every label there has a service), and its kind and root_needed are what its installed plist template says; every
     outputs[].source exists (as R3); the dictionaries name REGISTER.tsv, DATA_DICTIONARY.tsv and TOOL_CARD.md
  R6 DATA_DICTIONARY.tsv has the 6 columns (file field meaning type_or_unit source read_by) and every source names an existing module
     (a file, or file:name as in R3)
  R7 (only with --area) the Live area's pages AGENTS.md and PLAYBOOK.md: every `feed/...` path in backticks exists in this home
     (file:name as in R3); an area page they name (a bare *.md) exists in the area; a home path written without feed/ (code/, tests/,
     bin/, tree/, settings/, docs/) and a bare python file name are refused (an agent would look in the wrong folder); in code blocks
     every `feed.sh <subcommand>` is real and every home path exists
  TEETH: a planted wrong name of each kind, written into a copy under <work>, must each fail.
USE: python3 -B test_register_v1.py <home> <work folder> [--area DIR[:DIR...]] [--register FILE]
     exit 0 = every check true and every plant caught; 1 = a problem (listed); 2 = refused (arguments, a plant found no target)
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
TOOL_KEYS = ('tool', 'version', 'owner_seat', 'paths', 'commands', 'services', 'outputs', 'dictionaries')
PATH_KEYS = ('release', 'github', 'dev', 'settings', 'feed_root', 'health_out', 'gate_dir', 'avail_out')
CMD_KEYS = ('usage', 'does', 'writes')
SVC_KEYS = ('label', 'name', 'script', 'kind', 'root_needed')
OUT_KEYS = ('file', 'is', 'read_by', 'source')
CASE = re.compile(r'^  ([a-z]+)\)', re.M)                          # feed.sh's subcommands: "  check) cmd_check ;;"
VERSION = re.compile(r'\bVERSION=(V[0-9.]+)')                      # feed.sh: "... VERSION=V1.5"
SH_KEYS = re.compile(r'^KEYS=" ([A-Z0-9_ ]+) "', re.M)               # feed.sh: KEYS=" PYTHON FEED_ROOT ... "
SH_FUNC = re.compile(r'^([A-Za-z_]\w*)\(\)', re.M)
SH_VAR = re.compile(r'(?:^|;\s*)([A-Z_][A-Z0-9_]*)=', re.M)
HOME_DIRS = ('code/', 'tests/', 'bin/', 'tree/', 'settings/', 'docs/')
AREA_PAGES = ('AGENTS.md', 'PLAYBOOK.md')
SPAN = re.compile(r'`([^`\n]+)`')
BARE_PY = re.compile(r'^[\w.]+\.py(:[\w.]+)?$')
TEMPLATES = os.path.join('tree', 'team', 'FEED', 'launchd', 'installed_20261030')
_NAMES = {}


def rows(path):
    """the header and the rows of a TSV, comment lines (#) and empty lines skipped"""
    lines = [l.rstrip('\n') for l in open(path, encoding='utf-8') if l.strip() and not l.startswith('#')]
    return lines[0].split('\t'), [l.split('\t') for l in lines[1:]]


def py_names(path):
    """top-level def, class and assignment names of a python file, and Class.method; read with ast, nothing imported"""
    out = set()
    for n in ast.parse(open(path, encoding='utf-8').read()).body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(n.name)
            if isinstance(n, ast.ClassDef):
                out |= {'%s.%s' % (n.name, m.name) for m in n.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))}
        elif isinstance(n, ast.Assign):
            for t in n.targets:
                for x in (t.elts if isinstance(t, ast.Tuple) else [t]):
                    if isinstance(x, ast.Name):
                        out.add(x.id)
        elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
            out.add(n.target.id)
    return out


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


def feed_sh(home):
    text = open(os.path.join(home, 'feed.sh'), encoding='utf-8').read()
    m, k = VERSION.search(text), SH_KEYS.search(text)
    return set(CASE.findall(text)), (m.group(1) if m else None), (set(k.group(1).split()) if k else set())


def render_services(home):
    for n in ast.parse(open(os.path.join(home, 'bin', 'render_v1.py'), encoding='utf-8').read()).body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SERVICES' for t in n.targets):
            if isinstance(n.value, ast.Tuple):
                return [e.value for e in n.value.elts if isinstance(e, ast.Constant)]
            # V1.7: SERVICES = REG.service_labels(), the stream registry's SERVICE_ROWS (code/fa_l0_streams.py): read its rows' labels
            reg = os.path.join(home, 'code', 'fa_l0_streams.py')
            if os.path.isfile(reg):
                for m in ast.parse(open(reg, encoding='utf-8').read()).body:
                    if isinstance(m, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'SERVICE_ROWS' for t in m.targets):
                        return [c.args[0].value for c in m.value.elts if isinstance(c, ast.Call) and c.args and isinstance(c.args[0], ast.Constant)]
    return []


def check_tool(home, tool_json):
    try:
        tj = json.load(open(tool_json, encoding='utf-8'))
    except (OSError, ValueError) as e:
        return ['R5 TOOL.json does not load: %s' % e]
    bad = ['R5 TOOL.json has no key %s' % k for k in TOOL_KEYS if k not in tj]
    if bad:
        return bad
    subs, version, keys = feed_sh(home)
    if set(tj['commands']) != subs:
        bad.append('R5 TOOL.json commands %s, feed.sh has %s' % (sorted(tj['commands']), sorted(subs)))
    for c, v in sorted(tj['commands'].items()):
        if not isinstance(v, dict) or any(k not in v for k in CMD_KEYS):
            bad.append('R5 command %s lacks one of %s' % (c, CMD_KEYS))
        elif 'feed.sh %s' % c not in v['usage']:
            bad.append('R5 command %s: its usage does not say feed.sh %s' % (c, c))
    if tj['version'] != version:
        bad.append('R5 TOOL.json version %s, feed.sh VERSION %s' % (tj['version'], version))
    for k in PATH_KEYS:
        if k not in tj['paths']:
            bad.append('R5 paths has no %s' % k)
    for k, v in sorted(tj['paths'].items()):
        if isinstance(v, dict):
            if 'setting' in v and v['setting'] not in keys:
                bad.append('R5 paths.%s: %s is not a settings key of feed.sh' % (k, v['setting']))
            for f in ('file', 'every_key'):
                if f in v:
                    check_ref(home, v[f], 'R5 paths.%s.%s' % (k, f), bad, need_file=True)
    labels = render_services(home)
    seen = []
    for s in tj['services']:
        miss = [k for k in SVC_KEYS if k not in s]
        if miss:
            bad.append('R5 a service lacks %s' % miss); continue
        seen.append(s['label'])
        check_ref(home, s['script'], 'R5 service %s script' % s['label'], bad, need_file=True)
        if s['label'] not in labels:
            bad.append('R5 service %s is not in bin/render_v1.py SERVICES' % s['label']); continue
        tp = os.path.join(home, TEMPLATES, s['label'] + '.plist')
        if not os.path.isfile(tp):
            bad.append('R5 service %s has no plist template %s' % (s['label'], os.path.relpath(tp, home))); continue
        t = plistlib.load(open(tp, 'rb'))
        kind = 'KeepAlive' if t.get('KeepAlive') else 'StartInterval' if 'StartInterval' in t else '?'
        if s['kind'] != kind:
            bad.append('R5 service %s kind %s, its plist says %s' % (s['label'], s['kind'], kind))
        if s['root_needed'] != ('UserName' in t):                     # render_v1.py: UserName = 'LaunchDaemon: install as root'
            bad.append('R5 service %s root_needed %s, its plist says %s' % (s['label'], s['root_needed'], 'UserName' in t))
        if os.path.basename(s['script']) != os.path.basename(t['ProgramArguments'][2]):
            bad.append('R5 service %s script %s, its plist runs %s' % (s['label'], s['script'], t['ProgramArguments'][2]))
    if sorted(seen) != sorted(labels):
        bad.append('R5 services %s, render_v1.py SERVICES %s' % (sorted(seen), sorted(labels)))
    for o in tj['outputs']:
        miss = [k for k in OUT_KEYS if k not in o]
        if miss:
            bad.append('R5 an output lacks %s' % miss); continue
        for src in parts(o['source']):
            check_ref(home, src, 'R5 output %s source' % o['file'], bad)
    d = tj['dictionaries']
    for k, want in (('extend', 'REGISTER.tsv'), ('files_and_fields', 'DATA_DICTIONARY.tsv'), ('card', 'TOOL_CARD.md')):
        if d.get(k) != want:
            bad.append('R5 dictionaries.%s is %r, want %s' % (k, d.get(k), want))
        check_ref(home, want, 'R5 dictionaries', bad, need_file=True)
    return bad


def check_dd(home, dd):
    head, rs = rows(dd)
    if head != DD_COLS:
        return ['R6 DATA_DICTIONARY header %s, want %s' % (head, DD_COLS)]
    bad = []
    for i, r in enumerate(rs, 1):
        if len(r) != len(DD_COLS):
            bad.append('R6 row %d (%s) has %d columns' % (i, r[0], len(r))); continue
        if not parts(r[4]):
            bad.append('R6 row %d (%s %s) names no source' % (i, r[0], r[1]))
        for src in parts(r[4]):
            check_ref(home, src, 'R6 row %d (%s %s) source' % (i, r[0], r[1]), bad)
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
    subs = feed_sh(home)[0]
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
                code_line(home, line.split(' #')[0], subs, w, bad); continue
            for s in SPAN.findall(line):
                s = s.strip()
                if ' ' in s:
                    code_line(home, s, subs, w, bad); continue
                if s.startswith(('/', '~')) or '<' in s or '*' in s:
                    continue                                          # a Mac path or a pattern
                if s.startswith('feed/'):
                    check_ref(home, s[len('feed/'):], w, bad)
                elif s.endswith('.md') and '/' not in s:
                    if find_page(area_dirs, s) is None:
                        bad.append('%s: area page %s missing (a home file is written feed/%s)' % (w, s, s))
                elif s.startswith(HOME_DIRS):
                    bad.append('%s: %s is a home path: write it feed/%s' % (w, s, s))
                elif BARE_PY.match(s):
                    bad.append('%s: %s is a bare python name: write its path feed/...' % (w, s))
    return bad


def code_line(home, line, subs, w, bad):
    tok = [t.strip('"\'(),;') for t in line.split()]
    for i, t in enumerate(tok):
        if (t == 'feed.sh' or t.endswith('/feed.sh')) and i + 1 < len(tok) and not tok[i + 1].startswith(('<', '$')):
            if tok[i + 1] not in subs:
                bad.append('%s: feed.sh has no subcommand %s' % (w, tok[i + 1]))
        if '<' in t or t.startswith(('/', '~')):
            continue
        if t.startswith('feed/') and t != 'feed/':
            check_ref(home, t[len('feed/'):], w, bad)
        elif t.startswith(HOME_DIRS):
            check_ref(home, t, w, bad)


def run_all(home, register, tool_json, dd, pages=None, area_dirs=None):
    _NAMES.clear()
    bad = check_register(home, register) + check_tool(home, tool_json) + check_dd(home, dd)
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


def main(argv):
    a = list(argv); area = register = None
    if '--area' in a:
        i = a.index('--area'); area = [os.path.abspath(x) for x in a[i + 1].split(':')]; del a[i:i + 2]
    if '--register' in a:
        i = a.index('--register'); register = os.path.abspath(a[i + 1]); del a[i:i + 2]
    if len(a) != 2:
        print(__doc__); return 2
    home, work = os.path.abspath(a[0]), os.path.abspath(a[1])
    reg = register or os.path.join(home, 'REGISTER.tsv')
    tool_json, dd = os.path.join(home, 'TOOL.json'), os.path.join(home, 'DATA_DICTIONARY.tsv')
    pages = {p: find_page(area, p) for p in AREA_PAGES} if area else {}
    bad = run_all(home, reg, tool_json, dd, pages, area)
    print('REAL: REGISTER %s (%d rows), TOOL.json, DATA_DICTIONARY.tsv (%d rows)%s: %d problems' % (
        os.path.relpath(reg, home) if reg.startswith(home + os.sep) else reg, len(rows(reg)[1]), len(rows(dd)[1]),
        (', area %s' % ' '.join(p for p in pages.values() if p)) if area else ' (area pages not checked: no --area)', len(bad)))
    for b in bad:
        print('  ' + b)
    os.makedirs(work, exist_ok=True)
    plants = []                                                       # (what, kind of check that must catch it, files to check)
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
    t1 = json.loads(json.dumps(tj)); t1['commands']['bogus'] = {'usage': 'bash feed.sh bogus', 'does': '-', 'writes': '-'}
    plants.append(('a command feed.sh does not have', 'R5', dict(tool_json=keep('TOOL_plant_cmd.json', json.dumps(t1)))))
    t2 = json.loads(json.dumps(tj)); t2['services'][0]['script'] += '_missing'
    plants.append(('a service script that is not there', 'R5', dict(tool_json=keep('TOOL_plant_script.json', json.dumps(t2)))))
    t3 = json.loads(json.dumps(tj)); t3['services'][0]['kind'] = 'StartInterval' if t3['services'][0]['kind'] == 'KeepAlive' else 'KeepAlive'
    plants.append(('a service kind its plist does not have', 'R5', dict(tool_json=keep('TOOL_plant_kind.json', json.dumps(t3)))))
    t = plant_tsv(dd_text, DD_COLS, 4, 'z')
    if t is None:
        print('STOP plant: no DATA_DICTIONARY row with a source'); return 2
    plants.append(('a dictionary source that is not there', 'R6', dict(dd=keep('DATA_DICTIONARY_plant.tsv', t))))
    if area:
        pb = pages.get('PLAYBOOK.md')
        text = open(pb, encoding='utf-8').read() if pb else ''
        m = re.search(r'`(feed/[^`<*\s]+\.py:[\w.]+)`', text)
        if m is None:
            print('STOP plant: PLAYBOOK.md names no `feed/<file>.py:<name>`'); return 2
        p1 = text[:m.end(1)] + 'z' + text[m.end(1):]
        plants.append(('a playbook function that is not there', 'R7', dict(pages=dict(pages, **{'PLAYBOOK.md': keep('PLAYBOOK_plant_fn.md', p1)}))))
        p2 = text + '\nPlanted: `code/hc_l3_table.py`.\n'
        plants.append(('a home path written without feed/', 'R7', dict(pages=dict(pages, **{'PLAYBOOK.md': keep('PLAYBOOK_plant_prefix.md', p2)}))))
        p3 = text + '\n```\nbash feed.sh bogus settings/SETTINGS_MAC_MINI.env\n```\n'
        plants.append(('a feed.sh subcommand that is not there', 'R7', dict(pages=dict(pages, **{'PLAYBOOK.md': keep('PLAYBOOK_plant_cmd.md', p3)}))))
    alive = 0
    for what, tag, over in plants:
        kw = dict(register=reg, tool_json=tool_json, dd=dd, pages=pages, area_dirs=area); kw.update(over)
        caught = any(b.startswith(tag) for b in run_all(home, **kw))
        alive += not caught
        print('%s plant: %s' % ('CAUGHT' if caught else 'ALIVE ', what))
    ok = not bad and not alive
    print('AGENT FILES %s: %d problems; teeth %d of %d%s' % ('OK' if ok else 'FAIL', len(bad), len(plants) - alive, len(plants),
                                                            '' if area else '; area pages not checked (give --area)'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
