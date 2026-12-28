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
  python3 -B bin/home_v1.py github <repo area folder> <archive folder>   e.g. ~/Documents/GitHub/Trading/Strategy, a WDBLACK folder
      the repo holds the current edition only: an older edition's folder <repo area>/<home name> is moved whole into
      <archive>/<home name>_<its release>_<stamp> (git keeps the history once committed), then the newest release is published there,
      with RUN_PROOF.md and BASELINE.tsv when the home has them. The owner commits.
  --home <tool home> before any command works on that home instead of the one holding this copy (the kit's source runs on any home).
Exit 0 OK; 2 REFUSED <CODE>; 3 check failed."""
import datetime as dt, hashlib, json, os, shutil, sys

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
SKIP_DIRS = {'__pycache__', '.git', '.pytest_cache', '.twins'}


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
    out, changed = [], 0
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
        if os.path.exists(dst) and open(dst, 'rb').read() != data:
            if not update:
                raise Refused('HOME_FILE_DIFFERS %s (use --update: a twin is made first)' % r['home_path'])
            twin(dst)
        if not os.path.exists(dst) or open(dst, 'rb').read() != data:
            write_bytes(dst, data, mode_from=src); changed += 1
        out.append(dict(home_path=r['home_path'], dev_path=r['dev_path'], dev_sha16=s16(raw), home_sha16=s16(data), bytes=str(len(data)),
                        change=('patched: ' + '; '.join(why)) if why else 'exact', role=r['role']))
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
            if '.pre_STRATEGY_' in f or f.endswith('.pyc') or f == '.DS_Store' or '.tmp' in f:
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
    rels = sorted(f for f in os.listdir(HOME) if f.startswith('RELEASE_') and f.endswith('.json'))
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
    rels = sorted(f for f in os.listdir(HOME) if f.startswith('RELEASE_') and f.endswith('.json'))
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


def newest_release():
    rels = sorted(f for f in os.listdir(HOME) if f.startswith('RELEASE_') and f.endswith('.json'))
    if not rels:
        raise Refused('NO_RELEASE (run: home_v1.py release <NAME>)')
    return rels[-1], rels[-1][len('RELEASE_'):-len('.json')]


def read_only(root):
    for d, dirs, files in os.walk(root):
        for f in files:
            p = os.path.join(d, f); os.chmod(p, os.stat(p).st_mode & ~0o222)
    for d, dirs, files in sorted(os.walk(root), key=lambda x: -len(x[0])):
        os.chmod(d, os.stat(d).st_mode & ~0o222)


def install(area):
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
    return 0


def current(area):
    rel, name = newest_release()
    tool = os.path.join(os.path.realpath(area), os.path.basename(HOME))
    if not os.path.isdir(os.path.join(tool, name)):
        raise Refused('NOT_INSTALLED %s (run install first)' % os.path.join(tool, name))
    link = os.path.join(tool, 'current')
    if os.path.islink(link) and os.readlink(link) == name:
        print('CURRENT UNCHANGED: %s -> %s' % (link, name)); return 0
    prev = None
    if os.path.lexists(link):
        prev = '%s.prev_%s' % (link, stamp())
        if os.path.lexists(prev):
            raise Refused('PREV_EXISTS %s' % prev)
        os.rename(link, prev)
    os.symlink(name, link)
    print('CURRENT %s -> %s%s' % (link, name, (' (previous link kept: %s -> %s)' % (os.path.basename(prev), os.readlink(prev))) if prev else ''))
    return 0


def github(repo_area, archive):
    rel, name = newest_release()
    dest = os.path.join(os.path.realpath(repo_area), os.path.basename(HOME))
    if os.path.isdir(dest):
        old = sorted(f for f in os.listdir(dest) if f.startswith('RELEASE_') and f.endswith('.json'))
        if old != [rel]:
            tag = old[-1][len('RELEASE_'):-len('.json')] if old else 'NO_RELEASE'
            a = os.path.join(os.path.realpath(archive), '%s_%s_%s' % (os.path.basename(HOME), tag, stamp()))
            if os.path.lexists(a):
                raise Refused('ARCHIVE_EXISTS %s' % a)
            os.makedirs(os.path.dirname(a), exist_ok=True)
            shutil.move(dest, a)
            print('older edition %s moved whole to %s' % (tag, a))
    rc = publish(dest)
    for f in RECORDS:
        src, d = os.path.join(HOME, f), os.path.join(dest, f)
        if os.path.isfile(src):
            if os.path.exists(d) and sha16_file(d) != sha16_file(src):
                raise Refused('DEST_FILE_DIFFERS %s (never overwritten)' % d)
            if not os.path.exists(d):
                shutil.copy2(src, d)
            print('record %s %s' % (f, sha16_file(d)))
    return rc


def main(a):
    try:
        if a[:1] == ['--home'] and len(a) >= 3:
            set_home(a[1]); a = a[2:]
        if a[:1] == ['install'] and len(a) == 2:
            return install(a[1])
        if a[:1] == ['current'] and len(a) == 2:
            return current(a[1])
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
