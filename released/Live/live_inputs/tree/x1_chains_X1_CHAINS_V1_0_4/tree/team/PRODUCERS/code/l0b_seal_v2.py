#!/usr/bin/env python3
"""l0b_seal_v2.py (EDGE1, edition 2, 18 Oct 2026; MX3; edition 1 e96c866651aaf5b8 kept; DRAFT for EDGE2's review; ARCH's yes before layer 0).
EDITION 2 = REVIEW_LEAD_EDGE2_SEAL_V2 (00c27894bb05aa40): SL1 the group's files are the Parquet, its manifest and EVERY file the manifest's
'# files' section names (carry, stats, fit, rawcheck: saved before the write), each checked against the manifest's bytes and sha16 before
sealing (a missing or changed one refuses), never guessed by existence; SL2 code given as (path, sha16 at import) recorded as given; SL3 a
writer's temporary file of the group in the day folder refuses the seal.
THE SEAL of one add-on group-day in X1 (ADDON_ARCHITECTURE_V4 sections 7 and 10). Edition 1 (l0b_seal_v1.py) sealed a whole l0b day folder;
the add-on writes several groups into one day folder from one day job, so edition 2 seals ONE GROUP at a time and never the folder.
  seal(root, D, group, code=(), note='') -> (seal path, sha16)
      checks first: <root>/day=<D>/<GROUP>.parquet and MANIFEST_X1_<D>_<GROUP>.tsv exist, the manifest's parquet_sha16 and parquet_bytes
      equal the file's (else SealRefused, nothing written); lists the group's files: the Parquet, its manifest, and when present the CARRY
      <root>/carry/<GROUP>/<D>.npz and the fit table <root>/fit/<GROUP>/<D>.npz (or .parquet) (paths relative to root); writes
      <root>/day=<D>/SEAL_X1_<D>_<GROUP>.tsv LAST, opened 'x' (never over): the banner
        '# era TARDIS; x1 seal <sha16 of this tool>; day <D>; group <G>; files <n>; bytes <b>; manifest <sha16>; code <name@sha16;...>;
         note <note>; sealed <UTC>'
      the header 'path size sha16' and one line per file; then chmod a-w on each listed file and on the seal (the day folder stays
      writable: other groups of the day may still be written).
  check(root, D, group) -> (ok, lines): re-hashes every listed file (CHANGED, MISSING), and says whether each is read-only.
CLI: python3 l0b_seal_v2.py seal <root> <D> <GROUP> [code ...] | check <root> <D> <GROUP>"""
import datetime
import hashlib
import os
import stat
import sys


class SealRefused(Exception):
    pass


def sha16(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest()[:16]


def _manifest_row(path):
    lines = [l for l in open(path).read().splitlines()]
    head = lines[1].split('\t'); vals = lines[2].split('\t')
    return dict(zip(head, vals))


def _manifest_files(man):
    lines = open(man).read().splitlines()
    files = {}
    if '# files' in lines:
        for l in lines[lines.index('# files') + 2:]:
            if l.strip():
                k, rel, n, h = l.split('\t')
                files[k] = (rel, int(n), h)
    return files


def group_files(root, D, group):
    """the Parquet, its manifest, and every file the manifest names (SL1)"""
    man = os.path.join(root, 'day=%s' % D, 'MANIFEST_X1_%s_%s.tsv' % (D, group))
    rel = ['day=%s/%s.parquet' % (D, group), 'day=%s/MANIFEST_X1_%s_%s.tsv' % (D, D, group)]
    return rel + [v[0] for k, v in sorted(_manifest_files(man).items())]


def seal(root, D, group, code=(), note=''):
    d = os.path.join(root, 'day=%s' % D)
    pq_path = os.path.join(d, '%s.parquet' % group)
    man = os.path.join(d, 'MANIFEST_X1_%s_%s.tsv' % (D, group))
    out = os.path.join(d, 'SEAL_X1_%s_%s.tsv' % (D, group))
    for p in (pq_path, man):
        if not os.path.isfile(p):
            raise SealRefused('missing %s: nothing sealed' % p)
    if os.path.exists(out):
        raise SealRefused('%s exists: never written over' % out)
    tmps = [f for f in os.listdir(d) if f.startswith('.%s.parquet.tmp_' % group)]
    if tmps:
        raise SealRefused('%s: a writer\'s temporary file is there (%s): running or died; nothing sealed' % (group, tmps[0]))
    for k, (rel, n, h) in _manifest_files(man).items():
        p = os.path.join(root, rel)
        if not os.path.isfile(p):
            raise SealRefused('%s: the manifest names %s %s, which is not there: nothing sealed' % (group, k, rel))
        if (os.path.getsize(p), sha16(p)) != (n, h):
            raise SealRefused('%s: %s %s differs from the manifest (%d %s): nothing sealed' % (group, k, rel, n, h))
    m = _manifest_row(man)
    got_sha, got_n = sha16(pq_path), os.path.getsize(pq_path)
    if m.get('parquet_sha16') != got_sha or str(got_n) != m.get('parquet_bytes'):
        raise SealRefused('%s: the manifest says %s %s bytes, the file is %s %d bytes: nothing sealed'
                          % (group, m.get('parquet_sha16'), m.get('parquet_bytes'), got_sha, got_n))
    rows, tot = [], 0
    for rel in group_files(root, D, group):
        p = os.path.join(root, rel); n = os.path.getsize(p); tot += n
        rows.append('%s\t%d\t%s' % (rel, n, sha16(p)))
    me = os.path.abspath(__file__)
    banner = ('# era TARDIS; x1 seal %s; day %s; group %s; files %d; bytes %d; manifest %s; code %s; note %s; sealed %s'
              % (sha16(me), D, group, len(rows), tot, sha16(man),
                 ';'.join('%s@%s' % (os.path.basename(c[0]), c[1]) if isinstance(c, (tuple, list)) else '%s@%s@now' % (os.path.basename(c), sha16(c)) for c in code) or '-',
                 note or '-', datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')))
    with open(out, 'x') as f:
        f.write(banner + '\npath\tsize\tsha16\n' + ''.join(r + '\n' for r in rows))
    for rel in [r.split('\t')[0] for r in rows] + [os.path.relpath(out, root)]:
        p = os.path.join(root, rel)
        os.chmod(p, os.stat(p).st_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))
    return out, sha16(out)


def check(root, D, group):
    out = os.path.join(root, 'day=%s' % D, 'SEAL_X1_%s_%s.tsv' % (D, group))
    if not os.path.exists(out):
        return False, ['NO SEAL %s' % out]
    lines = open(out).read().splitlines()
    diffs, writable = [], 0
    for l in lines[2:]:
        rel, n, h = l.split('\t')
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            diffs.append('MISSING %s' % rel); continue
        n2, h2 = os.path.getsize(p), sha16(p)
        if (n2, h2) != (int(n), h):
            diffs.append('CHANGED %s: size %s sha16 %s at the seal, now %d %s' % (rel, n, h, n2, h2))
        if os.stat(p).st_mode & (stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH):
            writable += 1
    if os.stat(out).st_mode & (stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH):
        writable += 1
    ro = 'read-only: yes' if not writable else 'read-only: NO (%d files keep a write bit)' % writable
    if diffs:
        return False, ['SEAL DIFFERENT %s %s: %d differences; %s' % (D, group, len(diffs), ro)] + diffs
    return True, ['SEAL OK %s %s: %d files re-hashed, the same as at the seal; %s; %s' % (D, group, len(lines) - 2, ro, lines[0])]


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 4 and a[0] == 'seal':
        p, h = seal(a[1], a[2], a[3], code=a[4:]); print('SEALED %s %s' % (p, h)); sys.exit(0)
    if len(a) == 4 and a[0] == 'check':
        ok, ls = check(a[1], a[2], a[3]); print('\n'.join(ls)); sys.exit(0 if ok else 1)
    print(__doc__); sys.exit(2)
