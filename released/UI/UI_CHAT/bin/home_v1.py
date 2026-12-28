"""home_v1.py (home_kit V1.1, STRATEGY 30 Oct 2026; TEST, NOT REVIEWED): keeps a tool home whole and its copies traceable. The source is
team/RESEARCH/tools/home_kit/home_v1.py; every tool home holds an exact copy at bin/home_v1.py (vendored like any other copy).
  python3 -B bin/home_v1.py vendor <dev forensics root> [--update]
      copy every VENDOR_PLAN.tsv row from the team's dev tree into this home, apply PATCHES_V1.json (each 'old' found exactly once in the
      dev source, else REFUSED), write VENDOR.tsv (home_path, dev_path, dev_sha16, home_sha16, bytes, change, role). A home file that
      exists with other bytes is REFUSED unless --update (then its twin .twins/<file>.pre_STRATEGY_<stamp> is made first).
  python3 -B bin/home_v1.py check [<dev forensics root>]
      every VENDOR.tsv row: the home copy still has its sha16 (else HOME_CHANGED); every RELEASE_*.json file still has its sha16 (else
      HOME_CHANGED). With the dev root (when it exists on this machine): a dev source with another sha16 is DEV_DRIFT (printed only: the dev
      tree has a newer file, a new release of this home may be due). Exit 3 on any HOME_CHANGED.
  python3 -B bin/home_v1.py release <NAME>
      write RELEASE_<NAME>.json (new): every file of this home with its sha16 (.twins/, caches, .DS_Store, older RELEASE files and the
      records RUN_PROOF.md, BASELINE.tsv left out); older RELEASE files move to .twins/.
  python3 -B bin/home_v1.py publish <destination folder>
      copy exactly the files of the newest RELEASE json (and the json) into the destination (for example the GitHub repo's
      Strategy/<tool>), then check every copy's sha16. A destination file that exists with other bytes is REFUSED (never overwritten).
The release procedure (research-tool-design H20-H21): edition -> release -> install -> test from the install -> current -> github -> commit.
  python3 -B bin/home_v1.py install <area folder>          e.g. ~/volat_release/Strategy
      the newest release into <area>/<home name>/<RELEASE>/ (a new folder, never overwritten), every sha16 checked, made read-only.
      `current` is NOT moved: the tests run from the new folder first.
  python3 -B bin/home_v1.py current <area folder>
      after the tests passed: <area>/<home name>/current -> the newest release folder; the previous link is kept as
      current.prev_<stamp> (nothing overwritten). Rollback: point current back by hand (mv -n current, ln -s <old release> current).
  python3 -B bin/home_v1.py github <area folder> <repo area folder>   e.g. ~/volat_release/Strategy ~/Documents/GitHub/Trading/Strategy
      V1.3.5 (the owner 2 Nov 2026: the repo is a one-way copy of volat_release): every installed edition the repo lacks is copied as
      <repo area>/<home name>/<RELEASE>/, the current.prev_<stamp> links it lacks too, and the repo's current link is set to the
      install's. Nothing else in the repo is touched or moved. Every check runs before the first write; an edition already in the repo
      with other bytes is REFUSED. RUN_PROOF.md and BASELINE.tsv stay in the dev home: they are not in the install. The owner commits.
V1.4.1 (asked for by the owner): in a managed release folder
(named volat_release, or holding INDEX.md) install and current rewrite INDEX.md (release_index_v1.py beside this file); current first refuses
NO_INDEX or NO_DOCS_CHECK when either is missing and DOCS_STALE when the edition's documents fail its check, moving nothing; github copies
INDEX.md and INDEX.tsv to the repo's top. Any other folder (a planted test area) has no gate: that is the one opt-out.
  --home <tool home> before any command works on that home instead of the one holding this copy (the kit's source runs on any home).
Exit 0 OK; 2 REFUSED <CODE>; 3 check failed."""
import subprocess, datetime as dt, hashlib, json, os, shutil, sys, re

HOME = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
PLAN, PATCHES, VENDOR = (os.path.join(HOME, x) for x in ('VENDOR_PLAN.tsv', 'PATCHES_V1.json', 'VENDOR.tsv'))
RECORDS = ('RUN_PROOF.md', 'BASELINE.tsv')   # the home's test record and landing log: copied to the repo beside the release


def set_home(h):
    global HOME, PLAN, PATCHES, VENDOR
    HOME = os.path.realpath(h)
    if not os.path.isdir(HOME):
        raise Refused('NO_HOME %s' % h)
    PLAN, PATCHES, VENDOR = (os.path.join(HOME, x) for x in ('VENDOR_PLAN.tsv', 'PATCHES_V1.json', 'VENDOR.tsv'))
COLS = ('home_path', 'dev_path', 'dev_sha16', 'home_sha16', 'bytes', 'change', 'role')
SKIP_DIRS = {'__pycache__', '.git', '.pytest_cache', '.twins', '.serena'}   # V1.3: Serena's own folder (machine paths)


class Refused(Exception):
    pass


def s16(data):
    return hashlib.sha256(data).hexdigest()[:16]


def sha16_file(p):
    with open(p, 'rb') as f:
        return s16(f.read())


def stamp():
    return dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')


def tsv(path):
    with open(path) as f:
        lines = [l.rstrip('\n') for l in f if l.strip() and not l.startswith('#')]
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:]]


def twin(p):
    """the copy kept before a home file is replaced: <home>/.twins/<its path>.pre_STRATEGY_<stamp> (out of sight, never released)"""
    t = os.path.join(HOME, '.twins', '%s.pre_STRATEGY_%s' % (os.path.relpath(p, HOME), stamp()))
    os.makedirs(os.path.dirname(t), exist_ok=True)
    shutil.copy2(p, t)
    return t


def write_bytes(p, data, mode_from=None):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = '%s.tmp%d' % (p, os.getpid())
    with open(tmp, 'wb') as f:
        f.write(data)
    if mode_from:
        shutil.copymode(mode_from, tmp)
    os.replace(tmp, p)


def vendor(dev, update=False):
    if not os.path.isdir(os.path.join(dev, 'team')):
        raise Refused('NO_DEV_TREE %s (no team/ folder)' % dev)
    plan = tsv(PLAN)
    patches = json.load(open(PATCHES))['patches']
    names = [r['home_path'] for r in plan]
    if len(set(names)) != len(names):
        raise Refused('PLAN_DUPLICATE')
    stray = [p for p in patches if p not in names]
    if stray:
        raise Refused('PATCH_NOT_IN_PLAN %s' % ','.join(stray))
    out, todo = [], []   # V1.3.4: two phases: every row is read, patched and checked first; nothing is written while a row can refuse
    for r in plan:
        src = os.path.join(dev, r['dev_path'])
        if not os.path.isfile(src):
            raise Refused('MISSING_IN_DEV %s' % r['dev_path'])
        raw = open(src, 'rb').read()
        data, why = raw, []
        for p in patches.get(r['home_path'], []):
            txt = data.decode('utf-8')
            n = txt.count(p['old'])
            if n != 1:
                raise Refused('PATCH_NOT_ONCE %s: found %d times: %s' % (r['home_path'], n, p['old'][:80]))
            data = txt.replace(p['old'], p['new']).encode('utf-8'); why.append(p['why'])
        dst = os.path.join(HOME, r['home_path'])
        if not os.path.exists(dst) or open(dst, 'rb').read() != data:
            if os.path.exists(dst) and not update:
                raise Refused('HOME_FILE_DIFFERS %s (use --update: a twin is made first)' % r['home_path'])
            todo.append((dst, data, src))
        out.append(dict(home_path=r['home_path'], dev_path=r['dev_path'], dev_sha16=s16(raw), home_sha16=s16(data), bytes=str(len(data)),
                        change=('patched: ' + '; '.join(why)) if why else 'exact', role=r['role']))
    for dst, data, src in todo:
        if os.path.exists(dst):
            twin(dst)
        write_bytes(dst, data, mode_from=src)
    changed = len(todo)
    text = '# VENDOR.tsv: written by bin/home_v1.py vendor from VENDOR_PLAN.tsv %s and PATCHES_V1.json %s at %s\n' % (
        sha16_file(PLAN), sha16_file(PATCHES), stamp())
    body = '\t'.join(COLS) + '\n' + ''.join('\t'.join(o[c] for c in COLS) + '\n' for o in out)
    if os.path.exists(VENDOR):
        old = open(VENDOR).read()
        if old.split('\n', 1)[1:] == [body]:
            print('VENDOR.tsv unchanged; %d files, %d written' % (len(out), changed)); return 0
        twin(VENDOR)
    write_bytes(VENDOR, (text + body).encode())
    print('VENDOR.tsv written: %d files (%d patched), %d written into the home' % (len(out), sum(o['change'] != 'exact' for o in out), changed))
    return 0


def release_files():
    out = {}
    for root, dirs, files in os.walk(HOME):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for f in sorted(files):
            if '.pre_' in f or f.endswith('.pyc') or f == '.DS_Store' or '.tmp' in f:
                continue
            if root == HOME and ((f.startswith('RELEASE_') and f.endswith('.json')) or f in RECORDS):
                continue   # older release files are history (.twins/); the records travel beside the release, never inside it
            p = os.path.join(root, f)
            out[os.path.relpath(p, HOME)] = sha16_file(p)
    return out


def check(dev=None):
    bad, drift, n = [], [], 0
    if not os.path.exists(VENDOR):
        raise Refused('NO_VENDOR_TSV (run: home_v1.py vendor <dev root>)')
    for r in tsv(VENDOR):
        n += 1; p = os.path.join(HOME, r['home_path'])
        got = sha16_file(p) if os.path.isfile(p) else 'MISSING'
        if got != r['home_sha16']:
            bad.append('HOME_CHANGED %s: %s, VENDOR.tsv says %s' % (r['home_path'], got, r['home_sha16']))
        if dev and os.path.isdir(dev):
            q = os.path.join(dev, r['dev_path'])
            d = sha16_file(q) if os.path.isfile(q) else 'MISSING'
            if d != r['dev_sha16']:
                drift.append('DEV_DRIFT %s: dev %s, copied from %s' % (r['dev_path'], d, r['dev_sha16']))
    rels = releases_in(HOME)
    if rels:
        R = json.load(open(os.path.join(HOME, rels[-1])))
        for f, want in R['files'].items():
            p = os.path.join(HOME, f)
            got = sha16_file(p) if os.path.isfile(p) else 'MISSING'
            if got != want:
                bad.append('HOME_CHANGED %s: %s, %s says %s' % (f, got, rels[-1], want))
    for x in bad + drift:
        print(x)
    print('%s: %d copies checked%s%s; %d home changes, %d dev drifts' % (
        'CHECK FAILED' if bad else 'CHECK OK', n, (', release %s' % rels[-1]) if rels else '',
        '' if dev and os.path.isdir(dev) else ' (no dev tree here: drift not checked)', len(bad), len(drift)))
    return 3 if bad else 0


def release(name):
    p = os.path.join(HOME, 'RELEASE_%s.json' % name)
    if os.path.exists(p):
        raise Refused('RELEASE_EXISTS %s' % p)
    for f in sorted(os.listdir(HOME)):   # the home keeps one release file at its top: older ones go to .twins/
        if f.startswith('RELEASE_') and f.endswith('.json'):
            t = os.path.join(HOME, '.twins', f)
            if os.path.lexists(t):
                t = '%s.pre_STRATEGY_%s' % (t, stamp())
            os.makedirs(os.path.dirname(t), exist_ok=True); os.rename(os.path.join(HOME, f), t)
            print('older release %s -> %s' % (f, os.path.relpath(t, HOME)))
    files = release_files()
    body = dict(name=name, utc=stamp(), home=os.path.basename(HOME), files=files, n_files=len(files),
                **{k: (sha16_file(f) if os.path.exists(f) else None) for k, f in (('vendor_sha16', VENDOR), ('plan_sha16', PLAN), ('patches_sha16', PATCHES))})
    write_bytes(p, (json.dumps(body, indent=1, sort_keys=True) + '\n').encode())
    print('RELEASE written: %s, %d files, sha16 %s' % (os.path.basename(p), len(files), sha16_file(p)))
    return 0


def publish(dest):
    rels = releases_in(HOME)
    if not rels:
        raise Refused('NO_RELEASE (run: home_v1.py release <NAME>)')
    R = json.load(open(os.path.join(HOME, rels[-1])))
    files = dict(R['files']); files[rels[-1]] = sha16_file(os.path.join(HOME, rels[-1]))
    dest = os.path.realpath(dest)
    if dest == HOME or dest.startswith(HOME + os.sep):
        raise Refused('DEST_INSIDE_HOME %s' % dest)
    for f, want in files.items():
        src = os.path.join(HOME, f)
        if f != rels[-1] and sha16_file(src) != want:
            raise Refused('HOME_CHANGED %s since %s: release again first' % (f, rels[-1]))
        d = os.path.join(dest, f)
        if os.path.exists(d) and sha16_file(d) != want:
            raise Refused('DEST_FILE_DIFFERS %s (never overwritten)' % d)
    n = 0
    for f in sorted(files):
        d = os.path.join(dest, f)
        if not os.path.exists(d):
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(os.path.join(HOME, f), d); n += 1
    bad = [f for f, want in files.items() if sha16_file(os.path.join(dest, f)) != want]
    for f in bad:
        print('COPY_DIFFERS', f)
    print('%s: %s, %d files, %d copied now, %d already there -> %s' % ('PUBLISH FAILED' if bad else 'PUBLISHED', rels[-1], len(files), n,
                                                                     len(files) - n, dest))
    return 3 if bad else 0


def version_key(name):
    """RELEASE_<NAME>_V<a>_<b>[_<c>].json -> (name part, (a, b, c)): V1_10 sorts after V1_9 (V1.4; as text it sorted before)."""
    base = name[:-len('.json')] if name.endswith('.json') else name
    m = re.match(r'(.*)_V(\d+(?:_\d+)*)$', base)
    return (m.group(1), tuple(int(x) for x in m.group(2).split('_'))) if m else (base, ())


def releases_in(d):
    """the RELEASE_*.json files of folder d, oldest first, newest last, by version number"""
    return sorted((f for f in os.listdir(d) if f.startswith('RELEASE_') and f.endswith('.json')), key=version_key)


def newest_release():
    rels = releases_in(HOME)
    if not rels:
        raise Refused('NO_RELEASE (run: home_v1.py release <NAME>)')
    return rels[-1], rels[-1][len('RELEASE_'):-len('.json')]


def read_only(root):
    for d, dirs, files in os.walk(root):
        for f in files:
            p = os.path.join(d, f); os.chmod(p, os.stat(p).st_mode & ~0o222)
    for d, dirs, files in sorted(os.walk(root), key=lambda x: -len(x[0])):
        os.chmod(d, os.stat(d).st_mode & ~0o222)


def release_root(area):
    """the managed release folder holding this area: named volat_release, or holding INDEX.md; None otherwise (a planted or other folder: no gate)"""
    root = os.path.dirname(os.path.realpath(area))
    return root if os.path.basename(root) == 'volat_release' or os.path.isfile(os.path.join(root, 'INDEX.md')) else None


def index_tool():
    p = os.path.join(os.path.dirname(os.path.realpath(__file__)), 'release_index_v1.py')
    if not os.path.isfile(p):
        raise Refused('NO_DOCS_CHECK %s (run the kit\'s source with --home <tool home>)' % p)
    sys.path.insert(0, os.path.dirname(p))
    import release_index_v1
    return release_index_v1


def refresh_index(area):
    root = release_root(area)
    if root:
        index_tool().write(root)


def docs_gate(area, name):
    root = release_root(area)
    if not root:
        return
    tool = index_tool()
    if not os.path.isfile(os.path.join(root, 'INDEX.md')):
        raise Refused('NO_INDEX %s: current not moved. Run release_index_v1.py write on that folder.' % root)
    faults = tool.check_tool(root, os.path.basename(os.path.realpath(area)), os.path.basename(HOME), name)
    for f in faults:
        print('FAULT', f)
    if faults:
        raise Refused('DOCS_STALE %d document faults in %s: current not moved. Fix the documents in a new edition.' % (len(faults), name))


def install(area):
    if release_root(area):
        index_tool()   # before anything is copied: a kit without its checker cannot keep the index
    rel, name = newest_release()
    dest = os.path.join(os.path.realpath(area), os.path.basename(HOME), name)
    if os.path.lexists(dest):
        raise Refused('INSTALLED_ALREADY %s (an installed edition is never overwritten: make a new edition)' % dest)
    rc = publish(dest)
    if rc != 0:
        return rc
    read_only(dest)
    cur = os.path.join(os.path.dirname(dest), 'current')
    print('INSTALLED %s read-only; current -> %s (not moved: test from the new folder, then run current)' % (
        dest, os.readlink(cur) if os.path.islink(cur) else 'none'))
    refresh_index(area)
    return 0


PAGES = ('README.md', 'TOOL_CARD.md', 'CHANGELOG.md')


def code_changed(tool, old, new):
    """True when the new edition's files differ from the edition current points to, pages and release files left out; no current: True"""
    if not old:
        return True
    a, b = edition_files(os.path.join(tool, old)), edition_files(os.path.join(tool, new))
    if a is None or b is None:
        return True
    keep = lambda d: {f: v for f, v in d.items() if f not in PAGES and not (f.startswith('RELEASE_') and f.endswith('.json'))}
    return keep(a) != keep(b)


def loop_gate(area, tool, old, name, loop_edition=None):
    """V1.4.5 (asked for by the owner; PROCESS 3 Nov): a code change goes current only when the
    learning loop has a tools row naming its edition: <release root>/Learning_Loop/LOOP.env gives LOOP_CHECK and LOOP_ROOT"""
    root = release_root(area)
    if not root or not code_changed(tool, old, name):
        return
    env = os.path.join(root, 'Learning_Loop', 'LOOP.env')
    if not os.path.isfile(env):
        raise Refused('NO_LOOP_CONFIG %s: current not moved' % env)
    cfg = dict(l.strip().split('=', 1) for l in open(env) if '=' in l and not l.startswith('#'))
    if not os.path.isfile(cfg.get('LOOP_CHECK', '')) or not os.path.isdir(cfg.get('LOOP_ROOT', '')):
        raise Refused('NO_LOOP_CHECK %s names %s, %s: current not moved' % (env, cfg.get('LOOP_CHECK'), cfg.get('LOOP_ROOT')))
    ed = loop_edition or name
    r = subprocess.run([sys.executable, '-B', cfg['LOOP_CHECK'], cfg['LOOP_ROOT'], '--edition', ed], capture_output=True, text=True)
    print(r.stdout.rstrip())
    if r.returncode != 0:
        raise Refused('LOOP_NOT_LOGGED %s: no valid try row in the learning loop names it (add_row.py, then current again): current not moved' % ed)


def current(area, loop_edition=None):
    rel, name = newest_release()
    tool = os.path.join(os.path.realpath(area), os.path.basename(HOME))
    if not os.path.isdir(os.path.join(tool, name)):
        raise Refused('NOT_INSTALLED %s (run install first)' % os.path.join(tool, name))
    link = os.path.join(tool, 'current')
    if os.path.islink(link) and os.readlink(link) == name:
        print('CURRENT UNCHANGED: %s -> %s' % (link, name)); return 0
    docs_gate(area, name)
    loop_gate(area, tool, os.readlink(link) if os.path.islink(link) else None, name, loop_edition)
    prev = None
    if os.path.lexists(link):
        prev = '%s.prev_%s' % (link, stamp())
        if os.path.lexists(prev):
            raise Refused('PREV_EXISTS %s' % prev)
        os.rename(link, prev)
    os.symlink(name, link)
    print('CURRENT %s -> %s%s' % (link, name, (' (previous link kept: %s -> %s)' % (os.path.basename(prev), os.readlink(prev))) if prev else ''))
    refresh_index(area)
    return 0


def edition_files(folder):
    """an installed edition's release: {file: sha16}, the release json included; None when the folder holds no release"""
    rels = releases_in(folder)
    if not rels:
        return None
    files = dict(json.load(open(os.path.join(folder, rels[-1])))['files'])
    files[rels[-1]] = sha16_file(os.path.join(folder, rels[-1]))
    return files


def github(area, repo_area):
    area, repo_area = os.path.realpath(area), os.path.realpath(repo_area)
    if area == repo_area or os.path.basename(area) != os.path.basename(repo_area):
        raise Refused('AREA_MISMATCH %s %s (usage since V1.3.5: github <area in volat_release> <the same area in the repo>)' % (area, repo_area))
    rel, name = newest_release()
    src, dest = os.path.join(area, os.path.basename(HOME)), os.path.join(repo_area, os.path.basename(HOME))
    if not os.path.isdir(os.path.join(src, name)):
        raise Refused('NOT_INSTALLED %s (run install first)' % os.path.join(src, name))
    link = os.path.join(src, 'current')
    if not os.path.islink(link):
        raise Refused('NO_CURRENT %s (run current first)' % link)
    # every check before the first write
    new = []
    for e in sorted(os.listdir(src)):
        p = os.path.join(src, e)
        files = None if os.path.islink(p) or not os.path.isdir(p) else edition_files(p)
        if files is None:
            continue
        for f, want in files.items():
            if not os.path.isfile(os.path.join(p, f)) or sha16_file(os.path.join(p, f)) != want:
                raise Refused('INSTALL_CHANGED %s' % os.path.join(p, f))
        d = os.path.join(dest, e)
        if not os.path.lexists(d):
            new.append((e, files))
            continue
        for f, want in files.items():
            if not os.path.isfile(os.path.join(d, f)) or sha16_file(os.path.join(d, f)) != want:
                raise Refused('DEST_FILE_DIFFERS %s (never overwritten)' % os.path.join(d, f))
    links = [e for e in sorted(os.listdir(src)) if e.startswith('current.prev_') and os.path.islink(os.path.join(src, e))]
    for e in links:
        d = os.path.join(dest, e)
        if os.path.lexists(d) and (not os.path.islink(d) or os.readlink(d) != os.readlink(os.path.join(src, e))):
            raise Refused('DEST_LINK_DIFFERS %s (never overwritten)' % d)
    d = os.path.join(dest, 'current')
    if os.path.lexists(d) and not os.path.islink(d):
        raise Refused('DEST_LINK_DIFFERS %s is not a link' % d)
    os.makedirs(dest, exist_ok=True)
    for e, files in new:
        tmp = os.path.join(dest, '.tmp_%s_%s' % (e, stamp()))
        shutil.copytree(os.path.join(src, e), tmp, symlinks=True, ignore=shutil.ignore_patterns('.DS_Store', '__pycache__', '*.pyc'))
        for r, dirs, fs in os.walk(tmp):   # the install is read-only; git needs its copy writable
            os.chmod(r, os.stat(r).st_mode | 0o700)
            for f in fs:
                if not os.path.islink(os.path.join(r, f)):
                    os.chmod(os.path.join(r, f), os.stat(os.path.join(r, f)).st_mode | 0o200)
        bad = [f for f, want in files.items() if sha16_file(os.path.join(tmp, f)) != want]
        if bad:
            raise Refused('COPY_DIFFERS %s in %s' % (bad[0], tmp))
        os.rename(tmp, os.path.join(dest, e))
        print('edition %s copied, %d release files checked' % (e, len(files)))
    n = 0
    for e in links:
        if not os.path.lexists(os.path.join(dest, e)):
            os.symlink(os.readlink(os.path.join(src, e)), os.path.join(dest, e)); n += 1
    want = os.readlink(link)
    if not os.path.islink(d) or os.readlink(d) != want:
        tmp = '%s.tmp_%s' % (d, stamp())
        os.symlink(want, tmp)
        os.replace(tmp, d)
    root = release_root(area)
    if root and os.path.isfile(os.path.join(root, 'INDEX.md')):
        for f in ('INDEX.md', 'INDEX.tsv'):
            tmp = os.path.join(os.path.dirname(repo_area), f + '.tmp_' + stamp())
            shutil.copyfile(os.path.join(root, f), tmp)
            os.replace(tmp, os.path.join(os.path.dirname(repo_area), f))
    print('GITHUB %s: %d editions copied, %d old links added, current -> %s; nothing else touched. The owner commits.' % (dest, len(new), n, want))
    return 0


def main(a):
    try:
        if a[:1] == ['--home'] and len(a) >= 3:
            set_home(a[1]); a = a[2:]
        if a[:1] == ['install'] and len(a) == 2:
            return install(a[1])
        if a[:1] == ['current'] and len(a) == 2:
            return current(a[1])
        if a[:1] == ['current'] and len(a) == 4 and a[2] == '--loop-edition':
            return current(a[1], a[3])
        if a[:1] == ['github'] and len(a) == 3:
            return github(a[1], a[2])
        if a[:1] == ['publish'] and len(a) == 2:
            return publish(a[1])
        if a[:1] == ['vendor'] and len(a) in (2, 3):
            return vendor(a[1], update='--update' in a[2:])
        if a[:1] == ['check'] and len(a) in (1, 2):
            return check(a[1] if len(a) == 2 else None)
        if a[:1] == ['release'] and len(a) == 2:
            return release(a[1])
    except Refused as e:
        print('REFUSED %s' % e); return 2
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
