#!/usr/bin/env python3
"""compare_parts_v1.py (LAYERS fork A, 30 Oct 2026; research-tool-design H10: an exact rebuild, file by file by content).
Compares parts of one day: a rebuilt day folder against the reference day folder (lab_days), file by file.
  - every file of the part (its subfolders too, e.g. LAB/WORDS/) other than the part's index.json: sha16 of its bytes (SAME when equal);
  - index.json: the JSON compared key by key, built_utc left out (it is the build's clock, never content); SAME when every other key equal.
  - a file in one folder only: ONLY_REF or ONLY_NEW.
  - a part rebuilt here is also an input of a later part (LABTOP's index names LAB's index sha16): that input's sha16 differs by LAB's
    built_utc alone, so an inputs entry naming a part compared SAME above is left out; the verdict says so (SAME:inputs.LAB=rebuilt).
    Parts are compared in the order given: name an input part before the parts made from it.
Writes BASELINE rows (part, file, sha16_ref, sha16_new, verdict) to <out tsv> (new file, never over one) and prints one line per part.
  python3 -B compare_parts_v1.py <reference day folder> <rebuilt day folder> <part,part,..> <out BASELINE tsv>
Exit 0 every file SAME; 3 a file differs or is missing; 2 refused (a part folder missing, the out file exists)."""
import hashlib, json, os, sys

IGNORE = ('built_utc',)


def sha16(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:16]


def files_of(d):
    """every file under d, as paths relative to d (subfolders walked, sorted)"""
    out = set()
    for root, ds, fs in os.walk(d):
        ds.sort()
        for f in fs:
            out.add(os.path.relpath(os.path.join(root, f), d))
    return out


def index_diff(a, b, rebuilt=()):
    """(keys that differ, inputs left out because they are parts rebuilt here and compared SAME)"""
    ja, jb = json.load(open(a)), json.load(open(b))
    keys = sorted(set(ja) | set(jb))
    left = []
    ia, ib = ja.get('inputs'), jb.get('inputs')
    if isinstance(ia, dict) and isinstance(ib, dict):
        left = sorted(k for k in set(ia) | set(ib) if k in rebuilt and ia.get(k) != ib.get(k))
        ja = dict(ja, inputs={k: v for k, v in ia.items() if k not in left}); jb = dict(jb, inputs={k: v for k, v in ib.items() if k not in left})
    return [k for k in keys if k not in IGNORE and ja.get(k) != jb.get(k)], left


def main(a):
    if len(a) != 4:
        print(__doc__.split('\n\n')[0]); return 2
    ref, new, parts, out = a[0], a[1], [p for p in a[2].split(',') if p], a[3]
    if os.path.exists(out):
        print('REFUSED OUT_EXISTS %s' % out); return 2
    for p in parts:
        for d in (ref, new):
            if not os.path.isdir(os.path.join(d, p)):
                print('REFUSED PART_MISSING %s' % os.path.join(d, p)); return 2
    rows, bad, same_parts = [], 0, set()
    for p in parts:
        fa = files_of(os.path.join(ref, p)); fb = files_of(os.path.join(new, p))
        n = same = 0
        for f in sorted(fa | fb):
            pa, pb = os.path.join(ref, p, f), os.path.join(new, p, f)
            if f not in fb:
                rows.append((p, f, sha16(pa), '-', 'ONLY_REF')); bad += 1; n += 1; continue
            if f not in fa:
                rows.append((p, f, '-', sha16(pb), 'ONLY_NEW')); bad += 1; n += 1; continue
            ha, hb = sha16(pa), sha16(pb)
            if f == 'index.json':
                d, left = index_diff(pa, pb, same_parts)
                v = ('SAME' + ''.join(':inputs.%s=rebuilt' % k for k in left)) if not d else 'DIFFERS:' + ','.join(d)
            else:
                v = 'SAME' if ha == hb else 'DIFFERS'
            rows.append((p, f, ha, hb, v)); n += 1
            if v.startswith('SAME'):
                same += 1
            else:
                bad += 1
        if n and same == n:
            same_parts.add(p)
        print('PART %s: %d files, %d SAME, %d not' % (p, n, same, n - same))
    with open(out, 'x') as fh:
        fh.write('part\tfile\tsha16_ref\tsha16_new\tverdict\n')
        for r in rows:
            fh.write('\t'.join(r) + '\n')
    print('%s: %d files compared, %d not SAME -> %s' % ('SAME' if not bad else 'DIFFERS', len(rows), bad, out))
    return 0 if not bad else 3


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
