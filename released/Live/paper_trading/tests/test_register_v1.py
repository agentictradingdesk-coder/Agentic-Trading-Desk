#!/usr/bin/env python3
"""test_register_v1.py (Live/paper_trading V1.0, a LIVE4 helper, 1 Nov 2026; adapted from Live/feed V1.7's guard of the same name, UI2's
G15): THE AGENT FILES ARE TRUE. A register or a card that names a file, a function or a test that is not there sends the next agent the
wrong way, so this check fails the run then. Nothing of the tool is imported or run: python files are read with ast, the shell as text.
  R1 REGISTER.tsv has the 7 columns (id i_want_to do_this files py test never) and unique ids
  R2 every file it names exists in this home (a name with <...> is a pattern; team/... is the dev tree outside the home: not checked)
  R3 every py entry file:name exists: a top-level def, class or assignment of that file, or Class.method; in a .sh file a function
     name() or a NAME= line
  R4 every test it names exists (a file, or file:name as in R3)
  R5 TOOL.json is valid JSON with the required keys; its commands are exactly paper_trading.sh's subcommands and its version
     paper_trading.sh's VERSION; every paths.<x>.setting is a settings key of paper_trading.sh; every outputs[].source exists (as R3);
     the dictionaries name REGISTER.tsv, DATA_DICTIONARY.tsv, TOOL_CARD.md and METRICS.tsv
  R6 DATA_DICTIONARY.tsv has the 6 columns (file field meaning type_or_unit source read_by) and every source names an existing module
  R8 METRICS.tsv has the registry's 6 columns (code part field unit step notes), unique codes, a step 'event' or whole seconds; every
     exit name of code/pt_l3_rules.py (the classes' name = '...') is named in REGISTER.tsv
  TEETH: a planted wrong name of each kind, written into a copy under <work>, must each fail.
USE: python3 -B test_register_v1.py <home> <work folder>     exit 0 = every check true and every plant caught; 1 = a problem; 2 = refused"""
import ast
import json
import os
import re
import sys

COLS = ['id', 'i_want_to', 'do_this', 'files', 'py', 'test', 'never']
DD_COLS = ['file', 'field', 'meaning', 'type_or_unit', 'source', 'read_by']
METRIC_COLS = ['code', 'part', 'field', 'unit', 'step', 'notes']
TOOL_KEYS = ('tool', 'version', 'owner_seat', 'paths', 'commands', 'outputs', 'dictionaries')
PATH_KEYS = ('release', 'github', 'settings', 'out', 'lab_days', 'metrics')
CMD_KEYS = ('usage', 'does', 'writes')
OUT_KEYS = ('file', 'is', 'read_by', 'source')
ENTRY = 'paper_trading.sh'
CASE = re.compile(r'^  ([a-z]+)\)', re.M)                          # the shell's subcommands: "  check) cmd_check ;;"
VERSION = re.compile(r'\bVERSION=(V[0-9.]+)')
SH_KEYS = re.compile(r'^KEYS=" ([A-Z0-9_ ]+) "', re.M)
SH_FUNC = re.compile(r'^([A-Za-z_]\w*)\(\)', re.M)
SH_VAR = re.compile(r'(?:^|;\s*)([A-Z_][A-Z0-9_]*)=', re.M)
EXIT_NAME = re.compile(r"^    name(?:, stage)? = '([a-z_]+)'", re.M)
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


def entry_sh(home):
    text = open(os.path.join(home, ENTRY), encoding='utf-8').read()
    m, k = VERSION.search(text), SH_KEYS.search(text)
    return set(CASE.findall(text)), (m.group(1) if m else None), (set(k.group(1).split()) if k else set())


def check_tool(home, tool_json):
    try:
        tj = json.load(open(tool_json, encoding='utf-8'))
    except (OSError, ValueError) as e:
        return ['R5 TOOL.json does not load: %s' % e]
    bad = ['R5 TOOL.json has no key %s' % k for k in TOOL_KEYS if k not in tj]
    if bad:
        return bad
    subs, version, keys = entry_sh(home)
    if set(tj['commands']) != subs:
        bad.append('R5 TOOL.json commands %s, %s has %s' % (sorted(tj['commands']), ENTRY, sorted(subs)))
    for c, v in sorted(tj['commands'].items()):
        if not isinstance(v, dict) or any(k not in v for k in CMD_KEYS):
            bad.append('R5 command %s lacks one of %s' % (c, CMD_KEYS))
        elif '%s %s' % (ENTRY, c) not in v['usage']:
            bad.append('R5 command %s: its usage does not say %s %s' % (c, ENTRY, c))
    if tj['version'] != version:
        bad.append('R5 TOOL.json version %s, %s VERSION %s' % (tj['version'], ENTRY, version))
    for k in PATH_KEYS:
        if k not in tj['paths']:
            bad.append('R5 paths has no %s' % k)
    for k, v in sorted(tj['paths'].items()):
        if isinstance(v, dict):
            if 'setting' in v and v['setting'] not in keys:
                bad.append('R5 paths.%s: %s is not a settings key of %s' % (k, v['setting'], ENTRY))
            for f in ('file', 'every_key'):
                if f in v:
                    check_ref(home, v[f], 'R5 paths.%s.%s' % (k, f), bad, need_file=True)
    for o in tj['outputs']:
        miss = [k for k in OUT_KEYS if k not in o]
        if miss:
            bad.append('R5 an output lacks %s' % miss); continue
        for src in parts(o['source']):
            check_ref(home, src, 'R5 output %s source' % o['file'], bad)
    d = tj['dictionaries']
    for k, want in (('extend', 'REGISTER.tsv'), ('files_and_fields', 'DATA_DICTIONARY.tsv'), ('card', 'TOOL_CARD.md'), ('metrics', 'METRICS.tsv')):
        if d.get(k) != want:
            bad.append('R5 dictionaries.%s is %r, want %s' % (k, d.get(k), want))
        check_ref(home, want, 'R5 dictionaries', bad, need_file=True)
    return bad


def check_metrics(home, metrics, register):
    head, rs = rows(metrics)
    if head != METRIC_COLS:
        return ['R8 METRICS.tsv header %s, want %s' % (head, METRIC_COLS)]
    bad, seen = [], set()
    for r in rs:
        if len(r) != len(METRIC_COLS) or not all(c.strip() for c in r):
            bad.append('R8 METRICS row %s: %d columns or an empty cell' % (r[0], len(r))); continue
        if r[0] in seen:
            bad.append('R8 METRICS code %s twice' % r[0])
        seen.add(r[0])
        if not (r[4] == 'event' or r[4].isdigit()):
            bad.append('R8 METRICS %s step %r' % (r[0], r[4]))
    reg_text = open(register, encoding='utf-8').read()
    for name in EXIT_NAME.findall(open(os.path.join(home, 'code', 'pt_l3_rules.py'), encoding='utf-8').read()):
        if name not in reg_text:
            bad.append('R8 exit %s of code/pt_l3_rules.py is not named in REGISTER.tsv' % name)
    return bad


def run_all(home, register, tool_json, dd, metrics):
    _NAMES.clear()
    return check_register(home, register) + check_tool(home, tool_json) + check_dd(home, dd) + check_metrics(home, metrics, register)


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
    if len(argv) != 2:
        print(__doc__); return 2
    home, work = os.path.abspath(argv[0]), os.path.abspath(argv[1])
    reg, tool_json, dd, met = (os.path.join(home, x) for x in ('REGISTER.tsv', 'TOOL.json', 'DATA_DICTIONARY.tsv', 'METRICS.tsv'))
    bad = run_all(home, reg, tool_json, dd, met)
    print('REAL: REGISTER.tsv (%d rows), TOOL.json, DATA_DICTIONARY.tsv (%d rows), METRICS.tsv (%d rows): %d problems' % (
        len(rows(reg)[1]), len(rows(dd)[1]), len(rows(met)[1]), len(bad)))
    for b in bad:
        print('  ' + b)
    os.makedirs(work, exist_ok=True)

    def keep(name, text):
        p = os.path.join(work, name)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(text)
        return p
    plants = []
    reg_text, dd_text, met_text = (open(p, encoding='utf-8').read() for p in (reg, dd, met))
    for what, col, tail, tag in (('a missing file', 3, '_missing', 'R2'), ('a missing function', 4, 'z', 'R3'),
                                 ('a missing test', 5, '.missing', 'R4')):
        t = plant_tsv(reg_text, COLS, col, tail)
        if t is None:
            print('STOP plant %r: no REGISTER row names that kind' % what); return 2
        plants.append((what, tag, dict(register=keep('REGISTER_plant_%s.tsv' % tag, t))))
    tj = json.load(open(tool_json, encoding='utf-8'))
    t1 = json.loads(json.dumps(tj)); t1['commands']['bogus'] = {'usage': 'bash %s bogus' % ENTRY, 'does': '-', 'writes': '-'}
    plants.append(('a command the shell does not have', 'R5', dict(tool_json=keep('TOOL_plant_cmd.json', json.dumps(t1)))))
    t2 = json.loads(json.dumps(tj)); t2['outputs'][0]['source'] += 'z'
    plants.append(('an output source that is not there', 'R5', dict(tool_json=keep('TOOL_plant_src.json', json.dumps(t2)))))
    t = plant_tsv(dd_text, DD_COLS, 4, 'z')
    if t is None:
        print('STOP plant: no DATA_DICTIONARY row with a source'); return 2
    plants.append(('a dictionary source that is not there', 'R6', dict(dd=keep('DATA_DICTIONARY_plant.tsv', t))))
    plants.append(('a METRICS.tsv with a wrong header', 'R8', dict(metrics=keep('METRICS_plant_head.tsv', met_text.replace('\tnotes\n', '\tnote\n', 1)))))
    plants.append(('an exit the register does not name', 'R8', dict(register=keep('REGISTER_plant_exit.tsv', reg_text.replace('giveback', 'give_back')))))
    alive = 0
    for what, tag, over in plants:
        kw = dict(register=reg, tool_json=tool_json, dd=dd, metrics=met); kw.update(over)
        caught = any(b.startswith(tag) for b in run_all(home, **kw))
        alive += not caught
        print('%s plant: %s' % ('CAUGHT' if caught else 'ALIVE ', what))
    ok = not bad and not alive
    print('AGENT FILES %s: %d problems; teeth %d of %d' % ('OK' if ok else 'FAIL', len(bad), len(plants) - alive, len(plants)))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
