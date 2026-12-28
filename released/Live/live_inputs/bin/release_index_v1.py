#!/usr/bin/env python3
"""release_index_v1.py (home_kit V1.4.4, STRATEGY 2 Nov 2026): the one list of what is released, and the check that the documents agree with it.
09:32 "the readmes need to be updated constantly. In every release and install we need to update the documentation
as well"; "yes, we need those fixes now". Nothing here runs a tool or reads data: it lists folders and reads documents.
  python3 -B release_index_v1.py write <release root>                    e.g. ~/volat_release
      writes <root>/INDEX.md (for agents) and <root>/INDEX.tsv (one row per tool, with every document fault), generated, never typed.
  python3 -B release_index_v1.py check <release root> [--tool <Area>/<tool>]
      prints one FAULT line per document problem. Without --tool: every tool, every area page and INDEX_STALE. With --tool: that tool only.
  ... check <release root> --tool <Area>/<tool> --edition <EDITION>      judge a held edition before current moves (the gate; a package's release job).
Faults: NO_HOWTO (no REGISTER.tsv and no heading 'How to change/add/extend/modify' in README or card), NO_AREA_AGENTS, NOT_IN_AGENTS, NO_CARD, NO_README, STALE_WORD (a document inside the release says something in it is not released)
DOC_NOT_THIS_EDITION (README or card does not name the edition it ships in), DOCS_UNCHANGED (code changed since the edition before, while
README and card stayed byte for byte the same), NO_FILES, NO_TOOLS, NAMED_NOT_FOUND (AGENTS.md names a command the package lacks), INDEX_STALE.
A held edition (installed, `current` not moved) is listed, not a fault. A line about something outside the edition says so with `absent-feature:` or uses
'not included'; STALE_WORD then leaves it alone.
Exit 0 no fault; 2 REFUSED <CODE>; 3 faults."""
import hashlib, json, os, re, sys

AGENTS, README, CARD = 'AGENTS.md', 'README.md', 'TOOL_CARD.md'
SKIP = {'.DS_Store', '__pycache__', '.git'}
OTHER_AREAS = ('Skills', 'Templates')   # listed, no tool checks: they carry no editions of their own
STALE = re.compile(r"none released|no tool[^.|]{0,40} released|not (?:yet |formally )?released|unreleased|no released|nothing released", re.I)
RULE = ('If it is in this folder it is released, whatever any other page says '
 '(the owner).')
ABSENT = 'absent-feature:'
HOWTO = re.compile(r'^#+[^\n]*how to (?:change|add|extend|modify)', re.I | re.M)
COLS = ('area', 'tool', 'edition', 'held', 'path', 'run', 'card', 'readme', 'what', 'faults')


class Refused(Exception):
    pass


def s16(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


def version_key(name):
    m = re.match(r'(.*)_V(\d+(?:_\d+)*)$', name)
    return (m.group(1), tuple(int(x) for x in m.group(2).split('_'))) if m else (name, ())


def editions(tool_dir):
    """the installed edition folders of a tool, oldest first; withdrawn ones and links left out"""
    out = [e for e in os.listdir(tool_dir) if re.search(r'_V\d+(_\d+)*$', e)
           and os.path.isdir(os.path.join(tool_dir, e)) and not os.path.islink(os.path.join(tool_dir, e))]
    return sorted(out, key=version_key)


def read(p):
    try:
        with open(p, encoding='utf-8', errors='replace') as f:
            return f.read()
    except OSError:
        return ''


def first_line(*paths):
    """what a tool is: the first heading of its first document, or after a heading that only says "card", the first sentence below it"""
    for p in paths:
        lines = [x.strip() for x in read(p).splitlines() if x.strip()]
        if not lines:
            continue
        t = lines[0].lstrip('#').strip()
        one = [i for i, x in enumerate(lines) if re.match(r'#+\s*in one line', x, re.I)]
        if one and one[0] + 1 < len(lines):
            t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', lines[one[0] + 1]).split('. ')[0]
            t = t.replace('|', '/').replace('\t', ' ').replace('`', '').replace('**', '')
            return t if len(t) <= 110 else t[:107] + '...'
        if re.search(r'card', t, re.I):
            below = next((x for x in lines[1:] if not x.startswith(('#', '|', '>', '-', '```')) and not x.lower().startswith('edition')), '')
            t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', below).split('. ')[0] or t
        t = t.replace('|', '/').replace('\t', ' ').replace('`', '').replace('**', '')
        return t if len(t) <= 110 else t[:107] + '...'
    return ''


def names_tool(agents_text, tool):
    """does the area's agent page name this tool: the folder name, or its words (alarm_first_look: 'first look', 'alarm first look')"""
    forms = [tool, tool.replace('_', ' ')]
    bare = re.sub(r'_v\d+(_\d+)*$', '', tool)
    forms += [bare, bare.replace('_', ' ')]
    if bare.startswith('alarm_'):
        forms.append(bare[len('alarm_'):].replace('_', ' '))
    return any(re.search(r'(?<![A-Za-z0-9_])%s(?![A-Za-z0-9])' % re.escape(x), agents_text, re.I) for x in forms if x)


def stale_lines(path, rel):
    return ['STALE_WORD %s:%d %s' % (rel, i, line.strip()[:90].replace('\t', ' '))
            for i, line in enumerate(read(path).splitlines(), 1) if STALE.search(line) and ABSENT not in line]


def version_forms(edition):
    m = re.search(r'_V(\d+(?:_\d+)*)$', edition)
    if not m:
        return []
    u = m.group(1)
    return ['V' + u, 'V' + u.replace('_', '.')]


def names_edition(text, edition):
    return any(re.search(r'(?<![0-9A-Za-z.])%s(?![0-9]|[._][0-9])' % re.escape(x), text) for x in version_forms(edition))


def release_files(folder):
    """{file: sha16} of an edition's RELEASE json, the json itself left out; None when it has none"""
    rels = sorted(f for f in os.listdir(folder) if f.startswith('RELEASE_') and f.endswith('.json'))
    if not rels:
        return None
    try:
        return dict(json.load(open(os.path.join(folder, rels[-1])))['files'])
    except (OSError, ValueError, KeyError):
        return None


def docs_unchanged(tool_dir, eds, edition):
    """code changed since the edition before this one, README and card byte for byte the same"""
    i = eds.index(edition) if edition in eds else -1
    if i < 1:
        return False
    a, b = release_files(os.path.join(tool_dir, eds[i - 1])), release_files(os.path.join(tool_dir, edition))
    if a is None or b is None:
        return False
    is_doc = lambda f: os.path.basename(f) in (README, CARD)
    docs = [f for f in set(a) | set(b) if is_doc(f) and '/' not in f]
    code = [f for f in set(a) | set(b) if f.rsplit('.', 1)[-1] in ('py', 'sh') and a.get(f) != b.get(f)]
    return bool(code) and bool(docs) and all(a.get(f) == b.get(f) for f in docs)


def has_howto(d, pages=(README, CARD)):
    """the page says how to change the tool: a register, or a heading; whether it is any good is for a reader, not this check"""
    return os.path.isfile(os.path.join(d, 'REGISTER.tsv')) or any(HOWTO.search(read(os.path.join(d, p))) for p in pages)


def standard_row(root, area, tool, edition=None):
    """a tool with its own editions: <area>/<tool>/<edition>/ and a current link. edition: judge this one (the gate, before current moves)"""
    td = os.path.join(root, area, tool)
    eds = editions(td)
    link = os.path.join(td, 'current')
    cur = os.readlink(link) if os.path.islink(link) else ''
    use = edition or cur or (eds[-1] if eds else '')
    held = [e for e in eds if version_key(e) > version_key(cur)] if cur else eds
    d = os.path.join(td, use) if use else td
    card, readme = os.path.join(d, CARD), os.path.join(d, README)
    rel = '%s/%s/%s' % (area, tool, 'current' if cur and not edition else use)
    faults = []
    if not use or not os.path.isdir(d):
        faults.append('NO_FILES %s' % rel)
    agents = os.path.join(root, area, AGENTS)
    if not os.path.isfile(card):
        faults.append('NO_CARD %s/%s' % (rel, CARD))
    if not os.path.isfile(readme):
        faults.append('NO_README %s/%s' % (rel, README))
    if os.path.isfile(agents) and not names_tool(read(agents), tool):
        faults.append('NOT_IN_AGENTS %s/%s does not name %s' % (area, AGENTS, tool))
    for p, name in ((readme, README), (card, CARD)):
        if os.path.isfile(p):
            faults += stale_lines(p, '%s/%s' % (rel, name))
            if version_forms(use) and not names_edition(read(p), use):
                faults.append('DOC_NOT_THIS_EDITION %s/%s does not name %s' % (rel, name, use))
    if use and os.path.isdir(d) and not has_howto(d):
        faults.append('NO_HOWTO %s: no REGISTER.tsv and no "How to change" heading in README or card' % rel)
    if use and docs_unchanged(td, eds, use):
        faults.append('DOCS_UNCHANGED %s: code changed since the edition before, README and card did not' % rel)
    row = dict(area=area, tool=tool, edition=cur or 'no current link', held=','.join(held), path=rel, run='',
               card='%s/%s' % (rel, CARD) if os.path.isfile(card) else '', readme='%s/%s' % (rel, README) if os.path.isfile(readme) else '',
               what=first_line(card, readme), faults=faults)
    return row


def executables(folder):
    """the commands in one folder, found from the code alone: a .sh, or a .py with a __main__ block; tests, planted bugs and makers left out; newest edition of each"""
    best = {}
    for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        p = os.path.join(folder, f)
        if not os.path.isfile(p) or f.startswith(('test_', 'mutants_', 'mk_', '__')) or not f.endswith(('.py', '.sh')):
            continue
        if f.endswith('.py') and '__main__' not in read(p):
            continue
        stem = re.sub(r'_v\d+(_\d+)*\.(py|sh)$', '', f)
        key = lambda x: tuple(int(n) for n in re.findall(r'_v(\d+)', x))
        best[stem] = max(best.get(stem, f), f, key=key)
    return sorted(best.values())


def package_files(d):
    """{file name: its path under the package, the shortest}; archives, old copies and tests left out"""
    out = {}
    for r, dirs, files in os.walk(d):
        dirs[:] = [x for x in dirs if x not in SKIP and x not in ('archive', '_old', 'tests', 'fixtures')]
        for f in files:
            if f.endswith(('.py', '.sh')):
                p = os.path.relpath(os.path.join(r, f), d)
                if f not in out or (p.count('/'), p) < (out[f].count('/'), out[f]):
                    out[f] = p
    return out


def package_rows(root, area, pkg, edition=None):
    """one release folder holding many tools (Alarm/alarm/<edition>): the numbered parts' tool folders, the cards, and for a part with no
    tool folder of its own, the tree folders that have a README"""
    base = os.path.join(root, area, pkg)
    edition = edition or os.readlink(os.path.join(base, 'current'))
    d = os.path.join(base, edition)
    rel0 = '%s/%s/current' % (area, pkg)
    agents_text, cards = read(os.path.join(d, AGENTS)), os.path.join(d, 'cards')
    stems = {}
    for f in sorted(os.listdir(cards)) if os.path.isdir(cards) else []:
        if f.endswith('.md'):
            stem = re.sub(r'_v\d+(_\d+)*$', '', f[:-3])
            stems[stem] = max(stems.get(stem, f[:-3]), f[:-3], key=lambda x: tuple(int(n) for n in re.findall(r'\d+', x)))
    rows = []
    files = package_files(d)
    rel_of = lambda p: '%s/%s' % (rel0, p)

    def add(part, tool, path, doc, run=''):
        c = stems.get(tool)
        faults = []
        if not c and not os.path.isfile(os.path.join(d, path, CARD)):
            faults.append('NO_CARD %s/%s has no card in cards/' % (rel0, path))
        if not names_tool(agents_text, tool):
            faults.append('NOT_IN_AGENTS %s/%s does not name %s' % (rel0, AGENTS, tool))
        rows.append(dict(area=area, tool=tool, edition=edition, held='', path='%s/%s' % (rel0, path), run=run,
                         card='%s/cards/%s.md' % (rel0, c) if c else '', readme='%s/%s/%s' % (rel0, path, README) if os.path.isfile(doc) else '',
                         what=first_line(doc), faults=faults))
    seen = set()
    for part in sorted(os.listdir(d)):
        if not re.match(r'\d\d_', part) or not os.path.isdir(os.path.join(d, part)):
            continue
        tops = [x for x in sorted(os.listdir(os.path.join(d, part))) if os.path.isdir(os.path.join(d, part, x))
                and x not in ('tree', 'proof_harness') and x not in SKIP]
        for t in tops:
            own = files.get(t + '.py') or files.get(t + '.sh') or ''
            add(part, t, '%s/%s' % (part, t), os.path.join(d, part, t, README), rel_of(own) if own else ''); seen.add(t)
        tree = os.path.join(d, part, 'tree', 'tools')   # both sources always: a public folder never hides a sibling in tree/tools (ChatGPT 610bafc538770aad)
        for t in sorted(os.listdir(tree)) if os.path.isdir(tree) else []:
            ex = executables(os.path.join(tree, t))
            if t in seen or t in tops:
                continue
            if ex or os.path.isfile(os.path.join(tree, t, README)):
                add(part, t, '%s/tree/tools/%s' % (part, t), os.path.join(tree, t, README),
                    ', '.join(rel_of('%s/tree/tools/%s/%s' % (part, t, x)) for x in ex)); seen.add(t)
    for stem, c in sorted(stems.items()):
        if stem not in seen:
            own = files.get(c + '.py') or files.get(c + '.sh') or ''
            add('cards', stem, 'cards/%s.md' % c, os.path.join(cards, c + '.md'), rel_of(own) if own else '')
            rows[-1]['readme'] = ''
            seen.add(stem)
    for name in sorted(set(re.findall(r'[A-Za-z0-9_]+\.(?:py|sh)', agents_text))):   # every command the agent page names
        stem = re.sub(r'\.(py|sh)$', '', name)
        bare = re.sub(r'_v\d+(_\d+)*$', '', stem)
        if stem in seen or bare in seen or bare in stems:
            continue
        seen.add(stem)
        if name in files:
            add('named', stem, files[name], os.path.join(d, files[name]), rel_of(files[name]))
            rows[-1]['what'], rows[-1]['readme'] = 'named in AGENTS.md', ''
        else:
            rows.append(dict(area=area, tool=stem, edition=edition, held='', path='', run='', card='', readme='', what='named in AGENTS.md, file not found',
                             faults=['NAMED_NOT_FOUND %s/%s names %s' % (rel0, AGENTS, name)]))
    return rows, edition


def package_page_faults(root, area, pkg, edition):
    d = os.path.join(root, area, pkg, edition)
    rel0 = '%s/%s/current' % (area, pkg)
    faults = []
    for name in (AGENTS, README):
        if not os.path.isfile(os.path.join(d, name)):
            faults.append('%s %s/%s' % ('NO_AREA_AGENTS' if name == AGENTS else 'NO_README', rel0, name))
    if not package_rows(root, area, pkg, edition)[0]:
        faults.append('NO_TOOLS %s: no tool found in the package' % rel0)
    if not has_howto(d, (AGENTS, README)):
        faults.append('NO_HOWTO %s: no REGISTER.tsv and no "How to change" heading in AGENTS or README' % rel0)
    pages = [(AGENTS, AGENTS), (README, README)]
    for part in sorted(os.listdir(d)):
        if (re.match(r'\d\d_', part) or part == 'Agentic') and os.path.isfile(os.path.join(d, part, README)):
            pages.append(('%s/%s' % (part, README), part))
    for rel, _ in pages:
        p = os.path.join(d, rel)
        if os.path.isfile(p):
            faults += stale_lines(p, '%s/%s' % (rel0, rel))
    for name in (AGENTS, README):
        if os.path.isfile(os.path.join(d, name)) and version_forms(edition) and not names_edition(read(os.path.join(d, name)), edition):
            faults.append('DOC_NOT_THIS_EDITION %s/%s does not name %s' % (rel0, name, edition))
    return faults


def is_package(root, area, tool, edition=None):
    d = os.path.join(root, area, tool, edition or 'current')
    return os.path.isdir(d) and any(re.match(r'\d\d_', x) for x in os.listdir(d))


def scan(root):
    """(rows, area faults); every row and fault in a fixed order"""
    root = os.path.realpath(root)
    if not os.path.isdir(root):
        raise Refused('NO_ROOT %s' % root)
    rows, area_faults = [], []
    for area in sorted(x for x in os.listdir(root) if os.path.isdir(os.path.join(root, x)) and x not in SKIP and not x.startswith('.')):
        ad = os.path.join(root, area)
        if area in OTHER_AREAS:
            continue
        tools = sorted(x for x in os.listdir(ad) if os.path.isdir(os.path.join(ad, x)) and x not in SKIP and not x.startswith('.'))
        packaged = False
        for tool in tools:
            if is_package(root, area, tool):
                pr, edition = package_rows(root, area, tool)
                rows += pr
                area_faults += package_page_faults(root, area, tool, edition)
                packaged = True
            elif os.path.islink(os.path.join(ad, tool, 'current')) or editions(os.path.join(ad, tool)):
                rows.append(standard_row(root, area, tool))
        if not os.path.isfile(os.path.join(ad, AGENTS)) and not packaged and tools:
            area_faults.append('NO_AREA_AGENTS %s/%s' % (area, AGENTS))
        elif os.path.isfile(os.path.join(ad, AGENTS)):
            area_faults += stale_lines(os.path.join(ad, AGENTS), '%s/%s' % (area, AGENTS))
    return rows, area_faults


def other_rows(root):
    out = []
    sk = os.path.join(root, 'Skills')
    for s in sorted(os.listdir(sk)) if os.path.isdir(sk) else []:
        p = os.path.join(sk, s, 'SKILL.md')
        if os.path.isfile(p):
            m = re.search(r'^description:\s*"?(.*)$', read(p), re.M)
            t = (m.group(1) if m else '').replace('|', '/').replace('`', '')
            out.append(('Skills', s, 'Skills/%s/SKILL.md' % s, t if len(t) <= 110 else t[:107] + '...'))
    tp = os.path.join(root, 'Templates')
    for f in sorted(os.listdir(tp)) if os.path.isdir(tp) else []:
        if f.endswith('.md') and f != README:
            out.append(('Templates', f[:-3], 'Templates/%s' % f, first_line(os.path.join(tp, f))))
    return out


def render(root):
    rows, area_faults = scan(root)
    n = sum(len(r['faults']) for r in rows) + len(area_faults)
    md = ['# What is released: read this first', '',
          RULE, '',
          'Generated by the home kit (`release_index_v1.py write`), rewritten by every install and release. Never edit by hand. Paths are under this folder.', '',
          '**Before you say something is not released, or build a tool: find it here, open its folder, then read its area page (`AGENTS.md`).**', '',
          ] + (['**Before changing anything: read `Learning_Loop/AGENTS.md`.**', ''] if os.path.isfile(os.path.join(root, 'Learning_Loop', AGENTS)) else []) + [
          'Document gaps now: %d (`INDEX.tsv`, last column; `release_index_v1.py check <this folder>` lists them). A gap means a page is behind the folder: the folder is right.' % n, '']
    areas = sorted({r['area'] for r in rows})
    for a in areas:
        ap = '%s/%s' % (a, AGENTS)
        here = [r for r in rows if r['area'] == a]
        page = ap if os.path.isfile(os.path.join(root, ap)) else None
        if page is None:
            alt = sorted({'/'.join(r['path'].split('/')[:3]) for r in here if r['path'].count('/') > 2})
            page = next(('%s/%s' % (x, AGENTS) for x in alt if os.path.isfile(os.path.join(root, x, AGENTS))), 'none yet')
        md += ['## %s (agent page: %s)' % (a, page), '', '| tool | edition | path | run | what it is | card | gaps |', '|---|---|---|---|---|---|---|']
        for r in here:
            ed = r['edition'] + (' (also installed, held: %s)' % r['held'] if r['held'] else '')
            run = ', '.join('`%s`' % x for x in r['run'].split(', ') if x) or 'see card'
            md.append('| %s | %s | `%s` | %s | %s | %s | %d |' % (r['tool'], ed, r['path'], run, r['what'], 'yes' if r['card'] else 'no', len(r['faults'])))
        md.append('')
    oth = other_rows(root)
    for a in OTHER_AREAS:
        here = [o for o in oth if o[0] == a]
        if here:
            md += ['## %s' % a, '', '| name | path | what it is |', '|---|---|---|'] + ['| %s | `%s` | %s |' % (o[1], o[2], o[3]) for o in here] + ['']
    tsv = ['\t'.join(COLS)]
    for r in rows:
        tsv.append('\t'.join('; '.join(r[c]) if c == 'faults' else str(r[c]) for c in COLS))
    for f in area_faults:
        tsv.append('\t'.join([''] * (len(COLS) - 1) + [f]))
    return '\n'.join(md) + '\n', '\n'.join(tsv) + '\n', rows, area_faults


def write(root):
    root = os.path.realpath(root)
    md, tsv, rows, af = render(root)
    for name, text in (('INDEX.md', md), ('INDEX.tsv', tsv)):
        p = os.path.join(root, name)
        tmp = '%s.tmp_%d' % (p, os.getpid())
        with open(tmp, 'w', encoding='utf-8') as f:
            f.write(text)
        os.chmod(tmp, 0o444)
        os.replace(tmp, p)
    print('INDEX WRITTEN %s: %d tools, %d document gaps' % (os.path.join(root, 'INDEX.md'), len(rows), sum(len(r['faults']) for r in rows) + len(af)))
    return 0


def check_tool(root, area, tool, edition=None):
    """the faults of one tool; edition: judge this installed edition, not the current link (the gate before current moves)"""
    root = os.path.realpath(root)
    td = os.path.join(root, area, tool)
    if not os.path.isdir(td):
        raise Refused('NO_TOOL %s/%s' % (area, tool))
    if is_package(root, area, tool, edition):
        rows, ed = package_rows(root, area, tool, edition)
        return [f for r in rows for f in r['faults']] + package_page_faults(root, area, tool, ed)
    faults = standard_row(root, area, tool, edition)['faults']
    if not os.path.isfile(os.path.join(root, area, AGENTS)):
        faults = ['NO_AREA_AGENTS %s/%s' % (area, AGENTS)] + faults
    return faults


def check(root, tool=None, edition=None):
    root = os.path.realpath(root)
    if tool:
        if tool.count('/') != 1:
            raise Refused('BAD_TOOL %s (usage: --tool <Area>/<tool>)' % tool)
        if edition and not os.path.isdir(os.path.join(root, tool, edition)):
            raise Refused('NO_EDITION %s/%s' % (tool, edition))
        faults = check_tool(root, *tool.split('/'), edition)
    else:
        md, tsv, rows, af = render(root)
        faults = [f for r in rows for f in r['faults']] + af
        if read(os.path.join(root, 'INDEX.md')) != md or read(os.path.join(root, 'INDEX.tsv')) != tsv:
            faults.append('INDEX_STALE %s/INDEX.md differs from the folders: run write' % root)
    for f in faults:
        print('FAULT', f)
    print('%s: %d document faults' % ('CHECK FAILED' if faults else 'CHECK OK', len(faults)))
    return 3 if faults else 0


def main(a):
    try:
        if a[:1] == ['write'] and len(a) == 2:
            return write(a[1])
        if a[:1] == ['check'] and len(a) == 2:
            return check(a[1])
        if a[:1] == ['check'] and len(a) == 4 and a[2] == '--tool':
            return check(a[1], a[3])
        if a[:1] == ['check'] and len(a) == 6 and a[2] == '--tool' and a[4] == '--edition':
            return check(a[1], a[3], a[5])
    except Refused as e:
        print('REFUSED %s' % e)
        return 2
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
