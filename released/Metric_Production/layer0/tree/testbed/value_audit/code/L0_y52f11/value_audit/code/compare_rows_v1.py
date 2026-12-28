#!/usr/bin/env python3
"""compare_rows_v1.py (DB2, the JUDGE lane, 5 Oct 2026). PAPER F258. Compares every part of a day built in two roots by its CONTENT:
the banner (line 1) field by field (era, producer, edition file, edition sha16, day must be equal; only the builder, the writer's own
sha16, may differ: l0b_write_v1 6f2f1dbd37ef68f7 writes the agents' parts, l0b_write_v2 42623d6e674bd988 the day builds), then the
sha256 of every byte after line 1 (the header and every row) of the decompressed text, streamed. The manifests' text_sha16 hashes the
banner too, so a part written by the other writer differs there while its rows are the same (6503's compare: 33 DIFFERENT, Z3 rows
ecb4611d7fc88638 in both). Prints one line per part and 'ROWS COMPARE <D>: <n> SAME, <m> DIFFERENT of <k>'; with --go <file> and every
part SAME writes that file ('x').
  python3 compare_rows_v1.py <D> <root a> <root b> <P,P,...> [--go <file>] [--workers 8]"""
import gzip, hashlib, os, sys; EQV = dict(l.rstrip('\n').split('\t')[:2] for l in open(os.environ['DB2_EQUIV']) if l.strip() and not l.startswith('#')) if os.environ.get('DB2_EQUIV') else {}   # L0_v4x (Q): DB2_EQUIV, banner fields proven equal (a speed edition with the same rows, ARCH 17:14:38Z): compared as their pair
from multiprocessing import Pool


def one(args):
    D, ra, rb, P = args
    out = []
    for r in (ra, rb):
        p = os.path.join(r, D, P + '.tsv.gz')
        if not os.path.exists(p):
            return (P, 'MISSING', p, '', '', '')
        h = hashlib.sha256(); n = 0
        with gzip.open(p, 'rb') as f:
            banner = f.readline().rstrip(b'\n').decode()
            for b in iter(lambda: f.read(1 << 22), b''):
                h.update(b)
        out.append((banner, h.hexdigest()[:16]))
    fa = [x.strip() for x in out[0][0].split(';')]; fb = [x.strip() for x in out[1][0].split(';')]
    strip = lambda fs: [EQV.get(x, x) for x in fs if not x.startswith('l0b builder')]   # L0_v4x (Q): an EQUIV banner field as its pair
    bsame = strip(fa) == strip(fb)
    ok = bsame and out[0][1] == out[1][1]
    return (P, 'SAME' if ok else 'DIFFERENT', 'banner %s' % ('same but the builder' if bsame else 'DIFFERS: %s | %s' % (out[0][0], out[1][0])), out[0][1], out[1][1], '')


def main():
    a = sys.argv[1:]
    D, ra, rb, ps = a[0], a[1], a[2], a[3].split(',')
    go = a[a.index('--go') + 1] if '--go' in a else None
    w = int(a[a.index('--workers') + 1]) if '--workers' in a else 8
    with Pool(min(w, len(ps))) as pool:
        res = pool.map(one, [(D, ra, rb, P) for P in ps], chunksize=1)
    same = 0
    for P, v, note, ha, hb, _ in res:
        same += v == 'SAME'
        print('%s %s rows a %s b %s; %s' % (P, v, ha, hb, note), flush=True)
    print('ROWS COMPARE %s: %d SAME, %d DIFFERENT of %d (a %s, b %s)' % (D, same, len(res) - same, len(res), ra, rb), flush=True)
    if go and same == len(res):
        with open(go, 'x') as f:
            f.write('ROWS COMPARE %s: %d of %d parts SAME by content (banner fields but the builder, header and rows), a %s, b %s\n' % (D, same, len(res), ra, rb))
        print('GO written %s' % go, flush=True)
    return 0 if same == len(res) else 1


if __name__ == '__main__':
    sys.exit(main())
