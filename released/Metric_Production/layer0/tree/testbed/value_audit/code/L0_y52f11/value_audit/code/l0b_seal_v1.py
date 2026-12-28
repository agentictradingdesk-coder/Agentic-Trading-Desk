#!/usr/bin/env python3
"""l0b_seal_v1.py: THE SEAL of a built l0b day (DAYB for the JUDGE, 5 Oct 2026). PAPER F258.
  python3 l0b_seal_v1.py <D> --plan <BUILD_PLAN.tsv> --editions <editions register> --command <day_build_v<n>.py> [--root <l0b root>]
      writes <root>/<D>/SEAL_<D>.tsv LAST ('x', never over): its banner
        '# era TARDIS; l0b seal <sha16 of this tool>; day <D>; files <n>; bytes <b>; editions <path> <sha16>; plan <path> <sha16>;
         command <path> <sha16>; sealed <UTC>'
      then the header 'path size sha16' and one line per file of the day folder (path relative to <root>/<D>, sorted; SEAL_<D>.tsv
      itself not listed); then makes the day folder read-only: chmod -R a-w <root>/<D>.
  python3 l0b_seal_v1.py check <D> [--root <l0b root>]
      re-hashes every file the seal lists and lists every file of the folder the seal does not; prints SEAL OK (exit 0) or each
      difference: CHANGED <path> (size and sha16 then and now), MISSING <path>, EXTRA <path> (exit 1); and whether the folder is read-only.
Root: ${DATA_DRIVE}/volat_l0b on the Mac, ~/mnt/WDBLACK/volat_l0b in the VM."""
import datetime, hashlib, os, stat, subprocess, sys

ROOTS = ('${DATA_DRIVE}/volat_l0b', os.path.expanduser('~/mnt/WDBLACK/volat_l0b'))


def sha16(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest()[:16]


def root_of(a):
    if '--root' in a:
        return a[a.index('--root') + 1]
    for r in ROOTS:
        if os.path.isdir(os.path.dirname(r)):
            return r
    raise SystemExit('no l0b root')


def files_of(d, seal_name):
    out = []
    for dp, ds, fs in os.walk(d):
        ds.sort()
        for f in sorted(fs):
            p = os.path.join(dp, f); rel = os.path.relpath(p, d)
            if rel != seal_name:
                out.append(rel)
    return sorted(out)


def seal(D, a):
    root = root_of(a); d = os.path.join(root, D); name = 'SEAL_%s.tsv' % D
    plan, eds, cmd = a[a.index('--plan') + 1], a[a.index('--editions') + 1], a[a.index('--command') + 1]
    rows = []; tot = 0
    for rel in files_of(d, name):
        p = os.path.join(d, rel); n = os.path.getsize(p); tot += n
        rows.append('%s\t%d\t%s' % (rel, n, sha16(p)))
    me = os.path.abspath(__file__)
    banner = '# era TARDIS; l0b seal %s; day %s; files %d; bytes %d; editions %s %s; plan %s %s; command %s %s; sealed %s' % (
        sha16(me), D, len(rows), tot, eds, sha16(eds), plan, sha16(plan), cmd, sha16(cmd),
        datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
    with open(os.path.join(d, name), 'x') as f:
        f.write(banner + '\npath\tsize\tsha16\n' + ''.join(r + '\n' for r in rows))
    r = subprocess.run(['chmod', '-R', 'a-w', d]).returncode
    print('SEALED %s: %d files, %d bytes, %s %s; chmod -R a-w rc %d' % (D, len(rows), tot, name, sha16(os.path.join(d, name)), r))
    return 0 if r == 0 else 6


def check(D, a):
    root = root_of(a); d = os.path.join(root, D); name = 'SEAL_%s.tsv' % D; sp = os.path.join(d, name)
    if not os.path.exists(sp):
        print('NO SEAL %s' % sp); return 1
    lines = open(sp).read().splitlines(); listed = {}
    for l in lines[2:]:
        t = l.split('\t')
        if len(t) == 3:
            listed[t[0]] = (int(t[1]), t[2])
    diffs = []
    for rel, (n, h) in sorted(listed.items()):
        p = os.path.join(d, rel)
        if not os.path.exists(p):
            diffs.append('MISSING %s' % rel); continue
        n2 = os.path.getsize(p); h2 = sha16(p)
        if (n2, h2) != (n, h):
            diffs.append('CHANGED %s: size %d sha16 %s at the seal, now %d %s' % (rel, n, h, n2, h2))
    for rel in files_of(d, name):
        if rel not in listed:
            diffs.append('EXTRA %s' % rel)
    wr = 0
    for dp, ds, fs in os.walk(d):
        for x in ds + fs:
            p = os.path.join(dp, x)
            if not os.path.islink(p) and os.lstat(p).st_mode & (stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH):
                wr += 1
    wr += 1 if os.stat(d).st_mode & (stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH) else 0
    ro = 'read-only: yes (no write bit on the folder or any file)' if not wr else 'read-only: NO (%d entries keep a write bit on this machine)' % wr
    if diffs:
        print('SEAL DIFFERENT %s: %d differences; %s\n%s' % (D, len(diffs), ro, '\n'.join(diffs[:200]))); return 1
    print('SEAL OK %s: %d files re-hashed, every one the same as at the seal; %s; %s' % (D, len(listed), ro, lines[0])); return 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'check':
        sys.exit(check(a[1], a))
    if a and len(a[0]) == 8 and a[0].isdigit() and '--plan' in a:
        sys.exit(seal(a[0], a))
    print(__doc__); sys.exit(2)
