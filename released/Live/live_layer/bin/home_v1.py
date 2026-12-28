"""home_v1.py (home_kit V1.0, STRATEGY 30 Oct 2026; TEST, NOT REVIEWED): keeps a tool home whole and its copies traceable. The source is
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
      write RELEASE_<NAME>.json (new): every file of this home with its sha16 (.twins/, caches and .DS_Store left out).
  python3 -B bin/home_v1.py publish <destination folder>
      copy exactly the files of the newest RELEASE json (and the json) into the destination (for example the GitHub repo's
      Strategy/<tool>), then check every copy's sha16. A destination file that exists with other bytes is REFUSED (never overwritten).
Exit 0 OK; 2 REFUSED <CODE>; 3 check failed."""
import datetime as dt, hashlib, json, os, shutil, sys

HOME = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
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
    files = release_files()
    body = dict(name=name, utc=stamp(), home=os.path.basename(HOME), files=files, n_files=len(files),
                vendor_sha16=sha16_file(VENDOR), plan_sha16=sha16_file(PLAN), patches_sha16=sha16_file(PATCHES))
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


def main(a):
    try:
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
